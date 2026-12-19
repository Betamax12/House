"""Sparse SFX under the score (title whoosh, slam, stamp, match strike, pages, crowd), times from the shot timeline."""
import sys, numpy as np, soundfile as sf
sys.path.insert(0, '../blender'); import timeline
from _base import *
S = {s[0]: s[1] for s in timeline.SHOTS}; F = lambda sid, f: (S[sid] + f) / 30.0
X = np.zeros(N, np.float32)
place(X, whoosh(0.5, 300, 3000), F('s02a', 0), 0.5); place(X, hit(50), F('s02a', 6), 0.6)                     # title drop
place(X, knock(), F('s10a', 15), 1.0); place(X, hit(70), F('s10a', 15), 0.5)                                    # docket slam
place(X, whoosh(0.3, 500, 5000), F('s15b', 10), 0.4); place(X, knock(), F('s15b', 18), 1.0); place(X, hit(45), F('s15b', 18), 0.7)   # stamp
for k in range(10): place(X, rustle(0.12), F('s15a', 6 + k * 4), 0.25)                                         # calendar pages
place(X, filt(noise(0.25), 1500, 7000) * env(int(0.25 * SR), 0.005, 0.08), F('s16b', 12), 0.5)                # match strike
place(X, filt(noise(1.2), 200, 1200) * 0.3, F('s16b', 13), 0.3)                                                # flame whoomp
place(X, filt(noise(3.5), 300, 2500) * 0.25, F('s14a', 0), 0.35)                                                # crowd murmur
for k in range(3): place(X, filt(noise(0.18), 300, 2000) * env(int(0.18 * SR), 0.01, 0.06), F('s04b', 6 + k * 8), 0.5)   # coughs
place(X, tick(), F('m5', 0), 0.6); place(X, tick(), F('m5', 7), 0.6)
sf.write('sfx.wav', X, SR); print('sfx.wav')
