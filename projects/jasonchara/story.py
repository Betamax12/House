"""Jason vs Chara (part 8): shot timeline -> data/frames.json for the Blender 3D driver.
Timed to work/voice_tight.wav (95.71 s; word times in work/words_aligned.json) -> 2872 frames @ 30 fps. World coords: three.js Y-up metres.
Sets 'mount' and 'ruins' (x 1080) share one group: the mountain top (z 34..62) and the Underground hall below it (blender/ruins.py).
Every clause gets a story action and a camera move. Bodies act pose-to-pose with real in-betweens; camera, face, light and FX keep frames alive."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__))

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(f, a, b): return clamp((f - a) / float(b - a))
def smooth(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def easeout(t): t = clamp(t); return 1 - (1 - t) ** 3
def easein(t): t = clamp(t); return t * t * t
def back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def L3(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]
def LV(a, b, t): return tuple(lerp(x, y, t) for x, y in zip(a, b))

EASE = {'smooth': smooth, 'easeout': easeout, 'easein': easein, 'linear': lambda t: t}
def BX(x, z, w, d, h, m=0.25): return (x - w / 2 - m, x + w / 2 + m, z - d / 2 - m, z + d / 2 + m, h)

def _rot(v, pitch, yaw, roll=0.0):
    x, y, z = v
    r = math.radians(roll); x, y = x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)
    p = math.radians(pitch); y, z = y * math.cos(p) - z * math.sin(p), y * math.sin(p) + z * math.cos(p)
    w = math.radians(yaw); return (x * math.cos(w) + z * math.sin(w), y, -x * math.sin(w) + z * math.cos(w))

SX = {'ruins': 1080, 'mount': 1080}
BSC = {'ch': (0.78, 0.76, 0.78), 'jason': (1.0, 1.0, 1.0)}
def yaw_to(a, b): return math.degrees(math.atan2(b[0] - a[0], b[2] - a[2]))
def ylerp(a, b, u): d = (b - a + 180) % 360 - 180; return a + d * u
def to_world(pos, yaw, loc, sc=1.0):
    sx, sy, sz = sc if isinstance(sc, tuple) else (sc, sc, sc)
    w = math.radians(yaw); x, y, z = loc[0] * sx, loc[1] * sy, loc[2] * sz
    return (pos[0] + x * math.cos(w) + z * math.sin(w), pos[1] + y, pos[2] - x * math.sin(w) + z * math.cos(w))
def to_local(pos, yaw, p, sc=1.0):
    sx, sy, sz = sc if isinstance(sc, tuple) else (sc, sc, sc)
    w = math.radians(yaw); dx, dy, dz = p[0] - pos[0], p[1] - pos[1], p[2] - pos[2]
    return ((dx * math.cos(w) - dz * math.sin(w)) / sx, dy / sy, (dx * math.sin(w) + dz * math.cos(w)) / sz)
def fwd(yaw): w = math.radians(yaw); return (math.sin(w), 0.0, math.cos(w))
def side(yaw): w = math.radians(yaw); return (math.cos(w), 0.0, -math.sin(w))
def add(a, b, k=1.0): return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def unit(v): n = math.sqrt(sum(c * c for c in v)) or 1.0; return tuple(c / n for c in v)
def dir_local(yaw, v): return to_local((0, 0, 0), yaw, v, 1.0)

# ---- marks (set-local; RUINS hall: flower bed at the origin under the ceiling hole, archway at z -9; MOUNTAIN top: hole at z 40) ----
J0 = (0.35, 0.0, 52.0)           # Jason walking out of the trees on the mountain (yaw 180)
JE = (0.0, 0.0, 41.45)           # at the edge of the hole
HOLEC = (0.0, 0.0, 40.0)
F0 = (0.0, 0.0, 0.1)             # lands in the golden flowers
JA = (0.0, 0.0, -1.6)            # meets Chara
CS = (1.0, 0.0, -5.6)            # Chara's "start" (by the save star)
SV = (1.75, 0.95, -5.45)         # the save star
CHA = (0.0, 0.0, -2.2)           # Chara stabbing (faces +z), close enough to reach
J1 = (0.0, 0.0, -2.4); CH1 = (0.0, 0.0, -3.15)   # after "keeps walking"
JK = (0.3, 0.0, -4.95)           # Jason in front of the start, off to the side so the camera sees Chara past him
JS = (1.75, 0.0, -4.72)          # Jason in front of the star
CS2 = (0.8, 0.0, -6.15)          # Chara backs off
ARCH = (-0.6, 0.0, -7.7)
ESC = [(2342, CS2), (2376, (-1.6, 0.0, -6.35)), (2412, ARCH)]   # Chara's escape: round the hall toward the archway          # running for the archway
JB = (-0.05, 0.0, -7.15)         # Jason by the body
# key frames (from the word times)
FALL = 273; LANDF = 322; RISE = 345
RUN0 = 812; MEET = 850
STAB = [876, 1036, 1078]
SWING = 1222; CUT = 1224; HLAND = 1246; BODYF = 1280
FADE1 = (1338, 1362, 1380, 1392); RESET1 = 1380
KILL2 = 1516; FADE2 = (1534, 1549, 1556, 1566); RESET2 = 1553
KILL3 = 1590; FADE3 = (1597, 1605, 1609, 1617); RESET3 = 1607
MONT = [1626, 1641, 1656, 1671, 1686, 1701]
KILL4 = 1906; FADE4 = (1912, 1920, 1924, 1932); RESET4 = 1922
STARHIT = 2124; SHATTER = 2161
THROW = 2398; THIT = 2415
PULLH = 2622
TOTAL = 2872
def jl(p, yaw, loc): return to_world(p, yaw, loc)
def cl(p, yaw, loc): return to_world(p, yaw, loc, BSC['ch'])

# ---- shots: start frames; (id, first, last, set, dissolve frames, inside?) ----
_SB = [0, 62, 96, 171, 219, 256, 307, 358, 403, 429, 455, 493, 528, 569, 614, 638, 682, 739, 779, 806, 862, 904, 970, 1020, 1068, 1100, 1153, 1204,
       1237, 1315, 1384, 1453, 1484, 1552, 1575, 1604, 1629, 1669, 1713, 1768, 1838, 1896, 1955, 2030, 2075, 2157, 2191, 2243, 2334, 2373, 2436, 2496,
       2546, 2600, 2683, 2731, 2831]
MOUNT = {'s01', 's02', 's03', 's04', 's05', 's06'}
HARD = {'s07', 's31'}            # straight cuts (no dissolve) into these
SHOTS = []
for k, a_ in enumerate(_SB):
    b_ = (_SB[k + 1] - 1) if k + 1 < len(_SB) else TOTAL - 1
    sid = f's{k + 1:02d}'; nxt = f's{k + 2:02d}'
    SHOTS.append((sid, a_, b_, 'mount' if sid in MOUNT else 'ruins', 0 if (k + 1 == len(_SB) or nxt in HARD) else 5, 0 if sid in MOUNT else 1))
SID = {s[0]: s for s in SHOTS}
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]
def K(f, t, az, el, d, fov=44, roll=0.0, ease='smooth', dy=-0.08): return (f, t, az, el, d, fov, roll, ease, dy)
CAM = {
  's01': [K(0, ('jason', 1.2), 205, 14, 6.5, 48, 0, 'easeout'), K(61, ('jason', 1.3), 185, 8, 4.4, 46)],
  's02': [K(62, ('jason', 1.85), 205, 2, 1.2, 38, 0, 'easeout'), K(95, ('jason', 1.85), 175, 0, 1.0, 36)],
  's03': [K(96, 'chest', 150, 4, 1.25, 40, 0, 'easeout'), K(130, 'chest', 180, 2, 1.05, 38), K(170, ('jason', 1.5), 205, 4, 1.6, 42)],
  's04': [K(171, ('jason', 1.0), 160, 6, 3.6, 46, 0, 'easeout'), K(218, ('jason', 1.2), 130, 10, 4.2, 48)],
  's05': [K(219, ('jason', 1.0), 240, 26, 9.0, 52, 0, 'easeout'), K(255, ('jason', 1.0), 210, 34, 8.0, 52)],
  's06': [K(256, 'hole', 200, 38, 4.6, 48, 0, 'easeout'), K(272, ['jason', 'hole'], 190, 46, 4.4, 48), K(306, 'hole', 175, 70, 3.6, 46)],
  's07': [K(307, (0.0, 2.6, 0.1), 30, -32, 4.6, 52, 0, 'easeout'), K(322, (0.0, 0.9, 0.1), 40, 14, 3.4, 48), K(357, ('jason', 1.0), 25, 8, 3.2, 46)],
  's08': [K(358, ('jason', 1.6), 200, 6, 2.6, 44, 0, 'easeout'), K(402, ('jason', 1.7), 175, 2, 2.0, 42)],
  's09': [K(403, ['jason', 'ch'], 345, 14, 5.6, 48, 0, 'easeout'), K(428, ['jason', 'ch'], 330, 18, 5.8, 48)],
  's10': [K(429, ('ch', 1.2), 30, 4, 2.2, 42, 0, 'easeout'), K(454, ('ch', 1.25), 10, 2, 1.7, 40)],
  's11': [K(455, ('ch', 0.95), 345, 6, 1.4, 42, 0, 'easeout'), K(492, ('ch', 1.0), 20, 4, 1.2, 40)],
  's12': [K(493, ('ch', 1.25), 15, 0, 1.4, 38, 0, 'easeout'), K(527, ('ch', 1.25), 355, -2, 1.25, 36)],
  's13': [K(528, 'knife', 60, 10, 0.8, 40, 0, 'easeout'), K(568, 'knife', 30, 4, 0.65, 38)],
  's14': [K(569, 'star', 300, 6, 1.6, 42, 0, 'easeout'), K(613, 'star', 330, 2, 1.25, 40)],
  's15': [K(614, ['ch', 'star'], 20, 6, 2.6, 44, 0, 'easeout'), K(637, ['ch', 'star'], 0, 8, 2.4, 44)],
  's16': [K(638, ('ch', 1.1), 330, 10, 2.4, 44, 0, 'easeout'), K(681, ('ch', 1.1), 350, 14, 2.6, 44)],
  's17': [K(682, ['ch', 'star'], 45, 10, 2.2, 44, 0, 'easeout'), K(738, ['ch', 'star'], 20, 6, 2.0, 42)],
  's18': [K(739, ('ch', 1.38), 340, 2, 1.0, 38, 0, 'easeout'), K(778, ('ch', 1.38), 10, 0, 0.82, 36)],
  's19': [K(779, ('ch', 1.3), 25, 4, 1.4, 40, 0, 'easeout'), K(805, ('ch', 1.3), 5, 2, 1.2, 38)],
  's20': [K(806, ('ch', 0.9), 60, 8, 2.6, 46, 0, 'easeout'), K(840, ['ch', 'jason'], 35, 8, 3.4, 46), K(861, ['ch', 'jason'], 25, 6, 3.2, 46)],
  's21': [K(862, ['ch', 'jason'], 105, 6, 2.8, 44, 0, 'easeout'), K(876, ['ch', 'jason'], 125, 10, 2.5, 42), K(903, ['ch', 'jason'], 140, 6, 2.3, 40)],
  's22': [K(904, ('jason', 1.45), 200, 2, 2.0, 44, 0, 'easeout'), K(969, ('jason', 1.45), 165, 4, 2.3, 44)],
  's23': [K(970, ('jason', 1.3), 230, -12, 2.8, 46, 0, 'easeout'), K(1019, ('jason', 1.4), 205, -14, 2.4, 44)],
  's24': [K(1020, ['ch', 'jason'], 220, 10, 2.7, 44, 0, 'easeout'), K(1067, ['ch', 'jason'], 238, 8, 2.5, 44)],
  's25': [K(1068, ['ch', 'jason'], 95, 12, 2.7, 44, 0, 'easeout'), K(1099, ['ch', 'jason'], 80, 8, 2.5, 44)],
  's26': [K(1100, ('jason', 1.35), 160, 4, 2.4, 44, 0, 'easeout'), K(1152, ('jason', 1.4), 195, 2, 2.6, 46)],
  's27': [K(1153, ('jason', 1.1), 150, 4, 3.4, 46, 0, 'easeout'), K(1203, ['jason', 'ch'], 110, 6, 3.6, 46)],
  's28': [K(1204, ['jason', 'ch'], 80, 6, 3.0, 46, 0, 'easeout'), K(1222, ['jason', 'ch'], 95, 4, 2.8, 44), K(1236, ['jason', 'ch'], 105, 6, 3.0, 46)],
  's29': [K(1237, 'head', 60, 22, 1.8, 44, 0, 'easeout'), K(1270, 'head', 30, 18, 1.6, 42), K(1314, 'head', 5, 14, 1.4, 40)],
  's30': [K(1315, ['ch', 'jason'], 300, 18, 4.0, 46, 0, 'easeout'), K(1383, ['ch', 'jason'], 280, 26, 4.6, 48)],
  's31': [K(1384, ['ch', 'star'], 25, 6, 3.0, 46, 0, 'easeout'), K(1452, ('ch', 1.2), 10, 4, 2.2, 42)],
  's32': [K(1453, ('ch', 1.25), 345, 2, 1.5, 40, 0, 'easeout'), K(1483, ('ch', 1.25), 15, 0, 1.35, 38)],
  's33': [K(1484, ('jason', 1.2), 150, 6, 3.4, 46, 0, 'easeout'), K(1510, ['jason', 'ch'], 100, 6, 3.0, 46), K(1551, ['jason', 'ch'], 80, 12, 3.4, 46)],
  's34': [K(1552, ['ch', 'star'], 30, 6, 2.6, 44, 0, 'easeout'), K(1574, ['ch', 'star'], 10, 4, 2.4, 44)],
  's35': [K(1575, ['jason', 'ch'], 250, 8, 3.2, 46, 0, 'easeout'), K(1603, ['jason', 'ch'], 275, 10, 3.0, 46)],
  's36': [K(1604, ['ch', 'star'], 340, 6, 2.6, 44, 0, 'easeout'), K(1628, ['ch', 'star'], 0, 4, 2.4, 44)],
  's37': [K(1629, ['jason', 'ch'], 120, 14, 3.4, 46, 0, 'easeout'), K(1668, ['jason', 'ch'], 70, 10, 3.2, 46)],
  's38': [K(1669, ['jason', 'ch'], 300, 24, 3.8, 48, 0, 'easeout'), K(1712, ['jason', 'ch'], 240, 18, 3.6, 48)],
  's39': [K(1713, ('ch', 1.3), 25, 4, 1.4, 40, 0, 'easeout'), K(1767, ('ch', 1.3), 350, 0, 1.2, 38)],
  's40': [K(1768, ['ch', 'jason'], 330, 10, 3.0, 46, 0, 'easeout'), K(1800, ('ch', 1.2), 15, 6, 2.0, 42), K(1837, ['ch', 'jason'], 40, 8, 3.2, 46)],
  's41': [K(1838, ('jason', 1.8), 200, 2, 2.0, 40, 0, 'easeout'), K(1895, ('jason', 1.8), 225, 0, 1.7, 38)],
  's42': [K(1896, ['jason', 'ch'], 110, 8, 3.2, 46, 0, 'easeout'), K(1930, ['ch', 'star'], 20, 6, 2.4, 44), K(1954, ['ch', 'star'], 350, 6, 2.2, 44)],
  's43': [K(1955, 'star', 20, 8, 1.4, 40, 0, 'easeout'), K(2029, 'star', 345, 4, 1.05, 36)],
  's44': [K(2030, ('jason', 1.3), 230, 6, 3.0, 46, 0, 'easeout'), K(2074, ['jason', 'star'], 250, 10, 2.8, 46)],
  's45': [K(2075, ['jason', 'star'], 110, 8, 2.8, 46, 0, 'easeout'), K(2104, ('jason', 1.7), 140, -6, 2.4, 44), K(2124, 'star', 100, 14, 1.8, 44), K(2156, 'star', 80, 10, 1.6, 42)],
  's46': [K(2157, 'star', 20, 10, 2.6, 46, 0, 'easeout'), K(2190, ['jason', 'star'], 350, 14, 3.4, 48)],
  's47': [K(2191, ('ch', 1.25), 110, 2, 1.55, 40, 0, 'easeout'), K(2242, ('ch', 1.25), 130, 0, 1.4, 38)],
  's48': [K(2243, ('ch', 1.2), 320, 6, 2.0, 42, 0, 'easeout'), K(2290, ('ch', 1.3), 335, 4, 1.5, 40), K(2333, ['ch', 'jason'], 350, 8, 3.4, 46)],
  's49': [K(2334, ['ch', 'jason'], 70, 10, 3.6, 46, 0, 'easeout'), K(2372, ('ch', 1.0), 120, 10, 3.0, 46)],
  's50': [K(2373, ('jason', 1.6), 40, 4, 2.4, 44, 0, 'easeout'), K(2398, ['jason', 'ch'], 60, 10, 4.2, 48), K(2435, ('ch', 0.4), 90, 26, 2.6, 46)],
  's51': [K(2436, ('ch', 0.4), 30, 38, 2.8, 46, 0, 'easeout'), K(2495, ['ch', 'jason'], 10, 30, 4.4, 48)],
  's52': [K(2496, ('jason', 1.95), 200, 4, 2.9, 44, 0, 'easeout'), K(2545, ('jason', 1.95), 228, 0, 2.6, 42)],
  's53': [K(2546, ('jason', 1.3), 30, 8, 3.0, 46, 0, 'easeout'), K(2599, ('jason', 1.2), 60, 12, 3.2, 46)],
  's54': [K(2600, ('jason', 1.3), 305, 16, 3.2, 46, 0, 'easeout'), K(2640, ('jason', 1.4), 285, 8, 2.8, 44), K(2682, ('jason', 1.6), 265, 2, 2.5, 42)],
  's55': [K(2683, ('jason', 1.75), 280, 0, 2.1, 40, 0, 'easeout'), K(2730, ('jason', 1.75), 255, -2, 1.9, 38)],
  's56': [K(2731, ('jason', 1.3), 20, 8, 3.4, 46, 0, 'easeout'), K(2780, ('jason', 1.4), 345, 14, 4.2, 48), K(2830, ('jason', 1.3), 0, 18, 4.6, 50)],
  's57': [K(2831, ('jason', 1.3), 15, 24, 5.0, 50, 0, 'easeout'), K(2871, ('jason', 1.5), 0, 34, 6.5, 52)],
}

OBST_OUT = {}
BOUND_OUT = (-12.0, 12.0, 33.0, 60.0, 30.0); BOUND_IN = {'ruins': (-4.6, 4.6, -8.6, 3.6, 5.6)}
def head(a):
    o = a['opts']; w = a['who']
    if w == 'jason':
        d = _rot((0, 1.85 - 0.18 * o.get('crouch', 0) - 0.44 * o.get('kneel', 0), 0.05), o.get('pitch', 0), o.get('yaw', 0))
        return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    sc = BSC.get(w, (1, 1, 1))
    hu = o.get('hunch', 0.25) + o.get('lean', 0); py = 1.02 - 0.18 * o.get('crouch', 0.1) - 0.44 * o.get('kneel', 0)
    d = _rot((0, sc[1] * (py + 0.86 * math.cos(hu) + 0.05), sc[2] * (0.86 * math.sin(hu) + 0.04)), o.get('pitch', 0), o.get('yaw', 0))
    return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
PROPT = {}
def target(t, acts, ox, want_pts=None):
    if isinstance(t, (str, tuple)) and (isinstance(t, str) or isinstance(t[0], str)): t = [t]
    if isinstance(t, list):
        ps = []
        for w in t:
            if isinstance(w, str) and w in PROPT_NAMES:
                p = PROPT.get(w)
                if p: ps.append((p[0] + ox, p[1], p[2]))
                continue
            if isinstance(w, tuple) and isinstance(w[0], str):
                nm, hy = w
                a = next((a for a in acts if a['who'] == nm), None)
                if a is not None: hp = head(a); ps.append((hp[0], a['y'] + hy, hp[2]))
                continue
            if not isinstance(w, str): ps.append((w[0] + ox, w[1], w[2])); continue
            a = next((a for a in acts if a['who'] == w), None)
            if a is not None: ps.append(head(a))
        if not ps: ps = [(ox, 1.2, 0)]
        if want_pts is not None: want_pts.extend(ps)
        return [sum(p[i] for p in ps) / len(ps) for i in range(3)]
    return [t[0] + ox, t[1], t[2]]
PROPT_NAMES = ('star', 'hole', 'chest', 'knife', 'head')
def campos(k, T):
    az, el = math.radians(k[2]), math.radians(k[3])
    return [T[0] + k[4] * math.sin(az) * math.cos(el), T[1] + k[4] * math.sin(el), T[2] + k[4] * math.cos(az) * math.cos(el)]
HITS = [(LANDF, 0.08, 14)] + [(c, 0.04, 8) for c in STAB] + [(CUT, 0.06, 12), (STARHIT, 0.05, 10), (SHATTER, 0.1, 18), (THIT, 0.05, 10)] + [(c, 0.04, 8) for c in [KILL2, KILL3, KILL4]] + [(c, 0.025, 6) for c in MONT]
def shake(f):
    a = 0.0
    for c, amp, ln in HITS:
        if c <= f < c + ln: a = max(a, amp * (1 - (f - c) / ln))
    return a
def cam_at(f, sid):
    fx_points(f); ks = CAM[sid]; S_ = SID[sid]; st = S_[3]; ox = SX[st]; acts = actors(f, sid); inside = S_[5]
    if f <= ks[0][0]: a = b = ks[0]; u = 0
    elif f >= ks[-1][0]: a = b = ks[-1]; u = 0
    else:
        for a, b in zip(ks, ks[1:]):
            if a[0] <= f <= b[0]: u = EASE[b[7]]((f - a[0]) / float(b[0] - a[0])); break
    pa_, pb_ = [], []
    T = L3(target(a[1], acts, ox, pa_), target(b[1], acts, ox, pb_), u)
    bz = a[2] + ((b[2] - a[2] + 180) % 360 - 180)          # orbit the short way round, never a 300-degree spin
    fov = lerp(a[5], b[5], u); az = math.radians(lerp(a[2], bz, u)); dist = lerp(a[4], b[4], u)
    rx, rz = math.cos(az), -math.sin(az); th = math.tan(math.radians(fov) / 2) * 9 / 16; tv = math.tan(math.radians(fov) / 2)
    for pts, wgt in ((pa_, 1 - u), (pb_, u)):
        if len(pts) > 1 and wgt > 0:
            sp = max(abs((q[0] - T[0]) * rx + (q[2] - T[2]) * rz) for q in pts); spv = max(abs(q[1] - T[1]) for q in pts)
            need = max((sp + 0.45) / th, (spv + 0.5) / tv)
            dist = max(dist, lerp(dist, need, min(1.0, wgt * 2)))
    k = (0, 0, lerp(a[2], bz, u), lerp(a[3], b[3], u), dist)
    p = campos(k, T); roll = lerp(a[6], b[6], u); l = [T[0], T[1] + lerp(a[8], b[8], u), T[2]]
    if inside:
        x0, x1, z0, z1, y1 = BOUND_IN[st]
        p[0] = ox + max(x0, min(x1, p[0] - ox)); p[2] = max(z0, min(z1, p[2])); p[1] = max(0.3, min(p[1], y1))
    else:
        x0, x1, z0, z1, y1 = BOUND_OUT
        p[0] = ox + max(x0, min(x1, p[0] - ox)); p[2] = max(z0, min(z1, p[2])); p[1] = max(0.25, min(p[1], y1))
        for (bx0, bx1, bz0, bz1, h) in OBST_OUT.get(st, []):
            lx = p[0] - ox
            if p[1] > h or not (bx0 < lx < bx1 and bz0 < p[2] < bz1): continue
            m_ = min((lx - bx0, 'x0'), (bx1 - lx, 'x1'), (p[2] - bz0, 'z0'), (bz1 - p[2], 'z1'))[1]
            if m_ == 'x0': p[0] = ox + bx0
            elif m_ == 'x1': p[0] = ox + bx1
            elif m_ == 'z0': p[2] = bz0
            else: p[2] = bz1
    for a in acts:
        if abs(a['opts'].get('pitch', 0)) > 40: continue
        if p[1] > a['y'] + 2.6: continue
        dx, dz = p[0] - a['x'], p[2] - a['z']; dd = math.hypot(dx, dz); r_ = 0.5
        if dd < r_: k_ = r_ / max(dd, 1e-3); p[0] = a['x'] + dx * k_; p[2] = a['z'] + dz * k_
    sk = shake(f)
    n = [0.010 * math.sin(f * 0.21 + i * 1.7) + 0.005 * math.sin(f * 0.53 + i * 2.9) + sk * math.sin(f * (2.1 + i * 0.7)) for i in range(3)]
    p = [p[0] + n[0], p[1] + n[1], p[2] + n[2]]; l = [l[0] + n[1] * 0.5, l[1] + n[2] * 0.5, l[2]]
    return {'pos': p, 'look': l, 'fov': fov, 'roll': roll + 12 * sk * math.sin(f * 1.3)}



# ---------- actors ----------
def A(who, opts, pos, s=0.65, ox=0): return {'id': 0, 'who': who, 'opts': opts, 'flip': False, 'x': pos[0] + ox, 'y': pos[1], 'z': pos[2], 's': s}
def path(f, pts, ease=None):
    ease = ease or smooth
    if f <= pts[0][0]: return pts[0][1]
    for (f0, p0), (f1, p1) in zip(pts, pts[1:]):
        if f0 <= f <= f1: u = ease((f - f0) / float(f1 - f0)); return tuple(lerp(a, b, u) for a, b in zip(p0, p1))
    return pts[-1][1]
def lin(t): return t
def pick(f, keys):
    v = keys[0][1]
    for k, x in keys:
        if f >= k: v = x
    return v
def pose_c(u):
    """In-between curve: a small anticipation dip, an eased move, a slight overshoot, a settle."""
    u = clamp(u); return smooth(u) - 0.1 * math.sin(2 * math.pi * u)
def _ndur(keys, i, n): k1 = keys[i][0]; gap = (keys[i + 1][0] - k1) if i + 1 < len(keys) else 99; return int(max(2, min(max(n * 2.5, 10), gap)))
def snapv(f, keys, n=4):
    for i, ((k0, a), (k1, b)) in enumerate(zip(keys, keys[1:])):
        d = _ndur(keys, i + 1, n)
        if k1 <= f < k1 + d: return lerp(a, b, pose_c((f - k1) / float(d)))
    return pick(f, keys)
def snapy(f, keys, n=4):
    for i, ((k0, a), (k1, b)) in enumerate(zip(keys, keys[1:])):
        d = _ndur(keys, i + 1, n)
        if k1 <= f < k1 + d: return ylerp(a, b, pose_c((f - k1) / float(d)))
    return pick(f, keys)
def snap3(f, keys, n=4):
    """Pose-to-pose for a 3-vector (a hand)."""
    for i, ((k0, a), (k1, b)) in enumerate(zip(keys, keys[1:])):
        d = _ndur(keys, i + 1, n)
        if k1 <= f < k1 + d: return LV(a, b, pose_c((f - k1) / float(d)))
    return pick(f, keys)
def heading(f, pts, d=3):
    p = path(f, pts, lin); q = path(f + d, pts, lin)
    return yaw_to(p, q) if math.hypot(q[0] - p[0], q[2] - p[2]) > 1e-3 else None
def spike(f, c, amp, ln=8):
    if c <= f < c + 2: return amp * ramp(f, c, c + 2)
    if c + 2 <= f < c + ln: return amp * (1 - smooth(ramp(f, c + 4, c + ln)))
    return 0.0
def strike(f, c, wind=8, hold=5, back_=9):
    if c - wind <= f < c - 5: return -0.15 * math.sin(math.pi * ramp(f, c - wind, c - 5))
    if c - 5 <= f < c: return easein(ramp(f, c - 5, c))
    if c <= f < c + hold: return 1.0
    if c + hold <= f < c + hold + back_: return 1 - smooth(ramp(f, c + hold, c + hold + back_))
    return 0.0
def arcl(a, b, u, up=0.22, fw=0.12):
    k = math.sin(math.pi * u); return tuple(lerp(x, y, u) + d * k for x, y, d in zip(a, b, (0.0, up, fw)))
def run_hands(f, amp=0.2):
    s_ = math.sin(f * 0.62)
    return (-0.3, 1.05 - 0.05 * s_, 0.2 + amp * s_), (0.3, 1.05 + 0.05 * s_, 0.2 - amp * s_)
HANG = ((-0.42, 0.95, 0.28), (0.42, 0.95, 0.28))
def fade_v(f, q, peak=1.0):
    a, b, c, d = q
    if a <= f < b: return peak * smooth(ramp(f, a, b))
    if b <= f < c: return peak
    if c <= f < d: return peak * (1 - smooth(ramp(f, c, d)))
    return 0.0
def chara_reset_frames(): return [RESET1, RESET2, RESET3] + [c + 9 for c in MONT] + [RESET4]
def last_reset(f):
    r = None
    for c in chara_reset_frames():
        if f >= c: r = c
    return r

# ---- Jason ----
import functools
@functools.lru_cache(maxsize=None)
def jason(f):
    o = {'arms': 'hands', 'hunch': 0.16, 'blood': 0.9, 'hat': 1, 'hat2': 1, 'hands': HANG}
    o['stabs'] = sum(1 for c in STAB if f >= c)
    if f < LANDF - 15:     # the mountain: walks out of the trees to the hole; steps in; drops
        if f < FALL:
            p = path(f, [(0, J0), (252, JE)], lin)
            o.update(yaw=180, walk=1 if f < 252 else 0, head_turn=snapv(f, [(0, 0), (62, -10), (96, 8), (140, 0), (190, 14), (230, -8)], 6),
                     head_tilt=snapv(f, [(0, 4), (96, 26), (140, 4), (230, 18), (252, 30)], 6))
            if f >= 252: o['hunch'] = 0.25
            return p, o
        u = ramp(f, FALL, FALL + 22)
        p = (0.0, -3.2 * easein(u) - 0.25 * smooth(ramp(f, FALL - 4, FALL)), lerp(JE[2], HOLEC[2] + 0.3, smooth(ramp(f, FALL - 6, FALL + 6))))
        o.update(yaw=180, walk=0, hunch=0.3, head_tilt=30, hands=((-0.6, 1.7, 0.2), (0.6, 1.75, 0.2)), tp=1 if f == FALL - 6 else 0)
        return p, o
    if f < 806:            # drops through the hole into the flowers; lands in a crouch; stands; looks at Chara
        if f < LANDF:
            u = easein(ramp(f, LANDF - 15, LANDF)); p = (F0[0], lerp(7.4, 0.0, u), F0[2])
            o.update(yaw=170, hunch=0.2, hands=((-0.6, 1.8, 0.25), (0.6, 1.85, 0.25)), head_tilt=-20, tp=1 if f == LANDF - 15 else 0)
            return p, o
        cr = 0.55 * (1 - smooth(ramp(f, RISE, RISE + 14)))
        o.update(yaw=snapy(f, [(LANDF, 170), (RISE + 8, 180), (403, 188)], 6), crouch=cr, hunch=0.16 + 0.35 * (cr / 0.55),
                 hands=snap3(f, [(LANDF, (-0.45, 0.6, 0.45)), (RISE + 8, (-0.42, 0.95, 0.28))], 5) and (snap3(f, [(LANDF, (-0.45, 0.6, 0.45)), (RISE + 8, HANG[0])], 5), snap3(f, [(LANDF, (0.45, 0.6, 0.45)), (RISE + 8, HANG[1])], 5)),
                 head_tilt=snapv(f, [(LANDF, 20), (RISE + 8, 0), (403, 6), (455, 4), (739, 2)], 5), head_turn=snapv(f, [(LANDF, 0), (RISE + 8, 20), (380, 0), (429, -8), (682, -4)], 6))
        o['spike'] = spike(f, LANDF, 1.0, 10)
        return F0, o
    if f < 1153:           # walks at Chara; three stabs; doesn't fall; looks down at the little killer
        p = path(f, [(806, F0), (848, JA)], lin)
        o.update(yaw=180, walk=1 if 806 <= f < 847 else 0)
        for c in STAB: o['hunch'] += 0.12 * spike(f, c, 1.0, 10); o['lean'] = o.get('lean', 0) - 0.06 * spike(f, c, 1.0, 10)
        o['head_tilt'] = snapv(f, [(806, 4), (STAB[0], -8), (STAB[0] + 10, 18), (970, 26), (1036, 30), (1078, 28), (1100, 22)], 4)
        o['head_turn'] = snapv(f, [(806, 0), (STAB[0], -26), (STAB[0] + 12, -10), (970, 0), (1100, 8)], 4)
        return p, o
    if f < CUT + 12:       # keeps walking; one swing
        p = path(f, [(1158, JA), (1196, J1)], lin)
        cock = (0.62, 1.55, -0.28); thru = (-0.45, 1.22, 0.62); mid_ = (0.1, 1.25, 0.72)
        hr = HANG[1]; md = None
        if f >= 1204:
            if f < SWING - 6: hr = snap3(f, [(1204, HANG[1]), (1209, cock)], 4); md = (0.9, 0.2, -0.3)
            elif f < SWING + 3:
                u = easein(ramp(f, SWING - 6, SWING + 3)); hr = arcl(cock, thru, u, -0.05, 0.25) if u < 1 else thru; md = unit(LV((0.9, 0.2, -0.3), (-0.6, 0.0, 0.8), u))
            else: hr = thru; md = (-0.6, 0.0, 0.8)
        o.update(yaw=180, walk=1 if 1158 <= f < 1195 else 0, hands=(HANG[0], hr), mdirR=md, hunch=0.16 + 0.15 * max(0.0, strike(f, SWING, 8, 6, 10)),
                 head_tilt=snapv(f, [(1153, 20), (1204, 14), (SWING, 18)], 4), head_turn=snapv(f, [(1153, 0), (SWING, 10)], 4))
        return p, o
    if f < 1484:           # watches the head roll; the screen goes black; Chara is back at the start
        hr = snap3(f, [(CUT + 12, (-0.45, 1.22, 0.62)), (CUT + 22, HANG[1])], 4)
        o.update(yaw=180, hands=(HANG[0], hr), head_tilt=snapv(f, [(CUT + 12, 18), (1250, 30), (1300, 24), (1390, 6)], 5),
                 head_turn=snapv(f, [(CUT + 12, 0), (1250, 30), (1300, 36), (1340, 0), (1395, 22)], 5))
        return J1, o
    yk = 180
    def chop(f, c, cock=(0.3, 2.25, 0.05), hit=(0.05, 1.25, 0.62)):
        if c - 10 <= f < c - 4: return snap3(f, [(c - 10, HANG[1]), (c - 7, cock)], 3), (0.3, 1.0, -0.2)
        if c - 4 <= f < c: u = easein(ramp(f, c - 4, c)); return LV(cock, hit, u), unit(LV((0.3, 1.0, -0.2), (0.0, -0.3, 1.0), u))
        if c <= f < c + 5: return hit, (0.0, -0.3, 1.0)
        if c + 5 <= f < c + 12: return snap3(f, [(c + 5, hit), (c + 8, HANG[1])], 3), None
        return None, None
    if f < 1838:           # walks up to the start; kills Chara again, and again, and again (fifty, a hundred times)
        p = path(f, [(1486, J1), (1508, JK)], lin)
        o.update(yaw=snapy(f, [(1484, 180), (1488, yaw_to(J1, JK)), (1506, yk)], 5), walk=1 if 1486 <= f < 1507 else 0)
        hr, md = HANG[1], None
        for c in [KILL2, KILL3] + MONT:
            h_, m_ = chop(f, c)
            if h_: hr, md = h_, m_
        o.update(hands=(HANG[0], hr), mdirR=md, head_tilt=snapv(f, [(1484, 6), (1508, 18), (1713, 22)], 5), head_turn=snapv(f, [(1484, 0), (1713, -4)], 5))
        for c in [KILL2, KILL3] + MONT: o['hunch'] += 0.18 * spike(f, c, 1.0, 8)
        if f >= 1713: o['breathe'] = 0.6
        return p, o
    if f < 2030:           # notices the star; one more kill; Chara comes back next to it
        hr, md = HANG[1], None
        h_, m_ = chop(f, KILL4)
        if h_: hr, md = h_, m_
        ht = yaw_to(JK, SV) - 180
        o.update(yaw=yk, hands=(HANG[0], hr), mdirR=md, hunch=0.16 + 0.18 * spike(f, KILL4, 1.0, 8),
                 head_turn=snapv(f, [(1838, 0), (1862, ((ht + 180) % 360) - 180), (1896, -6), (1930, ((ht + 180) % 360) - 180), (2000, ((ht + 180) % 360) - 180 + 6)], 5),
                 head_tilt=snapv(f, [(1838, 20), (1862, 30), (1896, 20), (1930, 34)], 5))
        return JK, o
    if f < 2334:           # walks to the star; hatchet up; straight through the save point; it shatters
        p = path(f, [(2041, JK), (2072, JS)], lin)
        cock = (0.25, 2.3, -0.05); hit = (0.06, 1.0, 0.62)
        hr = HANG[1]; md = None
        if 2079 <= f < STARHIT - 4: hr = snap3(f, [(2079, HANG[1]), (2086, cock)], 4); md = (0.2, 1.0, -0.2)
        elif STARHIT - 4 <= f < STARHIT: u = easein(ramp(f, STARHIT - 4, STARHIT)); hr = LV(cock, hit, u); md = unit(LV((0.2, 1.0, -0.2), (0.0, -0.4, 1.0), u))
        elif STARHIT <= f < SHATTER: hr = add(hit, (0.004 * math.sin(f * 2.7), 0.004 * math.sin(f * 3.3), 0.0)); md = (0.0, -0.4, 1.0)
        elif SHATTER <= f < SHATTER + 12: hr = snap3(f, [(SHATTER, hit), (SHATTER + 6, (0.45, 1.25, 0.4))], 4); md = None
        elif f >= SHATTER + 12: hr = snap3(f, [(SHATTER + 12, (0.45, 1.25, 0.4)), (SHATTER + 24, HANG[1])], 4)
        dn = smooth(ramp(f, STARHIT - 6, STARHIT)) * (1 - smooth(ramp(f, SHATTER, SHATTER + 10)))
        o.update(yaw=snapy(f, [(2030, yk), (2043, yaw_to(JK, JS)), (2070, 180), (2200, 180), (2290, yaw_to(JS, CS))], 6), walk=1 if 2041 <= f < 2071 else 0,
                 hands=(HANG[0], hr), mdirR=md, crouch=0.25 * dn, hunch=0.16 + 0.35 * dn,
                 head_tilt=snapv(f, [(2030, 14), (2072, 26), (STARHIT, 34), (SHATTER + 10, 20), (2200, 12)], 5), head_turn=snapv(f, [(2030, -10), (2072, 0), (2200, -30), (2290, 0)], 5))
        return p, o
    # Chara runs; Jason throws the second hatchet; winner; pulls it back out; walks off through the archway
    cp = chara(min(f, THIT))[0]
    if f < 2546:
        yt = yaw_to(JS, cp) if f < THIT else yaw_to(JS, chara(THIT)[0])
        hl = HANG[0]; md2 = None
        if 2384 <= f < THROW: hl = snap3(f, [(2384, HANG[0]), (2390, (-0.45, 2.1, -0.3))], 4); md2 = (-0.2, 1.0, -0.3)
        elif THROW <= f < THROW + 6: hl = LV((-0.45, 2.1, -0.3), (-0.15, 1.5, 0.75), easeout(ramp(f, THROW, THROW + 4)))
        elif THROW + 6 <= f: hl = snap3(f, [(THROW + 6, (-0.15, 1.5, 0.75)), (THROW + 16, HANG[0])], 4)
        hr = HANG[1]; mdr = None
        if 2500 <= f: hr = snap3(f, [(2500, HANG[1]), (2507, (0.4, 2.15, 0.1))], 4); mdr = (0.1, 1.0, 0.1)
        o.update(yaw=snapy(f, [(2334, 180), (2350, yt), (2400, yt)], 4) if f < 2420 else yt, hands=(hl, hr), mdirL2=md2, mdirR=mdr, hat2=1 if f < THROW else 0,
                 hunch=0.16 + 0.2 * spike(f, THROW, 1.0, 10), lean=0.1 * spike(f, THROW, 1.0, 10),
                 head_tilt=snapv(f, [(2334, 6), (THIT, 14), (2496, -6), (2510, -10)], 5), head_turn=snapv(f, [(2334, 0), (2496, 0)], 5))
        return JS, o
    bp = chara(2500)[0]
    if f < 2731:
        p = path(f, [(2556, JS), (2600, JB)], lin); yb = yaw_to(JB, bp)
        dn = smooth(ramp(f, 2606, 2616)) * (1 - smooth(ramp(f, PULLH + 4, PULLH + 14)))
        tl = to_local(JB, yb, add(bp, (0.0, 0.25, 0.25)))
        hl = LV(HANG[0], add(tl, (-0.05, 0.1, 0.0)), dn) if f < PULLH else snap3(f, [(PULLH, add(tl, (-0.05, 0.1, 0.0))), (PULLH + 6, (-0.4, 0.9, 0.5))], 4)
        if f >= PULLH + 16: hl = snap3(f, [(PULLH + 16, (-0.4, 0.9, 0.5)), (PULLH + 24, HANG[0])], 4)
        o.update(yaw=snapy(f, [(2546, yaw_to(JS, bp)), (2556, yaw_to(JS, JB)), (2598, yb), (2690, yb)], 5), walk=1 if 2556 <= f < 2599 else 0, hands=(hl, HANG[1]),
                 hat2=1 if f >= PULLH else 0, crouch=0.5 * dn, hunch=0.16 + 0.5 * dn,
                 head_tilt=snapv(f, [(2546, 6), (2606, 30), (PULLH + 14, 8), (2683, 2)], 5), head_turn=snapv(f, [(2546, 0), (2640, -10), (2683, 0)], 5))
        return p, o
    pts = [(2740, JB), (2790, (0.2, 0.0, -8.1)), (2871, (0.05, 0.0, -8.95))]
    p = path(f, pts, lin); hd = heading(f, pts)
    o.update(yaw=hd if (hd is not None and 2740 <= f < 2858) else 180, walk=1 if 2740 <= f < 2860 else 0, head_tilt=snapv(f, [(2731, 4), (2760, 10)], 5),
             head_turn=snapv(f, [(2731, 0), (2765, 30), (2800, 0)], 6))
    return p, o

# ---- Chara ----
CREST = ((-0.26, 0.72, 0.14), (0.26, 0.9, 0.32))
@functools.lru_cache(maxsize=None)
def chara(f):
    o = {'hunch': 0.08, 'face': 'calm', 'knife': 1, 'hands': CREST, 'mdirR': (0.0, 0.45, 1.0), 'cut': 0}
    lr = last_reset(f)
    if lr is not None and f - lr < 3: o['nosm'] = 1
    if lr is not None and f == lr: o['tp'] = 1
    jp = J1 if f < 1508 else (JK if f < 2072 else JS)    # where Jason stands (no call back into jason())
    if f < 806:            # waiting by the save star; turns to the newcomer; smiles; "Greetings."
        y = snapy(f, [(0, yaw_to(CS, F0) + 30), (429, yaw_to(CS, F0))], 6)
        hl, hr = CREST
        if 614 <= f < 700: hl = snap3(f, [(614, CREST[0]), (624, (-0.05, 1.2, 0.5)), (690, CREST[0])], 4)    # touches the star
        if 779 <= f < 805: hr = snap3(f, [(779, CREST[1]), (783, (0.3, 1.05, 0.35))], 3)
        o.update(yaw=y if f < 614 or f >= 700 else snapy(f, [(614, y), (620, yaw_to(CS, SV)), (690, yaw_to(CS, F0))], 4), hands=(hl, hr),
                 head_tilt=snapv(f, [(0, 0), (429, -6), (493, 0), (739, -12), (760, 10), (779, -8), (790, 6)], 5),
                 head_turn=snapv(f, [(0, 0), (429, 10), (614, 0), (739, -6)], 5), head_roll=snapv(f, [(0, 0), (739, -14), (779, 10), (800, 0)], 5))
        if f >= 739: o['face'] = 'calm'
        if 455 <= f < 493: o['hunch'] = 0.04
        return CS, o
    if f < 1153:           # runs at Jason (upright sprint, arms pumping); leaps and stabs down into the shoulder; two upward thrusts into the stomach
        pts_ = [(RUN0, CS), (MEET, CHA)]; p = path(f, pts_, lin)
        if f < MEET:
            hl, hr = run_hands(f, 0.3); hr = (0.28, hr[1] + 0.08, hr[2] + 0.1)
            o.update(yaw=yaw_to(CS, CHA), run=1 if RUN0 <= f < MEET - 1 else 0, rr=12.9, hands=(hl, hr), mdirR=(0.0, 0.2, 1.0), hunch=0.14,
                     face='grin' if f >= 830 else 'calm', head_tilt=-6)
            return p, o
        s0 = STAB[0]
        hop = 0.5 * math.sin(math.pi * ramp(f, s0 - 9, s0 + 9)) if s0 - 9 <= f < s0 + 9 else 0.0
        pos = (CHA[0], hop, CHA[2])
        rest = (0.28, 1.0, 0.38); hr = rest; md = (0.0, 0.2, 1.0); hl = (-0.3, 1.1, 0.3)
        # stab 1: knife raised overhead on the way up, driven down into the shoulder at the top of the jump
        up_, dn_ = (0.22, 1.95, 0.05), (0.2, 1.55, 0.5)
        if s0 - 10 <= f < s0 - 3: hr = snap3(f, [(s0 - 10, rest), (s0 - 7, up_)], 3); md = (0.0, 1.0, -0.15); hl = (-0.35, 1.5, 0.25)
        elif s0 - 3 <= f < s0: u = easein(ramp(f, s0 - 3, s0)); hr = LV(up_, dn_, u); md = unit(LV((0.0, 1.0, -0.15), (0.0, -0.75, 0.65), u)); hl = (-0.3, 1.35, 0.4)
        elif s0 <= f < s0 + 10: hr = dn_; md = (0.0, -0.75, 0.65); hl = (-0.3, 1.35, 0.42)
        elif s0 + 10 <= f < s0 + 18: hr = snap3(f, [(s0 + 10, dn_), (s0 + 13, rest)], 3)
        # stabs 2-3: pull the knife back to the hip, then an upward thrust into his stomach
        for c in STAB[1:]:
            back_, hit_ = (0.32, 0.92, -0.12), (0.12, 1.28, 0.56)
            if c - 9 <= f < c - 3: hr = snap3(f, [(c - 9, rest), (c - 6, back_)], 3); md = (0.0, 0.1, 1.0)
            elif c - 3 <= f < c: u = easein(ramp(f, c - 3, c)); hr = LV(back_, hit_, u); md = unit(LV((0.0, 0.1, 1.0), (0.0, 0.45, 0.9), u))
            elif c <= f < c + 8: hr = hit_; md = (0.0, 0.45, 0.9); hl = (-0.25, 1.2, 0.45)
            elif c + 8 <= f < c + 16: hr = snap3(f, [(c + 8, hit_), (c + 11, rest)], 3)
        lean_ = 0.18 * max(0.0, strike(f, STAB[1], 8, 6, 8)) + 0.18 * max(0.0, strike(f, STAB[2], 8, 6, 8))
        o.update(yaw=0, hands=(hl, hr), mdirR=md, face='grin', hunch=0.1, lean=lean_, kblood=1 if f >= s0 else 0,
                 head_tilt=snapv(f, [(MEET, -14), (s0 - 8, -26), (s0 + 14, -18), (970, -26), (1000, -20)], 4),
                 head_roll=snapv(f, [(MEET, 0), (970, 12), (1000, -8)], 4))
        return pos, o
    if f < CUT:            # backs up as Jason keeps walking
        p = path(f, [(1160, CHA), (1198, CH1)], lin)
        o.update(yaw=0, walk=1 if 1160 <= f < 1197 else 0, face='grin', kblood=1, hands=((-0.3, 1.1, 0.3), (0.3, 1.05, 0.4)), head_tilt=snapv(f, [(1153, -20), (1204, -26)], 4))
        return p, o
    if f < RESET1:         # head off; the body stands a moment, knees, falls forward
        kn = smooth(ramp(f, 1246, 1262)); fl = smooth(ramp(f, 1262, BODYF))
        o.update(yaw=0, cut=1, knife=1 if f < 1250 else 0, kblood=1, hands=((-0.32, 1.1 - 0.5 * fl, 0.3), (0.32, 1.05 - 0.5 * fl, 0.4)), kneel=kn * (1 - fl), pitch=85 * fl,
                 hunch=0.1, face='calm')
        return (CH1[0], 0.12 * fl, CH1[2] + 0.2 * fl), o
    # resets: always back at the start, standing, smiling. Kills in between: falls back; one after the other
    kills = [(KILL2, RESET2), (KILL3, RESET3)] + [(c, c + 9) for c in MONT] + [(KILL4, RESET4)]
    for c, rs in kills:
        if c <= f < rs:
            fl = smooth(ramp(f, c, c + (14 if c in (KILL2, KILL3, KILL4) else 6)))
            mx = 85 if c in (KILL2, KILL3, KILL4) else 60
            o.update(yaw=yaw_to(CS, JK), pitch=-mx * fl, hands=((-0.5, 1.4, 0.3), (0.5, 1.4, 0.3)), face='calm', knife=1, hunch=0.05, head_tilt=-20)
            return (CS[0], 0.1 * fl, CS[2] - 0.25 * fl), o
    y0 = yaw_to(CS, jp)
    if f < 1713:           # standing at the start again, smiling
        o.update(yaw=y0, face='grin' if f >= 1440 else 'calm', head_tilt=snapv(f, [(RESET1, 0), (1420, -10), (1453, -14), (1475, -6)], 5),
                 head_roll=snapv(f, [(RESET1, 0), (1453, 12)], 5))
        return CS, o
    if f < 2203:           # laughing: head thrown back in snaps, shoulders bouncing
        if f < 2191 and not (KILL4 - 4 <= f < RESET4 + 4):
            b_ = 1 if ((f - 1713) // 6) % 2 else 0
            o.update(yaw=y0, face='grin', head_tilt=-24 + 14 * b_, hunch=-0.05 + 0.12 * b_, hands=((-0.3, 1.05 + 0.08 * b_, 0.35), (0.3, 1.1 + 0.06 * b_, 0.4)), head_roll=8 * (1 - 2 * b_))
        else: o.update(yaw=y0, face='grin', head_tilt=-6)
        if 1838 <= f < 1896: o['head_tilt'] -= 4
        return CS, o
    if f < 2290:           # stops laughing; for the first time, afraid
        tr = 0.012 * math.sin(f * 2.9) if f >= 2243 else 0.0
        o.update(yaw=snapy(f, [(2203, y0), (2210, yaw_to(CS, SV))], 4) if f < 2243 else yaw_to(CS, jp), face='calm' if f < 2243 else 'afraid',
                 head_tilt=snapv(f, [(2203, 0), (2243, 10)], 4), hands=CREST if f < 2243 else ((-0.22, 1.25, 0.4), (0.22, 1.25, 0.42)), hunch=0.08 if f < 2243 else 0.2)
        return (CS[0] + tr, 0.0, CS[2]), o
    if f < THIT:           # backs off; runs for the archway; the hatchet hits
        if f < 2340:
            p = path(f, [(2292, CS), (2326, CS2)], smooth)
            o.update(yaw=yaw_to(CS2, jp), walk=1 if 2292 <= f < 2325 else 0, face='afraid', hunch=0.2, hands=((-0.22, 1.25, 0.4), (0.22, 1.25, 0.42)))
            return p, o
        pts = ESC; p = path(f, pts, lin); hd = heading(f, pts); hl, hr = run_hands(f, 0.3)
        o.update(yaw=hd if hd is not None else 180, run=1, rr=9.0, face='afraid', hunch=0.12, hands=(hl, hr), head_turn=snapv(f, [(2342, 0), (2376, 50), (2392, 0)], 4))
        return p, o
    pts = ESC; ph = path(THIT, pts, lin); yh = heading(THIT - 2, pts) or 180
    fl = smooth(ramp(f, THIT, THIT + 14))
    o.update(yaw=yh, pitch=88 * fl, face='afraid', knife=0, hback=1, hands=((-0.45, 1.5 - 0.4 * fl, 0.4), (0.45, 1.5 - 0.4 * fl, 0.4)), hunch=0.1, head_tilt=10)
    if f >= PULLH: o['hback'] = 0
    return (ph[0], 0.12 * fl, ph[2] + 0.18 * fl * math.cos(math.radians(yh))), o

_RAW = {}
def raw_actors(f):
    if f not in _RAW:
        out = []; ox = SX['ruins']
        for fn, who in ((jason, 'jason'), (chara, 'ch')):
            r = fn(f)
            if r: out.append(A(who, r[1], r[0], 0.65, ox))
        _RAW[f] = out
    return _RAW[f]
INB = 10
def _jump(o0, o1):
    if o0.get('arms', 'hands') != o1.get('arms', 'hands'): return True
    h0, h1 = o0.get('hands'), o1.get('hands')
    if bool(h0) != bool(h1): return bool(h1)
    if not h0: return False
    return any(math.dist(p, q) > 0.3 for p, q in zip(h0, h1))
SMK = {'hunch': 0.1, 'crouch': 0.1, 'head_tilt': 10.0, 'head_turn': 10.0, 'lean': 0.05, 'pitch': 15.0, 'kneel': 0.1, 'yaw': 20.0, 'sit': 0.1}
SMN = 12
def _get(a, k):
    if k in ('x', 'y', 'z'): return a[k]
    return a['opts'].get(k, {'hunch': 0.12, 'crouch': 0.0, 'head_tilt': 0.0, 'head_turn': 0.0, 'lean': 0.0, 'pitch': 0.0, 'kneel': 0.0, 'yaw': 0.0, 'sit': 0.0}[k])
def _who(f, who): return next((b for b in raw_actors(f) if b['who'] == who), None) if f >= 0 else None
NOSM = {'ch': [(c - 2, c + 4) for c in chara_reset_frames()] + [(CUT - 2, RESET1 + 4)] + [(c - 1, c + 16) for c in [KILL2, KILL3, KILL4] + MONT], 'jason': [(FALL - 8, RISE)]}
def smooth_jumps(a, f):
    """No 2-frame pops: when a pose value (or the position) jumps between two frames, ease from the old value over ~12 frames."""
    if any(a0 <= f < a1 for a0, a1 in NOSM.get(a['who'], [])): return a
    o = dict(a['opts']); a = dict(a)
    for k in list(SMK) + ['pos']:
        for j in range(f, f - SMN, -1):
            pa, ca = _who(j - 1, a['who']), _who(j, a['who'])
            if not pa or not ca: break
            if k == 'pos':
                if ca['opts'].get('tp'): break
                if math.dist((pa['x'], pa['y'], pa['z']), (ca['x'], ca['y'], ca['z'])) > 0.3:
                    u = pose_c((f - j + 1) / float(SMN + 1))
                    for c in ('x', 'y', 'z'): a[c] = lerp(pa[c], a[c], u)
                    break
                continue
            v0, v1 = _get(pa, k), _get(ca, k)
            d = ((v1 - v0 + 180) % 360 - 180) if k in ('yaw', 'head_turn') else (v1 - v0)
            if abs(d) > SMK[k]:
                u = pose_c((f - j + 1) / float(SMN + 1)); cur = _get({'opts': o, 'x': 0, 'y': 0, 'z': 0}, k)
                o[k] = ylerp(v0, cur, u) if k in ('yaw', 'head_turn') else lerp(v0, cur, u)
                break
    a['opts'] = o; return a
def actors(f, sid):
    out = []
    for a in raw_actors(f):
        a = smooth_jumps(a, f)
        for j in range(f, f - INB, -1):
            pa = next((b for b in raw_actors(j - 1) if b['who'] == a['who']), None) if j >= 1 else None
            ca = next((b for b in raw_actors(j) if b['who'] == a['who']), None)
            if not pa or not ca: break
            if _jump(pa['opts'], ca['opts']):
                a = dict(a); o = dict(a['opts']); po = pa['opts']
                o['arms_prev'] = po.get('arms', 'hands'); o['hands_prev'] = po.get('hands')
                o['arms_u'] = pose_c((f - j + 1) / float(INB + 1)); a['opts'] = o
                break
        out.append(a)
    return out


# ---------- FX / cards ----------
def hud(tex, Cm, u, v, frac, w, dist=None, roll=0.0):
    P, Lk = Cm['pos'], Cm['look']; fw = [Lk[i] - P[i] for i in range(3)]; n = math.sqrt(sum(c * c for c in fw)); fw = [c / n for c in fw]
    rt = [-fw[2], 0, fw[0]]; rn = math.hypot(rt[0], rt[2]) or 1; rt = [rt[0] / rn, 0, rt[2] / rn]
    up = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]]
    D = dist or min(0.6, 0.72 * n); Hh = 2 * D * math.tan(math.radians(Cm['fov']) / 2); W = Hh * 9 / 16
    pos = [P[i] + fw[i] * D + rt[i] * u * W + up[i] * v * Hh for i in range(3)]
    return {'tex': tex, 'pos': pos, 'yaw': math.degrees(math.atan2(-fw[0], -fw[2])), 'pitch': math.degrees(math.asin(fw[1])), 'roll': roll, 's': max(0.001, frac * W / w)}
def bill(tex, pos, Cm, size, roll=0.0, toward=0.0):
    P, Lk = Cm['pos'], Cm['look']; fw = [Lk[i] - P[i] for i in range(3)]; n = math.sqrt(sum(c * c for c in fw)); fw = [c / n for c in fw]
    p = [pos[i] - fw[i] * toward for i in range(3)]
    return {'tex': tex, 'pos': p, 'yaw': math.degrees(math.atan2(-fw[0], -fw[2])), 'pitch': math.degrees(math.asin(fw[1])), 'roll': roll, 's': max(0.001, size)}
def pop(f, c, ln=9): return back(ramp(f, c, c + 3)) * (1 - smooth(ramp(f, c + ln - 3, c + ln))) if c <= f < c + ln else 0.0
def chead_at(f):
    """Chara's head: pops off the neck at CUT, arcs to the floor, bounces, rolls toward the camera side, stops (until the screen goes black)."""
    if f < CUT or f >= RESET1: return None
    n0 = cl(CH1, 0, (0.0, 1.36, 0.0)); g = 0.115
    if f < HLAND:
        u = (f - CUT) / float(HLAND - CUT); p = (n0[0] + 0.55 * u, lerp(n0[1], g, u) + 0.55 * math.sin(math.pi * u), n0[2] + 0.35 * u)
        return {'pos': p, 'rot': [-220 * u, 40 * u, 160 * u], 'face': 'grin'}
    if f < 1262:
        u = (f - HLAND) / 16.0; p = (n0[0] + 0.55 + 0.35 * u, g + 0.18 * math.sin(math.pi * u), n0[2] + 0.35 + 0.2 * u)
        return {'pos': p, 'rot': [-220 - 120 * u, 40, 160 + 40 * u], 'face': 'grin'}
    u = easeout(ramp(f, 1262, 1310)); d = 1.2 * u
    p = (n0[0] + 0.9 + 0.85 * u, g, n0[2] + 0.55 + 0.6 * u)
    return {'pos': p, 'rot': [0, 40, 200 + math.degrees(d / g) * 0.9], 'face': 'grin'}
