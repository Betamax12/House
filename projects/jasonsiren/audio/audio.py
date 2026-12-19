"""Jason vs Siren Head: original synthesized score + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times = story.py frames / 30 (voice: work/voice_tight.wav, 70.47 s; video 2130 frames).
Score (new for this video): E-Phrygian air-raid dread (sub drone, warbling civil-defence wail pad, distant stomps), a cracked
camp-PA music box with crickets for 3:13 AM, a 78 bpm industrial march (anvil, taiko, low brass, chain rattle) for the reveal,
a 140 bpm industrial breakbeat with distorted saw bass and brass stabs for the fight (static drop-out at the speakers), a choir
cluster for the scream, dead silence after the wire, a tape-stop fall, an E-major brass fanfare and a crackling-radio ending."""
import numpy as np, wave
exec(open(__file__.replace('audio.py', '_base.py')).read())
mus = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
# ---------------- new instruments ----------------
def wail(d, f0=330, f1=520, rate=0.18):   # civil-defence siren: slow rising/falling glide, two detuned rotors
    n = int(d * SR); t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (0.5 - 0.5 * np.cos(2 * np.pi * rate * t))
    s = sum(np.sign(np.sin(2 * np.pi * np.cumsum(f * k) / SR)) * a for k, a in ((1.0, 1.0), (1.007, 0.8), (2.0, 0.25)))
    return (filt(s.astype(np.float32), 200, 2400) * env(n, d * 0.2, d * 0.3)).astype(np.float32) * 0.35
def anvil():
    n = int(0.6 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((1320, 9), (2215, 12), (3470, 18), (520, 6)))
    return (s * 0.3 + filt(noise(0.6), 2000, 9000) * np.exp(-t * 60) * 0.6).astype(np.float32)
def dsaw(m, d, cut=900):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(2 * ((midi(m) * (1 + dt) * t) % 1) - 1 for dt in (-0.008, 0.0, 0.009)) / 3
    s = np.tanh(3.0 * s) * np.minimum(1, t / 0.005) * np.minimum(1, ((d - t) / 0.02).clip(0))
    return filt(s.astype(np.float32), 30, cut) * 0.7
def static(d, g=1.0):
    n = int(d * SR); s = filt(noise(d), 600, 7000) * (0.5 + 0.5 * (rng.random(n) > 0.97))
    return (s * g).astype(np.float32)
def crackle(d):
    n = int(d * SR); s = np.zeros(n, np.float32)
    for i in rng.integers(0, n - 200, int(d * 40)): s[i:i + 200] += rng.uniform(-1, 1) * np.exp(-np.arange(200) / 30.0)
    return filt(s, 800, 8000) + filt(noise(d), 1500, 5000) * 0.08
def cricket(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 4300 * t) * ((np.sin(2 * np.pi * 28 * t) > 0.3)) * ((t % 0.9) < 0.3)
    return (s * 0.15).astype(np.float32)
def splashs(d=2.4):
    n = int(d * SR); t = np.arange(n) / SR
    return (filt(noise(d), 150, 5000) * (np.minimum(1, t / 0.02) * np.exp(-t * 1.6)) + np.sin(2 * np.pi * np.cumsum(40 + 50 * np.exp(-t * 5)) / SR) * np.exp(-t * 3) * 0.8).astype(np.float32)
def glass(d=1.2):
    n = int(d * SR); s = filt(noise(d), 3000, 12000) * np.exp(-np.arange(n) / SR * 5)
    for k in range(14): place(s, glasstone(int(rng.integers(88, 100)), 0.4) * 0.5, rng.uniform(0, d * 0.6))
    return s.astype(np.float32)
def zap(d=0.6):
    n = int(d * SR); t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * (120 + 40 * rng.standard_normal(n).cumsum() / 200) * t)) * (rng.random(n) > 0.4)
    return filt(s.astype(np.float32), 300, 8000) * np.exp(-t * 4).astype(np.float32) * 0.6
def snap_wood():
    n = int(0.5 * SR); t = np.arange(n) / SR
    return (filt(noise(0.5), 400, 6000) * np.exp(-t * 30) + filt(noise(0.5), 100, 900) * np.exp(-t * 8) * 0.5).astype(np.float32)
def stomp(g=1.0):
    return (hit(28) * 0.9 + np.pad(rubble(), (0, max(0, int(1.6 * SR) - len(rubble()))))[:int(1.6 * SR)] * 0.3).astype(np.float32) * g
