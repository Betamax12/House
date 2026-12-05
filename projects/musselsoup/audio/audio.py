"""Mussel Soup: synthesized music bed + SFX stems (music.wav, sfx.wav). Levels set by mix.py. Cue times = story.js frames / 30 (voice: work/voice_tight.wav, 76.7 s)."""
import numpy as np, wave, sys
SR = 48000
DUR = 2306 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7311)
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

# ================= NEW MUSIC for this video: D-minor harbour shanty (accordion waltz) -> cosy kitchen -> heartbeat dread ->
# curious marimba pulse on the micro stage -> spy walking bass in the hangar -> ventilator pad in the hospital -> slow shanty reprise =================
def accord(ms, d, cut=2600):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        f = midi(m)
        for det in (-0.004, 0.0, 0.005):
            ph = (f * (1 + det) * t) % 1.0; s += (2 * ph - 1)
    s /= 3 * len(ms)
    e = np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.06).clip(0) * (1 + 0.12 * np.sin(2 * np.pi * 5.2 * t))
    return lp_fast((s * e).astype(np.float32), cut)
def marimba(f, d=0.6):
    n = int(d * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)) * np.minimum(1, t / 0.002) * np.exp(-t * 7)).astype(np.float32)
def vibes(f, d=1.2):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * (1 + 0.35 * np.sin(2 * np.pi * 6 * t)) * np.minimum(1, t / 0.003) * np.exp(-t * 2.2)).astype(np.float32)
def heartbeat():
    return np.concatenate([thunk(55, 0.16), np.zeros(int(0.12 * SR), np.float32), thunk(50, 0.2) * 0.7])
def upright(f, d):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast((np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3.5) * np.minimum(1, t / 0.005), 900)).astype(np.float32)
def brush(): return (hp_fast(noise(0.12), 3000) * np.exp(-np.arange(int(0.12 * SR)) / SR * 25) * 0.4).astype(np.float32)

# shanty: D minor, 3/4. melody in beats (midi, beats)
SHANTY = [(62, 1), (65, 1), (69, 1), (69, 2), (67, 1), (65, 1), (64, 1), (62, 1), (64, 2), (60, 1), (62, 1), (65, 1), (69, 1), (72, 2), (70, 1),
          (69, 1), (67, 1), (65, 1), (64, 1), (62, 2), (0, 1)]
SCH = [(38, [62, 65, 69]), (38, [62, 65, 69]), (36, [60, 64, 67]), (33, [61, 64, 69]), (38, [62, 65, 69]), (34, [62, 65, 70]), (36, [60, 64, 67]), (33, [61, 64, 69])]
def shanty(t0, t1, bpm=138, g=1.0, key=0, lead='accord', bass_=True):
    bt = 60 / bpm; tt = t0; k = 0
    while tt < t1 - 0.05:                               # oom-pah-pah
        bar = k // 3; root, ch = SCH[bar % 8]
        if k % 3 == 0 and bass_: place(music, bass(midi(root + key), bt * 0.9), tt, 0.32 * g)
        else: place(music, accord([m + key - 12 for m in ch], bt * 0.55, 1800), tt, 0.05 * g)
        k += 1; tt += bt
    tt = t0; i = 0
    while tt < t1 - 0.05:
        m, b = SHANTY[i % len(SHANTY)]; d = b * bt
        if m:
            sig = accord([m + key], d * 0.95) if lead == 'accord' else whistle(midi(m + key), d * 0.9) if lead == 'whistle' else piano(midi(m + key), 2.0)
            place(music, sig[: int(max(0, t1 - tt) * SR)], tt, (0.1 if lead == 'accord' else 0.06 if lead == 'whistle' else 0.12) * g)
        tt += d; i += 1

