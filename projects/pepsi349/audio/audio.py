"""Pepsi 349: synthesized music bed + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times come from Claude/timeline.md (voice: work/voice_x1.1.wav, 73.93 s)."""
import numpy as np, wave, sys
SR = 48000
DUR = 2218 / 30
N = int(DUR * SR)
rng = np.random.default_rng(349)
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

# ================= MUSIC (new for this video) =================
music = np.zeros(N, np.float32)
WAIT, REVEAL, DARK, OUTRO = 40.10, 41.67, 62.03, 68.87
# 1) sunny Manila street cha-cha in G: G Em C D, plucked bandurria, bass, guiro, claves, 112 BPM
BPM = 112; beat = 60 / BPM
prog = [(43, [67, 71, 74]), (40, [64, 67, 71]), (36, [60, 64, 67]), (38, [62, 66, 69])]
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
MEL = [74, 76, 74, 71, 0, 67, 69, 71, 72, 71, 69, 67, 0, 69, 66, 62]
CLAVE = [0, 1.5, 3, 5, 6]        # 3-2 son clave over two bars, in beats
bar = 0; tt = 0.0
while tt < WAIT:
    root, ch = prog[bar % 4]
    for b in range(4):
        tb = tt + b * beat
        if tb >= WAIT: break
        place(music, bass(midi(root), beat * 0.9), tb, 0.5 if b in (0, 2) else 0)
        if b == 3: place(music, bass(midi(root + 7), beat * 0.4), tb + beat / 2, 0.35)
        for h in (0.5,): place(music, pluck(midi(ch[b % 3]), beat * 0.4, 0.4), tb + beat * h, 0.13)   # off-beat strum
        place(music, guiro(), tb, 0.10 if b % 2 else 0.05)
        if b == 0: place(music, drum('kick'), tb, 0.3)
        if b == 2: place(music, drum('snare'), tb, 0.08)
    for c in CLAVE:
        if bar % 2 == c // 4 and tt + (c % 4) * beat < WAIT: place(music, clave(), tt + (c % 4) * beat, 0.08)
    if tt > 1.4:
        for k in range(8):
            m = MEL[(bar * 8 + k) % 16]
            if m and tt + k * beat / 2 < WAIT: place(music, pluck(midi(m + 12), beat * 0.45, 0.55), tt + k * beat / 2, 0.10)
    bar += 1; tt += beat * 4
i0 = int((WAIT - 0.05) * SR); music[i0:i0 + int(0.12 * SR)] *= np.linspace(1, 0, int(0.12 * SR)); music[i0 + int(0.12 * SR):] = 0
# 2) "Wait... how many winners?": thin ticking pulse
tt = WAIT + 0.3
while tt < REVEAL - 0.1: place(music, pluck(midi(55), 0.25, 0.2), tt, 0.22); place(music, clave(), tt + 0.27, 0.05); tt += 0.27 * 2
# 3) reveal -> lawsuit: minor drone + low pulse (E minor), rises a little at "The rest march"
dn = int((DARK - REVEAL) * SR); td = np.arange(dn) / SR
drone = (np.sin(2 * np.pi * 41.2 * td) + 0.5 * np.sin(2 * np.pi * 61.7 * td) + 0.3 * np.sin(2 * np.pi * 82.4 * td) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.2 * td)))
drone *= np.minimum(1, td / 0.8) * np.minimum(1, (DARK - REVEAL - td) / 0.4)
place(music, lp_fast(drone.astype(np.float32), 450), REVEAL, 0.24)
PULSE = [52, 52, 55, 52, 54, 52, 50, 47]
k = 0; tt = REVEAL + 0.6
while tt < DARK - 0.3:
    place(music, pluck(midi(PULSE[k % 8]), 0.4, 0.25), tt, 0.18 if tt < 60.7 else 0.26); tt += 0.5 if tt < 60.7 else 0.34; k += 1
# 4) the dark part: slow low strings, almost nothing
dn = int((OUTRO - DARK) * SR); td = np.arange(dn) / SR
pad = sum(np.sin(2 * np.pi * midi(m) * td) for m in (40, 47, 52)) * np.minimum(1, td / 1.5) * np.minimum(1, (OUTRO - DARK - td) / 0.6)
place(music, lp_fast(pad.astype(np.float32), 600), DARK, 0.16)
# 5) ending: music box in E minor -> G, last three notes land on "Three. Four. Nine."
def mbox(f, d=1.6):
    n = int(d * SR); t = np.arange(n) / SR
    return (sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (3 + h * 2)) / h for h in (1, 2.76, 5.4)) * np.minimum(1, t / 0.002)).astype(np.float32)
TUNE = [(69.0, 76), (69.5, 79), (70.0, 83), (70.5, 81), (71.0, 79), (71.5, 78)]
for tk, m in TUNE: place(music, mbox(midi(m)), tk, 0.2); place(music, mbox(midi(m - 24), 2.0), tk, 0.06)
for tk, m in ((72.05, 71), (72.53, 74), (73.32, 79)): place(music, mbox(midi(m), 2.2), tk, 0.24)
music[-int(0.25 * SR):] *= np.linspace(1, 0, int(0.25 * SR))

