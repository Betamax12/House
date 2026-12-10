"""Canvas textures for Ten Alarms (phone screens, clock face, signs, walls) -> data/tex/*.png  (python3 tex_alarm.py)"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, 'data', 'tex'); os.makedirs(OUT, exist_ok=True)
LIL = os.path.join(H, '..', '..', 'tools', 'fonts', 'LilitaOne.ttf')
INK = (43, 31, 28)
def F(s): return ImageFont.truetype(LIL, s)
def save(im, n): im.save(os.path.join(OUT, n + '.png'))
def ctext(d, xy, t, f, fill, stroke=0, sf=INK, anchor='mm'): d.text(xy, t, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf)
R = random.Random(11)
# ---------- walls / floors ----------
im = Image.new('RGB', (512, 512), (244, 214, 160)); d = ImageDraw.Draw(im)       # bedroom: warm butter wall with soft vertical stripes
for x in range(0, 512, 64): d.rectangle([x, 0, x + 22, 512], fill=(238, 204, 146))
save(im, 'awall')
im = Image.new('RGB', (512, 512), (176, 120, 84)); d = ImageDraw.Draw(im)        # walnut planks
for i in range(8):
    c = (176 - (i % 3) * 10, 120 - (i % 2) * 8, 84 - (i % 3) * 6); d.rectangle([0, i * 64, 512, i * 64 + 62], fill=c); d.line([0, i * 64 + 63, 512, i * 64 + 63], fill=(120, 80, 54), width=2)
    for k in range(3): x = (i * 173 + k * 211) % 512; d.line([x, i * 64, x, i * 64 + 63], fill=(130, 88, 60), width=2)
save(im, 'afloor')
im = Image.new('RGB', (512, 512), (238, 244, 248)); d = ImageDraw.Draw(im)       # bathroom: white subway tiles, lilac grout
for r in range(16):
    for c in range(-1, 5):
        x = c * 128 + (64 if r % 2 else 0); y = r * 32; d.rectangle([x + 2, y + 2, x + 126, y + 30], fill=(244, 248, 252), outline=(186, 176, 214), width=3)
save(im, 'btile')
im = Image.new('RGB', (512, 512), (120, 196, 210)); d = ImageDraw.Draw(im)       # bathroom floor: aqua penny-ish squares
for y in range(0, 512, 32):
    for x in range(0, 512, 32): d.rectangle([x + 2, y + 2, x + 29, y + 29], fill=(140, 210, 222) if (x + y) // 32 % 2 else (112, 188, 204))
save(im, 'bfloor')
# ---------- phone screens (portrait 360x640) ----------
TIMES = ['5:00', '5:05', '5:10', '5:15', '5:20', '5:30', '5:40', '5:45', '5:50', '6:00']
def phone_bg():
    im = Image.new('RGB', (360, 640), (24, 30, 54)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 360, 30], fill=(18, 22, 40)); ctext(d, (30, 16), '4:58', F(18), (230, 232, 240)); d.rectangle([310, 9, 340, 22], outline=(230, 232, 240), width=2)
    return im, d
for n in range(11):
    im, d = phone_bg(); ctext(d, (20, 58), 'Alarms', F(34), (255, 255, 255), anchor='lm'); ctext(d, (340, 58), '+', F(44), (255, 140, 66), anchor='rm')
    for i, t in enumerate(TIMES):
        y = 100 + i * 53; on = i < n
        d.rounded_rectangle([12, y, 348, y + 46], 12, fill=(40, 48, 82) if on else (32, 38, 62))
        ctext(d, (28, y + 24), t, F(30), (255, 255, 255) if on else (120, 126, 150), anchor='lm'); ctext(d, (112, y + 26), 'AM', F(16), (170, 176, 200) if on else (100, 106, 130), anchor='lm')
        d.rounded_rectangle([270, y + 10, 334, y + 38], 14, fill=(255, 140, 66) if on else (78, 84, 110)); cx = 320 if on else 284; d.ellipse([cx - 12, y + 12, cx + 12, y + 36], fill=(255, 255, 255))
    save(im, f'ph{n}')
im, d = phone_bg()
ctext(d, (180, 170), '6:00', F(120), (255, 255, 255)); ctext(d, (180, 250), 'ALARM 10 of 10', F(26), (255, 190, 120))
for k in range(3): d.arc([110 - k * 30, 330 - k * 30, 250 + k * 30, 470 + k * 30], 200, 340, fill=(255, 140, 66), width=6)
d.rounded_rectangle([40, 470, 320, 530], 30, fill=(78, 84, 110)); ctext(d, (180, 500), 'SNOOZE', F(30), (255, 255, 255))
d.rounded_rectangle([40, 550, 320, 610], 30, fill=(232, 68, 60)); ctext(d, (180, 580), 'STOP', F(30), (255, 255, 255))
save(im, 'phring')
im = Image.new('RGB', (360, 640), (10, 12, 20)); d = ImageDraw.Draw(im); ctext(d, (180, 300), 'OFF', F(70), (90, 96, 120)); ctext(d, (180, 370), 'zz...', F(34), (70, 76, 100)); save(im, 'phoff')
im = Image.new('RGB', (360, 640), (236, 240, 246)); d = ImageDraw.Draw(im)                       # the friend's chat at 8:05
d.rectangle([0, 0, 360, 90], fill=(255, 140, 66)); ctext(d, (180, 34), '8:05', F(30), (255, 255, 255)); ctext(d, (180, 68), 'You', F(22), (255, 240, 225))
d.rounded_rectangle([20, 130, 250, 190], 20, fill=(255, 255, 255)); ctext(d, (36, 160), 'where are you??', F(24), INK, anchor='lm')
d.rounded_rectangle([20, 210, 230, 270], 20, fill=(255, 255, 255)); ctext(d, (36, 240), 'we started', F(24), INK, anchor='lm')
d.rounded_rectangle([130, 320, 340, 390], 22, fill=(76, 180, 110)); ctext(d, (235, 355), 'on the way!', F(30), (255, 255, 255))
save(im, 'phchat')
# ---------- clock face (analog, no hands) ----------
im = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse([0, 0, 511, 511], fill=(252, 247, 234))
for k in range(60):
    a = k / 60 * 2 * math.pi; r0 = 228 if k % 5 else 210; d.line([256 + math.sin(a) * r0, 256 - math.cos(a) * r0, 256 + math.sin(a) * 240, 256 - math.cos(a) * 240], fill=INK, width=8 if k % 5 == 0 else 3)
for k in range(1, 13): a = k / 12 * 2 * math.pi; ctext(d, (256 + math.sin(a) * 172, 256 - math.cos(a) * 172), str(k), F(54), INK)
save(im, 'cface')
# ---------- pop signs ----------
def badge(n, t, bg, fg, w=600, h=300, s=170, r=60):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([8, 8, w - 9, h - 9], r, fill=bg, outline=INK, width=14)
    ctext(d, (w / 2, h / 2 + 6), t, F(s), fg, 10); save(im, n)
badge('ten', '10x', (255, 140, 66), (255, 255, 255))
badge('otw', 'ON THE WAY', (76, 180, 110), (255, 255, 255), 1000, 260, 120, 50)
badge('late', 'LATE!', (232, 68, 60), (255, 255, 255), 600, 260, 150)
for n in range(6):   # volume bar: speaker + n of 5 bars
    im = Image.new('RGBA', (600, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([6, 6, 593, 213], 50, fill=(255, 255, 255), outline=INK, width=12)
    d.polygon([(50, 90), (90, 90), (140, 50), (140, 170), (90, 130), (50, 130)], fill=INK)
    for k in range(5): x = 190 + k * 76; hh = 30 + k * 24; d.rounded_rectangle([x, 160 - hh, x + 52, 160], 10, fill=((232, 68, 60) if n == 5 else (255, 140, 66)) if k < n else (220, 222, 230))
    save(im, f'vol{n}')
im = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im)              # music note
d.ellipse([40, 170, 130, 236], fill=INK); d.rectangle([112, 40, 130, 205], fill=INK); d.polygon([(112, 40), (210, 70), (210, 110), (130, 86)], fill=INK); save(im, 'mnote')
# ---------- bedroom wall art ----------
im = Image.new('RGB', (400, 520), (126, 196, 220)); d = ImageDraw.Draw(im); d.ellipse([230, 60, 330, 160], fill=(255, 214, 90))
d.polygon([(0, 520), (0, 330), (140, 210), (260, 340), (400, 250), (400, 520)], fill=(92, 160, 112)); ctext(d, (200, 470), 'RISE & SHINE', F(46), (255, 255, 255), 6); save(im, 'poster')
im = Image.new('RGB', (420, 300), (255, 255, 255)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 420, 60], fill=(232, 68, 60)); ctext(d, (210, 32), 'WORK 8:00', F(40), (255, 255, 255))
ctext(d, (210, 140), 'DON\'T BE', F(56), INK); ctext(d, (210, 220), 'LATE', F(80), (232, 68, 60)); save(im, 'memo')
print('textures ok')
