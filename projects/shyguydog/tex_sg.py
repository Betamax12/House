"""SCP-096 vs Smile Dog textures -> data/tex/*.png (wheel cards, clock, VS badge, labels, house surfaces). Run: python3 tex_blink.py"""
import os, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'data', 'tex'); os.makedirs(D, exist_ok=True)
FB = '/home/user/House/tools/fonts'
def font(sz): return ImageFont.truetype(f'{FB}/LilitaOne.ttf', sz)
def ctext(d, box, txt, f, fill, stroke=0, sfill=None):
    x0, y0, x1, y1 = box; bb = d.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    d.text(((x0 + x1 - (bb[2] - bb[0])) / 2 - bb[0], (y0 + y1 - (bb[3] - bb[1])) / 2 - bb[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
INK = '#16141a'; R = random.Random(307)

# ---------- monster portraits (flat, thick ink, our look) ----------
def head(d, cx, cy, rx, ry, col='#f8f6f2'): d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col, outline=INK, width=9)
def dots(d, cx, cy, sep=40, r=11, col=INK, hi=True):
    for s in (-1, 1):
        d.ellipse((cx + s * sep - r, cy - r * 1.3, cx + s * sep + r, cy + r * 1.3), fill=col)
        if hi: d.ellipse((cx + s * sep - r * 0.35 - 3, cy - r * 0.9, cx + s * sep - r * 0.35 + 5, cy - r * 0.9 + 8), fill='#ffffff')
def portrait(kind):
    im = Image.new('RGBA', (360, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = 180, 190
    if kind == 'slender':   # blank egg head, black suit, white shirt, tie, tentacles
        for s_ in (-1, 1):
            for k in range(2): d.line([(cx + s_ * 40, 280), (cx + s_ * (90 + k * 40), 200 - k * 50), (cx + s_ * (120 + k * 30), 120 - k * 50)], fill='#141418', width=14 - 4 * k, joint='curve')
        d.polygon([(110, 360), (250, 360), (232, 270), (128, 270)], fill='#17171c', outline=INK); d.polygon([(165, 270), (195, 270), (180, 330)], fill='#f6f3ee'); d.polygon([(175, 272), (185, 272), (183, 330), (177, 330)], fill='#0d0d10')
        head(d, cx, 160, 62, 105)
    elif kind == 'rake':    # The Rake: pale, hairless, crouching, long claws, black eyes
        d.ellipse((70, 200, 290, 340), fill='#cfcac0', outline=INK, width=8); head(d, cx, 150, 72, 82, '#d8d2c6')
        for s_ in (-1, 1): d.ellipse((cx + s_ * 30 - 16, 120, cx + s_ * 30 + 16, 160), fill=INK)
        d.line((150, 200, 210, 200), fill=INK, width=5)
        for s_ in (-1, 1):
            for k in range(3): d.line((cx + s_ * (90 + k * 14), 300, cx + s_ * (110 + k * 18), 355), fill=INK, width=5)
    elif kind == 'scp096':  # SCP-096: pale stretched bald head, glowing white eyes, jaw dropped to the chest
        d.polygon([(70, 360), (290, 360), (250, 280), (110, 280)], fill='#e7e0e0', outline=INK)
        for s_ in (-1, 1): d.line([(cx + s_ * 60, 290), (cx + s_ * 80, 360)], fill='#b9a9b0', width=5)
        d.ellipse((cx - 48, 175, cx + 48, 355), fill='#f1ecea', outline=INK, width=8)
        head(d, cx, 140, 70, 98, '#f1ecea')
        for s_ in (-1, 1):
            d.ellipse((cx + s_ * 30 - 24, 100, cx + s_ * 30 + 24, 140), fill='#6c5a76'); d.ellipse((cx + s_ * 30 - 14, 108, cx + s_ * 30 + 14, 132), fill='#f4ffff', outline=INK, width=4)
        d.ellipse((cx - 30, 170, cx + 30, 345), fill='#1a0a10', outline=INK, width=6); d.ellipse((cx - 18, 270, cx + 18, 335), fill='#a04656')
        for k in range(3): d.arc((cx - 40 + k * 4, 50 + k * 14, cx + 40 - k * 4, 90 + k * 14), 200, 340, fill='#a8909c', width=4)
    elif kind == 'scp173':  # SCP-173: concrete peanut statue with spray-paint face
        d.ellipse((110, 150, 250, 360), fill='#b8ad98', outline=INK, width=8); head(d, cx, 120, 62, 72, '#c4b8a2')
        d.ellipse((140, 90, 220, 150), fill='#6a8a3a'); d.ellipse((150, 100, 168, 118), fill='#c8323a'); d.ellipse((192, 100, 210, 118), fill='#c8323a')
        d.line((150, 140, 210, 140), fill='#c8323a', width=6)
        for s_ in (-1, 1): d.line((cx + s_ * 60, 230, cx + s_ * 110, 330), fill='#b8ad98', width=16)
    elif kind == 'smiledog':   # Smile Dog: dark husky fur, white mask, red lips, huge human teeth, ringed eyes
        d.ellipse((50, 60, 310, 330), fill='#33221b', outline=INK, width=8)
        for s_ in (-1, 1): d.ellipse((cx + s_ * 105 - 40, 120, cx + s_ * 105 + 40, 330), fill='#33221b', outline=INK, width=6)
        d.ellipse((85, 95, 275, 335), fill='#f4ede4'); d.polygon([(168, 70), (192, 70), (184, 170), (176, 170)], fill='#33221b')
        for s_ in (-1, 1): d.ellipse((cx + s_ * 42 - 20, 150, cx + s_ * 42 + 20, 186), fill='#faeed7', outline=INK, width=5); d.ellipse((cx + s_ * 42 - 4, 164, cx + s_ * 42 + 4, 172), fill=INK)
        d.ellipse((165, 195, 195, 215), fill='#a8675a', outline=INK, width=3)
        d.chord((70, 180, 290, 320), 0, 180, fill='#c41e1e', outline=INK, width=6); d.chord((92, 200, 268, 300), 0, 180, fill='#3c0a10')
        for i in range(9): d.rectangle((98 + i * 18, 250, 113 + i * 18, 280 - abs(i - 4) * 2), fill='#f6eed2', outline=INK)
    elif kind == 'smiledog_old':
        for s_ in (-1, 1): d.polygon([(cx + s_ * 40, 110), (cx + s_ * 100, 30), (cx + s_ * 110, 130)], fill='#8a8f98', outline=INK)
        d.ellipse((60, 80, 300, 320), fill='#8a8f98', outline=INK, width=8); d.ellipse((100, 160, 260, 320), fill='#f2f0ea')
        dots(d, cx, 160, 50, 12); d.chord((90, 190, 270, 290), 0, 180, fill='#5e1a20', outline=INK, width=6)
        for i in range(9): d.polygon([(100 + i * 18, 240), (116 + i * 18, 240), (108 + i * 18, 258)], fill='#ffffff')
        d.ellipse((165, 190, 195, 210), fill=INK)
    elif kind == 'siren':   # Siren Head: thin tall body, two speaker horns for a head
        d.rectangle((168, 150, 192, 360), fill='#7a6650', outline=INK, width=4); d.line((180, 140, 180, 60), fill='#7a6650', width=10)
        for s_ in (-1, 1): d.polygon([(180, 70), (cx + s_ * 120, 30), (cx + s_ * 120, 120)], fill='#5a5048', outline=INK); d.ellipse((cx + s_ * 120 - 18, 30, cx + s_ * 120 + 18, 120), fill='#1a1a1a', outline=INK, width=5)
        d.line((180, 200, 100, 330), fill='#7a6650', width=8); d.line((180, 200, 260, 330), fill='#7a6650', width=8)
    elif kind == 'momo':    # Momo: bird body, bulging eyes, wide grin, long black hair
        d.polygon([(70, 360), (290, 360), (250, 250), (110, 250)], fill='#c9a46a', outline=INK)
        d.ellipse((80, 50, 280, 300), fill='#141414'); head(d, cx, 175, 72, 85, '#e6ddd0')
        for s_ in (-1, 1): d.ellipse((cx + s_ * 34 - 26, 130, cx + s_ * 34 + 26, 182), fill='#ffffff', outline=INK, width=6); d.ellipse((cx + s_ * 34 - 7, 150, cx + s_ * 34 + 7, 164), fill=INK)
        d.arc((115, 170, 245, 250), 10, 170, fill=INK, width=7)
    elif kind == 'hatman':  # The Hat Man: a shadow in a wide-brim hat
        d.polygon([(110, 360), (250, 360), (230, 180), (130, 180)], fill='#050508'); head(d, cx, 150, 52, 58, '#0a0a10')
        d.ellipse((70, 90, 290, 130), fill='#050508'); d.rectangle((120, 30, 240, 110), fill='#050508')
        for s_ in (-1, 1): d.ellipse((cx + s_ * 20 - 6, 150, cx + s_ * 20 + 6, 160), fill='#d8342c')
    elif kind == 'jeff':    # white face, ringed eyes, stitched grin, black hair, white hoodie
        d.polygon([(80, 360), (280, 360), (250, 270), (110, 270)], fill='#efeeea', outline=INK)
        head(d, cx, 175, 88, 88)
        d.chord((88, 70, 272, 170), 180, 360, fill='#121214'); [d.polygon([(100 + k * 30, 112), (112 + k * 30, 62), (124 + k * 30, 112)], fill='#121214') for k in range(6)]
        for s_ in (-1, 1):
            d.ellipse((cx + s_ * 34 - 24, 150, cx + s_ * 34 + 24, 196), fill='#ffffff', outline=INK, width=7); d.ellipse((cx + s_ * 34 - 5, 168, cx + s_ * 34 + 5, 178), fill=INK)
        d.chord((108, 170, 252, 250), 0, 180, fill='#3a1220', outline=INK, width=6)
        for i in range(7): d.polygon([(118 + i * 18, 211), (132 + i * 18, 211), (125 + i * 18, 224)], fill='#ffffff')
        for s_ in (-1, 1):
            for k in range(2): x = cx + s_ * (78 + k * 10); d.line((x - 4, 198, x + 4, 214), fill=INK, width=4)
    elif kind == 'eyeless':  # Eyeless Jack: blue mask with empty black eye holes, black hoodie
        d.polygon([(80, 360), (280, 360), (250, 270), (110, 270)], fill='#22242c', outline=INK); d.ellipse((80, 50, 280, 290), fill='#22242c')
        head(d, cx, 175, 78, 92, '#3d63b8')
        for s_ in (-1, 1): d.ellipse((cx + s_ * 32 - 20, 140, cx + s_ * 32 + 20, 185), fill='#050507'); d.line((cx + s_ * 32, 185, cx + s_ * 32, 225), fill='#050507', width=7)
        d.line((150, 240, 210, 240), fill=INK, width=5)
    elif kind == 'ljack':   # Laughing Jack: monochrome clown, striped, cone nose, grin
        for i in range(6): d.rectangle((80 + i * 34, 270, 114 + i * 34, 360), fill=['#f2f0ea', '#141414'][i % 2])
        head(d, cx, 170, 82, 90, '#e8e8e8'); d.polygon([(cx, 165), (cx + 70, 195), (cx, 190)], fill='#bdbdbd', outline=INK)
        for s_ in (-1, 1): d.ellipse((cx + s_ * 32 - 14, 128, cx + s_ * 32 + 14, 158), fill=INK)
        d.arc((120, 180, 240, 250), 10, 170, fill=INK, width=7); d.polygon([(110, 90), (150, 30), (180, 85)], fill='#141414'); d.polygon([(250, 90), (210, 30), (180, 85)], fill='#141414')
    elif kind == 'toby':    # Ticci Toby: orange goggles, face mask, brown hair, hatchet
        d.polygon([(80, 360), (280, 360), (250, 270), (110, 270)], fill='#4a6a8a', outline=INK); head(d, cx, 175, 78, 85)
        d.chord((98, 80, 262, 180), 180, 360, fill='#6a4a2a')
        for s_ in (-1, 1): d.ellipse((cx + s_ * 32 - 24, 145, cx + s_ * 32 + 24, 190), fill='#f08a2a', outline=INK, width=7)
        d.line((100, 167, 260, 167), fill=INK, width=6); d.rounded_rectangle((128, 200, 232, 250), 16, fill='#3a3a40', outline=INK, width=5)
        d.line((290, 360, 300, 230), fill='#6a4a2a', width=10); d.polygon([(285, 230), (330, 210), (330, 260)], fill='#bfc4cc', outline=INK)
    elif kind == 'masky':   # Masky: white mask, black eyes and brows, red lips
        d.polygon([(80, 360), (280, 360), (250, 270), (110, 270)], fill='#c9a23a', outline=INK); d.chord((92, 70, 268, 180), 180, 360, fill='#4a3a2a')
        head(d, cx, 175, 76, 88, '#f6f6f2')
        for s_ in (-1, 1): d.ellipse((cx + s_ * 30 - 14, 145, cx + s_ * 30 + 14, 175), fill=INK); d.line((cx + s_ * 14, 128, cx + s_ * 48, 120), fill=INK, width=8)
        d.ellipse((158, 212, 202, 232), fill='#c8323a', outline=INK, width=3)
    elif kind == 'mary':    # Bloody Mary: a woman with long black hair in the mirror
        d.ellipse((60, 30, 300, 340), fill='#7a8a96', outline='#c9a24a', width=16); d.ellipse((110, 80, 250, 330), fill='#141414')
        head(d, cx, 180, 54, 66, '#e8e4ea')
        for s_ in (-1, 1): d.ellipse((cx + s_ * 22 - 9, 165, cx + s_ * 22 + 9, 185), fill=INK)
        d.line((165, 215, 195, 215), fill=INK, width=4); d.line((95, 80, 125, 60), fill='#ffffff', width=5)
    return im
HUNT = [('scp096', 'SCP-096'), ('rake', 'THE RAKE'), ('slender', 'SLENDER MAN'), ('scp173', 'SCP-173'), ('momo', 'MOMO'), ('hatman', 'THE HAT MAN')]
SAVE = [('smiledog', 'SMILE DOG'), ('jeff', 'JEFF THE KILLER'), ('eyeless', 'EYELESS JACK'), ('ljack', 'LAUGHING JACK'), ('toby', 'TICCI TOBY'), ('mary', 'BLOODY MARY')]
def wcard(kind, name, col, bg, num):
    im = Image.new('RGB', (400, 560), bg); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 389, 549), 26, outline=col, width=14); d.rounded_rectangle((34, 60, 365, 420), 16, fill='#0e1020', outline=col, width=6)
    im.paste(portrait(kind).resize((320, 320)), (40, 80), portrait(kind).resize((320, 320)))
    ctext(d, (0, 14, 400, 60), '%02d' % num, font(36), col); ctext(d, (20, 430, 380, 530), name, font(44 if len(name) < 13 else 34), '#ffffff')
    im.save(f'{D}/card_{kind}.png')
for i, (k, n) in enumerate(HUNT): wcard(k, n, '#ff3b3b', '#2a0d14', 13 + i * 6)
for i, (k, n) in enumerate(SAVE): wcard(k, n, '#3fa8ff', '#0b1a33', 16 + i * 4)
def banner(name, big, small, col, bg):
    im = Image.new('RGBA', (1024, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 40, 1004, 260), 40, fill=bg, outline=col, width=12)
    ctext(d, (0, 50, 1024, 190), big, font(130), col, 6, '#0b0b12'); ctext(d, (0, 180, 1024, 250), small, font(48), '#ffffff'); im.save(f'{D}/{name}.png')
banner('lbl_hunt', 'NIGHTMARE', 'WHAT HUNTS YOU', '#ff3b3b', '#2a0d14'); banner('lbl_save', 'FIGHTER', 'WHAT FIGHTS FOR YOU', '#3fa8ff', '#0b1a33')
im = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.ellipse((30, 30, 482, 482), fill='#12121c', outline='#ffffff', width=22); ctext(d, (0, 40, 512, 472), 'VS', font(240), '#ffffff', 8, '#ff3b3b'); im.save(f'{D}/vs.png')
for nm, txt, col, sc in (('name_096', 'SCP-096', '#ff4b4b', '#140608'), ('name_dog', 'SMILE DOG', '#4fb4ff', '#06101c')):
    im = Image.new('RGBA', (1024, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ctext(d, (0, 0, 1024, 256), txt, font(150 if len(txt) < 13 else 120), col, 10, sc); im.save(f'{D}/{nm}.png')
im = Image.new('RGBA', (768, 384), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((10, 10, 758, 374), 30, fill='#f6f1e6', outline=INK, width=14); ctext(d, (0, 20, 768, 260), 'WINNER:', font(130), INK); ctext(d, (0, 210, 768, 360), 'SCP-096', font(130), '#e8243a', 6, INK); im.save(f'{D}/winner.png')
im = Image.new('RGB', (512, 256), '#0a0a0e'); d = ImageDraw.Draw(im); ctext(d, (0, 0, 512, 256), '3:33', font(200), '#ff3a3a'); d.text((440, 40), 'AM', font=font(40), fill='#ff3a3a'); im.save(f'{D}/clock307.png')
# glitch overlay: RGB-split bars + snow (alpha)
for k in range(3):
    im = Image.new('RGBA', (270, 480), (0, 0, 0, 0)); d = ImageDraw.Draw(im); RR = random.Random(k * 7 + 1)
    for i in range(18):
        y = RR.randint(0, 470); h = RR.randint(3, 26); x = RR.randint(-60, 60)
        d.rectangle((x, y, x + 270, y + h), fill=[(255, 40, 80, 110), (40, 220, 255, 110), (255, 255, 255, 80), (10, 10, 14, 150)][i % 4])
    sn = Image.effect_noise((270, 480), 120).convert('L').point(lambda v: 60 if v > 200 else 0); im.putalpha(Image.composite(Image.new('L', im.size, 140), im.split()[3], sn) if False else im.split()[3])
    im.save(f'{D}/glitch{k}.png')
# ---------- house surfaces ----------
im = Image.new('RGB', (512, 512), '#3e5e58'); d = ImageDraw.Draw(im)       # bedroom wallpaper: stars + moons
for i in range(26):
    x, y = R.randint(0, 511), R.randint(0, 511)
    if i % 3: d.regular_polygon((x, y, 12), 5, fill='#5f8a80')
    else: d.polygon([(x - 16, y + 10), (x, y - 14), (x + 16, y + 10)], fill='#5f8a80')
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
for r, c in ((250, '#8a3a5a'), (200, '#f2c94c'), (160, '#8a3a5a'), (110, '#3fa8ff'), (60, '#8a3a5a')): d.ellipse((256 - r, 256 - r, 256 + r, 256 + r), fill=c)
im.save(f'{D}/rug.png')
im = Image.new('RGB', (512, 512), '#f2c94c'); d = ImageDraw.Draw(im)       # quilt
for x in range(0, 512, 128):
    for y in range(0, 512, 128): d.rectangle((x, y, x + 127, y + 127), fill=['#f2c94c', '#3f86c9', '#e8443c', '#5cb85c'][(x // 128 + y // 128) % 4]); d.rectangle((x, y, x + 127, y + 127), outline='#f6f1e6', width=6)
im.save(f'{D}/quilt.png')
im = Image.new('RGB', (512, 256), '#0c1430'); d = ImageDraw.Draw(im)       # night sky through the window
for i in range(60): x, y = R.randint(0, 511), R.randint(0, 255); d.ellipse((x - 2, y - 2, x + 2, y + 2), fill='#dfe8ff')
d.ellipse((360, 40, 440, 120), fill='#f6efcf'); im.save(f'{D}/nightsky.png')
def poster(name, draw):
    im = Image.new('RGBA', (256, 384), (0, 0, 0, 255)); d = ImageDraw.Draw(im); draw(d); im.save(f'{D}/{name}.png')
    RR = random.Random(len(name)); t = im.copy(); m = Image.new('L', t.size, 255); dm = ImageDraw.Draw(m)
    for k in range(4):   # four claw slashes cut right through
        x0 = 30 + k * 55 + RR.randint(-8, 8); dm.polygon([(x0, -10), (x0 + 22, -10), (x0 + 70, 394), (x0 + 44, 394)], fill=0)
    t.putalpha(m); t = t.rotate(4, resample=Image.BICUBIC); t.save(f'{D}/{name}_torn.png')
def p_dino(d):
    d.rectangle((0, 0, 255, 383), fill='#2a6a4a'); d.ellipse((40, 150, 210, 280), fill='#9ad26a', outline=INK, width=6); d.ellipse((150, 80, 230, 160), fill='#9ad26a', outline=INK, width=6)
    d.ellipse((196, 104, 208, 116), fill=INK); [d.polygon([(60 + k * 30, 160), (75 + k * 30, 125), (90 + k * 30, 160)], fill='#f2c94c', outline=INK) for k in range(4)]; ctext(d, (0, 300, 256, 370), 'RAWR', font(60), '#f2c94c', 3, INK)
def p_band(d):
    d.rectangle((0, 0, 255, 383), fill='#141414'); d.polygon([(128, 60), (220, 200), (36, 200)], fill='#e8443c', outline='#ffffff'); ctext(d, (0, 220, 256, 300), 'SKULL', font(62), '#ffffff'); ctext(d, (0, 290, 256, 360), 'RADIO', font(62), '#e8443c')
def p_space(d):
    d.rectangle((0, 0, 255, 383), fill='#1e2a5a'); d.ellipse((50, 90, 210, 250), fill='#e8a23a', outline=INK, width=6); d.arc((20, 140, 240, 200), 0, 360, fill='#f6f1e6', width=8)
    for i in range(30): x, y = R.randint(0, 255), R.randint(0, 383); d.ellipse((x - 2, y - 2, x + 2, y + 2), fill='#ffffff')
    ctext(d, (0, 290, 256, 360), 'SATURN', font(54), '#f6f1e6', 3, INK)
poster('pdino', p_dino); poster('pband', p_band); poster('pspace', p_space)
# forest silhouette behind the window (alpha)
im = Image.new('RGBA', (1024, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for i in range(16):
    x = i * 68 + R.randint(-20, 20); h = R.randint(220, 420); d.rectangle((x - 8, 512 - h * 0.35, x + 8, 512), fill='#070a14')
    for k in range(5): w = 70 - k * 12; y = 512 - h * (0.3 + k * 0.15); d.polygon([(x - w, y), (x + w, y), (x, y - h * 0.22)], fill='#070a14')
im.save(f'{D}/trees.png')
im = Image.new('RGB', (64, 64), '#000000'); im.save(f'{D}/black.png')
import shutil; shutil.copy(f'{D}/black.png', f'{D}/black2.png')
# TV static (opaque tile) + mirror glass + cracked glass
for k in range(3):
    im = Image.effect_noise((256, 256), 160).convert('L').point(lambda v: 255 if v > 150 else (120 if v > 110 else 20)).convert('RGB'); im.save(f'{D}/static{k}.png')
im = Image.new('RGB', (256, 320), '#26364a'); d = ImageDraw.Draw(im)
for k in range(5): d.line((40 + k * 50, 0, k * 50 - 60, 320), fill='#3a5068', width=14)
im.save(f'{D}/mirror.png')
# the pale face in the mirror (alpha): dark room behind, 096's head and shoulders, ghostly blur
im = Image.new('RGBA', (256, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = 128
d.polygon([(40, 320), (216, 320), (196, 240), (60, 240)], fill=(226, 218, 220, 255))
d.ellipse((cx - 30, 170, cx + 30, 300), fill=(238, 232, 230, 255))
d.ellipse((cx - 48, 60, cx + 48, 200), fill=(242, 238, 236, 255), outline=(20, 16, 22, 255), width=5)
for s_ in (-1, 1): d.ellipse((cx + s_ * 21 - 16, 105, cx + s_ * 21 + 16, 133), fill=(105, 85, 115, 255)); d.ellipse((cx + s_ * 21 - 9, 111, cx + s_ * 21 + 9, 127), fill=(240, 255, 255, 255))
d.line((cx - 18, 168, cx + 18, 170), fill=(20, 16, 22, 255), width=4)
im = im.filter(ImageFilter.GaussianBlur(1.6)); a = im.split()[3].point(lambda v: int(v * 0.85)); im.putalpha(a); im.save(f'{D}/mirror_face.png')
print('tex ok', len(os.listdir(D)))
# ---------- comic impact cards (alpha) ----------
def burst(name, txt, fill, edge, tcol):
    S_ = 512; im = Image.new('RGBA', (S_, S_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); RR = random.Random(len(name) * 13)
    pts = []
    for i in range(28):
        a = i / 28 * 2 * math.pi; r = (245 if i % 2 == 0 else 150) + RR.randint(-18, 10)
        pts.append((256 + r * math.cos(a), 256 + r * math.sin(a) * 0.86))
    d.polygon(pts, fill=edge); pts2 = [(256 + (x - 256) * 0.84, 256 + (y - 256) * 0.84) for x, y in pts]; d.polygon(pts2, fill=fill)
    if txt: ctext(d, (20, 150, 492, 360), txt, font(118 if len(txt) <= 5 else 96), tcol, 8, INK)
    im.save(f'{D}/{name}.png')
burst('fx_burst', '', '#fff6c8', '#ffb21f', INK)
burst('fx_bonk', 'BONK!', '#ffe14d', '#ff6a1f', '#ffffff')
burst('fx_pow', 'WHAM!', '#ff5a5a', '#7a0d1c', '#ffffff')
burst('fx_smash', 'SMASH!', '#7fd0ff', '#1d4f9a', '#ffffff')
burst('fx_crash', 'CRASH!', '#ffd34d', '#b0401a', '#ffffff')
burst('fx_splat', 'SPLAT!', '#c9f27a', '#3a7a1a', '#ffffff')
burst('fx_slam', 'SLAM!', '#ff5a5a', '#7a0d1c', '#ffffff')
burst('fx_crunch', 'CRUNCH!', '#ffd34d', '#b0401a', '#ffffff')
burst('fx_chomp', 'CHOMP!', '#ffffff', '#c41e1e', '#c41e1e')
burst('fx_rip', 'RRRIP!', '#2a2a34', '#e8e8e8', '#ffffff')
burst('fx_zap', 'ZZZT!', '#fff36b', '#3a6aff', '#ffffff')
burst('fx_scream', 'AAAAH!', '#ffffff', '#3a3a44', '#c41e1e')
im = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)     # swing smear: a white crescent
for k in range(14): d.arc((40 + k * 3, 40 + k * 3, 472 - k * 3, 472 - k * 3), 200, 340, fill=(255, 255, 255, 30 + k * 14), width=6)
im.save(f'{D}/fx_smear.png')

# ---------- game-show wheel faces: coloured wedges (centred on the cards), web/sparkle pattern, gold ring; light-burst rays ----------
def wheel_face(name, cols, line, motif):
    S = 1024; c = S / 2; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(6):
        th = 90 + i * 60                                        # card i sits at angle th (counter-clockwise, y up)
        d.pieslice((8, 8, S - 8, S - 8), -th - 30, -th + 30, fill=cols[i % 2])
    for i in range(6):                                          # wedge borders
        a = math.radians(90 + 30 + i * 60); d.line((c, c, c + 505 * math.cos(a), c - 505 * math.sin(a)), fill=line, width=10)
    if motif == 'web':                                          # spider-web rings across the HUNT wheel
        for r in (180, 300, 420):
            pts = [(c + r * math.cos(math.radians(k * 60)), c - r * math.sin(math.radians(k * 60))) for k in range(7)]
            for p, q in zip(pts, pts[1:]):
                mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; mx += (c - mx) * 0.12; my += (c - my) * 0.12
                d.line((p, (mx, my), q), fill=(255, 200, 200, 90), width=4, joint='curve')
    else:                                                       # sparkles across the SAVE wheel
        rr = random.Random(16)
        for _ in range(60):
            r = rr.uniform(160, 480); a = rr.uniform(0, 2 * math.pi); x, y = c + r * math.cos(a), c - r * math.sin(a); s = rr.uniform(5, 12)
            d.polygon([(x, y - s * 2), (x + s * 0.5, y), (x, y + s * 2), (x - s * 0.5, y)], fill=(255, 255, 255, 120)); d.polygon([(x - s * 2, y), (x, y + s * 0.5), (x + s * 2, y), (x, y - s * 0.5)], fill=(255, 255, 255, 120))
    d.ellipse((8, 8, S - 8, S - 8), outline='#f2c14e', width=22); d.ellipse((34, 34, S - 34, S - 34), outline='#7a5a12', width=6)
    d.ellipse((c - 150, c - 150, c + 150, c + 150), fill='#0d0d14', outline='#f2c14e', width=16)
    im.save(f'{D}/{name}.png')
wheel_face('wface_R', ['#c8142c', '#3a0610'], '#ffb3b3', 'web')
wheel_face('wface_B', ['#1667d8', '#08204a'], '#bfe2ff', 'spark')
def rays(name, col):
    S = 1024; c = S / 2; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(18):
        a = math.radians(k * 20); b = math.radians(k * 20 + 9)
        d.polygon([(c, c), (c + 600 * math.cos(a), c + 600 * math.sin(a)), (c + 600 * math.cos(b), c + 600 * math.sin(b))], fill=col + (90,))
    m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).ellipse((40, 40, S - 40, S - 40), fill=255); m = m.filter(ImageFilter.GaussianBlur(80))
    a_ = im.split()[3]; im.putalpha(Image.composite(a_, Image.new('L', (S, S), 0), m)); im.save(f'{D}/{name}.png')
rays('wrays_R', (255, 60, 70)); rays('wrays_B', (70, 160, 255))
