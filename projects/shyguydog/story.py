"""SCP-096 vs Smile Dog: shot timeline -> data/frames.json for the Blender 3D driver.
Timed to work/voice_tight.wav (84.8 s; word frames in work/words_aligned.json) -> 2543 frames @ 30 fps. World coords: three.js Y-up metres.
Mirror over the dresser (1.5, 1.78, -2.97); 096 lurks in the front-right corner; Smile Dog starts on the bed; lamp + cord on the nightstand.
Sets: 'stage' (x 0: two card wheels at x -1.75 / +1.75, z -3.6; VS platforms at x -1.6 / +1.6, z -0.6),
      'house' (x 120: bedroom x -3..3, z -3..3; bed along the left wall x -2.9..-1.7, z -2.4..-0.4 (foot at +z);
               dresser (1.5, -2.7) top y 1.0; wardrobe x 2.45..3.05, z -2.45..-1.25 (doors face -x); desk (-2.6, 1.6);
               window in the back wall x -1..0.4; door in the right wall x 3, z -0.5..0.5; hallway x 3..12).
Every clause gets a story action and a camera move. Shot changes are moving dissolves; Slender's teleports are glitch flashes."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); TOTAL = 2543
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(f, a, b): return clamp((f - a) / float(b - a))
def smooth(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def easeout(t): t = clamp(t); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def L3(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]
SX = {'stage': 0, 'house': 120, 'reel': -120}
KID, ADULT, JEFF, TALL = 0.49, 0.65, 0.58, 1.5

KID = 0.49
SHOTS = [  # id, first, last, set, dissolve frames into the next shot
    ('s01', 0, 61, 'reel', 4), ('s02', 62, 122, 'reel', 4), ('s03', 123, 180, 'reel', 3), ('s03b', 181, 217, 'reel', 3), ('s04', 218, 268, 'stage', 3), ('s05', 269, 295, 'stage', 3),
    ('s06', 296, 335, 'stage', 4), ('s07', 336, 395, 'stage', 4), ('s08', 396, 431, 'stage', 3), ('s09', 432, 510, 'stage', 3), ('s10', 511, 537, 'stage', 4),
    ('s11', 538, 617, 'stage', 4), ('s12', 618, 676, 'stage', 4), ('s13', 677, 737, 'stage', 3), ('s14', 738, 795, 'stage', 6),
    ('s15', 796, 855, 'house', 4), ('s16', 856, 896, 'house', 4), ('s17', 897, 961, 'house', 4), ('s18', 962, 1029, 'house', 3), ('s19', 1030, 1076, 'house', 4),
    ('s20', 1077, 1132, 'house', 3), ('s21', 1133, 1173, 'house', 3), ('s22', 1174, 1235, 'house', 0), ('s23', 1236, 1282, 'house', 3), ('s24', 1283, 1327, 'house', 3),
    ('s25', 1328, 1387, 'house', 3), ('s26', 1388, 1432, 'house', 3), ('s27', 1433, 1461, 'house', 3), ('s28', 1462, 1520, 'house', 3), ('s29', 1521, 1572, 'house', 3),
    ('s30', 1573, 1601, 'house', 3), ('s31', 1602, 1633, 'house', 3), ('s32', 1634, 1693, 'house', 3), ('s33', 1694, 1719, 'house', 3), ('s34', 1720, 1782, 'house', 4),
    ('s35', 1783, 1861, 'house', 4), ('s36', 1862, 1915, 'house', 3), ('s37', 1916, 1958, 'house', 3), ('s38', 1959, 1994, 'house', 3), ('s39', 1995, 2078, 'house', 3),
    ('s40', 2079, 2132, 'house', 4), ('s41', 2133, 2190, 'house', 3), ('s42', 2191, 2252, 'house', 3), ('s43', 2253, 2330, 'house', 4), ('s44', 2331, 2382, 'house', 3),
    ('s45', 2383, 2432, 'house', 3), ('s46', 2433, 2488, 'house', 4), ('s47', 2489, 2542, 'house', 0)]
SID = {s[0]: s for s in SHOTS}
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]
WR, WB = (-1.05, 3.0, -3.85), (1.05, 3.0, -3.85)
RC = (0, 3.2, 0)
CLK = (-1.35, 0.68, -2.65)
MIRROR = (1.5, 1.78, -2.97)
WIN = (-0.3, 1.6, -2.97)
CORNER = (2.45, 2.55)      # 096 facing into the front-right corner
BEDSIDE = (-1.25, -0.55)   # where 096 lands after crossing the room
DOGBED = (-2.15, 1.06, -1.3)   # standing ON the quilt (quilt top 1.05)
KIDHEAD = (-2.3, 1.0, -1.95)
BED_LIE = (-2.3, 0.88, -1.0)
CORD = (-1.12, 0.06, -2.9)
SLAMP = (-1.3, 0.0, -0.4)  # 096's spot for the slams (facing the left wall)
RIPP = (-0.3, 0.0, -0.9)
DOGCORD = (-0.62, -2.38)    # dog sits sideways at the wall, biting the cord by the lamp   # where he rips the dog (near the window)
def K(f, t, az, el, d, fov=44, roll=0.0, ease='smooth', dy=-0.08): return (f, t, az, el, d, fov, roll, ease, dy)
CAM = {
  's01': [K(0, (0, 3.45, 0), 0, 0, 7.9, 44, 0, 'linear', 0), K(61, (0, 3.5, 0), 1.5, 0, 7.2, 44, 0, 'smooth', 0)],
  's02': [K(62, (0, 2.85, 0), -2, 0, 6.6, 44, 0, 'linear', 0), K(122, (0, 2.9, 0), 0, 0, 7.3, 44, 0, 'smooth', 0)],
  's03': [K(123, RC, 0, 0, 7.8, 44, 0, 'linear', 0), K(180, RC, -1.5, 0, 6.9, 44, 0, 'smooth', 0)],
  's03b': [K(181, (0, 4.4, 0), 0, 0, 4.6, 42, 0, 'easeout', 0), K(197, (0, 4.4, 0), 0, 0, 4.2, 42, 0, 'smooth', 0), K(205, (0, 2.0, 0), 0, 0, 4.4, 42, 0, 'easeout', 0), K(217, (0, 2.0, 0), 0, 0, 3.8, 42, 0, 'smooth', 0)],
  's04': [K(218, WR, 0, 0, 2.7, 40, 0, 'easeout'), K(234, WR, 0, 0, 2.4, 40, 0), K(250, ['shy', (-1.6, 1.2, -0.6)], 6, 4, 3.8, 44, 0, 'easeout'), K(268, 'shy', 8, 2, 3.0, 42, 0)],
  's05': [K(269, [(-1.6, 1.6, -0.6), (1.6, 1.6, -0.6)], 0, 4, 5.6, 46, 0, 'easeout'), K(287, [(-1.6, 1.6, -0.6), (1.6, 1.6, -0.6)], 0, 4, 5.3, 46, 0, 'linear'), K(295, (0, 1.9, -1.2), 0, 3, 2.6, 42, 0, 'easeout')],
  's06': [K(296, WB, 0, 0, 2.4, 40, 0, 'easeout'), K(312, 'dog', -25, 6, 2.6, 44, 2.5), K(335, 'dog', -10, 2, 1.8, 40, -2)],
  's07': [K(336, 'shy', 35, 4, 3.2, 44, 2.5, 'easeout'), K(370, 'shy', 20, 2, 2.6, 42, -2.5), K(395, 'shy', 10, 0, 2.2, 40, 2)],
  's08': [K(396, 'shy', -20, 8, 1.6, 38, -2.5, 'easeout'), K(431, 'shy', -8, 4, 1.3, 36, 2.5)],
  's09': [K(432, 'shy', 0, 2, 2.4, 42, 2.5, 'easeout'), K(470, 'shy', 0, 0, 1.4, 38, -2.5), K(486, 'shy', 4, -2, 1.05, 40, 3, 'easeout'), K(510, 'shy', 0, -4, 1.2, 44, -2)],
  's10': [K(511, 'shy', 70, 4, 3.6, 48, -4, 'easeout'), K(537, 'shy', 25, 2, 2.9, 46, 3)],
  's11': [K(538, 'dog', -35, 6, 2.2, 42, -2.5, 'easeout'), K(580, 'dog', -15, 4, 1.8, 40, 2.5), K(617, 'dog', -5, 2, 1.5, 38, -2)],
  's12': [K(618, 'dog', -10, 2, 1.5, 40, 2.5, 'easeout'), K(650, 'dog', -22, 0, 1.25, 38, -2.5), K(676, 'dog', -30, 0, 1.15, 38, 2)],
  's13': [K(677, 'you', 0, 6, 1.7, 42, -2.5, 'easeout'), K(705, ['you', 'dog'], -15, 8, 3.2, 46, 2.5), K(737, ['you', 'dog'], -25, 6, 3.0, 46, -2)],
  's14': [K(738, ['you', 'shy'], 20, 8, 3.6, 46, 2.5, 'easeout'), K(760, ['you', 'shy'], 28, 6, 3.4, 46, -2.5), K(776, 'shy', 15, 0, 1.4, 40, 3, 'easeout'), K(795, 'shy', 5, -2, 1.1, 42, -2)],
  's15': [K(796, CLK, 30, 6, 0.75, 36, 0, 'linear'), K(855, ['you', CLK], 40, 26, 2.4, 44, 0, 'smooth')],
  's16': [K(856, KIDHEAD, 150, 55, 0.95, 40, 2.5, 'easeout'), K(896, KIDHEAD, 165, 62, 0.8, 38, -2.5)],
  's17': [K(897, [KIDHEAD, DOGBED], 70, 18, 2.0, 44, -2.5, 'easeout'), K(930, [KIDHEAD, DOGBED], 85, 14, 1.8, 44, 2.5), K(961, (-2.2, 1.05, -1.75), 100, 12, 1.3, 40, -2)],
  's18': [K(962, (-2.2, 1.05, -1.8), 120, 10, 1.1, 40, 2.5, 'easeout'), K(1000, (-2.25, 1.0, -1.85), 135, 20, 0.95, 38, -2.5), K(1029, KIDHEAD, 150, 40, 0.8, 38, 2)],
  's19': [K(1030, 'dog', 150, 8, 1.3, 40, -2.5, 'easeout'), K(1053, 'dog', 165, 4, 1.05, 38, 2.5), K(1076, 'dog', 175, 2, 0.95, 38, -2)],
  's20': [K(1077, KIDHEAD, 110, 30, 1.6, 44, 2.5, 'easeout'), K(1105, (-0.4, 1.4, -2.4), 60, 12, 3.4, 46, -2.5), K(1132, MIRROR, 25, 4, 2.6, 42, 2)],
  's21': [K(1133, MIRROR, 18, 2, 2.0, 40, -2.5, 'easeout'), K(1173, MIRROR, 6, 0, 1.3, 38, 2.5)],
  's22': [K(1174, KIDHEAD, 160, 58, 0.75, 38, 3, 'easeout'), K(1205, KIDHEAD, 165, 62, 0.62, 36, -3), K(1235, KIDHEAD, 170, 66, 0.58, 36, 2)],
  's23': [K(1236, 'shy', -150, 10, 3.4, 46, -2.5, 'easeout'), K(1250, 'shy', -175, 6, 2.6, 44, 3), K(1282, 'shy', -190, 2, 1.9, 42, -3)],
  's24': [K(1283, MIRROR, 22, 4, 2.0, 44, 0, 'easeout'), K(1327, MIRROR, 16, 2, 2.8, 46, 0)],
  's25': [K(1328, 'shy', -120, 8, 3.4, 48, -2.5, 'easeout'), K(1346, 'shy', -60, 6, 3.6, 52, 4), K(1362, 'shy', -10, 4, 2.8, 50, -4, 'easeout'), K(1387, ['shy', KIDHEAD], 20, 12, 3.2, 48, 2)],
  's26': [K(1388, ['shy', 'dog'], 70, 8, 3.4, 48, -2.5, 'easeout'), K(1410, ['shy', 'dog'], 95, 6, 3.0, 50, 3), K(1432, ['shy', (-1.4, 1.5, -0.4)], 110, 4, 2.6, 48, -2)],
  's27': [K(1433, ['shy', (-1.1, 1.3, -0.3)], -35, 6, 2.9, 46, 3, 'easeout'), K(1461, ['shy', (-1.1, 1.3, -0.3)], -45, 4, 2.3, 44, -3)],
  's28': [K(1462, ['shy', (-1.0, 1.2, -0.2)], 20, -6, 3.0, 46, -2.5, 'easeout'), K(1490, 'shy', 5, -10, 2.2, 44, 2.5), K(1520, 'shy', -10, -12, 1.8, 42, -2)],
  's29': [K(1521, [SLAMP, (-2.7, 1.2, -0.4)], 30, 8, 3.4, 50, 2.5, 'easeout'), K(1545, [SLAMP, (-2.7, 1.2, -0.4)], 15, 6, 3.0, 50, -3), K(1572, (-2.4, 1.2, -0.4), 40, 4, 2.6, 48, 3)],
  's30': [K(1573, (-1.6, 2.4, -0.4), 25, -20, 2.8, 52, -4, 'easeout'), K(1601, (-1.6, 2.2, -0.4), 40, -14, 3.0, 52, 3)],
  's31': [K(1602, (-1.7, 0.6, -0.4), -20, 30, 2.8, 50, 4, 'easeout'), K(1633, (-1.7, 0.5, -0.4), -35, 24, 2.6, 48, -3)],
  's32': [K(1634, (-1.4, 0.5, -1.5), 60, 14, 2.6, 46, -2.5, 'easeout'), K(1660, (-0.75, 0.6, -2.6), 72, 16, 2.9, 44, 2.5), K(1693, (-0.75, 0.6, -2.65), 85, 12, 2.6, 42, -3)],
  's33': [K(1694, (-0.8, 1.3, -1.0), 30, 8, 3.6, 50, 2.5, 'easeout'), K(1719, (-0.8, 1.3, -1.0), 10, 6, 3.3, 48, -2.5)],
  's34': [K(1720, (-0.9, 1.0, -0.8), -20, 10, 3.0, 48, -2.5, 'easeout'), K(1782, (-0.9, 0.9, -0.8), 15, 6, 2.6, 46, 2.5)],
  's35': [K(1783, 'dog', 10, 6, 2.0, 42, 2.5, 'easeout'), K(1826, 'dog', -5, 2, 1.4, 40, -2.5), K(1861, 'dog', 0, 0, 1.15, 38, 2)],
  's36': [K(1862, ['shy', 'dog'], 22, 8, 3.2, 48, 0, 'easeout'), K(1915, ['shy', 'dog'], 12, 6, 2.8, 46, 0)],
  's37': [K(1916, (RIPP[0], 1.45, RIPP[2] + 0.5), 30, 6, 2.8, 46, 2.5, 'easeout'), K(1958, (RIPP[0], 1.5, RIPP[2] + 0.5), 12, 4, 2.4, 44, -2.5)],
  's38': [K(1959, (RIPP[0], 1.3, RIPP[2] + 0.6), -35, 4, 2.2, 44, -2.5, 'easeout'), K(1994, (RIPP[0], 1.3, RIPP[2] + 0.6), -20, 2, 1.9, 42, 2.5)],
  's39': [K(1995, (RIPP[0], 1.4, RIPP[2] + 0.5), 25, 6, 2.9, 46, 2.5, 'easeout'), K(2020, (RIPP[0], 1.5, RIPP[2] + 0.5), 10, 4, 2.8, 48, -4), K(2050, ['shy', (RIPP[0], 1.4, RIPP[2] + 0.5)], 40, 8, 3.0, 48, 3), K(2078, ['shy', (RIPP[0], 1.4, RIPP[2] + 0.5)], 25, 6, 2.8, 46, -2)],
  's40': [K(2079, (RIPP[0], 1.45, RIPP[2] + 0.5), -35, 6, 3.3, 46, -2.5, 'easeout'), K(2132, (RIPP[0], 1.45, RIPP[2] + 0.5), -18, 4, 3.0, 44, 2.5)],
  's41': [K(2133, (RIPP[0], 1.2, RIPP[2] + 0.5), 45, 10, 2.7, 46, 2.5, 'easeout'), K(2190, (RIPP[0], 1.0, RIPP[2] + 0.5), 60, 16, 2.5, 44, -2.5)],
  's42': [K(2191, ['shy', WIN], 45, 8, 3.0, 50, -2.5, 'easeout'), K(2215, ['shy', WIN], 35, 6, 2.9, 50, 3), K(2252, WIN, 20, 2, 2.3, 46, -2)],
  's43': [K(2253, 'shy', -30, -10, 3.0, 46, 2.5, 'easeout'), K(2290, 'shy', -15, -14, 2.4, 44, -2.5), K(2330, 'shy', 0, -16, 2.1, 42, 2)],
  's44': [K(2331, 'shy', 20, 6, 3.4, 46, 0, 'easeout'), K(2382, 'shy', 28, 4, 2.9, 46, 0)],
  's45': [K(2383, KIDHEAD, 160, 58, 0.72, 38, 2.5, 'easeout'), K(2432, KIDHEAD, 170, 64, 0.6, 36, -2.5)],
  's46': [K(2433, 'shy', 138, 8, 2.7, 44, 0, 'easeout'), K(2458, (-2.3, 1.3, -0.2), 142, 6, 2.5, 44, 0, 'smooth', 0), K(2488, (-2.3, 1.3, -0.2), 146, 6, 2.2, 42, 0, 'smooth', 0)],
  's47': [K(2489, (-2.3, 1.3, -0.2), 148, 4, 2.1, 42, 0, 'linear', 0), K(2542, (-2.3, 1.3, -0.2), 154, 2, 1.45, 40, 0, 'smooth', 0)],
}
def _grammar():
    """Reference camera grammar: each shot stays near one frontal angle (az swing <= +-8 deg), roll ~0,
    and gentle 2-key shots alternate push-in / pull-out."""
    for n, (sid, ks) in enumerate(CAM.items()):
        m = sum(k[2] for k in ks) / len(ks); out = []
        for k in ks:
            k = list(k); k[2] = m + max(-8.0, min(8.0, (k[2] - m) * 0.35)); k[6] = 0.3 * k[6]; out.append(tuple(k))
        if len(out) == 2 and n % 2 == 1 and SID[sid][3] == 'house' and out[1][4] < out[0][4] and (out[0][4] - out[1][4]) / out[0][4] < 0.35:
            a_, b_ = list(out[0]), list(out[1]); a_[4], b_[4] = b_[4], a_[4]; out = [tuple(a_), tuple(b_)]
        CAM[sid] = out
_grammar()
EASE = {'smooth': smooth, 'easeout': easeout, 'linear': lambda t: t}
BOUND = {'reel': (-6.5, 6.5, -3.0, 12.0, 12.0), 'stage': (-6.5, 6.5, -3.0, 6.0, 5.5), 'house': (-2.85, 12.0, -2.8, 3.6, 2.85)}
def BX(x, z, w, d, h, m=0.25): return (x - w / 2 - m, x + w / 2 + m, z - d / 2 - m, z + d / 2 + m, h)
OBST = {'reel': [], 'stage': [BX(-1.6, -0.6, 1.8, 1.8, 0.3), BX(1.6, -0.6, 1.8, 1.8, 0.3)],
        'house': [BX(-2.3, -1.4, 1.2, 2.2, 1.35), BX(-1.35, -2.7, 0.55, 0.5, 0.85), BX(1.5, -2.7, 1.1, 0.5, 1.0), BX(2.75, -1.85, 0.6, 1.2, 2.3), BX(-2.6, 1.6, 0.65, 1.1, 0.85)]}
def head(a):
    st = a['opts'].get('stretch', 1.0)
    if a['who'] == 'shy': return (a['x'], a['y'] + 2.05 - 0.12 * max(0, a['opts'].get('crouch', 0.15) - 0.15), a['z'])
    if a['who'] == 'dog':
        yw = math.radians(a['opts'].get('yaw', 0)); return (a['x'] + 0.36 * math.sin(yw), a['y'] + 0.72, a['z'] + 0.36 * math.cos(yw))
    if a['opts'].get('pose') == 'lie': return (a['x'], a['y'] + 0.1, a['z'] - 1.25 * a['s'] / 0.65)
    if a['opts'].get('pose') == 'sit': return (a['x'], a['y'] + 0.95 * a['s'] / 0.65, a['z'])
    return (a['x'], a['y'] + 1.3 * a['s'] / 0.65 * st, a['z'])
def target(t, acts, ox, want_pts=None):
    if isinstance(t, str): t = [t]
    if isinstance(t, list):
        ps = []
        for w in t:
            if not isinstance(w, str): ps.append((w[0] + ox, w[1], w[2]))
            else:
                a = next((a for a in acts if a['who'] == w), None)
                if a is not None: ps.append(head(a))
        if not ps: ps = [(ox, 1.2, 0)]
        if want_pts is not None: want_pts.extend(ps)
        return [sum(p[i] for p in ps) / len(ps) for i in range(3)]
    return [t[0] + ox, t[1], t[2]]
def campos(k, T):
    az, el = math.radians(k[2]), math.radians(k[3])
    return [T[0] + k[4] * math.sin(az) * math.cos(el), T[1] + k[4] * math.sin(el), T[2] + k[4] * math.cos(az) * math.cos(el)]
HITS = []
def shake(f):
    a = 0.0
    for c, amp, ln in HITS:
        if c <= f < c + ln: a = max(a, amp * (1 - (f - c) / ln))
    return a
def cam_at(f, sid):
    ks = CAM[sid]; st = SID[sid][3]; ox = SX[st]; acts = actors(f, sid)
    if f <= ks[0][0]: a = b = ks[0]; u = 0
    elif f >= ks[-1][0]: a = b = ks[-1]; u = 0
    else:
        for a, b in zip(ks, ks[1:]):
            if a[0] <= f <= b[0]: u = EASE[b[7]]((f - a[0]) / float(b[0] - a[0])); break
    pa_, pb_ = [], []
    T = L3(target(a[1], acts, ox, pa_), target(b[1], acts, ox, pb_), u)
    fov = lerp(a[5], b[5], u); az = math.radians(lerp(a[2], b[2], u)); dist = lerp(a[4], b[4], u)
    rx, rz = math.cos(az), -math.sin(az); th = math.tan(math.radians(fov) / 2) * 9 / 16
    for pts, wgt in ((pa_, 1 - u), (pb_, u)):
        if len(pts) > 1 and wgt > 0:
            sp = max(abs((q[0] - T[0]) * rx + (q[2] - T[2]) * rz) for q in pts)
            need = (sp + 0.45) / th
            dist = max(dist, lerp(dist, need, min(1.0, wgt * 2)))
    k = (0, 0, lerp(a[2], b[2], u), lerp(a[3], b[3], u), dist)
    p = campos(k, T); roll = lerp(a[6], b[6], u); l = [T[0], T[1] + lerp(a[8], b[8], u), T[2]]
    x0, x1, z0, z1, y1 = BOUND[st]
    p[0] = ox + max(x0, min(x1, p[0] - ox)); p[2] = max(z0, min(z1, p[2])); p[1] = max(0.18, min(p[1], y1))
    if st == 'house':
        lx = p[0] - ox
        if lx > 2.85 and abs(p[2]) > 0.55 and lx < 3.4: p[0] = ox + 2.85; lx = 2.85
        if lx > 2.85:
            p[2] = max(-0.7, min(0.7, p[2])); p[1] = min(p[1], 2.6)
            if lx < 3.25: p[2] = max(-0.4, min(0.4, p[2])); p[1] = min(p[1], 2.05)
    for (bx0, bx1, bz0, bz1, h) in OBST[st]:
        lx = p[0] - ox
        if p[1] > h or not (bx0 < lx < bx1 and bz0 < p[2] < bz1): continue
        m_ = min((lx - bx0, 'x0'), (bx1 - lx, 'x1'), (p[2] - bz0, 'z0'), (bz1 - p[2], 'z1'))[1]
        if m_ == 'x0': p[0] = ox + bx0
        elif m_ == 'x1': p[0] = ox + bx1
        elif m_ == 'z0': p[2] = bz0
        else: p[2] = bz1
    for a in acts:
        if a['opts'].get('pose') == 'lie' or p[1] > a['y'] + 2.2 * a['s'] / 0.65 * a['opts'].get('stretch', 1): continue
        dx, dz = p[0] - a['x'], p[2] - a['z']; dd = math.hypot(dx, dz)
        if dd < 0.6: k_ = 0.6 / max(dd, 1e-3); p[0] = a['x'] + dx * k_; p[2] = a['z'] + dz * k_
    p[0] = ox + max(x0, min(x1, p[0] - ox)); p[2] = max(z0, min(z1, p[2]))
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
def pick(f, keys):
    v = keys[0][1]
    for k, x in keys:
        if f >= k: v = x
    return v
def yaw_to(a, b): return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
def ylerp(a, b, u): d = (b - a + 180) % 360 - 180; return a + d * u
SLAMS = [(1558, (0.5, 2.3, -0.4), (0.35, 1.05, 1.3)), (1582, (0.4, 0.8, 0.9), (0.3, 2.75, 0.6)), (1611, (0.4, 2.6, 0.3), (0.3, 0.3, 0.95))]
def slam_hand(f):
    """096's right hand during the slams (local coords) + dog spin."""
    rest = (0.45, 1.35, 0.6); prev = rest
    for c, wind, hit in SLAMS:
        if f < c - 14: return prev, 0.0
        if f < c - 4: u = smooth(ramp(f, c - 14, c - 4)); return tuple(lerp(a, b, u) for a, b in zip(prev, wind)), u
        if f < c + 1: u = easeout(ramp(f, c - 4, c)); return tuple(lerp(a, b, u) for a, b in zip(wind, hit)), 1.0
        if f < c + 7: return hit, 0.0
        prev = hit
    if f < 1634: return prev, 0.0
    return rest, 0.0
