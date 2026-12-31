"""Jason vs SCP-096: The Rematch: shot timeline -> data/frames.json for the Blender 3D driver.
Timed to audio/voice_tight.wav (74.26 s; word times in work/words.json) -> 2240 frames @ 30 fps. World coords: three.js Y-up metres.
One set: 'camp' (Crystal Lake, x 600) with the rematch additions (sheds on the flight line, the dock, the leg pine, the woodshed corner).
Every clause gets a story action and a camera move. Bodies act pose-to-pose; camera, face, light and FX keep frames alive."""

import json, math, os, functools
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

def _rot(v, pitch, yaw, roll=0.0):
    x, y, z = v
    r = math.radians(roll); x, y = x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)
    p = math.radians(pitch); y, z = y * math.cos(p) - z * math.sin(p), y * math.sin(p) + z * math.cos(p)
    w = math.radians(yaw); return (x * math.cos(w) + z * math.sin(w), y, -x * math.sin(w) + z * math.cos(w))

SX = {'camp': 600}
CSC = (0.86, 0.84, 0.86)
BSC = {'jason': (1.0, 1.0, 1.0), 'shy': (1.0, 1.0, 1.0), 'cr': CSC, 'cb': CSC, 'cc': CSC}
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
def add(a, b, k=1.0): return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def unit(v): n = math.sqrt(sum(c * c for c in v)) or 1.0; return tuple(c / n for c in v)

# ---- marks (set-local) ----
WSC = (14.0, 0.0, 2.8); SSIT = (13.72, 0.0, 2.52); YSIT = -135     # the woodshed corner + 096 sitting in it
JREC = (12.85, 0.0, 2.0)                                           # Jason kneeling in front of him (the recap)
S0 = (-5.6, 0.0, -2.5); J0 = (-2.7, 0.0, -2.5)                     # the face-off on the shore path (096 faces +x, Jason faces -x)
SHX = (0.6, 3.6, 6.6); SHZ = -2.5; WALLX = [x + d for x in SHX for d in (-0.9, 0.9)]
CANX = 9.2; JL = (11.0, 0.0, -2.5)                                 # the canoe; where Jason lands
J2 = (10.2, 0.0, -2.4); S2 = (9.15, 0.0, -2.4)                     # fight two
JD = (9.0, 0.0, -2.4)                                              # Jason flat on his back (feet at JD, head toward +x)
CMP = {'cr': (7.55, 0.0, -5.8), 'cb': (9.3, 0.0, -6.05), 'cc': (10.85, 0.0, -5.45)}   # campers crouched behind the shore canoes
DK0 = (12.6, 0.36, -5.0); DK1 = (12.6, 0.36, -12.25); SDK = (12.6, 0.36, -11.55)    # the dock; 096 at the end of it
PINE_L = [(13.2, 2.35, -1.42), (13.55, 2.95, -1.25)]
MASKL = (3.0, -0.07, -10.5)                                        # where the mask floats up

# ---- key frames (word times) ----
MPUT = 76; CRACK = 557; DROP = 581; LAND_M = 596
SCRM0 = 700; CHARGE = 830; HIT = 846
IMP = [858, 866, 876, 884, 893, 900]; CANHIT = 928; LAND = 940
SIT0 = 960; STAND0 = 974
SWING = 1124; BITE = 1140; SNAP = 1206; RAISE = 1097; CHOP0 = 1136
GRAB = 1236; PULL = 1286; RIPL = 1318; RIPR = 1340
KD = 1474                                                          # 096 knocks the armless Jason flat (off camera, during the campers)
SU0 = 1572; SLAM = 1628; LEGG = 1652; RIPLEG = 1712; HEADG = 1724; RIPH = 1736
ASPL = (1766, 1773); LPINE = (1797, 1803); ROLL0 = 1830; ROLL1 = 1866
PICK = 1888; THROW = 1904; HSPL = 1937
SITC = 1948; COVER = 1995; FLOAT0 = 2156
TOTAL = 2240

# ---- shots: start frames ----
_SB = [0, 44, 115, 154, 227, 275, 316, 337, 390, 425, 493, 574, 614, 662, 738, 787, 825, 853, 903, 955, 1011, 1056, 1093, 1132, 1184, 1217, 1281,
       1312, 1333, 1364, 1421, 1467, 1492, 1541, 1558, 1624, 1643, 1684, 1752, 1783, 1827, 1874, 1948, 1993, 2038, 2075, 2112, 2158, 2208]
HARD = {'s17', 's36'}
SHOTS = []
LONGXF = {'s43': 9, 's49': 9}
for k, a_ in enumerate(_SB):
    b_ = (_SB[k + 1] - 1) if k + 1 < len(_SB) else TOTAL - 1
    sid = f's{k + 1:02d}'; nxt = f's{k + 2:02d}'
    SHOTS.append((sid, a_, b_, 'camp', 0 if (k + 1 == len(_SB) or nxt in HARD) else LONGXF.get(nxt, 5), 0))
