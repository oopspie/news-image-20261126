"""Draw the 26 November 2026 world-news front page.

Pure Pillow, no network, no randomness, no clock: the same code always
writes the same bytes. Layout is a newspaper front page: a navy masthead
with the date, one big lead story (the Cairo tanker fire), and a 2x2 grid
of four more stories, each with a small hand-drawn pictogram.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 231)
NAVY = (31, 42, 68)
INK = (28, 28, 28)
RED = (179, 39, 30)
ORANGE = (232, 114, 42)
GOLD = (217, 164, 65)
TEAL = (46, 111, 106)
GREY = (120, 120, 114)
LIGHT = (255, 255, 255)

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
]


def load_font(bold, size):
    names = (
        ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"]
        if bold
        else ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"]
    )
    for d in FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


F_TITLE = load_font(True, 62)
F_DATE = load_font(False, 27)
F_KICKER = load_font(True, 20)
F_LEAD = load_font(True, 44)
F_LEAD_SUB = load_font(False, 25)
F_HEAD = load_font(True, 29)
F_SUB = load_font(False, 20)


def wrap(draw, text, font, max_w):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def center(draw, cx, y, text, font, fill):
    draw.text((cx - draw.textlength(text, font=font) / 2, y), text,
              font=font, fill=fill)


def star(draw, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -90 + i * 36
        rr = r if i % 2 == 0 else r * 0.45
        import math
        pts.append((cx + rr * math.cos(math.radians(ang)),
                    cy + rr * math.sin(math.radians(ang))))
    draw.polygon(pts, fill=fill)


def draw_tanker(draw, x0, y0, x1, y1):
    """Burning oil tanker: hull, containers, flames, smoke."""
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    # smoke
    for sx, sy, r in [(cx - 70, cy - 78, 16), (cx - 45, cy - 92, 20),
                      (cx - 15, cy - 84, 15)]:
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(150, 150, 145))
    # flames
    draw.polygon([(cx - 58, cy - 20), (cx - 38, cy - 86), (cx - 18, cy - 30),
                  (cx, cy - 96), (cx + 22, cy - 28), (cx + 42, cy - 78),
                  (cx + 60, cy - 20)], fill=ORANGE)
    draw.polygon([(cx - 34, cy - 20), (cx - 20, cy - 66), (cx - 2, cy - 26),
                  (cx + 16, cy - 70), (cx + 34, cy - 20)], fill=(240, 200, 40))
    # containers
    for i, c in enumerate([(46, 111, 106), (179, 39, 30), (217, 164, 65)]):
        draw.rectangle([cx - 96 + i * 40, cy - 52, cx - 60 + i * 40, cy - 22],
                       fill=c, outline=INK, width=2)
    # hull
    draw.polygon([(cx - 118, cy - 20), (cx + 118, cy - 20),
                  (cx + 96, cy + 34), (cx - 96, cy + 34)], fill=NAVY)
    draw.rectangle([cx - 118, cy - 20, cx + 118, cy - 8], fill=RED)
    # bridge
    draw.rectangle([cx + 78, cy - 58, cx + 112, cy - 20], fill=LIGHT,
                   outline=INK, width=2)
    # waves
    for wy in (cy + 52, cy + 66):
        for wx in range(x0 + 10, x1 - 10, 46):
            draw.arc([wx, wy - 8, wx + 34, wy + 8], 180, 360, fill=TEAL, width=3)


def draw_ship(draw, x0, y0, x1, y1):
    """Container ship with a red '14' tariff badge."""
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    for i, c in enumerate([(46, 111, 106), (179, 39, 30), (217, 164, 65),
                           (46, 111, 106)]):
        col = i % 3
        row = i // 3
        draw.rectangle([cx - 84 + col * 42, cy - 50 + row * 20,
                        cx - 46 + col * 42, cy - 32 + row * 20],
                       fill=c, outline=INK, width=2)
    draw.polygon([(cx - 110, cy - 6), (cx + 110, cy - 6),
                  (cx + 88, cy + 30), (cx - 88, cy + 30)], fill=NAVY)
    draw.rectangle([cx + 62, cy - 38, cx + 96, cy - 6], fill=LIGHT,
                   outline=INK, width=2)
    for wy in (cy + 40, cy + 50):
        for wx in range(x0 + 10, x1 - 10, 44):
            draw.arc([wx, wy - 7, wx + 32, wy + 7], 180, 360, fill=TEAL, width=3)
    # red badge with 14
    bx, by = x1 - 34, y0 + 24
    draw.ellipse([bx - 26, by - 26, bx + 26, by + 26], fill=RED, outline=LIGHT,
                 width=3)
    center(draw, bx, by - 15, "14", load_font(True, 26), LIGHT)


def draw_rocket(draw, x0, y0, x1, y1):
    """SpaceX-style rocket climbing past stars, with a gold coin."""
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    for sx, sy, r in [(x0 + 26, y0 + 14, 7), (x1 - 30, y0 + 34, 5),
                      (x0 + 52, y0 + 44, 4)]:
        star(draw, sx, sy, r, GOLD)
    # flame
    draw.polygon([(cx - 12, cy + 18), (cx, cy + 44), (cx + 12, cy + 18)],
                 fill=ORANGE)
    draw.polygon([(cx - 6, cy + 18), (cx, cy + 34), (cx + 6, cy + 18)],
                 fill=(240, 200, 40))
    # fins
    draw.polygon([(cx - 20, cy - 6), (cx - 33, cy + 18), (cx - 20, cy + 18)],
                 fill=RED)
    draw.polygon([(cx + 20, cy - 6), (cx + 33, cy + 18), (cx + 20, cy + 18)],
                 fill=RED)
    # body
    draw.rounded_rectangle([cx - 20, cy - 30, cx + 20, cy + 18], radius=10,
                           fill=LIGHT, outline=INK, width=3)
    draw.polygon([(cx - 20, cy - 28), (cx, cy - 48), (cx + 20, cy - 28)],
                 fill=RED)
    draw.ellipse([cx - 9, cy - 16, cx + 9, cy + 2], fill=(140, 190, 220),
                 outline=INK, width=2)
    # gold coin
    coin_x, coin_y = x1 - 34, y1 - 24
    draw.ellipse([coin_x - 20, coin_y - 20, coin_x + 20, coin_y + 20],
                 fill=GOLD, outline=(150, 105, 20), width=3)
    center(draw, coin_x, coin_y - 15, "$", load_font(True, 26), NAVY)


def draw_missile(draw, x0, y0, x1, y1):
    """Missile on its launcher with a red star."""
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    # body
    draw.rounded_rectangle([cx - 15, cy - 28, cx + 15, cy + 28], radius=8,
                           fill=(90, 95, 105), outline=INK, width=3)
    draw.polygon([(cx - 15, cy - 26), (cx, cy - 44), (cx + 15, cy - 26)],
                 fill=RED)
    draw.ellipse([cx - 8, cy - 14, cx + 8, cy + 2], fill=(140, 190, 220),
                 outline=INK, width=2)
    star(draw, cx, cy + 16, 10, RED)
    # launcher
    draw.rectangle([x0 + 16, cy + 34, x1 - 16, cy + 42], fill=GREY,
                   outline=INK, width=2)
    for wx in (x0 + 30, cx - 6, x1 - 46):
        draw.ellipse([wx, cy + 42, wx + 12, cy + 54], fill=INK)


def draw_balloon(draw, x0, y0, x1, y1):
    """Thanksgiving parade balloon under a rain cloud."""
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    # rain cloud
    for sx, sy, r in [(x1 - 52, y0 + 22, 13), (x1 - 32, y0 + 15, 16),
                      (x1 - 14, y0 + 25, 11)]:
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(150, 155, 165))
    for dx in (-48, -32, -16):
        draw.line([x1 + dx, y0 + 42, x1 + dx - 4, y0 + 54], fill=(70, 120, 190),
                  width=4)
    # balloon
    draw.ellipse([cx - 46, cy - 46, cx + 46, cy + 14], fill=RED,
                 outline=INK, width=3)
    draw.ellipse([cx - 18, cy - 46, cx + 18, cy + 14], fill=GOLD,
                 outline=INK, width=2)
    draw.polygon([(cx - 10, cy + 14), (cx + 10, cy + 14), (cx, cy + 28)],
                 fill=GOLD)
    # basket
    draw.rectangle([cx - 15, cy + 28, cx + 15, cy + 44], fill=(120, 80, 40),
                   outline=INK, width=2)
    # "100" badge
    bx, by = x0 + 32, y1 - 22
    draw.ellipse([bx - 24, by - 24, bx + 24, by + 24], fill=NAVY, outline=LIGHT,
                 width=3)
    center(draw, bx, by - 13, "100", load_font(True, 19), LIGHT)


def draw(path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # outer border
    d.rectangle([24, 24, 1000, 1000], outline=NAVY, width=4)
    d.rectangle([30, 30, 994, 994], outline=NAVY, width=1)

    # masthead
    d.rectangle([36, 36, 988, 134], fill=NAVY)
    center(d, 512, 52, "THE WORLD TODAY", F_TITLE, LIGHT)
    center(d, 512, 142, "Thursday, 26 November 2026", F_DATE, NAVY)
    d.line([36, 178, 988, 178], fill=NAVY, width=2)

    # ---- lead story: Cairo tanker fire ----
    d.rectangle([36, 192, 988, 452], outline=INK, width=2)
    draw_tanker(d, 56, 210, 340, 434)
    d.text((368, 206), "EGYPT  ·  DISASTER", font=F_KICKER, fill=RED)
    lead = wrap(d, "CAIRO RING ROAD INFERNO", F_LEAD, 988 - 368 - 20)
    y = 236
    for line in lead:
        d.text((368, y), line, font=F_LEAD, fill=INK)
        y += 52
    sub = wrap(d, "Fuel tanker crash sets a highway ablaze, killing at "
                  "least 31 people and injuring dozens more.",
               F_LEAD_SUB, 988 - 368 - 20)
    y += 8
    for line in sub:
        d.text((368, y), line, font=F_LEAD_SUB, fill=(60, 60, 60))
        y += 32

    # ---- 2x2 grid ----
    cells = [
        (36, 466, 500, 716, draw_ship, "TARIFFS HIT 14 NATIONS",
         "US proposes new duties on 14 trading partners, from China to the EU"),
        (524, 466, 988, 716, draw_rocket, "MUSK GIFTS SPACEX SHARES",
         "Every child in America to get two SpaceX shares, a gift worth over $18bn"),
        (36, 730, 500, 980, draw_missile, "KIM VOWS MORE NUKES",
         "North Korea to expand its nuclear arsenal after ignoring Trump's outreach"),
        (524, 730, 988, 980, draw_balloon, "PARADE WASHED OUT",
         "Macy's 100th Thanksgiving parade postponed as a huge storm hits New York"),
    ]
    for x0, y0, x1, y1, icon, head, sub in cells:
        d.rectangle([x0, y0, x1, y1], outline=INK, width=2)
        icon(d, x0 + 14, y0 + 6, x1 - 14, y0 + 116)
        head_lines = wrap(d, head, F_HEAD, x1 - x0 - 28)
        hy = y0 + 124
        for line in head_lines:
            center(d, (x0 + x1) // 2, hy, line, F_HEAD, INK)
            hy += 34
        sub_lines = wrap(d, sub, F_SUB, x1 - x0 - 36)
        for line in sub_lines:
            center(d, (x0 + x1) // 2, hy, line, F_SUB, (60, 60, 60))
            hy += 25

    img.save(path, "PNG")
    return path
