#!/usr/bin/env python3
"""readme_charts.py - designed graphics for the ergo README.

Style follows the bench figure set: chalkboard charts for numbers
(Cabin Sketch on dark board, the lamp-room costs language) and a
blueprint diagram for the fleet split (the kit-menu language). Every
number comes from README.md's own logged rows and tables. Every cost
states how it was hosted. No sentences in the graphics: fragments only.

  python3 scripts/readme_charts.py [OUT_DIR]

Outputs:
  jobs-turns.png     chalkboard: turns and cost per job shape, on bedrock
  monthly-bill.png   chalkboard: projected bills, hosted on bedrock
  rental-hourly.png  chalkboard: self-hosted rental rates and smokes
  fleet-split.png    blueprint: who takes which job, who decides
"""

import hashlib
import pathlib
import random
import sys

from PIL import Image, ImageDraw, ImageFont

BOARD = (30, 37, 40)
WOOD = (96, 74, 50)
CHALK = (242, 240, 232)
CHALK_DIM = (168, 182, 190)
CHALK_FAINT = (118, 132, 140)
AMBER_CHALK = (255, 176, 66)
BLUE = (20, 38, 62)
BLUE_GRID = (38, 62, 92)
BLUE_FILL = (26, 48, 74)
BLUE_INK = (140, 175, 205)
AMBER = (255, 153, 0)
X0, X1 = 84, 1116

CHALK_DIR = pathlib.Path.home() / ".local/share/fonts/chalk"
DEJAVU = pathlib.Path("/usr/share/fonts/truetype/dejavu")


def cfont(size):
    return ImageFont.truetype(str(CHALK_DIR / "CabinSketch-Bold.ttf"), size)


def creg(size):
    return ImageFont.truetype(str(CHALK_DIR / "CabinSketch-Regular.ttf"), size)


def mfont(size):
    return ImageFont.truetype(str(DEJAVU / "DejaVuSansMono-Bold.ttf"), size)


def mreg(size):
    return ImageFont.truetype(str(DEJAVU / "DejaVuSansMono.ttf"), size)


def board_canvas(w, h, seed):
    img = Image.new("RGB", (w, h), BOARD)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(seed)
    for _ in range(2600):
        x, y = rng.randrange(w), rng.randrange(h)
        v = rng.randrange(18)
        d.point((x, y), fill=(52 + v, 60 + v, 60 + v, 90))
    for _ in range(26):
        x = rng.randrange(w)
        y = rng.randrange(h)
        ln = rng.randrange(60, 240)
        d.line(
            [(x, y), (x + ln, y + rng.randrange(-4, 5))],
            fill=(235, 238, 230, 10),
            width=rng.randrange(2, 6),
        )
    d.rectangle([0, 0, w - 1, h - 1], outline=WOOD, width=22)
    d.rectangle([22, 22, w - 23, h - 23], outline=(210, 205, 190), width=2)
    return img, d


def chalk_header(d, headline, sub, foot, w, foot_y):
    d.text((X0, 48), headline, font=cfont(50), fill=CHALK, anchor="la")
    d.text((X0, 118), sub, font=creg(26), fill=CHALK_DIM, anchor="la")
    d.text((X0, foot_y), foot, font=creg(22), fill=CHALK_FAINT, anchor="la")


def chalk_row(d, cy, name, value, color=CHALK):
    d.text((X0, cy - 46), name, font=cfont(28), fill=CHALK, anchor="la")
    d.text((X1, cy - 46), value, font=cfont(30), fill=color, anchor="ra")


def chalk_bar(d, x_lo, x_hi, cy, color):
    d.rounded_rectangle([x_lo, cy - 13, x_hi, cy + 13], radius=12, fill=color)
    d.rounded_rectangle(
        [x_lo + 3, cy - 10, x_hi - 3, cy + 10], radius=9, outline=(255, 255, 255, 70), width=2
    )


