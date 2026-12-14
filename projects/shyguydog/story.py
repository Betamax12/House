"""Slender Man vs Jeff the Killer: shot timeline -> data/frames.json for the Blender 3D driver.
Timed to work/voice_tight.wav (63.9 s; word frames in work/words_aligned.json) -> 1917 frames @ 30 fps. World coords: three.js Y-up metres.
Sets: 'stage' (x 0: two card wheels at x -1.75 / +1.75, z -3.6; VS platforms at x -1.6 / +1.6, z -0.6),
      'house' (x 120: bedroom x -3..3, z -3..3; bed along the left wall x -2.9..-1.7, z -2.4..-0.4 (foot at +z);
               dresser (1.5, -2.7) top y 1.0; wardrobe x 2.45..3.05, z -2.45..-1.25 (doors face -x); desk (-2.6, 1.6);
               window in the back wall x -1..0.4; door in the right wall x 3, z -0.5..0.5; hallway x 3..12).
Every clause gets a story action and a camera move. Shot changes are moving dissolves; Slender's teleports are glitch flashes."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); TOTAL = 1917
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(f, a, b): return clamp((f - a) / float(b - a))
def smooth(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def easeout(t): t = clamp(t); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def L3(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]
SX = {'stage': 0, 'house': 120}
KID, ADULT, JEFF, TALL = 0.49, 0.65, 0.58, 1.5

SHOTS = [  # id, first, last, set, dissolve frames into the next shot
    ('s01', 0, 58, 'stage', 8), ('s02', 59, 120, 'stage', 8), ('s03', 121, 158, 'stage', 8), ('s04', 159, 230, 'stage', 8),
    ('s05', 231, 282, 'stage', 6), ('s06', 283, 312, 'stage', 6), ('s07', 313, 350, 'stage', 6), ('s08', 351, 407, 'stage', 6), ('s09', 408, 486, 'stage', 10),
    ('s10', 487, 536, 'house', 6), ('s11', 537, 604, 'house', 6), ('s12', 605, 658, 'house', 6), ('s13', 659, 691, 'house', 0),
    ('s14', 692, 737, 'house', 4), ('s15', 738, 782, 'house', 4), ('s16', 783, 838, 'house', 4), ('s17', 839, 878, 'house', 6),
    ('s18', 879, 956, 'house', 4), ('s19', 957, 1034, 'house', 6), ('s20', 1035, 1117, 'house', 6), ('s21', 1118, 1183, 'house', 4),
    ('s22', 1184, 1235, 'house', 4), ('s23', 1236, 1266, 'house', 0), ('s24', 1267, 1289, 'house', 0), ('s25', 1290, 1311, 'house', 0),
    ('s26', 1312, 1333, 'house', 0), ('s27', 1334, 1357, 'house', 4), ('s28', 1358, 1399, 'house', 4), ('s29', 1400, 1445, 'house', 8),
    ('s30', 1446, 1512, 'house', 6), ('s31', 1513, 1546, 'house', 4), ('s32', 1547, 1575, 'house', 6), ('s33', 1576, 1622, 'house', 4),
    ('s34', 1623, 1689, 'house', 6), ('s35', 1690, 1735, 'house', 6), ('s36', 1736, 1784, 'house', 6), ('s37', 1785, 1840, 'house', 6),
    ('s38', 1841, 1882, 'house', 8), ('s39', 1883, 1916, 'stage', 0)]
SID = {s[0]: s for s in SHOTS}
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]

WR, WB = (-1.75, 2.35, -3.6), (1.75, 2.35, -3.6)
CLK = (-1.35, 0.68, -2.65)
DOORP = (3.0, 1.2, 0.0)
# key places in the bedroom (local x, z)
S1 = (-2.2, 0.35)     # Slender at the foot of the bed
S2 = (-0.7, 1.5)      # where he glitches to
S3 = (-2.55, 0.45)    # behind Jeff, by the desk
JD = (1.45, -2.66)    # Jeff on the dresser
JW = (-2.62, 0.75)    # Jeff splats on the left wall
JC = (2.15, -1.85)    # Jeff in front of the wardrobe
JL = (-1.95, 1.0)     # Jeff by the desk with the lamp
WIN = (-0.3, -2.55)   # the window
BED_LIE = (-2.3, 0.93, -1.0)
# ---------- camera keys: K(frame, target, azimuth, elevation, distance, fov, roll, ease, dy)
def K(f, t, az, el, d, fov=44, roll=0.0, ease='smooth', dy=-0.08): return (f, t, az, el, d, fov, roll, ease, dy)
CAM = {
  's01': [K(0, WR, 18, 2, 4.2, 46, -2.5, 'easeout'), K(30, WR, 8, 0, 3.4, 44, 2.5), K(58, ['you', WR], -12, 6, 4.0, 46, -2)],
  's02': [K(59, WB, -16, 2, 3.6, 44, 2.5, 'easeout'), K(92, WB, -6, 0, 3.2, 44, -2.5), K(120, (0, 2.3, -3.6), 0, 4, 5.6, 46, 2, 'easeout')],
  's03': [K(121, (-1.75, 3.6, -3.25), 10, 4, 2.4, 40, -2.5, 'easeout'), K(158, (-1.75, 3.55, -3.25), -6, 2, 1.9, 38, 2)],
  's04': [K(159, 'slender', 25, 4, 4.0, 44, 2.5, 'easeout'), K(186, ['slender', (1.6, 1.2, -0.6)], 6, 8, 5.2, 46, -2.5), K(206, 'jeff', -20, 8, 2.6, 42, 2.5, 'easeout'),
          K(230, ['slender', 'jeff'], 0, 8, 5.4, 46, -2)],
  's05': [K(231, (-1.6, 0.6, -0.6), 30, -14, 3.0, 50, -2.5, 'easeout'), K(256, (-1.6, 1.4, -0.6), 22, -18, 3.2, 52, 2.5), K(282, (-1.6, 2.0, -0.6), 15, -10, 3.0, 48, -2)],
  's06': [K(283, 'slender', -10, 2, 2.6, 40, 2.5, 'easeout'), K(312, 'slender', 6, 0, 2.1, 38, -2.5)],
  's07': [K(313, ['slender', (0.0, 1.6, 0.6)], 0, 8, 4.6, 46, 2.5, 'easeout'), K(350, (0.0, 1.6, 0.6), -10, 6, 3.4, 44, -2)],
  's08': [K(351, 'jeff', -25, 2, 2.0, 40, -2.5, 'easeout'), K(380, 'jeff', -10, 0, 1.7, 38, 2.5), K(407, 'jeff', 0, 0, 1.5, 36, -2)],
  's09': [K(408, 'jeff', 25, -12, 2.4, 46, 2.5, 'easeout'), K(450, 'jeff', 10, -16, 2.0, 46, -2.5), K(486, 'jeff', -5, -10, 1.7, 44, 2)],
  's10': [K(487, CLK, 25, 6, 1.0, 38, -2.5, 'easeout'), K(512, CLK, 5, 4, 0.85, 36, 2.5), K(536, ['you', CLK], 30, 22, 2.0, 42, -2)],
  's11': [K(537, 'you', 175, 14, 1.2, 46, 2.5, 'easeout', 0.25), K(575, ['you', 'slender'], 170, 10, 1.5, 50, -2.5, 'smooth', 0.4), K(604, 'slender', 160, -6, 2.6, 48, 2, 'easeout')],
  's12': [K(605, (JD[0], 1.65, JD[1]), 30, 6, 2.4, 42, -2.5, 'easeout'), K(632, 'jeff', 15, 4, 2.0, 40, 2.5), K(658, 'jeff', 0, 2, 1.8, 38, -2)],
  's13': [K(659, 'slender', 40, 8, 2.8, 46, 2.5, 'easeout'), K(681, (-2.3, 0.95, -1.0), 20, 40, 1.8, 46, -3), K(691, (-2.3, 0.9, -1.0), 28, 36, 1.6, 44, 2.5)],
  's14': [K(692, 'jeff', 5, 10, 2.5, 44, 2.5, 'easeout'), K(712, 'jeff', 20, 4, 2.0, 42, -2.5), K(737, 'jeff', 35, -6, 1.6, 42, 2.5)],
  's15': [K(738, 'jeff', -30, 6, 3.2, 48, 2.5, 'easeout'), K(760, 'jeff', 10, 4, 3.6, 50, -3), K(782, ['jeff', 'slender'], 10, 8, 4.0, 48, 2)],
  's16': [K(783, 'slender', 20, 4, 2.6, 44, -2.5, 'easeout'), K(812, ['slender', 'jeff'], 35, 8, 3.6, 46, 2.5), K(838, 'jeff', 60, 6, 2.8, 44, -2)],
  's17': [K(839, 'jeff', 80, 4, 2.2, 42, 2.5, 'easeout'), K(860, 'jeff', 95, 2, 1.8, 40, -3), K(878, 'jeff', 85, 8, 1.9, 42, 2)],
  's18': [K(879, 'slender', 120, -14, 3.0, 50, -2.5, 'easeout'), K(915, 'slender', 145, -10, 3.4, 52, 2.5), K(956, ['slender', 'jeff'], 165, 6, 4.0, 50, -2)],
  's19': [K(957, ['slender', 'jeff'], 150, 10, 4.2, 50, 2.5, 'easeout'), K(990, 'jeff', 40, 10, 3.8, 50, -3), K(1012, (2.3, 1.1, -1.85), -70, 6, 3.0, 46, 3, 'easeout'), K(1034, (2.3, 1.1, -1.85), -82, 4, 2.6, 44, -2)],
  's20': [K(1035, (2.3, 1.1, -1.85), -78, 4, 2.8, 46, 2.5, 'easeout'), K(1066, 'jeff', -85, 2, 2.2, 42, -2.5), K(1096, 'jeff', -90, 0, 1.7, 38, 2.5, 'easeout'), K(1117, 'jeff', -92, 0, 1.45, 36, -2)],
  's21': [K(1118, (0.2, 1.0, -0.4), -150, 12, 2.4, 48, 2.5, 'easeout'), K(1145, 'jeff', -140, 8, 2.6, 46, -2.5), K(1183, ['jeff', 'slender'], -120, 8, 3.2, 48, 3)],
  's22': [K(1184, ['jeff', 'slender'], -15, 10, 3.4, 48, -2.5, 'easeout'), K(1210, ['jeff', 'slender'], 15, 8, 3.2, 48, 2.5), K(1235, ['jeff', 'slender'], 55, 6, 3.0, 46, -2)],
  's23': [K(1236, 'jeff', 70, 4, 1.9, 42, 3, 'easeout'), K(1266, 'jeff', 95, 2, 1.6, 40, -3)],
  's24': [K(1267, ['jeff', 'slender'], 120, 6, 3.0, 50, -4, 'easeout'), K(1289, ['jeff', 'slender'], 105, 12, 2.6, 48, 4)],
  's25': [K(1290, ['jeff', 'slender'], 95, 22, 2.4, 46, 4, 'easeout'), K(1311, ['jeff', 'slender'], 78, 8, 2.7, 50, -4)],
  's26': [K(1312, ['jeff', 'slender'], 140, 14, 3.0, 50, -4, 'easeout'), K(1333, ['jeff', 'slender'], 120, 6, 2.6, 48, 4)],
  's27': [K(1334, ['jeff', 'slender'], 150, 16, 2.8, 52, 4, 'easeout'), K(1357, ['jeff', 'slender'], 105, 4, 3.2, 50, -3)],
  's28': [K(1358, (-2.9, 1.75, 1.0), 75, 4, 2.4, 46, -2.5, 'easeout'), K(1370, (-1.0, 1.7, 0.5), 30, 8, 3.6, 48, 2.5), K(1385, (1.5, 1.9, -2.9), 15, 4, 2.6, 44, -2.5), K(1399, (0.0, 1.5, -1.0), 20, 12, 4.4, 50, 2)],
  's29': [K(1400, (-2.0, 1.0, -1.0), 30, 18, 3.8, 50, -3, 'easeout'), K(1420, (-2.0, 0.95, -1.0), 40, 14, 3.6, 48, 3), K(1445, (-2.1, 0.9, -1.1), 50, 10, 3.3, 46, -2)],
  's30': [K(1446, DOORP, -60, 8, 4.0, 46, 2.5, 'easeout'), K(1480, DOORP, -70, 4, 3.6, 44, -2.5), K(1512, DOORP, -80, 2, 3.3, 42, 2)],
  's31': [K(1513, DOORP, -95, 2, 3.4, 44, -2.5, 'easeout'), K(1546, 'mom', -92, 0, 2.6, 42, 2)],
  's32': [K(1547, 'mom', -80, -4, 1.8, 40, 2.5, 'easeout'), K(1575, 'mom', -90, -6, 1.5, 38, -2)],
  's33': [K(1576, ['slender', 'jeff'], 60, 6, 3.6, 48, -2.5, 'easeout'), K(1600, ['slender', 'jeff'], 80, 10, 3.2, 46, 2.5), K(1622, ['slender', 'jeff'], 95, 8, 3.0, 46, -2)],
  's34': [K(1623, 'mom', -80, -6, 2.4, 42, 2.5, 'easeout'), K(1646, 'mom', -88, -8, 1.8, 40, -3), K(1663, 'mom', -92, -10, 1.25, 38, 4, 'easeout'), K(1689, 'mom', -95, -8, 1.4, 40, -2)],
  's35': [K(1690, 'slender', 30, 8, 4.0, 50, 2.5, 'easeout'), K(1715, (WIN[0], 1.6, WIN[1]), 25, 8, 3.4, 48, -2.5), K(1735, (WIN[0], 1.6, -2.9), 10, 2, 2.6, 44, 2)],
  's36': [K(1736, 'jeff', 60, 10, 2.8, 46, -2.5, 'easeout'), K(1766, (-2.0, 0.4, -1.2), 70, 14, 2.8, 46, 2.5), K(1784, (-2.1, 0.4, -1.3), 80, 14, 2.8, 44, -2)],
  's37': [K(1785, 'you', 20, 50, 1.6, 42, 2.5, 'easeout'), K(1815, 'you', 35, 44, 1.5, 40, -2.5), K(1840, 'you', 45, 40, 1.7, 42, 2)],
  's38': [K(1841, 'mom', -80, 0, 2.2, 42, -2.5, 'easeout'), K(1862, 'mom', -90, 2, 1.8, 40, 2.5), K(1882, 'mom', -95, 4, 2.0, 42, -2)],
  's39': [K(1883, ['you', (0, 2.3, -3.6)], 8, 8, 4.2, 44, -2.5, 'easeout'), K(1900, (0, 2.0, -3.0), -4, 6, 5.4, 46, 2.5), K(1916, (0, 2.1, -3.2), 0, 8, 6.2, 48, -2)],
}
EASE = {'smooth': smooth, 'easeout': easeout, 'linear': lambda t: t}
BOUND = {'stage': (-6.5, 6.5, -3.0, 6.0, 5.5), 'house': (-2.85, 12.0, -2.8, 3.6, 2.85)}
def BX(x, z, w, d, h, m=0.25): return (x - w / 2 - m, x + w / 2 + m, z - d / 2 - m, z + d / 2 + m, h)
OBST = {'stage': [BX(-1.6, -0.6, 1.8, 1.8, 0.3), BX(1.6, -0.6, 1.8, 1.8, 0.3)],
        'house': [BX(-2.3, -1.4, 1.2, 2.2, 1.35), BX(-1.35, -2.7, 0.55, 0.5, 0.85), BX(1.5, -2.7, 1.1, 0.5, 1.0), BX(2.75, -1.85, 0.6, 1.2, 2.3), BX(-2.6, 1.6, 0.65, 1.1, 0.85)]}
def head(a):
    st = a['opts'].get('stretch', 1.0)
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
HITS = [(849, 0.06, 16), (1005, 0.08, 20), (1040, 0.05, 14), (1160, 0.03, 8), (1196, 0.03, 8), (1268, 0.05, 12), (1290, 0.06, 12), (1312, 0.05, 12), (1334, 0.06, 12),
        (1405, 0.08, 22), (1663, 0.05, 16)]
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
    p = campos(k, T); roll = 1.4 * lerp(a[6], b[6], u); l = [T[0], T[1] + lerp(a[8], b[8], u), T[2]]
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
    return {'pos': p, 'look': l, 'fov': fov, 'roll': roll + 0.6 * math.sin(f * 0.07) + 12 * sk * math.sin(f * 1.3)}

# ---------- actors ----------
def A(who, opts, pos, s=ADULT, ox=0): return {'id': 0, 'who': who, 'opts': opts, 'flip': False, 'x': pos[0] + ox, 'y': pos[1], 'z': pos[2], 's': s}
def blink(f, seed): return ((f + seed * 37) % 97) < 4
def path(f, pts):
    if f <= pts[0][0]: return pts[0][1]
    for (f0, p0), (f1, p1) in zip(pts, pts[1:]):
        if f0 <= f <= f1: u = smooth((f - f0) / float(f1 - f0)); return tuple(lerp(a, b, u) for a, b in zip(p0, p1))
    return pts[-1][1]
def pick(f, keys):
    v = keys[0][1]
    for k, x in keys:
        if f >= k: v = x
    return v
GLITCH = [330, 800, 1199, 1720]          # Slender teleports (glitch flash centred here)
def glitch_mix(f, g, a, b):
    """Teleport from a to b around frame g: flickers between the two for a few frames."""
    if f < g - 1: return a
    if f > g + 1: return b
    return b if (f - g) % 2 == 0 else a
def SL(f, pos, opts, ox):   # Slender Man: stretched tall, faceless, never blinks
    o = {'expr': 'neutral', 'L': 'hang', 'R': 'hang', 'blink': False, 'stretch': TALL}; o.update(opts)
    return A('slender', o, pos, ADULT, ox)
def JF(f, pos, opts, ox):   # Jeff: grin, never blinks (no eyelids)
    o = {'expr': 'grin', 'L': 'hang', 'R': 'hang', 'blink': False}; o.update(opts)
    return A('jeff', o, pos, JEFF, ox)
def slender_xz(f):
    """Slender Man's spot in the bedroom (teleports snap with a glitch)."""
    if f < 800: return S1
    if f < 1199: return glitch_mix(f, 800, S1, S2)
    if f < 1690: return glitch_mix(f, 1199, S2, S3)
    return S3
