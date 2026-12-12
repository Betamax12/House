"""Harvey textures -> data/tex/*.png (cards, letters, ticket, papers, map, walls, floors). Run: python3 tex_harvey.py"""
import os, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'data', 'tex'); os.makedirs(D, exist_ok=True)
FB = '/home/user/House/tools/fonts'
def font(sz, hand=False):
    for n in (['PermanentMarker.ttf', 'LilitaOne.ttf'] if hand else ['LilitaOne.ttf']):
        if os.path.exists(f'{FB}/{n}'): return ImageFont.truetype(f'{FB}/{n}', sz)
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', sz)
def serif(sz):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return font(sz)
def ctext(d, box, txt, f, fill, stroke=0, sfill=None):
    x0, y0, x1, y1 = box; bb = d.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    d.text(((x0 + x1 - (bb[2] - bb[0])) / 2 - bb[0], (y0 + y1 - (bb[3] - bb[1])) / 2 - bb[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
R = random.Random(1977)
def card(name, big, small, bg='#f2e6c8', ink='#2b2230', acc='#c23a32'):
    im = Image.new('RGB', (512, 256), bg); d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 503, 247), outline=ink, width=10); ctext(d, (0, 14, 512, 168), big, font(132), ink); ctext(d, (0, 160, 512, 240), small, font(50), acc); im.save(f'{D}/{name}.png')
card('y1977', '1977', 'NEW YORK'); card('y1979', '1979', 'TWO YEARS LATER')
# name card
im = Image.new('RGB', (1024, 256), '#2b2230'); d = ImageDraw.Draw(im)
d.rectangle((10, 10, 1013, 245), outline='#f2d27a', width=8); ctext(d, (0, 20, 1024, 160), 'DAVID BERKOWITZ', font(104), '#ffffff'); ctext(d, (0, 150, 1024, 236), 'POSTAL WORKER, 24', font(54), '#f2d27a')
im.save(f'{D}/namecard.png')
# envelope + letter (scrawled block capitals, illustrative)
def paper(w, h, col='#f4efe2'):
    im = Image.new('RGB', (w, h), col); d = ImageDraw.Draw(im)
    for y in range(60, h, 46): d.line((30, y, w - 30, y), fill='#c9d4e6', width=2)
    return im, d
im, d = paper(512, 640); f = font(58, True)
for i, ln in enumerate(['DEAR', 'CAPTAIN...', '', '', '']): d.text((50, 50 + i * 80), ln, font=f, fill='#1e2a5a')
for i in range(4): d.line((50, 300 + i * 46, 50 + R.randint(260, 420), 300 + i * 46 + R.randint(-4, 4)), fill='#1e2a5a', width=6)
ctext(d, (0, 500, 512, 620), 'SON OF SAM', font(78, True), '#1e2a5a'); im.save(f'{D}/letter.png')
im, d = paper(512, 640, '#f6f2e8'); f = font(70, True)
d.text((50, 60), 'DOCTOR,', font=f, fill='#1e2a5a')
for i in range(3): d.line((50, 200 + i * 46, 50 + R.randint(280, 420), 200 + i * 46), fill='#1e2a5a', width=6)
ctext(d, (0, 340, 512, 470), 'I MADE IT UP.', font(74, True), '#c23a32'); ctext(d, (0, 480, 512, 600), '- D.B.', font(60, True), '#1e2a5a'); im.save(f'{D}/hoax.png')
im = Image.new('RGB', (512, 256), '#efe4c6'); d = ImageDraw.Draw(im); d.rectangle((6, 6, 505, 249), outline='#b8a77a', width=6)
d.polygon([(6, 6), (256, 140), (505, 6)], outline='#b8a77a'); d.line((6, 6, 256, 140, 505, 6), fill='#b8a77a', width=5)
d.rectangle((400, 24, 480, 100), fill='#c23a32'); ctext(d, (40, 150, 380, 230), 'POLICE CAPTAIN', font(40), '#1e2a5a'); im.save(f'{D}/envelope.png')
# parking ticket
im = Image.new('RGB', (256, 512), '#fff7c2'); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 255, 90), fill='#d8342c'); ctext(d, (0, 0, 256, 90), 'PARKING', font(52), '#ffffff')
ctext(d, (0, 96, 256, 160), 'VIOLATION', font(40), '#d8342c')
for i in range(6): d.line((24, 190 + i * 44, 232, 190 + i * 44), fill='#9a9070', width=3)
ctext(d, (0, 420, 256, 500), 'NYC', font(64), '#2b2230'); im.save(f'{D}/ticket.png')
# newspapers (illustrative headlines)
def news(name, head, sub):
    im = Image.new('RGB', (512, 680), '#f1ecdf'); d = ImageDraw.Draw(im)
    ctext(d, (0, 10, 512, 80), 'THE DAILY CITY', serif(48), '#222222'); d.line((20, 86, 492, 86), fill='#222', width=4)
    y = 100
    for ln in head.split('|'): ctext(d, (0, y, 512, y + 120), ln, font(108), '#111111'); y += 118
    ctext(d, (0, y, 512, y + 60), sub, serif(24), '#c23a32'); y += 80
    for col in range(3):
        for i in range(10): d.line((24 + col * 162, y + i * 24, 24 + col * 162 + R.randint(110, 146), y + i * 24), fill='#8a8a8a', width=6)
    im.save(f'{D}/{name}.png')
