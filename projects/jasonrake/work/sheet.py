import sys, glob
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]; fs = sorted(glob.glob(d + '/f*.jpg')); ims = [Image.open(f) for f in fs]; w, h = ims[0].size
cols = 6; rows = (len(ims) + cols - 1) // cols; s = 0.75; tw, th = int(w * s), int(h * s)
sh = Image.new('RGB', (tw * cols, th * rows))
for i, (f, im) in enumerate(zip(fs, ims)):
    im = im.resize((tw, th)); ImageDraw.Draw(im).text((4, 4), f[-8:-4], fill='yellow'); sh.paste(im, ((i % cols) * tw, (i // cols) * th))
sh.save(out, quality=85)
