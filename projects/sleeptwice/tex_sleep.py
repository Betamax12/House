"""Canvas textures for the Sleep Paralysis video (signs, posters, screens, walls) -> data/tex/*.png  (python3 tex_sleep.py)"""
import os, math, random, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, 'data', 'tex'); os.makedirs(OUT, exist_ok=True)
LIL = os.path.join(H, '..', '..', 'tools', 'fonts', 'LilitaOne.ttf')
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
INK = (43, 31, 28)
def F(s, mono=False): return ImageFont.truetype(MONO if mono else LIL, s)
def save(im, n): im.save(os.path.join(OUT, n + '.png'))
def ctext(d, xy, t, f, fill, stroke=0, sf=INK, anchor='mm'): d.text(xy, t, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf)
def sign(n, lines, bg, fg, w=1024, h=320, border=None, sizes=None, stroke=0):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im)
    if border: d.rectangle([10, 10, w - 11, h - 11], outline=border, width=12)
    sizes = sizes or [int(h * 0.55 / len(lines))] * len(lines); y = h / 2 - sum(sizes) * 0.55 + sizes[0] * 0.55
    for t, s in zip(lines, sizes): ctext(d, (w / 2, y), t, F(s), fg, stroke); y += s * 1.1
    save(im, n)
R = random.Random(7)
# ---------- walls / floors ----------
im = Image.new('RGB', (512, 512), (150, 160, 214)); d = ImageDraw.Draw(im)       # dorm wall: periwinkle with faint stars
for _ in range(60):
    x, y, r = R.randrange(512), R.randrange(512), R.choice((3, 4, 5)); d.regular_polygon((x, y, r), 5, fill=(172, 182, 230))
save(im, 'dwall')
im = Image.new('RGB', (512, 512), (198, 152, 104)); d = ImageDraw.Draw(im)       # warm plank floor
for i in range(8):
    c = (198 - (i % 3) * 10, 152 - (i % 2) * 8, 104 - (i % 3) * 6); d.rectangle([0, i * 64, 512, i * 64 + 62], fill=c); d.line([0, i * 64 + 63, 512, i * 64 + 63], fill=(140, 100, 64), width=2)
    for k in range(3): x = (i * 173 + k * 211) % 512; d.line([x, i * 64, x, i * 64 + 63], fill=(150, 108, 70), width=2)
