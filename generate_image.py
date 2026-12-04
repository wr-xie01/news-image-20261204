#!/usr/bin/env python3
"""Generate the Dec 4 2026 news-image entry: a one-page broadsheet.

Six verified world-news stories from Friday 4 December 2026 (Beijing time).
All six events took place on 3 December in their local time zones
(Washington, Geneva, Moscow, Houston) and fall on 4 December in Beijing
time -- the same dating standard as the Dec 3 entry.

Deterministic: no randomness, no timestamps, fixed layout. Two runs must
produce byte-identical PNG output.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 227)
INK = (25, 25, 25)
ACCENT = (125, 31, 31)
MUTED = (90, 83, 72)
RULE = (25, 25, 25)
GREEN = (46, 110, 58)
GOLD = (176, 141, 44)
CHIP = (38, 64, 96)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill=INK, leading=None):
    """Draw lines stacked; returns the y just below the last line."""
    if leading is None:
        leading = int(fnt.size * 1.32)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x0, x1, y, width=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- pictograms
def draw_chip(d, x, y, s):
    """Stylised AI chip: square die, pins, traces."""
    body = s * 0.62
    bx, by = x + (s - body) / 2, y + (s - body) / 2
    pin = s * 0.09
    for i in range(4):
        off = s * 0.16 + i * s * 0.22
        d.line([(x + off, y + s * 0.04), (x + off, by)], fill=CHIP, width=3)
        d.line([(x + off, by + body), (x + off, y + s * 0.96)], fill=CHIP, width=3)
        d.line([(x + s * 0.04, y + off), (bx, y + off)], fill=CHIP, width=3)
        d.line([(bx + body, y + off), (x + s * 0.96, y + off)], fill=CHIP, width=3)
    d.rectangle([bx, by, bx + body, by + body], fill=CHIP,
                outline=INK, width=2)
    inner = body * 0.55
    ix, iy = bx + (body - inner) / 2, by + (body - inner) / 2
    d.rectangle([ix, iy, ix + inner, iy + inner], outline=PAPER, width=2)
    f = font(SANS_B, int(s * 0.20))
    d.text((bx + body / 2, by + body / 2), "AI", font=f, fill=PAPER,
           anchor="mm")


def draw_tree(d, x, y, s):
    """Christmas tree: three stacked triangles, trunk, star."""
    cx = x + s / 2
    d.polygon([(cx, y + s * 0.06), (cx - s * 0.16, y + s * 0.34),
               (cx + s * 0.16, y + s * 0.34)], fill=GOLD)
    d.polygon([(cx, y + s * 0.26), (cx - s * 0.26, y + s * 0.58),
               (cx + s * 0.26, y + s * 0.58)], fill=GREEN)
    d.polygon([(cx, y + s * 0.48), (cx - s * 0.36, y + s * 0.84),
               (cx + s * 0.36, y + s * 0.84)], fill=GREEN)
    d.rectangle([cx - s * 0.05, y + s * 0.84, cx + s * 0.05, y + s * 0.96],
                fill=(120, 72, 32))
    for dx, dy in ((-0.22, 0.42), (0.18, 0.62), (-0.10, 0.72), (0.24, 0.36)):
        d.ellipse([cx + dx * s - 3, y + dy * s - 3,
                   cx + dx * s + 3, y + dy * s + 3], fill=GOLD)


def draw_chess(d, x, y, s):
    """4x4 mini chessboard with one highlighted square."""
    cell = s / 4
    for r in range(4):
        for c in range(4):
            fill = INK if (r + c) % 2 == 0 else PAPER
            d.rectangle([x + c * cell, y + r * cell,
                         x + (c + 1) * cell, y + (r + 1) * cell], fill=fill)
    d.rectangle([x, y, x + s, y + s], outline=INK, width=2)
    d.rectangle([x + cell, y + cell, x + 2 * cell, y + 2 * cell],
                outline=ACCENT, width=3)


def draw_pardon(d, x, y, s):
    """Sealed pardon document."""
    w, h = s * 0.72, s * 0.86
    px, py = x + (s - w) / 2, y + (s - h) / 2
    d.rectangle([px, py, px + w, py + h], fill=(255, 255, 255),
                outline=INK, width=2)
    d.polygon([(px + w, py), (px + w, py + s * 0.14),
               (px + w - s * 0.14, py)], fill=(214, 205, 184))
    for i, ln in enumerate((0.62, 0.48, 0.55, 0.34)):
        ly = py + h * 0.22 + i * h * 0.13
        d.line([(px + w * 0.14, ly), (px + w * 0.14 + w * ln, ly)],
               fill=MUTED, width=2)
    d.ellipse([px + w * 0.58, py + h * 0.68, px + w * 0.86, py + h * 0.96],
              fill=ACCENT, outline=INK, width=2)


def draw_embassy(d, x, y, s):
    """Columned building with a flag."""
    bx, by = x + s * 0.10, y + s * 0.34
    bw, bh = s * 0.80, s * 0.52
    d.polygon([(x + s * 0.04, by), (x + s * 0.96, by),
               (x + s / 2, y + s * 0.12)], fill=INK)
    d.rectangle([bx, by, bx + bw, by + bh], outline=INK, width=2)
    for i in range(3):
        cx = bx + bw * (0.22 + i * 0.28)
        d.rectangle([cx - s * 0.035, by + s * 0.06, cx + s * 0.035,
                     by + bh - s * 0.06], fill=INK)
    d.rectangle([bx - s * 0.04, by + bh, bx + bw + s * 0.04,
                 by + bh + s * 0.06], fill=INK)
    d.line([(x + s / 2, y + s * 0.12), (x + s / 2, y + s * 0.02)],
           fill=INK, width=2)
    d.polygon([(x + s / 2, y + s * 0.02), (x + s / 2 + s * 0.14, y + s * 0.06),
               (x + s / 2, y + s * 0.10)], fill=ACCENT)


def draw_wheel(d, x, y, s):
    """Moon-rover wheel: rim, spokes, hub."""
    cx, cy, r = x + s / 2, y + s / 2, s * 0.42
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=4)
    d.ellipse([cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72],
              outline=INK, width=2)
    for ang in range(0, 360, 45):
        import math
        a = math.radians(ang)
        d.line([(cx, cy), (cx + r * 0.95 * math.cos(a),
                           cy + r * 0.95 * math.sin(a))], fill=INK, width=3)
    d.ellipse([cx - r * 0.22, cy - r * 0.22, cx + r * 0.22, cy + r * 0.22],
              fill=INK)


# ------------------------------------------------------------------- layout
STORIES = [
    dict(kicker="TECHNOLOGY", headline="Nvidia chief admits AI chips smuggled to China",
         body="Jensen Huang told the US Senate he now believes computers carrying Nvidia's advanced chips are reaching China, after months of denying diversions. Senators of both parties accused him of endangering national security.",
         source="REUTERS / AL JAZEERA — WASHINGTON", pic="chip"),
    dict(kicker="POLITICS", headline="Trump signs 63 pardons and commutations in one day",
         body="Drug and Clean Air Act cases in his biggest single-day clemency round.",
         source="AP — WASHINGTON", pic="pardon"),
    dict(kicker="CULTURE", headline="Trumps light the National Christmas Tree",
         body="A 36-foot red spruce with 80,000 lights now stands on the Ellipse.",
         source="AP — WASHINGTON", pic="tree"),
    dict(kicker="SPORT", headline="Gukesh held again as Sindarov keeps his two-point lead",
         body="Gukesh drew Game 8 in Geneva; Sindarov leads 5–3 with six games left.",
         source="CHESS.COM / TIMES OF INDIA — GENEVA", pic="chess"),
    dict(kicker="WORLD", headline="Moscow demands release of detained TV reporter",
         body="Moscow threatened retaliation after the US detained Channel One's Akinchenko.",
         source="REUTERS — MOSCOW", pic="embassy"),
    dict(kicker="SCIENCE", headline="Ex-NASA contractor pleads guilty over stolen moon-rover wheel",
         body="Christopher Garcia admitted taking a $40,000 wheel from NASA's VIPER lunar rover and listing it on Facebook Marketplace for $2,000. He faces up to 10 years in prison.",
         source="CNN / NASA OIG — HOUSTON", pic="wheel"),
]

PICS = {"chip": draw_chip, "tree": draw_tree, "chess": draw_chess,
        "pardon": draw_pardon, "embassy": draw_embassy, "wheel": draw_wheel}


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36  # margin

    # Masthead
    title_f = font(SERIF_B, 56)
    d.text((W / 2, 34), "THE WORLD IN ONE PAGE", font=title_f, fill=INK,
           anchor="ma")
    rule(d, mx, W - mx, 104, width=3)
    rule(d, mx, W - mx, 110, width=1)

    # Date band
    d.rectangle([mx, 122, W - mx, 156], fill=INK)
    date_f = font(SANS_B, 20)
    d.text((W / 2, 139), "F R I D A Y   •   4  D E C E M B E R  2 0 2 6",
           font=date_f, fill=PAPER, anchor="mm")

    # Lead story: Nvidia (left text, right chip illustration)
    lead = STORIES[0]
    ly = 176
    kick_f = font(SANS_B, 17)
    d.text((mx, ly), lead["kicker"], font=kick_f, fill=ACCENT)
    head_f = font(SERIF_B, 37)
    lines = wrap(d, lead["headline"], head_f, 560)
    y = text_block(d, mx, ly + 28, lines, head_f, leading=46)
    body_f = font(SANS, 20)
    blines = wrap(d, lead["body"], body_f, 560)
    y = text_block(d, mx, y + 12, blines, body_f, leading=27)
    src_f = font(SANS_B, 13)
    d.text((mx, y + 10), lead["source"], font=src_f, fill=MUTED)

    # Lead illustration box
    bx0, by0, bx1, by1 = 636, 176, W - mx, 452
    d.rectangle([bx0, by0, bx1, by1], outline=INK, width=2)
    draw_chip(d, bx0 + 52, by0 + 18, 240)
    cap_f = font(SANS, 15)
    d.text(((bx0 + bx1) / 2, by1 - 16),
           "Huang testifies before the Senate", font=cap_f, fill=MUTED,
           anchor="mb")

    rule(d, mx, W - mx, 472, width=2)

    # Grid: five remaining stories, two columns; last one full width
    grid_y = 490
    row_h, gap = 146, 12
    col_w = (W - 2 * mx - gap) // 2
    positions = [
        (mx, grid_y, col_w),
        (mx + col_w + gap, grid_y, col_w),
        (mx, grid_y + row_h + gap, col_w),
        (mx + col_w + gap, grid_y + row_h + gap, col_w),
        (mx, grid_y + 2 * (row_h + gap), W - 2 * mx),
    ]
    for story, (cx, cy, cw) in zip(STORIES[1:], positions):
        pic_s = 92
        PICS[story["pic"]](d, cx, cy + 8, pic_s)
        tx = cx + pic_s + 16
        tw = cw - pic_s - 16
        d.text((tx, cy + 4), story["kicker"], font=kick_f, fill=ACCENT)
        hf = font(SERIF_B, 22)
        hlines = wrap(d, story["headline"], hf, tw)[:2]
        y = text_block(d, tx, cy + 28, hlines, hf, leading=26)
        bf = font(SANS, 16)
        blines = wrap(d, story["body"], bf, tw)[:3]
        y = text_block(d, tx, y + 6, blines, bf, leading=19)
        d.text((tx, cy + row_h - 10), story["source"], font=src_f,
               fill=MUTED)

    # Footer
    rule(d, mx, W - mx, 962, width=1)
    foot_f = font(SANS, 14)
    d.text((W / 2, 978),
           "Sources: Reuters • AP • Al Jazeera • Chess.com • CNN • NASA OIG",
           font=foot_f, fill=MUTED, anchor="ma")
    d.text((W / 2, 998), "Six stories from Friday 4 December 2026",
           font=foot_f, fill=MUTED, anchor="ma")

    return img


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    build().save(out, "PNG")
    print("wrote", out)


if __name__ == "__main__":
    main()
