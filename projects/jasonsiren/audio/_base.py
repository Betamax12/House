import numpy as np, wave
SR = 48000; DUR = 2130 / 30; N = int(DUR * SR)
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

# ---------------- more instruments ----------------
def b808(m, d=0.6, slide=0.0):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m) * (1 + slide * np.exp(-t * 10))
    return (np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 2.2) * np.minimum(1, t / 0.003)).astype(np.float32) * 0.7
def bell(m, d=0.7):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m)
    return ((np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.4 * t) * np.exp(-t * 5)) * np.exp(-t * 4) * np.minimum(1, t / 0.002)).astype(np.float32) * 0.45
def mbox(m, d=1.0):   # slightly detuned music box
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m) * (1 + 0.006 * np.sin(t * 9))
    return ((np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(2 * np.pi * f * 4.1 * t) * np.exp(-t * 9)) * np.exp(-t * 3) * np.minimum(1, t / 0.001)).astype(np.float32) * 0.5
def taiko(lo=55):
    n = int(0.9 * SR); t = np.arange(n) / SR; f = lo + 50 * np.exp(-t * 20)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) + filt(noise(0.9), 80, 1200) * np.exp(-t * 30) * 0.6).astype(np.float32)
def dbass(m, d=0.18):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m)
    s = np.tanh(4 * (2 * ((f * t) % 1) - 1)) * env(n, 0.003, d * 0.6)
    return filt(s.astype(np.float32), None, 1400) * 0.5
def brass(ms, d=0.35):
    n = int(d * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    for m in ms: out += np.tanh(2.5 * np.sin(2 * np.pi * midi(m) * t + 0.8 * np.sin(2 * np.pi * midi(m) * t))).astype(np.float32)
    return filt(out / len(ms) * env(n, 0.02, d * 0.5).astype(np.float32), 120, 3000)
def whistle(m, d):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m) * (1 + 0.01 * np.sin(2 * np.pi * 5.5 * t))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.04) * np.minimum(1, (d - t).clip(0) / 0.05) + filt(noise(d), 2000, 6000) * 0.04).astype(np.float32) * 0.35

def cowbell(m, d=0.22):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m)
    s = np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.48 * t))
    return filt((s * np.exp(-t * 14) * np.minimum(1, t / 0.001)).astype(np.float32), 400, 5000) * 0.3
def choir(ms, d, cut=2200):
    n = int(d * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    for m in ms:
        for dt in (-0.12, 0, 0.12):
            f = midi(m + dt) * (1 + 0.004 * np.sin(2 * np.pi * 5 * t)); ph = np.cumsum(f) / SR
            out += (np.sin(2 * np.pi * ph) + 0.5 * np.sin(4 * np.pi * ph) + 0.3 * np.sin(6 * np.pi * ph)).astype(np.float32)
    return filt(out / (3 * len(ms)) * env(n, 0.08, d * 0.5).astype(np.float32), 150, cut)
def dkick():
    n = int(0.35 * SR); t = np.arange(n) / SR; f = 45 + 160 * np.exp(-t * 35)
    return np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)).astype(np.float32) * 0.8
def metal(d=0.18):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) for f in (523, 1307, 2201, 3517))
    return (s / 4 * np.exp(-t * 22) + filt(noise(d), 3000, 9000) * np.exp(-t * 40) * 0.5).astype(np.float32)
def glasstone(m, d):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m) * (1 + 0.003 * np.sin(2 * np.pi * 0.7 * t))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t)) * np.minimum(1, t / 0.6) * np.minimum(1, (d - t).clip(0) / 0.4)).astype(np.float32) * 0.3

# ---------------- score: horror (drones, clusters, detuned lullaby, braams, irregular toms) ----------------
def drone(ms, d, cut=500, wob=0.08):
    """Detuned saw cluster through a slowly breathing low-pass, plus a sine sub."""
    n = int(d * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    for m in ms:
        for dt in (-0.18, 0.0, 0.21):
            f = midi(m + dt) * (1 + 0.002 * np.sin(2 * np.pi * (0.13 + 0.05 * dt) * t)); out += (2 * ((np.cumsum(f) / SR) % 1) - 1).astype(np.float32)
    out = filt(out / (3 * len(ms)), 30, cut) * (1 - wob + wob * np.sin(2 * np.pi * 0.17 * t)).astype(np.float32)
    out += (np.sin(2 * np.pi * midi(ms[0] - 12) * t) * 0.5).astype(np.float32)
    return fade(out, min(2.0, d / 3), min(1.5, d / 3))
def ghostbox(m, d=1.6, warp=0.02):   # music box that drifts flat as it rings
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m) * (1 - warp * t / d + 0.008 * np.sin(2 * np.pi * 4.5 * t))
    ph = np.cumsum(f) / SR
    s = np.sin(2 * np.pi * ph) + 0.35 * np.sin(2 * np.pi * ph * 4.07) * np.exp(-t * 9) + 0.2 * np.sin(2 * np.pi * ph * 2.01) * np.exp(-t * 4)
    return (s * np.exp(-t * 2.2) * np.minimum(1, t / 0.001)).astype(np.float32) * 0.5
