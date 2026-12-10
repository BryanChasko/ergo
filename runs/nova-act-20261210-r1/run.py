"""nova act check: drive a local web form and verify the result from the dom.

run: PYTHONPATH=. .scratch/novaact-venv/bin/python runs/nova-act-20261210-r1/run.py
auth is iam through the default aws credential chain. set AWS_PROFILE to choose a
named profile. no api key is read or written.
the workflow definition ergo-ui-check was created for this run and deleted after it:
  aws nova-act create-workflow-definition --profile "$AWS_PROFILE" --region us-east-1 --name ergo-ui-check
price: usd 4.75 per agent hour, billed per second (aws price list, service
NovaAct, usagetype USE1-act, effective 2025-12-01). cost per row is an estimate
from the sdk time_worked_s of the act and act_get calls, falling back to
wall seconds when the sdk reports none.
"""

from __future__ import annotations

import functools
import http.server
import json
import os
import threading
import time
from pathlib import Path

from pydantic import BaseModel

from ergo_lab.runlog import redact
from nova_act import NovaAct, Workflow

RUN = Path(__file__).resolve().parent
PAGE = RUN / "page"
MODEL = "nova-act-latest"
USD_PER_SECOND = 4.75 / 3600
WORKFLOW = "ergo-ui-check"


class Queued(BaseModel):
    confirmation: str


TASKS = [
    {
        "id": "queue-goodbye",
        "prompt": "pick goodbye in the sign dropdown, set frames to 48, then press queue render",
        "expect": "queued goodbye at 48 frames, job 7",
    },
    {
        "id": "empty-sign-error",
        "prompt": "without picking a sign, press queue render",
        "expect": "error: pick a sign first",
    },
]


def append(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as fh:
        fh.write(redact(json.dumps(row, sort_keys=True)) + "\n")


def serve() -> tuple[http.server.ThreadingHTTPServer, str]:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(PAGE))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}/index.html"


def main() -> int:
    server, url = serve()
    manifest = {
        "model": MODEL,
        "service": "nova act",
        "region": "us-east-1",
        "workflow_definition": WORKFLOW,
        "page": "runs/nova-act-20261210-r1/page/index.html",
        "tasks": [t["id"] for t in TASKS],
        "verifier": "dom text of #result, read with playwright, compared to expect",
        "price": "usd 4.75 per agent hour, per second",
    }
    (RUN / "manifest.json").write_text(
        redact(json.dumps(manifest, indent=2, sort_keys=True)) + "\n"
    )
    done = 0
    total_seconds = 0.0
    with Workflow(
        model_id=MODEL,
        workflow_definition_name=WORKFLOW,
        boto_session_kwargs={
            "profile_name": os.environ.get("AWS_PROFILE", "default"),
            "region_name": "us-east-1",
        },
    ) as wf:
        for turn, task in enumerate(TASKS, start=1):
            api = RUN / task["id"] / "api.jsonl"
            with NovaAct(
                starting_page=url, workflow=wf, headless=True, tty=False, skip_ssl_precheck=True
            ) as nova:
                start = time.monotonic()
                row = {"turn": 1, "attempt": 1, "model": MODEL, "task_prompt": task["prompt"]}
                try:
                    result = nova.act(task["prompt"], max_steps=10)
                    seconds = time.monotonic() - start
                    got = nova.page.inner_text("#result").strip()
                    reported = nova.act_get(
                        "read the text under the queue render button",
                        schema=Queued.model_json_schema(),
                    )
                    seconds_total = time.monotonic() - start
                    ok = got == task["expect"]
                    worked = [r.metadata.time_worked_s for r in (result, reported)]
                    worked_s = (
                        sum(w for w in worked if w is not None)
                        if any(w is not None for w in worked)
                        else None
                    )
                    row.update(
                        time_worked_s=round(worked_s, 3) if worked_s is not None else None,
                        get_steps=getattr(reported.metadata, "num_steps_executed", None),
                        status=200,
                        stop_reason="done",
                        seconds=round(seconds_total, 3),
                        act_seconds=round(seconds, 3),
                        steps=getattr(result.metadata, "num_steps_executed", None),
                        dom_result=got,
                        model_reported=reported.parsed_response,
                        expect=task["expect"],
                        verified=ok,
                        estimated_cost_usd=round((worked_s or seconds_total) * USD_PER_SECOND, 6),
                    )
                except Exception as exc:  # keep the failed row; it is the useful one
                    seconds_total = time.monotonic() - start
                    ok = False
                    row.update(
                        status="error",
                        stop_reason=None,
                        seconds=round(seconds_total, 3),
                        error=f"{type(exc).__name__}: {exc}"[:500],
                        estimated_cost_usd=round(seconds_total * USD_PER_SECOND, 6),
                    )
                append(api, row)
                total_seconds += seconds_total
                done += int(ok)
                print(
                    json.dumps(
                        {
                            k: row.get(k)
                            for k in ("status", "seconds", "dom_result", "verified", "error")
                        }
                    )
                )
    rows = [
        json.loads(line)
        for t in TASKS
        for line in (RUN / t["id"] / "api.jsonl").read_text().splitlines()
    ]
    worked = [r.get("time_worked_s") for r in rows]
    summary = {
        "tasks": len(TASKS),
        "verified": done,
        "seconds_total": round(total_seconds, 3),
        "time_worked_s": round(sum(worked), 3) if all(w is not None for w in worked) else None,
        "estimated_cost_usd": round(sum(r.get("estimated_cost_usd") or 0 for r in rows), 6),
    }
    (RUN / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    server.shutdown()
    print(json.dumps(summary))
    return 0 if done == len(TASKS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
