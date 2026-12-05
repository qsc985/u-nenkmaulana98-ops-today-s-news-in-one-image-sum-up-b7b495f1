#!/usr/bin/env python3
"""Draw entry.png: a one-page newspaper front page summing up the world
news of Sunday 6 December 2026. Output: 1024x1024 PNG, under 1 MiB.
All news is embedded below; the program needs no network.

Stories were verified against real reporting (AP, BBC News, Formula1.com,
The Wall Street Journal, Chinese state media, France 24, ABC News) as
reported by the time this page was made.
"""
import os
from PIL import Image, ImageDraw, ImageFont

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

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

DATE = "6 December 2026"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def source_line(draw, source, x, y, fnt_size=14):
    draw.text((x, y), "Source: %s  ·  %s" % (source, DATE),
              font=font(SANS, fnt_size), fill=GREY)


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ---------- masthead ----------
d.line([(28, 28), (996, 28)], fill=INK, width=3)
d.text((512, 42), "THE SUNDAY NEWS", font=font(SERIF_B, 60),
       fill=INK, anchor="ma")
d.text((512, 112), "S U N D A Y ,  6  D E C E M B E R  2 0 2 6",
       font=font(SANS_B, 21), fill=RED, anchor="ma")
d.line([(28, 146), (996, 146)], fill=INK, width=2)

# ---------- lead story: Reko Diq mine attack ----------
ly = 162
d.text((28, ly), "PAKISTAN  ·  SECURITY", font=font(SANS_B, 19), fill=RED)
d.text((28, ly + 28), "Gunmen storm Pakistan",
       font=font(SERIF_B, 45), fill=INK)
d.text((28, ly + 78), "mine, seize hostages",
       font=font(SERIF_B, 45), fill=INK)
lead_body = ("Five people are killed and about two dozen taken hostage, "
             "including foreign nationals, in a dawn attack on Barrick "
             "Mining's Reko Diq copper-gold camp in Balochistan, as "
             "troops secure some 950 people.")
lines = wrap(d, lead_body, font(SANS, 20), 596)
y = draw_lines(d, lines, 28, ly + 136, font(SANS, 20), BODY, 27)
source_line(d, "The Associated Press", 28, y + 6, 15)
# pictogram: desert dusk panel, mine headframe + rescue lights
d.rectangle([668, ly, 996, ly + 236], fill=(58, 44, 38))
d.rectangle([668, ly, 996, ly + 236], outline=INK, width=2)
d.ellipse([930, ly + 22, 972, ly + 64], fill=(245, 214, 130))
# mine headframe
d.line([(716, ly + 220), (716, ly + 90)], fill=(220, 200, 160), width=8)
d.line([(716, ly + 90), (776, ly + 220)], fill=(220, 200, 160), width=8)
d.line([(716, ly + 90), (700, ly + 220)], fill=(220, 200, 160), width=6)
d.line([(700, ly + 220), (776, ly + 220)], fill=(220, 200, 160), width=6)
d.line([(716, ly + 90), (760, ly + 140)], fill=(220, 200, 160), width=5)
d.line([(716, ly + 140), (748, ly + 220)], fill=(220, 200, 160), width=5)
# ground + rescue beacon
d.rectangle([668, ly + 220, 996, ly + 236], fill=(40, 30, 26))
d.polygon([(850, ly + 150), (880, ly + 210), (820, ly + 210)],
          fill=(176, 42, 32))
d.rectangle([844, ly + 210, 856, ly + 220], fill=(176, 42, 32))
d.text((676, ly + 8), "REKO DIQ", font=font(SANS_B, 16),
       fill=(245, 214, 130))

# ---------- 2x2 story grid ----------
cards = [
    # (kicker, kicker_color, headline, body, source, icon)
    ("SPORT  ·  FORMULA 1", RED,
     "Hadjar takes maiden pole in Abu Dhabi",
     "Red Bull's Isack Hadjar clocks 1:23.956 to head Kimi Antonelli "
     "by 0.117s and lead the grid for today's season finale.",
     "Formula1.com", "flag"),
    ("UNITED STATES  ·  WHITE HOUSE", NAVY,
     "Trump names Waltz press secretary",
     "President Trump names UN ambassador Mike Waltz as White House "
     "press secretary, starting 1 January.",
     "BBC News", "podium"),
    ("MIDDLE EAST  ·  GULF", TEAL,
     "US F-16 goes down near Hormuz",
     "A US fighter jet crashes near the Strait of Hormuz and its "
     "pilot is rescued, with help from a drone boat, in good shape.",
     "The Wall Street Journal", "jet"),
    ("CHINA  ·  DISASTER", SLATE,
     "Truck fire in Fujian tunnel kills 26",
     "A truck catches fire in the Jikeng tunnel on the "
     "Shenyang-Haikou expressway; the cause is not yet known.",
     "Chinese state media", "flame"),
]

gx0, gy0, cw, ch, gap = 28, 428, 468, 186, 16


