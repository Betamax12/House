"""Jason vs the Wrong Turn killers: original synthesized score + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times = story.py frames / 30 (voice: work/voice_tight.wav, 85.39 s; video 2562 frames).
Score (new for this video): E-minor "Southern gothic": a slow bottleneck-slide guitar blues over a bowed saw and night insects; a twanging jaw harp
motif for the brothers (one figure each); washboard + spoons + stomp groove under the trap line; a 150 bpm swamp-metal fight (palm-muted
distorted E chugs, double kick, washboard, slide screams on every hit); dead air + a single slide note for the silence in the cabin;
a pump-organ E-major "Winner"; and the lone slide guitar + insects under the question."""
import numpy as np, wave
exec(open(__file__.replace('audio.py', '_base.py')).read())
exec(open(__file__.replace('audio.py', '_toby_inst.py')).read())
mus = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
E1 = 28   # E1 (midi)
# ---------------- new instruments ----------------
def ks(f0, d, bright=0.5, glide=None):
    """Karplus-Strong plucked string; optional glide (target freq) for a bottleneck slide."""
    n = int(d * SR); out = np.zeros(n, np.float32)
    per = SR / f0; L = int(per) + 2; buf = (rng.random(L) * 2 - 1).astype(np.float32) * 0.8
    pos = 0.0; last = 0.0
    for i in range(n):
        f = f0 if glide is None else f0 * (glide / f0) ** min(1.0, i / (n * 0.35))
        p = SR / f; j = int(pos) % L; k = int(pos - p) % L
        v = buf[k]; nv = (v * (0.5 + bright * 0.5) + last * (0.5 - bright * 0.5)) * 0.996
        buf[j] = nv; last = v; out[i] = v; pos += 1
    return out
def slide(m0, m1, d=1.2, g=1.0):
    s = ks(midi(m0), d, 0.7, midi(m1)) + 0.4 * ks(midi(m0 + 12), d, 0.5, midi(m1 + 12))
    return filt(np.tanh(1.6 * s).astype(np.float32), 90, 4200) * 0.5 * g
def jawharp(m, d=0.5):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m)
    s = np.sign(np.sin(2 * np.pi * f * t)) * 0.5 + np.sin(2 * np.pi * f * t)
    fo = 600 + 1400 * (0.5 + 0.5 * np.sin(2 * np.pi * (2.5 / d) * t))          # the 'boing' formant sweep
    s = s * (0.5 + 0.5 * np.sin(2 * np.pi * fo * t / 7))
    return filt((s * env(n, 0.003, d * 0.6)).astype(np.float32), 120, 3500) * 0.35
def washboard(d=0.09):
    n = int(d * SR); t = np.arange(n) / SR
    return (filt(noise(d), 2500, 9000) * (np.abs(np.sin(2 * np.pi * 180 * t)) ** 3) * np.exp(-t * 30)).astype(np.float32) * 0.6
def spoons():
    n = int(0.06 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 120) + np.sin(2 * np.pi * 2730 * t) * np.exp(-t * 150) * 0.6).astype(np.float32) * 0.4
def stomp():
    n = int(0.4 * SR); t = np.arange(n) / SR; f = 60 + 70 * np.exp(-t * 25)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10) + filt(noise(0.4), 200, 1500) * np.exp(-t * 40) * 0.5).astype(np.float32) * 0.9
def chug(m, d=0.14):
    n = int(d * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    for mm in (m, m + 7, m + 12):
        for dt in (-0.06, 0.06): out += (2 * ((midi(mm + dt) * t) % 1) - 1).astype(np.float32)
    return filt(np.tanh(5 * out / 6).astype(np.float32) * env(n, 0.002, d * 0.5).astype(np.float32), 70, 2400) * 0.4
def saw_bow(m, d):   # bowed musical saw: pure sine with a slow wide vibrato
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m) * (1 + 0.018 * np.sin(2 * np.pi * 5 * t) * np.minimum(1, t / 1.0))
    return fade((np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4).astype(np.float32), min(0.8, d / 3), min(0.8, d / 3))
