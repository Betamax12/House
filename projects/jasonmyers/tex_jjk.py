"""Decals for Jason vs Jeff the Killer (house style: flat shapes, thick ink). Writes into data3d/chars.
jeff_face.png   : flat white face, black-ringed wide eyes (never close), angled scorched brows, carved red grin to the cheeks
jeff_hoodie.png : white hoodie front (zip-less, kangaroo pocket, drawstrings, blood spatter)"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data3d', 'chars'); SS = 4
INK = (18, 14, 20, 255); RED = (176, 22, 32, 255); DRED = (110, 10, 18, 255)
def canvas():
    W = 600 * SS; im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); return im, ImageDraw.Draw(im), (lambda v: int(v * SS))
def face(stop=False):
    im, g, s = canvas()
    g.ellipse([s(120), s(70), s(480), s(560)], fill=(250, 249, 246, 255))
    sm = Image.new('RGBA', im.size, (0, 0, 0, 0)); sg = ImageDraw.Draw(sm)
    for sx in (-1, 1):   # soft grey bruise around each socket
        cx = 300 + sx * 76; sg.ellipse([s(cx - 70), s(205), s(cx + 70), s(345)], fill=(120, 112, 118, 200))
    im.alpha_composite(sm.filter(ImageFilter.GaussianBlur(s(16)))); g = ImageDraw.Draw(im)
    for sx in (-1, 1):
        cx = 300 + sx * 76
        g.ellipse([s(cx - 52), s(222), s(cx + 52), s(326)], fill=(22, 16, 22, 255))          # black burnt ring
        g.ellipse([s(cx - 33), s(242), s(cx + 33), s(306)], fill=(244, 242, 238, 255))       # eye white (never closes)
        if stop: g.line([(s(cx - 16), s(258)), (s(cx + 16), s(290))], fill=INK, width=s(9)); g.line([(s(cx + 16), s(258)), (s(cx - 16), s(290))], fill=INK, width=s(9))
        else: g.ellipse([s(cx - 10 - sx * 5), s(264), s(cx + 10 - sx * 5), s(284)], fill=INK)
        g.polygon([(s(cx - sx * 26), s(214)), (s(cx + sx * 58), s(186)), (s(cx + sx * 60), s(198)), (s(cx - sx * 24), s(226))], fill=(40, 34, 40, 255))   # thin scorched brow
    # wide open grin carved into both cheeks: red gums, full upper + lower teeth rows
    def curve(y0, bow, k): return [(300 + (t - 0.5) * 330, y0 + bow * (1 - (2 * t - 1) ** 2) - 55 * abs(2 * t - 1) ** 2.5) for t in (i / k for i in range(k + 1))]
    top = curve(405, 18, 40); bot = curve(440, 62, 40)
    g.polygon([(s(x), s(y)) for x, y in top + bot[::-1]], fill=(120, 14, 22, 255), outline=INK, width=s(7))
    up = curve(414, 18, 40); lo = curve(444, 58, 40)
    for row, ys in ((0, up), (1, lo)):
        for k in range(3, 38, 2):
            x, y = ys[k]; h = 26 if row == 0 else -24
            if abs(x - 300) > (135 if row == 0 else 110): continue
            g.rectangle([s(x - 7.5), s(min(y, y + h)), s(x + 7.5), s(max(y, y + h))], fill=(240, 232, 205, 255), outline=INK, width=s(2))
    for x, y in curve(422, 40, 40)[::4]: g.line([(s(x - 4), s(y - 30)), (s(x + 4), s(y + 30))], fill=(90, 10, 16, 255), width=s(3))
    g.ellipse([s(291), s(352), s(309), s(363)], fill=(40, 30, 34, 255))
    rnd = random.Random(5)
    for i in range(10):
        x, y, r = rnd.uniform(160, 440), rnd.uniform(330, 540), rnd.uniform(5, 13)
        if abs(x - 300) > 70: g.ellipse([s(x - r), s(y - r * 1.4), s(x + r), s(y + r * 1.4)], fill=RED)
    return im.resize((600, 600), Image.LANCZOS)
def hoodie():
    im, g, s = canvas()
    W_ = (238, 236, 230, 255)
    g.rectangle([s(0), s(0), s(600), s(600)], fill=W_)
    g.polygon([(s(170), s(360)), (s(430), s(360)), (s(470), s(520)), (s(130), s(520))], fill=(226, 224, 218, 255), outline=INK, width=s(6))  # kangaroo pocket
    g.line([(s(170), s(360)), (s(140), s(470))], fill=INK, width=s(4)); g.line([(s(430), s(360)), (s(460), s(470))], fill=INK, width=s(4))
    for sx in (-1, 1):   # drawstrings
        g.line([(s(300 + sx * 40), s(40)), (s(300 + sx * 46), s(220))], fill=(60, 56, 60, 255), width=s(8)); g.ellipse([s(300 + sx * 46 - 10), s(215), s(300 + sx * 46 + 10), s(240)], fill=(60, 56, 60, 255))
    g.line([(s(0), s(560)), (s(600), s(560))], fill=INK, width=s(8))   # waist rib
    sp = Image.new('RGBA', im.size, (0, 0, 0, 0)); sg = ImageDraw.Draw(sp); rnd = random.Random(11)
    for cx, cy, w in ((245, 300, 80), (365, 335, 65), (190, 420, 45), (425, 430, 45), (305, 235, 35)):   # soaked patches (irregular)
        for k in range(int(w * 0.9)):
            x, y = cx + rnd.gauss(0, w * 0.45), cy + rnd.gauss(0, w * 0.3); r = rnd.uniform(4, w * 0.22)
            sg.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)], fill=RED)
        for k in range(int(w / 10)):   # drips of different lengths running down
            x = cx + rnd.uniform(-w, w) * 0.7; y0 = cy + rnd.uniform(-5, 20); ln = rnd.uniform(40, 200); ww = rnd.uniform(4, 10); y1 = min(570, y0 + ln)
            sg.polygon([(s(x - ww / 2), s(y0)), (s(x + ww / 2), s(y0)), (s(x + ww * 0.35), s(y1)), (s(x - ww * 0.35), s(y1))], fill=RED)
            sg.ellipse([s(x - ww * 0.6), s(y1 - ww * 0.6), s(x + ww * 0.6), s(y1 + ww * 0.7)], fill=RED)
    for i in range(50):
        x, y, r = rnd.uniform(80, 520), rnd.uniform(100, 520), rnd.uniform(2, 7); sg.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)], fill=RED)
    im.alpha_composite(sp)
    return im.resize((600, 600), Image.LANCZOS)
os.makedirs(D, exist_ok=True)
face().save(os.path.join(D, 'jeff_face.png')); face(True).save(os.path.join(D, 'jeff_face_dead.png'))
hoodie().save(os.path.join(D, 'jeff_hoodie.png'))
print('jjk decals ok')
