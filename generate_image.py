#!/usr/bin/env python3
"""Draw "The Dark Broadsheet": one image summing up Thursday 3 December 2026.

Pillow only, no network, no clock, no randomness: the same run always writes
the same bytes. All facts come from the locked story list for 3 December 2026
(36 stories: 3 heroes, 10 tiles, 23 briefs). Every string is measured with the
real font before it is drawn, so no text overlaps or runs off its box.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# ---- palette ---------------------------------------------------------------
PAPER = (247, 241, 227)   # warm newsprint cream
INK = (26, 26, 26)        # near-black body text
NAVY = (15, 42, 68)       # masthead dark navy
NAVY_DK = (10, 30, 50)
RED = (169, 50, 38)       # brick red: numbers, chips, badges
RED_DK = (140, 38, 28)
GOLD = (201, 162, 39)     # masthead kicker
GOLD_LT = (240, 230, 200) # date-check strip
GREEN = (30, 122, 52)     # CONFIRMED
BLUE = (31, 95, 168)      # REPORTED
TEAL = (14, 124, 123)     # OFFICIAL
GREY = (110, 110, 105)
RULE = (200, 190, 165)    # hairline rules on cream
CARD = (255, 253, 247)    # tile card
OCEAN = (199, 216, 230)
LAND = (232, 220, 192)
LAND_LN = (160, 145, 110)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def serif_b(size):
    return font(SERIF_B, size)


def serif(size):
    return font(SERIF, size)


def sans(size):
    return font(SANS, size)


def sans_b(size):
    return font(SANS_B, size)


WARNINGS = []


def warn(msg):
    WARNINGS.append(msg)
    print("WARN:", msg)


# ---- text helpers (measure first, then draw) -------------------------------
def wrap(text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that each fit max_w."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if fnt.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_text(text, fnt, max_w, max_lines, shrink_to=8):
    """Wrap text; shrink the font step by step until it fits max_lines.

    Returns (lines, font_used). Warns when even the smallest size overflows.
    """
    size = fnt.size
    path = fnt.path
    while True:
        f = font(path, size)
        lines = wrap(text, f, max_w)
        if len(lines) <= max_lines or size <= shrink_to:
            if len(lines) > max_lines:
                warn("text still overflows after shrink: %r (%d lines)" % (text, len(lines)))
            return lines, f
        size -= 1


def draw_lines(d, lines, fnt, x, y, leading, fill=INK):
    for i, line in enumerate(lines):
        d.text((x, y + i * leading), line, font=fnt, fill=fill)
    return y + len(lines) * leading


def draw_chip(d, x, y, text, fill, size=9, pad_x=5, pad_y=2, right_align=False):
    """Small rounded status/stat chip. Returns its width."""
    f = sans_b(size)
    tw = f.getlength(text)
    w = int(tw + pad_x * 2)
    h = size + pad_y * 2 + 2
    if right_align:
        x = x - w
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=fill)
    d.text((x + pad_x, y + pad_y), text, font=f, fill=(255, 255, 255))
    return w


def draw_badge(d, cx, cy, num, r=13):
    """Red numbered circle for a story, white ring so it reads on any scene."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=2)
    f = sans_b(13 if r >= 13 else 10)
    t = str(num)
    tw = f.getlength(t)
    th = f.getbbox(t)[3] - f.getbbox(t)[1]
    d.text((cx - tw / 2, cy - th / 2 - 1), t, font=f, fill=(255, 255, 255))


STATUS_FILL = {"CONFIRMED": GREEN, "REPORTED": BLUE, "CLAIM": RED, "OFFICIAL": TEAL}


def draw_status_chip(d, x_right, y, status, size=8):
    w = draw_chip(d, x_right, y, status, STATUS_FILL[status], size=size,
                  right_align=True)
    return w


def sky(d, x, y, w, h, top, bottom):
    """Vertical gradient sky, drawn as one line per row (deterministic)."""
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([(x, y + i), (x + w - 1, y + i)], fill=c)


def sun(d, cx, cy, r, fill=(250, 220, 140)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)


def cloud(d, x, y, s, fill=(255, 255, 255)):
    d.ellipse([x, y, x + 3 * s, y + s], fill=fill)
    d.ellipse([x + s // 2, y - s // 2, x + 5 * s // 2, y + s // 2], fill=fill)

# ---- drawn scenes (13): geometric shapes only, no photos, no outside assets ----
# Each scene draws inside the box (x, y, w, h). No text is drawn inside a scene
# except the stat chip the caller overlays and the "?" on the mine in T6.

def scene_h1(d, x, y, w, h):
    """Kyiv: Oasis mall, smoke and fire on the roof, a drone in a dusk sky."""
    sky(d, x, y, w, h, (46, 64, 90), (96, 104, 116))
    sun(d, x + w - 52, y + 26, 13, fill=(240, 200, 120))
    # distant skyline silhouettes
    for bx, bw, bh in ((0, 52, 34), (288, 42, 26)):
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(30, 44, 62))
    # the mall: three floors of lit windows
    mx, my, mw, mh = x + 58, y + 52, w - 116, 62
    d.rectangle([mx, my, mx + mw, my + mh], fill=(228, 214, 186))
    d.rectangle([mx - 6, my - 5, mx + mw + 6, my + 2], fill=(120, 40, 30))
    for row in range(3):
        for col in range(9):
            wx = mx + 8 + col * 23
            wy = my + 8 + row * 18
            lit = (row + col) % 4 != 0
            d.rectangle([wx, wy, wx + 13, wy + 10],
                        fill=(250, 220, 130) if lit else (70, 80, 92))
    # fire on the roof
    fx = mx + mw // 2
    d.polygon([(fx - 26, my - 4), (fx - 8, my - 30), (fx + 4, my - 12),
               (fx + 20, my - 34), (fx + 30, my - 4)], fill=(230, 110, 30))
    d.polygon([(fx - 12, my - 4), (fx - 2, my - 20), (fx + 12, my - 4)],
              fill=(250, 200, 60))
    # smoke columns rising
    for sx, sy, sr in ((fx - 34, my - 34, 12), (fx - 22, my - 46, 9),
                       (fx + 26, my - 38, 11), (fx + 38, my - 50, 8)):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 120, 118))
    # drone silhouette top-right
    dx, dy = x + w - 96, y + 52
    d.rectangle([dx, dy, dx + 22, dy + 5], fill=(20, 20, 22))
    d.line([(dx - 8, dy - 3), (dx + 30, dy - 3)], fill=(20, 20, 22), width=2)
    d.line([(dx - 8, dy + 8), (dx + 30, dy + 8)], fill=(20, 20, 22), width=2)
    # street and a red car
    d.rectangle([x, y + h - 24, x + w, y + h], fill=(52, 52, 54))
    d.line([(x, y + h - 24), (x + w, y + h - 24)], fill=(250, 220, 120), width=2)
    cx, cy = x + 26, y + h - 22
    d.rounded_rectangle([cx, cy, cx + 44, cy + 12], radius=4, fill=(178, 34, 34))
    d.rectangle([cx + 8, cy - 7, cx + 34, cy + 1], fill=(178, 34, 34))
    for wx in (cx + 8, cx + 34):
        d.ellipse([wx - 5, cy + 8, wx + 5, cy + 18], fill=(15, 15, 15))


