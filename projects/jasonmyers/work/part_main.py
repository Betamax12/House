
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
U0 = (0.3, 0.0, 7.0); U1 = (0.3, 0.0, 0.9); UEND = (-4.6, 0.0, 2.6)     # lake bed: drag path, the rock, walking away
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
  's05': [K(160, ('jason', 1.6), 200, -10, 2.6, 44, 0, 'easeout'), K(205, ('jason', 1.7), 165, -14, 2.3, 42)],
  's06': [K(206, ('kp', 0.85), 160, 6, 1.5, 40, 0, 'easeout'), K(231, ('kp', 0.85), 195, 4, 1.3, 38)],
  's07': [K(232, ('jason', 1.85), 20, -4, 1.4, 38, 0, 'easeout'), K(254, ('jason', 1.85), 350, -6, 1.25, 36)],
  's08': [K(255, (0.0, 1.4, -1.0), 15, 26, 11.0, 50, 0, 'easeout'), K(306, (0.0, 1.6, -1.5), 345, 18, 9.5, 50)],
  's09': [K(307, ('jason', 1.85), 340, 2, 1.6, 40, 0, 'easeout'), K(350, ('jason', 1.85), 15, 0, 1.4, 38)],
  's10': [K(351, ['jason', 'mm'], 0, 12, 7.0, 48, 0, 'easeout'), K(374, ['jason', 'mm'], 10, 10, 7.4, 48)],
  's11': [K(375, ('mm', 1.4), 140, 4, 3.0, 44, 0, 'easeout'), K(425, ('mm', 1.6), 175, 2, 2.4, 42)],
  's12': [K(426, ('mm', 1.8), 165, 0, 1.35, 38, 0, 'easeout'), K(459, ('mm', 1.8), 190, -2, 1.2, 36)],
  's13': [K(460, 'knife', 210, 4, 0.9, 40, 0, 'easeout'), K(493, 'knife', 175, 2, 0.75, 38)],
  's14': [K(494, ('mm', 0.35), 230, 6, 1.8, 44, 0, 'easeout'), K(530, ('mm', 0.45), 260, 4, 2.0, 44)],
  's15': [K(531, ('mm', 1.8), 300, 0, 1.4, 38, 0, 'easeout'), K(570, ('mm', 1.8), 330, -2, 1.25, 36)],
  's16': [K(571, ('mm', 1.5), 10, -16, 2.6, 46, 0, 'easeout'), K(623, ('mm', 1.6), 345, -20, 2.2, 44)],
  's17': [K(624, ('mm', 1.35), 300, 2, 2.0, 42, 0, 'easeout'), K(679, ('mm', 1.35), 330, 0, 1.7, 40)],
  's18': [K(680, ('mm', 1.2), 30, 6, 2.6, 44, 0, 'easeout'), K(711, ('mm', 1.3), 5, 4, 2.3, 42)],
  's19': [K(712, ('mm', 1.2), 330, 8, 3.0, 46, 0, 'easeout'), K(749, ('mm', 0.6), 300, 22, 3.2, 46)],
  's20': [K(750, ('mm', 0.7), 20, 18, 2.8, 44, 0, 'easeout'), K(801, ('mm', 1.4), 350, 8, 2.8, 44)],
  's21': [K(802, ('jason', 1.75), 20, 0, 1.6, 40, 0, 'easeout'), K(845, ('jason', 1.75), 350, -4, 1.4, 38)],
  's22': [K(846, ['mm', 'jason'], 120, 8, 4.0, 46, 0, 'easeout'), K(901, ['mm', 'jason'], 105, 6, 3.6, 46)],
  's23': [K(902, ['jason', 'mm'], 255, 8, 4.0, 46, 0, 'easeout'), K(958, ['jason', 'mm'], 240, 6, 3.6, 46)],
  's24': [K(959, ['jason', 'mm'], 0, 8, 6.5, 48, 0, 'easeout'), K(999, ['jason', 'mm'], 8, 6, 6.0, 48)],
  's25': [K(1000, ('jason', 0.4), 330, 4, 2.8, 46, 0, 'easeout'), K(1030, ('mm', 0.4), 30, 4, 3.0, 46)],
  's26': [K(1031, ['jason', 'mm'], 350, 10, 5.4, 48, 0, 'easeout'), K(1064, ['jason', 'mm'], 10, 8, 5.0, 48)],
  's27': [K(1065, ('kh', 0.9), 120, 4, 1.6, 42, 0, 'easeout'), K(1099, ['jason', 'mm'], 5, 6, 4.2, 46)],
  's28': [K(1100, ['jason', 'mm'], 0, 4, 3.2, 44, 0, 'easeout'), K(1127, ['jason', 'mm'], 10, 2, 2.8, 42)],
  's29': [K(1128, ['jason', 'mm'], 330, 6, 2.8, 42, 0, 'easeout'), K(1152, 'jchest', 320, 4, 1.6, 40), K(1192, ('jason', 1.6), 300, 2, 2.0, 42)],
  's30': [K(1193, ['jason', 'mm'], 30, 8, 2.8, 42, 0, 'easeout'), K(1222, 'mshoulder', 40, 8, 1.6, 40), K(1258, ('mm', 1.6), 60, 4, 2.0, 42)],
  's31': [K(1259, ['jason', 'mm'], 0, 4, 3.0, 44, 0, 'easeout'), K(1309, ['jason', 'mm'], 15, 10, 3.4, 46)],
  's32': [K(1310, ['jason', 'mm'], 200, 12, 4.0, 46, 0, 'easeout'), K(1340, ['jason', 'mm'], 175, 16, 4.6, 48)],
  's33': [K(1341, ['jason', 'mm'], 90, 30, 5.2, 48, 0, 'easeout'), K(1373, ['jason', 'mm'], 60, 40, 6.0, 50)],
  's34': [K(1374, ['jason', 'mm'], 340, 6, 3.2, 44, 0, 'easeout'), K(1409, ['jason', 'mm'], 0, 4, 2.9, 42)],
  's35': [K(1410, ('mm', 1.5), 300, 4, 2.2, 42, 0, 'easeout'), K(1449, ('jason', 1.5), 60, 4, 2.2, 42)],
  's36': [K(1450, ['jason', 'mm'], 20, 38, 6.5, 50, 0, 'easeout'), K(1489, ['jason', 'mm'], 350, 44, 6.8, 50)],
  's37': [K(1490, ['jason', 'mm'], 160, 6, 4.4, 46, 0, 'easeout'), K(1527, ['jason', 'mm'], 190, 8, 4.0, 46)],
  's38': [K(1528, ['jason', 'mm'], 340, 6, 3.0, 44, 0, 'easeout'), K(1567, ['jason', 'mm'], 10, 8, 3.2, 44), K(1589, ('mm', 0.4), 30, 24, 3.2, 46)],
  's39': [K(1590, ('mm', 0.3), 90, 70, 3.0, 46, 0, 'easeout'), K(1612, ('mm', 0.3), 60, 76, 2.8, 46)],
  's40': [K(1613, ('jason', 1.6), 280, 2, 2.4, 42, 0, 'easeout'), K(1653, ('jason', 1.6), 260, 0, 2.1, 40)],
  's41': [K(1654, ('jason', 1.4), 255, 4, 2.6, 42, 0, 'easeout'), K(1685, ['jason', 'mm'], 245, 8, 3.2, 44)],
  's42': [K(1686, ('mm', 0.8), 340, 6, 2.4, 44, 0, 'easeout'), K(1742, ('mm', 1.0), 10, 4, 2.0, 42)],
  's43': [K(1743, ['jason', 'mm'], 0, 10, 3.6, 46, 0, 'easeout'), K(1789, ['jason', 'mm'], 20, 8, 3.2, 46)],
  's44': [K(1790, ('mm', 1.6), 300, 2, 1.8, 40, 0, 'easeout'), K(1829, ('mm', 1.7), 330, 0, 1.5, 38)],
  's45': [K(1830, ['jason', 'mm'], 350, 8, 3.2, 44, 0, 'easeout'), K(1860, ['jason', 'mm'], 15, 14, 3.6, 46)],
  's46': [K(1861, ['jason', 'mm'], 60, 46, 4.4, 48, 0, 'easeout'), K(1899, ['jason', 'mm'], 30, 52, 4.8, 48)],
  's47': [K(1900, ('jason', 1.75), 300, -6, 1.6, 40, 0, 'easeout'), K(1935, ('jason', 1.75), 330, -8, 1.4, 38)],
  's48': [K(1936, ['jason', 'mm'], 340, 10, 3.4, 44, 0, 'easeout'), K(1985, ['jason', 'mm'], 20, 12, 3.2, 44), K(2011, ['jason', 'mm'], 35, 10, 3.6, 46)],
  's49': [K(2012, ('jason', 1.1), 300, 4, 3.0, 44, 0, 'easeout'), K(2059, ('jason', 1.1), 330, 6, 3.3, 46)],
  's50': [K(2060, ('jason', 1.0), 0, 24, 7.5, 50, 0, 'easeout'), K(2107, ('jason', 1.0), 330, 30, 9.0, 50)],
  's51': [K(2108, ['jason', 'mm'], 120, 14, 7.0, 50, 0, 'easeout'), K(2138, ['jason', 'mm'], 100, 12, 6.0, 50)],
  's52': [K(2139, ('jason', 1.3), 160, 4, 2.6, 44, 0, 'easeout'), K(2181, ('jason', 1.3), 200, 6, 2.8, 44)],
  's53': [K(2182, ('jason', 1.2), 40, 10, 5.5, 48, 0, 'easeout'), K(2214, ('jason', 0.8), 20, 8, 5.0, 48)],
  's54': [K(2215, 'water', 80, 6, 4.2, 46, 0, 'easeout'), K(2245, 'water', 60, 4, 3.8, 46)],
  's55': [K(2246, ('mm', 0.3), 40, 8, 2.2, 44, 0, 'easeout'), K(2291, ('mm', 0.3), 70, 10, 2.2, 44)],
  's56': [K(2292, ('jason', 1.3), 200, 6, 3.0, 46, 0, 'easeout'), K(2361, ('jason', 1.3), 165, 8, 3.2, 46)],
  's57': [K(2362, ['jason', 'mm'], 100, 18, 5.0, 48, 0, 'easeout'), K(2399, ['jason', 'mm'], 75, 14, 4.6, 48)],
  's58': [K(2400, ('jason', 1.4), 320, 4, 2.4, 44, 0, 'easeout'), K(2435, 'rock', 350, 12, 3.2, 46)],
  's59': [K(2436, ['mm', 'rock'], 60, 26, 3.6, 46, 0, 'easeout'), K(2488, ['mm', 'rock'], 40, 30, 3.2, 46)],
  's60': [K(2489, ['jason', 'mm'], 120, 10, 4.6, 48, 0, 'easeout'), K(2539, ['jason', 'mm'], 150, 14, 5.6, 50)],
  's61': [K(2540, 'mask', 30, -30, 2.4, 46, 0, 'easeout'), K(2571, 'mask', 10, -40, 2.6, 46)],
  's62': [K(2572, 'mask', 60, 14, 2.2, 44, 0, 'easeout'), K(2617, 'mask', 30, 10, 1.9, 42)],
  's63': [K(2618, ('jason', 1.5), 10, 8, 4.0, 46, 0, 'easeout'), K(2676, ('jason', 1.8), 345, 2, 2.8, 42)],
  's64': [K(2677, ['jason', 'mask'], 20, 14, 4.0, 46, 0, 'easeout'), K(2723, ['jason', 'mask'], 50, 12, 4.4, 48)],
  's65': [K(2724, ('jason', 1.6), 320, 6, 2.6, 42, 0, 'easeout'), K(2789, ['jason', 'mask'], 330, 18, 5.5, 50)],
  's66': [K(2790, ('jason', 1.5), 180, 6, 3.0, 44, 0, 'easeout'), K(2849, ('jason', 1.5), 205, 10, 3.6, 46)],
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