def jobs_turns(out):
    img, d = board_canvas(1200, 840, seed=11)
    chalk_header(
        d,
        "chunking is the whole game",
        "turns per job shape · hosted on bedrock",
        "amber rows paid more · delivered nothing · run logs in docs/bedrock-fleet-field-notes.md",
        1200,
        784,
    )
    top, rowh, tmax = 222, 86, 24.0

    def x_for(t):
        return X0 + (X1 - X0) * t / tmax

    rows = [
        ("small docs job, out of box", 4, 5, (170, 190, 210), "$0.0076 to $0.0103"),
        ("small docs job, tailored", 6, 7, (170, 190, 210), "$0.0083 to $0.0095"),
        ("220-line shards, 3 agents", 5, 5, (170, 190, 210), "5 turns each · finished"),
        ("coding fleets, finished (7 jobs)", 7, 17, CHALK, "$0.0195 to $0.0925 each"),
        ("coding fleets, stalled (6 jobs)", 14, 24, AMBER_CHALK, "$0.038 to $0.1737 · zero files"),
        ("whole readme, 1 agent", 24, 24, AMBER_CHALK, "24 turns · zero words"),
    ]
    for i, (name, lo, hi, color, note) in enumerate(rows):
        cy = top + i * rowh
        chalk_row(d, cy, name, note, color=AMBER_CHALK if color == AMBER_CHALK else CHALK)
        if lo == hi:
            cx = x_for(lo)
            d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=color)
        else:
            chalk_bar(d, x_for(lo), x_for(hi), cy, color)
    axis_y = top + len(rows) * rowh - 2
    d.line([(X0, axis_y), (X1, axis_y)], fill=CHALK_FAINT, width=2)
    for t in (0, 5, 10, 15, 20, 24):
        cx = x_for(t)
        d.line([(cx, axis_y), (cx, axis_y + 9)], fill=CHALK_FAINT, width=2)
        d.text((cx, axis_y + 15), str(t), font=creg(22), fill=CHALK_DIM, anchor="ma")
    img.save(out)
    return img


def bar_chart(rows, vmax, fmt, out, headline, sub, foot, seed):
    img, d = board_canvas(1200, 700, seed=seed)
    chalk_header(d, headline, sub, foot, 1200, 644)
    top, rowh = 216, 112
    for i, (name, val, color) in enumerate(rows):
        cy = top + i * rowh
        chalk_row(d, cy, name, fmt(val))
        w = (X1 - X0) * val / vmax
        chalk_bar(d, X0, X0 + max(w, 12), cy, color)
    img.save(out)
    return img


def monthly_bill(out):
    rows = [
        ("light, 20 jobs a day", 5.32, (170, 190, 210)),
        ("active, 60 jobs a day", 42.11, (170, 190, 210)),
        ("heavy agent fleet, 150 a day", 268.62, CHALK),
        ("stress fleet, 300 a day", 1052.70, CHALK),
    ]
    return bar_chart(
        rows,
        1052.70,
        lambda v: f"${v:,.2f}",
        out,
        "idle bills $0 · thinking tokens bill",
        "hosted on bedrock · token fees only · 22 workdays",
        "projections from the token rates above · global prices about 9% lower · not invoices",
        seed=23,
    )


def rental_hourly(out):
    rows = [
        ("sagemaker endpoint, ml.p5en.48xlarge, per hour", 72.795, CHALK),
        ("ec2 p5e.48xlarge, 8x h200, per hour", 63.296, (170, 190, 210)),
        ("two-hour smoke, sagemaker", 145.59, AMBER_CHALK),
        ("two-hour smoke, ec2", 126.59, AMBER_CHALK),
    ]
    return bar_chart(
        rows,
        145.59,
        lambda v: f"${v:,.2f}",
        out,
        "renting bills by the hour · idle included",
        "self-hosted path · us-west-2 on-demand rates",
        "planning math from price lists · zero completed self-hosted runs on record",
        seed=37,
    )