def throw_at(f):
    if f < THROW or f >= PULLH: return None
    jp = JS; cp = chara(THIT)[0]; yj = yaw_to(JS, cp)
    h0 = to_world(jp, yj, (-0.2, 1.9, 0.5)); tgt = cl(cp, chara(THIT - 2)[1]['yaw'], (0.0, 1.15, -0.2))
    if f < THIT:
        u = (f - THROW) / float(THIT - THROW); p = LV(h0, tgt, u); p = (p[0], p[1] + 0.35 * math.sin(math.pi * u), p[2])
        return {'pos': p, 'rot': [-90 - 900 * u, yj, 0]}
    # stuck in the back (shown by the rig's hback from THIT): hide the flier
    return None
def fx_points(f):
    PROPT.clear()
    PROPT.update({'star': SV, 'hole': (HOLEC[0], 0.4, HOLEC[2])})
    jp, jo = jason(f); cp, co = chara(f)
    PROPT['chest'] = to_world(jp, jo['yaw'], (0.0, 1.38, 0.15))
    PROPT['knife'] = cl(cp, co['yaw'], add(co['hands'][1], (0.0, 0.05, 0.12)))
    h = chead_at(f)
    if h: PROPT['head'] = h['pos']
    else: PROPT['head'] = cl(cp, co['yaw'], (0.0, 1.3, 0.0))
