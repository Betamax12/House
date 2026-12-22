"""Jason vs Siren Head: extra textures -> data/tex (on top of the shared set copied from jasonjeff/data/tex)."""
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
tag('name_siren', 'SIREN HEAD', '#ff5a3a', '#140608', sz=140)
tag('tag_time', '3:13 AM', '#ff3a3a', w=768, sz=150)
tag('tag_help', '"HELP ME"', '#e8ecff', '#7a0d1c', w=1024, sz=140)
tag('tag_40ft', '40 FT', '#ffd34d', '#0b0b12', w=512, sz=170)
def burst(name, txt, fill, edge, tcol):
    S_ = 512; im = Image.new('RGBA', (S_, S_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); RR = random.Random(len(name) * 13 + 5)
    pts = []
    for i in range(28):
        a = i / 28 * 2 * math.pi; r = (245 if i % 2 == 0 else 150) + RR.randint(-18, 10)
        pts.append((256 + r * math.cos(a), 256 + r * math.sin(a) * 0.86))
    d.polygon(pts, fill=edge); pts2 = [(256 + (x - 256) * 0.84, 256 + (y - 256) * 0.84) for x, y in pts]; d.polygon(pts2, fill=fill)
    if txt: ctext(d, (20, 150, 492, 360), txt, font(118 if len(txt) <= 5 else 96 if len(txt) <= 7 else 78), tcol, 8, INK)
    im.save(f'{D}/{name}.png')
burst('fx_wham', 'WHAM!', '#ffd34d', '#e0461a', '#ffffff')
burst('fx_snap', 'SNAP!', '#d8c29a', '#5a3a1a', '#ffffff')
burst('fx_static', 'KRZZT', '#e8ecff', '#3a3f4a', '#ff3a3a')
burst('fx_hack', 'HACK!', '#ff5a5a', '#7a0d1c', '#ffffff')
burst('fx_eee', 'EEEEEE!', '#ff5a3a', '#7a0d1c', '#ffffff')
burst('fx_splash', 'SPLOOSH!', '#bfe4ff', '#1a4a8a', '#ffffff')
burst('fx_zap', 'ZZAP!', '#bfe8ff', '#2a5aa8', '#ffffff')
burst('fx_stomp', 'STOMP!', '#cdbfa8', '#3a2a1a', '#ffffff')
burst('fx_wail', 'WOOOO', '#ffb08a', '#7a1a10', '#ffffff')
burst('fx_land', 'THOOM!', '#ffd34d', '#5a3a1a', '#ffffff')
print('ok')
