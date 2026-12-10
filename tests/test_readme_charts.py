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

SIZES = {
    "hero-stats.png": (1600, 900),
    "jobs-turns.png": (1200, 840),
    "monthly-bill.png": (1200, 700),
    "rental-hourly.png": (1200, 700),
    "fleet-split.png": (1200, 840),
}


@pytest.mark.parametrize("name", sorted(charts.FIGURES))
def test_chart_deterministic_and_sized(tmp_path, name):
    fn = charts.FIGURES[name]
    one = tmp_path / "one.png"
    two = tmp_path / "two.png"
    fn(one)
    fn(two)
    assert hashlib.sha256(one.read_bytes()).digest() == hashlib.sha256(two.read_bytes()).digest()
    with Image.open(one) as img:
        assert img.size == SIZES[name]


def test_jobs_turns_stalled_bar_is_amber(tmp_path):
    out = tmp_path / "jobs.png"
    charts.jobs_turns(out)
    with Image.open(out) as img:
        # stalled-fleets row (index 4): amber fill at 20 turns
        px = img.getpixel((950, 216 + 4 * 88))
        assert px[0] > 200 and px[2] < 110
