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
    for sx in (-1, 1):
        cx = 300 + sx * 78
        g.ellipse([s(cx - 50), s(232), s(cx + 50), s(328)], fill=(20, 14, 20, 255))          # black burnt ring
        g.ellipse([s(cx - 30), s(250), s(cx + 30), s(310)], fill=(252, 252, 250, 255))       # eye white (never closes)
        if stop: g.line([(s(cx - 16), s(264)), (s(cx + 16), s(296))], fill=INK, width=s(9)); g.line([(s(cx + 16), s(264)), (s(cx - 16), s(296))], fill=INK, width=s(9))
        else:
            g.ellipse([s(cx - 9 - sx * 6), s(271), s(cx + 9 - sx * 6), s(289)], fill=INK)   # tiny dot pupil, looking slightly inward
        # thick angled brow (inner end low = menace)
        g.polygon([(s(cx - sx * 22), s(226)), (s(cx + sx * 62), s(190)), (s(cx + sx * 66), s(206)), (s(cx - sx * 20), s(244))], fill=INK)
    # carved grin: wide red mouth up into both cheeks + stitch marks
    pts = []
    for k in range(41):
        t = k / 40; x = 300 + (t - 0.5) * 300; y = 410 + 70 * (1 - (2 * t - 1) ** 2) - 60 * abs(2 * t - 1) ** 3
        pts.append((x, y))
    top = [(x, y - 14 - 22 * (1 - abs((x - 300) / 150)) ) for x, y in pts]
    bot = [(x, y + 8 + 30 * (1 - abs((x - 300) / 150)) ** 1.5) for x, y in pts]
    g.polygon([(s(x), s(y)) for x, y in top + bot[::-1]], fill=DRED, outline=INK, width=s(7))
    for k in range(9):   # teeth row
        x = 230 + k * 17.5; y = 415 + 60 * (1 - ((x - 300) / 150) ** 2) - 6
        g.rectangle([s(x - 7), s(y - 8), s(x + 7), s(y + 8)], fill=(246, 240, 226, 255), outline=INK, width=s(2))
    for x, y in pts[::5]:   # stitches across the cut
        g.line([(s(x - 5), s(y - 26)), (s(x + 5), s(y + 22))], fill=INK, width=s(3))
    g.ellipse([s(290), s(350), s(310), s(362)], fill=(40, 30, 34, 255))   # small nose
    rnd = random.Random(5)
    for i in range(9):   # blood flecks on cheeks
        x, y, r = rnd.uniform(170, 430), rnd.uniform(330, 520), rnd.uniform(5, 12)
        if abs(x - 300) > 60: g.ellipse([s(x - r), s(y - r * 1.4), s(x + r), s(y + r * 1.4)], fill=RED)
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
    for cx, cy, n in ((380, 230, 9), (200, 420, 6), (460, 470, 5)):   # three spatter clusters
        for i in range(n):
            x, y, r = cx + rnd.gauss(0, 45), cy + rnd.gauss(0, 40), rnd.uniform(4, 16)
            sg.ellipse([s(x - r), s(y - r * 0.8), s(x + r), s(y + r * 0.8)], fill=RED)
        sg.ellipse([s(cx - 26), s(cy - 18), s(cx + 26), s(cy + 18)], fill=RED)
        sg.line([(s(cx), s(cy)), (s(cx + 4), s(cy + 70))], fill=RED, width=s(8)); sg.ellipse([s(cx - 3), s(cy + 62), s(cx + 11), s(cy + 78)], fill=RED)
    im.alpha_composite(sp)
    return im.resize((600, 600), Image.LANCZOS)
os.makedirs(D, exist_ok=True)
face().save(os.path.join(D, 'jeff_face.png')); face(True).save(os.path.join(D, 'jeff_face_dead.png'))
hoodie().save(os.path.join(D, 'jeff_hoodie.png'))
print('jjk decals ok')
