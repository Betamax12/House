"""Jason vs the Rake: original synthesized score + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times = story.py frames / 30 (voice: work/voice_tight.wav, 86.89 s; video 2606 frames).
Score (new for this video): Bb-minor "cabin at 2:22" dread. A bowed waterphone (inharmonic metal rods bending in pitch) over crickets,
a ticking clock and a low clarinet ostinato for the opening; col-legno wood clicks and waterphone shrieks for the reveal; a 156 bpm
industrial-tribal fight (taiko, floor tom, sheet-metal clank, distorted Bb bass, choir stabs); a heartbeat-only blind section with
reversed whispers that drops to true silence; low brass hits on each finger snap; braam on the pin; a slow Bb-major choir + fire for
the walk-out; a brass chord on "Winner"; and the clock + lone waterphone under the question."""
import numpy as np, wave
exec(open(__file__.replace('audio.py', '_base.py')).read())
mus = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
BB = 34   # Bb1
# ---------------- new instruments ----------------
def waterphone(d=3.0, f0=1180.0, bend=0.06, g=1.0):
    """Bowed metal rods: a few inharmonic partials that slowly bend, with bow noise."""
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for k, (r, a) in enumerate(((1.0, 1.0), (1.47, 0.6), (2.09, 0.45), (2.83, 0.3), (3.61, 0.2))):
        f = f0 * r * (1 + bend * np.sin(2 * np.pi * (0.23 + 0.07 * k) * t + k))
        s += (a * np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32)
    s += filt(noise(d), f0 * 0.8, f0 * 4) * 0.25
    e = np.minimum(1, t / (d * 0.35)) * np.minimum(1, ((d - t) / (d * 0.4)).clip(0))
    return (s * e * 0.18 * g).astype(np.float32)
def shriek(d=1.0, f0=1600.0):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.35 * t / d) * (1 + 0.02 * np.sin(2 * np.pi * 9 * t))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.51) / SR) + filt(noise(d), 1500, 7000) * 0.4
    return (s * np.minimum(1, t / 0.03) * np.exp(-t * 2.2) * 0.25).astype(np.float32)
def clarinet(m, d=0.4):
    n = int(d * SR); t = np.arange(n) / SR; ph = np.cumsum(np.full(n, midi(m))) / SR
    s = np.sign(np.sin(2 * np.pi * ph)) * 0.6 + np.sin(2 * np.pi * ph * 3) * 0.2
    return filt((s * np.minimum(1, t / 0.04) * np.minimum(1, ((d - t) / 0.08).clip(0))).astype(np.float32), 80, 1400) * 0.4
def woodclick():
    n = int(0.08 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * rng.uniform(1700, 2300) * t) * np.exp(-t * 90) + filt(noise(0.08), 2000, 7000) * np.exp(-t * 140) * 0.4).astype(np.float32) * 0.5
def tom(lo=90):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * np.cumsum(lo * (1 + 0.6 * np.exp(-t * 20))) / SR) * np.exp(-t * 7) + filt(noise(0.5), 100, 1200) * np.exp(-t * 30) * 0.3).astype(np.float32) * 0.8
def clank():
    n = int(0.35 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((410, 14), (733, 18), (1190, 22), (2210, 30)))
    return (s * 0.25 + filt(noise(0.35), 1500, 8000) * np.exp(-t * 50) * 0.5).astype(np.float32)
def distbass(m, d=0.18):
    n = int(d * SR); t = np.arange(n) / SR; ph = np.cumsum(np.full(n, midi(m))) / SR
    s = np.tanh(4 * (2 * (ph % 1) - 1 + 0.5 * np.sin(2 * np.pi * ph * 0.5)))
    return filt((s * np.minimum(1, t / 0.005) * np.exp(-t * 6)).astype(np.float32), 40, 900) * 0.45
def tick_clock():
    n = int(0.05 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 3100 * t) * np.exp(-t * 200) + filt(noise(0.05), 3000, 9000) * np.exp(-t * 250) * 0.5).astype(np.float32) * 0.5
def crickets(t0, t1, g=0.12):
    d = t1 - t0; n = int(d * SR); t = np.arange(n) / SR
    chirp = (np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 28 * t) > 0.2) * (np.sin(2 * np.pi * 1.7 * t) > 0.0)).astype(np.float32)
    place(sfx, chirp * g, t0)
