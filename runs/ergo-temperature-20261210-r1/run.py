"""does bedrock converse accept temperature on amazon ergo 1.0?

one change per arm: the inferenceConfig temperature field (absent, 0.2, 1.0),
on both inference profiles. same prompt and maxTokens everywhere.
run: PYTHONPATH=. python3 runs/ergo-temperature-20261210-r1/run.py
"""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

from ergo_lab import bedrock
from ergo_lab.runlog import redact

RUN = Path(__file__).resolve().parent
PROMPT = "reply with the single word ok"
MAX_TOKENS = 1024
PROFILES = ["us.amazon.ergo-1.0", "global.amazon.ergo-1.0"]
RATES = {
    "global.amazon.ergo-1.0": {
        "input_rate": 1.00,
        "output_rate": 3.00,
        "cache_read_rate": 0.03,
        "cache_write_rate": 1.25,
    }
}
ARMS = [("no-temperature", None), ("temperature-0.2", 0.2), ("temperature-1.0", 1.0)]


def converse(model: str, temperature: float | None) -> dict:
    config: dict = {"maxTokens": MAX_TOKENS}
    if temperature is not None:
        config["temperature"] = temperature
    request = {
        "modelId": model,
        "messages": [{"role": "user", "content": [{"text": PROMPT}]}],
        "inferenceConfig": config,
    }
    with tempfile.TemporaryDirectory(prefix="ergo-temp-") as directory:
        path = Path(directory) / "request.json"
        path.write_text(json.dumps(request))
        started = time.monotonic()
        done = subprocess.run(
            [
                "aws",
                "bedrock-runtime",
                "converse",
                "--cli-input-json",
                f"file://{path}",
                "--profile",
                os.environ.get("AWS_PROFILE", "default"),
                "--region",
                "us-west-2",
                "--output",
                "json",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        seconds = time.monotonic() - started
    row = {
        "turn": 1,
        "attempt": 1,
        "model": model,
        "temperature": temperature,
        "seconds": round(seconds, 3),
    }
    if done.returncode != 0:
        row.update(
            status="error",
            stop_reason=None,
            error=done.stderr.strip()[-500:],
            estimated_cost_usd=None,
        )
        return row
    reply = bedrock.parse_reply(json.loads(done.stdout), seconds)
    row.update(
        status=200,
        stop_reason=reply.stop_reason,
        usage=reply.usage,
        text=reply.text[:200],
        estimated_cost_usd=round(bedrock.cost_usd(reply.usage, **RATES.get(model, {})), 6),
    )
    return row


def main() -> int:
    manifest = {
        "model": PROFILES[0],
        "profiles": PROFILES,
        "change": "inferenceConfig.temperature: absent, 0.2, 1.0",
        "prompt": PROMPT,
        "max_tokens": MAX_TOKENS,
        "region": "us-west-2",
    }
    (RUN / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    results = []
    for model in PROFILES:
        for arm, temperature in ARMS:
            task = f"{model.split('.')[0]}-{arm}"
            row = converse(model, temperature)
            api = RUN / task / "api.jsonl"
            api.parent.mkdir(parents=True, exist_ok=True)
            api.write_text(redact(json.dumps(row, sort_keys=True)) + "\n")
            results.append({"task": task, "status": row["status"], "error": row.get("error")})
            print(json.dumps(results[-1]))
    (RUN / "summary.json").write_text(
        redact(json.dumps({"arms": results}, indent=2, sort_keys=True)) + "\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
