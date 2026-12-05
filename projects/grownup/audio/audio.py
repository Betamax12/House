"""Grown Up: synthesized music bed + SFX stems (music.wav, sfx.wav). Levels set by mix.py. Cue times = story.js frames / 30 (voice: work/voice_tight.wav, 81.5 s)."""
import numpy as np, wave, sys
SR = 48000
DUR = 2446 / 30
N = int(DUR * SR)
rng = np.random.default_rng(4242)
def env(n, a=0.005, r=0.2, sus=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
    return e

def lp(x, k):  # one-pole low-pass, k in (0,1)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += k * (x[i] - acc); y[i] = acc
    return y

def lp_fast(x, cutoff):
    # FFT brick-ish low-pass (fast, fine for beds)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)

def hp_fast(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 - 1 / (1 + (f / cutoff) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)

def place(buf, sig, t0, gain=1.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i < N and j > i: buf[i:j] += sig[: j - i] * gain

midi = lambda m: 440 * 2 ** ((m - 69) / 12)

midi = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(f, dur=0.35, bright=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum((bright ** k) * np.sin(2 * np.pi * f * (k + 1) * t) / (k + 1) for k in range(6))
    return (s * env(n, 0.003, dur * 0.35)).astype(np.float32)
def brass(fs, dur):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in fs:
        ph = 2 * np.pi * f * t + 0.003 * np.sin(2 * np.pi * 5 * t)
        s += sum(np.sin((k + 1) * ph) / (k + 1) ** 1.3 for k in range(8))
    a = np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.15).clip(0)
    return lp_fast((s * a).astype(np.float32), 1800) / len(fs)
def drum(kind):
    if kind == "kick":
        n = int(0.35 * SR); t = np.arange(n) / SR; f = 50 + 90 * np.exp(-t * 30)
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)).astype(np.float32)
    n = int(0.18 * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n) * np.exp(-t * 28) * 0.6 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 20) * 0.5
    return hp_fast(s.astype(np.float32), 300)

def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)
def thunk(f0=90, d=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * t * (1 + 0.6 * np.exp(-t * 40))) * np.exp(-t * 14) + lp_fast(noise(d), 1200) * np.exp(-t * 30) * 0.5).astype(np.float32)
def rumble(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = lp_fast(noise(d), 160) * 3 * np.minimum(1, t / 0.15) * np.exp(-t / (d * 0.45))
    return s.astype(np.float32)
def crash(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for k in range(14):
        tk = rng.uniform(0, d * 0.6); i = int(tk * SR); g = thunk(rng.uniform(60, 160), 0.35) * rng.uniform(0.3, 0.9)
        s[i:i + len(g)] += g[: n - i]
    s += lp_fast(noise(d), 2500) * np.exp(-t * 3) * 0.25
    return s
def cuckoo():
    out = []
    for f, d in [(740, 0.16), (587, 0.24)]:
        n = int(d * SR); t = np.arange(n) / SR
        out.append(np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.01) * np.exp(-t * 6)); out.append(np.zeros(int(0.06 * SR)))
    return np.concatenate(out).astype(np.float32)
def scrape(d=0.8):
    n = int(d * SR); t = np.arange(n) / SR
    s = noise(d) * (0.5 + 0.5 * np.sin(2 * np.pi * 13 * t)) * np.sin(np.pi * t / d)
    s = hp_fast(lp_fast(s, 5000), 1500)
    ring = np.sin(2 * np.pi * 1870 * t) * np.exp(-t * 3) * 0.2
    return (s * 0.6 + ring).astype(np.float32)
def ting():
    n = int(1.2 * SR); t = np.arange(n) / SR
    return (sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in [(2093, 4), (3136, 6), (4186, 8)]) * 0.3).astype(np.float32)
def sting():
    n = int(2.0 * SR); t = np.arange(n) / SR
    low = np.sin(2 * np.pi * 41 * t) * np.exp(-t * 1.5) * 1.2
    hit = lp_fast(noise(2.0), 900) * np.exp(-t * 6) * 0.8
    stab = brass([midi(45), midi(48), midi(51)], 1.4); s = low + hit; s[: len(stab)] += stab * 2.2 * np.exp(-np.arange(len(stab)) / SR * 2)
    return s.astype(np.float32)
