#!/usr/bin/env python3
"""ergo_figures.py - code-drawn figures for the ergo README.

Flat-slate figure set: deep slate ground, bone shapes, amber #ff9900
only for the measured signal. Fragments only, no sentences. Every cost
states its hosting path. Numbers come from the committed ledger rows
under runs/ledger/ and the README fit table; nothing is invented.

  python3 scripts/ergo_figures.py [OUT_DIR]

Outputs (1076x743 unless noted):
  ergo-split-1076x496.png        3 shards at 5 turns vs whole readme at 24
  ergo-billing-ladder-1076x743.png cents per use to dollars per hour
  ergo-maxtokens-budget-1076x743.png 256 chokes, 1024 clears, to scale
  ergo-moe-1076x743.png          one token, router, 8 of 256 lit + 1 shared
  ergo-agent-loop-1076x743.png   harness and model, three passes, turn counter
  ergo-goodbye-strip-1076x743.png
                                 goodbye job, 9 frames, typed tools, wave glyph
  ergo-jobs-1076x743.png         13 jobs, turns per bar, cost at each bar end
  ergo-five-meters-1076x743.png  five billing meters, idle-free two read zero
  ergo-weight-trays-1076x743.png three weight blocks, two gpu trays, fit
  rental-hourly.png (1200x700)   restaged self-hosted rental rates and smokes
"""

import hashlib
import math
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

GROUND = (23, 29, 37)
PANEL = (33, 42, 54)
PANEL_LINE = (58, 70, 86)
DARK_BLOCK = (45, 55, 70)
BONE = (233, 230, 220)
DIM = (148, 158, 170)
FAINT = (102, 112, 126)
AMBER = (255, 153, 0)

W6, H6 = 1076, 743
W_HERO, H_HERO = 1076, 496
X0, X1 = 64, 1012

DEJAVU = pathlib.Path("/usr/share/fonts/truetype/dejavu")


def bold(size):
    return ImageFont.truetype(str(DEJAVU / "DejaVuSans-Bold.ttf"), size)


def reg(size):
    return ImageFont.truetype(str(DEJAVU / "DejaVuSans.ttf"), size)


def mbold(size):
    return ImageFont.truetype(str(DEJAVU / "DejaVuSansMono-Bold.ttf"), size)


def mreg(size):
    return ImageFont.truetype(str(DEJAVU / "DejaVuSansMono.ttf"), size)


def canvas(w, h):
    img = Image.new("RGB", (w, h), GROUND)
    return img, ImageDraw.Draw(img)


def header(d, headline, sub, x0=X0):
    d.text((x0, 40), headline, font=bold(38), fill=BONE, anchor="la")
    d.text((x0, 96), sub, font=reg(23), fill=DIM, anchor="la")
    x1 = X1 if x0 == X0 else 1116
    d.line([(x0, 140), (x1, 140)], fill=PANEL_LINE, width=2)


def foot(d, text, y, x0=X0, amber_span=None):
    if amber_span is None:
        d.text((x0, y), text, font=reg(19), fill=FAINT, anchor="la")
        return
    before, span, after = amber_span
    d.text((x0, y), before, font=reg(19), fill=FAINT, anchor="la")
    bx = x0 + int(d.textlength(before, font=reg(19)))
    d.text((bx, y), span, font=mbold(19), fill=AMBER, anchor="la")
    sx = bx + int(d.textlength(span, font=mbold(19)))
    d.text((sx, y), after, font=reg(19), fill=FAINT, anchor="la")