SID = {s[0]: s for s in SHOTS}
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]
def K(f, t, az, el, d, fov=44, roll=0.0, ease='smooth', dy=-0.08): return (f, t, az, el, d, fov, roll, ease, dy)
CAM = {
  's01': [K(0, ['shy', 'jason'], 150, 8, 3.6, 46, 0, 'easeout'), K(43, ['shy', 'jason'], 165, 6, 3.2, 44)],
  's02': [K(44, ('shy', 0.95), 148, 8, 2.7, 42, 0, 'easeout'), K(114, ('shy', 0.95), 184, 3, 1.9, 40)],
  's03': [K(115, ('shy', 1.0), 170, 2, 1.6, 38, 0, 'easeout'), K(153, ('shy', 1.0), 195, 0, 1.3, 36)],
  's04': [K(154, ('shy', 1.4), 70, -14, 4.2, 46, 0, 'easeout'), K(226, ('shy', 2.0), 85, -6, 2.4, 40)],
  's05': [K(227, (9.85, 0.2, -2.4), 78, 68, 4.6, 44, 0, 'easeout'), K(274, (9.85, 0.2, -2.4), 114, 78, 3.6, 42)],
  's06': [K(275, ('jason', 1.85), 300, 2, 1.7, 38, 0, 'easeout'), K(315, ('jason', 1.85), 280, 0, 1.45, 36)],
  's07': [K(316, ['shy', 'jason'], 20, 8, 5.0, 46, 0, 'easeout'), K(336, ['shy', 'jason'], 5, 6, 4.4, 46)],
  's08': [K(337, ('shy', 2.0), 60, 0, 1.6, 38, 0, 'easeout'), K(389, ('shy', 2.05), 85, -2, 1.35, 36)],
  's09': [K(390, ['shy', 'jason'], 160, 22, 6.4, 48, 0, 'easeout'), K(424, ['shy', 'jason'], 198, 36, 7.8, 48)],
  's10': [K(425, (-4.2, 1.6, -2.5), 165, 10, 12.0, 50, 0, 'easeout'), K(492, (-4.2, 1.4, -2.5), 140, 8, 8.5, 48)],
  's11': [K(493, ('shy', 2.0), 75, 2, 1.25, 36, 0, 'easeout'), K(573, ('shy', 2.0), 95, 0, 0.95, 34)],
  's12': [K(574, ('shy', 1.3), 40, -8, 2.6, 44, 0, 'easeout'), K(613, 'mudmask', 60, 30, 1.6, 42)],
  's13': [K(614, ('jason', 1.85), 250, 4, 1.8, 40, 0, 'easeout'), K(661, ('jason', 1.85), 280, 2, 1.45, 38)],
  's14': [K(662, ('shy', 2.0), 80, 0, 1.6, 38, 0, 'easeout'), K(737, ('shy', 2.0), 105, -4, 1.25, 36)],
  's15': [K(738, ('shy', 1.8), 65, -14, 2.9, 44, 0, 'easeout'), K(786, ('shy', 1.9), 45, -18, 2.5, 42)],
  's16': [K(787, ['shy', 'jason'], 160, 6, 6.0, 48, 0, 'easeout'), K(824, ['shy', 'jason'], 180, 4, 5.2, 48)],
  's17': [K(825, ['shy', 'jason'], 20, 6, 4.4, 46, 0, 'easeout'), K(852, ('jason', 1.3), 5, 8, 3.6, 46)],
  's18': [K(853, (1.0, 1.1, -2.5), 0, 30, 7.5, 50, 0, 'linear'), K(902, (6.8, 1.1, -2.5), 0, 26, 7.0, 50)],
  's19': [K(903, (9.2, 0.8, -2.5), 340, 8, 4.4, 48, 0, 'easeout'), K(954, ('jason', 0.5), 320, 14, 3.4, 46)],
  's20': [K(955, ('jason', 1.0), 300, 10, 3.0, 44, 0, 'easeout'), K(1010, ('jason', 1.8), 285, 2, 2.0, 40)],
  's21': [K(1011, ('jason', 1.6), 290, 4, 2.8, 42, 0, 'easeout'), K(1055, ('jason', 1.6), 265, 2, 2.4, 40)],
  's22': [K(1056, ('shy', 1.7), 70, 2, 3.4, 44, 0, 'easeout'), K(1092, ['shy', 'jason'], 20, 8, 4.0, 46)],
  's23': [K(1093, ['shy', 'jason'], 0, 4, 4.6, 46, 0, 'easeout'), K(1131, ['shy', 'jason'], 20, 6, 4.2, 46)],
  's24': [K(1132, ['shy', 'jason'], 345, 10, 5.2, 46, 0, 'easeout', 0.5), K(1142, ['shy', 'jason'], 350, 7, 4.8, 46, 0, 'easeout', 0.4), K(1156, ['shy', 'jason'], 0, 4, 2.9, 42), K(1183, ('shy', 1.95), 10, 2, 2.0, 40)],
  's25': [K(1184, ('shy', 2.0), 15, -2, 1.4, 36, 0, 'easeout'), K(1216, ('shy', 2.0), 30, -4, 1.2, 34)],
  's26': [K(1217, ['shy', 'jason'], 12, 4, 4.6, 46, 0, 'easeout'), K(1280, ['shy', 'jason'], 336, 7, 3.8, 46)],
  's27': [K(1281, ['shy', 'jason'], 10, 4, 3.6, 44, 0, 'easeout'), K(1311, ['shy', 'jason'], 355, 2, 3.4, 44)],
  's28': [K(1312, ('jason', 1.55), 320, 4, 2.2, 42, 0, 'easeout'), K(1332, ('jason', 1.55), 335, 6, 2.4, 42)],
  's29': [K(1333, ('jason', 1.55), 40, 4, 2.2, 42, 0, 'easeout'), K(1363, ('jason', 1.55), 25, 6, 2.5, 42)],
  's30': [K(1364, ('jason', 1.4), 280, 6, 3.2, 44, 0, 'easeout'), K(1420, ['shy', 'jason'], 330, 8, 3.8, 46)],
  's31': [K(1421, (9.3, 0.9, -4.6), 180, 12, 5.2, 48, 0, 'easeout'), K(1466, (9.3, 0.8, -4.6), 200, 10, 4.4, 48)],
  's32': [K(1467, ['cb', 'cc'], 345, 8, 2.2, 42, 0, 'easeout'), K(1491, ['cb', 'cc'], 15, 6, 1.9, 40)],
  's33': [K(1492, ('cr', 1.3), 20, 4, 2.0, 38, 0, 'easeout'), K(1540, ('cr', 1.3), 45, 2, 1.75, 36)],
  's34': [K(1541, ('cb', 1.3), 350, 4, 1.9, 38, 0, 'easeout'), K(1557, ('cb', 1.3), 335, 2, 1.75, 36)],
  's35': [K(1558, ('jason', 0.35), 5, 10, 3.0, 44, 0, 'easeout'), K(1623, ('jason', 0.7), 345, 8, 2.4, 42)],
  's36': [K(1624, ('jason', 0.3), 10, 62, 3.2, 46, 0, 'easeout'), K(1642, ('jason', 0.3), 25, 68, 3.0, 46)],
  's37': [K(1643, ['shy', 'jason'], 330, 14, 4.0, 46, 0, 'easeout'), K(1683, ['shy', 'jason'], 350, 12, 3.6, 46)],
  's38': [K(1684, ['shy', 'jason'], 340, 10, 3.6, 46, 0, 'easeout'), K(1751, ['shy', 'jason'], 320, 12, 3.8, 46)],
  's39': [K(1752, (10.2, 0.6, -9.6), 20, 14, 7.5, 48, 0, 'easeout'), K(1782, (10.2, 0.5, -9.8), 5, 10, 7.0, 48)],
  's40': [K(1783, (13.4, 2.1, -1.35), 242, 14, 7.5, 46, 0, 'easeout'), K(1826, (13.4, 2.2, -1.35), 266, -3, 2.6, 42)],
  's41': [K(1827, 'head', 60, 14, 1.8, 44, 0, 'easeout'), K(1873, 'head', 30, 10, 1.9, 44)],
  's42': [K(1874, ('shy', 1.6), 20, 12, 3.4, 46, 0, 'easeout'), K(1947, (12.6, 1.0, -20.0), 5, 12, 12.0, 50)],
  's43': [K(1948, ('shy', 0.9), 258, 12, 4.0, 46, 0, 'easeout'), K(1992, ('shy', 0.9), 224, 7, 2.8, 44)],
  's44': [K(1993, ('shy', 1.0), 204, 5, 2.2, 40, 0, 'easeout'), K(2037, ('shy', 1.0), 238, 2, 1.6, 38)],
  's45': [K(2038, ('shy', 0.9), 262, 20, 3.6, 46, 0, 'easeout'), K(2074, ('shy', 0.9), 234, 12, 2.8, 44)],
  's46': [K(2075, ('shy', 0.9), 195, 6, 2.6, 42, 0, 'easeout'), K(2111, ('shy', 1.0), 215, 30, 4.4, 46)],
  's47': [K(2112, MASKL, 84, 7, 10.0, 50, 0, 'easeout'), K(2157, MASKL, 50, 3, 5.5, 48)],
  's48': [K(2158, 'mask', 36, 14, 3.6, 44, 0, 'easeout'), K(2207, 'mask', 352, 8, 2.2, 42)],
  's49': [K(2208, 'mask', 0, 34, 1.3, 40, 0, 'easeout'), K(2239, 'mask', 15, 40, 1.05, 38)],
}
NO_SOLVE = {'s05', 's09', 's10', 's12', 's18', 's19', 's31', 's36', 's39', 's40', 's41', 's42', 's47', 's48', 's49'}
OBST_OUT = {'camp': [(2.6, 6.4, 5.6, 9.4, 6), (8.0, 12.0, 2.4, 6.6, 6), (-4.6, -0.4, 8.6, 12.4, 6),
                     (-0.5, 1.7, -3.95, -1.05, 2.7), (2.5, 4.7, -3.95, -1.05, 2.7), (5.5, 7.7, -3.95, -1.05, 2.7), (12.0, 14.5, 0.7, 3.3, 2.2)]}
BOUNDS = {'camp': (-12.0, 20.0, -24.0, 8.0, 14.0)}
def shy_head(pos, yaw, o):
    c = o.get('crouch', 0.15); hu = o.get('hunch', 0.25) + 0.25 * o.get('run', 0); sit = o.get('sit', 0)
    py = 1.12 - 0.12 * c; py = py + (0.24 - py) * sit
    sp = (0, math.cos(hu), math.sin(hu)); C = (0, py + sp[1] * 0.42, sp[2] * 0.42); N = (0, C[1] + sp[1] * 0.3, C[2] + sp[2] * 0.3)
    hd = (0, N[1] + 0.16, N[2] + 0.09 + 0.1 * hu)
    d = _rot(hd, o.get('pitch', 0), yaw)
    return (pos[0] + d[0], pos[1] + d[1], pos[2] + d[2])
