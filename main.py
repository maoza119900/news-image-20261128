#!/usr/bin/env python3
"""news-image-20261128: draw Saturday 28 November 2026's world news as a
1024x1024 newspaper front page and write it to entry.png.

Python 3.13, standard library only. Hand-written PNG encoder, hand-drawn
5x7 bitmap font, raster layout. No network, no clock, no randomness, no
file input: two runs write byte-identical output.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (248, 243, 232)
INK = (17, 17, 17)
RED = (179, 32, 44)
GREY = (107, 101, 88)
RULE = (201, 194, 176)
ORANGE = (214, 110, 30)
SMOKE = (150, 144, 130)
DARKGREY = (70, 66, 58)

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, rows top to bottom, '#' = ink, '.' = empty.
_G = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "00000", "00000", "00000", "01100", "00000"),
    ";": ("00000", "01100", "00000", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}
BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


def glyph(ch):
    return _G.get(ch, BLANK)


def text_width(s, scale):
    return len(s) * 6 * scale - scale


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.px), 3):
            self.px[i] = r
            self.px[i + 1] = g
            self.px[i + 2] = b

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = r
                self.px[i + 1] = g
                self.px[i + 2] = b

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.fill_rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.fill_rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        # Filled circle by horizontal spans.
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def poly(self, pts, color):
        # Scanline fill of a simple polygon.
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[j]), y, int(xs[j + 1]) - int(xs[j]) + 1, 1, color)


# ---------------------------------------------------------------- PNG
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

# ---------------------------------------------------------------- text
def draw_glyph(cv, x, y, ch, scale, color):
    g = glyph(ch)
    for row in range(7):
        bits = g[row]
        for col in range(5):
            if bits[col] == "1":
                cv.fill_rect(x + col * scale, y + row * scale, scale, scale, color)


def draw_text(cv, x, y, s, scale, color, bold=False):
    s = s.upper()  # the bitmap font only carries capitals
    cx = x
    for ch in s:
        draw_glyph(cv, cx, y, ch, scale, color)
        if bold:
            draw_glyph(cv, cx + 1, y, ch, scale, color)
        cx += 6 * scale
    return cx


def draw_text_align(cv, x, y, w, s, scale, color, align="left", bold=False):
    tw = text_width(s, scale) + (len(s) * 1 if bold else 0)
    if align == "center":
        x = x + (w - tw) // 2
    elif align == "right":
        x = x + w - tw
    draw_text(cv, x, y, s, scale, color, bold=bold)
    return x


def wrap_words(text, max_px, scale):
    """Greedy word wrap; returns list of lines fitting max_px width."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if text_width(trial, scale) <= max_px or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def paragraph(cv, x, y, w, text, scale, color, leading=None, bold=False):
    if leading is None:
        leading = 7 * scale + 2
    yy = y
    for line in wrap_words(text, w, scale):
        draw_text(cv, x, yy, line, scale, color, bold=bold)
        yy += leading
    return yy


