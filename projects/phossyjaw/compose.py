"""Assemble per-shot frame folders into one 30 fps video with moving dissolves over each shot's handle frames.
python3 compose.py work/proxy1 out.mp4 [crf]"""
import sys, os, subprocess, numpy as np
from PIL import Image
sys.path.insert(0, 'blender'); import timeline
D, OUT = sys.argv[1], sys.argv[2]; CRF = sys.argv[3] if len(sys.argv) > 3 else '20'
SH = timeline.SHOTS
def load(sid, f):
    p = os.path.join(D, sid, f'f{f:04d}.jpg')
    if not os.path.exists(p):   # fall back to nearest rendered frame
        fs = sorted(os.listdir(os.path.join(D, sid))); p = os.path.join(D, sid, fs[min(len(fs) - 1, f)]) if fs else None
    return np.asarray(Image.open(p).convert('RGB'), np.float32)
w, h = Image.open(os.path.join(D, SH[0][0], 'f0000.jpg')).size
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '30', '-i', '-',
                       '-c:v', 'libx264', '-crf', CRF, '-preset', 'medium', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
for i, (sid, st, L, H) in enumerate(SH):
    pH = SH[i - 1][3] if i else 0
    for k in range(L):
        img = load(sid, k)
        if i and k < pH:
            a = (k + 1) / (pH + 1); prev = load(SH[i - 1][0], SH[i - 1][2] + k)
            img = prev * (1 - a) + img * a
        if sid == 's18b':   # final fade to black over the last 40 frames
            img = img * max(0.0, min(1.0, (L - 4 - k) / 40))
        ff.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print('wrote', OUT)
