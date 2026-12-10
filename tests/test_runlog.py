from __future__ import annotations

import json
from pathlib import Path

from ergo_lab import fleet, runlog


def test_redact_home_paths_and_arn_accounts():
    text = (
        '{"cwd": "/home/someone/code/x", "arn": "arn:aws:iam::123456789012:role/r",'
        ' "account": "123456789012", "instance": "i-0123456789abcdef0",'
        ' "host": "rocm-aibox", "files": "Macmini"}'
    )
    out = runlog.redact(text)
    assert "/home/someone" not in out
    assert "~/code/x" in out
    assert "arn:aws:iam::<account>:role/r" in out
    assert "123456789012" not in out
    assert "i-0123456789abcdef0" not in out
    assert "rocm-aibox" not in out
    assert "gpu-host" in out
    assert "file-host" in out


def test_redact_keeps_floats_and_other_numbers():
    text = '{"cost": 0.013521199999, "frame": 179640322472}'
    assert runlog.redact(text) == text


def test_check_flags_secrets_and_unredacted_text(tmp_path: Path):
    (tmp_path / "a.log").write_text("key " + "AKIA" + "A" * 16 + "\n")
    (tmp_path / "b.json").write_text('{"p": "/home/someone/x"}\n')
    (tmp_path / "c.json").write_text('{"p": "~/x"}\n')
    (tmp_path / "d.log").write_text("what the " + "sh" + "it" + "\n")
    findings = runlog.check_tree(tmp_path)
    assert any("a.log: aws access key id" in f for f in findings)
    assert any("b.json: unredacted" in f for f in findings)
    assert any("d.log: profanity" in f for f in findings)
    assert not any("c.json" in f for f in findings)


def test_scrub_is_idempotent(tmp_path: Path):
    path = tmp_path / "t.jsonl"
    path.write_text('{"p": "/home/someone/x"}\n')
    assert runlog.scrub_tree(tmp_path) == [path]
    assert runlog.scrub_tree(tmp_path) == []
    assert runlog.check_tree(tmp_path) == []


def test_writers_redact_at_write_time(tmp_path: Path):
    path = tmp_path / "usage.jsonl"
    fleet.append_jsonl(path, {"cwd": "/home/someone/code"})
    assert "/home/someone" not in path.read_text()


def test_ledger_rows_keep_unknowns_null(tmp_path: Path):
    run = tmp_path / "run-a"
    task = run / "goodbye"
    task.mkdir(parents=True)
    (run / "manifest.json").write_text(json.dumps({"model": "us.amazon.ergo-1.0"}))
    (task / "api.jsonl").write_text(
        json.dumps(
            {
                "turn": 1,
                "status": 200,
                "stop_reason": "tool_use",
                "usage": {"inputTokens": 4, "outputTokens": 36},
                "estimated_cost_usd": 0.002,
            }
        )
        + "\n"
        + json.dumps({"turn": 1, "event": "max_tokens_retry"})
        + "\n"
    )
    (task / "report.json").write_text(
        json.dumps({"id": "goodbye", "status": "done", "turns": 1, "state": {"finished": True}})
    )
    counts = runlog.write_ledger(tmp_path)
    assert counts == {"calls.jsonl": 1, "tasks.jsonl": 1}
    call = json.loads((tmp_path / "ledger" / "calls.jsonl").read_text())
    assert call["gen_ai.request.model"] == "us.amazon.ergo-1.0"
    assert call["gen_ai.usage.output_tokens"] == 36
    assert call["cache_read_input_tokens"] is None
    task_row = json.loads((tmp_path / "ledger" / "tasks.jsonl").read_text())
    assert task_row["finished"] is True
    assert task_row["tests_ok"] is None


def test_stale_ledger_detected(tmp_path: Path):
    task = tmp_path / "run-a" / "t"
    task.mkdir(parents=True)
    (task / "api.jsonl").write_text(json.dumps({"turn": 1, "status": 200}) + "\n")
    assert runlog.stale_ledger(tmp_path)
    runlog.write_ledger(tmp_path)
    assert runlog.stale_ledger(tmp_path) == []
    (task / "api.jsonl").write_text(json.dumps({"turn": 2, "status": 200}) + "\n")
    assert runlog.stale_ledger(tmp_path)


def test_summary_keeps_runs_without_reports(tmp_path: Path):
    (tmp_path / "fleet" / "api_usage").mkdir(parents=True)
    (tmp_path / "fleet" / "api_usage" / "t.jsonl").write_text(
        json.dumps({"attempt": 1, "status": 200, "estimated_cost_usd": 0.5}) + "\n"
    )
    rows = runlog.run_summary(tmp_path)
    assert rows == [
        {
            "run": "fleet",
            "calls_ok": 1,
            "calls_failed": 0,
            "cost_usd": 0.5,
            "tasks": None,
            "tasks_done": None,
            "turns_total": None,
            "cost_per_done_task_usd": None,
        }
    ]
