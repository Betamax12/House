"""Phossy Jaw: original score, 68 bpm (cut grid 1.77 s = 2 beats), A minor -> C major -> A minor.
Sections follow Claude/script.md. Writes music.wav (and music_nomusic-friendly stems are not needed)."""
import numpy as np, soundfile as sf
from _base import *
B = 60 / 68.0                                   # one beat
M = np.zeros(N, np.float32)
def bt(b): return b * B                          # beat -> seconds
Am, F, C, G, Dm, E = (57, 60, 64), (53, 57, 60), (48, 52, 55, 60), (55, 59, 62), (50, 53, 57), (52, 56, 59)
prog = [Am, F, C, G]
# 0-3.5  hook: low drone + ghost music box (voice sits on top)
place(M, drone((33, 45), 4.2, 420), 0.0, 0.5)
for i, m in enumerate([76, 72, 69, 71]): place(M, ghostbox(m, 1.8), 0.25 + i * B, 0.32)
# 3.5 title hit
place(M, hit(38), 3.54, 0.9); place(M, rswell(1.2), 2.34, 0.35)
# 3.5-21.2  piano ostinato + music-box melody (warm past)
mel = [76, 74, 72, 71, 72, 69, 71, 72, 74, 76, 79, 77, 76, 74, 72, 71]
t0 = 3.54
for bar in range(10):                            # 10 bars of 2 beats = 17.7 s
    ch = prog[bar % 4]; tb = t0 + bar * 2 * B
    for k in range(4):                           # eighth-note broken chord
        place(M, piano(ch[k % len(ch)] - 12 + (12 if k == 3 else 0), 1.2, 0.5), tb + k * B / 2, 0.42)
    place(M, piano(ch[0] - 24, 2.2, 0.6), tb, 0.35)
    place(M, mbox(mel[(bar * 2) % 16] , 1.0), tb, 0.26); place(M, mbox(mel[(bar * 2 + 1) % 16], 1.0), tb + B, 0.22)
# 21.2-35.4 add strings + soft kick (illness creeps in: minor colour, Dm/E)
prog2 = [Am, Dm, F, E]
for bar in range(8):
    ch = prog2[bar % 4]; tb = 21.24 + bar * 2 * B
    place(M, pad([c - 12 for c in ch], 2 * B + 0.4, 1400), tb, 0.38)
    for k in range(4): place(M, piano(ch[k % 3] - 12, 1.0, 0.45), tb + k * B / 2, 0.36)
    place(M, kick(), tb, 0.45); place(M, kick(), tb + B, 0.3)
    if bar >= 4: place(M, heart(0.6), tb + B * 0.5, 0.5)
place(M, riser(2.0, 150, 2400), 33.4, 0.35)
# 35.4-38.9 montage: double-time 136 bpm pulse, ticking clock, heartbeat
for k in range(16):
    tb = 35.4 + k * B / 4
    place(M, tick(), tb, 0.35); 
    if k % 2 == 0: place(M, kick(), tb, 0.5)
    place(M, stab(57 + [0, 3, 7, 12][k % 4]), tb, 0.3)
place(M, cluster((57, 58, 64, 65), 3.6, 2200), 35.4, 0.3)
# 38.9-46.0 hollow, sparse (tram, doctor): low cello + lone music box
place(M, hit(34), 38.94, 0.6)
for i, (m, d) in enumerate([(45, 3.5), (41, 3.6)]): place(M, cello(m, d), 38.94 + i * 3.54, 0.45)
for i, m in enumerate([69, 67, 64, 62, 64, 60, 57, 59]): place(M, ghostbox(m, 1.6), 39.4 + i * B, 0.2)
# 46.0-53.1 the strike: C-major march, snare rolls, brass
progM = [C, G, Am, F]
for bar in range(4):
    ch = progM[bar % 4]; tb = 46.0 + bar * 2 * B
    place(M, brass([c for c in ch[:3]], 2 * B), tb, 0.3)
    for k in range(4):
        place(M, snare(), tb + k * B / 2, 0.22 if k % 2 else 0.32); place(M, piano(ch[k % 3], 1.0, 0.5), tb + k * B / 2, 0.36)
    place(M, kick(), tb, 0.5); place(M, piano(ch[0] - 24, 2.0, 0.6), tb, 0.36)
# 53.1-60.2 TODAY: bright and clean (glock + light pulse)
for bar in range(4):
    ch = [C, F, Am, G][bar]; tb = 53.1 + bar * 2 * B
    place(M, pad([c for c in ch], 2 * B + 0.3, 3000), tb, 0.28)
    for k in range(4): place(M, glock(ch[k % len(ch)] + 12, 1.2), tb + k * B / 2, 0.22)
    place(M, kick(), tb, 0.35); place(M, hat(), tb + B / 2, 0.15); place(M, hat(), tb + 1.5 * B, 0.15)
# 60.2-66 bookend: hook music box returns, drone, fade to black
place(M, drone((33, 45), 5.8, 380), 60.2, 0.45)
for i, m in enumerate([76, 72, 69, 71, 69]): place(M, ghostbox(m, 2.2), 60.4 + i * B * 1.2, 0.3)
M = filt(M, 35, 14000)
M /= np.abs(M).max() + 1e-9; M *= 0.89
sf.write('music.wav', M, SR)
print('music.wav', len(M) / SR, 's')
