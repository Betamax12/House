"""Decals for Jason vs the Wendigo (house style: flat shapes, thick ink).
jason_mask.png  : off-white hockey mask, big eye holes, breathing holes, red chevrons (front decal on the head)
jason_shirt.png : work-shirt front (placket, buttons, two flap pockets) on the chest
wen_ribs.png    : torn fur patch with exposed raw ribs on the Wendigo's chest
Writes into data3d/chars."""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data3d', 'chars'); SS = 4
INK = (18, 14, 20, 255)
def canvas():
    W = 600 * SS; im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); return im, ImageDraw.Draw(im), (lambda v: int(v * SS))
def mask(cracked=False):
    im, g, s = canvas()
    g.ellipse([s(118), s(40), s(482), s(585)], fill=(236, 230, 214, 255), outline=INK, width=s(11))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sg = ImageDraw.Draw(sh)   # soft grime toward the edges
    sg.ellipse([s(118), s(40), s(482), s(585)], outline=(150, 140, 120, 150), width=s(46))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(18))))
    g = ImageDraw.Draw(im)
    red = (196, 34, 40, 255)
    # chevrons: one pointing down on the forehead, two on each cheek
    g.polygon([(s(250), s(118)), (s(350), s(118)), (s(300), s(178))], fill=red, outline=INK, width=s(4))
    for sx in (-1, 1):
        g.polygon([(s(300 + sx * 70), s(140)), (s(300 + sx * 128), s(108)), (s(300 + sx * 120), s(150))], fill=red, outline=INK, width=s(4))
        g.polygon([(s(300 + sx * 112), s(390)), (s(300 + sx * 160), s(370)), (s(300 + sx * 150), s(430))], fill=red, outline=INK, width=s(4))
    # big black eye holes (slightly angry slant) + tiny white glints = his eyes
    for sx in (-1, 1):
        cx = 300 + sx * 78
        a = math.radians(-14 * sx)   # tilted oval, inner corner lower = angry
        g.polygon([(s(cx + 52 * math.cos(t) * math.cos(a) - 36 * math.sin(t) * math.sin(a)), s(282 + 52 * math.cos(t) * math.sin(a) + 36 * math.sin(t) * math.cos(a))) for t in [k * math.pi / 30 for k in range(60)]], fill=(12, 8, 12, 255))
        g.ellipse([s(cx - 8), s(272), s(cx + 8), s(288)], fill=(250, 250, 250, 255))
    # breathing holes
    rnd = random.Random(3)
    for row, (y, n, w) in enumerate(((360, 3, 46), (412, 5, 120), (462, 5, 140), (512, 3, 90))):
        for i in range(n):
            x = 300 + (i - (n - 1) / 2) * (2 * w / max(n - 1, 1)) if n > 1 else 300
            r = 11 if row else 13
            g.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)], fill=(14, 10, 14, 255))
    g.ellipse([s(118), s(40), s(482), s(585)], outline=INK, width=s(11))
    if cracked:
        g.line([(s(330), s(40)), (s(352), s(150)), (s(320), s(220)), (s(360), s(330))], fill=INK, width=s(6))
    return im.resize((600, 600), Image.LANCZOS)
def shirt():
    im, g, s = canvas()
    dk = (44, 64, 44, 255)
    g.line([(s(300), s(40)), (s(300), s(600))], fill=dk, width=s(9))   # placket
    for y in (120, 230, 340, 450): g.ellipse([s(310), s(y - 9), s(328), s(y + 9)], fill=(210, 205, 190, 255), outline=INK, width=s(3))
    for sx in (-1, 1):   # flap pockets
        x0 = 300 + sx * 60; x1 = 300 + sx * 200
        g.rectangle([s(min(x0, x1)), s(150), s(max(x0, x1)), s(290)], outline=dk, width=s(8))
        g.polygon([(s(min(x0, x1)), s(150)), (s(max(x0, x1)), s(150)), (s(max(x0, x1)), s(195)), (s((x0 + x1) / 2), s(210)), (s(min(x0, x1)), s(195))], fill=(70, 96, 66, 255), outline=dk, width=s(6))
    # collar points
    for sx in (-1, 1): g.polygon([(s(300), s(40)), (s(300 + sx * 150), s(10)), (s(300 + sx * 120), s(110))], fill=(78, 104, 72, 255), outline=INK, width=s(6))
    return im.resize((600, 600), Image.LANCZOS)
