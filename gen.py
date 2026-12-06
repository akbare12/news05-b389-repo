#!/usr/bin/env python3
"""Render the 5 December 2026 world-news page (1024x1024) with PIL."""
import math
import os
import random
import textwrap

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"

INK = (24, 26, 38)
PAPER = (243, 234, 214)
CREAM = (250, 244, 226)
RED = (178, 34, 44)
TEAL = (13, 84, 92)
NAVY = (22, 38, 74)
GOLD = (201, 138, 32)
GREEN = (38, 110, 66)
SLATE = (84, 92, 110)
PILL = {"CONFIRMED": GREEN, "REPORTED": (154, 96, 18), "CLAIM": RED,
        "SCHEDULED": NAVY}


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, width, leading, max_lines=9):
    x, y = xy
    for line in wrap(draw, text, fnt, width)[:max_lines]:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def pill(draw, x, y, label):
    fnt = font(SANS_B, 11)
    w = int(draw.textlength(label, font=fnt)) + 14
    draw.rounded_rectangle([x, y, x + w, y + 17], 8, fill=PILL[label])
    draw.text((x + 7, y + 2), label, font=fnt, fill=(255, 255, 255))
    return x + w


def badge(draw, x, y, num, fill=RED):
    draw.ellipse([x, y, x + 30, y + 30], fill=fill, outline=(255, 255, 255),
                 width=2)
    fnt = font(SANS_B, 15 if num < 10 else 13)
    tw = draw.textlength(str(num), font=fnt)
    draw.text((x + 15 - tw / 2, y + 6), str(num), font=fnt,
              fill=(255, 255, 255))


def sky(draw, box, top, bottom):
    x0, y0, x1, y1 = box
    steps = max(1, y1 - y0)
    for i in range(steps):
        t = i / steps
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        draw.line([x0, y0 + i, x1, y0 + i], fill=col)


def skyline(draw, box, seed, colour, lit=(255, 214, 120)):
    x0, y0, x1, y1 = box
    rng = random.Random(seed)
    x = x0
    while x < x1 - 8:
        bw = rng.randint(14, 34)
        bh = rng.randint(int((y1 - y0) * 0.35), int((y1 - y0) * 0.85))
        draw.rectangle([x, y1 - bh, min(x + bw, x1), y1], fill=colour)
        for _ in range(rng.randint(2, 7)):
            wx = rng.randint(x + 3, max(x + 4, min(x + bw, x1) - 5))
            wy = rng.randint(y1 - bh + 4, max(y1 - bh + 4, y1 - 6))
            draw.rectangle([wx, wy, wx + 3, wy + 4], fill=lit)
        x += bw + rng.randint(2, 7)


def burst(draw, cx, cy, r, colour=(255, 170, 60), seed=7):
    r = min(r, 26)
    rng = random.Random(seed)
    for a in range(0, 360, 24):
        rr = r * rng.uniform(0.65, 1.15)
        draw.line([cx, cy, cx + rr * math.cos(math.radians(a)),
                   cy + rr * math.sin(math.radians(a))], fill=colour, width=3)
    draw.ellipse([cx - r * 0.34, cy - r * 0.34, cx + r * 0.34,
                  cy + r * 0.34], fill=(255, 226, 150))