def organ(ms, d):
    n = int(d * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    for m in ms:
        for h, a in ((1, 1.0), (2, 0.5), (3, 0.3), (4, 0.2), (6, 0.1)): out += (a * np.sin(2 * np.pi * midi(m) * h * t)).astype(np.float32)
    return fade(out / (2.1 * len(ms)) * (1 + 0.05 * np.sin(2 * np.pi * 6 * t)).astype(np.float32), 0.08, 0.6)
def insects(t0, t1, g=0.1):
    d = t1 - t0; n = int(d * SR); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 4700 * t) * (np.sin(2 * np.pi * 31 * t) > 0.3) * (np.sin(2 * np.pi * 0.9 * t) > -0.2)).astype(np.float32)
    s += (np.sin(2 * np.pi * 3600 * t) * (np.sin(2 * np.pi * 17 * t + 1) > 0.5) * 0.6).astype(np.float32)
    place(sfx, s * g, t0)
def handbell(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((880, 1.0, 2.0), (2140, 0.6, 3.0), (3520, 0.4, 4.5), (1330, 0.4, 2.5)))
    return (s * 0.35 * np.minimum(1, t / 0.002)).astype(np.float32)
def twang():
    n = int(0.45 * SR); t = np.arange(n) / SR; f = 140 * (1 + 0.4 * np.exp(-t * 30))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * (1 + 0.5 * np.sin(2 * np.pi * 30 * t)) + filt(noise(0.45), 1500, 6000) * np.exp(-t * 60) * 0.3).astype(np.float32) * 0.6
def arrowfly(d=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    return (filt(noise(d), 1800, 6000) * np.sin(np.pi * t / d) * (0.6 + 0.4 * np.sin(2 * np.pi * 40 * t))).astype(np.float32) * 0.5
def trapsnap():
    n = int(0.6 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((780, 12), (1630, 16), (2970, 22), (4400, 30)))
    return (s * 0.25 + filt(noise(0.6), 1500, 9000) * np.exp(-t * 50) + hit(42)[:n] * 0.5).astype(np.float32)
def doorslam():
    n = int(0.8 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * np.cumsum(70 + 40 * np.exp(-t * 20)) / SR) * np.exp(-t * 8) + filt(noise(0.8), 150, 2500) * np.exp(-t * 18) * 0.8).astype(np.float32)
def hillbilly_laugh(d=1.4, f0=210):
    n = int(d * SR); t = np.arange(n) / SR
    f = f0 * (1 + 0.25 * (np.sin(2 * np.pi * 4.2 * t) > 0)) * (1 + 0.05 * np.sin(2 * np.pi * 7 * t))
    s = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (np.sin(2 * np.pi * 4.2 * t) > -0.4)
    return filt(s.astype(np.float32), 250, 2200) * np.exp(-t * 0.8).astype(np.float32) * 0.35
