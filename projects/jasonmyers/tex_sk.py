"""Jason vs the Skinwalker: extra textures -> data/tex."""
import os, random, math
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'data', 'tex'); os.makedirs(D, exist_ok=True)
FB = '/home/user/House/tools/fonts'; INK = '#16141a'
def font(sz): return ImageFont.truetype(f'{FB}/LilitaOne.ttf', sz)
def ctext(d, box, txt, f, fill, stroke=0, sfill=None):
    x0, y0, x1, y1 = box; bb = d.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    d.text(((x0 + x1 - (bb[2] - bb[0])) / 2 - bb[0], (y0 + y1 - (bb[3] - bb[1])) / 2 - bb[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
def tag(name, txt, col, sc='#0b0b12', w=1024, h=256, sz=150):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ctext(d, (0, 0, w, h), txt, font(sz), col, 10, sc); im.save(f'{D}/{name}.png')
tag('name_skin', 'THE SKINWALKER', '#d8c7a6', '#1a0c08', w=1280, sz=128)
tag('tag_time', '4:44 AM', '#ff3a3a', w=768, sz=150)
tag('tag_voice', '"JASON..."', '#e8ecff', '#2a3a7a', w=1024, sz=140)
tag('tag_first', 'FIRST TIME EVER', '#ffd34d', '#0b0b12', w=1280, sz=120)
tag('tag_fair', 'FAIR WIN?', '#ffd34d', '#0b0b12', w=1024, sz=170)
tag('tag_comment', 'COMMENT BELOW', '#ffffff', '#c4372d', w=1280, sz=130)
def burst(name, txt, fill, edge, tcol):
    S_ = 512; im = Image.new('RGBA', (S_, S_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); RR = random.Random(len(name) * 13 + 5)
    pts = []
    for i in range(28):
        a = i / 28 * 2 * math.pi; r = (245 if i % 2 == 0 else 150) + RR.randint(-18, 10)
        pts.append((256 + r * math.cos(a), 256 + r * math.sin(a) * 0.86))
    d.polygon(pts, fill=edge); pts2 = [(256 + (x - 256) * 0.84, 256 + (y - 256) * 0.84) for x, y in pts]; d.polygon(pts2, fill=fill)
    if txt: ctext(d, (20, 150, 492, 360), txt, font(118 if len(txt) <= 5 else 96 if len(txt) <= 7 else 78), tcol, 8, INK)
    im.save(f'{D}/{name}.png')
burst('fx_haha', 'HA HA HA', '#e8d8ff', '#4a1a6a', '#ffffff')
burst('fx_bite', 'CHOMP!', '#ff5a5a', '#7a0d1c', '#ffffff')
burst('fx_crash', 'CRASH!', '#ffd34d', '#5a3a1a', '#ffffff')
burst('fx_whiff', 'WHOOSH', '#cfe0ff', '#3a4a7a', '#ffffff')
burst('fx_shred', 'SHRED!', '#ff5a5a', '#7a0d1c', '#ffffff')
# dawn sky: warm horizon -> pale blue top
w, h = 1024, 512; im = Image.new('RGB', (w, h)); px = im.load()
top, mid, bot = (92, 120, 168), (236, 170, 150), (255, 196, 120)
for y in range(h):
    u = y / (h - 1)
    c = [int(top[i] + (mid[i] - top[i]) * min(1, u / 0.6)) if u < 0.6 else int(mid[i] + (bot[i] - mid[i]) * (u - 0.6) / 0.4) for i in range(3)]
    for x in range(w): px[x, y] = tuple(c)
im.save(f'{D}/dawnsky.png'); print('ok')
