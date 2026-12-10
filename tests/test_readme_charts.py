from __future__ import annotations

import hashlib
import importlib.util
import pathlib

import pytest
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "readme_charts", ROOT / "scripts" / "readme_charts.py"
)
assert SPEC is not None and SPEC.loader is not None
charts = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(charts)


@pytest.mark.parametrize("name", sorted(charts.FIGURES))
def test_chart_deterministic_and_sized(tmp_path, name):
    fn = charts.FIGURES[name]
    one = tmp_path / "one.png"
    two = tmp_path / "two.png"
    fn(one)
    fn(two)
    assert hashlib.sha256(one.read_bytes()).digest() == hashlib.sha256(two.read_bytes()).digest()
    with Image.open(one) as img:
        assert img.width == 1000
        assert img.height in (620, 664)


def test_jobs_turns_stalled_bar_is_amber(tmp_path):
    out = tmp_path / "jobs.png"
    charts.jobs_turns(out)
    with Image.open(out) as img:
        # stalled-fleets row: amber fill near the 24-turn end
        px = img.getpixel((880, 88 + 4 * 84))
        assert px[0] > 200 and px[2] < 110