def creak(d=0.6, f0=140):
    n = int(d * SR); t = np.arange(n) / SR
    rate = f0 * (1 + 0.35 * np.sin(2 * np.pi * 1.3 * t / d))
    ph = np.cumsum(rate) / SR; pulses = (np.mod(ph, 1) < 0.08).astype(np.float32)
    s = lp_fast(pulses * (0.6 + 0.4 * rng.random(n).astype(np.float32)), 2200) * np.sin(np.pi * t / d)
    return hp_fast(s, 200) * 2.5
def snap():
    d = 0.5; n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(noise(d), 800) * np.exp(-t * 18) * 1.4 + np.pad(thunk(120, 0.4), (0, n - int(0.4 * SR))) * 0.6).astype(np.float32)
def splash(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    s = lp_fast(noise(d), 4000) * (np.exp(-t * 4) * np.minimum(1, t / 0.01)) + lp_fast(noise(d), 400) * np.exp(-t * 7) * 1.5
    return s.astype(np.float32)
def whoosh(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 1500) * np.sin(np.pi * t / d) ** 2 * 0.6).astype(np.float32)
def snore(d=1.1):
    n = int(d * SR); t = np.arange(n) / SR
    buzz = (np.mod(np.cumsum(60 + 25 * np.sin(np.pi * t / d)) / SR, 1) < 0.3).astype(np.float32)
    return (lp_fast(buzz * 0.5 + noise(d) * 0.15, 700) * np.sin(np.pi * t / d) ** 2).astype(np.float32)
def leaves(d):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 6000), 2500) * (0.3 + 0.3 * np.sin(2 * np.pi * 0.7 * t) ** 2) * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4)).astype(np.float32)
def water(d):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 900) * 0.5 + hp_fast(lp_fast(noise(d), 3000), 1200) * 0.15 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * t))).astype(np.float32)


def write(name, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(name, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

def bass(f, d):
    n = int(d * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t)
    return lp_fast((s * np.minimum(1, t / 0.01) * np.exp(-t * 4)).astype(np.float32), 700)
def guiro():
    d = 0.16; n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(noise(d), 2500) * (np.mod(t * 90, 1) < 0.5) * np.sin(np.pi * t / d)).astype(np.float32) * 0.6
def clave():
    n = int(0.08 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2500 * t) * np.exp(-t * 60)).astype(np.float32)
def mbox(f, d=1.6):
    n = int(d * SR); t = np.arange(n) / SR
    return (sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (3 + h * 2)) / h for h in (1, 2.76, 5.4)) * np.minimum(1, t / 0.002)).astype(np.float32)
def squeak():
    n = int(0.25 * SR); t = np.arange(n) / SR; f = 1400 + 900 * np.sin(np.pi * t / 0.25)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.25) * 0.6).astype(np.float32)
def yip():
    n = int(0.18 * SR); t = np.arange(n) / SR; f = 700 + 500 * np.exp(-t * 20)
    return lp_fast((np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 14) * 0.5).astype(np.float32), 2500)
def clack(): return (hp_fast(noise(0.06), 1500) * np.exp(-np.arange(int(0.06 * SR)) / SR * 70)).astype(np.float32)
def click(): return (hp_fast(noise(0.03), 2500) * np.exp(-np.arange(int(0.03 * SR)) / SR * 150) * 1.4).astype(np.float32)
def flash():
    d = 0.35; n = int(d * SR); t = np.arange(n) / SR
    c = click(); return np.concatenate([c, np.zeros(n - len(c), np.float32)]) + (np.sin(2 * np.pi * (3000 + 4000 * t / d) * t) * np.exp(-t * 6) * 0.08).astype(np.float32)
def clap(d=1.8):
    s = np.zeros(int(d * SR), np.float32)
    for k in range(90):
        i = int(rng.uniform(0, d * 0.85) * SR); c = hp_fast(noise(0.04), 900) * np.exp(-np.arange(int(0.04 * SR)) / SR * 90)
        s[i:i + len(c)] += c[: len(s) - i] * rng.uniform(0.2, 0.6)
    return s * np.minimum(1, np.arange(len(s)) / SR / 0.2) * np.minimum(1, (d - np.arange(len(s)) / SR) / 0.5)
