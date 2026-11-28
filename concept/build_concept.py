"""Visual concept v0.2: Adventure 1 'Opportunity Cost' (pixel art, 144x256, top-down 3/4 view, x6 -> 864x1536).
Krillion-inspired look: blue / violet / pink palette, VT323 font (SIL OFL, same font family krillion.io uses).
Renders: img/01_arrival.png 02_choice.png 03_playing.png 04_consequence.png characters.png and board.png
    python3 concept/build_concept.py
"""
import os, sys, colorsys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '.claude', 'skills', 'drawing', 'lib'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pixelart as PXA
from pixelart import PixelArt, hexc

W, H, SC = 144, 256, 6
OUT = os.path.join(HERE, 'img'); os.makedirs(OUT, exist_ok=True)
FONT_PATH = os.path.join(HERE, 'fonts', 'VT323-Regular.ttf')

# ----------------------------------------------------------------- palette: warm "paper" colours are remapped to blue/violet/pink
KEEP = {'#ffd24a', '#c89a1e', '#fff2a8', '#e8b030', '#ffcf4a'}          # coins / sun pips stay gold: small warm accents
_orig_c = PXA._c
_cache = {}


def _remap(c):
    if not isinstance(c, str):                       # numpy arrays bypass the remap (used for the hero, whose colours are fixed by the brief)
        return np.asarray(c, np.float32)
    if c in _cache: return _cache[c]
    if c in KEEP: v = _orig_c(c)
    else:
        r, g, b = _orig_c(c); h, l, s = colorsys.rgb_to_hls(float(r), float(g), float(b)); deg = h * 360
        if s < .1: deg, s = 250, .2 + .1 * l
        else:
            if deg < 12 or deg >= 335: deg = 326                       # reds -> pink / magenta
            elif deg < 75: deg = 306 - (deg - 12) / 63 * 50            # oranges, browns, tans -> violet
            elif deg < 170: deg = 176 + (deg - 75) / 95 * 24           # greens -> teal
            s = min(.85, s * .9 + .1)
        w = float(np.clip((.24 - l) / .24, 0, 1)); deg = deg * (1 - w) + 245 * w   # darks -> deep navy
        rr, gg, bb = colorsys.hls_to_rgb((deg % 360) / 360, l, s)
        v = np.array([rr, gg, bb], np.float32)
    _cache[c] = v
    return v


PXA._c = _remap

C = dict(
    pave='#cdb994', pave_d='#b8a47e', pave_l='#dccaa6', road='#4d4853', road_d='#3f3a45', lane='#ff9ad0',
    brick='#a65a3c', brick_d='#7e402b', brick_l='#bf6c47', slate='#5d586b', slate_d='#463f54', cream='#f4ecd8',
    stone='#d9c8a6', stone_d='#b9a67f', wood='#8a5a35', wood_d='#6a4226', wood_l='#a8723f',
    glass='#8fb8c8', warm='#ff9fe6', warm_d='#e86fc8', red='#c8322e', red_d='#9a2422', green='#6f9450', green_d='#587a3f',
    green_l='#8fb065', ink='#1c1a44', gold='#ffd24a', navy='#2f4f8a', night='#23264c', cyan='#5fe3ff', pink='#ff7ac8',
    pale='#e4f6ff', skin_hero='#f0c090',
)
LIT = '#ffb4ec'          # glowing window / door glass (pink-white)

# ----------------------------------------------------------------- sprites (8x14); hero colours follow the brief and are NOT remapped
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


def sprite(p, x, y, rows, pal, flip=False, outline=C['ink'], alpha=None, clipbottom=None, raw=False):
    """raw=True: use the palette colours as they are (hero); otherwise they go through the blue/violet remap"""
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
        p.buf[d & ~m] = PXA._c(outline)
    for xx, yy, ch in cells:
        if alpha is not None and not (0 <= xx < p.w and 0 <= yy < p.h and alpha > p.bayer[yy, xx]): continue
        p.put(xx, yy, hexc(pal[ch]) if raw else pal[ch])


def hero(p, x, y, kind='back', **kw): sprite(p, x, y, HERO[kind], HP, raw=True, **kw)


# ----------------------------------------------------------------- helpers
def rmask(p, x0, y0, x1, y1):
    m = np.zeros((p.h, p.w), bool); m[max(0, y0):y1, max(0, x0):x1] = True; return m


def emask(p, cx, cy, rx, ry):
    return ((p.XX - cx) / rx) ** 2 + ((p.YY - cy) / ry) ** 2 <= 1


def shade(p, mask, f, tint=(1, 1, 1)):
    p.buf[mask] *= np.array(tint, np.float32) * f


