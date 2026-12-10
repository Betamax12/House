"""Sleep Twice: original synthesized score + SFX stems (music.wav, sfx.wav). Levels set by mix.py. Cue times = story.py frames / 30 (voice: work/voice_tight.wav, 74.8 s; the mix uses work/voice_hook.wav from voice_hook.py)."""
import numpy as np, wave, sys
SR = 48000
DUR = 2252 / 30
N = int(DUR * SR)
rng = np.random.default_rng(3127)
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

# ================= NEW MUSIC for this video =================
# night: minor music-box lullaby over a low drone -> day: sneaky pizzicato bassline -> relapse montage stabs -> investigation groove
# -> brain-HQ synth arps -> treadmill beat + scratch -> library pulse -> hopeful turn -> bright ukulele trick -> major music-box ending
T = lambda fr: fr / 30.0
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
def celesta(f, d=1.2):
    n = int(d * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 9) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 20))
            * np.minimum(1, t / 0.002) * np.exp(-t * 2.8)).astype(np.float32)
def drone(ms, d, cut=380, wob=0.15):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * midi(m) * t * (1 + 0.002 * np.sin(2 * np.pi * wob * t + m))) for m in ms) / len(ms)
    return lp_fast((s * np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / 0.8).clip(0)).astype(np.float32), cut)
def pizz(f, d=0.22):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * (k + 1) * t) * np.exp(-t * (14 + 6 * k)) / (k + 1) for k in range(5))
    return (s * np.minimum(1, t / 0.003)).astype(np.float32)
def saw_arp(f, d=0.16, cut=2400):
    n = int(d * SR); t = np.arange(n) / SR; ph = (f * t) % 1.0
    return lp_fast(((2 * ph - 1) * np.minimum(1, t / 0.004) * np.exp(-t * 14)).astype(np.float32), cut)
def stab(ms, d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * midi(m) * t) + 0.4 * np.sin(2 * np.pi * midi(m) * 2 * t) for m in ms) / len(ms)
    o = lp_fast((s * np.minimum(1, t / 0.005) * np.exp(-t * 6)).astype(np.float32), 1800); th = thunk(55, 0.4) * 0.5; o[:len(th)] += th[:n]; return o
LULL = [(69, 1), (72, 1), (76, 2), (74, 1), (72, 1), (71, 2), (69, 1), (68, 1), (69, 1), (71, 1), (64, 4)]     # A minor music box
LULL_MAJ = [(72, 1), (76, 1), (79, 2), (77, 1), (76, 1), (74, 2), (72, 1), (71, 1), (72, 1), (74, 1), (67, 4)]  # the same tune in C major
def lullaby(t0, t1, bpm, g, tune, inst=celesta, detune=0.0):
    bt = 60 / bpm; tt = t0; k = 0
    while tt < t1 - 0.2:
        m, l = tune[k % len(tune)]; f = midi(m) * (1 + detune * np.sin(tt * 1.3))
        place(music, inst(f, max(0.6, l * bt * 1.2)), tt, g); tt += l * bt; k += 1