def head(a):
    o = a['opts']; w = a['who']
    if w == 'shy': return shy_head((a['x'], a['y'], a['z']), o.get('yaw', 0), o)
    if w == 'jason':
        sc = BSC[w]; hu = o.get('hunch', 0.12)
        hy = 1.02 - 0.18 * o.get('crouch', 0) - 0.44 * o.get('kneel', 0) + 0.83 * math.cos(hu)
        d = _rot((0, sc[1] * hy, sc[2] * (0.83 * math.sin(hu) + 0.05)), o.get('pitch', 0), o.get('yaw', 0))
        return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    sc = BSC.get(w, (1, 1, 1))
    hu = o.get('hunch', 0.05) + o.get('lean', 0); py = 1.07 - 0.18 * o.get('crouch', 0.0) - 0.5 * o.get('sit', 0)
    d = _rot((0, sc[1] * (py + 0.86 * math.cos(hu) + 0.05), sc[2] * (0.86 * math.sin(hu) + 0.04)), o.get('pitch', 0), o.get('yaw', 0))
    return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
PROPT = {}
PROPT_NAMES = ('mudmask', 'head', 'mask')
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
                if a is not None:
                    hp = head(a)
                    if abs(a['opts'].get('pitch', 0)) > 40: ps.append((lerp(a['x'], hp[0], 0.55), a['y'] + hy, lerp(a['z'], hp[2], 0.55)))
                    else: ps.append((hp[0], a['y'] + hy, hp[2]))
                continue
            if not isinstance(w, str): ps.append((w[0] + ox, w[1], w[2])); continue
            a = next((a for a in acts if a['who'] == w), None)
            if a is not None: ps.append(head(a))
        if not ps: ps = [(ox, 1.2, 0)]
        if want_pts is not None: want_pts.extend(ps)
        return [sum(p[i] for p in ps) / len(ps) for i in range(3)]
    return [t[0] + ox, t[1], t[2]]
def campos(k, T):
    az, el = math.radians(k[2]), math.radians(k[3])
    return [T[0] + k[4] * math.sin(az) * math.cos(el), T[1] + k[4] * math.sin(el), T[2] + k[4] * math.cos(az) * math.cos(el)]
HITS = [(CRACK, 0.015, 8), (HIT, 0.09, 16)] + [(c, 0.05, 8) for c in IMP] + [(CANHIT, 0.06, 10), (LAND, 0.05, 10), (BITE, 0.09, 14), (RIPL, 0.05, 10), (RIPR, 0.05, 10),
       (KD, 0.04, 10), (SLAM, 0.07, 12), (RIPLEG, 0.06, 12), (RIPH, 0.05, 10), (ASPL[0], 0.02, 8), (LPINE[0], 0.03, 8)]
def shake(f):
    a = 0.0
    for c, amp, ln in HITS:
        if c <= f < c + ln: a = max(a, amp * (1 - (f - c) / ln))
    return a
def cam_at(f, sid):
    fx_points(f); ks = CAM[sid]; S_ = SID[sid]; st = S_[3]; ox = SX[st]; acts = actors(f, sid)
    if f <= ks[0][0]: a = b = ks[0]; u = 0
    elif f >= ks[-1][0]: a = b = ks[-1]; u = 0
    else:
        for a, b in zip(ks, ks[1:]):
            if a[0] <= f <= b[0]: u = EASE[b[7]]((f - a[0]) / float(b[0] - a[0])); break
    pa_, pb_ = [], []
    T = L3(target(a[1], acts, ox, pa_), target(b[1], acts, ox, pb_), u)
    bz = a[2] + ((b[2] - a[2] + 180) % 360 - 180)
    fov = lerp(a[5], b[5], u); az = math.radians(lerp(a[2], bz, u)); dist = lerp(a[4], b[4], u)
    rx, rz = math.cos(az), -math.sin(az); th = math.tan(math.radians(fov) / 2) * 9 / 16; tv = math.tan(math.radians(fov) / 2)
    for pts, wgt in ((pa_, 1 - u), (pb_, u)):
        if len(pts) > 1 and wgt > 0:
            sp = max(abs((q[0] - T[0]) * rx + (q[2] - T[2]) * rz) for q in pts); spv = max(abs(q[1] - T[1]) for q in pts)
            need = max((sp + 0.45) / th, (spv + 0.5) / tv)
            dist = max(dist, lerp(dist, need, min(1.0, wgt * 2)))
    k = (0, 0, lerp(a[2], bz, u), lerp(a[3], b[3], u), dist)
    p = campos(k, T); roll = lerp(a[6], b[6], u); l = [T[0], T[1] + lerp(a[8], b[8], u), T[2]]
    x0, x1, z0, z1, y1 = BOUNDS[st]
    p[0] = ox + max(x0, min(x1, p[0] - ox)); p[2] = max(z0, min(z1, p[2]))
    gy = -0.05 if p[2] < -6.5 else 0.0
    p[1] = max(gy + 0.25, min(p[1], y1))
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
        if p[1] > a['y'] + 2.8: continue
        dx, dz = p[0] - a['x'], p[2] - a['z']; dd = math.hypot(dx, dz); r_ = 0.5 if a['who'] in ('jason', 'shy') else 0.3
        if dd < r_: k_ = r_ / max(dd, 1e-3); p[0] = a['x'] + dx * k_; p[2] = a['z'] + dz * k_
    sk = shake(f)
    n = [0.010 * math.sin(f * 0.21 + i * 1.7) + 0.005 * math.sin(f * 0.53 + i * 2.9) + sk * math.sin(f * (2.1 + i * 0.7)) for i in range(3)]
    p = [p[0] + n[0], p[1] + n[1], p[2] + n[2]]; l = [l[0] + n[1] * 0.5, l[1] + n[2] * 0.5, l[2]]
    return {'pos': p, 'look': l, 'fov': fov, 'roll': roll + 12 * sk * math.sin(f * 1.3)}

# ---------- actor helpers ----------
def A(who, opts, pos, s=0.65, ox=0): return {'id': 0, 'who': who, 'opts': opts, 'flip': False, 'x': pos[0] + ox, 'y': pos[1], 'z': pos[2], 's': s}
def lin(t): return t
def path(f, pts, ease=None):
    ease = ease or smooth
    if f <= pts[0][0]: return pts[0][1]
    for (f0, p0), (f1, p1) in zip(pts, pts[1:]):
        if f0 <= f <= f1: u = ease((f - f0) / float(f1 - f0)); return tuple(lerp(a, b, u) for a, b in zip(p0, p1))
    return pts[-1][1]
def pick(f, keys):
    v = keys[0][1]
    for k, x in keys:
        if f >= k: v = x
    return v
def pose_c(u):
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
MDN = (0.08, -1.0, 0.35)
HANG = ((-0.42, 0.95, 0.28), (0.42, 0.95, 0.28))
FWD_ARMS = ((-0.26, 1.38, 0.62), (0.26, 1.38, 0.62))
def ballistic(f, f0, f1, p0, p1, h):
    """Point flying from p0 (frame f0) to p1 (frame f1) on a parabola peaking h above the straight line."""
    u = clamp((f - f0) / float(f1 - f0)); p = LV(p0, p1, u); return (p[0], p[1] + 4 * h * u * (1 - u), p[2])

# ---- Jason ----
def jflight(f):
    """Back-first flight along +x after the hit; slows at each wall; the canoe; lands at JL."""
    pts = [(HIT, J0[0]), (IMP[0], WALLX[0] - 1.6), (IMP[1], WALLX[1] - 1.6), (IMP[2], WALLX[2] - 1.6), (IMP[3], WALLX[3] - 1.6), (IMP[4], WALLX[4] - 1.6),
           (IMP[5], WALLX[5] - 1.6), (CANHIT, CANX - 1.6), (LAND, JL[0] - 0.6), (LAND + 10, JL[0])]
    x = path(f, [(a, (b,)) for a, b in pts], lin)[0]
    y = 0.85 if f < CANHIT else lerp(0.85, 0.11, easein(ramp(f, CANHIT, LAND)))
    return (x, y, J0[2])
