#!/usr/bin/env python3
"""Render the 'Five Ballots in One Day' front page for 29 November 2026.
Draws a 1024x1024 PNG with PIL. All facts come from the verified research
files (STORIES-R2.md / STORIES.md). No result, score, seat count or winner
is invented: anything still to come is labelled TONIGHT / RESULTS TONIGHT.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from world_land import LAND  # public-domain Natural Earth 110m outlines (data)

W = H = 1024
PAPER = (253, 246, 233)
INK = (26, 26, 26)
NAVY = (30, 58, 95)
RED = (185, 28, 28)
GOLD = (176, 132, 30)
TEAL = (14, 116, 110)
GREY = (90, 90, 90)
LINE = (180, 170, 150)
CARD = (255, 252, 246)
OCEAN = (214, 231, 240)
LANDC = (196, 205, 178)

F = HERE / "fonts"


def font(name, size):
    try:
        return ImageFont.truetype(str(F / name), size)
    except OSError:
        return ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
            if "Bold" in name else
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)


SB = lambda s: font("LiberationSans-Bold.ttf", s)      # noqa: E731
SR = lambda s: font("LiberationSans-Regular.ttf", s)   # noqa: E731
SERB = lambda s: font("LiberationSerif-Bold.ttf", s)   # noqa: E731


def fit(d, text, f, maxw):
    """Shrink font size until text fits maxw; returns (font, text)."""
    size = f.size
    while size > 9 and d.textlength(text, font=f) > maxw:
        size -= 1
        f = font("LiberationSans-Bold.ttf" if "Bold" in f.getname()[0]
                 else "LiberationSans-Regular.ttf", size)
    return f, text


def wrap(d, text, f, maxw):
    """Greedy word wrap to maxw pixels; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=f) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def rrect(d, box, fill=None, outline=None, width=1, radius=6):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def tag_chip(d, x, y, text, fill, fg=(255, 255, 255)):
    f = SB(11)
    w = d.textlength(text, font=f) + 12
    rrect(d, [x, y, x + w, y + 17], fill=fill, radius=8)
    d.text((x + 6, y + 2), text, font=f, fill=fg)
    return w


# ---------------------------------------------------------------- pictograms
def pic_ballot(d, x, y, s, c=NAVY):
    d.rectangle([x, y + s * 0.45, x + s, y + s], fill=c)
    d.rectangle([x + s * 0.15, y + s * 0.45, x + s * 0.85, y + s * 0.45],
                fill=(255, 255, 255))
    d.polygon([(x + s * 0.3, y + s * 0.45), (x + s * 0.42, y),
               (x + s * 0.62, y), (x + s * 0.5, y + s * 0.45)], fill=(255, 255, 255),
              outline=c)
    d.line([(x + s * 0.36, y + s * 0.3), (x + s * 0.46, y + s * 0.42),
            (x + s * 0.6, y + s * 0.12)], fill=RED, width=3)


def pic_parliament(d, x, y, s, c=NAVY):
    d.polygon([(x, y + s * 0.35), (x + s / 2, y), (x + s, y + s * 0.35)],
              fill=c)
    for i in range(4):
        cx = x + s * (0.12 + i * 0.25)
        d.rectangle([cx, y + s * 0.42, cx + s * 0.12, y + s * 0.85], fill=c)
    d.rectangle([x, y + s * 0.85, x + s, y + s], fill=c)


def pic_chart(d, x, y, s, c=TEAL):
    d.line([(x, y + s), (x + s, y + s)], fill=INK, width=2)
    for i, h in enumerate((0.45, 0.75, 1.0)):
        bx = x + s * (0.08 + i * 0.32)
        d.rectangle([bx, y + s * (1 - h), bx + s * 0.22, y + s], fill=c)


def pic_tally(d, x, y, s, c=TEAL):
    for i in range(4):
        lx = x + s * (0.12 + i * 0.2)
        d.line([(lx, y + s * 0.1), (lx, y + s * 0.9)], fill=c, width=3)
    d.line([(x + s * 0.05, y + s * 0.8), (x + s * 0.95, y + s * 0.2)],
           fill=RED, width=3)


