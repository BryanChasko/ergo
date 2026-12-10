from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import xml.dom.minidom

import pytest
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("ergo_figures", ROOT / "scripts" / "ergo_figures.py")
assert SPEC is not None and SPEC.loader is not None
figures = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(figures)

SIZES = {
    "ergo-split-1076x496.png": (1076, 496),
    "ergo-billing-ladder-1076x743.png": (1076, 743),
    "ergo-maxtokens-budget-1076x743.png": (1076, 743),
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


def test_jobs_blocked_signal_is_end_cap(tmp_path):
    out = tmp_path / "jobs.png"
    figures.jobs(out)
    with Image.open(out) as img:
        body = img.getpixel((450, 168 + 7 * 38))
        assert body == (45, 55, 70)
        cap = img.getpixel((585, 168 + 7 * 38))
        assert cap == (255, 153, 0)
        finished = img.getpixel((320, 160))
        assert finished == (233, 230, 220)


def test_split_matches_logged_comparison():
    assert figures.SPLIT == {
        "shards": 3,
        "lines_each": 220,
        "turns_each": 5,
        "whole_turns": 24,
        "whole_words": 0,
    }


def test_ladder_rungs_match_readme():
    rows = [(s, u, p) for s, u, p, _, _ in figures.LADDER]
    assert rows == [
        ("bedrock", "per token", "2 to 9 cents a job"),
        ("kiro cli", "per credit", "$0.24 to $0.48 a task"),
        ("ec2 · sagemaker ai", "per hour", "$63.296 to $72.795"),
        ("owned gpus", "hardware + power", "4+ cards for 626 gb"),
        ("hyperpod lora", "per training hour", "$524.09 · 32 b200"),
    ]
    assert [m for _, _, _, _, m in figures.LADDER] == [True, False, False, False, False]
    assert [n for _, _, _, n, _ in figures.LADDER] == [
        "measured runs",
        "kiro price list",
        "aws price list",
        "memory math",
        "sagemaker docs",
    ]


def test_budget_matches_measured_rows():
    assert figures.BUDGET == {
        "starve_cap": 256,
        "floor_cap": 1024,
        "starved": "7 of 8",
        "starve_eg": "8-way shard · 7 of 8 capped",
        "floor_eg": "8-way fleet · 4.3s wall",
    }


def test_rental_matches_readme_table():
    assert figures.RENTAL_ROWS == [
        ("sagemaker endpoint · per hour", 72.795, "$72.795"),
        ("ec2 p5e.48xlarge · per hour", 63.296, "$63.296"),
        ("2-hour smoke · sagemaker", 145.59, "$145.59"),
        ("2-hour smoke · ec2", 126.59, "$126.59"),
    ]


def test_goodbye_matches_transcript():
    assert [t for t, _, _ in figures.GOODBYE_TURNS] == [f"t{i}" for i in range(1, 10)]
    tools = [t for _, t, _ in figures.GOODBYE_TURNS]
    assert tools == [
        "read_file",
        "set_layout",
        "run_fit",
        "apply_fit",
        "run_tests + run_gate",
        "run_checks",
        "export_clip",
        "verify_clip",
        "finish",
    ]


def test_trays_match_memory_math():
    assert figures.TRAYS == [
        ("8-gpu h200 node · 1128 gb", 1128),
        ("8-gpu b200 node · 1432 gb", 1432),
    ]
    assert figures.WEIGHTS == [("mxfp4", 626), ("mxfp8", 1170), ("bf16", 2220)]


def test_meters_idle_free_two_read_zero():
    assert len(figures.METERS) == 5
    units = [unit for _, unit, _, _, _ in figures.METERS]
    assert units == ["per token", "per credit", "per hour", "owned hardware", "per training hour"]
    zeros = [setup for setup, _, _, _, idle_free in figures.METERS if idle_free]
    assert zeros == [(("bedrock",)), (("kiro cli",))]
    costs = [cost for _, _, _, cost, _ in figures.METERS]
    assert costs == [
        "$0.02-$0.09 a job",
        "$0.02 a credit",
        "$63.30-$72.80/hr",
        "sunk cost",
        "$524.09 an hour",
    ]


LEDGER_RUN = "ergo-agent-20261204"


def _ledger_rows():
    path = ROOT / "runs" / "ledger" / "tasks.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def test_jobs_match_ledger_rows():
    rows = _ledger_rows()
    assert len(figures.JOBS) == 13
    for name, turns, cost, done in figures.JOBS:
        run, task = (part.strip() for part in name.split("·"))
        cand = [
            row
            for row in rows
            if row["run"] in (f"{LEDGER_RUN}-{run}", f"{LEDGER_RUN}-{run}-{task}")
            and row["task"] == task
        ]
        assert len(cand) == 1, name
        row = cand[0]
        assert row["turns"] == turns, name
        assert round(row["estimated_cost_usd"], 4) == cost, name
        assert row["finished"] == done, name


FLAIRS = [
    "flair-start.svg",
    "flair-model.svg",
    "flair-jobs.svg",
    "flair-billing.svg",
    "flair-limits.svg",
    "flair-contributors.svg",
    "flair-reference.svg",
]


def test_flairs_parse_and_embedded():
    readme = (ROOT / "README.md").read_text()
    for stem in FLAIRS:
        path = ROOT / "assets" / "flair" / stem
        assert path.is_file(), stem
        doc = xml.dom.minidom.parse(str(path))
        assert doc.documentElement.getAttribute("viewBox") == "0 0 1076 48", stem
        assert f"assets/flair/{stem}" in readme, stem
