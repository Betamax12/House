"""Jason vs the Wrong Turn killers (part 7): shot timeline -> data/frames.json for the Blender 3D driver.
Timed to work/voice_tight.wav (85.39 s; word times in work/words_aligned.json) -> 2562 frames @ 30 fps. World coords: three.js Y-up metres.
Set 'shack' (x 1080) is the brothers' cabin now; the trail runs +z from its door into the woods (blender/forest.py, blender/wt_set.py).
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

SX = {'shack': 1080}
BSC = {'tf': (0.95, 1.0, 0.95), 'st': (1.08, 1.0, 1.08), 'oe': (0.9, 0.86, 0.9), 'jason': (1.0, 1.0, 1.0)}
TOTAL = 2562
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

# ---- marks (cabin-local; door at z 2.95, the trail runs +z into the woods) ----
J0 = (0.9, 0.0, 27.0)            # Jason walking in, toward the cabin (yaw 180)
JW = (0.9, 0.0, 13.35)           # his foot catches the tripwire (z 13.2)
JF = (0.95, 0.0, 9.6)            # where Saw-Tooth meets him
WIREP = (0.9, 0.14, 13.2); BELLP = (2.15, 1.55, 12.78)
SPX, SPZ, STY = -1.4, 7.75, 2.6
TFS = (SPX, STY, SPZ)            # Three Finger on his tree stand
STH = (3.2, 0.0, 7.55)           # Saw-Tooth behind the pine at (2.75, 8.5)
STA = (0.95, 0.0, 8.25)          # Saw-Tooth's attack mark (faces +z)
OEH = (-1.15, 0.0, 11.3)         # One-Eye crouched behind the bush
OER = (0.95, 0.0, 10.45)         # behind Jason
OEB = (0.95, 0.5, 10.12)         # on his back
BT = (-0.2, 0.0, 7.4)            # the bear trap
PIT = (-0.85, 0.7, 4.7)          # the cook pot
TFL = (-0.9, 0.0, 6.9)           # Three Finger lands here after jumping down
TFI = (1.1, 0.0, 2.25)           # inside, at the door
WO = (-0.3, 0.0, 3.75)           # Jason outside the front wall
JIN = (-0.3, 0.0, 2.3)           # inside, through the hole
TFB = (0.6, 0.0, -1.7)           # Three Finger backs off to here
TFW = (0.6, 0.0, -2.45)          # against the back wall
JNK = (1.65, 0.0, 6.85)          # Jason by Saw-Tooth's neck (pulls the hatchets out)
YTF = yaw_to(TFS, JW)
# key frames (from the word times)
TRIP = 696; RING = 722
REL = [766, 804, 832]; HIT = [774, 812, 840]; NOCK = [754, 795, 822]
AX = 1087                        # the axe sinks into his ribs
NK = 1240                        # both hatchets into Saw-Tooth's neck
STF = 1285                       # Saw-Tooth falls
OEJ = 1352; OEL = 1362           # One-Eye leaps / lands on his back
CATCH = 1472; THR = 1548; LAND = 1598; SNAP = 1610
YANK = 1712; DOOR = 1730; BAR = 1742; POKE = 1829; SMASH = 1862
PULL = [2100, 2125, 2148]; STAB = 2182; DROP = 2078; PICK = 2203
TPOUT = 2214
def hit_pt(i, pos, yaw, hu=0.16):
    """Where arrow i is stuck in Jason's chest (cabin-local)."""
    x, y, z = [(-0.08, 0.12, 0.08), (0.1, 0.03, 0.09), (-0.03, -0.12, 0.1)][i]
    return to_world(pos, yaw, (x, 1.38 + y, 0.12 + z + 0.42 * math.sin(hu) * 0.3))

# ---- shots: start frames; (id, first, last, set, dissolve frames, inside?) ----
_SB = [0, 35, 64, 100, 148, 204, 303, 373, 435, 467, 498, 533, 587, 675, 719, 752, 807, 839, 871, 954, 1015, 1079, 1151, 1195, 1285, 1335, 1385,
       1462, 1532, 1600, 1675, 1726, 1763, 1797, 1858, 1899, 1966, 2005, 2075, 2165, 2214, 2269, 2361, 2442, 2525]
INSIDE = {'s32', 's33', 's34', 's35', 's36', 's37', 's38', 's39', 's40'}
SHOTS = []
for k, a_ in enumerate(_SB):
    b_ = (_SB[k + 1] - 1) if k + 1 < len(_SB) else TOTAL - 1
    sid = f's{k + 1:02d}'
    SHOTS.append((sid, a_, b_, 'shack', 0 if k + 1 == len(_SB) else 5, 1 if sid in INSIDE else 0))