@functools.lru_cache(maxsize=None)
def jason(f):
    o = {'arms': 'hands', 'hunch': 0.14, 'blood': 0.0, 'mach': 1, 'hands': HANG, 'cut': {}}
    if f < 154:            # LAST TIME: kneels in front of 096 and presses the hockey mask on his face; stands, walks off
        if f < 44:
            o.update(yaw=yaw_to(JREC, SSIT) - 20, kneel=0.0, head_tilt=10, head_turn=snapv(f, [(0, 0), (22, -16)], 5), mach=0)
            return JREC, o
        if f < 112:
            kn = smooth(ramp(f, 46, 58)) * (1 - smooth(ramp(f, 100, 112)))
            o.update(yaw=yaw_to(JREC, SSIT), kneel=0.55 * kn, hunch=0.14 + 0.35 * kn, maskput=1 if 58 <= f < 100 else 0, mach=0, head_tilt=12)
            return JREC, o
        p = path(f, [(118, JREC), (153, (11.2, 0.0, -0.2))], lin)
        o.update(yaw=yaw_to(JREC, (11.2, 0, -0.2)), walk=1 if f >= 118 else 0, mach=1, head_turn=snapv(f, [(112, 0), (130, 35)], 5))
        return p, o
    if f < 227: return None
    if f < 275:            # flash-forward: flat in the mud, not getting up
        o.update(yaw=-90, pitch=-87, hands=((-0.5, 1.0, 0.05), (0.5, 1.05, 0.05)), mach=0, blood=0.6, tp=1 if f == 227 else 0)
        return (JD[0], 0.11, JD[2]), o
    if f < HIT:            # the face-off: stands at J0 facing 096; the mask drops; looks right at him; 096 screams
        o.update(yaw=-90, tp=1 if f == 275 else 0, hands=(HANG[0], (0.4, 1.0, 0.3)), mdirR=MDN,
                 head_tilt=snapv(f, [(275, 6), (390, 2), (574, -6), (600, 14), (627, 22), (662, 16), (700, 8), (790, 2)], 5),
                 head_turn=snapv(f, [(275, 0), (316, -10), (340, 0), (600, 0), (614, 6), (650, 0)], 5),
                 hunch=snapv(f, [(275, 0.14), (627, 0.2), (700, 0.12)], 5))
        return J0, o
    if f < SIT0:           # HIT: flies back-first through three sheds and a canoe; lands; lies there
        fl = smooth(ramp(f, HIT, HIT + 4))
        o.update(yaw=-90, pitch=-80 * fl - 7 * ramp(f, CANHIT, LAND), hands=((-0.6, 1.5, -0.1), (0.6, 1.6, -0.05)), mach=1, blood=0.2,
                 hunch=0.14 - 0.1 * fl, head_tilt=-20 * fl)
        if f >= LAND: o.update(pitch=-87, hands=((-0.5, 1.0, 0.05), (0.5, 1.05, 0.05)))
        return jflight(f), o
    if f < 1011:           # gets up. of course he does.
        su = smooth(ramp(f, SIT0, SIT0 + 10)); stn = smooth(ramp(f, STAND0, STAND0 + 16))
        o.update(yaw=-90, pitch=-87 * (1 - stn), hunch=0.14 + 1.4 * su * (1 - stn), blood=0.25, tp=1 if f == SIT0 - 1 else 0,
                 hands=(LV((-0.5, 1.0, 0.05), (-0.35, 0.6, 0.6), su * (1 - stn)), LV((0.5, 1.05, 0.05), (0.4, 0.65, 0.65), su * (1 - stn))),
                 head_tilt=snapv(f, [(955, 0), (STAND0 + 16, 10), (998, -8), (1004, 12)], 4), head_turn=snapv(f, [(990, 0), (998, 18), (1006, 0)], 4))
        if stn > 0.99: o['hands'] = (HANG[0], (0.4, 1.0, 0.3))
        return (JL[0], 0.11 * (1 - stn), JL[2]), o
    if f < RAISE:          # walks back at 096 (drowned, burned, sent to space)
        p = path(f, [(1014, JL), (1080, J2)], lin)
        o.update(yaw=-90, walk=1 if 1014 <= f < 1080 else 0, hands=(HANG[0], (0.4, 1.0, 0.3)), mdirR=MDN, blood=0.25,
                 head_tilt=snapv(f, [(1011, 8), (1043, 14), (1060, 6)], 5), head_turn=snapv(f, [(1011, 0), (1030, -12), (1050, 10), (1070, 0)], 5))
        return p, o
    if f < GRAB - 6:       # swings the machete... 096 catches it in his teeth; the blade snaps
        # a real overhead chop: snaps the machete up behind his head on "swings", holds it cocked (pulling back further),
        # then one fast arc (back -> over the top -> forward-down) that lands in 096's teeth on BITE
        rest = (0.4, 1.0, 0.3); cock = (0.36, 2.2, -0.1); back_ = (0.45, 2.3, -0.36); top_ = (0.3, 2.55, 0.32); hit_ = (0.15, 1.95, 0.28)
        hr = rest; md = MDN; th = None; lean_ = 0.0
        if RAISE <= f < CHOP0:
            u = smooth(ramp(f, RAISE, RAISE + 5)); w_ = smooth(ramp(f, RAISE + 5, CHOP0))
            hr = LV(LV(rest, cock, u), back_, w_); th = 70 + 60 * u + 38 * w_; lean_ = -0.1 * w_
            if u > 0.99: hr = add(hr, (0, 0.012 * math.sin(f * 2.1) * w_, 0))           # shaking with the effort
        elif CHOP0 <= f < BITE:
            u = easein(ramp(f, CHOP0 - 1, BITE - 1)) ** 0.8
            hr = tuple((1 - u) ** 2 * back_[i] + 2 * (1 - u) * u * top_[i] + u * u * hit_[i] for i in range(3)); th = 168 - 183 * u; lean_ = -0.1 + 0.34 * u
        if th is not None and RAISE <= f < BITE:
            md = (0.08, math.sin(math.radians(th)), math.cos(math.radians(th)))
        o.update(yaw=-90, hands=(HANG[0], hr), mdirR=md, blood=0.25, lean=lean_, hunch=0.14 + 0.3 * strike(f, BITE, 4, 6, 10),
                 head_tilt=snapv(f, [(1093, 8), (RAISE + 4, -10), (CHOP0, -14), (BITE, 16), (BITE + 8, 4), (1184, 10), (SNAP, -8), (SNAP + 8, 6)], 3))
        if BITE <= f < SNAP: o.update(bite=1, hands=(HANG[0], hit_), mdirR=None, lean=0.24 - 0.18 * smooth(ramp(f, BITE + 4, BITE + 16)))
        if f >= SNAP: o.update(mach=0, hands=(HANG[0], snap3(f, [(SNAP, (0.3, 1.4, 0.6)), (SNAP + 8, HANG[1])], 3)))
        return J2, o
    cut = {}
    if f >= RIPL: cut['aL'] = 1
    if f >= RIPR: cut['aR'] = 1
    if f < 1364:           # 096 grabs both arms and pulls: one arm. then the other.
        pl = smooth(ramp(f, PULL, PULL + 10))
        lean = 0.12 * pl - 0.08 * spike(f, RIPL, 1.0, 10) - 0.08 * spike(f, RIPR, 1.0, 10)
        o.update(yaw=-90, hands=FWD_ARMS, mach=0, blood=0.35 + 0.3 * (f >= RIPL), cut=cut, lean=lean, hunch=0.14 + 0.1 * pl,
                 head_tilt=snapv(f, [(1217, 6), (GRAB, 14), (RIPL, -14), (RIPL + 8, 10), (RIPR, -16), (RIPR + 8, 12)], 4),
                 head_turn=snapv(f, [(1217, 0), (RIPL + 4, -30), (RIPL + 14, 0), (RIPR + 4, 30), (RIPR + 14, 0)], 4))
        return add(J2, (-0.15 * pl, 0, 0)), o
    if f < KD:             # keeps walking anyway (096 backs off a step); flattened off camera
        p = path(f, [(1366, add(J2, (-0.15, 0, 0))), (1416, (9.35, 0.0, -2.4))], lin)
        o.update(yaw=-90, walk=1 if 1366 <= f < 1416 else 0, mach=0, blood=0.7, cut=cut, hunch=0.2,
                 head_tilt=snapv(f, [(1364, 10), (1390, 4)], 5), head_turn=snapv(f, [(1364, 0), (1385, 12), (1405, -6)], 5))
        return p, o
    # flat on his back at JD (head toward +x)
    lie = dict(o, yaw=-90, pitch=-87, mach=0, blood=0.8, cut=dict(cut), hands=((-0.5, 1.0, 0.05), (0.5, 1.05, 0.05)), hunch=0.12)
    if f < SLAM:           # the fake-out: starts to sit back up...
        su = smooth(ramp(f, SU0, 1612))
        lie.update(hunch=0.12 + 0.75 * su - 0.04 * math.sin(f * 0.9) * su, head_tilt=snapv(f, [(KD, 0), (SU0 + 10, -10), (1600, 8)], 5), tp=1 if f == KD else 0)
        return (JD[0], 0.11, JD[2]), lie
    if f < LEGG:           # NO. slammed back down
        lie.update(hunch=lerp(0.87, 0.06, easein(ramp(f, SLAM - 3, SLAM))), head_tilt=-12 * spike(f, SLAM, 1.0, 10))
        return (JD[0], 0.11, JD[2]), lie
    if f >= RIPLEG: lie['cut'].update(lL=1, lR=1)
    if f >= RIPH: lie['cut']['h'] = 1
    lift = smooth(ramp(f, LEGG + 6, LEGG + 18)) * (1 - (f >= RIPLEG))
    lie.update(pitch=-87 + 14 * lift, hunch=0.06 - 0.1 * spike(f, RIPLEG, 1.0, 10), blood=0.95)
    return (JD[0], 0.11 + 0.2 * lift, JD[2]), lie

