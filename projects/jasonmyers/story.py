"""Jason vs Michael Myers (part 10): shot timeline -> data/frames.json for the Blender 3D driver.
Timed to work/voice_tight.wav (96.89 s; word times in work/words_aligned.json) -> 2907 frames @ 30 fps. World coords: three.js Y-up metres.
Sets: 'street' (Haddonfield, x 1080), 'camp' (Crystal Lake shore, x 600), 'under' (the lake bed, x 1500).
Every clause gets a story action and a camera move. Bodies act pose-to-pose; camera, face, light and FX keep frames alive."""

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



SX = {'street': 1080, 'camp': 600, 'under': 1500}
BSC = {'jason': (1.0, 1.0, 1.0), 'mm': (0.95, 0.96, 0.95)}
KSC = (0.66, 0.64, 0.66)
KIDS = ('kg', 'kp', 'kw', 'ks', 'kh')
for _k in KIDS: BSC[_k] = KSC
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
def ml(p, yaw, loc): return to_world(p, yaw, loc, BSC['mm'])
def jl(p, yaw, loc): return to_world(p, yaw, loc)

# ---- marks (set-local) ----
MH = (-3.6, 0.0, 1.15)            # the storm drain Jason climbs out of
J1 = (-3.6, 0.0, 1.5)             # Jason standing in the road
M0 = (5.2, 0.0, -4.0)             # Michael behind the bare tree
M1 = (4.9, 0.0, -2.3)             # Michael on the sidewalk
M2 = (3.6, 0.0, 1.5)              # Michael in the road
JM = (-0.5, 0.0, 1.5); MM_ = (0.5, 0.0, 1.5)   # the meeting point (Jason faces +x, Michael faces -x)
JT = (-1.7, 0.0, 1.5)             # Jason after turning away
JF = (-0.25, 0.0, 1.5)            # Jason by Michael's feet (grabs the ankle)
JD = (-3.3, 0.0, 1.5)             # end of the street drag
C0 = (3.4, 0.0, -3.0); CSH = (2.6, 0.0, -5.6); CW = (2.2, -2.0, -8.8)     # camp: path -> shore -> into the water
CX0 = (0.6, -2.0, -9.2); CX1 = (0.4, 0.0, -5.3)                          # camp: walking back out
MSK = (1.9, -0.1, -9.6)           # where the mask floats
U0 = (0.3, 0.0, 5.6); U1 = (0.3, 0.0, 0.9); UEND = (-4.6, 0.0, 2.6)     # lake bed: drag path, the rock, walking away
RING = (0.2, 1.0, -0.45)
def ugy(z): return 0.35 * max(0.0, z - 3.0)
# key frames (word times)
SHOTS6 = [666, 672, 680, 686, 692, 698]
FIRE0 = 712; FALL1 = 728; SIT1 = 760; STAND1 = 778
TRK = (1028, 1092)
KN = 1152; HATCH = 1222; PULLJ = 1302
XS_M = [1384, 1411, 1435]; XS_J = [1398, 1424, 1446]
KNOCK = 1567; SITUP = 1699; MSTAND = 1782; KNOCK2 = 1834
GRAB = 1954; DRAG0 = 2012; DRAG1 = 2106
CAMP0 = 2108; SHORE = 2190; SPLASH = 2200; SUB = 2242
UND0 = 2246; UROCK = 2420; CHAIN0 = 2440; CHAIN1 = 2480; CLANK = 2468; ULEAVE = 2492
MASK0 = 2540; MASK1 = 2572; WIN0 = 2618; LOOK = 2700; LEAVE = 2790
TOTAL = 2907

# ---- shots: start frames; (id, first, last, set, dissolve frames, inside?) ----
_SB = [0, 40, 66, 111, 160, 206, 232, 255, 307, 351, 375, 426, 460, 494, 531, 571, 624, 680, 712, 750, 802, 846, 902, 959, 1000, 1031, 1065, 1100, 1128,
       1193, 1259, 1310, 1341, 1374, 1410, 1450, 1490, 1528, 1590, 1613, 1654, 1686, 1743, 1790, 1830, 1861, 1900, 1936, 2012, 2060, 2108, 2139, 2182, 2215,
       2246, 2292, 2362, 2400, 2436, 2489, 2540, 2572, 2618, 2677, 2724, 2790, 2850]
CAMPS = set(); UNDERS = set()
for _k, _f in enumerate(_SB):
    if 2108 <= _f < 2246 or _f >= 2572: CAMPS.add(f's{_k + 1:02d}')
    elif 2246 <= _f < 2572: UNDERS.add(f's{_k + 1:02d}')
HARD = {'s51', 's55', 's62'}
SHOTS = []
for k, a_ in enumerate(_SB):
    b_ = (_SB[k + 1] - 1) if k + 1 < len(_SB) else TOTAL - 1
    sid = f's{k + 1:02d}'; nxt = f's{k + 2:02d}'
    st_ = 'camp' if sid in CAMPS else ('under' if sid in UNDERS else 'street')
    SHOTS.append((sid, a_, b_, st_, 0 if (k + 1 == len(_SB) or nxt in HARD) else 5, 1 if st_ == 'under' else 0))