def fx(f, sid, Cm):
    ox = SX['ruins']; o = {}; cards = []
    acts = actors(f, sid); fx_points(f)
    W = lambda p: [p[0] + ox, p[1], p[2]]
    def at(who, h=None):
        a = next((a for a in acts if a['who'] == who), None)
        if not a: return None
        hp = head(a); return [hp[0], hp[1] if h is None else h, hp[2]]
    def burst(c, tx, p, sz, tw, ln=12):
        k = pop(f, c, ln)
        if k > 0.01 and p:
            vw = 2 * math.dist(Cm['pos'], p) * math.tan(math.radians(Cm['fov']) / 2) * 9 / 16; sz_ = min(sz, 0.42 * vw)
            cards.append(bill('fx_burst', p, Cm, sz_ * 1.35 * k, roll=(c * 37) % 40 - 20, toward=tw + 0.02))
            cards.append(bill(tx, p, Cm, sz_ * k, roll=(c * 13) % 24 - 12, toward=tw + 0.08))
    def tag(tex, c0, c1, u, v, frac, w, roll=-4):
        if c0 <= f < c1:
            k = back(ramp(f, c0, c0 + 8)) * (1 - smooth(ramp(f, c1 - 6, c1)))
            if k > 0.01: cards.append(hud(tex, Cm, u, v, frac * k, w, roll=roll + 1.5 * math.sin(f * 0.15)))
    def dmg(c, p, ln=34, sz=0.32):     # a red damage number floats up off the hit
        if c <= f < c + ln and p:
            u = (f - c) / float(ln); k = back(ramp(f, c, c + 4)) * (1 - smooth(ramp(f, c + ln - 6, c + ln)))
            cards.append(bill('tag_999', [p[0] + 0.1 * math.sin(c), p[1] + 0.35 + 0.5 * u, p[2]], Cm, sz * k, roll=(c * 7) % 20 - 10, toward=0.3))
    o['mount'] = 1 if SID[sid][3] == 'mount' else 0
    # the save star: glows when Chara touches it and every time Chara comes back; cracks under the hatchet; shatters
    gl = 0.0
    for c in [626] + chara_reset_frames(): gl = max(gl, 1 - smooth(ramp(f, c, c + 18)) if f >= c else 0.0)
    o['starglow'] = gl
    o['starcrack'] = smooth(ramp(f, STARHIT, SHATTER)) if f < SHATTER else 0.0
    o['starbreak'] = (f - SHATTER) / 30.0 if f >= SHATTER else -1.0
    o['petals'] = (f - LANDF) / 30.0 if LANDF <= f < LANDF + 70 else -1.0
    o['flat'] = smooth(ramp(f, LANDF, LANDF + 3)) * (1 - smooth(ramp(f, RISE + 10, 500)))
    o['black'] = max(fade_v(f, FADE1), fade_v(f, FADE2), fade_v(f, FADE3), fade_v(f, FADE4)) + 0.0 * fade_v(f, (FALL + 14, FALL + 22, 306, 307))
    h = chead_at(f)
    if h: o['chead'] = dict(h, pos=W(h['pos']))
    tw = throw_at(f)
    if tw: o['hatfly'] = tw
    # blood
    ev = None
    jstab = [jl(JA, 180, (-0.18, 1.62, 0.18)), jl(JA, 180, (0.04, 1.2, 0.22)), jl(JA, 180, (-0.07, 1.14, 0.22))]
    neck = cl(CH1, 0, (0.0, 1.36, 0.0)); pull = cl(chara(PULLH)[0], 0, (0.0, 0.3, 0.0))
    evs = [(c, p, (0.0, 0.4, 0.8), 2.0, 16) for c, p in zip(STAB, jstab)] + [(CUT, neck, (0.0, 1.0, 0.2), 3.0, 34)]
    for c in [KILL2, KILL3, KILL4] + MONT: evs.append((c, cl(CS, 0, (0.0, 1.2, 0.0)), (0.0, 0.6, -0.6), 2.4, 14))
    evs += [(STARHIT, add(SV, (0, 0, 0.0)), (0.0, 1.0, 0.0), 0.0, 1), (THIT, cl(chara(THIT)[0], 0, (0.0, 0.9, 0.0)), (0.0, 0.8, 0.2), 2.4, 20), (PULLH, add(pull, (0, 0.3, 0)), (0.0, 1.0, 0.0), 1.8, 14)]
    for c, pos, out, spd, ln in evs:
        if spd > 0 and c <= f < c + ln: ev = {'pos': W(pos), 't': (f - c) / 30.0, 'seed': c % 7, 'spd': spd, 'out': out}
    if ev: o['blood'] = ev
    pools = []
    if CUT + 20 <= f < RESET1: pools.append([ox + CH1[0], 0.0, CH1[2] + 0.5, 0.1 + 0.45 * smooth(ramp(f, CUT + 20, RESET1 - 20))])
    if f >= THIT + 18: pools.append([ox + chara(THIT)[0][0], 0.0, chara(THIT)[0][2] + 0.4, 0.1 + 0.35 * smooth(ramp(f, THIT + 18, THIT + 140))])
    if RESET1 <= f: pools.append([ox + JA[0] + 0.15, 0.0, JA[2] + 0.2, 0.18])
    o['pool'] = pools[:3]
    ja = at('jason'); ca = at('ch')
    # cards
    tag('tag_holes', 102, 168, 0, -0.32, 0.88, 1.6, roll=3)
    tag('tag_ug', 322, 357, 0, 0.32, 0.92, 1.6, roll=-3)
    tag('name_jason', 358, 402, 0, -0.3, 0.86, 1.6, roll=3)
    tag('tag_vs', 403, 428, 0.0, 0.3, 0.42, 1.0, roll=-6)
    tag('name_chara', 429, 454, 0, -0.3, 0.86, 1.6, roll=-3)
    tag('tag_saved', 630, 680, 0, 0.32, 0.8, 1.6, roll=3)
    tag('tag_load', 700, 737, 0, -0.3, 0.8, 1.6, roll=-3)
    tag('tag_greet', 778, 805, 0, 0.32, 0.9, 1.6, roll=3)
    tag('tag_load', 1404, 1450, 0, 0.32, 0.8, 1.6, roll=4)
    tag('tag_load', 1552, 1574, 0, 0.32, 0.8, 1.6, roll=-4)
    tag('tag_load', 1604, 1628, 0, 0.32, 0.8, 1.6, roll=4)
    tag('tag_x50', 1629, 1668, 0.2, 0.3, 0.42, 1.0, roll=-8)
    tag('tag_x100', 1669, 1712, -0.2, 0.3, 0.46, 1.0, roll=8)
    tag('tag_forever', 1805, 1836, 0, -0.3, 0.86, 1.6, roll=-3)
    tag('tag_noload', 2436, 2461, 0, 0.32, 0.85, 1.6, roll=3)
    tag('tag_noreset', 2462, 2494, 0, 0.32, 0.85, 1.6, roll=-3)
    tag('winner', 2496, 2545, 0, 0.3, 0.7, 1.0)
    tag('tag_det', 2565, 2598, 0, -0.32, 0.9, 1.6, roll=3)
    tag('tag_40', 2640, 2682, 0, -0.32, 0.9, 1.6, roll=-3)
    tag('tag_beat', 2753, 2830, 0, 0.32, 0.9, 1.6, roll=3)
    tag('tag_comment', 2831, 2872, 0, 0.3, 0.85, 1.6, roll=-3)
    burst(LANDF, 'fx_thud', W((0.0, 0.5, 0.2)), 0.7, 0.3, 14)
    burst(RUN0 + 6, 'fx_whoosh', ca and [ca[0], ca[1] - 0.3, ca[2]], 0.45, 0.3, 12)
    for c, p in zip(STAB, jstab): burst(c, 'fx_stab', W(add(p, (0.15, 0.1, 0.1))), 0.5, 0.3, 12)
    for i, c in enumerate([904, 916, 930, 946, 958]): dmg(c, W(add(jstab[0], (0.25 * math.sin(i * 2.1), 0.1 * i, 0.1))))
    for i, c in enumerate([STAB[1] + 2, STAB[1] + 14, STAB[2] + 2, STAB[2] + 12, 1100, 1108, 1116, 1124, 1132, 1140]):
        dmg(c, W(add(jstab[1], (0.3 * math.sin(i * 2.3), 0.12 * (i % 4), 0.1))), 30, 0.3)
    burst(SWING, 'fx_slash', W(add(neck, (0.0, 0.1, 0.1))), 0.7, 0.3, 14)
    burst(1270, 'fx_roll', h and W(add(h['pos'], (0, 0.3, 0))) if h else None, 0.4, 0.2, 18)
    for c in [KILL2, KILL3, KILL4]: burst(c, 'fx_chop', W(cl(CS, 0, (0.0, 1.3, 0.2))), 0.6, 0.3, 12)
    for c in MONT: burst(c, 'fx_hack', W(cl(CS, 0, (0.0, 1.3, 0.2))), 0.5, 0.3, 9)
    for c in (1741, 1760, 1785, 1810): burst(c, 'fx_haha', ca and [ca[0] + 0.15, ca[1] + 0.25, ca[2]], 0.5, 0.3, 16)
    burst(STARHIT, 'fx_chop', W(add(SV, (0, 0.2, 0.15))), 0.5, 0.3, 12)
    burst(SHATTER, 'fx_shatter', W(add(SV, (0, 0.25, 0.15))), 0.8, 0.3, 18)
    burst(THROW + 2, 'fx_whoosh', W(to_world(JS, 0, (0.0, 1.9, 0.6))), 0.45, 0.3, 10)
    burst(THIT, 'fx_thunk', W(cl(chara(THIT)[0], 0, (0.0, 1.1, 0.0))), 0.6, 0.3, 14)
    if cards: o['cards'] = cards
    return o

