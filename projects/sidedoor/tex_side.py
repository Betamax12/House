"""Side Door textures -> data/tex/*.png (signs, floors, walls). Run: python3 tex_side.py"""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'data', 'tex'); os.makedirs(D, exist_ok=True)
FB = '/home/user/House/tools/fonts'
def font(sz):
    if os.path.exists(f'{FB}/LilitaOne.ttf'): return ImageFont.truetype(f'{FB}/LilitaOne.ttf', sz)
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', sz)
def ctext(d, box, txt, sz, fill, stroke=0, sfill=None):
    f = font(sz); x0, y0, x1, y1 = box; bb = d.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    d.text(((x0 + x1 - (bb[2] - bb[0])) / 2 - bb[0], (y0 + y1 - (bb[3] - bb[1])) / 2 - bb[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
R = random.Random(42)
# building sign (brushed brass letters on navy)
im = Image.new('RGB', (1024, 256), '#1f2a44'); d = ImageDraw.Draw(im)
d.rectangle((10, 10, 1013, 245), outline='#e5c158', width=8); ctext(d, (0, 0, 1024, 256), 'OAKMONT TOWER', 120, '#f2d27a', 4, '#7a5a1e'); im.save(f'{D}/bsign.png')
# club sign 1942 (cream on maroon, palm marks)
im = Image.new('RGB', (1024, 256), '#6e1f24'); d = ImageDraw.Draw(im)
d.rectangle((12, 12, 1011, 243), outline='#f2e2b8', width=10); ctext(d, (0, 0, 1024, 256), 'COCOANUT GROVE', 112, '#f6e7bf', 4, '#3a0d10'); im.save(f'{D}/csign.png')
# 1942 caption card
im = Image.new('RGB', (512, 256), '#f2e6c8'); d = ImageDraw.Draw(im)
d.rectangle((8, 8, 503, 247), outline='#3a2a1a', width=10); ctext(d, (0, 20, 512, 170), '1942', 140, '#3a2a1a'); ctext(d, (0, 160, 512, 240), 'BOSTON', 56, '#6e1f24'); im.save(f'{D}/y1942.png')
# lobby floor: big cream marble tiles with grey veins + dark grout
im = Image.new('RGB', (512, 512), '#efe8dc'); d = ImageDraw.Draw(im)
for i in range(2):
    for j in range(2):
        c = '#f1eadf' if (i + j) % 2 == 0 else '#e2d8c8'; d.rectangle((i * 256, j * 256, i * 256 + 255, j * 256 + 255), fill=c)
for _ in range(14):
    x, y = R.randrange(512), R.randrange(512); pts = [(x, y)]
    for _ in range(6): x += R.randint(-40, 40); y += R.randint(10, 50); pts.append((x, y))
    d.line(pts, fill='#c9bfb2', width=2)
for k in (0, 256, 511): d.line((k, 0, k, 512), fill='#9c8f80', width=4); d.line((0, k, 512, k), fill='#9c8f80', width=4)
im.save(f'{D}/lfloor.png')
# sidewalk pavers
im = Image.new('RGB', (512, 512), '#cfc7bb'); d = ImageDraw.Draw(im)
for i in range(4):
    for j in range(4):
        c = R.choice(['#d4ccc0', '#c9c1b4', '#d9d2c6']); d.rectangle((i * 128 + 2, j * 128 + 2, i * 128 + 125, j * 128 + 125), fill=c)
for _ in range(40): x, y = R.randrange(512), R.randrange(512); d.ellipse((x, y, x + 3, y + 3), fill='#b3aa9c')
im.save(f'{D}/walk.png')
# stone facade blocks
im = Image.new('RGB', (512, 512), '#d9cbb4'); d = ImageDraw.Draw(im)
for j in range(8):
    off = 64 if j % 2 else 0
    for i in range(-1, 5):
        x0 = i * 128 + off; c = R.choice(['#dccfb8', '#d3c4ab', '#e2d6c0']); d.rectangle((x0 + 3, j * 64 + 3, x0 + 124, j * 64 + 60), fill=c)
im.save(f'{D}/facade.png')
# lobby wall: warm wood slats
im = Image.new('RGB', (512, 512), '#b9834e'); d = ImageDraw.Draw(im)
for i in range(16): d.rectangle((i * 32, 0, i * 32 + 27, 512), fill=R.choice(['#bf8a54', '#b17b47', '#c6915c']))
im.save(f'{D}/lwall.png')
# club wallpaper: cream with palm-leaf stripes
im = Image.new('RGB', (512, 512), '#ead9b0'); d = ImageDraw.Draw(im)
for i in range(8):
    x = i * 64 + 32; d.line((x, 0, x, 512), fill='#c9a86a', width=6)
    for y in range(20, 512, 64):
        for s in (-1, 1): d.polygon([(x, y), (x + s * 26, y + 14), (x + s * 6, y + 22)], fill='#8a9a5a')
im.save(f'{D}/cwall.png')
# club dance floor: warm parquet
im = Image.new('RGB', (512, 512), '#8a5a34'); d = ImageDraw.Draw(im)
for j in range(8):
    for i in range(4):
        x0 = i * 128 + (64 if j % 2 else 0); d.rectangle((x0 % 512 + 2, j * 64 + 2, x0 % 512 + 125, j * 64 + 61), fill=R.choice(['#8f5f37', '#7f522e', '#9a693f']))
im.save(f'{D}/cfloor.png')
# exit sign (red EXIT, white bg) and push decal
im = Image.new('RGB', (512, 192), '#f4f4f0'); d = ImageDraw.Draw(im); d.rectangle((6, 6, 505, 185), outline='#c8352e', width=10); ctext(d, (0, 0, 512, 192), 'EXIT', 130, '#d8342c'); im.save(f'{D}/exit.png')
im = Image.new('RGB', (256, 96), '#e5c158'); d = ImageDraw.Draw(im); ctext(d, (0, 0, 256, 96), 'PUSH', 64, '#2b2a33'); im.save(f'{D}/push.png')
# microwave display "0:00" and "POPCORN"
im = Image.new('RGB', (256, 96), '#14261a'); d = ImageDraw.Draw(im); ctext(d, (0, 0, 256, 96), 'POPCORN', 44, '#6bff8a'); im.save(f'{D}/mwave.png')
# street backdrop: city skyline band
im = Image.new('RGB', (1024, 384), '#bfdcf0'); d = ImageDraw.Draw(im)
x = 0
while x < 1024:
    w = R.randint(60, 130); h = R.randint(140, 360); c = R.choice(['#8fa7c4', '#a3b6cf', '#7d95b5', '#b5c4d8'])
    d.rectangle((x, 384 - h, x + w, 384), fill=c)
    for wy in range(384 - h + 14, 380, 24):
        for wx in range(x + 8, x + w - 10, 18): d.rectangle((wx, wy, wx + 9, wy + 12), fill='#dfe9f5')
    x += w + R.randint(2, 10)
im.save(f'{D}/skyline.png')
print('tex ok', sorted(os.listdir(D)))
