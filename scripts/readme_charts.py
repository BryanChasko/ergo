#!/usr/bin/env python3
"""readme_charts.py - designed charts and diagrams for the ergo README.

Every number comes from README.md's own logged rows and tables. Drawn
in code: no model pixels, no decoration. Each graphic carries an
insight headline, direct labels, and a source footnote in the image.

  python3 scripts/readme_charts.py [OUT_DIR]

Outputs (1200 px wide unless noted):
  hero-stats.png     typographic cover: 13 jobs, 187 turns, $0.90
  jobs-turns.png     turns and cost per job shape
  monthly-bill.png   projected monthly bills by team pattern
  rental-hourly.png  hourly rent and two-hour smoke totals
  fleet-split.png    who takes which job, who decides pass/fail
"""

import hashlib
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

GROUND = (56, 74, 99)
DEEP = (34, 50, 72)
PANEL = (72, 92, 122)
SLATE = (160, 176, 196)
BONE = (245, 239, 228)
MUTED = (172, 189, 208)
FAINT = (126, 146, 170)
AMBER = (255, 153, 0)
FONT_DIR = pathlib.Path("/usr/share/fonts/truetype/dejavu")
X0, X1 = 72, 1128


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


HEAD = font("DejaVuSans-Bold.ttf", 42)
SUB = font("DejaVuSans.ttf", 22)
LAB = font("DejaVuSans-Bold.ttf", 23)
VAL = font("DejaVuSans-Bold.ttf", 24)
NOTE = font("DejaVuSans.ttf", 19)
TICK = font("DejaVuSans.ttf", 19)
FOOT = font("DejaVuSans.ttf", 18)


def text(d, xy, s, fnt, fill=BONE, anchor="la"):
    d.text(xy, s, font=fnt, fill=fill, anchor=anchor)


def header(d, headline, sub, foot, foot_y=812):
    text(d, (X0, 52), headline, HEAD)
    text(d, (X0, 112), sub, SUB, fill=MUTED)
    d.line([(X0, 158), (X1, 158)], fill=(96, 116, 145), width=2)
    text(d, (X0, foot_y), foot, FOOT, fill=FAINT) if foot else None


def row_head(d, cy, name, value):
    text(d, (X0, cy - 44), name, LAB)
    text(d, (X1, cy - 44), value, VAL, anchor="ra")


def hero_stats(out):
    img = Image.new("RGB", (1600, 900), DEEP)
    d = ImageDraw.Draw(img)
    big = font("DejaVuSans-Bold.ttf", 96)
    stat_n = font("DejaVuSans-Bold.ttf", 64)
    stat_l = font("DejaVuSans.ttf", 24)
    text(
        d,
        (90, 96),
        "amazon ergo 1.0, measured on code jobs from our logs",
        font("DejaVuSans.ttf", 26),
        fill=MUTED,
    )
    d.line([(90, 152), (330, 152)], fill=AMBER, width=6)
    text(d, (88, 196), "13 jobs. 187 turns.", big)
    text(d, (88, 316), "$0.90 in model fees.", big)
    text(
        d,
        (90, 466),
        "small jobs finished in 7 to 17 turns for 2 to 9 cents each",
        font("DejaVuSans.ttf", 30),
        fill=MUTED,
    )
    text(
        d,
        (90, 514),
        "whole-file jobs stalled at 24 turns and wrote nothing",
        font("DejaVuSans.ttf", 30),
        fill=MUTED,
    )
    stats = [
        ("13", "logged jobs"),
        ("187", "turns total"),
        ("$0.90", "total model fees"),
        ("7 of 13", "jobs finished"),
    ]
    sx = 90
    for i, (n, label) in enumerate(stats):
        text(d, (sx, 648), n, stat_n)
        text(d, (sx, 730), label, stat_l, fill=MUTED)
        if i < len(stats) - 1:
            d.line([(sx + 300, 656), (sx + 300, 742)], fill=FAINT, width=2)
        sx += 360
    text(
        d,
        (90, 828),
        "every figure in this readme is drawn in code from the log rows beside it",
        NOTE,
        fill=FAINT,
    )
    img.save(out)
    return img


