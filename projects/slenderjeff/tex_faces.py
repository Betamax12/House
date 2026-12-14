"""Custom faces: Slender Man = blank (no features). Jeff = ringed lidless eyes + wide stitched grin (no blood).
Overwrites every face_<char>_* PNG made by tools/faces3d.cjs. Run after faces3d."""
import glob, math, os
from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data3d', 'chars'); SS = 4
INK = (18, 14, 20, 255)
def jeff(talk):
    W = 600 * SS; im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = lambda v: int(v * SS)
    for cx in (232, 368):   # dark sockets, white eyeball, thick ring, pin pupil
        g.ellipse([s(cx - 44), s(206), s(cx + 44), s(292)], fill=(70, 62, 78, 120))
        g.ellipse([s(cx - 34), s(216), s(cx + 34), s(282)], fill=(252, 252, 250, 255), outline=INK, width=s(9))
        g.ellipse([s(cx - 6), s(243), s(cx + 6), s(255)], fill=INK)
    # grin: upper lip arc and lower arc between two corner points high on the cheeks
    L, R = (150, 300), (450, 300); dy = 34 + 26 * talk
    def arc(p0, p1, sag, n=40):
        return [(s(p0[0] + (p1[0] - p0[0]) * t), s(p0[1] + (p1[1] - p0[1]) * t + sag * math.sin(math.pi * t))) for t in (i / n for i in range(n + 1))]
    up = arc(L, R, 52); lo = arc(R, L, 52 + dy)
    g.polygon(up + lo, fill=(58, 18, 30, 255))
    for i in range(1, 12):   # teeth along the upper lip
        x0, y0 = up[int(i * 40 / 12) - 1]; x1, y1 = up[int(i * 40 / 12) + 1]
        g.polygon([(x0, y0), (x1, y1), ((x0 + x1) / 2, (y0 + y1) / 2 + s(20))], fill=(250, 250, 246, 255))
    g.line(up, fill=INK, width=s(7), joint='curve'); g.line(lo, fill=INK, width=s(7), joint='curve')
    for (cx, cy), d in ((L, 1), (R, -1)):   # stitches across the cut ends
        for k in range(3):
            x = cx + d * (14 + k * 16); y = cy + 22 - k * 2 + (k * k)
            g.line([(s(x - 5), s(y - 13)), (s(x + 5), s(y + 13))], fill=INK, width=s(4))
    return im.resize((600, 600), Image.LANCZOS)
n = 0
for p in glob.glob(os.path.join(D, 'face_slender_*.png')):
    Image.new('RGBA', (600, 600), (0, 0, 0, 0)).save(p); n += 1
for p in glob.glob(os.path.join(D, 'face_jeff_*.png')):
    b = os.path.basename(p)[:-4]; talk = 0.5 if b.endswith(('_m1', '_m2', '_m3', '_mo')) else 0.0
    if b.endswith('_mo'): talk = 0.9
    jeff(talk).save(p); n += 1
print('faces', n)