# 1) harbour (0 -> 19.8 s): bright shanty; the red tide (s04, 8.7 s) drops it into a lower register
shanty(0.0, T(262), 138, 1.0, 0, 'accord')
place(music, pad([50, 53, 57], T(335) - T(262), 600), T(262), 0.14)
shanty(T(262), T(335), 96, 0.7, -12, 'piano', bass_=False)
shanty(T(335), T(594), 138, 0.95, 0, 'whistle')           # the village laughs at Tomas
for k in range(int((T(594) - T(335)) / (60 / 138))): place(music, brush(), T(335) + k * 60 / 138, 0.06)
# 2) kitchen (19.8 -> 32.0 s): cosy shanty on accordion, thinning out as the tingle starts
shanty(T(594), T(730), 120, 0.85, 0, 'accord')
place(music, pad([50, 53, 57], T(848) - T(730), 700), T(730), 0.16)
for k in range(int((T(848) - T(730)) / 0.8)): place(music, marimba(midi([62, 65, 61, 64][k % 4]), 0.5), T(730) + k * 0.8, 0.07)
# 3) collapse (28.3 -> 37.7 s): heartbeat dread, a low cluster, nothing melodic
for k, t_ in enumerate(np.arange(T(848), T(1133), 0.62)): place(music, heartbeat(), t_, 0.5 + 0.3 * min(1, k / 8))
place(music, pad([38, 39, 45], T(1133) - T(848), 400), T(848), 0.22)
# 4) micro stage (37.8 -> 60.3 s): curious marimba ostinato in A minor with a soft pulse
OST = [69, 72, 76, 72, 74, 77, 76, 72]
bt = 60 / 112; tt = T(1133); k = 0
while tt < T(1808) - 0.05:
    place(music, marimba(midi(OST[k % 8]), 0.5), tt, 0.09)
    if k % 4 == 0: place(music, bass(midi([45, 41, 43, 40][(k // 8) % 4]), bt * 1.8), tt, 0.25); place(music, kick(), tt, 0.08)
    if k % 4 == 2: place(music, shaker(), tt, 0.05)
    k += 1; tt += bt / 2
for t0, t1, ms in ((T(1133), T(1423), [57, 60, 64]), (T(1423), T(1606), [53, 57, 60]), (T(1606), T(1808), [55, 59, 62])):
    place(music, pad(ms, t1 - t0, 1100), t0, 0.08)
# 5) hangar 1960 (60.3 -> 65.1 s): spy walking bass + vibes stabs
WALK = [40, 43, 45, 46, 47, 46, 45, 43]; bt = 60 / 132
for k in range(int((T(1952) - T(1808)) / bt)):
    tt = T(1808) + k * bt; place(music, upright(midi(WALK[k % 8]), bt * 0.95), tt, 0.4); place(music, brush(), tt, 0.08)
    if k % 4 == 1: place(music, vibes(midi([64, 67, 71][k % 3]), 1.0), tt, 0.06)
# 6) hospital (65.1 -> 71.9 s): a pad that breathes with the ventilator (4 s cycle), lonely piano
for k, t_ in enumerate(np.arange(T(1952), T(2156), 4.0)):
    place(music, pad([50, 57, 60, 65], min(4.2, T(2156) - t_), 800), t_, 0.16)
    place(music, piano(midi([74, 72, 69, 65][k % 4]), 3.0), t_ + 0.5, 0.08)
# 7) ending (71.9 -> 76.9 s): the shanty slowed, on piano, under a sea swell; final low D
shanty(T(2156), T(2290), 70, 0.8, 0, 'piano', bass_=False)
place(music, pad([38, 50, 57, 62], T(2306) - T(2156), 900), T(2156), 0.14)
place(music, bass(midi(38), 1.2), T(2290), 0.35)

# ================= SFX =================
def gull(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR; fr = 1900 - 900 * t / d + 250 * np.sin(2 * np.pi * 11 * t)
    return (np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / d) ** 2 * 0.5 + hp_fast(noise(d), 2500) * 0.03).astype(np.float32)
def waves(d): 
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 900) * (0.55 + 0.45 * np.sin(2 * np.pi * t / 3.2) ** 2) * 0.8).astype(np.float32)
def pour(d=2.0): return (lp_fast(hp_fast(noise(d), 400), 2600) * (0.6 + 0.4 * np.sin(2 * np.pi * 17 * np.arange(int(d * SR)) / SR)) * np.minimum(1, np.arange(int(d * SR)) / SR / 0.1) * 0.6).astype(np.float32)
def bubbling(d):
    s = np.zeros(int(d * SR), np.float32)
    for k in range(int(d * 14)): p = plip(rng.uniform(300, 700)); i = int(rng.uniform(0, d - 0.2) * SR); s[i:i + len(p)] += p[: len(s) - i] * rng.uniform(0.2, 0.6)
    return s
def buzz(d):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sign(np.sin(2 * np.pi * (220 + 25 * np.sin(2 * np.pi * 3 * t)) * t)) * 0.08 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t))).astype(np.float32)
def breath(d=1.6): return (lp_fast(hp_fast(noise(d), 300), 1500) * np.sin(np.pi * np.arange(int(d * SR)) / SR / d) ** 2 * 0.7).astype(np.float32)
def gulp(): return np.concatenate([thunk(180, 0.12), np.zeros(int(0.05 * SR), np.float32), thunk(150, 0.14)])
CUES = [
 # harbour: the pour into the sea, gulls, waves
 (0.0, waves(19.5), 0.35), (0.0, pour(3.2), 0.7), (T(95), splash(1.0), 0.6), (T(20), gull(0.5), 0.35), (T(75), gull(0.45), 0.3),
 (T(111), whoosh(0.4), 0.3), (T(125), shush(0.4), 0.35), (T(140), shush(0.4), 0.3), (T(160), sip(0.4), 0.3),
 (T(175), whoosh(0.4), 0.3), (T(205), sting(), 0.45), (T(215), thunk(90, 0.3), 0.5),
 (T(250), whoosh(0.6), 0.35), (T(262), rumble(2.0), 0.5), (T(280), water(1.6), 0.25), (T(320), boing(180, 0.4), 0.3),
 (T(335), crowd(3.5, 0.8), 0.35), (T(360), clap(1.0), 0.25), (T(400), boing(330, 0.3), 0.45), (T(415), boing(330, 0.3), 0.4),
 (T(453), crowd(2.0, 0.9), 0.3), (T(491), sparkle(), 0.5), (T(500), boing(400, 0.3), 0.4), (T(470), gull(0.5), 0.3),
 (T(519), whoosh(0.4), 0.3), *[(T(540 + k * 6), clink(rng.uniform(1300, 2000)), 0.45) for k in range(9)], (T(590), whoosh(0.6), 0.35),
 # kitchen: clock spins, the pot boils, bowls clink, the tingle, the numbness, the spoon drops
 (T(594), bubbling(3.4), 0.25), *[(T(600 + k * 3), tick(), 0.45) for k in range(15)], (T(651), thunk(120, 0.3), 0.5),
 *[(T(656 + k * 7), clink(rng.uniform(2200, 2800)), 0.4) for k in range(5)], (T(680), clap(0.6), 0.2),
 *[(T(698 + k * 3), tick(), 0.4) for k in range(5)], (T(716), sip(0.5), 0.45), (T(730), sparkle(), 0.5), (T(740), fizz(1.2), 0.3),
 *[(T(780 + k * 3), tick(), 0.4) for k in range(5)], (T(805), shush(0.8), 0.4), (T(808), ting(), 0.35), (T(825), sting(), 0.25),
 *[(T(848 + k * 3), tick(), 0.4) for k in range(5)], (T(885), whoosh(0.3), 0.3), (T(905), clink(2600), 0.8), (T(906), thunk(80, 0.4), 0.7), (T(908), crash(0.8), 0.35),
 (T(925), sting(), 0.35), (T(962), crowd(2.0, 1.0), 0.35), (T(975), ring_phone(0.9), 0.25),
 (T(1023), bubbling(2.4), 0.3), (T(1060), sting(), 0.3), (T(1095), whoosh(1.0), 0.5), (T(1128), splash(1.0), 0.55),
 # micro stage: algae pop in, toxin fizz, x1000, the rice grain, jugs, the glass pot, the sponge, the bucket
 (T(1133), water(2.0), 0.15), *[(T(1135 + k * 3), pop(), 0.3) for k in range(14)], (T(1215), fizz(1.2), 0.35),
 (T(1259), whoosh(0.4), 0.3), (T(1283), sting(), 0.45), (T(1290), ding(1320), 0.3),
 (T(1338), whoosh(0.4), 0.3), (T(1380), pop(), 0.5), (T(1385), ting(), 0.35),
 (T(1423), whoosh(0.4), 0.3), (T(1430), water(4.0), 0.2), *[(T(1455 + k * 4.5), plip(rng.uniform(600, 900)), 0.5) for k in range(10)],
 (T(1512), fizz(1.1), 0.35), *[(T(1555 + k * 12), whistle(midi(76 + 3 * (k % 2)), 0.25), 0.12) for k in range(3)],
 (T(1606), whoosh(0.4), 0.3), (T(1610), roar(3.0), 0.12), (T(1615), bubbling(3.2), 0.35), (T(1645), fizz(1.8), 0.3), (T(1700), sting(), 0.3),
 (T(1717), whoosh(0.4), 0.3), *[(T(1726 + k * 14), splash(0.35), 0.35) for k in range(3)], *[(T(1730 + k * 6), plip(500), 0.4) for k in range(6)],
 (T(1780), sip(0.6), 0.5), (T(1790), gulp(), 0.6), (T(1800), boing(220, 0.4), 0.35),
 # hangar 1960: searchlight hum, the coin flips, the hidden needle
 (T(1808), whoosh(0.6), 0.35), (T(1810), wind(4.5), 0.12), (T(1855), flip(), 0.5), (T(1857), ting(), 0.35), (T(1904), clink(3000), 0.6),
 (T(1905), snap(), 0.6), (T(1910), sting(), 0.45),
 # hospital: cabinet creaks open (empty, a fly), monitor beeps, the ventilator breathes, the day spins by
 (T(1952), whoosh(0.5), 0.3), (T(1960), creak(0.7, 120), 0.5), (T(1980), buzz(2.2), 0.4), (T(1990), sting(), 0.3),
 *[(T(1952 + k * 30), beep(1320, 0.09), 0.25) for k in range(7)], *[(T(1952 + k * 120), breath(1.8), 0.4) for k in range(2)],
 (T(2051), whoosh(0.4), 0.3), *[(T(2060 + k * 3), tick(), 0.35) for k in range(30)], *[(T(2051 + k * 30), beep(1320, 0.09), 0.22) for k in range(4)],
 (T(2051), breath(1.8), 0.4), (T(2140), sigh(1.2), 0.25),
 # ending: the bay is red again; seven pots go into the sea
 (T(2156), whoosh(0.6), 0.35), (T(2156), waves(5.0), 0.35), (T(2170), gull(0.5), 0.3), *[(T(2226 + k * 7), pour(1.0), 0.3) for k in range(7)],
 *[(T(2255 + k * 7), splash(0.6), 0.35) for k in range(7)],
]
for t0, sig, g in CUES: place(sfx, np.asarray(sig, np.float32), t0, g)
write('music.wav', music / max(1e-6, np.abs(music).max()) * 0.9)
write('sfx.wav', sfx / max(1e-6, np.abs(sfx).max()) * 0.9)
print('stems ok', round(DUR, 2), 's;', len(CUES), 'sfx cues ->', round(len(CUES) / DUR * 10, 1), 'per 10 s')
