import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
# args: jasonimg cx cy zoom  wenimg cx cy zoom  font out
ja, jcx, jcy, jz, wa, wcx, wcy, wz, font, out = sys.argv[1:11]
W, H = 1080, 1920
def plate(p, cx, cy, z, ty, sat=1.25):
    im = Image.open(p).convert('RGB'); s = W / im.width * float(z)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = max(0, min(im.width - W, int(im.width * float(cx) - W / 2))); y = int(im.height * float(cy) - ty)
    c = Image.new('RGB', (W, H)); c.paste(im, (-x, -y))
    c = ImageEnhance.Color(ImageEnhance.Contrast(c).enhance(1.15)).enhance(sat)
    g = c.point(lambda v: max(0, (v - 120) * 2)).filter(ImageFilter.GaussianBlur(18))
    return Image.blend(c, ImageChops.screen(c, g), 0.4)
J = plate(ja, jcx, jcy, jz, 600); Wd = plate(wa, wcx, wcy, wz, 1330)
# diagonal split: top-left Jason / bottom-right Wendigo
A, B = 1010, 830          # split y at left / right edge
m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([(0, 0), (W, 0), (W, B), (0, A)], fill=255)
c = Image.composite(J, Wd, m.filter(ImageFilter.GaussianBlur(1)))
d = ImageDraw.Draw(c, 'RGBA')
# glowing split line
gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).line([(0, A), (W, B)], fill=(255, 240, 200, 255), width=26)
c.paste(gl.filter(ImageFilter.GaussianBlur(14)), (0, 0), gl.filter(ImageFilter.GaussianBlur(14)))
d = ImageDraw.Draw(c, 'RGBA'); d.line([(0, A), (W, B)], fill=(255, 255, 255, 255), width=9)
def F(s): return ImageFont.truetype(font, s)
def txt(t, xy, size, col, stroke=12, anchor='mm', rot=0, shadow=10):
    f = F(size); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.text((xy[0] + shadow, xy[1] + shadow), t, font=f, fill=(0, 0, 0, 200), stroke_width=stroke, stroke_fill=(0, 0, 0, 200), anchor=anchor)
    ld.text(xy, t, font=f, fill=col, stroke_width=stroke, stroke_fill=(15, 8, 8), anchor=anchor)
    if rot: lay = lay.rotate(rot, center=xy, resample=Image.BICUBIC)
    c.alpha_composite(lay) if c.mode == 'RGBA' else c.paste(lay, (0, 0), lay)
# VS badge
cx = 850; cy = int(A + (B - A) * cx / W)
d.ellipse((cx - 135, cy - 135, cx + 135, cy + 135), fill=(15, 8, 8, 255))
d.ellipse((cx - 120, cy - 120, cx + 120, cy + 120), fill=(255, 196, 30, 255))
txt('VS', (cx, cy + 6), 150, (200, 20, 30), stroke=8, shadow=0)
# hook + names
txt('WHO WINS?', (W // 2, 150), 190, (255, 214, 40), stroke=16, rot=3)
txt('JASON', (230, 350), 125, (90, 190, 255), stroke=12, rot=3)
txt('WENDIGO', (W - 300, H - 265), 125, (255, 50, 60), stroke=12, rot=3)
txt("CAN'T DIE  vs  CAN'T STOP EATING", (W // 2, H - 110), 62, (255, 255, 255), stroke=9, shadow=6)
c.convert('RGB').save(out, quality=93)
