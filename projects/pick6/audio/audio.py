"""Pick Six: synthesized music bed + SFX stems (music.wav, sfx.wav). Levels are set by mix.py. Cue times = story.js frames / 30 (voice: work/voice_tight.wav, 71.12 s)."""
import numpy as np, wave, sys
SR = 48000
DUR = 2150 / 30
N = int(DUR * SR)
rng = np.random.default_rng(2002)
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

# ================= NEW MUSIC for this video (race day bluegrass -> sneaky heist -> gallop fanfare -> party -> court drone -> music box) =================
T = lambda fr: fr / 30.0
music = np.zeros(N, np.float32)
YOUSEE, R4, FINAL, WINS, WAIT_, ONLY, GENIUS, COURT, VOLP = T(276), T(1006), T(1387), T(1517), T(1566), T(1606), T(1751), T(1916), T(2050)
def banjo(f, d=0.22): return pluck(f, d, 0.75)
def kick(): return drum('kick')
def snare(): return drum('snare')
def bugle(notes, t0, step, gain):
    for k, (m, l) in enumerate(notes): place(music, brass([midi(m)], step * l * 0.95), t0 + sum(x[1] for x in notes[:k]) * step, gain)
# 1) race-day bluegrass shuffle in D, 132 BPM, gallop kick pattern (0 -> "You see")
beat = 60 / 132; prog = [(50, [62, 66, 69]), (55, [67, 71, 74]), (57, [69, 73, 76]), (50, [62, 66, 69])]
ROLL = [0, 2, 1, 2, 0, 2, 1, 2]
tt = 0.0; bar = 0
while tt < YOUSEE - 0.2:
    root, ch = prog[bar % 4]
    for b in range(4):
        tb = tt + b * beat
        if tb >= YOUSEE - 0.2: break
        place(music, bass(midi(root - 12 + (7 if b % 2 else 0)), beat * 0.8), tb, 0.45)
        for e in range(2): place(music, banjo(midi(ch[ROLL[(b * 2 + e) % 8]] + 12)), tb + e * beat / 2, 0.11)
        place(music, kick(), tb, 0.22); place(music, kick(), tb + beat * 0.66, 0.12)   # da-da-dum gallop
        if b in (1, 3): place(music, snare(), tb, 0.07)
    bar += 1; tt += beat * 4
bugle([(62, 1), (66, 1), (69, 1), (74, 3)], 0.05, 0.16, 0.16)           # opening post-call fanfare (original)
i0 = int((YOUSEE - 0.25) * SR); music[i0:i0 + int(0.2 * SR)] *= np.linspace(1, 0, int(0.2 * SR)); music[i0 + int(0.2 * SR):] = 0
# 2) sneaky heist pizzicato in A minor, 100 BPM, walking bass ("You see" -> race 4 ends), speeds up after "They wait"
WALK = [45, 48, 50, 52, 53, 52, 50, 48]
PIZZ = [69, 0, 72, 0, 76, 74, 72, 0, 71, 0, 74, 0, 77, 76, 74, 0]
tt = YOUSEE + 0.1; k = 0
while tt < R4 - 0.15:
    bt = 60 / (100 if tt < T(701) else 116)
    place(music, bass(midi(WALK[k % 8] - 12), bt * 0.85), tt, 0.5)
    m = PIZZ[k % 16]
    if m: place(music, pluck(midi(m), 0.18, 0.3), tt, 0.12)
    if k % 2: place(music, clave(), tt + bt / 2, 0.035)
    if k % 4 == 0: place(music, kick(), tt, 0.12)
    tt += bt; k += 1
# 3) race 4 -> final race: tension pulse with clock ticks, stepping up
tt = R4; k = 0
while tt < FINAL - 0.1:
    place(music, pluck(midi([45, 45, 48, 45, 50, 45, 52, 51][k % 8]), 0.3, 0.25), tt, 0.2); place(music, clave(), tt + 0.22, 0.04)
    if k % 4 == 0: place(music, kick(), tt, 0.14)
    tt += 0.45 if tt < T(1282) else 0.36; k += 1
