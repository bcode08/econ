---
name: drawing
description: Draw retro pixel-art images procedurally with Python code (numpy + Pillow, no image model). Use for pixel-art scenes, sprites, mockups and concept art, e.g. the 2D London game visuals. Trimmed from the "claude-drawing" skill (MIT, cloveric); only the pixel-art style is kept.
---

# Drawing (pixel art only)

Procedural pixel art: paint on a small low-res canvas, then upscale with nearest-neighbour so pixels stay crisp.
Library: `lib/pixelart.py`, class `PixelArt`. Needs `numpy` and `Pillow` (`pip install -r requirements.txt`).
Reference scene: `examples/pixel_rainy_cafe.py` (output `examples/pixel_rainy_cafe.png`). Copy and rewrite the closest example rather than starting blank.

## Workflow
1. **Plan the composition** before coding: layers (far, mid, subject, foreground), one focal point, 1-2 accent colours, enough empty space. The picture must illustrate the actual content, not a generic scene.
2. **Write a scene script** (copy the example). Add `sys.path.insert(0, '<skill>/lib')` and `from pixelart import PixelArt`.
3. **Render and look at it yourself**: `python3 scene.py out.png`, open the PNG with Read, fix the 2-4 most visible problems per round. Keep old versions as `_v1`, `_v2`.
4. **Deliver as PNG** (lossless). Use 2x-integer scale only.

## API (`PixelArt(w=320, h=180, scale=6, seed=0, bg='#000000')`)
All coordinates are integer pixels, y points down, colours are hex strings.
- Shapes: `put(x, y, c)`, `rect(x0, y0, x1, y1, c)` (x1/y1 exclusive), `poly(pts, c)`, `circle(cx, cy, r, c)`, `line(x0, y0, x1, y1, c)` (Bresenham), `mask_poly(pts)` -> bool mask, `outline(mask, c)` (1px edge of a mask).
- Dithering: `gradient(x0, y0, x1, y1, c0, c1, steps=5)` vertical banded gradient, `dither(mask, c, alpha)` Bayer-ordered fill, `glow(cx, cy, r, c, strength, mask, squash)`.
- Extras: `text(s, x, y, c, size=1, spacing=1)` 3x5 bitmap font, `rain(n, colour, length, slant, box)`.
- Output: `stage(name)` snapshot, `save(path, stages_dir=None)`.
- Arrays: `buf` (h,w,3 float 0-1), `XX`/`YY` coordinate grids, `rng` numpy generator, so you can build masks with numpy expressions.

## Known limits (check before relying on them)
- The built-in font has only these glyphs: A-I, K-P, R-U, Y, 0, 1, 2, 4, 7, &, space. Missing letters/digits (J, Q, V, W, X, Z, 3, 5, 6, 8, 9, punctuation, currency signs) render as blanks. Extend the `FONT` dict in `lib/pixelart.py` before using them.
- Sprites (characters, props) have no helper: draw them from `rect`/`put` calls or small string-grid sprites you write yourself.
- No palette quantisation or tile system. Keep a fixed palette dict per project for style consistency.