def wind(d):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 700) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.6 * t) ** 2) * np.sin(np.pi * t / d) * 1.2).astype(np.float32)
def scratch():
    d = 0.35; n = int(d * SR); t = np.arange(n) / SR; f = 900 - 700 * t / d
    return (lp_fast(noise(d), 3000) * 0.4 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3).astype(np.float32) * np.exp(-t * 4)
def sparkle():
    out = np.zeros(int(1.4 * SR), np.float32)
    for k, f in enumerate((2637, 3136, 3520, 4186, 3520, 4699)):
        s = np.sin(2 * np.pi * f * np.arange(int(0.6 * SR)) / SR) * np.exp(-np.arange(int(0.6 * SR)) / SR * 7) * 0.3
        i = int(k * 0.11 * SR); out[i:i + len(s)] += s[: len(out) - i].astype(np.float32)
    return out
def roar(d):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 260) * 3.0 + hp_fast(lp_fast(noise(d), 2200), 400) * 0.5).astype(np.float32) * np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 0.8).clip(0)
def pop():
    d = 0.12; n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (900 - 2500 * t) * t) * np.exp(-t * 40) + hp_fast(noise(d), 2000) * np.exp(-t * 60) * 0.5).astype(np.float32)
def fizz(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(noise(d), 4000) * (rng.random(n) < 0.08) * np.exp(-t * 2.5) * 1.5).astype(np.float32)
def clink(f=2400):
    n = int(0.3 * SR); t = np.arange(n) / SR
    return (sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (18 + h * 6)) for h in (1, 1.52, 2.4)) * 0.4).astype(np.float32)
def horn(f=330, d=0.45):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sign(np.sin(2 * np.pi * f * r * t)) for r in (1, 1.26)) * 0.3
    return lp_fast((s * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05)).astype(np.float32), 2500)
def ring_phone(d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * 1200 * t) + np.sin(2 * np.pi * 1500 * t)) * (np.mod(t * 20, 1) < 0.5) * 0.3 * (t < 0.8)).astype(np.float32)
def crowd(d, excite=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    base = lp_fast(noise(d), 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t) * np.sin(2 * np.pi * 1.7 * t))
    s = base + hp_fast(lp_fast(noise(d), 3500), 900) * excite
    return (s * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.5).clip(0)).astype(np.float32)
def crackle(d):
    n = int(d * SR); s = np.zeros(n, np.float32)
    for k in range(int(d * 40)):
        i = int(rng.uniform(0, d - 0.03) * SR); c = click() * rng.uniform(0.2, 0.8); s[i:i + len(c)] += c[: n - i]
    return s + roar(d) * 0.4
def wah():
    d = 1.0; n = int(d * SR); t = np.arange(n) / SR; f = 330 * 2 ** (-t * 0.9)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * t))
    return lp_fast((s * np.sin(np.pi * t / d) * 0.4).astype(np.float32), 1400)
def flip(): return np.concatenate([clack(), np.zeros(int(0.03 * SR), np.float32), clack() * 0.6])
STAMP = lambda t0, t1, step=0.4: [(t0 + k * step, thunk(80, 0.3), 0.55) for k in range(int((t1 - t0) / step))]

def hooves(d, rate=7.0, g=1.0):
    n = int(d * SR); s = np.zeros(n, np.float32); tt = 0.0; k = 0
    while tt < d - 0.1:
        for j, off in enumerate((0, 0.05, 0.11, 0.16)):
            h = thunk(70 + 30 * rng.random(), 0.12) * (0.5 + 0.5 * rng.random()); i = int((tt + off) * SR); s[i:i + len(h)] += h[: n - i]
        tt += 1.0 / rate * 4 / 4 + 0.32; k += 1
    return s * g
def whinny(d=1.1):
    n = int(d * SR); t = np.arange(n) / SR
    f = 900 + 500 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 1.5) - 400 * t / d
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 + np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * 0.2
    return lp_fast((s * np.sin(np.pi * t / d) ** 0.7).astype(np.float32), 2600)
def snort():
    d = 0.4; n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 900) * np.exp(-t * 7) * 1.4 + hp_fast(noise(d), 2500) * np.exp(-t * 10) * 0.3).astype(np.float32)