# ---- SCP-096 ----
SHANG = None
@functools.lru_cache(maxsize=None)
def shy(f):
    o = {'arms': 'hang', 'hunch': 0.25, 'crouch': 0.15, 'scream': 0.0, 'smask': 0, 'blood': 0.0}
    if f < 154:            # LAST TIME: sat in the woodshed corner, covering his face; the mask goes on; calm
        o.update(yaw=YSIT, sit=1.0, hunch=0.55, arms='cover' if f < MPUT - 10 else 'hang', smask=1 if f >= MPUT else 0,
                 head_turn=snapv(f, [(0, 0), (30, 10), (MPUT, 0), (128, -14)], 5), crouch=0.15)
        if MPUT - 10 <= f: o.update(arms='hands', hands=((-0.38, 0.42, 0.55), (0.38, 0.42, 0.55)))
        return SSIT, o
    if f < 227:            # 096 is back: standing on the shore path in his mask, head twitching toward us
        o.update(yaw=90, smask=1, tp=1 if f == 154 else 0, hunch=0.3, head_turn=snapv(f, [(154, -40), (180, -40), (186, 0), (204, 24), (210, -6)], 3))
        return S0, o
    if f < 275: return None
    if f < CHARGE:         # the face-off: the mask cracks, drops; bare face; trembles; screams
        sm = 2 if f >= CRACK else 1
        if f >= DROP: sm = 0
        trem = smooth(ramp(f, 662, 700)); sc = smooth(ramp(f, SCRM0, SCRM0 + 26))
        pre = smooth(ramp(f, 493, CRACK)) * (1 - smooth(ramp(f, CRACK, CRACK + 12)))   # pressure builds behind the mask: shaking, heavy breaths
        trem = max(trem, 0.8 * pre)
        hj = 0.0 if f < DROP else -10 * spike(f, DROP, 1.0, 8)
        arms = 'hang'
        hands = None
        if 662 <= f < 738: arms = 'hands'; hands = (snap3(f, [(662, (-0.62, 0.34, 0.18)), (690, (-0.3, 1.7, 0.4))], 6), snap3(f, [(662, (0.62, 0.34, 0.18)), (690, (0.3, 1.7, 0.4))], 6))
        if 738 <= f < 787: arms = 'wide'
        cr = 0.15 + 0.5 * smooth(ramp(f, 800, 816))
        o.update(yaw=90, tp=1 if f == 275 else 0, smask=sm, scream=sc, arms=arms, hands=hands, hunch=0.25 + 0.15 * smooth(ramp(f, 795, 815)) + 0.12 * pre * max(0.0, math.sin(f * 0.42)), crouch=cr,
                 head_turn=6 * trem * math.sin(f * 1.7) + snapv(f, [(275, 0), (316, 8), (340, 0)], 5), head_tilt=hj + 3 * trem * math.sin(f * 2.3))
        return S0, o
    if f < 1011:           # charges: hits Jason so hard he flies; stands there screaming
        p = path(f, [(CHARGE, S0), (HIT, add(J0, (-0.95, 0, 0)))], easein)
        o.update(yaw=90, run=1 if f < HIT else 0, scream=1.0, arms='reach' if HIT - 6 <= f < HIT + 8 else 'hang', hunch=0.35 if f < HIT else 0.3,
                 crouch=0.25, head_turn=4 * math.sin(f * 1.9))
        return p, o
    if f < SWING - 12:     # sprints round the sheds at him
        pts = [(1012, add(J0, (-0.95, 0, 0))), (1030, (-1.6, 0.0, -0.4)), (1068, (7.6, 0.0, -0.5)), (1081, S2)]
        p = path(f, pts, lin); hd = heading(f, pts)
        o.update(yaw=hd if (hd is not None and f < 1081) else 90, run=1 if f < 1081 else 0, scream=1.0, hunch=0.35, crouch=0.25, tp=1 if f == 1011 else 0)
        return p, o
    if f < GRAB - 6:       # catches the machete with his teeth; snaps it
        sc = 1.0 if f < BITE - 2 else (0.35 if f < SNAP else 1.0)
        o.update(yaw=90, scream=sc, hunch=0.3 + 0.22 * spike(f, BITE, 1.0, 12), crouch=0.2 + 0.18 * spike(f, BITE, 1.0, 12), head_turn=snapv(f, [(1093, 0), (1190, -12), (1196, 12), (1202, -8), (SNAP, 0)], 3),
                 head_tilt=-8 * spike(f, SNAP, 1.0, 10))
        return S2, o
    if f < 1364:           # grabs both arms; pulls; one arm; then the other (holds them)
        pl = smooth(ramp(f, PULL, PULL + 10))
        o.update(yaw=90, grab=1 if f < RIPR else 0, scream=0.9, hunch=0.3 - 0.15 * pl, crouch=0.2, curl=(1.0, 1.0),
                 hands=((-0.35, 1.3, 0.7), (0.35, 1.3, 0.7)), head_turn=snapv(f, [(1217, 0), (RIPL, 10), (RIPR, -10)], 4))
        if f >= RIPR: o.update(arms='hands', hands=((-0.55, 1.15, 0.4), (0.55, 1.15, 0.4)))
        return add(S2, (-0.3 * pl, 0, 0)), o
    if f < KD:             # backs off, holding both arms; watches him keep coming
        p = path(f, [(1366, add(S2, (-0.3, 0, 0))), (1416, (8.25, 0.0, -2.4))], lin)
        o.update(yaw=90, walk=1 if 1366 <= f < 1416 else 0, scream=0.6, arms='hands', hands=((-0.6, 0.9, 0.3), (0.6, 0.9, 0.3)), curl=(1.0, 1.0),
                 head_tilt=snapv(f, [(1364, 0), (1388, 16), (1404, 24)], 5))
        return p, o
    if f < SLAM - 8:       # stands over him (off camera in the campers' shots)
        o.update(yaw=90, scream=0.2, hunch=0.3, head_tilt=snapv(f, [(KD, 10), (1590, 18), (1612, 26)], 5), tp=1 if f == KD else 0)
        return (8.2, 0.0, -2.0), o
    if f < LEGG - 4:       # NO: slams Jason flat with one hand on his head
        po = (10.0, 0.0, -1.45)
        o.update(yaw=yaw_to(po, (10.9, 0, -2.4)), headgrab=1, hunch=lerp(0.4, 1.0, easein(ramp(f, SLAM - 8, SLAM))), crouch=0.4, scream=0.9, curl=(0.0, 0.6),
                 hands=((-0.5, 0.6, 0.3), (0.3, 0.8, 0.7)), tp=1 if f == SLAM - 8 else 0)
        return po, o
    if f < RIPLEG + 8:     # grabs his boots; yanks the legs off
        po = (8.15, 0.0, -2.4)
        yk = spike(f, RIPLEG, 1.0, 12)
        o.update(yaw=90, legs=1 if f < RIPLEG else 0, hunch=1.0 - 0.6 * yk, crouch=0.45, scream=0.9, curl=(1.0, 1.0), tp=1 if f == LEGG - 4 else 0,
                 hands=((-0.35, 1.2, 0.5), (0.35, 1.2, 0.5)), arms='hands')
        return add(po, (-0.35 * smooth(ramp(f, RIPLEG, RIPLEG + 6)), 0, 0)), o
    if f < 1752:           # steps to the head; pulls it off; holds it up
        pts = [(RIPLEG + 8, (7.8, 0.0, -2.4)), (HEADG - 4, (10.9, 0.0, -1.45))]
        p = path(f, pts, smooth)
        if f < HEADG - 4:
            o.update(yaw=yaw_to(pts[0][1], pts[1][1]), walk=1, scream=0.7, arms='hands', hands=((-0.6, 0.9, 0.3), (0.6, 0.9, 0.3)), curl=(1.0, 1.0))
            return p, o
        yk = spike(f, RIPH, 1.0, 10)
        o.update(yaw=180, headgrab=1 if f < RIPH else 0, hunch=1.05 - 0.7 * smooth(ramp(f, RIPH, RIPH + 8)), crouch=0.4, scream=1.0, curl=(0.6, 1.0),
                 hands=((-0.5, 0.7, 0.3), (0.25, 1.9, 0.35) if f >= RIPH + 6 else (0.25, 0.6, 0.7)), arms='hands')
        return (10.9, 0.0, -1.45), o
    if f < 1874: return None
    if f < SITC:           # the end of the dock: picks up the head; throws it into the dark
        bend = smooth(ramp(f, 1876, PICK - 2)) * (1 - smooth(ramp(f, PICK + 2, PICK + 10)))
        hr = (0.3, 0.6, 0.65)
        if f >= PICK + 2: hr = snap3(f, [(PICK + 2, (0.3, 1.0, 0.5)), (THROW - 10, (0.4, 2.3, -0.5)), (THROW - 2, (0.3, 2.4, 0.9)), (THROW + 6, (0.4, 1.4, 0.7)), (THROW + 16, (0.62, 0.34, 0.18))], 3)
        o.update(yaw=180, tp=1 if f == 1874 else 0, hunch=0.3 + 0.75 * bend, crouch=0.15 + 0.3 * bend, scream=0.4, arms='hands',
                 hands=((-0.62, 0.34, 0.18), hr), curl=(0.0, 1.0 if PICK <= f < THROW else 0.0), head_tilt=snapv(f, [(THROW, 0), (THROW + 8, -10), (1930, 6)], 4))
        return SDK, o
    # sits in the corner and covers his face again (WINNER)
    cov = smooth(ramp(f, COVER - 6, COVER + 4))
    sob = max(0.0, math.sin(f * 0.55)) ** 2 * (0.6 + 0.4 * max(0.0, math.sin(f * 0.09)))   # sobbing in bursts
    o.update(yaw=YSIT, sit=1.0, hunch=0.5 + 0.1 * cov + 0.03 * math.sin(f * 0.15) + 0.14 * sob, head_tilt=7 * sob - 3, tp=1 if f == SITC else 0, arms='hands' if cov < 0.99 else 'cover',
             hands=(LV((-0.45, 0.6, 0.62), (-0.06, 1.55 - 0.08 * sob, 0.5), cov), LV((0.45, 0.6, 0.62), (0.06, 1.55 - 0.08 * sob, 0.5), cov)), scream=0.0,
             head_turn=snapv(f, [(SITC, 0), (1970, -10), (COVER, 0)], 6) + 2 * math.sin(f * 0.21))
    return SSIT, o