def jobs_turns(out):
    img = Image.new("RGB", (1200, 840), GROUND)
    d = ImageDraw.Draw(img)
    header(
        d,
        "chunking is the whole game",
        "turns per job shape. amber rows burned more money and delivered nothing.",
        "source: run logs in docs/bedrock-fleet-field-notes.md. "
        "total for the 13 fleet jobs: $0.9018.",
    )
    top, rowh, tmax = 216, 88, 24.0

    def x_for(t):
        return X0 + (X1 - X0) * t / tmax

    rows = [
        ("small docs job, out of box", 4, 5, SLATE, "$0.0076 to $0.0103"),
        ("small docs job, tailored", 6, 7, SLATE, "$0.0083 to $0.0095"),
        ("220-line shards, 3 agents", 5, 5, SLATE, "5 turns each, finished"),
        ("coding fleets, finished (7 jobs)", 7, 17, BONE, "$0.0195 to $0.0925 each"),
        ("coding fleets, stalled (6 jobs)", 14, 24, AMBER, "$0.038 to $0.1737, zero files"),
        ("whole readme, 1 agent", 24, 24, AMBER, "24 turns, zero words"),
    ]
    for i, (name, lo, hi, color, note) in enumerate(rows):
        cy = top + i * rowh
        row_head(d, cy, name, note)
        if lo == hi:
            cx = x_for(lo)
            d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=color)
        else:
            d.rounded_rectangle([x_for(lo), cy - 13, x_for(hi), cy + 13], radius=13, fill=color)
    axis_y = top + len(rows) * rowh - 4
    d.line([(X0, axis_y), (X1, axis_y)], fill=FAINT, width=2)
    for t in (0, 5, 10, 15, 20, 24):
        cx = x_for(t)
        d.line([(cx, axis_y), (cx, axis_y + 9)], fill=FAINT, width=2)
        text(d, (cx, axis_y + 16), str(t), TICK, fill=MUTED, anchor="ma")
    img.save(out)
    return img


def bar_chart(rows, vmax, fmt, out, headline, sub, foot):
    img = Image.new("RGB", (1200, 700), GROUND)
    d = ImageDraw.Draw(img)
    header(d, headline, sub, foot, foot_y=648)
    top, rowh = 228, 128
    for i, (name, val, color) in enumerate(rows):
        cy = top + i * rowh
        row_head(d, cy, name, fmt(val))
        w = (X1 - X0) * val / vmax
        d.rounded_rectangle([X0, cy - 16, X0 + max(w, 10), cy + 16], radius=10, fill=color)
    img.save(out)
    return img


def monthly_bill(out):
    rows = [
        ("light, 20 jobs a day", 5.32, SLATE),
        ("active, 60 jobs a day", 42.11, SLATE),
        ("heavy agent fleet, 150 a day", 268.62, BONE),
        ("stress fleet, 300 a day", 1052.70, BONE),
    ]
    return bar_chart(
        rows,
        1052.70,
        lambda v: f"${v:,.2f}",
        out,
        "idle bills $0. thinking tokens bill.",
        "projected monthly bill at us prices. 22 workdays, repeated "
        "reading, thinking counted as output.",
        "projections from the token rates above. global prices run about 9% lower. not invoices.",
    )


def rental_hourly(out):
    rows = [
        ("sagemaker endpoint, ml.p5en.48xlarge, per hour", 72.795, BONE),
        ("ec2 p5e.48xlarge, 8x h200, per hour", 63.296, SLATE),
        ("two-hour smoke, sagemaker", 145.59, AMBER),
        ("two-hour smoke, ec2", 126.59, AMBER),
    ]
    return bar_chart(
        rows,
        145.59,
        lambda v: f"${v:,.2f}",
        out,
        "renting bills by the hour, idle included.",
        "us-west-2 on-demand rates. storage, transfer, and token fees extra.",
        "planning math from price lists. zero completed self-hosted runs on record.",
    )