def pic_swiss(d, x, y, s, c=RED):
    rrect(d, [x, y, x + s, y + s], fill=c, radius=s * 0.15)
    d.rectangle([x + s * 0.42, y + s * 0.18, x + s * 0.58, y + s * 0.82],
                fill=(255, 255, 255))
    d.rectangle([x + s * 0.18, y + s * 0.42, x + s * 0.82, y + s * 0.58],
                fill=(255, 255, 255))


def pic_clock(d, x, y, s, c=NAVY):
    d.ellipse([x, y, x + s, y + s], outline=c, width=3)
    d.line([(x + s / 2, y + s / 2), (x + s / 2, y + s * 0.2)], fill=c, width=3)
    d.line([(x + s / 2, y + s / 2), (x + s * 0.78, y + s * 0.55)], fill=c, width=3)


def pic_tennis(d, x, y, s, c=(120, 180, 60)):
    d.ellipse([x, y, x + s, y + s], fill=c, outline=INK, width=2)
    d.arc([x + s * 0.1, y - s * 0.3, x + s * 0.7, y + s * 1.3], 300, 60,
          fill=(255, 255, 255), width=3)
    d.arc([x + s * 0.3, y - s * 0.3, x + s * 0.9, y + s * 1.3], 120, 240,
          fill=(255, 255, 255), width=3)


def pic_car(d, x, y, s, c=RED):
    d.polygon([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.3),
               (x + s * 0.7, y + s * 0.3), (x + s, y + s * 0.55),
               (x + s, y + s * 0.7), (x, y + s * 0.7)], fill=c)
    for wx in (0.2, 0.78):
        d.ellipse([x + s * wx, y + s * 0.62, x + s * (wx + 0.16),
                   y + s * 0.78], fill=INK)


def pic_football(d, x, y, s, c=(240, 240, 240)):
    d.ellipse([x, y, x + s, y + s], fill=c, outline=INK, width=2)
    cx, cy, r = x + s / 2, y + s / 2, s * 0.16
    pts = [(cx + r * math.cos(math.radians(a)),
            cy + r * math.sin(math.radians(a))) for a in range(0, 360, 72)]
    d.polygon(pts, fill=INK)
    for a in (0, 72, 144, 216, 288):
        d.line([(cx, cy), (cx + s * 0.42 * math.cos(math.radians(a)),
                           cy + s * 0.42 * math.sin(math.radians(a)))],
               fill=INK, width=1)


def pic_quake(d, x, y, s, c=(150, 80, 20)):
    pts = [(x, y + s * 0.2), (x + s * 0.25, y + s * 0.45),
           (x + s * 0.45, y + s * 0.15), (x + s * 0.65, y + s * 0.55),
           (x + s * 0.85, y + s * 0.3), (x + s, y + s * 0.6)]
    d.line(pts, fill=c, width=3, joint="curve")
    pts2 = [(x, y + s * 0.6), (x + s * 0.3, y + s * 0.75),
            (x + s * 0.55, y + s * 0.55), (x + s * 0.8, y + s * 0.85)]
    d.line(pts2, fill=c, width=2, joint="curve")


def pic_drone(d, x, y, s, c=NAVY):
    d.rectangle([x + s * 0.35, y + s * 0.35, x + s * 0.65, y + s * 0.65],
                fill=c)
    for cx, cy in ((0.12, 0.12), (0.88, 0.12), (0.12, 0.88), (0.88, 0.88)):
        d.ellipse([x + s * (cx - 0.12), y + s * (cy - 0.12),
                   x + s * (cx + 0.12), y + s * (cy + 0.12)],
                  outline=c, width=2)
        d.line([(x + s * 0.5, y + s * 0.5), (x + s * cx, y + s * cy)],
               fill=c, width=2)


def pic_guitar(d, x, y, s, c=(150, 100, 40)):
    d.ellipse([x + s * 0.05, y + s * 0.45, x + s * 0.55, y + s * 0.95],
              fill=c)
    d.ellipse([x + s * 0.18, y + s * 0.58, x + s * 0.42, y + s * 0.82],
              fill=PAPER)
    d.line([(x + s * 0.45, y + s * 0.55), (x + s * 0.95, y + s * 0.05)],
           fill=c, width=4)