# ---- campers ----
CHANDS = ((-0.22, 0.75, 0.4), (0.22, 0.78, 0.38))
@functools.lru_cache(maxsize=None)
def camper(f, who):
    if not (1421 <= f < 1558): return None
    o = {'hands': CHANDS, 'face': 'afraid', 'crouch': 0.55, 'hunch': 0.2, 'yaw': {'cr': 10, 'cb': -5, 'cc': -20}[who]}
    fl = spike(f, KD + 2, 1.0, 12)
    o['lean'] = -0.15 * fl
    o['head_tilt'] = snapv(f, [(1421, -6), (KD, -14), (KD + 10, -4)], 4)
    if who == 'cr': o['head_turn'] = snapv(f, [(1421, 0), (1495, 40), (1530, 10)], 5)
    if who == 'cb': o['head_turn'] = snapv(f, [(1421, 0), (1500, -30), (1546, 0)], 4); o['head_tilt'] = snapv(f, [(1421, -6), (KD, -14), (KD + 10, -4), (1546, -18)], 4)
    if who == 'cc': o['head_turn'] = snapv(f, [(1421, 0), (1480, -20), (1510, 0)], 5)
    return CMP[who], o

_RAW = {}
def raw_actors(f):
    if f not in _RAW:
        out = []; ox = SX['camp']
        r = jason(f)
        if r and r[1].get('show', 1): out.append(A('jason', r[1], r[0], 0.65, ox))
        r = shy(f)
        if r and r[1].get('show', 1): out.append(A('shy', r[1], r[0], 0.65, ox))
        for w in ('cr', 'cb', 'cc'):
            r = camper(f, w)
            if r: out.append(A(w, r[1], r[0], 0.65, ox))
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
SHOT_OF = {}
for _s in SHOTS:
    for _f in range(_s[1], _s[2] + 1): SHOT_OF[_f] = _s[0]
# fast action stays exact (no easing of jumps): the hit + flight, the strikes, the rips, the slam, the throw
NOSM = {'jason': [(HIT - 2, LAND + 12), (RAISE - 1, SNAP + 10), (RIPL - 2, RIPL + 12), (RIPR - 2, RIPR + 12), (SLAM - 4, SLAM + 12), (RIPLEG - 2, RIPLEG + 12)],
        'shy': [(CHARGE - 2, HIT + 10), (DROP - 2, DROP + 10), (BITE - 4, BITE + 8), (RIPL - 2, RIPR + 12), (SLAM - 10, SLAM + 6), (RIPLEG - 2, RIPLEG + 12), (RIPH - 2, RIPH + 10), (THROW - 12, THROW + 18)]}
def smooth_jumps(a, f):
    if any(a0 <= f < a1 for a0, a1 in NOSM.get(a['who'], [])): return a
    o = dict(a['opts']); a = dict(a)
    for k in list(SMK) + ['pos']:
        for j in range(f, f - SMN, -1):
            if SHOT_OF.get(j - 1) != SHOT_OF.get(f) and not (k == 'pos'): break
            pa, ca = _who(j - 1, a['who']), _who(j, a['who'])
            if not pa or not ca: break
            if SHOT_OF.get(j - 1) != SHOT_OF.get(f): break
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
NOIB = {'jason': [(RAISE - 2, SNAP + 10), (RIPL - 2, RIPR + 12)], 'shy': [(THROW - 14, THROW + 20), (RIPL - 2, RIPR + 12)]}
def actors(f, sid):
    out = []
    for a in raw_actors(f):
        a = smooth_jumps(a, f)
        if any(a0 <= f < a1 for a0, a1 in NOIB.get(a['who'], [])): out.append(a); continue
        for j in range(f, f - INB, -1):
            if SHOT_OF.get(j - 1) != SHOT_OF.get(f): break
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

def mudmask_pos():
    return add(S0, fwd(90), 0.5)
