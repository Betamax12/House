"""Jason vs SCP-096: original synthesized score + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times = story.py frames / 30 (voice: work/voice_tight.wav, 90.55 s; video 2776 frames).
Score (new for this video, shower-block industrial horror): D-locrian 7/8 pulse of detuned bass + metal-pipe clanks,
fluorescent-tube buzz, dripping-water pings, a warped camp music box for Crystal Lake, choir swells for 096's scream,
braams on every hit, and a hollow low-brass stinger for the winner."""
import numpy as np, wave
exec(open(__file__.replace('audio.py', '_base.py')).read())
mus = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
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
place(mus, wind(T(167), 300, 1400), 0, 0.5); place(mus, drone([26, 27, 33], T(167), 380), 0, 0.5)
pulse(T(2), T(140), 0.7); place(mus, braam((26, 33, 38), 2.2), T(26), 0.6)
place(mus, rswell(1.2), T(143) - 1.2, 0.7); place(mus, braam((24, 31, 36), 2.6), T(143), 0.95)
place(mus, choir([62, 63, 68], 0.8), T(146), 0.5)
# reels (167-280)
place(mus, drone([38, 39, 45], T(281) - T(167), 500), T(167), 0.55)
for c in (210, 268): place(mus, rswell(1.0), T(c) - 1.0, 0.55); place(mus, braam((26, 33, 38), 2.0), T(c), 0.75)
# VS stage (281-414)
pulse(T(281), T(414), 0.85, 156)
place(mus, lowbrass([38, 45, 50], 1.6), T(286), 0.6); place(mus, braam((26, 33, 38), 2.0), T(323), 0.8)
place(mus, choir([62, 63, 69], 1.6), T(370), 0.55)
# camp (415-697): lullaby, wind, drips, slow pulse under the walk
place(mus, wind(T(698) - T(415), 200, 1200), T(415), 0.65); place(mus, drone([31, 32, 38], T(698) - T(415), 300, 0.12), T(415), 0.45)
lullaby(T(420), T(690), 0.35)
for k in range(8): place(mus, heart(), T(498) + k * 1.0, 0.3)
# shower block, the phone (698-996)
place(mus, buzz(T(997) - T(698)), T(698), 0.5); drips(T(698), T(997))
place(mus, cluster([62, 63, 68], T(884) - T(791), 2600), T(791), 0.3); place(mus, rswell(0.8), T(884) - 0.8, 0.6)
place(mus, braam((24, 31, 36), 2.4), T(884), 0.85)
place(mus, choir([60, 61, 66, 67], T(997) - T(916)), T(916), 0.45)
# the fight (997-1911): pulse at full tilt, braams on every hit
place(mus, braam((26, 33, 38), 2.2), T(1009), 0.9)
pulse(T(1047), T(1911), 1.0, 168)
place(mus, buzz(T(1911) - T(997), 110), T(997), 0.25)
for c in (1122, 1219, 1395, 1517, 1622, 1654, 1677, 1784, 1893): place(mus, braam((24, 31, 36), 1.8), T(c), 0.8)
# the jaw + the mask (1912-2245): cluster climb, then everything stops when the mask goes on
place(mus, cluster([50, 51, 56, 57, 62], T(2208) - T(1912), 3000), T(1912), 0.5); place(mus, riser(T(2208) - T(2100), 90, 2600), T(2100), 0.35)
place(mus, choir([62, 63, 68, 69], T(2208) - T(1934)), T(1934), 0.4)
# quiet (2208-2446): drips and buzz only
place(mus, buzz(T(2447) - T(2208)), T(2208), 0.5); drips(T(2208), T(2447), 1.6, 0.45)
place(mus, ghostbox(74, 2.0), T(2362), 0.4)
# the swing, the winner, the ending
place(mus, rswell(1.0), T(2462) - 1.0, 0.8); place(mus, braam((22, 29, 34), 3.0), T(2462), 1.0)
place(mus, lowbrass([38, 45, 50, 53], 2.6), T(2486), 0.8)
lullaby(T(2535), T(2700), 0.3); place(mus, drone([26, 33], T(2776) - T(2535), 300, 0.08), T(2535), 0.45)
place(mus, rswell(1.0), T(2690) - 1.0, 0.6); place(mus, braam((26, 33, 38), 2.2), T(2690), 0.8)
pulse(T(2731), T(2776), 0.8, 170)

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
for k in range(6): place(sfx, step(1.2), T(4) + k * 0.45, 0.4)
for k in range(30): place(sfx, filt(noise(0.05), 2000, 7000) * 0.3, T(2) + k * 0.06, 0.25)   # blade scraping gravel
for k in range(5): place(sfx, step(0.8), T(56) + k * 0.12, 0.45)
place(sfx, click(), T(95), 0.5); place(sfx, scream(1.0), T(146), 0.8)
wheel_ticks(T(172), T(210)); wheel_ticks(T(226), T(268), 22, 3)
place(sfx, glock(85, 1.0), T(210), 0.5); place(sfx, glock(84, 1.0), T(268), 0.5)
for c in (167, 222, 281, 321, 350): place(sfx, whoosh(0.35, 300, 5000), T(c - 3), 0.45)
place(sfx, whoosh(0.6, 150, 2500), T(284), 0.7); place(sfx, hit(36), T(296), 0.6); place(sfx, metal(0.3), T(302), 0.5)
place(sfx, whoosh(0.6, 150, 2500), T(352), 0.7); place(sfx, hit(34), T(366), 0.6); place(sfx, scream(1.3, 560), T(370), 0.8)
for k in range(9): place(sfx, step(1.0), T(462) + k * 0.6, 0.35)
for k in range(10): place(sfx, step(1.1), T(498) + k * 0.55, 0.45)
for k in range(40): place(sfx, filt(noise(0.04), 2500, 8000) * 0.4, T(566) + k * 0.05, 0.3)
place(sfx, creak(1.0, 220), T(620), 0.6)
for k in range(7): place(sfx, step(1.0), T(656) + k * 0.55, 0.4)
for k in range(6): place(sfx, step(0.7), T(698) + k * 0.12, 0.45)
place(sfx, click(), T(749), 0.6); place(sfx, click(), T(761), 0.4); place(sfx, sting(), T(842), 0.4)
place(sfx, scream(2.4, 480), T(958), 0.7)
place(sfx, hit(30), T(1008), 1.0); place(sfx, rubble(), T(1009), 0.7)
for k in range(5): place(sfx, step(1.3), T(1018) + k * 0.3, 0.55)
place(sfx, whoosh(0.4, 300, 4000), T(1064), 0.6); place(sfx, metal(0.3), T(1066), 0.4)
place(sfx, rubble(), T(1122), 1.0); place(sfx, scream(1.8, 540), T(1136), 0.85); place(sfx, scream(1.2, 600), T(1170), 0.7)
for k in range(10): place(sfx, step(1.5), T(1198) + k * 0.12, 0.55)
place(sfx, hit(28), T(1219), 1.0); place(sfx, whoosh(0.5, 150, 3000), T(1216), 0.7); place(sfx, hit(22), T(1231), 0.8)
place(sfx, creak(0.6, 180), T(1284), 0.5)
for k in range(6): place(sfx, step(1.3), T(1326) + k * 0.3, 0.5)
place(sfx, whoosh(0.4, 200, 3500), T(1387), 0.7); place(sfx, squelch(0.5), T(1395), 1.0); place(sfx, scream(2.0, 620), T(1397), 0.9)
place(sfx, squelch(0.4), T(1450), 0.8); place(sfx, spray(1.2), T(1452), 0.5)
place(sfx, scream(1.2, 640), T(1517), 1.0)
place(sfx, whoosh(0.4, 150, 3000), T(1557), 0.8); place(sfx, hit(34), T(1561), 0.7)
for c in (1616, 1646, 1670): place(sfx, whoosh(0.4, 120, 2500), T(c), 0.8)
for c in (1622, 1654, 1677): place(sfx, clang(), T(c), 1.0); place(sfx, hit(30), T(c), 0.9); place(sfx, squelch(0.3), T(c + 1), 0.5)
place(sfx, whoosh(0.5, 150, 2500), T(1688), 0.8); place(sfx, hit(32), T(1698), 1.0)
place(sfx, metal(0.5), T(1709), 0.6); place(sfx, clang(), T(1724), 0.8); place(sfx, spray(T(1911) - T(1726)), T(1726), 0.5)
for k in range(8): place(sfx, step(1.5), T(1758) + k * 0.1, 0.5)
place(sfx, whoosh(0.35, 400, 8000), T(1781), 1.0); place(sfx, pipehit(), T(1784), 1.0); place(sfx, squelch(0.3), T(1785), 0.7)
for k in range(6): place(sfx, breath(0.3), T(1830) + k * 0.6, 0.3)
place(sfx, hit(30), T(1893), 0.9); place(sfx, metal(0.4), T(1895), 0.6)
place(sfx, scream(2.4, 460), T(1934), 0.8); place(sfx, creak(0.8, 140), T(1958), 0.5)
place(sfx, whoosh(0.3, 300, 3000), T(2152), 0.5); place(sfx, click(), T(2158), 0.6)
place(sfx, whoosh(0.3, 300, 3000), T(2196), 0.5); place(sfx, click(), T(2208), 0.8)
place(sfx, sting(), T(2362), 0.4)
for k in range(5): place(sfx, step(1.0), T(2396) + k * 0.35, 0.45)
place(sfx, metal(0.3), T(2422), 0.6)
place(sfx, whoosh(0.35, 400, 8000), T(2458), 1.0); place(sfx, squelch(0.6), T(2462), 1.0); place(sfx, spray(0.8), T(2462), 0.6); place(sfx, hit(26), T(2478), 0.9)
for k in range(6): place(sfx, step(1.0), T(2537) + k * 0.38, 0.45)
place(sfx, click(), T(2578), 0.5)
wheel_ticks(T(2731), T(2776), 26, 20)
def save(p, x):
    x = np.clip(x / max(1e-6, np.abs(x).max()) * 0.9, -1, 1)
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
save('audio/music.wav', mus); save('audio/sfx.wav', sfx); print('music + sfx', DUR, 's')
