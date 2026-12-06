#!/usr/bin/env python3
"""Render the 5 December 2026 one-page world news edition (1024x1024)."""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
INK = (24, 28, 38)
CREAM = (239, 230, 207)
PAPER = (255, 252, 244)
NAVY = (13, 33, 55)
TEAL = (13, 92, 99)
RED = (178, 34, 42)
GOLD = (216, 164, 65)
MUTED = (92, 96, 104)
FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def sans(size):
    return font("DejaVuSans.ttf", size)


def bold(size):
    return font("DejaVuSans-Bold.ttf", size)


def serif(size):
    return font("DejaVuSerif-Bold.ttf", size)


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(draw, x, y, text, fnt, fill, width, leading, max_lines=9):
    for line in wrap(draw, text, fnt, width)[:max_lines]:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def pill(draw, x, y, label, colour):
    fnt = bold(9)
    w = int(draw.textlength(label, font=fnt)) + 14
    draw.rounded_rectangle([x, y, x + w, y + 17], 8, fill=colour)
    draw.text((x + 7, y + 3), label, font=fnt, fill=(255, 255, 255))
    return x + w


def number_badge(draw, x, y, num):
    draw.ellipse([x, y, x + 30, y + 30], fill=RED, outline=(255, 255, 255), width=2)
    label = str(num)
    fnt = bold(14 if num < 10 else 12)
    tw = draw.textlength(label, font=fnt)
    draw.text((x + 15 - tw / 2, y + 6), label, font=fnt, fill=(255, 255, 255))


STATUS_COLOUR = {"CONFIRMED": TEAL, "REPORTED": (154, 102, 18), "CLAIM": RED,
                 "SCHEDULED": (86, 64, 140)}

HEROES = [
    (1, "GAMBIA . POLITICS", "Gambia votes as Barrow seeks a third term",
     "About 1.15 million voters cast marbles; seven candidates are in the race.",
     "CONFIRMED", "ballot", "WHY: a third-term test for West African democracy."),
    (2, "UKRAINE . WAR", "Russian barrage hits Kyiv and Kaniv overnight",
     "123 drones, 25 cruise missiles, four killed. A claimed Kaniv dam hit "
     "closed traffic.",
     "CONFIRMED", "drones", "WHY: scale shows the air war widening beyond the front."),
    (3, "HORMUZ . MILITARY", "US F-16 down off Oman; pilot rescued",
     "Pilot ejected, rescued by a drone boat. Cause disputed.",
     "CLAIM", "jet", "WHY: Hormuz is the world's oil chokepoint."),
]

MIDDLE = [
    (4, "SAUDI ARABIA", "Houthi missile downed over Riyadh",
     "Third night of attacks; Farasan pier hit, limited damage.", "REPORTED", "missile"),
    (5, "UNITED STATES", "Fort Hood execution set for 1pm CST",
     "First US military execution since 1961; he killed 13 in 2009.",
     "SCHEDULED", "fort"),
    (6, "CHINA", "Fujian tunnel truck fire kills 26",
     "A truck fire inside a tunnel left 26 people dead.", "CONFIRMED", "tunnel"),
    (7, "PAKISTAN", "Reko Diq mine attack: five killed",
     "24-30 hostages incl. foreigners; 950+ secured.",
     "REPORTED", "mine"),
    (8, "MARKETS", "Bitcoin slides below $50,000",
     "Reported $41-45k range; quantum/AI fears.",
     "REPORTED", "bitcoin"),
    (9, "UKRAINE", "All-day power cuts after grid strikes",
     "Day-long outages after grid strikes.",
     "CONFIRMED", "power"),
]

BOTTOM = [
    (10, "QATAR . DIPLOMACY", "Doha Forum opens amid Iran/US stalemate",
     "Araghchi attends as Tehran and Washington remain deadlocked.", "REPORTED", "forum"),
    (11, "UAE . HORMUZ", "Tankers hit and burning off Fujairah",
     "Ships were reported hit and on fire near the Hormuz approaches.",
     "REPORTED", "tanker"),
    (12, "RUSSIA", "Sarov explosion kills five",
     "Five dead in the blast; radiation levels were reported normal.",
     "REPORTED", "sarov"),
    (13, "UNITED STATES", "Waltz named White House press secretary",
     "The appointment was reported as the administration reshapes its podium team.",
     "REPORTED", "podium"),
]

