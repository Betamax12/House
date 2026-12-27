"""Jason vs Chara: original synthesized score + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times = story.py frames / 30 (voice: work/voice_tight.wav, 95.71 s; video 2872 frames).
Score (new for this video): "Underground chip-horror" in C# minor. A lone pulse-wave motif over wind on the mountain; a pitch-dropping
chip "fall"; a soft triangle/music-box arpeggio waltz in the ruins (3/4, 92 bpm) with a sparkling save chime; a detuned 8-bit bell for
Chara; a 168 bpm chip-metal fight (pulse bass, noise snare, distorted square leads, crushed kick); dead air for the head roll; a rising
"load" arpeggio + a rewind sweep for every reset; an accelerating chip montage; a warped music box under the laughing; a glass shatter
into silence; heartbeat + noise-channel pulse for the fear; a C#-major brass + pulse fanfare for "Winner"; low choir for forty years;
the lone pulse motif and wind under the question. All original material."""
import numpy as np, wave
exec(open(__file__.replace('audio.py', '_base.py')).read())
exec(open(__file__.replace('audio.py', '_toby_inst.py')).read())
DUR = 2872 / 30; N = int(DUR * SR)
mus = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
C1 = 25   # C#1 (midi)
# ---------------- chip instruments ----------------
def pulse_(m, d=0.2, pw=0.25, cut=5000, vib=0.0, r=None):
    n = int(d * SR); t = np.arange(n) / SR; f = midi(m) * (1 + vib * np.sin(2 * np.pi * 6 * t) * np.minimum(1, t / 0.2))
    ph = np.cumsum(f) / SR; s = np.where(ph % 1 < pw, 1.0, -1.0)
    s = np.round(s * env(n, 0.002, r or d * 0.6) * 15) / 15            # 4-bit volume steps
    return filt(s.astype(np.float32), 60, cut) * 0.3
def tri_(m, d=0.3):
    n = int(d * SR); t = np.arange(n) / SR; ph = (midi(m) * t) % 1
    s = np.round((4 * np.abs(ph - 0.5) - 1) * 8) / 8                   # stepped triangle like an old sound chip
    return (s * env(n, 0.003, d * 0.7)).astype(np.float32) * 0.45
def nz(d=0.08, hi=True, decay=40):
    n = int(d * SR); t = np.arange(n) / SR
    s = np.sign(rng.standard_normal(n // 8 + 1)).repeat(8)[:n] if hi else np.sign(rng.standard_normal(n // 60 + 1)).repeat(60)[:n]
    return (s * np.exp(-t * decay)).astype(np.float32) * 0.25
def chipkick():
    n = int(0.18 * SR); t = np.arange(n) / SR; f = 40 + 260 * np.exp(-t * 40)
    return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 18)).astype(np.float32) * 0.5
def chipbell(m, d=1.2, det=0.25):
    s = pulse_(m, d, 0.125, 7000, r=0.4) + pulse_(m + det, d, 0.5, 4000, r=0.5) * 0.6 + pulse_(m + 12.1, d, 0.25, 8000, r=0.2) * 0.4
    return s.astype(np.float32)
def chime():                       # the save point sparkle
    s = np.zeros(int(1.6 * SR), np.float32)
    for k, m in enumerate((85, 88, 92, 97, 100)): place(s, glock(m, 1.0) * 0.5, k * 0.06); place(s, pulse_(m, 0.25, 0.125, 9000, r=0.12), k * 0.06)
    return s
def loadarp():                     # the "load" cue: a rewind sweep then a rising arpeggio
    s = np.zeros(int(1.4 * SR), np.float32); n = int(0.35 * SR); t = np.arange(n) / SR
    f = 2400 * np.exp(-t * 6); sw = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.linspace(1, 0.2, n) * 0.15
    s[:n] += sw.astype(np.float32)
    for k, m in enumerate((61, 64, 68, 73, 76, 80)): place(s, pulse_(m, 0.12, 0.25, 7000), 0.35 + k * 0.05, 0.8)
    return s
def fall_(d=1.0):                  # pitch-dropping chip fall
    n = int(d * SR); t = np.arange(n) / SR; f = 1800 * np.exp(-t * 3.5) + 60
    s = np.where((np.cumsum(f) / SR) % 1 < 0.5, 1.0, -1.0) * np.minimum(1, (d - t) / 0.1)
    return filt(s.astype(np.float32), 60, 5000) * 0.18
def blip(m=84):
    return pulse_(m, 0.05, 0.5, 9000, r=0.03)
