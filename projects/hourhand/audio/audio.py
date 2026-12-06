"""The Hour Hand: synthesized music bed + SFX stems (music.wav, sfx.wav). Levels set by mix.py. Cue times = story.js frames / 30 (voice: work/voice_tight.wav, 83.1 s)."""
import numpy as np, wave, sys
SR = 48000
DUR = 2496 / 30
N = int(DUR * SR)
rng = np.random.default_rng(8821)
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
def buzz(d=0.6):
    n = int(d * SR); t = np.arange(n) / SR
    b = (np.mod(t * 120, 1) < 0.5).astype(np.float32) - 0.5
    return (lp_fast(b * 0.5 + noise(d) * 0.1, 1500) * (0.6 + 0.4 * (np.mod(t * 9, 1) < 0.6)) * 0.6).astype(np.float32)
def tock(hi=True):
    d = 0.06; n = int(d * SR); t = np.arange(n) / SR; f = 2600 if hi else 1900
    return ((np.sin(2 * np.pi * f * t) * 0.6 + hp_fast(noise(d), 2000) * 0.5) * np.exp(-t * 90)).astype(np.float32)
def ratchet(d):
    s = np.zeros(int(d * SR), np.float32)
    for k in range(int(d * 22)): c = tock(k % 2 == 0); i = int(k / 22 * SR); s[i:i + len(c)] += c[: len(s) - i] * 0.7
    return s
def scratch_rec():
    d = 0.35; n = int(d * SR); t = np.arange(n) / SR
    fr = 300 + 900 * np.abs(np.sin(2 * np.pi * 3 * t))
    return (np.sin(2 * np.pi * np.cumsum(fr) / SR) * 0.3 + hp_fast(noise(d), 1500) * 0.4 * np.sin(np.pi * t / d)).astype(np.float32)
def page_flip(): return (hp_fast(lp_fast(noise(0.14), 6000), 1200) * np.sin(np.pi * np.arange(int(0.14 * SR)) / SR / 0.14) * 0.7).astype(np.float32)
def sizzle(d): return (hp_fast(noise(d), 4000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 7 * np.arange(int(d * SR)) / SR))) * 0.35).astype(np.float32)
def engine(d, up=True):
    n = int(d * SR); t = np.arange(n) / SR; f = 55 + (40 * t / d if up else 40 * (1 - t / d))
    return (lp_fast(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + noise(d) * 0.2, 600) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.3).clip(0)).astype(np.float32)
def hiss(d=0.6): return (hp_fast(noise(d), 3000) * np.exp(-np.arange(int(d * SR)) / SR * 4) * 0.6).astype(np.float32)
def step(): return thunk(140, 0.08) * 0.7
def knock(): return thunk(170, 0.12)
def rain(d): 
    s = np.zeros(int(d * SR), np.float32)
    for k in range(int(d * 30)): p = plip(rng.uniform(1500, 3000)); i = int(rng.uniform(0, d - 0.1) * SR); s[i:i + len(p)] += p[: len(s) - i] * rng.uniform(0.1, 0.3)
    return s
def flutter(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 1200) * (np.mod(t * 18, 1) < 0.4) * 0.5).astype(np.float32)
def chime(f=880, d=2.5):
    n = int(d * SR); t = np.arange(n) / SR
    return (sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, k in ((1, 1.2), (2.01, 2.0), (3.0, 3.0), (4.2, 4.5))) * 0.3).astype(np.float32)

# ================= NEW MUSIC: night music box with a ticking clock -> the mechanical same-day loop -> glossy pop feed -> bouncy sibling tease ->
# tiny plant fanfare + sad trombone -> warm rhodes for Grandma, record-scratch stop -> clock-pulse explainer -> grey A-minor piano ->
# uplifting C-major build to $4,380 -> music box theme reprised in full major, final chime on "hand" =================
T = lambda fr: fr / 30.0
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
def uke(f, d=0.28): return pluck(f, d, 0.55)
def kick(): return drum('kick')
def snare(): return drum('snare')
def shaker():
    d = 0.09; n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(noise(d), 5000) * np.sin(np.pi * t / d) * 0.5).astype(np.float32)
THEME = [(76, 1), (79, 1), (84, 1), (83, 1), (81, 2), (79, 2), (76, 1), (77, 1), (79, 1), (74, 1), (76, 4)]
def theme(t0, t1, bpm, g=1.0, key=0, inst='glock'):
    bt = 60 / bpm; tt = t0; i = 0
    while tt < t1 - 0.05:
        m, b = THEME[i % len(THEME)]; d = b * bt
        sig = glock(midi(m + key), 1.4) if inst == 'glock' else piano(midi(m + key), 2.0) if inst == 'piano' else whistle(midi(m + key), d * 0.9)
        place(music, sig[: int(max(0, t1 - tt) * SR)], tt, (0.12 if inst == 'glock' else 0.13 if inst == 'piano' else 0.06) * g)
        tt += d; i += 1