E = 40   # E2
# ---------------- A) 0 - 8.9 s: hook: dread drone, stomps, distant wail; names / VS ----------------
place(mus, drone([28, 35, 41], T(267), 380), 0, 0.55); place(mus, sub(28, T(267)), 0, 0.4)
place(mus, wail(T(166) - T(70), 260, 380, 0.12), T(70), 0.35)
place(mus, braam((28, 35, 40), 2.4), T(2), 0.6)
for c in (88, 132): place(mus, taiko(42), T(c), 0.8)
place(mus, rswell(1.0), T(166) - 1.0, 0.6); place(mus, braam((28, 35, 41), 2.0), T(166), 0.9)
place(mus, hit(32), T(208), 0.8); place(mus, brass([52, 53], 0.6), T(208), 0.5)
place(mus, braam((29, 36, 41), 2.4), T(234), 1.0); place(mus, scrape(1.0, 1500), T(236), 0.3)
# ---------------- B) 8.9 - 18.8 s: 3:13 AM: cracked camp-PA music box, crickets; the dead siren starts ----------------
MB = [76, 77, 79, 76, 74, 72, 71, 72, 74, 76, 77, 74, 71, 69, 68, 64]
for i, m in enumerate(MB): place(mus, ghostbox(m, 1.4, 0.03), T(270) + i * 0.6, 0.35)
place(mus, cricket(T(564) - T(270)), T(270), 0.25)
for i in range(6): place(mus, tuba([28, 28, 29, 28, 31, 29][i], 0.6), T(320) + i * 0.75, 0.45)   # the drag: slow tuba feet
place(mus, wail(T(507) - T(399), 330, 560, 0.2), T(399), 0.55); place(mus, hit(30), T(399), 0.6)
place(mus, cluster([64, 65, 71], T(563) - T(453)), T(453), 0.3); place(mus, sub(28, T(563) - T(453)), T(453), 0.5)
# ---------------- C) 18.8 - 28.3 s: the reveal: 78 bpm industrial march; "help me" ----------------
b = 60 / 78; t = T(564); k = 0
while t < T(850):
    if k % 2 == 0: place(mus, taiko(46), t, 0.7)
    if k % 4 == 2: place(mus, anvil(), t, 0.25)
    if k % 8 == 0: place(mus, lowbrass([28, 35], b * 3.5), t, 0.45)
    t += b; k += 1