def braam(ms=(26, 33, 38), d=2.6):
    n = int(d * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    for m in ms:
        for dt in (-0.1, 0.1):
            f = midi(m + dt); out += np.tanh(3 * (2 * ((f * t) % 1) - 1)).astype(np.float32)
    out = filt(out / (2 * len(ms)), 25, 1100) * (np.minimum(1, t / 0.05) * np.exp(-t * 1.1)).astype(np.float32)
    h = hit(30); k = min(n, len(h)); out[:k] += h[:k] * 0.7
    return out
def rswell(d=1.5):   # reversed cymbal/noise swell into a hit
    n = int(d * SR); t = np.arange(n) / SR
    s = filt(noise(d), 2500, 11000) * np.exp(-t * 3.0) + filt(noise(d), 300, 2000) * np.exp(-t * 5.0) * 0.5
    return s[::-1].copy().astype(np.float32) * 0.8
def cluster(ms, d, cut=2600):   # trembling string cluster, swelling
    n = int(d * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    for m in ms: out += saw(m, d, cut, d * 0.6, 0.3)
    return (out / len(ms) * (0.7 + 0.3 * np.sin(2 * np.pi * 11 * t))).astype(np.float32)
def stab(m, d=0.11):   # staccato string stab (spiccato)
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(2 * ((midi(m + dt) * t) % 1) - 1 for dt in (-0.1, 0.1)) / 2
    return filt((s * env(n, 0.004, d * 0.4)).astype(np.float32), 150, 3200) * 0.6
def whisper(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = filt(noise(d), 1800, 5200) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.9 * t) * np.sin(2 * np.pi * 2.3 * t))
    return fade(s.astype(np.float32), 0.5, 0.6) * 0.25
def scrape(d=1.2, f0=1900):   # bowed-metal screech
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.15 * np.sin(2 * np.pi * 0.6 * t)) * (1 + 0.01 * np.sin(2 * np.pi * 37 * t))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.6 * np.sin(2 * np.pi * np.cumsum(f * 1.414) / SR)
    return fade((s * 0.3).astype(np.float32) + filt(noise(d), 3000, 8000) * 0.08, 0.3, 0.4)

def cello(m, d=0.22, cut=1400):   # bowed low string note: saw with a slow attack, slightly scratchy
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m) * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t))
    s = 2 * ((np.cumsum(f) / SR) % 1) - 1
    return (filt(s.astype(np.float32), 40, cut) * env(n, 0.02, d * 0.4) + filt(noise(d), 1500, 4000) * 0.03).astype(np.float32)
def breath(d=0.16, hi=6000):       # whispered 'ch' / 'ah' pulse
    n = int(d * SR); return (filt(noise(d), 1800, hi) * env(n, 0.004, d * 0.8)).astype(np.float32) * 0.6
def wind(d, lo=300, hi=1600):
    n = int(d * SR); t = np.arange(n) / SR
    w = filt(noise(d), lo, hi) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.13 * t + 1.0) * np.sin(2 * np.pi * 0.31 * t))
    return (w * np.minimum(1, t / 1.5) * np.minimum(1, (d - t).clip(0) / 1.5)).astype(np.float32)
def bones(d=0.5):                  # rattling bone clicks
    s = np.zeros(int(d * SR), np.float32)
    for k in range(9): place(s, filt(noise(0.012), 1800, 7000) * np.hanning(int(0.012 * SR)).astype(np.float32), k * d / 10 + rng.uniform(0, 0.02), 1 - k / 12)
    return s
def harmonica(ms, d, det=0.18):    # reedy, out-of-tune chord
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for m in ms:
        for dd in (-det, det):
            f = midi(m + dd); s += (np.sign(np.sin(2 * np.pi * f * t)) * 0.3 + np.sin(2 * np.pi * f * t)).astype(np.float32)
    return (filt(s, 300, 2600) * env(n, 0.06, 0.3) / len(ms)).astype(np.float32)