def hmask_at(f):
    """The hockey mask as a loose prop: falls from 096's face into the mud; floats up on the lake at the end."""
    if DROP <= f < FLOAT0 - 20:
        face = add(shy_head(S0, 90, {'hunch': 0.25, 'crouch': 0.15}), fwd(90), 0.12)
        g = mudmask_pos(); g = (g[0], 0.035, g[2])
        u = easein(ramp(f, DROP, LAND_M)); p = LV(face, g, u)
        bounce = 0.06 * math.sin(math.pi * ramp(f, LAND_M, LAND_M + 6)) if f < LAND_M + 6 else 0.0
        rot = (lerp(0, -90, smooth(ramp(f, DROP, LAND_M))) + 20 * math.sin(math.pi * ramp(f, DROP, LAND_M)), 90 + 30 * ramp(f, DROP, LAND_M), 10)
        return {'pos': [p[0] + SX['camp'], p[1] + bounce, p[2]], 'rot': list(rot)}
    if f >= FLOAT0:
        u = smooth(ramp(f, FLOAT0, FLOAT0 + 18)); b = 0.015 * math.sin(f * 0.13)
        y = lerp(-0.7, MASKL[1], u) + b
        return {'pos': [MASKL[0] + SX['camp'], y, MASKL[2]], 'rot': [-90 + 4 * math.sin(f * 0.1), 15 + 6 * math.sin(f * 0.05), 3 * math.sin(f * 0.12)]}
    return None
def head_prop(f):
    """Jason's head on its own: tossed onto the dock, rolls to the end; 096 picks it up and throws it into the dark."""
    if RIPH <= f < 1752: return {'k': 'head', 'held': 'R', 'yaw': 180}
    if ROLL0 - 3 <= f < PICK:
        u = smooth(ramp(f, ROLL0 - 3, ROLL1)); z = lerp(DK0[2], DK1[2], u)
        y = DK0[1] + 0.2 + (0.15 * abs(math.sin(math.pi * ramp(f, ROLL0 - 3, ROLL0 + 8) * 2)) if f < ROLL0 + 8 else 0.0)
        ang = -(DK0[2] - z) / 0.2 * 57.3
        return {'k': 'head', 'pos': [DK0[0] + SX['camp'], y, z], 'rot': [ang, 180, 0]}
    if PICK <= f < THROW: return {'k': 'head', 'held': 'R', 'yaw': 180}
    if THROW <= f < HSPL:
        p0 = add(SDK, (0.3, 2.5, -0.9)); p1 = (12.6, -0.15, -34.0)
        p = ballistic(f, THROW, HSPL, p0, p1, 3.0)
        return {'k': 'head', 'pos': [p[0] + SX['camp'], p[1], p[2]], 'rot': [(f - THROW) * -25, 180, (f - THROW) * 7]}
    return None
def parts_at(f):
    out = []
    if RIPL <= f < 1752:
        if f < 1380: out.append({'k': 'armL', 'held': 'R', 'u': smooth(ramp(f, RIPL, RIPL + 10)), 'd0': [1, 0.1, 0]})
        else: out.append({'k': 'armL', 'pos': [SX['camp'] + 8.0, 0.08, -3.05], 'rot': [0, 20, 90]})
    if RIPR <= f < 1752:
        if f < 1380: out.append({'k': 'armR', 'held': 'L', 'u': smooth(ramp(f, RIPR, RIPR + 10)), 'd0': [1, 0.1, 0]})
        else: out.append({'k': 'armR', 'pos': [SX['camp'] + 7.6, 0.08, -1.75], 'rot': [0, -40, -90]})
    if 1380 <= f < 1416:   # 096 drops them as he backs off
        for d_ in out:
            if d_['k'] in ('armL', 'armR') and 'held' not in d_:
                u = easein(ramp(f, 1380, 1392)); hx = 8.25 + 0.3 * (1 - ramp(f, 1366, 1416))
                d_['pos'][1] = lerp(1.0, 0.08, u)
    if RIPLEG <= f < 1752:
        out.append({'k': 'legL', 'held': 'R', 'u': 1.0, 'd0': [0, 1, 0]}); out.append({'k': 'legR', 'held': 'L', 'u': 1.0, 'd0': [0, 1, 0]})
    if 1752 <= f < 1783:   # arms in the lake
        for k_, (f1, tgt) in zip(('armL', 'armR'), ((ASPL[0], (9.4, -0.1, -9.4)), (ASPL[1], (11.4, -0.1, -10.4)))):
            if f < f1 + 3:
                p = ballistic(f, 1748, f1, (10.6, 1.8, -3.2), tgt, 2.6)
                out.append({'k': k_, 'pos': [p[0] + SX['camp'], max(-0.25, p[1]), p[2]], 'rot': [(f - 1748) * 22, (f - 1748) * 9, 40]})
    if f >= 1783:          # legs in the pine
        for k_, (f1, tgt) in zip(('legL', 'legR'), ((LPINE[0], PINE_L[0]), (LPINE[1], PINE_L[1]))):
            if f < f1: p = ballistic(f, 1779, f1, (11.0, 1.6, -2.2), tgt, 1.6); rot = [(f - 1779) * 25, (f - 1779) * 10, 0]
            else:
                sw = 12 * math.exp(-(f - f1) / 30.0) * math.sin((f - f1) * 0.35) + 3 * math.sin(f * 0.07)
                p = tgt; rot = [sw, 30 if k_ == 'legL' else -50, sw * 0.6]
            out.append({'k': k_, 'pos': [p[0] + SX['camp'], p[1], p[2]], 'rot': rot})
    hp = head_prop(f)
    if hp: out.append(hp)
    return out
def fx_points(f):
    PROPT.clear()
    m = mudmask_pos(); PROPT['mudmask'] = (m[0], 0.1, m[2])
    hp = head_prop(f)
    PROPT['head'] = (hp['pos'][0] - SX['camp'], hp['pos'][1], hp['pos'][2]) if hp and 'pos' in hp else (DK1[0], DK1[1] + 0.2, DK1[2])
    hm = hmask_at(f)
    PROPT['mask'] = (hm['pos'][0] - SX['camp'], max(hm['pos'][1], -0.05), hm['pos'][2]) if hm and f >= FLOAT0 else MASKL