# ---------------------------------------------------------------- scene
def draw_lead_scene(cv, x, y, w, h):
    """Schoolhouse after the blast: broken roof, burst, smoke, rubble."""
    cv.rect(x, y, w, h, INK, 2)
    # Sky band and sun.
    cv.fill_rect(x + 2, y + 2, w - 4, 92, (232, 222, 196))
    cv.circle(x + w - 70, y + 48, 26, (240, 196, 90))
    cv.circle(x + w - 70, y + 48, 20, (244, 210, 120))
    # Distant hills.
    cv.poly([(x + 2, y + 94), (x + 90, y + 60), (x + 190, y + 94)], SMOKE)
    cv.poly([(x + 150, y + 94), (x + 260, y + 66), (x + w - 2, y + 94)], SMOKE)
    # Ground.
    gy = y + h - 78
    cv.fill_rect(x + 2, gy, w - 4, 76, (214, 202, 172))
    cv.hline(x + 2, gy, w - 4, INK, 2)
    # School building: walls, one leaning wall, broken roof.
    bx, by = x + 48, gy - 118
    bw, bh = 220, 118
    cv.fill_rect(bx, by, bw, bh, (236, 226, 200))
    cv.rect(bx, by, bw, bh, INK, 3)
    # Roof: left half intact, right half collapsed inward.
    cv.poly([(bx - 14, by), (bx + 110, by - 46), (bx + 234, by),
             (bx + 234, by + 12), (bx + 110, by - 30), (bx - 14, by + 12)], INK)
    cv.poly([(bx + 118, by + 6), (bx + 170, by + 34), (bx + 234, by + 6)], DARKGREY)
    # Windows: two dark, one shattered (red cross).
    cv.fill_rect(bx + 22, by + 30, 34, 40, INK)
    cv.fill_rect(bx + 22, by + 30, 34, 4, PAPER)
    cv.fill_rect(bx + 36, by + 30, 4, 40, PAPER)
    cv.fill_rect(bx + 92, by + 30, 34, 40, INK)
    cv.line(bx + 92, by + 30, bx + 126, by + 70, RED)
    cv.line(bx + 126, by + 30, bx + 92, by + 70, RED)
    cv.fill_rect(bx + 164, by + 30, 34, 40, INK)
    # Door, ajar.
    cv.fill_rect(bx + 96, by + 82, 30, 36, DARKGREY)
    cv.line(bx + 96, by + 82, bx + 112, by + 118, INK)
    # Blast burst above the broken roof (kept inside the panel).
    cx, cy = bx + 176, by - 30
    burst = []
    for i in range(16):
        ang = math.pi * 2 * i / 16
        r = 30 if i % 2 == 0 else 14
        burst.append((int(cx + r * 1.25 * math.cos(ang)),
                      int(cy + r * math.sin(ang))))
    cv.poly(burst, ORANGE)
    cv.poly([(cx - 26, cy - 14), (cx + 26, cy - 14), (cx, cy + 18)], RED)
    cv.circle(cx, cy, 12, RED)
    # Smoke plumes (kept inside the panel).
    cv.circle(bx + 60, by - 44, 16, SMOKE)
    cv.circle(bx + 84, by - 52, 18, SMOKE)
    cv.circle(bx + 112, by - 44, 14, SMOKE)
    cv.circle(bx + 250, by - 40, 16, SMOKE)
    # Rubble and scattered schoolbags / books on the ground.
    for rx, rw, rh in [(x + 20, 46, 10), (x + 84, 30, 8), (x + 150, 52, 12),
                       (x + 300, 40, 9), (x + 330, 26, 7)]:
        cv.fill_rect(rx, gy + 44 - rh, rw, rh, DARKGREY)
        cv.rect(rx, gy + 44 - rh, rw, rh, INK, 1)
    # Two schoolbags (red) and an open book (paper, ink lines).
    cv.fill_rect(x + 230, gy + 18, 34, 26, RED)
    cv.rect(x + 230, gy + 18, 34, 26, INK, 2)
    cv.fill_rect(x + 238, gy + 12, 18, 8, RED)
    cv.rect(x + 238, gy + 12, 18, 8, INK, 2)
    cv.fill_rect(x + 292, gy + 26, 30, 20, RED)
    cv.rect(x + 292, gy + 26, 30, 20, INK, 2)
    cv.poly([(x + 120, gy + 52), (x + 148, gy + 44), (x + 176, gy + 52),
             (x + 148, gy + 60)], PAPER)
    cv.rect(x + 120, gy + 44, 56, 16, INK, 1)
    cv.line(x + 148, gy + 44, x + 148, gy + 60, INK)
    # A single shoe.
    cv.fill_rect(x + 200, gy + 56, 26, 8, INK)
    cv.fill_rect(x + 200, gy + 48, 8, 10, INK)