SID = {s[0]: s for s in SHOTS}
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]
def K(f, t, az, el, d, fov=44, roll=0.0, ease='smooth', dy=-0.08): return (f, t, az, el, d, fov, roll, ease, dy)
CAM = {
  's01': [K(0, 'mh', 30, 34, 2.4, 46, 0, 'easeout'), K(39, ('jason', 1.4), 10, 18, 2.6, 44)],
  's02': [K(40, ('jason', 1.3), 330, 10, 3.0, 46, 0, 'easeout'), K(65, ('jason', 1.4), 350, 6, 2.5, 44)],
  's03': [K(66, ('jason', 1.2), 40, 22, 7.5, 50, 0, 'easeout'), K(110, ('jason', 1.2), 15, 16, 6.2, 50)],
  's04': [K(111, ['jason', 'kp', 'kg'], 340, 14, 4.2, 46, 0, 'easeout'), K(159, ['jason', 'kp', 'kg'], 10, 10, 3.8, 46)],
  's05': [K(160, ('jason', 1.6), 15, -10, 2.6, 44, 0, 'easeout'), K(205, ('jason', 1.7), 345, -14, 2.3, 42)],
  's06': [K(206, ['kp', 'jason'], 110, 8, 2.8, 44, 0, 'easeout'), K(231, ['kp', 'jason'], 85, 6, 2.5, 42)],
  's07': [K(232, ('jason', 1.85), 20, -4, 1.4, 38, 0, 'easeout'), K(254, ('jason', 1.85), 350, -6, 1.25, 36)],
  's08': [K(255, ('jason', 1.3), 30, 18, 6.5, 50, 0, 'easeout'), K(306, ('jason', 1.4), 5, 12, 5.2, 48)],
  's09': [K(307, ('jason', 1.85), 340, 2, 1.6, 40, 0, 'easeout'), K(350, ('jason', 1.85), 15, 0, 1.4, 38)],
  's10': [K(351, ('jason', 1.6), 50, 6, 2.6, 44, 0, 'easeout'), K(374, ('jason', 1.7), 75, 4, 2.2, 42)],
  's11': [K(375, ('mm', 1.4), 330, 4, 3.0, 44, 0, 'easeout'), K(425, ('mm', 1.6), 300, 2, 2.4, 42)],
  's12': [K(426, ('mm', 1.8), 305, 0, 1.35, 38, 0, 'easeout'), K(459, ('mm', 1.8), 285, -2, 1.2, 36)],
  's13': [K(460, ('mm', 1.6), 310, 4, 2.0, 40, 0, 'easeout'), K(493, ('mm', 1.65), 285, 2, 1.75, 38)],
  's14': [K(494, ('mm', 0.9), 20, 6, 2.8, 44, 0, 'easeout'), K(530, ('mm', 0.9), 350, 4, 2.6, 44)],
  's15': [K(531, ('mm', 1.8), 300, 0, 1.4, 38, 0, 'easeout'), K(570, ('mm', 1.8), 330, -2, 1.25, 36)],
  's16': [K(571, ('mm', 1.5), 300, -16, 2.6, 46, 0, 'easeout'), K(623, ('mm', 1.6), 280, -20, 2.2, 44)],
  's17': [K(624, ('mm', 1.35), 300, 2, 2.0, 42, 0, 'easeout'), K(679, ('mm', 1.35), 330, 0, 1.7, 40)],
  's18': [K(680, ('mm', 1.2), 250, 6, 2.6, 44, 0, 'easeout'), K(711, ('mm', 1.3), 225, 4, 2.3, 42)],
  's19': [K(712, ('mm', 1.2), 330, 8, 3.0, 46, 0, 'easeout'), K(749, ('mm', 0.6), 300, 22, 3.2, 46)],
  's20': [K(750, ('mm', 0.7), 20, 18, 2.8, 44, 0, 'easeout'), K(801, ('mm', 1.4), 350, 8, 2.8, 44)],
  's21': [K(802, ('jason', 1.75), 70, 0, 1.6, 40, 0, 'easeout'), K(845, ('jason', 1.75), 100, -4, 1.4, 38)],
  's22': [K(846, ['mm', 'jason'], 120, 8, 4.0, 46, 0, 'easeout'), K(901, ['mm', 'jason'], 105, 6, 3.6, 46)],
  's23': [K(902, ['jason', 'mm'], 60, 10, 4.0, 46, 0, 'easeout'), K(958, ['jason', 'mm'], 40, 8, 3.6, 46)],
  's24': [K(959, ['jason', 'mm'], 300, 8, 4.5, 48, 0, 'easeout'), K(999, ['jason', 'mm'], 315, 6, 4.0, 48)],
  's25': [K(1000, ('jason', 1.25), 330, 6, 4.2, 46, 0, 'easeout'), K(1030, ('jason', 1.25), 10, 6, 3.9, 46)],
  's26': [K(1031, ['jason', 'mm'], 350, 10, 5.4, 48, 0, 'easeout'), K(1064, ['jason', 'mm'], 10, 8, 5.0, 48)],
  's27': [K(1065, ('kh', 0.9), 120, 4, 1.6, 42, 0, 'easeout'), K(1099, ['jason', 'mm'], 5, 6, 4.2, 46)],
  's28': [K(1100, ['jason', 'mm'], 0, 4, 3.2, 44, 0, 'easeout'), K(1127, ['jason', 'mm'], 10, 2, 2.8, 42)],
  's29': [K(1128, ['jason', 'mm'], 30, 6, 2.8, 42, 0, 'easeout'), K(1152, 'jchest', 45, 4, 1.6, 40), K(1192, ('jason', 1.6), 65, 2, 2.0, 42)],
  's30': [K(1193, ['jason', 'mm'], 330, 8, 2.8, 42, 0, 'easeout'), K(1222, 'mshoulder', 315, 8, 1.6, 40), K(1258, ('mm', 1.6), 295, 4, 2.0, 42)],
  's31': [K(1259, ['jason', 'mm'], 0, 4, 3.0, 44, 0, 'easeout'), K(1309, ['jason', 'mm'], 15, 10, 3.4, 46)],
  's32': [K(1310, ['jason', 'mm'], 200, 12, 4.0, 46, 0, 'easeout'), K(1340, ['jason', 'mm'], 175, 16, 4.6, 48)],
  's33': [K(1341, ['jason', 'mm'], 90, 30, 5.2, 48, 0, 'easeout'), K(1373, ['jason', 'mm'], 60, 40, 6.0, 50)],
  's34': [K(1374, ['jason', 'mm'], 340, 6, 3.2, 44, 0, 'easeout'), K(1409, ['jason', 'mm'], 0, 4, 2.9, 42)],
  's35': [K(1410, ('mm', 1.5), 300, 4, 2.2, 42, 0, 'easeout'), K(1449, ('jason', 1.5), 60, 4, 2.2, 42)],
  's36': [K(1450, (0.0, 0.8, 1.8), 20, 36, 8.0, 50, 0, 'easeout'), K(1489, (0.0, 0.8, 1.8), 350, 40, 7.6, 50)],
  's37': [K(1490, ['jason', 'mm'], 340, 8, 4.4, 46, 0, 'easeout'), K(1527, ['jason', 'mm'], 10, 8, 4.0, 46)],
  's38': [K(1528, ['jason', 'mm'], 340, 6, 3.0, 44, 0, 'easeout'), K(1567, ['jason', 'mm'], 10, 8, 3.2, 44), K(1589, ('mm', 0.4), 30, 24, 3.2, 46)],
  's39': [K(1590, ('mm', 0.3), 90, 70, 3.0, 46, 0, 'easeout'), K(1612, ('mm', 0.3), 60, 76, 2.8, 46)],
  's40': [K(1613, ('jason', 1.6), 280, 2, 2.4, 42, 0, 'easeout'), K(1653, ('jason', 1.6), 260, 0, 2.1, 40)],
  's41': [K(1654, ('jason', 1.4), 255, 4, 2.6, 42, 0, 'easeout'), K(1685, ['jason', 'mm'], 245, 8, 3.2, 44)],
  's42': [K(1686, ('mm', 0.8), 320, 6, 2.6, 44, 0, 'easeout'), K(1742, ('mm', 1.0), 300, 4, 2.2, 42)],
  's43': [K(1743, ['jason', 'mm'], 0, 10, 3.6, 46, 0, 'easeout'), K(1789, ['jason', 'mm'], 20, 8, 3.2, 46)],
  's44': [K(1790, ('mm', 1.6), 300, 2, 1.8, 40, 0, 'easeout'), K(1829, ('mm', 1.7), 330, 0, 1.5, 38)],
  's45': [K(1830, ['jason', 'mm'], 350, 8, 3.2, 44, 0, 'easeout'), K(1860, ['jason', 'mm'], 15, 14, 3.6, 46)],
  's46': [K(1861, ['jason', 'mm'], 60, 46, 4.4, 48, 0, 'easeout'), K(1899, ['jason', 'mm'], 30, 52, 4.8, 48)],
  's47': [K(1900, ('jason', 1.75), 110, -6, 1.7, 40, 0, 'easeout'), K(1935, ('jason', 1.75), 80, -8, 1.5, 38)],
  's48': [K(1936, ['jason', 'mm'], 340, 10, 3.4, 44, 0, 'easeout'), K(1985, ['jason', 'mm'], 20, 12, 3.2, 44), K(2011, ['jason', 'mm'], 35, 10, 3.6, 46)],
  's49': [K(2012, ('jason', 1.1), 300, 4, 3.0, 44, 0, 'easeout'), K(2059, ('jason', 1.1), 330, 6, 3.3, 46)],
  's50': [K(2060, ('jason', 1.0), 0, 24, 7.5, 50, 0, 'easeout'), K(2107, ('jason', 1.0), 330, 30, 9.0, 50)],
  's51': [K(2108, ['jason', 'mm'], 120, 14, 7.0, 50, 0, 'easeout'), K(2138, ['jason', 'mm'], 100, 12, 6.0, 50)],
  's52': [K(2139, ('jason', 1.3), 160, 4, 2.6, 44, 0, 'easeout'), K(2181, ('jason', 1.3), 200, 6, 2.8, 44)],
  's53': [K(2182, ('jason', 1.2), 40, 10, 5.5, 48, 0, 'easeout'), K(2214, ('jason', 0.8), 20, 8, 5.0, 48)],
  's54': [K(2215, 'water', 20, 14, 6.5, 48, 0, 'easeout'), K(2245, 'water', 350, 10, 6.0, 48)],
  's55': [K(2246, ['jason', 'mm'], 100, 12, 3.6, 46, 0, 'easeout'), K(2291, ['jason', 'mm'], 75, 10, 3.4, 46)],
  's56': [K(2292, ('jason', 1.3), 200, 6, 3.0, 46, 0, 'easeout'), K(2361, ('jason', 1.3), 165, 8, 3.2, 46)],
  's57': [K(2362, ['jason', 'mm'], 100, 18, 5.0, 48, 0, 'easeout'), K(2399, ['jason', 'mm'], 75, 14, 4.6, 48)],
  's58': [K(2400, ['jason', 'mm'], 140, 8, 3.4, 46, 0, 'easeout'), K(2435, ['jason', 'mm'], 110, 12, 3.6, 46)],
  's59': [K(2436, ['mm', 'rock'], 60, 26, 3.6, 46, 0, 'easeout'), K(2488, ['mm', 'rock'], 40, 30, 3.2, 46)],
  's60': [K(2489, ['jason', 'mm'], 120, 10, 4.6, 48, 0, 'easeout'), K(2539, ['jason', 'mm'], 150, 14, 5.6, 50)],
  's61': [K(2540, 'mask', 30, 6, 1.8, 44, 0, 'easeout'), K(2571, 'mask', 10, -4, 2.0, 46)],
  's62': [K(2572, 'mask', 90, 34, 1.6, 42, 0, 'easeout'), K(2617, 'mask', 60, 28, 1.4, 40)],
  's63': [K(2618, ('jason', 1.5), 10, 8, 4.0, 46, 0, 'easeout'), K(2676, ('jason', 1.8), 345, 2, 2.8, 42)],
  's64': [K(2677, ('jason', 1.4), 340, 12, 2.6, 44, 0, 'easeout'), K(2723, ('jason', 1.4), 15, 10, 2.4, 44)],
  's65': [K(2724, ('jason', 1.6), 175, 6, 2.6, 42, 0, 'easeout'), K(2789, ('jason', 1.4), 150, 14, 4.0, 46)],
  's66': [K(2790, ('jason', 1.5), 15, 6, 3.0, 44, 0, 'easeout'), K(2849, ('jason', 1.5), 345, 10, 3.6, 46)],
  's67': [K(2850, ('jason', 1.4), 190, 18, 4.8, 48, 0, 'easeout'), K(2906, ('jason', 1.4), 175, 28, 6.5, 50)],
}
OBST_OUT = {'street': [(-15.6, -7.4, -10, -4.1, 9), (-3.6, 4.6, -10, -4.1, 9), (8.4, 16.6, -10, -4.1, 9), (-10, -2, 8.1, 14, 9), (2.5, 10.5, 8.1, 14, 9)],
            'camp': [(3.0, 6.0, 6.0, 9.0, 6), (8.5, 11.5, 3.0, 6.0, 6), (-4.0, -1.0, 8.5, 11.5, 6)]}