def kaching():
    return np.concatenate([click(), np.zeros(int(0.05 * SR), np.float32)]) * 1.0
def typing(d):
    n = int(d * SR); s = np.zeros(n, np.float32); tt = 0.0
    while tt < d - 0.05: c = click() * rng.uniform(0.3, 0.9); i = int(tt * SR); s[i:i + len(c)] += c[: n - i]; tt += rng.uniform(0.06, 0.16)
    return s
def ding(f=1760):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 7) * 0.5 + np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 12) * 0.15).astype(np.float32)
def bell(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * 1100 * t) + np.sin(2 * np.pi * 1650 * t) * 0.6) * (np.mod(t * 18, 1) < 0.5) * 0.3 * np.minimum(1, (d - t) / 0.2)).astype(np.float32)
def clang(): return (sum(np.sin(2 * np.pi * f * np.arange(int(0.6 * SR)) / SR) * np.exp(-np.arange(int(0.6 * SR)) / SR * k) for f, k in ((320, 6), (517, 8), (811, 11))) * 0.35).astype(np.float32) + thunk(60, 0.6) * 0.0
def tick(): return (hp_fast(noise(0.02), 3000) * np.exp(-np.arange(int(0.02 * SR)) / SR * 200)).astype(np.float32)
def scribble(d=0.3): return (hp_fast(lp_fast(noise(d), 5000), 1800) * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * np.arange(int(d * SR)) / SR)) * 0.5).astype(np.float32)
def beep(f=1320, d=0.12): return (np.sign(np.sin(2 * np.pi * f * np.arange(int(d * SR)) / SR)) * 0.15).astype(np.float32)
def crickets(d):
    n = int(d * SR); s = np.zeros(n, np.float32); tt = 0.0
    while tt < d - 0.3:
        ch = np.sin(2 * np.pi * 4300 * np.arange(int(0.12 * SR)) / SR) * (np.mod(np.arange(int(0.12 * SR)) / SR * 60, 1) < 0.5) * 0.15
        i = int(tt * SR); s[i:i + len(ch)] += ch[: n - i].astype(np.float32); tt += rng.uniform(0.35, 0.7)
    return s

def shake_salt(d=0.9):
    n = int(d * SR); s = np.zeros(n, np.float32); tt = 0.0
    while tt < d - 0.1:
        c = hp_fast(noise(0.07), 3500) * np.exp(-np.arange(int(0.07 * SR)) / SR * 40); i = int(tt * SR); s[i:i + len(c)] += c[: n - i].astype(np.float32); tt += 0.14
    return s
def sip(d=0.6):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 3500), 600) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t)) * np.sin(np.pi * t / d) * 0.6).astype(np.float32)
def plip(f=900):
    n = int(0.12 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (f + 1200 * t / 0.12) * t) * np.exp(-t * 35) * 0.6).astype(np.float32)
def shush(d=0.8): return (hp_fast(lp_fast(noise(d), 7000), 2000) * np.sin(np.pi * np.arange(int(d * SR)) / SR / d) * 0.8).astype(np.float32)
def sigh(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 1200) * np.sin(np.pi * t / d) ** 2 * 0.7).astype(np.float32)

# ================= NEW MUSIC for this video (music-box countdown -> kid's bouncy march -> minor snapback -> FREE! fanfare -> lazy lo-fi that droops -> office drone -> reflective rhodes -> night lullaby -> slow callback -> music box ending) =================
T = lambda fr: fr / 30.0
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
def uke(f, d=0.28): return pluck(f, d, 0.55)
def kick(): return drum('kick')
def snare(): return drum('snare')
def shaker():
    d = 0.09; n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(noise(d), 5000) * np.sin(np.pi * t / d) * 0.5).astype(np.float32)
def rhodes(fs, d):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 3) for f in fs) / len(fs)
    return (s * np.minimum(1, t / 0.01) * np.exp(-t * 1.4) * (1 + 0.15 * np.sin(2 * np.pi * 4.5 * t))).astype(np.float32)
def pad(ms, d, cut=900):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * midi(m) * t + 0.4 * np.sin(2 * np.pi * 0.3 * t + m)) for m in ms) / len(ms)
    return lp_fast((s * np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6).clip(0)).astype(np.float32), cut)