SWINGS = [1160, 1196, 1290, 1334]     # lamp contact frames ("swings", Slender teleports at 1199, "Lamp." x2)
KB = (0.74, 0.67)                       # knock-back direction for Jeff (away from Slender at S3)
def swing(f):
    """Jeff's lamp swing: (R arm, lamp pitch, lunge m, lean, yaw twist)."""
    for c in SWINGS:
        if c - 9 <= f < c - 3: u = smooth(ramp(f, c - 9, c - 5)); return 'up', lerp(-15, -75, u), -0.08 * u, 0.0, 25 * u       # wind-up over the head
        if c - 3 <= f < c + 10: u = easeout(ramp(f, c - 3, c)); return 'point', lerp(-75, 85, u), 0.3 * u, 0.5 * u, lerp(25, -15, u)  # strike + follow-through
        if c + 10 <= f < c + 16: u = smooth(ramp(f, c + 10, c + 16)); return 'holdUp', lerp(85, -15, u), 0.3 * (1 - u), 0.5 * (1 - u), -15 * (1 - u)
    return 'holdUp', -15, 0.0, 0.0, 0.0
def knock(f):
    """Tentacle hits on Jeff: (knock-back m, hop y, hit flag)."""
    for c in (1268, 1312):
        if c <= f < c + 16:
            return 0.5 * easeout(ramp(f, c, c + 6)) * (1 - smooth(ramp(f, c + 8, c + 15))), 0.3 * math.sin(math.pi * ramp(f, c, c + 8)), f < c + 9
    return 0.0, 0.0, False
