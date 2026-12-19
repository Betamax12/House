"""Jason vs the Skinwalker: original synthesized score + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times = story.py frames / 30 (voice: work/voice_tight.wav, 89.84 s; video 2696 frames).
Score (new for this video): D-minor folk horror. A detuned plucked banjo figure over a bowed-fiddle drone and loons for the dock,
a whispering reversed-voice bed for the radio, a 96 bpm stomp-and-clap dirge for the reveal, a 168 bpm thrash-folk fight (double-time
kick/snare, distorted bass, fiddle stabs), a warped hummed lullaby for his mother, heartbeat-only freeze, braams on the claws and
"That's the mistake", anvil hits for the machete, a low cello drag, a D-major banjo + choir "winner", sunrise birds and a soured fiddle,
and a dread drone with lone banjo plucks under the question."""
import numpy as np, wave
exec(open(__file__.replace('audio.py', '_base.py')).read())
mus = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
D = 38   # D2
# ---------------- new instruments ----------------
def banjo(m, d=0.9, bright=0.5):   # Karplus-Strong pluck, slightly detuned
    f = midi(m) * (1 + rng.uniform(-0.004, 0.004)); n = int(d * SR); p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p).astype(np.float32); out = np.zeros(n, np.float32)
    for i in range(n):
        j = i % p; out[i] = buf[j]; buf[j] = 0.5 * (buf[j] + buf[(j + 1) % p]) * (0.994 - 0.01 * (1 - bright))
    return filt(out, 120, 6000) * 0.6
BANJO = {}
def bj(m, d=0.9):
    if (m, d) not in BANJO: BANJO[(m, d)] = banjo(m, d)
    return BANJO[(m, d)]
def fiddle(m, d, slide=0.0, vib=0.006, cut=3200):   # bowed string with slow attack, vibrato and an optional slide in
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m) * (1 + vib * np.sin(2 * np.pi * 5.6 * t)) * (1 + slide * np.exp(-t * 6))
    ph = np.cumsum(f) / SR; s = 2 * (ph % 1) - 1 + 0.3 * (2 * ((ph * 2.003) % 1) - 1)
    s = s * (1 + 0.15 * rng.standard_normal(n) * 0.2)
    return filt((s * np.minimum(1, t / 0.12) * np.minimum(1, ((d - t) / 0.2).clip(0))).astype(np.float32), 200, cut) * 0.35
def loon(d=2.2):
    n = int(d * SR); t = np.arange(n) / SR; f = 620 + 260 * np.sin(np.pi * np.minimum(1, t / (d * 0.6))) * (t < d * 0.6) + 880 * (t >= d * 0.6) * (1 - 0.2 * (t - d * 0.6))
    s = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.01 * np.sin(2 * np.pi * 7 * t))) / SR)
    return (s * np.minimum(1, t / 0.2) * np.minimum(1, ((d - t) / 0.4).clip(0)) * 0.25).astype(np.float32)
def revwhisper(d=1.6):
    w = whisper(d); return w[::-1].copy()
def clap():
    n = int(0.2 * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for dt in (0, 0.011, 0.022): i = int(dt * SR); s[i:] += filt(noise(0.2), 900, 5000)[: n - i] * np.exp(-t[: n - i] * 35)
    return s * 0.6
def anvil():
    n = int(0.6 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((1320, 9), (2215, 12), (3470, 18), (520, 6)))
    return (s * 0.3 + filt(noise(0.6), 2000, 9000) * np.exp(-t * 60) * 0.6).astype(np.float32)
def splashs(d=2.4, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    return ((filt(noise(d), 150, 5000) * (np.minimum(1, t / 0.02) * np.exp(-t * 1.6)) + np.sin(2 * np.pi * np.cumsum(40 + 50 * np.exp(-t * 5)) / SR) * np.exp(-t * 3) * 0.8) * g).astype(np.float32)
def static(d, g=1.0):
    n = int(d * SR); s = filt(noise(d), 600, 7000) * (0.5 + 0.5 * (rng.random(n) > 0.97))
    return (s * g).astype(np.float32)
def snap_wood():
    n = int(0.5 * SR); t = np.arange(n) / SR
    return (filt(noise(0.5), 400, 6000) * np.exp(-t * 30) + filt(noise(0.5), 100, 900) * np.exp(-t * 8) * 0.5).astype(np.float32)
def splinter():
    n = int(0.9 * SR); t = np.arange(n) / SR; s = filt(noise(0.9), 300, 7000) * np.exp(-t * 9)
    for k in range(10): place(s, filt(noise(0.06), 1500, 8000) * np.exp(-np.arange(int(0.06 * SR)) / SR * 60), rng.uniform(0, 0.4))
    return (s + hit(36)[:n] * 0.6).astype(np.float32)
def gurgle(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for k in range(int(d * 14)): place(s, (np.sin(2 * np.pi * rng.uniform(180, 420) * np.arange(int(0.05 * SR)) / SR) * np.exp(-np.arange(int(0.05 * SR)) / SR * 70)).astype(np.float32), rng.uniform(0, d - 0.06), 0.5)
    return filt(s, 100, 1500)
def bird(t0, g=0.2):
    for k in range(3):
        n = int(0.12 * SR); t = np.arange(n) / SR; f = 3200 + 1400 * np.sin(np.pi * t / 0.12) + rng.uniform(-300, 300)
        place(sfx, (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.12)).astype(np.float32), t0 + k * 0.16, g)
def growl(d=0.8, f0=70):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.2 * np.sin(2 * np.pi * 9 * t))
    s = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.6 + 0.4 * rng.random(n)) + filt(noise(d), 200, 1200) * 0.5
    return filt((s * np.sin(np.pi * t / d) ** 0.5).astype(np.float32), 60, 1800) * 0.6
