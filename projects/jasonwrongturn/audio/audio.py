"""Jason vs Ticci Toby: original synthesized score + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times = story.py frames / 30 (voice: work/voice_tight.wav, 90.28 s; video 2708 frames).
Score (new for this video): G-minor "glitch twitch". Fire crackle + a broken metronome and a stuttering, skipping music box for the
walk-out; a detuned harmonica motif for Toby with a glitch-stutter on every tick; a 172 bpm breakcore fight (chopped breaks, stuttered
snares, distorted G bass, metallic hatchet clanks); a held, reversed slow-motion swell with heartbeat for the thrown hatchet; low choir
for each cut; a G-major brass "Winner"; and the skipping music box + metronome alone under the question."""
import numpy as np, wave
exec(open(__file__.replace('audio.py', '_base.py')).read())
mus = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
G1 = 31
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
# ---------------- new instruments ----------------
def metronome(hi=False):
    n = int(0.06 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (2400 if hi else 1700) * t) * np.exp(-t * 120)).astype(np.float32) * 0.5
def skipbox(t0, t1, notes, step=0.36, g=0.45, skip=0.25):
    """Music box that skips and stutters like a scratched record: random note repeats and dropouts."""
    t, i = t0, 0
    while t < t1:
        m = notes[i % len(notes)]
        if rng.random() < skip:                            # stutter: the same note 3x in fast glitch repeats
            for k in range(3): place(mus, mbox(m, 0.15) * (0.9 - 0.2 * k), t + k * step / 4, g)
        elif rng.random() > 0.08: place(mus, mbox(m, 0.9), t, g)
        t += step; i += 1
def glitch(d=0.25, f0=900):
    n = int(d * SR); t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * f0 * t * (1 + 3 * (t / d) ** 2))) * (np.floor(t * 60) % 2)
    return filt(s.astype(np.float32), 300, 6000) * np.exp(-t * 6).astype(np.float32) * 0.3
def hatclank():                     # hatchet steel ringing on impact
    n = int(0.5 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((620, 9), (1460, 12), (2390, 16), (3810, 22)))
    return (s * 0.22 + filt(noise(0.5), 2000, 9000) * np.exp(-t * 60) * 0.5).astype(np.float32)
def chop():                         # wet blade into flesh
    a = thunk(); b = squelch(0.3); n = max(len(a), len(b))
    return (np.pad(a, (0, n - len(a))) * 0.9 + np.pad(b, (0, n - len(b))) * 0.7).astype(np.float32)
def spin(d=1.0):                    # hatchet whirring end over end
    n = int(d * SR); t = np.arange(n) / SR
    s = filt(noise(d), 500, 3500) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 7 * t)))
    return (s * np.minimum(1, t / (d * 0.7)) * 0.6).astype(np.float32)
def laugh(d=1.2, f0=260):          # muffled giggle through the mouth guard
    n = int(d * SR); t = np.arange(n) / SR
    f = f0 * (1 + 0.1 * np.sin(2 * np.pi * 5 * t)); s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (np.sin(2 * np.pi * 6.5 * t) > 0)
    return filt(s.astype(np.float32), 200, 1500) * np.exp(-t * 1.2).astype(np.float32) * 0.35
