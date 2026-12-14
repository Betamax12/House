"""Blink Man textures -> data/tex/*.png (wheel cards, clock, VS badge, labels, house surfaces). Run: python3 tex_blink.py"""
import os, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'data', 'tex'); os.makedirs(D, exist_ok=True)
FB = '/home/user/House/tools/fonts'
def font(sz): return ImageFont.truetype(f'{FB}/LilitaOne.ttf', sz)
def ctext(d, box, txt, f, fill, stroke=0, sfill=None):
    x0, y0, x1, y1 = box; bb = d.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    d.text(((x0 + x1 - (bb[2] - bb[0])) / 2 - bb[0], (y0 + y1 - (bb[3] - bb[1])) / 2 - bb[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
INK = '#16141a'; R = random.Random(213)

# ---------- monster portraits (flat, thick ink, our look) ----------
def head(d, cx, cy, rx, ry, col='#f8f6f2'): d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col, outline=INK, width=9)
def dots(d, cx, cy, sep=40, r=11, col=INK, hi=True):
    for s in (-1, 1):
        d.ellipse((cx + s * sep - r, cy - r * 1.3, cx + s * sep + r, cy + r * 1.3), fill=col)
        if hi: d.ellipse((cx + s * sep - r * 0.35 - 3, cy - r * 0.9, cx + s * sep - r * 0.35 + 5, cy - r * 0.9 + 8), fill='#ffffff')
def portrait(kind):
    im = Image.new('RGBA', (360, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = 180, 190
    if kind == 'blink':     # tall egg head, black eyes, tiny smile, grey suit
        d.polygon([(110, 360), (250, 360), (232, 280), (128, 280)], fill='#7d8088', outline=INK); d.polygon([(170, 280), (190, 280), (184, 360), (176, 360)], fill='#2a2a30')
        head(d, cx, 170, 70, 100); dots(d, cx, 160, 30, 13, hi=False); d.arc((150, 190, 210, 230), 20, 160, fill=INK, width=6)
    elif kind == 'vent':    # grinning face behind vent slats
        d.rectangle((40, 80, 320, 300), fill='#5a5f6a', outline=INK, width=8); head(d, cx, cy, 100, 95, '#e8e4dc')
        dots(d, cx, cy - 20, 40, 12, '#d8342c'); d.chord((110, 170, 250, 270), 0, 180, fill='#5e1a20', outline=INK, width=6)
        for i in range(8): d.rectangle((110 + i * 18, 222, 122 + i * 18, 240), fill='#ffffff')
        for y in range(95, 300, 34): d.rectangle((40, y, 320, y + 12), fill='#3a3f4a')
    elif kind == 'knock':   # a door with a knuckle-face
        d.rectangle((70, 40, 290, 360), fill='#6a3f2a', outline=INK, width=8); d.ellipse((240, 200, 262, 222), fill='#f2c94c')
        head(d, cx, 150, 62, 62, '#e9d8c4'); dots(d, cx, 140, 24, 9); d.line((150, 180, 210, 180), fill=INK, width=6)
        for k in range(3): d.ellipse((120 + k * 40, 250, 150 + k * 40, 280), fill='#e9d8c4', outline=INK, width=5)
    elif kind == 'lamp':    # lamp shade head with a lady face
        d.rectangle((172, 250, 188, 340), fill='#c9a24a'); d.ellipse((130, 330, 230, 356), fill='#c9a24a', outline=INK, width=5)
        d.polygon([(100, 250), (260, 250), (220, 90), (140, 90)], fill='#f2d27a', outline=INK); dots(d, cx, 180, 34, 10, hi=False)
        d.arc((150, 190, 210, 230), 200, 340, fill=INK, width=6); d.ellipse((120, 60, 240, 100), fill='#fff6c8')
    elif kind == 'tooth':   # top hat, pliers grin
        head(d, cx, 210, 90, 85); d.rectangle((110, 40, 250, 130), fill='#2a2428', outline=INK, width=6); d.rectangle((80, 120, 280, 142), fill='#2a2428', outline=INK, width=6)
        dots(d, cx, 195, 34, 10); d.chord((120, 220, 240, 290), 0, 180, fill='#5e1a20', outline=INK, width=6)
        for i in range(5): d.rectangle((132 + i * 20, 252, 146 + i * 20, 268), fill='#ffffff', outline=INK)
    elif kind == 'static':  # old TV head full of snow
        d.rounded_rectangle((60, 70, 300, 290), 26, fill='#5a4a3a', outline=INK, width=8)
        sn = Image.effect_noise((180, 140), 90).convert('RGBA'); im.paste(sn, (90, 100)); d.rectangle((90, 100, 270, 240), outline=INK, width=6)
        dots(d, cx, 160, 36, 12, '#ffffff', hi=False); d.line((140, 300, 110, 340), fill=INK, width=8); d.line((220, 300, 250, 340), fill=INK, width=8)
    elif kind == 'bob':     # Under-Bed Bob
        d.ellipse((40, 140, 320, 330), fill='#7a4fc4', outline=INK, width=9)
        for s in (-1, 1):
            d.line((cx + s * 30, 150, cx + s * 70, 70), fill='#5d3a9e', width=8); d.ellipse((cx + s * 70 - 16, 54, cx + s * 70 + 16, 86), fill='#f5c518', outline=INK, width=5)
            d.ellipse((cx + s * 55 - 40, 140, cx + s * 55 + 40, 220), fill='#ffffff', outline=INK, width=7); d.ellipse((cx + s * 55 - 14, 170, cx + s * 55 + 14, 198), fill=INK)
        d.chord((90, 220, 270, 300), 0, 180, fill='#3a0f22', outline=INK, width=6)
        for i in range(7): d.rectangle((104 + i * 22, 258, 120 + i * 22, 274), fill='#fbf8ee')
        d.polygon([(220, 110), (280, 80), (300, 120), (240, 150)], fill='#d8342c', outline=INK)
    elif kind == 'moth':    # Old Nan Moth: fuzzy wings, glasses, bun
        for s in (-1, 1): d.ellipse((cx + s * 95 - 85, 110, cx + s * 95 + 85, 300), fill='#c9b48a', outline=INK, width=7)
        head(d, cx, 200, 70, 70, '#efe6d2'); d.ellipse((150, 100, 210, 150), fill='#d8d4cc', outline=INK, width=5)
        for s in (-1, 1): d.ellipse((cx + s * 28 - 22, 180, cx + s * 28 + 22, 220), outline=INK, width=6)
        dots(d, cx, 200, 28, 7); d.arc((160, 220, 200, 250), 20, 160, fill=INK, width=5)
    elif kind == 'ned':     # Nightlight Ned: plug-in glow bulb
        d.ellipse((60, 60, 300, 300), fill='#fff1a8'); head(d, cx, 170, 80, 90, '#fff6c8'); d.rectangle((140, 260, 220, 320), fill='#c3cad3', outline=INK, width=6)
        dots(d, cx, 160, 30, 10); d.arc((140, 180, 220, 230), 20, 160, fill=INK, width=7)
    elif kind == 'knight':  # Blanket Knight: quilt cape and pot helmet
        d.polygon([(60, 360), (300, 360), (260, 200), (100, 200)], fill='#3f86c9', outline=INK)
        for i in range(4): d.line((80 + i * 60, 210, 70 + i * 66, 360), fill='#f2c94c', width=5)
        head(d, cx, 170, 70, 70); d.chord((100, 70, 260, 190), 180, 360, fill='#a8adb8', outline=INK, width=7); dots(d, cx, 175, 26, 9); d.line((160, 205, 200, 205), fill=INK, width=6)
    elif kind == 'dog':     # Dream Dog: cloud pup
        for (x, y, r) in ((110, 220, 70), (180, 200, 85), (250, 220, 70), (180, 260, 70)): d.ellipse((x - r, y - r, x + r, y + r), fill='#e8eefc', outline=INK, width=7)
        for x in (140, 220): d.ellipse((x - 9, 190, x + 9, 212), fill=INK)
        d.ellipse((168, 220, 192, 238), fill=INK); d.ellipse((80, 120, 130, 190), fill='#c6d2f0', outline=INK, width=6); d.ellipse((230, 120, 280, 190), fill='#c6d2f0', outline=INK, width=6)
    elif kind == 'cat':     # Closet Cat: huge round eyes in the dark
        d.rectangle((40, 40, 320, 360), fill='#2a2230'); d.polygon([(90, 150), (120, 60), (160, 130)], fill='#3c3048'); d.polygon([(270, 150), (240, 60), (200, 130)], fill='#3c3048')
        d.ellipse((70, 90, 290, 330), fill='#3c3048', outline=INK, width=7)
        for s in (-1, 1): d.ellipse((cx + s * 50 - 34, 160, cx + s * 50 + 34, 230), fill='#f5c518', outline=INK, width=5); d.ellipse((cx + s * 50 - 7, 168, cx + s * 50 + 7, 222), fill=INK)
    return im
HUNT = [('blink', 'THE BLINK MAN'), ('vent', 'VENT GRINNER'), ('knock', 'MR. KNOCK'), ('lamp', 'LAMP LADY'), ('tooth', 'TOOTH COLLECTOR'), ('static', 'STATIC SAM')]
SAVE = [('bob', 'UNDER-BED BOB'), ('moth', 'OLD NAN MOTH'), ('ned', 'NIGHTLIGHT NED'), ('knight', 'BLANKET KNIGHT'), ('dog', 'DREAM DOG'), ('cat', 'CLOSET CAT')]
def wcard(kind, name, col, bg, num):
    im = Image.new('RGB', (400, 560), bg); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 389, 549), 26, outline=col, width=14); d.rounded_rectangle((34, 60, 365, 420), 16, fill='#0e1020', outline=col, width=6)
    im.paste(portrait(kind).resize((320, 320)), (40, 80), portrait(kind).resize((320, 320)))
    ctext(d, (0, 14, 400, 60), '%02d' % num, font(36), col); ctext(d, (20, 430, 380, 530), name, font(44 if len(name) < 13 else 36), '#ffffff')
    im.save(f'{D}/card_{kind}.png')
for i, (k, n) in enumerate(HUNT): wcard(k, n, '#ff3b3b', '#2a0d14', 11 + i * 7)
for i, (k, n) in enumerate(SAVE): wcard(k, n, '#3fa8ff', '#0b1a33', 14 + i * 5)
# ---------- labels / badges ----------
def banner(name, big, small, col, bg):
    im = Image.new('RGBA', (1024, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 40, 1004, 260), 40, fill=bg, outline=col, width=12)
    ctext(d, (0, 50, 1024, 190), big, font(130), col, 6, '#0b0b12'); ctext(d, (0, 180, 1024, 250), small, font(48), '#ffffff'); im.save(f'{D}/{name}.png')
banner('lbl_hunt', 'NIGHTMARE', 'WHAT HUNTS YOU', '#ff3b3b', '#2a0d14'); banner('lbl_save', 'SAVIOR', 'WHAT SAVES YOU', '#3fa8ff', '#0b1a33')
im = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.ellipse((30, 30, 482, 482), fill='#12121c', outline='#ffffff', width=22); ctext(d, (0, 40, 512, 472), 'VS', font(240), '#ffffff', 8, '#ff3b3b'); im.save(f'{D}/vs.png')
im = Image.new('RGBA', (1024, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ctext(d, (0, 0, 1024, 256), 'THE BLINK MAN', font(150), '#ff4b4b', 10, '#140608'); im.save(f'{D}/name_blink.png')
im = Image.new('RGBA', (1024, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ctext(d, (0, 0, 1024, 256), 'UNDER-BED BOB', font(150), '#4fb4ff', 10, '#06101c'); im.save(f'{D}/name_bob.png')
im = Image.new('RGBA', (768, 384), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((10, 10, 758, 374), 30, fill='#f6f1e6', outline=INK, width=14); ctext(d, (0, 20, 768, 260), '2019', font(220), '#d8342c', 6, INK); ctext(d, (0, 250, 768, 360), 'LOST SOCK, FOUND', font(56), INK); im.save(f'{D}/y2019.png')
# alarm clock face: red digital 2:13
im = Image.new('RGB', (512, 256), '#0a0a0e'); d = ImageDraw.Draw(im); ctext(d, (0, 0, 512, 256), '2:13', font(200), '#ff2a2a')
g = im.filter(ImageFilter.GaussianBlur(10)); im = Image.blend(im, g, 0.0); im.paste(Image.blend(g, im, 0.7)); d = ImageDraw.Draw(im); ctext(d, (0, 0, 512, 256), '2:13', font(200), '#ff3a3a')
d.text((440, 40), 'AM', font=font(40), fill='#ff3a3a'); im.save(f'{D}/clock213.png')
# ---------- house surfaces ----------
im = Image.new('RGB', (512, 512), '#4a5a8a'); d = ImageDraw.Draw(im)       # bedroom wallpaper: stars + moons
for i in range(26):
    x, y = R.randint(0, 511), R.randint(0, 511)
    if i % 3: d.regular_polygon((x, y, 12), 5, fill='#7d8fc4')
    else: d.ellipse((x - 12, y - 12, x + 12, y + 12), fill='#7d8fc4'); d.ellipse((x - 4, y - 14, x + 18, y + 8), fill='#4a5a8a')
im.save(f'{D}/starwall.png')
im = Image.new('RGB', (512, 512), '#5a4a6a'); d = ImageDraw.Draw(im)       # hallway: tall vertical stripes
for x in range(0, 512, 64): d.rectangle((x, 0, x + 30, 512), fill='#4c3e5c')
d.rectangle((0, 380, 512, 512), fill='#3a2e40'); d.rectangle((0, 372, 512, 386), fill='#e8dcc4'); im.save(f'{D}/hallwall.png')
im = Image.new('RGB', (512, 512), '#8a5a3a'); d = ImageDraw.Draw(im)       # floorboards
for i in range(8):
    y = i * 64; d.rectangle((0, y, 512, y + 62), fill=['#8a5a3a', '#7d5034', '#94623f'][i % 3]); d.line((0, y + 63, 512, y + 63), fill='#5a3a24', width=3)
    xx = R.randint(40, 470); d.line((xx, y, xx, y + 63), fill='#5a3a24', width=3)
im.save(f'{D}/boards.png')
im = Image.new('RGB', (256, 1024), '#7a2a34'); d = ImageDraw.Draw(im)      # hall runner rug
d.rectangle((14, 0, 242, 1024), outline='#e8b04a', width=10)
for y in range(40, 1024, 120): d.regular_polygon((128, y + 40, 40), 4, fill='#c95a4a', outline='#e8b04a')
im.save(f'{D}/runner.png')
im = Image.new('RGB', (512, 512), '#3a8a8a'); d = ImageDraw.Draw(im)       # round bedroom rug: rings
for r, c in ((250, '#3a8a8a'), (200, '#f2c94c'), (160, '#3a8a8a'), (110, '#e8443c'), (60, '#3a8a8a')): d.ellipse((256 - r, 256 - r, 256 + r, 256 + r), fill=c)
im.save(f'{D}/rug.png')
im = Image.new('RGB', (512, 512), '#f2c94c'); d = ImageDraw.Draw(im)       # quilt
for x in range(0, 512, 128):
    for y in range(0, 512, 128): d.rectangle((x, y, x + 127, y + 127), fill=['#f2c94c', '#3f86c9', '#e8443c', '#5cb85c'][(x // 128 + y // 128) % 4]); d.rectangle((x, y, x + 127, y + 127), outline='#f6f1e6', width=6)
im.save(f'{D}/quilt.png')
im = Image.new('RGB', (512, 256), '#0c1430'); d = ImageDraw.Draw(im)       # night sky through the window
for i in range(60): x, y = R.randint(0, 511), R.randint(0, 255); d.ellipse((x - 2, y - 2, x + 2, y + 2), fill='#dfe8ff')
d.ellipse((360, 40, 440, 120), fill='#f6efcf'); im.save(f'{D}/nightsky.png')
im = Image.new('RGB', (256, 384), '#e8443c'); d = ImageDraw.Draw(im)       # poster: rocket
d.rectangle((0, 0, 255, 383), fill='#1e2a5a'); d.polygon([(128, 40), (170, 160), (170, 280), (86, 280), (86, 160)], fill='#f6f1e6', outline=INK); d.ellipse((108, 150, 148, 190), fill='#3fa8ff', outline=INK, width=4)
d.polygon([(86, 230), (50, 300), (86, 280)], fill='#e8443c'); d.polygon([(170, 230), (206, 300), (170, 280)], fill='#e8443c'); d.polygon([(100, 280), (128, 350), (156, 280)], fill='#f2c94c')
im.save(f'{D}/poster.png')
im = Image.new('RGB', (64, 64), '#000000'); im.save(f'{D}/black.png')
print('tex ok', len(os.listdir(D)))
