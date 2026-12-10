from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, "~/code/bryanchasko/ergo")
from ergo_lab import agent

ROOT = Path("~/code/bryanchasko/ergo")
FINAL = Path("~/code/chasko-labs/signs-wt-ergo-final")
WORKTREES = {
    "hello": Path("~/code/chasko-labs/signs-wt-ergo-hello-r4"),
    "friend": Path("~/code/chasko-labs/signs-wt-ergo-friend-r4"),
    "thank-you": Path("~/code/chasko-labs/signs-wt-ergo-thank-you-r4"),
    "yes": Path("~/code/chasko-labs/signs-wt-ergo-yes-r4"),
    "no": Path("~/code/chasko-labs/signs-wt-ergo-no-r4"),
    "question": Path("~/code/chasko-labs/signs-wt-ergo-question-r10"),
    "goodbye": Path("~/code/chasko-labs/signs-wt-ergo-goodbye-r4"),
}
TRANSCRIPTS = {
    "hello": ROOT / "runs/ergo-agent-20261204-r4/hello/transcript.jsonl",
    "friend": ROOT / "runs/ergo-agent-20261204-r4/friend/transcript.jsonl",
    "thank-you": ROOT / "runs/ergo-agent-20261204-r5/thank-you/transcript.jsonl",
    "yes": ROOT / "runs/ergo-agent-20261204-r5/yes/transcript.jsonl",
    "no": ROOT / "runs/ergo-agent-20261204-r5/no/transcript.jsonl",
    "question": ROOT / "runs/ergo-agent-20261204-r10-question/question/transcript.jsonl",
    "goodbye": ROOT / "runs/ergo-agent-20261204-r5/goodbye/transcript.jsonl",
}


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def layout_from_call(sign: str) -> dict[str, int]:
    for line in TRANSCRIPTS[sign].read_text().splitlines():
        row = json.loads(line)
        if row.get("tool") == "set_layout" and not row.get("is_error"):
            values = row["input"]
            return {
                key: int(values[key])
                for key in ("start", "start_hold", "end", "end_hold", "rest")
            }
    raise RuntimeError(f"{sign}: no successful set_layout call")


def main() -> None:
    render = (FINAL / "scripts/blender/render_host_shots.py").read_text()
    keys_src = (FINAL / "scripts/blender/sign_keys.py").read_text()
    fit_module = load_module("apply_fit_final", FINAL / "scripts/reference/apply_fit.py")
    report = {}

    for sign, worktree in WORKTREES.items():
        source = (worktree / "scripts/blender/render_host_shots.py").read_text()
        rows = load_module(f"render_{sign}", worktree / "scripts/blender/render_host_shots.py")
        keys_module = load_module(f"keys_{sign}", worktree / "scripts/blender/sign_keys.py")
        layout = keys_module.layout_for(sign)
        keys = keys_module.keys_for(sign)

        if agent.table_row(render, "SIGNS", sign) is None:
            for table in ("SIGNS", "SIGNS_END"):
                row = agent.table_row(source, table, sign)
                if row is None:
                    raise RuntimeError(f"{sign}: missing source row in {table}")
                render = agent.insert_table_row(render, table, row)
        fit = {
            "sign": sign,
            "start": {
                key: list(getattr(rows, "SIGNS")[sign][key]) for key in ("sh", "el", "wr")
            },
            "end": {
                key: list(getattr(rows, "SIGNS_END")[sign][key]) for key in ("sh", "el", "wr")
            },
        }
        render = fit_module.apply_rows(render, fit)
        keys_src = fit_module.apply_keys(keys_src, sign, fit_module.check_keys(sign, keys))
        tools = agent.SignTools(
            root=FINAL,
            sign=sign,
            out_dir=FINAL / ".ergo/integration",
            remote_runner=Path("/bin/true"),
            rig_dir=Path("/tmp"),
            state_dir=Path("/tmp"),
            bwrap=Path("/bin/true"),
        )
        tools.set_layout(**layout)
        keys_src = (FINAL / "scripts/blender/sign_keys.py").read_text()
        keys_src = fit_module.apply_keys(keys_src, sign, fit_module.check_keys(sign, keys))
        (FINAL / "scripts/blender/sign_keys.py").write_text(keys_src)
        ref_target = FINAL / "tests" / f".ergo-{sign}"
        ref_target.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(worktree / ".ergo/ref.json", ref_target / "ref.json")
        report[sign] = {"layout": layout, "keys": [key["frame"] for key in keys]}

    (FINAL / "scripts/blender/render_host_shots.py").write_text(render)
    shutil.copyfile(
        WORKTREES["friend"] / "data/reference/asllvd-map.json",
        FINAL / "data/reference/asllvd-map.json",
    )
    (FINAL / ".ergo/integration-report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n"
    )
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