def slam_pitch(f):
    """The held dog's body angle, pose-to-pose: wind back, whip into the surface, hold on impact, settle."""
    amp = {1558: 75, 1582: -80, 1611: 80}; p = 0.0
    for c, _, _ in SLAMS:
        A_ = amp[c]
        if f < c - 14: return p
        if f < c - 4: return lerp(p, -0.4 * A_, smooth(ramp(f, c - 14, c - 4)))
        if f < c: return lerp(-0.4 * A_, A_, easeout(ramp(f, c - 4, c)))
        if f < c + 7: return A_
        if f < c + 13: return lerp(A_, 0.0, smooth(ramp(f, c + 7, c + 13)))
        p = 0.0
    return 0.0
def shy_house(f):
    """096 in the bedroom: (x, z, opts)."""
    o = {'arms': 'hang', 'hunch': 0.3, 'scream': 0.0, 'yaw': 45}
    if f < 1240:
        x, z = CORNER; o['yaw'] = 45 + 4 * math.sin(f * 0.05); o['head_turn'] = 6 * math.sin(f * 0.03); return x, z, o
    if f < 1344:
        x, z = CORNER; o['yaw'] = ylerp(45, yaw_to(CORNER, BED_LIE[::2]), smooth(ramp(f, 1240, 1247)))
        o['scream'] = back(ramp(f, 1242, 1252)); o['arms'] = 'up' if f < 1305 else 'reach'; o['hunch'] = 0.1 if f < 1305 else 0.45
        return x, z, o
    if f < 1388:   # half a second across the room
        x, z = path(f, [(1344, CORNER), (1360, BEDSIDE)], easeout); o.update(yaw=yaw_to(CORNER, BEDSIDE) if f < 1360 else yaw_to(BEDSIDE, KIDHEAD[::2]), run=1 if f < 1362 else 0, scream=1.0, arms='reach', hunch=0.55)
        return x, z, o
    if f < 1433:
        x, z = BEDSIDE; o.update(yaw=yaw_to(BEDSIDE, KIDHEAD[::2]), scream=1.0, arms='reach', hunch=0.55)
        if f >= 1406: o.update(hands=((-0.6, 0.4, 0.2), (0.45, 1.35, 0.6)), hunch=0.35)
        return x, z, o
    if f < 1521:   # the dog hangs off his arm; he doesn't even flinch
        x, z = BEDSIDE; o.update(yaw=ylerp(yaw_to(BEDSIDE, KIDHEAD[::2]), -60, smooth(ramp(f, 1433, 1450))), scream=1.0 - smooth(ramp(f, 1462, 1478)), hunch=0.35,
                               hands=((-0.6, 0.4, 0.2), (0.45, 1.35, 0.6)), head_turn=-18 * smooth(ramp(f, 1462, 1480)))
        return x, z, o
    if f < 1634:   # the slams
        x, z = path(f, [(1521, BEDSIDE), (1534, SLAMP[::2])]); hR, w = slam_hand(f)
        o.update(yaw=ylerp(-60, -90, smooth(ramp(f, 1521, 1534))), hunch=0.35 + 0.2 * w, scream=0.0, hands=((-0.6, 0.4, 0.2), hR))
        return x, z, o
    if f < 1862:   # watches the dog run, then stands in the dark
        x, z = SLAMP[::2]; o.update(yaw=ylerp(-90, 170, smooth(ramp(f, 1640, 1665))), hunch=0.3); return x, z, o
    if f < 1916:   # follows the glow
        x, z = path(f, [(1862, SLAMP[::2]), (1905, (RIPP[0], RIPP[2]))]); o.update(yaw=ylerp(140, 0, smooth(ramp(f, 1890, 1912))) if f >= 1890 else 140, walk=1 if f < 1905 else 0, hunch=0.5)
        return x, z, o
    if f < 2191:   # grips both jaws and rips
        x, z = RIPP[0], RIPP[2]; o.update(yaw=0, grip=1, hunch=0.3, scream=back(ramp(f, 2000, 2010)) * (1 - smooth(ramp(f, 2060, 2075))), crouch=0.2); return x, z, o
    if f < 2253:   # turns to the window and throws both halves
        x, z = RIPP[0], RIPP[2]; yw = ylerp(0, 180, smooth(ramp(f, 2191, 2203)))
        o.update(yaw=yw, hunch=0.3)
        if f < 2216: o['grip'] = 1
        elif f < 2234: o['arms'] = 'up'
        return x, z, o
    if f < 2331:   # winner
        x, z = RIPP[0], RIPP[2]; o.update(yaw=ylerp(180, 0, smooth(ramp(f, 2253, 2268))), scream=back(ramp(f, 2258, 2266)) * (1 - smooth(ramp(f, 2290, 2305))), arms='up' if 2258 <= f < 2300 else 'hang', hunch=0.15)
        return x, z, o
    FOOT = (-2.3, 0.3)
    if f < 2440:   # turns to you, walks to the foot of the bed
        x, z = path(f, [(2340, (RIPP[0], RIPP[2])), (2425, FOOT)]); o.update(yaw=ylerp(0, yaw_to((RIPP[0], RIPP[2]), FOOT), smooth(ramp(f, 2331, 2342))) if f < 2425 else ylerp(yaw_to((RIPP[0], RIPP[2]), FOOT), 180, smooth(ramp(f, 2425, 2440))),
                                                                                walk=1 if 2340 <= f < 2425 else 0, hunch=0.4)
        return x, z, o
    x, z = FOOT; o.update(yaw=180, crouch=lerp(0.15, 3.2, smooth(ramp(f, 2440, 2458))), hunch=lerp(0.4, 0.7, smooth(ramp(f, 2440, 2458))), head_turn=4 * math.sin(f * 0.04)); return x, z, o
