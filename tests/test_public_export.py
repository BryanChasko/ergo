from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from ergo_lab import runlog

ROOT = Path(__file__).resolve().parents[1]


def test_public_export_preserves_ledger_and_omits_transcripts(tmp_path: Path):
    out = tmp_path / "public"
    subprocess.run(
        [sys.executable, "scripts/export_public.py", str(out)],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    assert runlog.ledger_bodies(out / "runs") == runlog.ledger_bodies(ROOT / "runs")
    assert not list((out / "runs").rglob("transcript.jsonl"))
    scan = subprocess.run(
        [sys.executable, "scripts/check_public.py", str(out)],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert scan.returncode == 0, scan.stdout
    assert '"findings": 0' in scan.stdout
