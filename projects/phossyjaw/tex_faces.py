"""Painted semi-realistic faces (reference look: soft skin gradients, almond eyes with coloured irises + catch-lights,
lid creases, lashes, shaped brows, nose shading, full lips, blush). Planar decal 1024x1024, face centred, alpha outside.
face(name, **opts) -> data/tex/face_<name>.png"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'tex'); os.makedirs(OUT, exist_ok=True)
W = 1024; SS = 2
def _blur(layer, r): return layer.filter(ImageFilter.GaussianBlur(r))
def face(name, skin=(232, 196, 170), iris=(86, 126, 170), brow=(92, 62, 40), lip=(184, 96, 92), age=0, male=False,
         freckles=0, blush=0.35, smile=0.0, swell=0.0, glow=0.0, tears=0.0, sweat=0.0, mustache=False, sick=0.0, eyes_open=1.0, frown=0.0, raise_=0.0, oh=0.0):
    S = W * SS; s = lambda v: int(v * SS)
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    def layer(): return Image.new('RGBA', (S, S), (0, 0, 0, 0))
    def comp(l, r=0):
        nonlocal im; im = Image.alpha_composite(im, _blur(l, s(r)) if r else l)
    sk = tuple(int(c * (1 - 0.18 * sick) + v * 0.18 * sick) for c, v in zip(skin, (200, 205, 180)))
    dk = tuple(int(c * 0.78) for c in sk)
    # soft shading: darker temples / under-cheek / jaw sides, light forehead + nose bridge
    L = layer(); g = ImageDraw.Draw(L)
    g.ellipse([s(140), s(380), s(330), s(720)], fill=dk + (90,)); g.ellipse([s(694), s(380), s(884), s(720)], fill=dk + (90 + int(60 * swell),))
    g.ellipse([s(300), s(760), s(724), s(960)], fill=dk + (70,))
    comp(L, 60)
    L = layer(); g = ImageDraw.Draw(L)
    g.ellipse([s(330), s(120), s(694), s(330)], fill=(255, 245, 235, 60)); g.ellipse([s(470), s(380), s(554), s(640)], fill=(255, 245, 235, 55))
    comp(L, 40)
    if blush:
        L = layer(); g = ImageDraw.Draw(L)
        for cx in (330, 694): g.ellipse([s(cx - 85), s(580), s(cx + 85), s(690)], fill=(230, 110, 110, int(110 * blush)))
        comp(L, 35)
    if swell:   # swollen, bruised right cheek / jaw (viewer's right)
        L = layer(); g = ImageDraw.Draw(L)
        g.ellipse([s(610), s(600), s(860), s(900)], fill=(150, 90, 110, int(150 * swell))); g.ellipse([s(660), s(680), s(820), s(860)], fill=(120, 70, 95, int(110 * swell)))
        comp(L, 30)
    if glow:    # faint phosphorescent green along the jaw
        L = layer(); g = ImageDraw.Draw(L)
        g.ellipse([s(330), s(720), s(694), s(960)], fill=(150, 255, 170, int(150 * glow))); g.ellipse([s(380), s(770), s(644), s(900)], fill=(210, 255, 220, int(140 * glow)))
        comp(L, 45)
    if age:     # forehead + crow's-feet lines
        L = layer(); g = ImageDraw.Draw(L)
        for k in range(3): g.arc([s(360), s(170 + k * 34), s(664), s(330 + k * 34)], 200, 340, fill=dk + (120,), width=s(4))
        for cx, d in ((300, -1), (724, 1)):
            for k in range(3): g.line([(s(cx + d * 40), s(470 + k * 16)), (s(cx + d * 75), s(455 + k * 26))], fill=dk + (110,), width=s(3))
        g.arc([s(380), s(560), s(470), s(760)], 100, 200, fill=dk + (120,), width=s(4)); g.arc([s(554), s(560), s(644), s(760)], -20, 80, fill=dk + (120,), width=s(4))
        comp(L, 1)
    if freckles:
        rnd = random.Random(3); L = layer(); g = ImageDraw.Draw(L)
        for _ in range(int(60 * freckles)):
            x = rnd.gauss(512, 140); y = rnd.gauss(560, 40); r = rnd.uniform(3, 6)
            g.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)], fill=(170, 110, 80, 130))
        comp(L, 1)
    # eyes
    ey = 470; ex = (365, 659); ew, eh = 82, int(46 * eyes_open + 4)
    for i, cx in enumerate(ex):
        L = layer(); g = ImageDraw.Draw(L)
        g.ellipse([s(cx - ew - 18), s(ey - eh - 26), s(cx + ew + 18), s(ey + eh + 20)], fill=dk + (70,))   # socket shadow
        comp(L, 14)
        if eyes_open > 0.1:
            L = layer(); g = ImageDraw.Draw(L)
            g.chord([s(cx - ew), s(ey - eh), s(cx + ew), s(ey + eh)], 180, 360, fill=(250, 248, 244, 255))
            g.chord([s(cx - ew), s(ey - eh * 0.75), s(cx + ew), s(ey + eh * 0.75)], 0, 180, fill=(250, 248, 244, 255))
            if sick: g.chord([s(cx - ew), s(ey - eh * 0.75), s(cx + ew), s(ey + eh * 0.75)], 0, 180, fill=(245, 215, 215, 255))
            ir = 38; ic = (cx + (6 if i == 0 else -6), ey + 2)
            g.ellipse([s(ic[0] - ir), s(ic[1] - ir), s(ic[0] + ir), s(ic[1] + ir)], fill=tuple(int(c * 0.6) for c in iris) + (255,))
            g.ellipse([s(ic[0] - ir + 7), s(ic[1] - ir + 7), s(ic[0] + ir - 7), s(ic[1] + ir - 7)], fill=iris + (255,))
            g.ellipse([s(ic[0] - 16), s(ic[1] - 16), s(ic[0] + 16), s(ic[1] + 16)], fill=(18, 16, 20, 255))
            g.ellipse([s(ic[0] - 22), s(ic[1] - 24), s(ic[0] - 6), s(ic[1] - 8)], fill=(255, 255, 255, 255))
            mask = layer(); mg = ImageDraw.Draw(mask)
            mg.chord([s(cx - ew), s(ey - eh), s(cx + ew), s(ey + eh)], 180, 360, fill=(0, 0, 0, 255)); mg.chord([s(cx - ew), s(ey - eh * 0.75), s(cx + ew), s(ey + eh * 0.75)], 0, 180, fill=(0, 0, 0, 255))
            L.putalpha(Image.composite(L.getchannel('A'), Image.new('L', (S, S), 0), mask.getchannel('A')))
            comp(L)
        L = layer(); g = ImageDraw.Draw(L)   # upper lid line + lashes + crease
        g.arc([s(cx - ew), s(ey - eh), s(cx + ew), s(ey + eh)], 185, 355, fill=(30, 22, 22, 255), width=s(9))
        for k in range(5):
            a = math.radians(200 + k * 30 if i == 0 else 340 - k * 30) if False else math.radians((205 + k * 32) if True else 0)
            x0 = cx + ew * math.cos(a); y0 = ey + eh * math.sin(a)
            g.line([(s(x0), s(y0)), (s(x0 + 10 * math.cos(a) - (8 if i == 0 else -8) * (k > 2)), s(y0 - 14))], fill=(30, 22, 22, 255), width=s(4))
        g.arc([s(cx - ew + 6), s(ey - eh - 22), s(cx + ew - 6), s(ey + eh - 10)], 200, 340, fill=dk + (200,), width=s(4))
        g.arc([s(cx - ew + 10), s(ey - eh * 0.75), s(cx + ew - 10), s(ey + eh * 0.75)], 20, 160, fill=dk + (160,), width=s(3))
        comp(L, 1)
        if tears:
            L = layer(); g = ImageDraw.Draw(L)
            g.line([(s(cx + (-20 if i == 0 else 20)), s(ey + 40)), (s(cx + (-34 if i == 0 else 34)), s(ey + 260))], fill=(220, 235, 255, int(170 * tears)), width=s(7)); comp(L, 1)
    # brows
    L = layer(); g = ImageDraw.Draw(L)
    for i, cx in enumerate(ex):
        d = -1 if i == 0 else 1
        inner = (cx - d * 70, 380 + 18 * frown - 10 * sick - 34 * raise_); outer = (cx + d * 88, 382 - 8 * frown - 18 * raise_); top = (cx + d * 20, 352 - 34 * raise_)
        th = 22 if male else 14
        g.polygon([(s(inner[0]), s(inner[1])), (s(top[0]), s(top[1])), (s(outer[0]), s(outer[1])), (s(top[0]), s(top[1] + th)), (s(inner[0]), s(inner[1] + th))], fill=brow + (255,))
    comp(L, 1.5)
    # nose: shadow side + nostrils + tip highlight
    L = layer(); g = ImageDraw.Draw(L)
    g.polygon([(s(500), s(470)), (s(486), s(640)), (s(470), s(680)), (s(500), s(690))], fill=dk + (120,))
    g.ellipse([s(456), s(668), s(568), s(716)], fill=dk + (90,))
    comp(L, 8)
    L = layer(); g = ImageDraw.Draw(L)
    for cx in (482, 542): g.ellipse([s(cx - 14), s(684), s(cx + 14), s(702)], fill=(90, 52, 44, 220))
    g.ellipse([s(492), s(650), s(532), s(676)], fill=(255, 240, 230, 90))
    comp(L, 2)
    if mustache:
        L = layer(); g = ImageDraw.Draw(L)
        g.polygon([(s(512), s(712)), (s(420), s(735)), (s(392), s(770)), (s(450), s(752)), (s(512), s(745)), (s(574), s(752)), (s(632), s(770)), (s(604), s(735))], fill=brow + (255,))
        comp(L, 1.5)
    # mouth
    my = 790; mw = 92 + 30 * smile
    L = layer(); g = ImageDraw.Draw(L)
    if oh > 0:        # open 'oh' mouth (fear / shock)
        g.ellipse([s(512 - 40 - 10 * oh), s(my - 30), s(512 + 40 + 10 * oh), s(my + 30 + 40 * oh)], fill=lip + (255,))
        g.ellipse([s(512 - 28 - 8 * oh), s(my - 18), s(512 + 28 + 8 * oh), s(my + 20 + 36 * oh)], fill=(70, 24, 30, 255))
    elif smile > 0.5:   # open grin with teeth
        g.chord([s(512 - mw), s(my - 30), s(512 + mw), s(my + 70)], 0, 180, fill=(120, 40, 44, 255))
        g.chord([s(512 - mw + 12), s(my - 26), s(512 + mw - 12), s(my + 34)], 0, 180, fill=(246, 240, 228, 255))
        g.arc([s(512 - mw), s(my - 70), s(512 + mw), s(my + 30)], 10, 170, fill=lip + (255,), width=s(10))
    else:
        cu = 18 * smile - 14 * frown
        g.polygon([(s(512 - mw), s(my - cu)), (s(470), s(my - 22)), (s(512), s(my - 14)), (s(554), s(my - 22)), (s(512 + mw), s(my - cu)), (s(512), s(my + 2))], fill=tuple(int(c * 0.85) for c in lip) + (255,))
        g.polygon([(s(512 - mw), s(my - cu)), (s(512), s(my + 2)), (s(512 + mw), s(my - cu)), (s(540), s(my + 34)), (s(484), s(my + 34))], fill=lip + (255,))
        g.line([(s(512 - mw), s(my - cu)), (s(512), s(my + 2)), (s(512 + mw), s(my - cu))], fill=(110, 50, 50, 255), width=s(4))
    comp(L, 1.5)
    if sweat:
        L = layer(); g = ImageDraw.Draw(L); rnd = random.Random(5)
        for _ in range(9):
            x, y = rnd.uniform(380, 650), rnd.uniform(200, 330); g.ellipse([s(x - 8), s(y - 11), s(x + 8), s(y + 11)], fill=(255, 255, 255, 150))
        comp(L, 1)
    im = im.resize((W, W), Image.LANCZOS)
    im.save(os.path.join(OUT, f'face_{name}.png'))
EXPR = ['neutral', 'happy', 'sad', 'scared', 'pain', 'blink']
def expr_set(base, **kw):
    """Six expression decals per character state: face_<base>_<expr>.png (index = EXPR order)."""
    sm = kw.pop('smile', 0.1); fr = kw.pop('frown', 0.0)
    face(f'{base}_neutral', smile=sm, frown=fr, **kw)
    face(f'{base}_happy', smile=0.75, frown=0.0, **kw)
    face(f'{base}_sad', smile=0.0, frown=max(fr, 0.6), **{**kw, 'tears': max(kw.get('tears', 0), 0.0)})
    face(f'{base}_scared', smile=0.0, frown=0.0, raise_=1.0, oh=0.6, **{**kw, 'eyes_open': 1.25})
    face(f'{base}_pain', smile=0.0, frown=1.0, **{**kw, 'eyes_open': 0.45})
    face(f'{base}_blink', smile=sm, frown=fr, **{**kw, 'eyes_open': 0.0})
if __name__ == '__main__':
    face('ada', skin=(238, 204, 180), iris=(96, 140, 110), brow=(120, 82, 50), lip=(196, 110, 104), freckles=0.6, blush=0.35, smile=0.3)
    face('ada_sick', skin=(238, 204, 180), iris=(96, 140, 110), brow=(120, 82, 50), lip=(170, 110, 110), freckles=0.6, blush=0.1, swell=1.0, sick=0.7, frown=0.4, sweat=1.0, tears=0.6)
    face('ada_glow', skin=(238, 204, 180), iris=(96, 140, 110), brow=(120, 82, 50), lip=(170, 120, 115), freckles=0.6, blush=0.0, swell=0.6, sick=0.5, glow=1.0, smile=0.25)
    face('tom', skin=(240, 208, 184), iris=(80, 120, 170), brow=(150, 104, 62), lip=(200, 116, 108), freckles=1.0, blush=0.45, smile=0.7)
    face('mother', skin=(226, 190, 164), iris=(110, 90, 70), brow=(90, 60, 42), lip=(176, 98, 94), age=1, blush=0.15, frown=0.3)
    face('foreman', skin=(214, 168, 140), iris=(70, 70, 70), brow=(50, 40, 34), lip=(150, 90, 84), age=1, male=True, mustache=True, frown=1.0, blush=0.25)
    A = dict(skin=(238, 204, 180), iris=(96, 140, 110), brow=(120, 82, 50), freckles=0.6)
    expr_set('ada', lip=(196, 110, 104), blush=0.35, smile=0.3, **A)
    expr_set('adasick', lip=(170, 110, 110), blush=0.1, swell=1.0, sick=0.7, frown=0.4, sweat=0.6, **A)
    expr_set('adaglow', lip=(170, 120, 115), blush=0.0, swell=0.6, sick=0.5, glow=1.0, smile=0.25, **A)
    expr_set('tom', skin=(240, 208, 184), iris=(80, 120, 170), brow=(150, 104, 62), lip=(200, 116, 108), freckles=1.0, blush=0.45, smile=0.4)
    expr_set('mother', skin=(226, 190, 164), iris=(110, 90, 70), brow=(90, 60, 42), lip=(176, 98, 94), age=1, blush=0.15, frown=0.3)
    expr_set('foreman', skin=(214, 168, 140), iris=(70, 70, 70), brow=(50, 40, 34), lip=(150, 90, 84), age=1, male=True, mustache=True, frown=1.0, blush=0.25)
    expr_set('doctor', skin=(222, 186, 160), iris=(90, 100, 110), brow=(170, 170, 170), lip=(160, 100, 96), age=1, male=True, mustache=True, frown=0.2, blush=0.1)
    expr_set('girl1', skin=(236, 200, 176), iris=(100, 80, 60), brow=(70, 50, 36), lip=(190, 106, 100), blush=0.3)
    expr_set('girl2', skin=(214, 176, 150), iris=(80, 60, 50), brow=(40, 30, 26), lip=(170, 96, 90), blush=0.25)
    expr_set('man1', skin=(220, 180, 150), iris=(80, 90, 100), brow=(80, 60, 40), lip=(160, 96, 90), male=True, frown=0.3)
    expr_set('worker', skin=(200, 160, 130), iris=(60, 50, 40), brow=(40, 30, 26), lip=(150, 90, 84), male=True, blush=0.1)
    print('faces ok')