ALSO = [
    (14, "Barrow's third-term bid faces six rival candidates in Gambia."),
    (15, "1.15M Gambian voters use marbles, not paper ballots."),
    (16, "Farasan pier: limited damage after the reported hit."),
    (17, "Fort Hood: first US military execution since 1961, if carried out."),
    (18, "F-16 cause disputed: friendly-fire claim vs US SAM belief."),
    (19, "Kaniv dam hit is a claim; traffic across it was closed."),
    (20, "Reko Diq hostages include foreigners; 950+ secured."),
    (21, "Bitcoin's reported intraday range: roughly $41-45k."),
    (22, "Quantum/AI encryption fears weighed on crypto sentiment."),
    (23, "Doha: Araghchi present, Iran/US stalemate unresolved."),
    (24, "Hezbollah's Qassem launches a protest campaign."),
    (25, "Artex hackers claim China link; Beijing denies it."),
    (26, "Bolton gets six months in prison - a 4 Dec final."),
    (27, "US jobs fall 6,000 in November - a 4 Dec final."),
    (28, "Tunisia migrants: 23 dead - reported 4 Dec."),
    (29, "Hormuz watch: downed jet plus burning tankers, causes open."),
    (30, "Grid watch: Kyiv/Kaniv strikes, then all-day power cuts."),
]

KPIS = [("1.15M", "Gambia voters"), ("4", "killed Kyiv/Kaniv"),
        ("123", "drones launched"), ("26", "dead in Fujian"),
        ("5 + ~30", "Reko Diq toll/hostages"), ("1961", "last US military execution"),
        ("3rd", "night over Riyadh")]