BOUNDS = {'street': (-14.0, 14.0, -5.6, 9.6, 10.0), 'camp': (-9.0, 12.0, -16.0, 7.0, 14.0), 'under': (-8.5, 8.5, -8.5, 8.5, 5.8)}
def head(a):
    o = a['opts']; w = a['who']
    if w in ('jason', 'mm'):
        sc = BSC[w]; hu = o.get('hunch', 0.12)
        hy = 1.02 - 0.18 * o.get('crouch', 0) - 0.44 * o.get('kneel', 0) + 0.83 * math.cos(hu)
        d = _rot((0, sc[1] * hy, sc[2] * (0.83 * math.sin(hu) + 0.05)), o.get('pitch', 0), o.get('yaw', 0))
        return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    sc = BSC.get(w, (1, 1, 1))
    hu = o.get('hunch', 0.05) + o.get('lean', 0); py = 1.07 - 0.18 * o.get('crouch', 0.0) - 0.5 * o.get('sit', 0)
    d = _rot((0, sc[1] * (py + 0.86 * math.cos(hu) + 0.05), sc[2] * (0.86 * math.sin(hu) + 0.04)), o.get('pitch', 0), o.get('yaw', 0))
    return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
PROPT = {}
PROPT_NAMES = ('mh', 'knife', 'jchest', 'mshoulder', 'water', 'rock', 'mask')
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
def campos(k, T):
    az, el = math.radians(k[2]), math.radians(k[3])
    return [T[0] + k[4] * math.sin(az) * math.cos(el), T[1] + k[4] * math.sin(el), T[2] + k[4] * math.cos(az) * math.cos(el)]
HITS = [(c, 0.02, 6) for c in SHOTS6] + [(FALL1, 0.05, 10), (KN, 0.05, 10), (HATCH, 0.06, 12), (KNOCK, 0.07, 14), (KNOCK2, 0.06, 12), (SPLASH, 0.06, 14), (CLANK, 0.03, 8)] + \
       [(c, 0.035, 8) for c in XS_M + XS_J]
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
    gy = ugy(p[2]) if st == 'under' else (0.0 if st == 'street' else (-0.05 if p[2] < -6.5 else 0.0))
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
        if p[1] > a['y'] + 2.6: continue
        dx, dz = p[0] - a['x'], p[2] - a['z']; dd = math.hypot(dx, dz); r_ = 0.5 if a['who'] in ('jason', 'mm') else 0.3
        if dd < r_: k_ = r_ / max(dd, 1e-3); p[0] = a['x'] + dx * k_; p[2] = a['z'] + dz * k_
    sk = shake(f)
    n = [0.010 * math.sin(f * 0.21 + i * 1.7) + 0.005 * math.sin(f * 0.53 + i * 2.9) + sk * math.sin(f * (2.1 + i * 0.7)) for i in range(3)]
    if st == 'under': n = [n[i] + 0.02 * math.sin(f * 0.07 + i * 2.2) for i in range(3)]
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


# ---- Jason ----
DRAG_H = (-0.24, 1.0, -0.3)      # left fist gripping Michael's ankles behind him while dragging (inside arm reach)
import functools
HANGH = ((-0.42, 0.95, 0.28), (0.42, 0.95, 0.28))
def where(f):
    if f < CAMP0: return 'street'
    if UND0 <= f < MASK1: return 'under'
    return 'camp'
def chop(f, c, cock=(0.35, 2.2, 0.0), hit=(0.15, 1.55, 0.72), rest=None):
    rest = rest or HANG[1]
    if c - 10 <= f < c - 4: return snap3(f, [(c - 10, rest), (c - 7, cock)], 3), (0.3, 1.0, -0.2)
    if c - 4 <= f < c: u = easein(ramp(f, c - 4, c)); return LV(cock, hit, u), unit(LV((0.3, 1.0, -0.2), (-0.2, -0.2, 1.0), u))
    if c <= f < c + 6: return hit, (-0.2, -0.2, 1.0)
    if c + 6 <= f < c + 13: return snap3(f, [(c + 6, hit), (c + 9, rest)], 3), None
    return None, None
