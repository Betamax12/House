"""Jason vs the Wendigo: original synthesized score + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times = story.py frames / 30 (voice: work/voice_tight.wav, 75.9 s).
Score (new for this video, backwoods horror): E-phrygian cello ostinato in 5/8 + a breathy 'ch-ah' noise pulse, frozen wind,
bone-rattle percussion for the Wendigo, an out-of-tune camp harmonica motif for the cabin, braams on the impacts,
a frost-glass shimmer for the split and a low brass stinger for the winner."""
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
OST = [40, 41, 40, 47, 41]          # E phrygian, 5/8
def ostinato(t0, t1, gain=1.0, bpm=150, oct_=0):
    b = 60 / bpm / 2; k = 0; t = t0
    while t < t1:
        place(mus, cello(OST[k % 5] + oct_, b * 0.95), t, 0.6 * gain)
        if k % 5 in (0, 3): place(mus, taiko(46 if k % 5 == 0 else 58), t, 0.45 * gain)
        if k % 5 == 2: place(mus, breath(0.12), t, 0.35 * gain)
        if k % 10 == 9: place(mus, bones(0.4), t, 0.25 * gain)
        t += b; k += 1
# hook (0-242): wind, ostinato in, braam on "gets eaten?"
place(mus, wind(T(243)), 0, 0.6); place(mus, drone([28, 29, 35], T(243), 380), 0, 0.5)
ostinato(T(2), T(205), 0.7)
place(mus, braam((28, 35, 40), 2.2), T(32), 0.6); place(mus, braam((29, 36, 41), 2.2), T(98), 0.55)
place(mus, rswell(1.2), T(214) - 1.2, 0.7); place(mus, braam((26, 33, 38), 2.6), T(214), 0.95)
# reels (243-354): ticking tension, swells into each landing
place(mus, drone([40, 41, 47], T(355) - T(243), 500), T(243), 0.55)
for c in (282, 342): place(mus, rswell(1.1), T(c) - 1.1, 0.55); place(mus, braam((28, 35, 40), 2.0), T(c), 0.75)
# VS stage (355-788): ostinato driving, brass for Jason, bones for the Wendigo
ostinato(T(355), T(788), 0.85, 156)
place(mus, lowbrass([40, 47, 52], 2.0), T(370), 0.6); place(mus, braam((28, 35, 40), 2.4), T(422), 0.8)
place(mus, lowbrass([40, 47], 1.4), T(565), 0.5)
for k in range(6): place(mus, bones(0.6), T(607) + k * 0.6, 0.4)
place(mus, cluster([64, 65, 70, 71], T(789) - T(710), 2600), T(710), 0.35); place(mus, riser(T(789) - T(720), 90, 2400), T(720), 0.3)
# cabin, 2:13 (789-998): near silence, wind, harmonica motif, the mom-voice whisper
place(mus, wind(T(1000) - T(789), 200, 1200), T(789), 0.7)
place(mus, drone([33, 34, 40], T(1000) - T(789), 300, 0.12), T(789), 0.45)
for k, ch in enumerate([(64, 67, 71), (65, 69, 72), (64, 67, 70), (63, 67, 70)]): place(mus, harmonica(ch, 1.4), T(840) + k * 1.3, 0.35)
place(mus, whisper(T(999) - T(921)), T(921), 0.45); place(mus, cluster([57, 58, 63], T(1014) - T(957), 2600), T(957), 0.35)
place(mus, rswell(1.0), T(1014) - 1.0, 0.7)
# the fight (1014-1636): ostinato at full tilt, braams on every hit
place(mus, braam((26, 33, 38), 2.4), T(1014), 0.9)
ostinato(T(1044), T(1637), 1.0, 164)
place(mus, drone([40, 46], T(1637) - T(1044), 600, 0.2), T(1044), 0.4)
for c in (1136, 1241, 1448, 1552, 1611): place(mus, braam((26, 32, 38), 2.0), T(c), 0.8)
# silence (1637-1716): everything drops out; wind only, heartbeat on the footsteps
place(mus, wind(T(1760) - T(1637), 150, 900), T(1637), 0.6)
for k in range(5): place(mus, heart(), T(1687) + k * 0.8, 0.45)
place(mus, lowbrass([40, 47, 52], 2.0), T(1759), 0.7)
# the end (1795-2086): cluster climb, the split, frost shimmer, the turn
place(mus, cluster([52, 53, 58, 59, 64], T(1889) - T(1795), 3000), T(1795), 0.5); place(mus, rswell(1.2), T(1889) - 1.2, 0.8)
place(mus, braam((22, 29, 34), 3.2), T(1909), 1.0)
place(mus, frostglass(3.0), T(1949), 0.55); place(mus, frostglass(2.5), T(1990), 0.4)
place(mus, drone([28, 35], T(2087) - T(1909), 300, 0.08), T(1909), 0.5)
place(mus, braam((28, 35, 40), 2.0), T(2057), 0.7)
# winner + bad news + spin again
place(mus, lowbrass([40, 47, 52, 55], 2.6), T(2092), 0.8)
ostinato(T(2167), T(2280), 0.8, 170)
place(mus, rswell(1.0), T(2197) - 1.0, 0.6); place(mus, braam((26, 33, 38), 2.2), T(2197), 0.85)

