"""Jason vs Ticci Toby (part 6): shot timeline -> data/frames.json for the Blender 3D driver.
Timed to work/voice_tight.wav (90.28 s; phrase times in work/phrases.json) -> 2708 frames @ 30 fps. World coords: three.js Y-up metres.
Set 'shack' (x 1080): the shack is burning; the trail runs +z from its door into the woods, where the fight happens (blender/forest.py).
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

EASE = {'smooth': smooth, 'easeout': easeout, 'easein': easein, 'linear': lambda t: t}
def BX(x, z, w, d, h, m=0.25): return (x - w / 2 - m, x + w / 2 + m, z - d / 2 - m, z + d / 2 + m, h)

def _rot(v, pitch, yaw, roll=0.0):
    x, y, z = v
    r = math.radians(roll); x, y = x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)
    p = math.radians(pitch); y, z = y * math.cos(p) - z * math.sin(p), y * math.sin(p) + z * math.cos(p)
    w = math.radians(yaw); return (x * math.cos(w) + z * math.sin(w), y, -x * math.sin(w) + z * math.cos(w))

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
TA = (0.95, 0.0, 10.55)                     # Toby's attack mark in front of Jason (faces -z)
TS = (1.75, 0.0, 9.3)                       # at Jason's side for the back chops (faces -x)
YSL = -70.0; TREE_SLAM = add(JF, fwd(YSL), 1.4)          # the pine he gets slammed into, beside the trail
TI = add(JF, fwd(YSL), 1.02)                # Toby's back against the trunk
TK = add(add(JF, fwd(YSL), 0.98), fwd(YSL + 90), 0.12)   # kneeling at the foot of the tree (the backbend)
BLIND = (-math.cos(math.radians(YSL)), 0.0, math.sin(math.radians(YSL)))   # Jason's blind side (-x) while he faces the tree
TT = add(JF, BLIND, 3.1)                    # where Toby throws from
YT = yaw_to(JF, TT)                         # Jason turns to face the throw
TA3 = add(JF, fwd(YT), 1.12)                # Toby's last attack mark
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
  's04': [K(201, ('jason', 1.88), -30, 0, 1.05, 34, 0, 'easeout'), K(222, ('jason', 1.88), -22, 0, 0.9, 32), K(241, ('jason', 1.88), -14, 0, 0.82, 30)],
  's05': [K(242, ('jason', 1.45), 30, 16, 1.7, 44, 0, 'easeout'), K(262, ('jason', 1.5), 15, 20, 1.55, 42), K(279, ('jason', 1.55), 0, 24, 1.5, 42)],
  's06': [K(280, ('toby', 1.45), 15, 4, 1.5, 44, 0, 'easeout'), K(312, ('toby', 1.5), 25, 2, 1.25, 44), K(345, ('toby', 1.55), 45, 0, 1.05, 40)],
  's07': [K(346, ('jason', 1.4), 15, -16, 3.0, 48, 0, 'easeout'), K(380, ('jason', 1.5), -10, -14, 2.4, 46), K(405, ['jason', 'toby'], 160, 6, 4.0, 46), K(418, ['jason', 'toby'], 170, 6, 3.6, 46)],
  's08': [K(419, 'toby', 200, 4, 2.6, 46, 0, 'easeout'), K(440, 'toby', 185, 2, 2.1, 44), K(455, 'toby', 175, 0, 1.8, 42)],
  's09': [K(456, ('toby', 1.78), 205, 0, 0.95, 34, 0, 'easeout'), K(478, ('toby', 1.76), 190, 2, 0.8, 32), K(492, ('toby', 1.66), 172, -4, 0.8, 32), K(510, ('toby', 1.64), 160, -6, 0.75, 30)],
  's10': [K(511, ('toby', 1.3), 150, -18, 2.0, 46, 0, 'easeout'), K(530, ('toby', 1.4), 185, -14, 1.8, 46), K(545, ('toby', 1.45), 215, -10, 1.7, 46)],
  's11': [K(546, ('toby', 1.15), 230, 10, 1.45, 40, 0, 'easeout'), K(570, ('toby', 1.2), 215, 8, 1.3, 38), K(597, ('toby', 1.5), 195, 4, 1.3, 38)],
  's12': [K(598, ('toby', 1.72), 160, 0, 1.1, 36, 0, 'easeout'), K(640, ('toby', 1.72), 185, 2, 0.95, 34), K(660, ('toby', 1.72), 205, 0, 0.9, 34), K(681, ('toby', 1.7), 225, -2, 0.95, 34)],
  's13': [K(682, ('toby', 1.1), 100, 4, 2.4, 48, 0, 'easeout'), K(705, ['toby', 'jason'], 95, 4, 3.0, 48), K(725, ['toby', 'jason'], 90, 4, 3.2, 48)],
  's14': [K(726, ['toby', 'jason'], 60, 6, 3.0, 46, 0, 'easeout'), K(752, ['toby', 'jason'], 80, 4, 2.6, 44), K(770, ('jason', 1.55), 60, 2, 1.6, 40), K(793, ['toby', 'jason'], 110, 4, 2.8, 46)],
  's15': [K(794, ('jason', 0.8), 70, -4, 2.4, 44, 0, 'easeout'), K(815, ('jason', 0.8), 85, -6, 2.1, 42), K(842, ('jason', 0.9), 100, -4, 2.1, 42)],
  's16': [K(843, ['jason', 'toby'], 130, 10, 3.4, 48, 0, 'easeout'), K(870, ['jason', 'toby'], 115, 14, 3.0, 48), K(897, ['jason', 'toby'], 100, 16, 2.8, 48)],
  's17': [K(898, ('toby', 1.6), 150, -10, 1.9, 42, 0, 'easeout'), K(915, ('toby', 1.65), 158, -12, 1.7, 40), K(933, ('toby', 1.65), 165, -12, 1.65, 40)],
  's18': [K(934, ['toby', 'jason'], 260, 6, 2.6, 46, 0, 'easeout'), K(960, ['toby', 'jason'], 275, 4, 2.2, 44), K(984, ('jason', 1.4), 300, 2, 1.4, 40)],
  's19': [K(985, [('jason', 1.35), ('toby', 1.35)], 290, 8, 2.2, 38, 0, 'easeout'), K(1008, [('jason', 1.4), ('toby', 1.4)], 310, 6, 2.0, 36), K(1031, ['jason', 'toby'], 300, 4, 2.0, 42)],
  's20': [K(1032, ['jason', 'toby'], 70, 4, 2.2, 44, 0, 'easeout'), K(1050, ['jason', 'toby'], 82, 2, 1.9, 42), K(1065, ['jason', 'toby'], 92, 2, 1.8, 42)],
  's21': [K(1066, ('jason', 1.5), 95, -4, 1.3, 38, 0, 'easeout'), K(1090, ('jason', 1.5), 80, -6, 1.15, 36), K(1113, ('jason', 1.5), 65, -6, 1.1, 36)],
  's22': [K(1114, ['jason', 'toby'], 40, 8, 2.6, 46, 0, 'easeout'), K(1150, ['jason', 'toby'], 20, 10, 2.4, 46), K(1166, (1.0, 1.2, 9.3), 300, 14, 1.6, 44), K(1207, (1.0, 1.2, 9.3), 280, 12, 1.4, 42)],
  's23': [K(1208, (1.0, 1.2, 9.3), 230, 18, 1.5, 42, 0, 'easeout'), K(1235, ['jason', 'toby'], 200, 10, 2.3, 44), K(1265, ['jason', 'toby'], 175, 8, 2.2, 44)],
  's24': [K(1266, ('jason', 1.5), -35, -2, 1.3, 38, 0, 'easeout'), K(1290, ('jason', 1.5), -50, -4, 1.15, 36), K(1321, ('jason', 1.5), -65, -4, 1.1, 36)],
  's25': [K(1322, ['jason', 'toby'], 80, -10, 3.0, 46, 0, 'easeout'), K(1352, ['jason', 'toby'], 70, -14, 3.0, 48), K(1385, ['jason', 'toby'], 45, -10, 3.0, 48), K(1420, ['jason', 'toby'], 25, -6, 3.0, 48)],
  's26': [K(1421, ['jason', 'toby'], 45, 8, 3.4, 48, 0, 'easeout'), K(1446, ['jason', (TREE_SLAM[0], 1.0, TREE_SLAM[2])], 28, 6, 3.3, 48), K(1475, ('toby', 0.9), 18, 8, 2.4, 44)],
  's27': [K(1476, ('toby', 0.75), 20, 14, 2.0, 44, 0, 'easeout'), K(1515, ('toby', 0.75), 40, 18, 1.8, 44), K(1530, ['toby', 'jason'], 60, 6, 3.0, 46), K(1570, ('toby', 1.4), 25, 2, 1.9, 42)],
  's28': [K(1571, ('toby', 1.72), 175, 0, 1.1, 36, 0, 'easeout'), K(1595, ('toby', 1.72), 160, 0, 0.95, 34), K(1627, ('toby', 1.72), 145, 0, 0.92, 34)],
  's29': [K(1628, ['jason', 'toby'], 300, 14, 4.2, 50, 0, 'easeout'), K(1668, ['jason', 'toby'], 290, 10, 4.4, 50), K(1694, ('toby', 1.4), 225, 4, 1.8, 44), K(1719, 'hatchet', 250, 2, 1.0, 40)],
  's30': [K(1720, 'hatchet', 270, 2, 0.9, 38, 0, 'easeout'), K(1745, ['hatchet', 'jason'], 290, 2, 1.6, 42), K(1770, ['hatchet', 'jason'], 320, 2, 1.6, 42), K(1792, ['hatchet', 'jason'], 340, 2, 1.4, 40)],
  's31': [K(1793, ('jason', 1.75), YT + 40, 2, 1.3, 40, 0, 'easeout'), K(1808, ('jason', 1.8), YT + 25, 0, 1.1, 38), K(1823, ('jason', 1.85), YT + 15, -4, 1.2, 38)],
  's32': [K(1824, ('jason', 1.75), YT - 15, -12, 2.6, 46, 0, 'easeout'), K(1850, ('jason', 1.85), YT + 5, -12, 2.4, 46), K(1879, ('jason', 1.85), YT + 25, -10, 2.4, 46)],
  's33': [K(1880, ['toby', 'jason'], YT + 95, 4, 3.4, 48, 0, 'easeout'), K(1898, ['toby', 'jason'], YT + 85, 4, 3.0, 48), K(1915, ['toby', 'jason'], YT + 80, 4, 2.6, 46)],
  's34': [K(1916, ['toby', 'jason'], YT + 60, 6, 2.6, 46, 0, 'easeout'), K(1936, ['toby', 'jason'], YT + 70, 6, 2.6, 46), K(1955, 'armL', YT + 120, 30, 1.6, 44), K(1980, 'armL', YT + 140, 26, 1.3, 42), K(2010, ['toby', 'jason'], YT + 160, 6, 3.0, 46)],
  's35': [K(2011, ('toby', 1.3), YT + 200, 4, 1.8, 42, 0, 'easeout'), K(2025, ('toby', 1.35), YT + 190, 2, 1.6, 42), K(2045, ['toby', 'jason'], YT + 160, 4, 2.6, 46)],
  's36': [K(2046, ['toby', 'jason'], YT - 70, 6, 2.6, 46, 0, 'easeout'), K(2068, ['toby', 'jason'], YT - 80, 6, 2.4, 46), K(2085, 'armR', YT - 30, 30, 1.6, 44), K(2106, ['toby', 'armR'], YT - 10, 14, 2.4, 46)],
  's37': [K(2107, ('toby', 1.3), YT + 210, 2, 1.8, 42, 0, 'easeout'), K(2150, ('toby', 1.4), YT + 190, 0, 1.4, 40), K(2190, ('toby', 1.5), YT + 165, -2, 1.1, 38),
          K(2229, ('toby', 1.55), YT + 180, 0, 0.85, 36), K(2264, ('toby', 1.55), YT + 195, 0, 0.8, 34)],
  's38': [K(2265, ('jason', 1.6), YT - 25, -20, 2.0, 46, 0, 'easeout'), K(2290, ('jason', 1.8), YT - 5, -26, 1.9, 46), K(2314, ['jason', 'toby'], YT + 70, 2, 2.8, 46)],
  's39': [K(2315, ['jason', 'toby'], YT + 80, 4, 2.6, 46, 0, 'easeout'), K(2337, ['jason', 'toby'], YT + 88, 4, 2.6, 46), K(2355, 'head', YT + 120, 30, 1.4, 42), K(2382, ['head', 'toby'], YT + 150, 20, 2.4, 46)],
  's40': [K(2383, ('jason', 1.0), YT + 30, 30, 4.5, 50, 0, 'easeout'), K(2410, ('jason', 1.0), YT + 10, 36, 5.2, 50), K(2432, ('jason', 1.2), YT - 10, 40, 5.6, 50)],
  's41': [K(2433, ('jason', 1.75), YT + 40, 0, 1.6, 38, 0, 'easeout'), K(2470, ('jason', 1.8), YT + 25, 0, 1.45, 36), K(2500, ('jason', 1.8), YT + 5, 2, 1.4, 36), K(2525, ('jason', 1.7), YT - 15, 2, 1.7, 38)],
  's42': [K(2526, ('jason', 1.3), 25, 8, 3.6, 48, 0, 'easeout'), K(2570, ('jason', 1.4), 10, 10, 3.4, 48), K(2610, ('jason', 1.5), -5, 12, 3.2, 50)],
  's43': [K(2611, (0.9, 1.7, 1.0), 6, 6, 13.4, 40, 0, 'easeout'), K(2640, (0.9, 1.7, 1.0), 4, 6, 12.9, 40), K(2670, (0.9, 1.8, 1.0), 2, 7, 12.6, 40)],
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
    fov = lerp(a[5], b[5], u); az = math.radians(lerp(a[2], b[2], u)); dist = lerp(a[4], b[4], u)
    rx, rz = math.cos(az), -math.sin(az); th = math.tan(math.radians(fov) / 2) * 9 / 16; tv = math.tan(math.radians(fov) / 2)
    for pts, wgt in ((pa_, 1 - u), (pb_, u)):
        if len(pts) > 1 and wgt > 0:
            sp = max(abs((q[0] - T[0]) * rx + (q[2] - T[2]) * rz) for q in pts); spv = max(abs(q[1] - T[1]) for q in pts)
            need = max((sp + 0.45) / th, (spv + 0.5) / tv)
            dist = max(dist, lerp(dist, need, min(1.0, wgt * 2)))
    k = (0, 0, lerp(a[2], b[2], u), lerp(a[3], b[3], u), dist)
    p = campos(k, T); roll = lerp(a[6], b[6], u); l = [T[0], T[1] + lerp(a[8], b[8], u), T[2]]
    if inside:
        x0, x1, z0, z1, y1 = BOUND_IN[st]
        p[0] = ox + max(x0, min(x1, p[0] - ox)); p[2] = max(z0, min(z1, p[2])); p[1] = max(0.3, min(p[1], y1))
    else:
        x0, x1, z0, z1, y1 = BOUND_OUT
        p[0] = ox + max(x0, min(x1, p[0] - ox)); p[2] = max(z0, min(z1, p[2])); p[1] = max(-0.3, min(p[1], y1))
        for (bx0, bx1, bz0, bz1, h) in OBST_OUT.get(st, []):
            lx = p[0] - ox
            if p[1] > h or not (bx0 < lx < bx1 and bz0 < p[2] < bz1): continue
            m_ = min((lx - bx0, 'x0'), (bx1 - lx, 'x1'), (p[2] - bz0, 'z0'), (bz1 - p[2], 'z1'))[1]
            if m_ == 'x0': p[0] = ox + bx0
            elif m_ == 'x1': p[0] = ox + bx1
            elif m_ == 'z0': p[2] = bz0
            else: p[2] = bz1
    for a in acts:
        if abs(a['opts'].get('pitch', 0)) > 40 or a['opts'].get('pose') == 'lie' or a['opts'].get('onback'): continue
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
    """Pose-to-pose with real in-betweens: hold each value, then move to the next over ~10-15 frames (anticipate, ease, overshoot, settle)."""
    for i, ((k0, a), (k1, b)) in enumerate(zip(keys, keys[1:])):
        d = _ndur(keys, i + 1, n)
        if k1 <= f < k1 + d: return lerp(a, b, pose_c((f - k1) / float(d)))
    return pick(f, keys)
def snapy(f, keys, n=4):
    for i, ((k0, a), (k1, b)) in enumerate(zip(keys, keys[1:])):
        d = _ndur(keys, i + 1, n)
        if k1 <= f < k1 + d: return ylerp(a, b, pose_c((f - k1) / float(d)))
    return pick(f, keys)
def heading(f, pts, d=3):
    p = path(f, pts, lin); q = path(f + d, pts, lin)
    return yaw_to(p, q) if math.hypot(q[0] - p[0], q[2] - p[2]) > 1e-3 else None
def L3s(keys, f): return path(f, keys, smooth)
def V(f, keys): return L3s([(k, (v, 0, 0)) for k, v in keys], f)[0]
def chopv(f, hits, wind=8, back_=8):
    """Swing value for arms='chop': 0.35 cocked, 1.05 through, eased between."""
    v = 0.35
    for c in hits:
        if c - wind <= f < c: v = lerp(0.35, -0.2, smooth(ramp(f, c - wind, c - 3))) if f < c - 3 else lerp(-0.2, 1.05, easein(ramp(f, c - 3, c)))
        elif c <= f < c + back_: v = lerp(1.05, 0.35, smooth(ramp(f, c, c + back_)))
    return v

# ---- shared helpers for the fight ----
def dir_local(yaw, v): return to_local((0, 0, 0), yaw, v, 1.0)
def spike(f, c, amp, ln=8):
    """A twitch: snaps to amp in 2 frames, holds, settles back over ln frames."""
    if c <= f < c + 2: return amp * ramp(f, c, c + 2)
    if c + 2 <= f < c + ln: return amp * (1 - smooth(ramp(f, c + 4, c + ln)))
    return 0.0
def strike(f, c, wind=8, hold=5, back_=9):
    """0 guard -> -0.15 anticipation -> 1 at contact (c) -> hold -> back to 0."""
    if c - wind <= f < c - 5: return -0.15 * math.sin(math.pi * ramp(f, c - wind, c - 5))
    if c - 5 <= f < c: return easein(ramp(f, c - 5, c))
    if c <= f < c + hold: return 1.0
    if c + hold <= f < c + hold + back_: return 1 - smooth(ramp(f, c + hold, c + hold + back_))
    return 0.0
TH_HAND = (1.05, 1.32, 9.95)                       # Toby's fist on the hatchet when the neck swing is caught
NDIR = unit(sub((0.95, 1.28, 9.6), TH_HAND))       # that hatchet points at Jason's neck
def grip_world(f):
    """Toby's hand on the caught hatchet (he pulls, Jason holds)."""
    tug = 0.0
    if fs(23) <= f < fs(24) + 10: tug = 0.05 * max(0.0, math.sin((f - fs(23)) * 0.55))
    return add(TH_HAND, NDIR, -tug)