@functools.lru_cache(maxsize=None)
def jason(f):
    o = {'arms': 'hands', 'hunch': 0.16, 'blood': 0.9, 'hat': 1, 'hat2': 1, 'hands': HANG, 'mkw': 1 if f >= KN else 0}
    if f < 255:            # climbs out of the storm drain; stands in the road; the kids crowd round
        if f < 52:
            u = smooth(ramp(f, 6, 50)); p = (MH[0], lerp(-1.95, 0.0, u), MH[2] + 0.35 * smooth(ramp(f, 34, 52)))
            hl = snap3(f, [(0, (-0.45, 1.9, 0.4)), (14, (-0.5, 1.5, 0.45)), (30, (-0.55, 0.9 + 1.95 * (1 - u), 0.5))], 5)
            hr = snap3(f, [(0, (0.45, 1.95, 0.4)), (20, (0.5, 1.55, 0.45)), (36, (0.55, 0.95, 0.5))], 5)
            o.update(yaw=0, hands=(hl, hr), hunch=0.35 - 0.2 * u, head_tilt=snapv(f, [(0, -10), (20, 6), (40, 0)], 5), crouch=0.3 * (1 - u), tp=1 if f == 0 else 0)
            return p, o
        o.update(yaw=snapy(f, [(52, 0), (112, 20), (160, -15), (206, 25), (240, 0)], 6),
                 head_tilt=snapv(f, [(52, 0), (66, -6), (112, 18), (160, 22), (206, 26), (240, 8)], 5),
                 head_turn=snapv(f, [(52, 0), (66, 28), (90, -24), (112, 0), (160, -14), (206, 20), (240, 0)], 5))
        return J1, o
    if f < 846:            # watches Michael step out; stands his ground; "so does Jason" (rolls his neck)
        yt = yaw_to(J1, M1) if f < 494 else yaw_to(J1, M2)
        o.update(yaw=snapy(f, [(255, 0), (375, 0), (392, yt), (560, yaw_to(J1, M2)), (802, 90)], 6),
                 head_tilt=snapv(f, [(255, 6), (802, 14), (815, -12), (826, 18), (836, 4)], 4),
                 head_turn=snapv(f, [(255, 0), (802, -22), (815, 22), (830, 0)], 4))
        return J1, o
    if f < 1128:           # the slowest walk at Michael
        p = path(f, [(901, J1), (1098, JM)], lin)
        o.update(yaw=90, walk=1 if 901 <= f < 1097 else 0, head_tilt=snapv(f, [(846, 6), (1031, 12), (1065, 22), (1090, 8)], 5),
                 head_turn=snapv(f, [(846, 0), (1040, 30), (1065, 60), (1085, 0)], 5))
        return p, o
    if f < KNOCK - 12:     # knife in his chest; hatchet into Michael's shoulder; neither falls; an hour of it
        hr, md, hl, md2 = HANG[1], None, HANG[0], None
        mh_ = to_local(JM, 90, ml(MM_, -90, (-0.2, 1.62, 0.1)))     # Michael's left shoulder in Jason's space
        hitR = add(mh_, (0.05, 0.08, -0.32))
        h_, m_ = chop(f, HATCH, cock=(0.45, 2.15, -0.05), hit=hitR)
        if h_: hr, md = h_, m_
        if HATCH + 6 <= f < PULLJ: hr, md = hitR, (-0.2, -0.2, 1.0)                      # lets go of it: it stays in
        if PULLJ <= f < PULLJ + 10: hr = snap3(f, [(PULLJ, hitR), (PULLJ + 6, (0.45, 1.3, 0.4))], 3); md = None
        if PULLJ + 10 <= f: hr = snap3(f, [(PULLJ + 10, (0.45, 1.3, 0.4)), (PULLJ + 16, HANG[1])], 3)
        for c in XS_J:
            h_, m_ = chop(f, c, cock=(0.45, 2.15, -0.05), hit=hitR)
            if h_: hr, md = h_, m_
        kn = sum(spike(f, c, 1.0, 10) for c in [KN] + XS_M)
        o.update(yaw=90, hands=(hl, hr), mdirR=md, hat=0 if (HATCH + 6 <= f < PULLJ) else 1, hunch=0.16 + 0.1 * kn - 0.05 * strike(f, HATCH, 8, 6, 10),
                 lean=-0.04 * kn, head_tilt=snapv(f, [(1128, 8), (KN, 24), (KN + 14, 10), (1259, 4), (1310, 8), (1341, 14)], 4),
                 head_turn=snapv(f, [(1128, 0), (KN + 14, -10), (1259, 0)], 4), breathe=0.6)
        return JM, o
    if f < 1613:           # one huge backhand: Michael goes flat
        cock = (-0.2, 1.65, -0.2); thru = (0.55, 1.55, 0.6)
        if f < KNOCK - 5: hr = snap3(f, [(KNOCK - 12, HANG[1]), (KNOCK - 9, cock)], 3)
        elif f < KNOCK: hr = arcl(cock, thru, easein(ramp(f, KNOCK - 5, KNOCK)), 0.05, 0.4)
        elif f < KNOCK + 8: hr = thru
        else: hr = snap3(f, [(KNOCK + 8, thru), (KNOCK + 14, HANG[1])], 3)
        o.update(yaw=90, hands=(HANG[0], hr), hunch=0.16 + 0.15 * strike(f, KNOCK, 8, 6, 10), lean=0.08 * spike(f, KNOCK, 1.0, 12),
                 head_tilt=snapv(f, [(KNOCK - 12, 8), (KNOCK + 10, 26)], 4))
        return JM, o
    if f < 1743:           # turns away... (Michael sits up behind him)
        p = path(f, [(1618, JM), (1648, JT)], lin)
        o.update(yaw=snapy(f, [(1613, 90), (1620, -90)], 5), walk=1 if 1618 <= f < 1647 else 0,
                 head_tilt=snapv(f, [(1613, 18), (1650, 6), (1712, 2)], 5), head_turn=snapv(f, [(1613, 0), (1700, 0), (1718, 16)], 4))
        return p, o
    if f < GRAB - 14:      # "wait..." turns back; walks back; flattens him again; circles to his feet
        hr = HANG[1]
        cock = (0.4, 2.15, 0.1); dn_ = (0.15, 1.1, 0.75)
        if KNOCK2 - 9 <= f < KNOCK2 - 3: hr = snap3(f, [(KNOCK2 - 9, HANG[1]), (KNOCK2 - 6, cock)], 3)
        elif KNOCK2 - 3 <= f < KNOCK2: hr = LV(cock, dn_, easein(ramp(f, KNOCK2 - 3, KNOCK2)))
        elif KNOCK2 <= f < KNOCK2 + 8: hr = dn_
        elif KNOCK2 + 8 <= f < KNOCK2 + 16: hr = snap3(f, [(KNOCK2 + 8, dn_), (KNOCK2 + 12, HANG[1])], 3)
        pts = [(1790, JT), (1826, JM), (1870, JM), (1925, JF)]
        p = path(f, pts, lin); hd = heading(f, pts)
        yb = snapy(f, [(1743, -90), (1752, 90)], 5) if f < 1790 else (hd if (hd is not None and (1790 <= f < 1825 or 1870 <= f < 1924)) else 90)
        if f >= 1924: yb = -90
        o.update(yaw=yb, walk=1 if (1790 <= f < 1825 or 1870 <= f < 1924) else 0, hands=(HANG[0], hr), hunch=0.16 + 0.25 * strike(f, KNOCK2, 8, 6, 10),
                 head_tilt=snapv(f, [(1743, 4), (1790, 10), (KNOCK2, 30), (KNOCK2 + 14, 22), (1900, 26), (1925, 14)], 5),
                 head_turn=snapv(f, [(1743, 0), (1861, -20), (1900, 0)], 5))
        return p, o
    if f < CAMP0:          # grabs his ankle; drags him away down the street
        dn = smooth(ramp(f, GRAB - 10, GRAB))
        p = path(f, [(DRAG0, JF), (DRAG1, JD)], lin)
        hl = LV(HANG[0], DRAG_H, dn)
        o.update(yaw=-90, walk=1 if DRAG0 <= f < DRAG1 else 0, hands=(hl, HANG[1]), hat2=0, crouch=0.35 * dn * (1 - smooth(ramp(f, GRAB + 6, GRAB + 20))),
                 hunch=0.16 + 0.35 * dn * (1 - smooth(ramp(f, GRAB + 6, GRAB + 20))) + 0.08, head_tilt=snapv(f, [(GRAB - 14, 20), (GRAB + 20, 6), (2060, 2)], 5),
                 head_turn=snapv(f, [(GRAB - 14, 0), (2030, -25), (2050, 0)], 5))
        return p, o
    if f < UND0:           # Crystal Lake: drags him to the shore; walks straight into the water
        pts = [(CAMP0, C0), (SHORE, CSH), (SUB, CW)]
        p = path(f, pts, lin); yw = yaw_to(C0, CSH) if f < SHORE else yaw_to(CSH, CW)
        o.update(yaw=yw, walk=1, hands=(DRAG_H, HANG[1]), hat2=0, hunch=0.24, head_tilt=snapv(f, [(CAMP0, 4), (SHORE, 12)], 5))
        return p, o
    if f < MASK1:          # the lake bed: drags him to the rock; chains him; walks away
        if f < UROCK:
            z_ = lerp(U0[2], U1[2], (f - UND0) / float(UROCK - UND0)); p = (U0[0], ugy(z_), z_)
            o.update(yaw=180, walk=1, hands=(DRAG_H, HANG[1]), hat2=0, hunch=0.24, head_tilt=snapv(f, [(UND0, 6), (2362, 0), (2400, 10)], 5),
                     head_turn=snapv(f, [(UND0, 0), (2340, 26), (2370, 0)], 5))
            return p, o
        mp = add(path(UROCK - 1, [(UND0, U0), (UROCK, U1)], lin), fwd(180), -0.62); ank = (mp[0], 0.2, mp[2])   # where Michael's feet end up (no michael() call: avoids recursion)
        if f < ULEAVE:
            pts = [(UROCK + 6, U1), (CHAIN0, (0.55, 0.0, 0.5)), (CHAIN1 - 6, (0.6, 0.0, 1.25))]
            p = path(f, pts, lin); hd = heading(f, pts)
            hl = snap3(f, [(UROCK, DRAG_H), (UROCK + 6, HANG[0]), (CHAIN0 - 6, (-0.3, 1.05, 0.45)), (CHAIN1 - 4, (-0.25, 0.55, 0.5)), (CHAIN1 + 4, HANG[0])], 4)
            yw = snapy(f, [(UROCK, 180), (UROCK + 8, yaw_to(U1, RING)), (CHAIN0 + 2, yaw_to((0.55, 0, 0.5), ank)), (CHAIN1 - 4, yaw_to((0.6, 0, 1.25), ank))], 4)
            o.update(yaw=yw, walk=1 if (UROCK + 6 <= f < CHAIN0 or CHAIN0 + 4 <= f < CHAIN1 - 6) else 0, hands=(hl, HANG[1]), hat2=1 if f >= UROCK + 6 else 0,
                     hunch=0.16 + 0.3 * smooth(ramp(f, CHAIN1 - 14, CHAIN1 - 6)) * (1 - smooth(ramp(f, CHAIN1 + 2, CHAIN1 + 10))),
                     crouch=0.3 * smooth(ramp(f, CHAIN1 - 14, CHAIN1 - 6)) * (1 - smooth(ramp(f, CHAIN1 + 2, CHAIN1 + 10))), head_tilt=snapv(f, [(UROCK, 10), (CHAIN0, 24), (CHAIN1 + 6, 6)], 4))
            return p, o
        pts = [(ULEAVE, (0.6, 0.0, 1.25)), (MASK1 - 1, UEND)]
        p = path(f, pts, lin); hd = heading(f, pts)
        o.update(yaw=hd or -60, walk=1, head_turn=snapv(f, [(ULEAVE, 0), (2515, 40), (2530, 0)], 5), head_tilt=6)
        return (p[0], ugy(p[2]), p[2]), o
    if f < WIN0:
        return (CX0[0], -2.6, CX0[2]), dict(o, yaw=0, show=0)
    if f < LOOK:           # walks up out of the lake; WINNER
        p = path(f, [(WIN0, CX0), (2672, CX1)], lin)
        o.update(yaw=snapy(f, [(WIN0, 0)], 4), walk=1 if f < 2671 else 0, head_tilt=snapv(f, [(WIN0, 10), (2672, 0)], 5), head_turn=snapv(f, [(2672, 0), (2690, 18)], 5))
        return p, o
    if f < LEAVE:          # turns: looks back at the lake (the mask floating out there)
        o.update(yaw=snapy(f, [(LOOK, 0), (LOOK + 10, yaw_to(CX1, MSK))], 6), head_tilt=snapv(f, [(LOOK, 4), (LOOK + 14, 10), (2760, 6)], 5))
        return CX1, o
    pts = [(LEAVE + 8, CX1), (TOTAL - 1, (0.9, 0.0, 0.4))]
    p = path(f, pts, lin)
    o.update(yaw=snapy(f, [(LEAVE, yaw_to(CX1, MSK)), (LEAVE + 8, 3)], 5), walk=1 if f >= LEAVE + 8 else 0, head_turn=snapv(f, [(LEAVE, 0), (2840, -30), (2870, 0)], 6))
    return p, o

