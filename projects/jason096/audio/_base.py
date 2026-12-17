import numpy as np, wave
SR = 48000; DUR = 2776 / 30; N = int(DUR * SR)
rng = np.random.default_rng(1313)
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