def arcl(a, b, u, up=0.22, fw=0.12):
    """Hand path from a to b that bows up and out (a swing, not a straight jab)."""
    k = math.sin(math.pi * u); return tuple(lerp(x, y, u) + d * k for x, y, d in zip(a, b, (0.0, up, fw)))
def run_hands(f, raiseL=False):
    """Running with a hatchet in each fist: fists pump forward and back, opposite to the legs."""
    s_ = math.sin(f * 0.62)
    hl = (-0.28, 1.08 - 0.05 * s_, 0.2 + 0.2 * s_) if not raiseL else (-0.28, 2.0, 0.1)
    hr = (0.3, 1.08 + 0.05 * s_, 0.2 - 0.2 * s_)
    return hl, hr
def jgrip_world(f): return add(grip_world(f), NDIR, 0.13)
LIFT0 = jgrip_world(UP); LIFT1 = (1.0, 2.2, 10.0)
def lift_world(f):
    u = smooth(ramp(f, UP, UP + 26)); return tuple(lerp(a, b, u) for a, b in zip(LIFT0, LIFT1))
THANG = (0.12, 1.98, 0.05)          # Toby's right fist when he hangs from the hatchet (rig-local, unscaled)
def hang_pos(handw, yaw):
    off = to_world((0, 0, 0), yaw, THANG, TSC); return (handw[0] - off[0], handw[1] - off[1], handw[2] - off[2])