# ---------------- SFX ----------------
def wheel_ticks(t0, t1, n0=26, n1=3):
    t = t0
    while t < t1:
        place(sfx, tick(), t, 0.55); u = (t - t0) / (t1 - t0); t += 1 / (n0 * (1 - u) + n1 * u)
def growl(d=1.0, f0=70):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.15 * np.sin(2 * np.pi * 3 * t))
    s = 2 * ((np.cumsum(f) / SR) % 1) - 1
    return np.tanh(3 * (filt(s.astype(np.float32), 60, 900) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 9 * t))) + filt(noise(d), 300, 2000) * 0.3) * env(n, 0.05, d * 0.3)).astype(np.float32)
def roar(d=1.2, f0=260):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.3 * np.minimum(1, t / 0.2)) * (1 + 0.04 * np.sin(2 * np.pi * 8 * t))
    s = 2 * ((np.cumsum(f) / SR) % 1) - 1
    s = filt(s.astype(np.float32), 300, 2600) * 0.7 + filt(noise(d), 800, 6000) * 0.5
    return np.tanh(2.5 * s * env(n, 0.03, d * 0.4).astype(np.float32)).astype(np.float32)
def shatter():
    s = np.zeros(int(1.4 * SR), np.float32)
    for k in range(18): place(s, filt(noise(0.05), 2500, 9000) * np.hanning(int(0.05 * SR)).astype(np.float32) * (1 - k / 20), k * 0.045 + rng.uniform(0, 0.03), 1.0)
    for k in range(6): place(s, glock(98 + k, 0.3), k * 0.07, 0.3)
    return s + hit(40)[: len(s)] * 0.6
def chomp():
    n = int(0.35 * SR); t = np.arange(n) / SR
    return (filt(noise(0.35), 200, 3000) * np.exp(-t * 18) + np.sin(2 * np.pi * (90 + 200 * np.exp(-t * 30)) * t) * np.exp(-t * 14)).astype(np.float32)
def woodbreak():
    s = np.zeros(int(1.2 * SR), np.float32)
    for k in range(10): place(s, filt(noise(0.08), 150, 2500) * np.hanning(int(0.08 * SR)).astype(np.float32), k * 0.06 + rng.uniform(0, 0.03), 1 - k / 12)
    return s + hit(32)[: len(s)] * 0.9
def tear(d=1.1):
    n = int(d * SR); t = np.arange(n) / SR
    return (filt(noise(d), 150, 4000) * (0.4 + 0.6 * np.abs(np.sin(t * 90))) * env(n, 0.02, d * 0.3)).astype(np.float32)
def fire(d):
    n = int(d * SR); s = filt(noise(d), 200, 3000) * 0.3
    for k in range(int(d * 14)): place(s, filt(noise(0.01), 2000, 8000) * 2, rng.uniform(0, d - 0.02), rng.uniform(0.3, 1))
    return (s * np.minimum(1, np.arange(n) / SR / 0.05)).astype(np.float32)