HANG = (RIPP[0], 0.92, 1.35)   # dog origin while held by the jaws (x, y, forward offset from 096): head ~0.75 in front of him at chest height
def hang_pitch(f):
    """Nose-up hang + damped pendulum swing: kicks when grabbed, when ripped, and when he turns."""
    p = -75.0
    for c, a, k in ((1932, 16, 1.2), (2003, 22, 1.5), (2034, 12, 1.4), (2191, 14, 1.0)):
        if f >= c: t_ = (f - c) / 30.0; p += a * math.exp(-t_ * k) * math.sin(t_ * 6.5)
    return p
def throw_v():
    """Release at 2216 from the hold point; solve the launch velocity that hits the window centre at 2224 (8 frames) under gravity."""
    p0 = (RIPP[0], HANG[1], RIPP[2] - HANG[2]); T_ = 8 / 30.0; tgt = (WIN[0], WIN[1] + 0.02, -2.98)
    return p0, ((tgt[0] - p0[0]) / T_, (tgt[1] - p0[1] + 4.9 * T_ * T_) / T_, (tgt[2] - p0[2]) / T_)
def shy_hand(f):
    """096's right hand in world (house-local) coords from his pose options."""
    x, z, o = shy_house(f); h = o.get('hands', ((0, 0, 0), (0.45, 1.35, 0.6)))[1]; ya = math.radians(o['yaw'])
    return (x + h[0] * math.cos(ya) + h[2] * math.sin(ya), h[1], z - h[0] * math.sin(ya) + h[2] * math.cos(ya))