def scene(draw, box, kind):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    skies = {"ballot": (250, 214, 140), "drones": (38, 48, 78), "jet": (126, 190, 220),
             "missile": (52, 58, 96), "fort": (232, 196, 150), "tunnel": (70, 66, 72),
             "mine": (196, 168, 128), "bitcoin": (30, 34, 58), "power": (44, 52, 74),
             "forum": (168, 206, 224), "tanker": (110, 176, 208),
             "sarov": (120, 128, 140), "podium": (52, 70, 112)}
    draw.rectangle(box, fill=skies.get(kind, (180, 200, 220)))
    ground = y1 - max(14, h // 5)
    if kind == "ballot":
        draw.rectangle([x0, ground, x1, y1], fill=(146, 96, 52))
        for i, c in enumerate([(178, 34, 42), (13, 92, 99), (216, 164, 65)]):
            bx = x0 + w // 6 + i * w // 4
            draw.rounded_rectangle([bx, ground - h // 3, bx + w // 6, ground + 6], 5,
                                   fill=(255, 250, 238), outline=INK, width=2)
            draw.rectangle([bx + 8, ground - h // 3 + 8, bx + w // 6 - 8,
                            ground - h // 3 + 14], fill=INK)
            for j in range(4):
                mx = bx + 12 + j * 14
                draw.ellipse([mx, ground - 16 - (j % 2) * 8, mx + 11,
                              ground - 5 - (j % 2) * 8], fill=c)
        draw.ellipse([x1 - 52, y0 + 10, x1 - 18, y0 + 44], fill=(255, 196, 64))
    elif kind in ("drones", "missile"):
        for i in range(7):
            bx = x0 + 8 + i * (w - 16) // 7
            bh = h // 3 + (i * 37) % max(20, h // 3)
            draw.rectangle([bx, y1 - bh, bx + (w - 24) // 7, y1], fill=(18, 22, 38))
            for r in range(3):
                draw.rectangle([bx + 5, y1 - bh + 8 + r * 14, bx + 11,
                                y1 - bh + 14 + r * 14], fill=(255, 205, 92))
        for i in range(6):
            cx, cy = x0 + 30 + i * (w - 60) // 5, y0 + 16 + (i * 23) % 30
            draw.line([cx - 12, cy, cx + 12, cy], fill=(230, 230, 235), width=3)
            draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED)
            draw.line([cx, cy, cx - 18, cy + 22], fill=(255, 170, 60), width=2)
        draw.ellipse([x0 + 16, y0 + 8, x0 + 40, y0 + 32], fill=(240, 238, 220))
    elif kind in ("jet", "tanker"):
        draw.rectangle([x0, ground - 8, x1, y1], fill=(24, 96, 140))
        for i in range(8):
            wx = x0 + 10 + i * w // 8
            draw.arc([wx, ground + 2, wx + 34, ground + 18], 180, 360,
                     fill=(190, 226, 244), width=2)
        if kind == "jet":
            cx, cy = x0 + w // 2, y0 + h // 3
            draw.polygon([(cx - 70, cy + 16), (cx + 58, cy - 14), (cx + 84, cy - 4),
                          (cx - 34, cy + 26)], fill=(226, 232, 238), outline=INK)
            draw.polygon([(cx - 8, cy + 8), (cx - 44, cy + 42), (cx + 22, cy + 18)],
                         fill=(150, 164, 180), outline=INK)
            draw.ellipse([cx + 34, cy - 12, cx + 62, cy + 2], fill=(40, 90, 140))
            draw.line([cx - 70, cy + 16, cx - 118, cy + 34], fill=(255, 255, 255), width=4)
            draw.rounded_rectangle([x1 - 86, ground + 4, x1 - 30, ground + 20], 6,
                                   fill=(240, 130, 40), outline=INK)
        else:
            draw.polygon([(x0 + 26, ground + 2), (x1 - 30, ground + 2),
                          (x1 - 58, ground + 24), (x0 + 52, ground + 24)],
                         fill=(52, 58, 70), outline=INK)
            draw.rectangle([x0 + w // 3, ground - 26, x0 + 2 * w // 3, ground + 2],
                           fill=(150, 60, 48), outline=INK)
            for i in range(4):
                fx = x0 + w // 3 + 14 + i * 26
                draw.polygon([(fx, ground - 26), (fx + 10, y0 + 4 + (i % 2) * 6),
                              (fx + 20, ground - 26)], fill=(244, 120, 36))
    elif kind == "tunnel":
        draw.rectangle([x0, y0, x1, y1], fill=(88, 84, 90))
        draw.pieslice([x0 + w // 5, y0 + 6, x1 - w // 5, y1 + h // 2], 180, 360,
                      fill=(26, 24, 30))
        draw.rectangle([x0 + w // 5, y0 + h // 3, x1 - w // 5, y1], fill=(26, 24, 30))
        draw.rectangle([x0 + w // 3, ground - 22, x1 - w // 3, ground + 8],
                       fill=(196, 70, 40), outline=INK)
        for i in range(5):
            fx = x0 + w // 3 + 8 + i * 22
            draw.polygon([(fx, ground - 22), (fx + 9, y0 + 3 + (i % 2) * 5),
                          (fx + 18, ground - 22)], fill=(250, 140, 36))
    elif kind in ("mine", "fort", "sarov"):
        draw.polygon([(x0, y1), (x0 + w // 3, y0 + 14), (x0 + 2 * w // 3, y1)],
                     fill=(122, 102, 78))
        draw.polygon([(x0 + w // 3, y1), (x0 + 2 * w // 3, y0 + 26), (x1, y1)],
                     fill=(96, 80, 62))
        draw.rectangle([x0, ground + 8, x1, y1], fill=(84, 68, 50))
        if kind == "mine":
            draw.rectangle([x0 + w // 2 - 24, y0 + h // 3, x0 + w // 2 + 24, ground + 10],
                           fill=(40, 36, 34))
            draw.line([x0 + w // 2, y0 + h // 3, x0 + w // 2, y0 + 4],
                      fill=INK, width=3)
        elif kind == "fort":
            draw.rectangle([x0 + w // 2 - 42, y0 + h // 2, x0 + w // 2 + 42, ground + 10],
                           fill=(210, 190, 160), outline=INK, width=2)
            draw.polygon([(x0 + w // 2 - 48, y0 + h // 2), (x0 + w // 2, y0 + 8),
                          (x0 + w // 2 + 48, y0 + h // 2)], fill=(120, 70, 50))
            draw.rectangle([x0 + w // 2 - 4, y0 + 2, x0 + w // 2 + 26, y0 + 12],
                           fill=RED)
        else:
            draw.ellipse([x0 + w // 2 - 34, y0 + 3, x0 + w // 2 + 34, y0 + h // 2],
                         fill=(238, 238, 238))
            draw.rectangle([x0 + w // 2 - 10, y0 + h // 3, x0 + w // 2 + 10, ground],
                           fill=(220, 220, 220))
            draw.rectangle([x0 + w // 2 - 40, ground - 12, x0 + w // 2 + 40, ground + 10],
                           fill=(90, 96, 108), outline=INK)
    elif kind == "bitcoin":
        pts = [(x0 + 14 + i * (w - 28) // 6, y0 + 18 + int(i * i * h / 90))
               for i in range(7)]
        draw.line(pts, fill=(255, 120, 90), width=4)
        cx, cy, r = x0 + w // 2, y0 + h // 2, max(10, h // 2 - 3)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(247, 176, 32),
                     outline=(255, 226, 150), width=4)
        fnt = bold(max(22, r))
        draw.text((cx - draw.textlength("B", font=fnt) / 2, cy - r * 0.72), "B",
                  font=fnt, fill=(90, 54, 8))
    elif kind == "power":
        for i in range(3):
            px = x0 + w // 5 + i * w // 3
            draw.line([px, ground + 14, px, y0 + 16], fill=(210, 216, 228), width=4)
            draw.line([px - 30, y0 + 26, px + 30, y0 + 26], fill=(210, 216, 228), width=3)
            draw.line([px - 30, y0 + 26, px, ground + 14], fill=(160, 168, 184), width=2)
            draw.line([px + 30, y0 + 26, px, ground + 14], fill=(160, 168, 184), width=2)
        draw.line([x0, y0 + 26, x1, y0 + 40], fill=(120, 130, 150), width=2)
        draw.rectangle([x0, ground + 12, x1, y1], fill=(22, 26, 40))
        draw.ellipse([x1 - 44, y0 + 8, x1 - 20, y0 + 32], fill=(238, 238, 220))
    elif kind == "forum":
        draw.rectangle([x0, ground + 6, x1, y1], fill=(206, 190, 150))
        draw.pieslice([x0 + w // 4, y0 + 2, x1 - w // 4, ground + 16], 180, 360,
                      fill=(24, 110, 128), outline=INK)
        for i in range(5):
            cx = x0 + w // 4 + 12 + i * (w // 2 - 24) // 4
            draw.rectangle([cx, ground - 18, cx + 10, ground + 8], fill=(250, 246, 232))
        draw.rectangle([x0 + w // 4 - 8, ground - 24, x1 - w // 4 + 8, ground - 16],
                       fill=(250, 246, 232), outline=INK)
    elif kind == "podium":
        for i in range(5):
            draw.rectangle([x0 + i * w // 5, y0, x0 + (i + 1) * w // 5, y1],
                           fill=(178, 34, 42) if i % 2 else (240, 240, 244))
        draw.rectangle([x0, y0, x1, y0 + h // 3], fill=(30, 52, 104))
        for r in range(1):
            for i in range(7):
                sx, sy = x0 + 16 + i * (w - 32) // 6, y0 + 10 + r * 22
                draw.polygon([(sx, sy - 7), (sx + 3, sy), (sx + 10, sy), (sx + 4, sy + 5),
                              (sx + 6, sy + 12), (sx, sy + 7), (sx - 6, sy + 12),
                              (sx - 4, sy + 5), (sx - 10, sy), (sx - 3, sy)],
                             fill=(255, 255, 255))
        draw.polygon([(x0 + w // 2 - 34, y1), (x0 + w // 2 - 24, ground - 12),
                      (x0 + w // 2 + 24, ground - 12), (x0 + w // 2 + 34, y1)],
                     fill=(96, 64, 40), outline=INK)
        draw.ellipse([x0 + w // 2 - 11, y0 + h // 3 + 2, x0 + w // 2 + 11, ground - 12],
                     fill=(238, 198, 164), outline=INK)


def card(draw, box, item, scene_h, head_size, body_size, why=None, body_lines=4,
         show_kicker=True):
    x0, y0, x1, y1 = box
    num, kicker, headline, body, status, kind = item[:6]
    draw.rounded_rectangle(box, 8, fill=PAPER, outline=(176, 164, 138), width=1)
    scene(draw, [x0 + 3, y0 + 3, x1 - 3, y0 + scene_h], kind)
    number_badge(draw, x0 + 8, y0 + 8, num)
    sw = int(draw.textlength(status, font=bold(9))) + 14
    pill(draw, x1 - sw - 8, y0 + 8, status, STATUS_COLOUR[status])
    y = y0 + scene_h + 5
    if show_kicker:
        draw.text((x0 + 10, y), kicker, font=bold(9), fill=RED)
        y += 14
    y = block(draw, x0 + 10, y, headline, bold(head_size), INK, x1 - x0 - 20,
              head_size + 3, 2)
    y = block(draw, x0 + 10, y + 1, body, sans(body_size), (52, 56, 66),
              x1 - x0 - 20, body_size + 3, body_lines)
    if why:
        draw.line([x0 + 10, y1 - 30, x1 - 10, y1 - 30], fill=GOLD, width=2)
        block(draw, x0 + 10, y1 - 25, why, bold(10), TEAL, x1 - x0 - 20, 13, 2)


def world_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 8, fill=(196, 222, 232), outline=(120, 150, 164), width=1)
    draw.text((x0 + 12, y0 + 8), "WORLD MAP", font=bold(15), fill=NAVY)
    draw.text((x0 + 132, y0 + 11), "pin number = story number", font=sans(11), fill=MUTED)
    top = y0 + 34
    for i in range(1, 6):
        gy = top + i * (y1 - top) // 6
        draw.line([x0 + 8, gy, x1 - 8, gy], fill=(168, 198, 212), width=1)
    for i in range(1, 8):
        gx = x0 + i * (x1 - x0) // 8
        draw.line([gx, top, gx, y1 - 8], fill=(168, 198, 212), width=1)
    land = (94, 150, 128)
    polys = [
        [(28, 58), (78, 38), (118, 52), (104, 92), (72, 104), (44, 92)],
        [(82, 116), (108, 112), (116, 150), (96, 182), (82, 150)],
        [(164, 52), (202, 40), (216, 66), (196, 84), (168, 78)],
        [(172, 92), (214, 88), (226, 128), (202, 168), (180, 138)],
        [(216, 44), (292, 34), (330, 62), (306, 102), (252, 108), (222, 82)],
        [(252, 116), (292, 112), (300, 140), (268, 150)],
        [(302, 150), (340, 146), (346, 172), (310, 176)],
    ]
    for poly in polys:
        draw.polygon([(x0 + px, top + py) for px, py in poly], fill=land,
                     outline=(70, 118, 98))
    pins = [(1, 166, 112), (2, 204, 58), (3, 238, 96), (4, 226, 88), (5, 66, 82),
            (6, 308, 92), (7, 262, 96), (9, 200, 66), (10, 232, 100), (11, 244, 104),
            (12, 252, 52), (13, 92, 74)]
    for num, px, py in pins:
        cx, cy = x0 + px, top + py
        draw.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=RED,
                     outline=(255, 255, 255), width=2)
        fnt = bold(10 if num < 10 else 8)
        draw.text((cx - draw.textlength(str(num), font=fnt) / 2, cy - 6), str(num),
                  font=fnt, fill=(255, 255, 255))


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 100], fill=NAVY)
    d.rectangle([0, 100, W, 104], fill=GOLD)
    d.text((24, 12), "GLOBAL DAILY  .  THE WORLD IN ONE PAGE", font=bold(13), fill=GOLD)
    d.text((24, 34), "Saturday 5 December 2026", font=serif(43), fill=(255, 255, 255))
    d.rounded_rectangle([806, 16, 1000, 86], 8, outline=GOLD, width=2)
    d.text((826, 24), "30 NUMBERED", font=bold(19), fill=(255, 255, 255))
    d.text((826, 50), "13 PICTURED STORIES", font=bold(13), fill=GOLD)
    d.rectangle([0, 104, W, 128], fill=RED)
    ticker = ("BREAKING: GAMBIA VOTES  .  KYIV BARRAGE  .  F-16 DOWN NEAR HORMUZ  .  "
              "BITCOIN BELOW $50K")
    d.text(((W - d.textlength(ticker, font=bold(14))) / 2, 108), ticker,
           font=bold(14), fill=(255, 255, 255))
    for i, (value, label) in enumerate(KPIS):
        x0 = 8 + i * 144
        d.rounded_rectangle([x0, 134, x0 + 138, 170], 6,
                            fill=PAPER if i % 2 else (222, 232, 228),
                            outline=(176, 164, 138))
        d.text((x0 + 10, 136), value, font=bold(18), fill=RED if i % 2 else TEAL)
        block(d, x0 + 10, 157, label, sans(8), MUTED, 122, 9, 1)
    for i, hero in enumerate([HEROES[2], HEROES[0], HEROES[1]]):
        x0 = 8 + i * 336
        card(d, [x0, 176, x0 + 328, 400], hero, 92, 20, 12, why=hero[6],
             body_lines=3)
    world_map(d, [8, 406, 368, 626])
    for i, item in enumerate(MIDDLE):
        col, row = i % 3, i // 3
        x0, y0 = 376 + col * 216, 406 + row * 114
        card(d, [x0, y0, x0 + 208, y0 + 108], item, 42, 12, 9, body_lines=2,
             show_kicker=False)
    for i, item in enumerate(BOTTOM):
        x0 = 8 + i * 256
        card(d, [x0, 632, x0 + 248, 786], item, 56, 15, 11, body_lines=3)
    d.rounded_rectangle([8, 792, 1016, 968], 8, fill=(20, 38, 58))
    d.text((22, 800), "ALSO TODAY - NUMBERED BRIEFS 14-30", font=bold(15),
           fill=(255, 255, 255))
    d.text((700, 802), "status labels in text where it matters", font=sans(11), fill=GOLD)
    cols = [ALSO[0:6], ALSO[6:12], ALSO[12:17]]
    for ci, col_items in enumerate(cols):
        x0, y = 22 + ci * 336, 828
        for num, text in col_items:
            d.ellipse([x0, y, x0 + 20, y + 20], fill=GOLD)
            fnt = bold(9)
            d.text((x0 + 10 - d.textlength(str(num), font=fnt) / 2, y + 4), str(num),
                   font=fnt, fill=NAVY)
            lines = wrap(d, text, sans(10), 296)[:2]
            for li, line in enumerate(lines):
                d.text((x0 + 28, y + 1 + li * 12), line, font=sans(10),
                       fill=(238, 240, 244))
            y += 17 if len(lines) == 1 else 23
    d.rectangle([0, 974, W, H], fill=(250, 246, 232))
    d.line([0, 974, W, 974], fill=RED, width=3)
    d.text((16, 980), "DATE CHECK: Bolton, US jobs and Tunisia are 4 Dec finals, kept "
           "out of the 5 Dec leads. Hormuz cause + Kaniv dam = CLAIM.",
           font=bold(12), fill=INK)
    d.text((16, 1000), "Sources: wire and aggregator reports cross-checked. "
           "CONFIRMED = verified  .  REPORTED = single-source  .  CLAIM = disputed.",
           font=sans(12), fill=MUTED)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out)
    print(out, img.size)


if __name__ == "__main__":
    main()