SID = {s[0]: s for s in SHOTS}
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]
def K(f, t, az, el, d, fov=44, roll=0.0, ease='smooth', dy=-0.08): return (f, t, az, el, d, fov, roll, ease, dy)
CAM = {
  's01': [K(0, (0.9, 1.0, 25.5), 190, 18, 7.0, 50, 0, 'easeout'), K(34, 'jason', 195, 16, 6.0, 48)],
  's02': [K(35, ('jason', 1.1), 150, 10, 2.9, 44, 0, 'easeout'), K(63, ('jason', 1.15), 125, 8, 2.6, 42)],
  's03': [K(64, ('jason', 1.85), 215, 2, 1.25, 38, 0, 'easeout'), K(99, ('jason', 1.85), 190, 0, 1.05, 36)],
  's04': [K(100, ('jason', 1.88), 165, 0, 0.95, 32, 0, 'easeout'), K(147, ('jason', 1.88), 180, -2, 0.78, 30)],
  's05': [K(148, ('jason', 0.5), 105, 4, 1.8, 46, 0, 'easeout'), K(175, ('jason', 0.6), 95, 6, 1.7, 46), K(203, ('jason', 1.2), 120, 4, 2.6, 46)],
  's06': [K(204, ('jason', 1.0), 200, 30, 6.5, 50, 0, 'easeout'), K(245, ('jason', 1.0), 175, 40, 8.0, 50), K(272, ('jason', 1.0), 150, 34, 7.0, 50), K(302, ('jason', 1.2), 140, 20, 5.0, 48)],
  's07': [K(303, ('jason', 1.6), 190, -12, 2.6, 46, 0, 'easeout'), K(340, ('jason', 1.7), 165, -14, 2.2, 44), K(372, ('jason', 1.7), 150, -10, 2.4, 44)],
  's08': [K(373, (1.0, 1.6, 3.6), 20, 8, 7.5, 48, 0, 'easeout'), K(405, (0.6, 1.5, 3.4), 0, 6, 5.6, 46), K(434, (0.2, 1.4, 3.2), -20, 10, 4.8, 46)],
  's09': [K(435, ('tf', 1.6), 60, -14, 2.4, 44, 0, 'easeout'), K(466, ('tf', 1.7), 40, -10, 1.8, 40)],
  's10': [K(467, ('st', 1.6), 230, 2, 2.0, 42, 0, 'easeout'), K(497, ('st', 1.7), 210, 0, 1.6, 40)],
  's11': [K(498, ('oe', 1.0), 20, 8, 1.6, 42, 0, 'easeout'), K(532, ('oe', 1.1), 0, 6, 1.3, 40)],
  's12': [K(533, (0.6, 1.2, 9.6), 35, 38, 8.5, 50, 0, 'easeout'), K(560, (0.6, 1.2, 9.6), 15, 42, 8.5, 50), K(586, (0.6, 1.2, 9.6), 355, 46, 9.0, 50)],
  's13': [K(587, 'pot', 40, 26, 2.6, 44, 0, 'easeout'), K(625, 'pot', 15, 32, 2.2, 42), K(645, (0.9, 2.2, 3.0), 10, 4, 2.0, 44), K(674, (0.9, 2.2, 3.0), 340, 2, 1.7, 42)],
  's14': [K(675, ('jason', 0.35), 120, 6, 1.6, 44, 0, 'easeout'), K(696, 'wire', 60, 22, 2.2, 44), K(718, ('jason', 1.0), 60, 6, 2.4, 44)],
  's15': [K(719, 'bell', 250, 6, 1.4, 42, 0, 'easeout'), K(751, 'bell', 280, 2, 1.2, 40)],
  's16': [K(752, ('tf', 1.5), 25, 8, 1.9, 42, 0, 'easeout'), K(771, ('tf', 1.5), 45, 6, 1.7, 40), K(774, ('jason', 1.4), 140, 2, 2.0, 42), K(806, ('jason', 1.45), 150, 0, 1.7, 40)],
  's17': [K(807, ('jason', 1.5), 215, 4, 2.3, 42, 0, 'easeout'), K(838, ('jason', 1.5), 200, 2, 2.0, 40)],
  's18': [K(839, ('jason', 1.5), 125, 2, 2.4, 44, 0, 'easeout'), K(870, ('jason', 1.5), 110, 0, 2.2, 42)],
  's19': [K(871, ('tf', 1.7), 120, -24, 2.6, 44, 0, 'easeout'), K(910, ('tf', 1.8), 80, -20, 2.0, 42), K(953, ['tf', 'jason'], 70, 10, 6.5, 48)],
  's20': [K(954, ('jason', 1.4), 185, 4, 2.4, 44, 0, 'easeout'), K(985, ('jason', 1.4), 170, 2, 2.6, 44), K(1014, ('jason', 1.3), 145, 2, 2.6, 44)],
  's21': [K(1015, ('st', 1.4), 45, 2, 2.6, 44, 0, 'easeout'), K(1045, ['st', 'jason'], 80, 6, 3.6, 46), K(1078, ['st', 'jason'], 100, 4, 3.0, 46)],
  's22': [K(1079, ['st', 'jason'], 70, 2, 2.6, 44, 0, 'easeout'), K(1100, 'axe', 120, 10, 1.2, 40), K(1150, 'axe', 150, 6, 1.0, 38)],
  's23': [K(1151, ('jason', 1.7), 125, -10, 1.7, 40, 0, 'easeout'), K(1194, ('jason', 1.7), 110, -6, 1.5, 38)],
  's24': [K(1195, ['jason', 'st'], 95, 8, 3.2, 46, 0, 'easeout'), K(1228, ['jason', 'st'], 80, -6, 3.0, 46), K(1250, ('st', 1.5), 60, 2, 1.7, 42), K(1284, ['jason', 'st'], 50, 6, 3.2, 46)],
  's25': [K(1285, ['jason', 'st'], 300, 14, 3.6, 46, 0, 'easeout'), K(1310, (0.95, 0.6, 7.6), 290, 26, 3.0, 46), K(1334, ('jason', 1.4), 230, 6, 2.6, 44)],
  's26': [K(1335, ['oe', 'jason'], 300, 4, 4.0, 48, 0, 'easeout'), K(1362, ['oe', 'jason'], 250, 6, 3.0, 46), K(1384, ['oe', 'jason'], 220, 4, 2.6, 44)],
  's27': [K(1385, ('jason', 1.9), 140, 4, 1.8, 42, 0, 'easeout'), K(1420, ('jason', 1.95), 165, 2, 1.5, 40), K(1461, ('jason', 1.95), 195, 0, 1.3, 38)],
  's28': [K(1462, ('jason', 1.95), 160, 2, 1.3, 38, 0, 'easeout'), K(1490, ('jason', 1.85), 150, 6, 2.3, 40), K(1531, ('jason', 1.85), 135, 4, 2.1, 38)],
  's29': [K(1532, ['jason', 'oe'], 205, 8, 3.4, 46, 0, 'easeout'), K(1560, ['jason', 'oe'], 200, 12, 4.6, 48), K(1599, ['oe', 'trap'], 190, 22, 3.4, 46)],
  's30': [K(1600, 'trap', 40, 32, 2.9, 44, 0, 'easeout'), K(1625, 'trap', 20, 38, 2.5, 42), K(1650, ['jason', 'trap'], 20, 16, 4.0, 46), K(1674, ['jason', 'trap'], 0, 14, 4.4, 46)],
  's31': [K(1675, ('tf', 1.4), 70, 6, 3.2, 46, 0, 'easeout'), K(1700, ('tf', 1.2), 45, 8, 3.4, 46), K(1725, ('tf', 1.2), 20, 10, 3.8, 46)],
  's32': [K(1726, ('tf', 1.5), 200, 4, 1.8, 44, 0, 'easeout'), K(1742, ('tf', 1.3), 275, 8, 1.9, 42), K(1762, ('tf', 1.6), 160, 2, 1.6, 42)],
  's33': [K(1763, ('tf', 1.6), 150, 6, 1.9, 44, 0, 'easeout'), K(1796, ('tf', 1.6), 120, 4, 1.7, 42)],
  's34': [K(1797, ('tf', 1.6), 130, 2, 1.8, 44, 0, 'easeout'), K(1826, ['tf', 'poke'], 150, 4, 2.2, 44), K(1857, ['tf', 'poke'], 165, 6, 2.6, 46)],
  's35': [K(1858, 'hole', 170, 8, 2.7, 48, 0, 'easeout'), K(1880, ('jason', 1.5), 175, 2, 2.4, 46), K(1898, ('jason', 1.6), 165, 0, 2.1, 44)],
  's36': [K(1899, ('tf', 1.5), 330, 4, 1.8, 44, 0, 'easeout'), K(1935, ('tf', 1.6), 350, 2, 1.6, 42), K(1965, ('tf', 1.5), 10, 6, 2.6, 44)],
  's37': [K(1966, ('tf', 1.55), 325, 10, 2.2, 42, 0, 'easeout'), K(2004, ('tf', 1.55), 300, 8, 2.0, 40)],
  's38': [K(2005, ('jason', 1.35), 190, 2, 1.5, 40, 0, 'easeout'), K(2035, 'chest', 170, 4, 1.7, 40), K(2074, ['jason', 'tf'], 90, 6, 3.0, 46)],
  's39': [K(2075, ['jason', 'tf'], 100, 4, 2.8, 46, 0, 'easeout'), K(2104, ('jason', 1.55), 150, 2, 2.3, 42), K(2130, ('jason', 1.55), 125, 2, 2.2, 42), K(2164, ['jason', 'tf'], 95, 6, 2.6, 44)],
  's40': [K(2165, ['jason', 'tf'], 80, 4, 2.6, 44, 0, 'easeout'), K(2186, ('tf', 1.35), 30, 4, 2.2, 42), K(2213, ['tf', 'jason'], 60, 10, 2.6, 44)],
  's41': [K(2214, ('jason', 1.5), 20, -10, 3.4, 48, 0, 'easeout'), K(2240, ('jason', 1.6), 0, -14, 2.6, 46), K(2268, ('jason', 1.7), -20, -10, 2.4, 46)],
  's42': [K(2269, (0.5, 0.6, 7.2), 60, 30, 5.5, 50, 0, 'easeout'), K(2300, (0.5, 0.8, 7.0), 20, 44, 7.0, 50), K(2330, (0.4, 0.8, 6.8), -20, 50, 8.0, 50), K(2360, ('jason', 1.4), -40, 30, 5.5, 50)],
  's43': [K(2361, ('jason', 1.7), 20, 2, 2.2, 44, 0, 'easeout'), K(2400, ('jason', 1.7), 345, 0, 1.8, 42), K(2441, ('jason', 1.6), 315, 4, 2.4, 44)],
  's44': [K(2442, ('jason', 1.3), 340, 6, 3.4, 46, 0, 'easeout'), K(2475, ('jason', 1.4), 20, 8, 3.0, 46), K(2500, ('jason', 1.4), 60, 6, 2.8, 46), K(2524, ('jason', 1.3), 160, 10, 3.6, 46)],
  's45': [K(2525, ('jason', 1.3), 175, 14, 4.2, 48, 0, 'easeout'), K(2561, ('jason', 1.6), 185, 32, 8.5, 52)],
}
OBST_OUT = {'shack': [BX(0.0, 0.0, 7.0, 6.0, 4.6, 0.3)]}
BOUND_OUT = (-40.0, 40.0, -40.0, 40.0, 30.0); BOUND_IN = {'shack': (-3.15, 3.15, -2.65, 2.65, 2.35)}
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
PROPT_NAMES = ('wire', 'bell', 'trap', 'pot', 'arrow', 'axe', 'poke', 'hole', 'quiver', 'chest', 'knife', 'stand')
def campos(k, T):
    az, el = math.radians(k[2]), math.radians(k[3])
    return [T[0] + k[4] * math.sin(az) * math.cos(el), T[1] + k[4] * math.sin(el), T[2] + k[4] * math.cos(az) * math.cos(el)]