def dog_house(f):
    """Smile Dog in the bedroom: (x, y, z, opts) or None."""
    o = {'yaw': 180, 'mouth': 0.0}
    if f < 1388:
        x, y, z = DOGBED; o['tilt'] = 0.0
        if 897 <= f < 962: o['tilt'] = 0.25 + 0.2 * math.sin(f * 0.6); o['mouth'] = 1.0 if (f // 7) % 2 else 0.0; z += 0.04 * math.sin(f * 0.6)
        if 962 <= f < 1030: o['tilt'] = 0.3; z -= 0.08 * smooth(ramp(f, 962, 990))
        if 1030 <= f < 1236: o['mouth'] = 1.0 if f < 1080 else 0.0; o['tilt'] = 0.1
        if f >= 1236: o['yaw'] = ylerp(180, yaw_to((x, z), BEDSIDE), smooth(ramp(f, 1300, 1312))); o['tilt'] = -0.1
        return x, y, z, o
    if f < 1424:   # leaps off the bed onto 096's raised arm (ballistic arc, never through his body)
        hx, hy, hz = shy_hand(1424); yw = yaw_to((DOGBED[0], DOGBED[2]), (hx, hz)); fx_, fz_ = math.sin(math.radians(yw)), math.cos(math.radians(yw))
        end = (hx - 0.55 * fx_, hy - 0.72, hz - 0.55 * fz_)
        u = ramp(f, 1404, 1424); x = lerp(DOGBED[0], end[0], u); z = lerp(DOGBED[2], end[2], u); y = lerp(DOGBED[1], end[1], u) + 0.45 * 4 * u * (1 - u)
        o.update(yaw=yw, run=1 if f >= 1400 else 0, mouth=1.0, pitch=-25 * math.sin(math.pi * u)); return x, y, z, o
    if f < 1521:   # clamped on the forearm, body hanging AWAY from him and swinging (damped pendulum)
        sy = shy_house(f)[2]['yaw']; t_ = (f - 1424) / 30.0
        sw = 22 * math.exp(-t_ * 1.6) * math.sin(t_ * 7.5) + (10 * math.exp(-(f - 1450) / 25.0) * math.sin((f - 1450) * 0.3) if f >= 1450 else 0)
        o.update(bite=1, mouth=1.0, yaw=sy + 180, pitch=30 + sw, flail=0.6 if f < 1470 else 0.2); return BEDSIDE[0], 1.0, BEDSIDE[1], o
    if f < 1634:
        o.update(held=1, mouth=1.0, yaw=-90, pitch=slam_pitch(f), roll=0.0, flail=0.3); return SLAMP[0], 1.0, SLAMP[2], o
    if f < 1694:   # scrambles to the lamp cord and bites it
        x, z = path(f, [(1634, (-2.0, -0.3)), (1660, DOGCORD)])
        o.update(yaw=yaw_to((-2.0, -0.3), DOGCORD) if f < 1652 else ylerp(yaw_to((-2.0, -0.3), DOGCORD), 180, smooth(ramp(f, 1652, 1662))), run=1 if 1636 <= f < 1660 else 0, mouth=1.0 if f >= 1660 else 0.0, tilt=0.45 if f >= 1660 else 0.0, sit=0.3 if f >= 1660 else 0)
        return x, 0.0, z, o
    if f < 1916:   # in the dark: only the grin, creeping to where 096 will catch it
        x, z = path(f, [(1720, DOGCORD), (1880, (RIPP[0], RIPP[2] + 0.9))])
        o.update(yaw=ylerp(180, 20, smooth(ramp(f, 1720, 1760))) if f < 1880 else ylerp(20, 0, smooth(ramp(f, 1880, 1900))), glow=smooth(ramp(f, 1700, 1790)), mouth=1.0 if f >= 1800 else 0.0, walk=1, tilt=0.1 * math.sin(f * 0.1))
        return x, 0.0, z, o
    if f < 2191:   # lifted by both jaws: gravity hangs the body straight down in front of him (nose up), swinging, then ripped
        u = smooth(ramp(f, 1916, 1932)); x, y, z = lerp(RIPP[0], HANG[0], u), lerp(0.0, HANG[1], u), lerp(RIPP[2] + 0.9, RIPP[2] + HANG[2], u)
        rp = back(ramp(f, 2003, 2034)) if f >= 2003 else 0.0
        o.update(yaw=0, pitch=lerp(0, hang_pitch(f), u), glow=1.0 - 0.6 * smooth(ramp(f, 2005, 2030)), mouth=1.0, rip=rp, flail=0.8 if f < 2040 else 0.15); return x, y, z, o
    if f < 2262:   # swung round to the window, released, flies on a real gravity arc through the glass, falls outside
        if f < 2216:
            yw = math.radians(shy_house(f)[2]['yaw']); px, pz = RIPP[0] + math.sin(yw) * HANG[2], RIPP[2] + math.cos(yw) * HANG[2]
            o.update(yaw=math.degrees(yw), pitch=hang_pitch(f), rip=1.0, mouth=1.0, glow=0.4, flail=0.6); return px, HANG[1], pz, o
        p0, v0 = throw_v(); t_ = (f - 2216) / 30.0; pt = -75 + 200 * t_
        def off(pd): th = math.radians(pd); return (0.0, 0.45 * math.cos(th), -0.45 * math.sin(th))   # body centre from origin (yaw 180)
        c0 = [p0[i] + off(-75)[i] for i in range(3)]; T_ = 8 / 30.0; tgt = (WIN[0], WIN[1] + 0.02, -2.98)   # the body CENTRE meets the glass at 2224
        v0 = ((tgt[0] - c0[0]) / T_, (tgt[1] - c0[1] + 4.9 * T_ * T_) / T_, (tgt[2] - c0[2]) / T_)
        cx, cy, cz = c0[0] + v0[0] * t_, c0[1] + v0[1] * t_ - 4.9 * t_ * t_, c0[2] + v0[2] * t_   # the body's centre flies the gravity arc
        x, y, z = cx - off(pt)[0], cy - off(pt)[1], cz - off(pt)[2]                                 # and the dog tumbles about it
        o.update(yaw=180, rip=1.0, mouth=1.0, glow=0.4, flail=1.0, pitch=pt)
        if y < -1.0: return None
        return x, y, z, o
    return None
def actors(f, sid):
    out = []; st = SID[sid][3]; ox = SX[st]
    if st == 'reel': return out
    if st == 'stage':
        sy = 0.12
        if f < 218: sy = None
        elif f < 242: sy = lerp(-2.6, 0.12, back(ramp(f, 218, 238)))
        if sy is not None:
            o = {'yaw': 25, 'arms': 'hang', 'hunch': 0.3, 'head_turn': pick(f, [(218, 0), (336, -10), (432, -25)])}
            x, z = -1.6, -0.6
            if 480 <= f < 511: o.update(scream=back(ramp(f, 482, 490)), arms='up')
            if 511 <= f < 538: x, z = path(f, [(511, (-1.6, -0.6)), (530, (-0.2, 0.7))], easeout); o.update(run=1 if f < 530 else 0, scream=1.0, arms='reach', yaw=60, hunch=0.6); sy = 0.0
            if 538 <= f < 738: x, z = -1.6, -0.6
            if 738 <= f < 796:
                x, z = path(f, [(752, (-1.6, -0.6)), (772, (-0.55, 0.3))], easeout); sy = 0.12 if f < 752 else 0.0
                o.update(yaw=lerp(25, 75, smooth(ramp(f, 740, 752))), scream=back(ramp(f, 750, 758)), arms='reach' if f >= 752 else 'hang', run=1 if 752 <= f < 772 else 0, hunch=0.5)
            out.append(A('shy', o, (x, sy, z), 0.65, ox))
        dy_ = 0.12
        if f < 296: dy_ = None
        elif f < 316: dy_ = lerp(-1.4, 0.12, back(ramp(f, 296, 312)))
        if dy_ is not None:
            o = {'yaw': -25, 'mouth': 1.0 if (622 <= f < 677 or f >= 700) else 0.0, 'tilt': pick(f, [(296, 0), (560, 0.15), (600, -0.1)])}
            x, z = 1.6, -0.6
            if 690 <= f < 796: x, z = path(f, [(695, (1.6, -0.6)), (725, (0.75, 0.3))]); o.update(walk=1 if 695 <= f < 725 else 0, yaw=lerp(-25, -70, smooth(ramp(f, 690, 700))))
            out.append(A('dog', o, (x, dy_ if f < 695 else 0.0, z), 0.65, ox))
        if 677 <= f < 796:
            look = pick(f, [(677, 'dog'), (738, 'shy')])
            out.append(A('you', {'expr': pick(f, [(677, 'nervous'), (700, 'shock'), (738, 'think'), (752, 'shock')]), 'L': 'hang', 'R': pick(f, [(677, 'mouth'), (720, 'hang')]),
                                 'yaw': -60 if look == 'dog' else 60, 'blink': False, 'tremble': 1 if f >= 752 else 0}, (0.0, 0.0, 0.3), KID, ox))
        return out
    # house: you in bed the whole time
    shut = f < 1009 or f >= 1290
    ex = pick(f, [(796, 'sleepy'), (962, 'nervous'), (1009, 'shock'), (1290, 'nervous')])
    out.append(A('you', {'pose': 'lie', 'expr': ex, 'L': 'hang', 'R': 'hang', 'blink': shut, 'tremble': 1 if f >= 1236 else 0, 'look': pick(f, [(796, 0), (1009, 0.5), (1100, -0.3)])}, BED_LIE, KID, ox))
    x, z, o = shy_house(f); out.append(A('shy', o, (x, 0.0, z), 0.65, ox))
    d = dog_house(f)
    if d: x, y, z, o = d; out.append(A('dog', o, (x, y, z), 0.65, ox))
    return out
def hud(tex, Cm, u, v, frac, w, dist=None, roll=0.0):
    P, Lk = Cm['pos'], Cm['look']; fw = [Lk[i] - P[i] for i in range(3)]; n = math.sqrt(sum(c * c for c in fw)); fw = [c / n for c in fw]
    rt = [-fw[2], 0, fw[0]]; rn = math.hypot(rt[0], rt[2]) or 1; rt = [rt[0] / rn, 0, rt[2] / rn]
    up = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]]
    D = dist or min(0.5, 0.6 * n); Hh = 2 * D * math.tan(math.radians(Cm['fov']) / 2); W = Hh * 9 / 16
    pos = [P[i] + fw[i] * D + rt[i] * u * W + up[i] * v * Hh for i in range(3)]
    return {'tex': tex, 'pos': pos, 'yaw': math.degrees(math.atan2(-fw[0], -fw[2])), 'pitch': math.degrees(math.asin(fw[1])), 'roll': roll, 's': max(0.001, frac * W / w)}