def owl(t0, g=0.2):
    for k, dt in enumerate((0, 0.5, 0.8)):
        d = 0.35 if k else 0.5; n = int(d * SR); t = np.arange(n) / SR
        s = np.sin(2 * np.pi * np.cumsum(390 * (1 - 0.08 * t / d)) / SR) * np.sin(np.pi * t / d)
        place(sfx, (s * g).astype(np.float32), t0 + dt)
def crackle(d, g=1.0):
    n = int(d * SR); s = filt(noise(d), 300, 3000) * 0.15
    for k in range(int(d * 22)):
        m = int(rng.uniform(0.004, 0.02) * SR); i = int(rng.uniform(0, d - 0.03) * SR)
        b_ = filt(noise(m / SR), 800, 8000); m = len(b_); s[i:i + m] += b_ * np.exp(-np.arange(m) / SR * 300) * rng.uniform(0.4, 1.2)
    return (s * g).astype(np.float32)
def roar_fire(d, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    return (filt(noise(d), 60, 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t)) * np.minimum(1, t / 0.6) * g).astype(np.float32)
def fingersnap():   # wet bone crack
    n = int(0.4 * SR); t = np.arange(n) / SR
    return (filt(noise(0.4), 600, 7000) * np.exp(-t * 45) + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 30) * 0.5 + filt(noise(0.4), 200, 1200) * np.exp(-t * 15) * 0.3).astype(np.float32)
def glasscrack():
    n = int(0.7 * SR); t = np.arange(n) / SR; s = filt(noise(0.7), 2500, 10000) * np.exp(-t * 12)
    for k in range(8): place(s, (np.sin(2 * np.pi * rng.uniform(3000, 6000) * np.arange(int(0.08 * SR)) / SR) * np.exp(-np.arange(int(0.08 * SR)) / SR * 60) * 0.4).astype(np.float32), rng.uniform(0, 0.25))
    return s.astype(np.float32)
def claws(d=0.6):   # nails dragging on wood/cloth
    n = int(d * SR); t = np.arange(n) / SR
    s = filt(noise(d), 1800, 7000) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 11 * t))) * np.minimum(1, t / 0.02) * np.minimum(1, ((d - t) / 0.1).clip(0))
    return (s * 0.6).astype(np.float32)
def growl(d, f0=90):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.1 * np.sin(2 * np.pi * 3 * t))
    s = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.6 + 0.4 * filt(noise(d), 20, 60) * 4)
    return filt((s * np.minimum(1, t / 0.1) * np.minimum(1, ((d - t) / 0.2).clip(0))).astype(np.float32), 60, 1600) * 0.4
def thunk():
    n = int(0.5 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * np.cumsum(150 * (1 + np.exp(-t * 40))) / SR) * np.exp(-t * 14) + filt(noise(0.5), 300, 3000) * np.exp(-t * 40) * 0.6).astype(np.float32)
def splinter():
    n = int(0.9 * SR); t = np.arange(n) / SR; s = filt(noise(0.9), 300, 7000) * np.exp(-t * 9)
    for k in range(10): place(s, filt(noise(0.06), 1500, 8000) * np.exp(-np.arange(int(0.06 * SR)) / SR * 60), rng.uniform(0, 0.4))
    return (s + hit(36)[:n] * 0.6).astype(np.float32)
# ---------------- score ----------------
def beat(t0, t1, bpm=156, g=1.0, full=True):
    b = 60.0 / bpm; k = 0; t = t0
    bass = [BB, BB, BB + 1, BB, BB + 3, BB, BB + 1, BB - 2]
    while t < t1 - 0.05:
        st = k % 8
        if st in (0, 3, 6): place(mus, taiko(50), t, 0.9 * g)
        if st in (2, 6) and full: place(mus, clank(), t, 0.45 * g)
        if st == 4: place(mus, tom(85), t, 0.7 * g)
        if st == 7 and full: place(mus, tom(120), t, 0.5 * g)
        place(mus, distbass(bass[st] + 12, b * 0.9), t, 0.55 * g)
        if full and st % 2 == 1: place(mus, hat(), t, 0.25 * g)
        t += b / 2 if full else b; k += 1
