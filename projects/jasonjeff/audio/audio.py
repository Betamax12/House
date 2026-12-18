"""Jason vs Jeff the Killer: original synthesized score + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times = story.py frames / 30 (voice: work/voice_tight.wav, 76.89 s; video 2310 frames).
Score (new for this video): F#-minor detuned toy-piano dread over drips and tube hum, a 190 bpm horror-circus galop
(tuba oom-pah, pizzicato, chromatic toy piano) for the cut and the runaway legs, a glass-harmonica "go to sleep" lullaby in the rain,
174 bpm drum'n'bass with a reese bass for the fight (heartbeat drop-out, half-time choir at the fire), and a church-organ ending."""
import numpy as np, wave
exec(open(__file__.replace('audio.py', '_base.py')).read())
mus = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
# ---------------- new instruments ----------------
def toyp(m, d=0.7, det=0.25):   # toy piano: struck metal tine, slightly out of tune
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m + det * rng.uniform(-1, 1))
    s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t * 14) + 0.25 * np.sin(2 * np.pi * f * 7.1 * t) * np.exp(-t * 30)
    return (s * np.exp(-t * 5) * np.minimum(1, t / 0.001)).astype(np.float32) * 0.5
def reese(m, d, cut=700):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(2 * ((midi(m) * (1 + dt) * t) % 1) - 1 for dt in (-0.011, 0.0, 0.013)) / 3
    s = np.tanh(2.0 * s) * np.minimum(1, t / 0.01) * np.minimum(1, ((d - t) / 0.03).clip(0))
    return filt(s.astype(np.float32), 30, cut) * 0.8
def organ(ms, d):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        f = midi(m)
        for k, a in ((1, 1.0), (2, 0.6), (3, 0.3), (4, 0.35), (6, 0.15), (8, 0.2)): s += a * np.sin(2 * np.pi * f * k * t)
    s *= (1 + 0.04 * np.sin(2 * np.pi * 6.2 * t))
    return (s / (3.5 * len(ms)) * np.minimum(1, t / 0.08) * np.minimum(1, ((d - t) / 0.4).clip(0))).astype(np.float32)
def bkick():
    n = int(0.3 * SR); t = np.arange(n) / SR; f = 48 + 120 * np.exp(-t * 35)
    return (np.tanh(1.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 11)).astype(np.float32)
def bsnare():
    n = int(0.22 * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n) * np.exp(-t * 18) * 0.7 + np.sin(2 * np.pi * 210 * t) * np.exp(-t * 25) * 0.6
    return filt(np.tanh(1.6 * s).astype(np.float32), 250)
F = 54  # F#3
# ---------------- A) 0 - 9.77 s: toy-piano dread (with the 8.27 s Jeff teaser) ----------------
place(mus, drone([30, 37, 42], T(293), 420), 0, 0.5); place(mus, buzz(T(248), 118), 0, 0.12); drips(0, T(248), 1.1, 0.3)
TP = [66, 69, 73, 72, 69, 66, 65, 66, 69, 73, 74, 73, 69, 68, 66, 61]
t = 0.3; k = 0
while t < T(246):
    place(mus, toyp(TP[k % 16], 0.9), t, 0.5)
    if k % 4 == 0: place(mus, toyp(TP[k % 16] - 24, 1.4, 0.1), t, 0.35)
    t += 0.42 if k % 4 != 3 else 0.84; k += 1
