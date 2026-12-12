"""Harvey: original synthesized score + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times = story.py frames / 30 (voice: work/voice_tight.wav, 79.4 s).
Score: D-minor music-box waltz (kid) -> 1977 cop-show funk in E minor (clav, fuzz bass, hats) -> night tension (low drone, pulse, swells)
-> funk returns and builds to the arrest -> spooky theremin + oom-pah for the "demon dog" -> newsroom ragtime burst -> hush on "Wait"
-> clock-tick cell cue -> sober piano for the stigma line -> music box in D major for the "walk me" button."""
import numpy as np, wave
SR = 48000; DUR = 2390 / 30; N = int(DUR * SR)
rng = np.random.default_rng(1977)
def T(fr): return fr / 30.0
def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
def filt(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X *= 1 / (1 + (f / hi) ** 4)
    if lo: X *= 1 - 1 / (1 + (f / lo) ** 4)
    return np.fft.irfft(X, len(x)).astype(np.float32)
def place(buf, sig, t0, gain=1.0):
    i = int(t0 * SR); j = min(len(buf), i + len(sig))
    if 0 <= i < len(buf) and j > i: buf[i:j] += sig[: j - i] * gain
midi = lambda m: 440 * 2 ** ((m - 69) / 12)
def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)
def fade(sig, a=0.01, r=0.05):
    n = len(sig); e = np.ones(n, np.float32); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return sig * e
# ---------------- instruments ----------------
def musicbox(m, d=0.9):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 8) + 0.18 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 20)
    return (s * env(n, 0.002, 0.35)).astype(np.float32)
def clav(m, d=0.18):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m)
    s = sum(np.sign(np.sin(2 * np.pi * f * (k + 1) * t)) * 0.5 ** k for k in range(3))
    w = 900 + 2200 * np.exp(-t * 18)                     # quick "wah" sweep via a crude envelope on the brightness
    s = s * env(n, 0.002, 0.07); return filt(s.astype(np.float32), 200, 2600) * 0.5
def fuzzbass(m, d=0.25):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m)
    s = np.tanh(3 * (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t)))
    return filt((s * env(n, 0.004, d * 0.6)).astype(np.float32), None, 900) * 0.8
def pad(ms, d, bright=1200):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        for det in (-0.12, 0.0, 0.12):
            f = midi(m + det); s += 2 * ((f * t) % 1) - 1
    a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6).clip(0)
    return filt((s * a / (3 * len(ms))).astype(np.float32), None, bright)
def piano(m, d=1.6, v=1.0):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m)
    s = sum(np.sin(2 * np.pi * f * (k + 1) * (1 + 0.0004 * k * k) * t) * np.exp(-t * (1.2 + 0.9 * k)) / (k + 1) for k in range(7))
    return (s * np.minimum(1, t / 0.004) * v).astype(np.float32)
def theremin(notes, d):
    """notes: [(start_s, midi)] glided, with vibrato."""
    n = int(d * SR); t = np.arange(n) / SR; f = np.zeros(n)
    for k, (s0, m) in enumerate(notes):
        i = int(s0 * SR); f[i:] = midi(m)
    f = filt(f.astype(np.float32), None, 6)                     # portamento
    f = f * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.2 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return fade(s.astype(np.float32), 0.2, 0.4) * 0.6
def tuba(m, d=0.3):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m)
    s = sum(np.sin(2 * np.pi * f * (k + 1) * t) / (k + 1) ** 1.6 for k in range(6))
    return (s * np.minimum(1, t / 0.03) * np.exp(-t * 5)).astype(np.float32)
def pizz(m, d=0.3):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m)
    return (sum(np.sin(2 * np.pi * f * (k + 1) * t) * 0.5 ** k for k in range(4)) * env(n, 0.002, 0.09)).astype(np.float32)
def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR; f = 50 + 90 * np.exp(-t * 30)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)).astype(np.float32)
def snare():
    n = int(0.18 * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n) * np.exp(-t * 26) * 0.6 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 20) * 0.5
    return filt(s.astype(np.float32), 300)
