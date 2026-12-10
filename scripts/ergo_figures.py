#!/usr/bin/env python3
"""ergo_figures.py - code-drawn figures for the ergo README.

Scene-backed figure set: every number, bar, and label draws here in
code over a veiled scene plate from assets/scenes/. The plate paints
only unmeasured atmosphere (no text, digits, dials, or data shapes);
each foot names what is painted versus measured. Fragments only, no
sentences. Every cost states its hosting path. Numbers come from the
committed ledger rows under runs/ledger/ and the README fit table;
nothing is invented.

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


SCENES = pathlib.Path(__file__).resolve().parent.parent / "assets" / "scenes"


def scene_base(name, w, h, veil):
    """Cover-fit a committed scene plate, then veil it toward GROUND.

    The plate paints only unmeasured atmosphere; all data draws on top
    in code. Treatments per plate (veil factor, scrims) were set by the
    scene fleet and are recorded at each call site.
    """
    scene = Image.open(SCENES / name).convert("RGB")
    sw, sh = scene.size
    scale = max(w / sw, h / sh)
    scene = scene.resize((round(sw * scale), round(sh * scale)), Image.LANCZOS)
    left = (scene.width - w) // 2
    top = (scene.height - h) // 2
    scene = scene.crop((left, top, left + w, top + h))
    return Image.blend(scene, Image.new("RGB", (w, h), GROUND), veil)


def scrims(img, rects):
    """Lay translucent GROUND scrims under a later data layer."""
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for rect, alpha in rects:
        od.rectangle(rect, fill=GROUND + (alpha,))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"))
    return ImageDraw.Draw(img)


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
    foot(
        d,
        "",
        682,
        amber_span=(
            "",
            "55b active",
            " per token · no per-expert charge",
        ),
    )
    box(d, [X0, 210, 300, 330], "one token", ["word piece"], title_font=bold(28), line_font=reg(22))
    arrow(d, (312, 270), (372, 270))
    d.ellipse([308, 266, 316, 274], fill=BONE)
    box(d, [384, 210, 540, 330], "router", ["picks 8"], title_font=bold(28), line_font=reg(22))
    arrow(d, (546, 270), (596, 270))
    d.ellipse([542, 266, 550, 274], fill=BONE)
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
                d.line([(x + 1, y + 1), (x + cell - 1, y + 1)], fill=PANEL_LINE)
    d.text((gx, gy + 16 * step + 14), "256 blocks · 16 x 16", font=reg(22), fill=DIM, anchor="la")
    legend = [
        ("8 lit · routed", BONE, False),
        ("1 ringed · shared · always on", BONE, True),
        ("247 dark · resident", DARK_BLOCK, False),
    ]
    for i, (text, fill, ring) in enumerate(legend):
        y = 420 + i * 60
        d.rectangle([X0, y, X0 + 28, y + 28], fill=fill, outline=PANEL_LINE)
        d.rectangle(
            [X0 + 2, y + 17, X0 + 26, y + 26], fill=PANEL if fill != BONE else (205, 202, 192)
        )
        if ring:
            d.rectangle([X0 + 9, y + 9, X0 + 19, y + 19], fill=GROUND)
        d.text((X0 + 44, y - 2), text, font=reg(23), fill=BONE, anchor="la")
    d.line([(X0, 600), (560, 600)], fill=PANEL_LINE, width=1)
    d.text((X0, 620), "less compute", font=reg(22), fill=FAINT, anchor="la")
    for hx in range(640, 1000, 26):
        for hy in range(610, 672, 26):
            if (hx // 26 + hy // 26) % 2 == 0:
                d.ellipse([hx, hy, hx + 3, hy + 3], fill=PANEL_LINE)
    img.save(out)
    return img


def agent_loop(out):
    img = scene_base("agent-loop.png", W6, H6, 0.30)
    d = ImageDraw.Draw(img)
    _ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    _od = ImageDraw.Draw(_ov)
    for _yy in range(160, 310, 20):
        for _xx in range(70, 260, 20):
            _od.ellipse([_xx, _yy, _xx + 3, _yy + 3], fill=(102, 112, 126, 26))
    for _yy in range(614, 670, 20):
        for _xx in range(70, 760, 20):
            _od.ellipse([_xx, _yy, _xx + 3, _yy + 3], fill=(102, 112, 126, 26))
    for _yy in range(580, 670, 20):
        for _xx in range(840, 1000, 20):
            _od.ellipse([_xx, _yy, _xx + 3, _yy + 3], fill=(102, 112, 126, 26))
    img.paste(Image.alpha_composite(img.convert("RGBA"), _ov).convert("RGB"))
    d.text((X0, 34), "three passes per turn", font=bold(38), fill=BONE, anchor="la")
    d.text((X0, 90), "agent loop · one worktree per job", font=reg(23), fill=DIM, anchor="la")
    d.line([(X0, 134), (X1, 134)], fill=PANEL_LINE, width=2)
    foot(d, "turn ends at finish or cap · backdrop painted", 696)
    box(
        d,
        [X0, 330, 264, 470],
        "harness",
        ["runs tools"],
        title_font=bold(28),
        line_font=reg(21),
    )
    d.rounded_rectangle([X0 + 6, 442, 258, 464], radius=6, fill=DARK_BLOCK)
    box(
        d,
        [560, 330, 760, 470],
        "model",
        ["replies with", "tool calls"],
        title_font=bold(28),
        line_font=reg(21),
    )
    d.rounded_rectangle([566, 442, 754, 464], radius=6, fill=DARK_BLOCK)
    path_arrow(d, [(276, 348), (412, 236), (548, 348)])
    d.ellipse([273, 345, 279, 351], fill=BONE)
    d.text((412, 206), "task + tools", font=mbold(23), fill=BONE, anchor="ma")
    arrow(d, (548, 400), (276, 400))
    d.ellipse([545, 397, 551, 403], fill=BONE)
    d.text((412, 414), "tool call", font=mbold(23), fill=BONE, anchor="ma")
    path_arrow(d, [(276, 452), (412, 564), (548, 452)])
    d.ellipse([273, 449, 279, 455], fill=BONE)
    d.text((412, 576), "tool output", font=mbold(23), fill=BONE, anchor="ma")
    d.rounded_rectangle([830, 230, X1, 560], radius=10, fill=PANEL, outline=PANEL_LINE, width=2)
    d.rounded_rectangle([836, 236, X1 - 6, 284], radius=6, fill=DARK_BLOCK)
    d.text((921, 242), "turn", font=bold(28), fill=BONE, anchor="ma")
    d.text((921, 292), "n + 1", font=mbold(40), fill=BONE, anchor="ma")
    d.text((921, 362), "each turn", font=reg(21), fill=DIM, anchor="ma")
    d.line([(862, 408), (980, 408)], fill=PANEL_LINE, width=2)
    d.line([(862, 402), (862, 414)], fill=PANEL_LINE, width=2)
    d.line([(980, 402), (980, 414)], fill=PANEL_LINE, width=2)
    d.text((921, 424), "finish", font=reg(21), fill=DIM, anchor="ma")
    d.text((921, 452), "or cap", font=reg(21), fill=DIM, anchor="ma")
    img.save(out)
    return img


GOODBYE_TURNS = [
    ("t1", "read_file", "timing notes"),
    ("t2", "set_layout", "frames set"),
    ("t3", "run_fit", "path clear"),
    ("t4", "apply_fit", "keys written"),
    ("t5", "run_tests + run_gate", "171 passed · gate PASS"),
    ("t6", "run_checks", "pytest + lexicon pass"),
    ("t7", "export_clip", "CLIP_OK"),
    ("t8", "verify_clip", "BAKE_OK"),
    ("t9", "finish", "artifacts passed"),
]


def goodbye_strip(out):
    img = scene_base("goodbye.jpg", W6, H6, 0.62)
    d = ImageDraw.Draw(img)
    header(d, "goodbye sign clip in 9 turns", "one row per tool call")
    foot(
        d,
        "",
        696,
        amber_span=(
            "hosted on bedrock · ",
            "$0.022",
            " · runs/ergo-agent-20261204-r5/goodbye · backdrop painted",
        ),
    )
    for i, (turn, tool, result) in enumerate(GOODBYE_TURNS):
        y = 184 + i * 52
        d.text((X0, y), turn, font=mbold(24), fill=FAINT, anchor="la")
        d.text((X0 + 64, y - 2), tool, font=mbold(26), fill=BONE, anchor="la")
        d.text((X1, y - 2), result, font=mreg(22), fill=DIM, anchor="ra")
        if i < len(GOODBYE_TURNS) - 1:
            for sx in range(X0, X1, 12):
                d.line([(sx, y + 42), (sx + 5, y + 42)], fill=PANEL_LINE, width=1)
        if turn == "t9":
            pts = [(X0 + 280 + x, y + 8 + 10 * math.sin(x / 14)) for x in range(0, 140)]
            d.line(pts, fill=AMBER, width=3, joint="curve")
            for ex, ey in (pts[0], pts[-1]):
                d.ellipse([ex - 2, ey - 2, ex + 2, ey + 2], fill=AMBER)
    for py in (154, 172):
        for px in range(X0, X1, 18):
            d.ellipse([px, py, px + 3, py + 3], fill=(40, 47, 60))
    for py in range(640, 681, 18):
        for px in range(X0, X1, 18):
            d.ellipse([px, py, px + 3, py + 3], fill=(40, 47, 60))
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
    img = scene_base("split.jpg", W_HERO, H_HERO, 0.52)
    d = scrims(
        img,
        [
            ([0, 0, W_HERO, 150], 228),
            ([0, 440, W_HERO, H_HERO], 228),
            ([0, 150, W_HERO, 440], 110),
            ([600, 150, W_HERO, 440], 130),
        ],
    )
    header(d, "split finishes · unsplit stalls", "one readme audit")
    foot(d, "hosted on bedrock · field notes · 6 runs · backdrop painted", 448)
    d.line([(538, 160), (538, 424)], fill=PANEL_LINE, width=2)
    for ty in (210, 300, 352, 400):
        d.line([(533, ty), (543, ty)], fill=FAINT, width=2)
    d.text((292, 168), "3 shards · 220 lines each", font=bold(24), fill=BONE, anchor="ma")
    for i in range(3):
        x = 70 + i * 148
        d.rounded_rectangle([x, 210, x + 128, 300], radius=8, fill=BONE)
        d.rounded_rectangle([x + 10, 280, x + 118, 292], radius=5, fill=(205, 202, 192))
        d.text((x + 64, 226), str(i + 1), font=bold(44), fill=GROUND, anchor="ma")
        d.text((x + 64, 306), "5 turns", font=mreg(19), fill=DIM, anchor="ma")
    d.rounded_rectangle([150, 352, 434, 400], radius=8, outline=BONE, width=3)
    d.text((292, 360), "3 finished files", font=bold(24), fill=BONE, anchor="ma")
    d.text((784, 168), "1 whole readme", font=bold(24), fill=BONE, anchor="ma")
    d.rounded_rectangle(
        [640, 210, 928, 300], radius=8, fill=DARK_BLOCK, outline=PANEL_LINE, width=3
    )
    d.rounded_rectangle([650, 278, 918, 292], radius=5, fill=PANEL)
    d.text((784, 240), "whole", font=mbold(26), fill=DIM, anchor="ma")
    path_arrow(
        d, [(928, 255), (962, 255), (962, 330), (648, 330), (648, 300)], color=AMBER, width=4
    )
    d.ellipse([924, 251, 932, 259], fill=AMBER)
    d.text((784, 340), "24 turns", font=mbold(30), fill=AMBER, anchor="ma")
    d.rounded_rectangle([700, 382, 868, 414], radius=6, outline=PANEL_LINE, width=2)
    d.text((784, 386), "0 words out", font=reg(18), fill=FAINT, anchor="ma")
    for hx in range(70, 141, 24):
        for hy in range(418, 439, 12):
            if (hx // 24 + hy // 12) % 2 == 0:
                d.ellipse([hx, hy, hx + 3, hy + 3], fill=PANEL_LINE)
    for hx in range(930, 1001, 24):
        for hy in range(418, 439, 12):
            if (hx // 24 + hy // 12) % 2 == 0:
                d.ellipse([hx, hy, hx + 3, hy + 3], fill=PANEL_LINE)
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
    img = scene_base("ladder.png", W6, H6, 0.55)
    d = ImageDraw.Draw(img)
    header(d, "cents per use · us dollars per hour", "five setups · two billing units")
    foot(
        d,
        "no shared axis · sources: runs, aws and kiro price lists,"
        " sagemaker docs · backdrop painted",
        698,
    )
    rows = [180, 268, 404, 506, 598]
    steps = [0, 36, 90, 126, 162]
    for (setup, unit, price, note, measured), y, step in zip(LADDER, rows, steps, strict=True):
        x = X0 + step
        color = AMBER if measured else BONE
        d.rounded_rectangle([x, y, X1, y + 64], radius=8, fill=PANEL, outline=PANEL_LINE, width=2)
        d.rectangle([x + 10, y + 36, X1 - 10, y + 58], fill=(41, 51, 66))
        if step:
            d.line([(x - 14, y + 30), (x - 4, y + 30)], fill=FAINT, width=2)
        d.text((x + 16, y + 8), setup, font=bold(22), fill=BONE, anchor="la")
        d.text((X1 - 16, y + 8), price, font=mbold(21), fill=color, anchor="ra")
        d.text((x + 16, y + 38), f"{unit} · {note}", font=reg(19), fill=DIM, anchor="la")
    d.line([(X0, 368), (X1, 368)], fill=PANEL_LINE, width=2)
    d.text((X1, 342), "per use above · per hour below", font=reg(17), fill=FAINT, anchor="ra")
    d.text(
        (X0 + 90, 474),
        "weights 626 gb to 2.22 tb",
        font=mreg(18),
        fill=FAINT,
        anchor="la",
    )
    for py in range(502, 639, 16):
        for px in range(76, 184, 16):
            d.ellipse([px, py, px + 3, py + 3], fill=(40, 47, 60))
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
    # budget.jpg ships pre-darkened (edge props shrunk, opening crushed,
    # veiled 0.70); scrims below leave the tiny edge props visible.
    img = scene_base("budget.jpg", W6, H6, 0.0)
    d = scrims(
        img,
        [
            ([0, 0, W6, 150], 235),
            ([0, 150, W6, 628], 130),
            ([58, 628, 1012, H6], 235),
        ],
    )
    header(d, "256 chokes · 1024 clears", "reasoning counts against the cap")
    foot(d, "caps exact to scale · fills illustrative · outcomes measured · backdrop painted", 688)
    d.text((460, 380), "1 to 4", font=mreg(20), fill=FAINT, anchor="ma")
    d.rectangle([180, 510, 300, 630], outline=BONE, width=3)
    d.rectangle([183, 513, 297, 627], fill=DARK_BLOCK)
    d.rectangle([183, 598, 297, 627], fill=(36, 45, 58))
    d.text((240, 520), "maxTokens", font=mreg(17), fill=FAINT, anchor="ma")
    d.text((240, 536), "256", font=mbold(28), fill=BONE, anchor="ma")
    for tx in (210, 240, 270):
        d.line([(tx, 496), (tx, 508)], fill=AMBER, width=4)
        d.ellipse([tx - 2, 494, tx + 2, 498], fill=AMBER)
    d.text(
        (240, 644), "reasoning fills cap · no room left", font=mbold(17), fill=AMBER, anchor="ma"
    )
    d.text((240, 666), "eg 8-way shard · 7 of 8 capped", font=mreg(15), fill=DIM, anchor="ma")
    d.rectangle([620, 150, 740, 630], outline=BONE, width=3)
    d.rectangle([623, 320, 737, 627], fill=DARK_BLOCK)
    d.rectangle([623, 570, 737, 627], fill=(36, 45, 58))
    for ty in (270, 390, 510):
        d.line([(611, ty), (619, ty)], fill=PANEL_LINE, width=2)
    d.text((680, 268), "maxTokens", font=mreg(17), fill=FAINT, anchor="ma")
    d.text((680, 284), "1024", font=mbold(28), fill=BONE, anchor="ma")
    d.rounded_rectangle([630, 176, 730, 238], radius=6, fill=BONE)
    d.text((680, 194), "tool call", font=mreg(17), fill=GROUND, anchor="ma")
    d.text((680, 644), "room left · tool call ships", font=bold(17), fill=BONE, anchor="ma")
    d.text((680, 666), "eg 8-way fleet · 4.3s wall", font=mreg(15), fill=DIM, anchor="ma")
    for hx in range(800, 1001, 26):
        for hy in range(180, 301, 26):
            if (hx // 26 + hy // 26) % 2 == 0:
                d.ellipse([hx, hy, hx + 3, hy + 3], fill=PANEL_LINE)
    img.save(out)
    return img


def jobs(out):
    img = scene_base("jobs.jpg", W6, H6, 200 / 255)
    d = ImageDraw.Draw(img)
    _ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    _od = ImageDraw.Draw(_ov)
    for _yy in range(648, 690, 20):
        for _xx in range(64, 1012, 20):
            _od.ellipse([_xx, _yy, _xx + 3, _yy + 3], fill=(102, 112, 126, 26))
    for _yy in range(170, 630, 20):
        for _xx in range(972, 1008, 20):
            _od.ellipse([_xx, _yy, _xx + 3, _yy + 3], fill=(102, 112, 126, 26))
    img.paste(Image.alpha_composite(img.convert("RGBA"), _ov).convert("RGB"))
    d.text((X0, 34), "13 jobs · 187 turns · $0.90", font=bold(38), fill=BONE, anchor="la")
    d.text(
        (X0, 90),
        "finished bone · blocked amber · hosted on bedrock",
        font=reg(23),
        fill=DIM,
        anchor="la",
    )
    d.line([(X0, 134), (X1, 134)], fill=PANEL_LINE, width=2)
    foot(
        d,
        "8 agent runs · ledger tasks + calls · blocked spent more"
        " · delivered nothing · backdrop painted",
        702,
    )
    bx0, bx1, tmax = 300, 800, 24.0
    top, rowh = 168, 38
    for tm in (0, 6, 12, 18, 24):
        tx = bx0 + (bx1 - bx0) * tm / tmax
        d.line([(tx, 144), (tx, 153)], fill=PANEL_LINE, width=2)
    for i, (name, turns, cost, done) in enumerate(JOBS):
        cy = top + i * rowh
        w = (bx1 - bx0) * turns / tmax
        if done:
            d.text((X0, cy - 13), name, font=mreg(19), fill=BONE, anchor="la")
            d.rounded_rectangle([bx0, cy - 9, bx0 + w, cy + 9], radius=8, fill=BONE)
            d.rectangle([bx0 + 9, cy + 2, bx0 + w - 9, cy + 7], fill=DIM)
            d.text(
                (bx0 + w + 12, cy - 13),
                f"{turns}t · ${cost:.4f}",
                font=mreg(19),
                fill=BONE,
                anchor="la",
            )
        else:
            d.text((X0, cy - 13), name, font=mreg(19), fill=DIM, anchor="la")
            d.rounded_rectangle(
                [bx0, cy - 9, bx0 + w, cy + 9], radius=8, fill=DARK_BLOCK, outline=PANEL_LINE
            )
            d.rectangle([bx0 + 9, cy + 2, bx0 + w - 20, cy + 7], fill=PANEL_LINE)
            d.rounded_rectangle([bx0 + w - 12, cy - 9, bx0 + w, cy + 9], radius=5, fill=AMBER)
            d.text(
                (bx0 + w + 12, cy - 13),
                f"{turns}t · ${cost:.4f}",
                font=mreg(19),
                fill=DIM,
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
    _tip = (cx + 48 * math.cos(rad), cy - 48 * math.sin(rad))
    d.line(
        [(cx, cy), _tip],
        fill=AMBER if reads_zero else BONE,
        width=5,
    )
    d.ellipse(
        [_tip[0] - 2, _tip[1] - 2, _tip[0] + 3, _tip[1] + 3],
        fill=AMBER if reads_zero else BONE,
    )
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=BONE)
    if reads_zero:
        d.text((cx, cy + 16), "0", font=mbold(34), fill=AMBER, anchor="ma")


def five_meters(out):
    img = scene_base("meters.jpg", W6, H6, 0.55)
    d = scrims(img, [([0, 0, W6, 162], 218)])
    _ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    _od = ImageDraw.Draw(_ov)
    for _yy in range(148, 192, 20):
        for _xx in range(64, 1012, 20):
            _od.ellipse([_xx, _yy, _xx + 3, _yy + 3], fill=(102, 112, 126, 26))
    for _yy in range(640, 700, 20):
        for _xx in range(64, 1012, 20):
            _od.ellipse([_xx, _yy, _xx + 3, _yy + 3], fill=(102, 112, 126, 26))
    img.paste(Image.alpha_composite(img.convert("RGBA"), _ov).convert("RGB"))
    d.text((X0, 34), "five meters · two idle at $0", font=bold(38), fill=BONE, anchor="la")
    d.text((X0, 90), "same weights · every rate shown", font=reg(23), fill=DIM, anchor="la")
    d.line([(X0, 134), (X1, 134)], fill=PANEL_LINE, width=2)
    dw, gap = 176, 17
    for i, (setup, unit, idle, cost, idle_free) in enumerate(METERS):
        x = X0 + i * (dw + gap)
        cx = x + dw // 2
        d.rounded_rectangle(
            [x, 200, x + dw, 600], radius=8, fill=PANEL, outline=PANEL_LINE, width=2
        )
        d.rounded_rectangle([x + 5, 205, x + dw - 5, 282], radius=6, fill=DARK_BLOCK)
        for j, line in enumerate(setup):
            d.text((cx, 214 + j * 24), line, font=bold(20), fill=BONE, anchor="ma")
        d.text((cx, 214 + len(setup) * 24), unit, font=mreg(16), fill=DIM, anchor="ma")
        meter_dial(d, cx, 422, idle_free)
        if idle_free:
            d.text((cx, 528), idle, font=bold(24), fill=AMBER, anchor="ma")
            d.text((cx, 560), cost, font=mbold(16), fill=BONE, anchor="ma")
        else:
            d.text((cx, 528), idle, font=reg(18), fill=FAINT, anchor="ma")
            d.text((cx, 560), cost, font=mreg(16), fill=BONE, anchor="ma")
    foot(d, "idle $0 measured · backdrop painted", 660)
    img.save(out)
    return img


TRAYS = [
    ("8-gpu h200 node · 1128 gb", 1128),
    ("8-gpu b200 node · 1432 gb", 1432),
]
WEIGHTS = [
    ("mxfp4", 626),
    ("mxfp8", 1170),
    ("bf16", 2220),
]


def weight_trays(out):
    img = scene_base("trays.jpg", W6, H6, 0.22)
    d = ImageDraw.Draw(img)
    header(d, "three weights · two 8-gpu nodes", "memory math · zero self-hosted runs")
    foot(d, "fit = weights in gpu memory · plus room for cache · backdrop painted", 694)
    base, col_h = 600, 380
    scale = col_h / 2220.0
    groups = [(84, TRAYS[0]), (576, TRAYS[1])]
    for gx, (title, cap) in groups:
        d.text((gx + 185, 168), title, font=bold(24), fill=BONE, anchor="ma")
        for wi, (wname, wgb) in enumerate(WEIGHTS):
            cx = gx + wi * 130
            top = base - wgb * scale
            fits = wgb <= cap
            gap = cap - wgb
            outcome = f"{gap} free" if fits else f"{-gap} short"
            d.rectangle([cx, top, cx + 110, base], fill=BONE if fits else DARK_BLOCK)
            d.rectangle(
                [cx + 72, top, cx + 110, base], fill=(212, 208, 196) if fits else (55, 66, 82)
            )
            d.rectangle([cx, base - 2, cx + 110, base], fill=BONE)
            d.text((cx + 55, base + 8), wname, font=mbold(19), fill=BONE, anchor="ma")
            d.text((cx + 55, base + 32), str(wgb), font=mreg(18), fill=DIM, anchor="ma")
            d.text(
                (cx + 55, base + 56),
                outcome,
                font=mbold(18),
                fill=AMBER if fits else BONE,
                anchor="ma",
            )
    for gx, (_title, cap) in groups:
        capy = base - cap * scale
        for tx in (gx - 12, gx + 114, gx + 244, gx + 374):
            d.line([(tx, capy), (tx + 12, capy)], fill=FAINT, width=2)
    for py in range(200, 585, 18):
        for px in range(466, 557, 18):
            d.ellipse([px, py, px + 3, py + 3], fill=(40, 47, 60))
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
    foot(d, "aws price list · zero self-hosted runs", 654, x0=rx0)
    top, rowh, vmax = 210, 104, 145.59
    for i, (name, val, label) in enumerate(RENTAL_ROWS):
        cy = top + i * rowh
        d.text((rx0, cy - 44), name, font=reg(25), fill=BONE, anchor="la")
        sig = AMBER if val == vmax else BONE
        d.text((rx1, cy - 44), label, font=mbold(26), fill=sig, anchor="ra")
        w = (rx1 - rx0) * val / vmax
        d.line([(rx0, cy), (rx1, cy)], fill=PANEL_LINE, width=2)
        d.rounded_rectangle([rx0, cy - 11, rx0 + w, cy + 11], radius=10, fill=BONE)
        d.rounded_rectangle([rx0 + 8, cy - 6, rx0 + w - 8, cy], radius=5, fill=(240, 238, 230))
    for py in range(552, 617, 20):
        for px in range(rx0, rx1, 20):
            d.ellipse([px, py, px + 3, py + 3], fill=(40, 47, 60))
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