# 0-212: dock + trail. waterphone, crickets, owl, distant loon-less night
place(mus, drone([BB + 12, BB + 19], 7.2, 300), 0, 0.5)
for t0, f0 in ((0.2, 1180), (2.8, 990), (4.9, 1320)): place(mus, waterphone(3.2, f0), t0, 0.9)
crickets(0, T(429), 0.10); owl(1.2, 0.18)
for k in range(12): place(sfx, claws(0.25), T(104) + k * 0.33, 0.12)      # the pelt dragging up the path
# 213-428: name + versus + "2:22" + never sleeps. clock + clarinet ostinato
bt = 60.0 / 84
for k in range(int((T(429) - T(213)) / (bt / 2))):
    t = T(213) + k * bt / 2; place(sfx, tick_clock(), t, 0.25)
    m = [BB + 24, BB + 25, BB + 24, BB + 20, BB + 24, BB + 27, BB + 25, BB + 20][k % 8]
    place(mus, clarinet(m - 12, bt * 0.45), t, 0.55)
place(mus, drone([BB + 12, BB + 13], T(429) - T(213), 260), T(213), 0.45)
place(mus, braam(), T(294) - 0.1, 0.55); place(mus, glock(BB + 36), T(329), 0.4); place(mus, glock(BB + 38), T(345), 0.35); place(mus, glock(BB + 36), T(361), 0.4)
# 429-850: the Rake on the bed. col-legno clicks, waterphone shrieks on each feature, chewing, whisper
place(mus, cluster([BB + 24, BB + 25, BB + 30], T(851) - T(429), 2400), T(429), 0.35)
for k in range(int((T(851) - T(429)) / 0.19)):
    if k % 4 != 3: place(mus, woodclick(), T(429) + k * 0.19, 0.35)
for c, f0 in ((533, 1500), (559, 1700), (589, 1900)): place(mus, shriek(0.9, f0), T(c), 0.7)
for k in range(5): place(sfx, bones(0.4), T(628) + k * 0.42, 0.45)
for k in range(10): place(sfx, squelch(0.25), T(693) + k * 0.3, 0.35)
place(sfx, whisper(1.1), T(780), 0.6); place(sfx, whisper(0.8)[::-1].copy(), T(811), 0.5)
place(mus, waterphone(2.0, 880, 0.12), T(790), 1.0)
# 851-1449: the fight. 156 bpm industrial-tribal
place(mus, hit(36), T(851), 0.9); beat(T(851), T(924), 156, 0.8, False)
place(mus, rswell(1.0), T(924) - 1.0, 0.5); place(mus, shriek(0.8, 1300), T(948), 0.6); place(mus, shriek(0.8, 1700), T(978), 0.6)
place(mus, drone([BB, BB + 1], T(1038) - T(924), 400), T(924), 0.5)
place(mus, braam(), T(1008), 0.7)
beat(T(1038), T(1450), 156, 1.0, True)
for c in (1290, 1323, 1356): place(mus, choir([BB + 24, BB + 25, BB + 29], 0.5), T(c), 0.4)
place(mus, hit(32), T(1366), 1.0)
# 1450-1689: blind. heartbeat, whispers, silence
for k in range(int((T(1611) - T(1450)) / 0.78)): place(mus, heart(1.0), T(1450) + k * 0.78, 0.8)
place(mus, drone([BB - 12, BB], T(1611) - T(1450), 180), T(1450), 0.4)
for c in (1491, 1519, 1549, 1575): place(sfx, whisper(0.7), T(c), 0.55)
place(mus, rswell(1.2), T(1690) - 1.2, 0.7)        # true silence 1611-1648, then the swell into the grab
# 1690-1855: grab + snaps
place(mus, hit(34), T(1700), 0.9); beat(T(1700), T(1766), 156, 0.8, False)
for c in (1728, 1766, 1791, 1822):
    place(sfx, fingersnap(), T(c), 1.0); place(mus, lowbrass([BB, BB + 7], 0.6), T(c), 0.6)
