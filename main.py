#!/usr/bin/env python3
"""Friday 4 December 2026 — the world in 44 dated stories.

Deterministic PIL renderer. Writes entry.png beside this script and,
when the directory is available, /output/entry.png. One 1024x1024 PNG.
"""
import os
from PIL import Image, ImageDraw, ImageFont

# Every card earns its place by being dated, placed, and labelled.

W = H = 1024
MARGIN = 16
CONTENT = W - 2 * MARGIN  # 992

NAVY = (18, 35, 63)
INK = (23, 32, 43)
CREAM = (246, 241, 231)
CARD = (255, 253, 248)
AMBER = (242, 183, 5)
RED = (192, 57, 43)
TEAL = (14, 124, 123)
DARK_AMBER = (146, 102, 0)
SLATE = (62, 74, 90)
LINE = (205, 198, 182)
OCEAN = (216, 233, 242)
LAND = (178, 205, 164)
LAND2 = (222, 205, 160)

FONT_CANDIDATES = {
    "cond": ["/usr/share/fonts/truetype/noto/NotoSans-Condensed.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
    "cond_b": ["/usr/share/fonts/truetype/noto/NotoSans-CondensedBold.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "cond_black": ["/usr/share/fonts/truetype/noto/NotoSans-CondensedBlack.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "sans": ["/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
    "sans_b": ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
}
_cache = {}


def font(kind, size):
    key = (kind, size)
    if key not in _cache:
        for path in FONT_CANDIDATES[kind]:
            if os.path.exists(path):
                _cache[key] = ImageFont.truetype(path, size)
                break
        else:
            _cache[key] = ImageFont.load_default()
    return _cache[key]


def wrap(draw, text, fnt, max_w, max_lines):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        raise ValueError(f"text overflow ({len(lines)}>{max_lines}): {text!r}")
    for line in lines:
        if draw.textlength(line, font=fnt) > max_w:
            raise ValueError(f"line too wide: {line!r}")
    return lines


def text_block(draw, x, y, text, fnt, fill, max_w, max_lines, leading):
    for line in wrap(draw, text, fnt, max_w, max_lines):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


LABEL_COLORS = {"CONFIRMED": TEAL, "OFFICIAL": NAVY,
                "REPORTED": DARK_AMBER, "CLAIM": RED}

# num, place, label, headline, body, icon, accent, (lon, lat) pin
LEADS = [
    (1, "KYIV, UKRAINE", "CONFIRMED",
     "Kyiv mourns 13; missiles return Friday evening",
     "Flags flew half-mast Friday for 13 people killed in 2-3 Dec "
     "strikes. Ballistic missiles returned Friday evening and killed "
     "2 more. Reuters / Kyiv City",
     "flag", RED, (30.5, 50.4)),
    (2, "SEOUL - TOKYO - NEW YORK", "CONFIRMED",
     "AI-stock rout hits Seoul, Tokyo and Wall Street",
     "KOSPI -5.0%, Nikkei -2.7%, Nasdaq -2.37%; Nvidia -7.8% after "
     "the WSJ reported OpenAI revenue about 20% below target.",
     "chart", NAVY, (127.0, 37.5)),
    (3, "MAHDIA, TUNISIA", "CONFIRMED",
     "Migrant boat sinks off Mahdia: at least 23 dead",
     "Four children were among the dead off Tunisia's coast; "
     "14 people were rescued, the prosecutor said. AFP",
     "wave", TEAL, (11.0, 35.5)),
]

CARDS = [
    (4, "PAPUA", "OFFICIAL", "Police put Friday toll at 62 dead",
     "39 in Wamena; 69 injured, 11,111 displaced. AP / Polri",
     "mountain", TEAL, (140.0, -4.0)),
    (5, "INDIA", "OFFICIAL", "RBI hikes repo rate to 6.00%",
     "Up from 5.50%; inflation 6.1%, growth forecast 7.5%.",
     "percent", NAVY, (77.2, 28.6)),
    (6, "STRAIT OF HORMUZ", "CLAIM", "IRGC claims 3 tankers hit mines",
     "Since Thursday night; no ship named, unverified.",
     "ship", RED, (56.5, 26.5)),
    (7, "UNITED STATES", "OFFICIAL", "November payrolls fall 6,000",
     "Versus +90,000 expected; jobless rate 4.0%. BLS",
     "briefcase", NAVY, (-74.0, 40.7)),
    (8, "ITALY", "CONFIRMED", "24-hour general strike halts Italy",
     "Trains, flights and schools stopped Friday.",
     "train", RED, (12.5, 41.9)),
    (9, "WASHINGTON", "CONFIRMED", "Bolton jailed 6 months, fined $2.25m",
     "Sentence over classified notes. AP / CNN",
     "scales", NAVY, (-77.0, 38.9)),
    (10, "PHILIPPINES", "CONFIRMED", "Sara Duterte testifies in trial",
     "Impeachment testimony Friday; vote due 17 Dec.",
     "mic", TEAL, (121.0, 14.6)),
    (11, "SOUTH KOREA", "OFFICIAL", "Yoon drone-case term cut to 23 years",
     "Appeals court reduces the sentence from 30 years.",
     "gavel", NAVY, (129.0, 35.0)),
    (12, "LEBANON", "CONFIRMED", "Hezbollah 'day of rage': 13 arrested",
     "Arrests made in Beirut on Friday.",
     "flame", RED, (35.5, 33.9)),
    (13, "URUGUAY", "CONFIRMED", "Mercosur chair passes to Milei",
     "Montevideo handover amid Milei-Lula feud. Reuters",
     "handshake", TEAL, (-56.2, -34.9)),
    (14, "SYDNEY", "OFFICIAL", "41.7C as first big heatwave hits",
     "Total fire bans declared. Bureau of Meteorology",
     "sun", RED, (151.2, -33.9)),
    (15, "SAUDI ARABIA", "OFFICIAL", "Houthi cruise missile intercepted",
     "At 01:04 UTC, state news agency SPA says.",
     "shield", NAVY, (45.0, 24.0)),
    (16, "GENEVA", "OFFICIAL", "Chess Game 9 drawn; Sindarov leads",
     "5.5-3.5 over Gukesh, still winless. FIDE",
     "pawn", TEAL, (6.1, 46.2)),
]

ALSO = [
    "Canada jobs +24,000; jobless rate 6.4% - StatCan",
    "TSMC adds $100bn US investment; 5th Arizona fab - Reuters",
    "Madagascar issues warrant for ex-president Rajoelina - Reuters",
    "Pakistan offers Iran-US talks; Iran president ready - Reuters",
    "Militants seize hostages at Pakistan's Reko Diq - Reuters",
    "Mozambique in debt-relief talks - Reuters",
    "Somalia cholera cases at yearly high - WHO",
    "Woolworths: 14m records breached; discounts misled, court says",
    "OECD lifts 2026 world growth forecast to 3.2% - REPORTED",
    "Bitcoin at $50,000 - CoinDesk",
    "Paris: 40 nations target Russia's shadow fleet - Euronews",
    "OSCE ministers meet in Lugano - Reuters",
    "UN urges human control over nuclear weapons - AP",
    "Paris returns 6 Indigenous remains home after 134 years - AP",
    "Rebel violence reported in Congo - AP",
    "Gaza Board of Peace demands supplies - Jerusalem Post",
    "Kazakhstan holds policy rate at 15.75% - REPORTED",
    "Gold falls 2.5%; silver drops 5.7% - REPORTED",
    "Pilot drops leaflets over Havana, Cuba - AP",
    "Hanukkah first candle lit at sundown - REPORTED",
    "Ukraine deep strikes on Dzerzhinsk and Temryuk - General Staff",
    "Big Tech urges post-quantum encryption - Reuters",
    "Israel says 6 gunmen killed in Syria - IDF",
    "Requiem held in Kampala for Chameleone - REPORTED",
    "Gonzalez marks 27-month exile in Caracas - AP",
    "Iran: Hormuz shut until 7 terms met - SNSC",
    "Gambia vote eve: Barrow seeks a third term - REPORTED",
    "Falcon 9 lifts CHORUS radar satellites - REPORTED",
]
assert len(LEADS) + len(CARDS) + len(ALSO) == 44, "must be exactly 44 stories"
assert len(ALSO) == 28

NUMBERS = [("23", "TUNISIA DEAD"), ("-5.0%", "KOSPI"),
           ("-6,000", "US JOBS, NOV"), ("6.00%", "INDIA REPO RATE"),
           ("62", "PAPUA TOLL"), ("41.7C", "SYDNEY")]

TIMELINE = [("01:04", "Saudi intercept"), ("04:44", "RBI hike"),
            ("13:30", "US payrolls"), ("14:00", "Chess Game 9"),
            ("20:05", "TSMC $100bn")]

# Rough continent outlines as (lon, lat) polygons, drawn stylised.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-65, 50), (-55, 47), (-65, 44), (-70, 42),
     (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 30),
     (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-87, 16), (-83, 9),
     (-79, 9), (-83, 15), (-88, 14), (-92, 15), (-97, 16), (-102, 18),
     (-105, 20), (-110, 24), (-114, 29), (-117, 33), (-122, 37),
     (-124, 42), (-124, 48), (-130, 55), (-140, 60), (-155, 58),
     (-162, 61)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3),
     (-35, -8), (-39, -13), (-40, -21), (-48, -26), (-52, -33),
     (-58, -39), (-62, -41), (-65, -45), (-67, -50), (-68, -54),
     (-71, -54), (-74, -50), (-73, -44), (-73, -37), (-71, -30),
     (-70, -20), (-70, -18), (-75, -15), (-77, -12), (-80, -5),
     (-80, 1), (-77, 4)],
    # Africa
    [(-6, 35), (3, 37), (10, 37), (11, 34), (20, 32), (30, 31),
     (32, 31), (34, 28), (35, 24), (38, 21), (40, 15), (43, 12),
     (48, 11), (51, 12), (51, 10), (48, 5), (42, -2), (40, -10),
     (40, -16), (36, -20), (35, -24), (33, -27), (28, -33), (20, -35),
     (17, -32), (15, -27), (13, -18), (12, -10), (13, -2), (9, 4),
     (4, 6), (-2, 5), (-8, 5), (-13, 8), (-17, 15), (-16, 21),
     (-15, 27), (-10, 31)],
    # Europe
    [(-9, 37), (-9, 43), (-2, 44), (-1, 46), (-5, 48), (0, 49),
     (2, 51), (5, 53), (8, 54), (8, 57), (12, 56), (18, 56),
     (21, 55), (24, 58), (28, 59), (30, 60), (28, 66), (32, 70),
     (40, 67), (45, 68), (50, 69), (60, 69), (68, 69), (60, 64),
     (50, 60), (45, 55), (40, 52), (38, 47), (33, 46), (28, 45),
     (23, 40), (22, 37), (19, 40), (15, 38), (16, 40), (12, 44),
     (8, 44), (7, 44), (3, 43), (3, 42), (0, 39), (-2, 37)],
    # Asia
    [(30, 60), (40, 67), (55, 68), (70, 72), (85, 73), (100, 77),
     (115, 73), (130, 72), (145, 72), (160, 70), (175, 66), (178, 65),
     (170, 60), (162, 58), (156, 51), (150, 45), (142, 42), (140, 38),
     (135, 35), (129, 33), (126, 34), (122, 31), (120, 26), (114, 22),
     (108, 16), (106, 9), (103, 2), (100, 7), (98, 13), (94, 17),
     (91, 22), (88, 22), (85, 19), (80, 15), (77, 8), (73, 16),
     (70, 21), (66, 25), (61, 25), (57, 26), (52, 26), (50, 29),
     (48, 30), (43, 32), (40, 38), (36, 36), (36, 33), (34, 28),
     (38, 21), (42, 15), (45, 12), (52, 15), (55, 17), (59, 22),
     (57, 26), (52, 28), (48, 30), (44, 38), (40, 45), (38, 47),
     (33, 46), (30, 52)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33),
     (130, -32), (132, -32), (136, -35), (138, -36), (140, -38),
     (145, -38), (150, -37), (153, -30), (153, -25), (150, -22),
     (146, -19), (143, -15), (142, -11), (141, -13), (141, -17),
     (136, -15), (135, -12), (132, -11), (130, -13), (126, -14),
     (122, -17), (118, -20)],
    # Japan / SE Asia islands (simple blobs)
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (140, 43), (139, 38), (136, 35), (132, 33)],
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (112, -3),
     (109, -2)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -9),
     (142, -8), (137, -7), (132, -4)],
    [(95, 5), (100, 0), (104, -3), (106, -6), (102, -4), (97, 2)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 55), (-3, 58), (-1, 57), (0, 53),
     (1, 51)],
]


