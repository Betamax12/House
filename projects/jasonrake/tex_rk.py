"""Jason vs the Rake: extra textures -> data/tex (cards) and data3d/chars (the split mask)."""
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
tag('name_rake', 'THE RAKE', '#e8e6dc', '#1a1a22', w=1024, sz=150)
tag('tag_time', '2:22 AM', '#ff3a3a', w=768, sz=150)
tag('tag_whisper', '"jason..."', '#dfe6ff', '#1a2244', w=1024, sz=140)
tag('tag_never', 'NEVER SLEEPS', '#ffd34d', '#0b0b12', w=1280, sz=120)
tag('tag_blind', "CAN'T SEE", '#ffffff', '#7a0d1c', w=1024, sz=150)
tag('tag_40', '40 YEARS', '#ffd34d', '#0b0b12', w=1024, sz=150)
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
burst('fx_thunk', 'THUNK!', '#ffd34d', '#5a3a1a', '#ffffff')
burst('fx_snap', 'SNAP!', '#ffffff', '#7a0d1c', '#ff3a3a')
burst('fx_rake', 'SHRRK!', '#ff5a5a', '#7a0d1c', '#ffffff')
burst('fx_stab', 'STAB!', '#ff5a5a', '#7a0d1c', '#ffffff')
burst('fx_crack', 'CRACK!', '#ffffff', '#3a3a4a', '#16141a')
burst('fx_fwoosh', 'FWOOSH', '#ffb040', '#7a2a08', '#ffffff')
burst('fx_whiff', 'WHOOSH', '#cfe0ff', '#3a4a7a', '#ffffff')
burst('fx_pin', 'SHNK!', '#ff5a5a', '#7a0d1c', '#ffffff')
# the mask split top to bottom: a wide jagged black gap through the crack line
C = os.path.join(H, 'data3d', 'chars'); im = Image.open(f'{C}/jason_mask_crack.png').convert('RGBA'); d = ImageDraw.Draw(im); w, h = im.size
pts = [(0.55, 0.05), (0.58, 0.18), (0.54, 0.25), (0.6, 0.38), (0.53, 0.52), (0.57, 0.64), (0.5, 0.78), (0.54, 0.97)]
P = [(x * w, y * h) for x, y in pts]
d.line(P, fill='#0b0909', width=int(w * 0.035), joint='curve')
for k in range(5):   # little side cracks
    x, y = P[k + 1]; d.line([(x, y), (x + (1 if k % 2 else -1) * w * 0.08, y + h * 0.04)], fill='#0b0909', width=int(w * 0.008))
im.save(f'{C}/jason_mask_split.png'); print('ok')