def arrow(d, start, end, color=CHALK, width=4):
    d.line([start, end], fill=color, width=width)
    ex, ey = end
    sx, sy = start
    if abs(ex - sx) >= abs(ey - sy):
        sgn = 1 if ex > sx else -1
        d.polygon([(ex, ey), (ex - 18 * sgn, ey - 10), (ex - 18 * sgn, ey + 10)], fill=color)
    else:
        sgn = 1 if ey > sy else -1
        d.polygon([(ex, ey), (ex - 10, ey - 18 * sgn), (ex + 10, ey - 18 * sgn)], fill=color)


def wire_box(d, rect, title, lines, accent=None):
    x0, y0, x1, y1 = rect
    col = accent or CHALK
    d.rounded_rectangle(rect, radius=14, fill=BLUE_FILL, outline=col, width=3)
    for cx, cy, dx, dy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(cx, cy - 14 * dy), (cx, cy)], fill=col, width=3)
        d.line([(cx - 14 * dx, cy), (cx, cy)], fill=col, width=3)
    d.text(((x0 + x1) // 2, y0 + 26), title, font=mfont(26), fill=CHALK, anchor="ma")
    for i, line in enumerate(lines):
        d.text(((x0 + x1) // 2, y0 + 78 + i * 34), line, font=mreg(20), fill=BLUE_INK, anchor="ma")


def fleet_split(out):
    img = Image.new("RGB", (1200, 840), BLUE)
    d = ImageDraw.Draw(img)
    for gx in range(0, 1200, 48):
        d.line([(gx, 0), (gx, 840)], fill=BLUE_GRID, width=1)
    for gy in range(0, 840, 48):
        d.line([(0, gy), (1200, gy)], fill=BLUE_GRID, width=1)
    d.text((X0, 52), "one fleet · split by sense", font=mfont(40), fill=CHALK, anchor="la")
    d.text(
        (X0, 116),
        "ergo takes text jobs · nova takes picture jobs · tests decide",
        font=mreg(22),
        fill=BLUE_INK,
        anchor="la",
    )
    d.line([(X0, 160), (X1, 160)], fill=BLUE_INK, width=2)
    banner = [X0, 192, X1, 256]
    d.rounded_rectangle(banner, radius=12, outline=AMBER, width=3)
    d.text(
        ((X0 + X1) // 2, 210),
        "one shared budget caps total fleet spend",
        font=mfont(25),
        fill=AMBER,
        anchor="ma",
    )
    wire_box(
        d,
        [X0, 312, 430, 482],
        "amazon ergo 1.0",
        ["code · tests · docs · plans", "one bounded text job each"],
    )
    wire_box(
        d,
        [X0, 532, X0 + 358, 702],
        "nova on bedrock",
        ["pictures · poses · layouts", "screenshots · sheets"],
    )
    cx, cy = 655, 507
    d.polygon(
        [(cx, cy - 118), (cx + 128, cy), (cx, cy + 118), (cx - 128, cy)],
        fill=BLUE_FILL,
        outline=CHALK,
        width=3,
    )
    d.text((cx, cy - 36), "verifier tests", font=mfont(21), fill=CHALK, anchor="ma")
    d.text((cx, cy + 4), "pass / fail", font=mreg(20), fill=BLUE_INK, anchor="ma")
    wire_box(d, [828, 407, X1, 607], "humans approve", ["every merge", "summaries count zero"])
    arrow(d, (442, 397), (518, 482))
    arrow(d, (442, 617), (518, 532))
    arrow(d, (788, 507), (820, 507))
    d.text(
        (X0, 764),
        "hybrid fleet shape from the run logs above · hosted on bedrock and nova",
        font=mreg(19),
        fill=BLUE_INK,
        anchor="la",
    )
    img.save(out)
    return img


FIGURES = {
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