def chords(t0, t1, prog, bar, g=0.14):
    tt = t0; k = 0
    while tt < t1 - 0.05:
        d = min(bar, t1 - tt); place(music, rhodes([midi(m) for m in prog[k % len(prog)]], d + 0.2), tt, g); tt += bar; k += 1
def clockbeat(t0, t1, bt=0.5, g=0.12):
    for k, t_ in enumerate(np.arange(t0, t1, bt)): place(music, tock(k % 2 == 0), t_, g)

# 1) night diary (0 -> 13.4 s): music box over soft rhodes, the clock ticking; "lying" darkens it
theme(0.0, T(275), 92, 1.0, 0, 'glock'); chords(0.0, T(275), [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]], 60 / 92 * 4, 0.12)
clockbeat(0.0, T(403), 0.5, 0.1)
place(music, pad([45, 48, 52, 56], T(403) - T(275), 700), T(275), 0.18); theme(T(285), T(403), 80, 0.6, -12, 'piano')
# 2) the turntable (13.4 -> 17.8 s): the same four marimba notes over and over; winds down on the spin-out
LOOPN = [72, 74, 76, 74]; bt = 60 / 150
for k in range(int((T(508) - T(403)) / (bt / 2))): place(music, marimba(midi(LOOPN[k % 4]), 0.4), T(403) + k * bt / 2, 0.1)
for k in range(int((T(508) - T(403)) / bt)): place(music, kick() if k % 2 == 0 else shaker(), T(403) + k * bt, 0.08)
for k in range(10): place(music, marimba(midi(LOOPN[k % 4]) * (1 - 0.04 * k), 0.4), T(508) + k * 0.08 * (1 + 0.15 * k), 0.09 * (1 - k / 12))
# 3) the phone feed (17.8 -> 23.0 s): glossy, bright, everybody else's highlight reel
bt = 60 / 124; prog = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]]
for k in range(int((T(664) - T(534)) / (bt / 2))):
    tt = T(534) + k * bt / 2; ch = prog[(k // 8) % 4]
    place(music, uke(midi(ch[k % 4] + 12), 0.25), tt, 0.09)
    if k % 2 == 0: place(music, kick(), tt, 0.1 if k % 4 == 0 else 0.0)
    if k % 4 == 2: place(music, clap(0.3), tt, 0.06)
place(music, pad([57, 60, 64], T(691) - T(664), 700), T(664), 0.16)   # back on Nora: deflates
# 4) Theo (23.0 -> 28.6 s): bouncy bass + uke, a teasing tune
bt = 60 / 132; BB = [36, 43, 41, 43, 36, 43, 45, 43]
for k in range(int((T(859) - T(691)) / bt)):
    tt = T(691) + k * bt; place(music, bass(midi(BB[k % 8]), bt * 0.8), tt, 0.3)
    if k % 2 == 1: place(music, uke(midi([67, 72, 69, 71][k // 2 % 4]), 0.25), tt, 0.09); place(music, snare(), tt, 0.04)
# 5) office (28.6 -> 32.0 s): a tiny glock fanfare for the plant, then the sad trombone
for k, m in enumerate([72, 76, 79, 84]): place(music, glock(midi(m), 1.0), T(870) + k * 0.16, 0.13)
place(music, pad([60, 64, 67], T(930) - T(866), 900), T(866), 0.1)
for k, m in enumerate([55, 54, 53, 52]): place(music, brass([midi(m)], 0.45 if k < 3 else 0.9), T(932) + k * 0.42, 0.12)
# 6) Grandma (32.0 -> 43.0 s): warm rhodes; everything stops at the bag drop; pizzicato mystery for "Wait..."
chords(T(963), T(1106), [[60, 64, 67, 71], [62, 65, 69, 72], [64, 67, 71, 74], [65, 69, 72, 76]], 1.6, 0.13)
theme(T(990), T(1106), 100, 0.7, 0, 'whistle')
for k in range(int((T(1291) - T(1194)) / 0.4)): place(music, pluck(midi([57, 60, 64, 63][k % 4]), 0.3, 0.3), T(1194) + k * 0.4, 0.12)
place(music, pad([45, 48, 52], T(1291) - T(1140), 600), T(1140), 0.12)
# 7) the brain + the hour hand (43.0 -> 53.3 s): clock pulse + vibes; whirl at "look away"; hit at "somewhere else"
clockbeat(T(1291), T(1524), 0.5, 0.14)
for k in range(int((T(1524) - T(1291)) / 1.0)): place(music, vibes(midi([64, 67, 71, 69][k % 4]), 1.2), T(1291) + k * 1.0, 0.07)
place(music, pad([52, 55, 59], T(1524) - T(1291), 800), T(1291), 0.12)
for k in range(16): place(music, glock(midi(60 + k * 2), 0.5), T(1524) + k * 0.07, 0.08)
place(music, bass(midi(36), 1.4), T(1563), 0.4); place(music, chime(1046, 2.0), T(1563), 0.1)
clockbeat(T(1566), T(1599), 0.5, 0.12)
# 8) the old diary (53.3 -> 56.0 s): dusty mystery pad
place(music, pad([45, 52, 57, 60], T(1679) - T(1599), 700), T(1599), 0.16)
# 9) three years ago (56.0 -> 61.8 s): grey A-minor piano, slow
for k, (ms, m) in enumerate((([45, 52, 57], 69), ([41, 48, 53], 65), ([43, 50, 55], 67), ([40, 47, 52], 64))):
    place(music, rhodes([midi(x) for x in ms], 1.6), T(1679) + k * 1.45, 0.12); place(music, piano(midi(m), 1.8), T(1679) + k * 1.45 + 0.35, 0.1)
# 10) now (61.8 -> 72.7 s): bright C major, building to the $4,380 hit
bt = 60 / 120; prog = [[60, 64, 67], [65, 69, 72], [67, 71, 74], [60, 64, 67]]
for k in range(int((T(2181) - T(1854)) / (bt / 2))):
    tt = T(1854) + k * bt / 2; ch = prog[(k // 8) % 4]; build = min(1.0, (tt - T(1854)) / (T(2105) - T(1854)))
    place(music, uke(midi(ch[k % 3] + 12), 0.25), tt, 0.08)
    if k % 2 == 0: place(music, kick(), tt, 0.09)
    if k % 4 == 2: place(music, clap(0.3), tt, 0.05 + 0.04 * build)
    if k % 8 == 0: place(music, bass(midi(ch[0] - 24), bt * 3.5), tt, 0.28)
    if tt > T(2030) and tt < T(2105) and k % 1 == 0: place(music, shaker(), tt, 0.06 * build)
place(music, chime(1318, 2.0), T(2105), 0.12); place(music, brass([midi(72), midi(76), midi(79)], 1.2), T(2105), 0.12)
# 11) ending (72.7 -> 83.2 s): the music-box theme again, now with full warm chords; final chord + chime on "hand"
theme(T(2181), T(2460), 92, 1.1, 0, 'glock'); chords(T(2181), T(2460), [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]], 60 / 92 * 4, 0.14)
clockbeat(T(2181), T(2460), 0.5, 0.08)
place(music, rhodes([midi(m) for m in (48, 60, 64, 67, 72)], 2.4), T(2460), 0.2); place(music, glock(midi(84), 2.0), T(2460), 0.14)

# ================= SFX =================
TICKS = lambda t0, t1, g=0.3: [(t_, tock(k % 2 == 0), g) for k, t_ in enumerate(np.arange(t0, t1, 1.0))]
CUES = [
 # night diary: pen scratching, the page glows, tallies, the lie
 (0.0, scribble(1.2), 0.5), (1.35, scribble(1.0), 0.45), (T(76), sparkle(), 0.5), (T(121), scribble(0.5), 0.45), (T(138), scribble(0.4), 0.4), (T(150), scribble(0.3), 0.4),
 *TICKS(0.0, T(403), 0.22), *[(T(176 + k * 6), marker(0.12), 0.35) for k in range(12)], (T(185), page_flip(), 0.4), (T(250), ting(), 0.35),
 (T(280), sting(), 0.45), (T(331), whoosh(0.5), 0.3), (T(350), pop(), 0.3), (T(384), shush(0.5), 0.5), (T(390), fizz(0.6), 0.2), (T(396), whoosh(0.4), 0.3),
 # the turntable
 (T(403), wind(4.0), 0.1), (T(414), thunk(90, 0.25), 0.5), (T(428), clack(), 0.4), (T(432), ding(1760), 0.3), (T(441), thunk(90, 0.25), 0.5), (T(455), clack(), 0.4),
 (T(470), sip(0.5), 0.4), (T(501), beep(1320, 0.12), 0.35), (T(505), beep(1320, 0.12), 0.35), (T(508), whoosh(0.9), 0.45), (T(520), ratchet(0.4), 0.3),
 # the feed
 (T(534), whoosh(0.4), 0.3), (T(556), whoosh(0.5), 0.35), (T(560), ding(2093), 0.3), (T(578), bell(1.4), 0.25), *[(T(565 + k * 17), pop(), 0.25) for k in range(7)],
 (T(592), whoosh(0.35), 0.45), (T(600), ding(1976), 0.25), (T(622), whoosh(0.35), 0.45), (T(638), yip(), 0.5), (T(652), yip(), 0.45), (T(666), boing(110, 0.5), 0.4), (T(680), sigh(1.0), 0.3),
 # Theo
 (T(691), whoosh(0.5), 0.3), *[(T(694 + k * 8), page_flip(), 0.45) for k in range(6)], (T(737), boing(260, 0.4), 0.35), (T(745), page_flip(), 0.4),
 (T(830), thunk(110, 0.3), 0.55), (T(852), snare(), 0.5), (T(853), crash(0.6), 0.25),
 # office
 (T(859), whoosh(0.4), 0.3), (T(868), sparkle(), 0.45), (T(880), slide(0.8), 0.35), (T(926), pop(), 0.45), (T(928), ding(1568), 0.3),
 (T(932), rumble(1.2), 0.35), (T(936), rain(0.9), 0.4), (T(940), buzz(0.6), 0.25),
 # Grandma
 (T(963), whoosh(0.4), 0.3), (T(966), knock(), 0.6), (T(972), knock(), 0.6), (T(976), creak(0.8, 130), 0.45), *[(T(990 + k * 11), step(), 0.4) for k in range(6)],
 (T(1070), step(), 0.4), (T(1106), whoosh(0.3), 0.3), (T(1120), thunk(80, 0.35), 0.7), (T(1122), shush(0.4), 0.3), (T(1138), sting(), 0.3),
 (T(1192), scratch_rec(), 0.55), (T(1250), boing(330, 0.35), 0.35),
 # brain + the hour hand
 (T(1291), whoosh(0.5), 0.3), (T(1350), alarm_ring(1.4), 0.18), (T(1360), sting(), 0.3), (T(1383), buzz(0.8), 0.25), (T(1409), step(), 0.3), (T(1420), step(), 0.3),
 *TICKS(T(1430), T(1520), 0.45), (T(1476), ting(), 0.3), (T(1520), whoosh(0.6), 0.4), (T(1524), ratchet(1.2), 0.45), (T(1563), bell(1.6), 0.3), (T(1563), thunk(70, 0.4), 0.5),
 # the old diary
 (T(1599), whoosh(0.5), 0.3), (T(1600), scrape(0.6), 0.35), (T(1622), page_flip(), 0.4), (T(1625), shush(0.8), 0.45), (T(1630), sparkle(), 0.3),
 # three years ago
 (T(1679), whoosh(0.4), 0.3), (T(1682), sizzle(1.5), 0.4), (T(1700), beep(2093, 0.1), 0.3), (T(1706), beep(2093, 0.1), 0.3), (T(1728), engine(1.4, True), 0.45), (T(1740), horn(330, 0.35), 0.3),
 (T(1766), ring_phone(0.9), 0.35), (T(1795), ring_phone(0.9), 0.35), (T(1818), flutter(1.0), 0.35), (T(1835), wah(), 0.3),
 # now
 (T(1854), whoosh(0.6), 0.35), (T(1870), sizzle(0.8), 0.25), (T(1900), ding(2349), 0.35), *[(T(1930 + k * 4), step(), 0.45) for k in range(5)], (T(1932), engine(1.2, False), 0.35),
 (T(1955), pop(), 0.35), (T(1966), hiss(0.6), 0.4), (T(1975), horn(392, 0.25), 0.25), (T(1990), chime(1568, 1.2), 0.2), (T(1995), sparkle(), 0.35),
 *[(T(2037 + k * 9), clink(rng.uniform(2200, 3200)), 0.45) for k in range(8)], (T(2103), kaching(), 0.5), (T(2108), coin_rain(1.5), 0.3), (T(2110), pop(), 0.4), (T(2114), pop(), 0.35),
 # every nothing was a something
 (T(2181), whoosh(0.5), 0.3), *[(T(2186 + k * 11), sparkle(), 0.3) for k in range(8)], *TICKS(T(2181), T(2460), 0.18),
 (T(2295), page_flip(), 0.45), (T(2355), marker(0.5), 0.55), (T(2386), pop(), 0.3), (T(2420), whoosh(0.5), 0.25),
 (T(2458), tock(True), 0.8), (T(2460), chime(1046, 2.0), 0.25),
]
for t0, sig, g in CUES: place(sfx, np.asarray(sig, np.float32), t0, g)
write('music.wav', music / max(1e-6, np.abs(music).max()) * 0.9)
write('sfx.wav', sfx / max(1e-6, np.abs(sfx).max()) * 0.9)
print('stems ok', round(DUR, 2), 's;', len(CUES), 'sfx cues ->', round(len(CUES) / DUR * 10, 1), 'per 10 s')