def _segd(p1, q1, p2, q2):
    d1 = [q1[i] - p1[i] for i in range(3)]; d2 = [q2[i] - p2[i] for i in range(3)]; r = [p1[i] - p2[i] for i in range(3)]
    a = sum(x * x for x in d1); e = sum(x * x for x in d2); f_ = sum(d2[i] * r[i] for i in range(3)); c = sum(d1[i] * r[i] for i in range(3)); b = sum(d1[i] * d2[i] for i in range(3))
    den = a * e - b * b; s_ = clamp((b * f_ - c * e) / den) if den > 1e-9 else 0.0; t_ = (b * s_ + f_) / e if e > 1e-9 else 0.0
    if t_ < 0: t_ = 0.0; s_ = clamp(-c / a) if a > 1e-9 else 0.0
    elif t_ > 1: t_ = 1.0; s_ = clamp((b - c) / a) if a > 1e-9 else 0.0
    return math.dist([p1[i] + d1[i] * s_ for i in range(3)], [p2[i] + d2[i] * t_ for i in range(3)])
NO_SOLVE = {'s21', 's24', 's25', 's01', 's02', 's03', 's05', 's06', 's07', 's12', 's13', 's14', 's18', 's29', 's32', 's41', 's43', 's46', 's47', 's51', 's55', 's56', 's57'}
RIG_W = ('jason', 'ch')
def _blocked(p, T, tpts, acts):
    for a in acts:
        hp = head(a)
        if any(math.hypot(hp[0] - q[0], hp[2] - q[2]) < 0.3 for q in tpts + [T]): continue
        base = (a['x'], a['y'] + 0.2, a['z'])
        if abs(a['opts'].get('pitch', 0)) > 40: base = (a['x'], a['y'], a['z']); hp = (hp[0], a['y'] + 0.3, hp[2])
        if math.dist(p, hp) < 0.6 or _segd(p, T, base, hp) < 0.36: return True
    return False