save(im, 'dfloor')
im = Image.new('RGB', (512, 512), (247, 226, 190)); d = ImageDraw.Draw(im)       # home: cream wallpaper with little flowers
for y in range(0, 512, 64):
    for x in range(0 if (y // 64) % 2 else 32, 512, 64):
        for k in range(5): a = k * 1.2566; d.ellipse([x + 7 * math.cos(a) - 5, y + 7 * math.sin(a) - 5, x + 7 * math.cos(a) + 5, y + 7 * math.sin(a) + 5], fill=(236, 160, 150))
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(242, 194, 48))
save(im, 'hwall')
im = Image.new('RGB', (512, 512), (230, 224, 210)); d = ImageDraw.Draw(im)       # checker kitchen tiles
for y in range(0, 512, 64):
    for x in range(0, 512, 64):
        if (x // 64 + y // 64) % 2: d.rectangle([x, y, x + 63, y + 63], fill=(70, 120, 150))
save(im, 'hfloor')
im = Image.new('RGB', (512, 512), (214, 218, 226)); d = ImageDraw.Draw(im)       # plane cabin panel
for y in range(0, 512, 128): d.line([0, y, 512, y], fill=(190, 196, 206), width=4)
save(im, 'pwall')
im = Image.new('RGB', (256, 256), (40, 70, 140)); d = ImageDraw.Draw(im)        # plane seat fabric
for y in range(0, 256, 16):
    for x in range(0 if (y // 16) % 2 else 8, 256, 16): d.rectangle([x, y, x + 5, y + 5], fill=(232, 80, 106))
save(im, 'seat')
im = Image.new('RGB', (512, 512), (120, 70, 60)); d = ImageDraw.Draw(im)        # plane carpet
for _ in range(400): x, y = R.randrange(512), R.randrange(512); d.ellipse([x, y, x + 6, y + 6], fill=(150, 90, 70))
save(im, 'pcarpet')
im = Image.new('RGB', (512, 512), (232, 214, 176)); d = ImageDraw.Draw(im)      # library wall: wood panelling
for x in range(0, 512, 85): d.rectangle([x, 0, x + 80, 512], fill=(205, 160, 104)); d.rectangle([x + 10, 20, x + 70, 240], outline=(170, 120, 70), width=4); d.rectangle([x + 10, 270, x + 70, 490], outline=(170, 120, 70), width=4)
save(im, 'lwall')
im = Image.new('RGB', (512, 512), (150, 60, 66)); d = ImageDraw.Draw(im)        # library carpet
for y in range(0, 512, 32):
    for x in range(0 if (y // 32) % 2 else 16, 512, 32): d.regular_polygon((x, y, 8), 4, fill=(190, 150, 70))
save(im, 'lcarpet')
im = Image.new('RGB', (512, 512), (70, 58, 120)); d = ImageDraw.Draw(im)        # brain control room: purple panels with circuit lines
for _ in range(30):
    x, y = R.randrange(512), R.randrange(512); L = R.randrange(40, 140); d.line([x, y, x + L, y], fill=(110, 96, 180), width=4); d.line([x + L, y, x + L, y + 50], fill=(110, 96, 180), width=4); d.ellipse([x + L - 7, y + 43, x + L + 7, y + 57], fill=(150, 220, 255))
save(im, 'bwall')
im = Image.new('RGB', (512, 512), (225, 228, 236)); d = ImageDraw.Draw(im)      # gym: rubber floor
for y in range(0, 512, 128):
    for x in range(0, 512, 128): d.rectangle([x + 2, y + 2, x + 125, y + 125], fill=(60, 66, 80))
save(im, 'gfloor')
im = Image.new('RGB', (512, 512), (240, 240, 236)); d = ImageDraw.Draw(im)
d.rectangle([0, 200, 512, 260], fill=(232, 80, 106)); d.rectangle([0, 270, 512, 290], fill=(242, 194, 48)); save(im, 'gwall')
# ---------- windows ----------
for n, sky, lit in (('wnight', (40, 52, 140), True), ('wday', (150, 205, 240), False)):
    im = Image.new('RGB', (512, 640), sky); d = ImageDraw.Draw(im)
    if lit:
        for _ in range(40): x, y = R.randrange(512), R.randrange(320); d.ellipse([x, y, x + 3, y + 3], fill=(255, 245, 200))
        d.ellipse([340, 60, 440, 160], fill=(255, 236, 160)); d.ellipse([372, 50, 462, 140], fill=sky)
    else:
        d.ellipse([360, 60, 460, 160], fill=(255, 230, 120))
        for cx in (120, 300): d.ellipse([cx - 70, 140, cx + 70, 200], fill=(255, 255, 255)); d.ellipse([cx - 40, 110, cx + 40, 180], fill=(255, 255, 255))
    for i in range(9):
        x = i * 60 - 10; h = 200 + (i * 53) % 170; c = (34, 40, 90) if lit else (120, 150, 190); d.rectangle([x, 640 - h, x + 54, 640], fill=c)
        for wy in range(640 - h + 14, 630, 30):
            for wx in (x + 10, x + 30):
                if (wx * 7 + wy) % 3: d.rectangle([wx, wy, wx + 10, wy + 14], fill=(255, 214, 110) if lit and (wx + wy) % 5 else (90, 100, 160) if lit else (220, 235, 250))
    save(im, n)
im = Image.new('RGB', (256, 320), (24, 30, 80)); d = ImageDraw.Draw(im)         # plane window at night: stars + a wing light
for _ in range(30): x, y = R.randrange(256), R.randrange(320); d.ellipse([x, y, x + 3, y + 3], fill=(255, 245, 210))
d.polygon([(0, 250), (256, 200), (256, 236), (0, 290)], fill=(170, 176, 196)); d.ellipse([224, 196, 244, 216], fill=(232, 60, 60)); save(im, 'pwin')
# ---------- dorm signs & screens ----------
im = Image.new('RGB', (600, 300), (20, 20, 26)); d = ImageDraw.Draw(im)         # bedside digital clock
ctext(d, (300, 150), '3:12', F(190, True), (255, 60, 60)); ctext(d, (540, 240), 'AM', F(44, True), (255, 60, 60)); save(im, 'c312')
im = Image.new('RGB', (600, 300), (20, 20, 26)); d = ImageDraw.Draw(im)
ctext(d, (300, 150), '11:00', F(170, True), (90, 230, 140)); ctext(d, (540, 240), 'PM', F(44, True), (90, 230, 140)); save(im, 'c1100')
im = Image.new('RGB', (600, 300), (20, 20, 26)); d = ImageDraw.Draw(im)
ctext(d, (300, 150), '7:00', F(190, True), (255, 214, 90)); ctext(d, (540, 240), 'AM', F(44, True), (255, 214, 90)); save(im, 'c700')
for NX in range(10):
  im = Image.new('RGB', (600, 760), (250, 248, 240)); d = ImageDraw.Draw(im)     # wall calendar: NX red X's
  d.rectangle([0, 0, 600, 130], fill=(214, 60, 58)); ctext(d, (300, 66), 'MARCH', F(84), (255, 255, 255))
  for i in range(28):
      x, y = 20 + (i % 7) * 82, 150 + (i // 7) * 150; d.rectangle([x, y, x + 76, y + 140], outline=(180, 170, 160), width=3); ctext(d, (x + 20, y + 22), str(i + 1), F(28), (120, 110, 100))
      if i in (2, 5, 9, 13, 16, 18, 21, 24, 26)[:NX]: d.line([x + 10, y + 30, x + 66, y + 126], fill=(220, 40, 40), width=12); d.line([x + 66, y + 30, x + 10, y + 126], fill=(220, 40, 40), width=12)
  save(im, f'cal{NX}')
im = Image.new('RGB', (500, 500), (255, 233, 110)); d = ImageDraw.Draw(im)      # sticky note
ctext(d, (250, 140), '"It only', F(80), INK); ctext(d, (250, 230), 'happens', F(80), INK); ctext(d, (250, 320), 'ONCE!"', F(96), (214, 50, 50)); ctext(d, (250, 420), '- everyone', F(48), (90, 80, 70)); save(im, 'note')
sign('poster1', ['THE', 'NAPS', 'WORLD TOUR'], (232, 80, 106), (255, 240, 200), 600, 840, (255, 240, 200), [110, 230, 70], 6)
sign('poster2', ['SLEEP', 'IS FOR', 'THE WEAK'], (40, 40, 60), (120, 230, 160), 600, 840, (120, 230, 160), [150, 120, 120], 4)
for k, c in enumerate(((47, 125, 192), (47, 154, 74), (214, 74, 58))): sign(f'exam{k + 1}', [f'EXAM {k + 1}'], c, (255, 255, 255), 512, 160, None, [100], 5)
im = Image.new('RGB', (360, 640), (24, 26, 46)); d = ImageDraw.Draw(im)        # sleep app on the phone
ctext(d, (180, 80), 'SLEEP', F(54), (160, 170, 255)); ctext(d, (180, 250), '4h', F(200), (255, 90, 90)); ctext(d, (180, 400), '02m', F(90), (255, 90, 90))
d.rounded_rectangle([40, 480, 320, 540], 20, fill=(255, 90, 90)); ctext(d, (180, 512), 'BAD', F(44), (255, 255, 255)); save(im, 'sleepapp')
im = Image.new('RGB', (640, 420), (30, 18, 40)); d = ImageDraw.Draw(im)        # roommate's laptop
ctext(d, (320, 90), 'DEMON+', F(110), (255, 216, 74), 4); ctext(d, (320, 210), 'FREE TRIAL', F(80), (255, 255, 255)); ctext(d, (320, 320), 'ENDED', F(110), (232, 60, 80), 4); save(im, 'demonplus')
def sheet(n, hi=False, rows=9):         # the sleep spreadsheet board
    im = Image.new('RGB', (1200, 900), (250, 252, 248)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1200, 110], fill=(47, 154, 74)); ctext(d, (600, 58), 'SLEEP LOG.xlsx', F(76), (255, 255, 255))
    cols = [('NIGHT', 150), ('BEDTIME', 250), ('HOURS', 230), ('POSITION', 300), ('DEMON?', 270)]
    x = 0; y0 = 120
    for t, w in cols: d.rectangle([x, y0, x + w, y0 + 70], fill=(220, 236, 222)); ctext(d, (x + w / 2, y0 + 36), t, F(44), INK); x += w
    data = [('1', '3:40', '4', 'BACK', 'YES'), ('2', '11:00', '8', 'SIDE', 'no'), ('3', '2:55', '4', 'BACK', 'YES'), ('4', '11:10', '8', 'SIDE', 'no'), ('5', '4:05', '3', 'BACK', 'YES'),
            ('6', '11:00', '7', 'SIDE', 'no'), ('7', '3:30', '4', 'BACK', 'YES'), ('8', '10:50', '8', 'SIDE', 'no'), ('9', '3:15', '4', 'BACK', 'YES')]
    for r, row in enumerate(data[:rows]):
        y = y0 + 80 + r * 76; bad = row[4] == 'YES'
        if hi and bad: d.rectangle([0, y - 4, 1200, y + 68], fill=(255, 226, 120))
        x = 0
        for (t, w), v in zip(cols, row):
            col = (214, 50, 50) if v == 'YES' or (hi and bad and t in ('HOURS', 'POSITION')) else INK
            ctext(d, (x + w / 2, y + 32), v, F(46), col); x += w
        d.line([0, y + 70, 1200, y + 70], fill=(200, 210, 200), width=2)
    x = 0
    for t, w in cols: d.line([x, y0, x, 900], fill=(200, 210, 200), width=2); x += w
    save(im, n)
for r in range(10): sheet(f'sheet{r}', False, r)
sheet('sheethi', True)
sign('audited', ['AUDITED'], (255, 255, 255), (214, 50, 50), 600, 220, (214, 50, 50), [120], 0)
sign('visitor', ['VISITOR'], (255, 255, 255), (47, 125, 192), 400, 160, (47, 125, 192), [80], 0)
# ---------- home ----------
sign('fragile', ['FRAGILE:', 'GARLIC'], (196, 150, 96), (180, 40, 40), 600, 400, (180, 40, 40), [120, 130], 0)
sign('homesign', ['HOME SWEET', 'HOME'], (250, 244, 228), (120, 60, 60), 800, 360, (210, 150, 80), [110, 130], 0)
sign('broomrule', ["GRANDPA'S", 'RULE #1:', 'SLEEP WITH', 'A BROOM'], (245, 236, 210), INK, 600, 700, (138, 90, 58), [70, 90, 90, 100], 0)
im = Image.new('RGB', (500, 400), (120, 170, 210)); d = ImageDraw.Draw(im)      # family photo
for k, (x, c) in enumerate(((120, (232, 115, 90)), (250, (44, 63, 122)), (380, (138, 90, 58)))):
    d.ellipse([x - 45, 120, x + 45, 210], fill=(255, 255, 255), outline=INK, width=6); d.rounded_rectangle([x - 50, 210, x + 50, 360], 40, fill=c, outline=INK, width=6)
    d.ellipse([x - 22, 150, x - 10, 166], fill=INK); d.ellipse([x + 10, 150, x + 22, 166], fill=INK); d.arc([x - 20, 160, x + 20, 190], 20, 160, fill=INK, width=5)
save(im, 'photo')
# ---------- plane ----------
sign('seatbelt', ['FASTEN', 'SEATBELT'], (30, 34, 44), (255, 214, 90), 600, 300, None, [110, 110], 0)
im = Image.new('RGB', (640, 400), (16, 40, 70)); d = ImageDraw.Draw(im)
ctext(d, (320, 70), 'RED-EYE FLIGHT 312', F(56), (255, 255, 255)); d.arc([60, 120, 580, 520], 200, 340, fill=(255, 214, 90), width=8)
d.polygon([(300, 140), (340, 150), (300, 160)], fill=(255, 255, 255)); ctext(d, (320, 330), 'LOCAL TIME 3:12 AM', F(50), (255, 120, 120)); save(im, 'flightmap')
# ---------- library ----------
sign('finals', ['FINALS WEEK'], (214, 74, 58), (255, 255, 255), 1400, 300, (255, 220, 120), [170], 6)
sign('quiet', ['QUIET', 'PLEASE'], (47, 90, 60), (250, 244, 228), 500, 300, (240, 200, 110), [100, 100], 0)
sign('oneinfour', ['MORE THAN', '1 IN 4', 'STUDENTS'], (255, 255, 255), (47, 90, 192), 700, 600, (47, 90, 192), [80, 160, 80], 0)
sign('again', ['AGAIN!'], (232, 80, 106), (255, 255, 255), 600, 260, None, [170], 6)
sign('coffee', ['FREE', 'COFFEE'], (90, 56, 40), (255, 230, 190), 500, 300, (255, 230, 190), [100, 110], 0)
# ---------- brain control room ----------
sign('muscoff', ['MUSCLES:', 'OFF'], (40, 40, 60), (255, 90, 90), 600, 300, (255, 90, 90), [90, 140], 0)
sign('muscon', ['MUSCLES:', 'ON'], (40, 40, 60), (90, 230, 140), 600, 300, (90, 230, 140), [90, 140], 0)
sign('mindawake', ['MIND:', 'AWAKE'], (40, 40, 60), (255, 214, 90), 600, 300, (255, 214, 90), [90, 140], 0)
sign('mindasleep', ['MIND:', 'ASLEEP'], (40, 40, 60), (140, 150, 220), 600, 300, (140, 150, 220), [90, 140], 0)
sign('dreamproj', ['DREAM', 'PROJECTOR'], (232, 80, 106), (255, 255, 255), 600, 300, None, [110, 110], 0)
sign('brainhq', ['BRAIN HQ'], (242, 167, 184), (120, 40, 70), 1000, 260, (120, 40, 70), [170], 0)
im = Image.new('RGB', (800, 500), (10, 12, 30)); d = ImageDraw.Draw(im)        # dream screen: the shadow over a bedroom
d.rectangle([0, 330, 800, 500], fill=(60, 50, 100)); d.rectangle([90, 300, 470, 380], fill=(44, 63, 122)); d.ellipse([360, 60, 560, 250], fill=(30, 26, 50)); d.ellipse([300, 200, 620, 460], fill=(30, 26, 50))
d.ellipse([410, 120, 450, 150], fill=(255, 216, 74)); d.ellipse([470, 120, 510, 150], fill=(255, 216, 74)); save(im, 'dreamscreen')
# ---------- gym ----------
sign('gymsign', ['IRON & SNEAKERS', 'GYM'], (40, 44, 60), (242, 194, 48), 1000, 300, (242, 194, 48), [80, 140], 0)
im = Image.new('RGB', (400, 200), (20, 30, 24)); d = ImageDraw.Draw(im); ctext(d, (200, 100), 'SAME GLITCH', F(56), (90, 230, 140)); save(im, 'tmscreen')
# reuse plain textures
print('textures ->', OUT, len(os.listdir(OUT)))