def pic_crowd(d, x, y, s, c=TEAL):
    for i, dx in enumerate((0.15, 0.5, 0.85)):
        cy = y + s * (0.25 if i != 1 else 0.15)
        d.ellipse([x + s * (dx - 0.11), cy, x + s * (dx + 0.11),
                   cy + s * 0.22], fill=c)
        d.pieslice([x + s * (dx - 0.2), y + s * 0.55, x + s * (dx + 0.2),
                    y + s * 1.05], 180, 360, fill=c)


def pic_rain(d, x, y, s, c=NAVY):
    d.ellipse([x + s * 0.05, y + s * 0.1, x + s * 0.45, y + s * 0.5], fill=c)
    d.ellipse([x + s * 0.35, y, x + s * 0.75, y + s * 0.4], fill=c)
    d.ellipse([x + s * 0.55, y + s * 0.15, x + s * 0.95, y + s * 0.55], fill=c)
    d.rectangle([x, y + s * 0.35, x + s, y + s * 0.55], fill=c)
    for dx in (0.2, 0.5, 0.8):
        d.line([(x + s * dx, y + s * 0.65), (x + s * dx, y + s * 0.9)],
               fill=(40, 120, 200), width=3)


def pic_rocket(d, x, y, s, c=RED):
    d.polygon([(x + s * 0.5, y), (x + s * 0.72, y + s * 0.35),
               (x + s * 0.72, y + s * 0.7), (x + s * 0.5, y + s * 0.85),
               (x + s * 0.28, y + s * 0.7), (x + s * 0.28, y + s * 0.35)],
              fill=c)
    d.ellipse([x + s * 0.4, y + s * 0.25, x + s * 0.6, y + s * 0.45],
              fill=(200, 230, 245))
    d.polygon([(x + s * 0.5, y + s * 0.85), (x + s * 0.35, y + s),
               (x + s * 0.65, y + s)], fill=(240, 160, 30))


def pic_laptop(d, x, y, s, c=NAVY):
    d.rectangle([x + s * 0.1, y + s * 0.1, x + s * 0.9, y + s * 0.72],
                outline=c, width=3)
    d.polygon([(x, y + s * 0.8), (x + s, y + s * 0.8), (x + s * 0.85, y + s),
               (x + s * 0.15, y + s)], fill=c)
    d.line([(x + s * 0.35, y + s * 0.3), (x + s * 0.65, y + s * 0.55)],
           fill=RED, width=3)
    d.line([(x + s * 0.65, y + s * 0.3), (x + s * 0.35, y + s * 0.55)],
           fill=RED, width=3)


def pic_crown(d, x, y, s, c=GOLD):
    d.polygon([(x, y + s * 0.75), (x, y + s * 0.3), (x + s * 0.25, y + s * 0.55),
               (x + s * 0.5, y + s * 0.1), (x + s * 0.75, y + s * 0.55),
               (x + s, y + s * 0.3), (x + s, y + s * 0.75)], fill=c)
    d.rectangle([x, y + s * 0.8, x + s, y + s * 0.95], fill=c)


def pic_dome(d, x, y, s, c=TEAL):
    d.pieslice([x + s * 0.15, y, x + s * 0.85, y + s * 0.7], 180, 360, fill=c)
    d.rectangle([x + s * 0.45, y - s * 0.05, x + s * 0.55, y + s * 0.15],
                fill=c)
    for i in range(3):
        cx = x + s * (0.2 + i * 0.3)
        d.rectangle([cx, y + s * 0.6, cx + s * 0.08, y + s * 0.95], fill=c)
    d.rectangle([x + s * 0.1, y + s * 0.95, x + s * 0.9, y + s], fill=c)


def pic_burst(d, x, y, s, c=(200, 60, 20)):
    cx, cy = x + s / 2, y + s / 2
    for a in range(0, 360, 30):
        r1, r2 = s * 0.18, s * 0.5
        d.line([(cx + r1 * math.cos(math.radians(a)),
                 cy + r1 * math.sin(math.radians(a))),
                (cx + r2 * math.cos(math.radians(a)),
                 cy + r2 * math.sin(math.radians(a)))], fill=c, width=3)
    d.ellipse([cx - s * 0.14, cy - s * 0.14, cx + s * 0.14, cy + s * 0.14],
              fill=c)