# 4) the final race: galloping drums crescendo, then the winner's fanfare on "wins"
tt = FINAL; k = 0
while tt < WINS:
    g = 0.12 + 0.2 * (tt - FINAL) / (WINS - FINAL)
    place(music, kick(), tt, g); place(music, kick(), tt + 0.11, g * 0.6); place(music, snare(), tt + 0.22, g * 0.4)
    if k % 2 == 0: place(music, bass(midi(38 + (k // 2) % 5), 0.3), tt, 0.35)
    tt += 0.33; k += 1
bugle([(67, 1), (71, 1), (74, 1), (79, 2), (74, 1), (79, 4)], WINS, 0.13, 0.22)
place(music, sting() * 0.5, WINS, 0.6)
music[int((WAIT_ - 0.05) * SR):int(ONLY * SR)] *= 0.0          # "Wait... nobody?": the music stops dead
# 5) "Only them!": party groove in G, 120 BPM, until "And now everyone..."
beat = 0.5; tt = ONLY; k = 0
while tt < GENIUS - 0.2:
    root = [43, 48, 50, 43][(k // 4) % 4]; place(music, bass(midi(root), 0.4), tt, 0.45); place(music, kick(), tt, 0.2)
    if k % 2: place(music, snare(), tt, 0.1)
    for e, m in enumerate((79, 83, 86)): place(music, pluck(midi(m + (root - 43)), 0.2, 0.6), tt + 0.25, 0.06)
    tt += beat; k += 1
# 6) the genius: wry bassoon-ish wobble in E minor, slowing to a sad slide on "gave up"
tt = GENIUS + 0.1; k = 0
WRY = [52, 55, 59, 58, 57, 55, 52, 50]
while tt < COURT - 0.2:
    place(music, brass([midi(WRY[k % 8] - 12)], 0.32) * 0.8, tt, 0.22); place(music, pluck(midi(40), 0.2, 0.2), tt, 0.15)
    tt += 0.4 if tt < T(1866) else 0.5; k += 1
place(music, wah(), T(1871), 0.35)
# 7) court: low drone in D minor
dn = int((VOLP - COURT) * SR); td = np.arange(dn) / SR
pad = sum(np.sin(2 * np.pi * midi(m) * td) for m in (38, 45, 50, 53)) * np.minimum(1, td / 1.0) * np.minimum(1, (VOLP - COURT - td) / 0.5)
place(music, lp_fast(pad.astype(np.float32), 520), COURT, 0.12)
# 8) Volponi: music-box take on the winner's fanfare, last note lands on "race"
TUNE = [(T(2058), 67), (T(2068), 71), (T(2078), 74), (T(2094), 79), (T(2104), 74), (T(2114), 79), (T(2124), 83)]
for tk, m in TUNE: place(music, mbox(midi(m), 2.0), tk, 0.22); place(music, mbox(midi(m - 24), 2.2), tk, 0.05)
music[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))

# ================= SFX =================
sfx = np.zeros(N, np.float32)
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
CUES = [
 (0.0, hooves(1.7), 0.9), (0.0, crowd(1.7, 0.9), 0.8), (1.45, whoosh(0.5), 0.5),                        # the race thunders past
 (1.8, ting(), 0.4), (1.85, kaching(), 0.8), *[(2.0 + k * 0.2, leaves(0.25), 0.6) for k in range(6)],  # money rains on Chris
 (3.3, whoosh(0.5), 0.5), (3.5, crowd(2.2, 0.2), 0.35), (4.9, ting(), 0.4),                        # OFFICIAL board, ticket up
 (5.8, snort(), 0.8), (6.3, whinny(), 0.5), (6.9, wah(), 0.5),                                          # the slow-looking horse
 (7.45, scratch(), 0.8), (7.5, thunk(70, 0.4), 0.7),                                                    # ruined everything
 (9.05, whoosh(0.6), 0.5), (10.0, beep(990), 0.3), (11.2, kaching(), 0.6),                             # OTB, slip printer
 (11.9, whoosh(0.6), 0.5), *[(T(362 + k * 8.3), ding(1320 + k * 110), 0.6) for k in range(6)],          # six ticks
 (14.0, whoosh(0.8), 0.5), (14.9, kaching(), 0.8), (15.0, ting(), 0.4),                                 # the pot
 (15.6, typing(2.3), 0.6), (18.0, whoosh(0.4), 0.4), (18.1, lp_fast(noise(1.2), 300) * 0.6, 0.5),         # typing, server hum
 (19.45, beep(660, 0.3), 0.6), (19.55, beep(660, 0.3), 0.6),                                            # the hole: warning blips
 (20.1, whoosh(0.5), 0.5), *[(T(615 + k * 12.5), leaves(0.2), 0.7) for k in range(6)], (22.7, snore(1.0), 0.25),  # slips pile up, clerk yawns
 (23.35, whoosh(0.4), 0.4), *[(T(701) + k * 0.5, tick(), 0.8) for k in range(5)], (25.4, ding(1050), 0.6), (25.4, crowd(0.9, 0.4), 0.3),  # clock, race 4 finished
 (25.9, whoosh(0.5), 0.4), *[(26.1 + k * 0.12, click(), 0.6) for k in range(7)],                        # Chris dials
 (27.4, ring_phone(0.9), 0.5), (27.85, click(), 0.8),                                                   # Derrick picks up
 (28.5, whoosh(0.4), 0.4), *[(T(fr), scribble(0.25), 0.8) for fr in (895, 913, 920, 926)],             # one pick per race
 (T(948), scribble(0.6), 0.8), (T(989), scribble(0.6), 0.8), (32.9, pop(), 0.4),                         # ALL, ALL
 (33.4, whoosh(0.5), 0.5), (33.5, hooves(1.4), 0.8), (33.5, crowd(1.4, 0.8), 0.6), (34.33, flash(), 0.8),  # race 4 ends
 (35.0, whoosh(0.4), 0.4), (35.2, typing(2.0), 0.6),                                                    # Chris logs in
 *[(T(1143) + k * 0.12, flip(), 0.6) for k in range(4)], (T(1170), ding(1760), 0.5),                    # losers -> winners
 (39.5, whoosh(0.5), 0.5), *[(T(fr), tick() * 2, 0.8) for fr in (1236, 1245, 1254, 1263)], (39.8, scribble(1.2), 0.5), (42.1, ting(), 0.5),  # chalk taps, A+
 (42.7, whoosh(0.6), 0.5), (42.8, crowd(3.4, 0.2), 0.35), *[(T(1300 + k * 11.7), ding(1320 + k * 90), 0.5) for k in range(6)],  # every horse ticked
 (T(1420), bell(1.0), 0.6), (T(1426), clang(), 0.9), (T(1426), hooves(1.6), 1.0), (T(1426), crowd(1.6, 1.0), 0.7),  # the gate bangs open
 (48.0, hooves(3.1), 0.9), (48.0, crowd(3.0, 0.9), 0.6), (T(1517), roar(1.6), 0.6), (T(1517), flash(), 0.8),        # Volponi wins
 (51.05, wah(), 0.6), (51.1, crowd(1.0, 0.1), 0.5), (51.6, scrape(0.3), 0.5), (51.8, scrape(0.3), 0.5),            # nobody picked him: groan, tickets torn
 (T(1566), scratch(), 1.0), (53.0, beep(1320, 0.25), 0.6),                                              # "Wait... nobody?" terminal: 1
 (53.5, pop(), 0.7), (53.55, clap(1.2), 0.5), (54.9, sparkle(), 0.6),                                    # only them!
 (T(1700), kaching(), 0.9), (T(1705), ting(), 0.5), *[(56.8 + k * 0.18, leaves(0.2), 0.6) for k in range(6)],  # three million
 (58.35, whoosh(0.5), 0.5), (58.4, crowd(2.0, 0.3), 0.4), *[(T(fr), flash(), 0.8) for fr in (1760, 1778, 1795, 1806)],  # reporters
 (60.5, whoosh(0.5), 0.4), (60.9, ting(), 0.3), (T(1880), thunk(90, 0.3), 0.6),                      # magnifier, ALL ALL
 (63.85, whoosh(0.7), 0.5), (64.0, rumble(1.5) * 0.3, 0.5),                                              # federal court
 (T(2006), whoosh(0.3), 0.4), (T(2023), thunk(80, 0.35), 1.0), (T(2026), thunk(55, 0.6), 1.0), (T(2026), snap(), 0.7),  # FORFEITED, gavel
 (68.3, crickets(3.4), 0.5), (T(2054), snort(), 0.5), (T(2096), whinny(0.8), 0.25), (T(2124), sparkle(), 0.35),       # dusk, Volponi
]
for t0, sig, g in CUES: place(sfx, np.asarray(sig, np.float32), t0, g)
write('music.wav', music / max(1e-6, np.abs(music).max()) * 0.9)
write('sfx.wav', sfx / max(1e-6, np.abs(sfx).max()) * 0.9)
print('stems ok', round(DUR, 2), 's;', len(CUES), 'sfx cues ->', round(len(CUES) / DUR * 10, 1), 'per 10 s')
