"""Blink Man: original synthesized score + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times = story.py frames / 30 (voice: work/voice_tight.wav, 64.9 s).
Score (new for this video): F#-minor dark-synthwave arcade for the wheels (124 bpm, square arps, gated pad, four-on-the-floor) ->
hallway dread (low sub drone, detuned string-ish saw cluster, slow heartbeat) -> sneaky bassoon-like staccato in Bb minor for Bob ->
kalimba plinks at 2:13 -> rising tension (heartbeat speeds up, tremolo cluster, riser) with hard stingers on each blink ->
dead silence before CRUNCH -> comic chew + tuba burp -> bright glock "ding" on the sock -> unsettled synth bed -> synthwave reprise."""
import numpy as np, wave
exec(open(__file__.replace('audio.py', '_base.py')).read())
mus = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
# ---------------- instruments ----------------
def square(m, d=0.12, pw=0.5, cut=3000):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m)
    s = np.where((f * t) % 1 < pw, 1.0, -1.0)
    return filt((s * env(n, 0.002, d * 0.5)).astype(np.float32), None, cut) * 0.35
def saw(m, d, cut=1800, a=0.01, r=0.2):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(2 * ((midi(m + dt) * t) % 1) - 1 for dt in (-0.08, 0, 0.08)) / 3
    e = np.minimum(1, t / max(a, 1e-3)) * np.minimum(1, ((d - t) / max(r, 1e-3)).clip(0))
    return filt((s * e).astype(np.float32), None, cut)
def sub(m, d):
    n = int(d * SR); t = np.arange(n) / SR
    return fade((np.sin(2 * np.pi * midi(m) * t) * 0.8).astype(np.float32), 0.6, 0.8)
def bassoon(m, d=0.16):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m)
    s = np.tanh(2.2 * (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(4 * np.pi * f * t) + 0.3 * np.sin(6 * np.pi * f * t)))
    return filt((s * env(n, 0.01, d * 0.5)).astype(np.float32), 90, 1400) * 0.55
def kalimba(m, d=1.2):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 3.5) + 0.4 * np.sin(2 * np.pi * f * 3.02 * t) * np.exp(-t * 14) + 0.25 * np.sin(2 * np.pi * f * 5.6 * t) * np.exp(-t * 30)
    return (s * np.minimum(1, t / 0.002)).astype(np.float32) * 0.6
def glock(m, d=1.5):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m)
    return ((np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 2.2) * np.minimum(1, t / 0.001)).astype(np.float32) * 0.6
def heart(gain=1.0):
    n = int(0.5 * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    for dt, a in ((0, 1.0), (0.17, 0.7)):
        i = int(dt * SR); tt = t[: n - i]; f = 45 + 25 * np.exp(-tt * 40)
        out[i:] += (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 18) * a).astype(np.float32)
    return out * gain
def riser(d, lo=200, hi=3000):
    n = int(d * SR); t = np.arange(n) / SR; f = lo * (hi / lo) ** (t / d)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + filt(noise(d), 800, 9000) * 0.4 * (t / d)
    return (s * (t / d) ** 2).astype(np.float32)
def hit(lo=40):
    n = int(1.6 * SR); t = np.arange(n) / SR; f = lo + 60 * np.exp(-t * 8)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.5) + filt(noise(1.6), 100, 2000) * np.exp(-t * 12) * 0.8
    return s.astype(np.float32)
def tremolo(ms, d, cut=2400):
    n = int(d * SR); t = np.arange(n) / SR; s = saw(ms[0], d, cut, 0.5, 0.4)
    for m in ms[1:]: s = s + saw(m, d, cut, 0.5, 0.4)
    return (s / len(ms) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) * (t / d)).astype(np.float32)