def stagger(f):
    """Slender reels back from a lamp hit: 0..1."""
    for c in (1290, 1334):
        if c <= f < c + 20: return back(ramp(f, c, c + 4)) * (1 - smooth(ramp(f, c + 9, c + 19)))
    return 0.0
def dodge(f):
    """Slender sways away from the first swing (miss)."""
    return max(0.0, 1 - abs(f - 1160) / 7.0)
def jeff_state(f):
    """Jeff in the bedroom: (x, y, z, yaw, opts)."""
    if f < 712:  return JD[0], 1.0, JD[1] + 0.06, 15, {'pose': 'sit', 'L': 'lap', 'R': pick(f, [(0, 'lap'), (640, 'wave'), (660, 'lap')])}
    if f < 742:  return JD[0], 1.0 + 0.18 * math.sin(math.pi * ramp(f, 712, 720)), JD[1] + 0.06 - 0.06 * smooth(ramp(f, 712, 720)), lerp(15, -110, smooth(ramp(f, 712, 722))), {'L': 'up', 'R': 'up', 'expr': 'grin', 'lean': 0.4 * smooth(ramp(f, 720, 738))}     # crouch on top of the dresser
    if f < 790:  # the leap: dresser -> foot of the bed
        u = ramp(f, 742, 790); x, z = lerp(JD[0], -1.6, u), lerp(JD[1] + 0.05, 0.45, u); y = 1.0 * (1 - u) + 1.4 * math.sin(math.pi * u) * 0.9
        return x, y, z, -110, {'L': 'up', 'R': 'point', 'lean': 0.5}
    if f < 849:  # sails on past where Slender was and hits the wall
        u = ramp(f, 790, 849); x, z = lerp(-1.6, JW[0], u), lerp(0.45, JW[1], u); y = lerp(0.6, 1.1, u)
        return x, y, z, -95, {'L': 'up', 'R': 'up', 'lean': 0.5}
    if f < 870: return JW[0], lerp(1.1, 1.0, ramp(f, 849, 856)), JW[1], -90, {'L': 'up', 'R': 'up', 'expr': 'shock'}    # splat on the wall
    if f < 960: return JW[0] + 0.2, lerp(1.0, 0.0, easeout(ramp(f, 870, 880))) , JW[1], 90, {'L': 'hip', 'R': 'fist', 'expr': 'grin'}
    if f < 1012:  # grabbed by the tentacles, lifted, flung into the wardrobe
        u = smooth(ramp(f, 966, 1006)); x, z = lerp(JW[0] + 0.2, JC[0] + 0.3, u), lerp(JW[1], JC[1], u); y = lerp(0.0, 0.3, ramp(f, 960, 970)) + 1.0 * math.sin(math.pi * u)
        return x, y, z, 90 + 360 * u, {'L': 'up', 'R': 'up', 'expr': 'shock'}
    if f < 1040: return None                                      # inside the wardrobe
    if f < 1124: return JC[0], 0.0, JC[1], -90, {'L': 'hip', 'R': pick(f, [(1040, 'fist'), (1074, 'hip')]), 'expr': 'grin', 'lean': 0.25 if f >= 1088 else 0}
    if f < 1145:  # dash to the desk
        x, z = path(f, [(1124, JC), (1145, JL)]); return x, 0.0, z, -60, {'L': 'hang', 'R': 'point', 'walk': 1, 'lean': 0.4}
    if f < 1400:   # lamp fight: wind-up / strike swings; knocked back by the tentacles
        yw = 75 if f < 1239 else lerp(75, -132, smooth(ramp(f, 1239, 1247)))
        R, pit, lun, lean, tw = swing(f)
        kb, hop, hit = knock(f)
        fx_, fz_ = math.sin(math.radians(yw)), math.cos(math.radians(yw))
        x = JL[0] + fx_ * lun + KB[0] * kb; z = JL[1] + fz_ * lun + KB[1] * kb
        o = {'L': 'up' if hit else ('hip' if R != 'point' else 'up'), 'R': R, 'expr': 'shock' if hit else 'grin', 'lean': lean}
        return x, hop, z, yw + tw, o
    if f < 1440:   # slammed onto the bed (it breaks), rolls off
        u = smooth(ramp(f, 1400, 1406)); x, z = lerp(JL[0], -1.6, u), lerp(JL[1], -0.9, u); y = lerp(0.0, 0.7, u) - 0.5 * smooth(ramp(f, 1416, 1430))
        return x, max(0.0, y), z, 60, {'L': 'up', 'R': 'up', 'expr': 'shock'}
    if f < 1745: return -1.3, 0.0, -0.6, pick(f, [(1440, 45), (1556, 80)]), {'L': 'hip', 'R': 'holdUp' if f < 1605 else 'hang', 'expr': pick(f, [(1440, 'grin'), (1556, 'shock'), (1600, 'nervous')]), 'tremble': 1 if 1576 <= f < 1745 else 0}
    if f < 1770:   # dives under the bed
        u = smooth(ramp(f, 1745, 1766)); x, z = lerp(-1.3, -2.2, u), lerp(-0.6, -1.4, u); y = 0.25 * math.sin(math.pi * u) - 0.9 * smooth(ramp(f, 1755, 1768))
        return x, y, z, -60, {'L': 'up', 'R': 'up', 'expr': 'shock', 'lean': 0.6}
    return None