def breaks(t0, t1, bpm=172, g=1.0):
    bt = 60 / bpm; n = int((t1 - t0) / (bt / 4))
    pat_k = [1,0,0,0, 0,0,1,0, 0,0,1,0, 0,0,0,0]; pat_s = [0,0,0,0, 1,0,0,1, 0,1,0,0, 1,0,1,1]
    bass = [G1, G1, G1 + 3, G1 + 1]
    for i in range(n):
        t = t0 + i * bt / 4; j = i % 16
        if pat_k[j]: place(mus, dkick(), t, 0.9 * g)
        if pat_s[j]:
            if rng.random() < 0.2:
                for k in range(4): place(mus, snare(), t + k * bt / 16, 0.4 * g)
            else: place(mus, snare(), t, 0.7 * g)
        place(mus, hat(j % 4 == 2), t, 0.22 * g)
        if j % 4 == 0: place(mus, distbass(bass[(i // 16) % 4] + 12, bt * 0.9), t, 0.55 * g)
        if j == 8 and (i // 16) % 2: place(mus, clank(), t, 0.3 * g)
# ---------------- score ----------------
# walk-out: fire + broken metronome + skipping music box in G minor
skipbox(T(0), T(340), [67, 70, 74, 72, 70, 67, 66, 67], 0.5, 0.4, 0.18)
place(mus, drone([G1 + 12, G1 + 19], T(345)), 0, 0.35)
for k in range(int(T(340) / 0.5)): place(sfx, metronome(k % 4 == 0), k * 0.5 + (0.03 if k % 5 == 3 else 0), 0.25)
place(sfx, roar_fire(T(140), 0.4), 0); place(sfx, crackle(T(180), 0.6), 0)
crickets(T(140), T(680), 0.1)
place(mus, rswell(1.4), T(330) - 1.4, 0.6)
# title: harmonica motif for Toby, braam for the name cards
place(mus, braam((G1, G1 + 7, G1 + 12), 2.4), T(346), 0.7)
place(mus, harmonica([55, 58, 62], 1.4), T(419), 0.6); place(mus, harmonica([54, 57, 61], 1.2), T(445), 0.5)
for t0, m in ((456, [55, 58]), (481, [57, 60]), (511, [58, 62]), (546, [54, 57, 61])): place(mus, harmonica(m, 0.7), T(t0), 0.45); place(mus, glitch(0.2, 700 + m[0] * 5), T(t0) + 0.5, 0.6)
place(mus, cluster([G1 + 24, G1 + 25, G1 + 31], T(682) - T(598)), T(598), 0.4)
for c in (608, 647, 664, 2229, 2247): place(sfx, metronome(True), T(c), 0.9); place(mus, glitch(0.3, 1200), T(c), 0.9)
# fight 1: 172 bpm breakcore
place(mus, rswell(1.0), T(682) - 1.0, 0.7)
breaks(T(682), T(1690), 172, 1.0)
for c in (756, 808, 1166, 1214, 1239, 1445): place(mus, choir([G1 + 24, G1 + 27, G1 + 31], 0.5), T(c), 0.5)
place(mus, lowbrass([G1, G1 + 7], 0.9), T(849), 0.6); place(mus, lowbrass([G1 + 1, G1 + 8], 0.9), T(1324), 0.6)
# slow motion: thrown hatchet at the blind side
place(mus, rswell(T(1800) - T(1694)), T(1694), 0.6)
for k in range(5): place(sfx, heart(0.8), T(1700) + k * 0.7, 0.6)
place(mus, drone([G1, G1 + 1], T(1800) - T(1694)), T(1694), 0.5)
place(mus, braam((G1, G1 + 7, G1 + 15), 2.0), T(1800), 0.8); place(mus, brass([G1 + 24, G1 + 31], 0.5), T(1830), 0.5)
# fight 2: the cuts, breaks again with a low choir on every cut
breaks(T(1880), T(2225), 172, 1.0)
for c in (1932, 2068, 2333): place(mus, choir([G1 + 12, G1 + 15, G1 + 19], 1.4), T(c), 0.7); place(mus, hit(36), T(c), 0.8)
place(mus, cluster([G1 + 24, G1 + 25, G1 + 30], T(2333) - T(2229)), T(2229), 0.45)
place(mus, rswell(1.2), T(2333) - 1.2, 0.6)
# winner: G-major brass
place(mus, brass([G1 + 24, G1 + 28, G1 + 31], 1.2), T(2383), 0.9); place(mus, choir([G1 + 24, G1 + 28, G1 + 31, G1 + 36], 2.6), T(2385), 0.5)
place(mus, harmonica([55, 59, 62], 1.6), T(2433), 0.4)
# question: skipping music box + metronome alone
skipbox(T(2520), T(2708), [67, 70, 74, 72, 70, 67, 66, 62], 0.5, 0.35, 0.3)
for k in range(int((T(2708) - T(2520)) / 0.5)): place(sfx, metronome(k % 4 == 0), T(2520) + k * 0.5, 0.2)
# ---------------- SFX ----------------
for k in range(14): place(sfx, step(0.9), T(150) + k * 0.6, 0.35)
place(sfx, whoosh(0.3), T(282), 0.4); place(sfx, rustle(0.8), T(300), 0.4); place(sfx, rustle(0.6), T(560), 0.35)
for k in range(12): place(sfx, step(1.0), T(684) + k * 0.2, 0.5)
place(sfx, laugh(1.0, 300), T(870), 0.6); place(sfx, laugh(1.4, 280), T(1550), 0.6); place(sfx, laugh(0.9, 320), T(2150), 0.4)
for c in (756, 808, 1166, 1214, 1239): place(sfx, whoosh(0.2, 800, 5000), T(c) - 0.2, 0.5); place(sfx, chop(), T(c), 1.0)
place(sfx, hit(40), T(849), 0.7); place(sfx, step(1.0), T(849), 0.6)
place(sfx, whoosh(0.3), T(970), 0.6); place(sfx, clank(), T(983), 0.7)                       # catches the handle
place(sfx, rip(0.5), T(1040), 0.4); place(sfx, creak(0.6, 200), T(1066), 0.3)
place(sfx, whoosh(0.6, 200, 2000), T(1340), 0.6)
place(sfx, splinter(), T(1445), 0.9); place(sfx, hit(34), T(1445), 1.0); place(sfx, fingersnap(), T(1452), 0.8)
for c in (1500, 1515): place(sfx, fingersnap(), T(c), 0.7)
place(sfx, whoosh(0.4), T(1690), 0.7); place(sfx, spin(T(1795) - T(1694)), T(1694), 0.8)
place(sfx, hatclank(), T(1800), 0.8); place(sfx, clank(), T(1800), 0.6)
for c in (1932, 2068, 2333):
    place(sfx, whoosh(0.3, 500, 5000), T(c) - 0.3, 0.7); place(sfx, chop(), T(c), 1.0); place(sfx, squelch(0.5), T(c) + 0.05, 0.8)
    place(sfx, spray(0.8), T(c) + 0.1, 0.5)
for c in (1958, 2095, 2378): place(sfx, thunk(), T(c), 0.7)                                   # parts hit the dirt
for k in range(6): place(sfx, step(0.9), T(1985) + k * 0.35, 0.4)
for k in range(8): place(sfx, step(0.8), T(2560) + k * 0.55, 0.3)
place(sfx, crackle(T(2708) - T(2520), 0.25), T(2520))
def wr(name, x):
    x = np.clip(x, -1, 1); w = wave.open(name, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
mus /= max(1e-6, np.abs(mus).max()) / 0.9; sfx /= max(1e-6, np.abs(sfx).max()) / 0.9
wr('music.wav', mus); wr('sfx.wav', sfx); print('ok', len(mus) / SR)