def draw_icon(draw, kind, cx, cy, r, color):
    """Small original line pictograms, centred at (cx, cy), radius r."""
    wdt = max(2, r // 9)
    s = r * 0.72
    if kind == "flag":
        draw.line([cx - s * .6, cy - s, cx - s * .6, cy + s], fill=color, width=wdt)
        draw.polygon([(cx - s * .6, cy - s), (cx + s, cy - s * .55),
                      (cx - s * .6, cy - s * .1)], fill=color)
    elif kind == "chart":
        draw.line([cx - s, cy + s, cx - s, cy - s], fill=color, width=wdt)
        draw.line([cx - s, cy + s, cx + s, cy + s], fill=color, width=wdt)
        draw.line([(cx - s * .8, cy - s * .5), (cx - s * .2, cy),
                   (cx + s * .2, cy - s * .25), (cx + s * .85, cy + s * .6)],
                  fill=color, width=wdt + 1)
    elif kind == "wave":
        for i, dy in enumerate((-0.45, 0.05, 0.55)):
            pts = [(cx - s + j * s / 4, cy + dy * s + (s * .22 if j % 2 else -s * .22))
                   for j in range(9)]
            draw.line(pts, fill=color, width=wdt)
    elif kind == "mountain":
        draw.polygon([(cx - s, cy + s * .8), (cx - s * .25, cy - s * .7),
                      (cx + s * .15, cy), (cx + s * .45, cy - s * .45),
                      (cx + s, cy + s * .8)], outline=color, width=wdt)
    elif kind == "percent":
        draw.ellipse([cx - s * .85, cy - s * .95, cx - s * .05, cy - s * .15],
                     outline=color, width=wdt)
        draw.ellipse([cx + s * .05, cy + s * .15, cx + s * .85, cy + s * .95],
                     outline=color, width=wdt)
        draw.line([cx + s * .75, cy - s, cx - s * .75, cy + s], fill=color, width=wdt)
    elif kind == "ship":
        draw.polygon([(cx - s, cy + s * .25), (cx + s, cy + s * .25),
                      (cx + s * .65, cy + s * .8), (cx - s * .65, cy + s * .8)],
                     outline=color, width=wdt)
        draw.line([cx, cy + s * .25, cx, cy - s * .8], fill=color, width=wdt)
        draw.polygon([(cx, cy - s * .8), (cx + s * .7, cy - s * .1),
                      (cx, cy - s * .1)], fill=color)
    elif kind == "briefcase":
        draw.rectangle([cx - s, cy - s * .35, cx + s, cy + s * .8],
                       outline=color, width=wdt)
        draw.rectangle([cx - s * .4, cy - s * .8, cx + s * .4, cy - s * .35],
                       outline=color, width=wdt)
        draw.line([cx - s, cy + s * .2, cx + s, cy + s * .2], fill=color, width=wdt)
    elif kind == "train":
        draw.rounded_rectangle([cx - s * .7, cy - s, cx + s * .7, cy + s * .55],
                               radius=3, outline=color, width=wdt)
        draw.line([cx - s * .7, cy - s * .25, cx + s * .7, cy - s * .25],
                  fill=color, width=wdt)
        for dx in (-0.38, 0.38):
            draw.ellipse([cx + dx * s - 3, cy + s * .22, cx + dx * s + 3,
                          cy + s * .22 + 6], fill=color)
        draw.line([cx - s * .5, cy + s * .55, cx - s * .85, cy + s],
                  fill=color, width=wdt)
        draw.line([cx + s * .5, cy + s * .55, cx + s * .85, cy + s],
                  fill=color, width=wdt)
    elif kind == "scales":
        draw.line([cx, cy - s, cx, cy + s * .7], fill=color, width=wdt)
        draw.line([cx - s, cy - s * .7, cx + s, cy - s * .7], fill=color, width=wdt)
        for dx in (-s, s):
            draw.line([cx + dx, cy - s * .7, cx + dx - s * .3, cy],
                      fill=color, width=wdt)
            draw.line([cx + dx, cy - s * .7, cx + dx + s * .3, cy],
                      fill=color, width=wdt)
            draw.arc([cx + dx - s * .35, cy - s * .15, cx + dx + s * .35,
                      cy + s * .45], 0, 180, fill=color, width=wdt)
        draw.line([cx - s * .45, cy + s * .85, cx + s * .45, cy + s * .85],
                  fill=color, width=wdt + 1)
    elif kind == "mic":
        draw.rounded_rectangle([cx - s * .32, cy - s, cx + s * .32, cy + s * .25],
                               radius=3, outline=color, width=wdt)
        draw.arc([cx - s * .65, cy - s * .45, cx + s * .65, cy + s * .6],
                 0, 180, fill=color, width=wdt)
        draw.line([cx, cy + s * .55, cx, cy + s], fill=color, width=wdt)
    elif kind == "gavel":
        draw.line([cx - s * .15, cy - s * .15, cx + s * .8, cy + s * .8],
                  fill=color, width=wdt + 2)
        draw.rounded_rectangle([cx - s, cy - s * .85, cx + s * .1, cy - s * .3],
                               radius=4, fill=color)
        draw.line([cx - s, cy + s * .95, cx + s * .35, cy + s * .95],
                  fill=color, width=wdt + 1)
    elif kind == "flame":
        draw.polygon([(cx, cy - s), (cx + s * .55, cy - s * .1),
                      (cx + s * .4, cy + s * .65), (cx, cy + s * .9),
                      (cx - s * .4, cy + s * .65), (cx - s * .55, cy - s * .1)],
                     outline=color, width=wdt)
        draw.ellipse([cx - s * .18, cy + s * .25, cx + s * .18, cy + s * .7],
                     fill=color)
    elif kind == "handshake":
        draw.arc([cx - s, cy - s * .8, cx + s * .1, cy + s * .5], 90, 270,
                 fill=color, width=wdt)
        draw.arc([cx - s * .1, cy - s * .8, cx + s, cy + s * .5], 270, 90,
                 fill=color, width=wdt)
        draw.line([cx - s * .55, cy + s * .35, cx, cy + s * .9], fill=color, width=wdt)
        draw.line([cx + s * .55, cy + s * .35, cx, cy + s * .9], fill=color, width=wdt)
    elif kind == "sun":
        draw.ellipse([cx - s * .45, cy - s * .45, cx + s * .45, cy + s * .45],
                     fill=color)
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0),
                       (-.7, -.7), (.7, -.7), (-.7, .7), (.7, .7)]:
            draw.line([cx + dx * s * .62, cy + dy * s * .62,
                       cx + dx * s, cy + dy * s], fill=color, width=wdt)
    elif kind == "shield":
        draw.polygon([(cx, cy - s), (cx + s * .75, cy - s * .65),
                      (cx + s * .75, cy + s * .15), (cx, cy + s),
                      (cx - s * .75, cy + s * .15), (cx - s * .75, cy - s * .65)],
                     outline=color, width=wdt)
        draw.line([(cx - s * .35, cy), (cx - s * .05, cy + s * .35),
                   (cx + s * .45, cy - s * .35)], fill=color, width=wdt + 1)
    elif kind == "pawn":
        draw.ellipse([cx - s * .38, cy - s, cx + s * .38, cy - s * .25], fill=color)
        draw.polygon([(cx - s * .3, cy - s * .2), (cx + s * .3, cy - s * .2),
                      (cx + s * .55, cy + s * .6), (cx - s * .55, cy + s * .6)],
                     fill=color)
        draw.rectangle([cx - s * .7, cy + s * .65, cx + s * .7, cy + s * .9],
                       fill=color)


