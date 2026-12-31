"""Jason vs SCP-096: The Rematch: original synthesized score + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times = story.py frames / 30 (voice: audio/voice_tight.wav, 74.26 s; video 2240 frames).
Score (new for this video): "Lake-night war drums" in D minor. A soft harmonica-and-glass recap; a waterphone sting for 096;
a 6/8 taiko-and-low-string pulse for the titles with a ticking clock at 2:13; a glass tremolo while the mask cracks;
a cluster + riser into 096's scream; dead stop for the impact (splinters through three sheds, the canoe, a thud);
a deadpan low-brass "of course" with a sting for each death; a 150 bpm tom-and-distorted-bass war groove for the fight
(clang, chomp, snap, rip); a lonely cello walk for the armless march; crickets, whispers and lapping water at the canoes;
a trembling cluster for the sit-up and a brass hit on "NO"; taiko for the rips; a cheerful-wrong music-box waltz for the montage;
a soft sobbing wail in the corner; a minor brass "Winner"; glassy shimmer as the mask floats up. All original material."""
import numpy as np, wave
exec(open(__file__.replace('audio.py', '_base.py')).read())
exec(open(__file__.replace('audio.py', '_toby_inst.py')).read())
DUR = 2240 / 30 + 0.5; N = int(DUR * SR)
mus = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
D1 = 26   # D1 (midi)
def war(t0, t1, g=1.0, bpm=150):          # fight groove: toms + distorted bass + gated hats
    b = 60 / bpm / 2; k = 0; t = t0; line = [D1 + 12, D1 + 12, D1 + 15, D1 + 12, D1 + 17, D1 + 15, D1 + 13, D1 + 12]
    while t < t1:
        j = k % 8
        if j in (0, 3, 6): place(mus, tom(70), t, 0.8 * g)
        if j in (4,): place(mus, snare(), t, 0.6 * g)
        place(mus, hat(j % 4 == 2), t, 0.2 * g)
        if j % 2 == 0: place(mus, distbass(line[(k // 2) % 8], b * 1.8), t, 0.5 * g)
        if k % 32 == 0: place(mus, lowbrass([D1 + 12, D1 + 19], b * 6), t, 0.4 * g)
        t += b; k += 1
def taiko68(t0, t1, g=1.0, bpm=96):       # 6/8 taiko + low strings
    b = 60 / bpm / 3; k = 0; t = t0
    while t < t1:
        j = k % 6
        if j in (0, 3): place(mus, taiko(55 if j == 0 else 70), t, 0.8 * g)
        if j == 5: place(mus, taiko(90) * 0.5, t, 0.6 * g)
        if j == 0: place(mus, cello([D1 + 12, D1 + 12, D1 + 10, D1 + 13][(k // 6) % 4], b * 5.5), t, 0.5 * g)
        t += b; k += 1
def waltz(t0, t1, g=0.5):                 # music-box waltz, a little too cheerful
    mel = [74, 78, 81, 78, 76, 79, 83, 79, 74, 78, 81, 86, 85, 81, 78, 76]; b = 0.42; t = t0; k = 0
    while t < t1:
        place(mus, mbox(mel[k % 16], 1.0), t, g)
        if k % 3 == 0: place(mus, pizz([D1 + 24, D1 + 31, D1 + 29, D1 + 24][(k // 3) % 4], 0.4), t, 0.5 * g)
        t += b; k += 1
def splash_(d=1.4):
    n = int(d * SR); tt = np.arange(n) / SR
    return (filt(noise(d), 200, 3500) * np.exp(-tt * 3) * np.minimum(1, tt / 0.02)).astype(np.float32) * 0.8
def lap(t0, t1, g=0.25):
    d = t1 - t0; n = int(d * SR); tt = np.arange(n) / SR
    s = filt(noise(d), 150, 900) * (0.4 + 0.6 * np.abs(np.sin(tt * 1.3) * np.sin(tt * 0.47)))
    place(sfx, s.astype(np.float32), t0, g)
def bubble(m=0.0):
    n = int(0.12 * SR); tt = np.arange(n) / SR; f = 300 + 500 * tt / 0.12 + m
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, 0.08)).astype(np.float32) * 0.3
def wail(d=2.5, f0=420):                  # 096 sobbing in the corner: soft wavering formant
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 * (1 + 0.04 * np.sin(tt * 31) + 0.08 * np.sin(tt * 2.1)); ph = np.cumsum(f) / SR
    s = filt(np.sign(np.sin(2 * np.pi * ph)) * 0.3 + noise(d) * 0.2, 500, 2200) * (0.5 + 0.5 * np.abs(np.sin(tt * 2.6)))
    return (s * env(n, 0.3, d * 0.6)).astype(np.float32) * 0.5
def roll(d=1.2):                          # head bumping down dock planks
    s = np.zeros(int(d * SR) + SR // 2, np.float32); t = 0.0; k = 0
    while t < d: place(s, knock() * (0.7 - 0.3 * t / d), t, 1.0); t += 0.12 + 0.03 * (k % 2); k += 1
    return s
# ---------------- 0-154: LAST TIME: harmonica + glass, the mask pressed on ----------------
place(mus, harmonica([D1 + 26, D1 + 29, D1 + 33], 2.4), T(0), 0.35); place(mus, harmonica([D1 + 24, D1 + 28, D1 + 31], 2.4), T(70), 0.35)
for k, m in enumerate([74, 77, 81, 79]): place(mus, glasstone(m, 1.2), T(10) + k * 1.1, 0.3)
crickets(T(0), T(154), 0.08); place(sfx, creak(0.4, 400), T(58), 0.3); place(sfx, click(), T(76), 0.6)
for k in range(5): place(sfx, step(0.4), T(120) + k * 0.36, 0.3)
# 154-275: 096 is back (waterphone); flash-forward: Jason doesn't get up (braam, silence)
place(mus, waterphone(3.0), T(154), 0.6); place(mus, drone([D1 + 12, D1 + 13], T(227) - T(154), 450), T(154), 0.4)
place(mus, braam((D1 - 12, D1 - 5, D1), 1.8), T(227), 0.7); place(sfx, hit(34), T(227), 0.6)
# 275-493: titles: taiko 6/8; the clock at 2:13
taiko68(T(275), T(493), 1.0); place(mus, brass([D1 + 24, D1 + 31], 0.9), T(316), 0.6); place(mus, hit(36), T(337), 0.7); place(mus, braam((D1 - 12, D1 - 5, D1 + 3), 2.0), T(390), 0.6)
for k in range(6): place(sfx, tick_clock(), T(455) + k * 0.33, 0.4)
# 493-662: the mask cracks, drops in the mud; Jason looks right at him
place(mus, tremolo([D1 + 36, D1 + 37], T(662) - T(493)), T(493), 0.35)
place(sfx, glasscrack(), T(557), 0.9); place(sfx, squelch(0.4), T(596), 0.8); place(sfx, thunk(), T(596), 0.4)
place(mus, sting(), T(627), 0.5)
# 662-846: "you saw his face": cluster + riser into the scream
place(mus, cluster([D1 + 24, D1 + 25, D1 + 29], T(846) - T(662)), T(662), 0.45); place(mus, riser(T(846) - T(760), 150, 3500), T(760), 0.5)
place(sfx, scream(T(846) - T(700), 520), T(700), 0.9)
for k in range(5): place(sfx, step(1.0), T(830) + k * 0.1, 0.5)
# 846-955: the hit: three sheds + a canoe; thud; silence under it
place(sfx, hit(30), T(846), 1.0); place(sfx, knock(), T(846), 0.8); place(sfx, whoosh(1.0, 200, 2500), T(848), 0.6)
for c in (858, 866, 876, 884, 893, 900): place(sfx, splinter(), T(c), 0.9); place(sfx, rubble(), T(c), 0.4)
place(sfx, splinter(), T(928), 1.0); place(sfx, creak(0.3, 180), T(928), 0.6); place(sfx, hit(32), T(940), 0.9)
place(mus, lowbrass([D1, D1 + 7], 1.6), T(940), 0.5)
# 955-1093: of course he gets up: deadpan brass; drowned / burned / sent to space
place(sfx, creak(0.9, 240), T(960), 0.6); place(mus, lowbrass([D1, D1 + 7], 0.8), T(987), 0.6); place(mus, lowbrass([D1 + 3, D1 + 10], 0.8), T(1000), 0.6)
place(sfx, splash_(0.8), T(1030), 0.5); place(sfx, roar_fire(0.8, 1.0), T(1043), 0.4); place(sfx, whoosh(0.9, 300, 6000), T(1063), 0.5)
for k in range(9): place(sfx, step(0.8), T(1014) + k * 0.46, 0.4)
for k in range(14): place(sfx, step(0.6), T(1012) + k * 0.15, 0.3)
pulse(T(1011), T(1093), 0.6)
# 1093-1364: the fight: war groove; swing, CHOMP, snap; grab; rip, rip
war(T(1093), T(1364), 1.0)
place(sfx, whoosh(0.3) * 0.5, T(1098), 0.45); place(sfx, whoosh(0.14, 400, 5000), T(1136), 1.0); place(sfx, hit(30), T(1140), 0.9); place(sfx, knock(), T(1140), 0.6); place(sfx, clang(), T(1140), 0.8); place(sfx, chop(), T(1140), 0.5); place(sfx, metal(0.3), T(1140), 0.6)
place(sfx, fingersnap(), T(1206), 0.9); place(sfx, metal(0.2), T(1206), 0.6); place(sfx, rustle(0.4), T(1236), 0.6)
place(sfx, creak(0.8, 160), T(1286), 0.5)
for c in (1318, 1340): place(sfx, rip(0.45), T(c), 1.0); place(sfx, chop(), T(c), 0.7); place(sfx, fingersnap(), T(c) + 0.03, 0.6); place(mus, hit(34), T(c), 0.7)
# 1364-1421: keeps walking anyway: one cello, steps
for k in range(int((T(1421) - T(1364)) / 0.5)): place(mus, cello([D1 + 12, D1 + 10][k % 2], 0.46), T(1364) + k * 0.5, 0.5)
for k in range(7): place(sfx, step(0.8), T(1366) + k * 0.24, 0.4)
# 1421-1558: the campers by the canoes: crickets, water, whispers; a thump off camera
crickets(T(1421), T(1558), 0.12); lap(T(1421), T(1558), 0.25); owl(T(1440), 0.15)
place(sfx, whisper(1.2), T(1467), 0.6); place(sfx, whisper(1.4), T(1502), 0.7); place(sfx, hit(36), T(1474), 0.7); place(sfx, knock(), T(1474), 0.5)
place(mus, pad([D1 + 24, D1 + 27, D1 + 31], T(1558) - T(1421), 900), T(1421), 0.25)
# 1558-1643: sits back up..? NO.
place(sfx, creak(1.2, 200), T(1572), 0.8); place(mus, cluster([D1 + 36, D1 + 37, D1 + 41], T(1628) - T(1572)), T(1572), 0.5)
place(sfx, hit(30), T(1628), 1.0); place(sfx, knock(), T(1628), 0.9); place(mus, brass([D1 + 12, D1 + 19], 0.6), T(1628), 0.8); place(mus, braam((D1 - 12, D1 - 5, D1), 1.6), T(1630), 0.6)
# 1643-1752: can't die, can come apart: taiko; legs; the head (pop)
taiko68(T(1643), T(1752), 1.0, 112)
place(sfx, rustle(0.4), T(1652), 0.5); place(sfx, rip(0.6), T(1712), 1.0); place(sfx, chop(), T(1712), 0.7); place(sfx, fingersnap(), T(1736), 0.9); place(sfx, pop(), T(1736), 0.8)
# 1752-1948: the montage: music-box waltz; arms in the lake; legs in the pine; the head rolls; thrown into the dark
waltz(T(1752), T(1948), 0.5)
place(sfx, whoosh(0.4), T(1752), 0.5); place(sfx, splash_(1.0), T(1766), 0.6); place(sfx, splash_(0.8), T(1773), 0.5)
place(sfx, whoosh(0.4), T(1783), 0.5); place(sfx, thunk(), T(1797), 0.7); place(sfx, rustle(0.8), T(1797), 0.6); place(sfx, thunk(), T(1803), 0.6)
place(sfx, roll(1.2), T(1830), 0.6)
for k in range(5): place(sfx, step(0.6), T(1876) + k * 0.2, 0.3)
place(sfx, whoosh(0.9, 200, 3000), T(1904), 0.7); place(sfx, splash_(0.6) * 0.5, T(1937), 0.35)
# 1948-2038: sits in the corner, covers his face again: drone + soft wail
place(mus, drone([D1 + 12, D1 + 19], T(2038) - T(1948), 500), T(1948), 0.4); place(sfx, wail(2.6), T(1995), 0.5)
crickets(T(1948), T(2240), 0.09)
# 2038-2112: Winner: minor brass
place(mus, brass([D1 + 24, D1 + 27, D1 + 31], 1.8), T(2038), 0.75); place(mus, hit(36), T(2038), 0.6); place(mus, brass([D1 + 36, D1 + 39], 1.2), T(2058), 0.6)
place(mus, pad([D1 + 24, D1 + 27, D1 + 31, D1 + 34], T(2112) - T(2070), 1400), T(2070), 0.3)
# 2112-2240: Crystal Lake: water; the mask floats up, empty
lap(T(2112), T(2240), 0.25); place(mus, frostglass(T(2240) - T(2150)), T(2150), 0.5); place(mus, ghostbox(74, 2.4), T(2184), 0.35)
for k in range(10): place(sfx, bubble(80 * k), T(2150) + k * 0.25, 0.35)
place(sfx, splash_(0.4) * 0.5, T(2176), 0.4)
def wr(name, x):
    x = np.clip(x, -1, 1); w = wave.open(name, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
mus /= max(1e-6, np.abs(mus).max()) / 0.9; sfx /= max(1e-6, np.abs(sfx).max()) / 0.9
wr('music.wav', mus); wr('sfx.wav', sfx); print('ok', len(mus) / SR)
