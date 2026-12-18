"""Custom faces. SCP-096 = tiny black dot eyes far apart + small slit mouth; scream exprs = huge black jaw-drop oval.
Smile Dog decals (dog_grin.png, dog_grin_open.png) for the dog's head plane. Run after tools/faces3d.cjs."""
import glob, math, os
from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data3d', 'chars'); SS = 4
INK = (18, 14, 20, 255)
SCREAM = ('shock', 'angry', 'fume', 'laugh')
def shy(scream, talk):
    W = 600 * SS; im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = lambda v: int(v * SS)
    ey = 222 if scream else 238
    for cx in (205, 395):   # tiny far-apart dot eyes
        r = 9 if scream else 12
        g.ellipse([s(cx - r), s(ey - r), s(cx + r), s(ey + r)], fill=INK)
    if scream:   # jaw drops way down: tall dark oval with a ragged ink rim
        h = 250 + 40 * talk
        g.ellipse([s(222), s(268), s(378), s(268 + h)], fill=(20, 10, 14, 255), outline=INK, width=s(8))
        g.ellipse([s(250), s(300), s(350), s(268 + h - 40)], fill=(60, 14, 22, 255))
    else:
        w = 34 + 30 * talk
        g.line([(s(300 - w), s(318)), (s(300 + w), s(320))], fill=INK, width=s(7))
    return im.resize((600, 600), Image.LANCZOS)
def dog(open_):
    import random as _r
    rnd = _r.Random(7)
    W = 600 * SS; im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = lambda v: int(v * SS)
    # dark forehead stripe + dark brows (husky mask)
    st = Image.new('RGBA', (W, W), (0, 0, 0, 0)); sg = ImageDraw.Draw(st)
    sg.polygon([(s(250), s(0)), (s(350), s(0)), (s(314), s(220)), (s(300), s(262)), (s(286), s(220))], fill=(48, 28, 22, 255))
    im.alpha_composite(st.filter(ImageFilter.GaussianBlur(s(6))))
    # reddish skin around the eyes and lips
    rs = Image.new('RGBA', (W, W), (0, 0, 0, 0)); rg = ImageDraw.Draw(rs)
    for cx in (205, 395): rg.ellipse([s(cx - 62), s(150), s(cx + 62), s(250)], fill=(205, 70, 60, 150))
    rg.ellipse([s(20), s(290), s(580), s(600)], fill=(200, 60, 55, 110))
    im.alpha_composite(rs.filter(ImageFilter.GaussianBlur(s(16))))
    # pale ringed eyes, tiny pupils, faint glow
    gl = Image.new('RGBA', (W, W), (0, 0, 0, 0)); gg = ImageDraw.Draw(gl)
    for cx in (205, 395): gg.ellipse([s(cx - 52), s(160), s(cx + 52), s(245)], fill=(255, 240, 210, 170))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(s(12))))
    for cx in (205, 395):
        g.ellipse([s(cx - 38), s(168), s(cx + 38), s(236)], fill=(250, 238, 215, 255), outline=INK, width=s(8))
        g.ellipse([s(cx - 22), s(182), s(cx + 22), s(222)], outline=(120, 70, 50, 255), width=s(5))
        g.ellipse([s(cx - 6), s(196), s(cx + 6), s(208)], fill=INK)
    # HUGE human grin: thick red lips/gums, big uneven yellowed teeth, lower lip sags low
    L, R = (30, 335), (570, 335); dy = 105 + 85 * open_
    def arc(p0, p1, sag, n=60):
        return [(s(p0[0] + (p1[0] - p0[0]) * t), s(p0[1] + (p1[1] - p0[1]) * t + sag * math.sin(math.pi * t))) for t in (i / n for i in range(n + 1))]
    up = arc(L, R, 60); lo = arc(R, L, 60 + dy)
    lip_up = arc((L[0] - 10, L[1] - 18), (R[0] + 10, R[1] - 18), 40); lip_lo = arc((R[0] + 10, R[1] + 10), (L[0] - 10, L[1] + 10), 60 + dy + 55)
    g.polygon(lip_up + lip_lo, fill=(196, 30, 30, 255), outline=INK)
    mouth = Image.new('L', (W, W), 0); ImageDraw.Draw(mouth).polygon(up + lo, fill=255)
    T = Image.new('RGBA', (W, W), (60, 8, 14, 255)); tg = ImageDraw.Draw(T)
    upy = lambda x: up[min(60, max(0, int(round((x - L[0]) / (R[0] - L[0]) * 60))))][1]
    loy = lambda x: lo[::-1][min(60, max(0, int(round((x - L[0]) / (R[0] - L[0]) * 60))))][1]
    for sign, n in ((1, 11), (-1, 9)):   # separate, tapered teeth with dark gaps; rows never touch (dark gap between)
        xs = [L[0] + 30 + (R[0] - L[0] - 60) * i / n for i in range(n + 1)]
        for i in range(n):
            xa, xb = xs[i] + 2.5, xs[i + 1] - 2.5; xm = (xa + xb) / 2
            yu, yl = upy(xm), loy(xm); gap = yl - yu
            ctr = 1 - abs((i + 0.5) / n - 0.5) * 2
            ln = gap * (0.47 if sign > 0 else 0.40) * (0.8 + 0.2 * ctr) * (0.88 + 0.2 * rnd.random())
            v_ = rnd.random(); col = (int(252 - 14 * v_), int(244 - 22 * v_), int(222 - 50 * v_), 255)
            tip = 0.14 * (xb - xa)
            if sign > 0:
                y0 = yu - s(14); y1 = yu + ln
                poly = [(s(xa), y0), (s(xb), y0), (s(xb - tip), y1 - s(6)), (s(xm), y1), (s(xa + tip), y1 - s(6))]
            else:
                y0 = yl + s(14); y1 = yl - ln
                poly = [(s(xa), y0), (s(xb), y0), (s(xb - tip), y1 + s(6)), (s(xm), y1), (s(xa + tip), y1 + s(6))]
            tg.polygon(poly, fill=col, outline=INK, width=s(3))
            tg.line([(s(xm - 0.25 * (xb - xa)), (y0 + y1) / 2), (s(xm - 0.25 * (xb - xa)), y1 - sign * s(14))], fill=(255, 255, 250, 255), width=s(3))   # shine
    # red gums above the top teeth / below the bottom teeth
    tg.line(up, fill=(170, 25, 30, 255), width=s(16)); tg.line(lo, fill=(170, 25, 30, 255), width=s(16))
    im.paste(T, (0, 0), mouth)
    g.line(up, fill=INK, width=s(7), joint='curve'); g.line(lo, fill=INK, width=s(7), joint='curve')
    g.line(lip_up, fill=INK, width=s(6), joint='curve'); g.line(lip_lo, fill=INK, width=s(6), joint='curve')
    return im.resize((600, 600), Image.LANCZOS)
