"""Embeds the images from img/ into template.html -> index.html (the published artifact)."""
import base64, os
here = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(here, 'template.html')).read()
for key, f, mime in (('P1', 'p1.webp', 'webp'), ('STREET', 'street.webp', 'webp'), ('P3', 'p3.webp', 'webp'),
                     ('P4', 'p4.webp', 'webp'), ('P5', 'p5.webp', 'webp'), ('HERO', 'hero.png', 'png')):
    b = base64.b64encode(open(os.path.join(here, 'img', f), 'rb').read()).decode()
    t = t.replace(f'__{key}__', f'data:image/{mime};base64,{b}')
open(os.path.join(here, 'index.html'), 'w').write(t); print(len(t) // 1024, 'KB')
