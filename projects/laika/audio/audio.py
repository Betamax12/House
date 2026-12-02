"""Laika: synthesized music bed + SFX stems (music.wav, sfx.wav). Levels are set later by mix.py.
Cue times come from Claude/timeline.md (voice: work/voice_final.wav, 70.75 s)."""
import numpy as np, wave, sys
SR = 48000
DUR = 2123 / 30
N = int(DUR * SR)
rng = np.random.default_rng(1957)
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

# ================= MUSIC =================
music = np.zeros(N, np.float32)
WAIT, REVEAL, OUTRO = 43.40, 51.30, 61.70
# 1) playful Soviet oom-pah march, D minor: Dm Gm A7 Dm | Dm Bb Gm A
BPM = 128; beat = 60 / BPM
prog = [(50, [62, 65, 69]), (55, [62, 67, 70]), (57, [61, 64, 67]), (50, [62, 65, 69]), (50, [62, 65, 69]), (58, [62, 65, 70]), (55, [62, 67, 70]), (57, [61, 64, 69])]
def tuba(f, d):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * (k + 1) * t) / (k + 1) ** 1.6 for k in range(5))
    return lp_fast((s * np.minimum(1, t / 0.015) * np.exp(-t * 5)).astype(np.float32), 900)
def accordion(fs, d):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in fs:
        for det in (0.997, 1.003):
            ph = 2 * np.pi * f * det * t; s += np.sign(np.sin(ph)) * 0.25 + np.sin(ph) * 0.5
    a = np.minimum(1, t / 0.02) * np.clip((d - t) / 0.05, 0, 1)
    return lp_fast((s * a / len(fs)).astype(np.float32), 2400)
MEL = [69, 0, 67, 65, 64, 65, 67, 0, 69, 70, 69, 67, 65, 0, 64, 62]
bar = 0; tt = 0.0
while tt < WAIT:
    root, ch = prog[bar % 8]
    for b in range(4):
        tb = tt + b * beat
        if tb >= WAIT: break
        place(music, tuba(midi(root - 12 if b % 2 == 0 else root - 5), beat * 0.9), tb, 0.55)     # oom
        place(music, accordion([midi(m) for m in ch], beat * 0.4), tb + beat / 2, 0.16)            # pah
        place(music, drum('snare'), tb + beat / 2, 0.16 if b % 2 else 0.08)
        if b == 0: place(music, drum('kick'), tb, 0.4)
    if bar % 2 == 1 and tt > 7.4:                                                                    # whistle-ish melody every other bar
        for k in range(8):
            m = MEL[(bar * 4 + k) % 16]
            if m: place(music, pluck(midi(m + 12), beat * 0.45, 0.25), tt + k * beat / 2, 0.11)
    bar += 1; tt += beat * 4
i0 = int((WAIT - 0.05) * SR); music[i0:i0 + int(0.15 * SR)] *= np.linspace(1, 0, int(0.15 * SR)); music[i0 + int(0.15 * SR):] = 0
# 2) suspense pizzicato pulse "Wait..." -> reveal
tt = WAIT + 0.4; k = 0
while tt < REVEAL - 0.2:
    place(music, pluck(midi([50, 50, 53, 50, 49, 50, 56, 55][k % 8]), 0.3, 0.3), tt, 0.30); tt += 60 / 140; k += 1
# 3) reveal: low drone + slow heartbeat until the analogy
dn = int((OUTRO - REVEAL) * SR); td = np.arange(dn) / SR
drone = (np.sin(2 * np.pi * 36.7 * td) + 0.5 * np.sin(2 * np.pi * 55 * td) + 0.25 * np.sin(2 * np.pi * 73.4 * td)) * np.minimum(1, td / 1.0) * np.minimum(1, (OUTRO - REVEAL - td) / 0.6)
place(music, lp_fast(drone.astype(np.float32), 500), REVEAL, 0.22)
for hb in np.arange(REVEAL + 1.0, OUTRO - 0.5, 1.15): place(music, drum('kick'), hb, 0.22); place(music, drum('kick'), hb + 0.22, 0.13)
# 4) ending: gentle music box in D major
def mbox(f, d=1.6):
    n = int(d * SR); t = np.arange(n) / SR
    return (sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (3 + h * 2)) / h for h in (1, 2.76, 5.4)) * np.minimum(1, t / 0.002)).astype(np.float32)
TUNE = [74, 78, 81, 78, 76, 73, 74, 0, 71, 74, 78, 76, 74, 73, 74, 0]
for k, m in enumerate(TUNE):
    tk = OUTRO + 0.15 + k * 0.52
    if m and tk < DUR - 0.4: place(music, mbox(midi(m)), tk, 0.22); place(music, mbox(midi(m - 24), 2.0), tk, 0.08 if k % 4 == 0 else 0)