news('news1', 'CITY|IN FEAR', 'GUNMAN STILL AT LARGE'); news('news2', 'DEMON|DOG?!', 'SUSPECT BLAMES NEIGHBOR\'S PET')
# police map: stylised boroughs on blue water with grid
im = Image.new('RGB', (1024, 768), '#9cc3dc'); d = ImageDraw.Draw(im)
for poly in ([(120, 80), (330, 60), (380, 300), (250, 420), (140, 330)], [(400, 120), (720, 90), (860, 260), (640, 360), (420, 300)],
             [(300, 440), (560, 380), (700, 560), (520, 700), (320, 640)], [(720, 400), (980, 380), (960, 640), (760, 690)]):
    d.polygon(poly, fill='#efe6cf', outline='#7a6a4a')
for x in range(0, 1024, 64): d.line((x, 0, x, 768), fill='#b9d4e6', width=1)
for y in range(0, 768, 64): d.line((0, y, 1024, y), fill='#b9d4e6', width=1)
ctext(d, (0, 700, 1024, 768), 'NEW YORK CITY', font(46), '#1e2a5a'); im.save(f'{D}/map.png')
# brownstone facade: brick with window grid (windows are separate emissive panes in 3D)
im = Image.new('RGB', (512, 512), '#7a3f30'); d = ImageDraw.Draw(im)
for y in range(0, 512, 16):
    o = 0 if (y // 16) % 2 == 0 else 16
    for x in range(-o, 512, 32): d.rectangle((x + 1, y + 1, x + 30, y + 14), fill=R.choice(['#7d4232', '#73392b', '#86493a', '#6e3628']))
im.filter(ImageFilter.GaussianBlur(0.6)).save(f'{D}/brick.png')
# sidewalk + asphalt
im = Image.new('RGB', (512, 512), '#9a958c'); d = ImageDraw.Draw(im)
for i in range(0, 512, 128): d.line((i, 0, i, 512), fill='#7d786f', width=4); d.line((0, i, 512, i), fill='#7d786f', width=4)
for _ in range(500): x, y = R.randrange(512), R.randrange(512); d.point((x, y), fill='#86817a')
im.save(f'{D}/walk.png')
im = Image.new('RGB', (512, 512), '#3a3a40'); d = ImageDraw.Draw(im)
for _ in range(2500): x, y = R.randrange(512), R.randrange(512); d.point((x, y), fill=R.choice(['#44444b', '#323238']))
im.save(f'{D}/asphalt.png')
# kid's bedroom wallpaper (stars) + wood floor
im = Image.new('RGB', (512, 512), '#3c5a8a'); d = ImageDraw.Draw(im)
for _ in range(40):
    x, y = R.randrange(512), R.randrange(512); r = R.randint(5, 10)
    d.polygon([(x + r * math.cos(a * math.pi / 5 - math.pi / 2) * (1 if a % 2 == 0 else 0.45), y + r * math.sin(a * math.pi / 5 - math.pi / 2) * (1 if a % 2 == 0 else 0.45)) for a in range(10)], fill='#f2d27a')
im.save(f'{D}/kidwall.png')
im = Image.new('RGB', (512, 512), '#b07a48'); d = ImageDraw.Draw(im)
for y in range(0, 512, 64):
    d.rectangle((0, y, 512, y + 62), fill=R.choice(['#b07a48', '#a8703f', '#ba8452'])); d.line((0, y + 63, 512, y + 63), fill='#7a4f2a', width=3)
    for _ in range(3): x = R.randrange(512); d.line((x, y, x, y + 62), fill='#7a4f2a', width=3)
im.save(f'{D}/wood.png')
# office wall (70s green-grey panel) + linoleum
im = Image.new('RGB', (512, 512), '#8fa392'); d = ImageDraw.Draw(im)
for x in range(0, 512, 128): d.line((x, 0, x, 512), fill='#7a8e7d', width=6)
d.rectangle((0, 380, 512, 512), fill='#6f8472'); im.save(f'{D}/offwall.png')
im = Image.new('RGB', (512, 512), '#cfc6b2'); d = ImageDraw.Draw(im)
for i in range(4):
    for j in range(4):
        if (i + j) % 2: d.rectangle((i * 128, j * 128, i * 128 + 127, j * 128 + 127), fill='#b8ad96')
im.save(f'{D}/lino.png')
# rocket poster + diploma + HARVEY doghouse sign + yard fence + grass
im = Image.new('RGB', (256, 384), '#1e2a5a'); d = ImageDraw.Draw(im)
d.polygon([(128, 40), (168, 150), (168, 260), (88, 260), (88, 150)], fill='#e8443c'); d.ellipse((108, 140, 148, 180), fill='#9cc3dc')
d.polygon([(88, 220), (60, 290), (88, 270)], fill='#f2d27a'); d.polygon([(168, 220), (196, 290), (168, 270)], fill='#f2d27a')
d.polygon([(100, 262), (128, 340), (156, 262)], fill='#ffb43a'); im.save(f'{D}/poster.png')
im = Image.new('RGB', (384, 256), '#f6efdc'); d = ImageDraw.Draw(im); d.rectangle((10, 10, 373, 245), outline='#a8823a', width=8)
ctext(d, (0, 30, 384, 110), 'DIPLOMA', serif(56), '#3a2a1a'); ctext(d, (0, 120, 384, 170), 'PSYCHIATRY', serif(30), '#6e1f24'); d.ellipse((160, 180, 224, 240), fill='#c23a32'); im.save(f'{D}/diploma.png')
im = Image.new('RGB', (512, 160), '#f6efdc'); d = ImageDraw.Draw(im); d.rectangle((6, 6, 505, 153), outline='#5a3420', width=8)
ctext(d, (0, 0, 512, 160), 'HARVEY', font(110, True), '#c23a32'); im.save(f'{D}/harveysign.png')
im = Image.new('RGB', (512, 512), '#5f9a45'); d = ImageDraw.Draw(im)
for _ in range(3000): x, y = R.randrange(512), R.randrange(512); d.line((x, y, x + R.randint(-2, 2), y - R.randint(3, 7)), fill=R.choice(['#4f8a3a', '#6aa850', '#58923f']))
im.save(f'{D}/grass.png')
# night skyline for windows (alpha-free, unlit)
im = Image.new('RGB', (1024, 512), '#1a2140'); d = ImageDraw.Draw(im)
for _ in range(90): x, y = R.randrange(1024), R.randrange(260); d.point((x, y), fill='#ffffff')
d.ellipse((780, 60, 860, 140), fill='#f6efcf')
x = 0
while x < 1024:
    w = R.randint(50, 110); h = R.randint(140, 380); d.rectangle((x, 512 - h, x + w, 512), fill=R.choice(['#232a4a', '#2a3152', '#1f2544']))
    for wy in range(512 - h + 12, 500, 22):
        for wx in range(x + 8, x + w - 8, 16):
            if R.random() < 0.35: d.rectangle((wx, wy, wx + 7, wy + 10), fill='#f6d27a')
    x += w + R.randint(2, 10)
im.save(f'{D}/skyline.png')
# person silhouette (alpha) for the shadow on the wall: hat-less round head, coat, hands in pockets
im = Image.new('RGBA', (256, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.ellipse((88, 20, 168, 100), fill=(10, 8, 14, 230)); d.polygon([(70, 120), (186, 120), (206, 380), (50, 380)], fill=(10, 8, 14, 230))
d.rectangle((84, 380, 116, 500), fill=(10, 8, 14, 230)); d.rectangle((140, 380, 172, 500), fill=(10, 8, 14, 230))
im.filter(ImageFilter.GaussianBlur(4)).save(f'{D}/shadowman.png')
print('tex ok', len(os.listdir(D)))
