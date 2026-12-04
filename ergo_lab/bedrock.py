from __future__ import annotations

import json
import subprocess
import tempfile
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

DEFAULT_MODEL = "us.amazon.ergo-1.0"
INPUT_USD_PER_MILLION = 1.10
OUTPUT_USD_PER_MILLION = 3.30
CACHE_READ_USD_PER_MILLION = 0.033
CACHE_WRITE_USD_PER_MILLION = 1.375


class BedrockError(RuntimeError):
    """One failed Bedrock CLI attempt."""

    def __init__(self, message: str, *, returncode: int, stderr: str, retryable: bool):
        super().__init__(message)
        self.returncode = returncode
        self.stderr = stderr
        self.retryable = retryable


@dataclass(frozen=True)
class Reply:
    text: str
    usage: dict[str, Any]
    metrics: dict[str, Any]
    stop_reason: str
    seconds: float
    message: dict[str, Any] | None = None


def build_request(
    prompt: str,
    *,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 1024,
    metadata: dict[str, str] | None = None,
) -> dict[str, Any]:
    request: dict[str, Any] = {
        "modelId": model,
        "messages": [{"role": "user", "content": [{"text": prompt}]}],
        "inferenceConfig": {"maxTokens": max_tokens},
    }
    if metadata:
        request["requestMetadata"] = metadata
    return request


def parse_reply(payload: dict[str, Any], seconds: float = 0.0) -> Reply:
    message = payload.get("output", {}).get("message", {})
    blocks = message.get("content", [])
    text = "\n".join(block["text"] for block in blocks if "text" in block).strip()
    return Reply(
        text=text,
        usage=payload.get("usage", {}),
        metrics=payload.get("metrics", {}),
        stop_reason=payload.get("stopReason", ""),
        seconds=seconds,
        message=message,
    )


def cost_usd(
    usage: dict[str, Any],
    *,
    input_rate: float = INPUT_USD_PER_MILLION,
    output_rate: float = OUTPUT_USD_PER_MILLION,
    cache_read_rate: float = CACHE_READ_USD_PER_MILLION,
    cache_write_rate: float = CACHE_WRITE_USD_PER_MILLION,
) -> float:
    return (
        usage.get("inputTokens", 0) / 1_000_000 * input_rate
        + usage.get("outputTokens", 0) / 1_000_000 * output_rate
        + usage.get("cacheReadInputTokens", 0) / 1_000_000 * cache_read_rate
        + usage.get("cacheWriteInputTokens", 0) / 1_000_000 * cache_write_rate
    )


def retryable_stderr(stderr: str) -> bool:
    markers = (
        "ThrottlingException",
        "ModelTimeoutException",
        "ServiceUnavailableException",
        "InternalServerException",
        "RequestTimeout",
        "TooManyRequestsException",
        " 429 ",
        " 500 ",
        " 502 ",
        " 503 ",
        " 504 ",
    )
    return any(marker in stderr for marker in markers)


def invoke_messages(
    messages: list[dict[str, Any]],
    *,
    profile: str,
    region: str,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 1024,
    tools: dict[str, Any] | None = None,
    metadata: dict[str, str] | None = None,
    runner: Callable[..., Any] | None = None,
) -> Reply:
    """Make one Converse attempt with caller-owned messages and optional tools."""
    run = runner or subprocess.run
    request: dict[str, Any] = {
        "modelId": model,
        "messages": messages,
        "inferenceConfig": {"maxTokens": max_tokens},
    }
    if tools:
        request["toolConfig"] = tools
    if metadata:
        request["requestMetadata"] = metadata
    command = [
        "aws",
        "bedrock-runtime",
        "converse",
        "--cli-input-json",
        "",
        "--profile",
        profile,
        "--region",
        region,
        "--output",
        "json",
    ]
    started = time.monotonic()
    # Linux caps one argv string at 128 KiB. Tool transcripts grow past that
    # quickly, so the AWS CLI reads the JSON request from a short-lived file.
    with tempfile.TemporaryDirectory(prefix="ergo-bedrock-") as directory:
        request_path = Path(directory) / "request.json"
        request_path.write_text(json.dumps(request))
        command[command.index("--cli-input-json") + 1] = f"file://{request_path}"
        completed = run(command, capture_output=True, text=True, check=False)
    seconds = time.monotonic() - started
    if completed.returncode != 0:
        stderr = completed.stderr or ""
        raise BedrockError(
            f"bedrock converse exited {completed.returncode}: {stderr[-1000:]}",
            returncode=completed.returncode,
            stderr=stderr,
            retryable=retryable_stderr(stderr),
        )
    try:
        payload = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise BedrockError(
            f"bedrock converse returned invalid json: {exc}",
            returncode=0,
            stderr=completed.stderr or "",
            retryable=True,
        ) from exc
    return parse_reply(payload, seconds)


def invoke(
    prompt: str,
    *,
    profile: str,
    region: str,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 1024,
    metadata: dict[str, str] | None = None,
    runner: Callable[..., Any] | None = None,
) -> Reply:
    """Make one single-message Converse attempt through the AWS CLI.

    The CLI uses the named profile and region on every call. No credential is
    read, written, or placed in the request.
    """
    request = build_request(prompt, model=model, max_tokens=max_tokens, metadata=metadata)
    return invoke_messages(
        request["messages"],
        profile=profile,
        region=region,
        model=model,
        max_tokens=max_tokens,
        metadata=metadata,
        runner=runner,
    )
