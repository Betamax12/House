"""Slender Man vs Jeff the Killer: original synthesized score + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times = story.py frames / 30 (voice: work/voice_tight.wav, 63.9 s).
Score (new for this video): B-minor horror trap for the wheels + intros (140 bpm half-time: 808 slides, hat rolls, bell lead) ->
detuned music box at 3:07 over a low drone -> C-minor fight: taiko + distorted bass ostinato (150 bpm) with brass stabs on every hit ->
dead stop + slow footsteps -> record scratch on "freeze" -> sneaky tuba "uh-oh" for Mom -> G-major whistle tag -> trap reprise."""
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

# ---------------- score ----------------
def trap(t0, t1, gain=1.0, bpm=140):
    b = 60 / bpm; bass = [47, 47, 43, 45]; lead = [71, 74, 73, 71, None, 66, 69, 67]
    k = 0; t = t0
    while t < t1 - 0.05:
        bar = (k // 8) % 4
        if k % 8 in (0, 3): place(mus, b808(bass[bar] - 12, 0.7, 0.4 if k % 8 == 3 else 0), t, 0.9 * gain)
        if k % 8 in (0, 5): place(mus, kick(), t, 0.6 * gain)
        if k % 8 == 4: place(mus, snare(), t, 0.4 * gain)
        rolls = 3 if k % 8 == 7 else 1
        for r in range(rolls * 2): place(mus, hat(), t + r * b / (2 * rolls), 0.18 * gain)
        m = lead[k % 8]
        if m and k % 2 == 0: place(mus, bell(m, 0.5), t, 0.35 * gain)
        t += b / 2 * 2 / 2 * 2 / 2 * 1; t += 0; k += 1
        t = t0 + k * b / 2
trap(T(0), T(487), 1.0)
place(mus, sub(35, T(700) - T(480)), T(480), 0.7)                                          # 3:07: drone + music box
for k, m in enumerate([71, 74, 78, 77, 74, 71, 70, 71, 74, 78, 79, 78, 74]): place(mus, mbox(m, 1.0), T(492) + k * 0.42, 0.5)
place(mus, tremolo([47, 48, 53], T(704) - T(600), 1200), T(600), 0.4)
place(mus, riser(T(704) - T(640), 150, 2600), T(640), 0.45)
def fight(t0, t1, gain=1.0, bpm=150):
    b = 60 / bpm; rif = [36, 36, 39, 36, 41, 36, 39, 38]
    for k, t in beatgrid(t0, t1, bpm * 2):
        place(mus, dbass(rif[k % 8], b / 2 * 0.9), t, 0.75 * gain)
        if k % 4 == 0: place(mus, taiko(52), t, 0.8 * gain)
        if k % 4 == 2: place(mus, taiko(70), t, 0.45 * gain)
        if k % 2 == 1: place(mus, hat(), t, 0.15 * gain)
        if k % 16 == 0: place(mus, saw(48, 8 * b, 1300, 0.05, 0.4) + saw(51, 8 * b, 1300, 0.05, 0.4) + saw(55, 8 * b, 1300, 0.05, 0.4), t, 0.12 * gain)
fight(T(704), T(1446), 1.0)
for c in (742, 800, 849, 903, 960, 1005, 1040, 1160, 1199, 1243, 1268, 1290, 1312, 1334, 1364, 1404):   # brass stab on every hit
    place(mus, brass([60, 63, 67] if c % 2 else [58, 62, 65], 0.35), T(c), 0.55)
place(mus, sub(31, T(1576) - T(1446)), T(1446), 0.6)                                       # footsteps: almost nothing
for k in range(3): place(mus, heart(), T(1450) + k * 0.9, 0.35)
place(mus, sub(36, T(1690) - T(1600)), T(1600), 0.5)
b = 60 / 96                                                                                # Mom: sneaky tuba "uh-oh"
for k, m in enumerate([36, None, 39, 38, None, 35, 34, None, 36, 39, 41, 39, 38, None, 36, None, 34, None, 31, None]):
    if m: place(mus, tuba(m, 0.28), T(1600) + k * b / 2, 0.7)
    if k % 4 == 0: place(mus, pizz(48, 0.3), T(1600) + k * b / 2, 0.3)
for k, m in enumerate([79, 83, 86, None, 84, 83, 79, None, 81, 79, 76, 79]):              # whistle tag
    if m: place(mus, whistle(m, 0.34), T(1785) + k * 0.3, 0.6)
place(mus, pad([43, 47, 50], T(1883) - T(1785), 1400), T(1785), 0.35)
trap(T(1880), T(1917), 1.0)

# ---------------- SFX ----------------
def wheel_ticks(t0, t1, n0=26, n1=3):
    t = t0
    while t < t1:
        place(sfx, tick(), t, 0.55); u = (t - t0) / (t1 - t0); t += 1 / (n0 * (1 - u) + n1 * u)
wheel_ticks(T(0), T(118)); wheel_ticks(T(30), T(188), 22, 3)
place(sfx, glock(85, 1.0), T(123), 0.7); place(sfx, whoosh(0.4, 800, 8000), T(121), 0.5)
place(sfx, hit(38), T(160), 0.8); place(sfx, whoosh(0.5), T(157), 0.6)
place(sfx, glock(90, 1.0), T(191), 0.6); place(sfx, whoosh(0.3, 300, 3000), T(192), 0.6)
def zap(d=0.25):   # digital glitch: bit-crushed noise + stepped tone
    n = int(d * SR); t = np.arange(n) / SR; f = 300 + 2600 * ((np.floor(t * 60) * 7919) % 13) / 13
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + np.round(noise(d) * 3) / 3 * 0.5
    return (s * (np.floor(t * 40) % 2 * 0.6 + 0.4)).astype(np.float32) * env(n, 0.001, d * 0.6).astype(np.float32)
for g in (330, 800, 1199, 1720): place(sfx, zap(0.28), T(g - 3), 0.7)
place(sfx, hit(34), T(260), 0.35)                                                    # "eight feet tall"
place(sfx, whoosh(0.4, 200, 2000), T(410), 0.4); place(sfx, step(1.2), T(467), 0.6)
for k in range(3): place(sfx, glock(96, 0.25), T(494) + k * 0.25, 0.35)              # alarm clock beeps
place(sfx, creak(1.2, 150), T(556), 0.4); place(sfx, sting(), T(538), 0.5)
place(sfx, step(0.8), T(712), 0.6); place(sfx, creak(0.4, 300), T(720), 0.5)         # Jeff stands up on the dresser
place(sfx, whoosh(0.7, 200, 3000), T(742), 0.8)
place(sfx, hit(40), T(849), 0.9); place(sfx, knock(), T(849), 0.9); place(sfx, step(1.2), T(878), 0.5)   # splat
def slurp(d=0.6):   # wet tentacle burst
    n = int(d * SR); t = np.arange(n) / SR; f = 90 + 160 * np.abs(np.sin(t * 13))
    return (filt(noise(d), 300, 3500) * 0.5 * np.abs(np.sin(t * 22)) + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5).astype(np.float32) * env(n, 0.01, d * 0.5).astype(np.float32)
place(sfx, slurp(0.7), T(902), 0.9); place(sfx, whoosh(0.5, 150, 1500), T(905), 0.6)
place(sfx, slurp(0.4), T(960), 0.7); place(sfx, whoosh(0.8, 200, 2500), T(970), 0.6)
place(sfx, hit(36), T(1006), 0.9); place(sfx, clang(), T(1008), 0.5); place(sfx, creak(0.3, 400), T(990), 0.4)   # slammed into the wardrobe
for k in range(4): place(sfx, knock(), T(1016) + k * 0.18, 0.4)
place(sfx, hit(42), T(1040), 0.9); place(sfx, creak(0.25, 500), T(1041), 0.5)          # kicks the door open
for k, t in beatgrid(T(1124), T(1145), 220): place(sfx, step(0.8), t, 0.45)
place(sfx, click(), T(1145), 0.6)
for c in (1160, 1196, 1290, 1334): place(sfx, whoosh(0.22, 400, 5000), T(c - 3), 0.85)                                    # lamp swings
for c in (1290, 1334): place(sfx, clang(), T(c), 0.6); place(sfx, hit(46), T(c), 0.7)                                       # BONK
for c in (1268, 1312): place(sfx, hit(52), T(c), 0.7)                                                                        # WHAM on Jeff
place(sfx, hit(36), T(1005), 0.8)                                                                                            # wardrobe smash
for c in (1268, 1312): place(sfx, slurp(0.3), T(c - 4), 0.8); place(sfx, whoosh(0.25, 150, 1800), T(c - 3), 0.7)       # tentacle whips
place(sfx, whoosh(0.2, 600, 6000), T(1243), 0.6)                                        # Jeff spins
for c in (1364, 1374, 1386): place(sfx, rip(0.35), T(c), 0.8)                          # posters
def crash():
    s = np.zeros(int(1.4 * SR), np.float32)
    for k in range(14): place(s, filt(noise(0.06), 300, 5000) * np.hanning(int(0.06 * SR)).astype(np.float32) * (1 - k / 16), k * 0.05 + rng.uniform(0, 0.03), 1.0)
    return s + hit(30)[: len(s)]
place(sfx, crash(), T(1404), 1.0); place(sfx, step(1.4), T(1428), 0.6)
for k in range(6): place(sfx, step(0.7), T(1468) + k * 0.36, 0.5 + 0.05 * k)            # slippers in the hallway
place(sfx, creak(1.0, 240), T(1514), 0.7)
n = int(0.5 * SR); tt = np.arange(n) / SR                                              # record scratch on "freeze"
scr = np.sin(2 * np.pi * np.cumsum(900 - 1600 * tt + 400 * np.sin(tt * 50)) / SR) * 0.4 + filt(noise(0.5), 1000, 6000) * 0.5
place(sfx, (scr * np.exp(-tt * 4)).astype(np.float32), T(1576), 0.7)
mus[int(T(1576) * SR): int(T(1600) * SR)] *= 0.0
for c in (1624, 1646): place(sfx, step(1.0), T(c), 0.5)
place(sfx, hit(38), T(1663), 0.9); place(sfx, step(1.6), T(1663), 0.8)                 # NOW. (stomp)
place(sfx, whoosh(0.6, 200, 4000), T(1716), 0.7); place(sfx, rustle(0.8), T(1718), 0.6)   # out the window, curtains
place(sfx, whoosh(0.4, 300, 3000), T(1745), 0.7); place(sfx, step(1.3), T(1766), 0.7); place(sfx, clang(), T(1770), 0.3)
place(sfx, rustle(0.6), T(1790), 0.5)
place(sfx, glock(84, 1.2), T(1852), 0.6); place(sfx, glock(91, 1.4), T(1858), 0.6)      # winner card
place(sfx, whoosh(0.6, 300, 6000), T(1880), 0.6); wheel_ticks(T(1883), T(1917), 22, 18)
def save(p, x):
    x = np.clip(x / max(1e-6, np.abs(x).max()) * 0.9, -1, 1)
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
save('audio/music.wav', mus); save('audio/sfx.wav', sfx); print('music + sfx', DUR, 's')