HITS = [(TRIP, 0.02, 8), (RING, 0.015, 6)] + [(c, 0.05, 10) for c in HIT] + [(AX, 0.07, 12), (NK, 0.08, 14), (STF + 16, 0.05, 10), (OEL, 0.05, 10), (CATCH, 0.04, 8),
       (LAND, 0.06, 10), (SNAP, 0.1, 16), (DOOR, 0.04, 8), (POKE, 0.05, 10), (SMASH, 0.1, 16), (STAB, 0.07, 12)] + [(c, 0.03, 8) for c in PULL]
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
# Jason-local points for the knife fight (One-Eye on his back)
TIP = (0.06, 1.9, 0.30); KH = (0.26, 2.06, 0.08); KH0 = (0.36, 2.45, -0.22)
def oe_flight(f):
    """One-Eye thrown over Jason's head into the trap: root position + pitch (yaw 180)."""
    u = smooth(ramp(f, THR, LAND)); c0 = add(OEB, (0, 0.86, 0)); land_root = (BT[0], 0.15, BT[2] - 0.92)
    c1 = add(land_root, _rot((0, 0.86, 0), 270, 180))
    c = LV(c0, c1, u); c = (c[0], c[1] + 1.7 * math.sin(math.pi * u), c[2]); pt = 270 * smooth(ramp(f, THR + 2, LAND - 2))
    return sub(c, _rot((0, 0.86, 0), pt, 180)), pt
def drop_pos(): return to_world(jtf_mark(), yaw_to(jtf_mark(), TFW), (-0.38, 0.03, 0.3))
def jtf_mark(): d = unit(sub(JIN, TFB)); return (TFB[0] + d[0] * 0.95, 0.0, TFB[2] + d[2] * 0.95)
def tf_chest_w(f):
    return to_world(TFW, yaw_to(TFW, jtf_mark()), (0, 1.38, 0.18), BSC['tf'])

