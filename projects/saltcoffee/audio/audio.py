"""Salt Coffee: synthesized music bed + SFX stems (music.wav, sfx.wav). Levels set by mix.py. Cue times = story.js frames / 30 (voice: work/voice_x1.1.wav, 78.99 s)."""
import numpy as np, wave, sys
SR = 48000
DUR = 2380 / 30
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

# ================= NEW MUSIC for this video (sunny kitchen bossa -> teasing pizzicato -> calendar montage -> hush + wonder -> taste-lab march -> party groove -> tick-tock -> bossa finale) =================
T = lambda fr: fr / 30.0
music = np.zeros(N, np.float32)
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
YOUSEE, SOWHEN, FREEZE, DAD, GRAND, SLIDES, STOPS, SMOOTH, WAIT_, INSIDE, SCREAM, SALT, QUIET, MUTED, PARTY, TRICK, NOW, FINALE, END = (T(x) for x in (237, 391, 477, 505, 564, 973, 1096, 1125, 1264, 1353, 1467, 1616, 1659, 1722, 1861, 1967, 2134, 2198, 2380))
BOSSA = [(53, [65, 69, 72, 76]), (58, [65, 70, 74, 77]), (55, [67, 70, 74, 77]), (60, [64, 67, 70, 76])]   # F maj7, Bb, Gm7, C7
def bossa(t0, t1, bpm=108, gain=1.0, key=0):
    bt = 60 / bpm; tt = t0; bar = 0
    while tt < t1 - 0.1:
        root, ch = BOSSA[bar % 4]
        for b in range(4):
            tb = tt + b * bt
            if tb >= t1 - 0.1: break
            place(music, bass(midi(root - 24 + key + (7 if b == 2 else 0)), bt * 0.9), tb + (0 if b != 3 else bt * 0.5), 0.4 * gain)
            if b in (0, 2): place(music, kick(), tb, 0.12 * gain)
            for off in ((0.5,) if b % 2 == 0 else (0.0, 0.5)): place(music, rhodes([midi(m + key) for m in ch], bt * 0.9) * 0.6, tb + off * bt, 0.12 * gain)
            for e in range(2): place(music, shaker(), tb + e * bt / 2, 0.05 * gain); place(music, clave(), tb + (0.5 if b % 2 else 0) * bt, 0.02 * gain)
        mel = [77, 76, 72, 69, 72, 74, 72, 0][bar % 8]
        if mel: place(music, uke(midi(mel + key), 0.5), tt + bt * 1.5, 0.1 * gain)
        bar += 1; tt += bt * 4