def actors(f, sid):
    out = []; st = SID[sid][3]; ox = SX[st]
    if sid in ('s01', 's02', 's39'):
        out.append(A('you', {'expr': pick(f, [(0, 'nervous'), (40, 'shock'), (90, 'think')]) if sid != 's39' else 'smile', 'L': 'hang',
                             'R': pick(f, [(0, 'mouth'), (50, 'hang')]) if sid != 's39' else pick(f, [(1883, 'wave'), (1905, 'hang')]),
                             'blink': blink(f, 1), 'yaw': pick(f, [(0, 200), (59, 160)]) if sid != 's39' else 10}, (0.0, 0, -1.3), KID, ox))
    elif st == 'stage':                       # the intro: both on their platforms
        sx, sz = (-1.6, -0.6)
        if sid == 's07' and f >= 329: sx, sz = glitch_mix(f, 330, (-1.6, -0.6), (0.0, 0.6))
        out.append(SL(f, (sx, 0.12 if sx < -1 else 0.0, sz), {'yaw': 25 if sx < -1 else 0, 'tilt': pick(f, [(159, 0), (186, 6), (230, -4), (290, 8)])}, ox))
        jy = 0.12 if f >= 192 else -3.0
        if 192 <= f < 206: jy = lerp(-0.6, 0.12, back(ramp(f, 192, 204)))
        out.append(JF(f, (1.6, jy, -0.6), {'yaw': -25, 'L': pick(f, [(159, 'hip'), (420, 'cross')]), 'R': pick(f, [(159, 'wave'), (220, 'hip'), (420, 'cross')]),
                                           'expr': pick(f, [(159, 'grin'), (438, 'smirk'), (458, 'grin')]), 'tilt': pick(f, [(351, 0), (395, 8), (430, -6)])}, ox))
    else:
        # you: asleep, then under the covers (the lump) until the end
        if f < 690:
            out.append(A('you', {'pose': 'lie', 'expr': pick(f, [(487, 'sleepy'), (560, 'nervous'), (600, 'shock')]), 'L': 'hang', 'R': 'hang',
                                 'blink': f < 556, 'tremble': 1 if f >= 600 else 0, 'look': pick(f, [(487, 0), (600, 0.4), (640, -0.5)])}, BED_LIE, KID, ox))
        elif f >= 1782:
            out.append(A('you', {'pose': 'lie', 'expr': pick(f, [(1790, 'nervous'), (1830, 'think'), (1862, 'smile')]), 'L': 'hang', 'R': 'hang', 'blink': blink(f, 2),
                                 'look': -0.5}, (BED_LIE[0] + 0.12, BED_LIE[1] - 0.2, BED_LIE[2] + 0.05), KID, ox))
        # Slender Man
        if f < 1721:
            x, z = slender_xz(f)
            if 1690 <= f < 1720: x, z = path(f, [(1690, S3), (1712, WIN)])
            yaw = 180 if f < 800 else (-90 if f < 1199 else 90)
            if f >= 1690: yaw = 160
            o = {'yaw': yaw, 'tilt': pick(f, [(0, 0), (560, 10), (620, -8), (690, 12), (1556, 0)]), 'L': 'hang', 'R': 'hang', 'tremble': 1 if 1576 <= f < 1690 else 0,
                 'lean': 0.35 if (1262 <= f < 1274 or 1306 <= f < 1318) else (0.2 if 900 <= f < 915 else 0), 'walk': 1 if 1690 <= f < 1712 else 0}
            if 1556 <= f < 1690: o['tilt'] = 18 * smooth(ramp(f, 1556, 1566))    # turns his blank head towards Mom
            sg = stagger(f); dg = dodge(f)
            if sg > 0: x -= 0.74 * 0.3 * sg; z -= 0.67 * 0.3 * sg; o['tilt'] = o['tilt'] - 28 * sg
            if dg > 0: x += 0.4 * 0.25 * dg; z += 0.92 * 0.25 * dg; o['tilt'] = o['tilt'] + 22 * dg
            out.append(SL(f, (x, 0, z), o, ox))
        js = jeff_state(f)
        if js:
            x, y, z, yaw, o = js; o = dict(o); o['yaw'] = yaw
            out.append(JF(f, (x, y, z), o, ox))
        if f >= 1515:   # Mom in the doorway
            mx = lerp(3.4, 2.55, smooth(ramp(f, 1515, 1540)))
            out.append(A('mom', {'yaw': -90, 'expr': pick(f, [(1515, 'stern'), (1623, 'angry'), (1663, 'fume'), (1736, 'stern'), (1841, 'smugsmile')]),
                                 'L': pick(f, [(1515, 'hip'), (1841, 'cross')]), 'R': pick(f, [(1515, 'hip'), (1623, 'point'), (1700, 'hip'), (1841, 'cross')]),
                                 'blink': blink(f, 3), 'walk': 1 if 1515 <= f < 1540 else 0, 'lean': 0.3 if 1663 <= f < 1680 else 0}, (mx, 0, 0.05), ADULT, ox))
    for a in out:
        if a['opts'].get('yaw') is None: a['opts'].pop('yaw', None)
    return out