# ---- Michael ----
MREST = ((-0.32, 0.9, 0.14), (0.36, 0.98, 0.24))
MKN = (0.36, 1.12, 0.36)          # knife held ready (blade up)
@functools.lru_cache(maxsize=None)
def michael(f):
    o = {'hunch': 0.06, 'knife': 1, 'hands': MREST, 'mdirR': (0.0, 1.0, 0.25)}
    o['shots'] = sum(1 for c in SHOTS6 if f >= c)
    o['soot'] = 1 if f >= FIRE0 + 30 else 0
    if f < 375: return (M0[0], -30, M0[2]), dict(o, yaw=0)
    if f < 494:            # steps out from behind the tree; stands on the sidewalk; raises the knife
        p = path(f, [(375, M0), (410, M1)], lin)
        hr = snap3(f, [(375, MREST[1]), (462, (0.34, 1.35, 0.3))], 5)
        o.update(yaw=snapy(f, [(375, yaw_to(M0, M1)), (412, yaw_to(M1, J1))], 6), walk=1 if 375 <= f < 409 else 0, hands=(MREST[0], hr), mdirR=(0.0, 1.0, 0.15),
                 head_tilt=snapv(f, [(375, 0), (426, -4), (440, 8)], 5))
        return p, o
    if f < 624:            # never runs (walks into the road), never talks (the head tilt), never dies
        p = path(f, [(494, M1), (568, M2)], lin)
        o.update(yaw=snapy(f, [(494, yaw_to(M1, M2)), (570, yaw_to(M2, J1))], 6), walk=1 if 494 <= f < 567 else 0, hands=(MREST[0], MKN),
                 head_tilt=snapv(f, [(494, 0), (540, 6), (571, 2)], 5), head_turn=snapv(f, [(494, 0), (540, 28), (571, 0)], 5))
        return p, o
    yj = yaw_to(M2, J1)
    if f < 846:            # shot six times (jolts); set on fire; goes down; sits up; stands
        jolt = sum(spike(f, c, 1.0, 6) for c in SHOTS6)
        if f < FALL1:
            o.update(yaw=yj, hands=(MREST[0], MKN), hunch=0.06 - 0.12 * jolt, lean=-0.06 * jolt, head_tilt=-10 * jolt, fire=smooth(ramp(f, FIRE0, FIRE0 + 6)))
            return M2, o
        fl = smooth(ramp(f, FALL1, FALL1 + 12)); su = smooth(ramp(f, SIT1, SIT1 + 10)); stn = smooth(ramp(f, STAND1, STAND1 + 16))
        o.update(yaw=yj, pitch=-86 * fl * (1 - stn), hunch=0.06 + 1.45 * su * (1 - stn), fire=1 - smooth(ramp(f, 740, 760)),
                 hands=(LV((-0.32, 0.9, 0.14), (-0.3, 0.6, 0.62), su * (1 - stn)), LV(MKN, (0.3, 0.65, 0.65), su * (1 - stn))), head_tilt=-6 * (1 - su) + 6 * su)
        return (M2[0], 0.1 * fl * (1 - stn), M2[2]), o
    if f < 1128:           # the slowest walk at Jason (a tricycle overtakes him)
        p = path(f, [(847, M2), (1098, MM_)], lin)
        o.update(yaw=-90, walk=1 if 847 <= f < 1097 else 0, hands=(MREST[0], MKN), head_tilt=snapv(f, [(846, 4), (1040, 10), (1060, 18), (1085, 4)], 5),
                 head_turn=snapv(f, [(846, 0), (1045, -50), (1080, 0)], 5))
        return p, o
    if f < KNOCK:          # the knife into Jason's chest; takes a hatchet in the shoulder; neither falls; stab, stab, stab
        tgt = to_local(MM_, -90, jl(JM, 90, (0.12, 1.4, 0.22)), BSC['mm'])
        back_ = (0.34, 1.05, -0.1); hit_ = add(tgt, (0.0, 0.0, -0.1)); hr, md = MKN, (0.0, 1.0, 0.25)
        for c in [KN] + XS_M:
            if c - 9 <= f < c - 3: hr = snap3(f, [(c - 9, MKN), (c - 6, back_)], 3); md = (0.0, 0.2, 1.0)
            elif c - 3 <= f < c: hr = LV(back_, hit_, easein(ramp(f, c - 3, c))); md = (0.0, 0.1, 1.0)
            elif c <= f < c + (14 if c == KN else 7): hr = hit_; md = (0.0, 0.1, 1.0)
            elif c + (14 if c == KN else 7) <= f < c + (22 if c == KN else 14): hr = snap3(f, [(c + (14 if c == KN else 7), hit_), (c + (18 if c == KN else 10), MKN)], 3)
        hk = sum(spike(f, c, 1.0, 10) for c in [HATCH] + XS_J)
        o.update(yaw=-90, hands=(MREST[0], hr), mdirR=md, kblood=1 if f >= KN else 0, hstuck=1 if HATCH <= f < PULLJ else 0, hwound=1 if f >= PULLJ else 0,
                 hunch=0.06 + 0.12 * hk + 0.1 * max(0.0, strike(f, KN, 8, 10, 8)), lean=-0.05 * hk + 0.08 * max(0.0, strike(f, KN, 8, 10, 8)),
                 head_tilt=snapv(f, [(1128, 4), (HATCH, -8), (HATCH + 12, 16), (1259, 10), (1310, 22), (1341, 6), (1374, 12)], 4),
                 head_roll=snapv(f, [(1128, 0), (1259, 18), (1300, 0)], 4))
        return MM_, o
    if f < MSTAND + 20:    # knocked flat; lies there; SITS STRAIGHT UP; gets to his feet
        fl = smooth(ramp(f, KNOCK, KNOCK + 14)); su = easeout(ramp(f, SITUP, SITUP + 6)); stn = smooth(ramp(f, MSTAND, MSTAND + 20))
        o.update(yaw=-90, pitch=-87 * fl * (1 - stn), hunch=0.06 + 1.5 * su * (1 - stn), kblood=1, hwound=1,
                 hands=(LV((-0.45, 0.95, 0.1), (-0.3, 0.62, 0.66), su * (1 - stn)), LV(MKN, (0.3, 0.66, 0.68), su * (1 - stn))),
                 head_tilt=snapv(f, [(KNOCK, -20), (KNOCK + 14, 0), (SITUP + 8, 0), (SITUP + 26, 16)], 4), head_roll=snapv(f, [(SITUP + 8, 0), (SITUP + 30, 20), (MSTAND, 0)], 5))
        return (MM_[0], 0.11 * fl * (1 - stn), MM_[2]), o
    if f < GRAB - 14:      # stands... flattened again; tries to sit up
        fl = smooth(ramp(f, KNOCK2, KNOCK2 + 12)); su = smooth(ramp(f, 1880, 1892)) * (1 - smooth(ramp(f, 1904, 1914)))
        o.update(yaw=-90, pitch=-87 * fl, hunch=0.06 + 0.6 * su, kblood=1, hwound=1, hands=(MREST[0], MKN),
                 head_tilt=snapv(f, [(1802, 8), (1820, 14), (KNOCK2, -16), (KNOCK2 + 14, 0)], 4))
        return (MM_[0], 0.11 * fl, MM_[2]), o
    lie = dict(o, pitch=-87, hunch=0.06, kblood=1, hwound=1, hands=((-0.48, 1.05, 0.05), (0.48, 1.05, 0.05)), knife=1, mdirR=(0.0, 1.0, 0.0))
    def held(g):           # feet pinned in Jason's left fist; body slopes back so the head trails on the ground
        jp, jo = jason(g); hp = jl(jp, jo['yaw'], DRAG_H)
        return (hp[0], hp[1] - 0.06, hp[2]), jo['yaw']
    if f < CAMP0:          # dragged by the ankles behind Jason
        k_ = smooth(ramp(f, GRAB - 6, GRAB + 1))
        hp, yw = held(max(f, GRAB))
        p = LV((MM_[0], 0.13, MM_[2]), hp, k_)
        return p, dict(lie, yaw=-90, pitch=lerp(-87, -108, k_), head_turn=snapv(f, [(GRAB, 0), (2040, 30), (2080, -20)], 6))
    if f < UND0:
        hp, yw = held(f)
        return hp, dict(lie, yaw=yw, pitch=-108)
    if f < MASK1:
        if f < UROCK + 6:
            hp, yw = held(min(f, UROCK))
            return hp, dict(lie, yaw=180, pitch=-108, head_turn=snapv(f, [(UND0, 0), (2300, 20), (2360, -10)], 6))
        fp = add(path(UROCK - 1, [(UND0, U0), (UROCK, U1)], lin), fwd(180), -0.62)
        hp, yw = held(UROCK); dr = smooth(ramp(f, UROCK + 6, UROCK + 12))           # he lets go: the legs drop to the lake bed
        lp = (fp[0], ugy(fp[2]) + 0.1, fp[2]); p = LV(hp, lp, dr)
        st = 0.0
        if f >= ULEAVE: st = 0.35 * max(0.0, math.sin((f - ULEAVE) * 0.25))       # tries to sit up; the chain holds
        return p, dict(lie, yaw=180, pitch=lerp(-108, -87, dr), hunch=0.06 + st, head_tilt=snapv(f, [(UROCK, 0), (ULEAVE, 10)], 6))
    return (0, -40, 0), dict(o, show=0)