# ------------------------------------------------------------------- content
BALLOTS = [
    # (num, country, tag, tag_colour, pic, line1, line2, lon, lat)
    (1, "TAIWAN", "FINAL COUNT · PUBLISHED 00:21 UTC", TEAL, "chart",
     "KMT 11 of 22 mayor posts, DPP 10, independent 1 — vote was Saturday,",
     "the final count is Sunday's news. Taipei: Chiang 781,312 (53.7%) holds.",
     121.0, 23.7),
    (2, "VICTORIA, AUSTRALIA", "VOTED SAT · COUNTED SUNDAY", TEAL, "tally",
     "Coalition landslide ends 12 years of Labor. ABC projects 58 seats;",
     "Jess Wilson, 36, first woman premier. Carroll lost his own seat.",
     145.0, -37.8),
    (3, "SPAIN", "SNAP ELECTION · POLLS 09:00–20:00 CET", RED, "ballot",
     "38.6m eligible, 350 seats, 176 for a majority. PP ~32%, PSOE ~31%,",
     "Vox ~17%. PP+Vox projected 186–199 seats. Results tonight.",
     -3.7, 40.2),
    (4, "SWITZERLAND", "4 REFERENDUMS · POLLS CLOSED 12:00 CET", RED, "swiss",
     "VAT 8.1→8.5% for a 13th pension · fireworks curbs · couples' tax ·",
     "arms exports to 36 partner states. Results tonight.",
     8.2, 46.8),
    (5, "ECUADOR", "SECTIONAL ELECTIONS · POLLS 07:00–17:00", RED, "parliament",
     "13.8m voters elect 222 mayors, 23 prefects, ~1,500 councillors.",
     "Noboa's ADN vs correísmo. Results tonight.",
     -78.2, -1.8),
]

TONIGHT = [
    ("ISRAEL TALKS", "clock",
     "Netanyahu & Eisenkot met Sunday morning at Kirya, Tel Aviv.",
     "No deal yet — Eisenkot gave Likud 24 hours to prove it serious."),
    ("DAVIS CUP FINAL", "tennis",
     "Italy v Spain, Bologna, 15:00 CET. Italy chase a 4th straight title,",
     "unbeaten 1,172 days. Alcaraz hunts his first Davis Cup."),
    ("QATAR GP", "car",
     "Lights out 19:00 local, Lusail. Russell on pole by 0.128s over",
     "team-mate Antonelli. Mercedes front-row lockout."),
    ("ARSENAL v MAN CITY", "football",
     "Emirates, 16:30 GMT. League leaders Arsenal can go nine points",
     "clear. City winless in their last four."),
]

TIER2 = [
    # (num, headline, tag, source, pic, lon, lat)
    (6, "Kamchatka M6.7 at 01:15 local Sunday, no damage",
     "CONFIRMED", "USGS", "quake", 158.5, 53.0),
    (7, "140 drones fired at Ukraine overnight; 101 downed",
     "OFFICIAL", "Ukrinform", "drone", 31.5, 49.0),
    (8, "Beach Boys co-founder Mike Love dies, aged 85",
     "CONFIRMED", "Reuters", "guitar", -118.4, 34.0),
    (9, "Tens of thousands rally in Tbilisi",
     "REPORTED", "AFP", "crowd", 44.8, 41.7),
    (10, "Record 143mm rain floods Piura; 400 rescued",
     "REPORTED", "Euronews", "rain", -80.6, -5.2),
    (11, "Cygnus cargo ship launches 15:47 UTC for the ISS",
     "OFFICIAL", "NASA", "rocket", -80.6, 28.5),
    (12, "UK pensions dept still offline after attack",
     "CONFIRMED", "Reuters", "laptop", -0.1, 51.5),
    (13, "Harry met Charles alone at Balmoral",
     "REPORTED", "Sun on Sunday", "crown", -3.0, 57.0),
    (14, "Greek president in Istanbul, day two of visit",
     "REPORTED", "Reuters", "dome", 29.0, 41.0),
    (15, "Myanmar airstrikes toll passes 60, reports confirm",
     "REPORTED", "AFP / BBC", "burst", 96.0, 21.0),
]