place(mus, braam((30, 37, 42), 2.0), T(4), 0.55); place(mus, braam((30, 37, 42), 2.4), T(184), 0.8)
place(mus, rswell(1.0), T(224) - 1.0, 0.6); place(mus, hit(36), T(224), 0.7)
# teaser: rain + the glass lullaby motif, cut hard on both sides
place(mus, glasstone(78, 0.7), T(250), 0.4); place(mus, glasstone(76, 0.7), T(262), 0.35); place(mus, glasstone(73, 1.0), T(274), 0.35)
place(mus, sub(30, T(44)), T(248), 0.5)
# ---------------- B) 9.77 - 20.8 s: horror-circus galop ----------------
def galop(t0, t1, bpm=190, g=1.0, mel_shift=0):
    b = 60 / bpm; t = t0; k = 0
    BS = [42, 49, 42, 49, 38, 45, 37, 44]
    ML = [78, 77, 78, 81, 80, 78, 77, 73, 74, 73, 74, 78, 77, 76, 75, 74]
    while t < t1:
        if k % 2 == 0: place(mus, tuba(BS[(k // 2) % 8] - 12, 0.25), t, 0.75 * g)
        else: place(mus, pizz(BS[(k // 2) % 8] + 12, 0.2), t, 0.45 * g); place(mus, pizz(BS[(k // 2) % 8] + 16, 0.2), t, 0.3 * g)
        place(mus, toyp(ML[k % 16] + mel_shift, 0.4), t, 0.42 * g)
        if k % 4 == 2: place(mus, snare(), t, 0.25 * g)
        t += b; k += 1
galop(T(293), T(356), 190)
place(mus, rswell(0.7), T(358) - 0.7, 0.6); place(mus, braam((30, 37, 42), 2.6), T(358), 1.0)
galop(T(378), T(500), 216, 1.0, 1)          # the legs run off without you: faster, up a semitone
place(mus, hit(30), T(500), 0.8)
for i, m in enumerate([66, 65, 64, 63, 62, 61]): place(mus, toyp(m, 1.4), T(512) + i * 0.75, 0.4)   # sad deflating line under the guts
place(mus, drone([30, 31, 37], T(599) - T(512), 360), T(512), 0.45)
# ---------------- C) 20 - 27 s: the drag (slow tuba footsteps, cello) ----------------
for i in range(10):
    t = T(599) + i * 0.75
    place(mus, tuba([30, 30, 33, 32][i % 4], 0.5), t, 0.6); place(mus, cello([42, 45, 44, 42][i % 4], 0.6), t + 0.375, 0.35)
place(mus, drone([30, 37], T(842) - T(599), 380), T(599), 0.4)
# ---------------- D) 27 - 37.9 s: rain, giggling, the glass "go to sleep" lullaby ----------------
place(mus, sub(30, T(1138) - T(804)), T(804), 0.6); place(mus, whisper(2.0), T(842), 0.3)
LUL = [78, 76, 73, 71, 73, 76, 69, 71, 73, 76, 78, 81, 78, 76, 73, 66]
for i, m in enumerate(LUL): place(mus, glasstone(m, 1.1), T(842) + i * 0.62, 0.4)
place(mus, cluster([66, 67, 73], T(1094) - T(1050)), T(1050), 0.35)
place(mus, rswell(1.4), T(1138) - 1.4, 0.8); place(mus, riser(1.4), T(1138) - 1.4, 0.4)
# ---------------- E) 37.9 - 69.2 s: drum'n'bass fight ----------------
RB = [30, 30, 33, 30, 28, 30, 35, 33]
def dnb(t0, t1, g=1.0, half=False):
    b = 60 / 174; t = t0; k = 0
    while t < t1:
        st = k % 8
        if not half:
            if st in (0, 5): place(mus, bkick(), t, 0.8 * g)
            if st in (2, 6): place(mus, bsnare(), t, 0.65 * g)
            if st == 7 and (k // 8) % 2: place(mus, bsnare(), t + b / 2, 0.35 * g)
            place(mus, hat(st % 2 == 1), t + b / 2, 0.35 * g); place(mus, hat(), t, 0.25 * g)
        else:
            if st == 0: place(mus, bkick(), t, 0.8 * g)
            if st == 4: place(mus, bsnare(), t, 0.65 * g)
        if st % 2 == 0: place(mus, reese(RB[(k // 2) % 8], 2 * b * 0.95, 500 + 400 * (st == 4)), t, 0.55 * g)
        if st == 0 and (k // 8) % 2 == 0: place(mus, stab(66, 0.14), t, 0.3 * g); place(mus, stab(69, 0.14), t, 0.25 * g)
        t += b; k += 1
dnb(T(1138), T(1305))
place(mus, heart(0.9), T(1310), 0.6); place(mus, heart(0.9), T(1335), 0.6); place(mus, drone([30, 36], T(1361) - T(1307), 300), T(1307), 0.45)   # drop-out: Jason doesn't look down
place(mus, braam((30, 37, 42), 2.0), T(1361), 0.8)
dnb(T(1361), T(1700))
place(mus, braam((28, 35, 40), 2.8), T(1712), 0.9)
dnb(T(1712), T(1875), 0.9, half=True); place(mus, choir([66, 69, 73], T(1875) - T(1729)), T(1729), 0.35)
dnb(T(1875), T(2060))
place(mus, riser(T(2075) - T(2041)), T(2041), 0.5); place(mus, rswell(T(2075) - T(2045)), T(2045), 0.6)
place(mus, braam((26, 33, 38), 3.4), T(2075), 1.1); place(mus, hit(24), T(2075), 1.0)
# ---------------- F) 70 - 77 s: organ ending ----------------
for (c, ms, d) in ((2105, [42, 49, 54, 57], 1.9), (2163, [38, 50, 54, 57], 1.6), (2212, [40, 52, 56, 59], 1.7), (2264, [42, 49, 54, 58], T(2310) - T(2264))):
    place(mus, organ(ms, d + 0.3), T(c), 0.55)
place(mus, bell(78, 1.6), T(2166), 0.5); place(mus, bell(85, 1.6), T(2172), 0.35)
# ---------------- SFX ----------------
def rain(d): return filt(noise(d), 1500, 9000) * 0.5 + filt(noise(d), 200, 900) * 0.25
def crackle(d):
    s = np.zeros(int(d * SR), np.float32)
    for _ in range(int(d * 40)):
        i = rng.integers(0, len(s) - 400); s[i:i + 400] += filt(noise(400 / SR), 1500, 8000) * np.exp(-np.arange(400) / 60) * rng.uniform(0.3, 1)
    return s + filt(noise(d), 80, 400) * 0.3
def giggle(t0, g=0.5, f0=700):
    for i in range(5):
        n = int(0.11 * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.15 * np.sin(np.pi * t / 0.11)) * (1 - 0.05 * i)
        s = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t / 0.11) + filt(noise(0.11), 1200, 5000) * 0.3
        place(sfx, filt(s.astype(np.float32), 300, 4500), t0 + i * 0.15, g)
def stabsfx(c, g=1.0): place(sfx, squelch(0.3), T(c), 0.9 * g); place(sfx, whoosh(0.15, 800, 6000), T(c) - 0.12, 0.5 * g); place(sfx, hit(60), T(c), 0.3 * g)
def drag(t0, t1): place(sfx, filt(noise(t1 - t0), 150, 1500) * 0.4 * (0.6 + 0.4 * np.abs(np.sin(np.linspace(0, 40, int((t1 - t0) * SR))))).astype(np.float32), t0, 0.5)
place(sfx, buzz(T(681), 118), 0, 0.15)
place(sfx, whoosh(0.3, 300, 3000), T(0), 0.4); place(sfx, squelch(0.5), T(4), 1.0); place(sfx, spray(0.8), T(6), 0.4); place(sfx, metal(0.2), T(30), 0.3)
for k in range(5): place(sfx, step(1.3), T(152) + k * 0.36, 0.5)
place(sfx, rain(T(45)), T(248), 0.35); giggle(T(268), 0.35, 760)
place(sfx, creak(0.4, 380), T(290), 0.6)
for k in range(9): place(sfx, step(0.8), T(296) + k * 0.24, 0.45)
place(sfx, whoosh(0.4, 200, 3500), T(350), 0.9); place(sfx, squelch(0.6), T(358), 1.0); place(sfx, spray(1.2), T(358), 0.6); place(sfx, hit(34), T(358), 0.6)
place(sfx, squelch(0.4), T(392), 0.8); place(sfx, hit(40), T(392), 0.5)
for k in range(22): place(sfx, step(0.7), T(378) + k * 0.165, 0.4)
place(sfx, hit(30), T(500), 1.0); place(sfx, metal(0.3), T(500), 0.5); place(sfx, step(1.0), T(508), 0.6)
place(sfx, squelch(1.0), T(520), 0.7); place(sfx, squelch(0.8), T(545), 0.6); place(sfx, spray(1.5), T(560), 0.35)
place(sfx, rip(0.3), T(624), 0.6); place(sfx, rip(0.3), T(650), 0.5)
drag(T(632), T(842)); place(sfx, creak(0.9, 220), T(668), 0.5)
for k in range(14): place(sfx, step(1.3), T(686) + k * 0.6, 0.45)
place(sfx, rain(T(2310) - T(681)), T(681), 0.35)
place(sfx, hit(38), T(842), 0.6); place(sfx, squelch(0.4), T(845), 0.5)
giggle(T(866), 0.5, 720); giggle(T(890), 0.4, 820); place(sfx, rustle(0.8), T(915), 0.5)
for k in range(4): place(sfx, step(0.6), T(1062) + k * 0.4, 0.4)
place(sfx, whisper(1.2), T(1094), 0.5); giggle(T(1128), 0.35, 900)
for k in range(8): place(sfx, step(1.0), T(1140) + k * 0.19, 0.5)
for c in [1190, 1237, 1253, 1272, 1278, 1285, 1292]: stabsfx(c)
place(sfx, whoosh(0.5, 150, 3000), T(1374), 1.0); place(sfx, whoosh(0.2, 500, 5000), T(1400), 0.5)
place(sfx, squelch(0.4), T(1440), 1.0); place(sfx, spray(0.6), T(1440), 0.5); place(sfx, hit(28), T(1476), 1.0)
place(sfx, whoosh(0.4, 300, 4000), T(1500), 0.6); place(sfx, hit(40), T(1512), 0.6)
for c in [1528, 1540, 1552, 1564, 1576, 1588]: stabsfx(c, 0.9)
place(sfx, spray(1.6), T(1585), 0.8)
place(sfx, rip(0.4), T(1672), 0.7); place(sfx, whoosh(0.6, 120, 2500), T(1690), 1.0)
place(sfx, hit(30), T(1712), 1.0); place(sfx, crackle(1.0), T(1712), 0.8); place(sfx, whoosh(0.9, 200, 2000), T(1736), 0.8)
place(sfx, crackle(T(1875) - T(1712)), T(1712), 0.45); giggle(T(1760), 0.4, 640)
place(sfx, filt(noise(1.0), 3000, 9000) * 0.4, T(1800), 0.5)
giggle(T(1850), 0.45, 700)
for k in range(5): place(sfx, step(1.0), T(1905) + k * 0.12, 0.5)
place(sfx, whoosh(0.3, 600, 6000), T(1930), 0.6); place(sfx, metal(0.25), T(1940), 0.7); place(sfx, squelch(0.4), T(1941), 0.7)
place(sfx, step(1.3), T(2000), 0.5); place(sfx, whoosh(0.4, 300, 3000), T(2068), 0.9)
place(sfx, squelch(0.8), T(2075), 1.0); place(sfx, spray(1.4), T(2075), 0.8); place(sfx, hit(26), T(2092), 0.9)
place(sfx, metal(0.2), T(2185), 0.4)
for k in range(5): place(sfx, step(1.2), T(2216) + k * 0.4, 0.45)
place(sfx, rip(0.3), T(2245), 0.5)
def save(p, x):
    x = np.clip(x / max(1e-6, np.abs(x).max()) * 0.9, -1, 1)
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
save('audio/music.wav', mus); save('audio/sfx.wav', sfx); print('music + sfx', DUR, 's')
