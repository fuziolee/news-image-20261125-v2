#!/usr/bin/env python3
"""The World in One Day v2 - Wednesday, 25 November 2026.

Dense newspaper front page (1024x1024) summing up 25 November 2026's
world news: the 37 strongest verified stories across 7 regions, drawn
with a bitmap font defined in this file and encoded as PNG by hand.

Standard library only (os, struct, sys, zlib). No network, no fonts
from disk, no Pillow. Two runs produce byte-identical output.

Visual direction: a classic broadsheet front page on cream paper -
tight grid, one red accent reserved for the DATE CHECK banner, region
colours doing the wayfinding (map, legend and labels share one token
per region). Hierarchy: masthead date, four numbered hero stories
with a drawn illustration motif each, twelve small stories, the map
band, then 21 one-liners.

Design tokens (fixed once, used everywhere - see TOKENS):
  paper cream, ink near-black, region colours per region, type scale
  hero 3 / mid 2 / one-liner 1, one spacing rhythm (8px grid, 24px
  margin). No emoji, no gradients, no filler decoration.
"""

import os
import struct
import sys
import zlib

# ---------------------------------------------------------------- font
# 5x7 bitmap font, drawn from scratch for this entry. Each glyph is 7
# rows of 5 characters; '#' is a pixel, '.' is empty. Lowercase
# x-height sits on rows 2-5; ascenders reach row 0, descenders row 6.
# The lowercase 'g' is single-story: its bowl sits at x-height (rows
# 2-5) and its tail hooks LEFT along the bottom row, so it can never
# be mistaken for '9', whose bowl sits at cap height (rows 0-3) and
# whose tail curves down-right.
FONT = {
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("#####", "....#", "...#.", "....#", "....#", "#...#", ".###."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': ("..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    'a': (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".###.", "#....", "#....", "#...#", ".###."),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': (".....", ".....", ".###.", "#...#", "#...#", ".###.", "##..."),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    'j': ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.#..", "##.#.", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "####.", ".#...", ".#...", ".#..#", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#.##."),
    '&': (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '*': (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    ',': (".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", "..#..", ".#..."),
    '<': ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '>': (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."),
    '[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    ']': (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    '^': ("..#..", ".#.#.", "#...#", ".....", ".....", ".....", "....."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '`': ("..#..", ".#...", ".....", ".....", ".....", ".....", "....."),
    '{': ("...#.", "..#..", "..#..", ".##..", "..#..", "..#..", "...#."),
    '|': ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    '}': (".#...", "..#..", "..#..", "..##.", "..#..", "..#..", ".#..."),
    '~': (".....", ".....", ".##.#", "#.#.#", ".....", ".....", "....."),
    '\u2019': ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '\u2014': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '\u2013': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '\u00b7': (".....", ".....", ".....", ".##..", ".##..", ".....", "....."),
    '\u2022': (".....", ".....", ".###.", "#####", "#####", ".###.", "....."),
}

UNKNOWN_GLYPH = (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.")


def glyph(ch):
    return FONT.get(ch, UNKNOWN_GLYPH)


def text_width(text, scale):
    """Pixel width of text at the given scale (advance 6 units/char)."""
    return len(text) * 6 * scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns list of lines, each <= max_width px."""
    max_chars = max(1, max_width // (6 * scale))
    lines, cur = [], ""
    for word in text.split(" "):
        while len(word) > max_chars:  # one very long word: hard-split it
            lines.append(word[:max_chars])
            word = word[max_chars:]
        cand = word if not cur else cur + " " + word
        if len(cand) <= max_chars:
            cur = cand
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------- canvas
W, H = 1024, 1024


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = rgb

    def rect(self, x, y, w, h, rgb):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:(x1 - x0) * 3 + i] = rgb * (x1 - x0)

    def hline(self, x, y, w, rgb):
        self.rect(x, y, w, 1, rgb)

    def vline(self, x, y, h, rgb):
        self.rect(x, y, 1, h, rgb)

    def line(self, x0, y0, x1, y1, rgb):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, rgb)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, rgb, fill=False):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, rgb)
                elif r * r - 2 * r <= d <= r * r:
                    self.set(xx, yy, rgb)

    def disc(self, cx, cy, r, rgb):
        self.circle(cx, cy, r, rgb, fill=True)

    def ring(self, cx, cy, r, rgb):
        self.circle(cx, cy, r, rgb, fill=False)

    def triangle(self, x0, y0, x1, y1, x2, y2, rgb):
        """Filled triangle via scanline fill."""
        ys = sorted((y0, y1, y2))
        for y in range(ys[0], ys[2] + 1):
            xs = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2),
                                     (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if (y - ay) * (y - by) <= 0 and ay != by:
                    t = (y - ay) / (by - ay)
                    xs.append(ax + t * (bx - ax))
            if len(xs) >= 2:
                xa, xb = int(min(xs)), int(max(xs))
                self.rect(xa, y, xb - xa + 1, 1, rgb)

    def text(self, x, y, s, rgb, scale=1, bold=False):
        """Draw text; y is the top row. Returns x just past the text."""
        cx = x
        dx = max(1, scale // 3) if bold else 0
        for ch in s:
            g = glyph(ch)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '#':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, rgb)
                        if dx:
                            self.rect(cx + col * scale + dx,
                                      y + row * scale, scale, scale, rgb)
            cx += 6 * scale
        return cx

    def text_c(self, cx, y, s, rgb, scale=1, bold=False):
        """Centred text; returns nothing."""
        self.text(cx - text_width(s, scale) // 2, y, s, rgb, scale, bold)


# ------------------------------------------------------------------- png
def _chunk(kind, data):
    c = struct.pack(">I", len(data)) + kind + data
    return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_png(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


def out_path(name="entry.png"):
    d = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, name)
        with open(p, "wb") as f:
            f.write(b"")
        return p
    except OSError:
        return os.path.join(os.getcwd(), name)

# ------------------------------------------------------------- tokens
# One fixed palette, one type scale, one spacing rhythm. Every
# element below takes its colours and sizes from here only.
TOKENS = {
    "paper": bytes((247, 240, 224)),   # warm cream newsprint
    "paper2": bytes((240, 231, 210)),  # slightly deeper cream (bands)
    "ink": bytes((26, 24, 20)),        # near-black body text
    "ink_soft": bytes((74, 68, 58)),   # secondary text
    "rule": bytes((26, 24, 20)),       # black rules
    "rule_soft": bytes((178, 166, 144)),
    "accent": bytes((178, 34, 34)),    # red: DATE CHECK banner only
    "accent_ink": bytes((255, 255, 255)),
    "region": {
        "Europe": bytes((31, 93, 168)),       # blue
        "Middle East": bytes((160, 72, 0)),   # orange (darkened: 4.5:1+)
        "Asia": bytes((106, 62, 158)),        # purple
        "Americas": bytes((178, 34, 34)),     # red
        "Africa": bytes((30, 110, 55)),       # green (darkened: 4.5:1+)
        "Oceania": bytes((10, 104, 104)),     # teal (darkened: 4.5:1+)
        "Global": bytes((96, 96, 96)),        # grey
    },
}
REGION_ORDER = ["Europe", "Middle East", "Asia", "Americas",
                "Africa", "Oceania", "Global"]

# Type scale: masthead 4, hero headline 3 bold, mid headline 2 bold,
# kicker/label/body/one-liner 1.
SCALE = {"masthead": 4, "hero": 3, "mid": 2}
LH = {"hero": 24, "body": 10, "mid": 15, "one": 13}
MARGIN = 24
GUT = 12

# ------------------------------------------------------------- stories
# (region, topic, headline, summary, source, claim?)
# Heroes are stories 1-4; smalls 5-16; one-liners 17-37 in the v2
# numbering below. All verified in final-50.md of the v1 workdir.
# CLAIM = one side's account, not independently confirmed.
HEROES = [
    ("Global", "TRADE",
     "Trump proposes tariffs on 14 partners",
     "New levies on 14 partners over excess capacity; China faces "
     "20%. (Reuters)",
     "Reuters", False, "trade"),
    ("Middle East", "SHIPPING",
     "Iran says tankers hit mines in Hormuz",
     "IRGC said two oil tankers struck naval mines and caught fire. "
     "(Reuters)",
     "Reuters", True, "tanker"),
    ("Europe", "TECH",
     "EU unveils 50bn euro tech fund",
     "A 50bn euro fund and a Quantum Act to cut reliance on US and "
     "Chinese tech. (Reuters)",
     "Reuters", False, "tech"),
    ("Americas", "CRIME",
     "Cartagena siege ends, hostages freed",
     "Troops stormed a supermarket and freed about 20 hostages "
     "after a 17-hour siege. (BBC)",
     "BBC", False, "siege"),
]
SMALLS = [
    ("Asia", "SPACE", "Shenzhou-24 docks at Tiangong",
     "First Pakistani reaches station. (Xinhua)", "Xinhua", False),
    ("Asia", "MARKETS", "Asia stocks plunge on tariffs",
     "Korea -6.4%, Taiwan -8.6%. (Reuters)", "Reuters", False),
    ("Middle East", "GAZA",
     "Hamas chief killed in strike",
     "Security chief, family killed. (Al Jazeera)", "Al Jazeera", False),
    ("Middle East", "RIGHTS",
     "Amnesty: Gaza harms 'integral'",
     "Urges ICC probe; Israel denies. (Amnesty)", "Amnesty", True),
    ("Americas", "ECONOMY", "US inflation 3.8%",
     "Core PCE 3.3% as prices stay high. (Reuters)", "Reuters", False),
    ("Americas", "MIGRATION", "Garcia reaches Spain",
     "Ends US deportation fight. (BBC)", "BBC", False),
    ("Africa", "OBITUARY", "Pete Edochie dies at 79",
     "Dies aged 79 after cancer. (BBC)", "BBC", False),
    ("Africa", "POLITICS", "Ramaphosa wins court battle",
     "Court sets aside Phala Phala report. (BBC)", "BBC", False),
    ("Oceania", "SECURITY", "Solomons security pact signed",
     "Treaty bars foreign military bases. (BBC)", "BBC", False),
    ("Europe", "TECH", "Tesla vote delayed by EU",
     "Vote postponed to 15 December. (Reuters)", "Reuters", False),
    ("Europe", "ENERGY", "UK energy bills jump 26%",
     "Cap rises to 2,166 pounds a year. (Ofgem)", "Ofgem", False),
    ("Asia", "TECH", "Malaysia sues Google for $146m",
     "Alleges inaction on scam content. (Reuters)", "Reuters", False),
]
# (number, region, one-liner headline, claim?)
ONELINERS = [
    (17, "Europe", "Norse Atlantic cash 'critical'", False),
    (18, "Europe", "easyJet profit plunges 89 percent", False),
    (19, "Europe", "Montenegro 'on track' for EU 2028", False),
    (20, "Europe", "Greek strike halts ferries, flights", False),
    (21, "Europe", "Met still racist, review finds", False),
    (24, "Middle East", "Houthis claim Ras Tanura strike", True),
    (25, "Middle East", "Iraq court backs Kurd border troops", False),
    (26, "Middle East", "UN warns atrocity risk in Gaza", False),
    (27, "Middle East", "Israel shells south Lebanon", False),
    (28, "Middle East", "Saudi coalition hits Hodeidah port", False),
    (30, "Asia", "China warns US against new tariffs", False),
    (31, "Asia", "Japan services inflation 36-yr high", False),
    (32, "Asia", "India court quashes Gandhi probe", False),
    (33, "Asia", "India launches Nayi Chetna 5.0", False),
    (34, "Asia", "Bogor mine flood kills 3, traps 23", False),
    (35, "Americas", "Army detonates 5 tons of explosive", False),
    (36, "Americas", "Six dead in Mississippi plane crash", False),
    (40, "Africa", "RSF drones kill 19 in Sudan", True),
    (41, "Africa", "Plane lost in Congo; rebels claim", True),
    (46, "Oceania", "Australia passes duty-of-care law", False),
    (47, "Oceania", "Flinders bushfire threatens homes", False),
]

# (utc time, text) - six entries for THE DAY IN UTC strip.
TIMELINE = [
    ("00:18", "Shenzhou-24 launches for Tiangong"),
    ("03:56", "First Pakistani docks at station"),
    ("06:41", "Ramaphosa wins Phala Phala case"),
    ("09:46", "Iran says tankers hit mines"),
    ("13:30", "US inflation 3.8%; tariffs proposed"),
    ("15:00", "Army detonates 5 tons in Iowa"),
]

# (number, lon, lat) - hero dots on the map; numbers match heroes.
MAP_DOTS = [
    (1, -77.0, 38.9),    # Washington
    (2, 56.5, 26.6),     # Strait of Hormuz
    (3, 4.35, 50.85),    # Brussels
    (4, -75.5, 10.4),    # Cartagena
]

# ------------------------------------------------------------- layout
# Vertical budget (1024 tall, margin 24):
#   kicker 12-30 | masthead 38-100 | timeline 104-146
#   heroes 154-470 (2 rows x 152) | smalls 478-662 (2 rows x 88)
#   map band 670-848 | DATE CHECK 856-890 | footer 898-960


def draw_kicker(cv):
    t = TOKENS
    cv.text_c(W // 2, 12, "ONE DAY OF WORLD NEWS, ONE PICTURE",
              t["ink"], 1, bold=True)
    cv.hline(MARGIN, 28, W - 2 * MARGIN, t["rule"])


def draw_masthead(cv):
    t = TOKENS
    cv.text_c(W // 2, 36, "WEDNESDAY, 25 NOVEMBER 2026",
              t["ink"], SCALE["masthead"], bold=True)
    cv.text_c(W // 2, 76, "37 STORIES  \u00b7  7 REGIONS  \u00b7  ONE DAY",
              t["ink_soft"], 1, bold=True)
    cv.hline(MARGIN, 94, W - 2 * MARGIN, t["rule"])
    cv.hline(MARGIN, 97, W - 2 * MARGIN, t["rule_soft"])


def draw_timeline(cv):
    t = TOKENS
    y0, y1 = 104, 146
    cv.rect(MARGIN, y0, W - 2 * MARGIN, y1 - y0, t["paper2"])
    cv.text(MARGIN + 10, y0 + 6, "THE DAY IN UTC", t["ink"], 1, bold=True)
    cv.vline(MARGIN + 118, y0 + 4, y1 - y0 - 8, t["rule_soft"])
    x = MARGIN + 130
    slot = (W - MARGIN - x - 8) // 6
    for hhmm, txt in TIMELINE:
        cv.text(x, y0 + 6, hhmm, t["accent"], 1, bold=True)
        lines = wrap_text(txt, slot - 8, 1)
        yy = y0 + 17
        for ln in lines[:2]:
            cv.text(x, yy, ln, t["ink"], 1)
            yy += 10
        x += slot
    cv.hline(MARGIN, y1, W - 2 * MARGIN, t["rule"])


# ------------------------------------------------------------- motifs
# Simple drawn illustration motifs for the hero cards, built from
# the canvas primitives only (rects, lines, circles, triangles).
def draw_motif(cv, x, y, w, h, kind, col):
    t = TOKENS
    cx = x + w // 2
    cy = y + h // 2
    if kind == "trade":
        # Three ascending bars and a rising arrow.
        base = cy + 26
        bars = [(cx - 34, 18), (cx - 10, 30), (cx + 14, 44)]
        for bx, bh in bars:
            cv.rect(bx, base - bh, 16, bh, col)
        cv.line(cx - 38, base - 20, cx + 34, base - 50, t["ink"])
        cv.line(cx + 34, base - 50, cx + 22, base - 50, t["ink"])
        cv.line(cx + 34, base - 50, cx + 34, base - 38, t["ink"])
        cv.hline(cx - 40, base, 84, t["ink"])
    elif kind == "tanker":
        # Ship hull, bridge, flame, waves.
        cv.rect(cx - 38, cy - 6, 76, 14, col)
        cv.triangle(cx - 38, cy - 6, cx - 38, cy + 8, cx - 26, cy + 8, col)
        cv.rect(cx + 12, cy - 20, 16, 14, t["ink"])
        cv.rect(cx + 16, cy - 28, 3, 8, t["ink"])
        cv.triangle(cx - 6, cy - 22, cx + 2, cy - 38, cx + 10, cy - 22,
                    t["accent"])
        for wx in (cx - 40, cx - 12, cx + 16):
            cv.line(wx, cy + 20, wx + 12, cy + 26, t["region"]["Oceania"])
            cv.line(wx + 12, cy + 26, wx + 24, cy + 20,
                    t["region"]["Oceania"])
    elif kind == "tech":
        # Microchip with pins and a circuit trace.
        cv.rect(cx - 22, cy - 22, 44, 44, col)
        cv.rect(cx - 13, cy - 13, 26, 26, t["paper2"])
        cv.rect(cx - 6, cy - 6, 12, 12, col)
        for px in (cx - 18, cx - 6, cx + 6, cx + 18):
            cv.vline(px, cy - 32, 10, t["ink"])
            cv.vline(px, cy + 22, 10, t["ink"])
            cv.hline(cx - 32, cy - 18 + (px - cx + 18) // 12 * 12, 10,
                     t["ink"])
            cv.hline(cx + 22, cy - 18 + (px - cx + 18) // 12 * 12, 10,
                     t["ink"])
        cv.line(cx - 32, cy + 30, cx - 32, cy + 40, t["ink"])
        cv.disc(cx - 32, cy + 40, 3, t["accent"])
    elif kind == "siege":
        # Storefront with door, awning stripes and a shield.
        cv.rect(cx - 34, cy - 26, 68, 52, col)
        cv.rect(cx - 34, cy - 26, 68, 10, t["paper2"])
        for sx in range(cx - 34, cx + 34, 12):
            cv.rect(sx, cy - 26, 6, 10, t["accent"])
        cv.rect(cx - 8, cy + 2, 16, 24, t["paper"])
        cv.disc(cx, cy - 34, 9, t["accent"])
        cv.text_c(cx, cy - 38, "!", t["accent_ink"], 1, bold=True)


def draw_hero(cv, x, y, w, h, num, story):
    t = TOKENS
    region, topic, head, summ, src, claim, motif = story
    col = t["region"][region]
    cv.rect(x, y, w, h, t["paper2"])
    cv.rect(x, y, w, 3, col)
    # Motif strip on the right, separated by a rule.
    mw = 108
    mx = x + w - mw
    cv.vline(mx, y + 3, h - 3, t["rule_soft"])
    draw_motif(cv, mx + 4, y + 8, mw - 8, h - 16, motif, col)
    # Numbered circle.
    cx, cy, r = x + 20, y + 19, 12
    cv.disc(cx, cy, r, col)
    cv.text_c(cx, cy - 4, str(num), t["accent_ink"], 1, bold=True)
    # Region - topic label + tag (tag stays left of the motif strip).
    lx = x + 38
    cv.text(lx, y + 8, region.upper() + "  \u00b7  " + topic.upper(),
            col, 1, bold=True)
    tag = "CLAIM" if claim else "REPORTED 25 NOV"
    tag_w = text_width(tag, 1) + 10
    cv.rect(mx - tag_w - 8, y + 6, tag_w, 11,
            t["accent"] if claim else t["ink"])
    cv.text(mx - tag_w - 3, y + 8, tag, t["accent_ink"], 1, bold=True)
    # Headline, bold, scale 3, up to 3 lines.
    hy = y + 34
    for ln in wrap_text(head, w - mw - 20, SCALE["hero"])[:3]:
        cv.text(x + 10, hy, ln, t["ink"], SCALE["hero"], bold=True)
        hy += LH["hero"]
    # Summary, up to 2 lines.
    sy = y + 34 + 3 * LH["hero"] + 4
    for ln in wrap_text(summ, w - mw - 20, 1)[:2]:
        cv.text(x + 10, sy, ln, t["ink_soft"], 1)
        sy += LH["body"]


def draw_heroes(cv):
    y0 = 154
    hw = (W - 2 * MARGIN - GUT) // 2
    hh = 152
    for i, story in enumerate(HEROES):
        x = MARGIN + (i % 2) * (hw + GUT)
        y = y0 + (i // 2) * (hh + GUT)
        draw_hero(cv, x, y, hw, hh, i + 1, story)


def draw_small(cv, x, y, w, h, num, story):
    t = TOKENS
    region, topic, head, summ, src, claim = story
    col = t["region"][region]
    cv.rect(x, y, w, h, t["paper2"])
    cv.rect(x, y, 3, h, col)
    cv.text(x + 8, y + 5, str(num) + ". " + region.upper(),
            col, 1, bold=True)
    if claim:
        cv.text(x + w - 34, y + 5, "CLAIM", t["accent"], 1, bold=True)
    hy = y + 17
    for ln in wrap_text(head, w - 14, SCALE["mid"])[:3]:
        cv.text(x + 8, hy, ln, t["ink"], SCALE["mid"], bold=True)
        hy += LH["mid"]
    sy = y + 17 + 3 * LH["mid"] + 2
    for ln in wrap_text(summ, w - 14, 1)[:2]:
        cv.text(x + 8, sy, ln, t["ink_soft"], 1)
        sy += LH["body"] - 1


def draw_smalls(cv):
    y0 = 478
    sw = (W - 2 * MARGIN - 5 * 8) // 6
    sh = 88
    for i, story in enumerate(SMALLS):
        x = MARGIN + (i % 6) * (sw + 8)
        y = y0 + (i // 6) * (sh + 8)
        draw_small(cv, x, y, sw, sh, i + 5, story)


# ------------------------------------------------------------- map band
# Rough continent blocks as (lon0, lat0, lon1, lat1) rectangles.
# Enough to read as a world map at this size; drawn, not copied.
LAND = [
    (-168, 55, -140, 70), (-140, 50, -95, 70), (-125, 25, -66, 50),
    (-100, 15, -80, 30), (-85, 8, -78, 15),
    (-58, 60, -22, 80),
    (-78, 5, -50, 10), (-75, -8, -38, 5), (-70, -25, -38, -8),
    (-70, -40, -55, -25), (-70, -55, -62, -40),
    (-11, 36, 10, 60), (5, 55, 30, 70), (20, 42, 42, 60),
    (-18, 15, 32, 35), (-17, -5, 42, 15), (10, -20, 40, -5),
    (12, -35, 33, -20), (43, -25, 50, -12),
    (35, 45, 180, 70), (40, 36, 60, 45), (60, 25, 135, 45),
    (75, 8, 90, 35), (90, 20, 108, 28), (100, 5, 105, 22),
    (95, -5, 120, 2), (122, -5, 141, 0), (130, 30, 141, 45),
    (140, 31, 145, 39),
    (113, -38, 154, -11), (166, -47, 178, -34),
]
LAND_COLOR = bytes((214, 200, 164))
SEA_COLOR = bytes((226, 232, 222))


def _map_xy(mx, my, mw, mh, lon, lat):
    x = mx + int((lon + 180.0) * mw / 360.0)
    y = my + int((75.0 - lat) * mh / 135.0)
    return x, y


def draw_map_band(cv):
    t = TOKENS
    y0 = 670
    cv.hline(MARGIN, y0, W - 2 * MARGIN, t["rule"])
    cv.text(MARGIN, y0 + 8, "WHERE IT HAPPENED", t["ink"], 1, bold=True)
    cv.text(MARGIN, y0 + 20, "Hero stories 1-4, by region colour.",
            t["ink_soft"], 1)
    # Map box on the left (240 wide -> 92 tall).
    mx, my, mw, mh = MARGIN, y0 + 34, 240, 92
    cv.rect(mx, my, mw, mh, SEA_COLOR)
    cv.rect(mx, my, mw, 1, t["rule_soft"])
    cv.rect(mx, my + mh - 1, mw, 1, t["rule_soft"])
    cv.rect(mx, my, 1, mh, t["rule_soft"])
    cv.rect(mx + mw - 1, my, 1, mh, t["rule_soft"])
    for lon0, lat0, lon1, lat1 in LAND:
        x0, y0m = _map_xy(mx, my, mw, mh, lon0, lat0)
        x1, y1m = _map_xy(mx, my, mw, mh, lon1, lat1)
        cv.rect(x0, y1m, x1 - x0, y0m - y1m, LAND_COLOR)
    for num, lon, lat in MAP_DOTS:
        x, y = _map_xy(mx, my, mw, mh, lon, lat)
        region = HEROES[num - 1][0]
        cv.disc(x, y, 9, t["region"][region])
        cv.ring(x, y, 9, t["ink"])
        cv.text_c(x, y - 4, str(num), t["accent_ink"], 1, bold=True)
    # Legend under the map, 2 columns x 4 rows.
    lx, ly = mx, my + mh + 8
    for i, reg in enumerate(REGION_ORDER):
        xx = lx + (i % 2) * 122
        yy = ly + (i // 2) * 12
        cv.rect(xx, yy, 8, 8, t["region"][reg])
        cv.text(xx + 11, yy + 1, reg, t["ink"], 1)
    # ALSO ON ... one-liners on the right, 3 columns x 7 rows.
    ax = MARGIN + 240 + 16
    aw = W - MARGIN - ax
    cv.text(ax, y0 + 8, "ALSO ON WEDNESDAY 25 NOVEMBER", t["ink"], 1,
            bold=True)
    cv.text(ax, y0 + 20, "21 more stories, one line each. * = CLAIM.",
            t["ink_soft"], 1)
    col_w = (aw - 2 * 8) // 3
    per_col = (len(ONELINERS) + 2) // 3
    for ci in range(3):
        cx = ax + ci * (col_w + 8)
        for ri in range(per_col):
            idx = ci * per_col + ri
            if idx >= len(ONELINERS):
                break
            num, region, head, claim = ONELINERS[idx]
            y = y0 + 34 + ri * LH["one"]
            cv.text(cx, y, str(num) + ".", t["region"][region], 1,
                    bold=True)
            xe = cv.text(cx + 20, y, head, t["ink"], 1)
            if claim:
                cv.text(xe + 2, y, "*", t["accent"], 1, bold=True)


def draw_banner_footer(cv):
    t = TOKENS
    y0 = 856
    cv.rect(MARGIN, y0, W - 2 * MARGIN, 34, t["accent"])
    cv.text_c(W // 2, y0 + 6,
              "DATE CHECK: EVERY STORY HERE HAPPENED OR WAS FIRST "
              "REPORTED ON 25 NOVEMBER 2026.",
              t["accent_ink"], 1, bold=True)
    cv.text_c(W // 2, y0 + 19,
              "CLAIM = ONE SIDE'S ACCOUNT, NOT INDEPENDENTLY CONFIRMED.",
              t["accent_ink"], 1)
    fy = 898
    cv.text_c(W // 2, fy,
              "Every story here happened or was first reported on "
              "25 November 2026.",
              t["ink"], 1, bold=True)
    cv.text_c(W // 2, fy + 12,
              "CLAIM = one side's account, not independently confirmed.",
              t["ink_soft"], 1)
    srcs = ("Sources: Reuters, AP, BBC, Al Jazeera, Bloomberg, AFP, "
            "Xinhua, SCMP, The Hindu, The Guardian, ABC, RNZ, "
            "LiveLaw, PIB India.")
    cv.text_c(W // 2, fy + 26, srcs, t["ink_soft"], 1)
    cv.text_c(W // 2, fy + 40,
              "THE WORLD IN ONE DAY  \u00b7  WEDNESDAY, 25 NOVEMBER 2026"
              "  \u00b7  37 STORIES  \u00b7  7 REGIONS",
              t["ink_soft"], 1, bold=True)
    cv.text_c(W // 2, fy + 56,
              "Next edition: Thursday, 26 November 2026.",
              t["ink_soft"], 1)
    cv.hline(MARGIN, 996, W - 2 * MARGIN, t["rule"])


def build():
    cv = Canvas(W, H, TOKENS["paper"])
    draw_kicker(cv)
    draw_masthead(cv)
    draw_timeline(cv)
    draw_heroes(cv)
    draw_smalls(cv)
    draw_map_band(cv)
    draw_banner_footer(cv)
    return cv


def glyph_test():
    """Render a glyph-distinctness strip: 'g' vs '9' at scales 1-3."""
    cv = Canvas(1024, 200, TOKENS["paper"])
    t = TOKENS
    y = 10
    for scale in (1, 2, 3):
        cv.text(20, y, "g 9  grounds  Johannesburg  43.9bn  g9g9  99gg",
                t["ink"], scale, bold=(scale > 1))
        y += 7 * scale + 16
    return cv


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--glyph-test":
        cv = glyph_test()
        path = out_path("glyph-test.png")
    else:
        cv = build()
        path = out_path()
    with open(path, "wb") as f:
        f.write(encode_png(cv))
    sys.stdout.write("wrote %s (%d bytes)\n" % (path, os.path.getsize(path)))


if __name__ == "__main__":
    main()
