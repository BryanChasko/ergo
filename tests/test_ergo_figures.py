from __future__ import annotations

import hashlib
import importlib.util
import pathlib

import pytest
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("ergo_figures", ROOT / "scripts" / "ergo_figures.py")
assert SPEC is not None and SPEC.loader is not None
figures = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(figures)

SIZES = {
    "ergo-moe-1076x743.png": (1076, 743),
    "ergo-agent-loop-1076x743.png": (1076, 743),
    "ergo-goodbye-strip-1076x743.png": (1076, 743),
    "ergo-jobs-1076x743.png": (1076, 743),
    "ergo-five-meters-1076x743.png": (1076, 743),
    "ergo-weight-trays-1076x743.png": (1076, 743),
    "rental-hourly.png": (1200, 700),
}


@pytest.mark.parametrize("name", sorted(figures.FIGURES))
def test_figure_deterministic_and_sized(tmp_path, name):
    fn = figures.FIGURES[name]
    one = tmp_path / "one.png"
    two = tmp_path / "two.png"
    fn(one)
    fn(two)
    assert hashlib.sha256(one.read_bytes()).digest() == hashlib.sha256(two.read_bytes()).digest()
    with Image.open(one) as img:
        assert img.size == SIZES[name]


@pytest.mark.parametrize("name", sorted(figures.FIGURES))
def test_figure_committed(name):
    path = ROOT / "assets" / "charts" / name
    assert path.is_file()
    with Image.open(path) as img:
        assert img.size == SIZES[name]


def test_jobs_blocked_bar_is_amber(tmp_path):
    out = tmp_path / "jobs.png"
    figures.jobs(out)
    with Image.open(out) as img:
        blocked = img.getpixel((450, 168 + 7 * 38))
        assert blocked == (255, 153, 0)
        finished = img.getpixel((350, 168))
        assert finished == (233, 230, 220)


def test_meters_idle_free_two_read_zero():
    assert len(figures.METERS) == 5
    units = [unit for _, unit, _, _ in figures.METERS]
    assert units == ["per token", "per credit", "per hour", "owned hardware", "per training hour"]
    zeros = [setup for setup, _, _, reads_zero in figures.METERS if reads_zero]
    assert zeros == [(("bedrock",)), (("kiro cli",))]


def test_jobs_totals_match_ledger():
    turns = sum(t for _, t, _, _ in figures.JOBS)
    cost = sum(c for _, _, c, _ in figures.JOBS)
    done = sum(1 for _, _, _, d in figures.JOBS if d)
    assert turns == 187
    assert round(cost, 4) == 0.9018
    assert done == 7
    assert len(figures.JOBS) == 13