def hud(tex, Cm, u, v, frac, w, dist=None, roll=0.0):
    P, Lk = Cm['pos'], Cm['look']; fw = [Lk[i] - P[i] for i in range(3)]; n = math.sqrt(sum(c * c for c in fw)); fw = [c / n for c in fw]
    rt = [-fw[2], 0, fw[0]]; rn = math.hypot(rt[0], rt[2]) or 1; rt = [rt[0] / rn, 0, rt[2] / rn]
    up = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]]
    D = dist or min(0.5, 0.6 * n); Hh = 2 * D * math.tan(math.radians(Cm['fov']) / 2); W = Hh * 9 / 16
    pos = [P[i] + fw[i] * D + rt[i] * u * W + up[i] * v * Hh for i in range(3)]
    return {'tex': tex, 'pos': pos, 'yaw': math.degrees(math.atan2(-fw[0], -fw[2])), 'pitch': math.degrees(math.asin(fw[1])), 'roll': roll, 's': max(0.001, frac * W / w)}
def tent_fx(f, sid, ox, acts):
    """Slender's tentacles: hidden until they burst out (903); reach for Jeff / the posters on the beats."""
    sl = next((a for a in acts if a['who'] == 'slender'), None); jf = next((a for a in acts if a['who'] == 'jeff'), None)
    if sl is None or f < 900 or f >= 1690: return None
    yaw = sl['opts'].get('yaw', 0); ya = math.radians(yaw)
    base = [sl['x'] - math.sin(ya) * 0.12, 1.42 * sl['s'] / 0.65 * TALL * 0.75, sl['z'] - math.cos(ya) * 0.12]
    spread = back(ramp(f, 903, 915)) if f < 1556 else 1.0 - 0.3 * smooth(ramp(f, 1556, 1570))
    reach = None; rw = 0.0
    def at_jeff(h=0.7): return [jf['x'], jf['y'] + h * jf['s'] / 0.65, jf['z']] if jf else None
    if 957 <= f < 1012 and jf: reach = at_jeff(); rw = smooth(ramp(f, 957, 966)) * (1 - smooth(ramp(f, 1004, 1012)))
    for c in (1268, 1312):          # "Tentacles." strikes
        if c - 4 <= f < c + 14 and jf: reach = at_jeff(1.0); rw = back(ramp(f, c - 4, c + 2)) * (1 - smooth(ramp(f, c + 6, c + 14)))
    for c, tgt in ((1362, (-2.95, 1.75, 1.0)), (1372, (2.95, 1.75, 1.6)), (1384, (1.5, 1.95, -2.95))):     # the posters
        if c - 4 <= f < c + 10: reach = [tgt[0] + ox, tgt[1], tgt[2]]; rw = back(ramp(f, c - 4, c + 1)) * (1 - smooth(ramp(f, c + 3, c + 10)))
    if 1396 <= f < 1412 and jf: reach = at_jeff(0.6); rw = back(ramp(f, 1396, 1402)) * (1 - smooth(ramp(f, 1404, 1412)))
    if 1576 <= f < 1690: reach = [sl['x'] + 0.6, 2.3, sl['z'] + 0.3]; rw = 0.25          # frozen, mid-air
    return {'base': base, 'yaw': yaw, 'spread': spread, 'reach': reach, 'rw': rw}