def swing_state(f):
    """Jason swings Toby round into the pine: angle around Jason, radius and height of Toby's root."""
    u = smooth(ramp(f, fs(31), SLAM)); ang = lerp(yaw_to(JF, hang_pos(LIFT1, 180)), YSL, u)
    return ang, u
CP = to_world(JF, YT, (0.3, 1.82, 0.48))        # where Jason catches the thrown hatchet
def toby_hand_w(f, sd='R'):
    r = toby(f)
    if not r: return None
    return to_world(r[0], r[1]['yaw'], r[1]['hands'][1 if sd == 'R' else 0], TSC)
def chop_val(f, c, recock=True, cv=0.72):
    """arms='chop' value: 0 up over the head; -0.15 wind-up; 1.05 through at contact c; holds; back up (or stays down)."""
    if f < c - 14: return 0.0
    if f < c - 5: return -0.15 * math.sin(math.pi * ramp(f, c - 14, c - 5))
    if f < c: return cv * easein(ramp(f, c - 5, c))
    if f < c + 3: return lerp(cv, 1.05, ramp(f, c, c + 3))
    if f < c + 8: return 1.05
    if recock: return lerp(1.05, 0.0, smooth(ramp(f, c + 8, c + 22)))
    return 1.05
PICKF = 2468
_PK = []
def _rot_xyz(v, r):
    x, y, z = v; a, b, c = (math.radians(t) for t in r)
    y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    x, z = x * math.cos(b) + z * math.sin(b), -x * math.sin(b) + z * math.cos(b)
    x, y = x * math.cos(c) - y * math.sin(c), x * math.sin(c) + y * math.cos(c)
    return (x, y, z)
def pickup_mark():
    """Where Jason stands to pick up the hatchet in Toby's severed left fist, his yaw, and the fist (shack-local)."""
    if not _PK:
        pa = parts(2440)['armL']; fist = add(pa['pos'], _rot_xyz((0.0, -0.74 * TSC, 0.1 * TSC), pa['rot']))
        d = unit(sub((fist[0], 0, fist[2]), (JF[0], 0, JF[2]))); pk = (fist[0] - d[0] * 0.55, 0.0, fist[2] - d[2] * 0.55)
        _PK.extend([pk, yaw_to(pk, fist), fist])
    return _PK
