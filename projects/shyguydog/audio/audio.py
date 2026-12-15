"""SCP-096 vs Smile Dog: original synthesized score + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times = story.py frames / 30 (voice: work/voice_tight.wav, 84.8 s).
Score (new for this video, horror): detuned D drones + a crooked music-box lullaby (tritone, flat 2nd) under the reels, braams + reversed swells on the reveals ->
whispers, heartbeat and trembling string clusters for the rules -> near-silent 3:33 -> irregular 7/8 toms + spiccato tritone ostinato for the fight ->
blackout hum + glass tones -> dark flat-2nd choir for the 'winner' -> the lullaby slowing and detuning to the end."""
import numpy as np, wave
exec(open(__file__.replace('audio.py', '_base.py')).read())
mus = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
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
def lullaby(t0, notes, step, gain, oct_=0, warp=0.03):
    for k, m in enumerate(notes):
        if m: place(mus, ghostbox(m + oct_, step * 3, warp), t0 + k * step, gain)
LUL = [74, 77, 76, 70, None, 74, 77, 80, 79, None, 74, 73, 74, None]   # D minor with the tritone (G#) and a flat 2nd
def horror_perc(t0, t1, gain=1.0, bpm=138):
    """Irregular toms in 7/8 + spiccato tritone ostinato + metal scrapes."""
    b = 60 / bpm / 2; pat = [1, 0, 0, 1, 0, 1, 0]; acc = [1.0, 0, 0, 0.7, 0, 0.85, 0]; rif = [38, 38, 44, 38, 39, 38, 44, 43]
    k = 0; t = t0
    while t < t1:
        st = k % 7
        if pat[st]: place(mus, taiko(48 if st == 0 else 62), t, 0.75 * acc[st] * gain)
        place(mus, stab(rif[k % 8] + 12), t, 0.32 * gain)
        if k % 14 == 13: place(mus, taiko(80), t, 0.35 * gain); place(mus, taiko(90), t + b / 2, 0.3 * gain)
        if k % 28 == 0: place(mus, scrape(1.6, 1700 + 200 * ((k // 28) % 3)), t, 0.18 * gain)
        t += b; k += 1
# reels: dark D drone, crooked lullaby, swells into each landing, braams on "monsters" and the reveal
place(mus, drone([38, 39, 45], T(218) + 1.0, 420), 0, 0.75)
lullaby(T(4), LUL, 0.55, 0.42)
for k in range(9): place(mus, taiko(44), T(10) + k * 1.9 + (0.25 if k % 3 == 2 else 0), 0.35)
place(mus, rswell(1.4), T(182) - 1.4, 0.6); place(mus, rswell(1.2), T(198) - 1.2, 0.5)
place(mus, braam((26, 33, 38), 2.8), T(186), 0.9); place(mus, braam((26, 32, 38), 2.4), T(218), 0.8)
place(mus, rswell(1.0), T(271) - 1.0, 0.5); place(mus, braam((25, 32, 37), 2.4), T(271), 0.85)
place(mus, braam((28, 35, 40), 2.4), T(296), 0.75)
# the two rules: cluster pad + heartbeat + whispers
place(mus, drone([37, 38, 44], T(484) - T(218), 380), T(218), 0.6)
place(mus, choir([50, 51, 56], T(484) - T(336), 1400), T(336), 0.35)
for k in range(10): place(mus, heart(), T(340) + k * 0.95, 0.4)
place(mus, whisper(T(484) - T(400)), T(400), 0.5)
place(mus, cluster([62, 63, 68, 69], T(484) - T(432), 2400), T(432), 0.35)
place(mus, rswell(1.2), T(484) - 1.2, 0.6); place(mus, braam((24, 31, 36), 2.6), T(484), 1.0)
horror_perc(T(511), T(538), 0.8)
# Smile Dog: the lullaby again, warped, an octave up, with a cold glass tone
place(mus, drone([40, 41, 47], T(677) - T(538), 520), T(538), 0.55)
lullaby(T(542), [76, 79, 78, 72, None, 76, 79, 82, 81, None, 76, 75], 0.42, 0.4, 0, 0.06)
place(mus, glasstone(91, T(677) - T(600)), T(600), 0.35)
place(mus, cluster([64, 65, 70, 71], T(752) - T(677), 3000), T(677), 0.4); place(mus, riser(T(752) - T(677), 90, 2000), T(677), 0.3)
place(mus, braam((26, 33, 38), 2.6), T(752), 0.95); horror_perc(T(756), T(796), 0.6)
# 3:33: near-silence, clock, a far-off lullaby, heartbeat, then the strings climb
place(mus, drone([33, 34, 40], T(1240) - T(796), 300, 0.15), T(796), 0.6)
lullaby(T(860), [74, None, 77, None, 80, None, 79, None, None, 74, 73], 0.9, 0.22, 12, 0.05)
place(mus, whisper(T(1110) - T(960)), T(960), 0.45)
place(mus, choir([45, 46, 51], T(1236) - T(1030), 900), T(1030), 0.35)
place(mus, cluster([57, 58, 63, 64, 69], T(1240) - T(1110), 2800), T(1110), 0.5)
place(mus, rswell(2.0), T(1242) - 2.0, 0.8)
# the fight: irregular horror percussion, braams on every impact
place(mus, braam((24, 31, 36), 3.0), T(1242), 1.0)
horror_perc(T(1250), T(1694), 1.0)
place(mus, drone([38, 44], T(1694) - T(1250), 600, 0.2), T(1250), 0.45)
for c in (1298, 1440, 1558, 1582, 1611, 1674): place(mus, braam((26, 32, 38), 1.8), T(c), 0.65)
# blackout: hum, glass tone for the grin, heartbeat, a whisper
place(mus, drone([30, 31], T(1916) - T(1700), 250, 0.05), T(1700), 0.5)
place(mus, glasstone(88, T(1916) - T(1790)), T(1790), 0.55); place(mus, glasstone(89, T(1916) - T(1830)), T(1830), 0.3)
for k in range(9): place(mus, heart(), T(1720) + k * 0.75, 0.45)
place(mus, whisper(T(1916) - T(1760)), T(1760), 0.5)
place(mus, cluster([50, 51, 56, 57, 62, 63], T(2003) - T(1916), 3200), T(1916), 0.5); place(mus, rswell(1.6), T(2003) - 1.6, 0.8)
place(mus, braam((22, 29, 34), 3.4), T(2003), 1.0)
horror_perc(T(2036), T(2245), 0.8, 150)
place(mus, scrape(2.0, 2100), T(2100), 0.25)
# "winner": a dark choir chord with a flat 2nd, not a victory
place(mus, choir([38, 45, 50, 51, 57], 3.0, 1800), T(2258), 0.65); place(mus, braam((26, 33, 38), 2.6), T(2258), 0.7)
# outro: lullaby slows and detunes, drone, last swell cut short
place(mus, drone([38, 39, 44], T(2543) - T(2331), 360, 0.15), T(2331), 0.6)
lullaby(T(2336), LUL[:11], 0.75, 0.38, 0, 0.09)
place(mus, whisper(T(2527) - T(2440)), T(2440), 0.4)
place(mus, rswell(1.4), T(2527) - 1.4, 0.7); place(mus, braam((24, 31, 36), 2.0), T(2527), 0.8)

# ---------------- SFX ----------------
def wheel_ticks(t0, t1, n0=26, n1=3):
    t = t0
    while t < t1:
        place(sfx, tick(), t, 0.55); u = (t - t0) / (t1 - t0); t += 1 / (n0 * (1 - u) + n1 * u)
wheel_ticks(T(0), T(182)); wheel_ticks(T(62), T(198), 22, 3)
place(sfx, glock(85, 1.0), T(182), 0.5); place(sfx, glock(84, 1.0), T(198), 0.5)
for c in (62, 123, 269, 336, 511): place(sfx, whoosh(0.35, 300, 5000), T(c - 3), 0.5)
place(sfx, whoosh(0.6, 150, 2500), T(218), 0.7); place(sfx, hit(36), T(236), 0.6)     # 096 rises
place(sfx, whoosh(0.5, 150, 2500), T(296), 0.6); place(sfx, hit(40), T(310), 0.5)     # dog rises
def scream(d=1.2, f0=620):   # 096's scream: buzzing formant howl with a cracked edge
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.25 * np.minimum(1, t / 0.15)) * (1 + 0.03 * np.sin(2 * np.pi * 7 * t))
    s = 2 * ((np.cumsum(f) / SR) % 1) - 1
    s = filt(s.astype(np.float32), 600, 3200) * 0.8 + filt(noise(d), 1500, 7000) * 0.4
    return np.tanh(2.5 * s * env(n, 0.03, d * 0.35).astype(np.float32)).astype(np.float32)
place(sfx, scream(0.9), T(484), 0.9); place(sfx, whoosh(0.4, 200, 4000), T(511), 0.8)
for k in range(4): place(sfx, step(1.0), T(512) + k * 0.13, 0.5)
place(sfx, sting(), T(622), 0.6)
place(sfx, scream(0.8, 700), T(752), 0.85); place(sfx, whoosh(0.5, 200, 3000), T(752), 0.6)
for k in range(15): place(sfx, tick(), T(800) + k * 1.0, 0.35)                        # 3:33 clock
def lick(d=0.22):
    n = int(d * SR); t = np.arange(n) / SR
    return (filt(noise(d), 400, 3000) * np.abs(np.sin(np.pi * t / d)) ** 2 * (0.5 + 0.5 * np.sin(2 * np.pi * 30 * t))).astype(np.float32) * 0.7
for k in range(9): place(sfx, lick(), T(898 + 14 * k), 0.6)
place(sfx, creak(0.5, 260), T(983), 0.45); place(sfx, lick(0.4), T(1005), 0.5)
place(sfx, sting(), T(1030), 0.55)
place(sfx, glock(96, 1.5), T(1112), 0.35); place(sfx, glock(91, 1.5), T(1138), 0.35)
for k in range(3): place(sfx, heart(), T(1150) + k * 0.7, 0.45)
place(sfx, scream(1.8, 560), T(1242), 1.0)
def shatter():
    s = np.zeros(int(1.4 * SR), np.float32)
    for k in range(18): place(s, filt(noise(0.05), 2500, 9000) * np.hanning(int(0.05 * SR)).astype(np.float32) * (1 - k / 20), k * 0.045 + rng.uniform(0, 0.03), 1.0)
    for k in range(6): place(s, glock(98 + k, 0.3), k * 0.07, 0.3)
    return s + hit(40)[: len(s)] * 0.6
place(sfx, shatter(), T(1298), 1.0)
place(sfx, whoosh(0.5, 150, 3000), T(1342), 0.9)
for k in range(6): place(sfx, step(1.4), T(1344) + k * 0.09, 0.6)
place(sfx, whoosh(0.4, 300, 4000), T(1404), 0.7)
def chomp():
    n = int(0.35 * SR); t = np.arange(n) / SR
    return (filt(noise(0.35), 200, 3000) * np.exp(-t * 18) + np.sin(2 * np.pi * (90 + 200 * np.exp(-t * 30)) * t) * np.exp(-t * 14)).astype(np.float32)
place(sfx, chomp(), T(1435), 0.9)
for k in range(5): place(sfx, lick(0.15), T(1450) + k * 0.25, 0.3)                       # growl/gnaw
for c in (1558, 1582, 1611): place(sfx, whoosh(0.3, 200, 3000), T(c - 8), 0.8); place(sfx, hit(34), T(c), 1.0); place(sfx, knock(), T(c), 0.8); place(sfx, creak(0.3, 500), T(c + 2), 0.4)
place(sfx, clang(), T(1582), 0.4)
for k in range(8): place(sfx, paw(), T(1636) + k * 0.1, 0.5)
place(sfx, chomp(), T(1662), 0.6)
def buzz(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 120 * t)) * 0.4 + filt(noise(d), 2000, 9000) * (np.floor(t * 50 * 7919) % 3 == 0) * 0.8
    return (s * np.minimum(1, t / 0.01)).astype(np.float32)
place(sfx, buzz(T(1700) - T(1666)), T(1666), 0.6)
n = int(0.8 * SR); tt = np.arange(n) / SR                                                  # power-down sweep on "Blackout"
place(sfx, (np.sin(2 * np.pi * np.cumsum(300 * np.exp(-tt * 4) + 30) / SR) * np.exp(-tt * 3)).astype(np.float32), T(1694), 0.8)
for k in range(10): place(sfx, step(0.6), T(1866) + k * 0.4, 0.35)
place(sfx, lick(0.4), T(1919), 0.6); place(sfx, lick(0.4), T(1981), 0.6)
def tear(d=1.1):
    n = int(d * SR); t = np.arange(n) / SR
    return (filt(noise(d), 150, 4000) * (0.4 + 0.6 * np.abs(np.sin(t * 90))) * env(n, 0.02, d * 0.3)).astype(np.float32)
place(sfx, tear(1.1), T(2003), 1.0); place(sfx, hit(30), T(2034), 0.8)
def tvsnow(d):
    n = int(d * SR); t = np.arange(n) / SR
    return (filt(noise(d), 800, 12000) * (0.8 + 0.2 * np.sin(2 * np.pi * 60 * t)) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t).clip(0) / 0.3)).astype(np.float32) * 0.35
place(sfx, tvsnow(T(2245) - T(2004)), T(2004), 0.7)
place(sfx, whoosh(0.6, 150, 3000), T(2210), 0.9); place(sfx, shatter(), T(2224), 0.9)
place(sfx, scream(1.0, 520), T(2258), 0.6)
for k in range(9): place(sfx, step(0.9), T(2342) + k * 0.31, 0.45)
place(sfx, creak(0.9, 220), T(2440), 0.5)
place(sfx, sting(), T(2527), 0.5)
def save(p, x):
    x = np.clip(x / max(1e-6, np.abs(x).max()) * 0.9, -1, 1)
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
save('audio/music.wav', mus); save('audio/sfx.wav', sfx); print('music + sfx', DUR, 's')