def lamp_fx(f, ox, acts):
    jf = next((a for a in acts if a['who'] == 'jeff'), None)
    desk = {'pos': [ox - 2.55, 0.79, 1.95], 'rot': [0, 30, 0]}
    if f < 1145 or jf is None: return desk if f < 1145 else ({'pos': [ox - 1.1, 0.02, -0.4], 'rot': [80, 20, 0]} if f >= 1745 else None)
    ya = math.radians(jf['opts'].get('yaw', 0)); fx_, fz_ = math.sin(ya), math.cos(ya); rx_, rz_ = math.cos(ya), -math.sin(ya)
    k = jf['s'] / 0.65; y = jf['y'] + 1.2 * k
    pit = swing(f)[1] if f < 1400 else -15
    pos = [jf['x'] - rx_ * 0.22 + fx_ * 0.1, y, jf['z'] - rz_ * 0.22 + fz_ * 0.1]
    if f >= 1605: pos = [jf['x'] - rx_ * 0.25, jf['y'] + 0.55 * k, jf['z'] - rz_ * 0.25]     # lowered, sheepish
    return {'pos': pos, 'rot': [pit, jf['opts'].get('yaw', 0), 15], 'hold': 1}
def bill(tex, pos, Cm, size, roll=0.0, toward=0.0):
    P, Lk = Cm['pos'], Cm['look']; fw = [Lk[i] - P[i] for i in range(3)]; n = math.sqrt(sum(c * c for c in fw)); fw = [c / n for c in fw]
    p = [pos[i] - fw[i] * toward for i in range(3)]
    return {'tex': tex, 'pos': p, 'yaw': math.degrees(math.atan2(-fw[0], -fw[2])), 'pitch': math.degrees(math.asin(fw[1])), 'roll': roll, 's': max(0.001, size)}
