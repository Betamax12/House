"""Jason vs Michael Myers: original synthesized score + SFX stems (music.wav, sfx.wav). Levels are set by mix.py.
Cue times = story.py frames / 30 (voice: work/voice_tight.wav, 96.89 s; video 2907 frames).
Score (new for this video): "Suburban Halloween synth-horror" in A minor. Dripping storm-drain drone; a creeping pizzicato + tuba
trick-or-treat march with a toy glockenspiel for the kids; a 7/8 analog saw-arpeggio pulse for Haddonfield with a cold detuned
square-bell motif for Michael and low-brass hits on each "never"; gunshots, a fire roar, a creaking sit-up; a braam for Jason;
a deadpan 52 bpm tuba-and-bass-drum crawl for the slowest walk (bicycle bell as the trike passes); stab and hatchet hits over a
held drone; a 132 bpm gated-drum 80s synth-rock fight that drops to a lone music box while the trick-or-treaters stroll by;
a big punch into silence; a trembling cluster for the sit-up; a low cello drag ostinato for 800 miles; crickets and lapping water at
the lake; a muffled underwater choir + sub with bubbles and a ringing chain; glassy shimmer as the mask rises; an A-major brass
"Winner"; the 7/8 arpeggio alone under the question. All original material."""
import numpy as np, wave
exec(open(__file__.replace('audio.py', '_base.py')).read())
exec(open(__file__.replace('audio.py', '_toby_inst.py')).read())
DUR = 2907 / 30; N = int(DUR * SR)
mus = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
A1 = 33   # A1 (midi)
# ---------------- instruments ----------------
def sqbell(m, d=1.4):              # Michael: cold, slightly detuned square bell
    s = square(m, d, 0.25, 4200) * env(int(d * SR), 0.002, d * 0.8) + square(m + 0.12, d, 0.5, 2600) * env(int(d * SR), 0.002, d * 0.6) * 0.6
    return s.astype(np.float32) * 0.8
def arp7(t0, t1, root=A1 + 24, g=1.0, bpm=150, prog=((0, 3, 7, 12), (-4, 0, 3, 8), (-2, 2, 5, 10), (-5, -1, 2, 7))):   # 7/8 analog arp
    st = 60 / bpm / 2; t = t0; k = 0; bar = 0
    while t < t1:
        ch = prog[bar % len(prog)]; i = k % 7; m = root + ch[[0, 1, 2, 3, 2, 1, 2][i]]
        place(mus, saw(m, st * 0.95, 1500 + 400 * np.sin(t * 0.7), 0.003, st * 0.7) * 0.5, t, g)
        if i == 0: place(mus, sub(root - 12 + ch[0], st * 6.5) * 0.7, t, g)
        if i in (0, 4): place(mus, kick() * 0.35, t, g)
        k += 1; t += st
        if k % 7 == 0: bar += 1
