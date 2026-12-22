"""Jason vs Ticci Toby: extra card textures -> data/tex."""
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
tag('name_toby', 'TICCI TOBY', '#ffb040', '#1a1208', w=1280, sz=150)
tag('tag_nopain', 'NO PAIN', '#ffffff', '#7a0d1c', w=1024, sz=160)
tag('tag_blind', 'BLIND SIDE', '#ffffff', '#7a0d1c', w=1280, sz=150)
tag('tag_weapon', 'NEW WEAPON', '#ffd34d', '#0b0b12', w=1280, sz=140)
tag('tag_fair', 'HATCHET OR MACHETE?', '#ffd34d', '#0b0b12', w=1600, sz=120)
tag('tag_nomach', 'NO WEAPON', '#ff3a3a', '#0b0b12', w=1280, sz=140)
def burst(name, txt, fill, edge, tcol):
    S_ = 512; im = Image.new('RGBA', (S_, S_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); RR = random.Random(len(name) * 13 + 5)
    pts = []
    for i in range(28):
        a = i / 28 * 2 * math.pi; r = (245 if i % 2 == 0 else 150) + RR.randint(-18, 10)
        pts.append((256 + r * math.cos(a), 256 + r * math.sin(a) * 0.86))
    d.polygon(pts, fill=edge); pts2 = [(256 + (x - 256) * 0.84, 256 + (y - 256) * 0.84) for x, y in pts]; d.polygon(pts2, fill=fill)
    if txt: ctext(d, (20, 150, 492, 360), txt, font(118 if len(txt) <= 5 else 96 if len(txt) <= 7 else 78), tcol, 8, INK)
    im.save(f'{D}/{name}.png')
burst('fx_tick', 'TICK!', '#ffffff', '#3a3a4a', '#16141a')
burst('fx_whirr', 'WHIRR', '#cfe0ff', '#3a4a7a', '#ffffff')
burst('fx_thwack', 'THWACK', '#ff5a5a', '#7a0d1c', '#ffffff')
burst('fx_chunk', 'CHUNK!', '#ff5a5a', '#7a0d1c', '#ffffff')
print('ok')