def fight(t0, t1, bpm=150, g=1.0):
    bt = 60 / bpm; n = int((t1 - t0) / (bt / 4))
    riff = [E1 + 12, E1 + 12, E1 + 12, E1 + 15, E1 + 12, E1 + 12, E1 + 18, E1 + 17]
    for i in range(n):
        t = t0 + i * bt / 4; j = i % 16
        if j % 2 == 0: place(mus, dkick(), t, 0.7 * g)
        if j in (4, 12): place(mus, snare(), t, 0.7 * g)
        if j % 2 == 1: place(mus, washboard(), t, 0.5 * g)
        if j % 2 == 0: place(mus, chug(riff[(i // 2) % 8], bt * 0.45), t, 0.55 * g)
        if j == 0 and (i // 16) % 4 == 3: place(mus, slide(E1 + 31, E1 + 36, 0.9), t, 0.4 * g)
def groove(t0, t1, bpm=96, g=1.0):
    bt = 60 / bpm; n = int((t1 - t0) / (bt / 2))
    for i in range(n):
        t = t0 + i * bt / 2; j = i % 8
        if j in (0, 4): place(mus, stomp(), t, 0.7 * g)
        if j in (2, 6): place(mus, spoons(), t, 0.6 * g); place(mus, spoons(), t + bt / 4, 0.35 * g)
        place(mus, washboard(), t, 0.3 * g)
        if j == 0: place(mus, tuba(E1 + 12 + (3 if (i // 8) % 2 else 0), bt * 0.9), t, 0.4 * g)
# ---------------- score ----------------
# 0-675: the walk in: slide blues in E minor over a bowed saw and insects; jaw harp for each brother
insects(0, T(2562), 0.06)
for t0, (a, b), d in ((0.2, (52, 55), 1.6), (2.4, (55, 52), 1.2), (4.1, (47, 52), 2.0), (6.6, (52, 50), 1.4), (8.4, (50, 47), 2.0)): place(mus, slide(a, b, d), t0, 0.8)
place(mus, saw_bow(76, 9.5), 0.5, 0.35); place(mus, drone([E1 + 12, E1 + 19], T(675)), 0, 0.3)
place(mus, braam((E1, E1 + 7, E1 + 12), 2.4), T(303), 0.7); place(mus, rswell(1.2), T(303) - 1.2, 0.5)
place(mus, braam((E1 + 1, E1 + 8, E1 + 13), 2.2), T(377), 0.6)
for c, ms in ((440, [52, 55, 52, 59]), (470, [47, 47, 50, 47]), (501, [55, 58, 55, 54])):
    for k, m in enumerate(ms): place(mus, jawharp(m, 0.22), T(c) + k * 0.2, 0.8)
groove(T(533), T(675), 96, 0.8)
place(mus, slide(59, 64, 1.0), T(587), 0.6); place(mus, slide(64, 59, 1.2), T(630), 0.5)
# 675-1015: the trap line: groove drops out at the wire; the bell; three arrows; Three Finger's laugh over jaw harp
place(mus, cluster([E1 + 24, E1 + 25, E1 + 31], T(752) - T(700)), T(700), 0.35)
for c in (774, 812, 840): place(mus, stab(E1 + 24), T(c), 0.6); place(mus, hit(36), T(c), 0.4)
for k in range(6): place(mus, jawharp([52, 55, 52, 50, 52, 47][k], 0.24), T(871) + k * 0.26, 0.7)
groove(T(954), T(1015), 96, 0.9)
# 1015-1675: the fight: 150 bpm swamp metal; slide screams on the big hits
place(mus, rswell(1.0), T(1015) - 1.0, 0.6)
fight(T(1015), T(1660), 150, 1.0)
for c in (AX_ := 1087, 1240, 1472, 1610): place(mus, slide(E1 + 36, E1 + 31, 0.8), T(c), 0.7); place(mus, braam((E1, E1 + 7, E1 + 12), 1.6), T(c), 0.5)
place(mus, lowbrass([E1 + 12, E1 + 19], 1.0), T(1292), 0.5); place(mus, lowbrass([E1 + 12, E1 + 19], 1.0), T(1648), 0.5)
# 1675-1797: the run to the cabin, the door; then silence (one slide note, insects only)
groove(T(1675), T(1745), 112, 0.9)
place(mus, slide(52, 51, 2.2), T(1770), 0.35)
for k in range(3): place(sfx, heart(0.7), T(1765) + k * 0.8, 0.5)
# 1797-2214: the hatchet through the wall; the empty quiver; the arrows out, one by one; given back
place(mus, braam((E1, E1 + 6, E1 + 12), 2.2), T(1862), 0.8)
fight(T(1866), T(2000), 150, 0.8)
place(mus, cluster([E1 + 24, E1 + 27, E1 + 30], T(2075) - T(1966)), T(1966), 0.4)
for c in (2100, 2125, 2148): place(mus, stab(E1 + 24 + (c - 2100) // 25), T(c), 0.6); place(mus, hit(38), T(c), 0.4)
place(mus, rswell(0.8), T(2182) - 0.8, 0.6); place(mus, braam((E1, E1 + 7, E1 + 15), 2.0), T(2182), 0.8)
# winner: pump organ, E major
place(mus, organ([52, 56, 59, 64], 2.4), T(2216), 0.8); place(mus, brass([E1 + 24, E1 + 28, E1 + 31], 1.0), T(2239), 0.6)
place(mus, organ([52, 56, 59], 2.6), T(2290), 0.5)
# the question: lone slide guitar + insects
for t0, (a, b), d in ((T(2361), (52, 55), 1.5), (T(2420), (55, 52), 1.5), (T(2470), (47, 52), 2.0), (T(2525), (52, 47), 1.2)): place(mus, slide(a, b, d), t0, 0.6)
place(mus, saw_bow(71, T(2562) - T(2361) - 0.2), T(2361), 0.25)
# ---------------- SFX ----------------
for k in range(int(T(690) / 0.6)): place(sfx, step(0.8), 0.3 + k * 0.6, 0.3)
place(sfx, twang(), T(696), 0.5); place(sfx, rustle(0.4), T(696), 0.4)
place(sfx, handbell(2.2), T(722), 0.7); place(sfx, handbell(1.6), T(733), 0.5); place(sfx, clang(), T(724), 0.2)
for r, h in zip((766, 804, 832), (774, 812, 840)):
    place(sfx, twang(), T(r), 0.6); place(sfx, arrowfly(T(h) - T(r) + 0.05), T(r), 0.6); place(sfx, thunk(), T(h), 0.9); place(sfx, squelch(0.3), T(h) + 0.02, 0.5)
place(sfx, hillbilly_laugh(1.6), T(875), 0.7); place(sfx, hillbilly_laugh(1.2, 240), T(915), 0.6)
for k in range(int((T(1056) - T(958)) / 0.55)): place(sfx, step(0.9), T(958) + k * 0.55, 0.35)
place(sfx, rustle(0.6), T(1016), 0.5)
for k in range(8): place(sfx, step(1.1), T(1018) + k * 0.2, 0.5)
place(sfx, whoosh(0.4, 200, 2500), T(1087) - 0.35, 0.7); place(sfx, chop(), T(1087), 1.0); place(sfx, fingersnap(), T(1090), 0.5)
place(sfx, whoosh(0.3, 400, 4000), T(1240) - 0.3, 0.8)
for d_ in (0, 0.04): place(sfx, chop(), T(1240) + d_, 0.9)
place(sfx, spray(0.9), T(1242), 0.6); place(sfx, growl(0.6, 80), T(1246), 0.3)
place(sfx, thunk(), T(1270), 0.5); place(sfx, hit(34), T(1301), 0.8)
for k in range(5): place(sfx, step(1.2), T(1322) + k * 0.15, 0.5)
place(sfx, hit(40), T(1362), 0.6); place(sfx, hillbilly_laugh(0.8, 300), T(1365), 0.5)
place(sfx, whoosh(0.2, 800, 5000), T(1468), 0.6); place(sfx, clank(), T(1472), 0.5)
place(sfx, whoosh(0.8, 150, 2000), T(1548), 0.8); place(sfx, hit(36), T(1598), 0.8); place(sfx, thunk(), T(1598), 0.6)
place(sfx, trapsnap(), T(1610), 1.0); place(sfx, fingersnap(), T(1612), 0.8); place(sfx, squelch(0.5), T(1613), 0.6)
place(sfx, thunk(), T(1666), 0.6)
for k in range(10): place(sfx, step(1.1), T(1668) + k * 0.18, 0.45)
place(sfx, squelch(0.4), T(1712), 0.7); place(sfx, rip(0.4), T(1712), 0.5)
place(sfx, doorslam(), T(1730), 0.9); place(sfx, creak(0.4, 260), T(1738), 0.4); place(sfx, knock(), T(1742), 0.4)
for k in range(5): place(sfx, step(0.9), T(1726) + k * 0.6, 0.25)
place(sfx, breath(1.0) if 'breath' in dir() else whoosh(0.6, 300, 1200), T(1775), 0.3)
place(sfx, thunk(), T(1829), 0.9); place(sfx, splinter(), T(1829), 0.5)
place(sfx, splinter(), T(1862), 1.0); place(sfx, hit(34), T(1862), 0.9)
for k in range(4): place(sfx, step(1.0), T(1864) + k * 0.4, 0.5)
for k in range(3): place(sfx, rustle(0.2), T(1966) + k * 0.4, 0.4)
for k in range(5): place(sfx, step(1.0), T(2008) + k * 0.55, 0.45)
place(sfx, clank(), T(2086), 0.5)
for c in (2100, 2125, 2148): place(sfx, rip(0.3), T(c), 0.6); place(sfx, squelch(0.3), T(c), 0.6)
place(sfx, whoosh(0.3, 400, 4000), T(2182) - 0.25, 0.7); place(sfx, chop(), T(2182), 1.0); place(sfx, squelch(0.6), T(2184), 0.7); place(sfx, thunk(), T(2210), 0.5)
for k in range(5): place(sfx, step(1.0), T(2214) + k * 0.6, 0.4)
for k in range(9): place(sfx, step(0.9), T(2448) + k * 0.6, 0.35)
def wr(name, x):
    x = np.clip(x, -1, 1); w = wave.open(name, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
mus /= max(1e-6, np.abs(mus).max()) / 0.9; sfx /= max(1e-6, np.abs(sfx).max()) / 0.9
wr('music.wav', mus); wr('sfx.wav', sfx); print('ok', len(mus) / SR)