def icon_flag(x, y, s):
    d.rectangle([x, y, x + s, y + s], fill=(238, 234, 222))
    # checkered flag
    for r in range(4):
        for c in range(6):
            if (r + c) % 2 == 0:
                d.rectangle([x + 10 + c * 12, y + 10 + r * 12,
                             x + 22 + c * 12, y + 22 + r * 12],
                            fill=(20, 20, 20))
    d.line([(x + 12, y + 58), (x + 12, y + s - 8)], fill=INK, width=3)
    d.rectangle([x + 8, y + s - 8, x + 84, y + s - 4], fill=(120, 110, 95))


def icon_podium(x, y, s):
    d.rectangle([x, y, x + s, y + s], fill=(238, 234, 222))
    d.rectangle([x + 30, y + 18, x + 66, y + 62], fill=NAVY)
    d.rectangle([x + 8, y + 40, x + 28, y + 62], fill=(120, 128, 140))
    d.rectangle([x + 68, y + 48, x + 88, y + 62], fill=(120, 128, 140))
    d.rectangle([x + 8, y + 62, x + 88, y + 78], fill=(200, 192, 172))
    d.text((x + 48, y + 30), "1", font=font(SANS_B, 22),
           fill=(255, 255, 255), anchor="ma")


def icon_jet(x, y, s):
    d.rectangle([x, y, x + s, y + s], fill=(214, 232, 244))
    d.polygon([(x + 12, y + 56), (x + 62, y + 30), (x + 88, y + 44),
               (x + 62, y + 52), (x + 40, y + 66)],
              fill=(52, 58, 64))
    d.polygon([(x + 44, y + 52), (x + 58, y + 70), (x + 34, y + 68)],
              fill=(52, 58, 64))
    d.line([(x + 12, y + 56), (x + 4, y + 56)], fill=(255, 150, 40), width=4)
    d.ellipse([x + 66, y + 12, x + 88, y + 34], fill=(245, 214, 130))


def icon_flame(x, y, s):
    d.rectangle([x, y, x + s, y + s], fill=(238, 234, 222))
    d.polygon([(x + 48, y + 12), (x + 72, y + 48), (x + 66, y + 78),
               (x + 30, y + 78), (x + 24, y + 48)], fill=(230, 90, 30))
    d.polygon([(x + 48, y + 40), (x + 62, y + 62), (x + 58, y + 78),
               (x + 38, y + 78), (x + 34, y + 62)], fill=(245, 200, 60))
    d.rectangle([x + 10, y + 78, x + 86, y + 86], fill=INK)


ICONS = {"flag": icon_flag, "podium": icon_podium,
         "jet": icon_jet, "flame": icon_flame}

for i, (kicker, kc, head, body, source, icon) in enumerate(cards):
    cx = gx0 + (i % 2) * (cw + gap)
    cy = gy0 + (i // 2) * (ch + gap)
    d.rectangle([cx, cy, cx + cw, cy + ch], outline=(190, 184, 170), width=2)
    d.rectangle([cx, cy, cx + cw, cy + 30], fill=kc)
    d.text((cx + 12, cy + 5), kicker, font=font(SANS_B, 15), fill=(255, 255, 255))
    ICONS[icon](cx + cw - 104, cy + 42, 92)
    hl = wrap(d, head, font(SERIF_B, 24), cw - 132)
    y = draw_lines(d, hl, cx + 12, cy + 40, font(SERIF_B, 24), INK, 29)
    bl = wrap(d, body, font(SANS, 16), cw - 132)
    y = draw_lines(d, bl, cx + 12, y + 6, font(SANS, 16), BODY, 21)
    source_line(d, source, cx + 12, cy + ch - 22, 13)

# ---------- also today strip ----------
ay = 830
d.line([(28, ay), (996, ay)], fill=INK, width=2)
d.text((28, ay + 8), "ALSO TODAY", font=font(SANS_B, 19), fill=RED)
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
     "Tributes pour in for the Oscar-winning actor, whose career "
     "spanned seven decades.",
     "ABC News"),
]
col_w = (996 - 28 - 2 * 24) // 3
for j, (mh, mb, msrc) in enumerate(mini):
    mx = 28 + j * (col_w + 24)
    hl = wrap(d, mh, font(SERIF_B, 20), col_w)
    y = draw_lines(d, hl, mx, ay + 36, font(SERIF_B, 20), INK, 23)
    bl = wrap(d, mb, font(SANS, 15), col_w)
    y = draw_lines(d, bl, mx, y + 5, font(SANS, 15), BODY, 18)
    source_line(d, msrc, mx, y + 4, 13)

d.line([(28, 996), (996, 996)], fill=INK, width=2)
d.text((512, 1004), "6 December 2026  ·  World news in one image  ·  "
       "Sources: AP, BBC News, Formula1.com, The Wall Street Journal, "
       "Chinese state media, France 24, ABC News",
       font=font(SANS, 13), fill=GREY, anchor="ma")

OUT = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
img.save(OUT, optimize=True)
print("saved", OUT)
