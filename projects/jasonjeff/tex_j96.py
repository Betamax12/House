"""Jason vs SCP-096 textures -> data/tex/*.png (wheel cards, clock, VS badge, labels, house surfaces). Run: python3 tex_blink.py"""
import os, random, math
from PIL import ImageChops, Image, ImageDraw, ImageFont, ImageFilter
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
    if kind == 'jason':     # hockey mask with red chevrons, green shirt, machete
        d.polygon([(70, 360), (290, 360), (262, 268), (98, 268)], fill='#4f6b4a', outline=INK); d.line((180, 275, 180, 360), fill='#2f4a2c', width=5)
        d.ellipse((96, 62, 264, 282), fill='#6f665a', outline=INK, width=8)
        d.ellipse((112, 70, 248, 272), fill='#ece6d6', outline=INK, width=7)
        d.polygon([(160, 96), (200, 96), (180, 122)], fill='#c42228')
        for s_ in (-1, 1):
            d.polygon([(cx + s_ * 30, 108), (cx + s_ * 58, 92), (cx + s_ * 54, 118)], fill='#c42228'); d.polygon([(cx + s_ * 46, 215), (cx + s_ * 64, 205), (cx + s_ * 60, 232)], fill='#c42228')
            d.ellipse((cx + s_ * 30 - 20, 140, cx + s_ * 30 + 20, 170), fill=INK); d.ellipse((cx + s_ * 30 - 3, 152, cx + s_ * 30 + 4, 159), fill='#ffffff')
        for (y_, n_) in ((190, 3), (212, 5), (234, 5), (254, 3)):
            for i in range(n_): x_ = cx + (i - (n_ - 1) / 2) * 16; d.ellipse((x_ - 4, y_ - 4, x_ + 4, y_ + 4), fill=INK)
        d.line((300, 360, 312, 300), fill='#1d1b20', width=12); d.polygon([(306, 300), (330, 296), (352, 60), (322, 70)], fill='#c3c7cc', outline=INK)
        return im
    if kind == 'wendigo':   # antlered deer-wolf skull, red pin eyes, ribs, brown fur
        d.polygon([(60, 360), (300, 360), (258, 250), (102, 250)], fill='#6a5240', outline=INK)
        for i in range(4): d.arc((120, 268 + i * 20, 240, 300 + i * 20), 200, 340, fill='#e8dfca', width=6)
        for s_ in (-1, 1):
            pts = [(cx + s_ * 30, 120), (cx + s_ * 70, 60), (cx + s_ * 120, 20)]
            d.line(pts, fill='#cdbd9c', width=12, joint='curve')
            for k in range(3): x0, y0 = pts[1] if k == 0 else pts[2]; d.line((x0 - s_ * 6 * k, y0, x0 - s_ * (10 + 12 * k), y0 - 40), fill='#cdbd9c', width=8)
        d.ellipse((120, 100, 240, 210), fill='#e8dfca', outline=INK, width=7)
        d.polygon([(140, 180), (220, 180), (200, 300), (160, 300)], fill='#e8dfca', outline=INK)
        d.ellipse((168, 285, 192, 305), fill=INK)
        for s_ in (-1, 1):
            d.polygon([(cx + s_ * 14, 148), (cx + s_ * 50, 132), (cx + s_ * 46, 160)], fill='#0c090b'); d.ellipse((cx + s_ * 34 - 4, 143, cx + s_ * 34 + 4, 151), fill='#ff3b2a')
        for i in range(4): d.polygon([(158 + i * 13, 250), (166 + i * 13, 250), (162 + i * 13, 272)], fill='#ffffff', outline=INK)
        return im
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
HUNT = [('jason', 'JASON'), ('rake', 'THE RAKE'), ('slender', 'SLENDER MAN'), ('scp173', 'SCP-173'), ('momo', 'MOMO'), ('hatman', 'THE HAT MAN')]
SAVE = [('scp096', 'SCP-096'), ('jeff', 'JEFF THE KILLER'), ('eyeless', 'EYELESS JACK'), ('ljack', 'LAUGHING JACK'), ('toby', 'TICCI TOBY'), ('smiledog', 'SMILE DOG')]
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
for nm, txt, col, sc in (('name_jason', 'JASON', '#ff4b4b', '#140608'), ('name_shy', 'SCP-096', '#4fb4ff', '#06101c')):
    im = Image.new('RGBA', (1024, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ctext(d, (0, 0, 1024, 256), txt, font(150 if len(txt) < 13 else 120), col, 10, sc); im.save(f'{D}/{nm}.png')
im = Image.new('RGBA', (768, 384), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((10, 10, 758, 374), 30, fill='#f6f1e6', outline=INK, width=14); ctext(d, (0, 20, 768, 260), 'WINNER:', font(130), INK); ctext(d, (0, 210, 768, 360), 'JASON', font(130), '#d8283a', 6, INK); im.save(f'{D}/winner.png')
im = Image.new('RGB', (512, 256), '#0a0a0e'); d = ImageDraw.Draw(im); ctext(d, (0, 0, 512, 256), '1:47', font(200), '#ff3a3a'); d.text((440, 40), 'AM', font=font(40), fill='#ff3a3a'); im.save(f'{D}/clock307.png')
# glitch overlay: RGB-split bars + snow (alpha)
for k in range(3):
    im = Image.new('RGBA', (270, 480), (0, 0, 0, 0)); d = ImageDraw.Draw(im); RR = random.Random(k * 7 + 1)
    for i in range(18):
        y = RR.randint(0, 470); h = RR.randint(3, 26); x = RR.randint(-60, 60)
        d.rectangle((x, y, x + 270, y + h), fill=[(255, 40, 80, 110), (40, 220, 255, 110), (255, 255, 255, 80), (10, 10, 14, 150)][i % 4])
    sn = Image.effect_noise((270, 480), 120).convert('L').point(lambda v: 60 if v > 200 else 0); im.putalpha(Image.composite(Image.new('L', im.size, 140), im.split()[3], sn) if False else im.split()[3])
    im.save(f'{D}/glitch{k}.png')
# ---------- house surfaces ----------
im = Image.new('RGB', (512, 512), '#2b3536'); d = ImageDraw.Draw(im)       # bedroom wallpaper: faded damask, water stains, peeling
for yy in range(0, 512, 128):
    for xx in range(0, 512, 128):
        ox = 64 if (yy // 128) % 2 else 0; cx, cy = xx + ox, yy + 64
        d.ellipse((cx - 26, cy - 40, cx + 26, cy + 40), outline='#344143', width=5); d.line((cx, cy - 52, cx, cy + 52), fill='#344143', width=4)
        d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill='#344143')
st = Image.new('L', (512, 512), 0); sd = ImageDraw.Draw(st)
for k in range(7):
    x, y = R.randint(0, 511), R.randint(0, 300); sd.ellipse((x - 60, y - 30, x + 60, y + 200), fill=R.randint(60, 120))
    sd.rectangle((x - 4, y, x + 4, y + R.randint(150, 300)), fill=90)
st = st.filter(ImageFilter.GaussianBlur(18)); im = Image.composite(Image.new('RGB', (512, 512), '#1a1d1a'), im, st)
d = ImageDraw.Draw(im)
for k in range(5):   # peeling patches
    x, y = R.randint(20, 490), R.randint(20, 490); d.polygon([(x, y), (x + 30, y + 6), (x + 22, y + 40), (x + 4, y + 28)], fill='#4a4438', outline='#151515')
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
im = Image.new('RGB', (512, 512), '#3a1e22'); d = ImageDraw.Draw(im)       # round rug: dark, worn, stained
for r, c in ((250, '#3a1e22'), (205, '#4a2a26'), (170, '#2e1a1c'), (110, '#4a2a26'), (60, '#2e1a1c')): d.ellipse((256 - r, 256 - r, 256 + r, 256 + r), fill=c)
for k in range(3): x, y = R.randint(120, 390), R.randint(120, 390); d.ellipse((x - 40, y - 26, x + 40, y + 26), fill='#1c1012')
im.save(f'{D}/rug.png')
im = Image.new('RGB', (512, 512), '#f2c94c'); d = ImageDraw.Draw(im)       # quilt
for x in range(0, 512, 128):
    for y in range(0, 512, 128): d.rectangle((x, y, x + 127, y + 127), fill=['#f2c94c', '#3f86c9', '#e8443c', '#5cb85c'][(x // 128 + y // 128) % 4]); d.rectangle((x, y, x + 127, y + 127), outline='#f6f1e6', width=6)
im.save(f'{D}/quilt.png')
im = Image.new('RGB', (512, 256), '#080c1c'); d = ImageDraw.Draw(im)       # night sky: huge pale moon behind dead branches
gl = Image.new('RGB', (512, 256), (0, 0, 0)); ImageDraw.Draw(gl).ellipse((250, 10, 450, 210), fill=(60, 70, 90)); im = Image.blend(im, gl.filter(ImageFilter.GaussianBlur(30)), 0.6)
d = ImageDraw.Draw(im); d.ellipse((290, 40, 410, 160), fill='#e8e4d0')
for k in range(5): x, y = R.randint(300, 400), R.randint(55, 145); d.ellipse((x - 9, y - 6, x + 9, y + 6), fill='#cfcab4')
for i in range(30): x, y = R.randint(0, 250), R.randint(0, 200); d.ellipse((x - 1, y - 1, x + 1, y + 1), fill='#9aa4c0')
def branch(x, y, ang, ln, w):
    if ln < 12 or w < 1: return
    x2, y2 = x + ln * math.cos(ang), y + ln * math.sin(ang); d.line((x, y, x2, y2), fill='#05060a', width=int(w))
    branch(x2, y2, ang - 0.45 + R.uniform(-0.2, 0.2), ln * 0.72, w * 0.7); branch(x2, y2, ang + 0.4 + R.uniform(-0.2, 0.2), ln * 0.66, w * 0.65)
branch(512, 250, math.radians(-150), 120, 14); branch(0, 240, math.radians(-40), 90, 11); branch(512, 60, math.radians(170), 80, 8)
im.save(f'{D}/nightsky.png')
def poster(name, draw):
    im = Image.new('RGBA', (256, 384), (0, 0, 0, 255)); d = ImageDraw.Draw(im); draw(d); im.save(f'{D}/{name}.png')
    RR = random.Random(len(name)); t = im.copy(); m = Image.new('L', t.size, 255); dm = ImageDraw.Draw(m)
    for k in range(4):   # four claw slashes cut right through
        x0 = 30 + k * 55 + RR.randint(-8, 8); dm.polygon([(x0, -10), (x0 + 22, -10), (x0 + 70, 394), (x0 + 44, 394)], fill=0)
    t.putalpha(m); t = t.rotate(4, resample=Image.BICUBIC); t.save(f'{D}/{name}_torn.png')
def crayon(d, pts, col, w=7, close=False):
    pts = [(x + R.uniform(-2, 2), y + R.uniform(-2, 2)) for x, y in pts]
    if close: pts = pts + pts[:1]
    d.line(pts, fill=col, width=w, joint='curve')
def p_dino(d):   # kid drawing: the smiling dog at the bed
    d.rectangle((0, 0, 255, 383), fill='#e9e3d2'); crayon(d, [(30, 250), (226, 250)], '#5a3a2a', 6)
    crayon(d, [(70, 120 + 60 * math.sin(t / 10 * math.pi)) if False else (128 + 70 * math.cos(t / 20 * 2 * math.pi), 140 + 60 * math.sin(t / 20 * 2 * math.pi)) for t in range(21)], '#222', 6)
    for ex in (100, 156): crayon(d, [(ex - 10, 118), (ex + 10, 118), (ex + 10, 132), (ex - 10, 132)], '#222', 5, True)
    crayon(d, [(70, 160), (100, 185), (128, 190), (156, 185), (186, 160)], '#d01818', 10)
    for k in range(7): crayon(d, [(82 + k * 15, 165 + 8 * math.sin(k / 6 * math.pi)), (88 + k * 15, 178 + 8 * math.sin(k / 6 * math.pi))], '#222', 4)
    crayon(d, [(75, 95), (85, 60), (100, 92)], '#222', 6); crayon(d, [(156, 92), (172, 60), (182, 95)], '#222', 6)
    ctext(d, (0, 290, 256, 370), 'SMILE :)', font(52), '#d01818')
def p_band(d):   # MISSING dog poster
    d.rectangle((0, 0, 255, 383), fill='#e6e0cc'); ctext(d, (0, 14, 256, 80), 'MISSING', font(56), '#141414')
    d.rectangle((40, 90, 216, 250), fill='#5a5a5a'); d.ellipse((80, 110, 176, 220), fill='#d8d4c8'); d.polygon([(118, 110), (138, 110), (128, 170)], fill='#3a3a3a')
    for ex in (106, 150): d.ellipse((ex - 8, 150, ex + 8, 166), fill='#141414')
    d.arc((92, 160, 164, 214), 10, 170, fill='#a01010', width=6)
    ctext(d, (0, 262, 256, 310), 'HAVE YOU SEEN', font(28), '#141414'); ctext(d, (0, 305, 256, 350), 'HIS SMILE?', font(34), '#a01010')
def p_space(d):   # kid drawing: the tall pale man, DON'T LOOK
    d.rectangle((0, 0, 255, 383), fill='#e9e3d2'); crayon(d, [(30, 300), (226, 300)], '#5a3a2a', 6)
    crayon(d, [(128 + 26 * math.cos(t / 16 * 2 * math.pi), 80 + 40 * math.sin(t / 16 * 2 * math.pi)) for t in range(17)], '#555', 6)
    crayon(d, [(128, 120), (128, 230)], '#555', 6); crayon(d, [(128, 140), (60, 290)], '#555', 5); crayon(d, [(128, 140), (196, 290)], '#555', 5)
    crayon(d, [(128, 230), (100, 300)], '#555', 6); crayon(d, [(128, 230), (156, 300)], '#555', 6)
    crayon(d, [(128 + 12 * math.cos(t / 12 * 2 * math.pi), 98 + 20 * math.sin(t / 12 * 2 * math.pi)) for t in range(13)], '#111', 7)
    ctext(d, (0, 310, 256, 376), "DON'T LOOK", font(44), '#d01818')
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
im = Image.new('RGBA', (1024, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)   # "SMILE" smeared on the wall, dripping
f_ = font(250); x = 40
for ch in 'SMILE':
    l = Image.new('RGBA', (260, 360), (0, 0, 0, 0)); ImageDraw.Draw(l).text((10, 10), ch, font=f_, fill=(120, 8, 10, 235)); l = l.rotate(R.uniform(-9, 9), resample=Image.BICUBIC)
    im.alpha_composite(l, (x, R.randint(-10, 20))); x += int(d.textlength(ch, font=f_)) + 18
for k in range(14):
    x0 = R.randint(60, 960); y0 = R.randint(180, 240); ln = R.randint(40, 110); d.line((x0, y0, x0, y0 + ln), fill=(110, 8, 10, 220), width=R.randint(6, 12)); d.ellipse((x0 - 7, y0 + ln - 6, x0 + 7, y0 + ln + 8), fill=(110, 8, 10, 220))
im.save(f'{D}/scrawl.png')
im = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im)    # claw scratches
for k in range(4): x0 = 40 + k * 45; d.polygon([(x0, 20), (x0 + 12, 22), (x0 + 50, 236), (x0 + 44, 238)], fill=(20, 16, 14, 230))
im.save(f'{D}/claws.png')
im = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im)    # cobweb (corner)
for k in range(9): a_ = k / 8 * math.pi / 2; d.line((0, 0, 256 * math.cos(a_), 256 * math.sin(a_)), fill=(220, 225, 230, 150), width=2)
for r_ in range(40, 260, 38): d.line([(r_ * math.cos(k / 8 * math.pi / 2) * (1 - 0.06 * (k % 2)), r_ * math.sin(k / 8 * math.pi / 2) * (1 - 0.06 * (k % 2))) for k in range(9)], fill=(220, 225, 230, 140), width=2)
im.save(f'{D}/cobweb.png')
for k, (txt, col) in enumerate((('HE WATCHES', '#222'), ('NO LOOK', '#d01818'), ('3:33', '#d01818'))):   # small kid drawings
    im = Image.new('RGB', (200, 160), '#ece6d6'); d = ImageDraw.Draw(im)
    if k == 0:
        crayon(d, [(100 + 30 * math.cos(t / 12 * 2 * math.pi), 60 + 34 * math.sin(t / 12 * 2 * math.pi)) for t in range(13)], '#444', 5)
        for ex in (88, 112): d.ellipse((ex - 5, 50, ex + 5, 60), fill='#111')
    elif k == 1:
        for ex in (70, 130): crayon(d, [(ex + 22 * math.cos(t / 12 * 2 * math.pi), 60 + 14 * math.sin(t / 12 * 2 * math.pi)) for t in range(13)], '#222', 5); d.ellipse((ex - 5, 55, ex + 5, 65), fill='#111')
        crayon(d, [(40, 40), (160, 90)], '#d01818', 8)
    else:
        crayon(d, [(100 + 40 * math.cos(t / 16 * 2 * math.pi), 60 + 40 * math.sin(t / 16 * 2 * math.pi)) for t in range(17)], '#222', 5); crayon(d, [(100, 60), (100, 32)], '#222', 4); crayon(d, [(100, 60), (122, 70)], '#222', 4)
    ctext(d, (0, 112, 200, 156), txt, font(32), col); im.save(f'{D}/kid{k}.png')

# ---------- wheel picker (two giant card wheels seen edge-on) + VS split ----------
W_, H_ = 720, 1280
im = Image.new('RGB', (W_, H_), '#06070d'); px = im.load()
for y in range(H_):
    for x in range(0, W_, 1):
        dr = math.exp(-((y - 180) / 330.0) ** 2) * 0.9; db = math.exp(-((y - 760) / 360.0) ** 2) * 0.9
        cx_ = 1 - abs(x - 360) / 520.0
        px[x, y] = (int(6 + 120 * dr * cx_), int(7 + 8 * dr * cx_ + 30 * db * cx_), int(13 + 14 * dr * cx_ + 120 * db * cx_))
d = ImageDraw.Draw(im)
for k in range(1, 9):   # arena floor: faint concentric arcs + spokes below the blue wheel
    r = 160 * k; d.arc((360 - r, 1080 - r * 0.45, 360 + r, 1080 + r * 0.45), 180, 360, fill=(30, 48, 80), width=2)
for k in range(-6, 7): d.line((360, 1080, 360 + k * 160, 1280), fill=(26, 40, 70), width=2)
im = im.filter(ImageFilter.GaussianBlur(1.2)); im.save(f'{D}/reelbg.png')
im = Image.new('RGB', (720, 1280), '#000000'); px = im.load()      # VS split: red left, blue right, diagonal seam
for y in range(1280):
    seam = 360 + (640 - y) * 0.18
    for x in range(720):
        g = math.exp(-((y - 520) / 420.0) ** 2)
        if x < seam: t = max(0.0, 1 - (seam - x) / 520.0); px[x, y] = (int(20 + 150 * g * (0.35 + 0.65 * t)), int(6 + 10 * g), int(12 + 16 * g))
        else: t = max(0.0, 1 - (x - seam) / 520.0); px[x, y] = (int(6 + 10 * g), int(16 + 50 * g * (0.35 + 0.65 * t)), int(30 + 150 * g * (0.35 + 0.65 * t)))
d = ImageDraw.Draw(im); d.line((360 + 640 * 0.18, 0, 360 - 640 * 0.18, 1280), fill=(230, 235, 255), width=3)
im.save(f'{D}/vsbg.png')
for nm, col in (('glowR', (255, 50, 60)), ('glowB', (60, 160, 255))):   # soft card halo (alpha)
    im = Image.new('RGBA', (256, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((40, 40, 216, 280), 20, fill=col + (255,))
    im = im.filter(ImageFilter.GaussianBlur(18)); im.save(f'{D}/{nm}.png')
for k_, _ in HUNT + SAVE:   # horizontal motion-blur copies for the spinning reels
    im = Image.open(f'{D}/card_{k_}.png').convert('RGB')
    for nm, ln in (('b1', 60), ('b2', 180)):
        acc = None; n_ = 12
        for j in range(n_):
            sh = int(ln * (j / (n_ - 1) - 0.5)); fr = ImageChops.offset(im, sh, 0)
            acc = fr if acc is None else Image.blend(acc, fr, 1.0 / (j + 1))
        acc.save(f'{D}/card_{k_}_{nm}.png')
print('tex ok', len(os.listdir(D)))
# ---------- cabin ----------
im = Image.new('RGB', (512, 512), '#5a3a22'); d = ImageDraw.Draw(im)       # stacked logs, dark chinking between them
for i in range(8):
    y = i * 64; d.rectangle((0, y, 512, y + 64), fill='#2a1a10')
    d.rounded_rectangle((0, y + 4, 512, y + 60), 26, fill=['#6a4428', '#5e3c22', '#704a2c'][i % 3])
    d.line((0, y + 20, 512, y + 22), fill='#7e5634', width=4); d.line((0, y + 46, 512, y + 44), fill='#4a2e1a', width=4)
    for k in range(3): x_ = R.randint(20, 490); d.ellipse((x_ - 10, y + 24, x_ + 10, y + 38), fill='#4a2e1a')
im.save(f'{D}/logs.png')
im = Image.new('RGB', (512, 512), '#6a6660'); d = ImageDraw.Draw(im)       # fieldstone
for k in range(70):
    x_, y_ = R.randint(-20, 512), R.randint(-20, 512); w_, h_ = R.randint(50, 110), R.randint(36, 70)
    d.rounded_rectangle((x_, y_, x_ + w_, y_ + h_), 18, fill=['#7a756c', '#5e5a54', '#86807a', '#6c665e'][k % 4], outline='#2c2a28', width=6)
im.save(f'{D}/stone.png')
im = Image.new('RGB', (1024, 512), '#070b1a'); d = ImageDraw.Draw(im)      # lake at night: moon, pines, glittering water
gl = Image.new('RGB', (1024, 512), (0, 0, 0)); ImageDraw.Draw(gl).ellipse((560, 20, 820, 280), fill=(70, 80, 110)); im = Image.blend(im, gl.filter(ImageFilter.GaussianBlur(40)), 0.7)
d = ImageDraw.Draw(im); d.ellipse((630, 70, 750, 190), fill='#ece8d6')
for i in range(60): x_, y_ = R.randint(0, 1024), R.randint(0, 230); d.ellipse((x_ - 1, y_ - 1, x_ + 1, y_ + 1), fill='#9aa4c0')
d.rectangle((0, 300, 1024, 512), fill='#0a1124')
for k in range(40): x_ = 690 + R.randint(-60, 60); y_ = R.randint(310, 500); w_ = R.randint(20, 70); d.line((x_ - w_, y_, x_ + w_, y_), fill='#9fb0d8', width=2)
for i in range(22):
    x_ = i * 48 + R.randint(-14, 14); h_ = R.randint(90, 200)
    for k in range(5): w_ = 36 - k * 6; y_ = 305 - h_ * (k * 0.2); d.polygon([(x_ - w_, y_), (x_ + w_, y_), (x_, y_ - h_ * 0.3)], fill='#03050c')
im.save(f'{D}/lake.png')
im = Image.new('RGB', (512, 512), '#3a2418'); d = ImageDraw.Draw(im)       # plaid quilt
for k in range(0, 512, 64): d.rectangle((k, 0, k + 26, 512), fill='#7a1e1e'); d.rectangle((0, k, 512, k + 26), fill='#6a1a1a')
for k in range(0, 512, 64): d.line((k + 40, 0, k + 40, 512), fill='#c9a24a', width=3)
im.save(f'{D}/plaid.png')
im = Image.new('RGB', (512, 512), '#1a2414'); d = ImageDraw.Draw(im)       # dark grass / dirt outside
for k in range(900): x_, y_ = R.randint(0, 512), R.randint(0, 512); d.line((x_, y_, x_ + R.randint(-3, 3), y_ - 8), fill=['#24331c', '#2e3a20', '#141c10'][k % 3], width=2)
im.save(f'{D}/grass.png')
for nm, txt, col in (('tag_cantdie', "CAN'T DIE", '#ff4b4b'), ('tag_dontlook', "DON'T LOOK", '#4fb4ff'), ('tag_time', '1:47 AM', '#ff3a3a')):
    im = Image.new('RGBA', (768, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ctext(d, (0, 0, 768, 256), txt, font(150 if len(txt) < 6 else 100), col, 10, '#0b0b12'); im.save(f'{D}/{nm}.png')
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
burst('fx_slash', 'SHHNK!', '#e8f4ff', '#2a4a7a', '#ffffff')
burst('fx_bam', 'BAM!', '#ffd34d', '#b0401a', '#ffffff')
burst('fx_thud', 'THUD.', '#c9b8a0', '#3a2a1a', '#ffffff')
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

# ================= Jason vs 096: camp + shower block =================
burst('fx_crack', 'CRACK!', '#ffffff', '#c41e1e', '#c41e1e')
burst('fx_whack', 'WHACK!', '#ffd34d', '#b0401a', '#ffffff')
burst('fx_kaboom', 'KABOOM!', '#ffd34d', '#c41e1e', '#ffffff')
burst('fx_squelch', 'SHLUK!', '#ff6a6a', '#6a0010', '#ffffff')
burst('fx_kick', 'BAM!', '#ffffff', '#3a3a44', '#c41e1e')
im = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)      # "?" over 096
ctext(d, (0, 0, 512, 512), '?', font(420), '#ffffff', 14, INK); im.save(f'{D}/fx_qmark.png')
# blood splatter on the camera lens (alpha)
im = Image.new('RGBA', (720, 1280), (0, 0, 0, 0)); d = ImageDraw.Draw(im); RB = random.Random(9)
for k in range(9):
    x, y, r = RB.randint(60, 660), RB.randint(80, 1200), RB.randint(40, 120)
    d.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), fill=(150, 10, 22, 235))
    for j in range(9):
        a = RB.uniform(0, 6.28); ln = r * RB.uniform(1.2, 2.4); w = RB.randint(6, 16)
        d.line((x, y, x + ln * math.cos(a), y + ln * math.sin(a)), fill=(150, 10, 22, 235), width=w)
        d.ellipse((x + ln * math.cos(a) - w, y + ln * math.sin(a) - w, x + ln * math.cos(a) + w, y + ln * math.sin(a) + w), fill=(150, 10, 22, 235))
    for j in range(3):
        xx = x + RB.randint(-r, r); ln = RB.randint(80, 260); d.line((xx, y, xx, y + ln), fill=(140, 8, 20, 230), width=RB.randint(10, 18)); d.ellipse((xx - 11, y + ln - 8, xx + 11, y + ln + 12), fill=(140, 8, 20, 230))
im.save(f'{D}/fx_bloodscreen.png')
# blood decal (alpha) for tiles / lockers / floor
for k in range(3):
    im = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im); RB = random.Random(30 + k)
    d.ellipse((170, 170, 342, 330), fill=(140, 8, 20, 240)); d.ellipse((230, 140, 330, 260), fill=(140, 8, 20, 240))
    for j in range(16):
        a = RB.uniform(0, 6.28); ln = RB.uniform(110, 240); w = RB.randint(8, 18)
        d.line((256, 250, 256 + ln * math.cos(a), 250 + ln * math.sin(a)), fill=(140, 8, 20, 240), width=w)
        d.ellipse((256 + ln * math.cos(a) - w, 250 + ln * math.sin(a) - w, 256 + ln * math.cos(a) + w, 250 + ln * math.sin(a) + w), fill=(140, 8, 20, 240))
    for j in range(4):
        xx = RB.randint(190, 320); ln = RB.randint(60, 200); d.line((xx, 280, xx, 280 + ln), fill=(130, 6, 18, 235), width=RB.randint(10, 16))
    im.save(f'{D}/bloodsplat{k}.png')
# wall tiles: grimy white-green squares, dark grout, rust streaks
im = Image.new('RGB', (512, 512), '#3a4a44'); d = ImageDraw.Draw(im)
for y in range(0, 512, 64):
    for x in range(0, 512, 64):
        c = ['#c9d6cc', '#bfccc2', '#d2ddd2', '#b8c6bb'][(x // 64 + 2 * (y // 64)) % 4]; d.rectangle((x + 3, y + 3, x + 61, y + 61), fill=c)
d.rectangle((0, 384, 512, 512), fill='#3a4a44')
for y in range(384, 512, 64):
    for x in range(0, 512, 64): d.rectangle((x + 3, y + 3, x + 61, y + 61), fill=['#2e6a66', '#2a625e'][(x // 64) % 2])
st = Image.new('L', (512, 512), 0); sd = ImageDraw.Draw(st)
for k in range(6): x = R.randint(0, 511); sd.rectangle((x - 6, 0, x + 6, R.randint(150, 420)), fill=R.randint(70, 140))
st = st.filter(ImageFilter.GaussianBlur(8)); im = Image.composite(Image.new('RGB', (512, 512), '#7a5a3a'), im, st); im.save(f'{D}/tiles.png')
im = Image.new('RGB', (512, 512), '#2a2f30'); d = ImageDraw.Draw(im)     # floor tiles: small dark hex-ish squares
for y in range(0, 512, 32):
    for x in range(0, 512, 32): d.rectangle((x + 2, y + 2, x + 30, y + 30), fill=['#5a6466', '#525c5e', '#626c6c'][(x // 32 + y // 32) % 3])
for k in range(10): x, y = R.randint(0, 511), R.randint(0, 511); d.ellipse((x - 40, y - 20, x + 40, y + 20), fill='#40484a')
im.save(f'{D}/floortiles.png')
im = Image.new('RGB', (256, 512), '#3a6a8a'); d = ImageDraw.Draw(im)      # locker door
d.rectangle((6, 6, 250, 506), outline='#1c3448', width=10)
for y in range(40, 120, 16): d.rectangle((60, y, 196, y + 7), fill='#1c3448')
d.rectangle((200, 230, 222, 290), fill='#c9ccd0', outline='#1c3448', width=4)
d.text((100, 400), str(R.randint(10, 99)), font=font(60), fill='#e8e4d0')
im.save(f'{D}/locker.png')
im = Image.new('RGB', (1024, 384), '#5a3a22'); d = ImageDraw.Draw(im)     # the wooden camp sign
for i in range(4): d.rectangle((0, i * 96, 1024, i * 96 + 92), fill=['#6a4428', '#5e3c22'][i % 2])
d.rectangle((0, 0, 1023, 383), outline='#2a1a10', width=16)
ctext(d, (0, 30, 1024, 220), 'CAMP CRYSTAL', font(150), '#f2e6c8', 8, '#2a1a10'); ctext(d, (0, 200, 1024, 370), 'LAKE', font(150), '#f2e6c8', 8, '#2a1a10')
d.line((700, 250, 980, 300), fill='#8a1018', width=14)
im.save(f'{D}/campsign.png')
im = Image.new('RGB', (512, 512), '#8a8a84'); d = ImageDraw.Draw(im)     # block wall (outside of the shower house)
for y in range(0, 512, 64):
    ox = 64 if (y // 64) % 2 else 0
    for x in range(-64, 512, 128): d.rectangle((x + ox + 3, y + 3, x + ox + 125, y + 61), fill=['#8f8f88', '#84847e', '#999992'][(x // 128 + y // 64) % 3])
im.save(f'{D}/blocks.png')
im = Image.new('RGB', (512, 512), '#4a5a2a'); d = ImageDraw.Draw(im)     # shower curtain: mildewed mint with rings
d.rectangle((0, 0, 512, 512), fill='#7fa89a')
for x in range(0, 512, 64): d.rectangle((x, 0, x + 32, 512), fill='#73998c')
for k in range(12): x, y = R.randint(0, 511), R.randint(300, 511); d.ellipse((x - 30, y - 18, x + 30, y + 18), fill='#5a7a62')
im.save(f'{D}/curtain.png')
im = Image.new('RGB', (256, 256), '#5a4a3a'); d = ImageDraw.Draw(im)     # gravel path
for k in range(500): x, y = R.randint(0, 255), R.randint(0, 255); r = R.randint(2, 6); d.ellipse((x - r, y - r, x + r, y + r), fill=['#6a5a48', '#4a3e30', '#7a6a58'][k % 3])
im.save(f'{D}/gravel.png')
# phone screens (portrait, RGB): loading bar; the blurry pale face
for nm, prog in (('phone_load', 0.0), ('phone_face', 1.0)):
    im = Image.new('RGB', (360, 640), '#0c0e14'); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 360, 60), fill='#1c2030'); ctext(d, (0, 0, 360, 60), 'PHOTOS', font(34), '#cfd6e6')
    if prog < 0.5:
        d.rounded_rectangle((60, 300, 300, 330), 14, fill='#2a3044'); d.rounded_rectangle((60, 300, 200, 330), 14, fill='#4fb4ff')
        ctext(d, (0, 340, 360, 400), 'LOADING...', font(36), '#cfd6e6')
    else:
        ph = Image.new('RGB', (320, 480), '#2a2e2a'); pd = ImageDraw.Draw(ph); cx = 160
        pd.rectangle((0, 0, 320, 480), fill='#1a201c'); pd.polygon([(0, 480), (60, 120), (90, 480)], fill='#0c100e'); pd.polygon([(320, 480), (250, 100), (230, 480)], fill='#0c100e')
        pd.polygon([(70, 480), (250, 480), (220, 370), (100, 370)], fill=(226, 218, 220))
        pd.ellipse((cx - 70, 110, cx + 70, 330), fill=(242, 238, 236), outline=(20, 16, 22), width=6)
        for s_ in (-1, 1): pd.ellipse((cx + s_ * 32 - 22, 180, cx + s_ * 32 + 22, 214), fill=(105, 85, 115)); pd.ellipse((cx + s_ * 32 - 12, 188, cx + s_ * 32 + 12, 206), fill=(240, 255, 255))
        pd.line((cx - 24, 262, cx + 24, 264), fill=(20, 16, 22), width=5)
        ph = ph.filter(ImageFilter.GaussianBlur(4)); im.paste(ph, (20, 80))
        ctext(d, (0, 570, 360, 630), 'IMG_0096.jpg', font(30), '#cfd6e6')
    im.save(f'{D}/{nm}.png')
print('j96 tex ok')