# ---------------- score ----------------
def synthwave(t0, t1, gain=1.0, bpm=124):
    b = 60 / bpm; prog = [(54, [54, 57, 61]), (50, [50, 54, 57]), (45, [45, 49, 52]), (52, [52, 56, 59])]   # F#m D A E
    k = 0; t = t0
    while t < t1 - 0.05:
        root, ch = prog[(k // 4) % 4]
        place(mus, kick(), t, 0.55 * gain)
        if k % 2: place(mus, snare(), t, 0.3 * gain)
        place(mus, hat(), t + b / 2, 0.25 * gain)
        place(mus, square(root - 12, b * 0.45, 0.5, 900), t, 0.9 * gain); place(mus, square(root - 12, b * 0.4, 0.5, 900), t + b / 2, 0.7 * gain)
        for j in range(4): place(mus, square(ch[j % 3] + 12, b / 4 * 0.9, 0.25, 4200), t + j * b / 4, 0.5 * gain)
        if k % 4 == 0: place(mus, saw(ch[0], 4 * b, 1500, 0.05, 0.3) + saw(ch[1], 4 * b, 1500, 0.05, 0.3) + saw(ch[2], 4 * b, 1500, 0.05, 0.3), t, 0.18 * gain)
        t += b; k += 1
synthwave(T(0), T(248), 1.0)
place(mus, sub(30, T(430) - T(245)), T(245), 0.9)                                     # hallway dread
place(mus, tremolo([42, 43, 49], T(430) - T(250), 900), T(250), 0.35)
for k in range(9): place(mus, heart(), T(260) + k * 1.05, 0.45)
b = 60 / 104                                                                            # Bob: sneaky bassoon staccato, Bb minor
mel = [46, 49, 53, 49, 46, 45, 46, None, 53, 52, 53, 56, 53, 49, 46, None]
for k, t in beatgrid(T(431), T(637), 208):
    m = mel[k % len(mel)]
    if m: place(mus, bassoon(m - 12, 0.14), t, 0.8)
    if k % 2 == 0: place(mus, pizz(34 if (k // 8) % 2 == 0 else 37, 0.25), t, 0.5)
for k, m in enumerate([73, 76, 80, 78, 73, 71, 73, 68]): place(mus, kalimba(m), T(640) + k * 0.36, 0.55)   # 2:13
place(mus, sub(37, T(1376) - T(690)), T(690), 0.75)                                     # the long tension
place(mus, tremolo([49, 50, 55, 56], T(1374) - T(760), 1600), T(760), 0.5)
hb = T(700)
while hb < T(1372):                                                                     # heartbeat speeds up
    place(mus, heart(), hb, 0.5); hb += max(0.42, 1.1 - (hb - T(700)) * 0.03)
place(mus, riser(T(1374) - T(1300), 120, 2400), T(1300), 0.45)
place(mus, kalimba(80, 2.0), T(1648), 0.4); place(mus, kalimba(73, 2.0), T(1660), 0.3)
place(mus, pad([42, 45, 49], T(1911) - T(1690), 900), T(1690), 0.6)                   # unsettled after-bed
for k, m in enumerate([61, None, 64, 61, None, 59, 57, None, 61, None, 64, 66, None, 64, 61, None] * 3):
    if m: place(mus, kalimba(m, 0.9), T(1736) + k * 0.38, 0.3)
place(mus, sub(30, 2.0), T(1855), 0.7)
synthwave(T(1908), T(1965), 1.0)

# ---------------- SFX ----------------
def wheel_ticks(t0, t1, n0=26, n1=3):
    t = t0; k = 0
    while t < t1:
        place(sfx, tick(), t, 0.55); u = (t - t0) / (t1 - t0); t += 1 / (n0 * (1 - u) + n1 * u); k += 1
wheel_ticks(T(0), T(118)); wheel_ticks(T(30), T(196), 22, 3)
place(sfx, glock(85, 1.0), T(122), 0.7); place(sfx, whoosh(0.4, 800, 8000), T(120), 0.5)          # Blink Man card pops
place(sfx, hit(38), T(173), 0.8); place(sfx, whoosh(0.5), T(170), 0.6)                             # VS slam
place(sfx, glock(90, 1.0), T(200), 0.6)
n = int(0.4 * SR); tt = np.arange(n) / SR; place(sfx, (np.sin(2 * np.pi * np.cumsum(180 + 500 * np.exp(-tt * 9) * np.abs(np.sin(tt * 40))) / SR) * np.exp(-tt * 5)).astype(np.float32), T(200), 0.6)   # boing
place(sfx, whoosh(0.5), T(246), 0.5)
place(sfx, creak(1.2, 180), T(275), 0.35)
for a, b_ in ((349, 357), (395, 403), (914, 922), (1029, 1037)):                                   # every blink: lid thump + a hit as he arrives
    place(sfx, whoosh(0.18, 200, 1500), T(a), 0.6); place(sfx, hit(36 if a > 900 else 44), T(a + 4), 0.85 if a > 1000 else 0.6)
place(sfx, rustle(0.5), T(512), 0.5); place(sfx, pop(), T(530), 0.6)                                 # sock snatched
for k in range(10): place(sfx, filt(noise(0.08), 300, 2500) * np.hanning(int(0.08 * SR)).astype(np.float32), T(536) + k * 0.12, 0.6)  # chew
place(sfx, rustle(0.25), T(593), 0.5); place(sfx, step(0.4), T(617), 0.5); place(sfx, whoosh(0.2, 300, 3000), T(618), 0.7); place(sfx, pop(), T(626), 0.6)
place(sfx, rustle(0.6), T(694), 0.4); place(sfx, click(), T(712), 0.4)                              # sit up, the empty glass
for k, t in beatgrid(T(729), T(752), 150): place(sfx, step(0.5), t, 0.35)
place(sfx, creak(1.0, 260), T(744), 0.6)                                                            # door
for k, t in beatgrid(T(1092), T(1112), 260): place(sfx, step(0.9), t, 0.5)                          # run
place(sfx, step(1.4), T(1114), 0.7); place(sfx, rustle(0.5), T(1145), 0.7); place(sfx, rustle(0.3), T(1127), 0.4)
for k, t in beatgrid(T(1200), T(1250), 70): place(sfx, creak(0.5, 140 + 20 * k), t, 0.35)            # slow creaky steps
place(sfx, creak(1.1, 120), T(1340), 0.6)                                                           # the foot on the rug
mus[int(T(1366) * SR): int(T(1376) * SR)] *= np.linspace(1, 0, int(T(1376) * SR) - int(T(1366) * SR)).astype(np.float32)   # silence before...
mus[int(T(1376) * SR): int(T(1420) * SR)] *= 0.0
def crunch():
    s = np.zeros(int(0.7 * SR), np.float32)
    for k in range(9): place(s, filt(noise(0.05), 600, 6000) * np.hanning(int(0.05 * SR)).astype(np.float32) * (1 - k / 10), 0.03 + k * 0.045 + rng.uniform(0, 0.02), 1.0)
    return s + hit(32)[: len(s)] * 0.9
place(sfx, crunch(), T(1376), 1.0); place(sfx, whoosh(0.5, 100, 900), T(1384), 0.8); place(sfx, step(1.4), T(1392), 0.6)
place(sfx, rustle(1.0), T(1426), 0.6)                                                               # dragged under
for k in range(14): place(sfx, filt(noise(0.09), 250, 2000) * np.hanning(int(0.09 * SR)).astype(np.float32), T(1440) + k * 0.13, 0.7)
n = int(0.7 * SR); tt = np.arange(n) / SR
burp = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(95 - 25 * tt + 8 * np.sin(tt * 60)) / SR)) * np.minimum(1, tt / 0.03) * np.exp(-tt * 2.5)
place(sfx, filt(burp.astype(np.float32), 60, 900), T(1492), 0.9); place(sfx, tuba(34, 0.5), T(1492), 0.5)
place(sfx, rustle(0.9), T(1518), 0.5); place(sfx, glock(84, 1.4), T(1588), 0.6); place(sfx, glock(91, 1.4), T(1608), 0.6)   # "your sock", "2019"
place(sfx, whoosh(0.5), T(1687), 0.4)
place(sfx, whoosh(0.6, 300, 6000), T(1908), 0.6); wheel_ticks(T(1911), T(1965), 22, 18)
def save(p, x):
    x = np.clip(x / max(1e-6, np.abs(x).max()) * 0.9, -1, 1)
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
save('audio/music.wav', mus); save('audio/sfx.wav', sfx); print('music + sfx', DUR, 's')
