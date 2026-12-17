import sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
fa, fb, font, out = sys.argv[1:5]
W, H, MID = 1080, 1920, 980
def fill(p, w, h, fx, fy):
    im = Image.open(p).convert('RGB'); s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))
def glow(im):
    g = im.point(lambda v: max(0, (v - 128) * 2)).filter(ImageFilter.GaussianBlur(20))
    return Image.blend(im, ImageChops.screen(im, g), 0.4)
top = glow(ImageEnhance.Contrast(fill(fa, W, MID + 40, 0.5, 0.05)).enhance(1.12))
bot = glow(ImageEnhance.Contrast(fill(fb, W, H - MID + 40, 0.5, float(sys.argv[5]))).enhance(1.12))
c = Image.new('RGB', (W, H)); c.paste(bot, (0, MID - 40))
random.seed(13); pts = [(x, MID + random.randint(-22, 22)) for x in range(0, W + 90, 90)]
m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([(0, 0), (W, 0)] + pts[::-1][:0] + [(W, pts[-1][1])] + pts[::-1] + [(0, 0)], fill=255)
c.paste(top, (0, 0), m.crop((0, 0, W, MID + 40)))
d = ImageDraw.Draw(c); d.line(pts, fill='white', width=8)
# vignette
v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse((-300, -200, W + 300, H + 200), fill=255)
c = Image.composite(c, Image.new('RGB', (W, H)), v.filter(ImageFilter.GaussianBlur(160)).point(lambda a: 90 + a * 165 // 255))
d = ImageDraw.Draw(c)
def text(t, y, size, col, stroke, maxw=1000):
    f = ImageFont.truetype(font, size)
    while d.textlength(t, font=f) > maxw: size -= 4; f = ImageFont.truetype(font, size)
    x = (W - d.textlength(t, font=f)) / 2
    d.text((x + 10, y + 12), t, font=f, fill=(0, 0, 0), stroke_width=stroke, stroke_fill=(0, 0, 0))
    d.text((x, y), t, font=f, fill=col, stroke_width=stroke, stroke_fill=(20, 10, 10))
text('JASON', 40, 230, (245, 245, 245), 14)
text('VS', MID - 120, 210, (255, 200, 30), 14)
text('WENDIGO', H - 300, 220, (230, 30, 45), 14)
c.save(out, quality=93)
