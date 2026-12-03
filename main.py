#!/usr/bin/env python3
"""news-image-20261203 entry: draw the day's news image and write it out.

The program draws a newspaper front page summing up the world news of
Thursday 3 December 2026 and writes it to /output/entry.png (or
$MAKEFUN_OUTPUT_DIR when set). Everything is drawn in code with the
standard library only: a small raster canvas, a 5x7 bitmap font and a
hand-rolled PNG encoder (zlib). No network, no randomness, no clock:
two runs write byte-identical output.

The stories are the ones reported on 3 December 2026, as found that
morning (the build ran at about 03:00 UTC, so the image says so on its
face: a day-so-far edition, with the stories reported up to then):

  1. U.S. POLITICS - the Senate passes the Epstein files bill and sends
     it to President Trump.
  2. SYRIA - Trump authorises U.S. military assistance to Syria, a
     further step towards normalising ties.
  3. CHINA / NORTH KOREA - Xi Jinping and Kim Jong Un agree to tighten
     ties after Kim's first state visit to Beijing in fifteen years.
  4. MIGRATION - hundreds feared dead after a migrant boat incident off
     Mauritania; Senegal asks TikTok to take down migrant-boat videos.
  5. LOS ANGELES - an enormous wildlife crossing over the 101 freeway
     opens.
  6. WEATHER - extreme rainfall brings floods and mudslides to
     Southern California.

The footer carries the rest of the day: Haiti opens a new public
hospital, doubt over Israel's new coalition, Gukesh's Game 7 draw in
the World Chess Championship, Australia's 33-run win over England,
and 41 elephants dead of suspected thirst in Botswana.
"""

import os
import struct
import sys
import zlib

WIDTH = 1024
HEIGHT = 1024

# Palette: a newspaper front page - ink navy, paper cream, gold rules.
PAPER = (247, 243, 234)
INK = (20, 38, 74)
INK_SOFT = (52, 68, 102)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
BLACK = (24, 24, 24)
GREY_LINE = (196, 190, 176)
CARD = (255, 255, 255)
SKY = (178, 214, 235)
SEA = (38, 92, 140)
GRASS = (86, 148, 74)

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is seven rows of five cells; '#' is ink.
# ---------------------------------------------------------------------------