BRIEFS = [
    "Spain: 100,727 staff, 61,033 stations, €243m budget",
    "Spain: 2.6m abroad, 1.6m first-time voters",
    "Spain: PP+Vox projected 186–199 seats",
    "Spain: young voters on the housing crisis (BBC)",
    "UK: terror-victim funding scheme weighed (BBC)",
    "UK: plea to vaccinate children as flu surges",
    "UK: November cold, but a warm-up is coming",
    "Greece: Thronal Feast is Mon 30 Nov, not today",
    "Israel: Eisenkot mandate expires 6 Dec",
    "Israel: Golan rejected the unity proposal",
    "Davis Cup: Italy unbeaten 1,172 days",
    "Davis Cup: Alcaraz beat Fery 6–2, 6–1 Sat",
    "F1: Antonelli, 20, already world champion",
    "Football: City winless in their last four",
    "Taiwan: DPP flips Taichung + five more",
    "Taiwan: certification due 4 Dec",
    "Victoria: Wilson, 36, youngest premier ever",
    "India: Kerala Congress briefs Rahul Gandhi",
    "Ecuador: 8 provinces in emergency; sites moved",
    "Ecuador: OAS observers watch the vote (26)",
]

NUMBERS = [
    ("38,616,949", "Spain eligible voters"),
    ("176", "seats for a majority"),
    ("7,434,677", "Taiwan referendum YES"),
    ("140 / 101", "drones launched / downed"),
    ("13.8m", "Ecuador voters"),
    ("4", "Swiss referendum questions"),
]

TIMELINE = [
    ("00:21", "Taiwan count out"),
    ("07:30", "Ukraine tally"),
    ("08:00", "Spain polls open"),
    ("11:00", "Swiss polls close"),
    ("14:00", "Davis Cup final"),
    ("15:47", "Cygnus launch"),
    ("16:30", "Arsenal v City"),
    ("19:00", "Spain polls close"),
    ("22:00", "Ecuador polls close"),
]

DATE_CHECK = ("DATE CHECK — NOT TODAY'S NEWS: Hormuz mine claims (latest Fri 27 Nov) · "
              "Kyiv bridges “hit” (20 Nov) · Trump–Putin post (26 Nov) · US Q3 GDP 4.3% "
              "(25 Nov) · Macy's parade, LA quake, Taiwan & Victoria votes (all 28 Nov — "
              "only their counts are today's news) · SpaceX StarMind FCC approval (25 Nov)")

LEGEND = ("HOW SURE — CONFIRMED: verified by a named source  ·  OFFICIAL: government or "
          "agency statement  ·  REPORTED: press report, not yet confirmed  ·  FORECAST: "
          "scheduled, outcome not yet known")

PICS = {
    "ballot": pic_ballot, "parliament": pic_parliament, "chart": pic_chart,
    "tally": pic_tally, "swiss": pic_swiss, "clock": pic_clock,
    "tennis": pic_tennis, "car": pic_car, "football": pic_football,
    "quake": pic_quake, "drone": pic_drone, "guitar": pic_guitar,
    "crowd": pic_crowd, "rain": pic_rain, "rocket": pic_rocket,
    "laptop": pic_laptop, "crown": pic_crown, "dome": pic_dome,
    "burst": pic_burst,
}


def section_head(d, x, y, w, text, sub=None):
    d.text((x, y), text, font=SB(15), fill=RED)
    d.line([(x, y + 21), (x + w, y + 21)], fill=RED, width=2)
    if sub:
        d.text((x + d.textlength(text, font=SB(15)) + 12, y + 2), sub,
               font=SR(12), fill=GREY)


