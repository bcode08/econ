"""Visual concept: Adventure 1 'Opportunity Cost' (pixel art, 144x256, top-down 3/4 view, x6 -> 864x1536).
Renders: img/01_arrival.png 02_choice.png 03_playing.png 04_consequence.png characters.png and board.png
python3 build_concept.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '.claude', 'skills', 'drawing', 'lib'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pixelart import PixelArt, hexc

W, H, SC = 144, 256, 6
OUT = os.path.join(HERE, 'img'); os.makedirs(OUT, exist_ok=True)

C = dict(
    pave='#cdb994', pave_d='#b8a47e', pave_l='#dccaa6', road='#4d4853', road_d='#3f3a45', lane='#e2cf8e',
    brick='#a65a3c', brick_d='#7e402b', brick_l='#bf6c47', slate='#5d586b', slate_d='#463f54', cream='#f4ecd8',
    stone='#d9c8a6', stone_d='#b9a67f', wood='#8a5a35', wood_d='#6a4226', wood_l='#a8723f',
    glass='#8fb8c8', warm='#ffd27a', warm_d='#e8a24a', red='#c8322e', red_d='#9a2422', green='#6f9450', green_d='#587a3f',
    green_l='#8fb065', ink='#2b1d19', gold='#ffd24a', navy='#2f4f8a', night='#23264c',
)

# ----------------------------------------------------------------- sprites (8x14)
HP = {'H': '#5a3418', 'S': '#f0c090', 'W': '#f4f0e6', 'w': '#d6cfbd', 'R': '#c8322e', 'P': '#2b2b3a', 'B': '#8a5a2c',
      'b': '#6a4220', 'K': '#1c1410', 's': '#15151c'}
HERO = {
    'front': ["..HHHH..", ".HHHHHH.", ".HSSSSH.", ".SKSSKS.", ".SSSSSS.", "..SSSS..", ".WWRRWW.", "BWWRRWWB",
              "SWWRRWWS", "SWwRRwWS", ".PPPPPP.", ".PPPPPP.", ".PP..PP.", ".ss..ss."],
    'back': ["..HHHH..", ".HHHHHH.", ".HHHHHH.", ".HHHHHH.", "..HHHH..", "..SSSS..", ".WBBBBW.", "SBBBBBBS",
             "SBBbbBBS", "SWBBBBWS", ".PPPPPP.", ".PPPPPP.", ".PP..PP.", ".ss..ss."],
    'side': ["..HHHH..", ".HHHHHH.", ".HHHSSS.", ".HHSSKS.", ".HHSSSS.", "..SSSS..", "..WWRW..", ".BBWRWS.",
             ".BBWWWS.", ".BBWWWS.", "..PPPP..", "..PPPP..", "..PPP...", "..sss..."],
}


def npc(hair, shirt, trousers='#3a3a4a', skin='#e8b88a', tie=None):
    d = dict(HP); d.update(H=hair, W=shirt, w=shirt, R=tie or shirt, P=trousers, S=skin)
    return d


def sprite(p, x, y, rows, pal, flip=False, outline=C['ink'], alpha=None, clipbottom=None):
    h, w = len(rows), len(rows[0])
    cells = []
    for r, row in enumerate(rows):
        if clipbottom is not None and r >= clipbottom: break
        for c, ch in enumerate(row):
            if ch != '.': cells.append((x + (w - 1 - c if flip else c), y + r, ch))
    m = np.zeros((p.h, p.w), bool)
    for xx, yy, _ in cells:
        if 0 <= xx < p.w and 0 <= yy < p.h: m[yy, xx] = True
    if alpha is None:
        d = m.copy(); d[1:] |= m[:-1]; d[:-1] |= m[1:]; d[:, 1:] |= m[:, :-1]; d[:, :-1] |= m[:, 1:]
        p.buf[d & ~m] = hexc(outline)
    for xx, yy, ch in cells:
        if alpha is not None and not (0 <= xx < p.w and 0 <= yy < p.h and alpha > p.bayer[yy, xx]): continue
        p.put(xx, yy, pal[ch])


# ----------------------------------------------------------------- helpers
def rmask(p, x0, y0, x1, y1):
    m = np.zeros((p.h, p.w), bool); m[max(0, y0):y1, max(0, x0):x1] = True; return m


def emask(p, cx, cy, rx, ry):
    return ((p.XX - cx) / rx) ** 2 + ((p.YY - cy) / ry) ** 2 <= 1


def shade(p, mask, f, tint=(1, 1, 1)):
    p.buf[mask] *= np.array(tint, np.float32) * f


def tw(s, size=1): return len(s) * 4 * size - size


def label(p, s, x, y, c, sh=C['ink'], size=1):
    if sh: p.text(s, x + size, y + size, sh, size)
    p.text(s, x, y, c, size)


def clabel(p, s, cx, y, c, sh=C['ink'], size=1): label(p, s, cx - tw(s, size) // 2, y, c, sh, size)


def brick(p, x0, y0, x1, y1, base, mortar, light, rng):
    p.rect(x0, y0, x1, y1, base)
    for i, y in enumerate(range(y0, y1, 3)):
        p.rect(x0, y, x1, y + 1, mortar)
        for x in range(x0 + (i % 2) * 3, x1, 6): p.rect(x, y + 1, x + 1, min(y + 3, y1), mortar)
    for _ in range((x1 - x0) * (y1 - y0) // 40):
        p.put(int(rng.integers(x0, x1)), int(rng.integers(y0, y1)), light)


def paving(p, x0, y0, x1, y1, base, dark, light, rng, cell=12):
    p.rect(x0, y0, x1, y1, base)
    for y in range(y0, y1, cell):
        p.rect(x0, y, x1, y + 1, dark)
        for x in range(x0 + ((y - y0) // cell % 2) * cell // 2, x1, cell): p.rect(x, y, x + 1, min(y + cell, y1), dark)
    for _ in range((x1 - x0) * (y1 - y0) // 55):
        p.put(int(rng.integers(x0, x1)), int(rng.integers(y0, y1)), light if rng.random() < .6 else dark)


def window(p, x, y, w, h, glass, frame='#3a2a22', bars=True):
    p.rect(x, y, x + w, y + h, frame); p.rect(x + 1, y + 1, x + w - 1, y + h - 1, glass)
    if bars:
        p.rect(x + w // 2, y + 1, x + w // 2 + 1, y + h - 1, frame); p.rect(x + 1, y + h // 2, x + w - 1, y + h // 2 + 1, frame)


def tree(p, cx, cy, r=7, rng=None):
    shade(p, emask(p, cx + 3, cy + r - 1, r, r // 2 + 1), .78)
    p.rect(cx - 1, cy + 3, cx + 1, cy + r + 1, C['wood_d'])
    p.circle(cx, cy, r, C['green_d']); p.circle(cx - 1, cy - 1, r - 1.5, C['green']); p.circle(cx - 2, cy - 2, r - 4, C['green_l'])
    for dx, dy in ((2, 2), (-3, 1), (1, -3), (3, -1)): p.put(cx + dx, cy + dy, C['green_d'])


def lamp(p, x, y, lit=False):
    shade(p, emask(p, x + 3, y + 3, 3, 2), .75)
    p.rect(x, y - 6, x + 2, y + 2, '#2a2a33'); p.rect(x - 1, y - 9, x + 3, y - 6, '#3a3a45')
    if lit:
        p.rect(x - 1, y - 9, x + 3, y - 7, C['warm']); p.glow(x + 1, y - 8, 12, C['warm'], .9)


def zebra(p, x0, x1, y0, y1):
    for y in range(y0, y1, 6): p.rect(x0, y, x1, y + 3, '#e9e2d0')


def cafe(p, x, y, w, rng, lit=False):
    p.rect(x, y, x + w, y + 12, C['slate']); p.rect(x, y + 10, x + w, y + 12, C['slate_d'])
    brick(p, x, y + 12, x + w, y + 50, C['brick'], C['brick_d'], C['brick_l'], rng)
    p.rect(x + 6, y + 14, x + w - 6, y + 23, '#2f5a46'); p.rect(x + 6, y + 22, x + w - 6, y + 23, '#1d3a2e')
    clabel(p, 'CAFE', x + w // 2, y + 16, C['cream'], None)
    for i, xx in enumerate(range(x + 2, x + w - 2, 4)):            # striped awning with scalloped edge
        col = C['red'] if i % 2 == 0 else C['cream']
        p.rect(xx, y + 25, xx + 4, y + 31, col); p.put(xx + 1, y + 31, col); p.put(xx + 2, y + 31, col)
    shade(p, rmask(p, x, y + 31, x + w, y + 33), .72)
    gx1 = x + w - 17
    p.rect(x + 4, y + 33, gx1, y + 48, '#3a2a22'); p.rect(x + 5, y + 34, gx1 - 1, y + 47, C['warm'] if lit else '#e9c88a')
    p.rect(x + 5, y + 41, gx1 - 1, y + 42, C['wood_d'])
    for cx in range(x + 8, gx1 - 3, 5):
        p.rect(cx, y + 38, cx + 3, y + 41, C['wood_d']); p.rect(cx, y + 44, cx + 3, y + 47, C['wood_d'])
    p.rect(x + w - 14, y + 33, x + w - 4, y + 50, '#3a2a22'); p.rect(x + w - 13, y + 34, x + w - 5, y + 50, C['wood'])
    p.rect(x + w - 12, y + 36, x + w - 6, y + 42, C['warm'] if lit else '#e9c88a'); p.put(x + w - 7, y + 46, C['gold'])


def hall(p, x, y, w, rng):
    """returns window rects so the dusk scene can repaint them lit"""
    cx = x + w // 2
    p.rect(x, y, x + w, y + 14, C['slate']); p.rect(x, y + 12, x + w, y + 14, C['slate_d'])
    p.rect(x - 2, y + 14, x + w + 2, y + 17, C['stone_d'])
    p.rect(x, y + 17, x + w, y + 62, C['stone'])
    for yy in range(y + 17, y + 62, 4): p.rect(x, yy, x + w, yy + 1, '#cdbb97')
    wins = []
    for row in (y + 21, y + 38):
        for wx in (x + 6, x + 19, x + w - 15, x + w - 28): wins.append((wx, row, 9, 12))
    for wx, wy, ww, wh in wins:
        window(p, wx, wy, ww, wh, C['glass']); p.rect(wx - 1, wy + wh, wx + ww + 1, wy + wh + 2, C['stone_d'])
    for px_ in (x + 2, x + w - 4): p.rect(px_, y + 17, px_ + 2, y + 62, C['cream'])
    p.rect(cx - 7, y + 48, cx + 7, y + 62, '#3a2a22'); p.rect(cx - 6, y + 49, cx + 6, y + 62, C['wood'])
    p.rect(cx - 5, y + 50, cx + 5, y + 62, '#6e6a58')
    for i in range(4): p.rect(x + 14 + i * 2, y + 62 + i, x + w - 14 - i * 2, y + 63 + i, C['stone_d'] if i % 2 else C['cream'])
    p.rect(x + 12, y + 62, x + w - 12, y + 63, C['stone_d'])
    # banner
    bx = cx - 16
    p.rect(bx, y + 22, bx + 32, y + 44, C['navy']); p.rect(bx, y + 44, bx + 32, y + 46, C['gold'])
    for xx in range(bx, bx + 32, 4): p.rect(xx, y + 46, xx + 2, y + 48, C['gold'])
    p.rect(bx - 1, y + 20, bx + 33, y + 22, C['wood_d'])
    clabel(p, 'MEETUP', cx, y + 26, C['gold'], None); clabel(p, '6 PM', cx, y + 33, C['cream'], None)
    p.rect(cx - 9, y + 39, cx + 9, y + 40, C['gold'])
    return wins, (cx, y)


def hall_lit(p, wins, door):
    for wx, wy, ww, wh in wins:
        window(p, wx, wy, ww, wh, C['warm']); p.glow(wx + ww // 2, wy + wh // 2, 11, C['warm'], .45)
    cx, y = door
    p.rect(cx - 5, y + 50, cx + 5, y + 62, C['warm']); p.glow(cx, y + 58, 16, C['warm'], .7, squash=1.0)
    for i in range(3): p.rect(cx - 7 + i * 6, y + 51, cx - 6 + i * 6, y + 62, '#3a2a22')
    bx = cx - 16
    p.rect(bx, y + 22, bx + 32, y + 44, '#3f68b8'); clabel(p, 'MEETUP', cx, y + 26, C['gold'], None); clabel(p, '6 PM', cx, y + 33, C['cream'], None)
    p.rect(cx - 9, y + 39, cx + 9, y + 40, C['gold'])


def park(p, x, y, w, h, rng):
    p.rect(x, y, x + w, y + h, C['green'])
    for _ in range(w * h // 9): p.put(int(rng.integers(x, x + w)), int(rng.integers(y, y + h)), C['green_d'] if rng.random() < .55 else C['green_l'])
    p.rect(x + w // 2 - 4, y + 24, x + w // 2 + 4, y + h, C['pave'])                 # path
    for k in range(0, 8, 3): p.rect(x + w // 2 - 4 + k, y + 24, x + w // 2 - 3 + k, y + h, C['pave_d'])
    p.circle(x + w // 2, y + 22, 9, C['stone_d']); p.circle(x + w // 2, y + 22, 7.5, '#6fb6cf'); p.circle(x + w // 2, y + 22, 3, '#a9d9e8')
    p.rect(x + w // 2 - 1, y + 14, x + w // 2 + 1, y + 30, '#8cc8dc') if False else None
    p.put(x + w // 2 - 4, y + 19, '#e8f6fa'); p.put(x + w // 2 + 3, y + 25, '#e8f6fa')
    tree(p, x + 8, y + 12, 7, rng); tree(p, x + w - 9, y + 14, 7, rng); tree(p, x + 9, y + 36, 6, rng)
    p.rect(x, y + h - 4, x + w, y + h - 3, '#2f3a3a')                                    # fence
    for fx in range(x, x + w, 4):
        if not (x + w // 2 - 5 < fx < x + w // 2 + 5): p.rect(fx, y + h - 8, fx + 1, y + h - 3, '#2f3a3a')
    p.rect(x + 4, y + h - 14, x + 14, y + h - 11, C['wood'])                             # bench
    p.rect(x + 4, y + h - 11, x + 5, y + h - 9, C['wood_d']); p.rect(x + 13, y + h - 11, x + 14, y + h - 9, C['wood_d'])


def board(p, x, y, lines, c='#f4ecd8'):
    w = max(tw(s) for s in lines) + 6; h = len(lines) * 6 + 4
    shade(p, rmask(p, x + 2, y + h, x + w + 2, y + h + 2), .72)
    p.rect(x, y, x + w, y + h, C['wood_d']); p.rect(x + 1, y + 1, x + w - 1, y + h - 1, '#2a3a34')
    p.rect(x + 2, y + h, x + 4, y + h + 3, C['wood_d']); p.rect(x + w - 4, y + h, x + w - 2, y + h + 3, C['wood_d'])
    for i, s in enumerate(lines): clabel(p, s, x + w // 2, y + 3 + i * 6, c, None)
    return w, h


def hud(p, money, suns, total=3, moon=False):
    shade(p, rmask(p, 0, 0, p.w, 12), .42)
    p.circle(6, 6, 2.6, C['gold']); p.put(6, 6, '#c89a1e'); p.put(5, 5, '#fff2a8')
    p.text(f'£{money}', 12, 4, '#fff1c8')
    for i in range(total):
        cx = p.w - 7 - (total - 1 - i) * 8
        if i < suns:
            p.circle(cx, 6, 2.6, '#ffcf4a')
            for dx, dy in ((0, -4), (0, 4), (-4, 0), (4, 0)): p.put(cx + dx, 6 + dy, '#ffcf4a')
        else:
            p.circle(cx, 6, 2.6, '#4a4458'); p.put(cx - 1, 5, '#625b73')
    if moon: pass


def vignette(p, strength=.4, tint=(1, 1, 1)):
    d = np.hypot((p.XX - p.w / 2) / (p.w / 2), (p.YY - p.h / 2) / (p.h / 2))
    a = np.clip((d - .95) * 1.1, 0, 1) ** 1.5 * strength
    p.dither(np.ones((p.h, p.w), bool), '#1b1220', a)


def finish(p, name):
    path = os.path.join(OUT, name); p.save(path); print('saved', path); return path


# ================================================================= 01 arrival
def scene_arrival():
    p = PixelArt(W, H, SC, seed=11); rng = p.rng
    paving(p, 0, 0, W, H, C['pave'], C['pave_d'], C['pave_l'], rng, 14)
    # station facade
    p.poly([(50, 24), (72, 5), (94, 24)], C['slate']); p.line(50, 24, 72, 5, C['slate_d']); p.line(72, 5, 94, 24, C['slate_d'])
    p.rect(4, 12, W - 4, 26, C['slate']); p.rect(4, 24, W - 4, 26, C['slate_d'])
    brick(p, 6, 26, W - 6, 74, C['brick'], C['brick_d'], C['brick_l'], rng)
    p.circle(72, 17, 6, C['ink']); p.circle(72, 17, 5, C['cream']); p.line(72, 17, 72, 13, C['ink']); p.line(72, 17, 74, 18, C['ink'])
    for ax in (16, 104):
        p.rect(ax, 38, ax + 24, 74, '#3a2a22'); p.circle(ax + 12, 38, 12, '#3a2a22')
        p.rect(ax + 2, 38, ax + 22, 74, C['glass']); p.circle(ax + 12, 38, 10, C['glass'])
        p.rect(ax + 11, 28, ax + 13, 74, '#3a2a22'); p.rect(ax + 2, 50, ax + 22, 52, '#3a2a22')
        p.rect(ax - 2, 72, ax + 26, 75, C['stone_d'])
    p.rect(54, 30, 90, 40, C['navy']); p.rect(54, 38, 90, 40, '#1f3560'); clabel(p, 'STATION', 72, 32, C['cream'], None)
    for i, xx in enumerate(range(52, 92, 4)):
        col = C['red'] if i % 2 == 0 else C['cream']
        p.rect(xx, 40, xx + 4, 47, col); p.put(xx + 1, 47, col); p.put(xx + 2, 47, col)
    p.rect(58, 47, 86, 74, '#3a2a22'); p.rect(60, 48, 84, 74, '#e9c88a')
    for xx in (66, 72, 78): p.rect(xx, 48, xx + 1, 74, '#3a2a22')
    p.glow(72, 70, 14, C['warm'], .5)
    shade(p, rmask(p, 0, 74, W, 84), .82); p.rect(0, 74, W, 76, C['stone_d'])
    for xx in range(54, 90, 6): p.rect(xx, 76, xx + 3, 80, C['stone'])
    # plaza props
    for tx in (28, 116): tree(p, tx, 98, 8, rng)
    lamp(p, 46, 112); lamp(p, 98, 112)
    shade(p, emask(p, 74, 132, 13, 4), .78)
    p.rect(62, 118, 86, 124, C['wood']); p.rect(62, 118, 86, 120, C['wood_l']); p.rect(63, 124, 65, 128, C['wood_d']); p.rect(83, 124, 85, 128, C['wood_d'])
    shade(p, rmask(p, 12, 134, 30, 138), .75)                                            # phone box
    p.rect(10, 120, 22, 134, C['red_d']); p.rect(10, 120, 22, 123, C['red']); p.rect(12, 125, 20, 133, C['glass']); p.rect(15, 125, 16, 133, C['red_d'])
    p.rect(10, 134, 22, 136, '#7a1b19')
    for bx, by, f in ((100, 134, 0), (106, 139, 1), (35, 120, 0)):                         # pigeons
        p.rect(bx, by, bx + 4, by + 2, '#8d8d99'); p.put(bx + (3 if not f else 0), by - 1, '#6f6f7a'); p.put(bx + (4 if not f else -1), by, '#e0a03a')
    # road
    p.rect(0, 156, W, 160, C['pave_l']); p.rect(0, 160, W, 202, C['road']); p.rect(0, 160, W, 162, C['road_d']); p.rect(0, 198, W, 202, C['road_d'])
    for xx in range(0, W, 16): p.rect(xx, 180, xx + 8, 182, C['lane'])
    zebra(p, 52, 92, 162, 198)
    # red bus
    shade(p, rmask(p, 100, 190, 156, 194), .7)
    p.rect(98, 164, 150, 190, C['red_d']); p.rect(98, 164, 150, 188, C['red']); p.rect(98, 164, 150, 166, '#e24a44')
    for wx in range(102, 148, 8):
        p.rect(wx, 168, wx + 6, 174, C['glass']); p.rect(wx, 177, wx + 6, 183, C['glass'])
    p.rect(98, 175, 150, 176, C['red_d'])
    p.rect(140, 176, 150, 188, '#f2d58a'); p.rect(98, 186, 150, 188, '#7a1b19')
    for wx in (108, 138): p.circle(wx, 190, 3, '#1a1a22'); p.circle(wx, 190, 1, '#8a8a95')
    # taxi
    shade(p, rmask(p, 6, 190, 42, 193), .7)
    p.rect(6, 176, 40, 190, '#1a1a22'); p.rect(10, 172, 32, 178, '#1a1a22'); p.rect(12, 173, 30, 177, C['glass']); p.rect(18, 169, 24, 172, C['gold'])
    p.rect(6, 183, 40, 185, '#2c2c36'); p.put(8, 180, C['warm']); p.put(38, 180, '#ff6b5f')
    for wx in (13, 33): p.circle(wx, 190, 3, '#0f0f14'); p.circle(wx, 190, 1, '#8a8a95')
    # hero (back view, looking toward the city) + shadow
    shade(p, emask(p, 76, 234, 9, 3), .68)
    sprite(p, 68, 220, HERO['back'], HP)
    shade(p, np.ones((H, W), bool), 1, (1.04, .98, .88)); vignette(p, .3)
    shade(p, rmask(p, 0, 238, W, H), .6)
    clabel(p, 'DAY 1', 72, 242, C['cream']); clabel(p, 'LONDON', 72, 249, C['warm'])
    hud(p, 20, 3)
    return finish(p, '01_arrival.png')


# ================================================================= 02 choice
def scene_choice():
    p = PixelArt(W, H, SC, seed=12); rng = p.rng
    paving(p, 0, 0, W, H, C['pave'], C['pave_d'], C['pave_l'], rng, 14)
    hall(p, 30, 6, 84, rng)
    cafe(p, 2, 84, 52, rng)
    park(p, 92, 84, 50, 50, rng)
    # street between buildings: cobbles
    paving(p, 56, 72, 90, 168, '#bfa985', C['pave_d'], C['pave_l'], rng, 6)
    # road
    p.rect(0, 166, W, 170, C['pave_l']); p.rect(0, 170, W, 200, C['road']); p.rect(0, 170, W, 172, C['road_d']); p.rect(0, 198, W, 200, C['road_d'])
    for xx in range(0, W, 16): p.rect(xx, 186, xx + 8, 188, C['lane'])
    zebra(p, 56, 90, 172, 198)
    # diegetic hints: chalkboard in front of cafe, queue at the hall, signs at the park gate
    board(p, 6, 142, ['HELP', 'WANTED', '£30'])
    board(p, 106, 140, ['FREE', 'CONCERT'])
    for i, (hr, sh_) in enumerate((('#2a2a2a', '#6a8fb5'), ('#a0522d', '#9a6ab5'), ('#d8b25a', '#4a8f6a'))):
        sprite(p, 48 + i * 10, 76, HERO['front'], npc(hr, sh_), clipbottom=14) if False else None
    for i, (hr, sh_) in enumerate((('#2a2a2a', '#6a8fb5'), ('#a0522d', '#9a6ab5'), ('#d8b25a', '#4a8f6a'))):
        sprite(p, [38, 78 + 0, 98][i] if False else [34, 100, 90][i], 72 + (0 if i < 2 else 4), HERO['front'], npc(hr, sh_, tie='#222a44'))
    lamp(p, 54, 160); lamp(p, 92, 160)
    # dotted guide trails from hero to the three options
    for (tx, ty) in ((28, 140), (72, 124), (118, 134)):
        n = 30
        for k in range(n):
            t = k / n; x = int(72 + (tx - 72) * t); y = int(222 + (ty - 222) * t) if tx != 72 else int(222 + (ty - 222) * t)
            if k % 3 == 0 and 14 < y < 216: p.rect(x, y, x + 2, y + 2, '#2b1d19'); p.rect(x, y, x + 1, y + 1, '#ff9a3c')
    shade(p, emask(p, 76, 236, 9, 3), .68)
    sprite(p, 68, 222, HERO['back'], HP)
    shade(p, np.ones((H, W), bool), 1, (1.04, .98, .9)); vignette(p, .3)
    hud(p, 12, 3)
    shade(p, rmask(p, 0, 240, W, H), .6)
    clabel(p, 'ONE EVENING.', 72, 244, C['cream']); clabel(p, 'ONE CHOICE.', 72, 250, C['warm'])
    return finish(p, '02_choice.png')


# ================================================================= 03 playing (cafe interior)
def chair(p, x, y): p.rect(x, y, x + 5, y + 5, C['wood_d']); p.rect(x + 1, y + 1, x + 4, y + 4, C['wood_l'])


def table(p, cx, cy, r=8):
    shade(p, emask(p, cx + 2, cy + 3, r, r - 2), .7)
    p.circle(cx, cy, r, C['wood_d']); p.circle(cx, cy, r - 1, C['cream']); p.circle(cx, cy, r - 3, '#e8dcc0')
    p.rect(cx - 2, cy - 1, cx + 1, cy + 2, '#fffaf0'); p.rect(cx - 1, cy - 1, cx, cy, '#7a4a2a')


def bubble(p, x, y, s):
    w = tw(s) + 6
    p.rect(x, y, x + w, y + 9, C['ink']); p.rect(x + 1, y + 1, x + w - 1, y + 8, '#fffaf0')
    p.put(x + 4, y + 9, C['ink']); p.put(x + 5, y + 9, '#fffaf0'); p.put(x + 5, y + 10, C['ink'])
    p.text(s, x + 3, y + 2, C['ink'])


def scene_playing():
    p = PixelArt(W, H, SC, seed=13); rng = p.rng
    # floor planks
    for y in range(0, H, 6):
        base = '#c28a55' if (y // 6) % 2 == 0 else '#b97f4b'
        p.rect(0, y, W, y + 6, base); p.rect(0, y, W, y + 1, '#9a6a3d')
        for x in range(((y // 6) * 23) % 40, W, 40): p.rect(x, y, x + 1, y + 6, '#9a6a3d')
    # back wall
    p.rect(0, 0, W, 38, '#e6d3a8'); p.rect(0, 26, W, 38, '#b86b4a')
    for yy in range(26, 38, 3): p.rect(0, yy, W, yy + 1, '#a05c3e')
    p.rect(0, 24, W, 26, C['wood_d'])
    for sy in (9, 18):                                                              # shelves with cups
        p.rect(4, sy + 3, 52, sy + 5, C['wood_d'])
        for cx, col in zip(range(6, 50, 6), ('#f4ecd8', '#c8322e', '#f4ecd8', '#4a8f6a', '#f4ecd8', '#c8a24a', '#f4ecd8', '#c8322e')):
            p.rect(cx, sy, cx + 4, sy + 3, col); p.put(cx + 4, sy + 1, col)
    board(p, 66, 6, ['COFFEE', 'TEA', 'CAKE'])
    p.circle(114, 14, 7, C['ink']); p.circle(114, 14, 6, C['cream']); p.line(114, 14, 114, 9, C['ink']); p.line(114, 14, 117, 15, C['ink'])
    # counter
    shade(p, rmask(p, 0, 52, W, 57), .75)
    p.rect(0, 38, W, 54, C['wood_d']); p.rect(0, 38, W, 42, C['wood_l']); p.rect(0, 42, W, 43, '#7a4a2a')
    for xx in range(0, W, 8): p.rect(xx, 44, xx + 7, 53, C['wood']); p.rect(xx + 7, 44, xx + 8, 53, C['wood_d'])
    p.rect(14, 24, 40, 40, '#9aa3ad'); p.rect(14, 24, 40, 27, '#c4ccd4'); p.rect(14, 24, 15, 40, '#7a828c')
    p.rect(18, 31, 22, 36, '#2a2a33'); p.rect(30, 31, 34, 36, '#2a2a33'); p.put(26, 29, C['red']); p.put(28, 29, C['gold'])
    p.rect(92, 30, 128, 42, '#bfe0e6'); p.rect(92, 30, 128, 32, '#e8f6fa'); p.rect(92, 30, 93, 42, '#8fb8c8'); p.rect(127, 30, 128, 42, '#8fb8c8')
    for cx, col in zip(range(95, 125, 7), ('#d9a45a', '#8a4a2a', '#e8a8b8', '#d9a45a')):
        p.rect(cx, 35, cx + 5, 41, col); p.rect(cx, 35, cx + 5, 37, '#fff0d0')
    # tables and customers
    spots = [(28, 92, ('#2a2a2a', '#6a8fb5')), (112, 112, ('#a0522d', '#9a6ab5')), (36, 168, ('#d8b25a', '#4a8f6a'))]
    for tx, ty, _ in spots: chair(p, tx - 3, ty + 8) if False else None
    for tx, ty, (hr, sh_) in spots:
        sprite(p, tx - 4, ty - 15, HERO['front'], npc(hr, sh_, tie='#222a44'), clipbottom=10)
        table(p, tx, ty)
    chair(p, 22, 112); chair(p, 108, 132); chair(p, 76, 100)
    bubble(p, 6, 70, 'COFFEE!')
    for k, (cx, cy) in enumerate(((44, 150), (88, 90))):                              # floating coins
        p.circle(cx, cy, 1.5, C['gold']); p.put(cx, cy, '#c89a1e')
    label(p, '+£5', 42, 140, C['gold'])
    # hero carrying a tray (front view)
    shade(p, emask(p, 76, 150, 9, 3), .68)
    hx, hy = 68, 130
    sprite(p, hx, hy, HERO['front'], HP)
    p.rect(hx - 2, hy + 8, hx + 10, hy + 10, '#c9c9d4'); p.rect(hx - 2, hy + 10, hx + 10, hy + 11, '#8a8a95')
    for cx in (hx + 1, hx + 6): p.rect(cx, hy + 5, cx + 3, hy + 8, '#fffaf0'); p.put(cx + 3, hy + 6, '#fffaf0'); p.rect(cx, hy + 5, cx + 3, hy + 6, '#7a4a2a')
    p.rect(hx, hy + 8, hx + 2, hy + 10, C['skin'] if 'skin' in C else '#f0c090'); p.rect(hx + 6, hy + 8, hx + 8, hy + 10, '#f0c090')
    # window onto the street: the road not taken
    p.rect(0, 208, W, 256, '#3a2a22')
    p.rect(6, 214, W - 6, 250, '#e9c88a')
    p.rect(6, 214, W - 6, 236, C['pave']); p.rect(6, 236, W - 6, 250, C['road'])
    for xx in range(8, W - 8, 14): p.rect(xx, 243, xx + 7, 244, C['lane'])
    p.rect(26, 214, 118, 226, C['stone']); p.rect(26, 214, 118, 217, C['slate'])
    p.rect(58, 218, 86, 236, '#3a2a22'); p.rect(60, 220, 84, 236, C['warm']); p.glow(72, 232, 20, C['warm'], .7)
    p.rect(30, 218, 52, 232, C['navy']); clabel(p, 'MEETUP', 41, 220, C['gold'], None); clabel(p, '6 PM', 41, 226, C['cream'], None)
    for i, (px_, hr, sh_) in enumerate(((34, '#2a2a2a', '#6a8fb5'), (46, '#a0522d', '#9a6ab5'), (92, '#d8b25a', '#4a8f6a'), (104, '#222222', '#c8322e'))):
        sprite(p, px_, 232 if i % 2 == 0 else 230, HERO['front'], npc(hr, sh_, tie='#222a44'), outline='#3a2a22')
    for xx in (6, 70, W - 8): p.rect(xx, 214, xx + 2, 250, '#3a2a22')
    p.rect(6, 214, W - 6, 216, '#3a2a22'); p.rect(6, 248, W - 6, 250, '#3a2a22')
    for k in range(5): p.line(14 + k * 24, 216, 30 + k * 24, 248, '#fff4d0') if False else None
    p.dither(rmask(p, 8, 216, W - 8, 248), '#fff4d0', np.clip(0.07 * np.sin((p.XX + p.YY) / 6.0) + .04, 0, 1))
    p.rect(0, 250, W, 256, C['wood_d']); p.rect(0, 250, W, 252, C['wood_l'])
    vignette(p, .3)
    hud(p, 17, 2)
    clabel(p, 'SHIFT: 3 HOURS', 72, 196, C['cream'])
    return finish(p, '03_playing.png')


# ================================================================= 04 consequence (dusk + notebook)
def scene_consequence():
    p = PixelArt(W, H, SC, seed=14); rng = p.rng
    paving(p, 0, 0, W, H, C['pave'], C['pave_d'], C['pave_l'], rng, 14)
    wins, door = hall(p, 30, 4, 84, rng)
    p.rect(0, 74, W, 106, C['pave_l']); paving(p, 0, 74, W, 106, C['pave'], C['pave_d'], C['pave_l'], rng, 14)
    tree(p, 14, 86, 8, rng); tree(p, 130, 86, 8, rng)
    p.rect(0, 106, W, 110, C['pave_l']); p.rect(0, 110, W, 136, C['road']); p.rect(0, 110, W, 112, C['road_d']); p.rect(0, 134, W, 136, C['road_d'])
    for xx in range(0, W, 16): p.rect(xx, 122, xx + 8, 124, C['lane'])
    zebra(p, 56, 90, 112, 134)
    p.rect(0, 136, W, 172, C['pave'])
    for xx in range(0, W, 14): p.rect(xx, 136, xx + 1, 172, C['pave_d'])
    lamp(p, 30, 150); lamp(p, 112, 150)
    # people leaving the meetup (silhouettes) + ghost of the choice not taken
    for px_, hr, sh_ in ((44, '#2a2a2a', '#6a8fb5'), (96, '#a0522d', '#9a6ab5'), (104, '#d8b25a', '#4a8f6a')):
        sprite(p, px_, 76, HERO['front'], npc(hr, sh_, tie='#222a44'))
    # DUSK: tint everything, then switch the lights on
    shade(p, np.ones((H, W), bool), .7, (.8, .82, 1.1))
    hall_lit(p, wins, door)
    for lx, ly in ((30, 150), (112, 150)): lamp(p, lx, ly, lit=True)
    # ghost: the other you walking into the meetup
    sprite(p, door[0] - 4, door[1] + 46, HERO['back'], {k: '#9fc6ff' for k in HP}, alpha=.75)
    # the hero, tired and richer
    shade(p, emask(p, 76, 164, 9, 3), .6)
    sprite(p, 68, 150, HERO['back'], HP)
    p.glow(72, 148, 12, C['warm'], .5)
    p.circle(88, 150, 1.5, C['gold']); p.circle(91, 153, 1.5, C['gold']); p.circle(86, 154, 1.5, C['gold'])
    label(p, '+£30', 94, 146, C['gold'])
    hud(p, 42, 0)
    # notebook page
    py = 176
    p.rect(0, py - 3, W, H, '#3a2a22')
    p.rect(4, py, W - 4, H - 4, '#6a4a2a'); p.rect(6, py + 2, W - 6, H - 6, '#efe0b4')
    for yy in range(py + 14, H - 8, 6): p.rect(8, yy, W - 8, yy + 1, '#d8c690')
    p.rect(16, py + 2, 17, H - 6, '#e08a8a')
    for ry in range(py + 8, H - 8, 22): p.circle(10, ry, 1.5, '#6a4a2a')
    label(p, 'NOTEBOOK', 22, py + 6, C['red_d'], None)
    p.rect(22, py + 13, 22 + tw('NOTEBOOK'), py + 14, C['red_d'])
    clabel(p, 'OPPORTUNITY COST', 80, py + 19, C['ink'], None, 1)
    p.rect(80 - tw('OPPORTUNITY COST') // 2, py + 25, 80 + tw('OPPORTUNITY COST') // 2, py + 26, C['red'])
    for i, s in enumerate(('THE VALUE OF THE BEST', 'OPTION YOU GAVE UP.')): label(p, s, 22, py + 31 + i * 6, '#3a2a22', None)
    # little diagram: coin  vs  ghost
    p.circle(28, py + 52, 4, C['gold']); p.circle(28, py + 52, 2.5, '#e8b030'); p.text('+£30', 35, py + 50, '#3a2a22')
    p.text('VS', 62, py + 50, '#8a6a3a')
    p.rect(80, py + 46, 100, py + 58, C['navy']); p.text('MEET', 82, py + 48, C['gold']); p.text('UP', 86, py + 53, C['gold'])
    p.text('?', 105, py + 50, C['red'])
    p.text('YOU GAVE UP: THE MEETUP', 22, py + 65, C['red_d'])
    return finish(p, '04_consequence.png')


# ================================================================= characters + palette
def characters():
    w, h = 112, 64
    p = PixelArt(w, h, 10, seed=1, bg='#2a2236')
    paving(p, 0, 0, w, h, '#d3c09b', '#bfa981', '#e0cfae', p.rng, 8)
    p.rect(0, 0, w, 9, '#2a2236'); clabel(p, 'HERO', 56, 2, C['cream'], None)
    for i, k in enumerate(('front', 'side', 'back')):
        shade(p, emask(p, 22 + i * 34 + 4, 33, 7, 2), .7)
        sprite(p, 22 + i * 34 - 4 + 4 - 4, 22 - 6, HERO[k], HP)
    names = [('HAIR', 'H'), ('SKIN', 'S'), ('TOP', 'W'), ('TIE', 'R'), ('PANT', 'P'), ('PACK', 'B')]
    for i, (n, key) in enumerate(names):
        x = 6 + i * 17
        p.rect(x, 46, x + 10, 54, HP[key]); p.rect(x, 54, x + 10, 55, C['ink'])
        p.text(n[:4], x, 57, C['ink'])
    return finish(p, 'characters.png')


# ================================================================= board (contact sheet)
def board_sheet(paths):
    ims = [Image.open(x).convert('RGB') for x in paths]
    tw_, th_ = 432, 768
    pad, top, bot = 28, 120, 90
    BW = pad + len(ims) * (tw_ + pad); BH = top + th_ + bot
    sheet = Image.new('RGB', (BW, BH), '#1c1726')
    d = ImageDraw.Draw(sheet)
    try:
        f1 = ImageFont.load_default(size=40); f2 = ImageFont.load_default(size=20); f3 = ImageFont.load_default(size=22)
    except TypeError:
        f1 = f2 = f3 = ImageFont.load_default()
    d.text((pad, 26), 'Adventure 1: OPPORTUNITY COST - visual concept (working draft)', font=f1, fill='#ffe2a8')
    d.text((pad, 78), 'Top-down 3/4 pixel art, 144x256 logical resolution, vertical mobile format', font=f2, fill='#b9a9d6')
    caps = ['1  Arrival: 20 pounds, one day', '2  The choice: job, meetup, concert',
            '3  Living the choice: the cafe shift', '4  The cost: what you gave up']
    for i, im in enumerate(ims):
        x = pad + i * (tw_ + pad)
        sheet.paste(im.resize((tw_, th_), Image.NEAREST), (x, top))
        d.rectangle((x - 2, top - 2, x + tw_ + 1, top + th_ + 1), outline='#5a4a78', width=2)
        d.text((x, top + th_ + 18), caps[i], font=f3, fill='#f4ecd8')
    p = os.path.join(OUT, 'board.png'); sheet.save(p); print('saved', p)


if __name__ == '__main__':
    paths = [scene_arrival(), scene_choice(), scene_playing(), scene_consequence()]
    characters()
    board_sheet(paths)