place(sfx, growl(1.0, 110), T(1770), 0.45)
# 1855-2082: rip, pin, crawl, lantern, fire
place(mus, braam((22, 29, 34), 2.6), T(1917) - 0.05, 0.8)
beat(T(1855), T(2083), 156, 0.9, True)
place(mus, rswell(0.8), T(2058) - 0.8, 0.6); place(mus, hit(30), T(2062), 0.9)
# 2083-2430: walk-out, winner, split mask, someone will see his face
place(mus, choir([BB + 12, BB + 17, BB + 21], T(2153) - T(2083), 1600), T(2083), 0.55)
place(mus, brass([BB + 12, BB + 19, BB + 24, BB + 28], 1.6), T(2153), 0.7)
place(mus, choir([BB + 15, BB + 22, BB + 27], T(2240) - T(2185), 1800), T(2185), 0.5)
place(mus, drone([BB, BB + 1, BB + 7], T(2431) - T(2240), 380), T(2240), 0.55)
place(mus, waterphone(3.0, 1050, 0.08), T(2317), 1.0); place(mus, braam(), T(2387), 0.55)
# 2431-2605: the question. clock + lone waterphone, bed of fire
place(mus, drone([BB, BB + 12], T(2606) - T(2431), 260), T(2431), 0.45)
for k in range(int((T(2606) - T(2431)) / (bt / 2))): place(sfx, tick_clock(), T(2431) + k * bt / 2, 0.22)
place(mus, waterphone(3.2, 1180), T(2465), 0.9); place(mus, waterphone(2.4, 990), T(2540), 0.8)
# ---------------- SFX ----------------
place(sfx, creak(0.9, 260), T(262), 0.35)
place(sfx, whoosh(0.4), T(860), 0.7); place(sfx, splinter(), T(868), 0.6)                          # the swing hits the empty bed
place(sfx, claws(0.6), T(948) - 0.2, 0.6); place(sfx, claws(0.6), T(978) - 0.2, 0.6)
place(sfx, growl(0.8, 85), T(1008), 0.5)
for k in range(4): place(sfx, claws(0.3), T(1069) + k * 0.12, 0.9); place(sfx, squelch(0.3), T(1072) + k * 0.12, 0.5)
place(sfx, whoosh(0.4), T(1170), 0.7); place(sfx, thunk(), T(1181), 1.0)
place(sfx, step(1.0), T(1241), 0.6); place(sfx, hit(38), T(1260), 0.8)
for c in (1281, 1294, 1309, 1323, 1338): place(sfx, squelch(0.35), T(c), 0.9); place(sfx, whoosh(0.15, 800, 5000), T(c) - 0.15, 0.4)
place(sfx, glasscrack(), T(1366), 1.0); place(sfx, glasscrack(), T(2240), 0.9)
place(sfx, claws(0.4), T(1648), 0.4)
place(sfx, whoosh(0.3), T(1690), 0.6); place(sfx, hit(40), T(1700), 0.6)
place(sfx, rip(0.5), T(1859), 0.8); place(sfx, splinter(), T(1866), 0.6)
place(sfx, whoosh(0.4), T(1905), 0.7); place(sfx, thunk(), T(1917), 1.0); place(sfx, squelch(0.5), T(1920), 0.9)
for k in range(12): place(sfx, claws(0.35), T(1960) + k * 0.36, 0.45)
place(sfx, step(1.0), T(2025), 0.4); place(sfx, step(1.0), T(2033), 0.4)
place(sfx, clank(), T(2045), 0.8); place(sfx, glasscrack(), T(2052), 0.5); place(sfx, whoosh(1.0, 150, 2000), T(2058), 0.9)
place(sfx, roar_fire(T(2606) - T(2060), 0.55), T(2060)); place(sfx, crackle(T(2606) - T(2062), 0.7), T(2062))
for k in range(10): place(sfx, step(1.0), T(2085) + k * 0.5, 0.35)
place(sfx, creak(0.9, 220), T(2098), 0.5)
for k in range(8): place(sfx, step(0.8), T(2281) + k * 0.5, 0.3)
place(sfx, click(), T(2300), 0.6)    # the flashlight clicks on in the trees
for k in range(6): place(sfx, claws(0.2), T(2499) + k * 0.4, 0.3)
place(sfx, growl(1.2, 70), T(2580), 0.35)
def wr(name, x):
    x = np.clip(x, -1, 1); w = wave.open(name, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
mus /= max(1e-6, np.abs(mus).max()) / 0.9; sfx /= max(1e-6, np.abs(sfx).max()) / 0.9
wr('music.wav', mus); wr('sfx.wav', sfx); print('ok', len(mus) / SR)
