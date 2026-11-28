#!/usr/bin/env python3
"""Build-time renderer for the STAR CHART entry.

Draws the 27 November 2026 world-news star chart to entry.png (1024x1024).
Run once at build time; the shipped program (main.py) only copies entry.png.
Deterministic: fixed seed, no wall-clock, no network.
"""
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"

NAVY_TOP = (5, 13, 36)
NAVY_BOT = (10, 26, 63)
GOLD = (232, 196, 106)
PALE = (214, 226, 245)
WHITE = (245, 247, 252)
DIM = (158, 175, 205)
STAR_BLUE = (150, 190, 255)
LINE_BLUE = (110, 150, 220)

rng = random.Random(20261127)


def font(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)


F_MAST = font("DejaVuSans-Bold.ttf", 52)
F_DATE = font("DejaVuSans.ttf", 30)
F_NAME = font("DejaVuSans-Bold.ttf", 25)
F_HEAD = font("DejaVuSans.ttf", 19)
F_NUM = font("DejaVuSans-Bold.ttf", 22)
F_FOOT = font("DejaVuSans.ttf", 19)


def wrap(draw, text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# (name, headline, star points in a 120x110 box, edges)
CELLS = [
    ("BRUSSELS DEADLOCK",
     "EU leaders fail to agree the 2028-34 budget after 12+ hours.",
     [(18, 20), (52, 8), (88, 26), (104, 62), (66, 84), (30, 70)],
     [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]),
    ("RED SEA FIRE",
     "Houthi strikes hit a Saudi refinery; tankers mined off Oman.",
     [(14, 74), (44, 34), (60, 66), (86, 18), (102, 58), (76, 92)],
     [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]),
    ("DRONE NIGHT",
     "Russia fires 155 drones at Ukraine; 110 are downed overnight.",
     [(12, 30), (46, 12), (80, 28), (108, 14), (92, 66), (48, 88)],
     [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]),
    ("PYONGYANG",
     "Kim tours nuclear-material plants, urges more tactical nuclear arms.",
     [(16, 60), (40, 22), (70, 44), (100, 16), (96, 78), (58, 94)],
     [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]),
    ("GAZA",
     "Israeli strikes kill 10 in Gaza, including a senior Hamas official.",
     [(14, 26), (48, 52), (84, 20), (104, 54), (70, 88), (34, 86)],
     [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]),
    ("LONDON CALL-UP",
     "UK tells 100,000 reservists to prepare for combat.",
     [(20, 16), (58, 34), (96, 12), (108, 56), (72, 84), (28, 76)],
     [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]),
    ("KINSHASA",
     "DR Congo Ebola outbreak passes 12,000 confirmed cases.",
     [(16, 40), (50, 14), (86, 34), (104, 70), (62, 92), (24, 82)],
     [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]),
]

NUMBERS = [("BRENT CRUDE", "~$97.71"), ("GOLD", "~$3,565"),
           ("DOW FUTURES", "+683 pts")]


def main():
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        r = int(NAVY_TOP[0] + (NAVY_BOT[0] - NAVY_TOP[0]) * t)
        g = int(NAVY_TOP[1] + (NAVY_BOT[1] - NAVY_TOP[1]) * t)
        b = int(NAVY_TOP[2] + (NAVY_BOT[2] - NAVY_TOP[2]) * t)
        for x in range(W):
            px[x, y] = (r, g, b)
    d = ImageDraw.Draw(img, "RGBA")

    # Background starfield (fixed seed).
    for _ in range(170):
        x = rng.randint(8, W - 8)
        y = rng.randint(8, H - 8)
        r = rng.choice([1, 1, 1, 2])
        a = rng.randint(60, 200)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 230, 255, a))

    # Gold frame.
    d.rectangle([14, 14, W - 15, H - 15], outline=GOLD + (255,), width=2)

    # Masthead.
    title = "THE WORLD IN ONE IMAGE"
    tw = d.textlength(title, font=F_MAST)
    d.text(((W - tw) / 2, 34), title, font=F_MAST, fill=WHITE)
    date = "Friday 27 November 2026"
    dw = d.textlength(date, font=F_DATE)
    d.text(((W - dw) / 2, 100), date, font=F_DATE, fill=GOLD)
    d.line([(120, 148), (W - 120, 148)], fill=GOLD + (255,), width=2)

    # Constellation grid: 2 cols x 4 rows.
    gx, gy = 36, 168
    cw, ch = 476, 184
    for i, (name, head, pts, edges) in enumerate(CELLS):
        col, row = i % 2, i // 2
        x0 = gx + col * cw
        y0 = gy + row * ch
        # Faint cell divider.
        if col == 1:
            d.line([(x0 - 8, y0 + 8), (x0 - 8, y0 + ch - 22)],
                   fill=(90, 120, 180, 110), width=1)
        # Constellation drawing (left of cell).
        ox, oy = x0 + 6, y0 + 34
        for a, b in edges:
            p1 = (ox + pts[a][0], oy + pts[a][1])
            p2 = (ox + pts[b][0], oy + pts[b][1])
            d.line([p1, p2], fill=LINE_BLUE + (200,), width=2)
        for (sx, sy) in pts:
            cx, cy = ox + sx, oy + sy
            d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7],
                      fill=STAR_BLUE + (60,))
            d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=WHITE)
        # Name + headline (right of cell).
        tx = x0 + 138
        d.text((tx, y0 + 12), name, font=F_NAME, fill=GOLD)
        lines = wrap(d, head, F_HEAD, cw - 138 - 14)
        yy = y0 + 48
        for ln in lines:
            d.text((tx, yy), ln, font=F_HEAD, fill=PALE)
            yy += 25

    # Numbers box in the 8th cell (bottom right).
    x0 = gx + cw
    y0 = gy + 3 * ch
    d.rectangle([x0 + 6, y0 + 10, x0 + cw - 16, y0 + ch - 22],
                outline=GOLD + (200,), width=1)
    d.text((x0 + 26, y0 + 22), "BY THE NUMBERS", font=F_NAME, fill=GOLD)
    yy = y0 + 60
    for label, val in NUMBERS:
        d.text((x0 + 26, yy), label, font=F_HEAD, fill=DIM)
        vw = d.textlength(val, font=F_NUM)
        d.text((x0 + cw - 26 - vw, yy - 2), val, font=F_NUM, fill=WHITE)
        yy += 34

    # Footer.
    foot = "Seven stories, one sky  ·  Charted from the day's reporting"
    fw = d.textlength(foot, font=F_FOOT)
    d.text(((W - fw) / 2, 962), foot, font=F_FOOT, fill=DIM)

    img.save(OUT, "PNG", optimize=True)


if __name__ == "__main__":
    main()
    print("wrote", OUT)