def bill(tex, pos, Cm, size, roll=0.0, toward=0.0):
    P, Lk = Cm['pos'], Cm['look']; fw = [Lk[i] - P[i] for i in range(3)]; n = math.sqrt(sum(c * c for c in fw)); fw = [c / n for c in fw]
    p = [pos[i] - fw[i] * toward for i in range(3)]
    return {'tex': tex, 'pos': p, 'yaw': math.degrees(math.atan2(-fw[0], -fw[2])), 'pitch': math.degrees(math.asin(fw[1])), 'roll': roll, 's': max(0.001, size)}
def pop(f, c, ln=9): return back(ramp(f, c, c + 3)) * (1 - smooth(ramp(f, c + ln - 3, c + ln))) if c <= f < c + ln else 0.0
def fx(f, sid, Cm):
    st = SID[sid][3]; ox = SX[st]; o = {}; cards = []
    acts = actors(f, sid)
    if st == 'reel':
        def spin(g, t0, t1, tot):
            u = clamp((g - t0) / float(t1 - t0)); return tot * (1 - (1 - u) ** 3)
        for key, t0, t1, tot, sg_, a0 in (('T', -4, 182, 1470, -1, 30), ('B', 62, 198, 1170, 1, 30)):
            o['reel' + key] = a0 + sg_ * spin(f, t0, t1, tot); o['reel' + key + 'v'] = sg_ * (spin(f + 0.5, t0, t1, tot) - spin(f - 0.5, t0, t1, tot))
        o['rwinT'] = back(ramp(f, 182, 192)); o['rwinB'] = back(ramp(f, 198, 208))
    if st == 'stage':
        o['vsin'] = back(ramp(f, 218, 234))
        o['vs'] = back(ramp(f, 269, 279)) * (1 - smooth(ramp(f, 290, 296))) if sid == 's05' else 0.0
        if sid == 's04':
            k = back(ramp(f, 238, 248)) * (1 - smooth(ramp(f, 260, 268)))
            if k > 0.01: cards.append(hud('name_096', Cm, 0, 0.36, 0.74 * k, 1.6, roll=-3))
        if sid == 's06':
            k = back(ramp(f, 312, 322)) * (1 - smooth(ramp(f, 328, 335)))
            if k > 0.01: cards.append(hud('name_dog', Cm, 0, -0.32, 0.74 * k, 1.6, roll=3))
        for c in (484, 752):
            k = pop(f, c, 14)
            if k > 0.01: cards.append(hud('fx_scream', Cm, 0.1, 0.3, 0.6 * k, 1.0, roll=-8))
    if st == 'house':
        o['covers'] = 0.8; o['lump'] = 0; o['lamp'] = {'pos': [ox - 1.55, 0.6, -2.8], 'rot': [0, 30, 0]}
        o['lampon'] = 0 if f >= 1700 or (1694 <= f < 1700 and f % 2 == 0) else 1
        dk = 0.0
        if f >= 1694: dk = 1.0 if f >= 1702 else (1.0 if f % 3 else 0.3)
        if f >= 2245: dk = 0.82
        o['dark'] = dk
        if 1666 <= f < 1700: o['zap'] = 1
        o['mface'] = 0.9 * smooth(ramp(f, 1140, 1158)); o['mbreak'] = (f - 1298) / 30.0 if f >= 1298 else -1.0
        o['wbreak'] = (f - 2224) / 30.0 if f >= 2224 else -1.0   # = the frame the thrown dog reaches the glass (throw_v)
        o['ceil'] = 1 if 1573 <= f < 1602 else 0
        dg = next((a for a in acts if a['who'] == 'dog'), None)
        if dg and 2004 <= f < 2245:
            yw = math.radians(dg['opts'].get('yaw', 0)); fz, fx_ = math.cos(yw), math.sin(yw)
            c1 = (dg['x'] + fx_ * 0.3, dg['y'] + 0.95, dg['z'] + fz * 0.3); c2 = (dg['x'] + fx_ * 0.3, dg['y'] + 0.4, dg['z'] + fz * 0.3)
            o['static'] = {'pos': [c1, c2, (dg['x'], dg['y'] + 0.55, dg['z'])], 'amt': smooth(ramp(f, 2004, 2016)) * (1 - smooth(ramp(f, 2228, 2244))), 'light': 90}
        def at(who, h):
            a = next((a for a in acts if a['who'] == who), None); return [a['x'], a['y'] + h, a['z']] if a else None
        ev = [(1250, 'fx_scream', lambda: at('shy', 2.55), 0.9, 0.5), (1298, 'fx_crash', lambda: [ox + MIRROR[0], MIRROR[1], MIRROR[2] + 0.2], 0.9, 0.1),
              (1440, 'fx_chomp', lambda: at('shy', 2.3), 0.6, 0.6), (1558, 'fx_slam', lambda: [ox - 2.8, 1.2, -0.4], 0.95, 0.1), (1582, 'fx_crunch', lambda: [ox - 1.6, 2.75, -0.4], 0.95, 0.1),
              (1611, 'fx_pow', lambda: [ox - 1.7, 0.45, -0.4], 0.9, 0.2), (1674, 'fx_zap', lambda: [ox - 0.62, 0.85, -2.75], 0.6, 0.1),
              (2010, 'fx_rip', lambda: [ox + RIPP[0], 1.75, RIPP[2] + 0.55], 0.85, 0.5), (2225, 'fx_crash', lambda: [ox + WIN[0], WIN[1], WIN[2] + 0.2], 0.9, 0.1)]
        for c, tx, pf, sz, tw in ev:
            k = pop(f, c, 12)
            if k > 0.01:
                p = pf()
                if p:
                    vw = 2 * math.dist(Cm['pos'], p) * math.tan(math.radians(Cm['fov']) / 2) * 9 / 16; sz_ = min(sz, 0.42 * vw)
                    cards.append(bill('fx_burst', p, Cm, sz_ * 1.35 * k, roll=(c * 37) % 40 - 20, toward=tw + 0.02))
                    cards.append(bill(tx, p, Cm, sz_ * k, roll=(c * 13) % 24 - 12, toward=tw + 0.08))
        if sid == 's43':
            k = back(ramp(f, 2262, 2274))
            if k > 0.01: cards.append(hud('winner', Cm, 0, 0.3, 0.7 * k, 1.0, roll=-4 + 2 * math.sin(f * 0.15)))
    if cards: o['cards'] = cards
    return o
