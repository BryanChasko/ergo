"""write a public copy of this repo with no private git history or log context.

usage: python3 scripts/export_public.py <output-dir>

the working repo keeps complete local logs. the public copy keeps the call and
task rows behind published numbers, without task prompts, tool transcripts, worktree
paths, and project-specific artifacts removed. it has no git history, so old
private commits cannot leak through a visibility change.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ergo_lab.runlog import redact, run_summary

SAFE_MANIFEST = {
    "change",
    "max_tokens",
    "max_turns",
    "model",
    "page",
    "price",
    "profiles",
    "region",
    "service",
    "verifier",
    "workflow_definition",
}
SAFE_REPORT = {"estimated_cost_usd", "id", "status", "tool_calls", "turns", "usage"}
SAFE_STATE = {"checks_ok", "dirty", "finished", "gate_ok", "tests_ok", "two_hand_ok", "verify_ok"}
SAFE_API = {
    "act_seconds",
    "attempt",
    "dom_result",
    "error",
    "estimated_cost_usd",
    "expect",
    "get_steps",
    "id",
    "metrics",
    "model",
    "model_reported",
    "reply_ok",
    "seconds",
    "status",
    "steps",
    "stop_reason",
    "temperature",
    "time_worked_s",
    "turn",
    "usage",
    "verified",
}
SKIP_FILES = {"STATUS.md", "docs/readme-edit-in-progress.md", "docs/ergo-dispatch-plan.md"}


def tracked() -> list[str]:
    return subprocess.check_output(["git", "ls-files"], text=True).splitlines()


def clean(value: object) -> object:
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, dict):
        return {key: clean(item) for key, item in value.items()}
    if isinstance(value, list):
        return [clean(item) for item in value]
    return value


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(clean(value), indent=2, sort_keys=True) + "\n")


def copy_file(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.suffix == ".md":
        text = source.read_text()
        text = re.sub(r"\bchasko-labs/[a-z0-9-]+\b", "<private-fixture>", text)
        text = re.sub(r"\basllvd\b", "reference", text, flags=re.I)
        target.write_text(redact(text))
    else:
        shutil.copy2(source, target)


def public_manifest(source: Path) -> dict[str, object]:
    try:
        original = json.loads(source.read_text())
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(original, dict):
        return {}
    result = {key: original[key] for key in SAFE_MANIFEST if key in original}
    tasks = original.get("tasks")
    if isinstance(tasks, list):
        result["tasks"] = [
            {key: task[key] for key in ("id", "max_turns") if key in task}
            if isinstance(task, dict)
            else task
            for task in tasks
        ]
    return result


def public_api(source: Path, target: Path) -> None:
    rows = []
    for line in source.read_text().splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(row, dict):
            rows.append({key: row[key] for key in SAFE_API if key in row})
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("".join(json.dumps(clean(row), sort_keys=True) + "\n" for row in rows))


def public_report(source: Path, target: Path) -> None:
    try:
        report = json.loads(source.read_text())
    except (OSError, json.JSONDecodeError):
        return
    if not isinstance(report, dict):
        return
    result = {key: report[key] for key in SAFE_REPORT if key in report}
    state = report.get("state")
    if isinstance(state, dict):
        result["state"] = {key: state[key] for key in SAFE_STATE if key in state}
    write_json(target, result)


def copy_runs(source: Path, target: Path) -> None:
    for path in sorted(source.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(source)
        destination = target / relative
        if path.name == "api.jsonl" or path.parent.name == "api_usage":
            public_api(path, destination)
        elif path.name == "report.json":
            public_report(path, destination)
        elif path.name == "manifest.json":
            write_json(destination, public_manifest(path))
        elif path.name == "index.html":
            copy_file(path, destination)
        elif path.name in {"run.py"} and relative.parts[0] in {
            "ergo-temperature-20261210-r1",
            "nova-act-20261210-r1",
        }:
            copy_file(path, destination)
    # summaries are rebuilt from sanitized rows, not copied from private reports.
    for row in run_summary(target):
        write_json(target / row["run"] / "summary.json", row)


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    target = Path(sys.argv[1]).resolve()
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    for name in tracked():
        if name in SKIP_FILES or name.startswith("runs/"):
            continue
        copy_file(Path(name), target / name)
    copy_runs(Path("runs"), target / "runs")
    for name in ("calls.jsonl", "tasks.jsonl"):
        copy_file(Path("runs/ledger") / name, target / "runs/ledger" / name)
    shutil.copy2("runs/README.md", target / "runs/README.md")
    (target / "STATUS.md").write_text(
        "# status\n\n## 2026-12-10 public export\n\n"
        "- public copy of the amazon ergo field guide with no private git history, plus the call "
        "and task rows behind its measured figures.\n"
        "- task prompts, tool transcripts, worktree paths, and project-specific artifacts "
        "are omitted. run logs are evidence, not the starting point.\n"
        "- the working repository keeps full private logs. this export is rebuilt "
        "with `python3 scripts/export_public.py <dir>`.\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