def arrow(d, start, end, color=BONE, width=4):
    d.line([start, end], fill=color, width=width)
    ex, ey = end
    sx, sy = start
    if abs(ex - sx) >= abs(ey - sy):
        sgn = 1 if ex > sx else -1
        d.polygon([(ex, ey), (ex - 18 * sgn, ey - 10), (ex - 18 * sgn, ey + 10)], fill=color)
    else:
        sgn = 1 if ey > sy else -1
        d.polygon([(ex, ey), (ex - 10, ey - 18 * sgn), (ex + 10, ey - 18 * sgn)], fill=color)


def box(d, rect, title, lines, accent=None):
    d.rounded_rectangle(rect, radius=18, fill=PANEL, outline=accent or (130, 152, 178), width=3)
    x0, y0, x1, y1 = rect
    text(d, ((x0 + x1) // 2, y0 + 30), title, font("DejaVuSans-Bold.ttf", 27), anchor="ma")
    for i, line in enumerate(lines):
        text(d, ((x0 + x1) // 2, y0 + 82 + i * 34), line, NOTE, fill=MUTED, anchor="ma")


def fleet_split(out):
    img = Image.new("RGB", (1200, 840), GROUND)
    d = ImageDraw.Draw(img)
    header(
        d,
        "one fleet, split by sense",
        "ergo takes text jobs. nova takes picture jobs. tests decide pass or fail.",
        "hybrid fleet shape from the run logs above. one shared budget caps total fleet spend.",
    )
    banner = [X0, 196, X1, 262]
    d.rounded_rectangle(banner, radius=14, outline=AMBER, width=3)
    text(
        d,
        ((X0 + X1) // 2, 214),
        "one shared budget caps total fleet spend",
        font("DejaVuSans-Bold.ttf", 25),
        fill=AMBER,
        anchor="ma",
    )
    ergo = [X0, 312, 430, 482]
    nova = [X0, 532, 430, 702]
    box(d, ergo, "amazon ergo 1.0", ["code, tests, docs, plans", "one bounded text job each"])
    box(
        d, nova, "nova on bedrock", ["pictures, poses, layouts", "screenshots and composite sheets"]
    )
    cx, cy = 655, 507
    d.polygon(
        [(cx, cy - 118), (cx + 140, cy), (cx, cy + 118), (cx - 140, cy)],
        fill=PANEL,
        outline=BONE,
        width=3,
    )
    text(d, (cx, cy - 34), "verifier tests", font("DejaVuSans-Bold.ttf", 25), anchor="ma")
    text(d, (cx, cy + 6), "pass / fail", NOTE, fill=MUTED, anchor="ma")
    merge = [828, 407, X1, 607]
    box(d, merge, "humans approve", ["every merge", "agent summaries count zero"])
    arrow(d, (430, 397), (518, 482))
    arrow(d, (430, 617), (518, 532))
    arrow(d, (788, 507), (820, 507))
    img.save(out)
    return img


FIGURES = {
    "hero-stats.png": hero_stats,
    "jobs-turns.png": jobs_turns,
    "monthly-bill.png": monthly_bill,
    "rental-hourly.png": rental_hourly,
    "fleet-split.png": fleet_split,
}


def main(argv):
    out_dir = pathlib.Path(argv[1]) if len(argv) > 1 else pathlib.Path("assets/charts")
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, fn in FIGURES.items():
        fn(out_dir / name)
        digest = hashlib.sha256((out_dir / name).read_bytes()).hexdigest()[:12]
        print(f"wrote {out_dir / name} sha256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