def frostglass(d):                 # high glassy shimmer
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in (96, 99, 103, 108): s += np.sin(2 * np.pi * midi(m) * t + rng.uniform(0, 6)) * (0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(3, 9) * t))
    return (s * np.minimum(1, t / 0.05) * np.exp(-t * 1.1) / 4).astype(np.float32)
def lowbrass(ms, d):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in ms: s += 2 * ((midi(m) * t) % 1) - 1
    return (filt(s.astype(np.float32), 40, 900) * env(n, 0.05, d * 0.5) / len(ms)).astype(np.float32)

def buzz(d, f0=120):        # fluorescent tube hum
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sign(np.sin(2 * np.pi * f0 * k * t)) / k for k in (1, 2, 3)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * t))
    return (filt(s.astype(np.float32), 100, 1800) * env(n, 0.2, 0.5) * 0.4).astype(np.float32)
def drip():
    n = int(0.25 * SR); t = np.arange(n) / SR; f = 1400 * (1 + 0.8 * np.exp(-t * 40))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 22)).astype(np.float32)
def drips(t0, t1, rate=1.3, g=0.35):
    t = t0
    while t < t1: place(mus, drip(), t, g * rng.uniform(0.5, 1)); t += rng.uniform(0.4, 1.4) / rate
PUL = [38, 38, 41, 38, 44, 43, 38]       # D locrian, 7/8
def pulse(t0, t1, gain=1.0, bpm=150):
    b = 60 / bpm / 2; k = 0; t = t0
    while t < t1:
        place(mus, dbass(PUL[k % 7], b * 0.9), t, 0.55 * gain)
        if k % 7 in (0, 4): place(mus, dkick(), t, 0.5 * gain)
        if k % 7 == 2: place(mus, metal(0.12), t, 0.22 * gain)
        if k % 7 == 6: place(mus, breath(0.1), t, 0.25 * gain)
        t += b; k += 1
def lullaby(t0, t1, g=0.4):   # warped camp music box
    mel = [74, 77, 76, 72, 74, 69, 70, 72]; t = t0; k = 0
    while t < t1: place(mus, ghostbox(mel[k % 8], 1.4, 0.03), t, g); t += 0.55; k += 1
# hook (0-166)
# reels (167-280)
# VS stage (281-414)
# camp (415-697): lullaby, wind, drips, slow pulse under the walk
# shower block, the phone (698-996)
# the fight (997-1911): pulse at full tilt, braams on every hit
# the jaw + the mask (1912-2245): cluster climb, then everything stops when the mask goes on
# quiet (2208-2446): drips and buzz only
# the swing, the winner, the ending

# ---------------- SFX ----------------
def wheel_ticks(t0, t1, n0=26, n1=3):
    t = t0
    while t < t1:
        place(sfx, tick(), t, 0.55); u = (t - t0) / (t1 - t0); t += 1 / (n0 * (1 - u) + n1 * u)
def scream(d=1.5, f0=520):      # 096's shriek: wavering formant noise + sawtooth
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.25 * np.minimum(1, t / 0.3)) * (1 + 0.06 * np.sin(2 * np.pi * 11 * t))
    s = 2 * ((np.cumsum(f) / SR) % 1) - 1
    s = filt(s.astype(np.float32), 500, 3800) * 0.6 + filt(noise(d), 1200, 7000) * 0.5
    return np.tanh(2.2 * s * env(n, 0.05, d * 0.35).astype(np.float32)).astype(np.float32)
def rubble():
    s = np.zeros(int(1.4 * SR), np.float32)
    for k in range(16): place(s, filt(noise(0.06), 120, 3000) * np.hanning(int(0.06 * SR)).astype(np.float32), k * 0.07 + rng.uniform(0, 0.04), 1 - k / 18)
    return s + hit(30)[: len(s)] * 1.0
def squelch(d=0.4):
    n = int(d * SR); t = np.arange(n) / SR
    return (filt(noise(d), 150, 1600) * np.abs(np.sin(t * 60)) * np.exp(-t * 7) + np.sin(2 * np.pi * (70 + 120 * np.exp(-t * 20)) * t) * np.exp(-t * 10) * 0.7).astype(np.float32)
def spray(d):
    n = int(d * SR); return (filt(noise(d), 1500, 9000) * 0.35 * (0.8 + 0.2 * np.sin(np.arange(n) / SR * 13))).astype(np.float32)
def pipehit():
    n = int(1.0 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((420, 5), (1130, 7), (2210, 9)))
    return (s * 0.4).astype(np.float32) + np.pad(hit(40), (0, max(0, n - len(hit(40)))))[:n] * 0.7

# ---- SFX helpers ----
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