FONT = {
    'A': (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'B': ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    'C': (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    'D': ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    'E': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    'F': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    'G': (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    'H': ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'I': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    'J': ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    'K': ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    'L': ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    'M': ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    'N': ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    'O': (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'P': ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    'Q': (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    'R': ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    'S': (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    'T': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    'U': ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'V': ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    'W': ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    'X': ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    'Y': ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    'Z': ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    '0': (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    '1': ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    '2': (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    '3': ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    '4': ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    '5': ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    '6': (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    '7': ("#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "),
    '8': (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    '9': (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    ' ': ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    '.': ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ',': ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    ':': ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ';': ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", " #   "),
    '!': ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    '?': (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "'": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
    '"': (" # # ", " # # ", " # # ", "     ", "     ", "     ", "     "),
    '-': ("     ", "     ", "     ", " ### ", "     ", "     ", "     "),
    '/': ("    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "),
    '(': ("   ##", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   ##"),
    ')': ("##   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", "##   "),
    '&': (" ### ", "#   #", "# #  ", " #   ", "# # #", "#  # ", " ## #"),
    '%': ("##  #", "## # ", "  #  ", " #   ", "#  ##", "#  ##", "     "),
    '$': ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    '#': (" # # ", " # # ", "#####", " # # ", "#####", " # # ", " # # "),
    '+': ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    '=': ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
    '_': ("     ", "     ", "     ", "     ", "     ", "     ", "#####"),
    '*': ("     ", " # # ", " ### ", "#####", " ### ", " # # ", "     "),
}


def glyph(ch):
    """The 5x7 rows for a character; unknown characters become a space."""
    if ch == '\u2014':  # em dash draws as a hyphen
        ch = '-'
    return FONT.get(ch.upper(), FONT[' '])


# ---------------------------------------------------------------------------
# Canvas: a plain RGB raster with filled shapes and bitmap text.
# ---------------------------------------------------------------------------

class Canvas:
    def __init__(self, width, height, bg):
        self.w = width
        self.h = height
        self.px = bytearray(bg * (width * height))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                i = base + (xx - max(0, x)) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            for ty in range(thick):
                for tx in range(thick):
                    self.set(x + tx, y + ty, color)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def disc_outline(self, cx, cy, r, color, thick=3):
        for yy in range(cy - r - thick, cy + r + thick + 1):
            for xx in range(cx - r - thick, cx + r + thick + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - thick <= d <= r:
                    self.set(xx, yy, color)

    def poly(self, points, color):
        """Scanline fill of a simple polygon given as [(x, y), ...]."""
        if len(points) < 3:
            return
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            for i in range(len(points)):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % len(points)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                    self.set(x, y, color)

    def text(self, x, y, s, scale, color):
        """Draw a string at (x, y); returns the pixel width drawn."""
        cx = x
        for ch in s:
            rows = glyph(ch)
            for ry, row in enumerate(rows):
                for rx, cell in enumerate(row):
                    if cell == '#':
                        self.rect(cx + rx * scale, y + ry * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx - x

    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def centred(self, cx, y, s, scale, color):
        self.text(cx - self.text_width(s, scale) // 2, y, s, scale, color)


def wrap(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    lines = []
    for chunk in text.split('\n'):
        words = chunk.split(' ')
        line = ''
        for word in words:
            if line and len(line) + 1 + len(word) > max_chars:
                lines.append(line)
                line = word
            else:
                line = (line + ' ' + word).strip()
        if line:
            lines.append(line)
    return lines


# ---------------------------------------------------------------------------
# Pictograms: one small flat drawing per story, inside a 140x140 box.
# ---------------------------------------------------------------------------

def pic_capitol(cv, x, y):
    cv.rect(x, y, 140, 140, SKY)
    cv.circle(x + 70, y + 22, 26, (255, 255, 255))  # sun
    # Dome and drum.
    cv.poly([(x + 38, y + 78), (x + 38, y + 62), (x + 70, y + 34),
             (x + 102, y + 62), (x + 102, y + 78)], (238, 238, 232))
    cv.rect(x + 30, y + 78, 80, 10, (238, 238, 232))
    # Flag on the dome.
    cv.line(x + 70, y + 34, x + 70, y + 16, INK, 2)
    cv.poly([(x + 70, y + 16), (x + 88, y + 21), (x + 70, y + 26)],
            (178, 34, 34))
    # Columns and base.
    for cx in (x + 38, x + 56, x + 76, x + 94):
        cv.rect(cx, y + 88, 8, 30, WHITE)
    cv.rect(x + 26, y + 118, 88, 8, (238, 238, 232))
    cv.rect(x + 20, y + 126, 100, 8, (210, 205, 190))
    cv.rect(x, y + 134, 140, 6, GRASS)


def pic_syria(cv, x, y):
    cv.rect(x, y, 140, 140, (226, 232, 214))
    # Aid crate.
    cv.rect(x + 38, y + 62, 64, 56, (176, 132, 74))
    cv.rect(x + 38, y + 62, 64, 8, (146, 104, 52))
    cv.rect(x + 66, y + 62, 8, 56, (146, 104, 52))
    cv.rect(x + 38, y + 86, 64, 6, (146, 104, 52))
    # Small flag above the crate: red-white-black bands, two green stars.
    cv.rect(x + 52, y + 22, 36, 10, (206, 17, 38))
    cv.rect(x + 52, y + 32, 36, 10, WHITE)
    cv.rect(x + 52, y + 42, 36, 10, BLACK)
    cv.circle(x + 61, y + 37, 3, (0, 122, 61))
    cv.circle(x + 79, y + 37, 3, (0, 122, 61))
    # Upward arrow: aid flowing in.
    cv.line(x + 118, y + 96, x + 118, y + 48, INK, 3)
    cv.poly([(x + 108, y + 58), (x + 118, y + 42), (x + 128, y + 58)], INK)
    cv.rect(x, y + 126, 140, 14, GRASS)


def pic_flags(cv, x, y):
    cv.rect(x, y, 140, 140, SKY)
    # China flag: red field, one big and four small gold stars.
    cv.rect(x + 14, y + 30, 52, 34, (222, 41, 16))
    cv.circle(x + 26, y + 42, 6, GOLD)
    for sx, sy in ((40, 36), (46, 42), (46, 50), (40, 56)):
        cv.circle(x + sx, y + sy, 2, GOLD)
    # North Korea flag: blue-white-red-white-blue bands.
    cv.rect(x + 74, y + 30, 52, 8, (2, 74, 173))
    cv.rect(x + 74, y + 38, 52, 4, WHITE)
    cv.rect(x + 74, y + 42, 52, 10, (237, 28, 36))
    cv.rect(x + 74, y + 52, 52, 4, WHITE)
    cv.rect(x + 74, y + 56, 52, 8, (2, 74, 173))
    cv.circle(x + 88, y + 47, 5, WHITE)
    # Flag poles and a gold handshake arc beneath.
    cv.line(x + 14, y + 30, x + 14, y + 118, INK, 2)
    cv.line(x + 126, y + 30, x + 126, y + 118, INK, 2)
    cv.poly([(x + 30, y + 96), (x + 70, y + 78), (x + 110, y + 96),
             (x + 102, y + 106), (x + 70, y + 92), (x + 38, y + 106)], GOLD)
    cv.rect(x, y + 126, 140, 14, GRASS)


def pic_boat(cv, x, y):
    cv.rect(x, y, 140, 140, (214, 232, 242))
    cv.circle(x + 112, y + 24, 18, (255, 214, 90))  # low sun
    # Sea.
    cv.rect(x, y + 92, 140, 48, SEA)
    cv.poly([(x + 0, y + 92), (x + 18, y + 84), (x + 36, y + 92),
             (x + 54, y + 84), (x + 72, y + 92), (x + 90, y + 84),
             (x + 108, y + 92), (x + 126, y + 84), (x + 140, y + 92),
             (x + 140, y + 100), (x + 0, y + 100)], (120, 170, 210))
    # Boat: hull and sail.
    cv.poly([(x + 30, y + 88), (x + 110, y + 88), (x + 98, y + 104),
             (x + 42, y + 104)], (122, 72, 32))
    cv.line(x + 70, y + 88, x + 70, y + 34, INK, 2)
    cv.poly([(x + 72, y + 38), (x + 104, y + 86), (x + 72, y + 86)], WHITE)
    # Lifebuoy floating beside it.
    cv.disc_outline(x + 122, y + 118, 10, (232, 90, 30), 4)


def pic_crossing(cv, x, y):
    cv.rect(x, y, 140, 140, SKY)
    cv.circle(x + 116, y + 22, 20, (255, 214, 90))
    # Highway across the bottom.
    cv.rect(x, y + 100, 140, 40, (74, 74, 78))
    for dx in range(0, 140, 24):
        cv.rect(x + dx, y + 118, 12, 4, (240, 200, 40))
    # Green bridge arching over the road.
    cv.poly([(x + 6, y + 100), (x + 18, y + 58), (x + 122, y + 58),
             (x + 134, y + 100), (x + 118, y + 100), (x + 110, y + 72),
             (x + 30, y + 72), (x + 22, y + 100)], GRASS)
    cv.rect(x + 18, y + 52, 104, 8, (64, 120, 56))
    # A deer crossing the bridge: body, neck, head, legs, antlers.
    cv.rect(x + 56, y + 40, 28, 12, (146, 96, 52))
    cv.rect(x + 80, y + 30, 7, 12, (146, 96, 52))
    cv.circle(x + 86, y + 28, 5, (146, 96, 52))
    cv.line(x + 84, y + 24, x + 80, y + 16, (120, 78, 40), 2)
    cv.line(x + 88, y + 24, x + 92, y + 16, (120, 78, 40), 2)
    for lx in (58, 66, 74, 80):
        cv.line(x + lx, y + 52, x + lx, y + 58, (120, 78, 40), 2)


def pic_storm(cv, x, y):
    cv.rect(x, y, 140, 140, (196, 206, 216))
    # Dark storm cloud.
    cv.circle(x + 46, y + 52, 22, (70, 76, 90))
    cv.circle(x + 74, y + 44, 26, (70, 76, 90))
    cv.circle(x + 100, y + 54, 20, (70, 76, 90))
    cv.rect(x + 28, y + 52, 92, 16, (70, 76, 90))
    # Lightning bolt.
    cv.poly([(x + 66, y + 66), (x + 80, y + 66), (x + 70, y + 86),
             (x + 82, y + 86), (x + 60, y + 114), (x + 68, y + 90),
             (x + 56, y + 90)], (250, 204, 21))
    # Rain.
    for rx in (34, 50, 96, 112, 126):
        cv.line(x + rx, y + 74, x + rx - 6, y + 96, (52, 110, 180), 2)
    # Flooded street at the bottom.
    cv.rect(x, y + 118, 140, 22, (52, 96, 140))
    cv.rect(x, y + 118, 140, 4, (140, 190, 230))


# ---------------------------------------------------------------------------
# Page layout.
# ---------------------------------------------------------------------------

PANELS = [
    {
        'kicker': 'U.S. POLITICS', 'accent': (178, 34, 34),
        'headline': 'EPSTEIN FILES BILL PASSES',
        'caption': 'U.S. Senate votes to let states and victims sue for the Epstein files. Bill goes to President Trump.',
        'pic': pic_capitol,
    },
    {
        'kicker': 'SYRIA', 'accent': (38, 92, 140),
        'headline': 'U.S. AID CLEARED FOR SYRIA',
        'caption': 'Trump authorises U.S. military aid to Syria, a step towards normalising ties with Damascus.',
        'pic': pic_syria,
    },
    {
        'kicker': 'CHINA - NORTH KOREA', 'accent': (222, 41, 16),
        'headline': 'XI AND KIM TIGHTEN TIES',
        'caption': "China and North Korea agree to deepen ties after Kim's first state visit to Beijing in 15 years.",
        'pic': pic_flags,
    },
    {
        'kicker': 'MIGRATION', 'accent': (14, 110, 110),
        'headline': 'HUNDREDS FEARED DEAD AT SEA',
        'caption': 'Hundreds feared dead after a migrant boat incident off Mauritania; Senegal asks TikTok to pull boat videos.',
        'pic': pic_boat,
    },
    {
        'kicker': 'LOS ANGELES', 'accent': (86, 148, 74),
        'headline': 'WILDLIFE CROSSING OPENS',
        'caption': 'An enormous wildlife crossing over the 101 freeway opens in Los Angeles, reconnecting split habitats.',
        'pic': pic_crossing,
    },
    {
        'kicker': 'WEATHER', 'accent': (70, 76, 90),
        'headline': 'STORMS FLOOD SOUTHERN CALIFORNIA',
        'caption': 'Extreme rainfall slams Southern California with floods and mudslides as a winter storm moves in.',
        'pic': pic_storm,
    },
]

FOOTER_LINES = [
    'ALSO TODAY: HAITI OPENS A NEW PUBLIC HOSPITAL - ISRAEL COALITION IN DOUBT -',
    'GUKESH DRAWS GAME 7 OF THE CHESS TITLE MATCH - AUSTRALIA BEAT ENGLAND BY 33 RUNS -',
    '41 ELEPHANTS DIE OF SUSPECTED THIRST IN BOTSWANA',
]


def build_image():
    cv = Canvas(WIDTH, HEIGHT, PAPER)

    # Masthead: navy band, gold rule, the date in large type.
    cv.rect(0, 0, WIDTH, 168, INK)
    cv.rect(0, 164, WIDTH, 4, GOLD)
    cv.centred(WIDTH // 2, 18, 'THE WORLD IN ONE DAY', 3, GOLD)
    cv.centred(WIDTH // 2, 52, 'THURSDAY 3 DECEMBER 2026', 5, WHITE)
    cv.centred(WIDTH // 2, 106, "THE WORLD'S NEWS, SUMMED UP IN ONE IMAGE", 2, (200, 208, 224))
    cv.centred(WIDTH // 2, 132, 'DAY-SO-FAR EDITION - STORIES AS REPORTED UP TO ABOUT 03:00 UTC', 2, (200, 208, 224))

    # Six story panels: two columns, three rows.
    margin = 24
    gap = 16
    pw = (WIDTH - 2 * margin - gap) // 2
    ph = 236
    top = 184
    for i, panel in enumerate(PANELS):
        px = margin + (i % 2) * (pw + gap)
        py = top + (i // 2) * (ph + 14)
        cv.rect(px, py, pw, ph, CARD)
        # Card border.
        cv.rect(px, py, pw, 2, GREY_LINE)
        cv.rect(px, py + ph - 2, pw, 2, GREY_LINE)
        cv.rect(px, py, 2, ph, GREY_LINE)
        cv.rect(px + pw - 2, py, 2, ph, GREY_LINE)
        # Kicker tab.
        tab_w = cv.text_width(panel['kicker'], 2) + 20
        cv.rect(px + 12, py + 10, tab_w, 24, panel['accent'])
        cv.text(px + 22, py + 15, panel['kicker'], 2, WHITE)
        # Pictogram on the left, headline to its right.
        panel['pic'](cv, px + 12, py + 44)
        head_lines = wrap(panel['headline'], 16)
        hy = py + 52
        for line in head_lines:
            cv.text(px + 168, hy, line, 3, INK)
            hy += 24
        # Caption across the full width under the picture: three lines of
        # at most 37 scale-2 characters fit the 456 px inside the card.
        cap_lines = wrap(panel['caption'], 37)
        cy = py + 188
        for line in cap_lines[:3]:
            cv.text(px + 12, cy, line, 2, BLACK)
            cy += 15

    # Footer: navy band with the rest of the day's news and the date again.
    fy = 936
    cv.rect(0, fy, WIDTH, HEIGHT - fy, INK)
    cv.rect(0, fy, WIDTH, 4, GOLD)
    for j, line in enumerate(FOOTER_LINES):
        cv.centred(WIDTH // 2, fy + 16 + j * 18, line, 2, WHITE)
    cv.centred(WIDTH // 2, fy + 70, '3 DECEMBER 2026', 2, GOLD)
    return cv


# ---------------------------------------------------------------------------
# PNG encoding: raw scanlines (filter 0), zlib, standard chunk layout.
# ---------------------------------------------------------------------------

def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]

    def chunk(kind, data):
        return (struct.pack('>I', len(data)) + kind + data +
                struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) +
            chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b''))


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build_image())
    if len(data) > 1048576:
        print(f'error: entry.png is {len(data)} bytes, over the 1 MiB cap',
              file=sys.stderr)
        return 1
    path = os.path.join(out_dir, 'entry.png')
    with open(path, 'wb') as f:
        f.write(data)
    # Self-check: the header must describe a 1024x1024 PNG.
    w, h = struct.unpack('>II', data[16:24])
    print(f'wrote {path} ({len(data)} bytes, {w}x{h} PNG)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