def chomp():
    n = int(0.4 * SR); t = np.arange(n) / SR
    return (filt(noise(0.4), 200, 3000) * np.exp(-t * 18) + np.sin(2 * np.pi * 110 * t) * np.exp(-t * 25)).astype(np.float32) + squelch(0.4)[:n] * 0.7
def laugh_fx(d=2.4):   # breathy, pitched "ha" pulses that slide down
    n = int(d * SR); s = np.zeros(n, np.float32)
    for k in range(int(d / 0.21)):
        m_ = int(0.14 * SR); t = np.arange(m_) / SR; f = 340 * (1 - 0.15 * k / 10) * (1 - 0.3 * t / 0.14)
        place(s, (filt(noise(0.14), 400, 2600) * 0.7 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35) * np.sin(np.pi * t / 0.14), k * 0.21, 1.0)
    return s
# ---------------- A) 0 - 8.6 s: hook: the dock: banjo figure over fiddle drone, loons, bubbles; the radio; names ----------------
place(mus, drone([D, D + 7], T(297), 420), 0, 0.5); place(mus, fiddle(D + 24, T(180), 0.0, 0.004, 2200), 0.2, 0.35)
FIG = [62, 65, 69, 65, 62, 61, 62, 57]   # D minor, with the C# (harmonic minor) twist
for i in range(16): place(mus, bj(FIG[i % 8], 0.7), 0.1 + i * 0.3, 0.5)
place(mus, loon(2.4), 0.8, 0.3); place(mus, revwhisper(1.4), T(89), 0.35); place(mus, revwhisper(1.4), T(142), 0.4)
place(mus, braam((26, 33, 38), 2.4), T(188), 0.8); place(mus, anvil(), T(196), 0.4)
place(mus, rswell(0.8), T(232) - 0.8, 0.5); place(mus, hit(30), T(232), 0.8)
place(mus, braam((27, 34, 39), 2.6), T(258), 1.0); place(mus, fiddle(D + 31, 1.2, 0.04, 0.02), T(262), 0.4)
# ---------------- B) 9.9 - 17.9 s: 4:44 AM: lone banjo + loon; radio whispers; walk to the door ----------------
for i, m in enumerate([62, 61, 57, 58, 57, 53, 50]): place(mus, bj(m, 1.0), T(300) + i * 0.62, 0.45)
place(mus, loon(2.6), T(310), 0.3); place(mus, cluster([62, 63, 68], T(486) - T(353)), T(353), 0.22)
place(mus, revwhisper(1.8), T(397), 0.5); place(mus, revwhisper(1.4), T(430), 0.45)
for k in range(6): place(mus, taiko(46), T(440) + k * 0.62, 0.35 + 0.08 * k)
place(mus, hit(30), T(512), 0.9)
# ---------------- C) 17.9 - 27.6 s: the reveal: 96 bpm stomp-and-clap dirge, fiddle slides ----------------
B96 = 60 / 96
for k in range(int((T(829) - T(538)) / B96)):
    t_ = T(538) + k * B96; place(mus, dkick(), t_, 0.55 if k % 2 == 0 else 0.35)
    if k % 2 == 1: place(mus, clap(), t_, 0.45)
    place(mus, bj([50, 50, 53, 49][k % 4], 0.5), t_ + B96 / 2, 0.3)