def glock(f, d=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 8)) * np.minimum(1, t / 0.002) * np.exp(-t * 3.5)).astype(np.float32)
def whistle(f, d):
    n = int(d * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * f * t + 0.02 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.2) * 2 * np.pi
    return (np.sin(ph) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.05).clip(0) + lp_fast(noise(d), 3000) * 0.02).astype(np.float32)
def piano(f, d=1.6):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * (k + 1) * t) * np.exp(-t * (2.2 + k * 1.3)) / (k + 1) ** 1.4 for k in range(6))
    return (s * np.minimum(1, t / 0.004)).astype(np.float32)
# the kid theme (G major): "count-down" motif, 8 notes per 2 bars
KID = [79, 76, 74, 79, 81, 79, 76, 74, 72, 74, 76, 79, 76, 74, 72, 0]
KIDCH = [(43, [67, 71, 74]), (48, [67, 72, 76]), (50, [66, 69, 74]), (43, [67, 71, 74])]
def kid_march(t0, t1, bpm=124, g=1.0, key=0, lead='glock', drums=True, minor=False):
    bt = 60 / bpm; tt = t0; k = 0
    while tt < t1 - 0.05:
        bar = k // 8; root, ch = KIDCH[bar % 4]
        if minor: ch = [m - (1 if (m - root) % 12 in (4, 11) else 0) for m in ch]
        if k % 2 == 0: place(music, bass(midi(root - 12 + key), bt * 0.9), tt, 0.35 * g)
        if k % 4 == 0 and drums: place(music, kick(), tt, 0.13 * g)
        if k % 4 == 2 and drums: place(music, snare(), tt, 0.06 * g)
        if drums: place(music, shaker(), tt, 0.04 * g)
        if k % 2 == 1: place(music, uke(midi(ch[(k // 2) % 3] + key), 0.25), tt, 0.09 * g)
        m = KID[k % 16]
        if m:
            m = m + key - (1 if minor and m % 12 in (11, 4) else 0)
            sig = glock(midi(m), 0.9) if lead == 'glock' else whistle(midi(m), bt * 0.85) if lead == 'whistle' else piano(midi(m), 1.4)
            place(music, sig, tt, (0.11 if lead == 'glock' else 0.07 if lead == 'whistle' else 0.12) * g)
        k += 1; tt += bt / 2 if lead != 'piano' else bt
# 1) hook + countdown: music-box kid theme with a tick-tock (0 -> 8.7 s)
kid_march(0.0, T(262), 124, 0.9, 0, 'glock')
for k in range(int(T(262) / (60 / 124))): place(music, tick(), k * 60 / 124, 0.05)
# 2) snapback: the same theme slow, minor, on piano ("thirty years wishing he could un-cross them")
place(music, pad([55, 58, 62], T(360) - T(263), 700), T(263), 0.12)
kid_march(T(263), T(360), 72, 0.9, -12, 'piano', drums=False, minor=True)
# 3) the list: whistled bouncy march (list, ice cream, homework, bedtime, mom, grandpa, "not trading")
kid_march(T(361), T(811), 128, 1.0, 0, 'whistle')
# 4) "Ten years later": riser of fast glock notes, then the FREE! fanfare
for k in range(30): place(music, glock(midi(67 + (k * 5) % 24), 0.3), T(811) + k * (T(846) - T(811)) / 30, 0.06 + 0.002 * k)
place(music, brass([midi(67), midi(71), midi(74)], 0.4), T(920), 0.5); place(music, brass([midi(72), midi(76), midi(79)], 0.9), T(931), 0.55)
place(music, crash(1.0) * 0.0, T(920), 0)
# 5) lazy lo-fi groove that droops (couch nights, bill, week three)
def lofi(t0, t1, bpm=84, g=1.0, droop=0.0):
    bt = 60 / bpm; tt = t0; b = 0; prog = [[57, 60, 64, 67], [55, 59, 62, 65], [53, 57, 60, 64], [52, 55, 59, 62]]
    while tt < t1 - 0.05:
        ch = prog[(b // 4) % 4]; dt = -droop * (tt - t0) / max(1e-3, t1 - t0)
        if b % 4 == 0: place(music, rhodes([midi(m) * 2 ** (dt / 12) for m in ch], bt * 3.8), tt, 0.13 * g)
        place(music, kick() if b % 2 == 0 else snare() * 0.6, tt, 0.1 * g); place(music, shaker(), tt + bt / 2, 0.03 * g)
        if b % 2 == 0: place(music, bass(midi(ch[0] - 24) * 2 ** (dt / 12), bt * 1.6), tt, 0.32 * g)
        b += 1; tt += bt
lofi(T(949), T(1048), 84, 1.0)
lofi(T(1080), T(1236), 76, 0.8, droop=1.5)
# 6) office: monotone drone + typing-like hats, flat and grey; stops on "Wait..."
def office(t0, t1, bpm=100, g=1.0):
    bt = 60 / bpm; tt = t0; b = 0
    place(music, pad([45, 52, 57], t1 - t0, 500), t0, 0.12 * g)
    while tt < t1 - 0.05:
        place(music, click(), tt, 0.05 * g); place(music, bass(midi(33), bt * 0.8), tt, 0.25 * g if b % 2 == 0 else 0)
        if b % 4 == 3: place(music, piano(midi(57), 0.8), tt, 0.05 * g)
        b += 1; tt += bt / 2
office(T(1237), T(1358), 100, 1.0)
place(music, pad([57, 60, 64], T(1542) - T(1360), 800), T(1360), 0.13)                     # "Wait..." hang
for k, m in enumerate([69, 67, 64, 62, 60, 0, 57, 0]):
    if m: place(music, piano(midi(m), 2.0), T(1375) + k * 0.9, 0.07)
# 7) explanation: warm reflective rhodes + glock sparkles on the kid side, coins sparkle; night = lullaby
def warm(t0, t1, bpm=90, g=1.0, glk=True):
    bt = 60 / bpm; tt = t0; b = 0; prog = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]]
    while tt < t1 - 0.05:
        ch = prog[(b // 4) % 4]
        if b % 4 == 0: place(music, rhodes([midi(m) for m in ch], bt * 3.9), tt, 0.13 * g); place(music, bass(midi(ch[0] - 24), bt * 3), tt, 0.3 * g)
        if b % 2 == 1: place(music, kick(), tt, 0.06 * g)
        if glk and b % 2 == 0: place(music, glock(midi(ch[(b // 2) % 4] + 12), 0.7), tt + bt / 2, 0.05 * g)
        b += 1; tt += bt
warm(T(1543), T(1799), 92, 1.0)
warm(T(1799), T(2032), 76, 0.8, glk=True)
# 8) back at the window: the kid theme slowed on piano (major, tender), street = distant whistle
place(music, pad([55, 59, 62, 66], T(2355) - T(2033), 800), T(2033), 0.1)
kid_march(T(2033), T(2123), 64, 0.8, -12, 'piano', drums=False)
kid_march(T(2123), T(2252), 128, 0.45, 0, 'whistle', drums=False)
kid_march(T(2252), T(2355), 64, 0.8, -12, 'piano', drums=False)
# 9) ending: the music box countdown again, slower, ends on the X
kid_march(T(2356), T(2401), 100, 0.8, 0, 'glock', drums=False)
place(music, glock(midi(79), 2.0), T(2401), 0.14); place(music, glock(midi(74), 2.0), T(2401), 0.1); place(music, glock(midi(67), 2.4), T(2430), 0.12)
fade = np.ones(N, np.float32); i0 = int(T(2436) * SR); fade[i0:] = np.linspace(1, 0, N - i0); music *= fade

# ================= SFX =================
def tape(): return (hp_fast(noise(0.25), 2500) * np.exp(-np.arange(int(0.25 * SR)) / SR * 12) * 0.6).astype(np.float32)
def marker(d=0.15): return scribble(d) * 1.4
def page(): return (hp_fast(lp_fast(noise(0.12), 6000), 1200) * np.sin(np.pi * np.arange(int(0.12 * SR)) / SR / 0.12) * 0.7).astype(np.float32)
def boing(f=220, d=0.4):
    n = int(d * SR); t = np.arange(n) / SR; fr = f * (1 + 0.6 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 6))
    return (np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)).astype(np.float32)
def lick(): return sip(0.35)
def alarm_ring(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * 2300 * t) + 0.5 * np.sin(2 * np.pi * 3100 * t)) * (np.mod(t * 24, 1) < 0.5) * 0.35).astype(np.float32)
def slide(d=0.5): return (lp_fast(hp_fast(noise(d), 800), 4000) * np.sin(np.pi * np.arange(int(d * SR)) / SR / d) * 0.6).astype(np.float32)

def coin_rain(d=1.5):
    n = int(d * SR); s = np.zeros(n, np.float32)
    for k in range(40):
        c = clink(rng.uniform(2000, 3600)); i = int(rng.uniform(0, d - 0.3) * SR); s[i:i + len(c)] += c[: n - i] * rng.uniform(0.3, 0.8)
    return s
def ball_kick(): return thunk(110, 0.18)
def ball_wall(): return thunk(160, 0.15) * 0.8
CUES = [
 # bedroom: tape slap, the 3652 pop, cheer
 (T(0), whoosh(0.4), 0.4), (T(18), tape(), 0.9), (T(22), thunk(150, 0.2), 0.7), (T(30), tape(), 0.7), (T(70), whoosh(0.5), 0.3),
 (T(100), pop(), 0.6), (T(130), ding(1320), 0.4), (T(160), boing(330, 0.35), 0.5), (T(174), clap(1.0), 0.25),
 # crossing off every single one: marker slashes + page flips
 *[(T(214 + k * 6), marker(0.12), 0.7) for k in range(8)], *[(T(220 + k * 6), page(), 0.6) for k in range(7)],
 # grown-up Milo poofs in, scrubs with the eraser
 (T(263), pop(), 0.8), (T(264), whoosh(0.5), 0.5), *[(T(275 + k * 9), scribble(0.15), 0.4) for k in range(9)], (T(330), sigh(1.2), 0.5),
 # the list
 (T(361), pop(), 0.6), (T(366), whoosh(0.4), 0.35), (T(386), ding(1760), 0.4),
 (T(412), pop(), 0.5), (T(420), ding(1568), 0.4), (T(440), lick(), 0.6), (T(452), lick(), 0.5),
 (T(462), pop(), 0.5), (T(470), ding(1568), 0.4), (T(478), whoosh(0.6), 0.5), *[(T(480 + k * 4), page(), 0.4) for k in range(6)],
 (T(508), pop(), 0.5), (T(516), ding(1568), 0.4), (T(522), whoosh(0.4), 0.4), *[(T(536 + k * 20), boing(180 + 20 * (k % 2), 0.35), 0.5) for k in range(4)],
 # mom laughs, grandpa enters, knees creak
 (T(562), boing(200, 0.35), 0.3), (T(580), crowd(0.8, 0.2), 0.0), (T(648), creak(0.6, 160), 0.4), (T(658), creak(0.5, 120), 0.3),
 (T(704), creak(0.7, 90), 0.8), (T(706), snap(), 0.5), (T(721), whoosh(0.3), 0.3),
 (T(772), whoosh(0.4), 0.35), (T(790), thunk(120, 0.2), 0.4),
 # ten years later: page storm
 (T(808), whoosh(1.4), 0.6), *[(T(811 + k * 3), page(), 0.45) for k in range(12)],
 # apartment: tear the last page, FREE! confetti
 (T(847), whoosh(0.5), 0.4), (T(866), page(), 0.9), (T(868), whoosh(0.4), 0.5), (T(920), clap(1.6), 0.45), (T(922), sparkle(), 0.6), (T(924), pop(), 0.5),
 # ice cream for dinner, second night, the bill
 (T(950), whoosh(0.4), 0.3), (T(970), lick(), 0.6), (T(985), lick(), 0.5), (T(995), clink(2600), 0.3),
 (T(1004), whoosh(0.5), 0.3), (T(1008), tick(), 0.6), (T(1014), tick(), 0.6), (T(1020), tick(), 0.6), (T(1028), thunk(220, 0.15), 0.4), (T(1035), sigh(1.0), 0.3),
 (T(1050), slide(0.6), 0.8), (T(1059), thunk(90, 0.25), 0.4), (T(1080), page(), 0.7), (T(1084), whoosh(0.4), 0.4), (T(1096), sting(), 0.5),
 # week three: snore, clock spins, ALARM
 (T(1114), whoosh(0.4), 0.3), (T(1140), snore(1.1), 0.5), (T(1175), snore(1.1), 0.4), *[(T(1185 + k * 2), tick(), 0.5) for k in range(10)],
 (T(1207), alarm_ring(1.0), 0.6), (T(1208), boing(260, 0.4), 0.4),
 # office: the stack SLAMS, typing, for a boss, the gold star swerves
 (T(1232), whoosh(0.4), 0.4), (T(1247), thunk(70, 0.5), 1.0), (T(1248), crash(0.6), 0.3), (T(1258), typing(1.4), 0.5),
 (T(1296), whoosh(0.4), 0.4), (T(1309), sparkle(), 0.55), (T(1325), whoosh(0.5), 0.4), (T(1345), ding(1760), 0.4), (T(1350), wah(), 0.25),
 # wait... clock, rules, boss, bars
 (T(1376), whoosh(0.4), 0.3), (T(1396), tick(), 0.6), (T(1406), tick(), 0.6), (T(1422), whoosh(0.4), 0.3), (T(1452), whoosh(0.4), 0.35), (T(1440), typing(0.8), 0.25),
 (T(1490), creak(0.8, 70), 0.4), (T(1506), whoosh(0.5), 0.3),
 # concept stage: empty piggy, moth, hourglass, summer sun, rent bounces off
 (T(1543), whoosh(0.6), 0.4), (T(1552), clink(1900), 0.4), (T(1556), shake_salt(0.4), 0.4), (T(1565), wah(), 0.2),
 (T(1590), sparkle(), 0.5), (T(1610), ting(), 0.3), (T(1631), whoosh(0.6), 0.3), (T(1645), boing(300, 0.3), 0.4), (T(1650), sparkle(), 0.4),
 (T(1668), whoosh(0.4), 0.4), (T(1684), boing(400, 0.3), 0.6), (T(1690), whoosh(0.5), 0.4),
 # grown-ups get the money (coin rain, scale tips) ... lose the time (sand drains)
 (T(1715), coin_rain(1.6), 0.6), (T(1722), creak(0.8, 110), 0.5), (T(1735), kaching(), 0.5), (T(1750), shush(1.2), 0.4), (T(1790), sigh(1.0), 0.4),
 # night: crickets, the worry cloud + rain + bills
 (T(1799), whoosh(0.6), 0.3), (T(1800), crickets(3.8), 0.4), (T(1850), rumble(1.2), 0.4), (T(1860), water(2.0), 0.15),
 # the beach: waves, tapping the watch ... back to work!
 (T(1918), whoosh(0.5), 0.3), (T(1925), water(3.0), 0.2), *[(T(1940 + k * 8), tick(), 0.5) for k in range(5)], (T(1978), boing(350, 0.3), 0.5), (T(1990), whoosh(0.5), 0.4),
 # office window, the street below (ball against the wall, pigeons, a car passes)
 (T(2033), whoosh(0.6), 0.3), (T(2100), sigh(1.2), 0.3), (T(2123), whoosh(0.8), 0.35), (T(2130), wind(3.0), 0.15),
 *[(T(2123 + k * 34 + 1), ball_kick(), 0.7) for k in range(7)], *[(T(2123 + k * 34 + 16), ball_wall(), 0.6) for k in range(7)],
 (T(2190), horn(392, 0.25), 0.1), (T(2252), whoosh(0.6), 0.3), (T(2300), page(), 0.4), (T(2335), sigh(1.4), 0.35),
 # somewhere, an eight-year-old crosses off another day
 (T(2356), whoosh(0.6), 0.3), (T(2370), crickets(2.0), 0.25), (T(2401), marker(0.18), 1.0), (T(2404), marker(0.16), 0.9), (T(2402), thunk(160, 0.2), 0.5), (T(2428), page(), 0.8),
]
for t0, sig, g in CUES: place(sfx, np.asarray(sig, np.float32), t0, g)
write('music.wav', music / max(1e-6, np.abs(music).max()) * 0.9)
write('sfx.wav', sfx / max(1e-6, np.abs(sfx).max()) * 0.9)
print('stems ok', round(DUR, 2), 's;', len(CUES), 'sfx cues ->', round(len(CUES) / DUR * 10, 1), 'per 10 s')