for k in range(3): place(sfx, step(1.2), T(8) + k * 0.5, 0.4)
place(sfx, whoosh(0.4, 200, 4000), T(32), 0.6); place(sfx, growl(1.2), T(61), 0.7)
for c in (98, 110): place(sfx, chomp(), T(c), 0.6)
place(sfx, roar(0.9), T(205), 0.8); place(sfx, chomp(), T(214), 0.9)
wheel_ticks(T(234), T(282)); wheel_ticks(T(268), T(342), 22, 3)
place(sfx, glock(85, 1.0), T(282), 0.5); place(sfx, glock(84, 1.0), T(342), 0.5)
for c in (243, 293, 355, 396, 418, 456, 607): place(sfx, whoosh(0.35, 300, 5000), T(c - 3), 0.45)
place(sfx, whoosh(0.6, 150, 2500), T(452), 0.7); place(sfx, hit(36), T(466), 0.6)
place(sfx, whoosh(0.4, 300, 4000), T(474), 0.6); place(sfx, metal(0.3), T(478), 0.5)
place(sfx, whoosh(0.6, 150, 2500), T(603), 0.7); place(sfx, hit(34), T(618), 0.6); place(sfx, bones(0.6), T(640), 0.6)
place(sfx, growl(1.4, 60), T(745), 0.8)
for k in range(13): place(sfx, tick(), T(795) + k * 1.0, 0.3)
place(sfx, creak(0.7, 240), T(889), 0.4)
for k in range(4): place(sfx, step(0.7), T(895) + k * 0.25, 0.3)
place(sfx, woodbreak(), T(1014), 1.0); place(sfx, hit(30), T(1020), 0.7)
for k in range(5): place(sfx, step(1.3), T(1016) + k * 0.33, 0.55)
place(sfx, whoosh(0.4, 300, 4000), T(1051), 0.6); place(sfx, metal(0.3), T(1053), 0.4)
for k in range(5): place(sfx, step(1.2), T(1078) + k * 0.15 * 2.4, 0.5)
place(sfx, shatter(), T(1136), 1.0); place(sfx, roar(1.0), T(1140), 0.8)
for k in range(12): place(sfx, paw(), T(1165) + k * 0.17, 0.45)
place(sfx, creak(0.6, 300), T(1204), 0.4)
place(sfx, whoosh(0.5, 150, 3000), T(1232), 0.8); place(sfx, hit(32), T(1241), 1.0)
place(sfx, chomp(), T(1261), 1.0); place(sfx, tear(0.6), T(1276), 0.6); place(sfx, growl(2.0, 75), T(1294), 0.7)
place(sfx, growl(1.6, 70), T(1330), 0.5)
place(sfx, bones(0.4), T(1396), 0.6); place(sfx, whoosh(0.4, 200, 3500), T(1410), 0.6)
for k in range(6): place(sfx, step(1.2), T(1404) + k * 0.18, 0.5)
place(sfx, whoosh(0.4, 150, 3000), T(1440), 0.8); place(sfx, hit(30), T(1448), 1.0); place(sfx, woodbreak(), T(1448), 0.6)
place(sfx, fire(3.0), T(1448), 0.7); place(sfx, roar(1.3, 300), T(1509), 0.9)
place(sfx, tear(0.8), T(1552), 0.8); place(sfx, rip(0.35), T(1577), 0.8); place(sfx, roar(0.9, 240), T(1586), 0.7)
place(sfx, whoosh(0.6, 150, 2500), T(1600), 0.9); place(sfx, woodbreak(), T(1611), 1.0); place(sfx, hit(28), T(1630), 0.8)
place(sfx, growl(1.5, 55), T(1640), 0.4)
for k in range(6): place(sfx, step(1.4), T(1687) + k * 0.55, 0.7)
for k in range(4): place(sfx, step(1.3), T(1717) + k * 0.4, 0.6)
place(sfx, creak(0.5, 400), T(1717), 0.4); place(sfx, click(), T(1772), 0.6)
place(sfx, roar(1.6, 220), T(1832), 1.0)
place(sfx, whoosh(0.3, 300, 5000), T(1876), 0.6); place(sfx, whoosh(0.35, 400, 8000), T(1886), 1.0); place(sfx, metal(0.4), T(1890), 0.7)
place(sfx, tear(1.2), T(1909), 1.0); place(sfx, hit(26), T(1934), 1.0); place(sfx, bones(0.5), T(1934), 0.7); place(sfx, hit(34), T(1946), 0.7); place(sfx, creak(0.4, 180), T(1946), 0.4); place(sfx, hit(30), T(1956), 0.9); place(sfx, bones(0.5), T(1956), 0.6)
place(sfx, whoosh(0.5, 100, 1500), T(1870), 0.5); place(sfx, roar(1.0, 300), T(1868), 0.7)
for k in range(30): place(sfx, rustle(0.25), T(1949) + k * 0.12, 0.35)
place(sfx, frostglass(1.5), T(1980), 0.5)
place(sfx, creak(0.4, 260), T(2057), 0.4)
for k in range(9): place(sfx, step(1.0), T(2100) + k * 0.24 * 2.8, 0.5)
place(sfx, sting(), T(2197), 0.6); place(sfx, metal(0.3), T(2199), 0.4)
wheel_ticks(T(2239), T(2280), 26, 20)
def save(p, x):
    x = np.clip(x / max(1e-6, np.abs(x).max()) * 0.9, -1, 1)
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
save('audio/music.wav', mus); save('audio/sfx.wav', sfx); print('music + sfx', DUR, 's')
