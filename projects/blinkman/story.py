"""Blink Man vs Under-Bed Bob: shot timeline -> data/frames.json for the Blender 3D driver.
Timed to work/voice_tight.wav (64.9 s; word frames in work/words_aligned.json) -> 1965 frames @ 30 fps. World coords: three.js Y-up metres.
Sets: 'stage' (x 0: two card wheels at x -1.75 / +1.75, z -3.6; VS platforms at x -1.6 / +1.6, z -0.6),
      'house' (x 120: bedroom x -3..3, z -3..3, bed along the left wall x -2.9..-1.7, z -2.4..-0.4, open underneath;
               door in the right wall x 3, z -0.5..0.5; hallway x 3..12.2, z -0.85..0.85).
Every clause gets a story action and a camera move (keys <= ~45 frames apart). All shot changes are moving dissolves.
Blinks are two black eyelid cards that close over the lens; the Blink Man only moves while they are shut."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); TOTAL = 1965
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(f, a, b): return clamp((f - a) / float(b - a))
def smooth(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def easeout(t): t = clamp(t); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def L3(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]
SX = {'stage': 0, 'house': 120}
KID, ADULT, TALL = 0.49, 0.65, 1.32

SHOTS = [  # id, first, last, set, dissolve frames into the next shot
    ('s01', 0, 68, 'stage', 8), ('s02', 69, 133, 'stage', 8), ('s03', 134, 172, 'stage', 8), ('s04', 173, 247, 'stage', 10),
    ('s05', 248, 328, 'house', 6), ('s06', 329, 428, 'house', 10), ('s07', 429, 491, 'house', 6), ('s08', 492, 568, 'house', 6), ('s09', 569, 637, 'house', 10),
    ('s10', 638, 689, 'house', 6), ('s11', 690, 728, 'house', 6), ('s12', 729, 764, 'house', 6), ('s13', 765, 807, 'house', 6), ('s13b', 808, 850, 'house', 6), ('s14', 851, 909, 'house', 6),
    ('s15', 910, 979, 'house', 6), ('s16', 980, 1025, 'house', 6), ('s17', 1026, 1091, 'house', 6), ('s18', 1092, 1195, 'house', 8), ('s19', 1196, 1300, 'house', 6),
    ('s20', 1301, 1375, 'house', 4), ('s21', 1376, 1457, 'house', 6), ('s22', 1458, 1511, 'house', 6), ('s23', 1512, 1647, 'house', 6), ('s24', 1648, 1686, 'house', 6),
    ('s25', 1687, 1735, 'house', 8), ('s26', 1736, 1854, 'house', 6), ('s27', 1855, 1910, 'house', 10), ('s28', 1911, 1964, 'stage', 0)]
SID = {s[0]: s for s in SHOTS}
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]

WR, WB = (-1.75, 2.35, -3.6), (1.75, 2.35, -3.6)          # wheel centres (stage-local)
CLK = (-1.35, 0.68, -2.65)                                  # the alarm clock (house-local)
HALL_END = (11.6, 1.45, 0.0)
# ---------- camera keys: K(frame, target, azimuth, elevation, distance, fov, roll, ease, dy)
def K(f, t, az, el, d, fov=44, roll=0.0, ease='smooth', dy=-0.08): return (f, t, az, el, d, fov, roll, ease, dy)
CAM = {
  's01': [K(0, WR, 18, 2, 4.2, 46, -2.5, 'easeout'), K(36, WR, 8, 0, 3.4, 44, 2.5), K(68, ['you', WR], -12, 6, 4.0, 46, -2)],
  's02': [K(69, WB, -16, 2, 3.6, 44, 2.5, 'easeout'), K(104, WB, -6, 0, 3.2, 44, -2.5), K(133, (0, 2.3, -3.6), 0, 4, 5.6, 46, 2, 'easeout')],
  's03': [K(134, (-1.75, 3.6, -3.25), 10, 4, 2.4, 40, -2.5, 'easeout'), K(172, (-1.75, 3.55, -3.25), -6, 2, 1.9, 38, 2)],
  's04': [K(173, 'blinkman', 25, 6, 3.4, 44, 2.5, 'easeout'), K(200, ['blinkman', 'bob'], 6, 8, 5.0, 46, -2.5), K(222, 'bob', -20, 10, 2.4, 42, 2.5, 'easeout'),
          K(247, ['blinkman', 'bob'], 0, 10, 5.2, 46, -2)],
  's05': [K(248, 'blinkman', -88, 2, 7.6, 40, -2.5, 'easeout'), K(290, 'blinkman', -92, 4, 6.4, 38, 2.5), K(328, 'blinkman', -86, 2, 5.6, 36, -2)],
  's06': [K(329, 'blinkman', -94, 6, 5.4, 38, 2.5, 'easeout'), K(372, 'blinkman', -86, 2, 5.0, 36, -2.5), K(405, 'blinkman', -92, 4, 4.4, 36, 2), K(428, 'blinkman', -88, 2, 4.0, 36, -2)],
  's07': [K(429, 'bob', 70, 4, 2.6, 42, 2.5, 'easeout'), K(462, 'bob', 85, 2, 1.9, 40, -2.5), K(491, 'bob', 100, 6, 1.8, 40, 2)],
  's08': [K(492, 'bob', 60, 8, 1.7, 40, -2.5, 'easeout'), K(530, 'bob', 80, 4, 1.5, 38, 2.5), K(568, 'bob', 95, 8, 1.8, 40, -2)],
  's09': [K(569, (-1.75, 0.45, -1.0), 65, 18, 2.6, 44, 2.5, 'easeout'), K(605, (-1.7, 0.3, -1.0), 80, 10, 2.1, 42, -2.5), K(637, 'bob', 95, 6, 2.0, 40, 2, 'easeout')],
  's10': [K(638, CLK, 25, 6, 1.0, 38, -2.5, 'easeout'), K(668, CLK, 5, 4, 0.85, 36, 2.5), K(689, ['you', CLK], 30, 18, 2.0, 42, -2)],
  's11': [K(690, 'you', 60, 10, 2.1, 42, 2.5, 'easeout'), K(728, 'you', 40, 6, 1.8, 40, -2)],
  's12': [K(729, 'you', 20, 10, 2.6, 44, 2.5, 'easeout'), K(764, ['you', (3.0, 1.1, 0.0)], -40, 6, 2.2, 42, -2)],
  's13': [K(765, 'you', 88, 4, 3.6, 42, 2.5, 'easeout'), K(807, 'you', 92, 2, 2.6, 40, -2)],
  's13b': [K(808, HALL_END, -90, 2.5, 9.7, 38, -2.5, 'easeout', -0.35), K(850, HALL_END, -91, 2.5, 9.7, 32, 2, 'smooth', -0.35)],
  's14': [K(851, 'you', 95, 2, 1.9, 40, -2.5, 'easeout'), K(880, 'you', 85, 0, 1.7, 38, 2.5), K(909, 'you', 92, 4, 1.75, 38, -2)],
  's15': [K(910, 'blinkman', -92, 2, 6.4, 36, 2.5, 'easeout'), K(945, 'blinkman', -88, 4, 4.6, 38, -2.5), K(979, 'blinkman', -94, 2, 4.2, 38, 2)],
  's16': [K(980, 'you', 88, 2, 1.7, 38, -2.5, 'easeout'), K(1025, 'you', 96, 0, 1.5, 36, 2)],
  's17': [K(1026, ['you', 'blinkman'], -60, 6, 3.6, 46, 2.5, 'easeout'), K(1058, ['you', 'blinkman'], -56, 4, 3.8, 46, -2.5), K(1091, 'blinkman', -55, -4, 3.0, 46, 2)],
  's18': [K(1092, 'you', 30, 12, 3.4, 46, -2.5, 'easeout'), K(1127, 'you', 60, 20, 2.4, 44, 2.5), K(1160, 'you', 75, 30, 1.9, 42, -2.5, 'easeout'), K(1195, 'you', 90, 40, 1.7, 40, 2)],
  's19': [K(1196, 'blinkman', -20, 8, 3.6, 46, 2.5, 'easeout'), K(1240, 'blinkman', 20, 4, 3.2, 44, -2.5), K(1270, ['blinkman', 'you'], 40, 12, 3.0, 46, 2.5, 'easeout'), K(1300, ['blinkman', 'you'], 60, 16, 2.8, 46, -2)],
  's20': [K(1301, (-0.6, 0.25, -1.4), 45, 10, 2.0, 42, 2.5, 'easeout'), K(1340, (-0.7, 0.2, -1.1), 65, 6, 1.8, 40, -2.5), K(1375, (-1.1, 0.25, -1.0), 82, 6, 1.9, 40, 2)],
  's21': [K(1376, (-1.5, 0.6, -1.0), 55, 10, 3.2, 46, -3, 'easeout'), K(1410, (-1.9, 0.5, -1.2), 75, 8, 2.8, 44, 3), K(1457, 'bob', 85, 6, 2.2, 42, -2.5)],
  's22': [K(1458, 'bob', 70, 4, 1.8, 40, 2.5, 'easeout'), K(1492, 'bob', 90, 2, 1.5, 38, -2.5), K(1511, 'bob', 105, 6, 1.7, 40, 2)],
  's23': [K(1512, 'bob', 80, 6, 2.0, 42, -2.5, 'easeout'), K(1545, (-1.25, 0.1, -0.95), 70, 14, 1.4, 40, 2.5), K(1580, (-1.25, 0.1, -0.95), 50, 24, 1.3, 38, -2.5),
          K(1612, (-1.25, 0.25, -0.95), 30, 30, 1.6, 40, 2.5, 'easeout'), K(1647, (-1.25, 0.3, -0.95), 15, 34, 1.8, 42, -2)],
  's24': [K(1648, 'you', 15, 50, 1.9, 42, 2.5, 'easeout'), K(1686, 'you', 35, 44, 1.7, 40, -2)],
  's25': [K(1687, HALL_END, -92, 2, 9.0, 36, -2.5, 'easeout'), K(1735, HALL_END, -88, 4, 7.2, 34, 2)],
  's26': [K(1736, (-2.05, 1.0, -1.25), 60, 12, 3.6, 46, 2.5, 'easeout'), K(1781, (-2.05, 0.95, -1.25), 80, 8, 3.2, 46, -2.5), K(1818, (-2.0, 0.9, -1.25), 95, 6, 3.1, 46, 2.5), K(1854, (-2.0, 0.85, -1.25), 105, 4, 3.0, 46, -2)],
  's27': [K(1855, 'bob', 90, 2, 1.7, 40, 2.5, 'easeout'), K(1889, 'bob', 90, 0, 1.25, 36, -2.5), K(1910, 'bob', 90, 0, 1.05, 34, 2)],
  's28': [K(1911, ['you', (0, 2.3, -3.6)], 8, 8, 4.2, 44, -2.5, 'easeout'), K(1940, (0, 2.0, -3.0), -4, 6, 5.4, 46, 2.5), K(1964, (0, 2.1, -3.2), 0, 8, 6.2, 48, -2)],
}
EASE = {'smooth': smooth, 'easeout': easeout, 'linear': lambda t: t}
BOBH = 0.28
# camera bounds per set (local x0, x1, z0, z1, y1) and solid obstacles (local x, z, w, d, h) the camera keeps out of
BOUND = {'stage': (-6.5, 6.5, -3.0, 6.0, 5.5), 'house': (-2.85, 12.0, -2.8, 3.6, 2.7)}
def BX(x, z, w, d, h, m=0.25): return (x - w / 2 - m, x + w / 2 + m, z - d / 2 - m, z + d / 2 + m, h)
OBST = {'stage': [BX(-1.6, -0.6, 1.8, 1.8, 0.3), BX(1.6, -0.6, 1.8, 1.8, 0.3)],
        'house': [BX(-2.3, -1.4, 1.2, 2.2, 1.35), BX(-1.35, -2.7, 0.55, 0.5, 0.85), BX(1.9, -2.6, 0.8, 0.5, 0.6)]}
def head(a):
    st = a['opts'].get('stretch', 1.0)
    if a['opts'].get('pose') == 'lie': return (a['x'], a['y'] + 0.1, a['z'] - 1.25 * a['s'] / 0.65)
    if a['opts'].get('pose') == 'sit': return (a['x'], a['y'] + 0.95 * a['s'] / 0.65, a['z'])
    return (a['x'], a['y'] + 1.3 * a['s'] / 0.65 * st, a['z'])
def target(t, acts, bob, ox, want_pts=None):
    if isinstance(t, str): t = [t]
    if isinstance(t, list):
        ps = []
        for w in t:
            if not isinstance(w, str): ps.append((w[0] + ox, w[1], w[2]))
            elif w == 'bob': ps.append((bob['x'], BOBH * bob.get('size', 1) / 0.62 + bob.get('y', 0), bob['z']))
            else: ps.append(head(next(a for a in acts if a['who'] == w)))
        if want_pts is not None: want_pts.extend(ps)
        return [sum(p[i] for p in ps) / len(ps) for i in range(3)]
    return [t[0] + ox, t[1], t[2]]
def campos(k, T):
    az, el = math.radians(k[2]), math.radians(k[3])
    return [T[0] + k[4] * math.sin(az) * math.cos(el), T[1] + k[4] * math.sin(el), T[2] + k[4] * math.cos(az) * math.cos(el)]
def shake(f):
    a = 0.0
    for c, amp, ln in ((1376, 0.07, 22), (1426, 0.04, 18), (1492, 0.025, 12)):
        if c <= f < c + ln: a = max(a, amp * (1 - (f - c) / ln))
    return a
def cam_at(f, sid):
    ks = CAM[sid]; st = SID[sid][3]; ox = SX[st]; acts = actors(f, sid); bb = bob(f, sid) or {'x': ox - 2.2, 'z': -1.3}
    if f <= ks[0][0]: a = b = ks[0]; u = 0
    elif f >= ks[-1][0]: a = b = ks[-1]; u = 0
    else:
        for a, b in zip(ks, ks[1:]):
            if a[0] <= f <= b[0]: u = EASE[b[7]]((f - a[0]) / float(b[0] - a[0])); break
    pa_, pb_ = [], []
    T = L3(target(a[1], acts, bb, ox, pa_), target(b[1], acts, bb, ox, pb_), u)
    fov = lerp(a[5], b[5], u); az = math.radians(lerp(a[2], b[2], u)); dist = lerp(a[4], b[4], u)
    rx, rz = math.cos(az), -math.sin(az); th = math.tan(math.radians(fov) / 2) * 9 / 16
    for pts, wgt in ((pa_, 1 - u), (pb_, u)):          # widen so every subject of a two-shot stays inside the frame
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
        if lx > 2.85 and abs(p[2]) > 0.55 and lx < 3.4: p[0] = ox + 2.85; lx = 2.85   # never outside the bedroom's right wall
        if lx > 2.85:                                    # in the hallway: stay between its walls, under its ceiling
            p[2] = max(-0.7, min(0.7, p[2])); p[1] = min(p[1], 2.6)
            if lx < 3.25: p[2] = max(-0.4, min(0.4, p[2])); p[1] = min(p[1], 2.05)   # through the doorway only
    for (bx0, bx1, bz0, bz1, h) in OBST[st]:      # push out of the nearest side of a solid box
        lx = p[0] - ox
        if p[1] > h or not (bx0 < lx < bx1 and bz0 < p[2] < bz1): continue
        m_ = min((lx - bx0, 'x0'), (bx1 - lx, 'x1'), (p[2] - bz0, 'z0'), (bz1 - p[2], 'z1'))[1]
        if m_ == 'x0': p[0] = ox + bx0
        elif m_ == 'x1': p[0] = ox + bx1
        elif m_ == 'z0': p[2] = bz0
        else: p[2] = bz1
    for a in acts:                                  # never inside a character
        if a['opts'].get('pose') == 'lie' or p[1] > a['y'] + 2.2 * a['s'] / 0.65 * a['opts'].get('stretch', 1): continue
        dx, dz = p[0] - a['x'], p[2] - a['z']; dd = math.hypot(dx, dz)
        if dd < 0.6: k_ = 0.6 / max(dd, 1e-3); p[0] = a['x'] + dx * k_; p[2] = a['z'] + dz * k_
    p[2] = max(z0, min(z1, p[2]))
    sk = shake(f)
    n = [0.010 * math.sin(f * 0.21 + i * 1.7) + 0.005 * math.sin(f * 0.53 + i * 2.9) + sk * math.sin(f * (2.1 + i * 0.7)) for i in range(3)]
    p = [p[0] + n[0], p[1] + n[1], p[2] + n[2]]; l = [l[0] + n[1] * 0.5, l[1] + n[2] * 0.5, l[2]]
    return {'pos': p, 'look': l, 'fov': fov, 'roll': roll + 0.6 * math.sin(f * 0.07) + 40 * sk * math.sin(f * 1.3)}

# ---------- actors ----------
def A(who, opts, pos, s=ADULT, ox=0): return {'id': 0, 'who': who, 'opts': opts, 'flip': False, 'x': pos[0] + ox, 'y': pos[1], 'z': pos[2], 's': s}
def blink(f, seed): return ((f + seed * 37) % 97) < 4
def path(f, pts):
    if f <= pts[0][0]: return pts[0][1]
    for (f0, p0), (f1, p1) in zip(pts, pts[1:]):
        if f0 <= f <= f1: u = smooth((f - f0) / float(f1 - f0)); return (lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u))
    return pts[-1][1]
def snap(f, pts):
    """Pose-to-pose jump: the position of the last key at or before f (the Blink Man never moves on screen)."""
    v = pts[0][1]
    for k, x in pts:
        if f >= k: v = x
    return v
def pick(f, keys):
    v = keys[0][1]
    for k, x in keys:
        if f >= k: v = x
    return v
def BM(f, pos, opts, ox):   # the Blink Man: stretched tall, the same face always, no blinking
    o = {'expr': 'neutral', 'L': 'hang', 'R': 'hang', 'blink': False, 'stretch': TALL}; o.update(opts)
    return A('blinkman', o, pos, ADULT, ox)
BLINKS = [(349, 357), (395, 403), (914, 922), (1029, 1037)]     # eyelid closes / opens (frame a = start closing, shut at a+3..a+5)
BED_LIE = (-2.3, 0.93, -1.0)
def actors(f, sid):
    out = []; ox = SX[SID[sid][3]]
    if sid in ('s01', 's02', 's28'):     # you, small at the front of the stage, watching the wheels spin
        out.append(A('you', {'expr': pick(f, [(0, 'nervous'), (50, 'shock'), (100, 'think')]) if sid != 's28' else 'smile', 'L': 'hang',
                             'R': pick(f, [(0, 'mouth'), (60, 'hang')]) if sid != 's28' else pick(f, [(1911, 'wave'), (1950, 'hang')]),
                             'blink': blink(f, 1), 'yaw': pick(f, [(0, 200), (69, 160)]) if sid != 's28' else 10}, (0.0, 0, -1.3), KID, ox))
    elif sid in ('s03', 's04'):          # VS: the Blink Man on the red platform, Bob pops up on the blue one
        out.append(BM(f, (-1.6, 0.12, -0.6), {'yaw': 25, 'tilt': pick(f, [(173, 0), (200, 6), (225, -4)])}, ox))
    elif sid in ('s05', 's06', 's15'):   # the hallway: he stands at the end and only moves while you blink
        x = snap(f, [(0, 11.4), (353, 10.4), (399, 9.4), (918, 7.2)])
        out.append(BM(f, (x, 0, 0.0), {'yaw': -90, 'tilt': pick(f, [(0, 0), (360, 8), (405, -6), (925, 10)])}, ox))
    elif sid in ('s10',):               # asleep at 2:13
        out.append(A('you', {'pose': 'lie', 'expr': 'sleepy', 'L': 'hang', 'R': 'hang', 'blink': True, 'snore': 1}, BED_LIE, KID, ox))
    elif sid == 's11':                  # wake up thirsty: sit up, reach for the (empty) glass
        out.append(A('you', {'pose': 'sit', 'expr': pick(f, [(690, 'sleepy'), (704, 'unimpressed')]), 'L': 'lap', 'R': pick(f, [(690, 'lap'), (700, 'mouth'), (712, 'point')]),
                             'blink': blink(f, 1) or f < 696, 'yaw': 90}, (-1.72, 0.32, -1.0), KID, ox))
    elif sid == 's12':                  # cross the room and open the door
        x, z = path(f, [(729, (-1.2, -0.7)), (752, (2.45, 0.05))])
        out.append(A('you', {'expr': 'sleepy', 'L': 'hang', 'R': pick(f, [(729, 'hang'), (744, 'point')]), 'blink': blink(f, 1), 'yaw': 90 if f >= 752 else None}, (x, 0, z), KID, ox))
    elif sid in ('s13', 's13b', 's14', 's16'):  # in the doorway, staring down the hall
        out.append(A('you', {'expr': pick(f, [(765, 'sleepy'), (800, 'think'), (822, 'shock'), (851, 'nervous')]), 'L': pick(f, [(765, 'hang'), (822, 'mouth')]),
                             'R': pick(f, [(765, 'hang'), (851, 'mouth')]), 'blink': False if f >= 822 else blink(f, 1), 'yaw': 90, 'look': 0,
                             'tremble': 1 if f >= 851 else 0}, (2.55, 0, 0.05), KID, ox))
        out.append(BM(f, (snap(f, [(0, 11.4), (918, 7.2)]), 0, 0.0), {'yaw': -90}, ox))
    elif sid == 's17':                  # blink again: he's AT the door; you stumble back
        bx = snap(f, [(0, 7.2), (1033, 3.55)])
        out.append(BM(f, (bx, 0, 0.0), {'yaw': -90, 'lean': 0.35 if f >= 1033 else 0, 'tilt': 12 if f >= 1050 else 0}, ox))
        yx, yz = path(f, [(1033, (2.55, 0.05)), (1052, (1.6, 0.3))])
        out.append(A('you', {'expr': pick(f, [(1026, 'nervous'), (1036, 'shock')]), 'L': pick(f, [(1026, 'mouth'), (1036, 'up')]), 'R': pick(f, [(1026, 'mouth'), (1036, 'up')]),
                             'blink': False, 'yaw': 90, 'tremble': 1}, (yx, 0, yz), KID, ox))
    elif sid == 's18':                  # dive into bed, feet up, covers on, eyes shut
        out.append(BM(f, (3.55, 0, 0.0), {'yaw': -90, 'lean': 0.35}, ox))
        if f < 1114:
            x, z = path(f, [(1092, (1.6, 0.3)), (1112, (-1.3, -0.9))])
            out.append(A('you', {'expr': 'shock', 'L': 'up', 'R': 'up', 'blink': False}, (x, 0, z), KID, ox))
        else:
            out.append(A('you', {'pose': 'lie', 'expr': pick(f, [(1114, 'nervous'), (1168, 'sleepy')]), 'L': 'hang', 'R': 'hang', 'blink': f >= 1168, 'tremble': 1}, BED_LIE, KID, ox))
    elif sid in ('s19', 's20', 's21'):  # he glides in, leans over you, steps onto the rug... and is dragged under
        out.append(A('you', {'pose': 'lie', 'expr': pick(f, [(1196, 'sleepy'), (1380, 'shock'), (1400, 'sleepy')]), 'L': 'hang', 'R': 'hang', 'blink': f < 1380 or f >= 1400,
                             'tremble': 1}, BED_LIE, KID, ox))
        if f < 1384:
            x, z = path(f, [(1196, (2.6, 0.0)), (1250, (-0.6, -1.6)), (1330, (-0.6, -1.6)), (1352, (-0.6, -0.9))])
            y = 0.0
        else:   # yanked: down and sideways under the bed in a few frames
            u = smooth(ramp(f, 1384, 1392)); x, z = lerp(-0.6, -2.0, u), lerp(-0.9, -1.15, u); y = lerp(0.0, -2.6, u * u)
        if f < 1396:
            out.append(BM(f, (x, y, z), {'yaw': -95 if f >= 1250 else None, 'lean': smooth(ramp(f, 1262, 1284)) * 0.9 * (1 - smooth(ramp(f, 1320, 1335))) + (0.5 if f >= 1352 else 0),
                                         'tilt': 14 * smooth(ramp(f, 1262, 1284)), 'walk': 1 if (1196 <= f < 1250 or 1330 <= f < 1352) else 0}, ox))
    elif sid in ('s22', 's23'):
        out.append(A('you', {'pose': 'lie', 'expr': 'sleepy', 'L': 'hang', 'R': 'hang', 'blink': True, 'tremble': 1 if f < 1520 else 0}, BED_LIE, KID, ox))
    elif sid == 's24':                  # you open your eyes
        out.append(A('you', {'pose': 'lie', 'expr': pick(f, [(1648, 'sleepy'), (1662, 'nervous'), (1676, 'think')]), 'L': 'hang', 'R': 'hang', 'blink': f < 1660, 'look': pick(f, [(1648, 0), (1670, 0.5)])}, BED_LIE, KID, ox))
    elif sid in ('s26', 's27'):         # feet up on the bed, a nod to the friend below
        out.append(A('you', {'expr': pick(f, [(1736, 'smile'), (1801, 'smirk'), (1855, 'nervous')]), 'L': pick(f, [(1736, 'hip'), (1855, 'mouth')]), 'R': pick(f, [(1736, 'hip'), (1760, 'thumb'), (1790, 'hip'), (1855, 'mouth')]),
                             'blink': blink(f, 1), 'yaw': 75, 'look': -0.4 if 1818 <= f < 1855 else 0}, (-2.25, 0.8, -1.25), KID, ox))
    for a in out:
        if a['opts'].get('yaw') is None: a['opts'].pop('yaw', None)
    return out

def bob(f, sid):
    """Under-Bed Bob (world space): {x, y, z, yaw, size, jaw, look, reach, squash, blink, chew}."""
    ox = SX[SID[sid][3]]
    if sid in ('s03', 's04') and f >= 196:     # pops up on the blue platform
        u = back(ramp(f, 198, 212)); return {'x': ox + 1.6, 'y': lerp(-0.6, 0.12, min(u, 1.0)), 'z': -0.6, 'yaw': -25, 'size': 1.0, 'jaw': 0.5 * smooth(ramp(f, 222, 232)),
                                              'look': -0.6, 'squash': 0.25 * max(0, 1 - abs(f - 212) / 6.0)}
    if SID[sid][3] != 'house': return None
    b = {'x': ox - 2.25, 'y': 0.0, 'z': -1.25, 'yaw': 90, 'size': 0.55, 'jaw': 0.0, 'look': 0.0, 'reach': 0.0, 'squash': 0.0, 'blink': 0.0, 'chew': 0.0}
    if sid == 's07': b['x'] = ox + lerp(-2.25, -1.95, smooth(ramp(f, 440, 452))); b['blinkman'] = 1.0 if f < 446 else (1.0 if 470 <= f < 474 else 0.0); b['look'] = 0.3 * math.sin(f * 0.08)
    if sid == 's08':
        b['x'] = ox - 2.0; b['jaw'] = 0.6 * smooth(ramp(f, 512, 520)) * (1 - smooth(ramp(f, 532, 536))); b['chew'] = 1.0 if 536 <= f < 560 else 0.0; b['look'] = -0.4 if f < 512 else 0.3
    if sid == 's09':
        b['x'] = ox - 2.0; b['look'] = pick(f, [(569, 0.0), (600, 0.6)]); b['blinkman'] = 1.0 if 580 <= f < 584 else 0.0
        b['reach'] = back(ramp(f, 616, 622)) * (1 - smooth(ramp(f, 624, 632))); b['jaw'] = 0.5 * smooth(ramp(f, 620, 626)) * (1 - smooth(ramp(f, 630, 636)))
    if sid in ('s10', 's11', 's12', 's13', 's13b', 's14', 's15', 's16', 's17', 's18', 's19', 's24', 's25'): b['blinkman'] = 1.0       # asleep, eyes shut in the dark
    if sid == 's20': b['blinkman'] = 1.0 - smooth(ramp(f, 1338, 1346)); b['look'] = 0.6
    if sid == 's21':
        b['x'] = ox + lerp(-2.0, -1.6, back(ramp(f, 1376, 1382))) if f < 1400 else ox + lerp(-1.6, -2.2, smooth(ramp(f, 1400, 1440)))
        b['reach'] = back(ramp(f, 1376, 1381)) * (1 - smooth(ramp(f, 1392, 1402))); b['jaw'] = 0.8 * smooth(ramp(f, 1376, 1380)) * (1 - smooth(ramp(f, 1388, 1394)))
        b['chew'] = 1.0 if 1420 <= f else 0.0; b['squash'] = 0.2 * max(0, 1 - abs(f - 1390) / 8.0)
    if sid == 's22':
        b['x'] = ox - 2.2; b['chew'] = 1.0 if f < 1488 else 0.0; b['squash'] = 0.35 * max(0, 1 - abs(f - 1494) / 7.0); b['jaw'] = 0.7 * max(0, 1 - abs(f - 1494) / 8.0)
        b['blinkman'] = 1.0 if 1500 <= f < 1504 else 0.0; b['look'] = 0.4
    if sid == 's23': b['x'] = ox - 2.1; b['look'] = pick(f, [(1512, 0.0), (1540, 0.7)]); b['jaw'] = 0.25 if f > 1560 else 0.0; b['blinkman'] = 1.0 if 1590 <= f < 1594 else 0.0
    if sid == 's26':
        b['x'] = ox + lerp(-2.2, -1.85, smooth(ramp(f, 1745, 1760))); b['reach'] = 0.35 + 0.15 * math.sin(f * 0.35) if 1760 <= f < 1800 else 0.0; b['look'] = -0.5 if f < 1800 else 0.6
        b['blinkman'] = 1.0 if 1820 <= f < 1824 else 0.0
    if sid == 's27':
        b['x'] = ox - 1.95; b['look'] = 0.0; b['jaw'] = 0.35 * smooth(ramp(f, 1870, 1890)); b['blinkman'] = 0.0
    return b

def hud(tex, Cm, u, v, frac, w, dist=None, roll=0.0):
    """A card floating in front of the lens: (u, v) frame offsets in -0.5..0.5, frac = share of the frame width."""
    P, Lk = Cm['pos'], Cm['look']; fw = [Lk[i] - P[i] for i in range(3)]; n = math.sqrt(sum(c * c for c in fw)); fw = [c / n for c in fw]
    rt = [-fw[2], 0, fw[0]]; rn = math.hypot(rt[0], rt[2]) or 1; rt = [rt[0] / rn, 0, rt[2] / rn]
    up = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]]
    D = dist or min(0.5, 0.6 * n); Hh = 2 * D * math.tan(math.radians(Cm['fov']) / 2); W = Hh * 9 / 16
    pos = [P[i] + fw[i] * D + rt[i] * u * W + up[i] * v * Hh for i in range(3)]
    return {'tex': tex, 'pos': pos, 'yaw': math.degrees(math.atan2(-fw[0], -fw[2])), 'pitch': math.degrees(math.asin(fw[1])), 'roll': roll, 's': max(0.001, frac * W / w)}
def lids(f, Cm, cards):
    for a, b in BLINKS:
        if a <= f <= b + 3:
            c = smooth(ramp(f, a, a + 3)) * (1 - smooth(ramp(f, b, b + 3)))
            if c > 0.01:
                cards.append(hud('black', Cm, 0, lerp(0.95, 0.28, c), 1.5, 1.0, dist=0.2))
                cards.append(hud('black2', Cm, 0, lerp(-0.95, -0.28, c), 1.5, 1.0, dist=0.2))
def fx(f, sid, Cm):
    st = SID[sid][3]; ox = SX[st]; o = {}; cards = []
    bb = bob(f, sid)
    if bb: o['bob'] = bb
    if st == 'stage':   # wheels: spin fast, slow down, the winning card (index 0) lands at the top and pops
        def spin(t0, t1, turns): return 360 * turns * (1 - (1 - smooth(ramp(f, t0, t1))) ** 2)
        o['wheelR'] = spin(0, 118, 4) if sid != 's28' else 360 * 4 + 720 * ramp(f, 1911, 1965)
        o['wheelB'] = spin(30, 196, 5) if sid != 's28' else 360 * 5 - 720 * ramp(f, 1911, 1965)
        o['winR'] = back(ramp(f, 120, 132)) if sid != 's28' else 0.0
        o['winB'] = back(ramp(f, 198, 210)) if sid != 's28' else 0.0
        o['vs'] = back(ramp(f, 172, 184)) if sid in ('s03', 's04') else 0.0
        if sid == 's04':
            k = back(ramp(f, 176, 186)) * (1 - smooth(ramp(f, 196, 202)))
            if k > 0.01: cards.append(hud('name_blink', Cm, 0, 0.36, 0.74 * k, 1.6, roll=-3))
        if sid == 's04':
            k = back(ramp(f, 222, 232)) * (1 - smooth(ramp(f, 244, 250)))
            if k > 0.01: cards.append(hud('name_bob', Cm, 0, -0.32, 0.74 * k, 1.6, roll=3))
    if st == 'house':
        o['door'] = 0.0 if f < 744 else (smooth(ramp(f, 744, 760)) if f < 1700 else 1.0)
        if sid in ('s05', 's06', 's15', 's25'): o['door'] = 1.0
        o['covers'] = smooth(ramp(f, 1145, 1156)) if sid == 's18' else (1.0 if f > 1156 and sid not in ('s26', 's27') else 0.0)
        if sid in ('s10',): o['covers'] = 0.6
        o['bedshake'] = (1.0 - ramp(f, 1380, 1450)) if sid == 's21' else (0.6 if (sid == 's22' and f < 1488) else 0.0)
        o['noglass'] = 0
        if sid == 's08' and 512 <= f < 536:     # a sock flies from the pile into his mouth
            u = smooth(ramp(f, 512, 530)); o['sock'] = {'pos': [ox + lerp(-2.45, -1.85, u), 0.05 + 0.12 * math.sin(math.pi * u), lerp(-1.3, -1.2, u)], 'yaw': 300 * u}
        if sid == 's09' and f < 628:             # a sock slips off the bed edge, lands, and is snatched
            if f < 593: p = [ox - 1.72, 0.82, -0.9]; rl = 0
            elif f < 617: u = ramp(f, 593, 617); p = [ox - 1.6 - 0.15 * u, lerp(0.82, 0.03, u * u), -0.9]; rl = 160 * u
            else: u = smooth(ramp(f, 621, 628)); p = [ox + lerp(-1.75, -2.1, u), 0.03, lerp(-0.9, -1.2, u)]; rl = 180
            o['sock'] = {'pos': p, 'yaw': 90, 'roll': rl}
        if sid == 's22' and 1490 <= f < 1511: o['burp'] = {'pos': [ox - 1.75, 0.25, -1.25]}
        if sid == 's23':                          # your sock slides out from under the bed
            u = easeout(ramp(f, 1518, 1546)); o['sock'] = {'pos': [ox + lerp(-2.0, -1.25, u), 0.03, lerp(-1.2, -0.95, u)], 'yaw': 70 + 20 * u}
            k = back(ramp(f, 1606, 1618))
            if k > 0.01: cards.append(hud('y2019', Cm, 0, 0.24, 0.78 * k, 1.0, roll=-4 + 2 * math.sin(f * 0.15)))
        if sid in ('s26', 's27'): o['covers'] = 0.0
    lids(f, Cm, cards)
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