HITS = [(484, 0.05, 14), (752, 0.05, 14), (1250, 0.06, 18), (1298, 0.07, 16), (1440, 0.04, 10), (1558, 0.08, 16), (1582, 0.08, 16), (1611, 0.08, 16), (1674, 0.03, 10), (2010, 0.07, 20), (2225, 0.06, 14), (2262, 0.04, 12)]
def state(f, sid):
    s = SID[sid]; Cm = cam_at(f, sid); d = math.dist(Cm['pos'], Cm['look'])
    return {'sid': sid, 'set': s[3], 'cam': Cm, 'dof': {'focus': d, 'cinf': 0}, 'actors': actors(f, sid), 'fx': fx(f, sid, Cm)}
frames = []
for f in range(TOTAL):
    S_ = shot_at(f); r = {'f': f, **state(f, S_[0])}; i = SHOTS.index(S_); XF = S_[4]
    if XF and i < len(SHOTS) - 1 and f > S_[2] - XF: w = (f - (S_[2] - XF)) / (XF + 1.0); r['blend'] = {'w': w, **state(f, SHOTS[i + 1][0])}
    frames.append(r)
os.makedirs(os.path.join(H, 'data'), exist_ok=True)
json.dump(frames, open(os.path.join(H, 'data', 'frames.json'), 'w'))
print('frames', len(frames))