def pin_badge(draw, x, y, num, accent, d=26):
    draw.ellipse([x, y, x + d, y + d], fill=accent)
    fnt = font("sans_b", 13 if num < 10 else 11)
    tw = draw.textlength(str(num), font=fnt)
    draw.text((x + (d - tw) / 2, y + d / 2 - 8), str(num), font=fnt,
              fill=(255, 255, 255))


def card(draw, x, y, w, h, item, lead=False):
    num, place, label, headline, body, icon, accent, _pin = item
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=CARD,
                           outline=LINE, width=1)
    draw.rounded_rectangle([x, y, x + w, y + 7], radius=3, fill=accent)
    draw.rectangle([x, y + 4, x + w, y + 7], fill=accent)
    pad = 12 if lead else 10
    pin_badge(draw, x + pad, y + 13, num, accent, 28 if lead else 24)
    place_f = font("cond_b", 13 if lead else 11.5 if False else 12)
    draw.text((x + pad + (36 if lead else 31), y + 15), place,
              font=place_f, fill=SLATE)
    lab_f = font("sans_b", 10 if lead else 9)
    lab_w = draw.textlength(label, font=lab_f)
    draw.rounded_rectangle([x + w - pad - lab_w - 12, y + 13,
                            x + w - pad, y + 13 + (19 if lead else 17)],
                           radius=8, fill=LABEL_COLORS[label])
    draw.text((x + w - pad - lab_w - 6, y + 16), label, font=lab_f,
              fill=(255, 255, 255))
    icon_r = 25 if lead else 15
    icon_cx, icon_cy = x + w - pad - icon_r, y + (64 if lead else 52)
    draw.ellipse([icon_cx - icon_r, icon_cy - icon_r,
                  icon_cx + icon_r, icon_cy + icon_r],
                 fill=(244, 238, 226))
    draw_icon(draw, icon, icon_cx, icon_cy, icon_r - 4, accent)
    head_f = font("cond_b", 22 if lead else 15)
    head_w = w - 2 * pad - (2 * icon_r + 8)
    hy = text_block(draw, x + pad, y + (44 if lead else 38), headline, head_f, INK,
                    head_w, 3 if lead else 2, 23 if lead else 17)
    body_f = font("cond", 12.5 if lead else 11.5)
    body_y = y + (93 if lead else 74)
    text_block(draw, x + pad, body_y, body, body_f, (38, 48, 62),
               w - 2 * pad, 3 if lead else 2, 14 if lead else 13)