# ---- the kids ----
KHANG = ((-0.24, 0.62, 0.14), (0.24, 0.7, 0.12))
KCROWD = {'kg': (-4.5, 0.0, 2.5), 'kp': (-2.75, 0.0, 2.45), 'kw': (-4.75, 0.0, 0.55), 'ks': (-2.55, 0.0, 0.65)}
KFROM = {'kg': (-5.5, 0.0, -2.2), 'kp': (-1.6, 0.0, -2.2), 'kw': (-6.2, 0.0, -2.2), 'ks': (-1.2, 0.0, -2.4)}
KAWAY = {'kg': (-11.0, 0.0, -2.2), 'kp': (-9.5, 0.0, 6.8), 'kw': (-12.0, 0.0, 6.6), 'ks': (-10.5, 0.0, -2.4)}
KPASS = {'kg': [(1450, (5.0, 0.0, 3.4)), (1528, (-5.0, 0.0, 3.2))], 'kp': [(1452, (5.6, 0.0, 2.9)), (1528, (-4.2, 0.0, 2.8))],
         'kw': [(1450, (-5.0, 0.0, -0.2)), (1528, (5.0, 0.0, -0.1))], 'ks': [(1455, (-5.6, 0.0, 0.3)), (1528, (4.4, 0.0, 0.25))]}