# ---- Jason ----
def jason(f):
    o = {'mask': 1, 'maskt': 'half', 'arms': 'hang', 'hunch': 0.16, 'blood': 0.9, 'back': 1, 'nomach': 1}
    if f >= C1: o['wsh'] = 1
    if f >= C2: o['wlg'] = 1
    o['wbk'] = sum(1 for c in BK if f >= c)
    if f >= CATCHF: o['hat'] = 1; o['nomach'] = 0
    if f < 280:      # out of the burning shack, down the trail, then stops: his hands are empty
        pts = [(0, JIN), (238, JW1)]
        if f < 238:
            p = path(f, pts, lin); o.update(yaw=snapy(f, [(0, 0)], 4), walk=1, head_turn=snapv(f, [(0, 0), (60, -20), (135, 0), (190, 14)], 6), head_tilt=snapv(f, [(0, 4), (135, 8), (201, 2)], 6))
            return p, o
        o.update(yaw=0, arms='hands', hands=((-0.24, 1.32, 0.42), (0.24, 1.3, 0.44)), head_tilt=snapv(f, [(238, 4), (246, 34)], 5), head_turn=snapv(f, [(238, 0), (258, -8), (270, 8)], 4), hunch=0.3)
        return JW1, o
    if f < 404:
        p = path(f, [(280, JW1), (404, JF)], lin); o.update(yaw=0, walk=1 if f < 402 else 0, head_tilt=snapv(f, [(280, 6), (346, -4)], 6), head_turn=snapv(f, [(280, 0), (300, 16), (330, 0)], 6))
        return p, o
    if f < C1:       # stands; watches him come out of the trees; braces as he runs in
        o.update(yaw=0, head_tilt=snapv(f, [(404, -2), (520, 2), (682, -4)], 6), head_turn=snapv(f, [(404, 6), (460, 0)], 6), crouch=snapv(f, [(404, 0.0), (690, 0.12)], 6),
                 arms='hands', hands=((-0.42, 0.95, 0.3), (0.42, 0.95, 0.3)) if f >= 690 else None)
        if f < 690: o['arms'] = 'hang'
        return JF, o
    if f < KN:       # hatchet in the right shoulder; hatchet in the leg
        s1 = strike(f, C1, 6, 6, 10); s2 = strike(f, C2, 6, 6, 10)
        o.update(yaw=0, arms='hands', hands=((-0.42, 0.98, 0.32), (0.45 + 0.1 * max(0, s1), 1.0 - 0.1 * max(0, s1), 0.2)), hunch=0.16 - 0.18 * max(0, s1) + 0.25 * max(0, s2),
                 head_turn=snapv(f, [(726, 0), (C1, 28), (C1 + 20, 4), (C2, -12)], 3), head_tilt=snapv(f, [(726, -4), (C1, -14), (C1 + 18, 0), (C2, 18)], 3),
                 crouch=0.12 + 0.15 * max(0, s2), lean=-0.08 * max(0, s1))
        return JF, o
    if f < UP:       # on one knee; catches the swing at his neck; holds on while the hatchet goes into his back
        kn = snapv(f, [(KN, 0.0), (KN + 1, 1.0)], 4)
        o.update(yaw=0, kneel=kn, hunch=0.22, arms='hands', head_tilt=snapv(f, [(KN, 10), (KN + 16, 6), (900, -12), (NK, -4)], 4), head_turn=snapv(f, [(KN, 0), (NK, 12)], 4),
                 hands=((-0.36, 0.72, 0.38), (0.42, 0.8, 0.32)))
        if f >= NK - 5:
            hj = jgrip_world(f) if f >= NK else tuple(lerp(a, b, easein(ramp(f, NK - 5, NK))) for a, b in zip(to_world(JF, 0, (0.42, 0.8, 0.32)), jgrip_world(NK)))
            o['hands'] = ((-0.36, 0.72, 0.38), to_local(JF, 0, hj))
        for c in BK:   # each chop jolts him forward a little; he does not react beyond that
            o['hunch'] += 0.18 * spike(f, c, 1.0, 10); o['head_tilt'] += 10 * spike(f, c, 1.0, 10)
        if f >= fs(24): o['head_turn'] = snapv(f, [(fs(24), 12), (fs(24) + 10, 30), (fs(28), 40)], 4)
        if f >= fs(28): o['head_tilt'] = snapv(f, [(fs(28), 0), (fs(28) + 8, -10)], 4)
        return JF, o
    if f < fs(31):   # stands up, the hatchet (and Toby on it) up over his head
        o.update(yaw=0, kneel=1 - smooth(ramp(f, UP, UP + 20)), hunch=0.2, arms='hands', head_tilt=snapv(f, [(UP, -4), (UP + 22, -30)], 4), head_turn=snapv(f, [(UP, 40), (UP + 16, 8)], 4),
                 hands=((-0.42, 0.95, 0.3), to_local(JF, 0, lift_world(f))))
        return JF, o
    if f < 1628:     # swings him round into the pine, lets go; turns to watch him get up
        if f < SLAM + 6:
            ang, u = swing_state(f); tp = toby(f)[0]; hw = to_world(tp, toby(f)[1]['yaw'], THANG, TSC)
            o.update(yaw=ang, arms='hands', hands=((-0.42, 0.95, 0.3), to_local(JF, ang, hw)), hunch=0.2 + 0.2 * u, head_tilt=-20 + 12 * u, lean=0.1 * u)
            return JF, o
        o.update(yaw=YSL, arms='hands', hands=((-0.42, 0.95, 0.3), (0.42, 0.98, 0.32)), hunch=snapv(f, [(SLAM + 6, 0.4), (SLAM + 20, 0.2)], 4), head_tilt=snapv(f, [(SLAM, 4), (1480, 14), (GETUP, -2)], 4))
        return JF, o
    if f < CATCHF:   # blind side: he can't see Toby circle round; hears the hatchet spinning; turns; catches it (slow motion)
        hd = snapv(f, [(1628, 0), (1722, -28), (1740, -48)], 6)
        if f < 1712:
            tq = toby(f)[0]; dd = (yaw_to(JF, tq) - YSL + 180) % 360 - 180
            hd = max(-80.0, min(80.0, dd)) * (1 - smooth(ramp(f, 1690, 1712)))
        y = snapy(f, [(1628, YSL), (1766, YT)], 8) if f < 1786 else YT
        o.update(yaw=y, arms='hands', hands=((-0.42, 0.95, 0.3), (0.42, 0.98, 0.32)), head_turn=hd if f < 1766 else lerp(hd, 0, smooth(ramp(f, 1766, 1782))), head_tilt=snapv(f, [(1628, 2), (1722, -6)], 6))
        if f >= 1784: o['hands'] = ((-0.42, 0.95, 0.3), tuple(lerp(a, b, smooth(ramp(f, 1784, CATCHF))) for a, b in zip((0.42, 0.98, 0.32), to_local(JF, YT, CP))))
        return JF, o
    y = YT
    if f < 1824:     # the catch: holds it up in front of his face
        o.update(yaw=y, arms='hands', hands=((-0.42, 0.95, 0.3), to_local(JF, y, CP)), head_tilt=snapv(f, [(CATCHF, -4), (1810, 6)], 4), mach_roll=1.57, hunch=0.18)
        return JF, o
    if f < SW1 - 14:  # now he has a weapon: up over his head
        o.update(yaw=y, arms='chop', swing=0.0, hands=((-0.42, 1.05, 0.3),), head_tilt=snapv(f, [(1824, 0), (1880, -6)], 6), hunch=0.18, crouch=snapv(f, [(1824, 0.0), (1890, 0.12)], 6))
        return JF, o
    if f < fs(50):   # two swings: forehand (left arm), backhand (right arm); then hatchet down, watching him twitch
        sv = chop_val(f, SW1, cv=0.5) if f < SW2 - 14 else (chop_val(f, SW2, recock=False, cv=0.72) if f < SW2 + 12 else None)
        ya = y + (snapv(f, [(SW1 - 14, 12.0), (SW1 + 10, 0.0)], 6) if f < SW2 - 14 else snapv(f, [(SW2 - 14, -12.0), (SW2 + 10, 0.0)], 6))
        if sv is not None: o.update(yaw=ya, arms='chop', swing=sv, hands=((-0.42, 1.0, 0.3),), hunch=0.2 + 0.15 * max(0.0, sv - 0.5), crouch=0.12 + 0.1 * max(0.0, sv - 0.5),
                                    head_tilt=snapv(f, [(SW1 - 8, -6), (SW1, 10), (SW1 + 12, -4), (SW2, 10)], 4))
        else: o.update(yaw=y, arms='hands', hands=((-0.42, 0.95, 0.3), (0.42, 0.85, 0.3)), head_tilt=snapv(f, [(SW2 + 10, 4), (2170, 10)], 6), hunch=0.2)
        return JF, o
    if f < fs(52):   # raises it; the last swing takes the head
        sv = chop_val(f, SW3, recock=False) if f >= SW3 - 14 else 0.0
        o.update(yaw=y, arms='chop', swing=sv, hands=((-0.42, 1.0, 0.3),), hunch=0.2 + 0.15 * max(0.0, sv - 0.5), crouch=0.1 + 0.1 * max(0.0, sv - 0.5),
                 head_tilt=snapv(f, [(SW3 - 14, -6), (SW3, 12)], 4))
        return JF, o
    if f < 2420:     # winner: hatchet hanging at his side, looks down at what's left
        o.update(yaw=y, arms='hands', hands=((-0.42, 0.95, 0.3), (0.42, 0.85, 0.28)), head_tilt=snapv(f, [(fs(52), 10), (fs(52) + 10, 26)], 4), hunch=0.2)
        return JF, o
    PK, YK, FW = pickup_mark()
    if f >= PICKF: o['hat2'] = 1
    if f < 2452:     # walks over to Toby's left arm lying in the dirt
        p = path(f, [(2422, JF), (2450, PK)], lin); y2 = snapy(f, [(2420, YT), (2424, YK)], 5)
        o.update(yaw=y2, walk=1 if 2422 <= f < 2450 else 0, arms='hands', hands=((-0.42, 0.95, 0.3), (0.42, 0.85, 0.28)), head_tilt=18)
        return p, o
    if f < 2492:     # crouches, pulls the other hatchet out of the dead fist, stands up with one in each hand
        dn = smooth(ramp(f, 2452, 2466)) * (1 - smooth(ramp(f, 2474, 2488)))
        hl = tuple(lerp(a, b, dn) for a, b in zip((-0.42, 0.95, 0.3), to_local(PK, YK, add(FW, (0, 0.06, 0)))))
        o.update(yaw=YK, arms='hands', hands=(hl, (0.42, 0.85, 0.28)), crouch=0.55 * dn, hunch=0.2 + 0.4 * dn, head_tilt=18 + 14 * dn)
        if f >= PICKF: o['mdirL2'] = (0.0, -0.2, 1.0) if f < 2478 else None
        return PK, o
    if f < 2526:     # both hatchets up: his new favourite weapons
        u = smooth(ramp(f, 2492, 2502))
        o.update(yaw=snapy(f, [(2492, YK), (2496, YT)], 5), arms='hands', hands=(tuple(lerp(a, b, u) for a, b in zip((-0.42, 0.95, 0.3), (-0.5, 1.55, 0.3))), tuple(lerp(a, b, u) for a, b in zip((0.42, 0.85, 0.28), (0.5, 1.55, 0.3)))),
                 mdirR=(0.15, 1.0, 0.25) if u > 0.5 else None, mdirL2=(-0.15, 1.0, 0.25) if u > 0.5 else None, head_tilt=snapv(f, [(2492, 4), (2500, -4)], 4), head_turn=snapv(f, [(2500, -12), (2512, 12)], 6), hunch=0.15)
        return PK, o
    J2 = (1.0, 0.0, 12.0)
    if f < 2611:     # turns and walks off into the woods, a hatchet in each hand
        p = path(f, [(2534, PK), (2604, J2)], lin); y2 = snapy(f, [(2526, YT), (2530, yaw_to(PK, J2))], 6) if f < 2600 else 0
        o.update(yaw=y2, walk=1 if 2534 <= f < 2603 else 0, arms='hands', hands=((-0.42, 0.85, 0.28), (0.42, 0.85, 0.28)), head_tilt=6)
        return p, o
    if f < 2671:     # stops; looks back over his shoulder at the burning shack (the machete is still in there)
        o.update(yaw=0, arms='hands', hands=((-0.42, 0.85, 0.28), (0.42, 0.85, 0.28)), head_turn=snapv(f, [(2611, 0), (2618, 78)], 4), head_tilt=snapv(f, [(2611, 6), (2618, 0)], 4))
        return J2, o
    p = path(f, [(2680, J2), (2707, (1.0, 0.0, 13.3))], lin)
    o.update(yaw=0, walk=1 if f >= 2680 else 0, arms='hands', hands=((-0.42, 0.85, 0.28), (0.42, 0.85, 0.28)), head_turn=snapv(f, [(2671, 78), (2676, 0)], 4))
    return p, o