n = 0
for p in glob.glob(os.path.join(D, 'face_shy_*.png')):
    b = os.path.basename(p)[:-4]; parts = b.split('_'); ex = parts[2]
    talk = {'m1': 0.3, 'm2': 0.6, 'm3': 1.0, 'mo': 0.8}.get(parts[-1], 0.0)
    shy(ex in SCREAM, talk).save(p); n += 1
dog(0).save(os.path.join(D, 'dog_grin.png')); dog(1).save(os.path.join(D, 'dog_grin_open.png')); n += 2
print('faces', n)
# ---- SCP-096 custom rig decals (front-projected): skull, jaw (closed/open), ribs
def shy_skull():
    W = 600 * SS; im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = lambda v: int(v * SS)
    sock = Image.new('RGBA', (W, W), (0, 0, 0, 0)); sg = ImageDraw.Draw(sock)
    for cx in (225, 375): sg.ellipse([s(cx - 62), s(262), s(cx + 62), s(372)], fill=(95, 70, 105, 200))
    im.alpha_composite(sock.filter(ImageFilter.GaussianBlur(s(10))))
    glow = Image.new('RGBA', (W, W), (0, 0, 0, 0)); gg = ImageDraw.Draw(glow)
    for cx in (225, 375): gg.ellipse([s(cx - 48), s(282), s(cx + 48), s(352)], fill=(200, 255, 255, 200))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(s(12))))
    for cx in (225, 375): g.ellipse([s(cx - 34), s(292), s(cx + 34), s(342)], fill=(244, 255, 255, 255), outline=INK, width=s(6))
    for i, y in enumerate((150, 185, 218)):   # forehead wrinkles
        g.arc([s(190 + i * 6), s(y - 20), s(410 - i * 6), s(y + 30)], 200, 340, fill=(150, 130, 140, 255), width=s(5))
    g.line([(s(300), s(360)), (s(292), s(430)), (s(310), s(438))], fill=INK, width=s(6), joint='curve')   # nose
    for sx in (1, -1):   # sunken cheek lines
        g.arc([s(300 + sx * 60 - 50), s(380), s(300 + sx * 60 + 50), s(560)], 70 if sx > 0 else 20, 160 if sx > 0 else 110, fill=(150, 130, 140, 255), width=s(5))
    return im.resize((600, 600), Image.LANCZOS)
def shy_jaw(open_):
    W = 600 * SS; im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = lambda v: int(v * SS)
    if open_:
        g.ellipse([s(205), s(40), s(395), s(560)], fill=(24, 10, 16, 255), outline=INK, width=s(10))
        g.ellipse([s(240), s(330), s(360), s(545)], fill=(150, 70, 85, 255))           # tongue at the bottom
        g.chord([s(232), s(505), s(368), s(600)], 200, 340, fill=(240, 236, 220, 255))  # lower teeth row
        g.ellipse([s(205), s(40), s(395), s(560)], outline=INK, width=s(10))
    else:
        g.line([(s(235), s(150)), (s(300), s(160)), (s(365), s(150))], fill=INK, width=s(9), joint='curve')
    return im.resize((600, 600), Image.LANCZOS)
def shy_ribs():
    W = 600 * SS; im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = lambda v: int(v * SS)
    col = (150, 120, 138, 255)
    g.line([(s(300), s(120)), (s(300), s(330))], fill=col, width=s(6))
    for i in range(5):
        y = 165 + i * 48; w = 175 - i * 6
        for sx in (-1, 1):
            pts = [(s(300 + sx * (18 + w * t)), s(y + 70 * t * t - 10 * t)) for t in (k / 20 for k in range(21))]
            g.line(pts, fill=col, width=s(7), joint='curve')
    for sx in (-1, 1): g.line([(s(300 + sx * 30), s(115)), (s(300 + sx * 220), s(88))], fill=col, width=s(7))
    g.line([(s(300 + sx * 0), s(400))], fill=col)
    return im.resize((600, 600), Image.LANCZOS)
shy_skull().save(os.path.join(D, 'shy_skull.png')); shy_jaw(0).save(os.path.join(D, 'shy_jaw.png'))
shy_jaw(1).save(os.path.join(D, 'shy_jaw_open.png')); shy_ribs().save(os.path.join(D, 'shy_ribs.png'))
print('shy decals ok')