KFACE = {'kg': 'calm', 'kp': 'grin', 'kw': 'calm', 'ks': 'grin'}
@functools.lru_cache(maxsize=None)
def kid(f, who):
    o = {'hands': KHANG, 'face': KFACE.get(who, 'calm'), 'hunch': 0.05}
    if who == 'kh':        # the tricycle: rides past them both
        if not (TRK[0] <= f < TRK[1]): return None
        u = (f - TRK[0]) / float(TRK[1] - TRK[0]); x = lerp(-6.5, 6.5, u); tp = (x, 0.0, 0.35)
        sp = (x - 0.02, 0.1, 0.35)
        o.update(yaw=90, sit=1.0, hands=((-0.3, 0.9, 0.42), (0.3, 0.9, 0.42)), face='grin', head_turn=snapv(f, [(TRK[0], 0), (1052, -40), (1070, 30), (1085, 0)], 4),
                 trike={'pos': [SX['street'] + tp[0], tp[1], tp[2]], 'yaw': 90, 'dist': 13.0 * u}, tp=1 if f == TRK[0] else 0)
        return sp, o
    if f < 112: return None
    if f < 300:            # gather round "the costume"; the pumpkin kid's thumbs-up; drift away
        if f < 255:
            p = path(f, [(112, KFROM[who]), (158, KCROWD[who])], lin)
            yw = yaw_to(KCROWD[who], J1) if f >= 158 else yaw_to(KFROM[who], KCROWD[who])
            hands = KHANG
            if who == 'kp' and 206 <= f < 250: hands = (KHANG[0], snap3(f, [(206, KHANG[1]), (210, (0.22, 1.18, 0.3))], 3))
            if who == 'kw' and 160 <= f < 205: hands = (KHANG[0], snap3(f, [(160, KHANG[1]), (165, (0.2, 1.0, 0.35)), (195, KHANG[1])], 3))
            o.update(yaw=yw, walk=1 if 112 <= f < 157 else 0, hands=hands, head_tilt=snapv(f, [(112, 0), (158, -24), (206, -28)], 5),
                     head_turn=snapv(f, [(158, 0), (180 + 7 * KIDS.index(who), 14 if who in ('kp', 'ks') else -14), (230, 0)], 5))
            if who == 'kp' and f >= 206: o['face'] = 'grin'
            return p, o
        p = path(f, [(255, KCROWD[who]), (300, KAWAY[who])], lin)
        o.update(yaw=yaw_to(KCROWD[who], KAWAY[who]), walk=1, head_turn=-30 if who in ('kp', 'kw') else 30)
        return p, o
    if 1450 <= f < 1529:   # trick-or-treaters stroll right around the fight
        pts = KPASS[who]; p = path(f, pts, lin); yw = yaw_to(pts[0][1], pts[1][1])
        o.update(yaw=yw, walk=1 if f >= pts[0][0] else 0, head_turn=snapv(f, [(1450, 0), (1470 + 5 * KIDS.index(who), 50 if pts[0][1][2] > 2 else -50), (1500, 0)], 5))
        return p, o
    return None

_RAW = {}
def raw_actors(f):
    if f not in _RAW:
        out = []; st = where(f); ox = SX[st]
        r = jason(f)
        if r and not r[1].get('show', 1) == 0: out.append(A('jason', r[1], r[0], 0.65, ox))
        r = michael(f)
        if r and r[1].get('show', 1) and r[0][1] > -20: out.append(A('mm', r[1], r[0], 0.65, ox))
        if st == 'street':
            for w in KIDS:
                r = kid(f, w)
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
NOSM = {'mm': [(FALL1 - 2, STAND1 + 18), (KNOCK - 2, MSTAND + 22), (KNOCK2 - 2, KNOCK2 + 14), (GRAB - 6, CAMP0 + 4), (CAMP0 - 2, CAMP0 + 4), (UND0 - 2, UND0 + 4)], 'jason': [(0, 60), (CAMP0 - 2, CAMP0 + 4), (UND0 - 2, UND0 + 4), (WIN0 - 2, WIN0 + 4)], 'kh': [(TRK[0], TRK[0] + 3)]}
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

# strikes snap pose-to-pose: no 10-frame hand in-between, so the blade actually lands on the frame it is meant to
NOIB = {'mm': [(c - 10, c + 24) for c in [KN] + XS_M], 'jason': [(c - 11, c + 15) for c in [HATCH] + XS_J] + [(PULLJ - 1, PULLJ + 18), (KNOCK - 13, KNOCK + 16), (KNOCK2 - 10, KNOCK2 + 18)]}
def actors(f, sid):
    out = []
    for a in raw_actors(f):
        a = smooth_jumps(a, f)
        if any(a0 <= f < a1 for a0, a1 in NOIB.get(a['who'], [])): out.append(a); continue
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


# ---------- FX / cards ----------
def mask_at(f):
    """Michael's mask on its own: rises out of the dark on the lake bed, then bobs on the surface of Crystal Lake."""
    if MASK0 <= f < MASK1:
        u = (f - MASK0) / float(MASK1 - MASK0)
        return 'under', {'pos': [SX['under'] + 0.5 + 0.15 * math.sin(u * 5), 0.9 + 4.2 * easein(u) + 0.6 * u, 0.6], 'rot': [-70 + 40 * math.sin(u * 4), 20 * u, 15 * math.sin(u * 6)]}
    if f >= MASK1:
        b = 0.02 * math.sin(f * 0.15) + (0.18 * (1 - smooth(ramp(f, MASK1, MASK1 + 14))) if f < MASK1 + 14 else 0.0)
        return 'camp', {'pos': [SX['camp'] + MSK[0], MSK[1] + b, MSK[2]], 'rot': [-84 + 3 * math.sin(f * 0.11), 30, 4 * math.sin(f * 0.13)]}
    return None, None
def fx_points(f):
    PROPT.clear(); st = where(f)
    PROPT['mh'] = (MH[0], 0.4, MH[2])
    jp, jo = jason(f); mp, mo = michael(f)
    PROPT['jchest'] = jl(JM, 90, (0.12, 1.4, 0.22)); PROPT['mshoulder'] = ml(MM_, -90, (-0.2, 1.6, 0.05))
    PROPT['knife'] = ml(mp, mo.get('yaw', 0), add(mo['hands'][1], (0.0, 0.12, 0.08)))
    PROPT['water'] = (CSH[0] - 0.2, 0.4, CSH[2] - 2.2)
    PROPT['rock'] = (HD_ROCK[0], 0.9, HD_ROCK[2] + 0.4)
    w_, m_ = mask_at(f)
    PROPT['mask'] = (m_['pos'][0] - SX[w_], m_['pos'][1], m_['pos'][2]) if m_ else (MSK[0], 0.2, MSK[2])