# 1) sunny kitchen bossa in F, 108 BPM (0 -> "You see")
bossa(0.0, YOUSEE - 0.15)
place(music, scratch(), T(222), 0.5)
# 2) teasing pizzicato in C, 116 BPM, staccato bounce; music stops dead on "freezes", returns as a tiptoe after "Dad... that's the salt."
PIZZ = [72, 0, 76, 0, 79, 77, 76, 0, 74, 0, 77, 0, 76, 74, 72, 0]; WALK = [48, 52, 55, 57, 53, 57, 55, 50]
def pizz(t0, t1, bt, g=1.0):
    tt = t0; k = 0
    while tt < t1 - 0.1:
        place(music, bass(midi(WALK[(k // 2) % 8] - 12), bt * 0.8), tt, 0.38 * g)
        m = PIZZ[k % 16]
        if m: place(music, pluck(midi(m), 0.16, 0.35), tt, 0.13 * g)
        if k % 2: place(music, shaker(), tt, 0.04 * g)
        if k % 4 == 0: place(music, kick(), tt, 0.1 * g)
        tt += bt; k += 1
pizz(YOUSEE + 0.05, FREEZE - 0.1, 60 / 116)
music[int((FREEZE - 0.1) * SR):int(DAD * SR)] *= 0.0
place(music, pad([60, 66], 0.9, 600), T(478), 0.08)                                     # frozen kitchen: tritone hang
pizz(T(530), SLIDES - 0.2, 60 / 124, 0.9)                                               # mockery + calendar days, a touch faster
for fr in (747, 794, 852): place(music, uke(midi(84), 0.4), T(fr), 0.12)               # day stingers
# 3) the slide + the taste: pulse of held strings, a dead stop on "stops", then a wonder pad + music box
tt = SLIDES; k = 0
while tt < STOPS - 0.15:
    place(music, pluck(midi([48, 48, 51, 48, 53, 48, 55, 54][k % 8]), 0.3, 0.25), tt, 0.18); place(music, clave(), tt + 0.22, 0.03)
    tt += 0.42 if tt < T(1054) else 0.34; k += 1
place(music, pad([53, 57, 60, 64], WAIT_ - SMOOTH + 0.3, 1400), SMOOTH, 0.16)
for k, m in enumerate((77, 81, 84, 88, 84, 81, 84, 89)): place(music, mbox(midi(m), 1.6), SMOOTH + 0.35 + k * 0.48, 0.12)
# 4) "Wait... how?": questioning bassoon wobble
for k, m in enumerate((52, 55, 59, 58, 57)): place(music, brass([midi(m - 12)], 0.36) * 0.8, WAIT_ + 0.1 + k * 0.42, 0.2)
place(music, wah(), T(1329), 0.25)
# 5) taste lab: quirky staccato march in D minor; frantic during the screaming, hushed when salt quiets them, warm rhodes when the flavours sing
tt = INSIDE; k = 0
while tt < PARTY - 0.15:
    if tt < SCREAM: bt, g = 0.4, 0.8
    elif tt < QUIET: bt, g = 0.27, 1.0
    elif tt < MUTED: bt, g = 0.5, 0.45
    else: bt, g = 0.45, 0.7
    root = [50, 50, 53, 48][(k // 8) % 4]
    place(music, bass(midi(root - 12), bt * 0.8), tt, 0.35 * g)
    if tt < QUIET or tt >= MUTED: place(music, pluck(midi([62, 65, 69, 65, 64, 65, 67, 69][k % 8] + (0 if tt < MUTED else 2)), 0.18, 0.4), tt + bt / 2, 0.12 * g)
    if SCREAM <= tt < QUIET and k % 2: place(music, snare(), tt, 0.08)
    if k % 4 == 0: place(music, kick(), tt, 0.1 * g)
    if tt >= MUTED and k % 4 == 0: place(music, rhodes([midi(m) for m in (62, 65, 69, 72)], 1.6), tt, 0.1)
    tt += bt; k += 1
place(music, sparkle(), T(1826), 0.3)
# 6) party groove (house-ish, 124 BPM), loud then turned down with the knob at 1872-1900
bt = 60 / 124; tt = PARTY; k = 0
while tt < TRICK - 0.15:
    lv = 1.0 if tt < T(1872) else max(0.25, 1 - 0.75 * (tt - T(1872)) / (T(1900) - T(1872)))
    place(music, kick(), tt, 0.26 * lv); place(music, shaker(), tt + bt / 2, 0.08 * lv)
    if k % 2: place(music, snare(), tt, 0.1 * lv)
    place(music, bass(midi([41, 41, 44, 46][(k // 4) % 4]), bt * 0.6), tt + bt / 2, 0.42 * lv)
    if k % 2 == 0: place(music, rhodes([midi(m) for m in (65, 68, 72)], bt * 0.8), tt + bt * 0.5, 0.1 * lv)
    tt += bt; k += 1
# 7) the trick: tiny tick-tock pluck + clave, a hush on "shush"
tt = TRICK; k = 0
while tt < NOW - 0.15:
    place(music, pluck(midi([72, 79][k % 2]), 0.15, 0.3), tt, 0.1); place(music, clave(), tt, 0.03)
    tt += 0.5; k += 1
music[int(T(2110) * SR):int(NOW * SR)] *= np.linspace(1, 0.2, int(NOW * SR) - int(T(2110) * SR))
# 8) finale: bossa reprise up a whole step, everyone in; last chord rings on "coffee."
bossa(NOW, T(2352), 112, 0.7, 0)
place(music, rhodes([midi(m) for m in (65, 69, 72, 76, 81)], 2.2), T(2352), 0.28)
place(music, mbox(midi(89), 2.0), T(2352), 0.15)
music[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))

# ================= SFX =================
sfx = np.zeros(N, np.float32)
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
CUES = [
 (T(5), whoosh(0.5), 0.4), (T(40), shake_salt(1.0), 0.8), (T(60), plip(700), 0.5),
 (T(112), crowd(1.6, 0.2), 0.3), (T(134), wah(), 0.3), (T(170), pop(), 0.4),                       # family thinks he's lost it
 (T(200), whoosh(0.4), 0.4), (T(214), sip(0.7), 0.8),                                              # one sip
 (T(238), whoosh(0.5), 0.4), *[(T(325 + k * 9), clink(2600), 0.6) for k in range(3)], (T(356), clink(2800), 0.6), (T(371), ding(1320), 0.4),  # 3 spoons, 4 on Monday
 (T(392), whoosh(0.5), 0.4), (T(406), shake_salt(1.5), 0.9), (T(452), scratch(), 0.9), (T(477), thunk(70, 0.4), 0.5),  # the kitchen freezes
 (T(506), whoosh(0.3), 0.3), (T(564), whoosh(0.4), 0.4), (T(598), wah(), 0.25),                     # "soup?"
 (T(616), whoosh(0.4), 0.4), (T(634), flash(), 0.8), (T(660), typing(1.0), 0.5), (T(700), ding(1760), 0.6), (T(712), clap(1.0), 0.25),  # films it, posts it
 (T(747), flip(), 0.8), (T(768), crowd(1.0, 0.4), 0.3), (T(794), flip(), 0.8), (T(822), kaching(), 0.7), *[(T(822 + k * 4), leaves(0.2), 0.6) for k in range(4)],  # day 2, day 5 bet
 (T(852), flip(), 0.8), (T(856), ting(), 0.3), (T(900), sip(0.6), 0.4),                              # day 30
 (T(940), whoosh(0.5), 0.4), (T(973), scrape(0.6), 0.5), (T(1028), thunk(130, 0.2), 0.5),            # slides the cup
 (T(1055), whoosh(0.4), 0.4), (T(1068), sip(0.8), 0.9), (T(1096), scratch(), 0.8), (T(1096), thunk(60, 0.5), 0.6),  # tastes it ... stops
 (T(1125), sparkle(), 0.45), (T(1166), ting(), 0.35), (T(1201), sparkle(), 0.35),                   # smooth, almost sweet
 (T(1226), whoosh(0.3), 0.3), (T(1236), clink(1800), 0.7), (T(1240), pop(), 0.6),                  # lid pops, no sugar
 (T(1264), whoosh(0.5), 0.4), (T(1329), wah(), 0.2),
 (T(1340), whoosh(1.0), 0.7), (T(1353), splash(0.6) * 0.4, 0.6),                                    # dive into the mouth
 *[(T(1365 + k * 10), plip(700 + (k % 3) * 120), 0.6) for k in range(15)],                           # coffee drops
 (T(1467), crowd(4.9, 1.0), 0.45), (T(1470), horn(330, 0.4), 0.4), (T(1500), horn(311, 0.4), 0.4),   # the bitter sensors SCREAM
 *[(T(1519 + k * 4), thunk(140 + k * 10, 0.2), 0.5) for k in range(8)], (T(1576), horn(392, 0.6), 0.5), (T(1585), horn(415, 0.6), 0.5),  # sugar cubes, louder
 (T(1617), whoosh(0.5), 0.4), *[(T(1626 + k * 4), ting(), 0.18) for k in range(9)], (T(1659), sigh(1.4), 0.6), (T(1665), snore(1.0), 0.15),  # salt slips in, hush
 (T(1723), whoosh(0.4), 0.4), (T(1770), pop(), 0.6), (T(1782), pop(), 0.6), (T(1801), squeak(), 0.4), (T(1826), sparkle(), 0.5), (T(1842), clap(1.0), 0.3),  # chocolate, caramel get heard
 (T(1858), whoosh(0.6), 0.5), (T(1861), crowd(1.4, 0.9), 0.6), (T(1866), horn(262, 0.7), 0.5),      # the loud guy
 *[(T(1872 + k * 4), click(), 0.8) for k in range(7)], (T(1905), crowd(2.0, 0.15), 0.3), (T(1930), clink(2400), 0.4),  # knob turned down
 (T(1967), whoosh(0.5), 0.4), (T(2010), pop(), 0.4), (T(2021), tick(), 0.9), (T(2034), shake_salt(0.3), 0.9), (T(2034), ting(), 0.3),  # one tiny pinch
 (T(2052), whoosh(0.3), 0.3), (T(2110), shush(0.8), 0.9),
 (T(2134), whoosh(0.5), 0.4), (T(2160), creak(0.6, 120), 0.3), (T(2172), wah(), 0.2),                 # untouched sugar bowl, cobweb
 (T(2198), whoosh(0.5), 0.4), (T(2244), whoosh(0.4), 0.5), (T(2252), thunk(110, 0.3), 0.7), (T(2252), sparkle(), 0.5), (T(2256), shake_salt(0.6), 0.6),  # five hands
 (T(2279), whoosh(0.4), 0.4), (T(2289), ding(1760), 0.7), (T(2310), typing(0.8), 0.4), (T(2350), sparkle(), 0.6), (T(2350), clap(1.2), 0.35),   # OUR salty coffee
]
for t0, sig, g in CUES: place(sfx, np.asarray(sig, np.float32), t0, g)
write('music.wav', music / max(1e-6, np.abs(music).max()) * 0.9)
write('sfx.wav', sfx / max(1e-6, np.abs(sfx).max()) * 0.9)
print('stems ok', round(DUR, 2), 's;', len(CUES), 'sfx cues ->', round(len(CUES) / DUR * 10, 1), 'per 10 s')
