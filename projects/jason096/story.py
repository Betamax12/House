"""Jason vs the Wendigo: shot timeline -> data/frames.json for the Blender 3D driver.
Timed to work/voice_tight.wav (75.9 s; word frames in work/words_aligned.json) -> 2280 frames @ 30 fps. World coords: three.js Y-up metres.
Sets: 'reel' (x -120: two card reels), 'stage' (x 0: VS cards + platforms at x -1.6 (Wendigo, red) / +1.6 (Jason, blue)),
      'house' = the cabin (x 120: room x -3..3, z -3..3, ceiling 3.4; bed on the left wall (-2.3, -1.4); window in the back wall x -1..0.4;
               fireplace (1.75, -2.72); door in the right wall z -0.5..0.5; breakable log panel in the right wall z 1.0..2.2; yard outside x > 3).
Every clause gets a story action and a camera move. Bodies act pose-to-pose; camera, face and FX keep frames alive."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); TOTAL = 2280
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(f, a, b): return clamp((f - a) / float(b - a))
def smooth(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def easeout(t): t = clamp(t); return 1 - (1 - t) ** 3
def easein(t): t = clamp(t); return t * t * t
def back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def L3(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]
SX = {'stage': 0, 'house': 120, 'reel': -120}
KID = 0.49; CH = 3.4
SHOTS = [  # id, first, last, set, dissolve frames into the next shot
    ('s01', 0, 57, 'house', 3), ('s02', 58, 121, 'house', 3), ('s03', 122, 204, 'house', 3), ('s04', 205, 242, 'house', 2),
    ('s05', 243, 292, 'reel', 3), ('s06', 293, 354, 'reel', 3),
    ('s07', 355, 395, 'stage', 3), ('s08', 396, 417, 'stage', 3), ('s09', 418, 455, 'stage', 3), ('s10', 456, 495, 'stage', 3), ('s11', 496, 522, 'stage', 3),
    ('s12', 523, 606, 'stage', 3), ('s13', 607, 662, 'stage', 3), ('s14', 663, 709, 'stage', 3), ('s15', 710, 788, 'stage', 5),
    ('s16', 789, 839, 'house', 3), ('s17', 840, 888, 'house', 3), ('s18', 889, 956, 'house', 3), ('s19', 957, 998, 'house', 3),
    ('s20', 999, 1043, 'house', 3), ('s21', 1044, 1072, 'house', 3), ('s22', 1073, 1107, 'house', 3), ('s23', 1108, 1161, 'house', 3),
    ('s24', 1162, 1227, 'house', 3), ('s25', 1228, 1315, 'house', 3), ('s26', 1316, 1393, 'house', 3), ('s27', 1394, 1489, 'house', 3),
    ('s28', 1490, 1536, 'house', 3), ('s29', 1537, 1597, 'house', 3), ('s30', 1598, 1636, 'house', 3), ('s31', 1637, 1665, 'house', 3),
    ('s32', 1666, 1716, 'house', 3), ('s33', 1717, 1758, 'house', 3), ('s34', 1759, 1794, 'house', 3), ('s35', 1795, 1866, 'house', 3),
    ('s36', 1867, 1904, 'house', 2), ('s37', 1905, 1948, 'house', 3), ('s38', 1949, 1971, 'house', 3), ('s39', 1972, 2045, 'house', 3),
    ('s40', 2046, 2086, 'house', 3), ('s41', 2087, 2166, 'house', 3), ('s42', 2167, 2238, 'house', 3), ('s43', 2239, 2279, 'reel', 0)]
SID = {s[0]: s for s in SHOTS}
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]
WR, WB = (-1.05, 3.0, -3.85), (1.05, 3.0, -3.85)
RC = (0, 3.2, 0)
CLK = (-1.35, 0.68, -2.65)
WIN = (-0.3, 1.6, -2.97)
FIRE = (1.75, 0.45, -2.55)
HOLE = (3.0, 1.2, 1.6)
KIDHEAD = (-2.3, 1.0, -1.95)
BED_LIE = (-2.3, 0.88, -1.0)
JMID = (0.7, 0.0, -0.2)       # Jason's mark in the middle of the room (facing the bed)
def K(f, t, az, el, d, fov=44, roll=0.0, ease='smooth', dy=-0.08): return (f, t, az, el, d, fov, roll, ease, dy)
HJ, HW = (1.25, 0.0, 0.35), (-0.55, 0.0, -0.35)     # hook face-off
JM = (0.75, 0.0, -0.15)                              # Jason's mark after the door
JF, WF = (2.35, 0.0, -2.1), (1.75, 0.0, -1.23)        # fireplace smash (Wendigo's skull in the firebox)
W2, J2 = (1.3, 0.0, 0.6), (2.1, 0.0, 1.1)        # mask rip + throw
J3, J4 = (2.4, 0.0, 1.4), (2.38, 0.0, 1.18)        # back in / the swing
JB = (-0.95, 0.0, -0.75)                             # Jason at the foot of the bed
PCUT = (1.33, 1.3, 0.62)
PFL = (1.1, 0.7, 0.75)
BITE_HOOK = 'R'
W2B = (0.98, 0.0, 0.4)   # the Wendigo a step back for the mask rip (its head above Jason's, not in front of his face)
CAM = {
  's01': [K(0, 'jason', -80, -8, 3.2, 46, 0, 'easeout'), K(30, 'jason', -86, -12, 2.5, 44), K(57, 'jason', -90, -14, 1.9, 42)],
  's02': [K(58, 'wen', 16, 4, 3.0, 44, 0, 'easeout'), K(90, 'wen', 22, 0, 2.5, 42), K(121, 'wen', 26, -4, 2.2, 42)],
  's03': [K(122, ['jason', 'wen'], 42, 6, 4.2, 46, 0, 'easeout'), K(170, ['jason', 'wen'], 46, 4, 3.6, 46), K(204, 'wen', 50, 2, 2.8, 44)],
  's04': [K(205, ['jason', 'wen'], -140, 18, 3.2, 46, 0, 'easeout'), K(214, ['jason', 'wen'], -145, 28, 2.6, 48, 0, 'easeout'), K(242, ['jason', 'wen'], -148, 30, 2.3, 48)],
  's05': [K(243, (0, 3.45, 0), 0, 0, 7.9, 44, 0, 'linear', 0), K(272, (0, 3.5, 0), 1.5, 0, 7.2, 44, 0, 'smooth', 0), K(283, (0, 4.4, 0), 0, 0, 4.6, 42, 0, 'easeout', 0), K(292, (0, 4.4, 0), 0, 0, 4.2, 42, 0, 'smooth', 0)],
  's06': [K(293, (0, 2.85, 0), -2, 0, 6.6, 44, 0, 'linear', 0), K(330, (0, 2.9, 0), 0, 0, 7.3, 44, 0, 'smooth', 0), K(343, (0, 2.0, 0), 0, 0, 4.4, 42, 0, 'easeout', 0), K(354, (0, 2.0, 0), 0, 0, 3.8, 42, 0, 'smooth', 0)],
  's07': [K(355, WB, 0, 0, 2.9, 40, 0, 'easeout'), K(395, WB, 0, 0, 2.4, 40)],
  's08': [K(396, (0, 2.0, -2.4), 0, 2, 4.6, 44, 0, 'easeout'), K(417, (0, 1.9, -1.6), 0, 2, 5.6, 46)],
  's09': [K(418, WR, 0, 0, 2.9, 40, 0, 'easeout'), K(455, WR, 0, 0, 2.4, 40)],
  's10': [K(456, 'jason', -20, 4, 3.6, 46, 0, 'easeout'), K(474, 'jason', -25, 2, 2.8, 44), K(495, 'jason', -15, 0, 2.4, 42)],
  's11': [K(496, 'jason', -25, 2, 1.35, 40, 0, 'easeout'), K(522, 'jason', -20, 0, 1.05, 38)],
  's12': [K(523, 'jason', -30, -10, 3.2, 46, 0, 'easeout'), K(560, 'jason', -20, -14, 2.6, 46), K(606, 'jason', -25, -6, 2.2, 44)],
  's13': [K(607, 'wen', 25, -6, 4.6, 48, 0, 'easeout'), K(640, 'wen', 20, -18, 3.6, 50), K(662, 'wen', 15, -12, 3.1, 48)],
  's14': [K(663, 'wen', 30, 6, 1.9, 42, 0, 'easeout'), K(709, 'wen', 20, 4, 1.5, 40)],
  's15': [K(710, ['wen', 'jason'], 0, 6, 5.4, 48, 0, 'easeout'), K(750, ['wen', 'jason'], 5, 4, 5.0, 48), K(788, 'wen', 20, 2, 2.3, 44)],
  's16': [K(789, CLK, 30, 6, 0.75, 36, 0, 'linear'), K(839, ['camper', CLK], 40, 26, 2.4, 44, 0, 'smooth')],
  's17': [K(840, (-0.6, 1.5, -2.0), 20, 8, 3.0, 46, 0, 'easeout'), K(888, (-0.8, 1.3, -1.5), 35, 12, 4.2, 48)],
  's18': [K(889, WIN, 10, 2, 2.6, 42, 0, 'easeout'), K(925, WIN, 5, 0, 1.9, 40), K(956, WIN, 0, 0, 1.5, 38)],
  's19': [K(957, KIDHEAD, 150, 55, 0.95, 40, 0, 'easeout'), K(998, KIDHEAD, 165, 62, 0.8, 38)],
  's20': [K(999, (2.95, 1.2, 0), -75, 4, 3.0, 44, 0, 'easeout'), K(1014, (2.95, 1.3, 0), -80, 2, 2.6, 46, 0, 'easeout'), K(1043, 'jason', -85, -4, 2.4, 44)],
  's21': [K(1044, 'jason', -70, -14, 2.4, 46, 0, 'easeout'), K(1072, 'jason', -80, -18, 1.9, 44)],
  's22': [K(1073, ['jason', 'camper'], 40, 24, 4.6, 50, 0, 'easeout'), K(1107, ['jason', 'camper'], 46, 20, 4.2, 50)],
  's23': [K(1108, WIN, -22, 4, 3.4, 46, 0, 'easeout'), K(1136, WIN, -25, 2, 2.8, 48, 0, 'easeout'), K(1161, (-0.3, 2.6, -2.0), -28, -20, 3.0, 50)],
  's24': [K(1162, 'wen', 30, -25, 3.0, 50, 0, 'easeout'), K(1200, 'wen', 40, -30, 2.6, 50), K(1227, ['wen', 'jason'], 30, -10, 3.4, 48)],
  's25': [K(1228, ['wen', 'jason'], 10, 4, 3.6, 46, 0, 'easeout'), K(1276, 'jason', 20, 2, 2.3, 44, 0, 'easeout'), K(1315, 'jason', 25, 0, 2.0, 42)],
  's26': [K(1316, 'jason', 15, 0, 1.4, 38, 0, 'easeout'), K(1393, 'jason', 20, -2, 1.15, 36)],
  's27': [K(1394, ['jason', 'wen'], -40, 10, 3.6, 48, 0, 'easeout'), K(1436, (1.7, 0.9, -2.0), -62, 16, 3.8, 48), K(1448, (1.8, 0.8, -2.2), -70, 14, 3.4, 50, 0, 'easeout'), K(1489, (1.8, 0.8, -2.2), -66, 14, 3.7, 48)],
  's28': [K(1490, (1.8, 1.0, -1.8), -40, 10, 3.6, 52, 0, 'easeout'), K(1536, ['wen', 'jason'], -30, 6, 4.0, 50)],
  's29': [K(1537, ['wen', 'jason'], -80, 12, 3.2, 46, 0, 'easeout'), K(1586, 'jason', -82, 4, 1.9, 42, 0, 'easeout'), K(1597, 'jason', -84, 2, 1.7, 42)],
  's30': [K(1598, ['wen', 'jason'], -75, 6, 3.8, 48, 0, 'easeout'), K(1617, HOLE, -60, 4, 3.4, 50, 0, 'easeout'), K(1636, HOLE, -66, 2, 3.8, 50)],
  's31': [K(1637, 'wen', 30, 0, 2.6, 44, 0, 'easeout'), K(1665, 'wen', 26, -2, 2.2, 42)],
  's32': [K(1666, 'jason', -110, 4, 3.8, 46, 0, 'easeout'), K(1716, 'jason', -105, 2, 3.0, 44)],
  's33': [K(1717, 'jason', -90, 4, 3.0, 46, 0, 'easeout'), K(1758, 'jason', -75, -6, 2.2, 44)],
  's34': [K(1759, 'jason', -150, 0, 1.4, 40, 0, 'easeout'), K(1794, 'jason', -145, -2, 1.1, 38)],
  's35': [K(1795, 'wen', 30, 4, 2.1, 44, 0, 'easeout'), K(1830, 'wen', 34, 0, 1.6, 42), K(1866, ['wen', 'jason'], -60, 4, 3.8, 48, 0, 'easeout')],
  's36': [K(1867, ['wen', 'jason'], -70, 6, 3.6, 48, 0, 'easeout'), K(1889, ['wen', 'jason'], -66, 4, 3.0, 50, 0, 'easeout'), K(1904, ['wen', 'jason'], -62, 4, 3.2, 48)],
  's37': [K(1905, PCUT, -60, 10, 3.4, 48, 0, 'easeout'), K(1948, PCUT, -54, 16, 3.0, 46)],
  's38': [K(1949, PFL, -120, 38, 4.2, 46, 0, 'easeout'), K(1971, PFL, -116, 36, 3.8, 44)],
  's39': [K(1972, PFL, -150, 35, 4.3, 46, 0, 'easeout'), K(2045, PFL, -144, 33, 3.9, 44)],
  's40': [K(2046, 'jason', -150, 4, 3.2, 44, 0, 'easeout'), K(2086, 'jason', -146, 0, 2.6, 44)],
  's41': [K(2087, ['jason', PFL], 40, 36, 4.2, 48, 0, 'easeout'), K(2166, ['jason', PFL], 48, 34, 3.8, 46)],
  's42': [K(2167, 'jason', -132, -8, 1.8, 48, 0, 'easeout'), K(2238, 'jason', -128, -10, 1.4, 44)],
  's43': [K(2239, RC, 0, 0, 7.8, 44, 0, 'linear', 0), K(2279, RC, -1.5, 0, 6.9, 44, 0, 'smooth', 0)],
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
BOUND = {'reel': (-6.5, 6.5, -3.0, 12.0, 12.0), 'stage': (-6.5, 6.5, -3.0, 6.0, 5.5)}
def BX(x, z, w, d, h, m=0.25): return (x - w / 2 - m, x + w / 2 + m, z - d / 2 - m, z + d / 2 + m, h)
OBST = {'reel': [], 'stage': [BX(-1.6, -0.6, 1.8, 1.8, 0.3), BX(1.6, -0.6, 1.8, 1.8, 0.3)],
        'house': [BX(-2.3, -1.4, 1.2, 2.2, 1.35), BX(-1.35, -2.7, 0.55, 0.5, 0.85), BX(1.75, -2.72, 1.5, 0.6, 9.0), BX(-1.0, 1.9, 1.1, 0.7, 0.85), BX(-1.75, 1.75, 0.5, 0.5, 1.0)]}

def _rot(v, pitch, yaw, flip=False):
    x, y, z = v
    if flip: y, z = -y, -z
    p = math.radians(pitch); y, z = y * math.cos(p) - z * math.sin(p), y * math.sin(p) + z * math.cos(p)
    w = math.radians(yaw); return (x * math.cos(w) + z * math.sin(w), y, -x * math.sin(w) + z * math.cos(w))
def wen_head_local(o):
    cr = o.get('crouch', 0); hu = o.get('hunch', 0.55) + 0.2 * o.get('run', 0)
    Py, Pz = 1.18 - 0.35 * cr, -0.05; sy, sz = math.cos(hu), math.sin(hu)
    Cy, Cz = Py + sy * 0.5, Pz + sz * 0.5; Ny, Nz = Cy + sy * 0.3, Cz + sz * 0.3
    return (0.0, Ny + 0.12 - 0.15 * hu + 0.1, Nz + 0.22 + 0.06 * hu)
def head(a):
    o = a['opts']
    if a['who'] == 'jason':
        d = _rot((0, 1.85 - 0.18 * o.get('crouch', 0), 0.05), o.get('pitch', 0), o.get('yaw', 0)); return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    if a['who'] == 'wen':
        d = _rot(wen_head_local(o), o.get('pitch', 0), o.get('yaw', 0), o.get('ceiling', 0) > 0.5); return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    if o.get('pose') == 'lie': return (a['x'], a['y'] + 0.1, a['z'] - 1.25 * a['s'] / 0.65)
    return (a['x'], a['y'] + 1.3 * a['s'] / 0.65, a['z'])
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
def shake(f):
    a = 0.0
    for c, amp, ln in HITS:
        if c <= f < c + ln: a = max(a, amp * (1 - (f - c) / ln))
    return a
def house_clamp(p, T, ox, f):
    """Cabin walls: inside x -2.85..2.85, z -2.8..2.85, y < 3.15. The right wall (x 2.85..3.4) can only be crossed
    through the open door (|z| < 0.4) or the broken log panel (z 1.1..2.1) once it is smashed. Outside: the yard."""
    lx = p[0] - ox; tx = T[0] - ox
    lx = max(-2.72, lx)
    if tx < 2.95: lx = min(lx, 2.7)          # subject inside -> camera stays inside
    if 2.85 < lx < 3.4:
        gap = (f >= 1016 and abs(p[2]) < 0.4 and p[1] < 2.05) or (f >= 1612 and 1.1 < p[2] < 2.1 and p[1] < 2.3)
        if not gap: lx = 2.7 if lx < 3.12 else 3.45
    if lx <= 2.85: p[2] = max(-2.68, min(2.72, p[2])); p[1] = max(0.18, min(p[1], 3.15))
    else: p[2] = max(-4.0, min(6.0, p[2])); p[1] = max(0.25, min(p[1], 5.0)); lx = min(lx, 11.0)
    p[0] = ox + lx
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
    if st == 'house': house_clamp(p, T, ox, f)
    else:
        x0, x1, z0, z1, y1 = BOUND[st]
        p[0] = ox + max(x0, min(x1, p[0] - ox)); p[2] = max(z0, min(z1, p[2])); p[1] = max(0.18, min(p[1], y1))
    for (bx0, bx1, bz0, bz1, h) in OBST[st]:
        lx = p[0] - ox
        if p[1] > h or not (bx0 < lx < bx1 and bz0 < p[2] < bz1): continue
        m_ = min((lx - bx0, 'x0'), (bx1 - lx, 'x1'), (p[2] - bz0, 'z0'), (bz1 - p[2], 'z1'))[1]
        if m_ == 'x0': p[0] = ox + bx0
        elif m_ == 'x1': p[0] = ox + bx1
        elif m_ == 'z0': p[2] = bz0
        else: p[2] = bz1
    for a in acts:
        if a['opts'].get('pose') == 'lie' or a['opts'].get('ceiling') or abs(a['opts'].get('pitch', 0)) > 40: continue
        if p[1] > a['y'] + (2.6 if a['who'] in ('jason', 'wen') else 1.4): continue
        dx, dz = p[0] - a['x'], p[2] - a['z']; dd = math.hypot(dx, dz)
        if dd < 0.6: k_ = 0.6 / max(dd, 1e-3); p[0] = a['x'] + dx * k_; p[2] = a['z'] + dz * k_
    if st == 'house': house_clamp(p, T, ox, f)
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
def yaw_to(a, b): return math.degrees(math.atan2(b[0] - a[0], b[2] - a[2]))
def ylerp(a, b, u): d = (b - a + 180) % 360 - 180; return a + d * u
def snapv(f, keys, n=4):
    """Pose-to-pose: hold each value, snap to the next one over n frames (back-eased)."""
    v = keys[0][1]
    for (k0, a), (k1, b) in zip(keys, keys[1:]):
        if f >= k1: v = b
        elif f >= k0: v = a
    for (k0, a), (k1, b) in zip(keys, keys[1:]):
        if k1 <= f < k1 + n: return lerp(a, b, back(ramp(f, k1, k1 + n)))
    return v
def snapy(f, keys, n=4):
    for (k0, a), (k1, b) in zip(keys, keys[1:]):
        if k1 <= f < k1 + n: return ylerp(a, b, back(ramp(f, k1, k1 + n), 1.2))
    return pick(f, keys)
YJW_H = yaw_to(HJ, HW); YWJ_H = yaw_to(HW, HJ)
YJ2 = yaw_to(J2, W2); YW2 = yaw_to(W2, J2); YTHROW = yaw_to(J2, HOLE)
YJ4 = yaw_to(J4, W2); YW4 = yaw_to(W2, J4); YKID = yaw_to(J4, KIDHEAD)
def jason_house(f):
    """-> (pos, opts) or None. Jason: hook face-off, door entrance, bite, fireplace smash, mask rip, the throw, the walk back, the swing, the bed."""
    o = {'mask': 1, 'arms': 'hang', 'hunch': 0.12}
    if f < 243:
        o.update(yaw=YJW_H, arms=pick(f, [(0, 'hang'), (32, 'raise'), (205, 'raise')]), head_tilt=snapv(f, [(0, 0), (32, -8), (122, 0), (181, 6), (214, -6)]),
                 crouch=snapv(f, [(0, 0), (122, 0.25), (205, 0.35)]), lean=snapv(f, [(0, 0), (214, 0.15)]))
        return HJ, o
    if f < 999: return None
    if f < 1073:
        p = path(f, [(1016, (3.9, 0, 0)), (1036, (2.3, 0, 0))])
        o.update(yaw=-90, walk=1 if 1016 <= f < 1036 else 0, arms='raise' if f >= 1051 else 'hang', head_tilt=snapv(f, [(999, 0), (1051, -8)]))
        return p, o
    if f < 1162:
        p = path(f, [(1078, (2.3, 0, 0)), (1100, JM)])
        y = ylerp(-90, yaw_to(JM, BED_LIE), smooth(ramp(f, 1076, 1086)))
        y = snapy(f, [(1073, y), (1140, yaw_to(JM, WIN))]) if f >= 1140 else y
        o.update(yaw=y, walk=1 if 1078 <= f < 1100 else 0, arms='raise' if f >= 1145 else 'hang', head_turn=snapv(f, [(1073, 0), (1091, -15), (1140, 0)]))
        return p, o
    if f < 1241:
        wh = wen_house(f)
        y = yaw_to(JM, (wh[0][0], 0, wh[0][2])) if wh else 0
        o.update(yaw=y, arms='raise', head_tilt=snapv(f, [(1162, -10), (1200, -38), (1228, -30)]))
        return JM, o
    if f < 1396:
        o.update(yaw=15, arms='hang', lean=snapv(f, [(1241, 0.25), (1252, 0.08)]), head_turn=snapv(f, [(1241, 0), (1375, -35)], 6),
                 head_tilt=snapv(f, [(1241, 0), (1375, 8)], 6), crouch=snapv(f, [(1241, 0.3), (1250, 0.05)]))
        return JM, o
    if f < 1490:
        p = path(f, [(1404, JM), (1436, JF)])
        y = ylerp(15, -142, smooth(ramp(f, 1396, 1412)))
        o.update(yaw=y, antler=1, walk=1 if 1404 <= f < 1436 else 0, lean=snapv(f, [(1396, 0.1), (1424, 0.2), (1448, 0.45)]),
                 crouch=snapv(f, [(1396, 0), (1448, 0.35)]), handR=(0.42, 0.75, 0.15), head_tilt=snapv(f, [(1396, 0), (1448, 15)]))
        return p, o
    if f < 1537:
        o.update(yaw=-142, arms='raise' if f >= 1512 else 'hang', head_turn=snapv(f, [(1490, 0), (1512, 20)]))
        return JF, o
    if f < 1598:
        o.update(yaw=YJ2, arms='raise' if f < 1552 else 'grab', mask=0 if f >= 1577 else 1,
                 head_tilt=snapv(f, [(1537, 0), (1552, -12), (1577, 14), (1586, 4)], 3), lean=snapv(f, [(1537, 0), (1552, -0.15), (1577, 0.12), (1586, 0)], 3),
                 head_turn=snapv(f, [(1537, 0), (1560, -6), (1566, 6), (1572, -5), (1577, 18), (1586, 0)], 3))
        return J2, o
    if f < 1666:   # carried, thrown back-first through the log panel, lands in the yard
        if f < 1606: o.update(yaw=YJ2, arms='hang', mask=0, carry=1); return J2, o
        p = path(f, [(1606, (1.84, 0.25, 1.06)), (1612, (2.95, 0.7, 1.55)), (1621, (4.0, 0.5, 1.9)), (1630, (5.0, 0.12, 2.15))], lambda t: t)
        o.update(yaw=YTHROW + 180, mask=0, arms='hang', pitch=lerp(-40, -90, smooth(ramp(f, 1606, 1630))), hunch=0.2, head_tilt=10)
        return p, o
    if f < 1717:
        p = path(f, [(1668, (6.4, 0, 2.9)), (1716, (4.1, 0, 1.85))], lambda t: t)
        o.update(yaw=yaw_to(p, HOLE), walk=1, mask=0, maskat='jasL', arms='hang', head_tilt=6)
        return p, o
    if f < 1759:
        p = path(f, [(1717, (4.1, 0, 1.85)), (1744, J3)], lambda t: t)
        o.update(yaw=snapy(f, [(1717, yaw_to((4.1, 0, 1.85), J3)), (1748, yaw_to(J3, W2))], 6), walk=1 if f < 1744 else 0, mask=0, maskat='jasL', head_tilt=6)
        return p, o
    if f < 1867:
        y = yaw_to(J3, W2)
        if f < 1795:
            hL = (-0.22, 1.15, 0.32) if f < 1766 else (-0.05, 1.82, 0.34)
            on = f >= 1772
            o.update(yaw=y, arms='hands' if f < 1782 else 'hang', hands=(hL, (0.4, 0.62, 0.1)), mask=1 if on else 0, maskat=None if on else 'jasL', head_tilt=snapv(f, [(1759, 10), (1766, -4), (1778, 0)]))
        else:
            o.update(yaw=y, arms='raise' if f >= 1850 else 'hang', head_tilt=-4)
        return J3, o
    if f < 2046:
        fw = (math.sin(math.radians(YJ4)), 0, math.cos(math.radians(YJ4)))
        lunge = 0.06 * easeout(ramp(f, 1886, 1893))
        p = path(f, [(1867, J3), (1880, J4)], easeout); p = (p[0] + fw[0] * lunge, 0, p[2] + fw[2] * lunge)
        if f < 1876:   arms, sw = 'raise', 0.0
        elif f < 1886: arms, sw = 'swing', -0.12 * easeout(ramp(f, 1876, 1884))                      # wind-up: blade cocked back over the shoulder
        elif f < 1892: arms, sw = 'swing', lerp(-0.12, 1.15, easein(ramp(f, 1886, 1892)) ** 0.8)    # the swing: 6 frames, accelerating
        else:          arms, sw = 'swing', lerp(1.15, 1.0, smooth(ramp(f, 1892, 1906)))             # follow-through overshoot, settle
        o.update(yaw=YJ4 + 12 * (1 - smooth(ramp(f, 1884, 1892))) - 10 * smooth(ramp(f, 1888, 1896)) * (1 - smooth(ramp(f, 1905, 1925))),
                 walk=1 if f < 1880 else 0, arms=arms, swing=sw,
                 hunch=0.12 + 0.18 * ramp(f, 1876, 1884) + 0.22 * smooth(ramp(f, 1888, 1894)) - 0.3 * smooth(ramp(f, 1906, 1930)),
                 crouch=0.3 * smooth(ramp(f, 1876, 1884)) * (1 - smooth(ramp(f, 1900, 1925))),
                 head_tilt=snapv(f, [(1867, -4), (1886, 4), (1949, 22)], 6))
        if f >= 1960: o.update(arms='hang', hunch=0.15)
        return p, o
    if f < 2087:
        o.update(yaw=snapy(f, [(2046, YJ4), (2057, YKID)], 8), head_tilt=snapv(f, [(2046, 22), (2057, -4)], 8), arms='hang')
        return J4, o
    if f < 2167:
        p = path(f, [(2100, J4), (2116, (1.6, 0, -0.3)), (2138, (0.2, 0, -0.65)), (2160, JB)], lambda t: t)
        o.update(yaw=yaw_to(p, JB) if f < 2158 else yaw_to(JB, KIDHEAD), walk=1 if 2100 <= f < 2160 else 0, arms='hang')
        return p, o
    o.update(yaw=yaw_to(JB, KIDHEAD), arms='raise' if f >= 2197 else 'hang', head_tilt=snapv(f, [(2167, 12), (2197, 18), (2220, 10)]),
             crouch=snapv(f, [(2167, 0), (2220, 0.15)]))
    return JB, o
def wen_house(f):
    o = {'hunch': 0.55, 'arms': 'hang', 'jaw': 0.0}
    if f < 243:
        jaw = snapv(f, [(0, 0.2), (61, 0.6), (98, 1.0), (104, 0.15), (110, 0.9), (116, 0.2), (181, 0.5), (214, 1.0)], 3)
        o.update(yaw=YWJ_H, jaw=jaw, arms=pick(f, [(0, 'hang'), (98, 'up'), (122, 'wide'), (205, 'wide')]), hunch=snapv(f, [(0, 0.7), (122, 0.45), (205, 0.8)]),
                 head_tilt=snapv(f, [(0, 0), (61, 10), (98, -10), (122, 0)]))
        p = path(f, [(205, HW), (218, (0.0, 0, -0.1))], easeout)
        if f >= 205:   # the chomp lands: fangs clamped on Jason's shoulder (no head-through-head)
            o.update(bite=1, bite_side=BITE_HOOK, hunch=0.9, arms='wide', jaw=snapv(f, [(205, 0.95), (214, 0.3), (226, 0.5), (230, 0.25)], 2),
                     head_tilt=22 + 6 * math.sin(f * 0.9), head_turn=snapv(f, [(205, 0), (220, 14), (228, 0), (236, 14)], 2))
        return p, o
    if f < 889: return None
    if f < 999:   # outside the back window, the mom-voice mimic
        x = path(f, [(895, (-1.6, 0, -3.9)), (925, (-0.3, 0, -3.9))])
        o.update(yaw=snapy(f, [(889, 90), (925, 0)], 6), walk=1 if 895 <= f < 925 else 0, hunch=0.6, jaw=snapv(f, [(889, 0), (934, 0.45), (963, 0.7), (977, 0.3)]),
                 head_tilt=snapv(f, [(889, 0), (963, 18)], 6))
        return x, o
    if f < 1136: return None
    if f < 1162:   # through the glass, then up onto the ceiling
        if f < 1150:
            p = path(f, [(1136, (-0.3, 1.0, -3.6)), (1150, (-0.3, 1.1, -2.5))], easeout)
            o.update(yaw=0, pitch=65, hunch=0.8, arms='reach', jaw=0.8); return p, o
        o.update(yaw=180, ceiling=1, hunch=1.45, crouch=1, arms='hands', hands=((-0.45, 0.05, 1.0), (0.45, 0.05, 0.9)), jaw=0.3)
        return (-0.3, CH, -2.4), o
    if f < 1241:   # crawls across the ceiling toward Jason, then drops
        p0, p1 = (-0.3, CH, -2.4), (0.75, CH, -0.85)
        if f < 1230:
            p = path(f, [(1162, p0), (1224, p1)], lambda t: t); cr = 1 if f < 1224 else 0
            sw = 0.25 * math.sin(f * 0.45)
            o.update(yaw=yaw_to(p0, p1) + 180, ceiling=1, hunch=1.45, crouch=1, walk=cr, arms='hands',
                     hands=((-0.45, 0.05, 0.95 + sw), (0.45, 0.05, 0.95 - sw)), jaw=snapv(f, [(1162, 0.3), (1204, 0.8)]), head_tilt=snapv(f, [(1162, 0), (1204, -25)]))
            return p, o
        y = CH - 2.6 * easein(ramp(f, 1230, 1241))
        o.update(yaw=yaw_to(p0, p1) + 180, ceiling=1, hunch=1.2, crouch=0.5, arms='reach', jaw=1.0)
        return (p1[0], y, p1[2]), o
    if f < 1396:   # on Jason's back, teeth in his shoulder
        jaw = snapv(f, [(1241, 1.0), (1261, 0.35), (1276, 0.2), (1294, 0.3), (1320, 0.22), (1340, 0.3), (1360, 0.22)], 4)
        thr = snapv(f, [(1241, 0), (1261, 12), (1267, 2), (1273, 14), (1280, 0), (1288, 10), (1296, 0), (1332, 8), (1340, 0)], 3)
        o.update(yaw=15, bite=1, hunch=0.9, arms='wide', jaw=jaw, head_tilt=22 + 6 * math.sin(f * 0.9), head_turn=thr)
        return (JM[0] - 0.13, 0.0, JM[2] - 0.5), o
    if f < 1490:   # dragged by the antler, skull driven into the firebox
        p = path(f, [(1396, (0.3, 0, -0.8)), (1404, (0.45, 0, -0.85)), (1436, (1.6, 0, -1.15)), (1448, WF)], smooth)
        o.update(yaw=180, hunch=snapv(f, [(1396, 1.0), (1448, 1.4)]), crouch=snapv(f, [(1396, 0.3), (1448, 0.6)]),
                 pitch=snapv(f, [(1396, 0), (1448, 20)], 3), arms=pick(f, [(1396, 'wide'), (1448, 'up')]), jaw=snapv(f, [(1396, 0.9), (1448, 0.2), (1463, 1.0)], 3),
                 walk=1 if 1404 <= f < 1436 else 0)
        return p, o
    if f < 1537:   # rears out of the fire, sparks pouring off the skull
        o.update(yaw=snapy(f, [(1490, 180), (1509, yaw_to(WF, JF) + 40)], 6), hunch=snapv(f, [(1490, 1.4), (1509, 0.6)], 6), crouch=snapv(f, [(1490, 0.6), (1509, 0.1)], 6),
                 pitch=snapv(f, [(1490, 20), (1509, -8)], 6), arms=pick(f, [(1490, 'up'), (1509, 'wide')]), jaw=snapv(f, [(1490, 0.3), (1509, 1.0), (1525, 0.6)]))
        return WF, o
    if f < 1598:
        o.update(yaw=YW2, hunch=0.22, jaw=snapv(f, [(1537, 0.6), (1552, 0.9), (1577, 0.4), (1586, 1.0)]), grabhead=1 if 1552 <= f < 1577 else 0,
                 arms='reach' if f < 1552 else 'hands', handL=(-0.5, 0.9, 0.3), head_tilt=12,
                 hands=((-0.45, 0.8, 0.45), (0.4, 2.15, 0.3) if f >= 1580 else (0.35, 1.9, 0.75)))
        if f >= 1577: o['maskat_w'] = 1
        return W2B, o
    if f < 1666:
        if f < 1606: o.update(yaw=YW2, hunch=0.6, carry=1, arms='hands', hands=((-0.4, 0.7, 0.5), (-0.1, 2.2, 0.7)), jaw=1.0); return W2, o
        y = snapy(f, [(1606, YW2), (1637, yaw_to(W2, HOLE))], 6)
        o.update(yaw=y, hunch=snapv(f, [(1606, 0.4), (1637, 0.65)]), arms=pick(f, [(1606, 'hands'), (1618, 'hang')]), hands=((-0.4, 0.7, 0.5), (0.6, 1.4, 1.2)),
                 jaw=snapv(f, [(1606, 1.0), (1620, 0.3), (1637, 0.1)]), head_tilt=snapv(f, [(1637, 0), (1650, -10)]))
        if 1618 <= f < 1650: o['maskat_w'] = 1
        if f >= 1650 and f < 1662: o['maskfly'] = ramp(f, 1650, 1662)
        return W2, o
    if f < 1867:
        y = snapy(f, [(1666, yaw_to(W2, HOLE)), (1744, yaw_to(W2, J3)), (1867, YW4)], 6)
        o.update(yaw=y, hunch=snapv(f, [(1666, 0.65), (1717, 0.5), (1815, 0.35)]), jaw=snapv(f, [(1666, 0.1), (1687, 0.4), (1717, 0.2), (1815, 0.6), (1832, 1.0)], 4),
                 arms=pick(f, [(1666, 'hang'), (1843, 'wide')]), head_tilt=snapv(f, [(1666, 0), (1687, -8), (1815, -12), (1843, -18)]), head_turn=snapv(f, [(1666, 0), (1687, 15), (1717, 0)]))
        return W2, o
    fw = (math.sin(math.radians(YW4)), 0, math.cos(math.radians(YW4)))
    lg = 0.1 * smooth(ramp(f, 1867, 1880)) * (1 - 0.4 * smooth(ramp(f, 1889, 1900)))
    pos = (W2[0] + fw[0] * lg, 0, W2[2] + fw[2] * lg)
    sp = smooth(ramp(f, 1909, 1924))
    fl = 0.0
    if f >= 1922:
        u = ramp(f, 1922, 1934); fl = easein(u)
        if f >= 1934: fl = 1.0 + 0.12 * math.sin(math.pi * ramp(f, 1934, 1941)) * (1 - ramp(f, 1934, 1941))   # bounce on the floorboards
    hit = 1889 <= f < 1909
    shiver = 2.5 * math.sin(f * 2.7) if hit else 0.0
    o.update(yaw=YW4 + shiver, hunch=0.35 - 0.2 * smooth(ramp(f, 1867, 1878)) + 0.1 * smooth(ramp(f, 1889, 1896)),
             jaw=1.0 if f < 1889 else snapv(f, [(1889, 1.0), (1893, 0.35), (1922, 0.7)], 3),
             arms='up' if f < 1909 else 'hang', split=sp, split_dir=-1, fall=fl,
             crouch=0.0 if f < 1936 else 0.9 * back(ramp(f, 1936, 1946), 1.1),
             lfall=0.0 if f < 1944 else (easein(ramp(f, 1944, 1956)) if f < 1956 else 1.0 + 0.08 * math.sin(math.pi * ramp(f, 1956, 1962)) * (1 - ramp(f, 1956, 1962))),
             head_tilt=snapv(f, [(1860, -10), (1870, -32), (1889, -14), (1896, 28)], 4), head_turn=snapv(f, [(1889, 0), (1896, -8)], 4))
    return pos, o
def camper_house(f):
    ex = pick(f, [(0, 'sleepy'), (921, 'nervous'), (1014, 'shock'), (1060, 'nervous'), (1136, 'shock'), (1241, 'nervous'), (1448, 'shock'), (1637, 'nervous'), (1909, 'shock'), (2057, 'nervous'), (2197, 'shock')])
    shut = f < 921
    return A('camper', {'pose': 'lie', 'expr': ex, 'L': 'hang', 'R': 'hang', 'blink': shut, 'tremble': 1 if f >= 1014 else 0,
                        'look': pick(f, [(0, 0), (1014, 0.5), (1136, -0.3), (1241, 0.4), (2057, 0.6)])}, BED_LIE, KID, SX['house'])
def actors(f, sid):
    out = []; st = SID[sid][3]; ox = SX[st]
    if st == 'reel': return out
    if st == 'stage':
        jy = None if f < 452 else lerp(-2.4, 0.12, back(ramp(f, 452, 466)))
        if jy is not None:
            o = {'yaw': -25, 'mask': 1, 'arms': pick(f, [(452, 'hang'), (474, 'raise'), (496, 'hang'), (540, 'raise'), (606, 'hang'), (766, 'raise')]),
                 'head_tilt': snapv(f, [(452, 0), (508, -10), (523, 25), (540, -6), (606, 0)]), 'crouch': snapv(f, [(452, 0), (523, 0.9), (540, 0)], 5),
                 'hunch': snapv(f, [(452, 0.12), (523, 0.6), (540, 0.12)], 5), 'head_turn': snapv(f, [(452, 0), (710, -20), (745, -30)])}
            out.append(A('jason', o, (1.6, jy, -0.6), 0.65, ox))
        wy = None if f < 603 else lerp(-2.8, 0.12, back(ramp(f, 603, 618)))
        if wy is not None:
            o = {'yaw': 25, 'hunch': snapv(f, [(603, 0.9), (630, 0.35), (663, 0.55), (745, 0.8)], 5), 'crouch': snapv(f, [(603, 0.6), (630, 0.0)], 5),
                 'arms': pick(f, [(603, 'hang'), (640, 'up'), (663, 'hang'), (745, 'reach')]), 'jaw': snapv(f, [(603, 0.2), (640, 0.8), (663, 0.1), (725, 0.5), (745, 1.0), (770, 0.4)]),
                 'head_turn': snapv(f, [(603, 0), (674, -25), (689, 25), (710, 0)]), 'head_tilt': snapv(f, [(603, 0), (674, 10), (689, -8), (710, 0)])}
            out.append(A('wen', o, (-1.6, wy, -0.6), 0.65, ox))
        return out
    if f >= 789: out.append(camper_house(f))
    j = jason_house(f)
    if j: out.append(A('jason', j[1], j[0], 0.65, ox))
    w = wen_house(f)
    if w: out.append(A('wen', w[1], w[0], 0.65, ox))
    jo = j[1] if j else None; wo = w[1] if w else None
    if wo is not None:   # mask hand-offs resolved into the driver's maskat key
        if wo.pop('maskat_w', None): wo['maskat'] = 'wenR'
        mf = wo.pop('maskfly', None)
        if mf is not None:
            p = L3((W2[0] + 0.5, 2.0, W2[2] + 0.4), (3.7, 0.3, 1.7), mf); p[1] += 0.8 * math.sin(math.pi * mf)
            wo['maskat'] = [p[0] + ox, p[1], p[2], (360 * mf, 0, 40)]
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
        if sid == 's43':
            for key, sg_ in (('T', -1), ('B', 1)):
                a_ = 30 + sg_ * 14 * (f - 2230); o['reel' + key] = a_; o['reel' + key + 'v'] = sg_ * 14
        else:
            for key, t0, t1, tot, sg_, a0 in (('T', 232, 282, 750, -1, 30), ('B', 268, 342, 810, 1, 30)):
                o['reel' + key] = a0 + sg_ * spin(f, t0, t1, tot); o['reel' + key + 'v'] = sg_ * (spin(f + 0.5, t0, t1, tot) - spin(f - 0.5, t0, t1, tot))
            o['rwinT'] = back(ramp(f, 282, 292)); o['rwinB'] = back(ramp(f, 342, 352))
    if st == 'stage':
        o['vsin'] = back(ramp(f, 355, 370))
        o['vs'] = back(ramp(f, 398, 408)) * (1 - smooth(ramp(f, 411, 417))) if sid == 's08' else 0.0
        for s_, tx, c, v in (('s10', 'name_jason', 458, -0.34), ('s13', 'name_wen', 609, 0.36)):
            if sid == s_:
                k = back(ramp(f, c, c + 10)) * (1 - smooth(ramp(f, c + 26, c + 33)))
                if k > 0.01: cards.append(hud(tx, Cm, 0, v, 0.74 * k, 1.6, roll=3 if v < 0 else -3))
        for s_, tx, c in (('s12', 'tag_11x', 565), ('s13', 'tag_9ft', 640)):
            if sid == s_:
                k = back(ramp(f, c, c + 8)) * (1 - smooth(ramp(f, c + 30, c + 36)))
                if k > 0.01: cards.append(hud(tx, Cm, 0.12, 0.28, 0.62 * k, 1.5, roll=-5))
        k = pop(f, 745, 14)
        if k > 0.01 and sid == 's15': cards.append(hud('fx_scream', Cm, -0.15, 0.3, 0.55 * k, 1.0, roll=-8))
    if st == 'house':
        o['door'] = easein(ramp(f, 1014, 1021)) if f >= 1014 else 0.0
        o['wbreak'] = (f - 1136) / 30.0 if f >= 1136 else -1.0
        o['wallbreak'] = (f - 1611) / 30.0 if f >= 1611 else -1.0
        o['dark'] = 0.55 * smooth(ramp(f, 1637, 1642)) * (1 - smooth(ramp(f, 1712, 1724))) if 1637 <= f < 1724 else 0.0
        if 1448 <= f < 1560: o['flare'] = 0.6 * back(ramp(f, 1448, 1452)) * (1 - smooth(ramp(f, 1500, 1560)))
        if 1448 <= f < 1545: o['sparks'] = 0.6 + 0.9 * (1 - ramp(f, 1448, 1545))
        wa = next((a for a in acts if a['who'] == 'wen'), None)
        if wa and f >= 1909:
            wo = wa['opts']; sp = wo.get('split', 0); d_ = wo.get('split_dir', 1)
            cl = _rot((0, 1.33, 0.03), 0, wo['yaw']); cu = _rot((0.42 * d_ * sp, 1.33 + 0.12 * sp - 0.3 * sp * sp, 0.15 + 0.12 * sp), 0, wo['yaw'])
            amt = smooth(ramp(f, 1909, 1922)) * (1 - 0.6 * smooth(ramp(f, 2080, 2160)))
            o['pour'] = {'pos': [[wa['x'] + cl[0], cl[1], wa['z'] + cl[2]], [wa['x'] + cu[0], cu[1], wa['z'] + cu[2]]], 'amt': amt}
        k = smooth(ramp(f, 1887, 1890)) * (1 - smooth(ramp(f, 1893, 1899))) if 1887 <= f < 1899 else 0.0
        if k > 0.01: cards.append(bill('fx_smear', [ox + PCUT[0] + 0.15, PCUT[1] + 0.05, PCUT[2] + 0.1], Cm, 1.5 * k, roll=-12, toward=0.6))
        if sid == 's19':
            k = back(ramp(f, 963, 971)) * (1 - smooth(ramp(f, 990, 997)))
            if k > 0.01: cards.append(hud('tag_mom', Cm, 0, 0.3, 0.7 * k, 1.5, roll=-4))
        def at(who, h):
            a = next((a for a in acts if a['who'] == who), None); return [a['x'], a['y'] + h, a['z']] if a else None
        ev = [(214, 'fx_chomp', lambda: at('wen', 2.1), 0.7, 0.4), (1014, 'fx_bam', lambda: [ox + 2.9, 1.5, 0.0], 0.95, 0.1),
              (1136, 'fx_crash', lambda: [ox + WIN[0], WIN[1], WIN[2] + 0.25], 0.95, 0.1), (1261, 'fx_chomp', lambda: at('jason', 1.95), 0.6, 0.5),
              (1448, 'fx_smash', lambda: [ox + FIRE[0], 0.9, FIRE[2] + 0.4], 0.9, 0.2), (1552, 'fx_rip', lambda: at('jason', 2.1), 0.6, 0.6),
              (1611, 'fx_crash', lambda: [ox + HOLE[0] - 0.1, 1.4, HOLE[2]], 0.95, 0.1), (1687, 'fx_thud', lambda: [ox + 3.4, 0.9, 1.6], 0.7, 0.1),
              (1843, 'fx_scream', lambda: at('wen', 2.4), 0.75, 0.4), (1909, 'fx_slash', lambda: [ox + PCUT[0], PCUT[1] + 0.3, PCUT[2]], 0.95, 0.6)]
        for c, tx, pf, sz, tw in ev:
            k = pop(f, c, 12)
            if k > 0.01:
                p = pf()
                if p:
                    vw = 2 * math.dist(Cm['pos'], p) * math.tan(math.radians(Cm['fov']) / 2) * 9 / 16; sz_ = min(sz, 0.42 * vw)
                    cards.append(bill('fx_burst', p, Cm, sz_ * 1.35 * k, roll=(c * 37) % 40 - 20, toward=tw + 0.02))
                    cards.append(bill(tx, p, Cm, sz_ * k, roll=(c * 13) % 24 - 12, toward=tw + 0.08))
        if sid == 's41':
            k = back(ramp(f, 2092, 2104)) * (1 - smooth(ramp(f, 2158, 2166)))
            if k > 0.01: cards.append(hud('winner', Cm, 0, 0.3, 0.7 * k, 1.0, roll=-4 + 2 * math.sin(f * 0.15)))
    if cards: o['cards'] = cards
    return o
HITS = [(214, 0.04, 12), (1014, 0.06, 14), (1136, 0.06, 16), (1241, 0.07, 16), (1261, 0.04, 10), (1448, 0.09, 18), (1552, 0.04, 10), (1611, 0.09, 18),
        (1630, 0.04, 10), (1687, 0.02, 8), (1843, 0.04, 12), (1889, 0.05, 10), (1909, 0.08, 18)]
def state(f, sid):
    s = SID[sid]; Cm = cam_at(f, sid); d = math.dist(Cm['pos'], Cm['look'])
    return {'sid': sid, 'set': s[3], 'cam': Cm, 'dof': {'focus': d, 'cinf': 0}, 'actors': actors(f, sid), 'fx': fx(f, sid, Cm)}
if __name__ == '__main__':
    frames = []
    for f in range(TOTAL):
        S_ = shot_at(f); r = {'f': f, **state(f, S_[0])}; i = SHOTS.index(S_); XF = S_[4]
        if XF and i < len(SHOTS) - 1 and f > S_[2] - XF: w = (f - (S_[2] - XF)) / (XF + 1.0); r['blend'] = {'w': w, **state(f, SHOTS[i + 1][0])}
        frames.append(r)
    os.makedirs(os.path.join(H, 'data'), exist_ok=True)
    json.dump(frames, open(os.path.join(H, 'data', 'frames.json'), 'w'))
    print('frames', len(frames))