def draw():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- header: date is the LARGEST element on the page
    d.text((24, 4), "THE WORLD IN ONE DAY  ·  MAKE.FUN NEWS-IMAGE",
           font=SB(12), fill=GREY)
    date = "SUNDAY 29 NOVEMBER 2026"
    f = SB(66)
    while d.textlength(date, font=f) > 976:
        f = SB(f.size - 1)
    d.text((24, 22), date, font=f, fill=INK)
    d.text((24, 92), "FIVE BALLOTS IN ONE DAY", font=SERB(34), fill=NAVY)
    d.text((24, 130),
           "Spain  ·  Switzerland  ·  Ecuador  ·  Taiwan  ·  Victoria — five votes, one day",
           font=SR(16), fill=INK)
    d.line([(24, 152), (1000, 152)], fill=INK, width=2)

    # ---- day in numbers
    y0 = 158
    bw = (976 - 5 * 8) / 6
    for i, (num, lab) in enumerate(NUMBERS):
        x = 24 + i * (bw + 8)
        rrect(d, [x, y0, x + bw, y0 + 34], fill=CARD, outline=LINE, width=1)
        nf = SB(19)
        while d.textlength(num, font=nf) > bw - 10:
            nf = SB(nf.size - 1)
        d.text((x + bw / 2 - d.textlength(num, font=nf) / 2, y0 + 2),
               num, font=nf, fill=RED)
        lf = SR(10)
        d.text((x + bw / 2 - d.textlength(lab, font=lf) / 2, y0 + 21),
               lab, font=lf, fill=GREY)

    # ---- UTC timeline
    y0 = 200
    d.text((24, y0 + 2), "THE DAY", font=SB(12), fill=NAVY)
    d.text((24, y0 + 16), "IN UTC", font=SB(12), fill=NAVY)
    d.line([(140, y0 + 24), (1000, y0 + 24)], fill=NAVY, width=2)
    n = len(TIMELINE)
    for i, (t, lab) in enumerate(TIMELINE):
        cx = 140 + (i + 0.5) * (1000 - 140) / n
        d.ellipse([cx - 4, y0 + 20, cx + 4, y0 + 28], fill=RED)
        tf = SB(12)
        d.text((cx - d.textlength(t, font=tf) / 2, y0 + 2), t, font=tf, fill=INK)
        lines = wrap(d, lab, SR(10), (1000 - 140) / n - 6)
        ly = y0 + 30
        for ln in lines[:2]:
            d.text((cx - d.textlength(ln, font=SR(10)) / 2, ly), ln,
                   font=SR(10), fill=GREY)
            ly += 11

    # ---- ballot spine
    y0 = 252
    section_head(d, 24, y0, 976, "THE BALLOT SPINE — FIVE VOTES, ONE DAY",
                 "in UTC order  ·  pins 1–5 on the map below")
    spine_x = 512
    top = y0 + 30
    d.line([(spine_x, top), (spine_x, top + 5 * 58 - 4)], fill=NAVY, width=3)
    for i, (num, country, tag, tcol, pic, l1, l2, lon, lat) in enumerate(BALLOTS):
        cy = top + i * 58
        left = (i % 2 == 0)
        cx0 = 24 if left else spine_x + 36
        rrect(d, [cx0, cy, cx0 + 452, cy + 56], fill=CARD,
              outline=NAVY, width=1, radius=6)
        # node on the spine
        d.ellipse([spine_x - 14, cy + 14, spine_x + 14, cy + 42],
                  fill=RED, outline=PAPER, width=2)
        nf = SB(16)
        d.text((spine_x - d.textlength(str(num), font=nf) / 2, cy + 19),
               str(num), font=nf, fill=(255, 255, 255))
        # pictogram
        px = cx0 + 10
        PICS[pic](d, px, cy + 12, 32)
        tx = cx0 + 52
        d.text((tx, cy + 4), country, font=SB(15), fill=INK)
        tw = tag_chip(d, tx + d.textlength(country, font=SB(15)) + 8,
                      cy + 5, tag, tcol)
        d.text((tx, cy + 22), l1, font=SR(12), fill=INK)
        d.text((tx, cy + 37), l2, font=SR(12), fill=INK)
    return img, d