HD_ROCK = (0.0, 0.0, -1.2)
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
    o['manhole'] = smooth(ramp(f, 2, 14))
    w_, m_ = mask_at(f)
    if m_ and w_ == st: o['maskp'] = m_
    if st == 'under':
        mp, mo = michael(f); jp, jo = jason(f)
        bb = [[ox + jp[0], jp[1] + 1.9, jp[2], 0.6]]
        if f < MASK0: bb.append([ox + mp[0], mp[1] + 0.3, mp[2] + 1.5 * (1 if mo.get('yaw', 180) == 180 else 0), 1.4 if f >= ULEAVE else 0.8])
        o['bubbles'] = bb
        if f >= CHAIN0:
            ank = (mp[0], 0.18, mp[2])
            if f < CHAIN1:
                hand = jl(jp, jo['yaw'], add(jo['hands'][0], (0, -0.05, 0)))
                n = int(40 * smooth(ramp(f, CHAIN0, CHAIN1)))
                o['chain'] = {'a': W(RING), 'b': W(hand), 'n': max(2, n)}
            elif f < MASK1: o['chain'] = {'a': W(RING), 'b': W(ank), 'n': 40}
    if st == 'camp':
        o['splash'] = {'pos': W((CSH[0] - 0.15, -0.05, CSH[2] - 1.6)), 't': 9.0, 'w': 0.45}   # kept parked/hidden: the big set splash fills the frame here
        if SPLASH <= f < SPLASH + 40: o['ripw'] = W((CSH[0] - 0.15, -0.06, CSH[2] - 1.6))
        if f >= MASK1: o['ripw'] = W((MSK[0], -0.06, MSK[2]))
        if WIN0 <= f < 2672: o['ripw'] = W((lerp(CX0[0], CX1[0], (f - WIN0) / 54.0), -0.06, lerp(CX0[2], CX1[2], (f - WIN0) / 54.0)))
        if SPLASH + 40 <= f < UND0: o['ripw'] = W((2.3, -0.06, -7.6))
    # blood
    ev = None
    jc = jl(JM, 90, (0.12, 1.4, 0.22)); msh = ml(MM_, -90, (-0.2, 1.62, 0.05))
    evs = [(KN, jc, (-0.8, 0.4, 0.0), 2.0, 16), (HATCH, msh, (0.8, 0.6, -0.2), 2.4, 18)] + [(c, jc, (-0.8, 0.4, 0.0), 1.6, 12) for c in XS_M] + [(c, msh, (0.8, 0.5, 0.0), 1.8, 12) for c in XS_J]
    evs += [(c, ml(M2, yaw_to(M2, J1), (0.0, 1.35 - 0.05 * i, 0.15)), (0.0, 0.3, -0.6), 1.2, 10) for i, c in enumerate(SHOTS6)]
    for c, pos, out, spd, ln in evs:
        if st == 'street' and c <= f < c + ln: ev = {'pos': W(pos), 't': (f - c) / 30.0, 'seed': c % 7, 'spd': spd, 'out': out}
    if ev: o['blood'] = ev
    pools = []
    if st == 'street' and KN + 20 <= f < CAMP0: pools.append([ox + JM[0] + 0.25, 0.0, JM[2], 0.08 + 0.3 * smooth(ramp(f, KN + 20, 1500))])
    if st == 'street' and HATCH + 20 <= f < CAMP0: pools.append([ox + MM_[0] - 0.1, 0.0, MM_[2] + 0.2, 0.08 + 0.3 * smooth(ramp(f, HATCH + 20, 1500))])
    o['pool'] = pools[:3]
    ja = at('jason'); ma = at('mm')
    # cards
    tag('tag_hween', 70, 110, 0, 0.32, 0.92, 1.6, roll=-3)
    tag('tag_cool', 208, 252, 0, 0.3, 0.9, 1.6, roll=3)
    tag('tag_haddon', 258, 305, 0, 0.32, 0.92, 1.6, roll=-3)
    tag('name_jason', 308, 350, 0, -0.3, 0.86, 1.6, roll=3)
    tag('tag_vs', 351, 374, 0.0, 0.3, 0.42, 1.0, roll=-6)
    tag('name_michael', 377, 425, 0, -0.3, 0.9, 1.6, roll=-3)
    tag('tag_norun', 496, 530, 0, 0.32, 0.8, 1.6, roll=3)
    tag('tag_notalk', 532, 570, 0, 0.32, 0.8, 1.6, roll=-3)
    tag('tag_nodie', 573, 623, 0, -0.3, 0.8, 1.6, roll=3)
    tag('tag_shot6', 662, 711, 0, 0.32, 0.86, 1.6, roll=-3)
    tag('tag_fire', 714, 749, 0, 0.32, 0.8, 1.6, roll=3)
    tag('tag_slow', 962, 1030, 0, 0.32, 0.92, 1.6, roll=-3)
    tag('tag_nofall', 1262, 1309, 0, 0.32, 0.86, 1.6, roll=3)
    tag('tag_10min', 1311, 1340, 0, 0.32, 0.7, 1.6, roll=-4)
    tag('tag_1hr', 1342, 1373, 0, 0.32, 0.5, 1.0, roll=4)
    tag('tag_cantdie2', 1765, 1829, 0, 0.32, 0.7, 1.6, roll=-3)
    tag('tag_800', 2046, 2106, 0, 0.32, 0.78, 1.6, roll=3)
    tag('tag_crystal', 2078, 2138, 0, -0.3, 0.86, 1.6, roll=-3)
    tag('tag_walks', 2112, 2160, 0, 0.32, 0.7, 1.6, roll=3)
    tag('tag_noair', 2250, 2291, 0, 0.32, 0.86, 1.6, roll=-3)
    tag('tag_40yr', 2366, 2434, 0, 0.32, 0.92, 1.6, roll=3)
    tag('winner', 2622, 2676, 0, 0.3, 0.7, 1.0)
    tag('tag_lake', 2728, 2789, 0, 0.32, 0.86, 1.6, roll=-3)
    tag('tag_beat', 2808, 2870, 0, 0.32, 0.9, 1.6, roll=3)
    tag('tag_comment', 2871, 2907, 0, 0.3, 0.85, 1.6, roll=-3)
    for i, c in enumerate(SHOTS6): burst(c, 'fx_bang', W(ml(M2, yaw_to(M2, J1), (0.25 * math.sin(i * 2.3), 1.45 - 0.08 * i, 0.3))), 0.4, 0.3, 8)
    burst(FIRE0 + 2, 'fx_fwoosh', W(ml(M2, yaw_to(M2, J1), (0.0, 1.5, 0.3))), 0.6, 0.3, 14)
    burst(1048, 'fx_ding', W((lerp(-6.5, 6.5, (1048 - TRK[0]) / float(TRK[1] - TRK[0])), 1.1, 0.35)), 0.45, 0.3, 14)
    burst(KN, 'fx_stab', W(add(jc, (0.0, 0.1, 0.1))), 0.5, 0.3, 12)
    burst(HATCH, 'fx_thunk', W(add(msh, (0.0, 0.15, 0.1))), 0.55, 0.3, 12)
    for c in XS_M: burst(c, 'fx_shnk', W(add(jc, (0.0, 0.15, 0.1))), 0.42, 0.3, 9)
    for c in XS_J: burst(c, 'fx_hack', W(add(msh, (0.0, 0.15, 0.1))), 0.42, 0.3, 9)
    burst(KNOCK, 'fx_punch', W(ml(MM_, -90, (0.0, 1.75, 0.15))), 0.65, 0.3, 14)
    burst(SITUP + 2, 'fx_creak', ma and [ma[0], ma[1] + 0.3, ma[2]], 0.45, 0.3, 14)
    burst(KNOCK2, 'fx_wham', W(ml(MM_, -90, (0.0, 1.6, 0.15))), 0.6, 0.3, 14)
    burst(GRAB, 'fx_grab', W(add(MM_, (0.0, 0.5, 0.0))), 0.45, 0.3, 12)
    burst(SPLASH, 'fx_splash', W((CSH[0], 0.8, CSH[2] - 1.6)), 0.7, 0.3, 16)
    burst(CLANK, 'fx_clank', W(RING), 0.5, 0.3, 12)
    burst(2513, 'fx_bloop', ma and [ma[0], ma[1] + 0.6, ma[2]], 0.4, 0.3, 16)
    if cards: o['cards'] = cards
    return o

def _segd(p1, q1, p2, q2):
    d1 = [q1[i] - p1[i] for i in range(3)]; d2 = [q2[i] - p2[i] for i in range(3)]; r = [p1[i] - p2[i] for i in range(3)]
    a = sum(x * x for x in d1); e = sum(x * x for x in d2); f_ = sum(d2[i] * r[i] for i in range(3)); c = sum(d1[i] * r[i] for i in range(3)); b = sum(d1[i] * d2[i] for i in range(3))
    den = a * e - b * b; s_ = clamp((b * f_ - c * e) / den) if den > 1e-9 else 0.0; t_ = (b * s_ + f_) / e if e > 1e-9 else 0.0
    if t_ < 0: t_ = 0.0; s_ = clamp(-c / a) if a > 1e-9 else 0.0
    elif t_ > 1: t_ = 1.0; s_ = clamp((b - c) / a) if a > 1e-9 else 0.0
    return math.dist([p1[i] + d1[i] * s_ for i in range(3)], [p2[i] + d2[i] * t_ for i in range(3)])
NO_SOLVE = {'s01', 's08', 's13', 's14', 's25', 's27', 's29', 's30', 's33', 's36', 's39', 's46', 's50', 's51', 's53', 's54', 's55', 's57', 's59', 's60', 's61', 's62', 's64', 's65', 's67'}
RIG_W = ('jason', 'mm')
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