def textblips(t0, n_, base=72):    # dialogue-box text blips for "Greetings."
    for k in range(n_): place(sfx, blip(base + (k * 5) % 7), t0 + k * 0.07, 0.4)
MOTIF = [(0, 61, 0.5), (0.5, 64, 0.5), (1.0, 68, 0.75), (1.75, 66, 0.25), (2.0, 64, 1.0), (3.0, 63, 0.5), (3.5, 59, 1.5)]
def motif(t0, g=1.0, oct_=0, sp=1.0, inst='pulse'):
    for dt, m, d in MOTIF:
        sig = pulse_(m + oct_, d * sp * 0.95, 0.25, 4200, vib=0.006) if inst == 'pulse' else tri_(m + oct_, d * sp)
        place(mus, sig, t0 + dt * sp, g)
def waltz(t0, t1, bpm=92, g=1.0):  # ruins: triangle bass + music box arpeggio, C# minor -> A -> E -> G#
    b = 60 / bpm; prog = [(37, [61, 64, 68]), (33, [61, 64, 69]), (40, [64, 68, 71]), (32, [60, 63, 68])]
    i = 0; t = t0
    while t < t1:
        root, ch = prog[(i // 3) % 4]
        if i % 3 == 0: place(mus, tri_(root, b * 0.9), t, g)
        for k, m in enumerate(ch): place(mus, mbox(m + 12, 0.8) * 0.35, t + k * b / 3, g * (0.8 if i % 3 else 1.0))
        t += b; i += 1
def chipmetal(t0, t1, bpm=168, g=1.0, lead=True):
    b = 60 / bpm; t = t0; i = 0; riff = [37, 37, 49, 37, 36, 37, 44, 42]; ld = [73, 76, 80, 78, 76, 75, 73, 71]
    while t < t1:
        place(mus, chipkick(), t, g * (1.0 if i % 2 == 0 else 0.6))
        if i % 4 == 2: place(mus, nz(0.15, True, 22), t, g * 1.1)
        place(mus, nz(0.03, True, 120), t + b / 2, g * 0.5)
        place(mus, np.tanh(3 * pulse_(riff[i % 8] - 12, b * 0.9, 0.5, 1800)).astype(np.float32) * 0.5, t, g)
        if lead and i % 2 == 0: place(mus, np.tanh(2 * pulse_(ld[(i // 2) % 8], b * 1.8, 0.125, 5000, vib=0.01)).astype(np.float32) * 0.6, t, g * 0.6)
        t += b; i += 1
def montage(t0, t1, g=1.0):        # accelerating chip beat 150 -> 230 bpm
    t = t0
    while t < t1:
        u = (t - t0) / (t1 - t0); b = 60 / (150 + 80 * u)
        place(mus, chipkick(), t, g); place(mus, nz(0.04, True, 80), t + b / 2, g * 0.6)
        place(mus, pulse_(49 + int(12 * u) % 12, b * 0.8, 0.5, 2500), t, g * 0.7)
        t += b
def warpbox(t0, t1, g=0.4):        # the laughing: a music box that keeps drifting out of tune
    seq = [73, 76, 80, 76, 73, 71, 68, 71]; t = t0; k = 0
    while t < t1:
        place(mus, ghostbox(seq[k % 8], 1.2, 0.04), t, g); t += 0.32; k += 1
def headbounce():
    n = int(0.12 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (90 + 60 * np.exp(-t * 40)) * t) * np.exp(-t * 30)).astype(np.float32) * 0.8 + filt(noise(0.12), 200, 2000) * np.exp(-t * 40).astype(np.float32) * 0.2
def roll_(d=1.4):
    n = int(d * SR); t = np.arange(n) / SR
    return (filt(noise(d), 80, 700) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3 * t * (1 - t / d / 1.5)))) * np.linspace(1, 0, n)).astype(np.float32) * 0.6
def girl_laugh(d=1.0, f0=420):    # Chara's little laugh (chip voice)
    n = int(d * SR); t = np.arange(n) / SR
    f = f0 * (1 + 0.08 * np.sin(2 * np.pi * 4 * t)) * (1 - 0.15 * t / d)
    s = np.where((np.cumsum(f) / SR) % 1 < 0.3, 1.0, -1.0) * (np.sin(2 * np.pi * 7 * t) > -0.2)
    return filt(s.astype(np.float32), 300, 3500) * np.exp(-t * 0.9).astype(np.float32) * 0.3
def stab_flesh():
    a = chop(); b = squelch(0.3); n_ = max(len(a), len(b)); o = np.zeros(n_, np.float32); o[:len(a)] += a * 0.8; o[:len(b)] += b * 0.6; return o
# ---------------- score ----------------
# 0-306: the mountain at night: wind, a sub drone, the lone pulse motif; the fall
place(sfx, wind(T(306), 250, 1400), 0, 0.5)
place(mus, drone([C1 + 12, C1 + 19], T(320)), 0, 0.35)
motif(0.3, 0.9); motif(T(150), 0.7, -12, 1.0, 'tri')
place(mus, chipbell(68, 1.6), T(61), 0.4); place(mus, chipbell(64, 1.6), T(116), 0.35)
for k in range(9): place(sfx, step(0.9), T(171) + k * 0.6, 0.45)
place(mus, cluster([C1 + 36, C1 + 37, C1 + 43], T(273) - T(219)), T(219), 0.25)
place(sfx, rubble(), T(FALL := 273), 0.5); place(mus, fall_(1.4), T(275), 0.9); place(sfx, whoosh(1.2, 150, 1800), T(280), 0.7)
# 307-806: into the Underground; the flowers; the names; the save star; "Greetings."
place(sfx, hit(34), T(322), 1.0); place(sfx, rustle(0.8), T(322), 0.8); place(mus, braam((C1, C1 + 7, C1 + 12), 2.4), T(322), 0.5)
waltz(T(345), T(800), 92, 0.9)
place(mus, stab(C1 + 24), T(358), 0.5); place(mus, hit(36), T(403), 0.6); place(mus, stab(C1 + 31), T(403), 0.5)
place(mus, chipbell(73, 2.0, 0.4), T(429), 0.7); place(mus, chipbell(80, 1.6, 0.4), T(493), 0.5)
place(sfx, glasstone(88, 1.0), T(528), 0.3); place(sfx, metal(0.3), T(545), 0.5)
place(sfx, chime(), T(569), 0.7); place(sfx, chime(), T(626), 0.9)
place(mus, pad([61, 68, 73], T(738) - T(638), 1800), T(638), 0.25)
place(sfx, loadarp(), T(701), 0.6)
place(mus, chipbell(76, 1.4, 0.6), T(748), 0.5)
textblips(T(778), 9, 70)
# 806-1153: the knife moves: 168 bpm chip metal; three stabs; 999
place(mus, rswell(0.9), T(806) - 0.9, 0.6)
chipmetal(T(806), T(1150), 168, 1.0)
for k in range(8): place(sfx, step(0.6), T(812) + k * 0.16, 0.4)
for c in (876, 1036, 1078): place(sfx, whoosh(0.18, 800, 5000), T(c) - 0.15, 0.6); place(sfx, stab_flesh(), T(c), 1.0); place(mus, hit(38), T(c), 0.5)
for k, c in enumerate((904, 916, 930, 946, 958, 1038, 1050, 1080, 1090, 1100, 1108, 1116, 1124, 1132, 1140)): place(sfx, blip(84 + (k % 5) * 2), T(c), 0.5)
place(mus, lowbrass([C1 + 12, C1 + 19], 1.4), T(969), 0.5)
# 1153-1384: keeps walking; one swing; the head rolls (music drops out); the screen goes black
for k in range(4): place(sfx, step(1.2), T(1158) + k * 0.32, 0.6)
place(sfx, whoosh(0.35, 300, 4000), T(1222) - 0.3, 0.9); place(sfx, chop(), T(1224), 1.0); place(sfx, spray(0.9), T(1226), 0.6)
place(mus, braam((C1, C1 + 6, C1 + 12), 2.0), T(1224), 0.8)
for c, gn in ((1246, 0.9), (1258, 0.5), (1266, 0.3)): place(sfx, headbounce(), T(c), gn)
place(sfx, roll_(1.5), T(1266), 0.6); place(sfx, thunk(), T(1280), 0.6)
place(mus, ghostbox(61, 2.4, 0.06), T(1300), 0.4)
place(mus, cluster([C1 + 24, C1 + 25], 1.2), T(1336), 0.3)
# 1384-1713: back at the start; smiling; kill, load, kill, load; fifty, a hundred: the montage
place(sfx, loadarp(), T(1380), 0.9); place(sfx, chime(), T(1392), 0.6)
place(mus, chipbell(73, 1.8, 0.5), T(1452), 0.6); waltz(T(1400), T(1484), 92, 0.5)
for c, r_ in ((1516, 1553), (1590, 1607)):
    place(sfx, whoosh(0.25, 300, 4000), T(c) - 0.2, 0.8); place(sfx, chop(), T(c), 0.9); place(mus, hit(36), T(c), 0.5)
    place(sfx, loadarp(), T(r_) - 0.1, 0.8)
chipmetal(T(1484), T(1625), 168, 0.6, lead=False)
montage(T(1626), T(1712), 0.9)
for c in (1626, 1641, 1656, 1671, 1686, 1701): place(sfx, chop(), T(c), 0.6); place(sfx, blip(90), T(c + 9), 0.4)
# 1713-2157: laughing (warped music box); Jason notices; one more; the star; walks over; the hatchet through the save point
warpbox(T(1713), T(2030), 0.45)
for c, d_ in ((1741, 1.0), (1762, 0.8), (1787, 1.2), (1812, 0.9), (1950, 0.8)): place(sfx, girl_laugh(d_, 420 + (c % 5) * 15), T(c), 0.7)
place(mus, drone([C1 + 12, C1 + 18], T(2160) - T(1838), 700), T(1838), 0.4)
place(mus, stab(C1 + 30), T(1855), 0.4)
place(sfx, whoosh(0.25, 300, 4000), T(1906) - 0.2, 0.7); place(sfx, chop(), T(1906), 0.8); place(sfx, loadarp(), T(1921), 0.7)
place(sfx, chime(), T(1992), 0.8)
place(mus, riser(T(2124) - T(2030), 150, 2000), T(2030), 0.35)
for k in range(6): place(sfx, step(1.2), T(2041) + k * 0.5, 0.6)
place(sfx, whoosh(0.3, 300, 4000), T(2120) - 0.25, 0.8); place(sfx, hatclank(), T(2124), 0.9)
place(sfx, glitch(1.2, 700), T(2126), 0.4); place(mus, cluster([C1 + 36, C1 + 37, C1 + 41], T(2160) - T(2126)), T(2126), 0.35)
place(sfx, glasscrack(), T(2161), 1.0); place(sfx, glasscrack(), T(2163), 0.7); place(mus, braam((C1, C1 + 7, C1 + 12), 2.6), T(2161), 0.9); place(mus, hit(32), T(2161), 0.9)
# 2191-2436: stops laughing (silence); afraid (heartbeat + noise pulse); runs; the second hatchet
for k in range(6): place(sfx, heart(0.6 + 0.08 * k), T(2243) + k * 0.75, 0.6)
pulse(T(2290), T(2400), 0.4, 150)
for k in range(10): place(sfx, step(0.5), T(2342) + k * 0.2, 0.4)
place(sfx, spin(T(2415) - T(2398) + 0.1), T(2398), 0.8); place(sfx, thunk(), T(2415), 1.0); place(sfx, chop(), T(2415), 0.6)
place(mus, hit(34), T(2415), 0.8); place(sfx, thunk(), T(2428), 0.5)
# 2436-2731: no load, no reset; Winner; determination vs forty years
place(sfx, loadarp()[: int(0.4 * SR)] * np.linspace(1, 0, int(0.4 * SR)).astype(np.float32), T(2436), 0.6)
place(sfx, glitch(0.35, 400), T(2462), 0.5)
place(mus, brass([C1 + 36, C1 + 40, C1 + 43], 1.6), T(2496), 0.7)
for k, m in enumerate((73, 77, 80, 85)): place(mus, pulse_(m, 0.18 if k < 3 else 0.9, 0.25, 6000), T(2496) + k * 0.14, 0.7)
place(mus, choir([C1 + 24, C1 + 28, C1 + 31], T(2731) - T(2546), 1800), T(2546), 0.4)
place(mus, lowbrass([C1 + 12, C1 + 19], 1.6), T(2640), 0.5)
for k in range(5): place(sfx, step(1.0), T(2556) + k * 0.55, 0.5)
place(sfx, rip(0.35), T(2622), 0.7); place(sfx, squelch(0.4), T(2622), 0.6)
# 2731-2872: walks out; the question: the lone pulse motif and wind
place(sfx, wind(T(2872) - T(2700), 250, 1200), T(2700), 0.35)
motif(T(2740), 0.7, 0, 1.15)
for k in range(9): place(sfx, step(0.8), T(2740) + k * 0.6, 0.35)
def wr(name, x):
    x = np.clip(x, -1, 1); w = wave.open(name, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
mus /= max(1e-6, np.abs(mus).max()) / 0.9; sfx /= max(1e-6, np.abs(sfx).max()) / 0.9
wr('music.wav', mus); wr('sfx.wav', sfx); print('ok', len(mus) / SR)