def fix_cam_keys():
    for sid, ks in CAM.items():
        if sid in NO_SOLVE: continue
        ox = SX[SID[sid][3]]; new = []
        for k in ks:
            acts = actors(k[0], sid); fx_points(k[0]); pts = []
            T = target(k[1], acts, ox, pts)
            who = k[1][0] if isinstance(k[1], tuple) and isinstance(k[1][0], str) and k[1][0] in RIG_W else None
            ta = next((a for a in acts if a['who'] == who), None) if who else None
            dist = k[4]; fov = k[5]
            if ta is not None:
                need = 0.95 if k[1][1] > 1.3 else 1.9
                dist = max(dist, need / (2 * math.tan(math.radians(fov) / 2)))
            el = clamp(k[3], -24, 28) if ta is not None else k[3]
            best = None
            for off in (0, 15, -15, 30, -30, 45, -45, 60, -60, 80, -80, 100, -100, 130, -130, 160, -160, 180):
                p = campos((0, 0, k[2] + off, el, dist), T)
                if ta is not None and abs(ta['opts'].get('pitch', 0)) < 40:
                    yw = ta['opts'].get('yaw', 0); dd = (k[2] + off - yw + 180) % 360 - 180
                    if abs(dd) > 80: continue
                if not _blocked(p, T, pts, acts): best = k[2] + off; break
            if best is None and ta is not None: best = ta['opts'].get('yaw', 0) + 25
            az = best if best is not None else k[2]
            new.append((k[0], k[1], az, el, dist) + tuple(k[5:]))
        CAM[sid] = new
def state(f, sid):
    s = SID[sid]; Cm = cam_at(f, sid); d = math.dist(Cm['pos'], Cm['look'])
    return {'sid': sid, 'set': s[3], 'cam': Cm, 'dof': {'focus': d, 'cinf': 0}, 'actors': actors(f, sid), 'fx': fx(f, sid, Cm)}
if __name__ == '__main__':
    import sys
    fix_cam_keys()
    for sid in CAM: print(sid, [(k[0], round(k[2])) for k in CAM[sid]]) if '-v' in sys.argv else None
    frames = []
    for f in range(TOTAL):
        S_ = shot_at(f); r = {'f': f, **state(f, S_[0])}; i = SHOTS.index(S_); XF = S_[4]
        if XF and i < len(SHOTS) - 1 and f > S_[2] - XF: w = (f - (S_[2] - XF)) / (XF + 1.0); r['blend'] = {'w': w, **state(f, SHOTS[i + 1][0])}
        frames.append(r)
    os.makedirs(os.path.join(H, 'data'), exist_ok=True)
    json.dump(frames, open(os.path.join(H, 'data', 'frames.json'), 'w'))
    print('frames', len(frames))