place(mus, wail(T(772) - T(662), 300, 470, 0.25), T(662), 0.4)
place(mus, rswell(1.0), T(744) - 1.0, 0.5); place(mus, whisper(1.0), T(744), 0.4)
place(mus, braam((28, 35, 40), 2.4), T(774), 0.9)
place(mus, riser(1.6, 200, 2500), T(850) - 1.6, 0.4)
# ---------------- D) 28.3 - 46.1 s: the fight: 140 bpm industrial breakbeat ----------------
BB = [E, E, E + 1, E, E + 3, E + 1, E, E - 2]
def breakbeat(t0, t1, g=1.0):
    b = 60 / 140 / 2; t = t0; k = 0
    while t < t1:
        st = k % 16
        if st in (0, 6, 10): place(mus, dkick(), t, 0.8 * g)
        if st in (4, 12): place(mus, metal(0.18), t, 0.45 * g); place(mus, snare(), t, 0.4 * g)
        if st % 2 == 1: place(mus, hat(), t, 0.15 * g)
        if st % 4 == 0: place(mus, dsaw(BB[(k // 4) % 8], b * 3.6), t, 0.55 * g)
        t += b; k += 1
breakbeat(T(850), T(1149))
for c in (905, 1046): place(mus, brass([52, 53, 59], 0.4), T(c), 0.6)
place(mus, static(T(1212) - T(1149), 1.0), T(1149), 0.25)            # the speakers open: the music drops to static
place(mus, drone([28, 29], T(1248) - T(1149), 300), T(1149), 0.5)
place(mus, hit(26), T(1212), 0.9); place(mus, scrape(1.0, 2200), T(1214), 0.35)
breakbeat(T(1248), T(1383), 1.1)
for c in (1294, 1315, 1341): place(mus, brass([52, 58], 0.3), T(c), 0.55)
# ---------------- E) 46.1 - 58.4 s: the fall, the landing, the climb, the scream ----------------
place(mus, riser(T(1461) - T(1383), 3000, 200), T(1383), 0.5)      # falling: a descending riser
place(mus, hit(28), T(1461), 1.0); place(mus, braam((28, 35, 40), 2.0), T(1461), 0.8)
b = 60 / 100; t = T(1497); k = 0
while t < T(1554):
    place(mus, taiko(50), t, 0.6); place(mus, dsaw([E, E + 1][k % 2], b * 0.9), t, 0.4); t += b; k += 1
place(mus, choir([64, 65, 71, 72], T(1690) - T(1554)), T(1554), 0.6); place(mus, cluster([76, 77, 83], T(1690) - T(1554)), T(1554), 0.35)
breakbeat(T(1671), T(1730), 1.0)
# ---------------- F) 58.4 - 64.1 s: the wire: silence; the fall into the lake ----------------
place(mus, hit(24), T(1730), 0.9)
place(mus, buzz(T(1824) - T(1752), 60), T(1752), 0.05)
place(mus, rswell(1.2), T(1824) - 1.2, 0.5); place(mus, braam((28, 35, 40), 3.0), T(1832), 1.0)
place(mus, hit(22), T(1898), 1.0)
# ---------------- G) 64.1 - 71 s: winner fanfare; the radio ----------------
for i, (ms, d) in enumerate((([52, 56, 59], 0.3), ([52, 56, 59], 0.3), ([57, 61, 64], 0.5), ([59, 63, 66], 1.4))):
    place(mus, brass(ms, d), T(1922) + [0, 0.32, 0.64, 1.2][i], 0.7)
place(mus, taiko(46), T(1946), 0.8)
place(mus, drone([28, 35], T(2130) - T(1973), 360), T(1973), 0.45)
for i, m in enumerate([76, 74, 72, 71, 69, 68, 64]): place(mus, ghostbox(m - 12 * (i > 4), 1.2, 0.05), T(2042) + i * 0.38, 0.3)
place(mus, hit(26), T(2093), 0.8); place(mus, wail(1.2, 300, 420, 0.4), T(2093), 0.35)
# ---------------- SFX ----------------
place(sfx, wind(T(2130), 200, 900), 0, 0.15)
for c in (88, 132): place(sfx, stomp(1.0), T(c), 0.9)
place(sfx, step(1.4), T(30), 0.3)
for k in range(8): place(sfx, step(0.9), T(330) + k * 0.36, 0.35); place(sfx, rustle(0.3), T(330) + k * 0.36, 0.2)  # drag
place(sfx, creak(0.9, 260), T(420), 0.25)
for k in range(5): place(sfx, stomp(0.6), T(580) + k * 0.95, 0.55); place(sfx, snap_wood(), T(585) + k * 0.95, 0.25)
place(sfx, whoosh(0.4, 300, 3000), T(813), 0.5)                   # machete up
for k in range(2): place(sfx, stomp(0.7), T(856) + k * 0.4, 0.6)
place(sfx, whoosh(0.9, 150, 2500), T(880), 0.9); place(sfx, hit(34), T(905), 1.0)   # the swat
for c in (920, 935, 948): place(sfx, snap_wood(), T(c), 0.9)
place(sfx, hit(40), T(972), 0.7); place(sfx, rubble(), T(972), 0.4)
for k in range(3): place(sfx, stomp(0.6), T(965) + k * 0.6, 0.55)
place(sfx, step(1.2), T(1015), 0.4); place(sfx, step(1.2), T(1025), 0.4)
place(sfx, whoosh(0.5, 200, 2000), T(1036), 0.6); place(sfx, hit(50), T(1046), 0.6); place(sfx, creak(0.6, 400), T(1048), 0.4)
place(sfx, whoosh(1.4, 120, 1800), T(1062), 0.6)
place(sfx, static(T(1212) - T(1180), 1.0), T(1180), 0.7)
place(sfx, metal(0.3), T(1212), 0.6)
for c in (1294, 1315, 1341):
    place(sfx, whoosh(0.25, 600, 6000), T(c) - 0.2, 0.5); place(sfx, metal(0.2), T(c), 0.8); place(sfx, squelch(0.4), T(c), 0.8)
place(sfx, scream(0.9, 300), T(1300), 0.35)
place(sfx, whoosh(T(1461) - T(1383), 150, 2500), T(1383), 0.7)
place(sfx, stomp(1.0), T(1461), 1.0)
for k in range(8): place(sfx, step(0.8), T(1500) + k * 0.4, 0.3); place(sfx, creak(0.2, 500), T(1500) + k * 0.4, 0.15)
place(sfx, scream(T(1690) - T(1554), 380), T(1554), 0.7); place(sfx, wail(T(1690) - T(1554), 500, 900, 0.8), T(1554), 0.5)
place(sfx, glass(1.6), T(1638), 0.9)
place(sfx, whoosh(0.3, 600, 6000), T(1722), 0.5); place(sfx, metal(0.2), T(1730), 0.8); place(sfx, zap(0.9), T(1730), 0.8)
place(sfx, creak(1.5, 180), T(1832), 0.5); place(sfx, whoosh(2.0, 80, 1200), T(1840), 0.7)
place(sfx, step(1.4), T(1868), 0.6)
place(sfx, splashs(2.6), T(1898), 1.0)
place(sfx, whoosh(0.3, 400, 4000), T(1946), 0.4)
place(sfx, crackle(T(2130) - T(2016)), T(2016), 0.6); place(sfx, static(0.6), T(2016), 0.4)
def save(p, x):
    x = np.clip(x / max(1e-6, np.abs(x).max()) * 0.9, -1, 1)
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
save('audio/music.wav', mus); save('audio/sfx.wav', sfx); print('music + sfx', DUR, 's')