def pop(f, c, ln=9): return back(ramp(f, c, c + 3)) * (1 - smooth(ramp(f, c + ln - 3, c + ln))) if c <= f < c + ln else 0.0
def impacts(f, ox, acts, Cm, o, cards):
    jf = next((a for a in acts if a['who'] == 'jeff'), None); sl = next((a for a in acts if a['who'] == 'slender'), None)
    def at(a, h): return [a['x'], a['y'] + h, a['z']]
    ev = [(849, 'fx_splat', lambda: [ox - 2.8, 1.55, 0.75], 0.95, (ox - 2.75, 1.2, 0.75)),
          (1005, 'fx_smash', lambda: [ox + 2.3, 1.45, -1.85], 0.95, (ox + 2.4, 0.9, -1.85)),
          (1040, 'fx_pow', lambda: [ox + 2.3, 1.35, -1.85], 0.85, (ox + 2.3, 0.6, -1.85)),
          (1268, 'fx_pow', lambda: at(jf, 0.95) if jf else None, 0.7, 0.4),
          (1290, 'fx_bonk', lambda: at(sl, 1.35) if sl else None, 0.75, 0.6),
          (1312, 'fx_pow', lambda: at(jf, 0.95) if jf else None, 0.7, 0.4),
          (1334, 'fx_bonk', lambda: at(sl, 1.35) if sl else None, 0.75, 0.6),
          (1404, 'fx_crash', lambda: [ox - 2.1, 1.35, -1.0], 1.0, (ox - 2.2, 0.55, -1.2))]
    for c, tx, pf, sz, dust in ev:
        k = pop(f, c, 10); tw = dust if isinstance(dust, float) else 0.0
        if isinstance(dust, float): dust = None
        if k > 0.01:
            p = pf()
            if p:
                cards.append(bill('fx_burst', p, Cm, sz * 1.35 * k, roll=(c * 37) % 40 - 20, toward=tw + 0.02))
                cards.append(bill(tx, p, Cm, sz * k, roll=(c * 13) % 24 - 12, toward=tw + 0.08))
        if dust and c <= f < c + 16: o['dust'] = {'pos': list(dust), 's': 0.2}
    for c in SWINGS:    # smear arc on every swing
        k = pop(f, c - 3, 6)
        if k > 0.01 and jf:
            ya = math.radians(jf['opts'].get('yaw', 0))
            p = [jf['x'] + math.sin(ya) * 0.4, jf['y'] + 1.05 * jf['s'] / 0.65, jf['z'] + math.cos(ya) * 0.4]
            cards.append(bill('fx_smear', p, Cm, 0.9 * k, roll=-35, toward=0.0))