# ---------------------------------------------------------------- layout
def draw_page():
    cv = Canvas(W, H, PAPER)
    # Margin frame.
    cv.rect(8, 8, W - 16, H - 16, INK, 2)

    # Top strip.
    draw_text(cv, 24, 18, "ONE IMAGE, THE WHOLE DAY", 1, GREY)
    draw_text_align(cv, 24, 18, W - 48, "SATURDAY, 28 NOVEMBER 2026", 1, GREY,
                    align="right")
    cv.hline(24, 34, W - 48, RULE, 1)

    # Masthead.
    draw_text_align(cv, 24, 44, W - 48, "THE WORLD", 16, INK, align="center",
                    bold=True)
    cv.fill_rect(24, 156, W - 48, 4, RED)
    cv.hline(24, 164, W - 48, INK, 2)

    # Deck line under the masthead.
    draw_text_align(cv, 24, 176, W - 48,
                    "TEN CHILDREN KILLED BESIDE THEIR SCHOOL - TAIWAN VOTES",
                    2, INK, align="center", bold=True)
    draw_text_align(cv, 24, 200, W - 48,
                    "A RECORD DRONE NIGHT OVER RUSSIA - AND A LANDSLIDE IN VICTORIA",
                    2, GREY, align="center")

    # ---- Lead story -------------------------------------------------
    ly = 232
    lx, lw = 24, 576
    draw_text(cv, lx, ly, "KUNAR, AFGHANISTAN", 2, RED, bold=True)
    cv.hline(lx, ly + 20, lw, RED, 2)
    hy = ly + 32
    draw_text(cv, lx, hy, "BLAST BESIDE AFGHAN", 3, INK, bold=True)
    draw_text(cv, lx, hy + 28, "SCHOOL KILLS 10,", 3, INK, bold=True)
    draw_text(cv, lx, hy + 56, "WOUNDS 110", 3, INK, bold=True)
    sy = hy + 92
    draw_text(cv, lx, sy, "10 KILLED - 110 WOUNDED", 2, RED, bold=True)
    draw_text(cv, lx, sy + 20, "MOST OF THEM CHILDREN", 2, RED, bold=True)
    body = (
        "An explosion at a primary and middle school on the outskirts of "
        "Asadabad, capital of Kunar province, killed 10 people and wounded "
        "another 110 on Saturday morning, most of them children, officials "
        "said. The blast, at about 10 a.m., appears to have come from a "
        "neighbouring depot storing explosives belonging to mining companies. "
        "Officials blame negligence at the depot. The toll may rise."
    )
    paragraph(cv, lx, sy + 52, lw, body, 2, INK)

    # Lead illustration, right of the text.
    ix, iy, iw, ih = 616, ly, 384, 268
    draw_lead_scene(cv, ix, iy, iw, ih)
    cap = (
        "A classroom after the blast in Asadabad, Kunar. Schoolbags, books "
        "and shoes lie in the rubble. (AP Photo)"
    )
    paragraph(cv, ix, iy + ih + 8, iw, cap, 1, GREY)

    cv.hline(24, 566, W - 48, INK, 2)

    # ---- Secondary stories, 2x2 grid -------------------------------
    stories = [
        ("TAIWAN VOTES",
         "The opposition KMT kept Taipei: Chiang Wan-an was re-elected with "
         "about 53.7% against the DPP's Puma Shen. Final split: KMT 11, DPP "
         "10, independent 1. A referendum to restart nuclear power passed, "
         "7.43m yes to 4.56m no. China sent 33 warplanes and 8 warships "
         "around the island on polling day. (AP / CNA)"),
        ("RECORD DRONE NIGHT",
         "Russia says its air defences shot down 1,246 Ukrainian drones "
         "overnight, more than 400 headed towards Moscow - a record claim "
         "that could not be independently verified. Ukraine says Russia "
         "launched 162 drones, 141 shot down. At least 9 civilians were "
         "killed in Ukraine. Kyiv proposed a Black Sea ceasefire; Moscow "
         "has not replied. (Reuters / RFE/RL)"),
        ("TWO MSF STAFF KILLED IN GAZA",
         "An Israeli strike killed two staff of the medical charity "
         "Medecins Sans Frontieres outside a clinic in Gaza City late on "
         "Friday, MSF says - bringing its staff killed in Gaza to 17. "
         "(MSF / Reuters)"),
        ("VICTORIA LANDSLIDE",
         "Australia's conservatives won a landslide in Victoria's state "
         "election, ending 12 years of Labor government. Jess Wilson is to "
         "become premier. (AP / Reuters)"),
    ]
    gx, gy = 24, 582
    cw, ch = 480, 88
    gapx, gapy = 16, 10
    for i, (head, text) in enumerate(stories):
        x = gx + (i % 2) * (cw + gapx)
        y = gy + (i // 2) * (ch + gapy)
        draw_text(cv, x, y, head, 2, RED, bold=True)
        cv.hline(x, y + 18, cw, RULE, 1)
        paragraph(cv, x, y + 26, cw, text, 1, INK, leading=9)

    cv.hline(24, 772, W - 48, INK, 2)

    # ---- The day in numbers -----------------------------------------
    draw_text(cv, 24, 786, "THE DAY IN NUMBERS", 2, INK, bold=True)
    numbers = [
        ("1,246", "UKRAINIAN DRONES", "RUSSIA SAYS IT DOWNED"),
        ("33", "CHINESE WARPLANES", "AROUND TAIWAN"),
        ("7.43m", "YES VOTES IN TAIWAN'S", "NUCLEAR REFERENDUM"),
        ("+1.6%", "S&P 500 ON FRIDAY", "BEST WEEK SINCE APR 2025"),
        ("$90.84", "BRENT CRUDE", "A BARREL"),
        ("123", "MANSLAUGHTER COUNTS", "KENYAN CULT LEADER"),
    ]
    cell_w = (W - 48) // 6
    ny = 812
    for i, (num, l1, l2) in enumerate(numbers):
        x = 24 + i * cell_w
        if i:
            cv.vline(x - 4, ny, 78, RULE, 1)
        col = RED if num in ("1,246", "7.43m") else INK
        draw_text_align(cv, x, ny, cell_w - 8, num, 3, col, align="center",
                        bold=True)
        draw_text_align(cv, x, ny + 30, cell_w - 8, l1, 1, INK, align="center")
        draw_text_align(cv, x, ny + 40, cell_w - 8, l2, 1, GREY, align="center")

    cv.hline(24, 906, W - 48, INK, 2)

    # ---- Ticker ------------------------------------------------------
    draw_text(cv, 24, 920, "ALSO TODAY:", 1, RED, bold=True)
    ticker = (
        "SPAIN VOTES SUNDAY IN A SNAP ELECTION, POLLS PUTTING THE "
        "CONSERVATIVE PEOPLE'S PARTY AHEAD - GERMANY PASSED A RECORD EUR "
        "556BN BUDGET FOR 2027, 317-260 - PERU HELICOPTER CRASH KILLS 8 - "
        "OPENAI COUNTERSUED APPLE OVER TRADE SECRETS - US DISABLED A SHIP "
        "TRYING TO BREACH THE IRAN BLOCKADE - MALININ WON THE NHK TROPHY, "
        "305.31 POINTS - AIRSTRIKE ON A MYANMAR WEDDING KILLED ABOUT 20 - "
        "UN WARNS HUNGER WILL DEEPEN IN 16 COUNTRIES"
    )
    paragraph(cv, 104, 920, W - 128, ticker, 1, INK, leading=10)

    # ---- Footer ------------------------------------------------------
    cv.hline(24, 976, W - 48, INK, 2)
    draw_text(cv, 24, 986, "SOURCES: AP - REUTERS - RFE/RL - CNA - MSF", 1, GREY)
    draw_text_align(cv, 24, 986, W - 48, "COMPILED 29 NOV 2026", 1, GREY,
                    align="right")
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = draw_page()
    write_png(cv, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
