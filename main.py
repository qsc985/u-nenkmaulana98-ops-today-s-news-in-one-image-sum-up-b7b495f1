#!/usr/bin/env python3
"""Draw entry.png: a one-page newspaper front page summing up the world
news of Sunday 6 December 2026. Output: 1024x1024 PNG, under 1 MiB.
All news is embedded below; the program needs no network.

Pure standard library only. The image is drawn on a raw RGB canvas and
written with a minimal PNG encoder (zlib). Text uses a bitmap font shipped
in this repository (fonts/font16.bin: DejaVu Sans regular+bold rasterized
at 16 px at build time). The grader sandbox runs `python3 -P -s` with no
Pillow and no system fonts, so the program must depend on neither.

Font file format (fonts/font16.bin):
  magic "F16A", 1 byte face count, 1 byte char count,
  char count x uint16BE code points,
  then per face, per char: 1 byte advance in quarter pixels,
  then 20 rows x 3 bytes, MSB-first bits of a 20x20 cell
  (each glyph drawn with its ascender top at row 0).

Stories were verified against real reporting (AP, BBC News, Formula1.com,
The Wall Street Journal, Chinese state media, France 24, ABC News) as
reported by the time this page was made.
"""
import binascii
import math
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (248, 244, 232)
INK = (26, 26, 26)
RED = (176, 42, 32)
NAVY = (31, 58, 95)
GOLD = (201, 162, 39)
UNBLUE = (74, 144, 194)
TEAL = (42, 127, 111)
SLATE = (52, 58, 64)
GREY = (110, 108, 100)
BODY = (58, 58, 58)

DATE = "6 December 2026"
CELL = 20  # font cell size in source pixels (nominal font size 16)


# ---------------------------------------------------------------- canvas
pix = bytearray(W * H * 3)
for _i in range(W * H):
    pix[3 * _i] = PAPER[0]
    pix[3 * _i + 1] = PAPER[1]
    pix[3 * _i + 2] = PAPER[2]


def fill_rect(x, y, w, h, color):
    if w <= 0 or h <= 0:
        return
    x0 = max(int(x), 0)
    y0 = max(int(y), 0)
    x1 = min(int(x) + int(w), W)
    y1 = min(int(y) + int(h), H)
    if x0 >= x1 or y0 >= y1:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        pix[base:base + len(row)] = row


def rect(x0, y0, x1, y1, fill=None, outline=None, width=1):
    if fill is not None:
        fill_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, fill)
    if outline is not None:
        fill_rect(x0, y0, x1 - x0 + 1, width, outline)
        fill_rect(x0, y1 - width + 1, x1 - x0 + 1, width, outline)
        fill_rect(x0, y0, width, y1 - y0 + 1, outline)
        fill_rect(x1 - width + 1, y0, width, y1 - y0 + 1, outline)


def disc(cx, cy, r, color):
    if r <= 0:
        fill_rect(cx, cy, 1, 1, color)
        return
    for y in range(cy - r, cy + r + 1):
        dy = y - cy
        hw = int(math.sqrt(max(0, r * r - dy * dy)))
        fill_rect(cx - hw, y, 2 * hw + 1, 1, color)


def line(x0, y0, x1, y1, w, color):
    r = max(0, w // 2)
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        t = i / steps
        disc(int(round(x0 + (x1 - x0) * t)),
             int(round(y0 + (y1 - y0) * t)), r, color)


def fill_poly(pts, color):
    ys = [p[1] for p in pts]
    ylo = max(min(ys), 0)
    yhi = min(max(ys), H - 1)
    n = len(pts)
    for y in range(ylo, yhi + 1):
        xs = []
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            xa = int(math.ceil(xs[i]))
            xb = int(math.floor(xs[i + 1]))
            fill_rect(xa, y, xb - xa + 1, 1, color)


def fill_ellipse(x0, y0, x1, y1, color):
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    rx = (x1 - x0) / 2.0
    ry = (y1 - y0) / 2.0
    for y in range(max(y0, 0), min(y1, H - 1) + 1):
        dy = (y + 0.5 - cy) / ry
        if abs(dy) >= 1:
            continue
        hw = rx * math.sqrt(1 - dy * dy)
        xa = int(math.ceil(cx - hw))
        xb = int(math.floor(cx + hw))
        fill_rect(xa, y, xb - xa + 1, 1, color)


# ------------------------------------------------------------------- font
def load_font():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "fonts", "font16.bin")
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] != b"F16A":
        raise ValueError("bad font file")
    nfaces = data[4]
    nchars = data[5]
    pos = 6
    codes = [struct.unpack(">H", data[pos + 2 * i:pos + 2 * i + 2])[0]
             for i in range(nchars)]
    pos += 2 * nchars
    faces = []
    for _ in range(nfaces):
        glyphs = {}
        for code in codes:
            adv_q = data[pos]
            bits = data[pos + 1:pos + 1 + 3 * CELL]
            ink = []
            for r in range(CELL):
                row = int.from_bytes(bits[3 * r:3 * r + 3], "big")
                for c in range(CELL):
                    if row & (1 << (CELL - 1 - c)):
                        ink.append((r, c))
            glyphs[code] = (adv_q, ink)
            pos += 1 + 3 * CELL
        faces.append(glyphs)
    return faces


