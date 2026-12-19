#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

A caption-free picture drawn entirely in code with the Python standard
library only. An exhausted, drooping alarm clock crashes cymbals and
sweats beside a huge orange cat that is blissfully asleep belly-up,
one paw clamped over its ear. No text anywhere in the picture.

Renders at 2048x2048, box-downsamples to 1024x1024, hand-encodes PNG.
"""
import math
import os
import struct
import zlib

S = 2048          # supersampled canvas
OUT = 1024        # final size
buf = bytearray(S * S * 3)


def _put(x, y, color, alpha=1.0):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        if alpha >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = color
        else:
            inv = 1.0 - alpha
            buf[i] = int(buf[i] * inv + color[0] * alpha)
            buf[i + 1] = int(buf[i + 1] * inv + color[1] * alpha)
            buf[i + 2] = int(buf[i + 2] * inv + color[2] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    x0, y0 = max(0, int(x0)), max(0, int(y0))
    x1, y1 = min(S, int(x1)), min(S, int(y1))
    if alpha >= 1.0:
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * S + x0) * 3
            buf[i:i + len(row)] = row
    else:
        for y in range(y0, y1):
            for x in range(x0, x1):
                _put(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, rot=0.0, alpha=1.0):
    ca, sa = math.cos(rot), math.sin(rot)
    ext = math.sqrt((rx * ca) ** 2 + (ry * sa) ** 2) + 2
    exty = math.sqrt((rx * sa) ** 2 + (ry * ca) ** 2) + 2
    for y in range(max(0, int(cy - exty)), min(S, int(cy + exty) + 1)):
        dy = y - cy
        for x in range(max(0, int(cx - ext)), min(S, int(cx + ext) + 1)):
            dx = x - cx
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            if u * u + v * v <= 1.0:
                _put(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, 0.0, alpha)


def capsule(x0, y0, x1, y1, w, color, alpha=1.0):
    r = w / 2.0
    minx, maxx = int(min(x0, x1) - r - 2), int(max(x0, x1) + r + 3)
    miny, maxy = int(min(y0, y1) - r - 2), int(max(y0, y1) + r + 3)
    dx, dy = x1 - x0, y1 - y0
    length2 = dx * dx + dy * dy or 1.0
    for y in range(max(0, miny), min(S, maxy)):
        for x in range(max(0, minx), min(S, maxx)):
            t = ((x - x0) * dx + (y - y0) * dy) / length2
            t = 0.0 if t < 0 else (1.0 if t > 1 else t)
            px, py = x0 + t * dx, y0 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                _put(x, y, color, alpha)


def poly(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    y0, y1 = max(0, int(min(ys))), min(S - 1, int(max(ys)))
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            ax, ay = points[i]
            bx, by = points[(i + 1) % n]
            if (ay <= y < by) or (by <= y < ay):
                xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            xa, xb = max(0, int(xs[i])), min(S - 1, int(xs[i + 1]))
            if alpha >= 1.0:
                row = bytes(color) * (xb - xa + 1)
                j = (y * S + xa) * 3
                buf[j:j + len(row)] = row
            else:
                for x in range(xa, xb + 1):
                    _put(x, y, color, alpha)


def arc(cx, cy, r, w, a0, a1, color, alpha=1.0):
    """Thick arc; angles in radians, 0 = east, positive = clockwise (y down)."""
    ext = r + w
    for y in range(max(0, int(cy - ext)), min(S, int(cy + ext) + 1)):
        for x in range(max(0, int(cx - ext)), min(S, int(cx + ext) + 1)):
            dx, dy = x - cx, y - cy
            d = math.sqrt(dx * dx + dy * dy)
            if abs(d - r) <= w / 2.0:
                a = math.atan2(dy, dx)
                while a < a0:
                    a += 2 * math.pi
                if a <= a1:
                    _put(x, y, color, alpha)


def outline_ellipse(cx, cy, rx, ry, color, rot=0.0, grow=14):
    ellipse(cx, cy, rx + grow, ry + grow, color, rot)


# ---- palette -------------------------------------------------------------
INK = (74, 44, 38)
WALL_TOP = (255, 233, 199)
WALL_BOT = (255, 205, 158)
FLOOR = (196, 138, 92)
FLOOR_D = (172, 114, 72)
WOOD = (146, 92, 58)
WOOD_D = (116, 68, 42)
CREAM = (255, 248, 231)
WHITE = (255, 253, 248)
TEAL = (64, 145, 150)
TEAL_D = (44, 112, 120)
TEAL_L = (110, 184, 183)
CORAL = (232, 84, 72)
CORAL_D = (196, 58, 52)
GOLD = (246, 190, 74)
GOLD_D = (214, 150, 42)
CAT = (245, 150, 62)
CAT_D = (222, 112, 40)
CAT_L = (255, 196, 120)
BELLY = (255, 226, 182)
PINK = (244, 150, 160)
PINK_D = (226, 110, 128)
SKY = (168, 220, 240)
SUN = (255, 214, 92)
SWEAT = (110, 190, 235)


def background():
    for y in range(S):
        if y < 1470:
            t = y / 1470
            c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                      for i in range(3))
        else:
            c = FLOOR
        row = bytes(c) * S
        buf[y * S * 3:(y + 1) * S * 3] = row
    # floor planks
    for y in range(1600, S, 150):
        rect(0, y, S, y + 8, FLOOR_D)
    for x in range(180, S, 420):
        rect(x, 1470, x + 8, S, FLOOR_D)
    rect(0, 1458, S, 1478, WOOD_D)          # skirting board
    # soft rug
    ellipse(1050, 1880, 880, 185, (214, 96, 84))
    ellipse(1050, 1880, 800, 150, (232, 128, 104))
    ellipse(1050, 1880, 700, 112, (244, 170, 128))


def window():
    # frame + sky, top right
    rect(1290, 110, 1930, 700, WOOD_D)
    rect(1330, 150, 1890, 660, SKY)
    circle(1740, 300, 105, SUN)
    circle(1740, 300, 78, (255, 228, 130))
    ellipse(1480, 300, 130, 48, WHITE, alpha=0.9)
    ellipse(1570, 268, 95, 42, WHITE, alpha=0.9)
    ellipse(1760, 520, 150, 46, WHITE, alpha=0.85)
    rect(1592, 150, 1628, 660, WOOD_D)      # mullions
    rect(1330, 388, 1890, 420, WOOD_D)
    # curtains
    poly([(1290, 110), (1445, 110), (1405, 700), (1290, 700)], TEAL)
    poly([(1930, 110), (1785, 110), (1825, 700), (1930, 700)], TEAL)
    for x in (1335, 1375, 1410):
        capsule(x, 130, x - 18, 680, 16, TEAL_D)
    for x in (1845, 1880, 1905):
        capsule(x, 130, x + 12, 680, 16, TEAL_D)
    # morning sunbeams slanting across the room
    poly([(1330, 660), (1890, 660), (1500, 1470), (760, 1470)],
         (255, 226, 150), alpha=0.20)
    poly([(1500, 660), (1750, 660), (1250, 1470), (980, 1470)],
         (255, 232, 170), alpha=0.18)


def bed():
    # headboard (right)
    rect(1810, 760, 2005, 1500, WOOD)
    ellipse(1907, 760, 98, 70, WOOD)
    rect(1852, 830, 1965, 1420, WOOD_D)
    # frame + legs
    rect(640, 1420, 2005, 1560, WOOD)
    rect(680, 1560, 740, 1760, WOOD_D)
    rect(1880, 1560, 1940, 1760, WOOD_D)
    ellipse(1320, 1785, 720, 60, (120, 70, 45), alpha=0.35)   # shadow
    # mattress
    outline_ellipse(1320, 1330, 680, 150, INK, grow=10)
    ellipse(1320, 1330, 680, 150, WHITE)
    rect(640, 1330, 2000, 1445, WHITE)
    # pillow under the cat's head
    outline_ellipse(920, 1120, 360, 185, INK, rot=-0.10, grow=12)
    ellipse(920, 1120, 360, 185, CREAM, rot=-0.10)
    ellipse(920, 1095, 300, 140, WHITE, rot=-0.10)
    capsule(640, 1180, 760, 1240, 18, (232, 214, 190))
    capsule(1120, 1010, 1210, 1090, 18, (232, 214, 190))


def cat():
    # tail draped over the front of the bed, tip curled
    capsule(1660, 1330, 1620, 1640, 105, INK)
    capsule(1660, 1330, 1620, 1640, 82, CAT)
    capsule(1620, 1640, 1480, 1700, 105, INK)
    capsule(1620, 1640, 1480, 1700, 82, CAT)
    circle(1465, 1702, 58, INK)
    circle(1465, 1702, 45, CAT_L)
    for (x, y) in [(1648, 1450), (1636, 1555)]:
        capsule(x - 42, y, x + 42, y + 12, 30, CAT_D)
    # huge body, belly-up sprawl
    outline_ellipse(1430, 1170, 520, 330, INK, rot=-0.08, grow=16)
    ellipse(1430, 1170, 520, 330, CAT, rot=-0.08)
    # blanket tucked over the lower body
    hem = [(980 + i * 62, 1468 + int(13 * math.sin(i * 1.7)))
           for i in range(17)]
    poly([(980, 1330), (1980, 1260)] + hem[::-1], TEAL)
    ellipse(1480, 1310, 520, 95, TEAL, rot=-0.05)
    ellipse(1480, 1285, 520, 80, TEAL_L, rot=-0.05)
    for x in range(1100, 1900, 160):
        capsule(x, 1370, x + 26, 1448, 16, TEAL_D)
    # cream belly
    ellipse(1450, 1130, 330, 225, BELLY, rot=-0.08)
    ellipse(1450, 1105, 270, 180, (255, 238, 205), rot=-0.08)
    # body stripes peeking at the sides
    for (x, y, a) in [(1010, 1060, 0.5), (990, 1190, 0.2),
                      (1855, 1020, -0.5), (1890, 1150, -0.2)]:
        capsule(x, y, x + 95 * math.cos(a), y + 95 * math.sin(a), 34, CAT_D)
    # hind paws kicked up in the air, pink pads showing
    for (hx, hy, tilt) in [(1640, 800, -0.25), (1860, 880, 0.3)]:
        capsule(hx - 40, hy + 190, hx, hy + 40, 150, INK)
        capsule(hx - 40, hy + 190, hx, hy + 40, 124, CAT)
        ellipse(hx, hy, 95, 115, INK, rot=tilt)
        ellipse(hx, hy, 82, 102, CAT, rot=tilt)
        ellipse(hx, hy + 28, 42, 50, PINK, rot=tilt)          # main pad
        for dx in (-52, 0, 52):
            circle(hx + dx, hy - 48 + abs(dx) // 3, 20, PINK)  # toe beans
    # head resting on the pillow
    hx, hy = 920, 1000
    # ears (one flopped flat)
    poly([(hx - 235, hy - 150), (hx - 300, hy - 380), (hx - 60, hy - 265)], INK)
    poly([(hx - 222, hy - 168), (hx - 272, hy - 340), (hx - 82, hy - 252)], CAT)
    poly([(hx - 215, hy - 205), (hx - 242, hy - 305), (hx - 125, hy - 245)], PINK)
    poly([(hx + 90, hy - 270), (hx + 330, hy - 300), (hx + 245, hy - 120)], INK)
    poly([(hx + 112, hy - 250), (hx + 300, hy - 278), (hx + 232, hy - 140)], CAT)
    poly([(hx + 150, hy - 238), (hx + 268, hy - 258), (hx + 222, hy - 168)], PINK)
    circle(hx, hy, 292, INK)
    circle(hx, hy, 276, CAT)
    # forehead stripes
    for dx in (-95, 0, 95):
        capsule(hx + dx, hy - 268, hx + dx, hy - 185, 32, CAT_D)
    capsule(hx - 262, hy - 40, hx - 185, hy - 25, 30, CAT_D)
    capsule(hx + 262, hy - 40, hx + 185, hy - 25, 30, CAT_D)
    # muzzle
    ellipse(hx, hy + 118, 168, 118, BELLY)
    # blissfully shut eyes (happy downward curves)
    arc(hx - 118, hy - 62, 62, 20, math.radians(15), math.radians(165), INK)
    arc(hx + 118, hy - 62, 62, 20, math.radians(15), math.radians(165), INK)
    # nose + tiny contented mouth
    poly([(hx - 34, hy + 62), (hx + 34, hy + 62), (hx, hy + 102)], PINK_D)
    arc(hx - 36, hy + 96, 38, 14, math.radians(10), math.radians(150), INK)
    arc(hx + 36, hy + 96, 38, 14, math.radians(30), math.radians(170), INK)
    # rosy cheeks
    ellipse(hx - 195, hy + 88, 52, 34, PINK, alpha=0.75)
    ellipse(hx + 195, hy + 88, 52, 34, PINK, alpha=0.75)
    # whiskers
    for sgn in (-1, 1):
        for i, dy in enumerate((-6, 34, 74)):
            capsule(hx + sgn * 150, hy + 78 + dy // 2,
                    hx + sgn * 330, hy + 58 + dy, 9, (255, 255, 255))
    # front paw clamped firmly over the near ear: not hearing a thing
    capsule(1180, 1190, 1112, 800, 126, INK)
    capsule(1180, 1190, 1112, 800, 100, CAT)
    capsule(1138, 1010, 1214, 982, 28, CAT_D)
    ellipse(1108, 742, 112, 92, INK, rot=0.5)
    ellipse(1108, 742, 97, 78, CAT, rot=0.5)
    for dx in (-48, 0, 48):
        capsule(1108 + dx, 692, 1108 + dx + 16, 732, 13, CAT_D)
    # other front paw curled on the belly
    ellipse(1245, 1085, 105, 72, INK, rot=-0.4)
    ellipse(1245, 1085, 90, 58, CAT, rot=-0.4)
    for dx in (-42, 0, 42):
        capsule(1245 + dx, 1052, 1245 + dx - 10, 1092, 12, CAT_D)
    # two little hearts of pure contentment
    for (cx, cy, r) in [(815, 445, 42), (955, 350, 30)]:
        circle(cx - r * 0.55, cy - r * 0.3, r * 0.62, PINK)
        circle(cx + r * 0.55, cy - r * 0.3, r * 0.62, PINK)
        poly([(cx - r * 1.05, cy - r * 0.05), (cx + r * 1.05, cy - r * 0.05),
              (cx, cy + r * 1.25)], PINK)


def nightstand():
    ellipse(370, 1785, 330, 52, (120, 70, 45), alpha=0.35)
    rect(130, 1290, 630, 1740, WOOD)
    rect(105, 1248, 655, 1305, WOOD_D)               # top
    rect(175, 1350, 585, 1520, WOOD_D)               # drawer
    rect(195, 1370, 565, 1500, WOOD)
    circle(380, 1435, 26, GOLD)
    rect(175, 1560, 585, 1700, WOOD_D)               # cupboard
    rect(195, 1580, 565, 1680, WOOD)
    rect(150, 1740, 205, 1800, WOOD_D)
    rect(555, 1740, 610, 1800, WOOD_D)


def cymbal(cx, cy, rot):
    ellipse(cx, cy, 118, 118, INK, rot=rot)
    ellipse(cx, cy, 104, 104, GOLD, rot=rot)
    ellipse(cx, cy, 78, 78, (250, 208, 110), rot=rot)
    circle(cx, cy, 30, GOLD_D)
    arc(cx, cy, 88, 10, math.radians(200), math.radians(320),
        (255, 240, 190))


def clock():
    cx, cy, r = 375, 880, 298
    # desperate arms first (behind body): one up, one toward the cat
    capsule(cx - 255, cy + 10, 132, 742, 52, INK)
    capsule(cx - 255, cy + 10, 132, 742, 34, CORAL_D)
    capsule(cx + 255, cy - 30, 655, 620, 52, INK)
    capsule(cx + 255, cy - 30, 655, 620, 34, CORAL_D)
    # bent, buckling legs on the nightstand
    capsule(cx - 150, cy + 250, cx - 215, 1130, 54, INK)
    capsule(cx - 215, 1130, cx - 165, 1240, 54, INK)
    capsule(cx + 150, cy + 250, cx + 225, 1120, 54, INK)
    capsule(cx + 225, 1120, cx + 185, 1240, 54, INK)
    ellipse(cx - 150, 1252, 78, 30, INK)             # feet
    ellipse(cx + 205, 1252, 78, 30, INK)
    # remaining bell: drooping sideways, cracked
    capsule(cx - 60, cy - r + 30, cx - 150, cy - r - 95, 34, INK)
    ellipse(cx - 235, cy - r - 105, 150, 108, INK, rot=0.65)
    ellipse(cx - 235, cy - r - 105, 134, 93, GOLD, rot=0.65)
    ellipse(cx - 262, cy - r - 138, 82, 52, (250, 208, 110), rot=0.65)
    # crack zigzag on the bell
    pts = [(cx - 300, cy - r - 175), (cx - 252, cy - r - 118),
           (cx - 292, cy - r - 88), (cx - 238, cy - r - 38)]
    for i in range(len(pts) - 1):
        capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 13, INK)
    # little hammer, mid-flail
    capsule(cx + 10, cy - r + 20, cx + 120, cy - r - 120, 30, INK)
    circle(cx + 132, cy - r - 132, 44, INK)
    circle(cx + 132, cy - r - 132, 33, GOLD_D)
    # body + face
    circle(cx, cy, r + 16, INK)
    circle(cx, cy, r, CORAL)
    circle(cx, cy, r - 42, CORAL_D)
    circle(cx, cy, r - 58, CREAM)
    # tick dots instead of numbers
    for k in range(12):
        a = k * math.pi / 6
        rr = r - 105
        circle(cx + rr * math.sin(a), cy - rr * math.cos(a),
               17 if k % 3 == 0 else 11, INK)
    # hands stuck at wake-up o'clock, trembling
    capsule(cx, cy, cx + 18, cy - 168, 30, INK)
    capsule(cx, cy, cx + 138, cy + 62, 24, INK)
    circle(cx, cy, 30, CORAL_D)
    # exhausted face: half-mast eyelids, eyes pleading sideways at the cat
    for ex in (cx - 105, cx + 105):
        ellipse(ex, cy - 108, 56, 62, INK)
        ellipse(ex, cy - 108, 46, 52, WHITE)
        circle(ex + 20, cy - 92, 19, INK)            # pupils glancing right
        poly([(ex - 60, cy - 178), (ex + 60, cy - 178),
              (ex + 60, cy - 122), (ex - 60, cy - 108)], (255, 206, 158))  # heavy lids
        capsule(ex - 58, cy - 116, ex + 58, cy - 128, 15, INK)   # lid line
        capsule(ex - 52, cy - 196, ex + 40, cy - 172, 17, INK)   # droopy brow
    # open wailing mouth
    ellipse(cx, cy + 148, 66, 82, INK)
    ellipse(cx, cy + 148, 54, 70, (122, 44, 48))
    ellipse(cx, cy + 188, 38, 30, PINK_D)            # tongue
    # flushed cheeks
    ellipse(cx - 168, cy + 78, 48, 32, PINK, alpha=0.8)
    ellipse(cx + 168, cy + 78, 48, 32, PINK, alpha=0.8)
    # cymbals in both hands
    cymbal(126, 718, 0.0)
    cymbal(688, 548, 0.0)
    # motion arcs around cymbals and bell
    arc(126, 718, 158, 20, math.radians(135), math.radians(228), INK)
    arc(126, 718, 198, 16, math.radians(150), math.radians(215), INK)
    arc(688, 548, 168, 20, math.radians(-75), math.radians(30), INK)
    arc(688, 548, 212, 16, math.radians(-60), math.radians(15), INK)
    arc(cx - 235, cy - r - 105, 205, 18, math.radians(170),
        math.radians(265), INK)
    # sweat drops flying off
    for (sx, sy, s) in [(95, 905, 0.9), (655, 800, 0.85), (205, 430, 0.8),
                        (600, 380, 0.7), (70, 980, 0.75)]:
        poly([(sx, sy - 58 * s), (sx - 34 * s, sy + 26 * s),
              (sx + 34 * s, sy + 26 * s)], SWEAT)
        circle(sx, sy + 26 * s, 34 * s, SWEAT)
        circle(sx - 11 * s, sy + 16 * s, 10 * s, WHITE)
    # the other bell: fallen off, lying defeated on the floor
    ellipse(760, 1865, 150, 42, (120, 70, 45), alpha=0.35)
    poly([(640, 1862), (660, 1768), (760, 1722), (860, 1768), (880, 1862)], INK)
    poly([(656, 1852), (674, 1774), (760, 1736), (846, 1774), (864, 1852)], GOLD)
    ellipse(760, 1852, 104, 26, GOLD_D)
    ellipse(760, 1852, 78, 17, (146, 96, 30))
    capsule(760, 1736, 760, 1692, 26, INK)
    circle(760, 1682, 24, GOLD_D)
    # a sprung spring beside it
    pts = [(905 + i * 34, 1848 + (44 if i % 2 else -6)) for i in range(6)]
    for i in range(len(pts) - 1):
        capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 13, INK)


def render():
    background()
    window()
    bed()
    cat()
    nightstand()
    clock()


def downsample():
    out = bytearray(OUT * OUT * 3)
    for y in range(OUT):
        row0 = (2 * y) * S * 3
        row1 = (2 * y + 1) * S * 3
        for x in range(OUT):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            j = (y * OUT + x) * 3
            for c in range(3):
                out[j + c] = (buf[i0 + c] + buf[i0 + 3 + c] +
                              buf[i1 + c] + buf[i1 + 3 + c]) // 4
    return bytes(out)


def png_bytes(rgb):
    raw = bytearray()
    stride = OUT * 3
    for y in range(OUT):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    render()
    data = png_bytes(downsample())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