# --- VT323 text: drawn as a vector overlay on the upscaled image (like krillion.io does), tracked to 7 canvas px per character
TRACK = 7
_big = ImageFont.truetype(FONT_PATH, 16 * SC)          # cap height ~ 9 canvas px
_hm = Image.new('L', (16 * SC, 16 * SC), 0); _d = ImageDraw.Draw(_hm); _d.fontmode = '1'; _d.text((0, 0), 'H', font=_big, fill=255, anchor='la')
CAP_TOP96 = int(np.argmax(np.asarray(_hm).any(axis=1)))


def tw(s): return TRACK * len(s) - 1


def vtext(p, s, x, y, colour):
    """y = top of the capital letters (canvas px)"""
    col = tuple(int(v * 255) for v in PXA._c(colour))
    if not hasattr(p, 'texts'): p.texts = []
    p.texts.append((s, x, y, col))


def draw_texts(p, img):
    d = ImageDraw.Draw(img); d.fontmode = '1'
    for s, x, y, col in getattr(p, 'texts', []):
        for i, ch in enumerate(s):
            d.text(((x + i * TRACK) * SC, y * SC - CAP_TOP96), ch, font=_big, fill=col, anchor='la')


def label(p, s, x, y, c, sh=C['ink']):
    if sh: vtext(p, s, x + 1, y + 1, sh)
    vtext(p, s, x, y, c)