FONTS = load_font()


def text_w(s, size, bold=False):
    face = FONTS[1 if bold else 0]
    scale = size / 16.0
    w = 0.0
    for ch in s:
        g = face.get(ord(ch))
        if g is None:
            w += 4.5 * scale
        else:
            w += g[0] / 4.0 * scale
    return w


def draw_text(x, y, s, size, bold, color, anchor="la"):
    face = FONTS[1 if bold else 0]
    scale = size / 16.0
    if anchor == "ma":
        x = x - text_w(s, size, bold) / 2.0
    block = max(1, int(round(scale)))
    cx = float(x)
    yi = int(y)
    for ch in s:
        g = face.get(ord(ch))
        if g is None:
            cx += 4.5 * scale
            continue
        adv_q, ink = g
        ix = int(round(cx))
        for (r, c) in ink:
            fill_rect(ix + int(c * scale), yi + int(r * scale),
                      block, block, color)
        cx += adv_q / 4.0 * scale
    return cx


def wrap(text, size, bold, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_w(t, size, bold) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(lines, x, y, size, bold, fill, leading):
    for ln in lines:
        draw_text(x, y, ln, size, bold, fill)
        y += leading
    return y


def source_line(source, x, y, fnt_size=14):
    draw_text(x, y, "Source: %s  \u00b7  %s" % (source, DATE),
              fnt_size, False, GREY)


# -------------------------------------------------------------------- png
def save_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += pix[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", binascii.crc32(tag + data) & 0xffffffff)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)


# -------------------------------------------------------------- masthead
fill_rect(28, 28, 968, 3, INK)
draw_text(512, 42, "THE SUNDAY NEWS", 60, True, INK, anchor="ma")
draw_text(512, 112, "S U N D A Y ,  6  D E C E M B E R  2 0 2 6",
          21, True, RED, anchor="ma")
fill_rect(28, 146, 968, 2, INK)

# ------------------------------------------- lead story: Reko Diq attack
ly = 162
draw_text(28, ly, "PAKISTAN  \u00b7  SECURITY", 19, True, RED)
draw_text(28, ly + 28, "Gunmen storm Pakistan", 45, True, INK)
draw_text(28, ly + 84, "mine, seize hostages", 45, True, INK)
lead_body = ("Five people are killed and about two dozen taken hostage, "
             "including foreign nationals, in a dawn attack on Barrick "
             "Mining's Reko Diq copper-gold camp in Balochistan, as "
             "troops secure some 950 people.")
lines = wrap(lead_body, 20, False, 596)
y = draw_lines(lines, 28, ly + 136, 20, False, BODY, 27)
source_line("The Associated Press", 28, y + 6, 15)
# pictogram: desert dusk panel, mine headframe + rescue lights
rect(668, ly, 996, ly + 236, fill=(58, 44, 38), outline=INK, width=2)
fill_ellipse(930, ly + 22, 972, ly + 64, (245, 214, 130))
# mine headframe
line(716, ly + 220, 716, ly + 90, 8, (220, 200, 160))
line(716, ly + 90, 776, ly + 220, 8, (220, 200, 160))
line(716, ly + 90, 700, ly + 220, 6, (220, 200, 160))
line(700, ly + 220, 776, ly + 220, 6, (220, 200, 160))
line(716, ly + 90, 760, ly + 140, 5, (220, 200, 160))
line(716, ly + 140, 748, ly + 220, 5, (220, 200, 160))
# ground + rescue beacon
fill_rect(668, ly + 220, 328, 16, (40, 30, 26))
fill_poly([(850, ly + 150), (880, ly + 210), (820, ly + 210)], (176, 42, 32))
fill_rect(844, ly + 210, 12, 10, (176, 42, 32))
draw_text(676, ly + 8, "REKO DIQ", 16, True, (245, 214, 130))

# ---------------------------------------------------------- 2x2 grid
cards = [
    # (kicker, kicker_color, headline, body, source, icon)
    ("SPORT  \u00b7  FORMULA 1", RED,
     "Hadjar takes maiden pole in Abu Dhabi",
     "Red Bull's Isack Hadjar clocks 1:23.956 to head Kimi Antonelli "
     "by 0.117s and lead the grid for today's season finale.",
     "Formula1.com", "flag"),
    ("UNITED STATES  \u00b7  WHITE HOUSE", NAVY,
     "Trump names Waltz press secretary",
     "President Trump names UN ambassador Mike Waltz as White House "
     "press secretary, starting 1 January.",
     "BBC News", "podium"),
    ("MIDDLE EAST  \u00b7  GULF", TEAL,
     "US F-16 goes down near Hormuz",
     "A US fighter jet crashes near the Strait of Hormuz and its "
     "pilot is rescued, with help from a drone boat, in good shape.",
     "The Wall Street Journal", "jet"),
    ("CHINA  \u00b7  DISASTER", SLATE,
     "Truck fire in Fujian tunnel kills 26",
     "A truck catches fire in the Jikeng tunnel on the "
     "Shenyang-Haikou expressway on 5 Dec; the cause is not yet known.",
     "Chinese state media", "flame"),
]

gx0, gy0, cw, ch, gap = 28, 428, 468, 186, 16


def icon_flag(x, y, s):
    fill_rect(x, y, s, s, (238, 234, 222))
    # checkered flag
    for r in range(4):
        for c in range(6):
            if (r + c) % 2 == 0:
                fill_rect(x + 10 + c * 12, y + 10 + r * 12, 12, 12,
                          (20, 20, 20))
    fill_rect(x + 11, y + 58, 3, s - 65, INK)
    fill_rect(x + 8, y + s - 8, 76, 4, (120, 110, 95))


def icon_podium(x, y, s):
    fill_rect(x, y, s, s, (238, 234, 222))
    fill_rect(x + 30, y + 18, 36, 44, NAVY)
    fill_rect(x + 8, y + 40, 20, 22, (120, 128, 140))
    fill_rect(x + 68, y + 48, 20, 14, (120, 128, 140))
    fill_rect(x + 8, y + 62, 80, 16, (200, 192, 172))
    draw_text(x + 48, y + 30, "1", 22, True, (255, 255, 255), anchor="ma")


def icon_jet(x, y, s):
    fill_rect(x, y, s, s, (214, 232, 244))
    fill_poly([(x + 12, y + 56), (x + 62, y + 30), (x + 88, y + 44),
               (x + 62, y + 52), (x + 40, y + 66)], (52, 58, 64))
    fill_poly([(x + 44, y + 52), (x + 58, y + 70), (x + 34, y + 68)],
              (52, 58, 64))
    fill_rect(x + 4, y + 54, 9, 4, (255, 150, 40))
    fill_ellipse(x + 66, y + 12, x + 88, y + 34, (245, 214, 130))


def icon_flame(x, y, s):
    fill_rect(x, y, s, s, (238, 234, 222))
    fill_poly([(x + 48, y + 12), (x + 72, y + 48), (x + 66, y + 78),
               (x + 30, y + 78), (x + 24, y + 48)], (230, 90, 30))
    fill_poly([(x + 48, y + 40), (x + 62, y + 62), (x + 58, y + 78),
               (x + 38, y + 78), (x + 34, y + 62)], (245, 200, 60))
    fill_rect(x + 10, y + 78, 76, 8, INK)


ICONS = {"flag": icon_flag, "podium": icon_podium,
         "jet": icon_jet, "flame": icon_flame}

for i, (kicker, kc, head, body, source, icon) in enumerate(cards):
    cx = gx0 + (i % 2) * (cw + gap)
    cy = gy0 + (i // 2) * (ch + gap)
    rect(cx, cy, cx + cw, cy + ch, outline=(190, 184, 170), width=2)
    fill_rect(cx, cy, cw + 1, 30, kc)
    draw_text(cx + 12, cy + 5, kicker, 15, True, (255, 255, 255))
    ICONS[icon](cx + cw - 104, cy + 42, 92)
    hl = wrap(head, 24, True, cw - 132)
    y = draw_lines(hl, cx + 12, cy + 40, 24, True, INK, 30)
    bl = wrap(body, 16, False, cw - 132)
    y = draw_lines(bl, cx + 12, y + 4, 16, False, BODY, 21)
    source_line(source, cx + 12, cy + ch - 22, 13)

# ------------------------------------------------------ also today strip
ay = 826
fill_rect(28, ay, 968, 2, INK)
draw_text(28, ay + 8, "ALSO TODAY", 19, True, RED)
mini = [
    ("Bolton jailed for six months",
     "The former national security adviser is sentenced for retaining "
     "classified material.",
     "BBC News"),
    ("Gambia votes as Barrow seeks third term",
     "Gambians vote in a presidential election; the incumbent is "
     "favoured to win again.",
     "France 24"),
    ("Michael Caine dies at 93",
     "The Oscar-winning actor dies aged 93 on 1 Dec; tributes pour in "
     "for a career spanning seven decades.",
     "ABC News"),
]
col_w = (996 - 28 - 2 * 24) // 3
for j, (mh, mb, msrc) in enumerate(mini):
    mx = 28 + j * (col_w + 24)
    hl = wrap(mh, 20, True, col_w)
    y = draw_lines(hl, mx, ay + 36, 20, True, INK, 26)
    bl = wrap(mb, 15, False, col_w)
    y = draw_lines(bl, mx, y + 3, 15, False, BODY, 20)
    source_line(msrc, mx, y + 2, 13)

fill_rect(28, 996, 968, 2, INK)
draw_text(512, 1004, "6 December 2026  \u00b7  World news in one image  \u00b7  "
          "Sources: AP, BBC News, Formula1.com, The Wall Street Journal, "
          "Chinese state media, France 24, ABC News",
          12, False, GREY, anchor="ma")

OUT = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
save_png(OUT)
print("saved", OUT)