# ---- Jason ----
import functools
@functools.lru_cache(maxsize=None)
def jason(f):
    o = {'mask': 1, 'maskt': 'half', 'arms': 'hands', 'hunch': 0.16, 'blood': 0.9, 'back': 1, 'wsh': 1, 'wlg': 1, 'wbk': 3, 'hat': 1, 'hat2': 1, 'hands': HANG}
    o['arrows'] = sum(1 for c in HIT if f >= c); o['arrout'] = [i for i, c in enumerate(PULL) if f >= c]
    if f >= AX: o['axerib'] = 1
    if NK <= f < YANK: o['hat'] = 0; o['hat2'] = 0
    if POKE - 2 <= f < 1852: o['hat2'] = 0
    if DROP <= f < PICK: o['hat2'] = 0
    np_ = len(o['arrout']); o['harr'] = np_ if f < STAB else 0
    for c in HIT: o['lean'] = o.get('lean', 0) - 0.14 * spike(f, c, 1.0, 10); o['hunch'] += 0.12 * spike(f, c, 1.0, 10)
    if f < TRIP:      # walks in along the trail toward the cabin, a hatchet in each hand
        p = path(f, [(0, J0), (TRIP, JW)], lin)
        o.update(yaw=180, walk=1, head_turn=snapv(f, [(0, 0), (64, -12), (100, 6), (148, 0), (230, 16), (300, 0), (420, -14), (560, 10), (640, 0)], 6),
                 head_tilt=snapv(f, [(0, 4), (64, 10), (100, -2), (148, 6), (300, 2)], 6))
        return p, o
    if f < 954:       # trips the wire, stops; the bell; three arrows; Three Finger laughing up in the tree
        o.update(yaw=180, lean=o.get('lean', 0) + 0.18 * spike(f, TRIP, 1.0, 12),
                 head_tilt=snapv(f, [(TRIP, 4), (TRIP + 4, 26), (RING - 2, 6), (752, -16), (HIT[0] + 6, 30), (HIT[0] + 22, -12), (HIT[1] + 6, 28), (HIT[1] + 20, -10), (HIT[2] + 6, 30), (HIT[2] + 24, 10), (880, -18)], 4),
                 head_turn=snapv(f, [(TRIP, 0), (RING - 2, -40), (752, 20), (HIT[0] + 6, 4), (HIT[0] + 22, 22), (HIT[1] + 6, -6), (HIT[1] + 20, 20), (HIT[2] + 6, 0), (880, 24)], 4))
        return JW, o
    if f < 1058:      # doesn't stop walking
        p = path(f, [(958, JW), (1056, JF)], lin); o.update(yaw=180, walk=1 if 958 <= f < 1056 else 0, head_tilt=snapv(f, [(954, -6), (990, 2)], 6), head_turn=snapv(f, [(954, 20), (980, 0), (1020, -30)], 6))
        return p, o
    if f < 1195:      # the axe sinks into his ribs; he looks down at it
        o.update(yaw=180, hunch=0.16 + 0.2 * spike(f, AX, 1.0, 14), lean=-0.05 * spike(f, AX, 1.0, 14),
                 head_turn=snapv(f, [(1058, -30), (1066, 0), (AX, -18), (1161, -32)], 4), head_tilt=snapv(f, [(1058, 0), (AX, 8), (AX + 14, -2), (1161, 38), (1185, 30)], 4))
        return JF, o
    if f < STF:       # both hatchets up high, then down into his neck
        stn = to_local(JF, 180, (0.95, 1.62, 8.62))
        up_ = ((-0.32, 2.2, 0.05), (0.32, 2.2, 0.05)); hit_ = ((-0.24, 1.8, 0.78), (0.24, 1.8, 0.78))
        u = 0.0
        if f >= NK - 6: u = easein(ramp(f, NK - 6, NK))
        hands = (LV(up_[0], hit_[0], u), LV(up_[1], hit_[1], u)) if f >= 1214 else (snap3(f, [(1195, HANG[0]), (1200, up_[0])], 4), snap3(f, [(1195, HANG[1]), (1200, up_[1])], 4))
        if f >= NK + 10: hands = (snap3(f, [(NK + 10, hit_[0]), (NK + 18, (-0.42, 1.15, 0.38))], 4), snap3(f, [(NK + 10, hit_[1]), (NK + 18, (0.42, 1.15, 0.38))], 4))
        md = lambda s_: unit((s_ * -0.25 * u + s_ * 0.1 * (1 - u), lerp(1.0, -0.55, u), lerp(-0.35, 0.8, u)))
        o.update(yaw=180, hands=hands, mdirL2=md(-1) if f < NK + 2 else None, mdirR=md(1) if f < NK + 2 else None, hunch=0.16 + 0.3 * u - 0.12 * (1 - u) * (f >= 1214),
                 head_tilt=snapv(f, [(1195, 30), (1200, -8), (NK - 6, -12), (NK, 14), (NK + 20, 6)], 4), head_turn=0, crouch=0.1 * u)
        return JF, o
    if f < OEJ:       # watches Saw-Tooth go down
        o.update(yaw=180, hands=((-0.42, 1.1, 0.36), (0.42, 1.1, 0.36)), head_tilt=snapv(f, [(STF, 6), (STF + 18, 24)], 4), head_turn=snapv(f, [(STF, 0), (1320, 10)], 4))
        return JF, o
    if f < THR:       # One-Eye on his back: grabs at him; catches the knife an inch from his eye; holds it there
        hr = snap3(f, [(OEJ, (0.42, 1.1, 0.36)), (OEL, (0.38, 1.7, 0.2)), (1400, (0.3, 2.0, -0.05)), (1430, (0.4, 1.6, 0.25))], 4)
        hl = snap3(f, [(OEJ, (-0.42, 1.1, 0.36)), (OEL, (-0.36, 1.8, 0.0)), (1400, (-0.25, 2.05, -0.1)), (1430, (-0.38, 1.5, 0.25))], 4)
        if f >= CATCH - 6:
            kp = oe_knife_hand(f); hr = add(kp, (0.02, -0.04, 0.03)) if f >= CATCH else LV((0.4, 1.6, 0.25), add(kp, (0.02, -0.04, 0.03)), easein(ramp(f, CATCH - 6, CATCH)))
        o.update(yaw=180, hands=(hl, hr), hunch=0.16 + 0.25 * spike(f, OEL, 1.0, 14), head_turn=snapv(f, [(OEJ, 0), (OEL, 30), (1400, -20), (1440, 14), (CATCH, 6)], 4),
                 head_tilt=snapv(f, [(OEJ, 0), (OEL, -10), (1420, -4), (CATCH, -14)], 4), crouch=0.12 * spike(f, OEL, 1.0, 16))
        return JF, o
    if f < 1660:      # throws him over his head into the trap; watches it snap
        u = smooth(ramp(f, THR - 8, THR + 10))
        h0 = (0.24, 2.05, 0.0); h1 = (0.2, 1.15, 0.7)
        hr = LV(h0, h1, u) if f < THR + 30 else snap3(f, [(THR + 30, h1), (THR + 40, HANG[1])], 4)
        hl = LV((-0.2, 2.0, -0.05), (-0.25, 1.2, 0.65), u) if f < THR + 30 else snap3(f, [(THR + 30, (-0.25, 1.2, 0.65)), (THR + 40, HANG[0])], 4)
        if f < THR - 8: hr = add(oe_knife_hand(f), (0.02, -0.04, 0.03)); hl = (-0.2, 2.0, -0.05)
        o.update(yaw=180, hands=(hl, hr), hunch=0.16 + 0.45 * u * (1 - smooth(ramp(f, THR + 25, THR + 45))), crouch=0.15 * u * (1 - smooth(ramp(f, THR + 25, THR + 45))),
                 head_tilt=snapv(f, [(THR - 8, -16), (THR + 8, 20), (LAND, 26), (SNAP, 30)], 4), head_turn=snapv(f, [(THR - 8, 10), (THR + 8, -6)], 4))
        return JF, o
    if f < 1722:      # walks to Saw-Tooth; pulls both hatchets out of his neck
        p = path(f, [(1662, JF), (1696, JNK)], lin); y = snapy(f, [(1660, 180), (1664, yaw_to(JF, JNK)), (1696, yaw_to(JNK, (0.95, 0, 6.65)))], 5)
        dn = smooth(ramp(f, 1698, 1708)) * (1 - smooth(ramp(f, YANK, YANK + 10)))
        tl = to_local(JNK, yaw_to(JNK, (0.95, 0, 6.65)), (0.95, 0.35, 6.75))
        o.update(yaw=y, walk=1 if 1662 <= f < 1695 else 0, crouch=0.5 * dn, hunch=0.16 + 0.5 * dn, head_tilt=10 + 25 * dn,
                 hands=(LV(HANG[0], add(tl, (-0.12, 0.05, -0.05)), dn), LV(HANG[1], add(tl, (0.12, 0.05, 0.05)), dn)))
        if f < YANK: o['hat'] = 0; o['hat2'] = 0
        return p, o
    if f < SMASH:     # to the cabin; a hatchet through the wall
        yw = yaw_to(JNK, WO)
        p = path(f, [(1724, JNK), (1796, WO)], lin); y = snapy(f, [(1722, yaw_to(JNK, (0.95, 0, 6.65))), (1726, yw), (1792, 180)], 6)
        hl = HANG[0]
        if f >= 1806:
            hl = snap3(f, [(1806, HANG[0]), (1812, (-0.4, 2.05, 0.05)), (POKE - 4, (-0.4, 2.05, 0.05))], 4)
            if POKE - 4 <= f < 1852: hl = LV((-0.4, 2.05, 0.05), (-0.05, 1.5, 0.62), easein(ramp(f, POKE - 4, POKE))) if f < POKE else (-0.05, 1.5, 0.62)
            if f >= 1852: hl = snap3(f, [(1852, (-0.05, 1.5, 0.62)), (1856, (-0.42, 1.2, 0.4))], 3)
        o.update(yaw=y, walk=1 if 1724 <= f < 1795 else 0, hands=(hl, HANG[1]), mdirL2=(0.2, 1.0, -0.3) if 1810 <= f < POKE - 2 else None,
                 hunch=0.16 + 0.2 * ramp(f, SMASH - 6, SMASH), lean=0.15 * ramp(f, SMASH - 6, SMASH))
        return p, o
    if f < 2005:      # through the wall; faces him
        p = path(f, [(SMASH, WO), (1888, JIN)], lin); yt = yaw_to(JIN, TFB)
        o.update(yaw=snapy(f, [(SMASH, 180), (1890, yt)], 6), walk=1 if SMASH <= f < 1887 else 0, hunch=snapv(f, [(SMASH, 0.36), (SMASH + 10, 0.16)], 4),
                 hands=((-0.42, 1.0, 0.3), (0.42, 1.0, 0.3)), head_tilt=snapv(f, [(SMASH, 8), (1890, -4)], 4), head_turn=snapv(f, [(1890, 0), (1970, -6)], 6))
        return p, o
    jt = jtf_mark(); yj = yaw_to(jt, TFW)
    if f < 2075:      # walks up to him
        p = path(f, [(2008, JIN), (2068, jt)], lin); o.update(yaw=snapy(f, [(2005, yaw_to(JIN, TFB)), (2008, yaw_to(JIN, jt)), (2066, yj)], 6), walk=1 if 2008 <= f < 2067 else 0, head_tilt=-2)
        return p, o
    if f < TPOUT:     # drops the left hatchet; pulls the arrows out one by one; stabs them back into him; picks the hatchet up
        hl = (-0.42, 0.95, 0.3)
        if f < 2090: hl = snap3(f, [(2075, HANG[0]), (DROP - 3, (-0.45, 0.8, 0.32)), (DROP + 4, (-0.4, 1.05, 0.3))], 4)
        for i, c in enumerate(PULL):
            ap = to_local(jt, yj, hit_pt(i, jt, yj)); grab = add(ap, (0.0, 0.0, 0.3)); out = (-0.5, 1.35 + 0.05 * i, 0.55)
            if c - 12 <= f < c + 14:
                if f < c - 4: hl = LV((-0.42, 1.05, 0.3) if i == 0 else (-0.5, 1.35 + 0.05 * (i - 1), 0.55), grab, smooth(ramp(f, c - 12, c - 4)))
                elif f < c: hl = grab
                else: hl = LV(grab, out, easeout(ramp(f, c, c + 6)))
            elif c + 14 <= f < (PULL[i + 1] - 12 if i < 2 else 2160): hl = out
        tc = to_local(jt, yj, tf_chest_w(STAB)); cock = (-0.4, 1.55, -0.12)
        if 2158 <= f < STAB + 12:
            if f < 2172: hl = LV((-0.5, 1.45, 0.55), cock, smooth(ramp(f, 2158, 2172)))
            elif f < STAB: hl = LV(cock, add(tc, (0.0, 0.0, -0.42)), easein(ramp(f, 2172, STAB)))
            else: hl = add(tc, (0.0, 0.0, -0.42))
        if STAB + 12 <= f: hl = snap3(f, [(STAB + 12, add(tc, (0.0, 0.0, -0.42))), (STAB + 20, (-0.42, 1.0, 0.3))], 4)
        dn = smooth(ramp(f, 2194, 2201)) * (1 - smooth(ramp(f, PICK + 2, PICK + 10)))
        if dn > 0: hl = LV(hl, add(to_local(jt, yj, drop_pos()), (0, 0.05, -0.15)), dn)
        o.update(yaw=yj, hands=(hl, (0.42, 0.95, 0.3)), mdirA=dir_local(yj, unit(sub(tf_chest_w(STAB), to_world(jt, yj, hl)))) if 2172 <= f < STAB + 12 else (0.0, 0.4, 1.0),
                 hunch=0.16 + 0.12 * max(0.0, strike(f, STAB, 10, 6, 10)) + 0.35 * dn, crouch=0.45 * dn,
                 head_tilt=snapv(f, [(2075, 6), (DROP, 20), (2090, 30), (2160, 0), (STAB, 10), (2194, 30)], 4), head_turn=snapv(f, [(2075, 0), (2090, -8), (2160, 0)], 4))
        for c in PULL: o['hunch'] += 0.1 * spike(f, c, 1.0, 8); o['head_tilt'] += 8 * spike(f, c, 1.0, 8)
        return jt, o
    # outside again: steps out through the hole; winner; looks over what's left; walks off up the trail between the bodies
    HO = (-0.3, 0.0, 2.65); OUT = (-0.3, 0.0, 4.45)
    if f < 2445:
        p = path(f, [(TPOUT, HO), (2252, OUT)], lin); o['tp'] = 1 if f == TPOUT else 0
        up = smooth(ramp(f, 2236, 2244)) * (1 - smooth(ramp(f, 2262, 2270)))
        hh = (LV(HANG[0], (-0.5, 1.6, 0.3), up), LV(HANG[1], (0.5, 1.6, 0.3), up))
        o.update(yaw=0, walk=1 if TPOUT <= f < 2251 else 0, hands=hh, mdirR=(0.15, 1.0, 0.25) if up > 0.5 else None, mdirL2=(-0.15, 1.0, 0.25) if up > 0.5 else None,
                 head_tilt=snapv(f, [(TPOUT, 6), (2240, -6), (2272, 14), (2361, 2), (2400, -4)], 6), head_turn=snapv(f, [(TPOUT, 0), (2272, 30), (2310, -24), (2361, 0), (2420, 16)], 6))
        return p, o
    pts = [(2448, OUT), (2478, (0.38, 0.0, 5.6)), (2561, (0.38, 0.0, 8.6))]
    p = path(f, pts, lin); hd = heading(f, pts)
    o.update(yaw=hd if (hd is not None and 2448 <= f < 2558) else 0, walk=1 if 2448 <= f < 2560 else 0, head_tilt=snapv(f, [(2445, 4), (2490, 16), (2530, 6)], 6), head_turn=snapv(f, [(2445, 0), (2490, -20), (2515, 22), (2540, 0)], 6))
    return p, o