def fx(f, sid, Cm):
    st = SID[sid][3]; ox = SX[st]; o = {}; cards = []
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
    # the sheds + the canoe
    o['xhit'] = [((f - c) / 30.0 if f >= c else -1) for c in IMP]
    o['xcanoe'] = (f - CANHIT) / 30.0 if f >= CANHIT else -1
    hm = hmask_at(f)
    if hm: o['hmask'] = hm
    jp = parts_at(f)
    if jp: o['jparts'] = jp
    # splashes: the arms, the head far out in the dark
    for c, pos, w_ in ((ASPL[0], (9.4, -0.1, -9.4), 0.25), (ASPL[1], (11.4, -0.1, -10.4), 0.25), (HSPL, (12.6, -0.1, -34.0), 0.35)):
        if c <= f < c + 60: o['splash'] = {'pos': W(pos), 't': (f - c) / 30.0, 'w': w_, 'sz': 0.3 if w_ < 0.3 else 0.9, 'v': 0.55 if w_ < 0.3 else 1.0}
    if f >= 2112: o['ripw'] = W((MASKL[0], -0.06, MASKL[2]))
    elif ASPL[0] <= f < 1783: o['ripw'] = W((10.4, -0.06, -9.9))
    # dust where things land
    if HIT <= f < LAND + 30 and f >= CANHIT: o['dust'] = {'pos': W((JL[0], 0.15, JL[2])), 's': 0.2}
    if SLAM <= f < SLAM + 24: o['dust'] = {'pos': W((JD[0] + 1.6, 0.12, JD[2])), 's': 0.16}
    # blood
    ev = None
    shL = (J2[0] - 0.15, 1.65, J2[2] - 0.34); shR = (J2[0] - 0.15, 1.65, J2[2] + 0.34)
    evs = [(RIPL, shL, (-0.4, 0.5, -0.8), 2.6, 18), (RIPR, shR, (-0.4, 0.5, 0.8), 2.6, 18), (RIPLEG, (JD[0] + 0.85, 0.3, JD[2]), (-0.9, 0.6, 0.0), 2.4, 18),
           (RIPH, (JD[0] + 1.75, 0.3, JD[2]), (0.2, 1.0, 0.4), 2.2, 16), (BITE, add(J2, (-0.7, 1.9, 0)), (0, 0.5, 0), 1.0, 8)]
    for c, pos, out, spd, ln in evs:
        if c <= f < c + ln: ev = {'pos': W(pos), 't': (f - c) / 30.0, 'seed': c % 7, 'spd': spd, 'out': out}
    if ev: o['blood'] = ev
    pools = []
    if RIPL + 10 <= f < 1752: pools.append([ox + J2[0] - 0.3, 0.0, J2[2], 0.1 + 0.3 * smooth(ramp(f, RIPL + 10, 1420))])
    if KD + 6 <= f < 1752: pools.append([ox + JD[0] + 0.9, 0.0, JD[2], 0.15 + 0.45 * smooth(ramp(f, KD + 6, 1745))])
    o['pool'] = pools[:3]
    # cards
    tag('tag_lasttime', 4, 43, 0, 0.32, 0.8, 1.6, roll=-3)
    tag('tag_ownmask', 118, 153, 0, 0.32, 0.86, 1.6, roll=3)
    tag('tag_isback', 182, 226, 0, 0.32, 0.8, 1.6, roll=-3)
    tag('name_jason', 278, 315, 0, -0.3, 0.86, 1.6, roll=3)
    tag('tag_vs', 318, 336, 0.0, 0.3, 0.42, 1.0, roll=-6)
    tag('name_096', 340, 389, 0, -0.3, 0.7, 1.6, roll=-3)
    tag('tag_rematch', 393, 424, 0, 0.3, 0.86, 1.6, roll=3)
    tag('tag_crystal', 428, 492, 0, 0.32, 0.86, 1.6, roll=-3)
    tag('tag_213', 455, 492, 0, -0.3, 0.6, 1.6, roll=3)
    tag('tag_saw', 742, 786, 0, 0.32, 0.86, 1.6, roll=-3)
    tag('tag_earth', 789, 824, 0, 0.32, 0.92, 1.6, roll=3)
    tag('tag_3cab', 906, 954, 0, 0.32, 0.92, 1.6, roll=-3)
    tag('tag_drowned', 1018, 1055, -0.12, 0.34, 0.66, 1.6, roll=-5)
    tag('tag_burned', 1044, 1055, 0.12, 0.2, 0.6, 1.6, roll=4)
    tag('tag_space', 1059, 1092, 0, 0.32, 0.84, 1.6, roll=-3)
    tag('tag_teeth', 1188, 1216, 0, 0.32, 0.86, 1.6, roll=3)
    tag('tag_onearm', 1316, 1332, 0, 0.32, 0.7, 1.6, roll=-4)
    tag('tag_other', 1337, 1363, 0, 0.32, 0.74, 1.6, roll=4)
    tag('tag_walking', 1370, 1420, 0, 0.32, 0.84, 1.6, roll=-3)
    tag('tag_comesback', 1497, 1540, 0, -0.3, 0.92, 1.6, roll=3)
    tag('tag_no', 1627, 1642, 0, 0.3, 0.5, 1.6, roll=-6)
    tag('tag_cantdie3', 1646, 1683, 0, 0.32, 0.8, 1.6, roll=3)
    tag('tag_apart', 1716, 1751, 0, 0.32, 0.88, 1.6, roll=-3)
    tag('winner_096', 2040, 2111, 0, 0.3, 0.7, 1.0)
    tag('name_096', 2060, 2111, 0, -0.3, 0.7, 1.6, roll=3)
    tag('tag_empty', 2210, 2240, 0, 0.32, 0.6, 1.6, roll=-3)
    sh = at('shy'); ja = at('jason')
    burst(CRACK, 'fx_crack', sh and [sh[0] + 0.15, sh[1] + 0.1, sh[2]], 0.45, 0.3, 14)
    burst(LAND_M, 'fx_splat', W(add(mudmask_pos(), (0, 0.2, 0))), 0.4, 0.3, 12)
    burst(SCRM0 + 30, 'fx_scream', sh and [sh[0], sh[1] + 0.25, sh[2]], 0.7, 0.3, 30)
    burst(HIT, 'fx_wham', W(add(J0, (0, 1.4, 0))), 0.75, 0.3, 14)
    for i, c in enumerate(IMP): burst(c, ('fx_crash', 'fx_smash', 'fx_crunch')[i % 3], W((WALLX[i], 1.3, SHZ + 1.3)), 0.75, 0.3, 10)
    burst(CANHIT, 'fx_crack', W((CANX, 0.9, SHZ)), 0.6, 0.3, 12)
    burst(LAND, 'fx_thud', W((JL[0], 0.5, JL[2])), 0.5, 0.3, 12)
    burst(BITE, 'fx_chomp', W(add(S2, (0.3, 2.05, 0))), 0.75, 0.3, 16)
    burst(SNAP, 'fx_snap', W(add(S2, (0.45, 2.0, 0))), 0.45, 0.3, 12)
    burst(GRAB, 'fx_grab', W(add(J2, (-0.5, 1.45, 0))), 0.45, 0.3, 12)
    burst(PULL + 4, 'fx_tug', W(add(J2, (-0.5, 1.5, 0))), 0.45, 0.3, 12)
    burst(RIPL, 'fx_rip2', W(shL), 0.6, 0.3, 14)
    burst(RIPR, 'fx_rip2', W(shR), 0.6, 0.3, 14)
    burst(KD + 2, 'fx_thump', W((9.6, 0.8, -3.2)), 0.4, 0.3, 12)
    burst(SLAM, 'fx_slam', W((JD[0] + 1.7, 0.6, JD[2])), 0.6, 0.3, 14)
    burst(RIPLEG, 'fx_rip2', W((JD[0] + 0.5, 0.6, JD[2])), 0.65, 0.3, 14)
    burst(RIPH, 'fx_pop', W((JD[0] + 1.9, 0.9, JD[2] + 0.3)), 0.5, 0.3, 12)
    burst(ASPL[0], 'fx_splash', W((10.4, 0.7, -9.9)), 0.7, 0.3, 16)
    burst(LPINE[0], 'fx_thunk', W((15.0, 4.2, -0.6)), 0.5, 0.3, 12)
    burst(ROLL0 + 6, 'fx_roll', W(add(DK0, (0, 0.6, -1.5))), 0.4, 0.3, 14)
    burst(THROW, 'fx_whoosh', W(add(SDK, (0.4, 2.6, -1.2))), 0.5, 0.3, 12)
    burst(HSPL, 'fx_plunk', W((12.6, 1.2, -30.0)), 2.2, 0.3, 16)
    if cards: o['cards'] = cards
    if f >= TOTAL - 12: o['black'] = smooth(ramp(f, TOTAL - 12, TOTAL - 1)) * 0.0
    return o

def _segd(p1, q1, p2, q2):
    d1 = [q1[i] - p1[i] for i in range(3)]; d2 = [q2[i] - p2[i] for i in range(3)]; r = [p1[i] - p2[i] for i in range(3)]
    a = sum(x * x for x in d1); e = sum(x * x for x in d2); f_ = sum(d2[i] * r[i] for i in range(3)); c = sum(d1[i] * r[i] for i in range(3)); b = sum(d1[i] * d2[i] for i in range(3))
    den = a * e - b * b; s_ = clamp((b * f_ - c * e) / den) if den > 1e-9 else 0.0; t_ = (b * s_ + f_) / e if e > 1e-9 else 0.0
    if t_ < 0: t_ = 0.0; s_ = clamp(-c / a) if a > 1e-9 else 0.0
    elif t_ > 1: t_ = 1.0; s_ = clamp((b - c) / a) if a > 1e-9 else 0.0
    return math.dist([p1[i] + d1[i] * s_ for i in range(3)], [p2[i] + d2[i] * t_ for i in range(3)])
RIG_W = ('jason', 'shy')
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
        if XF and i < len(SHOTS) - 1 and f > S_[2] - XF: w = smooth((f - (S_[2] - XF)) / (XF + 1.0)); r['blend'] = {'w': w, **state(f, SHOTS[i + 1][0])}
        frames.append(r)
    os.makedirs(os.path.join(H, 'data'), exist_ok=True)
    json.dump(frames, open(os.path.join(H, 'data', 'frames.json'), 'w'))
    print('frames', len(frames))