def arrow(d, start, end, color=BONE, width=4, head=14):
    d.line([start, end], fill=color, width=width)
    ex, ey = end
    sx, sy = start
    if abs(ex - sx) >= abs(ey - sy):
        sgn = 1 if ex > sx else -1
        d.polygon(
            [(ex, ey), (ex - head * sgn, ey - head // 2), (ex - head * sgn, ey + head // 2)],
            fill=color,
        )
    else:
        sgn = 1 if ey > sy else -1
        d.polygon(
            [(ex, ey), (ex - head // 2, ey - head * sgn), (ex + head // 2, ey - head * sgn)],
            fill=color,
        )


def path_arrow(d, points, color=BONE, width=4, head=16):
    d.line(points, fill=color, width=width, joint="curve")
    (sx, sy), (ex, ey) = points[-2], points[-1]
    ang = math.atan2(ey - sy, ex - sx)
    tip = (ex, ey)
    left = (ex - head * math.cos(ang - 0.42), ey - head * math.sin(ang - 0.42))
    right = (ex - head * math.cos(ang + 0.42), ey - head * math.sin(ang + 0.42))
    d.polygon([tip, left, right], fill=color)


def box(d, rect, title, lines, title_font=None, line_font=None, title_fill=BONE):
    x0, y0, x1, y1 = rect
    d.rounded_rectangle(rect, radius=10, fill=PANEL, outline=PANEL_LINE, width=2)
    d.text(
        ((x0 + x1) // 2, y0 + 12), title, font=title_font or bold(24), fill=title_fill, anchor="ma"
    )
    for i, line in enumerate(lines):
        d.text(
            ((x0 + x1) // 2, y0 + 52 + i * 30),
            line,
            font=line_font or reg(20),
            fill=DIM,
            anchor="ma",
        )


def moe(out):
    img, d = canvas(W6, H6)
    header(d, "8 of 256 fire per token", "mixture of experts · all 1.1t params in memory")
    foot(d, "55b active per token · 1.1t resident · nothing billed here", 686)
    box(d, [X0, 210, 300, 330], "one token", ["word piece in"], title_font=bold(26))
    arrow(d, (312, 270), (372, 270))
    box(d, [384, 210, 540, 330], "router", ["picks 8"], title_font=bold(26))
    arrow(d, (546, 270), (596, 270))
    gx, gy, step, cell = 620, 168, 24, 20
    lit = {(1, 3), (2, 11), (4, 6), (6, 13), (9, 2), (10, 9), (12, 5), (14, 14)}
    shared = (7, 7)
    for r in range(16):
        for c in range(16):
            x, y = gx + c * step, gy + r * step
            if (r, c) == shared:
                d.rectangle([x, y, x + cell, y + cell], fill=BONE)
                d.rectangle([x + 6, y + 6, x + cell - 6, y + cell - 6], fill=GROUND)
            elif (r, c) in lit:
                d.rectangle([x, y, x + cell, y + cell], fill=BONE)
            else:
                d.rectangle([x, y, x + cell, y + cell], fill=DARK_BLOCK, outline=PANEL_LINE)
    d.text((gx, gy + 16 * step + 14), "256 blocks · 16 x 16", font=reg(20), fill=DIM, anchor="la")
    legend = [
        ("8 lit · routed per token", BONE, False),
        ("1 ringed · shared · always on", BONE, True),
        ("247 dark · resident in memory", DARK_BLOCK, False),
    ]
    for i, (text, fill, ring) in enumerate(legend):
        y = 420 + i * 60
        d.rectangle([X0, y, X0 + 28, y + 28], fill=fill, outline=PANEL_LINE)
        if ring:
            d.rectangle([X0 + 9, y + 9, X0 + 19, y + 19], fill=GROUND)
        d.text((X0 + 44, y - 2), text, font=reg(22), fill=BONE, anchor="la")
    d.text((X0, 620), "each token · far less compute", font=reg(20), fill=FAINT, anchor="la")
    img.save(out)
    return img


def agent_loop(out):
    img, d = canvas(W6, H6)
    header(d, "three passes per turn", "agent loop · one worktree per job")
    foot(d, "a turn ends at finish · or the turn cap", 686)
    box(
        d,
        [X0, 330, 264, 470],
        "harness",
        ["runs tools", "in worktree"],
        title_font=bold(26),
    )
    box(
        d,
        [560, 330, 760, 470],
        "model",
        ["replies with", "tool calls"],
        title_font=bold(26),
    )
    path_arrow(d, [(276, 348), (412, 236), (548, 348)])
    d.text((412, 206), "task + tools", font=mbold(21), fill=BONE, anchor="ma")
    arrow(d, (548, 400), (276, 400))
    d.text((412, 414), "tool call", font=mbold(21), fill=BONE, anchor="ma")
    path_arrow(d, [(276, 452), (412, 564), (548, 452)])
    d.text((412, 576), "tool output", font=mbold(21), fill=BONE, anchor="ma")
    d.rounded_rectangle([830, 230, X1, 560], radius=10, fill=PANEL, outline=PANEL_LINE, width=2)
    d.text((921, 242), "turn", font=bold(26), fill=BONE, anchor="ma")
    d.text((921, 292), "n + 1", font=mbold(40), fill=BONE, anchor="ma")
    d.text((921, 362), "each round", font=reg(20), fill=DIM, anchor="ma")
    d.line([(862, 408), (980, 408)], fill=PANEL_LINE, width=2)
    d.text((921, 424), "finish", font=reg(20), fill=DIM, anchor="ma")
    d.text((921, 452), "or cap", font=reg(20), fill=DIM, anchor="ma")
    img.save(out)
    return img


GOODBYE_FRAMES = [
    ("t1", "read_file", "timing"),
    ("t2", "set_layout", "saved"),
    ("t3", "run_fit", "path"),
    ("t4", "apply_fit", "keyframes"),
    ("t5", "run_tests", "passed"),
    ("t6", "run_checks", "passed"),
    ("t7", "export_clip", "exported"),
    ("t8", "verify_clip", "verified"),
    ("t9", "finish", "done"),
]


def goodbye_strip(out):
    img, d = canvas(W6, H6)
    header(d, "goodbye in 9 turns", "typed tools · one-word results")
    foot(
        d,
        "",
        686,
        amber_span=(
            "hosted on bedrock · ",
            "$0.022",
            " model fees · runs/ergo-agent-20261204-r5/goodbye",
        ),
    )
    cw, ch, gap = 304, 148, 18
    for i, (turn, tool, result) in enumerate(GOODBYE_FRAMES):
        x = X0 + (i % 3) * (cw + gap)
        y = 168 + (i // 3) * (ch + gap)
        d.rounded_rectangle(
            [x, y, x + cw, y + ch], radius=10, fill=PANEL, outline=PANEL_LINE, width=2
        )
        d.text((x + 16, y + 8), turn, font=mreg(18), fill=FAINT, anchor="la")
        d.text((x + cw // 2, y + 32), tool, font=mbold(21), fill=BONE, anchor="ma")
        if turn == "t9":
            d.text((x + cw // 2, y + 62), "~ ~ ~", font=bold(34), fill=DIM, anchor="ma")
        d.text((x + cw // 2, y + 104), result, font=reg(21), fill=DIM, anchor="ma")
    d.text((X0, 652), "t5 also ran run_gate · 171 passed", font=reg(17), fill=FAINT, anchor="la")
    img.save(out)
    return img


JOBS = [
    ("r6 · hello", 7, 0.0215, True),
    ("r10 · question", 8, 0.0195, True),
    ("r5 · goodbye", 9, 0.0221, True),
    ("r5 · no", 9, 0.0245, True),
    ("r5 · yes", 9, 0.0242, True),
    ("r4 · friend", 16, 0.0336, True),
    ("r5 · thank-you", 17, 0.0925, True),
    ("r14 · friend", 14, 0.0380, False),
    ("r8 · question", 14, 0.0757, False),
    ("r5 · question", 20, 0.1047, False),
    ("r15 · friend", 20, 0.1400, False),
    ("r4 · hello", 20, 0.1737, False),
    ("r11 · friend", 24, 0.1318, False),
]


SPLIT = {"shards": 3, "lines_each": 220, "turns_each": 5, "whole_turns": 24, "whole_words": 0}


def split_unsplit(out):
    img, d = canvas(W_HERO, H_HERO)
    header(d, "split finishes · unsplit stalls", "docs fleet · one logged comparison")
    foot(d, "hosted on bedrock · field notes · 6 runs", 452)
    d.line([(538, 160), (538, 424)], fill=PANEL_LINE, width=2)
    d.text((292, 168), "3 shards · 220 lines each", font=bold(22), fill=BONE, anchor="ma")
    for i in range(3):
        x = 70 + i * 148
        d.rounded_rectangle([x, 210, x + 128, 300], radius=8, fill=BONE)
        d.text((x + 64, 226), str(i + 1), font=bold(44), fill=GROUND, anchor="ma")
        d.text((x + 64, 306), "5 turns", font=mreg(18), fill=DIM, anchor="ma")
    d.rounded_rectangle([150, 352, 434, 400], radius=8, outline=BONE, width=3)
    d.text((292, 360), "3 finished files", font=bold(22), fill=BONE, anchor="ma")
    d.text((784, 168), "1 whole readme", font=bold(22), fill=BONE, anchor="ma")
    d.rounded_rectangle([640, 210, 928, 300], radius=8, fill=DARK_BLOCK, outline=AMBER, width=3)
    d.text((784, 240), "readme", font=mbold(24), fill=DIM, anchor="ma")
    path_arrow(
        d, [(928, 255), (962, 255), (962, 330), (648, 330), (648, 300)], color=AMBER, width=5
    )
    d.text((784, 340), "24 turns", font=mbold(30), fill=AMBER, anchor="ma")
    d.rounded_rectangle([700, 382, 868, 414], radius=6, outline=PANEL_LINE, width=2)
    d.text((784, 386), "0 words out", font=reg(17), fill=FAINT, anchor="ma")
    img.save(out)
    return img


LADDER = [
    ("bedrock", "per token", "2 to 9 cents a job", "measured runs", True),
    ("kiro cli", "per credit", "$0.24 to $0.48 a task", "kiro price list", False),
    ("ec2 · sagemaker ai", "per hour", "$63.296 to $72.795", "aws price list", False),
    ("owned gpus", "hardware + power", "4+ cards for 626 gb", "memory math", False),
    ("hyperpod lora", "per training hour", "$524.09 · 32 b200", "sagemaker docs", False),
]


def billing_ladder(out):
    img, d = canvas(W6, H6)
    header(d, "cents per use · us dollars per hour", "five setups · two billing worlds")
    foot(d, "no shared axis · sources: runs, aws and kiro price lists, sagemaker docs", 692)
    rows = [180, 268, 404, 506, 598]
    steps = [0, 36, 90, 126, 162]
    for (setup, unit, price, note, measured), y, step in zip(LADDER, rows, steps, strict=True):
        x = X0 + step
        color = AMBER if measured else BONE
        d.rounded_rectangle([x, y, X1, y + 64], radius=8, fill=PANEL, outline=PANEL_LINE, width=2)
        d.text((x + 16, y + 8), setup, font=bold(22), fill=BONE, anchor="la")
        d.text((X1 - 16, y + 8), price, font=mbold(21), fill=color, anchor="ra")
        d.text((x + 16, y + 38), f"{unit} · {note}", font=reg(17), fill=DIM, anchor="la")
    d.line([(X0, 368), (X1, 368)], fill=PANEL_LINE, width=2)
    d.text((X1, 342), "per use above · per hour below", font=reg(17), fill=FAINT, anchor="ra")
    d.text(
        (X0 + 90, 474),
        "weights 626 gb to 2.22 tb",
        font=mreg(16),
        fill=FAINT,
        anchor="la",
    )
    img.save(out)
    return img


BUDGET = {
    "starve_cap": 256,
    "floor_cap": 1024,
    "starved": "7 of 8",
    "starve_eg": "8-way shard · 7 of 8 capped",
    "floor_eg": "8-way fleet · 4.3s wall",
}


def maxtokens_budget(out):
    img, d = canvas(W6, H6)
    header(d, "256 chokes · 1024 clears", "reasoning counts against the cap")
    foot(d, "caps exact to scale · fills illustrative · outcomes measured", 692)
    d.text((460, 380), "caps to scale 1 to 4", font=mreg(18), fill=FAINT, anchor="ma")
    d.rectangle([180, 510, 300, 630], outline=BONE, width=3)
    d.rectangle([183, 513, 297, 627], fill=DARK_BLOCK)
    d.text((240, 520), "maxTokens", font=mreg(15), fill=FAINT, anchor="ma")
    d.text((240, 536), "256", font=mbold(26), fill=BONE, anchor="ma")
    for tx in (210, 240, 270):
        d.line([(tx, 496), (tx, 508)], fill=AMBER, width=4)
    d.text((240, 644), "reasoning fills it · no room left", font=mbold(17), fill=AMBER, anchor="ma")
    d.text((240, 666), "eg 8-way shard · 7 of 8 capped", font=mreg(15), fill=DIM, anchor="ma")
    d.rectangle([620, 150, 740, 630], outline=BONE, width=3)
    d.rectangle([623, 320, 737, 627], fill=DARK_BLOCK)
    d.text((680, 268), "maxTokens", font=mreg(15), fill=FAINT, anchor="ma")
    d.text((680, 284), "1024", font=mbold(26), fill=BONE, anchor="ma")
    d.rounded_rectangle([630, 176, 730, 238], radius=6, fill=BONE)
    d.text((680, 194), "tool call", font=mreg(17), fill=GROUND, anchor="ma")
    d.text((680, 644), "room left · tool call ships", font=bold(17), fill=BONE, anchor="ma")
    d.text((680, 666), "eg 8-way fleet · 4.3s wall", font=mreg(15), fill=DIM, anchor="ma")
    img.save(out)
    return img


def jobs(out):
    img, d = canvas(W6, H6)
    header(d, "13 jobs · 187 turns · $0.90", "finished bone · blocked amber · hosted on bedrock")
    foot(d, "8 agent runs · ledger tasks + calls · blocked spent more · delivered nothing", 692)
    bx0, bx1, tmax = 300, 800, 24.0
    top, rowh = 168, 38
    for i, (name, turns, cost, done) in enumerate(JOBS):
        cy = top + i * rowh
        color = BONE if done else AMBER
        d.text((X0, cy - 13), name, font=mreg(18), fill=color, anchor="la")
        w = (bx1 - bx0) * turns / tmax
        d.rounded_rectangle([bx0, cy - 9, bx0 + w, cy + 9], radius=8, fill=color)
        d.text(
            (bx0 + w + 12, cy - 13),
            f"{turns}t · ${cost:.4f}",
            font=mreg(18),
            fill=color,
            anchor="la",
        )
    div = top + 7 * rowh - rowh // 2
    d.line([(X0, div), (X1, div)], fill=PANEL_LINE, width=2)
    img.save(out)
    return img


METERS = [
    (("bedrock",), "per token", "$0 at idle", "$0.02-$0.09 a job", True),
    (("kiro cli",), "per credit", "$0 at idle", "$0.02 a credit", True),
    (("ec2 or", "sagemaker"), "per hour", "idle billed", "$63.30-$72.80/hr", False),
    (("local gpus",), "owned hardware", "power only", "sunk cost", False),
    (("hyperpod", "lora"), "per training hour", "bills running", "$524.09 an hour", False),
]


def meter_dial(d, cx, cy, reads_zero):
    r = 62
    d.arc([cx - r, cy - r, cx + r, cy + r], start=180, end=360, fill=BONE, width=4)
    for deg in (180, 135, 90, 45, 0):
        rad = math.radians(deg)
        x0t, y0t = cx + (r - 10) * math.cos(rad), cy - (r - 10) * math.sin(rad)
        x1t, y1t = cx + r * math.cos(rad), cy - r * math.sin(rad)
        d.line([(x0t, y0t), (x1t, y1t)], fill=DIM, width=3)
    needle = 180 if reads_zero else 45
    rad = math.radians(needle)
    d.line(
        [(cx, cy), (cx + 48 * math.cos(rad), cy - 48 * math.sin(rad))],
        fill=AMBER if reads_zero else BONE,
        width=5,
    )
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=BONE)
    if reads_zero:
        d.text((cx, cy + 16), "0", font=mbold(34), fill=AMBER, anchor="ma")


def five_meters(out):
    img, d = canvas(W6, H6)
    header(d, "five meters · two idle at $0", "same weights · every rate shown")
    dw, gap = 176, 17
    for i, (setup, unit, idle, cost, idle_free) in enumerate(METERS):
        x = X0 + i * (dw + gap)
        cx = x + dw // 2
        d.rounded_rectangle(
            [x, 200, x + dw, 600], radius=8, fill=PANEL, outline=PANEL_LINE, width=2
        )
        for j, line in enumerate(setup):
            d.text((cx, 214 + j * 24), line, font=bold(18), fill=BONE, anchor="ma")
        d.text((cx, 214 + len(setup) * 24), unit, font=mreg(15), fill=DIM, anchor="ma")
        meter_dial(d, cx, 422, idle_free)
        if idle_free:
            d.text((cx, 528), idle, font=bold(22), fill=AMBER, anchor="ma")
            d.text((cx, 560), cost, font=mbold(16), fill=AMBER, anchor="ma")
        else:
            d.text((cx, 528), idle, font=reg(17), fill=FAINT, anchor="ma")
            d.text((cx, 560), cost, font=mreg(16), fill=BONE, anchor="ma")
    img.save(out)
    return img


TRAYS = [
    ("8x h200 · 1128 gb", 1128),
    ("8x b200 · 1432 gb", 1432),
]
WEIGHTS = [
    ("mxfp4", 626),
    ("mxfp8", 1170),
    ("bf16", 2220),
]


def weight_trays(out):
    img, d = canvas(W6, H6)
    header(d, "three weights · two trays", "memory math · not tested serving")
    foot(d, "fit = weights in gpu memory · plus room for cache", 686)
    base, col_h = 600, 380
    scale = col_h / 2220.0
    groups = [(84, TRAYS[0]), (576, TRAYS[1])]
    headroom = {(0, 0): "502 free", (1, 0): "806 free", (1, 1): "262 free"}
    short = {(0, 1): "42 short", (0, 2): "1092 short", (1, 2): "788 short"}
    for gi, (gx, (title, cap)) in enumerate(groups):
        rim = base - cap * scale
        d.text((gx + 185, 168), title, font=bold(22), fill=BONE, anchor="ma")
        for wi, (wname, wgb) in enumerate(WEIGHTS):
            cx = gx + wi * 130
            top = base - wgb * scale
            fits = wgb <= cap
            d.rectangle([cx, top, cx + 110, base], fill=BONE if fits else DARK_BLOCK)
            d.rectangle([cx, base - 2, cx + 110, base], fill=BONE)
            d.text((cx + 55, base + 8), wname, font=mbold(19), fill=BONE, anchor="ma")
            d.text((cx + 55, base + 32), str(wgb), font=mreg(18), fill=DIM, anchor="ma")
            if (gi, wi) in headroom:
                mid = (rim + top) / 2
                d.text(
                    (cx + 55, mid - 12), headroom[(gi, wi)], font=mbold(16), fill=AMBER, anchor="ma"
                )
            else:
                d.text((cx + 55, rim - 34), short[(gi, wi)], font=mbold(16), fill=DIM, anchor="ma")
        d.line([(gx - 14, rim), (gx - 14, base)], fill=BONE, width=4)
        d.line([(gx + 384, rim), (gx + 384, base)], fill=BONE, width=4)
        d.line([(gx - 14, base), (gx + 384, base)], fill=BONE, width=4)
        d.text((gx + 398, rim - 12), "rim", font=reg(16), fill=FAINT, anchor="la")
    img.save(out)
    return img


RENTAL_ROWS = [
    ("sagemaker endpoint · per hour", 72.795, "$72.795"),
    ("ec2 p5e.48xlarge · per hour", 63.296, "$63.296"),
    ("2-hour smoke · sagemaker", 145.59, "$145.59"),
    ("2-hour smoke · ec2", 126.59, "$126.59"),
]


def rental_hourly(out):
    rx0, rx1 = 84, 1116
    img, d = canvas(1200, 700)
    header(
        d,
        "aws bills hourly · idle included",
        "self-hosted path · us-west-2 on-demand",
        x0=rx0,
    )
    foot(d, "aws price list · zero self-hosted runs on record", 644, x0=rx0)
    top, rowh, vmax = 210, 104, 145.59
    for i, (name, val, label) in enumerate(RENTAL_ROWS):
        cy = top + i * rowh
        d.text((rx0, cy - 44), name, font=reg(23), fill=BONE, anchor="la")
        d.text((rx1, cy - 44), label, font=mbold(24), fill=AMBER, anchor="ra")
        w = (rx1 - rx0) * val / vmax
        d.rounded_rectangle([rx0, cy - 11, rx0 + w, cy + 11], radius=10, fill=BONE)
    img.save(out)
    return img


FIGURES = {
    "ergo-split-1076x496.png": split_unsplit,
    "ergo-billing-ladder-1076x743.png": billing_ladder,
    "ergo-maxtokens-budget-1076x743.png": maxtokens_budget,
    "ergo-moe-1076x743.png": moe,
    "ergo-agent-loop-1076x743.png": agent_loop,
    "ergo-goodbye-strip-1076x743.png": goodbye_strip,
    "ergo-jobs-1076x743.png": jobs,
    "ergo-five-meters-1076x743.png": five_meters,
    "ergo-weight-trays-1076x743.png": weight_trays,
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