music[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))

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
CUES = [
 (0.00, roar(3.2), 1.0), (0.10, rumble(2.0), 0.8), (1.45, whoosh(0.7), 0.7),                  # ignition, follow the rocket
 *[(3.95 + k * 0.13, clack(), 0.8) for k in range(10)], (4.3, leaves(1.4), 0.6),                # printing press + paper flutter
 (6.33, thunk(55, 0.6), 1.0),                                                                    # "She isn't." hard cut
 (7.40, whoosh(0.5), 0.5), (7.75, whoosh(0.35), 0.4),                                            # pull back, toy rocket swoosh
 (9.55, whoosh(0.3), 0.6), (9.85, thunk(120, 0.25), 0.9), (10.2, ting(), 0.5),                   # whip to calendar, slap, candles
 (11.0, whoosh(0.5), 0.4), (11.5, leaves(0.7), 0.5),                                             # orbit, calendar pages
 (12.75, leaves(0.9), 0.7), (13.45, thunk(70, 0.35), 0.8),                                       # blueprints drop, engineer faints
 (14.15, whoosh(0.4), 0.4), (17.65, ting(), 0.35),                                               # push to engineer, "small one"
 (18.80, whoosh(0.35), 0.5), *[(18.95 + k * 0.22, thunk(300 + 40 * k, 0.15), 0.6) for k in range(4)], (19.0, hp_fast(noise(1.0), 3000) * 0.4, 0.5),  # hammering + weld crackle
 (20.2, thunk(65, 0.5), 0.9), (22.15, squeak(), 0.7), (22.55, squeak(), 0.5),                    # drum clunks in, squeaky toy
 (23.0, whoosh(0.6), 0.5), (24.35, whoosh(0.3), 0.7), (24.5, yip(), 0.7), (25.45, ting(), 0.45),  # dissolve, net scoop, yip, nametag
 (26.6, wind(2.2), 0.8), (28.6, whoosh(0.8), 0.5),                                               # blizzard, tilt to the stars
 (29.95, creak(0.6, 150), 0.7), (31.0, thunk(180, 0.2), 0.6), (31.45, thunk(170, 0.2), 0.5), (31.85, thunk(160, 0.2), 0.4), (32.2, yip(), 0.6),  # door, ball bounces, happy yip
 (33.05, leaves(0.6), 0.5), (34.0, whoosh(0.5), 0.35), (36.2, rumble(1.2) * 0.3, 0.6),           # blueprint, ball rolls to a stop
 (37.30, scrape(0.4), 0.8), (38.30, roar(2.5), 1.0), (38.35, whoosh(0.6), 0.7),                  # page rip (hard cut), LIFTOFF
 (39.20, whoosh(0.5), 0.5), (39.4, leaves(1.2), 0.7), (40.85, ting(), 0.45), (42.05, ting(), 0.45),  # papers fly, headlines
 (43.40, scratch(), 0.9),                                                                        # "Wait..." record scratch
 (44.0, whoosh(1.0), 0.6), (47.2, whoosh(0.6), 0.5), (47.6, clap(1.8), 0.6),                     # into orbit, congress hall applause
 (48.95, click(), 0.9), (50.2, click(), 0.8),                                                    # projector clicks
 (51.30, sting(), 1.0), (51.9, flash(), 0.8), (52.4, flash(), 0.7),                              # the reveal, camera flashes
 (53.5, whoosh(0.6), 0.6), (54.1, creak(1.2, 70), 0.7), (55.35, snap(), 0.6),                    # x-ray dive, fan sputters, thermometer pops
 (56.3, whoosh(0.6), 0.5), (56.6, leaves(1.8) * 0.5, 0.5),                                       # heat shimmer
 (58.65, roar(2.6), 1.0), (58.7, whoosh(0.8), 0.8),                                              # the car launches
 (61.7, whoosh(0.8), 0.5), *[(64.25 + k * 0.17, click(), 0.6) for k in range(12)], (66.3, ting(), 0.5),  # orbit, counter ticks to 2,570
 (66.6, whoosh(0.9), 0.6), (67.6, roar(2.2) * 0.4, 0.6), (69.4, sparkle(), 0.8),                 # fall, burn, shooting-star sparkle
]
for t0, sig, g in CUES: place(sfx, np.asarray(sig, np.float32), t0, g)
write('music.wav', music / max(1e-6, np.abs(music).max()) * 0.9)
write('sfx.wav', sfx / max(1e-6, np.abs(sfx).max()) * 0.9)
print('stems ok', round(DUR, 2), 's;', len(CUES), 'sfx cues ->', round(len(CUES) / DUR * 10, 1), 'per 10 s')
