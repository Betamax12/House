SX = {'shack': 1080}
RKS = 1.13            # the Rake rig scale (pinned in the burning shack, opening only)
TSC = 0.92            # Toby rig scale (TOBY_SC)
PH = [(round(p['s'] * 30), round(p['e'] * 30)) for p in json.load(open(os.path.join(H, 'work', 'phrases.json')))['phrases']]
def fs(i): return PH[i][0]
def fe(i): return PH[i][1]
# id, first, last, set, dissolve frames into the next shot, inside?
_SB = [0, 89, 135, 201, 242, 280, 346, 419, 456, 511, 546, 598, 682, 726, 794, 843, 898, 934, 985, 1032, 1066, 1114, 1208, 1266, 1322, 1421, 1476,
       1571, 1628, 1720, 1793, 1824, 1880, 1916, 2011, 2046, 2107, 2265, 2315, 2383, 2433, 2526, 2611, 2671]
TOTAL = 2708
SHOTS = []
for k, a_ in enumerate(_SB):
    b_ = (_SB[k + 1] - 1) if k + 1 < len(_SB) else TOTAL - 1
    SHOTS.append((f's{k + 1:02d}', a_, b_, 'shack', 0 if k + 1 == len(_SB) else 5, 1 if k == 1 else 0))
SID = {s[0]: s for s in SHOTS}
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]
def K(f, t, az, el, d, fov=44, roll=0.0, ease='smooth', dy=-0.08): return (f, t, az, el, d, fov, roll, ease, dy)
def yaw_to(a, b): return math.degrees(math.atan2(b[0] - a[0], b[2] - a[2]))
def ylerp(a, b, u): d = (b - a + 180) % 360 - 180; return a + d * u
def to_world(pos, yaw, loc, sc=1.0):
    w = math.radians(yaw); x, y, z = loc[0] * sc, loc[1] * sc, loc[2] * sc
    return (pos[0] + x * math.cos(w) + z * math.sin(w), pos[1] + y, pos[2] - x * math.sin(w) + z * math.cos(w))
def to_local(pos, yaw, p, sc=1.0):
    w = math.radians(yaw); dx, dy, dz = p[0] - pos[0], p[1] - pos[1], p[2] - pos[2]
    return ((dx * math.cos(w) - dz * math.sin(w)) / sc, dy / sc, (dx * math.sin(w) + dz * math.cos(w)) / sc)
def fwd(yaw): w = math.radians(yaw); return (math.sin(w), 0.0, math.cos(w))
def side(yaw): w = math.radians(yaw); return (math.cos(w), 0.0, -math.sin(w))   # the rig's local +x (its 'R' side)
def add(a, b, k=1.0): return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def unit(v): n = math.sqrt(sum(c * c for c in v)) or 1.0; return tuple(c / n for c in v)
# ---- marks (shack-local; the burning shack is at the origin, the trail runs +z into the woods) ----
JIN = (1.1, 0.0, 1.4)                       # inside, by the door
JW1 = (0.97, 0.0, 7.0)                      # stops on the trail to look at his empty hands
JF = (0.95, 0.0, 9.5)                       # where he stops and fights (faces +z)
TREE_HIDE = (2.35, 0.0, 15.0); TH = (2.62, 0.0, 15.55)   # Toby hides behind this pine
TO = (1.0, 0.0, 14.4)                       # Toby steps out onto the trail
TA = (0.95, 0.0, 10.3)                      # Toby's attack mark in front of Jason (faces -z)
TS = (1.6, 0.0, 9.55)                       # at Jason's side for the back chops (faces -x)
YSL = -70.0; TREE_SLAM = add(JF, fwd(YSL), 0.95)          # the pine he gets slammed into, beside the trail
TI = add(JF, fwd(YSL), 0.62)                # Toby's back against the trunk
TK = add(add(JF, fwd(YSL), 0.55), fwd(YSL + 90), 0.12)   # kneeling at the foot of the tree (the backbend)
BLIND = (-math.cos(math.radians(YSL)), 0.0, math.sin(math.radians(YSL)))   # Jason's blind side (-x) while he faces the tree
TT = add(JF, BLIND, 3.1)                    # where Toby throws from
YT = yaw_to(JF, TT)                         # Jason turns to face the throw
TA3 = add(JF, fwd(YT), 0.88)                # Toby's last attack mark
RPIN = (0.75, 0.15, 1.15); YPIN = 180.0     # the Rake, still pinned in the burning shack
def pin_pts():
    back = to_world(RPIN, YPIN, (0.0, 0.0, 1.32 * RKS), 1.0); back = (back[0], 0.3, back[2])
    return (back[0], 0.3 + 0.76, back[2]), (0.0, -1.0, 0.02)
