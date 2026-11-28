"""Visual concept v0.3: Adventure 1 'Opportunity Cost'. Minimal, flat, krillion.io-like.
Palette: MacBook Air 'Sky Blue' (silver blue) + deep navy + one pink accent. Font: VT323 (SIL OFL), wide-tracked.
Canvas 108x192 (9:16), x8 -> 864x1536. Three screens: choose, shift, cost.
    python3 concept/build_concept.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '.claude', 'skills', 'drawing', 'lib'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pixelart as PXA
from pixelart import PixelArt, hexc

W, H, SC = 108, 192, 8
OUT = os.path.join(HERE, 'img'); os.makedirs(OUT, exist_ok=True)
FONT_PATH = os.path.join(HERE, 'fonts', 'VT323-Regular.ttf')

# ----------------------------------------------------------------- palette
SKY, SKY2, SILVER = '#d3e3f1', '#c0d5e8', '#a9c4dc'            # MacBook Air Sky Blue family
PALE = '#eaf3fa'
NAVY, NAVY2, NAVY3 = '#10243d', '#1b3a5e', '#2c4f7a'
CYAN, PINK, GOLD = '#7fe0ff', '#ff6b9d', '#ffd24a'

# ----------------------------------------------------------------- hero (colours fixed by the brief), 8x14
HP = {'H': '#5a3418', 'S': '#f0c090', 'W': '#f4f0e6', 'w': '#d6cfbd', 'R': '#d8324e', 'P': '#2b2b3a', 'B': '#8a5a2c',
      'b': '#6a4220', 'K': '#1c1410', 's': '#15151c'}
HERO = {
    'front': ["..HHHH..", ".HHHHHH.", ".HSSSSH.", ".SKSSKS.", ".SSSSSS.", "..SSSS..", ".WWRRWW.", "BWWRRWWB",
              "SWWRRWWS", "SWwRRwWS", ".PPPPPP.", ".PPPPPP.", ".PP..PP.", ".ss..ss."],
    'back': ["..HHHH..", ".HHHHHH.", ".HHHHHH.", ".HHHHHH.", "..HHHH..", "..SSSS..", ".WBBBBW.", "SBBBBBBS",
             "SBBbbBBS", "SWBBBBWS", ".PPPPPP.", ".PPPPPP.", ".PP..PP.", ".ss..ss."],
    'side': ["..HHHH..", ".HHHHHH.", ".HHHSSS.", ".HHSSKS.", ".HHSSSS.", "..SSSS..", "..WWRW..", ".BBWRWS.",
             ".BBWWWS.", ".BBWWWS.", "..PPPP..", "..PPPP..", "..PPP...", "..sss..."],
}


def hero(p, x, y, kind='back', outline=NAVY, alpha=None):
    rows = HERO[kind]
    cells = [(x + c, y + r, ch) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch != '.']
    m = np.zeros((p.h, p.w), bool)
    for xx, yy, _ in cells: m[yy, xx] = True
    d = m.copy(); d[1:] |= m[:-1]; d[:-1] |= m[1:]; d[:, 1:] |= m[:, :-1]; d[:, :-1] |= m[:, 1:]
    p.buf[d & ~m] = hexc(outline)
    for xx, yy, ch in cells: p.put(xx, yy, hexc(HP[ch]))


def person(p, x, y, shirt=NAVY3):
    """a minimal bystander: head + body in two flat colours"""
    p.rect(x + 1, y, x + 5, y + 4, NAVY2); p.rect(x, y + 4, x + 6, y + 10, shirt)


# ----------------------------------------------------------------- text: VT323 vector overlay, wide tracking like krillion.io
ADV = .4


def vtext(p, s, x, y, colour, px=40, track=.3):
    """x,y in canvas units (y = top of capitals); px = font size in output pixels"""
    if not hasattr(p, 'texts'): p.texts = []
    p.texts.append((s, x, y, hexc(colour) if isinstance(colour, str) else colour, px, track))


def tw(s, px=40, track=.3): return (len(s) * (ADV + track) - track) * px / SC


def ctext(p, s, cx, y, colour, px=40, track=.3): vtext(p, s, cx - tw(s, px, track) / 2, y, colour, px, track)


_fonts = {}


def _font(px):
    if px not in _fonts:
        f = ImageFont.truetype(FONT_PATH, px)
        m = Image.new('L', (px * 2, px * 2), 0); d = ImageDraw.Draw(m); d.text((0, 0), 'H', font=f, fill=255, anchor='la')
        _fonts[px] = (f, int(np.argmax(np.asarray(m).any(axis=1))))
    return _fonts[px]


def draw_texts(p, img):
    d = ImageDraw.Draw(img)
    for s, x, y, col, px, track in getattr(p, 'texts', []):
        d.fontmode = '1' if px >= 44 else 'L'          # crisp pixels for big text, smooth for tiny labels (M stays readable)
        f, cap = _font(px); col = tuple(int(v * 255) for v in col)
        for i, ch in enumerate(s): d.text((x * SC + i * (ADV + track) * px, y * SC - cap), ch, font=f, fill=col, anchor='la')


def finish(p, name, scan=True):
    img = p.composite()
    if scan:                                   # faint scanlines, as on krillion.io
        a = np.asarray(img).astype(np.float32); a[::3] *= .975; img = Image.fromarray(a.astype(np.uint8))
    draw_texts(p, img)
    path = os.path.join(OUT, name); img.save(path); print('saved', path); return path


# ----------------------------------------------------------------- UI pieces
def notched(p, x0, y0, x1, y1, col=NAVY):
    p.rect(x0 + 1, y0, x1 - 1, y1, col); p.rect(x0, y0 + 1, x1, y1 - 1, col)


def hud(p, money, left, total=3):
    notched(p, 4, 4, 40, 22); notched(p, 68, 4, 104, 22)
    vtext(p, 'MONEY', 8, 6, '#8fb0d0', 26, .4); vtext(p, f'£{money}', 8, 12, CYAN, 52, .1)
    vtext(p, 'TIME', 72, 6, '#8fb0d0', 26, .4)
    for i in range(total):
        x = 72 + i * 9
        p.rect(x, 13, x + 7, 19, PINK if i < left else NAVY3)


def button(p, x0, y0, x1, y1, text, colour=PINK):
    p.rect(x0, y0, x1, y1, colour); p.rect(x0 + 1, y1 - (y1 - y0) + 1, x1 - 1, y1 - 1, NAVY)
    ctext(p, text, (x0 + x1) / 2 - 2, (y0 + y1) / 2 - 2.5, PALE, 44, .4)
    cx, cy = int((x1 + x0) / 2 + tw(text, 44, .4) / 2 + 4), int((y0 + y1) / 2 - 1)
    for k in range(4): p.rect(cx - 3 + k, cy + k, cx + 4 - k, cy + k + 1, PALE)


def building(p, x0, y0, x1, y1, title, sub, subcol, door=True):
    p.rect(x0, y0, x1, y1, NAVY); p.rect(x0, y0, x1, y0 + 2, NAVY3)
    if door:
        cx = (x0 + x1) // 2; p.rect(cx - 2, y1 - 5, cx + 3, y1, PINK)
    ctext(p, title, (x0 + x1) / 2, y0 + 5, CYAN, 44, .25)
    ctext(p, sub, (x0 + x1) / 2, y1 + 3, subcol, 40, .25)


# ================================================================= 1  CHOOSE
def scene_choose():
    p = PixelArt(W, H, SC, seed=1, bg=SKY)
    p.rect(0, 0, W, 150, SKY); p.rect(0, 60, W, 150, SKY2)
    # paths (lighter ground)
    p.rect(50, 56, 58, 150, PALE); p.rect(22, 98, 86, 106, PALE); p.rect(20, 76, 28, 106, PALE) if False else None
    p.rect(20, 80, 24, 106, PALE); p.rect(84, 80, 88, 106, PALE)
    building(p, 30, 28, 78, 52, 'MEETUP', '6 PM', PINK)
    building(p, 6, 64, 40, 84, 'CAFE', '+£30', PINK)
    building(p, 68, 64, 102, 84, 'CONCERT', 'FREE', PINK)
    hero(p, 50, 118, 'back')
    # bottom panel
    p.rect(0, 152, W, H, NAVY); p.rect(0, 152, W, 153, NAVY3)
    ctext(p, 'NEW IN LONDON.', 54, 160, PALE, 52, .3)
    ctext(p, 'ONE EVENING. PICK ONE.', 54, 171, PINK, 40, .3)
    hud(p, 12, 3)
    return finish(p, '01_choose.png')


# ================================================================= 2  SHIFT
def scene_shift():
    p = PixelArt(W, H, SC, seed=2, bg=SKY)
    p.rect(0, 0, W, 150, SKY)
    p.rect(0, 26, W, 38, NAVY); p.rect(0, 26, W, 28, NAVY3)               # counter
    for x in (14, 24, 34): p.rect(x, 30, x + 4, 35, PALE)                  # cups
    for cx, cy in ((26, 82), (80, 104)):                                   # tables
        p.circle(cx, cy, 8, PALE); p.circle(cx, cy, 6, '#ffffff')
    person(p, 23, 62); person(p, 77, 84, NAVY2)
    hero(p, 50, 72, 'front')
    p.rect(48, 82, 62, 84, PALE); p.rect(51, 79, 54, 82, '#ffffff'); p.rect(56, 79, 59, 82, '#ffffff')
    vtext(p, '+£5', 62, 62, PINK, 48, .2)
    # the window: what you are missing
    p.rect(0, 118, W, 150, NAVY); p.rect(0, 118, W, 119, NAVY3)
    p.rect(8, 124, 100, 144, NAVY2); p.rect(46, 128, 62, 144, PINK)
    ctext(p, 'MEETUP', 27, 130, CYAN, 40, .25)
    for x in (70, 78, 86): p.rect(x, 134, x + 4, 144, NAVY3)
    p.rect(0, 152, W, H, NAVY); p.rect(0, 152, W, 153, NAVY3)
    ctext(p, 'YOU WORK.', 54, 160, PALE, 52, .3)
    ctext(p, 'THE MEETUP WAITS.', 54, 171, PINK, 40, .3)
    hud(p, 17, 2)
    return finish(p, '02_shift.png')


# ================================================================= 3  COST
def scene_cost():
    p = PixelArt(W, H, SC, seed=3, bg=NAVY)
    for y in range(0, H, 1):                                                # deep gradient like the krillion sea
        t = y / H; c = np.array(hexc(NAVY2)) * (1 - t) + np.array(hexc('#0a1a2e')) * t
        p.rect(0, y, W, y + 1, c)
    hud(p, 42, 0)
    ctext(p, 'OPPORTUNITY', 54, 34, PALE, 80, .25)
    ctext(p, 'COST', 54, 48, PINK, 80, .25)
    # two outcomes
    p.rect(8, 76, 50, 77, NAVY3); p.rect(58, 76, 100, 77, NAVY3)
    ctext(p, 'YOU GOT', 29, 80, '#8fb0d0', 32, .35); ctext(p, '+£30', 29, 88, CYAN, 60, .15)
    ctext(p, 'YOU GAVE UP', 79, 80, '#8fb0d0', 32, .3); ctext(p, 'MEETUP', 79, 88, PINK, 52, .2)
    p.circle(29, 108, 5, GOLD); p.circle(29, 108, 3, '#e8b030')
    p.rect(70, 102, 88, 114, NAVY3); p.rect(77, 107, 82, 114, PINK)
    # the one-line explanation
    ctext(p, 'OPPORTUNITY COST IS', 54, 126, '#8fb0d0', 32, .3)
    ctext(p, 'WHAT YOU GIVE UP', 54, 136, PALE, 52, .2)
    ctext(p, 'WHEN YOU CHOOSE.', 54, 146, PALE, 52, .2)
    button(p, 22, 166, 86, 182, 'CONTINUE')
    return finish(p, '03_cost.png', scan=False)


# ================================================================= characters
def characters():
    w, h = 72, 40
    p = PixelArt(w, h, 12, seed=1, bg=SKY)
    for i, k in enumerate(('front', 'side', 'back')): hero(p, 12 + i * 20, 12, k)
    for i, key in enumerate('HSWRPB'): p.rect(6 + i * 11, 32, 14 + i * 11, 36, hexc(HP[key]))
    return finish(p, 'characters.png', scan=False)


# ================================================================= board
def _spaced(d, xy, s, font, fill, track):
    x, y = xy
    for ch in s:
        d.text((x, y), ch, font=font, fill=fill); x += font.getlength(ch) + track
    return x


def _sw(s, font, track): return sum(font.getlength(c) + track for c in s) - track


def board_sheet(paths):
    ims = [Image.open(x).convert('RGB') for x in paths]
    tw_, th_ = 432, 768
    pad, top, bot = 48, 230, 100
    BW = pad + len(ims) * (tw_ + pad); BH = top + th_ + bot
    arr = np.zeros((BH, BW, 3), np.float32)
    top_c, bot_c = np.array(hexc(SKY)) * 255, np.array(hexc(SILVER)) * 255
    t = np.linspace(0, 1, BH)[:, None]
    for ch in range(3): arr[:, :, ch] = top_c[ch] * (1 - t) + bot_c[ch] * t
    sheet = Image.fromarray(arr.astype(np.uint8)); d = ImageDraw.Draw(sheet)
    ft = ImageFont.truetype(FONT_PATH, 100); fs = ImageFont.truetype(FONT_PATH, 34); fc = ImageFont.truetype(FONT_PATH, 32)
    title = 'OPPORTUNITY COST'; tr = 16
    tx = (BW - _sw(title, ft, tr)) / 2
    _spaced(d, (tx + 4, 40), title, ft, '#ff9bbd', tr); _spaced(d, (tx, 36), title, ft, '#10243d', tr)
    sub = 'ADVENTURE 01  -  VISUAL CONCEPT v0.3'
    _spaced(d, ((BW - _sw(sub, fs, 12)) / 2, 150), sub, fs, '#3f6288', 12)
    caps = ['1  CHOOSE', '2  LIVE IT', '3  THE COST']
    for i, im in enumerate(ims):
        x = pad + i * (tw_ + pad)
        d.rectangle((x - 5, top - 5, x + tw_ + 4, top + th_ + 4), fill='#10243d')
        sheet.paste(im.resize((tw_, th_), Image.NEAREST), (x, top))
        _spaced(d, (x, top + th_ + 22), caps[i], fc, '#10243d', 10)
    p = os.path.join(OUT, 'board.png'); sheet.save(p); print('saved', p)


if __name__ == '__main__':
    for old in ('01_arrival.png', '02_choice.png', '03_playing.png', '04_consequence.png'):
        f = os.path.join(OUT, old)
        if os.path.exists(f): os.remove(f)
    board_sheet([scene_choose(), scene_shift(), scene_cost()])
    characters()