# ---- One-Eye's knife hand (Jason-local) ----
@functools.lru_cache(maxsize=None)
def oe_knife_hand(f):
    if f < 1400: return snap3(f, [(OEL, (0.3, 2.1, -0.25)), (1386, KH0)], 4)
    if f < 1455: return LV(KH0, (0.32, 2.3, -0.1), 0.3 * (1 - math.cos((f - 1400) * 0.35)) * 0.5) if f < 1440 else LV(KH0, (0.3, 2.25, -0.12), smooth(ramp(f, 1440, 1455)))
    if f < CATCH: return LV((0.3, 2.25, -0.12), KH, easein(ramp(f, 1455, CATCH)))
    if f < THR - 8: return add(KH, (0.004 * math.sin(f * 2.3), 0.003 * math.sin(f * 3.1), 0.0))
    return KH

# ---- Three Finger ----
@functools.lru_cache(maxsize=None)
def tf(f):
    o = {'hunch': 0.22, 'crouch': 0.08, 'bow': 1, 'qarr': 3 - sum(1 for c in NOCK if f >= c), 'brow': 1.0, 'weap': 0}
    if f >= STAB: o['tarr'] = 3; o['dead'] = 1
    jp = jason(f)[0]
    if f < 1650:      # up on the stand; three shots; laughs
        y = yaw_to(TFS, jp)
        bowL = (-0.05, 1.5, 0.62); drawR = (0.02, 1.58, 0.08); relR = (0.14, 1.62, -0.06); restL = (-0.32, 1.12, 0.32); restR = (0.3, 1.0, 0.2)
        hl, hr = restL, restR
        for i, c in enumerate(REL):
            n_ = NOCK[i]
            if n_ - 4 <= f < c + 14:
                hl = snap3(f, [(n_ - 4, restL if i == 0 else bowL), (n_, bowL)], 3)
                if f < n_ + 2: hr = snap3(f, [(n_ - 4, restR if i == 0 else relR), (n_ - 2, (0.16, 1.7, -0.22))], 3)
                elif f < c: hr = LV((0.0, 1.5, 0.55), drawR, smooth(ramp(f, n_ + 2, c - 2)))
                else: hr = snap3(f, [(c, drawR), (c + 1, relR)], 2)
            if i < 2 and c + 14 <= f < NOCK[i + 1] - 4: hl, hr = bowL, relR
        if 432 <= f < 470: hr = (0.28, 1.25, 0.3); hl = (-0.3, 1.2, 0.35)
        o.update(yaw=y, hands=(hl, hr), smile=1 if (440 <= f < 467 or 871 <= f < 954 or HIT[0] + 2 <= f < 800) else 0, head_tilt=snapv(f, [(0, 4), (440, -6), (752, 4), (871, -6)], 4),
                 head_turn=snapv(f, [(0, 0), (446, -16), (466, 0)], 4), lean=0.0)
        if 871 <= f < 954:   # laughing: head thrown back in snaps, shoulders bouncing
            b_ = 1 if ((f - 871) // 6) % 2 else 0
            o['head_tilt'] = -30 + 12 * b_; o['hunch'] = -0.05 + 0.1 * b_; o['hands'] = ((-0.32, 1.25, 0.3), (0.3, 1.18 + 0.06 * b_, 0.3))
        if f >= 1240: o['head_tilt'] = snapv(f, [(1240, 4), (1300, 16)], 4); o['brow'] = -0.4
        if f >= SNAP: o['head_tilt'] = snapv(f, [(SNAP, 12), (SNAP + 4, -10)], 3); o['hands'] = ((-0.35, 1.5, 0.3), (0.35, 1.5, 0.3))
        return TFS, o
    if f < 1668:      # jumps down
        u = smooth(ramp(f, 1650, 1666)); p = LV(TFS, TFL, u); p = (p[0], lerp(STY, 0.0, easein(ramp(f, 1650, 1666))) + 0.35 * math.sin(math.pi * u), p[2])
        o.update(yaw=yaw_to(TFS, TFL), hands=((-0.4, 1.6, 0.3), (0.4, 1.6, 0.3)), crouch=0.5 * spike(f, 1664, 1.0, 10), hunch=0.3, brow=-0.4)
        return p, o
    pts = [(1668, TFL), (1694, (0.6, 0.0, 4.4)), (1706, (1.1, 0.0, 3.4)), (1722, TFI)]
    if f < 1724:      # runs to the cabin
        p = path(f, pts, lin); hd = heading(f, pts); hl, hr = run_hands(f, 0.25)
        o.update(yaw=hd if hd is not None else 180, run=1, hands=(hl, hr), hunch=0.4, brow=-0.4)
        return p, o
    if f < SMASH:     # slams the door, bars it; backs off; silence; a hatchet through the wall
        y = snapy(f, [(1724, 180), (1726, 0)], 4)
        hd_ = snap3(f, [(1724, (0.3, 1.1, 0.3)), (1727, (0.2, 1.3, 0.55)), (BAR - 6, (0.25, 1.05, 0.5)), (BAR + 4, (0.45, 1.05, 0.5)), (1768, (0.32, 1.0, 0.22))], 3)
        hl_ = snap3(f, [(1724, (-0.3, 1.1, 0.3)), (1727, (-0.2, 1.35, 0.55)), (1768, (-0.32, 1.12, 0.3))], 3)
        p = path(f, [(1768, TFI), (1792, (1.0, 0.0, 1.6))], smooth)
        o.update(yaw=y, hands=(hl_, hd_), hunch=snapv(f, [(1724, 0.4), (1740, 0.3), (1768, 0.25)], 4), brow=-0.4, crouch=0.1 + 0.3 * spike(f, POKE, 1.0, 14),
                 head_turn=snapv(f, [(1724, 0), (1770, 20), (1800, -30), (POKE, -50), (POKE + 14, -30)], 4), head_tilt=snapv(f, [(1724, 0), (1800, 6), (POKE, -6)], 4))
        if f >= POKE: o['hands'] = (snap3(f, [(POKE, hl_), (POKE + 3, (-0.35, 1.6, 0.35))], 3), snap3(f, [(POKE, hd_), (POKE + 3, (0.35, 1.6, 0.35))], 3))
        return p, o
    if f < 2005:      # scrambles back; raises the bow; reaches over his shoulder: the quiver is empty
        p = path(f, [(SMASH + 2, (1.0, 0.0, 1.6)), (1902, TFB)], smooth); y = yaw_to(p, jp)
        hl = snap3(f, [(SMASH, (-0.35, 1.6, 0.35)), (1915, (-0.05, 1.5, 0.62))], 4)
        hr = snap3(f, [(SMASH, (0.35, 1.6, 0.35)), (1915, (0.3, 1.2, 0.35)), (1940, (0.16, 1.72, -0.2)), (1966, (0.1, 1.75, -0.26)), (1980, (0.2, 1.7, -0.18)), (1992, (0.08, 1.78, -0.28))], 4)
        o.update(yaw=y, hands=(hl, hr), hunch=0.3, brow=-0.5, head_turn=snapv(f, [(1940, 0), (1966, 40), (1992, 10)], 4), head_tilt=snapv(f, [(1940, 0), (1966, 14), (1995, -6)], 4))
        return p, o
    if f < STAB:      # backs into the wall, staring at the arrows in Jason's chest
        p = path(f, [(2020, TFB), (2060, TFW)], smooth); y = yaw_to(TFW, jp)
        o.update(yaw=y, hands=snap3(f, [(2005, (-0.05, 1.5, 0.62)), (2030, (-0.35, 1.45, 0.4))], 4) and (snap3(f, [(2005, (-0.05, 1.5, 0.62)), (2030, (-0.35, 1.45, 0.4))], 4), snap3(f, [(2005, (0.1, 1.75, -0.26)), (2030, (0.35, 1.5, 0.4))], 4)),
                 hunch=snapv(f, [(2005, 0.3), (2060, 0.05)], 4), brow=-0.5, head_tilt=snapv(f, [(2005, 10), (2100, 16), (2165, -4)], 4), lean=-0.05)
        for c in PULL: o['head_tilt'] -= 10 * spike(f, c, 1.0, 8)
        return p, o
    # his own arrows, given back: pinned to the wall; slides down; dead
    y = yaw_to(TFW, jtf_mark()); kn = smooth(ramp(f, STAB + 14, STAB + 30))
    o.update(yaw=y, hands=snap3(f, [(STAB, (-0.35, 1.45, 0.4)), (STAB + 2, (-0.45, 1.3, 0.2)), (STAB + 30, (-0.4, 0.7, 0.25))], 3) and (snap3(f, [(STAB, (-0.35, 1.45, 0.4)), (STAB + 2, (-0.45, 1.3, 0.2)), (STAB + 30, (-0.4, 0.7, 0.25))], 3), snap3(f, [(STAB, (0.35, 1.5, 0.4)), (STAB + 2, (0.45, 1.3, 0.2)), (STAB + 30, (0.4, 0.7, 0.25))], 3)),
             hunch=lerp(-0.1, 0.55, kn), kneel=kn, head_tilt=snapv(f, [(STAB, -20), (STAB + 30, 34)], 4), brow=-0.5, bow=1 if f < STAB + 20 else 0)
    return TFW, o

# ---- Saw-Tooth ----
def st(f):
    o = {'hunch': 0.3, 'crouch': 0.1, 'weap': 1 if f < AX else 0, 'brow': 1.0}
    if f >= NK: o['dead'] = 1; o['nhat'] = 1 if f < YANK else 0
    shoulder = ((-0.32, 1.0, 0.25), (0.24, 1.55, 0.15)); sdir = (0.05, 0.55, -0.83)
    if f < 1015:      # behind the pine, the axe on his shoulder
        y = yaw_to(STH, jason(f)[0])
        o.update(yaw=y, hands=shoulder, mdirR=sdir, head_turn=snapv(f, [(0, 0), (470, -10), (497, 6)], 4), head_tilt=snapv(f, [(0, 0), (470, -6)], 4), smile=1 if 470 <= f < 498 else 0)
        return STH, o
    if f < 1052:      # comes out running
        pts = [(1018, STH), (1050, STA)]; p = path(f, pts, lin); hd = heading(f, pts)
        o.update(yaw=hd if hd is not None else 0, run=1 if 1018 <= f < 1049 else 0, hands=shoulder, mdirR=sdir, hunch=0.42)
        return p, o
    jr = to_local(STA, 0, (1.15, 1.26, 9.54), BSC['st'])
    if f < 1240:      # winds up, swings: the axe sinks into Jason's ribs; lets go; stares
        cock = (0.5, 1.7, -0.2); hitp = (0.05, 1.22, 0.68)
        if f < 1062: hr = snap3(f, [(1050, shoulder[1]), (1056, cock)], 4); md = (0.6, 0.45, -0.65)
        elif f < AX - 6: hr = cock; md = (0.6, 0.45, -0.65)
        elif f < AX: u = easein(ramp(f, AX - 6, AX)); hr = arcl(cock, hitp, u, -0.1, 0.25); md = unit(LV((0.6, 0.45, -0.65), unit(sub(jr, hitp)), u))
        else: hr = hitp if f < 1110 else snap3(f, [(1110, hitp), (1118, (0.3, 1.0, 0.25))], 4); md = unit(sub(jr, hitp))
        hl = add(hr, LV((0, 0, 0), md, 0.25)) if f < 1110 else snap3(f, [(1110, add(hitp, md, 0.25)), (1118, (-0.3, 1.0, 0.25))], 4)
        o.update(yaw=0, hands=(hl, hr), mdirR=md, hunch=0.3 + 0.25 * max(0.0, strike(f, AX, 10, 8, 12)), crouch=0.1 + 0.1 * max(0.0, strike(f, AX, 10, 8, 12)),
                 head_tilt=snapv(f, [(1050, -4), (AX, 10), (1120, 0), (1160, 6), (1200, -10)], 4), head_turn=snapv(f, [(1120, 0), (1150, -14), (1180, 8)], 4), smile=1 if 1062 <= f < 1110 else 0,
                 brow=snapv(f, [(1050, 1.0), (1120, -0.3)], 4))
        return STA, o
    # both hatchets in the neck: staggers, knees, falls back flat
    kn = smooth(ramp(f, 1262, 1276)); fl = smooth(ramp(f, STF, STF + 16))
    o.update(yaw=0, hands=((-0.35, 1.3 - 0.6 * fl, 0.3), (0.35, 1.3 - 0.6 * fl, 0.3)), hunch=lerp(0.1, -0.1, fl), kneel=kn * (1 - fl), pitch=-88 * fl, head_tilt=snapv(f, [(NK, -24), (NK + 10, 10), (STF, -10)], 4),
             brow=-0.3, crouch=0.0)
    p = (STA[0], 0.15 * fl, STA[2] - 0.15 * fl)
    return p, o

# ---- One-Eye ----
def oe(f):
    o = {'hunch': 0.4, 'crouch': 0.25, 'weap': 1 if f < THR + 2 else 0, 'brow': 1.0, 'smile': 1}
    if f >= SNAP: o['dead'] = 1; o['smile'] = 0
    if f < 1322:      # crouched behind the bush
        y = yaw_to(OEH, jason(f)[0])
        o.update(yaw=y, crouch=snapv(f, [(0, 0.55), (500, 0.3), (532, 0.55)], 4), hunch=0.45, hands=((-0.3, 0.95, 0.35), snap3(f, [(0, (0.3, 0.9, 0.35)), (505, (0.22, 1.45, 0.4)), (532, (0.3, 0.9, 0.35))], 4)),
                 mdirR=(0.0, 1.0, 0.1), head_tilt=snapv(f, [(0, 0), (505, -8), (520, 6)], 4), head_turn=snapv(f, [(0, 0), (510, 18), (525, -10)], 4))
        return OEH, o
    if f < OEJ:       # runs up behind Jason
        pts = [(1322, OEH), (OEJ, OER)]; p = path(f, pts, lin); hd = heading(f, pts); hl, hr = run_hands(f)
        o.update(yaw=hd if hd is not None else 180, run=1, hands=(hl, hr), mdirR=(0.0, 0.8, 0.6), hunch=0.45, crouch=0.15)
        return p, o
    if f < THR:       # leaps onto his back; the knife goes up; down for his eye; Jason has his wrist
        u = smooth(ramp(f, OEJ, OEL)); p = LV(OER, OEB, u); p = (p[0], p[1] + 0.4 * math.sin(math.pi * u), p[2])
        kh = oe_knife_hand(f); kw = to_world(JF, 180, kh)
        hr = to_local(p, 180, kw, BSC['oe']); hl = to_local(p, 180, to_world(JF, 180, (-0.2, 1.72, 0.02)), BSC['oe'])
        md = dir_local(180, unit(sub(to_world(JF, 180, TIP), kw))) if f >= 1455 else (0.0, 0.9, -0.3)
        o.update(yaw=180, hands=(hl, hr), mdirR=md, crouch=0.45 * u, hunch=0.3 + 0.1 * u, head_tilt=snapv(f, [(OEJ, 0), (OEL, 14), (1420, 4), (CATCH, 20)], 4),
                 head_turn=snapv(f, [(OEJ, 0), (OEL, 22)], 4), brow=snapv(f, [(OEJ, 1.0), (CATCH, -0.2)], 4))
        return p, o
    if f < LAND + 2:  # thrown over his head, head over heels
        p, pt = oe_flight(f)
        o.update(yaw=180, pitch=pt, hands=((-0.5, 1.6, 0.3), (0.5, 1.7, 0.3)), crouch=0.0, hunch=0.1, kick=0.3, head_tilt=-20, brow=-0.6, smile=0)
        return p, o
    # on his back in their own trap; it snaps shut on him
    p, pt = oe_flight(LAND)
    o.update(yaw=180, pitch=270, hands=snap3(f, [(LAND, (-0.5, 1.6, 0.3)), (SNAP, (-0.55, 1.3, 0.5)), (SNAP + 30, (-0.5, 1.0, 0.25))], 3) and
             (snap3(f, [(LAND, (-0.5, 1.6, 0.3)), (SNAP, (-0.55, 1.3, 0.5)), (SNAP + 30, (-0.5, 1.0, 0.25))], 3), snap3(f, [(LAND, (0.5, 1.7, 0.3)), (SNAP, (0.6, 1.4, 0.5)), (SNAP + 30, (0.5, 1.0, 0.25))], 3)),
             crouch=0.0, hunch=0.05 + 0.25 * spike(f, SNAP, 1.0, 12), head_tilt=snapv(f, [(LAND, -10), (SNAP, 20), (SNAP + 12, -6)], 3), kick=snapv(f, [(LAND, 0.3), (SNAP, 0.6), (SNAP + 30, 0.0)], 3),
             brow=-0.6, smile=0)
    return p, o

_RAW = {}
def raw_actors(f):
    if f not in _RAW:
        out = []; ox = SX['shack']
        for fn, who in ((jason, 'jason'), (tf, 'tf'), (st, 'st'), (oe, 'oe')):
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
NOSM = {'oe': [(THR - 2, LAND + 4)]}     # authored frame by frame (the throw): no jump smoothing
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
def arrows_fly(f):
    """Arrows in the air: from Three Finger's bow to Jason's chest (cabin-local pos + direction)."""
    out = []
    for i, (r, h) in enumerate(zip(REL, HIT)):
        if r <= f < h:
            tr = tf(r); p0 = to_world(TFS, tr[1]['yaw'], (-0.05, 1.5, 0.75), BSC['tf']); p1 = hit_pt(i, JW, 180)
            u = ramp(f, r, h); p = LV(p0, p1, u); out.append((p, unit(sub(p1, p0))))
    return out
def fx_points(f):
    PROPT.clear()
    PROPT.update({'wire': WIREP, 'bell': BELLP, 'trap': (BT[0], 0.15, BT[2]), 'pot': PIT, 'poke': (-0.3, 1.5, 2.85), 'hole': (-0.3, 1.25, 2.95), 'stand': (SPX, STY + 0.8, SPZ)})
    af = arrows_fly(f)
    if af: PROPT['arrow'] = af[0][0]
    j = jason(f); jp, jo = j
    PROPT['chest'] = to_world(jp, jo['yaw'], (0.0, 1.38, 0.15)); PROPT['axe'] = to_world(jp, jo['yaw'], (-0.3, 1.25, 0.3))
    PROPT['knife'] = to_world(JF, 180, LV(TIP, oe_knife_hand(f), 0.4)) if 1385 <= f < THR else PROPT['chest']
    r = tf(f); PROPT['quiver'] = to_world(r[0], r[1]['yaw'], (0.08, 1.55, -0.22), BSC['tf'])
    return af
def fx(f, sid, Cm):
    ox = SX['shack']; o = {}; cards = []
    acts = actors(f, sid); af = fx_points(f)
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
    # the cabin: lantern lit, no fire; door open until Three Finger slams it
    o['fire'] = 0.0; o['lampdim'] = 1.0; o['moonin'] = 0.8; o['trail'] = 0; o['torch'] = 0.0
    o['door'] = 80.0 * (1 - smooth(ramp(f, DOOR - 4, DOOR)))
    o['bar'] = smooth(ramp(f, BAR - 6, BAR)); o['wire'] = (f - TRIP) / 30.0 if f >= TRIP else -1.0; o['bell'] = (f - RING) / 30.0 if f >= RING else -1.0
    o['trap'] = smooth(ramp(f, SNAP - 2, SNAP + 1))
    o['poke'] = easeout(ramp(f, POKE - 2, POKE)) * (1 - smooth(ramp(f, 1846, 1852)))
    o['wbreak'] = (f - SMASH) / 30.0 if f >= SMASH else -1.0
    if POKE <= f < POKE + 24: o['splint'] = {'pos': [-0.3, 1.5, 2.9], 't': (f - POKE) / 30.0}
    if SMASH <= f < SMASH + 24: o['splint'] = {'pos': [-0.3, 1.2, 2.9], 't': (f - SMASH) / 30.0}
    if DROP <= f < PICK:   # the dropped hatchet falls by his feet
        dp = drop_pos(); u = easein(ramp(f, DROP, DROP + 8)); jt = jtf_mark(); yj = yaw_to(jt, TFW)
        h0 = to_world(jt, yj, (-0.45, 0.8, 0.32)); pp = LV(h0, dp, u)
        o['droph'] = {'pos': list(pp), 'rot': [lerp(-20, -90, u), yj + 40, 0]}
    if af: o['arrows'] = [[list(p), list(d)] for p, d in af]
    # blood: one spray emitter at a time, pools on the ground
    ev = None; jp_, jo_ = jason(f)
    for c, pos, out, spd, ln in [(h, hit_pt(i, JW, 180), (0.0, 0.3, -0.8), 1.8, 14) for i, h in enumerate(HIT)] + [
            (AX, (1.15, 1.26, 9.54), (0.5, 0.3, -0.4), 2.4, 18), (NK, (0.95, 1.62, 8.3), (0.0, 1.0, -0.3), 3.2, 36), (SNAP, (BT[0], 0.3, BT[2]), (0.0, 1.0, 0.0), 2.8, 26),
            (YANK, (0.95, 0.4, 6.7), (0.0, 1.0, 0.0), 1.8, 16), (STAB, add(tf_chest_w(STAB), (0, 0, 0.1)), (0.0, 0.4, 0.8), 2.6, 22)] + [
            (c, to_world(jtf_mark(), yaw_to(jtf_mark(), TFW), (0.0, 1.38, 0.2)), (0.0, 0.3, 0.8), 1.6, 12) for c in PULL]:
        if c <= f < c + ln: ev = {'pos': W(pos), 't': (f - c) / 30.0, 'seed': c % 7, 'spd': spd, 'out': out}
    if ev: o['blood'] = ev
    pools = []
    if f >= NK + 20: pools.append([ox + 0.95, 0.0, 6.7 if f >= STF + 16 else 8.3, 0.1 + 0.4 * smooth(ramp(f, NK + 20, NK + 160))])
    if f >= SNAP: pools.append([ox + BT[0], 0.0, BT[2], 0.1 + 0.35 * smooth(ramp(f, SNAP, SNAP + 120))])
    if f >= STAB + 20: pools.append([ox + TFW[0], 0.0, TFW[2] + 0.2, 0.08 + 0.3 * smooth(ramp(f, STAB + 20, STAB + 120))])
    o['pool'] = pools[:3]
    ja = at('jason'); ta = at('tf'); sa = at('st'); oa = at('oe')
    # cards
    tag('name_jason', 306, 352, 0, -0.3, 0.86, 1.6, roll=3)
    tag('tag_vs', 352, 376, 0.0, 0.3, 0.42, 1.0, roll=-6)
    tag('tag_wt', 378, 434, 0, -0.3, 0.92, 1.8, roll=-3)
    tag('name_tf', 440, 467, 0, -0.32, 0.86, 1.4, roll=3)
    tag('name_st', 470, 498, 0, -0.32, 0.8, 1.28, roll=-3)
    tag('name_oe', 501, 533, 0, -0.32, 0.74, 1.1, roll=3)
    tag('tag_x3', HIT[2] + 2, 870, 0.25, 0.3, 0.3, 0.5, roll=-8)
    tag('tag_one', 1292, 1334, 0, 0.32, 0.75, 1.1, roll=4)
    tag('tag_two', 1648, 1675, 0, 0.32, 0.75, 1.1, roll=-4)
    tag('tag_noarrow', 1972, 2004, 0, -0.3, 0.86, 1.5, roll=3)
    tag('winner', 2218, 2268, 0, 0.3, 0.7, 1.0)
    tag('tag_zero', 2300, 2360, 0, -0.3, 0.86, 1.5, roll=-3)
    tag('tag_3v1', 2388, 2441, 0, 0.32, 0.8, 1.28, roll=4)
    tag('tag_wrong', 2470, 2524, 0, -0.3, 0.8, 1.28, roll=-4)
    tag('tag_comment', 2527, 2562, 0, 0.3, 0.85, 1.6, roll=3)
    burst(TRIP, 'fx_snap', W(WIREP), 0.45, 0.2, 12)
    burst(RING, 'fx_ring', W(BELLP), 0.4, 0.2, 12); burst(733, 'fx_ring', W(add(BELLP, (0.1, 0.15, 0))), 0.35, 0.2, 12)
    for r in REL: burst(r, 'fx_twang', ta and [ta[0], ta[1] - 0.2, ta[2]], 0.45, 0.3, 10)
    for i, h in enumerate(HIT): burst(h, 'fx_thunk', W(hit_pt(i, JW, 180)), 0.45, 0.3, 12)
    for c in (892, 918, 940): burst(c, 'fx_haha', ta and [ta[0], ta[1] + 0.3, ta[2]], 0.55, 0.3, 14)
    burst(AX, 'fx_chop', W((1.15, 1.3, 9.5)), 0.7, 0.4, 14)
    burst(NK, 'fx_hack', W((0.95, 1.7, 8.62)), 0.8, 0.4, 14)
    burst(STF + 16, 'fx_thud', W((0.95, 0.5, 7.4)), 0.6, 0.3, 12)
    burst(OEL, 'fx_grab', oa and [oa[0], oa[1] - 0.2, oa[2]], 0.5, 0.3, 12)
    burst(CATCH, 'fx_catch', W(to_world(JF, 180, KH)), 0.4, 0.15, 12)
    burst(THR + 4, 'fx_whump', W((0.95, 2.4, 9.2)), 0.6, 0.3, 12)
    burst(SNAP, 'fx_snap', W((BT[0], 0.6, BT[2])), 0.8, 0.3, 16)
    burst(YANK, 'fx_yank', W((0.95, 0.7, 6.75)), 0.5, 0.3, 12)
    burst(DOOR, 'fx_slam', W((1.1, 1.5, 2.85)), 0.55, 0.2, 12)
    burst(BAR, 'fx_click', W((1.1, 1.15, 2.8)), 0.35, 0.1, 10)
    burst(POKE, 'fx_thunk', W((-0.3, 1.75, 2.85)), 0.5, 0.2, 12)
    burst(SMASH, 'fx_crash', W((-0.3, 1.3, 2.8)), 0.9, 0.3, 16)
    burst(1978, 'fx_qmark', W(PROPT['quiver']), 0.3, 0.1, 18)
    for c in PULL: burst(c, 'fx_rip', ja and [ja[0], ja[1] - 0.45, ja[2]], 0.4, 0.4, 10)
    burst(STAB, 'fx_stab', W(add(tf_chest_w(STAB), (0, 0.15, 0))), 0.7, 0.4, 14)
    if cards: o['cards'] = cards
    return o


def _segd(p1, q1, p2, q2):
    d1 = [q1[i] - p1[i] for i in range(3)]; d2 = [q2[i] - p2[i] for i in range(3)]; r = [p1[i] - p2[i] for i in range(3)]
    a = sum(x * x for x in d1); e = sum(x * x for x in d2); f_ = sum(d2[i] * r[i] for i in range(3)); c = sum(d1[i] * r[i] for i in range(3)); b = sum(d1[i] * d2[i] for i in range(3))
    den = a * e - b * b; s_ = clamp((b * f_ - c * e) / den) if den > 1e-9 else 0.0; t_ = (b * s_ + f_) / e if e > 1e-9 else 0.0
    if t_ < 0: t_ = 0.0; s_ = clamp(-c / a) if a > 1e-9 else 0.0
    elif t_ > 1: t_ = 1.0; s_ = clamp((b - c) / a) if a > 1e-9 else 0.0
    return math.dist([p1[i] + d1[i] * s_ for i in range(3)], [p2[i] + d2[i] * t_ for i in range(3)])
NO_SOLVE = {'s16', 's21', 's31', 's36', 's41', 's01', 's06', 's08', 's12', 's13', 's14', 's15', 's22', 's25', 's28', 's29', 's30', 's32', 's34', 's35', 's37', 's38', 's42', 's45'}
RIG_W = ('jason', 'tf', 'st', 'oe')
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
