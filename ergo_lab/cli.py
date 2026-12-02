from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

DEFAULT_MODEL = "amazon-ergo"
DEFAULT_PROMPT = "Reply with exactly: ergo-ok"
DEFAULT_TIMEOUT_S = 120.0


class ProbeError(RuntimeError):
    """A local probe failed before a model result could be trusted."""


@dataclass(frozen=True)
class CommandResult:
    argv: tuple[str, ...]
    returncode: int
    stdout: str
    stderr: str
    elapsed_s: float

    def as_dict(self) -> dict[str, Any]:
        return {
            "argv": list(self.argv),
            "elapsed_s": round(self.elapsed_s, 3),
            "returncode": self.returncode,
            "stderr": self.stderr,
            "stdout": self.stdout,
        }


def run_command(argv: Sequence[str], timeout_s: float = DEFAULT_TIMEOUT_S) -> CommandResult:
    """Run one local command without a shell; timeouts and empty argv are fatal."""
    if not argv:
        raise ValueError("argv must not be empty")
    if timeout_s <= 0:
        raise ValueError("timeout_s must be positive")

    started = time.monotonic()
    try:
        completed = subprocess.run(
            list(argv),
            capture_output=True,
            check=False,
            text=True,
            timeout=timeout_s,
        )
    except subprocess.TimeoutExpired as exc:
        raise ProbeError(f"command timed out after {timeout_s:g}s: {argv[0]}") from exc
    except OSError as exc:
        raise ProbeError(f"could not run {argv[0]}: {exc}") from exc

    return CommandResult(
        argv=tuple(argv),
        returncode=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
        elapsed_s=time.monotonic() - started,
    )


def require_success(result: CommandResult) -> None:
    if result.returncode == 0:
        return
    detail = result.stderr.strip() or result.stdout.strip() or "no output"
    raise ProbeError(f"command exited {result.returncode}: {detail}")


def load_models(kiro_bin: str, timeout_s: float) -> dict[str, Any]:
    result = run_command(
        [kiro_bin, "chat", "--list-models", "--format", "json"],
        timeout_s,
    )
    require_success(result)
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise ProbeError("kiro-cli returned invalid model json") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("models"), list):
        raise ProbeError("kiro-cli model json has no models list")
    return payload


def find_model(payload: dict[str, Any], model_id: str) -> dict[str, Any]:
    for model in payload["models"]:
        if isinstance(model, dict) and model.get("model_id") == model_id:
            return model
    raise ProbeError(f"model not found: {model_id}")


def smoke(
    model: str,
    kiro_bin: str,
    timeout_s: float,
    prompt: str = DEFAULT_PROMPT,
) -> CommandResult:
    """Run one headless prompt with an empty tool allowlist."""
    if not prompt.strip():
        raise ValueError("prompt must not be empty")
    return run_command(
        [
            kiro_bin,
            "chat",
            "--v3",
            "--no-interactive",
            "--model",
            model,
            "--trust-tools=",
            prompt,
        ],
        timeout_s,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ergo-lab",
        description="local, no-tools probes for amazon ergo in kiro cli",
    )
    parser.add_argument("--kiro-bin", default="kiro-cli", help="kiro cli executable")
    subparsers = parser.add_subparsers(dest="command", required=True)

    models_parser = subparsers.add_parser("models", help="show the selected kiro model")
    models_parser.add_argument("--model", default=DEFAULT_MODEL)
    models_parser.add_argument("--timeout", type=float, default=30.0)

    smoke_parser = subparsers.add_parser("smoke", help="run one headless prompt with no tools")
    smoke_parser.add_argument("--model", default=DEFAULT_MODEL)
    smoke_parser.add_argument("--prompt", default=DEFAULT_PROMPT)
    smoke_parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT_S)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "models":
            payload = load_models(args.kiro_bin, args.timeout)
            model = find_model(payload, args.model)
            print(
                json.dumps(
                    {"default_model": payload.get("default_model"), "model": model},
                    indent=2,
                    sort_keys=True,
                )
            )
            return 0

        if args.command == "smoke":
            result = smoke(args.model, args.kiro_bin, args.timeout, args.prompt)
            print(json.dumps({"model": args.model, **result.as_dict()}, indent=2, sort_keys=True))
            return 0 if result.returncode == 0 else 1

        raise ProbeError(f"unknown command: {args.command}")
    except (ProbeError, ValueError) as exc:
        print(f"ergo-lab: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