for i, (t0, m, d) in enumerate(((T(540), 62, 2.0), (T(600), 65, 2.0), (T(663), 69, 1.8), (T(727), 61, 2.6))): place(mus, fiddle(m, d, 0.05, 0.01), t0, 0.45)
place(mus, sting(), T(675), 0.5); place(mus, braam((26, 33, 37), 2.2), T(749), 0.8)
place(mus, cluster([74, 75, 81], T(833) - T(790)), T(790), 0.35)
# ---------------- D) 27.6 - 41 s: the fight: 168 bpm thrash-folk ----------------
B168 = 60 / 168
def thrash(t0, t1, g=1.0, bass=None):
    bass = bass or [D, D, D + 3, D + 1]
    k = 0; t_ = t0
    while t_ < t1:
        place(mus, dkick(), t_, 0.6 * g); place(mus, hat(k % 4 == 2), t_ + B168 / 2, 0.22 * g)
        if k % 2 == 1: place(mus, snare(), t_, 0.55 * g)
        place(mus, dbass(bass[(k // 4) % len(bass)], B168 * 0.9), t_, 0.55 * g)
        k += 1; t_ += B168
thrash(T(833), T(958), 1.0); place(mus, braam((26, 33, 38), 1.8), T(833), 0.7)
for c in (874, 900): place(mus, stab(74, 0.14), T(c), 0.5)
place(mus, hit(28), T(930), 0.7)
place(mus, drone([D + 12, D + 13], T(1033) - T(958), 900), T(958), 0.4); place(mus, revwhisper(1.0), T(996), 0.5)
place(mus, fiddle(86, 1.2, 0.06, 0.03), T(1000), 0.35)
thrash(T(1047), T(1235), 1.0, [D, D + 1, D, D + 6])
for c in (1047, 1068, 1160, 1180): place(mus, stab(74 if c % 2 else 77, 0.14), T(c), 0.55)
place(mus, braam((26, 32, 38), 2.4), T(1180), 1.0)
# ---------------- E) 41 - 57 s: his mother: warped hummed lullaby; the freeze (heartbeat only); the claws ----------------
place(mus, rswell(1.0), T(1258) - 1.0, 0.5)
LUL = [69, 72, 74, 72, 69, 67, 65, 64, 65, 67, 69, 69]
for i, m in enumerate(LUL): place(mus, ghostbox(m, 1.6, 0.03), T(1262) + i * 0.48, 0.4)
place(mus, choir([62, 65, 69], T(1425) - T(1300)), T(1300), 0.25)
for k in range(9): place(mus, heart(1.0), T(1425) + k * 0.95, 0.7)
place(mus, glasstone(86, T(1526) - T(1440)), T(1440), 0.4)
place(mus, braam((26, 33, 39), 2.8), T(1526), 1.1); place(mus, scrape(1.0, 2400), T(1572), 0.5)
place(mus, cluster([62, 63, 64], T(1712) - T(1590)), T(1590), 0.3)
for k in range(4): place(mus, heart(0.8), T(1666) + k * 0.8, 0.5)
place(mus, ghostbox(69, 1.6, 0.1), T(1719), 0.35); place(mus, ghostbox(65, 1.6, 0.12), T(1747), 0.35)
# ---------------- F) 59.7 - 75.5 s: "That's the mistake": silence, then the throat, the floor, the machete ----------------
place(mus, braam((26, 33, 38), 3.0), T(1802), 1.1)
place(mus, riser(1.4, 200, 2600), T(1887) - 1.4, 0.4); place(mus, hit(24), T(1937), 1.0)
thrash(T(1937), T(2265), 0.9, [D, D, D + 1, D - 2])
for c in (1966, 1990, 2016, 2057, 2081, 2100, 2124, 2148, 2195, 2210, 2225, 2240): place(mus, anvil(), T(c), 0.5)
for c, m in ((2100, 74), (2124, 77), (2148, 70)): place(mus, fiddle(m, 0.6, 0.05, 0.02), T(c), 0.4)
# ---------------- G) 75.5 - 80 s: the drag (low cello), the splash, WINNER (D major banjo + choir) ----------------
for k in range(5): place(mus, cello([D, D + 1, D, D - 2, D - 5][k], 0.8), T(2265) + k * 0.6, 0.6)
place(mus, hit(26), T(2318), 0.6)
for i, m in enumerate([62, 66, 69, 74, 69, 74, 78]): place(mus, bj(m, 0.8), T(2336) + i * 0.18, 0.5)
place(mus, choir([62, 66, 69, 74], 2.2), T(2340), 0.5); place(mus, brass([50, 54, 57], 1.4), T(2357), 0.45)
# ---------------- H) 80 - 89.8 s: sunrise: birds, a pastoral fiddle that turns sour; the question: dread drone + lone banjo ----------------
for i, (m, d) in enumerate(((74, 1.0), (76, 0.6), (78, 1.4), (76, 0.8), (74, 1.6))): place(mus, fiddle(m, d, 0.0, 0.008), T(2410) + sum(x[1] for x in ((74, 1.0), (76, 0.6), (78, 1.4), (76, 0.8), (74, 1.6))[:i]), 0.3)
place(mus, fiddle(73, 1.6, -0.03, 0.03), T(2470), 0.4); place(mus, sting(), T(2473), 0.5)
place(mus, drone([D, D + 1, D + 7], T(2696) - T(2497), 380), T(2497), 0.5)
for i, m in enumerate([62, 61, 57, 62, 61, 57, 58, 57]): place(mus, bj(m, 1.0), T(2500) + i * 1.25, 0.4)
place(mus, revwhisper(1.6), T(2562), 0.35); place(mus, braam((26, 33, 38), 2.4), T(2661), 0.6)
# ---------------- SFX ----------------
place(sfx, wind(T(2696), 200, 900), 0, 0.12)
place(sfx, gurgle(2.5), 0.2, 0.5); place(sfx, splashs(1.5, 0.4), 1.4, 0.3)
place(sfx, static(T(486) - T(89), 1.0) * 0.4, T(89), 0.25)
for k in range(8): place(sfx, step(1.0), T(356) + k * 0.24, 0.35)
for k in range(5): place(sfx, step(1.0), T(488) + k * 0.24, 0.4)
place(sfx, knock() * 2, T(512), 0.9); place(sfx, snap_wood(), T(512), 0.6); place(sfx, creak(0.8, 240), T(514), 0.5)
for k in range(4): place(sfx, step(1.1), T(520) + k * 0.26, 0.4)
place(sfx, creak(0.5, 420), T(749), 0.6); place(sfx, snap_wood(), T(750), 0.4); place(sfx, snap_wood(), T(753), 0.4)
place(sfx, growl(1.0, 60), T(833), 0.6)
for k in range(int((T(925) - T(874)) / 0.13)): place(sfx, paw(), T(874) + k * 0.13, 0.6)
place(sfx, whoosh(0.4, 300, 3000), T(926), 0.7)
place(sfx, creak(0.7, 380), T(1000), 0.35); place(sfx, growl(0.6, 90), T(1012), 0.4)
place(sfx, whoosh(0.3), T(1037), 0.5); place(sfx, hit(40), T(1047), 0.6); place(sfx, chomp(), T(1068), 0.9); place(sfx, spray(0.8), T(1070), 0.5)
place(sfx, whoosh(0.5, 200, 2500), T(1160), 0.7); place(sfx, splinter(), T(1180), 1.0); place(sfx, rubble(), T(1182), 0.5)
place(sfx, bones(0.6), T(1240), 0.4); place(sfx, rip(0.5), T(1258), 0.5)
for k in range(6): place(sfx, step(0.6), T(1322) + k * 0.4, 0.25)
place(sfx, whoosh(0.3, 600, 6000), T(1572), 0.8); place(sfx, rip(0.4), T(1580), 0.9); place(sfx, spray(1.0), T(1582), 0.7)
for k in range(6): place(sfx, drip(), T(1640) + k * 0.4, 0.4)
place(sfx, laugh_fx(2.4), T(1719), 0.55)
for k in range(4): place(sfx, step(1.2), T(1834) + k * 0.28, 0.45)
place(sfx, whoosh(0.3), T(1887), 0.6); place(sfx, squelch(0.3), T(1898), 0.6); place(sfx, growl(0.5, 120), T(1900), 0.4)
place(sfx, splinter(), T(1937), 1.0); place(sfx, splashs(1.6, 0.8), T(1940), 0.6)
for c in (1966, 1990, 2016, 2057, 2081, 2100, 2124, 2148, 2195, 2210, 2225, 2240): place(sfx, squelch(0.35), T(c), 0.8); place(sfx, whoosh(0.2, 500, 4000), T(c) - 0.2, 0.4)
for k in range(10): place(sfx, step(1.0), T(2268) + k * 0.3, 0.35); place(sfx, rustle(0.3), T(2268) + k * 0.3, 0.25)
place(sfx, whoosh(0.5, 200, 2000), T(2306), 0.6); place(sfx, splashs(2.4, 1.0), T(2316), 0.9)
for t0 in (80.5, 81.6, 82.9, 84.4, 86.0, 87.9): bird(t0, 0.15)
for k in range(10): place(sfx, paw(), T(2470) + k * 0.066, 0.4)
place(sfx, growl(1.2, 55), T(2600), 0.35)
def wr(name, x):
    x = np.clip(x, -1, 1); w = wave.open(name, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
mus /= max(1e-6, np.abs(mus).max()) / 0.9; sfx /= max(1e-6, np.abs(sfx).max()) / 0.9
wr('music.wav', mus); wr('sfx.wav', sfx); print('ok', len(mus) / SR)