def scene(draw, box, motif, seed):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    rng = random.Random(seed)
    palettes = {
        "barrage": ((16, 24, 54), (70, 60, 96)), "vote": ((250, 196, 110),
        (214, 120, 70)), "fort": ((96, 128, 160), (196, 200, 190)),
        "missile": ((24, 30, 66), (96, 84, 110)), "jet": ((70, 140, 196),
        (196, 226, 240)), "tunnel": ((60, 54, 58), (150, 90, 60)),
        "mine": ((196, 150, 96), (120, 84, 58)), "coin": ((30, 34, 60),
        (70, 76, 120)), "power": ((28, 32, 54), (80, 84, 104)),
        "forum": ((240, 210, 160), (206, 150, 100)), "tanker": ((56, 120,
        160), (170, 210, 224)), "blast": ((120, 110, 104), (196, 170, 140)),
        "podium": ((44, 58, 104), (120, 130, 170)),
    }
    top, bot = palettes[motif]
    sky(draw, box, top, bot)
    ground = y1 - max(10, h // 7)
    if motif in ("barrage", "missile", "power"):
        for _ in range(26):
            sx, sy = rng.randint(x0 + 4, x1 - 4), rng.randint(y0 + 3, y0 + h // 2)
            draw.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 240, 200))
        skyline(draw, (x0, y0 + h // 3, x1, y1), seed, (18, 20, 34))
    if motif == "barrage":
        for i in range(7):
            sx = x0 + 18 + i * (w - 36) // 6
            draw.arc([sx - 26, y0 + 6, sx + 30, y0 + h - 8], 300, 70,
                     fill=(255, 190, 110), width=2)
            burst(draw, sx + rng.randint(-8, 8), y0 + h // 3, 13, seed=seed + i)
    elif motif == "vote":
        draw.ellipse([x1 - 58, y0 + 10, x1 - 18, y0 + 50], fill=(255, 236, 170))
        draw.polygon([(x0, y1), (x0 + w // 3, ground - h // 4),
                      (x0 + 2 * w // 3, ground), (x1, ground - h // 5),
                      (x1, y1)], fill=(122, 84, 52))
        bx, by = x0 + w // 2 - 30, y1 - h // 2
        draw.rounded_rectangle([bx, by, bx + 60, y1 - 8], 6, fill=TEAL,
                               outline=INK, width=2)
        draw.rectangle([bx + 10, by + 7, bx + 50, by + 13], fill=INK)
        draw.polygon([(bx + 14, by - 38), (bx + 48, by - 38),
                      (bx + 42, by - 3), (bx + 20, by - 3)], fill=CREAM,
                     outline=INK)
        draw.line([bx + 22, by - 27, bx + 41, by - 27], fill=RED, width=3)
        draw.line([bx + 23, by - 18, bx + 40, by - 18], fill=INK, width=2)
        for i, col in enumerate((RED, GOLD, GREEN, NAVY)):
            cx = x0 + 26 + i * 22
            draw.ellipse([cx, y1 - 26, cx + 16, y1 - 10], fill=col,
                         outline=(255, 255, 255), width=2)
    elif motif == "fort":
        draw.rectangle([x0, ground, x1, y1], fill=(104, 116, 84))
        fx = x0 + w // 2
        draw.rectangle([fx - 3, y0 + 12, fx + 3, ground], fill=INK)
        for i in range(5):
            col = RED if i % 2 == 0 else CREAM
            draw.rectangle([fx + 3, y0 + 12 + i * 7, fx + 52,
                            y0 + 19 + i * 7], fill=col)
        draw.rectangle([fx + 3, y0 + 12, fx + 24, y0 + 30], fill=NAVY)
        for sx in range(4):
            for sy in range(3):
                draw.ellipse([fx + 6 + sx * 5, y0 + 15 + sy * 5,
                              fx + 8 + sx * 5, y0 + 17 + sy * 5],
                             fill=(255, 255, 255))
        for i in range(5):
            px = x0 + 24 + i * (w - 48) // 4
            draw.ellipse([px - 6, ground - 34, px + 6, ground - 22], fill=INK)
            draw.rectangle([px - 7, ground - 22, px + 7, ground], fill=(52, 64, 48))
        draw.arc([x1 - 74, y0 + 8, x1 - 14, y0 + 68], 0, 360, fill=CREAM, width=3)
        draw.line([x1 - 44, y0 + 38, x1 - 44, y0 + 20], fill=CREAM, width=3)
        draw.line([x1 - 44, y0 + 38, x1 - 30, y0 + 44], fill=CREAM, width=3)
    elif motif == "missile":
        draw.arc([x0 + 8, y0 + 4, x1 - 30, y1 + 30], 200, 330,
                 fill=(255, 200, 130), width=3)
        burst(draw, x0 + w // 2, y0 + h // 3, 22, seed=seed)
        for i in range(9):
            px = x0 + 14 + i * (w - 28) // 8
            draw.line([px, y1 - 6, px + 8, y1 - 26], fill=(255, 220, 150), width=2)
    elif motif == "jet":
        draw.rectangle([x0, ground + 6, x1, y1], fill=(30, 96, 140))
        for i in range(6):
            wy = ground + 12 + i * 7
            draw.arc([x0 + i * 22, wy, x0 + i * 22 + 44, wy + 12], 0, 180,
                     fill=(200, 232, 244), width=2)
        jx, jy = x0 + w // 2, y0 + h // 3
        draw.polygon([(jx - 52, jy + 10), (jx + 40, jy - 6), (jx + 58, jy + 2),
                      (jx + 18, jy + 12), (jx - 6, jy + 30), (jx - 18, jy + 12)],
                     fill=(232, 236, 240), outline=INK)
        draw.line([jx - 52, jy + 10, x0 + 12, jy + 34], fill=(255, 255, 255), width=3)
        draw.ellipse([jx + 22, jy - 4, jx + 38, jy + 6], fill=NAVY)
        draw.ellipse([x1 - 52, y0 + 12, x1 - 34, y0 + 30], fill=RED)
        draw.line([x1 - 43, y0 + 30, x1 - 43, y0 + 52], fill=INK, width=2)
    elif motif == "tunnel":
        draw.polygon([(x0, y1), (x0 + w // 4, y0 + 8), (x1 - w // 4, y0 + 8),
                      (x1, y1)], fill=(88, 80, 78))
        draw.pieslice([x0 + w // 2 - 52, y0 + h // 4, x0 + w // 2 + 52,
                       y1 + h // 3], 180, 360, fill=(24, 20, 22))
        draw.rectangle([x0 + w // 2 - 52, y0 + h // 2, x0 + w // 2 + 52, y1],
                       fill=(24, 20, 22))
        burst(draw, x0 + w // 2, y1 - h // 4, max(6, h // 6), seed=seed)
        draw.rectangle([x0 + w // 2 - 30, y1 - 30, x0 + w // 2 + 30, y1 - 12],
                       fill=(200, 90, 40))
    elif motif == "mine":
        draw.polygon([(x0, y1), (x0 + w // 3, y0 + 16), (x0 + 2 * w // 3, y1)],
                     fill=(140, 102, 66))
        draw.polygon([(x0 + w // 3, y1), (x1 - w // 5, y0 + 30), (x1, y1)],
                     fill=(110, 78, 50))
        draw.rectangle([x0 + w // 2 - 26, y1 - 44, x0 + w // 2 + 26, y1],
                       fill=(40, 32, 26))
        draw.line([x0 + 18, y0 + 20, x1 - 18, y0 + 44], fill=INK, width=2)
        draw.ellipse([x1 - 44, y0 + 34, x1 - 28, y0 + 50], fill=GOLD)
    elif motif == "coin":
        pts = [(x0 + 12 + i * (w - 24) // 6,
                y0 + 14 + int((h - 40) * (i / 6) ** 1.4) + rng.randint(-4, 4))
               for i in range(7)]
        draw.line(pts, fill=(255, 120, 110), width=4)
        for px, py in pts:
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=CREAM)
        cx, cy, r = x0 + int(w * 0.62), y0 + h // 3, min(24, h // 3)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD,
                     outline=(255, 230, 160), width=3)
        fnt = font(SANS_B, int(r * 1.1))
        draw.text((cx - draw.textlength("B", font=fnt) / 2, cy - r * 0.62),
                  "B", font=fnt, fill=(90, 58, 8))
    elif motif == "power":
        for i in range(3):
            px = x0 + 30 + i * (w - 60) // 2
            draw.line([px, y1, px, y0 + max(6, h // 5)], fill=(10, 12, 20), width=4)
            draw.line([px - 22, y0 + h // 3, px + 22, y0 + h // 3],
                      fill=(10, 12, 20), width=3)
            draw.line([px - 16, y0 + h // 2, px + 16, y0 + h // 2],
                      fill=(10, 12, 20), width=3)
        draw.arc([x0 + 8, y0 - 24, x1 - 8, y0 + 36], 25, 155,
                 fill=(160, 170, 190), width=2)
        draw.ellipse([x1 - 46, y0 + 10, x1 - 22, y0 + 34], fill=(240, 238, 210))
    elif motif == "forum":
        draw.rectangle([x0, ground, x1, y1], fill=(170, 124, 82))
        cx = x0 + w // 2
        r = min(54, max(12, (h - 14) // 2))
        draw.pieslice([cx - r, ground - 2 * r + 6, cx + r, ground + 6],
                      180, 360, fill=TEAL)
        draw.rectangle([cx - r - 8, ground - 6, cx + r + 8, ground], fill=CREAM)
        for i in range(6):
            px = cx - r + 4 + i * (2 * r - 8) // 5
            draw.rectangle([px, ground - max(12, h // 3), px + 6, ground - 6],
                           fill=CREAM)
        draw.line([cx, ground - r + 4, cx, y0 + 3], fill=INK, width=3)
    elif motif == "tanker":
        draw.rectangle([x0, ground, x1, y1], fill=(26, 92, 132))
        hx, hy = x0 + 18, ground - 26
        draw.polygon([(hx, hy), (x1 - 20, hy), (x1 - 38, ground), (hx + 14, ground)],
                     fill=(44, 48, 58))
        for i in range(4):
            tx = hx + 16 + i * (w - 90) // 4
            draw.rounded_rectangle([tx, hy - 20, tx + 34, hy], 7, fill=(196, 120, 70))
        burst(draw, x1 - 52, hy - 18, max(9, h // 4), seed=seed)
        draw.rectangle([hx + 4, hy - 38, hx + 26, hy], fill=CREAM)
    elif motif == "blast":
        draw.rectangle([x0, ground, x1, y1], fill=(96, 88, 80))
        for i in range(4):
            bx = x0 + 14 + i * (w - 28) // 4
            draw.rectangle([bx, ground - 34 - (i % 2) * 16, bx + 30, ground],
                           fill=(120, 112, 104))
        burst(draw, x0 + w // 2, y0 + h // 3, max(10, h // 3), seed=seed)
        for i in range(5):
            draw.ellipse([x0 + w // 2 - 40 + i * 18, y0 + 12 + (i % 2) * 10,
                          x0 + w // 2 - 14 + i * 18, y0 + 34 + (i % 2) * 10],
                         fill=(150, 144, 138))
    elif motif == "podium":
        for i in range(7):
            sx = x0 + 12 + i * (w - 24) // 6
            draw.line([sx, y0 + 6, sx, y1 - 8], fill=(90, 104, 150), width=5)
        cx = x0 + w // 2
        draw.ellipse([cx - 14, y0 + h // 4, cx + 14, y0 + h // 4 + 28],
                     fill=(232, 196, 160))
        draw.polygon([(cx - 34, y1), (cx - 20, y0 + h // 2), (cx + 20, y0 + h // 2),
                      (cx + 34, y1)], fill=(30, 36, 60))
        draw.polygon([(cx - 44, y1), (cx + 44, y1), (cx + 34, y1 - 34),
                      (cx - 34, y1 - 34)], fill=(96, 64, 38))
        draw.ellipse([cx - 11, y1 - 30, cx + 11, y1 - 8], outline=GOLD, width=3)
    draw.rectangle(box, outline=INK, width=2)


HEROES = [
    (1, "EUROPE · WAR", "Kyiv and Kaniv hit in overnight barrage",
     "123 drones, 25 cruise missiles; 4 killed.",
     "WHY: air defences under sustained strain.",
     "CONFIRMED", "barrage"),
    (2, "AFRICA · ELECTION", "Gambia votes as Barrow seeks third term",
     "1.15M voters · 7 candidates · marble ballots.",
     "WHY: marble vote, young democracy.",
     "CONFIRMED", "vote"),
    (3, "AMERICAS · MILITARY", "Fort Hood execution set for 1pm CST",
     "Hasan firing squad; first since 1961.",
     "WHY: scheduled — not yet done.",
     "SCHEDULED", "fort"),
]

CARDS = [
    (4, "MIDDLE EAST · DEFENCE", "Missile downed over Riyadh",
     "Third straight night; Farasan pier hit.", "REPORTED", "missile"),
    (5, "GULF · AVIATION", "US F-16 down near Hormuz",
     "Pilot ejected off Oman; cause disputed.", "CLAIM", "jet"),
    (6, "ASIA · DISASTER", "Fujian tunnel truck fire kills 26",
     "Blaze inside tunnel; toll confirmed.", "CONFIRMED", "tunnel"),
    (7, "ASIA · SECURITY", "Reko Diq mine attack kills 5",
     "~24-30 hostages, incl. foreigners.", "REPORTED", "mine"),
    (8, "MARKETS · CRYPTO", "Bitcoin slides below $50k",
     "~$41-45k intraday range reported.", "REPORTED", "coin"),
    (9, "EUROPE · ENERGY", "Ukraine faces all-day power cuts",
     "Grid strikes force nationwide limits.", "CONFIRMED", "power"),
    (10, "MIDDLE EAST · DIPLOMACY", "Doha Forum opens amid stalemate",
     "Iran/US deadlock; Araghchi attends.", "REPORTED", "forum"),
    (11, "GULF · SHIPPING", "Tankers hit off Fujairah",
     "Fire reported near Hormuz lanes.", "REPORTED", "tanker"),
    (12, "EUROPE · INCIDENT", "Sarov explosion kills 5",
     "Radiation readings reported normal.", "REPORTED", "blast"),
    (13, "AMERICAS · POLITICS", "Waltz named press secretary",
     "White House role reported Saturday.", "REPORTED", "podium"),
]

ALSO = [
    ("Gambia ballots cast with marbles", "CONFIRMED"),
    ("Seven candidates contest Gambia", "CONFIRMED"),
    ("Farasan pier: limited damage", "REPORTED"),
    ("Kaniv dam hit; traffic closed", "CLAIM"),
    ("Iran: friendly fire downed F-16", "CLAIM"),
    ("US belief: a SAM downed the F-16", "CLAIM"),
    ("Pilot rescued by drone boat", "CLAIM"),
    ("Reko hostages include foreigners", "REPORTED"),
    ("950+ people secured at Reko Diq", "REPORTED"),
    ("Quantum/AI fears weigh on Bitcoin", "REPORTED"),
    ("Araghchi addresses Doha Forum", "REPORTED"),
    ("Hezbollah's Qassem protests", "REPORTED"),
    ("Artex hack claim; China denies", "CLAIM"),
    ("Hasan killed 13 people in 2009", "CONFIRMED"),
    ("No such execution since 1961", "CONFIRMED"),
    ("Grid strikes force Ukraine cuts", "CONFIRMED"),
    ("Hormuz shipping risk rises again", "REPORTED"),
    ("Sarov radiation reported normal", "REPORTED"),
    ("1.15M Gambians eligible to vote", "CONFIRMED"),
    ("25 cruise missiles in barrage", "CONFIRMED"),
    ("Third night of Riyadh alerts", "REPORTED"),
    ("Iran-US stalemate hangs over Doha", "REPORTED"),
    ("Barrow bids for a third term", "CONFIRMED"),
]

KPIS = [("1.15M", "Gambia voters"), ("123", "drones overnight"),
        ("4", "killed Kyiv/Kaniv"), ("26", "dead in Fujian"),
        ("5 + ~30", "Reko dead/hostages"), ("1961", "last such execution"),
        ("3rd", "night over Riyadh")]

PINS = [(2, 0.415, 0.50), (1, 0.565, 0.285), (3, 0.155, 0.42),
        (4, 0.60, 0.45), (5, 0.655, 0.40), (6, 0.825, 0.46),
        (7, 0.705, 0.45), (10, 0.615, 0.49), (11, 0.665, 0.465),
        (12, 0.625, 0.24), (9, 0.535, 0.335), (13, 0.215, 0.35),
        (8, 0.30, 0.72)]


def hero_card(draw, box, hero, seed):
    x0, y0, x1, y1 = box
    num, kicker, head, deck, why, status, motif = hero
    draw.rounded_rectangle(box, 10, fill=CREAM, outline=INK, width=2)
    scene(draw, (x0 + 8, y0 + 8, x1 - 8, y0 + 102), motif, seed)
    badge(draw, x0 + 14, y0 + 14, num)
    draw.text((x0 + 12, y0 + 108), kicker, font=font(SANS_B, 12), fill=RED)
    y = text_block(draw, (x0 + 12, y0 + 124), head, font(SERIF, 23), INK,
                   x1 - x0 - 24, 25, 2)
    text_block(draw, (x0 + 12, y + 3), deck, font(SANS, 14),
               (52, 56, 70), x1 - x0 - 24, 17, 1)
    text_block(draw, (x0 + 12, y1 - 26), why, font(SANS_I, 12), TEAL,
               x1 - x0 - 118, 14, 1)
    pw = int(draw.textlength(status, font=font(SANS_B, 11))) + 14
    pill(draw, x1 - 10 - pw, y1 - 28, status)


def small_card(draw, box, card, seed):
    x0, y0, x1, y1 = box
    num, kicker, head, deck, status, motif = card
    draw.rounded_rectangle(box, 8, fill=CREAM, outline=INK, width=2)
    scene(draw, (x0 + 6, y0 + 6, x1 - 6, y0 + 46), motif, seed)
    badge(draw, x0 + 10, y0 + 10, num, fill=TEAL)
    draw.text((x0 + 9, y0 + 50), kicker, font=font(SANS_B, 10), fill=RED)
    text_block(draw, (x0 + 9, y0 + 62), head, font(SERIF, 16), INK,
               x1 - x0 - 18, 17, 2)
    text_block(draw, (x0 + 9, y0 + 97), deck, font(SANS, 11),
               (52, 56, 70), x1 - x0 - 18, 12, 2)
    pw = int(draw.textlength(status, font=font(SANS_B, 11))) + 14
    pill(draw, x1 - 10 - pw, y0 + 10, status)


def world_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 10, fill=(18, 52, 84), outline=INK, width=2)
    draw.text((x0 + 14, y0 + 10), "WHERE IT HAPPENED",
              font=font(SANS_B, 15), fill=(255, 240, 200))
    mx0, my0, mx1, my1 = x0 + 10, y0 + 38, x1 - 10, y1 - 12
    land = (222, 206, 164)
    shapes = [
        [(0.03, 0.30), (0.10, 0.16), (0.22, 0.12), (0.30, 0.20), (0.28, 0.34),
         (0.22, 0.44), (0.16, 0.52), (0.10, 0.46), (0.05, 0.40)],
        [(0.20, 0.56), (0.27, 0.54), (0.30, 0.66), (0.27, 0.84), (0.23, 0.92),
         (0.20, 0.76), (0.18, 0.64)],
        [(0.42, 0.22), (0.50, 0.14), (0.58, 0.16), (0.60, 0.26), (0.54, 0.32),
         (0.47, 0.32), (0.43, 0.28)],
        [(0.38, 0.40), (0.44, 0.34), (0.54, 0.34), (0.59, 0.42), (0.56, 0.60),
         (0.50, 0.76), (0.45, 0.68), (0.40, 0.54)],
        [(0.58, 0.14), (0.74, 0.08), (0.88, 0.14), (0.90, 0.28), (0.82, 0.40),
         (0.74, 0.52), (0.68, 0.44), (0.62, 0.34), (0.58, 0.26)],
        [(0.78, 0.62), (0.88, 0.60), (0.92, 0.70), (0.86, 0.80), (0.79, 0.74)],
    ]
    for shape in shapes:
        pts = [(mx0 + fx * (mx1 - mx0), my0 + fy * (my1 - my0))
               for fx, fy in shape]
        draw.polygon(pts, fill=land, outline=(150, 132, 96))
    for num, fx, fy in PINS:
        px, py = mx0 + fx * (mx1 - mx0), my0 + fy * (my1 - my0)
        draw.ellipse([px - 11, py - 11, px + 11, py + 11], fill=RED,
                     outline=(255, 255, 255), width=2)
        fnt = font(SANS_B, 11 if num < 10 else 9)
        draw.text((px - draw.textlength(str(num), font=fnt) / 2, py - 7),
                  str(num), font=fnt, fill=(255, 255, 255))


def render(path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    rng = random.Random(389)
    for _ in range(260):
        x, y = rng.randint(0, W - 3), rng.randint(0, H - 3)
        d.ellipse([x, y, x + 2, y + 2], fill=(228, 214, 184))
    # Masthead: cream left block, navy count block right (asymmetric).
    d.rectangle([0, 0, 648, 100], fill=CREAM)
    d.rectangle([648, 0, W, 100], fill=NAVY)
    d.rectangle([0, 96, 648, 100], fill=RED)
    d.text((22, 10), "THE WORLD IN ONE PAGE", font=font(SANS_B, 15),
           fill=RED)
    d.text((20, 30), "Saturday", font=font(SERIF, 56), fill=INK)
    d.text((330, 44), "5 December 2026", font=font(SERIF, 34), fill=TEAL)
    d.text((668, 14), "36 STORIES", font=font(SANS_B, 30), fill=(255, 255, 255))
    d.text((668, 50), "13 PICTURED · 6 REGIONS", font=font(SANS_B, 16),
           fill=(255, 224, 200))
    d.text((668, 74), "Every number labelled by status",
           font=font(SANS_I, 13), fill=(255, 255, 255))
    # KPI strip, seven uneven cells.
    widths = [150, 142, 150, 128, 168, 150, 136]
    x = 0
    for i, ((num, label), cw) in enumerate(zip(KPIS, widths)):
        fill = INK if i % 2 == 0 else TEAL
        d.rectangle([x, 100, x + cw, 148], fill=fill, outline=CREAM, width=1)
        d.text((x + 10, 104), num, font=font(SERIF, 27),
               fill=GOLD if i % 2 == 0 else (255, 255, 255))
        d.text((x + 10, 133), label, font=font(SANS_B, 11), fill=CREAM)
        x += cw
    # Heroes, unequal widths.
    hero_boxes = [(14, 156, 372, 394), (380, 156, 700, 394),
                  (708, 156, 1010, 394)]
    for i, (box, hero) in enumerate(zip(hero_boxes, HEROES)):
        hero_card(d, box, hero, seed=389 + i * 17)
    # Ten pictured cards, 5 x 2.
    for i, card in enumerate(CARDS):
        col, row = i % 5, i // 5
        x0 = 14 + col * 200
        y0 = 402 + row * 132
        small_card(d, (x0, y0, x0 + 192, y0 + 124), card, seed=701 + i * 31)
    # Map left, ALSO right (dark panel for contrast).
    world_map(d, (14, 670, 374, 950))
    d.rounded_rectangle([382, 670, 1010, 950], 10, fill=(30, 34, 52),
                        outline=INK, width=2)
    d.text((398, 680), "ALSO TODAY — 14 TO 36", font=font(SANS_B, 17),
           fill=GOLD)
    d.text((398, 702), "Numbered facts, each with its status",
           font=font(SANS_I, 12), fill=(210, 216, 232))
    for i, (text, status) in enumerate(ALSO):
        col, row = divmod(i, 12)
        x0 = 398 + col * 312
        y0 = 726 + row * 18.4
        num = 14 + i
        d.ellipse([x0, y0 + 1, x0 + 17, y0 + 18], fill=CREAM)
        fnt = font(SANS_B, 10)
        d.text((x0 + 8.5 - d.textlength(str(num), font=fnt) / 2, y0 + 3),
               str(num), font=fnt, fill=INK)
        d.text((x0 + 22, y0 + 2), text, font=font(SANS, 12),
               fill=(244, 240, 228))
        pill(d, x0 + 222, y0 + 1, status)
    # Date check + footer.
    d.rectangle([0, 958, W, 992], fill=RED)
    d.text((16, 963), "DATE CHECK:", font=font(SANS_B, 15),
           fill=(255, 240, 200))
    d.text((128, 963),
           "Bolton sentence, US jobs -6,000 and Tunisia 23 dead were 4 Dec finals — left out of today's leads.",
           font=font(SANS, 13), fill=(255, 255, 255))
    d.text((16, 997),
           "Sources: wire reports + official statements, cross-checked 5 Dec 2026.  "
           "CONFIRMED = verified · REPORTED = single-source · CLAIM = disputed · SCHEDULED = not yet done.",
           font=font(SANS, 12), fill=INK)
    img.save(path)
    return path


if __name__ == "__main__":
    out = os.environ.get("GEN_OUT", os.path.join(os.path.dirname(
        os.path.abspath(__file__)), "entry.png"))
    print(render(out))