def draw_map(draw, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=OCEAN,
                           outline=LINE, width=1)
    mx, my, mw, mh = x + 8, y + 30, w - 16, h - 108

    def proj(lon, lat):
        px = mx + (lon + 180) / 360 * mw
        py = my + (82 - lat) / 140 * mh
        return px, py

    for lon in range(-150, 181, 30):
        px, _ = proj(lon, 0)
        draw.line([px, my, px, my + mh], fill=(196, 218, 232), width=1)
    for lat in range(-60, 81, 30):
        _, py = proj(0, lat)
        draw.line([mx, py, mx + mw, py], fill=(196, 218, 232), width=1)
    for i, poly in enumerate(CONTINENTS):
        pts = [proj(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=LAND if i % 2 == 0 else LAND2,
                     outline=(120, 150, 110))
    draw.text((x + 12, y + 7), "WHERE IT HAPPENED - PINS 1-16",
              font=font("cond_b", 15), fill=NAVY)
    draw.text((x + w - 12 - draw.textlength("6 continents", font=font("cond_b", 13)),
               y + 9), "6 continents", font=font("cond_b", 13), fill=TEAL)
    # Pixel nudges spread clustered pins so none hides another: 16/8/3 fan
    # across Europe-Adriatic-Tunisia, 7/9 split NE/SE on the US east coast,
    # 2 sits on the East Asia coast clear of 11 in Korea, and 15 moves onto
    # the Arabian peninsula clear of 6 at Hormuz. Unlisted pins are exact.
    offsets = {2: (18, -12), 3: (-5, 9), 6: (6, -11), 7: (8, -11),
               8: (7, 1), 9: (-2, 6), 15: (10, 9), 16: (-3, -7)}
    for item in LEADS + CARDS:
        num, _p, _l, _h, _b, _i, accent, (lon, lat) = item
        px, py = proj(lon, lat)
        dx, dy = offsets.get(num, (0, 0))
        px, py = px + dx, py + dy
        r = 10
        draw.ellipse([px - r, py - r, px + r, py + r], fill=accent,
                     outline=(255, 255, 255), width=2)
        fnt = font("sans_b", 10 if num < 10 else 8.5 if False else 9)
        tw = draw.textlength(str(num), font=fnt)
        draw.text((px - tw / 2, py - 6.5), str(num), font=fnt,
                  fill=(255, 255, 255))
    # Timeline inside the map panel.
    ty = y + h - 66
    draw.line([x + 12, ty - 8, x + w - 12, ty - 8], fill=LINE, width=1)
    draw.text((x + 12, ty), "FRIDAY IN UTC", font=font("cond_b", 14), fill=NAVY)
    col_w = (w - 24) / 5
    for i, (when, what) in enumerate(TIMELINE):
        cx = x + 12 + i * col_w
        draw.ellipse([cx, ty + 24, cx + 7, ty + 31], fill=RED)
        draw.text((cx + 10, ty + 20), when, font=font("sans_b", 11), fill=INK)
        draw.text((cx, ty + 38), what, font=font("cond", 11), fill=SLATE)


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # Masthead.
    d.rectangle([0, 0, W, 98], fill=NAVY)
    d.rectangle([0, 98, W, 103], fill=AMBER)
    d.text((MARGIN, 4), "FRIDAY", font=font("cond_black", 56), fill=AMBER)
    fri_w = d.textlength("FRIDAY", font=font("cond_black", 56))
    d.text((MARGIN + fri_w + 16, 4), "4 DECEMBER 2026",
           font=font("cond_black", 56), fill=(255, 255, 255))
    d.text((MARGIN + 2, 68),
           "World news for Friday 4 December 2026 - dated events, labelled by certainty",
           font=font("cond", 15), fill=(214, 224, 238))
    right = "44 STORIES"
    rf = font("cond_black", 34)
    d.text((W - MARGIN - d.textlength(right, font=rf), 8), right, font=rf,
           fill=(255, 255, 255))
    sub = "6 continents - 16 mapped cards"
    sf = font("cond_b", 14)
    d.text((W - MARGIN - d.textlength(sub, font=sf), 50), sub, font=sf,
           fill=AMBER)

    # Friday in numbers.
    ny, nh = 103, 34
    d.rectangle([0, ny, W, ny + nh], fill=(255, 248, 230))
    d.text((MARGIN, ny + 3), "FRIDAY IN", font=font("cond_b", 13), fill=RED)
    d.text((MARGIN, ny + 17), "NUMBERS", font=font("cond_b", 13), fill=RED)
    cell_w = (CONTENT - 92) / 6
    for i, (value, label) in enumerate(NUMBERS):
        cx = MARGIN + 92 + i * cell_w
        if i:
            d.line([cx - 6, ny + 6, cx - 6, ny + nh - 6], fill=LINE, width=1)
        vf = font("cond_black", 21)
        d.text((cx + (cell_w - 12 - d.textlength(value, font=vf)) / 2, ny + 1),
               value, font=vf, fill=NAVY)
        lf = font("cond_b", 10.5)
        d.text((cx + (cell_w - 12 - d.textlength(label, font=lf)) / 2, ny + 21),
               label, font=lf, fill=SLATE)

    # Three lead cards.
    lead_y, lead_h, gap = 139, 137, 10
    lead_w = (CONTENT - 2 * gap) / 3
    for i, item in enumerate(LEADS):
        card(d, MARGIN + i * (lead_w + gap), lead_y, lead_w, lead_h, item,
             lead=True)

    # Thirteen cards in aligned rows of 4, 4, 5.
    rows = [CARDS[0:4], CARDS[4:8], CARDS[8:13]]
    row_y, row_h = 282, 104
    for r, row in enumerate(rows):
        cw = (CONTENT - (len(row) - 1) * 8) / len(row)
        for i, item in enumerate(row):
            card(d, MARGIN + i * (cw + 8), row_y + r * (row_h + 7), cw,
                 row_h, item)

    # Bottom: map (left) and also-list (right).
    by, bh = 614, 342
    half = (CONTENT - 8) / 2
    draw_map(d, MARGIN, by, half, bh)

    ax = MARGIN + half + 8
    d.rounded_rectangle([ax, by, ax + half, by + bh], radius=8, fill=CARD,
                        outline=LINE, width=1)
    d.text((ax + 12, by + 7), "ALSO ON FRIDAY - 17-44",
           font=font("cond_b", 15), fill=NAVY)
    note = "28 more dated stories"
    nf = font("cond_b", 13)
    d.text((ax + half - 12 - d.textlength(note, font=nf), by + 9), note,
           font=nf, fill=TEAL)
    d.line([ax + 12, by + 30, ax + half - 12, by + 30], fill=LINE, width=1)
    item_f = font("cond", 10.5)
    num_f = font("sans_b", 9.5)
    for i, text in enumerate(ALSO):
        iy = by + 36 + i * 10.7
        if i % 2 == 0:
            d.rectangle([ax + 6, iy - 1, ax + half - 6, iy + 10],
                        fill=(248, 244, 234))
        d.text((ax + 12, iy), str(17 + i), font=num_f, fill=RED)
        if d.textlength(text, font=item_f) > half - 52:
            raise ValueError(f"also-item too wide: {text!r}")
        d.text((ax + 38, iy - 1.5), text, font=item_f, fill=INK)

    # Footer date check.
    fy = 964
    d.rounded_rectangle([MARGIN, fy, W - MARGIN, fy + 44], radius=8, fill=NAVY)
    footer = ("DATE CHECK - left out as not Friday: Gonzalez lands Caracas 3 Dec; "
              "England flu figures 3 Dec; Huang Senate hearing 3 Dec; Nepal "
              "missing declared dead 3 Dec; Kim train 21:00 UTC 3 Dec; Reagan "
              "Forum and Hasan execution 5 Dec. Earlier events first reported "
              "or updated Friday are dated in their cards.")
    text_block(d, MARGIN + 14, fy + 6, footer, font("cond", 11.5),
               (235, 240, 248), CONTENT - 28, 3, 14)

    here = os.path.dirname(os.path.abspath(__file__))
    img.save(os.path.join(here, "entry.png"), optimize=True)
    try:
        os.makedirs("/output", exist_ok=True)
        img.save("/output/entry.png", optimize=True)
    except OSError:
        pass


if __name__ == "__main__":
    main()