def finish(img, d, y):
    # ---- TONIGHT: scheduled, no results invented
    section_head(d, 24, y, 976, "TONIGHT — STILL TO COME",
                 "scheduled, not yet played · no result exists yet")
    ty = y + 28
    bw = (976 - 3 * 8) / 4
    for i, (head, pic, l1, l2) in enumerate(TONIGHT):
        x = 24 + i * (bw + 8)
        rrect(d, [x, ty, x + bw, ty + 66], fill=(30, 58, 95), radius=6)
        PICS[pic](d, x + 8, ty + 4, 24, c=(255, 255, 255))
        d.text((x + 38, ty + 8), head, font=SB(13), fill=(255, 255, 255))
        lines = wrap(d, l1 + " " + l2, SR(11), bw - 20)
        ly = ty + 30
        for ln in lines[:3]:
            d.text((x + 10, ly), ln, font=SR(11), fill=(230, 235, 240))
            ly += 12
    y = ty + 72

    # ---- tier-2, each illustrated, tagged, sourced
    section_head(d, 24, y, 976, "THE REST OF THE DAY — 10 STORIES",
                 "each with its own picture")
    y += 22
    lf, _ = fit(d, LEGEND, SR(12), 976)
    d.text((24, y), LEGEND, font=lf, fill=GREY)
    y += 16
    cw = (976 - 4 * 8) / 5
    for row in range(2):
        for col in range(5):
            num, head, tag, src, pic, lon, lat = TIER2[row * 5 + col]
            x = 24 + col * (cw + 8)
            yy = y + row * 48
            rrect(d, [x, yy, x + cw, yy + 44], fill=CARD,
                  outline=LINE, width=1, radius=5)
            PICS[pic](d, x + 6, yy + 7, 30)
            lines = wrap(d, head, SR(11), cw - 46)
            ly = yy + 4
            for ln in lines[:2]:
                d.text((x + 40, ly), ln, font=SR(11), fill=INK)
                ly += 12
            tagf = SB(9)
            d.text((x + 40, yy + 30),
                   f"{tag} · {src}", font=tagf, fill=NAVY)
            # map number, keyed to the pin below (bottom-right corner)
            nf = SB(11)
            d.text((x + cw - 20, yy + 30), str(num), font=nf, fill=RED)
    y += 2 * 48 + 4

    # ---- briefs + real-earth map
    section_head(d, 24, y, 976, "MORE FROM THE DAY — 20 BRIEFS · 6 REGIONS",
                 "Europe · Middle East · Sport · Asia-Pacific · Americas")
    y += 24
    brief_top = y
    colw = 320
    for col in range(2):
        x = 24 + col * (colw + 12)
        for i in range(10):
            b = BRIEFS[col * 10 + i]
            by = brief_top + i * 15
            bf = SR(13)
            while d.textlength(b, font=bf) > colw and bf.size > 11:
                bf = SR(bf.size - 1)
            d.text((x, by), "•  " + b, font=bf, fill=INK)
    # map
    mx, my, mw, mh = 700, brief_top - 2, 300, 152
    rrect(d, [mx, my, mx + mw, my + mh], fill=OCEAN, outline=LINE,
          width=1, radius=5)
    for poly in LAND:
        pts = [((lon + 180) / 360 * mw + mx,
                (90 - lat) / 180 * mh + my) for lon, lat in poly]
        d.polygon(pts, fill=LANDC, outline=(150, 160, 140))
    d.text((mx + 8, my + 4), "THE WORLD — NUMBERED PINS", font=SB(11),
           fill=NAVY)
    all_pins = [(b[0], b[7], b[8]) for b in BALLOTS]
    all_pins += [(t[0], t[5], t[6]) for t in TIER2]
    for num, lon, lat in all_pins:
        px = (lon + 180) / 360 * mw + mx
        py = (90 - lat) / 180 * mh + my
        d.ellipse([px - 8, py - 8, px + 8, py + 8],
                  fill=RED if num <= 5 else NAVY, outline=(255, 255, 255),
                  width=1)
        nf = SB(9)
        d.text((px - d.textlength(str(num), font=nf) / 2, py - 5),
               str(num), font=nf, fill=(255, 255, 255))
    d.text((mx + 8, my + mh - 15),
           "1–5 the ballots · 6–15 the stories above", font=SR(10),
           fill=NAVY)
    y = brief_top + 10 * 15 + 4

    # ---- date check
    rrect(d, [24, y, 1000, y + 30], fill=(255, 240, 235),
          outline=RED, width=1, radius=5)
    lines = wrap(d, DATE_CHECK, SR(12), 940)
    ly = y + 2
    for ln in lines[:2]:
        d.text((36, ly), ln, font=SR(12), fill=(120, 20, 20))
        ly += 13
    return img


def main():
    img, d = draw()
    # ballot spine ends at 282 + 5*60; finish() starts just below
    img = finish(img, d, 574)
    img.save(HERE / "entry.png", optimize=True)
    print("wrote", HERE / "entry.png", img.size)


if __name__ == "__main__":
    main()