def ribs():
    im, g, s = canvas()
    rnd = random.Random(5)
    pts = []
    for i in range(40):   # torn hole in the fur: jagged spikes all round
        a = i * math.pi * 2 / 40; r = (150 if i % 2 else 115) + rnd.uniform(-15, 15)
        pts.append((300 + math.cos(a) * r, 320 + math.sin(a) * r * 1.35))
    g.polygon([(s(x), s(y)) for x, y in pts], fill=(92, 24, 28, 255))
    fl = Image.new('RGBA', im.size, (0, 0, 0, 0)); fg = ImageDraw.Draw(fl)
    for i in range(30): fg.ellipse([s(x := rnd.uniform(150, 450)) - s(20), s(y := rnd.uniform(130, 520)) - s(12), s(x) + s(20), s(y) + s(12)], fill=(80, 16, 22, 140))
    im.alpha_composite(fl.filter(ImageFilter.GaussianBlur(s(6))))
    g = ImageDraw.Draw(im)
    bone = (232, 222, 196, 255)
    g.line([(s(300), s(150)), (s(300), s(480))], fill=INK, width=s(22)); g.line([(s(300), s(150)), (s(300), s(480))], fill=bone, width=s(14))
    for i in range(6):
        y = 170 + i * 50; w = 120 - i * 10
        for sx in (-1, 1):
            p = [(s(300 + sx * (12 + w * t)), s(y + 50 * t * t)) for t in (k / 16 for k in range(17))]
            g.line(p, fill=INK, width=s(20), joint='curve'); g.line(p, fill=bone, width=s(12), joint='curve')
    g.polygon([(s(x), s(y)) for x, y in pts], outline=INK, width=s(8))
    return im.resize((600, 600), Image.LANCZOS)
def face():
    """Unmasked: lumpy grey-green skin, one small sunken eye + one big droopy eye, no nose, crooked teeth."""
    im, g, s = canvas()
    g.ellipse([s(150), s(110), s(450), s(560)], fill=(120, 116, 96, 255))
    bl = Image.new('RGBA', im.size, (0, 0, 0, 0)); bg = ImageDraw.Draw(bl); rnd = random.Random(9)
    for i in range(16):
        x, y, r = rnd.uniform(180, 420), rnd.uniform(150, 520), rnd.uniform(20, 45)
        bg.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)], fill=(90, 84, 66, 160) if i % 2 else (150, 140, 112, 140))
    im.alpha_composite(bl.filter(ImageFilter.GaussianBlur(s(10))))
    g = ImageDraw.Draw(im)
    g.ellipse([s(205), s(250), s(265), s(300)], fill=(30, 20, 22, 255))                     # small sunken left eye
    g.ellipse([s(222), s(265), s(242), s(285)], fill=(235, 225, 190, 255))
    g.ellipse([s(320), s(225), s(415), s(325)], fill=(30, 20, 22, 255))                     # big droopy right eye
    g.ellipse([s(345), s(250), s(395), s(305)], fill=(240, 232, 200, 255)); g.ellipse([s(362), s(268), s(380), s(286)], fill=INK)
    g.line([(s(300), s(320)), (s(285), s(380))], fill=(70, 62, 50, 255), width=s(6))         # nose slit
    g.polygon([(s(225), s(430)), (s(380), s(415)), (s(370), s(470)), (s(235), s(480))], fill=(50, 18, 22, 255), outline=INK, width=s(6))
    for i in range(6):   # crooked teeth
        x = 240 + i * 23; h = rnd.uniform(14, 26)
        g.rectangle([s(x), s(430 - i * 2), s(x + 15), s(430 - i * 2 + h)], fill=(214, 200, 150, 255), outline=INK, width=s(2))
    return im.resize((600, 600), Image.LANCZOS)
os.makedirs(D, exist_ok=True)
face().save(os.path.join(D, 'jason_face.png'))
mask().save(os.path.join(D, 'jason_mask.png')); mask(True).save(os.path.join(D, 'jason_mask_crack.png'))
shirt().save(os.path.join(D, 'jason_shirt.png')); ribs().save(os.path.join(D, 'wen_ribs.png'))
print('jw decals ok')