def clabel(p, s, cx, y, c, sh=C['ink']): label(p, s, cx - tw(s) // 2, y, c, sh)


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
    p.rect(x + 6, y + 14, x + w - 6, y + 25, '#2f5a46'); p.rect(x + 6, y + 24, x + w - 6, y + 25, '#1d3a2e')
    clabel(p, 'CAFE', x + w // 2, y + 15, C['pale'], None)
    for i, xx in enumerate(range(x + 2, x + w - 2, 4)):            # striped awning with scalloped edge
        col = C['red'] if i % 2 == 0 else C['cream']
        p.rect(xx, y + 27, xx + 4, y + 32, col); p.put(xx + 1, y + 32, col); p.put(xx + 2, y + 32, col)
    shade(p, rmask(p, x, y + 33, x + w, y + 35), .72)
    gx1 = x + w - 17
    p.rect(x + 4, y + 34, gx1, y + 49, '#3a2a22'); p.rect(x + 5, y + 35, gx1 - 1, y + 48, LIT)
    p.rect(x + 5, y + 42, gx1 - 1, y + 43, C['wood_d'])
    for cx in range(x + 8, gx1 - 3, 5):
        p.rect(cx, y + 39, cx + 3, y + 42, C['wood_d']); p.rect(cx, y + 45, cx + 3, y + 48, C['wood_d'])
    p.rect(x + w - 14, y + 34, x + w - 4, y + 50, '#3a2a22'); p.rect(x + w - 13, y + 35, x + w - 5, y + 50, C['wood'])
    p.rect(x + w - 12, y + 37, x + w - 6, y + 43, LIT); p.put(x + w - 7, y + 46, C['gold'])


def banner(p, cx, y, lit=False):
    bx = cx - 24
    p.rect(bx - 1, y + 20, bx + 49, y + 22, C['wood_d'])
    p.rect(bx, y + 22, bx + 48, y + 37, '#3f68b8' if lit else C['navy']); p.rect(bx, y + 37, bx + 48, y + 39, C['gold'])
    for xx in range(bx, bx + 48, 4): p.rect(xx, y + 39, xx + 2, y + 41, C['gold'])
    clabel(p, 'MEETUP', cx, y + 24, C['gold'], None)


def hall(p, x, y, w, rng):
    """returns window rects so the dusk scene can repaint them lit"""
    cx = x + w // 2
    p.rect(x, y, x + w, y + 14, C['slate']); p.rect(x, y + 12, x + w, y + 14, C['slate_d'])
    p.rect(x - 2, y + 14, x + w + 2, y + 17, C['stone_d'])
    p.rect(x, y + 17, x + w, y + 62, C['stone'])
    for yy in range(y + 17, y + 62, 4): p.rect(x, yy, x + w, yy + 1, '#cdbb97')
    wins = [(wx, row, 9, 12) for row in (y + 21, y + 38) for wx in (x + 6, x + w - 15)]
    for wx, wy, ww, wh in wins:
        window(p, wx, wy, ww, wh, C['glass']); p.rect(wx - 1, wy + wh, wx + ww + 1, wy + wh + 2, C['stone_d'])
    for px_ in (x + 2, x + w - 4): p.rect(px_, y + 17, px_ + 2, y + 62, C['cream'])
    p.rect(cx - 7, y + 48, cx + 7, y + 62, '#3a2a22'); p.rect(cx - 6, y + 49, cx + 6, y + 62, C['wood'])
    p.rect(cx - 5, y + 50, cx + 5, y + 62, '#6e6a58')
    for i in range(4): p.rect(x + 14 + i * 2, y + 62 + i, x + w - 14 - i * 2, y + 63 + i, C['stone_d'] if i % 2 else C['cream'])
    p.rect(x + 12, y + 62, x + w - 12, y + 63, C['stone_d'])
    banner(p, cx, y)
    return wins, (cx, y)


def hall_lit(p, wins, door):
    for wx, wy, ww, wh in wins:
        window(p, wx, wy, ww, wh, LIT); p.glow(wx + ww // 2, wy + wh // 2, 11, C['warm'], .45)
    cx, y = door
    p.rect(cx - 5, y + 50, cx + 5, y + 62, LIT); p.glow(cx, y + 58, 16, C['warm'], .7)
    for i in range(3): p.rect(cx - 7 + i * 6, y + 51, cx - 6 + i * 6, y + 62, '#3a2a22')
    banner(p, cx, y, lit=True)


def park(p, x, y, w, h, rng):
    p.rect(x, y, x + w, y + h, C['green'])
    for _ in range(w * h // 9): p.put(int(rng.integers(x, x + w)), int(rng.integers(y, y + h)), C['green_d'] if rng.random() < .55 else C['green_l'])
    p.rect(x + w // 2 - 4, y + 24, x + w // 2 + 4, y + h, C['pave'])                 # path
    for k in range(0, 8, 3): p.rect(x + w // 2 - 4 + k, y + 24, x + w // 2 - 3 + k, y + h, C['pave_d'])
    p.circle(x + w // 2, y + 22, 9, C['stone_d']); p.circle(x + w // 2, y + 22, 7.5, '#6fb6cf'); p.circle(x + w // 2, y + 22, 3, '#a9d9e8')
    p.put(x + w // 2 - 4, y + 19, '#e8f6fa'); p.put(x + w // 2 + 3, y + 25, '#e8f6fa')
    tree(p, x + 8, y + 12, 7, rng); tree(p, x + w - 9, y + 14, 7, rng); tree(p, x + 9, y + 36, 6, rng)
    p.rect(x, y + h - 4, x + w, y + h - 3, '#2f3a3a')                                    # fence
    for fx in range(x, x + w, 4):
        if not (x + w // 2 - 5 < fx < x + w // 2 + 5): p.rect(fx, y + h - 8, fx + 1, y + h - 3, '#2f3a3a')
    p.rect(x + 4, y + h - 14, x + 14, y + h - 11, C['wood'])                             # bench
    p.rect(x + 4, y + h - 11, x + 5, y + h - 9, C['wood_d']); p.rect(x + 13, y + h - 11, x + 14, y + h - 9, C['wood_d'])


def board(p, x, y, lines, c=None):
    c = c or C['pale']
    w = max(tw(s) for s in lines) + 8; h = len(lines) * 12 + 3
    shade(p, rmask(p, x + 2, y + h, x + w + 2, y + h + 2), .72)
    p.rect(x, y, x + w, y + h, C['wood_d']); p.rect(x + 1, y + 1, x + w - 1, y + h - 1, '#1c2250')
    p.rect(x + 2, y + h, x + 4, y + h + 3, C['wood_d']); p.rect(x + w - 4, y + h, x + w - 2, y + h + 3, C['wood_d'])
    for i, s in enumerate(lines): clabel(p, s, x + w // 2, y + 3 + i * 12, c, None)
    return w, h


def hud(p, money, suns, total=3):
    shade(p, rmask(p, 0, 0, p.w, 14), .3, (.75, .85, 1.3)); p.rect(0, 14, p.w, 15, '#2a7fa0')
    p.circle(7, 7, 2.6, C['gold']); p.put(7, 7, '#c89a1e'); p.put(6, 6, '#fff2a8')
    vtext(p, f'£{money}', 13, 2, C['pale'])
    for i in range(total):
        cx = p.w - 7 - (total - 1 - i) * 8
        if i < suns:
            p.circle(cx, 7, 2.6, '#ffcf4a')
            for dx, dy in ((0, -4), (0, 4), (-4, 0), (4, 0)): p.put(cx + dx, 7 + dy, '#ffcf4a')
        else:
            p.circle(cx, 7, 2.6, '#3a3f78'); p.put(cx - 1, 6, '#5a60a0')


def vignette(p, strength=.3):
    d = np.hypot((p.XX - p.w / 2) / (p.w / 2), (p.YY - p.h / 2) / (p.h / 2))
    a = np.clip((d - .95) * 1.1, 0, 1) ** 1.5 * strength
    p.dither(np.ones((p.h, p.w), bool), '#1b1250', a)


COOL = (.92, .95, 1.08)


def finish(p, name):
    path = os.path.join(OUT, name); img = p.composite(); draw_texts(p, img); img.save(path); print('saved', path); return path


# ================================================================= 01 arrival
def scene_arrival():
    p = PixelArt(W, H, SC, seed=11); rng = p.rng
    paving(p, 0, 0, W, H, C['pave'], C['pave_d'], C['pave_l'], rng, 14)
    p.poly([(50, 24), (72, 5), (94, 24)], C['slate']); p.line(50, 24, 72, 5, C['slate_d']); p.line(72, 5, 94, 24, C['slate_d'])
    p.rect(4, 12, W - 4, 26, C['slate']); p.rect(4, 24, W - 4, 26, C['slate_d'])
    brick(p, 6, 26, W - 6, 74, C['brick'], C['brick_d'], C['brick_l'], rng)
    p.circle(72, 17, 6, C['ink']); p.circle(72, 17, 5, C['cream']); p.line(72, 17, 72, 13, C['ink']); p.line(72, 17, 74, 18, C['ink'])
    for ax in (14, 106):
        p.rect(ax, 38, ax + 24, 74, '#3a2a22'); p.circle(ax + 12, 38, 12, '#3a2a22')
        p.rect(ax + 2, 38, ax + 22, 74, C['glass']); p.circle(ax + 12, 38, 10, C['glass'])
        p.rect(ax + 11, 28, ax + 13, 74, '#3a2a22'); p.rect(ax + 2, 50, ax + 22, 52, '#3a2a22')
        p.rect(ax - 2, 72, ax + 26, 75, C['stone_d'])
    p.rect(44, 28, 100, 43, C['navy']); p.rect(44, 41, 100, 43, '#1f3560'); p.rect(44, 28, 100, 29, C['cyan'])
    clabel(p, 'STATION', 72, 31, C['pale'], None)
    for i, xx in enumerate(range(48, 96, 4)):
        col = C['red'] if i % 2 == 0 else C['cream']
        p.rect(xx, 43, xx + 4, 50, col); p.put(xx + 1, 50, col); p.put(xx + 2, 50, col)
    p.rect(58, 50, 86, 74, '#3a2a22'); p.rect(60, 51, 84, 74, LIT)
    for xx in (66, 72, 78): p.rect(xx, 51, xx + 1, 74, '#3a2a22')
    p.glow(72, 70, 14, C['warm'], .5)
    shade(p, rmask(p, 0, 74, W, 84), .82); p.rect(0, 74, W, 76, C['stone_d'])
    for xx in range(54, 90, 6): p.rect(xx, 76, xx + 3, 80, C['stone'])
    for tx in (28, 116): tree(p, tx, 98, 8, rng)
    lamp(p, 46, 112); lamp(p, 98, 112)
    shade(p, emask(p, 74, 132, 13, 4), .78)
    p.rect(62, 118, 86, 124, C['wood']); p.rect(62, 118, 86, 120, C['wood_l']); p.rect(63, 124, 65, 128, C['wood_d']); p.rect(83, 124, 85, 128, C['wood_d'])
    shade(p, rmask(p, 12, 134, 30, 138), .75)                                            # phone box
    p.rect(10, 120, 22, 134, C['red_d']); p.rect(10, 120, 22, 123, C['red']); p.rect(12, 125, 20, 133, C['glass']); p.rect(15, 125, 16, 133, C['red_d'])
    p.rect(10, 134, 22, 136, '#7a1b19')
    for bx, by, f in ((100, 134, 0), (106, 139, 1), (35, 120, 0)):                         # pigeons
        p.rect(bx, by, bx + 4, by + 2, '#8d8d99'); p.put(bx + (3 if not f else 0), by - 1, '#6f6f7a'); p.put(bx + (4 if not f else -1), by, '#ff9ad0')
    p.rect(0, 156, W, 160, C['pave_l']); p.rect(0, 160, W, 202, C['road']); p.rect(0, 160, W, 162, C['road_d']); p.rect(0, 198, W, 202, C['road_d'])
    for xx in range(0, W, 16): p.rect(xx, 180, xx + 8, 182, C['lane'])
    zebra(p, 52, 92, 162, 198)
    shade(p, rmask(p, 100, 190, 156, 194), .7)                                           # red bus
    p.rect(98, 164, 150, 190, C['red_d']); p.rect(98, 164, 150, 188, C['red']); p.rect(98, 164, 150, 166, '#e24a44')
    for wx in range(102, 148, 8):
        p.rect(wx, 168, wx + 6, 174, C['glass']); p.rect(wx, 177, wx + 6, 183, C['glass'])
    p.rect(98, 175, 150, 176, C['red_d'])
    p.rect(140, 176, 150, 188, '#ffd0f4'); p.rect(98, 186, 150, 188, '#7a1b19')
    for wx in (108, 138): p.circle(wx, 190, 3, '#1a1a22'); p.circle(wx, 190, 1, '#8a8a95')
    shade(p, rmask(p, 6, 190, 42, 193), .7)                                              # taxi
    p.rect(6, 176, 40, 190, '#1a1a22'); p.rect(10, 172, 32, 178, '#1a1a22'); p.rect(12, 173, 30, 177, C['glass']); p.rect(18, 169, 24, 172, C['gold'])
    p.rect(6, 183, 40, 185, '#2c2c36'); p.put(8, 180, C['warm']); p.put(38, 180, '#ff6b5f')
    for wx in (13, 33): p.circle(wx, 190, 3, '#0f0f14'); p.circle(wx, 190, 1, '#8a8a95')
    shade(p, emask(p, 76, 224, 9, 3), .68)
    hero(p, 68, 210, 'back')
    shade(p, np.ones((H, W), bool), 1, COOL); vignette(p, .3)
    shade(p, rmask(p, 0, 236, W, H), .45, (.8, .9, 1.3))
    clabel(p, 'DAY 1 - LONDON', 72, 241, C['pale'])
    hud(p, 20, 3)
    return finish(p, '01_arrival.png')


# ================================================================= 02 choice
def scene_choice():
    p = PixelArt(W, H, SC, seed=12); rng = p.rng
    paving(p, 0, 0, W, H, C['pave'], C['pave_d'], C['pave_l'], rng, 14)
    hall(p, 30, 6, 84, rng)
    cafe(p, 2, 84, 52, rng)
    park(p, 92, 84, 50, 50, rng)
    paving(p, 56, 72, 90, 168, '#bfa985', C['pave_d'], C['pave_l'], rng, 6)
    p.rect(0, 166, W, 170, C['pave_l']); p.rect(0, 170, W, 200, C['road']); p.rect(0, 170, W, 172, C['road_d']); p.rect(0, 198, W, 200, C['road_d'])
    for xx in range(0, W, 16): p.rect(xx, 186, xx + 8, 188, C['lane'])
    zebra(p, 56, 90, 172, 198)
    board(p, 4, 137, ['WANTED', '£30'])                  # the options are part of the world, not buttons
    board(p, 86, 137, ['FREE', 'CONCERT'])
    for px_, py_, hr, sh_ in ((34, 72, '#2a2a2a', '#6a8fb5'), (100, 72, '#a0522d', '#9a6ab5'), (90, 76, '#d8b25a', '#4a8f6a')):
        sprite(p, px_, py_, HERO['front'], npc(hr, sh_, tie='#222a44'))
    lamp(p, 56, 160); lamp(p, 82, 160)
    for (tx, ty) in ((28, 140), (72, 124), (118, 134)):                                  # dotted guide trails
        n = 30
        for k in range(n):
            t = k / n; x = int(72 + (tx - 72) * t); y = int(205 + (ty - 205) * t)
            if k % 3 == 0 and 14 < y < 204: p.rect(x, y, x + 2, y + 2, C['ink']); p.rect(x, y, x + 1, y + 1, C['pink'])
    shade(p, emask(p, 76, 222, 9, 3), .68)
    hero(p, 68, 208, 'back')
    shade(p, np.ones((H, W), bool), 1, COOL); vignette(p, .3)
    shade(p, rmask(p, 0, 229, W, H), .45, (.8, .9, 1.3))
    clabel(p, 'ONE EVENING.', 72, 233, C['pale']); clabel(p, 'ONE CHOICE.', 72, 244, C['pink'])
    hud(p, 12, 3)
    return finish(p, '02_choice.png')


# ================================================================= 03 playing (cafe interior)
def chair(p, x, y): p.rect(x, y, x + 5, y + 5, C['wood_d']); p.rect(x + 1, y + 1, x + 4, y + 4, C['wood_l'])


def table(p, cx, cy, r=8):
    shade(p, emask(p, cx + 2, cy + 3, r, r - 2), .7)
    p.circle(cx, cy, r, C['wood_d']); p.circle(cx, cy, r - 1, C['cream']); p.circle(cx, cy, r - 3, '#e8dcc0')
    p.rect(cx - 2, cy - 1, cx + 1, cy + 2, '#fffaf0'); p.rect(cx - 1, cy - 1, cx, cy, '#7a4a2a')


def bubble(p, x, y, s):
    w = tw(s) + 7
    p.rect(x, y, x + w, y + 14, C['ink']); p.rect(x + 1, y + 1, x + w - 1, y + 13, '#f4f4ff')
    p.put(x + 6, y + 14, C['ink']); p.put(x + 7, y + 14, '#f4f4ff'); p.put(x + 7, y + 15, C['ink'])
    vtext(p, s, x + 4, y + 3, C['ink'])


def scene_playing():
    p = PixelArt(W, H, SC, seed=13); rng = p.rng
    for y in range(0, H, 6):
        base = '#c28a55' if (y // 6) % 2 == 0 else '#b97f4b'
        p.rect(0, y, W, y + 6, base); p.rect(0, y, W, y + 1, '#9a6a3d')
        for x in range(((y // 6) * 23) % 40, W, 40): p.rect(x, y, x + 1, y + 6, '#9a6a3d')
    p.rect(0, 0, W, 38, '#e6d3a8'); p.rect(0, 26, W, 38, '#b86b4a')
    for yy in range(26, 38, 3): p.rect(0, yy, W, yy + 1, '#a05c3e')
    p.rect(0, 24, W, 26, C['wood_d'])
    for sy in (9, 18):                                                              # shelves with cups
        p.rect(4, sy + 3, 52, sy + 5, C['wood_d'])
        for cx, col in zip(range(6, 50, 6), ('#f4ecd8', '#c8322e', '#f4ecd8', '#4a8f6a', '#f4ecd8', '#c8a24a', '#f4ecd8', '#c8322e')):
            p.rect(cx, sy, cx + 4, sy + 3, col); p.put(cx + 4, sy + 1, col)
    board(p, 50, 19, ['COFFEE'])
    p.circle(124, 29, 6, C['ink']); p.circle(124, 29, 5, C['cream']); p.line(124, 29, 124, 25, C['ink']); p.line(124, 29, 127, 30, C['ink'])
    shade(p, rmask(p, 0, 52, W, 57), .75)
    p.rect(0, 38, W, 54, C['wood_d']); p.rect(0, 38, W, 42, C['wood_l']); p.rect(0, 42, W, 43, '#7a4a2a')
    for xx in range(0, W, 8): p.rect(xx, 44, xx + 7, 53, C['wood']); p.rect(xx + 7, 44, xx + 8, 53, C['wood_d'])
    p.rect(14, 24, 40, 40, '#9aa3ad'); p.rect(14, 24, 40, 27, '#c4ccd4'); p.rect(14, 24, 15, 40, '#7a828c')
    p.rect(18, 31, 22, 36, '#2a2a33'); p.rect(30, 31, 34, 36, '#2a2a33'); p.put(26, 29, C['red']); p.put(28, 29, C['gold'])
    p.rect(92, 31, 128, 42, '#bfe0e6'); p.rect(92, 31, 128, 33, '#e8f6fa'); p.rect(92, 31, 93, 42, '#8fb8c8'); p.rect(127, 31, 128, 42, '#8fb8c8')
    for cx, col in zip(range(95, 125, 7), ('#d9a45a', '#8a4a2a', '#e8a8b8', '#d9a45a')):
        p.rect(cx, 35, cx + 5, 41, col); p.rect(cx, 35, cx + 5, 37, '#fff0d0')
    spots = [(28, 92, ('#2a2a2a', '#6a8fb5')), (112, 112, ('#a0522d', '#9a6ab5')), (36, 168, ('#d8b25a', '#4a8f6a'))]
    for tx, ty, (hr, sh_) in spots:
        sprite(p, tx - 4, ty - 15, HERO['front'], npc(hr, sh_, tie='#222a44'), clipbottom=10)
        table(p, tx, ty)
    chair(p, 22, 112); chair(p, 108, 132); chair(p, 76, 100)
    bubble(p, 4, 58, 'COFFEE!')
    for cx, cy in ((44, 150), (88, 90)): p.circle(cx, cy, 1.5, C['gold']); p.put(cx, cy, '#c89a1e')
    label(p, '+£5', 42, 138, C['gold'])
    shade(p, emask(p, 76, 150, 9, 3), .68)                                           # hero carries a tray
    hx, hy = 68, 130
    hero(p, hx, hy, 'front')
    p.rect(hx - 2, hy + 8, hx + 10, hy + 10, '#c9c9d4'); p.rect(hx - 2, hy + 10, hx + 10, hy + 11, '#8a8a95')
    for cx in (hx + 1, hx + 6): p.rect(cx, hy + 5, cx + 3, hy + 8, '#fffaf0'); p.put(cx + 3, hy + 6, '#fffaf0'); p.rect(cx, hy + 5, cx + 3, hy + 6, '#7a4a2a')
    p.rect(hx, hy + 8, hx + 2, hy + 10, '#f0c090'); p.rect(hx + 6, hy + 8, hx + 8, hy + 10, '#f0c090')
    # the street seen through the window: the road not taken
    p.rect(0, 208, W, 256, '#3a2a22')
    p.rect(6, 214, W - 6, 250, LIT)
    p.rect(6, 214, W - 6, 236, C['pave']); p.rect(6, 236, W - 6, 250, C['road'])
    for xx in range(8, W - 8, 14): p.rect(xx, 243, xx + 7, 244, C['lane'])
    p.rect(26, 214, 118, 226, C['stone']); p.rect(26, 214, 118, 217, C['slate'])
    p.rect(58, 218, 86, 236, '#3a2a22'); p.rect(60, 220, 84, 236, LIT); p.glow(72, 232, 20, C['warm'], .7)
    p.rect(30, 218, 54, 233, C['navy']); p.rect(30, 233, 54, 234, C['gold']); clabel(p, '6PM', 42, 221, C['gold'], None)
    for i, (px_, hr, sh_) in enumerate(((34, '#2a2a2a', '#6a8fb5'), (46, '#a0522d', '#9a6ab5'), (92, '#d8b25a', '#4a8f6a'), (104, '#222222', '#c8322e'))):
        sprite(p, px_, 232 if i % 2 == 0 else 230, HERO['front'], npc(hr, sh_, tie='#222a44'), outline='#3a2a22')
    for xx in (6, 70, W - 8): p.rect(xx, 214, xx + 2, 250, '#3a2a22')
    p.rect(6, 214, W - 6, 216, '#3a2a22'); p.rect(6, 248, W - 6, 250, '#3a2a22')
    p.dither(rmask(p, 8, 216, W - 8, 248), '#fff4d0', np.clip(0.07 * np.sin((p.XX + p.YY) / 6.0) + .04, 0, 1))
    p.rect(0, 250, W, 256, C['wood_d']); p.rect(0, 250, W, 252, C['wood_l'])
    vignette(p, .3)
    clabel(p, 'SHIFT: 3 HOURS', 72, 190, C['pale'])
    hud(p, 17, 2)
    return finish(p, '03_playing.png')


# ================================================================= 04 consequence (dusk + notebook)
def scene_consequence():
    p = PixelArt(W, H, SC, seed=14); rng = p.rng
    paving(p, 0, 0, W, H, C['pave'], C['pave_d'], C['pave_l'], rng, 14)
    wins, door = hall(p, 30, 2, 84, rng)
    tree(p, 14, 80, 8, rng); tree(p, 130, 80, 8, rng)
    p.rect(0, 92, W, 96, C['pave_l']); p.rect(0, 96, W, 116, C['road']); p.rect(0, 96, W, 98, C['road_d']); p.rect(0, 114, W, 116, C['road_d'])
    for xx in range(0, W, 16): p.rect(xx, 105, xx + 8, 107, C['lane'])
    zebra(p, 56, 90, 98, 114)
    p.rect(0, 116, W, 168, C['pave'])
    for xx in range(0, W, 14): p.rect(xx, 116, xx + 1, 168, C['pave_d'])
    lamp(p, 30, 140); lamp(p, 112, 140)
    for px_, hr, sh_ in ((44, '#2a2a2a', '#6a8fb5'), (96, '#a0522d', '#9a6ab5'), (104, '#d8b25a', '#4a8f6a')):
        sprite(p, px_, 70, HERO['front'], npc(hr, sh_, tie='#222a44'))
    # DUSK: tint everything, then switch the lights on
    shade(p, np.ones((H, W), bool), .72, (.82, .85, 1.15))
    hall_lit(p, wins, door)
    for lx, ly in ((30, 140), (112, 140)): lamp(p, lx, ly, lit=True)
    sprite(p, door[0] - 4, door[1] + 44, HERO['back'], {k: '#9fc6ff' for k in HP}, alpha=.75)   # the other you walking into the meetup
    shade(p, emask(p, 76, 150, 9, 3), .6)
    p.glow(72, 144, 14, C['warm'], .35)
    hero(p, 68, 136, 'back')
    p.circle(88, 140, 1.5, C['gold']); p.circle(91, 143, 1.5, C['gold']); p.circle(86, 144, 1.5, C['gold'])
    label(p, '+£30', 94, 134, C['gold'])
    hud(p, 42, 0)
    # notebook page
    py = 166
    p.rect(0, py - 3, W, H, '#1c1a44')
    p.rect(4, py, W - 4, H - 4, '#5a4a9a'); p.rect(6, py + 2, W - 6, H - 6, '#e8e4ff')
    p.rect(16, py + 2, 17, H - 6, '#ff7ac8')
    for ry in range(py + 8, H - 8, 22): p.circle(10, ry, 1.5, '#5a4a9a')
    ink = '#2a2660'
    label(p, 'NOTEBOOK', 22, py + 5, '#7a3ac8', None)
    p.rect(22, py + 17, 22 + tw('NOTEBOOK'), py + 18, '#7a3ac8')
    clabel(p, 'OPPORTUNITY COST', 78, py + 22, '#d0309a', None)
    for i, s in enumerate(('THE VALUE OF THE', 'BEST OPTION YOU', 'GAVE UP.')): label(p, s, 22, py + 37 + i * 11, ink, None)
    label(p, 'COST: THE MEETUP', 22, py + 72, '#d0309a', None)
    return finish(p, '04_consequence.png')


# ================================================================= characters
def characters():
    w, h = 112, 64
    p = PixelArt(w, h, 10, seed=1, bg='#2a2236')
    paving(p, 0, 0, w, h, '#d3c09b', '#bfa981', '#e0cfae', p.rng, 8)
    p.rect(0, 0, w, 14, '#1c1a44'); p.rect(0, 14, w, 15, '#2a7fa0'); clabel(p, 'HERO', 56, 2, C['pale'], None)
    for i, k in enumerate(('front', 'side', 'back')):
        shade(p, emask(p, 22 + i * 34 + 4, 38, 7, 2), .7)
        hero(p, 22 + i * 34, 24, k)
    for i, key in enumerate('HSWRPB'):
        x = 6 + i * 17
        p.rect(x, 46, x + 10, 54, hexc(HP[key])); p.rect(x, 54, x + 10, 55, hexc(C['ink'] if False else '#1c1a44'))
    return finish(p, 'characters.png')


# ================================================================= board (contact sheet, krillion-like)
def _spaced(d, xy, s, font, fill, track):
    x, y = xy
    for ch in s:
        d.text((x, y), ch, font=font, fill=fill); x += font.getlength(ch) + track
    return x


def _spaced_w(s, font, track): return sum(font.getlength(c) + track for c in s) - track


def board_sheet(paths):
    ims = [Image.open(x).convert('RGB') for x in paths]
    tw_, th_ = 432, 768
    pad, top, bot = 36, 250, 110
    BW = pad + len(ims) * (tw_ + pad); BH = top + th_ + bot
    arr = np.zeros((BH, BW, 3), np.float32)
    stops = [(0, (160, 205, 245)), (.18, (92, 128, 205)), (.34, (20, 32, 80)), (1, (9, 14, 42))]
    ys = np.linspace(0, 1, BH)
    for ch in range(3): arr[:, :, ch] = np.interp(ys, [s[0] for s in stops], [s[1][ch] for s in stops])[:, None]
    sheet = Image.fromarray(arr.astype(np.uint8)); d = ImageDraw.Draw(sheet)
    ft = ImageFont.truetype(FONT_PATH, 104); fs = ImageFont.truetype(FONT_PATH, 34); fc = ImageFont.truetype(FONT_PATH, 30)
    title = 'OPPORTUNITY COST'; tr = 14
    tx = (BW - _spaced_w(title, ft, tr)) / 2
    _spaced(d, (tx - 4, 34), title, ft, '#ff5fb8', tr); _spaced(d, (tx + 4, 34), title, ft, '#4fd8ff', tr); _spaced(d, (tx, 34), title, ft, '#f2f8ff', tr)
    sub = 'ADVENTURE 01  -  VISUAL CONCEPT  -  WORKING DRAFT'
    _spaced(d, ((BW - _spaced_w(sub, fs, 9)) / 2, 150), sub, fs, '#2a5f8f', 9)
    sub2 = '144x256 PIXEL ART  -  TOP-DOWN 3/4  -  VT323'
    _spaced(d, ((BW - _spaced_w(sub2, fc, 7)) / 2, 196), sub2, fc, '#e0f0ff', 7)
    caps = ['1  ARRIVAL', '2  THE CHOICE', '3  LIVING THE CHOICE', '4  THE COST']
    for i, im in enumerate(ims):
        x = pad + i * (tw_ + pad)
        d.rectangle((x - 6, top - 6, x + tw_ + 5, top + th_ + 5), fill='#0c1840', outline='#4fd8ff', width=3)
        sheet.paste(im.resize((tw_, th_), Image.NEAREST), (x, top))
        _spaced(d, (x, top + th_ + 24), caps[i], fc, '#c9a8ff' if i % 2 else '#7fe6ff', 8)
    p = os.path.join(OUT, 'board.png'); sheet.save(p); print('saved', p)


if __name__ == '__main__':
    paths = [scene_arrival(), scene_choice(), scene_playing(), scene_consequence()]
    characters()
    board_sheet(paths)
