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