def hat(o=False):
    n = int((0.25 if o else 0.05) * SR); t = np.arange(n) / SR
    return filt((rng.standard_normal(n) * np.exp(-t * (12 if o else 70))).astype(np.float32), 7000) * 0.35
def tick():
    n = int(0.04 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 160) + filt(rng.standard_normal(n).astype(np.float32), 3000) * np.exp(-t * 200) * 0.4).astype(np.float32)
mus = np.zeros(N, np.float32)
def beatgrid(t0, t1, bpm):
    b = 60 / bpm; k = 0
    while t0 + k * b < t1: yield k, t0 + k * b; k += 1
# 1) 0 - 5.45 s: D-minor music-box waltz (96 bpm, 3/4), lilting and a little sly
WAL = [(62, 65, 69), (62, 65, 69), (61, 64, 69), (61, 64, 67), (58, 62, 65), (58, 62, 67), (57, 61, 64), (57, 61, 64)]
MEL = [74, 77, 76, 74, 73, 74, 76, 69, 70, 74, 72, 70, 69, 70, 73, 69]
for k, t in beatgrid(0, T(164), 96):
    bar = (k // 3) % 8; beat = k % 3
    if beat == 0: place(mus, musicbox(WAL[bar][0] - 12, 1.2), t, 0.5)
    else: place(mus, musicbox(WAL[bar][1], 0.5), t, 0.22); place(mus, musicbox(WAL[bar][2], 0.5), t, 0.22)
    if k % 3 != 1: place(mus, musicbox(MEL[(k * 2 // 3) % 16], 0.9), t, 0.45)
# 2) 5.5 - 13.9 s and 27.6 - 39.7 s: 1977 cop-show funk in E minor (100 bpm): clav stabs, fuzz bass, hats, kick/snare
BASS = [40, 40, 43, 40, 45, 43, 40, 38]
def funk(t0, t1, gain=1.0, build=False):
    for k, t in beatgrid(t0, t1, 400):        # 16ths at 100 bpm
        g = gain * (1 + (0.6 * (t - t0) / (t1 - t0) if build else 0)); s16 = k % 16
        if s16 in (0, 10): place(mus, kick(), t, 0.55 * g)
        if s16 in (4, 12): place(mus, snare(), t, 0.35 * g)
        place(mus, hat(s16 == 14), t, (0.25 if s16 % 2 else 0.15) * g)
        if s16 in (0, 3, 6, 8, 11, 14): place(mus, fuzzbass(BASS[(k // 4) % 8], 0.2), t, 0.5 * g)
        if s16 in (2, 7, 10, 15): place(mus, clav(64 + (3 if (k // 16) % 2 else 0), 0.16), t, 0.32 * g); place(mus, clav(67 + (3 if (k // 16) % 2 else 0), 0.16), t, 0.25 * g)
funk(T(165), T(416), 0.9)
# 3) 13.9 - 27.6 s: night tension - low drone, a slow pulse, reversed swells into each cut
place(mus, pad([28, 35, 40], T(830) - T(416), 500), T(416), 0.7)
for k, t in beatgrid(T(416), T(830), 72): place(mus, kick(), t, 0.22 if k % 2 == 0 else 0.12)
for fr in (548, 630, 716):
    sw = filt(noise(1.2), 400, 3000) * np.linspace(0, 1, int(1.2 * SR)) ** 3; place(mus, sw, T(fr) - 1.2, 0.18)
for k, t in beatgrid(T(716), T(830), 300): place(mus, tick(), t, 0.12 if k % 2 else 0.2)   # typewriter-ish tension on the letters
for k, t in beatgrid(T(548), T(630), 144): place(mus, pizz(52 + (k % 4 == 3) * 3, 0.25), t, 0.25)
# 4) 27.7 - 39.7 s: the funk returns and builds to the door; hit on "His name"
funk(T(830), T(1084), 0.8, build=True)
place(mus, pad([40, 47, 52, 55], 2.6, 1600), T(1084), 0.6); place(mus, kick(), T(1084), 0.8)
for k, t in beatgrid(T(1090), T(1194), 100): place(mus, pizz([52, 55, 59, 57][k % 4], 0.3), t, 0.3)
# 5) 39.8 - 50.5 s: spooky-silly "demon dog": theremin over an oom-pah in G minor (6/8 feel, 120 bpm)
place(mus, theremin([(0, 67), (0.9, 70), (1.6, 74), (2.4, 73), (3.2, 70), (4.0, 67), (5.0, 66), (5.8, 67), (6.8, 62), (7.6, 67), (8.4, 70), (9.3, 74)], T(1513) - T(1194)), T(1194), 0.45)
for k, t in beatgrid(T(1194), T(1513), 240):
    if k % 3 == 0: place(mus, tuba([43, 43, 38, 41][(k // 6) % 4], 0.35), t, 0.55)
    else: place(mus, pizz([62, 58][k % 2], 0.2), t, 0.18)
# 6) 50.5 - 52.6 s: "the papers go wild": newsroom ragtime burst (190 bpm)
RAG = [72, 76, 79, 76, 81, 79, 76, 72, 74, 77, 81, 77, 79, 76, 72, 67]
for k, t in beatgrid(T(1514), T(1580), 760):
    place(mus, piano(RAG[k % 16], 0.25, 0.5), t, 0.5)
    if k % 2 == 0: place(mus, piano([48, 55][(k // 2) % 2], 0.3, 0.5), t, 0.4)
# 7) 52.7 - 56.8 s: the psychiatrist - low clarinet-ish pad + sparse plucks; stop dead on "Wait"
place(mus, pad([50, 57, 60], T(1705) - T(1580), 900), T(1580), 0.5)
for k, t in beatgrid(T(1580), T(1700), 90): place(mus, pizz([50, 53, 57, 55][k % 4], 0.3), t, 0.3)
for k, t in beatgrid(T(1712), T(1769), 96): place(mus, musicbox([69, 72, 71, 67][k % 4], 0.8), t, 0.3)   # a puzzled music-box question
# 8) 59 - 68.2 s: clock-tick bed, minor bass walk; slam on "prison cell"
for k, t in beatgrid(T(1769), T(2048), 120): place(mus, tick(), t, 0.25 if k % 2 else 0.4)
for k, t in beatgrid(T(1769), T(2048), 60): place(mus, pizz([38, 41, 45, 44][k % 4] , 0.6), t, 0.4)
place(mus, pad([38, 45, 50], T(2048) - T(1918), 700), T(1918), 0.45)
# 9) 68.3 - 75.4 s: sober piano for the stigma line (A minor -> F -> C -> G)
for i, ch in enumerate([(57, 60, 64), (53, 57, 60), (48, 52, 55, 60), (55, 59, 62)]):
    t0 = T(2048) + i * 1.85
    for j, m in enumerate(ch): place(mus, piano(m, 2.2, 0.6), t0 + j * 0.12, 0.35)
    place(mus, piano(ch[0] - 12, 2.4, 0.7), t0, 0.35)
# 10) 75.4 - 79.7 s: the music box comes back in D major; button on "walk me"
MEL2 = [74, 78, 81, 78, 76, 74, 73, 76, 74]
for k, t in beatgrid(T(2263), T(2350), 132):
    place(mus, musicbox(MEL2[k % 9], 0.8), t, 0.4)
    if k % 3 == 0: place(mus, musicbox([50, 55, 57][(k // 3) % 3], 1.0), t, 0.4)
for m in (62, 66, 69, 74): place(mus, musicbox(m, 1.6), T(2372), 0.35)
place(mus, pizz(38, 0.4), T(2372), 0.5)
mus = filt(mus, 35, 14000)
# ---------------- SFX ----------------
sfx = np.zeros(N, np.float32)
def whoosh(d=0.45, lo=400, hi=4000):
    n = int(d * SR); t = np.arange(n) / SR; e = np.sin(np.pi * t / d) ** 2
    return filt(noise(d), lo, hi) * e
def pop():
    n = int(0.08 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 30) + 300
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 45)).astype(np.float32)
def click():
    n = int(0.03 * SR); t = np.arange(n) / SR
    return filt((rng.standard_normal(n) * np.exp(-t * 300)).astype(np.float32), 1500) + (np.sin(2 * np.pi * 3000 * t) * np.exp(-t * 400)).astype(np.float32) * 0.5
def step(soft=1.0):
    n = int(0.12 * SR); t = np.arange(n) / SR
    return (filt(rng.standard_normal(n).astype(np.float32), 120, 1800) * np.exp(-t * 40) + np.sin(2 * np.pi * 85 * t) * np.exp(-t * 35) * 0.6).astype(np.float32) * soft
def paw():
    n = int(0.05 * SR); t = np.arange(n) / SR
    return filt(rng.standard_normal(n).astype(np.float32), 1500, 6000) * np.exp(-t * 90) * 0.5
def bark(f0=520, d=0.22):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.5 * np.sin(np.pi * t / d)) * (1 - 0.3 * t / d)
    s = np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) + filt(noise(d), 600, 3000) * 0.4
    return filt((s * np.sin(np.pi * t / d) ** 0.6).astype(np.float32), 200, 4000)
def knock():
    n = int(0.12 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 180 * t) * np.exp(-t * 40) + filt(rng.standard_normal(n).astype(np.float32), 300, 2500) * np.exp(-t * 70) * 0.6).astype(np.float32)
def creak(d=0.8, f0=320):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + 120 * np.sin(2 * np.pi * 1.3 * t)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t))
    return filt((s * np.sin(np.pi * t / d)).astype(np.float32), 300, 3000) * 0.35
def clang():
    n = int(1.4 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dcy) for f, dcy in ((233, 3), (587, 4), (1131, 6), (1873, 9))) / 3
    s += filt(noise(1.4), 800) * np.exp(-t * 25) * 0.6
    return s.astype(np.float32)
def rip(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    return filt(noise(d), 1200, 7000) * (0.4 + 0.6 * (rng.random(n) > 0.6)).astype(np.float32) * np.sin(np.pi * t / d)
def rustle(d=0.6): return filt(noise(d), 2000, 8000) * (0.3 + 0.7 * np.abs(np.sin(np.linspace(0, 14, int(d * SR))))).astype(np.float32) * 0.5
def sting():
    n = int(1.2 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * midi(m) * t * (1 + 0.004 * np.sin(2 * np.pi * 6 * t))) for m in (55, 61, 66)) * np.exp(-t * 2.2) / 3
    return s.astype(np.float32)
# room: wind through the open window, the casement creaks
place(sfx, filt(noise(T(160)), 200, 1800) * (0.5 + 0.5 * np.sin(np.linspace(0, 6, int(T(160) * SR)))).astype(np.float32), 0.0, 0.25)
place(sfx, creak(0.9, 280), 0.1, 0.6); place(sfx, creak(0.7, 340), T(142), 0.5)
# 1977 street: night city bed (traffic hum + a distant siren) under s03-s08 and s10-s12
def city(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = filt(noise(d), 60, 500) * 0.6 + np.sin(2 * np.pi * (700 + 160 * np.sin(2 * np.pi * 0.25 * t)) * t) * 0.03
    return fade(s.astype(np.float32), 0.3, 0.3)
for a, b in ((165, 336), (416, 548), (630, 716), (830, 1194)): place(sfx, city(T(b) - T(a)), T(a), 0.35)
place(sfx, whoosh(0.5), T(160), 0.8)                                            # 1977 card
for k, t in beatgrid(T(175), T(300), 110): place(sfx, step(0.7), t, 0.5)          # David's stroll
place(sfx, bark(480, 0.2), T(395), 0.7); place(sfx, bark(470, 0.2), T(405), 0.6)  # Harvey woofs on "dog"
for k, t in beatgrid(T(416), T(547), 100): place(sfx, step(0.6), t, 0.4)         # the cop's beat
place(sfx, whoosh(1.4, 150, 900), T(470), 0.6)                                   # the shadow slides past
for k in range(13): place(sfx, pop(), T(552) + k * 0.0 + (k * (28 / 6) / 30 if k < 6 else (34 + (k - 6) * 5) / 30), 0.6)   # pins
for k in range(9): place(sfx, click(), T(642) + k * 0.2 + rng.uniform(0, 0.08), 0.6)  # lights going out
place(sfx, whoosh(0.7), T(716), 0.7); place(sfx, rustle(0.4), T(744), 0.7); place(sfx, rustle(0.5), T(752), 0.6)   # envelope lands, letter out
for k, t in beatgrid(T(830), T(899), 100): place(sfx, step(0.5), t, 0.4); place(sfx, paw(), t + 0.15, 0.4)
place(sfx, bark(900, 0.12), T(902), 0.6); place(sfx, bark(950, 0.1), T(912), 0.5)   # Snowy yips
place(sfx, rip(0.35), T(924), 0.8); place(sfx, rustle(0.3), T(952), 0.5)          # ticket off the windshield, pocketed
place(sfx, whoosh(0.45), T(979), 0.7)
for k, t in beatgrid(T(985), T(1060), 110): place(sfx, step(0.8), t, 0.45)
for k in range(3): place(sfx, knock(), T(1064) + k * 0.18, 0.8)                   # knock knock knock
place(sfx, creak(0.8, 260), T(1084), 0.6); place(sfx, whoosh(0.4), T(1106), 0.6)
place(sfx, sting(), T(1234), 0.7); place(sfx, pop(), T(1236), 0.7)                 # demon horns pop
for k in range(2): place(sfx, whoosh(0.35, 600, 6000), T(1514) + k * 0.9, 0.7); place(sfx, rustle(0.3), T(1540) + 0.1 * k, 0.6)
place(sfx, step(1.2), T(1560), 0.8)                                                 # newspaper slap
place(sfx, clang(), T(1890), 0.8)                                                   # cell door slams
place(sfx, whoosh(0.45), T(1918), 0.6)
for k in range(6): place(sfx, rustle(0.12), T(1930) + k * 0.45, 0.4)               # pen scratch
place(sfx, whoosh(1.0, 800, 6000), T(1994), 0.6); place(sfx, rustle(0.5), T(2048), 0.6)
def birds(d):
    s = np.zeros(int(d * SR), np.float32)
    for k in range(int(d * 2)):
        n = int(0.12 * SR); t = np.arange(n) / SR; f = 3200 + 900 * np.sin(2 * np.pi * 14 * t)
        place_ = int(rng.uniform(0, d - 0.2) * SR); s[place_:place_ + n] += (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.12)).astype(np.float32) * 0.2
    return s
place(sfx, birds(T(2197) - T(2103)), T(2103), 0.6); place(sfx, city(T(2197) - T(2103)), T(2103), 0.2)
for k, t in beatgrid(T(2103), T(2196), 104): place(sfx, step(0.4), t, 0.3)
place(sfx, birds(T(2390) - T(2263)), T(2263), 0.5)
for k, t in beatgrid(T(2292), T(2345), 200): place(sfx, paw(), t, 0.5)
place(sfx, bark(500, 0.2), T(2358), 0.8); place(sfx, bark(520, 0.18), T(2368), 0.7)   # "walk me!"
def save(p, x):
    x = np.clip(x / max(1e-6, np.abs(x).max()) * 0.9, -1, 1)
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
save('audio/music.wav', mus); save('audio/sfx.wav', sfx); print('music + sfx', DUR, 's')
