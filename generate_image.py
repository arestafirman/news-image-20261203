#!/usr/bin/env python3
"""Render the news-image-20261203 poster (1024x1024 PNG) from scratch.

Python 3 stdlib + PIL only. No network, no photos, no copyrighted assets:
every picture on the poster is drawn from PIL primitives (rects, ellipses,
polygons, lines, arcs). Output is fully deterministic.

Layout (1024 x 1024):
  masthead 0-104 | big numbers 108-156 | heroes 164-416
  tiles 424-632 | world map 640-724 | timeline 730-786
  briefs 792-936 | DATE CHECK 942-1018
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/noto"

PAPER = (246, 241, 231)   # broadsheet off-white
INK = (17, 17, 17)
RED = (179, 39, 30)
BLUE = (29, 78, 137)
GREY = (90, 86, 78)
LINE = (150, 144, 132)
CARD = (255, 255, 255)

def F(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)

SERIF_B = lambda s: F("NotoSerif-Bold.ttf", s)
SERIF = lambda s: F("NotoSerif-Regular.ttf", s)
SANS_B = lambda s: F("NotoSans-Bold.ttf", s)
SANS_SB = lambda s: F("NotoSans-SemiBold.ttf", s)
SANS = lambda s: F("NotoSans-Regular.ttf", s)
BLACK = lambda s: F("NotoSans-Black.ttf", s)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


def tw(text, font):
    return d.textlength(text, font=font)


def wrap(text, font, max_w):
    """Greedy word wrap, returns list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if tw(trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def center(y, text, font, fill=INK, x0=0, x1=W):
    d.text(((x0 + x1 - tw(text, font)) / 2, y), text, font=font, fill=fill)


def fit_text(text, font, max_w, max_lines=2):
    """Wrap text; if it still overflows, shrink font size until it fits."""
    size = font.size
    name = font.path
    while size > 7:
        f = ImageFont.truetype(name, size)
        lines = wrap(text, f, max_w)
        if len(lines) <= max_lines and all(tw(l, f) <= max_w for l in lines):
            return lines, f
        size -= 1
    f = ImageFont.truetype(name, size)
    return wrap(text, f, max_w)[:max_lines], f


# ---------------------------------------------------------------- masthead
d.rectangle([0, 0, W, 6], fill=INK)
center(14, "THE WORLD IN ONE DAY", SERIF_B(42))
center(62, "THURSDAY  3  DECEMBER  2026", BLACK(23))
center(90, "36 STORIES  \u2022  9 REGIONS  \u2022  EVERY STORY DATE-CHECKED",
       SANS_SB(12), fill=GREY)
d.line([8, 108, W - 8, 108], fill=INK, width=2)
d.line([8, 112, W - 8, 112], fill=INK, width=1)

# ------------------------------------------------------- strip: 6 big numbers
BIG = [
    ("33", "CIVILIANS KILLED IN 3 DAYS\nOF STRIKES ON UKRAINE"),
    ("850", "MAX LOK SABHA SEATS\nAFTER INDIA'S BILL"),
    ("2.05\u00b0C", "NOVEMBER ABOVE PRE-INDUSTRIAL\nFIRST MONTH EVER PAST 2\u00b0C"),
    ("224", "DEAD IN MIGRANT BOAT\nDISASTER OFF MAURITANIA"),
    ("500", "TROOPS TO GAZA\nWITHIN 60 DAYS"),
    ("3,915", "MISSING IN NEPAL FLOODS\nDECLARED DEAD"),
]
cell_w, gap = 164, 5
for i, (num, label) in enumerate(BIG):
    x0 = 8 + i * (cell_w + gap)
    d.rectangle([x0, 118, x0 + cell_w, 168], fill=CARD, outline=LINE, width=1)
    center(120, num, BLACK(25), fill=RED, x0=x0, x1=x0 + cell_w)
    ly = 147
    for ln in label.split("\n"):
        center(ly, ln, SANS_B(9), fill=INK, x0=x0, x1=x0 + cell_w)
        ly += 11

# ------------------------------------------------------------- hero artwork
# Each hero scene is drawn from primitives only, with a distinct palette
# and composition. Box = (x0, y0, x1, y1).

def hero_kyiv(x0, y0, x1, y1):
    """Bright morning sky over Kyiv: big mall hit, missile streaking in."""
    w, h = x1 - x0, y1 - y0
    # bright smoky-morning sky bands (light -> mid blue-grey)
    for i in range(6):
        d.rectangle([x0, y0 + i * h // 6, x1, y0 + (i + 1) * h // 6],
                    fill=(178 - i * 12, 190 - i * 10, 205 - i * 8))
    # low sun, top-left (clear of the number badge)
    d.ellipse([x0 + 48, y0 + 6, x0 + 88, y0 + 46], fill=(255, 220, 140))
    d.ellipse([x0 + 56, y0 + 14, x0 + 80, y0 + 38], fill=(255, 244, 200))
    # missile streaking down at the mall, BIG and in open sky: white smoke
    # trail + grey body + red nose + orange exhaust flame
    d.line([x0 + 302, y0 + 2, x0 + 248, y0 + 36], fill=(255, 255, 255), width=3)
    d.polygon([(x0 + 210, y0 + 73), (x0 + 201, y0 + 63), (x0 + 241, y0 + 29),
               (x0 + 251, y0 + 39)], fill=(235, 235, 240),
              outline=(120, 120, 125))
    d.polygon([(x0 + 206, y0 + 68), (x0 + 212, y0 + 74), (x0 + 200, y0 + 62)],
              fill=(200, 40, 30))
    d.polygon([(x0 + 241, y0 + 29), (x0 + 251, y0 + 39), (x0 + 270, y0 + 26),
               (x0 + 260, y0 + 18)], fill=(255, 150, 30))
    d.polygon([(x0 + 244, y0 + 32), (x0 + 250, y0 + 38), (x0 + 264, y0 + 28)],
              fill=(255, 220, 90))
    # distant skyline, mid-tone so the mall stands out
    for bx, bw, bh in [(0, 34, 42), (40, 26, 58), (72, 30, 36), (250, 30, 48),
                       (286, 36, 34)]:
        d.rectangle([x0 + bx, y1 - 26 - bh, x0 + bx + bw, y1 - 26],
                    fill=(110, 118, 135))
    # mall block, BIGGER: wider + taller, warm lit facade
    d.rectangle([x0 + 92, y1 - 108, x0 + 232, y1 - 26], fill=(196, 168, 120))
    d.rectangle([x0 + 92, y1 - 108, x0 + 232, y1 - 100], fill=(150, 120, 80))
    # broken roofline
    d.polygon([(x0 + 92, y1 - 108), (x0 + 140, y1 - 116), (x0 + 162, y1 - 108),
               (x0 + 188, y1 - 114), (x0 + 232, y1 - 108)], fill=(120, 95, 60))
    # big lit windows, three rows
    for wx in range(100, 224, 16):
        for wy in (y1 - 94, y1 - 70, y1 - 46):
            d.rectangle([x0 + wx, wy, x0 + wx + 9, wy + 12],
                        fill=(255, 214, 110) if (wx // 16) % 2 else (255, 244, 210))
    # fire burst at the broken roof — big, bright, clearly a blast
    d.ellipse([x0 + 132, y1 - 118, x0 + 192, y1 - 88], fill=(255, 120, 20))
    d.ellipse([x0 + 144, y1 - 110, x0 + 180, y1 - 92], fill=(255, 190, 60))
    d.ellipse([x0 + 154, y1 - 102, x0 + 170, y1 - 90], fill=(255, 240, 150))
    d.polygon([(x0 + 148, y1 - 96), (x0 + 158, y1 - 120), (x0 + 168, y1 - 96)],
              fill=(255, 210, 90))
    d.polygon([(x0 + 166, y1 - 96), (x0 + 176, y1 - 116), (x0 + 184, y1 - 96)],
              fill=(255, 160, 40))
    # smoke plumes, light grey against the bright sky
    for sx, sy, sr in [(150, 12, 11), (166, 8, 12), (180, 14, 9), (140, 20, 8)]:
        d.ellipse([x0 + sx - sr, y0 + sy - sr // 2, x0 + sx + sr, y0 + sy + sr // 2],
                  fill=(205, 203, 200))
    # street, lighter
    d.rectangle([x0, y1 - 26, x1, y1], fill=(96, 94, 100))
    for dx, dy in [(30, 8), (60, 14), (240, 6), (270, 16), (300, 10)]:
        d.rectangle([x0 + dx, y1 - dy, x0 + dx + 5, y1 - dy + 3], fill=(180, 170, 155))


def hero_india(x0, y0, x1, y1):
    """New Delhi: parliament dome, columns, tricolour band, 850-seat vote."""
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(250, 240, 214))
    # sun
    d.ellipse([x0 + w - 62, y0 + 8, x0 + w - 22, y0 + 48], fill=(244, 160, 40))
    # dome (top half of an ellipse)
    d.pieslice([x0 + 126, y0 + 8, x0 + 198, y0 + 76], 180, 360, fill=(196, 120, 40))
    d.rectangle([x0 + 158, y0 + 2, x0 + 166, y0 + 12], fill=(196, 120, 40))
    d.ellipse([x0 + 154, y0 - 2, x0 + 170, y0 + 10], fill=(220, 150, 50))
    # colonnade
    d.rectangle([x0 + 96, y0 + 42, x0 + 228, y1 - 34], fill=(232, 214, 176))
    for cx in range(104, 222, 18):
        d.rectangle([x0 + cx, y0 + 48, x0 + cx + 9, y1 - 40], fill=(250, 244, 224))
    d.rectangle([x0 + 96, y0 + 42, x0 + 228, y0 + 48], fill=(196, 120, 40))
    # steps
    for i in range(3):
        d.rectangle([x0 + 84 - i * 8, y1 - 34 + i * 6, x0 + 240 + i * 8,
                     y1 - 28 + i * 6], fill=(210, 190, 150))
    # tricolour band at the bottom
    d.rectangle([x0, y1 - 16, x1, y1 - 11], fill=(255, 153, 51))
    d.rectangle([x0, y1 - 11, x1, y1 - 6], fill=(255, 255, 255))
    d.rectangle([x0, y1 - 6, x1, y1], fill=(19, 136, 8))
    # ballot box + raised hands hint: small ballot slip
    d.rectangle([x0 + 20, y1 - 46, x0 + 56, y1 - 20], fill=(29, 78, 137))
    d.polygon([(x0 + 30, y1 - 52), (x0 + 46, y1 - 52), (x0 + 44, y1 - 40),
               (x0 + 32, y1 - 40)], fill=(255, 255, 255))


def hero_kim(x0, y0, x1, y1):
    """Bright Tianjin morning port: pale sky, big green train leaving."""
    w, h = x1 - x0, y1 - y0
    # bright morning sky bands (pale teal -> soft blue)
    for i in range(5):
        d.rectangle([x0, y0 + i * h // 5, x1, y0 + (i + 1) * h // 5],
                    fill=(168 - i * 14, 205 - i * 10, 212 - i * 8))
    # sun top-left (clear of the number badge)
    d.ellipse([x0 + 46, y0 + 6, x0 + 86, y0 + 46], fill=(255, 224, 150))
    d.ellipse([x0 + 54, y0 + 14, x0 + 78, y0 + 38], fill=(255, 244, 200))
    # skyline, mid teal so it reads against the pale sky
    for bx, bw, bh in [(0, 30, 40), (34, 22, 52), (60, 26, 34), (230, 28, 48),
                       (262, 30, 32), (296, 24, 44)]:
        d.rectangle([x0 + bx, y1 - 66 - bh, x0 + bx + bw, y1 - 66],
                    fill=(36, 96, 112))
    # port cranes, lighter steel blue
    for cx in (96, 200):
        d.rectangle([x0 + cx, y0 + 22, x0 + cx + 6, y1 - 66], fill=(52, 110, 128))
        d.line([x0 + cx, y0 + 26, x0 + cx + 52, y0 + 44], fill=(52, 110, 128), width=4)
        d.line([x0 + cx + 52, y0 + 44, x0 + cx + 52, y0 + 52], fill=(52, 110, 128), width=3)
        d.rectangle([x0 + cx + 46, y0 + 52, x0 + cx + 58, y0 + 64], fill=(230, 90, 40))
    # red flag on a pole
    d.rectangle([x0 + 150, y0 + 14, x0 + 153, y0 + 66], fill=(250, 250, 245))
    d.polygon([(x0 + 153, y0 + 14), (x0 + 178, y0 + 22), (x0 + 153, y0 + 30)],
              fill=(200, 30, 30))
    # platform band
    d.rectangle([x0, y1 - 66, x1, y1 - 58], fill=(150, 146, 138))
    # BIG train: tall green cars, white roof line, bright windows, red stripe
    for tx in range(8, 308, 46):
        d.rectangle([x0 + tx, y1 - 58, x0 + tx + 40, y1 - 28], fill=(28, 100, 70))
        d.rectangle([x0 + tx, y1 - 58, x0 + tx + 40, y1 - 54], fill=(240, 240, 235))
        for wx in range(tx + 4, tx + 36, 12):
            d.rectangle([x0 + wx, y1 - 50, x0 + wx + 8, y1 - 38],
                        fill=(255, 224, 130))
    d.rectangle([x0, y1 - 32, x1, y1 - 28], fill=(200, 30, 30))
    # ballast + rails
    d.rectangle([x0, y1 - 28, x1, y1], fill=(150, 146, 138))
    d.line([x0, y1 - 20, x1, y1 - 20], fill=(60, 58, 54), width=2)
    d.line([x0, y1 - 12, x1, y1 - 12], fill=(60, 58, 54), width=2)
    for rx in range(6, 320, 22):
        d.line([x0 + rx, y1 - 22, x0 + rx, y1 - 10], fill=(60, 58, 54), width=2)


# ------------------------------------------------------------------- heroes
HEROES = [
    ("1", "EUROPE", "CONFIRMED", hero_kyiv,
     "KYIV MALL HIT BY MISSILE",
     "4 killed, 26 hurt as a Russian missile struck the Oasis mall roof in "
     "Obolon \u2014 third straight day of strikes; 33 civilians dead in 3 days.",
     "Reuters \u2022 AP \u2022 Euronews",
     "The toll on civilians keeps rising."),
    ("2", "SOUTH ASIA", "CONFIRMED", hero_india,
     "INDIA VOTES 850 SEATS",
     "Rajya Sabha passes the bill 177\u201365: Lok Sabha ceiling rises 543 to "
     "850, a third of seats reserved for women \u2014 first redraw in ~50 years.",
     "Reuters \u2022 BarandBench \u2022 TBS",
     "Power redrawn for the next 50 years."),
    ("3", "EAST ASIA", "CONFIRMED", hero_kim,
     "KIM LEAVES CHINA",
     "Kim Jong Un ends his first state visit to China (1\u20133 Dec) with a "
     "Tianjin tour of the port and Haihe dairy; Beijing confirms the visit is over.",
     "AP \u2022 Reuters \u2022 AJP \u2022 KCNA",
     "China\u2013North Korea ties grow tighter."),
]
for i, (num, region, status, art, head, facts, src, why) in enumerate(HEROES):
    x0 = 8 + i * 342
    x1 = x0 + 324
    d.rectangle([x0, 172, x1, 416], fill=CARD, outline=LINE, width=1)
    art(x0 + 1, 173, x1 - 1, 295)
    # number badge
    d.ellipse([x0 + 10, 180, x0 + 38, 208], fill=RED)
    d.text((x0 + 19, 184), num, font=SANS_B(18), fill=(255, 255, 255))
    d.text((x0 + 10, 300), region + "  \u2022  " + status, font=SANS_B(11),
           fill=RED)
    lines, f = fit_text(head, SERIF_B(21), 304, 1)
    hy = 316
    for ln in lines:
        d.text((x0 + 10, hy), ln, font=f, fill=INK)
        hy += 24
    flines = wrap(facts, SANS(12), 304)
    fy = 346
    for ln in flines[:3]:
        d.text((x0 + 10, fy), ln, font=SANS(12), fill=INK)
        fy += 14
    d.text((x0 + 10, 390), "WHY IT MATTERS:", font=SANS_B(10), fill=RED)
    d.text((x0 + 10 + tw("WHY IT MATTERS: ", SANS_B(10)), 390), why,
           font=SANS(10), fill=INK)
    d.text((x0 + 10, 404), src, font=SANS(10), fill=GREY)

# ------------------------------------------------------------- tile artwork
# Mini scenes, 196 x 52 each, one distinct scene per tile.

def t_thermo(x0, y0, x1, y1):  # T4 November past 2C
    d.rectangle([x0, y0, x1, y1], fill=(20, 40, 70))
    d.ellipse([x0 + 14, y0 + 6, x0 + 62, y0 + 46], fill=(70, 130, 190))
    d.arc([x0 + 18, y0 + 10, x0 + 58, y0 + 42], 0, 360, fill=(200, 220, 240), width=2)
    d.rectangle([x0 + 78, y0 + 8, x0 + 86, y0 + 38], fill=(240, 240, 240))
    d.ellipse([x0 + 72, y0 + 34, x0 + 92, y0 + 50], fill=(230, 60, 40))
    d.rectangle([x0 + 80, y0 + 12, x0 + 84, y0 + 38], fill=(230, 60, 40))
    for gx in (104, 124, 144, 164):
        d.line([x0 + gx, y0 + 40, x0 + gx, y0 + 46], fill=(240, 120, 60), width=3)
    d.polygon([(x0 + 104, y0 + 40), (x0 + 130, y0 + 22), (x0 + 156, y0 + 28),
               (x0 + 182, y0 + 8)], fill=(255, 150, 50))
    d.ellipse([x0 + 176, y0 + 4, x0 + 184, y0 + 12], fill=(255, 150, 50))


def t_boat(x0, y0, x1, y1):  # T5 Mauritania boat
    d.rectangle([x0, y0, x1, y1], fill=(14, 48, 78))
    d.ellipse([x0 + 130, y0 + 4, x0 + 172, y0 + 34], fill=(240, 200, 90))
    d.polygon([(x0 + 60, y0 + 18), (x0 + 136, y0 + 18), (x0 + 128, y0 + 34),
               (x0 + 68, y0 + 34)], fill=(90, 60, 40))
    d.polygon([(x0 + 96, y0 + 18), (x0 + 96, y0 + 2), (x0 + 116, y0 + 18)],
              fill=(220, 220, 210))
    d.line([x0 + 96, y0 + 2, x0 + 96, y0 + 18], fill=(40, 30, 20), width=2)
    for wy in (y0 + 38, y0 + 44):
        for wx in range(0, 196, 24):
            d.arc([x0 + wx, wy - 4, x0 + wx + 20, wy + 6], 180, 360,
                  fill=(120, 180, 220), width=2)
    d.ellipse([x0 + 16, y0 + 26, x0 + 34, y0 + 44], fill=(230, 90, 40))
    d.ellipse([x0 + 21, y0 + 31, x0 + 29, y0 + 39], fill=(14, 48, 78))


def t_mine(x0, y0, x1, y1):  # T6 Hormuz mine CLAIM
    d.rectangle([x0, y0, x1, y1], fill=(60, 70, 60))
    d.rectangle([x0 + 8, y0 + 20, x0 + 120, y0 + 32], fill=(40, 40, 46))
    d.rectangle([x0 + 30, y0 + 10, x0 + 52, y0 + 20], fill=(60, 60, 66))
    d.rectangle([x0 + 84, y0 + 14, x0 + 96, y0 + 20], fill=(60, 60, 66))
    cx, cy, r = x0 + 158, y0 + 26, 13
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(30, 30, 34))
    for k in range(8):
        import math
        a = k * math.pi / 4
        d.line([cx + int(r * 0.8 * math.cos(a)), cy + int(r * 0.8 * math.sin(a)),
                cx + int((r + 7) * math.cos(a)), cy + int((r + 7) * math.sin(a))],
               fill=(30, 30, 34), width=2)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(230, 60, 40))
    d.polygon([(x0 + 176, y0 + 4), (x0 + 190, y0 + 4), (x0 + 183, y0 + 16)],
              fill=(255, 200, 40))
    d.text((x0 + 181, y0 + 6), "!", font=SANS_B(10), fill=INK)


def t_tents(x0, y0, x1, y1):  # T7 Gaza force
    d.rectangle([x0, y0, x1, y1], fill=(222, 200, 160))
    d.ellipse([x0 + 160, y0 + 4, x0 + 186, y0 + 28], fill=(244, 180, 60))
    for tx in (10, 66, 122):
        d.polygon([(x0 + tx, y0 + 40), (x0 + tx + 22, y0 + 16),
                   (x0 + tx + 44, y0 + 40)], fill=(240, 236, 224))
        d.polygon([(x0 + tx + 18, y0 + 40), (x0 + tx + 22, y0 + 30),
                   (x0 + tx + 26, y0 + 40)], fill=(120, 100, 80))
    d.rectangle([x0, y0 + 40, x1, y1], fill=(180, 150, 110))
    d.line([x0 + 8, y0 + 46, x0 + 60, y0 + 46], fill=(120, 95, 60), width=2)


def t_gavel(x0, y0, x1, y1):  # T8 Kim Keon Hee verdict
    d.rectangle([x0, y0, x1, y1], fill=(36, 52, 86))
    for cx in (24, 62, 100):
        d.rectangle([x0 + cx, y0 + 8, x0 + cx + 10, y0 + 42], fill=(220, 214, 196))
        d.rectangle([x0 + cx - 3, y0 + 6, x0 + cx + 13, y0 + 10], fill=(240, 234, 216))
    d.rectangle([x0 + 14, y0 + 42, x0 + 120, y0 + 48], fill=(240, 234, 216))
    d.rectangle([x0 + 138, y0 + 14, x0 + 168, y0 + 24], fill=(150, 110, 50))
    d.line([x0 + 153, y0 + 24, x0 + 168, y0 + 40], fill=(150, 110, 50), width=4)
    d.ellipse([x0 + 140, y0 + 38, x0 + 182, y0 + 46], fill=(120, 85, 40))


def t_tower(x0, y0, x1, y1):  # T9 Houthi strike on Saudi tower
    d.rectangle([x0, y0, x1, y1], fill=(30, 30, 40))
    d.rectangle([x0 + 24, y0 + 6, x0 + 66, y0 + 52], fill=(90, 92, 110))
    for wy in range(y0 + 10, y0 + 48, 10):
        for wx in (x0 + 30, x0 + 44, x0 + 56):
            d.rectangle([wx, wy, wx + 6, wy + 5], fill=(255, 210, 90))
    d.polygon([(x0 + 80, y0 + 20), (x0 + 110, y0 + 8), (x0 + 116, y0 + 16),
               (x0 + 86, y0 + 28)], fill=(200, 200, 200))
    d.ellipse([x0 + 118, y0 + 2, x0 + 146, y0 + 22], fill=(255, 120, 30))
    d.ellipse([x0 + 126, y0 + 8, x0 + 138, y0 + 18], fill=(255, 200, 80))
    for dx, dy in [(150, 30), (160, 36), (140, 40)]:
        d.rectangle([x0 + dx, y0 + dy, x0 + dx + 4, y0 + dy + 4], fill=(180, 170, 150))


def t_medal(x0, y0, x1, y1):  # T10 Nobel chair ousted
    d.rectangle([x0, y0, x1, y1], fill=(24, 60, 60))
    d.ellipse([x0 + 76, y0 + 4, x0 + 120, y0 + 48], fill=(230, 180, 60))
    d.ellipse([x0 + 84, y0 + 12, x0 + 112, y0 + 40], fill=(250, 210, 90))
    d.text((x0 + 92, y0 + 14), "N", font=SERIF_B(22), fill=(120, 85, 20))
    d.polygon([(x0 + 88, y0 + 46), (x0 + 96, y0 + 46), (x0 + 92, y0 + 52)],
              fill=(179, 39, 30))
    d.polygon([(x0 + 100, y0 + 46), (x0 + 108, y0 + 46), (x0 + 104, y0 + 52)],
              fill=(29, 78, 137))
    for lx in (40, 150):
        d.arc([x0 + lx - 18, y0 + 8, x0 + lx + 18, y0 + 44], 0, 360,
              fill=(120, 180, 120), width=2)


def t_flood(x0, y0, x1, y1):  # T11 Nepal floods
    d.rectangle([x0, y0, x1, y1], fill=(120, 140, 150))
    for hx in (14, 78, 142):
        d.polygon([(x0 + hx, y0 + 22), (x0 + hx + 18, y0 + 8),
                   (x0 + hx + 36, y0 + 22)], fill=(150, 60, 40))
        d.rectangle([x0 + hx + 4, y0 + 22, x0 + hx + 32, y0 + 34],
                    fill=(220, 210, 190))
    d.rectangle([x0, y0 + 34, x1, y1], fill=(30, 90, 140))
    for wy in (y0 + 38, y0 + 45):
        for wx in range(0, 196, 28):
            d.arc([x0 + wx, wy - 4, x0 + wx + 22, wy + 6], 180, 360,
                  fill=(180, 220, 245), width=2)


def t_embassy(x0, y0, x1, y1):  # T12 Germany summons Russia
    d.rectangle([x0, y0, x1, y1], fill=(200, 205, 210))
    d.rectangle([x0 + 60, y0 + 10, x0 + 136, y0 + 48], fill=(240, 238, 230))
    d.polygon([(x0 + 56, y0 + 12), (x0 + 98, y0 - 2), (x0 + 140, y0 + 12)],
              fill=(120, 40, 40))
    for cx in (70, 90, 110, 128):
        d.rectangle([x0 + cx, y0 + 16, x0 + cx + 6, y0 + 48], fill=(180, 175, 165))
    d.rectangle([x0 + 20, y0 + 8, x0 + 22, y0 + 48], fill=(90, 86, 78))
    d.polygon([(x0 + 22, y0 + 8), (x0 + 46, y0 + 13), (x0 + 22, y0 + 18)],
              fill=(255, 204, 0))
    d.polygon([(x0 + 150, y0 + 30), (x0 + 176, y0 + 22), (x0 + 182, y0 + 30),
               (x0 + 156, y0 + 38)], fill=(120, 120, 120))


def t_quake(x0, y0, x1, y1):  # T13 LA quake M4.0
    d.rectangle([x0, y0, x1, y1], fill=(245, 240, 228))
    d.rectangle([x0 + 8, y0 + 8, x0 + 188, y0 + 44], fill=(255, 255, 255),
                outline=(150, 144, 132))
    pts = [(12, 26), (30, 26), (38, 14), (46, 38), (54, 20), (62, 32), (70, 26),
           (86, 26), (94, 10), (102, 42), (110, 18), (118, 30), (126, 26),
           (150, 26), (158, 18), (166, 34), (174, 26), (184, 26)]
    d.line([(x0 + px, y0 + py) for px, py in pts], fill=(179, 39, 30), width=2)
    d.line([x0, y0 + 48, x0 + 60, y1 - 4, x0 + 120, y0 + 46, x1, y1 - 6],
           fill=(90, 86, 78), width=2)

TILES = [
    ("4", "GLOBAL", "REPORTED", t_thermo, "NOVEMBER PAST 2\u00b0C",
     "2.05\u00b0C above pre-industrial \u2014 first month ever past 2\u00b0C."),
    ("5", "AFRICA", "CONFIRMED", t_boat, "224 DEAD OFF MAURITANIA",
     "Migrant boat from Senegal sank; 395 aboard, 171 survived."),
    ("6", "MIDDLE EAST", "CLAIM", t_mine, "HORMUZ MINE CLAIM",
     "IRGC claims a tanker hit a mine; no ship named, no proof."),
    ("7", "MIDDLE EAST", "CONFIRMED", t_tents, "GAZA FORCE: 500 IN 60 DAYS",
     "Up to 500 troops to Rafah in 60 days; Morocco, Kosovo, Albania in."),
    ("8", "EAST ASIA", "CONFIRMED", t_gavel, "KIM KEON HEE: 5 YEARS STANDS",
     "Top court upholds ex-first lady's 5-year term; total now 9 years."),
    ("9", "MIDDLE EAST", "REPORTED", t_tower, "HOUTHI STRIKE KILLS 4",
     "Syrian navy chief + 3 officers dead in Saudi; debris hits Riyadh tower."),
    ("10", "EUROPE", "CONFIRMED", t_medal, "NOBEL CHAIR OUSTED",
     "Labour ends Frydnes's term \u2014 first in the prize's 125 years."),
    ("11", "SOUTH ASIA", "CONFIRMED", t_flood, "NEPAL: 3,915 DECLARED DEAD",
     "Missing since August floods declared dead; death certificates open."),
    ("12", "EUROPE", "CONFIRMED", t_embassy, "GERMANY SUMMONS RUSSIA",
     "Berlin summons envoy after its Kyiv embassy was damaged in strikes."),
    ("13", "AMERICAS", "CONFIRMED", t_quake, "M4.0 SHAKES LA",
     "Off Manhattan Beach 20:05 UTC; felt across the LA basin, no damage."),
]
for i, (num, region, status, art, head, fact) in enumerate(TILES):
    row, col = divmod(i, 5)
    x0 = 8 + col * 202
    y0 = 424 + row * 108
    x1, y1 = x0 + 196, y0 + 104
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=LINE, width=1)
    art(x0 + 1, y0 + 1, x1 - 1, y0 + 49)
    d.ellipse([x0 + 6, y0 + 6, x0 + 26, y0 + 26], fill=INK)
    d.text((x0 + 16 - tw(num, SANS_B(13)) / 2, y0 + 8), num, font=SANS_B(13),
           fill=(255, 255, 255))
    tag = "CLAIM" if status == "CLAIM" else status
    tag_w = tw(tag, SANS_B(9)) + 8
    d.rectangle([x1 - 8 - tag_w, y0 + 6, x1 - 8, y0 + 20],
                fill=RED if status == "CLAIM" else INK)
    d.text((x1 - 12 - tw(tag, SANS_B(9)), y0 + 8), tag, font=SANS_B(9),
           fill=(255, 255, 255))
    hlines, hf = fit_text(head, SANS_B(12), 184, 2)
    hy = y0 + 52
    for ln in hlines:
        d.text((x0 + 6, hy), ln, font=hf, fill=INK)
        hy += 13
    flines = wrap(fact, SANS(9), 184)
    fy = hy + 2
    for ln in flines[:2]:
        d.text((x0 + 6, fy), ln, font=SANS(9), fill=GREY)
        fy += 11

# ---------------------------------------------------------------- world map
# Flat strip map: continents as simplified polygons, solid fill,
# one big red numbered pin per region (count inside the pin).
MAP_Y0, MAP_Y1 = 656, 714
d.text((8, 642), "WHERE THE NEWS HAPPENED \u2014 36 STORIES, 9 REGIONS",
       font=SANS_B(11), fill=INK)
CONTINENTS = [
    # North America
    [(0.02, 0.08), (0.10, 0.02), (0.16, 0.06), (0.20, 0.12), (0.22, 0.24),
     (0.18, 0.32), (0.14, 0.30), (0.10, 0.22), (0.04, 0.16)],
    # Greenland
    [(0.235, 0.02), (0.275, 0.03), (0.265, 0.12), (0.23, 0.09)],
    # South America
    [(0.215, 0.38), (0.265, 0.34), (0.29, 0.46), (0.26, 0.66), (0.225, 0.62),
     (0.20, 0.46)],
    # Europe
    [(0.455, 0.06), (0.515, 0.03), (0.54, 0.13), (0.50, 0.18), (0.455, 0.13)],
    # Africa
    [(0.46, 0.26), (0.535, 0.22), (0.575, 0.30), (0.56, 0.50), (0.52, 0.63),
     (0.48, 0.56), (0.45, 0.38)],
    # Asia (incl. Middle East)
    [(0.54, 0.03), (0.74, 0.02), (0.85, 0.08), (0.88, 0.16), (0.80, 0.26),
     (0.70, 0.30), (0.62, 0.22), (0.575, 0.12)],
    # SE Asia islands
    [(0.72, 0.33), (0.80, 0.31), (0.82, 0.39), (0.74, 0.41)],
    # Australia
    [(0.80, 0.56), (0.88, 0.54), (0.90, 0.63), (0.84, 0.69), (0.79, 0.63)],
]
# continents: solid warm-sand fill so the map reads at 300px
for poly in CONTINENTS:
    d.polygon([(8 + px * 1008, MAP_Y0 + py * (MAP_Y1 - MAP_Y0))
               for px, py in poly], fill=(203, 192, 170),
              outline=(146, 136, 118))

# pins: (x frac, y frac, label, count) — big red pins, count in white
PINS = [
    (0.47, 0.09, "EUROPE", 8),
    (0.13, 0.18, "AMERICAS", 6),
    (0.60, 0.22, "MIDDLE EAST", 6),
    (0.53, 0.45, "AFRICA", 4),
    (0.68, 0.19, "SOUTH ASIA", 3),
    (0.77, 0.36, "SE ASIA", 3),
    (0.84, 0.12, "EAST ASIA", 3),
    (0.86, 0.62, "OCEANIA", 2),
    (0.35, 0.45, "GLOBAL", 1),
]
for px, py, _lab, n in PINS:
    cx, cy = 8 + px * 1008, MAP_Y0 + py * (MAP_Y1 - MAP_Y0)
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=RED,
              outline=(255, 255, 255), width=2)
    num = str(n)
    d.text((cx - tw(num, SANS_B(14)) / 2, cy - 10), num, font=SANS_B(14),
           fill=(255, 255, 255))
leg_x = 8
for _px, _py, lab, n in PINS:
    d.ellipse([leg_x, 718, leg_x + 8, 726], fill=RED)
    txt = "%s %d" % (lab, n)
    d.text((leg_x + 11, 716), txt, font=SANS_B(10), fill=INK)
    leg_x += 11 + tw(txt, SANS_B(10)) + 14
d.text((leg_x, 716), "TOTAL 36", font=SANS_B(10), fill=RED)

# ----------------------------------------------------------------- timeline
d.text((8, 732), "THURSDAY IN UTC \u2014 SEVEN MOMENTS", font=SANS_B(11), fill=INK)
TL = [
    ("02:00", "Kim Keon Hee\nverdict upheld"),
    ("02:21", "Mackay quake\nM4.9, Australia"),
    ("08:48", "Kim's China\nvisit ends"),
    ("10:59", "Alaska quake\nM5.7"),
    ("16:03", "Tonga quake\nM4.9"),
    ("16:16", "UAE quits\nSudan Quad"),
    ("20:05", "LA quake M4.0\nManhattan Beach"),
]
d.line([60, 764, 964, 764], fill=INK, width=2)
for i, (t, lab) in enumerate(TL):
    cx = 80 + i * 144
    d.ellipse([cx - 6, 758, cx + 6, 770], fill=RED, outline=(255, 255, 255), width=2)
    center(744, t, SANS_B(12), fill=RED, x0=cx - 70, x1=cx + 70)
    ly = 774
    for ln in lab.split("\n"):
        center(ly, ln, SANS(9), fill=GREY, x0=cx - 70, x1=cx + 70)
        ly += 11

# ------------------------------------------------------------------- briefs
d.text((8, 800), "ALSO ON THURSDAY 3 DECEMBER", font=SANS_B(12), fill=INK)
d.line([8, 814, W - 8, 814], fill=INK, width=1)
BRIEFS_L = [
    ("B14", "Denmark\u2013France \u2014 Nuclear deterrence pact signed in Paris."),
    ("B15", "EU visa \u2014 Ministers agree tighter visa curbs for Russians."),
    ("B16", "Kaliningrad transcript \u2014 UK & France reject its authenticity."),
    ("B17", "Spain \u2014 Post-election coalition talks go on; PP\u2013Vox 185 seats."),
    ("B18", "France \u2014 Le Pen: would undo recognition of Palestine if elected."),
    ("B19", "Nvidia \u2014 CEO Jensen Huang testifies to US Senate on China."),
    ("B20", "Europa Clipper \u2014 NASA probe swings past Earth toward Jupiter."),
    ("B21", "Brazil \u2014 Lula signs amendment creating Public Security Ministry."),
    ("B22", "Mercosur \u2014 Montevideo summit; Brazil eyes Canada trade deal."),
    ("B23", "Mexico quake \u2014 M4.8 off Puerto Madero, 09:41 UTC."),
    ("B24", "Gaza storm \u2014 Winter storm floods 20,000+ refugee tents."),
    ("B25", "Israel \u2014 Eisenkot again positioned to challenge Netanyahu."),
]
BRIEFS_R = [
    ("B26", "Hormuz LNG \u2014 LNG carrier hit by projectile in the strait."),
    ("B27", "Nigeria \u2014 Revenge killings in Borgu leave 52+ dead in two days."),
    ("B28", "DR Congo \u2014 First Ebola Bundibugyo vaccine doses given in Ituri."),
    ("B29", "Sudan \u2014 UAE quits Quad; under 70,000 left in El Fasher."),
    ("B30", "ASEAN\u2013India \u2014 First maritime tourism meet opens in Andaman."),
    ("B31", "Trilateral defense \u2014 Philippines, Japan, Australia meet virtually."),
    ("B32", "Myanmar \u2014 Junta rejects ASEAN representation curbs."),
    ("B33", "Malaysia \u2014 Security patrols stepped up on Thai border."),
    ("B34", "China stealth \u2014 AVIC shows light single-engine stealth jet."),
    ("B35", "Fiji aid \u2014 Australia commits FJ$4m+ for drought & El Ni\u00f1o."),
    ("B36", "Fonterra \u2014 Q1 profit NZ$498m, up 86%."),
]
for col, items in ((8, BRIEFS_L), (520, BRIEFS_R)):
    y = 820
    for tag, text in items:
        d.text((col, y), tag, font=SANS_B(10), fill=RED)
        d.text((col + 30, y), text, font=SANS(10), fill=INK)
        y += 10

# --------------------------------------------------------------- DATE CHECK
d.rectangle([8, 950, W - 8, 1018], fill=(255, 255, 255), outline=INK, width=2)
d.text((16, 956), "DATE CHECK", font=SANS_B(12), fill=RED)
d.text((16, 972), "All 36 stories date-checked against 2 sources;",
       font=SANS(10), fill=INK)
d.text((16, 984), "heroes triple-checked. Nothing stale in a hero.",
       font=SANS(10), fill=INK)
d.text((448, 956), "LEFT OUT ON PURPOSE \u2014 NOT 3 DECEMBER",
       font=SANS_B(10), fill=INK)
LEFT_OUT = [
    "Epstein Act II \u2014 Senate 2 Dec",
    "SCOTUS AR-15 hearing \u2014 2 Dec",
    "Lok Sabha vote \u2014 1 Dec",
    "Spain election \u2014 29 Nov",
    "Binance hack $6.3bn \u2014 29 Nov",
    "Kim arrives in Beijing \u2014 1 Dec",
    "German embassy hit \u2014 2 Dec",
    "Tonga M5.1 quake \u2014 2 Dec",
]
for i, item in enumerate(LEFT_OUT):
    col = 448 + (i // 4) * 284
    row = i % 4
    d.text((col, 972 + row * 11), "\u2022 " + item, font=SANS(9), fill=GREY)

# -------------------------------------------------------------------- frame
d.rectangle([4, 4, W - 5, H - 5], outline=INK, width=2)

img.save("entry.png", "PNG", optimize=True)
print("saved entry.png", img.size)