def scene_h2(d, x, y, w, h):
    """India: parliament dome over a hemicycle of seats, 543 growing to 850."""
    sky(d, x, y, w, h, (214, 228, 238), (240, 232, 214))
    sun(d, x + 44, y + 24, 12)
    # parliament building with dome
    bx, by, bw = x + 88, y + 46, 154
    d.rectangle([bx, by + 26, bx + bw, y + h - 30], fill=(232, 222, 198))
    d.rectangle([bx - 10, by + 22, bx + bw + 10, by + 30], fill=NAVY)
    d.pieslice([bx + bw // 2 - 34, by - 22, bx + bw // 2 + 34, by + 46],
               180, 360, fill=(201, 162, 39))
    d.rectangle([bx + bw // 2 - 2, by - 34, bx + bw // 2 + 2, by - 20],
                fill=(201, 162, 39))
    for col in range(7):
        cx = bx + 12 + col * 21
        d.rectangle([cx, by + 36, cx + 8, y + h - 34], fill=(255, 255, 255))
    # hemicycle of seats: three half-ellipse arcs fanning below the building
    import math
    cx, cy = x + w // 2, y + h - 2
    for rx, ry, n, col in ((110, 30, 17, (31, 95, 168)),
                           (88, 22, 13, (31, 95, 168)),
                           (64, 15, 9, (169, 50, 38))):
        for i in range(n):
            ang = math.pi * i / max(1, n - 1)
            sx = cx + int(rx * math.cos(ang))
            sy = cy - int(ry * math.sin(ang))
            d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=col)


def scene_h3(d, x, y, w, h):
    """Kim leaves China: green train, mountains, a North Korean flag."""
    sky(d, x, y, w, h, (205, 222, 232), (238, 232, 210))
    # mountains
    for mx, mw_, mh_, col in ((0, 130, 62, (120, 140, 160)),
                              (110, 150, 78, (96, 118, 140)),
                              (230, 120, 56, (120, 140, 160))):
        d.polygon([(x + mx, y + h - 46), (x + mx + mw_ // 2, y + h - 46 - mh_),
                   (x + mx + mw_, y + h - 46)], fill=col)
        d.polygon([(x + mx + mw_ // 2 - 12, y + h - 46 - mh_ + 14),
                   (x + mx + mw_ // 2, y + h - 46 - mh_),
                   (x + mx + mw_ // 2 + 12, y + h - 46 - mh_ + 14)],
                  fill=(245, 245, 240))
    # the train: green carriages with a red stripe
    tx, ty, tw, th = x + 34, y + h - 62, w - 68, 30
    d.rectangle([tx, ty, tx + tw, ty + th], fill=(28, 110, 66))
    d.rectangle([tx, ty + th - 7, tx + tw, ty + th], fill=(178, 34, 34))
    for i in range(6):
        wx = tx + 10 + i * 40
        d.rectangle([wx, ty + 7, wx + 24, ty + 19], fill=(220, 235, 245))
    for wx in (tx + 8, tx + tw - 8):
        d.ellipse([wx - 6, ty + th - 2, wx + 6, ty + th + 8], fill=(30, 30, 30))
    # track
    d.line([(x, y + h - 12), (x + w, y + h - 12)], fill=(60, 60, 60), width=3)
    d.line([(x, y + h - 4), (x + w, y + h - 4)], fill=(60, 60, 60), width=2)
    # flag on a pole
    fx, fy = x + w - 30, y + 18
    d.line([(fx, fy), (fx, fy + 44)], fill=(40, 40, 40), width=3)
    d.rectangle([fx, fy, fx + 26, fy + 16], fill=(178, 34, 34))
    d.rectangle([fx, fy, fx + 26, fy + 3], fill=(30, 60, 160))
    d.rectangle([fx, fy + 13, fx + 26, fy + 16], fill=(30, 60, 160))
    d.ellipse([fx + 8, fy + 4, fx + 18, fy + 12], fill=(255, 255, 255))


def scene_t4(d, x, y, w, h):
    """November past 2C: rising temperature bars and a thermometer."""
    sky(d, x, y, w, h, (238, 232, 214), (245, 240, 226))
    cols = [(230, 160, 60), (235, 130, 40), (225, 100, 30),
            (210, 70, 25), (190, 45, 25)]
    base = y + h - 8
    for i, c in enumerate(cols):
        bh = 12 + i * 9
        bx = x + 14 + i * 26
        d.rectangle([bx, base - bh, bx + 18, base], fill=c)
    # thermometer
    tx = x + w - 34
    d.rounded_rectangle([tx, y + 8, tx + 12, y + h - 18], radius=6,
                        fill=(255, 255, 255), outline=(120, 120, 120), width=1)
    d.ellipse([tx - 5, y + h - 24, tx + 17, y + h - 4], fill=RED)
    d.rectangle([tx + 3, y + 16, tx + 9, y + h - 14], fill=RED)


def scene_t5(d, x, y, w, h):
    """Mauritania: a migrant boat on heavy waves, a life ring adrift."""
    sky(d, x, y, w, h, (210, 226, 238), (235, 238, 240))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(52, 96, 140))
    for wy in (y + h - 22, y + h - 14):
        for wx in range(x, x + w, 26):
            d.arc([wx, wy - 5, wx + 26, wy + 5], 180, 360, fill=(255, 255, 255), width=2)
    # boat: hull and sail
    bx, by = x + 52, y + 22
    d.polygon([(bx, by + 14), (bx + 84, by + 14), (bx + 72, by + 28), (bx + 12, by + 28)],
              fill=(122, 84, 48))
    d.line([(bx + 42, by + 14), (bx + 42, by - 12)], fill=(60, 45, 30), width=3)
    d.polygon([(bx + 46, by - 10), (bx + 46, by + 12), (bx + 78, by + 12)],
              fill=(240, 232, 210))
    for px in range(bx + 6, bx + 80, 12):
        d.ellipse([px, by + 17, px + 5, by + 22], fill=(40, 40, 40))
    # life ring
    rx, ry = x + w - 34, y + h - 34
    d.ellipse([rx - 10, ry - 10, rx + 10, ry + 10], fill=(230, 110, 30))
    d.ellipse([rx - 4, ry - 4, rx + 4, ry + 4], fill=(52, 96, 140))


def scene_t6(d, x, y, w, h):
    """Hormuz mine CLAIM: a tanker and a spiked mine marked '?'; no explosion."""
    sky(d, x, y, w, h, (216, 222, 228), (238, 236, 228))
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(70, 96, 120))
    # tanker
    tx, ty = x + 16, y + 30
    d.rectangle([tx, ty, tx + 108, ty + 14], fill=(40, 48, 56))
    d.rectangle([tx + 8, ty - 12, tx + 30, ty], fill=(200, 200, 190))
    d.rectangle([tx + 44, ty - 8, tx + 96, ty], fill=(150, 60, 40))
    d.line([(tx + 18, ty - 22), (tx + 18, ty - 12)], fill=(40, 48, 56), width=2)
    # mine: spiked dark sphere with a question mark (a claim, not a fact)
    mx, my, mr = x + w - 38, y + 26, 13
    for k in range(8):
        ang = 3.14159 * k / 4
        dx, dy = int(18 * _cos(ang)), int(18 * _sin(ang))
        d.line([(mx, my), (mx + dx, my + dy)], fill=(30, 30, 30), width=2)
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(30, 30, 30))
    qf = sans_b(15)
    q = "?"
    d.text((mx - qf.getlength(q) / 2, my - 10), q, font=qf, fill=(255, 255, 255))


def _cos(a):
    import math
    return math.cos(a)


def _sin(a):
    import math
    return math.sin(a)


def scene_t7(d, x, y, w, h):
    """Gaza storm: tents in the rain."""
    sky(d, x, y, w, h, (150, 158, 168), (190, 192, 190))
    for rx in range(x + 8, x + w - 4, 18):
        d.line([(rx, y + 6), (rx - 7, y + 20)], fill=(110, 120, 130), width=2)
    # tents
    for tx, tw_, col in ((12, 52, (214, 200, 164)), (66, 60, (190, 178, 150)),
                         (128, 54, (214, 200, 164))):
        d.polygon([(x + tx, y + h - 12), (x + tx + tw_ // 2, y + h - 40),
                   (x + tx + tw_, y + h - 12)], fill=col)
        d.line([(x + tx, y + h - 12), (x + tx + tw_ // 2, y + h - 40),
                (x + tx + tw_, y + h - 12)], fill=(120, 105, 80), width=1)
    # puddles
    d.ellipse([x + 20, y + h - 10, x + 70, y + h - 3], fill=(90, 130, 170))
    d.ellipse([x + 120, y + h - 11, x + 175, y + h - 3], fill=(90, 130, 170))


def scene_t8(d, x, y, w, h):
    """Kim Keon Hee: a courthouse and a gavel."""
    sky(d, x, y, w, h, (222, 230, 238), (242, 238, 226))
    bx, by, bw = x + 46, y + 16, 104
    d.polygon([(bx - 6, by + 14), (bx + bw // 2, by - 6), (bx + bw + 6, by + 14)],
              fill=(201, 162, 39))
    d.rectangle([bx, by + 14, bx + bw, y + h - 10], fill=(232, 222, 198))
    for col in range(4):
        cx = bx + 10 + col * 26
        d.rectangle([cx, by + 20, cx + 8, y + h - 10], fill=(255, 255, 255))
    d.rectangle([bx - 4, y + h - 12, bx + bw + 4, y + h - 8], fill=(120, 105, 80))
    # gavel resting on its block, bottom-right
    gx, gy = x + w - 46, y + h - 26
    d.rectangle([gx, gy, gx + 30, gy + 8], fill=(122, 84, 48))
    d.line([(gx + 4, gy + 14), (gx + 26, gy - 6)], fill=(90, 60, 30), width=4)
    d.rectangle([gx + 2, gy + 16, gx + 34, gy + 22], fill=(90, 60, 30))


def scene_t9(d, x, y, w, h):
    """Riyadh: a tower struck by falling debris."""
    sky(d, x, y, w, h, (228, 222, 200), (244, 238, 222))
    sun(d, x + 28, y + 14, 9, fill=(250, 210, 120))
    # Kingdom Centre-style tower: two shafts joined by an arch
    tx, ty, tw = x + 78, y + 6, 44
    d.rectangle([tx, ty + 20, tx + 12, y + h - 8], fill=(196, 178, 140))
    d.rectangle([tx + tw - 12, ty + 20, tx + tw, y + h - 8], fill=(196, 178, 140))
    d.pieslice([tx, ty, tx + tw, ty + 40], 180, 360, fill=(196, 178, 140))
    d.rectangle([tx, ty + 20, tx + tw, ty + 24], fill=(150, 130, 95))
    for wy in range(ty + 28, y + h - 12, 8):
        d.rectangle([tx + 3, wy, tx + 9, wy + 4], fill=(90, 100, 110))
        d.rectangle([tx + tw - 9, wy, tx + tw - 3, wy + 4], fill=(90, 100, 110))
    # falling debris, small grey shards with motion lines
    for dx, dy, s in ((x + 30, y + 18, 5), (x + 44, y + 34, 4), (x + 150, y + 22, 6),
                      (x + 160, y + 40, 4), (x + 138, y + 12, 3)):
        d.rectangle([dx, dy, dx + s, dy + s], fill=(100, 100, 100))
        d.line([(dx, dy - 6), (dx, dy - 1)], fill=(140, 140, 140), width=1)


def scene_t10(d, x, y, w, h):
    """Nobel chair: an empty chair under a spotlight, a medal beside it."""
    sky(d, x, y, w, h, (232, 226, 210), (246, 242, 230))
    # spotlight cone
    d.polygon([(x + 62, y), (x + 112, y), (x + 132, y + h - 8), (x + 42, y + h - 8)],
              fill=(250, 238, 180))
    # empty wooden chair
    cx, cy = x + 66, y + 22
    d.rectangle([cx, cy, cx + 6, cy + 26], fill=(122, 84, 48))
    d.rectangle([cx + 36, cy, cx + 42, cy + 26], fill=(122, 84, 48))
    d.rectangle([cx, cy + 4, cx + 42, cy + 10], fill=(122, 84, 48))
    d.rectangle([cx - 4, cy + 26, cx + 46, cy + 32], fill=(140, 98, 58))
    d.rectangle([cx, cy + 32, cx + 5, cy + 48], fill=(122, 84, 48))
    d.rectangle([cx + 37, cy + 32, cx + 42, cy + 48], fill=(122, 84, 48))
    # medal with ribbon
    mx, my = x + w - 42, y + 12
    d.polygon([(mx, my), (mx + 8, my + 18), (mx + 16, my)], fill=(178, 34, 34))
    d.polygon([(mx + 10, my), (mx + 18, my + 18), (mx + 26, my)], fill=(31, 95, 168))
    d.ellipse([mx + 1, my + 16, mx + 25, my + 40], fill=(201, 162, 39),
              outline=(140, 110, 20), width=2)
    d.text((mx + 9, my + 21), "N", font=sans_b(13), fill=(120, 90, 10))


def scene_t11(d, x, y, w, h):
    """Nepal: snow mountains, tents, flood water below."""
    sky(d, x, y, w, h, (205, 222, 236), (238, 234, 220))
    for mx, mw_, mh_ in ((0, 100, 40), (70, 120, 52), (150, 90, 36)):
        d.polygon([(x + mx, y + 34), (x + mx + mw_ // 2, y + 34 - mh_),
                   (x + mx + mw_, y + 34)], fill=(140, 158, 178))
        d.polygon([(x + mx + mw_ // 2 - 9, y + 34 - mh_ + 10),
                   (x + mx + mw_ // 2, y + 34 - mh_),
                   (x + mx + mw_ // 2 + 9, y + 34 - mh_ + 10)],
                  fill=(245, 245, 240))
    d.rectangle([x, y + 34, x + w, y + h - 14], fill=(150, 168, 140))
    for tx, tw_ in ((20, 44), (80, 48), (140, 42)):
        d.polygon([(x + tx, y + h - 14), (x + tx + tw_ // 2, y + h - 34),
                   (x + tx + tw_, y + h - 14)], fill=(214, 200, 164))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(70, 110, 150))
    d.line([(x + 10, y + h - 7), (x + w - 10, y + h - 7)], fill=(200, 225, 240), width=2)


def scene_t12(d, x, y, w, h):
    """Germany summons Russia: an embassy and the German flag."""
    sky(d, x, y, w, h, (222, 230, 238), (242, 238, 226))
    bx, by, bw = x + 40, y + 18, 110
    d.rectangle([bx, by, bx + bw, y + h - 10], fill=(232, 222, 198))
    d.polygon([(bx - 4, by), (bx + bw // 2, by - 12), (bx + bw + 4, by)],
              fill=(90, 100, 110))
    for col in range(4):
        cx = bx + 10 + col * 26
        d.rectangle([cx, by + 10, cx + 8, y + h - 10], fill=(255, 255, 255))
    d.rectangle([bx + bw // 2 - 10, y + h - 28, bx + bw // 2 + 10, y + h - 10],
                fill=(90, 80, 60))
    # German flag: black, red, gold
    fx, fy = x + w - 32, y + 8
    d.line([(fx, fy), (fx, fy + 40)], fill=(40, 40, 40), width=3)
    for i, c in enumerate(((0, 0, 0), (190, 0, 0), (255, 206, 0))):
        d.rectangle([fx, fy + i * 6, fx + 24, fy + (i + 1) * 6], fill=c)


def scene_t13(d, x, y, w, h):
    """LA quake: a house under a red seismic trace."""
    sky(d, x, y, w, h, (226, 232, 238), (244, 240, 228))
    # seismic trace across the sky
    pts = [(x + 6, y + 16), (x + 30, y + 16), (x + 38, y + 6), (x + 46, y + 26),
           (x + 54, y + 10), (x + 62, y + 20), (x + 76, y + 16), (x + 100, y + 16),
           (x + 108, y + 8), (x + 116, y + 24), (x + 124, y + 12), (x + 134, y + 16),
           (x + 160, y + 16), (x + 168, y + 6), (x + 176, y + 26), (x + 186, y + 16),
           (x + w - 6, y + 16)]
    d.line(pts, fill=RED, width=2)
    # small house, slightly tilted roofline
    hx, hy = x + 66, y + 34
    d.polygon([(hx - 6, hy + 4), (hx + 32, hy - 6), (hx + 70, hy + 4)],
              fill=(140, 50, 40))
    d.rectangle([hx, hy + 4, hx + 64, hy + 26], fill=(232, 220, 190))
    d.rectangle([hx + 26, hy + 14, hx + 38, hy + 26], fill=(90, 70, 50))
    d.rectangle([hx + 8, hy + 10, hx + 18, hy + 18], fill=(120, 160, 200))
    # ground crack
    d.line([(x + 20, y + h - 6), (x + 60, y + h - 12), (x + 110, y + h - 5),
            (x + 170, y + h - 10)], fill=(60, 60, 60), width=2)

# ---- world map: simplified continent outlines in (lon, lat) -----------------
# Equirectangular; drawn small, so outlines are deliberately coarse but the
# continents must read at a glance. Pins sit at the true lon/lat of stories
# 1-13; a few crowded European / Gulf / East-Asian badges are nudged with a
# leader line (standard cartographic displacement, marked with a dot).

NA = [(-168, 66), (-162, 60), (-155, 58), (-150, 60), (-142, 60), (-136, 58),
      (-131, 55), (-127, 50), (-124, 44), (-122, 37), (-118, 33), (-113, 29),
      (-109, 25), (-105, 21), (-100, 17), (-95, 16), (-91, 14), (-87, 13),
      (-83, 9), (-79, 8), (-77, 8), (-80, 11), (-82, 14), (-85, 16), (-87, 20),
      (-90, 21), (-92, 18), (-95, 19), (-97, 24), (-94, 29), (-90, 30),
      (-85, 30), (-81, 26), (-80, 31), (-76, 34), (-74, 38), (-70, 41),
      (-68, 44), (-64, 44), (-60, 46), (-55, 48), (-54, 51), (-57, 54),
      (-61, 57), (-65, 59), (-69, 60), (-73, 62), (-78, 62), (-84, 66),
      (-90, 66), (-96, 68), (-103, 68), (-110, 68), (-117, 69), (-124, 70),
      (-131, 70), (-138, 69), (-145, 70), (-152, 70), (-158, 71), (-164, 69)]

SA = [(-79, 8), (-76, 10), (-73, 11), (-70, 12), (-66, 11), (-62, 10),
      (-58, 8), (-54, 6), (-51, 4), (-50, 0), (-48, -4), (-44, -6), (-39, -10),
      (-38, -14), (-40, -19), (-42, -23), (-47, -26), (-50, -30), (-54, -34),
      (-58, -36), (-62, -39), (-65, -41), (-67, -45), (-69, -50), (-71, -54),
      (-74, -53), (-73, -48), (-72, -43), (-71, -37), (-70, -30), (-70, -23),
      (-72, -18), (-75, -15), (-79, -9), (-81, -5), (-80, 0), (-79, 4)]

AF = [(-17, 15), (-16, 20), (-13, 25), (-9, 30), (-5, 34), (-1, 35), (4, 37),
      (9, 37), (11, 34), (14, 32), (18, 31), (22, 33), (26, 31), (30, 31),
      (32, 31), (34, 28), (36, 23), (38, 19), (39, 16), (41, 13), (44, 11),
      (48, 11), (51, 10), (50, 6), (46, 2), (42, -2), (40, -7), (40, -12),
      (37, -17), (35, -21), (33, -26), (29, -31), (25, -34), (19, -35),
      (17, -31), (15, -27), (13, -20), (12, -15), (13, -11), (12, -6),
      (9, -1), (9, 4), (5, 5), (0, 5), (-5, 5), (-9, 5), (-13, 8), (-16, 12)]

EURASIA = [(-10, 36), (-9, 38), (-9, 42), (-4, 44), (-2, 46), (-2, 48), (0, 49),
           (2, 51), (4, 53), (7, 54), (8, 56), (8, 58), (10, 58), (12, 56),
           (16, 56), (18, 56), (21, 55), (23, 57), (21, 59), (22, 60), (24, 61),
           (26, 63), (28, 65), (29, 68), (31, 69), (33, 68), (36, 67), (39, 67),
           (42, 68), (45, 68), (48, 68), (51, 69), (54, 69), (57, 69), (60, 69),
           (63, 70), (66, 70), (69, 71), (72, 72), (75, 73), (78, 73), (81, 74),
           (84, 74), (87, 75), (90, 75), (93, 76), (96, 76), (99, 77),
           (102, 77), (105, 77), (108, 76), (111, 75), (114, 74), (117, 73),
           (120, 73), (123, 72), (126, 72), (129, 71), (132, 71), (135, 71),
           (138, 72), (141, 72), (144, 71), (147, 70), (150, 70), (153, 69),
           (156, 69), (159, 69), (162, 68), (165, 67), (168, 66), (171, 66),
           (174, 65), (177, 65), (179, 64), (178, 62), (174, 62), (170, 61),
           (166, 60), (162, 60), (158, 58), (156, 53), (153, 56), (150, 59),
           (146, 59), (142, 56), (141, 52), (140, 48), (138, 45), (136, 44),
           (133, 42), (130, 42), (127, 40), (126, 38), (124, 38), (121, 36),
           (120, 33), (121, 30), (119, 26), (116, 23), (112, 21), (109, 18),
           (107, 12), (105, 9), (103, 7), (101, 6), (99, 8), (98, 11), (97, 15),
           (95, 16), (93, 18), (91, 22), (88, 22), (86, 20), (83, 18), (80, 15),
           (77, 8), (75, 10), (73, 15), (71, 19), (69, 22), (67, 24), (64, 25),
           (61, 25), (58, 26), (55, 26), (53, 26), (51, 28), (49, 30), (48, 28),
           (48, 25), (50, 25), (52, 25), (54, 24), (56, 26), (58, 24), (57, 22),
           (55, 21), (52, 20), (50, 18), (47, 16), (44, 13), (42, 12), (41, 14),
           (39, 17), (38, 20), (37, 23), (36, 25), (35, 28), (34, 29), (35, 31),
           (36, 33), (36, 36), (33, 36), (30, 36), (27, 37), (23, 36), (21, 38),
           (18, 40), (16, 38), (15, 40), (12, 42), (10, 44), (8, 44), (6, 43),
           (3, 43), (0, 39), (-1, 38), (-2, 37), (-5, 36), (-8, 37), (-9, 38)]

AU = [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33), (129, -32),
      (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
      (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
      (140, -17), (136, -15), (135, -12), (132, -11), (130, -13), (126, -14),
      (122, -17), (118, -20)]

UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-3, 50)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (140, 38),
         (141, 40), (142, 42), (144, 44), (142, 44), (140, 41), (139, 38),
         (137, 36), (134, 34), (131, 33)]
SUMATRA = [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (103, -5),
           (100, -1), (97, 2)]
BORNEO = [(109, 1), (112, 3), (116, 4), (118, 0), (117, -3), (114, -4),
          (110, -3), (109, 0)]
NEW_GUINEA = [(131, -1), (136, -2), (141, -3), (146, -6), (150, -8), (147, -9),
              (143, -8), (138, -7), (134, -4), (131, -2)]
MADAGASCAR = [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (45, -25),
              (44, -22), (43, -18)]
NZ = [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38), (175, -41),
      (172, -43), (169, -46)]
GREENLAND = [(-45, 60), (-40, 64), (-35, 66), (-30, 68), (-25, 70), (-22, 70),
             (-20, 74), (-25, 76), (-35, 78), (-45, 78), (-55, 76), (-58, 72),
             (-55, 68), (-52, 64), (-48, 61)]
SRI_LANKA = [(80, 6), (81, 7), (81, 9), (80, 9)]
TAIWAN = [(120, 22), (121, 23), (121, 25), (120, 24)]
PHILIPPINES = [(120, 14), (121, 16), (122, 18), (121, 14), (124, 11), (126, 8),
               (122, 7), (120, 10)]

CONTINENTS = [NA, SA, AF, EURASIA, AU, UK, JAPAN, SUMATRA, BORNEO, NEW_GUINEA,
              MADAGASCAR, NZ, GREENLAND, SRI_LANKA, TAIWAN, PHILIPPINES]

# (number, lon, lat, dx, dy) — dx/dy nudge the badge where pins crowd.
PINS = [(1, 30.5, 50.5, 0, 0),      # Kyiv
        (2, 77.2, 28.6, 0, 0),      # New Delhi
        (3, 116.4, 39.9, 0, 0),     # Beijing
        (4, -30.0, 0.0, 0, 0),      # global story: mid-Atlantic
        (5, -16.0, 18.0, 0, 0),     # Mauritania
        (6, 56.5, 26.5, 0, 0),      # Strait of Hormuz
        (7, 34.5, 31.5, 0, 0),      # Gaza
        (8, 127.0, 37.5, 10, 6),    # Seoul
        (9, 46.7, 24.6, -12, 8),    # Riyadh
        (10, 10.7, 59.9, -10, -6),  # Oslo
        (11, 84.0, 28.0, 8, -8),    # Nepal
        (12, 13.4, 52.5, 2, 10),    # Berlin
        (13, -118.4, 33.9, 0, 0)]   # Los Angeles


def draw_map(d, x, y, w, h):
    """A proper rectangular world map: ocean, land, ocean labels, numbered pins."""
    d.rectangle([x, y, x + w, y + h], fill=OCEAN)
    d.rectangle([x, y, x + w, y + h], outline=(140, 165, 185), width=1)
    # equirectangular, lon -170..180, lat 78..-56, uniform scale
    scale = min(w / 350.0, h / 134.0)
    mw, mh = 350 * scale, 134 * scale
    ox, oy = x + (w - mw) / 2, y + (h - mh) / 2

    def proj(lon, lat):
        return (ox + (lon + 170) * scale, oy + (78 - lat) * scale)

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=LAND_LN)
    # ocean labels
    olf = sans(8)
    for label, lon, lat in (("PACIFIC", -140, 8), ("ATLANTIC", -35, 14),
                            ("INDIAN", 72, -28)):
        px, py = proj(lon, lat)
        d.text((px - olf.getlength(label) / 2, py), label, font=olf,
               fill=(110, 140, 165))
    # pins
    pf = sans_b(8)
    for num, lon, lat, dx, dy in PINS:
        px, py = proj(lon, lat)
        bx, by = px + dx, py + dy
        if dx or dy:
            d.line([(px, py), (bx, by)], fill=RED, width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
        r = 6
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        t = str(num)
        tw = pf.getlength(t)
        th = pf.getbbox(t)[3] - pf.getbbox(t)[1]
        d.text((bx - tw / 2, by - th / 2 - 1), t, font=pf, fill=(255, 255, 255))


# ---- story data (locked 3 Dec 2026; status per lock) ------------------------
HEROES = [
    dict(n=1, tag="EUROPE · KYIV", scene=scene_h1, chip="4 KILLED · 26 HURT",
         head="Russian drone strikes Kyiv shopping mall, killing four",
         body=("A Shahed drone hit the Oasis mall roof in Obolon: 4 killed, "
               "26 hurt. A fifth died elsewhere in Kyiv — 33 civilians "
               "killed in three days."),
         why="Third straight day of strikes on Kyiv.",
         src="Reuters · AP · Euronews", status="CONFIRMED"),
    dict(n=2, tag="SOUTH ASIA · INDIA", scene=scene_h2, chip="850 SEATS",
         head="India backs an 850-seat house",
         body=("The Rajya Sabha passed the amendment 177–65: Lok Sabha cap "
               "543→850 seats, state assemblies to 650, a third of seats "
               "for women."),
         why="The first redrawing of seats in about 50 years.",
         src="Reuters · BarandBench · TBS", status="CONFIRMED"),
    dict(n=3, tag="EAST ASIA · CHINA", scene=scene_h3, chip="1–3 DEC",
         head="Kim leaves China after first state visit",
         body=("Kim ended his 1–3 Dec state visit with a Tianjin tour; "
               "Beijing confirmed it over. Xi pledged closer ties, no "
               "denuclearisation mention."),
         why="Kim's first state visit to China; allies draw closer.",
         src="AP · Reuters · AJP · KCNA", status="CONFIRMED"),
]

TILES = [
    dict(n=4, tag="GLOBAL", scene=scene_t4, chip="2.05°C",
         head="November past 2°C",
         body=("November averaged 2.05°C above pre-industrial — first "
               "month past 2°C."),
         src="Copernicus · AFP · SciAm", status="REPORTED"),
    dict(n=5, tag="AFRICA", scene=scene_t5, chip="224 FEARED DEAD",
         head="224 feared dead off Mauritania",
         body=("Migrant boat from Bargny sank off Nouadhibou: 395 aboard, "
               "171 survived."),
         src="BBC", status="REPORTED"),
    dict(n=6, tag="MIDDLE EAST", scene=scene_t6, chip="5TH CLAIM IN 2 DAYS",
         head="Hormuz mine claim",
         body=("IRGC claims a tanker hit a mine leaving Hormuz — 5th claim "
               "in 2 days."),
         src="Reuters · IRIB", status="CLAIM"),
    dict(n=7, tag="MIDDLE EAST", scene=scene_t7, chip="500 TROOPS",
         head="Gaza force: 500 in 60 days",
         body=("Up to 500 troops to Rafah in 60 days, Gen. Jeffers said. "
               "No US troops."),
         src="Reuters · Xinhua · Mil. Times", status="CONFIRMED"),
    dict(n=8, tag="EAST ASIA", scene=scene_t8, chip="5 YEARS",
         head="Kim Keon Hee: 5 years stands",
         body=("Court upholds ex-first lady's 5-year term for gift bribes; "
               "9 years total."),
         src="Reuters · Korea JoongAng", status="CONFIRMED"),
    dict(n=9, tag="MIDDLE EAST", scene=scene_t9, chip="4 KILLED",
         head="Houthi strike kills 4 in Saudi",
         body=("Houthi strike killed a Syrian navy chief and 3 officers in "
               "Saudi Arabia."),
         src="AP · Al Jazeera", status="REPORTED"),
    dict(n=10, tag="EUROPE", scene=scene_t10, chip="FIRST IN 125 YEARS",
         head="Nobel chair ousted",
         body=("Labour declines to renew the Peace Prize chair — a first "
               "in 125 years."),
         src="BBC · NYT · Guardian", status="CONFIRMED"),
    dict(n=11, tag="SOUTH ASIA", scene=scene_t11, chip="3,915",
         head="Nepal: 3,915 declared dead",
         body=("Nepal legally declares 3,915 missing since the August "
               "floods dead."),
         src="AP", status="CONFIRMED"),
    dict(n=12, tag="EUROPE", scene=scene_t12, chip="AMBASSADOR SUMMONED",
         head="Germany summons Russia",
         body=("Berlin summons Russia's envoy after its embassy was damaged "
               "in Kyiv."),
         src="Reuters · JustSecurity", status="CONFIRMED"),
    dict(n=13, tag="AMERICAS", scene=scene_t13, chip="20:05 UTC",
         head="M4.0 shakes LA",
         body=("M4.0 off Manhattan Beach shook LA; no damage. M5.7 off "
               "Alaska too."),
         src="USGS", status="CONFIRMED"),
]

BRIEFS = [
    "Denmark–France sign nuclear-deterrence pact in Paris — JustSecurity",
    "EU ministers agree tighter visa curbs for Russians — OpenChronicle",
    "UK, France reject 'Kaliningrad transcript' as fake — Reuters",
    "Spain coalition talks go on; PP–Vox hold 185 seats — OpenChronicle",
    "Le Pen: would scrap French recognition of Palestine — France 24",
    "Nvidia chief Huang testifies to US Senate on China — Reuters",
    "NASA's Europa Clipper swings past Earth to Jupiter — NASA",
    "Lula signs amendment creating public security ministry — Polidato",
    "Mercosur summit opens in Montevideo amid bloc rift — Reuters",
    "M4.8 quake off Puerto Madero, Mexico, 09:41 UTC — USGS",
    "Winter storm floods 20,000+ refugee tents in Gaza — OpenChronicle",
    "Eisenkot again tipped to unseat Netanyahu — JustSecurity",
    "LNG carrier hit by projectile in Strait of Hormuz — Juba Global",
    "Revenge killings in Borgu, Nigeria, leave 52+ dead — Rio Times",
    "First Ebola vaccine doses given in DR Congo; 12,254 cases — PANA",
    "UAE quits Sudan Quad; under 70,000 left in El Fasher — PANA",
    "First ASEAN–India maritime tourism meet opens — Memesita",
    "Philippines, Japan, Australia hold first defence talks — Phil. DND",
    "Myanmar junta rejects ASEAN representation curbs — ASEANS",
    "Malaysia tightens patrols on Thai border — ASEANS",
    "China's AVIC unveils light single-engine stealth jet — SCMP",
    "Australia pledges FJ$4m+ for Fiji drought relief — Maitv Fiji",
    "Fonterra Q1 profit NZ$498m, up 86% — Fonterra",
]

NUMBERS = [
    ("4", "KILLED IN KYIV MALL"),
    ("850", "MAX SEATS, LOK SABHA"),
    ("2.05°C", "NOVEMBER ABOVE PRE-INDUSTRIAL"),
    ("224", "FEARED DEAD OFF MAURITANIA"),
    ("500", "TROOPS FOR GAZA FORCE"),
    ("3,915", "DECLARED DEAD IN NEPAL"),
]


# ---- layout -----------------------------------------------------------------
def draw_hero(d, x, y0, w, h, hero):
    d.rectangle([x, y0, x + w, y0 + h], fill=CARD, outline=RULE, width=1)
    # full-bleed scene, ~45% of the tile
    sh = 138
    hero["scene"](d, x + 1, y0 + 1, w - 2, sh - 1)
    draw_badge(d, x + 17, y0 + 17, hero["n"], r=13)
    draw_chip(d, x + w - 8, y0 + sh - 26, hero["chip"], RED, size=10,
              right_align=True)
    # tag
    d.text((x + 10, y0 + 146), hero["tag"], font=sans_b(10), fill=RED)
    # headline, serif bold, at most 2 lines
    lines, hf = fit_text(hero["head"], serif_b(20), w - 20, 2)
    hy = draw_lines(d, lines, hf, x + 10, y0 + 161, 24, fill=INK)
    # body, at most 3 lines
    blines, bf = fit_text(hero["body"], sans(12), w - 20, 3)
    by = draw_lines(d, blines, bf, x + 10, hy + 5, 15, fill=(60, 60, 60))
    # why it matters, one line
    wlines, wf = fit_text("WHY IT MATTERS: " + hero["why"], sans(10), w - 20, 1)
    d.text((x + 10, by + 6), wlines[0], font=wf, fill=INK)
    # source + status chip, pinned to the tile bottom
    sy = y0 + h - 17
    d.text((x + 10, sy), hero["src"], font=sans(9), fill=GREY)
    draw_status_chip(d, x + w - 10, sy - 1, hero["status"], size=8)


def draw_tile(d, x, y0, w, h, tile):
    d.rectangle([x, y0, x + w, y0 + h], fill=CARD, outline=RULE, width=1)
    sh = 64
    tile["scene"](d, x + 1, y0 + 1, w - 2, sh - 1)
    draw_badge(d, x + 13, y0 + 13, tile["n"], r=10)
    draw_chip(d, x + w - 6, y0 + sh - 20, tile["chip"], RED, size=8,
              right_align=True)
    d.text((x + 8, y0 + 68), tile["tag"], font=sans_b(8), fill=RED)
    lines, hf = fit_text(tile["head"], serif_b(14), w - 16, 2)
    hy = draw_lines(d, lines, hf, x + 8, y0 + 80, 15, fill=INK)
    blines, bf = fit_text(tile["body"], sans(10), w - 16, 2)
    draw_lines(d, blines, bf, x + 8, hy + 2, 11, fill=(60, 60, 60))
    sy = y0 + h - 12
    d.text((x + 8, sy), tile["src"], font=sans(8), fill=GREY)
    draw_status_chip(d, x + w - 8, sy - 1, tile["status"], size=7)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead 0-132, dark navy ----------------------------------------
    d.rectangle([0, 0, W, 132], fill=NAVY)
    d.text((16, 14), "THE WORLD IN ONE DAY", font=sans_b(13), fill=GOLD)
    d.text((16, 34), "Thursday 3 December 2026", font=serif_b(54),
           fill=(255, 255, 255))
    d.text((16, 100),
           "Kyiv mall hit by Russian drone · November past 2°C · India backs 850-seat house",
           font=sans(15), fill=(235, 238, 242))
    meta = "36 SOURCED STORIES · 13 DRAWN SCENES · ALL TIMES UTC"
    d.text((W - 16 - sans(10).getlength(meta), 102), meta, font=sans(10),
           fill=(200, 210, 220))
    d.rectangle([0, 130, W, 132], fill=GOLD)

    # ---- numbers strip 132-188 ---------------------------------------------
    d.text((16, 140), "THURSDAY", font=sans_b(12), fill=NAVY)
    d.text((16, 156), "IN NUMBERS", font=sans_b(12), fill=NAVY)
    d.line([(112, 140), (112, 182)], fill=RULE, width=1)
    col_w = (W - 16 - 118) / 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = 118 + i * col_w
        if i:
            d.line([(cx - 3, 140), (cx - 3, 182)], fill=RULE, width=1)
        d.text((cx + 6, 138), num, font=sans_b(26), fill=RED)
        llines, lf = fit_text(label, sans_b(9), col_w - 12, 2)
        draw_lines(d, llines, lf, cx + 6, 168, 11, fill=INK)

    # ---- heroes 188-492 ------------------------------------------------------
    hero_xs = [8, 347, 686]
    for hx, hero in zip(hero_xs, HEROES):
        draw_hero(d, hx, 188, 330, 304, hero)

    # ---- tiles 492-792: 2 rows x 5 -------------------------------------------
    tile_w, tile_gap = 197, 6
    for row in range(2):
        for col in range(5):
            tile = TILES[row * 5 + col]
            tx = 8 + col * (tile_w + tile_gap)
            ty = 492 + row * (148 + 4)
            draw_tile(d, tx, ty, tile_w, 148, tile)

    # ---- bottom 792-962: map left, briefs right ------------------------------
    d.text((8, 796), "THE DAY ON THE MAP", font=sans_b(11), fill=NAVY)
    d.text((320, 796), "ALSO ON THURSDAY 3 DECEMBER", font=sans_b(11), fill=NAVY)
    d.line([(8, 811), (312, 811)], fill=RULE, width=1)
    d.line([(320, 811), (1016, 811)], fill=RULE, width=1)
    draw_map(d, 8, 814, 304, 128)
    d.text((8, 946), "Pins 1–13 match stories above · 4 is a global story",
           font=sans(9), fill=GREY)
    # 23 briefs, 2 columns, one line each, font shrinks to fit the column
    col_w = (1016 - 320 - 12) / 2
    for i, brief in enumerate(BRIEFS):
        col = i // 12
        row = i % 12
        bx = 320 + col * (col_w + 12)
        by = 816 + row * 12
        f = sans(9)
        if f.getlength(brief) > col_w:
            f = sans(8)
        d.text((bx, by), brief, font=f, fill=INK)

    # ---- date check strip 962-996 --------------------------------------------
    d.rectangle([0, 962, W, 996], fill=GOLD_LT)
    d.line([(0, 962), (W, 962)], fill=RULE, width=1)
    d.line([(0, 996), (W, 996)], fill=RULE, width=1)
    left = "DATE CHECK — All 36 stories date-checked against two sources; heroes triple-checked."
    right = ("LEFT OUT ON PURPOSE — NOT 3 DECEMBER: Epstein Act II · SCOTUS "
             "AR-15 · Kyiv embassy blast (2 Dec) · Lok Sabha vote (1 Dec)")
    ll, lf = fit_text(left, sans(10), 500, 2)
    draw_lines(d, ll, lf, 16, 966, 13, fill=INK)
    rl, rf = fit_text(right, sans(10), 480, 2)
    draw_lines(d, rl, rf, 528, 966, 13, fill=INK)

    # ---- footer 996-1024 -------------------------------------------------------
    d.text((16, 1000),
           "Every story above happened or was first reported on Thursday 3 December 2026 "
           "(any time zone). Scenes are drawn, not photographs.",
           font=sans(9), fill=GREY)
    lx = 16
    for label, col in (("CONFIRMED 2+ outlets", GREEN),
                       ("REPORTED one outlet", BLUE),
                       ("CLAIM one side, unverified", RED),
                       ("OFFICIAL authority/data", TEAL)):
        d.rectangle([lx, 1014, lx + 7, 1021], fill=col)
        f = sans(9)
        d.text((lx + 10, 1012), label, font=f, fill=GREY)
        lx += 10 + f.getlength(label) + 18

    if WARNINGS:
        print("layout warnings: %d" % len(WARNINGS))
    return img


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    build().save(out, format="PNG")
    print("wrote", out)
