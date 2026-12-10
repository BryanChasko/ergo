#!/usr/bin/env python3
"""readme_charts.py - code-drawn charts for the ergo README.

Every number comes from README.md's own logged rows and tables. No
model pixels, no decoration. Deterministic: same inputs, same bytes.

  python3 scripts/readme_charts.py [OUT_DIR]

Writes jobs-turns.png, monthly-bill.png, and rental-hourly.png
(slate ground #425b78, bone type, amber for stalled or smoke rows).
"""

import hashlib
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

GROUND = (66, 91, 120)
BONE = (245, 239, 228)
SLATE = (160, 176, 196)
AMBER = (255, 153, 0)
FONT_DIR = pathlib.Path("/usr/share/fonts/truetype/dejavu")
X0, X1 = 70, 930


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


LAB = font("DejaVuSans-Bold.ttf", 21)
NOTE = font("DejaVuSans.ttf", 19)
TICK = font("DejaVuSans.ttf", 18)


def row_head(d, cy, name, value):
    d.text((X0, cy - 42), name, font=LAB, fill=BONE, anchor="la")
    d.text((X1, cy - 42), value, font=LAB, fill=BONE, anchor="ra")


def jobs_turns(out):
    img = Image.new("RGB", (1000, 664), GROUND)
    d = ImageDraw.Draw(img)
    top, rowh, tmax = 88, 84, 24.0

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
            d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=color)
        else:
            d.rounded_rectangle([x_for(lo), cy - 12, x_for(hi), cy + 12], radius=12, fill=color)
    axis_y = top + len(rows) * rowh - 6
    d.line([(X0, axis_y), (X1, axis_y)], fill=SLATE, width=2)
    for t in (0, 5, 10, 15, 20, 24):
        cx = x_for(t)
        d.line([(cx, axis_y), (cx, axis_y + 8)], fill=SLATE, width=2)
        d.text((cx, axis_y + 14), str(t), font=TICK, fill=BONE, anchor="ma")
    d.text((X1, axis_y + 40), "turns", font=TICK, fill=BONE, anchor="ra")
    img.save(out)
    return img


def bar_chart(rows, vmax, fmt, out):
    img = Image.new("RGB", (1000, 620), GROUND)
    d = ImageDraw.Draw(img)
    top, rowh = 104, 110
    for i, (name, val, color) in enumerate(rows):
        cy = top + i * rowh
        row_head(d, cy, name, fmt(val))
        w = (X1 - X0) * val / vmax
        d.rounded_rectangle([X0, cy - 14, X0 + w, cy + 14], radius=8, fill=color)
    img.save(out)
    return img


def monthly_bill(out):
    rows = [
        ("light, 20 jobs a day", 5.32, SLATE),
        ("active, 60 jobs a day", 42.11, SLATE),
        ("heavy agent fleet, 150 a day", 268.62, BONE),
        ("stress fleet, 300 a day", 1052.70, AMBER),
    ]
    return bar_chart(rows, 1052.70, lambda v: f"${v:,.2f}", out)


def rental_hourly(out):
    rows = [
        ("sagemaker endpoint, ml.p5en.48xlarge, per hour", 72.795, BONE),
        ("ec2 p5e.48xlarge, 8x h200, per hour", 63.296, SLATE),
        ("two-hour smoke, sagemaker", 145.59, AMBER),
        ("two-hour smoke, ec2", 126.59, AMBER),
    ]
    return bar_chart(rows, 145.59, lambda v: f"${v:,.2f}", out)


FIGURES = {
    "jobs-turns.png": jobs_turns,
    "monthly-bill.png": monthly_bill,
    "rental-hourly.png": rental_hourly,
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