# ---- Ticci Toby ----
GUARD = ((-0.3, 1.05, 0.34), (0.32, 1.12, 0.36))
def _t(o, yaw, hl, hr):
    o['hands'] = (hl, hr); o['yaw'] = yaw; return o
def toby(f):
    o = {'hunch': 0.25, 'crouch': 0.15, 'hatL': 1, 'hatR': 1, 'head_roll': 0.0, 'mdirL': (-0.12, 0.8, 0.58), 'mdirR': (0.12, 0.8, 0.58)}
    if f >= TR: o['hatR'] = 0
    if f >= SW1: o['cutL'] = 1; o['hatL'] = 0
    if f >= SW2: o['cutR'] = 1
    if f >= SW3: o['cutN'] = 1
    for c in TICKS: o['head_roll'] += spike(f, c, (24 if TICKS.index(c) % 2 == 0 else -26), 9); o['head_turn'] = o.get('head_turn', 0) + spike(f, c, 14, 9)
    if f < 280: return None
    if f < 404:      # crouched behind a pine, peeking at Jason on the trail
        jp = jason(f)[0]; y = yaw_to(TH, jp)
        _t(o, y, (-0.22, 0.95, 0.32), (0.26, 1.25, 0.34)); o.update(crouch=0.35, hunch=0.4, head_tilt=snapv(f, [(280, -6), (312, 4)], 6), head_turn=o['head_turn'] + snapv(f, [(280, -20), (300, -34)], 5))
        o['head_roll'] += spike(f, 322, 18, 10)
        return TH, o
    if f < 440:      # steps out onto the trail
        p = path(f, [(404, TH), (436, TO)]); hd = heading(f, [(404, TH), (436, TO)])
        _t(o, snapy(f, [(404, yaw_to(TH, JF)), (408, hd if hd is not None else 200), (436, 180)], 5), (-0.3, 0.75, 0.15), (0.32, 0.78, 0.15)); o.update(walk=1 if f < 434 else 0, hunch=0.22)
        return p, o
    if f < 682:
        _t(o, 180, (-0.3, 0.75, 0.15), (0.32, 0.78, 0.15)); o.update(hunch=0.22, head_tilt=snapv(f, [(440, -4), (481, 6), (501, -2)], 4))
        if 511 <= f < 546:   # two hatchets: both up and out
            u = snapv(f, [(511, 0.0), (514, 1.0)], 4); o['hands'] = ((lerp(-0.3, -0.55, u), lerp(0.75, 1.6, u), lerp(0.15, 0.25, u)), (lerp(0.32, 0.58, u), lerp(0.78, 1.65, u), lerp(0.15, 0.25, u)))
            o['mdirL'] = (-0.4, 0.9, 0.2); o['mdirR'] = (0.4, 0.9, 0.2); o['crouch'] = 0.3 * u; o['head_tilt'] = -8
        if 546 <= f < 598:   # drags the edge across his own forearm; nothing
            ux = smooth(ramp(f, 556, 580))
            o['hands'] = ((-0.06, 1.12, 0.42), (lerp(0.26, -0.2, ux), 1.24, lerp(0.42, 0.5, ux))); o['mdirR'] = (-0.95, -0.1, 0.25); o['mdirL'] = (0.2, -0.3, 0.9)
            o['head_tilt'] = snapv(f, [(546, 18), (586, -4)], 4)
        if 598 <= f < 682:   # head twitches: tick, tick (shoulders jerk with it)
            o['hunch'] += sum(0.12 * spike(f, c, 1.0, 8) for c in TICKS[:3])
        if f >= 660: o['crouch'] = snapv(f, [(660, 0.15), (664, 0.4)], 4); o['hunch'] = 0.4
        return TO, o
    if f < 742:      # runs at him, hatchets up
        p = path(f, [(682, TO), (740, TA)], lin)
        hl, hr = run_hands(f); _t(o, 180, hl, hr); o['mdirL'] = (-0.1, 0.75, 0.65); o['mdirR'] = (0.1, 0.75, 0.65); o.update(run=1, hunch=0.42, crouch=0.15)
        return p, o
    if f < 843:      # chop: right hatchet into his shoulder; low chop: left hatchet into his leg
        s1 = strike(f, C1, 14, 6, 10); s2 = strike(f, C2, 14, 6, 10)
        hitS = to_local(TA, 180, (1.12, 1.62, 9.92), TSC); cockS = (0.34, 2.05, -0.12)
        hitL = to_local(TA, 180, (1.12, 0.78, 9.95), TSC); cockL = (-0.5, 1.4, -0.05)
        hr = tuple(lerp(g, (h if s1 >= 0 else c), abs(s1)) for g, h, c in zip(GUARD[1], hitS, cockS)) if f < C1 + 18 else GUARD[1]
        if C1 - 14 <= f < C1 - 5: hr = tuple(lerp(g, c, smooth(ramp(f, C1 - 14, C1 - 5))) for g, c in zip(GUARD[1], cockS))
        elif C1 - 5 <= f < C1: hr = arcl(cockS, hitS, easein(ramp(f, C1 - 5, C1)), 0.1, 0.25)
        hl = GUARD[0]
        if C2 - 14 <= f < C2 - 5: hl = tuple(lerp(g, c, smooth(ramp(f, C2 - 14, C2 - 5))) for g, c in zip(GUARD[0], cockL))
        elif C2 - 5 <= f < C2: hl = arcl(cockL, hitL, easein(ramp(f, C2 - 5, C2)), 0.0, 0.3)
        elif C2 <= f < C2 + 6: hl = hitL
        elif C2 + 6 <= f < C2 + 16: hl = tuple(lerp(h, g, smooth(ramp(f, C2 + 6, C2 + 16))) for h, g in zip(hitL, GUARD[0]))
        _t(o, 180, hl, hr)
        if C1 - 5 <= f < C1 + 16: o['mdirR'] = dir_local(180, unit(sub((1.25, 1.6, 9.55), to_world(TA, 180, hr, TSC))))
        if C2 - 5 <= f < C2 + 16: o['mdirL'] = dir_local(180, unit(sub((1.15, 0.55, 9.6), to_world(TA, 180, hl, TSC))))
        o.update(hunch=0.3 + 0.25 * max(0, s1) + 0.45 * max(0, s2), crouch=0.15 + 0.35 * max(0, s2), lean=0.1 * max(0, s1))
        return TA, o
    p = add(TA, (0, 0, 0.12))
    if f < 934:      # Jason drops to his knee; Toby laughs, head thrown back in snaps
        _t(o, 180, (-0.42, 1.5, 0.2), (0.45, 1.55, 0.2)); o['mdirL'] = (-0.3, 0.9, 0.1); o['mdirR'] = (0.3, 0.9, 0.1)
        if f >= 898: o['head_tilt'] = -26 + 10 * (1 if (f // 5) % 2 else 0); o['hunch'] = 0.05 + 0.08 * (1 if (f // 5) % 2 else 0); o['smile'] = 1
        return p, o
    if f < 1114:     # swings for his neck; caught; pulls; can't get it back
        hn = to_local(p, 180, grip_world(max(f, NK)), TSC); cock = (0.62, 1.55, -0.3)
        if f < 952: hr = tuple(lerp(g, c, smooth(ramp(f, 934, 952))) for g, c in zip((0.45, 1.55, 0.2), cock)); md = (0.6, 0.6, -0.5)
        elif f < NK: hr = tuple(lerp(c, h, easein(ramp(f, 952, NK))) for c, h in zip(cock, hn)); md = (0.7 * (1 - ramp(f, 952, NK)), 0.0, 1.0)
        else: hr = hn; md = None
        _t(o, 180, (-0.42, 1.3, 0.25), hr)
        o['mdirR'] = md if md else dir_local(180, NDIR)
        o.update(hunch=snapv(f, [(934, 0.25), (952, 0.1), (NK, 0.4), (fs(23), -0.15), (fs(24) + 10, 0.2)], 4), lean=0.0, head_tilt=snapv(f, [(934, -4), (NK, 8), (fs(23), -14), (fs(24), 4)], 4))
        if f >= fs(24): o['hands'] = ((-0.35, 1.75, 0.2), hr); o['mdirL'] = (-0.2, 0.95, 0.1)
        return p, o
    if f < UP:       # steps round to his side and buries the other hatchet in his back: again, and again
        q = path(f, [(1118, p), (1142, TS)]); y = snapy(f, [(1114, 180), (1118, 240), (1142, yaw_to(TS, (0.95, 0, 9.42)))], 5)
        hr = to_local(q, y, grip_world(f), TSC)
        bp = to_local(q, y, (1.0, 1.15, 9.32), TSC); cock = (-0.25, 2.15, 0.15)
        u = max([strike(f, c, 12, 5, 9) for c in BK] + [0.0]); un = min([strike(f, c, 12, 5, 9) for c in BK] + [0.0])
        hl = arcl(cock, bp, u, 0.15, 0.2) if u > 0 else tuple(lerp(c, e, -un / 0.15) for c, e in zip(cock, (-0.3, 2.3, 0.0)))
        if f < 1150: hl = tuple(lerp(a, b, smooth(ramp(f, 1118, 1150))) for a, b in zip((-0.35, 1.75, 0.2), cock))
        _t(o, y, hl, hr); o['mdirR'] = dir_local(y, NDIR)
        o['mdirL'] = dir_local(y, unit(sub((1.0, 1.0, 9.38), to_world(q, y, hl, TSC)))) if u > 0.3 else (0.0, 0.8, 0.6)
        o.update(walk=1 if 1119 <= f < 1141 else 0, hunch=0.3 + 0.35 * max(0, u), crouch=0.1 + 0.1 * max(0, u), head_tilt=8 + 10 * max(0, u))
        if f >= fs(28): o['head_tilt'] = snapv(f, [(fs(28), 8), (fs(28) + 10, -6)], 4); o['head_turn'] = o.get('head_turn', 0) + snapv(f, [(fs(28), 0), (fs(28) + 10, 30)], 4)
        return q, o
    if f < fs(31):   # lifted off his feet, hanging from the hatchet
        hw = lift_world(f); hp_ = hang_pos(hw, 180); u = smooth(ramp(f, UP, UP + 26))
        q = tuple(lerp(a, b, u) for a, b in zip(TS, hp_)); y = ylerp(270, 180, u)
        if u >= 1: q = hp_
        sw = math.sin((f - UP) * 0.22) * (1 if f > UP + 20 else 0)
        _t(o, y, (-0.42 + 0.08 * sw, 1.05 + 0.15 * sw, 0.35), to_local(q, y, hw, TSC)); o['mdirR'] = (0.0, 1.0, -0.15); o['mdirL'] = (-0.3, -0.6, 0.6)
        o.update(hunch=0.05, crouch=0.0, head_tilt=-28, kick=0.25 * max(0, sw) if u >= 1 else 0, smile=1 if f > fs(30) + 20 else 0)
        o['head_turn'] = o.get('head_turn', 0) + 10 * sw
        return q, o
    if f < SLAM:     # swung round through the air into the pine
        ang, u = swing_state(f); r_ = lerp(math.dist((JF[0], JF[2]), (hang_pos(LIFT1, 180)[0], hang_pos(LIFT1, 180)[2])), 1.02, u)
        q = add(JF, fwd(ang), r_); q = (q[0], lerp(hang_pos(LIFT1, 180)[1], 0.5, u) + 0.12 * math.sin(math.pi * u), q[2]); y = ang + 180
        _t(o, y, (-0.55, 1.4, 0.0), THANG); o['mdirR'] = (0.0, 1.0, -0.15); o['mdirL'] = (-0.8, 0.4, -0.3)
        o.update(hunch=-0.1, head_tilt=-20, kick=0.3, lean=-0.1)
        return q, o
    if f < 1480:     # smashed into the trunk, slides down it
        u = smooth(ramp(f, SLAM + 4, 1472)); q = (TI[0], lerp(0.5, 0.0, u), TI[2]); y = YSL + 180
        _t(o, y, (-0.62, 1.55 - 0.4 * u, -0.05), (0.6, 1.6 - 0.45 * u, -0.05)); o['mdirR'] = (0.6, 0.6, -0.3); o['mdirL'] = (-0.6, 0.6, -0.3)
        o.update(hunch=snapv(f, [(SLAM, -0.25), (SLAM + 6, -0.05)], 3), head_tilt=snapv(f, [(SLAM, -32), (SLAM + 8, 10)], 3), crouch=0.7 * u, head_turn=o.get('head_turn', 0) + spike(f, SLAM + 2, -30, 12))
        return q, o
    yk = YSL + 90
    if f < GETUP:    # kneeling at the foot of the tree, folds over backwards, way too far
        bend = snapv(f, [(1480, 0.1), (1490, -1.15)], 6)
        _t(o, yk, (-0.45, 0.5, -0.35), (0.45, 0.48, -0.35)); o['mdirR'] = (0.2, -0.9, -0.3); o['mdirL'] = (-0.2, -0.9, -0.3)
        o.update(kneel=1.0, crouch=0.0, hunch=bend, head_tilt=snapv(f, [(1480, 0), (1490, -45)], 6))
        return TK, o
    yf = yaw_to(TK, JF)
    if f < 1628:     # snaps upright in one move; faces Jason; twitching; smiling under the guard
        up = snapv(f, [(GETUP, 0.0), (GETUP + 1, 1.0)], 3)
        _t(o, ylerp(yk, yf, up), GUARD[0], GUARD[1]); o.update(kneel=1 - up, hunch=lerp(-1.15, 0.25, up), head_tilt=lerp(-45, -2, up))
        if 1571 <= f < 1592:
            for c in (1572, 1577, 1583, 1588): o['head_roll'] += spike(f, c, 20 if c % 2 else -22, 5); o['head_turn'] = o.get('head_turn', 0) + spike(f, c, -16, 5)
        if f >= 1595: o['smile'] = 1; o['head_roll'] += snapv(f, [(1595, 0.0), (1600, 18.0)], 4); o['head_tilt'] = 6
        return TK, o
    if f < CATCHF + 24:   # circles round to his blind side and throws the right hatchet; holds the follow-through through the slow motion
        a0 = yaw_to(JF, TK); aT = yaw_to(JF, TT)
        pts = [(1636, TK), (1646, add(JF, fwd(a0 - 25), 2.0)), (1662, add(JF, fwd((a0 + aT) / 2 - 10), 2.9)), (1680, TT)]
        q = path(f, pts, lin); hd = heading(f, pts)
        yt = yaw_to(TT, JF)
        y = hd if (hd is not None and 1636 <= f < 1680) else (yf if f < 1636 else yt)
        if f < 1680:
            hl, hr = run_hands(f) if 1636 <= f else (GUARD[0], GUARD[1]); _t(o, y, hl, hr); o.update(run=1 if 1636 <= f < 1680 else 0, hunch=0.42)
            o['mdirL'] = (-0.1, 0.75, 0.65); o['mdirR'] = (0.1, 0.75, 0.65)
        else:
            cock = (0.34, 1.95, -0.38); rel = (0.12, 1.5, 0.62)
            hr = tuple(lerp(g, c, smooth(ramp(f, 1680, 1689))) for g, c in zip((0.3, 1.08, 0.2), cock)) if f < 1689 else arcl(cock, rel, easein(ramp(f, 1689, TR)), 0.15, 0.1)
            _t(o, yt, (-0.4, 1.1, 0.25), hr); o['mdirR'] = (0.0, 0.7, -0.7) if f < TR else (0.0, 0.0, 1.0)
            o.update(hunch=0.15 if f < TR else 0.45, lean=0.0, head_tilt=-4 if f < TR else 8)
            if f >= CATCHF: o['hands'] = ((-0.4, 1.1, 0.25), (0.32, 1.0, 0.3)); o['hunch'] = 0.25
        return q, o
    yt = yaw_to(TT, JF)
    if f < 1880:
        _t(o, yt, (-0.32, 1.95, 0.12), (0.32, 1.0, 0.3)); o['mdirL'] = (0.0, 0.8, -0.6); o.update(hunch=0.25, head_tilt=-2)
        return TT, o
    if f < 1914:     # charges, the left hatchet up over his head
        q = path(f, [(1880, TT), (1912, TA3)], lin); ph = f * 0.65
        hl, hr = run_hands(f, True); _t(o, yt, hl, hr); o['mdirL'] = (0.0, 0.8, -0.6); o.update(run=1, hunch=0.42)
        return q, o
    if f < fs(46):   # mid-chop the left arm comes off; looks at it; keeps coming; the right arm comes off
        q = TA3
        if f >= 2011: q = path(f, [(2014, TA3), (2034, add(JF, fwd(YT), 1.05))], smooth)
        hl = tuple(lerp(a, b, smooth(ramp(f, 1914, SW1))) for a, b in zip((-0.28, 2.0, 0.1), (-0.32, 2.15, -0.15)))
        hr = (0.32, 1.1, 0.3)
        if f >= 2011: hr = tuple(lerp(a, b, smooth(ramp(f, 2014, 2034))) for a, b in zip((0.32, 1.1, 0.3), (0.18, 1.45, 0.6)))
        _t(o, yt, hl, hr); o['mdirL'] = (0.0, 0.7, -0.7)
        o.update(walk=1 if 2014 <= f < 2033 else 0, hunch=snapv(f, [(1914, 0.25), (SW1, 0.05), (SW1 + 6, 0.35), (2011, 0.2)], 3),
                 head_tilt=snapv(f, [(1914, -6), (SW1 + 8, 30), (1990, 34), (2011, 0)], 4), head_turn=o.get('head_turn', 0) + snapv(f, [(1914, 0), (SW1 + 8, -40), (2011, 0)], 4))
        if f >= SW2: o['hunch'] = snapv(f, [(SW2, 0.05), (SW2 + 6, 0.3)], 3); o['head_turn'] = o.get('head_turn', 0) + snapv(f, [(SW2, 0), (SW2 + 8, 35), (2100, 0)], 4)
        return q, o
    q = add(JF, fwd(YT), 1.05)
    if f < SW3:      # no arms; just stands there twitching: tick, tick
        _t(o, yt, (-0.3, 0.8, 0.2), (0.3, 0.8, 0.2)); o.update(hunch=0.22, head_tilt=snapv(f, [(2107, 2), (2170, -4)], 6))
        o['hunch'] += sum(0.14 * spike(f, c, 1.0, 8) for c in TICKS[3:])
        return q, o
    # the head comes off; the body stands a beat, drops to its knees, falls flat
    _t(o, yt, (-0.3, 0.8, 0.2), (0.3, 0.8, 0.2))
    kn = smooth(ramp(f, SW3 + 12, SW3 + 22)); fall = smooth(ramp(f, SW3 + 32, SW3 + 46))
    o.update(hunch=0.2, kneel=kn * (1 - fall), pitch=-86 * fall, head_tilt=0)
    q = add(q, fwd(yt), -0.12 * fall); q = (q[0], 0.14 * fall, q[2])
    return q, o
# ---- the Rake, still pinned to the floor of the burning shack (opening) ----
def rake(f):
    if not (89 <= f < 135): return None
    a1 = math.sin(f * 0.35); a2 = math.sin(f * 0.35 + 2.0)
    o = {'yaw': YPIN, 'pitch': 90, 'hunch': -0.55, 'crouch': 0.0, 'hands': ((-0.5, 1.75 + 0.2 * a1, 0.12), (0.5, 1.75 + 0.2 * a2, 0.12)), 'head_tilt': -70,
         'head_turn': 8 * math.sin(f * 0.2), 'broken': 1.0, 'mouth': 1 if (f // 12) % 3 else 0, 'cuts': 1, 'twitch': 1}
    return RPIN, o
_RAW = {}
def raw_actors(f):
    if f not in _RAW:
        out = []; ox = SX['shack']
        for fn, who in ((jason, 'jason'), (toby, 'toby'), (rake, 'rake')):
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
def smooth_jumps(a, f):
    """No 2-frame pops: when a pose value (or the position) jumps between two frames, ease from the old value over ~12 frames."""
    o = dict(a['opts']); a = dict(a)
    for k in list(SMK) + ['pos']:
        for j in range(f, f - SMN, -1):
            pa, ca = _who(j - 1, a['who']), _who(j, a['who'])
            if not pa or not ca: break
            if k == 'pos':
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
            if _jump(pa['opts'], ca['opts']) and a['who'] in ('jason', 'toby'):   # the stabs are authored frame by frame
                a = dict(a); o = dict(a['opts']); po = pa['opts']
                o['arms_prev'] = po.get('arms', 'hands' if a['who'] == 'rake' else 'hang'); o['hands_prev'] = po.get('hands')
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

def toss(f, f0, p0, v, spin, rest=(0.0, None, 0.0), g=9.8, floor=0.05):
    """A cut-off part thrown from p0 with velocity v (m/s): flies, lands, slides a little, settles into its rest rotation (deg)."""
    t = (f - f0) / 30.0; vy = v[1]
    tl = (vy + math.sqrt(vy * vy + 2 * g * max(0.0, p0[1] - floor))) / g; tt = min(t, tl)
    sl = 0.18 * (1 - math.exp(-max(0.0, t - tl) * 5))
    hv = math.hypot(v[0], v[2]) or 1.0
    x = p0[0] + v[0] * tt + v[0] / hv * sl; z = p0[2] + v[2] * tt + v[2] / hv * sl
    y = p0[1] + vy * tt - 0.5 * g * tt * tt if t < tl else floor + 0.05 * abs(math.sin(min(1.0, (t - tl) / 0.25) * math.pi)) * (1 - min(1.0, (t - tl) / 0.25))
    rf = tuple(s * tt for s in spin); u = smooth(ramp(t, tl, tl + 0.2))
    rot = tuple(lerp(r, (r if rv is None else rv), u) for r, rv in zip(rf, rest))
    return (x, max(floor, y), z), rot, t >= tl
def _tpose(f):
    r = toby(f); return (r[0], r[1]['yaw']) if r else (TA3, 0.0)
def parts(f):
    """Where the cut-off parts are (shack-local) this frame."""
    out = {}
    if f >= SW1:
        q, y = _tpose(SW1); p0 = to_world(q, y, (-0.2, 1.72, 0.0), TSC)
        v = add(add((0, 1.2, 0), side(YT), -1.4), fwd(YT), 0.7)
        p, r, landed = toss(f, SW1, p0, v, (-420.0, 260.0, 90.0), rest=(-90.0, None, 0.0))
        out['armL'] = {'pos': p, 'rot': r, 'landed': landed, 'nohat': 1 if f >= PICKF else 0}
    if f >= SW2:
        q, y = _tpose(SW2); p0 = to_world(q, y, (0.2, 1.6, 0.0), TSC)
        v = add(add((0, 1.1, 0), side(YT), 1.4), fwd(YT), 0.7)
        p, r, landed = toss(f, SW2, p0, v, (380.0, -300.0, -60.0), rest=(-90.0, None, 0.0))
        out['armR'] = {'pos': p, 'rot': r, 'landed': landed}
    if f >= SW3:
        q, y = _tpose(SW3 - 1); a = A('toby', toby(SW3 - 1)[1], q); hp = head(a)
        v = add(add((0, 2.2, 0), side(YT), -0.9), fwd(YT), 1.0)
        p, r, landed = toss(f, SW3, (hp[0], hp[1], hp[2]), v, (520.0, 140.0, -200.0), rest=(-60.0, None, 0.0), floor=0.13)
        out['thead'] = {'pos': p, 'rot': r, 'landed': landed}
    if TR <= f < CATCHF:   # the thrown hatchet, end over end, in slow motion
        p0 = to_world(TT, yaw_to(TT, JF), (0.12, 1.5, 0.62), TSC); u = ramp(f, TR, CATCHF)
        p = tuple(lerp(a, b, u) for a, b in zip(p0, CP)); p = (p[0], p[1] + 0.22 * math.sin(math.pi * u), p[2])
        out['flyhat'] = {'pos': p, 'dir': unit(sub(CP, p0)), 'spin': 360.0 * 3.25 * u}
    return out
def fx_points(f):
    PROPT.clear()
    pr = parts(f)
    if 'flyhat' in pr: PROPT['hatchet'] = pr['flyhat']['pos']
    for k, nm in (('armL', 'armL'), ('armR', 'armR'), ('thead', 'head')):
        if k in pr: PROPT[nm] = pr[k]['pos']
    return pr
def fx(f, sid, Cm):
    S_ = SID[sid]; ox = SX['shack']; o = {}; cards = []
    acts = actors(f, sid); pr = fx_points(f)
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
    # the shack keeps burning behind everything; the machete is still in the Rake; the door hangs open
    o['door'] = 96.0; o['fire'] = 1.0; o['lantern'] = 9.0; o['lampdim'] = 0.25; o['moonin'] = 0.7; o['trail'] = 0
    pp, pd = pin_pts(); o['mprop'] = {'pos': W(pp), 'dir': pd, 'roll': 0.3, 'bloody': 1}
    for k in ('flyhat', 'armL', 'armR', 'thead'):
        if k in pr: o[k] = dict(pr[k], pos=W(pr[k]['pos']))
    # blood: one spray emitter at a time (the latest wound), pools on the ground
    ev = None
    for c, pos, out, spd, ln in ((C1, (1.2, 1.62, 9.62), (0.2, 0.5, 0.6), 2.2, 16), (C2, (1.12, 0.55, 9.62), (0.1, 0.2, 0.6), 1.6, 14),
                                 (BK[0], (1.0, 1.15, 9.3), (0.3, 0.5, -0.5), 2.0, 14), (BK[1], (1.0, 1.12, 9.3), (0.3, 0.5, -0.5), 2.0, 14), (BK[2], (1.0, 1.1, 9.3), (0.3, 0.5, -0.5), 2.0, 14),
                                 (566, to_world(TO, 180, (-0.06, 1.1, 0.42), TSC), (0.0, -0.2, 0.2), 0.5, 26)):
        if c <= f < c + ln: ev = {'pos': W(pos), 't': (f - c) / 30.0, 'seed': c % 7, 'spd': spd, 'out': out}
    for c, k, dx, spd, ln in ((SW1, 'L', -0.2, 2.6, 22), (SW2, 'R', 0.2, 2.6, 22), (SW3, 'N', 0.0, 3.2, 40)):
        if c <= f < c + ln:
            q, y = _tpose(c); p = to_world(q, y, (dx, 1.58 if k != 'N' else 1.72, 0.0), TSC)
            ev = {'pos': W(p), 't': (f - c) / 30.0, 'seed': c % 9, 'spd': spd, 'out': (0.0, 1.0, 0.0) if k == 'N' else add(side(YT), (0, 0.6, 0), -1 if k == 'L' else 1)}
    if ev: o['blood'] = ev
    pools = []
    if f >= C2: pools.append([ox + 1.1, 0.0, 9.7, 0.06 + 0.12 * smooth(ramp(f, C2, C2 + 90))])
    if f >= BK[0]: pools.append([ox + 0.9, 0.0, 9.25, 0.08 + 0.16 * smooth(ramp(f, BK[0], BK[0] + 120))])
    if f >= SW1:
        tq = add(JF, fwd(YT), 0.78); pools.append([ox + tq[0], 0.0, tq[2], 0.1 + 0.4 * smooth(ramp(f, SW1, SW3 + 90))])
    o['pool'] = pools[:3]
    ja = at('jason'); ta = at('toby')
    # cards
    tag('tag_nomach', 248, 279, 0, -0.32, 0.8, 1.6, roll=3)
    tag('name_jason', 350, 391, 0, -0.3, 0.86, 1.6, roll=3)
    tag('tag_vs', 393, 418, 0.0, 0.3, 0.42, 1.0, roll=-6)
    tag('name_toby', 421, 455, 0, -0.32, 0.86, 1.6, roll=-3)
    tag('tag_nopain', 552, 596, 0, 0.3, 0.75, 1.6, roll=4)
    tag('tag_blind', 1662, 1714, 0, -0.3, 0.8, 1.6, roll=-3)
    tag('tag_weapon', 1830, 1878, 0, 0.32, 0.8, 1.6, roll=3)
    tag('winner', 2386, 2431, 0, 0.3, 0.7, 1.0)
    tag('tag_weapon', 2462, 2524, 0, -0.3, 0.8, 1.6, roll=-3)
    tag('tag_fair', 2550, 2609, 0, 0.32, 0.8, 1.6, roll=-4)
    tag('tag_comment', 2673, 2708, 0, 0.3, 0.85, 1.6, roll=3)
    for c in TICKS: burst(c, 'fx_tick', ta and [ta[0], ta[1] + 0.25, ta[2]], 0.45, 0.35, 9)
    burst(C1, 'fx_chop', W((1.2, 1.7, 9.6)), 0.7, 0.4, 12)
    burst(C2, 'fx_hack', W((1.12, 0.7, 9.6)), 0.6, 0.4, 12)
    burst(902, 'fx_haha', ta and [ta[0], ta[1] + 0.3, ta[2]], 0.6, 0.3, 14)
    burst(NK, 'fx_catch', W((0.98, 1.4, 9.9)), 0.55, 0.3, 12)
    for c in BK: burst(c, 'fx_chunk', W((1.0, 1.35, 9.3)), 0.55, 0.4, 10)
    burst(SLAM, 'fx_slam', W(add(TI, (0, 1.2, 0))), 0.9, 0.4, 14)
    burst(1490, 'fx_crunch', W(add(TK, (0, 0.8, 0))), 0.6, 0.3, 12)
    burst(1724, 'fx_whirr', PROPT.get('hatchet') and W(PROPT['hatchet']), 0.4, 0.2, 14)
    burst(CATCHF, 'fx_catch', W(CP), 0.5, 0.3, 12)
    burst(SW1, 'fx_slice', W(to_world(TA3, YT + 180, (-0.25, 1.5, 0.0), TSC)), 0.75, 0.4, 12)
    if 'armL' in pr: burst(SW1 + 22, 'fx_thud', W(add(pr['armL']['pos'], (0, 0.35, 0))), 0.5, 0.2, 12)
    burst(SW2, 'fx_slash', W(to_world(TA3, YT + 180, (0.25, 1.5, 0.0), TSC)), 0.75, 0.4, 12)
    burst(SW3, 'fx_shlick', ta and [ta[0], ta[1], ta[2]], 0.8, 0.4, 14)
    if cards: o['cards'] = cards
    return o


def _segd(p1, q1, p2, q2):
    d1 = [q1[i] - p1[i] for i in range(3)]; d2 = [q2[i] - p2[i] for i in range(3)]; r = [p1[i] - p2[i] for i in range(3)]
    a = sum(x * x for x in d1); e = sum(x * x for x in d2); f_ = sum(d2[i] * r[i] for i in range(3)); c = sum(d1[i] * r[i] for i in range(3)); b = sum(d1[i] * d2[i] for i in range(3))
    den = a * e - b * b; s_ = clamp((b * f_ - c * e) / den) if den > 1e-9 else 0.0; t_ = (b * s_ + f_) / e if e > 1e-9 else 0.0
    if t_ < 0: t_ = 0.0; s_ = clamp(-c / a) if a > 1e-9 else 0.0
    elif t_ > 1: t_ = 1.0; s_ = clamp((b - c) / a) if a > 1e-9 else 0.0
    return math.dist([p1[i] + d1[i] * s_ for i in range(3)], [p2[i] + d2[i] * t_ for i in range(3)])
NO_SOLVE = {'s01', 's02', 's26', 's43', 's44'}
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
            T = target(k[1], acts, ox, pts); az = k[2]
            who = k[1][0] if isinstance(k[1], tuple) and isinstance(k[1][0], str) and k[1][0] in ('jason', 'toby') else None
            ta = next((a for a in acts if a['who'] == who), None) if who else None
            dist = k[4]
            fov = k[5] if len(k) > 5 else 40
            vis = lambda d_: 2 * d_ * math.tan(math.radians(fov) / 2)
            if ta is not None:     # a person shot: at least head-and-shoulders in frame, never from behind them
                need = 0.95 if k[1][1] > 1.3 else 1.9
                dist = max(dist, need / (2 * math.tan(math.radians(fov) / 2)))
                ot = next((a for a in acts if a['who'] != who and a['who'] in ('jason', 'toby')), None)
                if ot is not None and math.hypot(ot['x'] - ta['x'], ot['z'] - ta['z']) < 1.6:
                    # melee: frame both fighters from the side of the line between them
                    mx, mz = (ot['x'] + ta['x']) / 2, (ot['z'] + ta['z']) / 2
                    ln = math.degrees(math.atan2(ot['x'] - ta['x'], ot['z'] - ta['z']))
                    c1, c2 = ln + 90, ln - 90
                    base = min((c1, c2), key=lambda c_: abs((c_ - k[2] + 180) % 360 - 180))
                    dist = max(dist, 2.3 / (2 * math.tan(math.radians(fov) / 2)))
                    hy = max(1.0, min(k[1][1], 1.45))
                    new.append((k[0], [(who, hy), (ot['who'], hy)], base, clamp(k[3], -6, 18), dist) + tuple(k[5:])); continue
            el = clamp(k[3], -12, 28) if ta is not None else k[3]
            best = None
            for off in (0, 15, -15, 30, -30, 45, -45, 60, -60, 80, -80, 100, -100, 130, -130, 160, -160, 180):
                p = campos((0, 0, k[2] + off, el, dist), T)
                if ta is not None:
                    yw = ta['opts'].get('yaw', 0); dd = (k[2] + off - yw + 180) % 360 - 180
                    if abs(dd) > 75: continue
                if not _blocked(p, T, pts, acts): best = k[2] + off; break
            if best is None and ta is not None: best = ta['opts'].get('yaw', 0) + 25
            az = best if best is not None else k[2]
            new.append((k[0], k[1], az, el, dist) + tuple(k[5:]))
        CAM[sid] = new
def state(f, sid):
    s = SID[sid]; Cm = cam_at(f, sid); d = math.dist(Cm['pos'], Cm['look'])
    return {'sid': sid, 'set': s[3], 'cam': Cm, 'dof': {'focus': d, 'cinf': 0}, 'actors': actors(f, sid), 'fx': fx(f, sid, Cm)}
if __name__ == '__main__':
    fix_cam_keys()
    frames = []
    for f in range(TOTAL):
        S_ = shot_at(f); r = {'f': f, **state(f, S_[0])}; i = SHOTS.index(S_); XF = S_[4]
        if XF and i < len(SHOTS) - 1 and f > S_[2] - XF: w = (f - (S_[2] - XF)) / (XF + 1.0); r['blend'] = {'w': w, **state(f, SHOTS[i + 1][0])}
        frames.append(r)
    os.makedirs(os.path.join(H, 'data'), exist_ok=True)
    json.dump(frames, open(os.path.join(H, 'data', 'frames.json'), 'w'))
    print('frames', len(frames))