# 1) night (0 -> 10.2 s): wobbly minor music box + drone; heartbeat when you wake frozen
lullaby(0.0, T(305), 84, 0.12, LULL, detune=0.006); place(music, drone([33, 40, 45], T(305), 300), 0.0, 0.3)
for k in range(9): place(music, heartbeat(), T(64) + k * 0.82, 0.22)
place(music, pad([57, 60, 63], T(305) - T(185), 700), T(185), 0.1)
# 2) day (10.2 -> 22.9 s): sneaky pizzicato walking bass in D minor, a bassoon-ish counter line
BL = [50, 57, 53, 57, 50, 57, 55, 53]; bt = 60 / 112
for k in range(int((T(686) - T(306)) / (bt / 2))):
    tt = T(306) + k * bt / 2
    if k % 2 == 0: place(music, pizz(midi(BL[(k // 2) % 8] - 12), 0.3), tt, 0.32)
    if k % 4 == 1: place(music, pizz(midi(BL[(k // 2) % 8] + 12), 0.18), tt, 0.12)
    if k % 8 == 6: place(music, shaker(), tt, 0.05)
for k, m in enumerate([62, 65, 69, 67, 65, 64, 62, 61]): place(music, accord([m], 0.5, 1200), T(431) + k * 0.55, 0.06)
place(music, whistle(midi(74), 0.25), T(600), 0.06); place(music, whistle(midi(79), 0.35), T(608), 0.06)
# 3) relapse montage (22.9 -> 28.5 s): a minor stab on every return of the shadow, drone underneath
place(music, drone([38, 45, 50], T(854) - T(687), 320), T(687), 0.3)
for fr in (700, 745, 797, 815): place(music, stab([50, 53, 57, 61]), T(fr), 0.2)
lullaby(T(687), T(854), 100, 0.07, LULL, detune=0.01)
# 4) the sleep log (28.5 -> 40.4 s): investigation groove (marimba ostinato + bass + soft kick), hit on AUDITED
bt = 60 / 120; OST = [69, 72, 76, 72, 74, 72, 71, 72]
for k in range(int((T(1210) - T(855)) / (bt / 2))):
    tt = T(855) + k * bt / 2; place(music, marimba(midi(OST[k % 8]), 0.35), tt, 0.09)
    if k % 4 == 0: place(music, kick(), tt, 0.08); place(music, bass(midi(45 if (k // 16) % 2 == 0 else 43), bt * 1.8), tt, 0.22)
    if k % 4 == 2: place(music, shaker(), tt, 0.05)
place(music, stab([57, 60, 64, 69], 0.9), T(1034), 0.2); place(music, chime(1760, 1.5), T(1110), 0.08)
# 5) brain HQ (40.4 -> 48.8 s): synth arps, the lever drops the music into a low hum; the alarm cluster
bt = 60 / 128; ARP = [57, 60, 64, 67, 64, 60]
for k in range(int((T(1379) - T(1211)) / (bt / 2))):
    tt = T(1211) + k * bt / 2; place(music, saw_arp(midi(ARP[k % 6] + (12 if tt > T(1256) else 0)), 0.16), tt, 0.07)
    if k % 2 == 0: place(music, kick(), tt, 0.06)
place(music, pad([45, 52, 57], T(1379) - T(1256), 900), T(1256), 0.12)
for k in range(int((T(1452) - T(1379)) / 0.25)): place(music, saw_arp(midi([69, 68][k % 2]), 0.2, 3200), T(1379) + k * 0.25, 0.08)
place(music, drone([33, 45], T(1466) - T(1440), 400), T(1440), 0.25)
# 6) night again (48.9 -> 52.9 s): the lullaby slowed, the dream beam shimmer
lullaby(T(1466), T(1586), 70, 0.1, LULL, detune=0.012); place(music, drone([33, 40, 44], T(1586) - T(1466), 300), T(1466), 0.28)
for k in range(10): place(music, glock(midi(81 + (k % 3) * 2), 0.6), T(1514) + k * 0.12, 0.05)
# 7) gym (52.9 -> 56.1 s): bouncy treadmill beat, record scratch on the stumble
bt = 60 / 140
for k in range(int((T(1605) - T(1587)) / (bt / 2)) + 1):
    tt = T(1587) + k * bt / 2; place(music, kick() if k % 2 == 0 else shaker(), tt, 0.08); place(music, pizz(midi([62, 66, 69, 66][k % 4]), 0.2), tt, 0.12)
place(music, pad([50, 54, 57], T(1684) - T(1625), 800), T(1625), 0.12)
# 8) library (56.1 -> 60.9 s): ticking pulse, stab on "one in four" and on AGAIN
for k in range(int((T(1828) - T(1684)) / 0.5)): place(music, tock(k % 2 == 0), T(1684) + k * 0.5, 0.12)
place(music, drone([38, 45], T(1828) - T(1684), 350), T(1684), 0.25)
place(music, stab([50, 53, 57]), T(1740), 0.16); place(music, stab([49, 52, 56], 0.8), T(1788), 0.2)
# 9) the fix (60.9 -> 66.3 s): lullaby turns hopeful at the poof
lullaby(T(1828), T(1960), 84, 0.1, LULL, detune=0.004); place(music, drone([33, 40, 45], T(1960) - T(1828), 320), T(1828), 0.22)
for k, m in enumerate([60, 64, 67, 72]): place(music, glock(midi(m), 1.2), T(1960) + k * 0.12, 0.1)
place(music, pad([48, 55, 60, 64], T(1990) - T(1962), 1200), T(1962), 0.14)
# 10) tennis-ball trick (66.3 -> 69.1 s): bright ukulele strum
bt = 60 / 124; prog = [[60, 64, 67], [65, 69, 72], [67, 71, 74], [60, 64, 67]]
for k in range(int((T(2074) - T(1990)) / (bt / 2))):
    tt = T(1990) + k * bt / 2; ch = prog[(k // 4) % 4]
    for j, m in enumerate(ch): place(music, pluck(midi(m), 0.3, 0.55), tt + j * 0.012, 0.06)
    if k % 2 == 0: place(music, kick(), tt, 0.07)
# 11) ending (69.1 -> 75 s): the music-box tune in major; drops out on the tumble, one last chord on the thud
lullaby(T(2074), T(2205), 92, 0.11, LULL_MAJ); place(music, pad([48, 55, 60, 64], T(2205) - T(2074), 1000), T(2074), 0.12)
for k, m in enumerate([72, 71, 69, 67, 65, 64]): place(music, pizz(midi(m), 0.25), T(2205) + k * 0.13, 0.18)
place(music, rhodes([midi(m) for m in (48, 60, 64, 67, 72)], 2.4), T(2232), 0.2); place(music, celesta(midi(84), 1.8), T(2232), 0.14)

# ================= SFX =================
def zip_(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(noise(d), 1500) * (0.5 + 0.5 * (np.mod(t * 90, 1) < 0.5)) * np.sin(np.pi * t / d) * 0.6).astype(np.float32)
def stretch_pop(): return np.concatenate([boing(180, 0.25), pop()])
def ding_dong(): return np.concatenate([ding(1318), ding(1046)])
def poofs(): return (lp_fast(noise(0.6), 2500) * np.exp(-np.arange(int(0.6 * SR)) / SR * 6) * 0.8).astype(np.float32)
def chimes_seatbelt(): return np.concatenate([ding(988), np.zeros(int(0.08 * SR), np.float32), ding(784)])
def snores(d, rate=1.7):
    s = np.zeros(int(d * SR), np.float32); tt = 0.0
    while tt < d - 1.0: z = snore(1.0); i = int(tt * SR); s[i:i + len(z)] += z[: len(s) - i]; tt += rate
    return s
def treadmill(d): return (lp_fast(noise(d), 500) * 0.4 + engine(d, True) * 0.3).astype(np.float32)
CUES = [
 # s01-s02: 3:12, eyes open, you can't move, the shadow rises; the calendar fills with X's
 (0.0, crickets(10.0), 0.12), (0.0, sting(), 0.45), (0.0, rumble(1.4), 0.3), (T(10), beep(1320, 0.1), 0.3), (T(34), whoosh(0.6), 0.35), (T(46), roar(0.7), 0.14), (T(62), rumble(1.4), 0.25),
 (T(96), creak(0.6, 120), 0.35), (T(128), roar(0.9), 0.12), (T(150), hiss(0.6), 0.25), (T(185), whoosh(0.45), 0.3), (T(196), boing(330, 0.35), 0.3),
 *[(T(255 + k * 5), marker(0.1), 0.4) for k in range(9)], (T(300), whoosh(0.4), 0.3),
 # s03-s04: exams pile up, the sleep app, roommate laughs, DEMON+ trial
 *[(T(345 + k * 9), thunk(140, 0.15), 0.45) for k in range(3)], (T(388), pop(), 0.35), (T(394), ding(2093), 0.25), (T(431), whoosh(0.4), 0.3),
 (T(471), crowd(1.2, 0.6), 0.15), (T(494), clack(), 0.3), (T(520), sparkle(), 0.35), (T(522), ding_dong(), 0.25),
 # s05-s06: Mom's garlic box, Grandpa's broom rule
 (T(565), whoosh(0.4), 0.3), (T(600), tape(), 0.4), (T(606), page(), 0.3), (T(621), whoosh(0.4), 0.3), (T(653), knock(), 0.45), (T(662), scrape(0.7), 0.25),
 # s07-s09: it comes back; the plane; the library
 (T(687), whoosh(0.45), 0.3), (T(700), sting(), 0.35), (T(743), whoosh(0.4), 0.3), (T(745), chimes_seatbelt(), 0.25), (T(745), engine(1.5, True), 0.15),
 (T(790), whoosh(0.4), 0.3), (T(797), pop(), 0.35), (T(815), pop(), 0.35), (T(820), snores(1.2), 0.12),
 # s10-s11: the sleep log
 (T(855), whoosh(0.4), 0.3), *[(T(877 + k * 12), typing(0.3), 0.35) for k in range(9)], (T(901), pop(), 0.35), (T(923), pop(), 0.35), (T(946), pop(), 0.35),
 (T(988), slide(0.5), 0.3), (T(1034), thunk(80, 0.35), 0.7), (T(1036), shush(0.4), 0.2), (T(1059), whoosh(0.4), 0.3), (T(1110), marker(0.6), 0.45), (T(1112), ting(), 0.3),
 # s12: brain HQ: the lever, the alarm
 (T(1211), whoosh(0.5), 0.35), (T(1256), ratchet(0.4), 0.4), (T(1262), clang(), 0.3), (T(1290), flash(), 0.3), (T(1379), alarm_ring(1.6), 0.2), (T(1380), buzz(1.0), 0.2),
 (T(1440), ratchet(0.3), 0.4), (T(1446), clang(), 0.3),
 # s13-s14: the beam; the treadmill stumble
 (T(1466), whoosh(0.45), 0.3), (T(1514), sparkle(), 0.4), (T(1516), fizz(1.0), 0.2), (T(1587), whoosh(0.4), 0.3), (T(1587), treadmill(0.7), 0.35),
 *[(T(1590 + k * 6), step(), 0.35) for k in range(3)], (T(1605), scratch_rec(), 0.55), (T(1612), boing(160, 0.5), 0.4), (T(1620), step(), 0.4),
 # s15: one in four; again
 (T(1684), whoosh(0.4), 0.3), (T(1738), slide(0.4), 0.3), (T(1762), pop(), 0.35), (T(1786), clack(), 0.35), (T(1802), pop(), 0.35),
 # s16: bedtime, eight hours, the toe trick, poof
 (T(1828), whoosh(0.4), 0.3), (T(1846), beep(1320, 0.1), 0.3), (T(1850), beep(1320, 0.1), 0.3), (T(1867), whoosh(0.3), 0.25), (T(1897), sting(), 0.3),
 (T(1924), squeak(), 0.35), (T(1936), squeak(), 0.3), (T(1948), squeak(), 0.3), (T(1960), poofs(), 0.45), (T(1962), sparkle(), 0.35),
 # s17: sew a tennis ball onto the back
 (T(1990), whoosh(0.4), 0.3), (T(1995), zip_(0.4), 0.35), (T(2010), zip_(0.4), 0.3), (T(2026), stretch_pop(), 0.35), (T(2040), whoosh(0.5), 0.25),
 # s18: side sleeping; it climbs on, can't sit, tumbles off
 (T(2074), whoosh(0.45), 0.3), (T(2074), crickets(5.0), 0.1), (T(2112), creak(0.5, 140), 0.3), *[(T(2125 + k * 9), step(), 0.3) for k in range(4)],
 (T(2181), snores(2.2), 0.18), (T(2185), boing(240, 0.4), 0.3), (T(2205), whoosh(0.5), 0.35), (T(2230), thunk(70, 0.4), 0.7), (T(2232), sparkle(), 0.35),
]
for t0, sig, g in CUES: place(sfx, np.asarray(sig, np.float32), t0, g)
write('music.wav', music / max(1e-6, np.abs(music).max()) * 0.9)
write('sfx.wav', sfx / max(1e-6, np.abs(sfx).max()) * 0.9)
print('stems ok', round(DUR, 2), 's;', len(CUES), 'sfx cues ->', round(len(CUES) / DUR * 10, 1), 'per 10 s')