def lids(f, Cm, cards):
    pass
def fx(f, sid, Cm):
    st = SID[sid][3]; ox = SX[st]; o = {}; cards = []
    acts = actors(f, sid)
    if st == 'stage':
        def spin(t0, t1, turns): return 360 * turns * (1 - (1 - smooth(ramp(f, t0, t1))) ** 2)
        o['wheelR'] = spin(0, 118, 4) if sid != 's39' else 360 * 4 + 720 * ramp(f, 1883, 1917)
        o['wheelB'] = spin(30, 188, 5) if sid != 's39' else 360 * 5 - 720 * ramp(f, 1883, 1917)
        o['winR'] = back(ramp(f, 122, 134)) if sid != 's39' else 0.0
        o['winB'] = back(ramp(f, 190, 202)) if sid != 's39' else 0.0
        o['vs'] = back(ramp(f, 159, 171)) * (1 - smooth(ramp(f, 270, 282))) if sid in ('s04', 's05') else 0.0
        if sid == 's04':
            k = back(ramp(f, 162, 172)) * (1 - smooth(ramp(f, 184, 190)))
            if k > 0.01: cards.append(hud('name_slender', Cm, 0, 0.36, 0.74 * k, 1.6, roll=-3))
            k = back(ramp(f, 196, 206)) * (1 - smooth(ramp(f, 222, 230)))
            if k > 0.01: cards.append(hud('name_jeff', Cm, 0, -0.32, 0.8 * k, 1.6, roll=3))
    if st == 'house':
        o['door'] = smooth(ramp(f, 1514, 1532))
        o['hall'] = 0.08 * smooth(ramp(f, 1450, 1500)) + 0.92 * smooth(ramp(f, 1514, 1530))
        o['covers'] = 0.6 if f < 690 else (smooth(ramp(f, 690, 698)) if f < 1782 else 0.6)
        o['lump'] = 1 if 690 <= f < 1782 else 0
        o['closet'] = 1.0 if f < 990 else (1.0 - smooth(ramp(f, 1006, 1012)) if f < 1040 else back(ramp(f, 1040, 1046)))
        if f < 990: o['closet'] = 0.0
        if 990 <= f < 1006: o['closet'] = smooth(ramp(f, 990, 998))
        o['closetw'] = (1 - ramp(f, 1012, 1036)) if 1012 <= f < 1036 else 0.0
        o['bedbreak'] = back(ramp(f, 1404, 1414)) if f >= 1404 else 0.0
        o['bedshake'] = 1.0 - ramp(f, 1404, 1440) if 1404 <= f < 1440 else (0.6 if 692 <= f < 704 else 0.0)
        o['shred'] = {'pdino': 1 if f >= 1364 else 0, 'pspace': 1 if f >= 1374 else 0, 'pband': 1 if f >= 1386 else 0}
        o['curtain'] = smooth(ramp(f, 1716, 1724)) * (1 - smooth(ramp(f, 1760, 1800)))
        t = tent_fx(f, sid, ox, acts)
        if t: o['tent'] = t
        lp = lamp_fx(f, ox, acts)
        if lp: o['lamp'] = lp
        impacts(f, ox, acts, Cm, o, cards)
        if sid == 's10':
            k = back(ramp(f, 494, 504)) * (1 - smooth(ramp(f, 528, 536)))
        if sid == 's32':
            k = back(ramp(f, 1552, 1562)) * (1 - smooth(ramp(f, 1570, 1576)))
            if k > 0.01: cards.append(hud('name_mom', Cm, 0, 0.36, 0.6 * k, 1.6, roll=-3))
        if sid == 's38':
            k = back(ramp(f, 1852, 1864))
            if k > 0.01: cards.append(hud('winner', Cm, 0, 0.3, 0.7 * k, 1.0, roll=-4 + 2 * math.sin(f * 0.15)))
    for g in GLITCH:   # teleport flash: full-frame glitch bars
        if g - 1 <= f <= g + 1 and not (st == 'stage' and g != 330):
            cards.append(hud('glitch%d' % (f % 3), Cm, 0.03 * ((f * 7) % 5 - 2), 0, 1.05, 0.5625, dist=0.2, roll=0))
    if cards: o['cards'] = cards
    return o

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