def tt_march(t0, t1, g=1.0, bpm=120):   # trick-or-treat: creeping pizzicato + tuba, toy glock answers
    b = 60 / bpm; t = t0; k = 0
    line = [A1 + 12, A1 + 15, A1 + 19, A1 + 18, A1 + 17, A1 + 15, A1 + 14, A1 + 15]
    while t < t1:
        place(mus, tuba(A1 + (0 if (k // 2) % 2 == 0 else -5), b * 0.45), t, 0.8 * g)
        place(mus, pizz(line[k % 8] + 12, b * 0.4), t + b * 0.5, 0.7 * g)
        if k % 4 == 3: place(mus, glock(A1 + 48 + [0, 3, 7, 10][(k // 4) % 4], 0.8), t + b * 0.75, 0.35 * g)
        k += 1; t += b
def crawl(t0, t1, g=1.0, bpm=52):  # slowest chase: deadpan tuba + bass drum, one note per step
    b = 60 / bpm; t = t0; k = 0
    while t < t1:
        place(mus, tuba([A1, A1 - 2, A1 - 4, A1 - 5][k % 4], b * 0.5), t, 0.9 * g); place(mus, kick() * 0.6, t, g)
        if k % 2: place(mus, pizz(A1 + 24 + [3, 2][k // 2 % 2], 0.4), t + b * 0.5, 0.4 * g)
        k += 1; t += b
def rock(t0, t1, g=1.0, bpm=132):  # 80s gated-drum synth rock
    b = 60 / bpm; t = t0; k = 0; prog = [0, 0, -4, -2]
    while t < t1:
        r = A1 + prog[(k // 8) % 4]
        place(mus, kick(), t, 0.9 * g)
        if k % 2 == 1: place(mus, snare() * 1.2, t, 0.9 * g); place(mus, filt(noise(0.25), 1500, 7000) * env(int(0.25 * SR), 0.001, 0.08) * 0.25, t, g)
        for e in range(2): place(mus, hat(e == 1), t + e * b / 2, 0.4 * g); place(mus, saw(r + (12 if e else 0), b * 0.45, 900, 0.003, 0.1) * 0.8, t + e * b / 2, g)
        if k % 8 == 0: place(mus, pad([r + 24, r + 27, r + 31], b * 8, 1800) * 0.5, t, g)
        if k % 16 == 14: place(mus, brass([r + 24, r + 31], b * 1.5), t, 0.5 * g)
        k += 1; t += b
def bang():                        # gunshot: crack + boom
    n = int(0.5 * SR); tt = np.arange(n) / SR
    s = filt(noise(0.5), 800, 9000) * np.exp(-tt * 38) * 1.2 + np.sin(2 * np.pi * (55 + 120 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9) * 0.8
    return s.astype(np.float32)
def bike_bell():
    s = np.zeros(int(1.2 * SR), np.float32)
    for k in range(2): place(s, (bell(96, 0.9) + bell(100.1, 0.9) * 0.6) * 0.6, k * 0.16)
    return s
def splash_():
    n = int(1.4 * SR); tt = np.arange(n) / SR
    return (filt(noise(1.4), 200, 3500) * np.exp(-tt * 3) * np.minimum(1, tt / 0.02)).astype(np.float32) * 0.8
def lap(t0, t1, g=0.25):           # lapping lake water
    d = t1 - t0; n = int(d * SR); tt = np.arange(n) / SR
    s = filt(noise(d), 150, 900) * (0.4 + 0.6 * np.abs(np.sin(tt * 1.3) * np.sin(tt * 0.47)))
    place(sfx, s.astype(np.float32), t0, g)
def bubble(m=0.0):
    n = int(0.12 * SR); tt = np.arange(n) / SR; f = 300 + 500 * tt / 0.12 + m
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, 0.08)).astype(np.float32) * 0.3
def under(x):                      # muffle (heard through water)
    return filt(x, 40, 700)
def drag(d):                       # body dragged on asphalt/dirt
    n = int(d * SR); tt = np.arange(n) / SR
    return (filt(noise(d), 300, 2500) * (0.5 + 0.5 * np.abs(np.sin(tt * 3.4)))).astype(np.float32) * 0.35
def neckcrack(): return fingersnap()
# ---------------- score ----------------
# 0-111: under the storm drain: drips + hum; the manhole cover scrapes off; Jason climbs out
place(mus, drone([A1, A1 + 7], T(120), 420), 0, 0.5); drips(0, T(110), 1.6, 0.35)
place(sfx, scrape(0.5, 900), T(2), 0.5); place(sfx, clang(), T(14), 0.7)
for k in range(4): place(sfx, step(0.7), T(12) + k * 0.33, 0.4)
# 70-255: Halloween night, the kids: trick-or-treat march; "Cool mask, dude"
tt_march(T(70), T(255), 1.0)
for k in range(10): place(sfx, step(0.35), T(112) + k * 0.16, 0.25)
place(sfx, glock(93, 0.6), T(206), 0.3)
# 255-375: Haddonfield: the 7/8 arp; "Jason versus..."
arp7(T(255), T(372), g=0.8); place(mus, braam((A1 - 12, A1 - 5, A1), 2.2), T(308), 0.6); place(mus, hit(36), T(350), 0.7)
# 375-624: Michael: square-bell motif over the arp; low brass on each "never"
arp7(T(375), T(624), g=0.7)
for k, (fr, m) in enumerate([(375, 69), (392, 68), (409, 69), (426, 64), (460, 69), (477, 72)]): place(mus, sqbell(m, 1.2), T(fr), 0.55)
for fr in (494, 530, 571, 587): place(mus, lowbrass([A1, A1 + 7], 0.7), T(fr), 0.6)
place(sfx, metal(0.3), T(462), 0.5)   # knife glint
for k in range(9): place(sfx, step(0.6), T(494) + k * 0.27, 0.35)
# 624-802: shot six times; set on fire; down; sits up; stands
place(mus, cluster([A1 + 24, A1 + 25, A1 + 29], T(802) - T(624)), T(624), 0.3)
for c in (666, 672, 680, 686, 692, 698): place(sfx, bang(), T(c), 0.9)
place(sfx, roar_fire(T(760) - T(712), 1.0), T(712), 0.6); place(sfx, whoosh(0.6, 200, 3000), T(711), 0.7)
place(sfx, hit(40), T(740), 0.8); place(sfx, creak(1.0, 260), T(760), 0.6); place(mus, sqbell(64, 1.6), T(778), 0.5)
# 802-846: "So does Jason": braam, neck cracks
place(mus, braam((A1 - 12, A1 - 5, A1 + 3), 2.0), T(802), 0.8); place(sfx, neckcrack(), T(815), 0.8); place(sfx, neckcrack(), T(826), 0.8)
# 846-1100: the slowest chase; the tricycle overtakes them
crawl(T(846), T(1100), 1.0)
for k in range(16): place(sfx, step(0.8), T(850) + k * 0.82, 0.4)
place(sfx, bike_bell(), T(1046), 0.8)
for k in range(12): place(sfx, creak(0.12, 900 + 60 * (k % 2)), T(1030) + k * 0.17, 0.2)
# 1100-1259: knife into Jason's chest; hatchet into Michael's shoulder (held drone)
place(mus, drone([A1, A1 + 1], T(1259) - T(1100), 380), T(1100), 0.6)
place(sfx, whoosh(0.25), T(1145), 0.6); place(sfx, chop(), T(1152), 1.0); place(mus, hit(34), T(1152), 0.8)
place(sfx, whoosh(0.3), T(1214), 0.6); place(sfx, thunk(), T(1222), 1.0); place(sfx, hatclank(), T(1222), 0.6); place(mus, hit(32), T(1222), 0.9)
place(sfx, rip(0.3), T(1302), 0.5)
# 1259-1528: neither falls: the synth-rock fight; it drops to a music box while the kids stroll around them
rock(T(1259), T(1452), 1.0)
for c in (1384, 1411, 1435): place(sfx, chop(), T(c), 0.8); place(sfx, whoosh(0.2), T(c) - 0.12, 0.4)
for c in (1398, 1424, 1446): place(sfx, thunk(), T(c), 0.8)
for k, m in enumerate([81, 84, 88, 86, 84, 81, 79, 81, 84, 88, 91, 88]): place(mus, musicbox(m, 0.9), T(1455) + k * 0.24, 0.55)
place(mus, pad([A1 + 24, A1 + 28, A1 + 31], T(1528) - T(1455), 1400), T(1455), 0.25)
for c in (1470, 1500): place(sfx, chop(), T(c), 0.35)
for k in range(14): place(sfx, step(0.3), T(1452) + k * 0.18, 0.2)
# 1528-1743: the big knock; flat; Jason turns away; Michael SITS STRAIGHT UP
place(mus, riser(1.2, 200, 2500), T(1531), 0.5)
place(sfx, hit(38), T(1567), 1.0); place(sfx, knock(), T(1567), 0.8); place(sfx, hit(30), T(1585), 0.8)
for k in range(4): place(sfx, step(0.8), T(1618) + k * 0.25, 0.4)
place(sfx, creak(0.6, 220), T(1699), 0.9); place(mus, cluster([A1 + 36, A1 + 37, A1 + 41], 1.8), T(1700), 0.5)
# 1743-1900: "Wait..." tension; flattens him again
place(mus, tremolo([A1 + 12, A1 + 13], T(1830) - T(1743)), T(1743), 0.4)
for k in range(5): place(sfx, step(0.8), T(1790) + k * 0.25, 0.4)
place(sfx, hit(36), T(1834), 1.0); place(sfx, knock(), T(1834), 0.7); place(mus, braam((A1 - 12, A1 - 5, A1), 1.8), T(1834), 0.5)
# 1900-2108: grabs the ankle; drags him 800 miles: low cello ostinato
for k in range(int((T(2108) - T(1940)) / 0.46)): place(mus, cello([A1, A1, A1 + 3, A1 - 2][k % 4], 0.42), T(1940) + k * 0.46, 0.6)
place(sfx, drag(T(2106) - T(2012)), T(2012), 0.6)
for k in range(7): place(sfx, step(0.8), T(2012) + k * 0.45, 0.4)
place(mus, lowbrass([A1, A1 + 7], 1.4), T(2077), 0.5)
# 2108-2246: Crystal Lake: crickets, lapping water; drags him in; walks into the lake; splash
crickets(T(2108), T(2246), 0.12); owl(T(2130), 0.15); lap(T(2108), T(2246), 0.25)
place(mus, drone([A1, A1 + 7, A1 + 12], T(2246) - T(2108), 600), T(2108), 0.4)
place(sfx, drag(T(2190) - T(2108)), T(2108), 0.5); place(sfx, splash_(), T(2200), 0.9); place(sfx, splash_(), T(2236), 0.5)
# 2246-2540: under the lake: muffled choir + sub; bubbles; the chain
place(mus, under(choir([A1 + 12, A1 + 15, A1 + 19], T(2540) - T(2246), 1200)), T(2246), 0.7)
place(mus, sub(A1 - 12, T(2540) - T(2246)), T(2246), 0.4)
rr = np.random.default_rng(5)
for k in range(70): place(sfx, bubble(rr.uniform(-100, 300)), T(2246) + rr.uniform(0, T(2540) - T(2246)), 0.35)
for k in range(8): place(sfx, under(step(1.0)) * 2, T(2250) + k * 0.6, 0.4)
place(sfx, clank(), T(2445), 0.5); place(sfx, clank(), T(2468), 1.0); place(sfx, hatclank(), T(2468), 0.5); place(mus, under(hit(30)) * 2, T(2468), 0.7)
for k in range(6): place(sfx, under(clank()) * 1.5, T(2513) + k * 0.4, 0.3)
# 2540-2618: the mask rises: glassy shimmer; surfaces (plop)
place(mus, frostglass(T(2618) - T(2540)), T(2540), 0.5); place(mus, sqbell(76, 2.0), T(2572), 0.35)
place(sfx, bubble(400), T(2570), 0.6); place(sfx, splash_()[: int(0.4 * SR)] * 0.6, T(2572), 0.5); lap(T(2572), T(2907), 0.2)
# 2618-2790: Winner: A-major brass; Michael never stops; the whole lake
place(mus, brass([A1 + 24, A1 + 28, A1 + 31], 1.8), T(2618), 0.75); place(mus, brass([A1 + 36, A1 + 40], 1.2), T(2644), 0.6); place(mus, hit(36), T(2618), 0.6)
place(mus, pad([A1 + 24, A1 + 28, A1 + 31, A1 + 35], T(2790) - T(2650), 1600), T(2650), 0.35)
for k in range(6): place(sfx, splash_()[: int(0.3 * SR)] * 0.5, T(2620) + k * 0.4, 0.4)
crickets(T(2618), T(2907), 0.1)
# 2790-2907: the question: the 7/8 arp alone, Jason's footsteps
arp7(T(2790), T(2907), g=0.6)
for k in range(8): place(sfx, step(0.8), T(2800) + k * 0.5, 0.35)
def wr(name, x):
    x = np.clip(x, -1, 1); w = wave.open(name, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
mus /= max(1e-6, np.abs(mus).max()) / 0.9; sfx /= max(1e-6, np.abs(sfx).max()) / 0.9
wr('music.wav', mus); wr('sfx.wav', sfx); print('ok', len(mus) / SR)