# key frames
C1 = fs(17) + 30          # first hatchet: shoulder
C2 = fs(18) + 14          # second: leg
KN = fs(19) + 6           # drops to one knee
NK = fs(22) - 2           # the neck swing is caught
BK = [fs(25) + 52, fs(26) + 6, fs(27) + 6]     # three chops into his back
UP = fs(29) + 2           # stands up
SLAM = fs(31) + 24        # Toby hits the tree
GETUP = fs(33) + 8
TR = 1694                 # the throw
CATCHF = 1800             # the catch (slow motion in between)
SW1 = fs(42) + 16; SW2 = fs(45) + 22; SW3 = fs(51) + 18
TICKS = [fs(13) + 10, fs(14), fs(15), fs(48), fs(49)]
CAM = {
  's01': [K(0, (1.0, 1.6, 2.6), 20, 8, 7.5, 50, 0, 'easeout'), K(45, 'jason', 14, 6, 5.2, 48), K(88, 'jason', 4, 4, 3.6, 46)],
  's02': [K(89, (RPIN[0], 0.35, RPIN[2] - 1.5), 60, 40, 2.8, 46, 0, 'easeout'), K(112, (RPIN[0], 0.4, RPIN[2] - 1.5), 80, 32, 2.3, 44), K(134, (RPIN[0], 0.45, RPIN[2] - 1.6), 100, 24, 2.0, 42)],
  's03': [K(135, 'jason', 24, 2, 1.7, 42, 0, 'easeout'), K(170, 'jason', 10, 0, 1.35, 40), K(200, 'jason', -6, -2, 1.2, 38)],
  's04': [K(201, ('jason', 1.82), -30, 0, 0.75, 34, 0, 'easeout'), K(222, ('jason', 1.85), -22, 0, 0.6, 32), K(241, ('jason', 1.85), -14, 0, 0.52, 30)],
  's05': [K(242, ('jason', 1.3), 25, 30, 1.5, 44, 0, 'easeout'), K(262, ('jason', 1.35), 10, 38, 1.25, 42), K(279, ('jason', 1.4), -5, 44, 1.2, 42)],
  's06': [K(280, ['toby', 'jason'], 30, 4, 2.0, 46, 0, 'easeout'), K(312, ['toby', 'jason'], 22, 3, 1.6, 44), K(345, ('toby', 1.45), 40, 0, 1.1, 40)],
  's07': [K(346, ('jason', 1.4), 15, -16, 3.0, 48, 0, 'easeout'), K(380, ('jason', 1.5), -10, -14, 2.4, 46), K(405, ['jason', 'toby'], 160, 6, 4.0, 46), K(418, ['jason', 'toby'], 170, 6, 3.6, 46)],
  's08': [K(419, 'toby', 200, 4, 2.6, 46, 0, 'easeout'), K(440, 'toby', 185, 2, 2.1, 44), K(455, 'toby', 175, 0, 1.8, 42)],
  's09': [K(456, ('toby', 1.62), 205, 0, 0.75, 34, 0, 'easeout'), K(478, ('toby', 1.6), 190, 2, 0.62, 32), K(492, ('toby', 1.5), 172, -4, 0.62, 32), K(510, ('toby', 1.48), 160, -6, 0.58, 30)],
  's10': [K(511, ('toby', 1.3), 150, -18, 2.0, 46, 0, 'easeout'), K(530, ('toby', 1.4), 185, -14, 1.8, 46), K(545, ('toby', 1.45), 215, -10, 1.7, 46)],
  's11': [K(546, ('toby', 1.1), 230, 10, 1.1, 40, 0, 'easeout'), K(570, ('toby', 1.15), 215, 8, 0.95, 38), K(597, ('toby', 1.45), 195, 4, 1.0, 38)],
  's12': [K(598, ('toby', 1.6), 160, 0, 0.95, 36, 0, 'easeout'), K(640, ('toby', 1.6), 185, 2, 0.8, 34), K(660, ('toby', 1.6), 205, 0, 0.75, 34), K(681, ('toby', 1.6), 225, -2, 0.8, 34)],
  's13': [K(682, ('toby', 1.1), 100, 4, 2.4, 48, 0, 'easeout'), K(705, ['toby', 'jason'], 95, 4, 3.0, 48), K(725, ['toby', 'jason'], 90, 4, 3.2, 48)],
  's14': [K(726, ['toby', 'jason'], 60, 6, 3.0, 46, 0, 'easeout'), K(752, ['toby', 'jason'], 80, 4, 2.6, 44), K(770, ('jason', 1.55), 60, 2, 1.6, 40), K(793, ['toby', 'jason'], 110, 4, 2.8, 46)],
  's15': [K(794, ('jason', 0.7), 70, -6, 1.8, 44, 0, 'easeout'), K(815, ('jason', 0.65), 85, -8, 1.5, 42), K(842, ('jason', 0.8), 100, -6, 1.6, 42)],
  's16': [K(843, ['jason', 'toby'], 130, 10, 3.4, 48, 0, 'easeout'), K(870, ['jason', 'toby'], 115, 14, 3.0, 48), K(897, ['jason', 'toby'], 100, 16, 2.8, 48)],
  's17': [K(898, ('toby', 1.5), 330, -16, 1.6, 42, 0, 'easeout'), K(915, ('toby', 1.55), 345, -18, 1.4, 40), K(933, ('toby', 1.55), 355, -18, 1.35, 40)],
  's18': [K(934, ['toby', 'jason'], 260, 6, 2.6, 46, 0, 'easeout'), K(960, ['toby', 'jason'], 275, 4, 2.2, 44), K(984, ('jason', 1.4), 300, 2, 1.4, 40)],
  's19': [K(985, (0.9, 1.32, 9.9), 300, 6, 0.9, 38, 0, 'easeout'), K(1008, (0.9, 1.32, 9.9), 320, 4, 0.8, 36), K(1031, ['jason', 'toby'], 300, 4, 2.0, 42)],
  's20': [K(1032, ['jason', 'toby'], 70, 4, 2.2, 44, 0, 'easeout'), K(1050, ['jason', 'toby'], 82, 2, 1.9, 42), K(1065, ['jason', 'toby'], 92, 2, 1.8, 42)],
  's21': [K(1066, ('jason', 1.45), 20, -4, 1.1, 38, 0, 'easeout'), K(1090, ('jason', 1.45), 10, -6, 0.95, 36), K(1113, ('jason', 1.45), 0, -6, 0.9, 36)],
  's22': [K(1114, ['jason', 'toby'], 40, 8, 2.6, 46, 0, 'easeout'), K(1150, ['jason', 'toby'], 20, 10, 2.4, 46), K(1166, (1.0, 1.2, 9.3), 300, 14, 1.6, 44), K(1207, (1.0, 1.2, 9.3), 280, 12, 1.4, 42)],
  's23': [K(1208, (1.0, 1.2, 9.3), 230, 18, 1.5, 42, 0, 'easeout'), K(1235, ['jason', 'toby'], 200, 10, 2.3, 44), K(1265, ['jason', 'toby'], 175, 8, 2.2, 44)],
  's24': [K(1266, ('jason', 1.45), 340, -2, 1.1, 38, 0, 'easeout'), K(1290, ('jason', 1.45), 352, -4, 0.95, 36), K(1321, ('jason', 1.45), 5, -4, 0.9, 36)],
  's25': [K(1322, ['jason', 'toby'], 80, -10, 3.0, 46, 0, 'easeout'), K(1352, ['jason', 'toby'], 70, -14, 3.0, 48), K(1385, ['jason', 'toby'], 45, -10, 3.0, 48), K(1420, ['jason', 'toby'], 25, -6, 3.0, 48)],
  's26': [K(1421, ['jason', 'toby'], 10, 8, 3.4, 48, 0, 'easeout'), K(1446, ['jason', (TREE_SLAM[0], 1.0, TREE_SLAM[2])], 340, 6, 3.0, 48), K(1475, ('toby', 0.9), 330, 8, 2.2, 44)],
  's27': [K(1476, ('toby', 0.75), 20, 14, 2.0, 44, 0, 'easeout'), K(1515, ('toby', 0.75), 40, 18, 1.8, 44), K(1530, ['toby', 'jason'], 60, 6, 3.0, 46), K(1570, ('toby', 1.4), 25, 2, 1.9, 42)],
  's28': [K(1571, ('toby', 1.6), 20, 0, 0.85, 36, 0, 'easeout'), K(1595, ('toby', 1.6), 5, 0, 0.75, 34), K(1627, ('toby', 1.6), -10, 0, 0.72, 34)],
  's29': [K(1628, ['jason', 'toby'], 300, 14, 4.2, 50, 0, 'easeout'), K(1668, ['jason', 'toby'], 290, 10, 4.4, 50), K(1694, ('toby', 1.4), 225, 4, 1.8, 44), K(1719, 'hatchet', 250, 2, 1.0, 40)],
  's30': [K(1720, 'hatchet', 270, 2, 0.9, 38, 0, 'easeout'), K(1745, ['hatchet', 'jason'], 290, 2, 1.6, 42), K(1770, ['hatchet', 'jason'], 320, 2, 1.6, 42), K(1792, ['hatchet', 'jason'], 340, 2, 1.4, 40)],
  's31': [K(1793, ('jason', 1.75), YT + 40, 2, 1.3, 40, 0, 'easeout'), K(1808, ('jason', 1.8), YT + 25, 0, 1.1, 38), K(1823, ('jason', 1.85), YT + 15, -4, 1.2, 38)],
  's32': [K(1824, ('jason', 1.6), YT - 15, -22, 2.0, 46, 0, 'easeout'), K(1850, ('jason', 1.7), YT + 5, -24, 1.8, 46), K(1879, ('jason', 1.7), YT + 25, -20, 1.8, 46)],
  's33': [K(1880, ['toby', 'jason'], YT + 95, 4, 3.4, 48, 0, 'easeout'), K(1898, ['toby', 'jason'], YT + 85, 4, 3.0, 48), K(1915, ['toby', 'jason'], YT + 80, 4, 2.6, 46)],
  's34': [K(1916, ['toby', 'jason'], YT + 60, 6, 2.6, 46, 0, 'easeout'), K(1936, ['toby', 'jason'], YT + 70, 6, 2.6, 46), K(1955, 'armL', YT + 120, 30, 1.6, 44), K(1980, 'armL', YT + 140, 26, 1.3, 42), K(2010, ['toby', 'jason'], YT + 160, 6, 3.0, 46)],
  's35': [K(2011, ('toby', 1.3), YT + 200, 4, 1.8, 42, 0, 'easeout'), K(2025, ('toby', 1.35), YT + 190, 2, 1.6, 42), K(2045, ['toby', 'jason'], YT + 160, 4, 2.6, 46)],
  's36': [K(2046, ['toby', 'jason'], YT - 70, 6, 2.6, 46, 0, 'easeout'), K(2068, ['toby', 'jason'], YT - 80, 6, 2.4, 46), K(2085, 'armR', YT - 30, 30, 1.6, 44), K(2106, ['toby', 'armR'], YT - 10, 14, 2.4, 46)],
  's37': [K(2107, ('toby', 1.3), YT + 210, 2, 1.8, 42, 0, 'easeout'), K(2150, ('toby', 1.4), YT + 190, 0, 1.4, 40), K(2190, ('toby', 1.5), YT + 165, -2, 1.1, 38),
          K(2229, ('toby', 1.55), YT + 180, 0, 0.85, 36), K(2264, ('toby', 1.55), YT + 195, 0, 0.8, 34)],
  's38': [K(2265, ('jason', 1.6), YT - 25, -20, 2.0, 46, 0, 'easeout'), K(2290, ('jason', 1.8), YT - 5, -26, 1.9, 46), K(2314, ['jason', 'toby'], YT + 70, 2, 2.8, 46)],
  's39': [K(2315, ['jason', 'toby'], YT + 80, 4, 2.6, 46, 0, 'easeout'), K(2337, ['jason', 'toby'], YT + 88, 4, 2.6, 46), K(2355, 'head', YT + 120, 30, 1.4, 42), K(2382, ['head', 'toby'], YT + 150, 20, 2.4, 46)],
  's40': [K(2383, ('jason', 1.0), YT + 30, 30, 4.5, 50, 0, 'easeout'), K(2410, ('jason', 1.0), YT + 10, 36, 5.2, 50), K(2432, ('jason', 1.2), YT - 10, 40, 5.6, 50)],
  's41': [K(2433, ('jason', 1.75), YT + 25, 0, 1.2, 38, 0, 'easeout'), K(2470, ('jason', 1.8), YT + 10, 0, 1.0, 36), K(2500, ('jason', 1.8), YT - 8, 2, 0.95, 36), K(2525, ('jason', 1.7), YT - 20, 2, 1.3, 38)],
  's42': [K(2526, ('jason', 1.3), 200, 8, 3.6, 48, 0, 'easeout'), K(2570, ('jason', 1.4), 185, 10, 4.4, 48), K(2610, ('jason', 1.5), 170, 12, 5.4, 50)],
  's43': [K(2611, (0.9, 1.6, 0.5), 10, 10, 9.0, 50, 0, 'easeout'), K(2640, (0.9, 1.6, 0.5), 18, 12, 7.8, 48), K(2670, (0.9, 1.8, 0.5), 26, 14, 7.0, 48)],
  's44': [K(2671, ('jason', 1.4), 200, 14, 5.0, 50, 0, 'easeout'), K(2707, ('jason', 1.6), 185, 30, 9.0, 52)],
}
OBST_OUT = {'shack': [BX(0.0, 0.0, 7.0, 6.0, 4.6, 0.3)]}
BOUND_OUT = (-40.0, 40.0, -40.0, 40.0, 30.0); BOUND_IN = {'shack': (-3.15, 3.15, -2.65, 2.65, 2.35)}
def head(a):
    o = a['opts']
    if a['who'] == 'jason':
        d = _rot((0, 1.85 - 0.18 * o.get('crouch', 0) - 0.44 * o.get('kneel', 0), 0.05), o.get('pitch', 0), o.get('yaw', 0))
        return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    if a['who'] == 'toby':
        hu = o.get('hunch', 0.2) + o.get('lean', 0); py = 1.02 - 0.18 * o.get('crouch', 0) - 0.44 * o.get('kneel', 0)
        d = _rot((0, TSC * (py + 0.86 * math.cos(hu) + 0.05), TSC * (0.86 * math.sin(hu) + 0.04)), o.get('pitch', 0), o.get('yaw', 0))
        if o.get('cutN'): d = _rot((0, TSC * (py + 0.6 * math.cos(hu)), TSC * 0.6 * math.sin(hu)), o.get('pitch', 0), o.get('yaw', 0))
        return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    if a['who'] == 'rake':
        d = _rot((0, RKS * 1.0, RKS * 0.86), o.get('pitch', 0), o.get('yaw', 0)); return (a['x'] + d[0], a['y'] + 0.3, a['z'] + d[2])
    return (a['x'], a['y'] + 1.5, a['z'])
PROPT = {}       # named FX points the camera can follow ('hatchet', 'armL', 'armR', 'head'), filled per frame by fx_points()
def target(t, acts, ox, want_pts=None):
    if isinstance(t, (str, tuple)) and (isinstance(t, str) or isinstance(t[0], str)): t = [t]
    if isinstance(t, list):
        ps = []
        for w in t:
            if isinstance(w, str) and w in ('hatchet', 'armL', 'armR', 'head'):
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
HITS = [(C1, 0.05, 10), (C2, 0.04, 8), (KN + 8, 0.06, 12), (NK, 0.03, 8)] + [(c, 0.05, 10) for c in BK] + [(SLAM, 0.09, 14), (CATCHF, 0.03, 8), (SW1, 0.05, 10), (SW1 + 26, 0.03, 8),
       (SW2, 0.05, 10), (SW3, 0.06, 12), (SW3 + 45, 0.05, 10)] + [(c, 0.015, 5) for c in TICKS]