# ================= SFX =================
sfx = np.zeros(N, np.float32)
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
CUES = [
 (0.05, pop(), 1.0), (0.1, fizz(1.2), 0.6), (0.3, whoosh(0.5), 0.6), (0.95, ting(), 0.35),          # cap pops off, flies past the lens
 (1.5, whoosh(0.6), 0.6), (1.9, crowd(1.6, 0.4), 0.5), (2.4, horn(392), 0.35),                       # pull back to the queue, jeepney
 (3.0, whoosh(0.6), 0.5), (3.6, leaves(0.8), 0.6),                                                    # boardroom, banner stretch
 *[(4.7 + k * 0.21, leaves(0.18), 0.8) for k in range(5)], (6.1, leaves(1.2), 0.7), (5.9, ting(), 0.3),  # 5 calendar pages, bills fly
 (7.1, rumble(2.2), 1.0), (7.3, horn(196, 0.6), 0.5), (8.4, rumble(1.2) * 0.4, 0.6),                  # red truck rolls past, tiny blue one
 (9.6, whoosh(0.3), 0.5), (10.15, hp_fast(noise(0.5), 600) * np.hanning(int(0.5 * SR)).astype(np.float32), 0.5),  # Rosa blows the dust
 (11.27, whoosh(0.6), 0.5), *STAMP(11.5, 13.3), (11.6, hp_fast(noise(1.6), 3000) * 0.25, 0.4),       # factory press + steam
 (13.36, whoosh(0.5), 0.5), *[(14.2 + k * 0.12, flip(), 0.6) for k in range(4)],                     # studio, flip board
 (15.43, whoosh(0.5), 0.5), (16.4, ting(), 0.35), (17.3, sparkle(), 0.5),                            # cap vs TV, million-peso poster
 (18.13, whoosh(0.5), 0.5), *[(18.45 + k * 0.2, clink(2200 + 60 * k), 0.6) for k in range(10)],      # 10 coin jars
 (20.5, whoosh(0.8), 0.5), *[(20.7 + k * 0.17, pop(), 0.6) for k in range(9)], (21.0, crowd(1.4, 0.6), 0.5),  # caps pop everywhere
 (22.7, splash(0.6), 0.5), (23.8, water(1.0) * 0.4, 0.5),                                            # gutter fishing
 (24.4, leaves(1.0), 0.6), (25.5, sparkle(), 0.6),                                                   # trash "jewelry"
 (26.7, whoosh(0.8), 0.6), (27.5, ting(), 0.4),                                                      # sales arrow shoots up
 (29.35, thunk(110, 0.35), 0.9), (29.4, leaves(0.6), 0.5),                                           # EXTENDED stamp
 (30.17, whoosh(0.6), 0.5), (30.4, crowd(3.2, 0.2), 0.35),                                           # crowd round the TV
 (31.9, scrape(0.35), 0.6),                                                                          # envelope rip
 (33.6, flip(), 0.9), (33.62, thunk(70, 0.3), 0.6), (34.35, flip(), 0.9), (34.37, thunk(70, 0.3), 0.6), (35.2, flip(), 1.0), (35.22, thunk(60, 0.4), 0.8),  # 3 . 4 . 9
 (35.85, crowd(1.8, 1.0), 0.9), (36.9, crowd(1.6, 1.0), 0.7), (37.6, crowd(1.4, 0.9), 0.7), (38.7, crowd(1.4, 0.9), 0.8), (38.7, whoosh(0.9), 0.5),  # street, next, city
 (40.08, scratch(), 0.9), (40.6, ring_phone(), 0.4),                                                 # "Wait..." scratch, the exec's phone
 (41.67, sting(), 0.9), *[(41.8 + k * 0.06, clink(rng.uniform(1600, 2600)), 0.35) for k in range(25)],  # 800,000: caps pour
 *STAMP(43.4, 45.3, 0.35),                                                                           # 349 stamped again and again
 (45.37, whoosh(0.8), 0.5),                                                                          # pallets
 (47.03, whoosh(0.5), 0.5), (48.0, flash(), 0.6), (48.7, flash(), 0.6),                              # security code press call
 (50.17, thunk(60, 0.5), 0.9),                                                                       # "Not a winner."
 (51.03, whoosh(0.5), 0.5), (53.13, ting(), 0.25),                                                   # magnifier, tiny "void"
 (54.6, whoosh(0.5), 0.4), (55.6, scrape(0.6), 0.4), (57.3, wah(), 0.6),                             # 500 pesos slides over, droops
 (58.07, crowd(2.6, 0.1), 0.45),                                                                     # the claims queue
 *[(60.8 + k * 0.34, thunk(90, 0.25), 0.55) for k in range(4)], (60.8, crowd(1.2, 0.7), 0.5),         # march stomps + chants
 (62.03, whoosh(0.6), 0.5), (62.2, crackle(2.4), 0.8),                                               # trucks burn
 (64.53, whoosh(0.7), 0.4), *[(65.0 + k * 0.25, leaves(0.18), 0.6) for k in range(3)],               # 14 years flip past
 (66.0, rumble(1.5) * 0.25, 0.5),                                                                    # tense court
 (68.3, thunk(55, 0.6), 1.0), (68.32, snap(), 0.7), (68.3, rumble(1.0), 0.7),                        # gavel slam
 (69.5, creak(1.0, 90), 0.5),                                                                        # drawer opens
 (71.5, sparkle(), 0.35),                                                                            # cap glints
]
for t0, sig, g in CUES: place(sfx, np.asarray(sig, np.float32), t0, g)
write('music.wav', music / max(1e-6, np.abs(music).max()) * 0.9)
write('sfx.wav', sfx / max(1e-6, np.abs(sfx).max()) * 0.9)
print('stems ok', round(DUR, 2), 's;', len(CUES), 'sfx cues ->', round(len(CUES) / DUR * 10, 1), 'per 10 s')
