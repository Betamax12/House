"""Harvey: shot timeline -> data/frames.json for the Blender 3D driver.
Timed to work/voice_tight.wav (79.4 s; word frames in work/words_aligned.json) -> 2390 frames @ 30 fps. World coords: three.js Y-up metres.
Sets: 'room' (x 0, kid's bedroom, window in the back wall z=-3), 'street' (x 120, 1977 NYC: facade z=-0.35, sidewalk z 0..2.2, road beyond),
      'office' (x 240: police corner x<0, psychiatrist x 0..4, hospital bed x 6.4, cell x 8.1..10.4 z<-1.4), 'yard' (x 360, Sam Carr's yard, fence z=3).
Content rules: no shootings, no victims, nobody jumps. Story told through the map pins, letters, the parking ticket, the dog.
Every clause gets a story action and a camera move (keys <= ~45 frames apart). All shot changes are moving dissolves."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); TOTAL = 2390
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(f, a, b): return clamp((f - a) / float(b - a))
def smooth(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def easeout(t): t = clamp(t); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def L3(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]
SX = {'room': 0, 'street': 120, 'office': 240, 'yard': 360}
KID, PIP, ADULT = 0.49, 0.55, 0.65

SHOTS = [  # id, first, last, set, dissolve frames into the next shot
    ('s01', 0, 107, 'room', 6), ('s02', 108, 164, 'room', 10), ('s03', 165, 260, 'street', 6), ('s04', 261, 335, 'street', 10),
    ('s05', 336, 415, 'yard', 10), ('s06', 416, 547, 'street', 10), ('s07', 548, 629, 'office', 10), ('s08', 630, 715, 'street', 10),
    ('s09', 716, 829, 'office', 10), ('s10', 830, 978, 'street', 6), ('s11', 979, 1083, 'street', 6), ('s12', 1084, 1193, 'street', 10),
    ('s13a', 1194, 1233, 'office', 8), ('s13', 1234, 1363, 'yard', 10), ('s14', 1364, 1513, 'office', 6), ('s15', 1514, 1579, 'office', 6), ('s16', 1580, 1704, 'office', 10),
    ('s17', 1705, 1768, 'room', 10), ('s18', 1769, 1917, 'office', 6), ('s19', 1918, 2047, 'office', 6), ('s20', 2048, 2102, 'office', 10),
    ('s21', 2103, 2196, 'street', 10), ('s22', 2197, 2262, 'office', 10), ('s23', 2263, 2389, 'yard', 0)]
SID = {s[0]: s for s in SHOTS}
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]

# ---------- camera keys: K(frame, target, azimuth, elevation, distance, fov, roll, ease, dy)
# target = actor/dog name, list of names (centroid), or a set-local point; camera = target + dist * (sin az cos el, sin el, cos az cos el)
def K(f, t, az, el, d, fov=44, roll=0.0, ease='smooth', dy=-0.08): return (f, t, az, el, d, fov, roll, ease, dy)
CAM = {
  's01': [K(0, ['kid', 'pip'], -28, 8, 3.4, 46, -2.5, 'easeout'), K(40, 'pip', 22, 6, 2.3, 42, 2.5), K(74, ['pip', (1.1, 1.55, -3.0)], 8, 4, 2.7, 44, -2, 'easeout'),
          K(107, ['kid', 'pip'], -32, 8, 2.1, 42, 2)],
  's02': [K(108, 'kid', 15, 6, 1.9, 40, -2.5, 'easeout'), K(136, ['kid', 'pip'], 42, 10, 3.0, 46, 2.5), K(164, 'pip', 35, 6, 2.2, 42, -2, 'easeout')],
  's03': [K(165, (0.0, 3.2, 0.0), 0, 26, 9.0, 52, -2, 'easeout'), K(215, 'david', 60, 14, 3.2, 48, 2.5), K(260, 'david', 68, 6, 2.6, 42, -2, 'easeout')],
  's04': [K(261, 'david', -64, 8, 2.6, 42, 2.5, 'easeout'), K(300, 'david', -70, 4, 2.2, 38, -2.5), K(335, 'david', 30, 32, 3.0, 44, 2, 'easeout')],
  's05': [K(336, (-4.8, 7.0, -5.0), 12, -4, 6.5, 46, -2, 'easeout'), K(362, 'harvey', 14, 8, 3.4, 44, 2.5), K(392, 'harvey', 16, 10, 2.0, 40, 2.5, 'easeout'),
          K(415, 'harvey', -20, 8, 1.8, 40, -2)],
  's06': [K(416, 'cop', 62, 8, 3.0, 46, 2.5, 'easeout'), K(460, 'cop', 70, 4, 2.6, 44, -2.5), K(500, ['cop', (-1.0, 1.9, -0.2)], 35, 30, 3.4, 44, 2.5), K(528, 'cop', -65, 10, 2.4, 42, -2.5, 'easeout'), K(547, 'cop', -70, 14, 2.8, 44, 2)],
  's07': [K(548, ['cop', (-3.4, 1.85, -3.9)], 18, 2, 2.7, 46, -2, 'easeout'), K(586, ['cop', (-3.6, 1.8, -3.9)], 40, 6, 2.6, 44, 2.5), K(612, 'cop', 34, 6, 2.4, 42, -2.5, 'easeout'),
          K(629, 'cop', 50, 8, 2.6, 44, 2)],
  's08': [K(630, 'cacilia', -60, 8, 2.8, 46, 2.5, 'easeout'), K(672, ['cacilia', (0.5, 4.2, 0.0)], -14, 22, 7.0, 50, -2.5), K(715, ['cacilia', (0.5, 4.6, 0.0)], 10, 28, 9.0, 52, 2, 'easeout')],
  's09': [K(716, 'cop', 25, 8, 2.8, 44, 2, 'easeout'), K(754, 'cop', -15, 6, 2.3, 42, -2.5), K(792, ['cop', (-1.85, 0.95, -0.78)], 8, 4, 1.9, 40, 2, 'easeout'), K(829, ['cop', (-1.85, 0.95, -0.78)], -12, 6, 1.8, 38, -2)],
  's10': [K(830, ['david', 'cacilia'], 72, 10, 3.6, 46, 2.5, 'easeout'), K(872, 'cacilia', 58, 8, 2.7, 44, -2.5), K(899, ['david', 'cacilia'], 78, 10, 3.6, 46, 2, 'easeout'), K(926, ['david', (-0.6, 1.05, 2.3)], 95, 8, 2.4, 40, -2.5, 'easeout'), K(958, ['david', 'cacilia'], 82, 6, 3.4, 44, 2.5), K(978, 'cacilia', 55, 6, 2.6, 42, -2, 'easeout')],
  's11': [K(979, 'cop', -70, 10, 3.2, 46, 2.5, 'easeout'), K(1022, 'cop', -60, 6, 2.6, 42, -2.5), K(1063, ['cop', (3.2, 1.3, -0.1)], -66, 10, 3.4, 44, 2, 'easeout'), K(1083, ['cop', (3.2, 1.3, -0.1)], -56, 12, 3.4, 42, -2)],
  's12': [K(1084, 'david', -25, 2, 2.4, 42, 2.5, 'easeout'), K(1119, 'david', 5, 0, 2.0, 40, -2.5), K(1162, 'david', 30, 4, 2.3, 42, 2, 'easeout'),
          K(1193, ['david', 'cop'], 40, 8, 3.4, 46, -2)],
  's13a': [K(1194, ['david', 'cop'], -20, 8, 3.0, 44, 2.5, 'easeout'), K(1233, 'david', 10, 6, 2.2, 42, -2.5)],
  's13': [K(1234, 'harvey', 25, 10, 2.4, 42, 2.5, 'easeout'), K(1250, 'harvey', 10, 6, 1.9, 40, -2.5, 'easeout'), K(1283, 'harvey', -30, 10, 2.2, 42, 2.5),
          K(1335, 'harvey', 5, 4, 1.6, 38, -2, 'easeout'), K(1363, 'harvey', 25, 8, 1.8, 40, 2)],
  's14': [K(1364, ['david', 'cop'], 30, 10, 3.6, 46, -2.5, 'easeout'), K(1393, 'david', 25, 4, 2.2, 40, 2.5), K(1438, ['cop', 'david'], -30, 8, 2.6, 42, -2.5, 'easeout'),
          K(1478, 'david', 35, 6, 2.1, 40, 2.5), K(1513, ['david', 'cop'], 10, 12, 3.4, 46, -2, 'easeout')],
  's15': [K(1514, (-1.2, 1.4, -2.2), 0, 8, 3.6, 48, 2.5, 'easeout'), K(1546, (-1.2, 1.4, -2.2), -15, 6, 3.0, 46, -2.5), K(1579, (-1.2, 1.4, -2.2), -28, 4, 2.6, 44, 2)],
  's16': [K(1580, (2.2, 1.3, -1.6), -20, 10, 4.0, 48, -2.5, 'easeout'), K(1613, 'doc', 15, 4, 2.1, 40, 2.5), K(1647, 'doc', -10, 2, 1.8, 38, -2.5, 'easeout'),
          K(1685, 'doc', 25, 6, 2.0, 40, 2), K(1704, 'doc', 40, 8, 2.3, 42, -2, 'easeout')],
  's17': [K(1705, 'kid', -20, 6, 1.9, 40, 2.5, 'easeout'), K(1747, 'kid', 15, 4, 1.7, 38, -2.5), K(1768, ['kid', 'pip'], 30, 8, 2.6, 44, 2, 'easeout')],
  's18': [K(1769, 'david', -20, 6, 2.4, 42, 2.5, 'easeout'), K(1808, 'david', 12, 4, 1.9, 40, -2.5), K(1845, ['david', (6.4, 0.9, -2.4)], -30, 20, 2.6, 44, 2, 'easeout'),
          K(1886, ['david', (8.6, 1.4, -1.5)], 10, 8, 3.0, 46, -2.5, 'easeout'), K(1917, 'david', -15, 6, 2.6, 44, 2)],
  's19': [K(1918, (9.21, 1.2, -2.4), -10, 14, 3.4, 46, 2.5, 'easeout'), K(1966, 'david', 0, 10, 2.2, 42, -2.5), K(2010, 'david', 0, 6, 2.4, 42, 2.5, 'easeout'),
          K(2047, ['david', (9.21, 1.2, -1.2)], 0, 6, 2.2, 40, -2)],
  's20': [K(2048, 'doc', -15, 8, 2.2, 42, 2.5, 'easeout'), K(2083, ['doc', (2.78, 1.0, -2.0)], 0, 10, 1.8, 38, -2.5, 'easeout'), K(2102, 'doc', 20, 6, 1.9, 40, 2)],
  's21': [K(2103, ['cop', 'cacilia'], 72, 8, 4.0, 46, 2.5, 'easeout'), K(2150, 'cacilia', 60, 6, 2.6, 42, -2.5), K(2196, ['cop', 'cacilia'], 80, 8, 3.2, 44, 2, 'easeout')],
  's22': [K(2197, (9.21, 1.2, -2.5), 0, 10, 3.6, 46, -2.5, 'easeout'), K(2228, 'david', 0, 4, 2.2, 40, 2.5), K(2262, 'david', 0, 3, 2.0, 38, -2, 'easeout')],
  's23': [K(2263, 'harvey', 10, 16, 3.4, 46, 2.5, 'easeout'), K(2305, 'harvey', -35, 8, 2.6, 42, -2.5), K(2350, 'harvey', 0, 4, 2.1, 38, 2.5, 'easeout'),
          K(2389, 'harvey', 0, 6, 1.8, 36, -2)],
}
EASE = {'smooth': smooth, 'easeout': easeout, 'linear': lambda t: t}
DOGH = {'harvey': 0.62, 'snowy': 0.4}
# camera bounds per set (local x0, x1, z0, z1, y1) and solid obstacles (local x, z, radius, height) the camera keeps out of
BOUND = {'room': (-3.4, 3.4, -2.7, 3.6, 2.9), 'street': (-11, 11, 0.25, 12, 9.0), 'office': (-6.7, 10.5, -3.7, 3.4, 3.2), 'yard': (-7, 7, -3.7, 2.6, 8.0)}
def BX(x, z, w, d, h, m=0.3): return (x - w / 2 - m, x + w / 2 + m, z - d / 2 - m, z + d / 2 + m, h)
OBST = {'room': [BX(-2.3, -1.6, 1.2, 2.1, 1.3), BX(2.7, -1.2, 0.6, 1.3, 1.4), BX(-3.1, 0.9, 0.8, 0.5, 0.7)],
        'street': [BX(-1.6, 3.1, 4.6, 1.7, 1.6), BX(-7.4, 3.1, 4.2, 1.7, 1.6), BX(4.9, 3.1, 4.0, 1.7, 1.6), BX(10.2, 3.1, 4.2, 1.7, 1.6),
                   BX(-7.5, 1.95, 0.2, 0.2, 4.4), BX(-3.6, 1.95, 0.2, 0.2, 4.4), BX(5.6, 1.95, 0.2, 0.2, 4.4), BX(3.2, 0.4, 1.7, 1.2, 0.9)],
        'office': [BX(-3.4, -1.7, 1.8, 0.9, 1.3), BX(2.4, -2.0, 1.7, 0.85, 1.3), BX(6.4, -2.4, 1.0, 2.0, 1.1), BX(4.9, -3.0, 2.0, 0.9, 1.1), BX(-5.8, -3.5, 0.6, 0.6, 1.6)],
        'yard': [BX(2.2, -1.8, 1.4, 1.4, 1.6), BX(-3.2, -1.5, 1.6, 1.6, 4.0)]}
def head(a):
    if a['opts'].get('pose') == 'lie': return (a['x'], a['y'] + 0.3, a['z'])
    if a['opts'].get('pose') == 'sit': return (a['x'], a['y'] + 0.95 * a['s'] / 0.65, a['z'])
    return (a['x'], a['y'] + 1.3 * a['s'] / 0.65, a['z'])
def target(t, acts, dogs, ox, want_pts=None):
    if isinstance(t, str): t = [t]
    if isinstance(t, list):
        ps = []
        for w in t:
            if not isinstance(w, str): ps.append((w[0] + ox, w[1], w[2]))
            elif w in DOGH: d = dogs[w]; ps.append((d['x'], DOGH[w] + d.get('y', 0), d['z']))
            else: ps.append(head(next(a for a in acts if a['who'] == w)))
        if want_pts is not None: want_pts.extend(ps)
        return [sum(p[i] for p in ps) / len(ps) for i in range(3)]
    return [t[0] + ox, t[1], t[2]]
def campos(k, T):
    az, el = math.radians(k[2]), math.radians(k[3])
    return [T[0] + k[4] * math.sin(az) * math.cos(el), T[1] + k[4] * math.sin(el), T[2] + k[4] * math.cos(az) * math.cos(el)]
def cam_at(f, sid):
    ks = CAM[sid]; st = SID[sid][3]; ox = SX[st]; acts = actors(f, sid); dg = dogs(f, sid)
    if f <= ks[0][0]: a = b = ks[0]; u = 0
    elif f >= ks[-1][0]: a = b = ks[-1]; u = 0
    else:
        for a, b in zip(ks, ks[1:]):
            if a[0] <= f <= b[0]: u = EASE[b[7]]((f - a[0]) / float(b[0] - a[0])); break
    pa_, pb_ = [], []
    T = L3(target(a[1], acts, dg, ox, pa_), target(b[1], acts, dg, ox, pb_), u)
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
    p[0] = ox + max(x0, min(x1, p[0] - ox)); p[2] = max(z0, min(z1, p[2])); p[1] = max(0.35, min(p[1], y1))
    if st == 'street' and p[1] < 2.4: p[2] = min(p[2], 2.05)                       # low cameras stay on the sidewalk side of the parked cars
    if st == 'office' and 7.9 < p[0] - ox < 10.6: p[2] = max(p[2], -1.15)          # never inside the cell or its bars
    for (bx0, bx1, bz0, bz1, h) in OBST[st]:      # push out of the nearest side of a solid box
        lx = p[0] - ox
        if p[1] > h or not (bx0 < lx < bx1 and bz0 < p[2] < bz1): continue
        m_ = min((lx - bx0, 'x0'), (bx1 - lx, 'x1'), (p[2] - bz0, 'z0'), (bz1 - p[2], 'z1'))[1]
        if m_ == 'x0': p[0] = ox + bx0
        elif m_ == 'x1': p[0] = ox + bx1
        elif m_ == 'z0': p[2] = bz0
        else: p[2] = bz1
    for a in acts:                                  # never inside a character
        if a['opts'].get('pose') == 'lie' or p[1] > a['y'] + 2.0 * a['s'] / 0.65: continue
        dx, dz = p[0] - a['x'], p[2] - a['z']; dd = math.hypot(dx, dz)
        if dd < 0.7: k_ = 0.7 / max(dd, 1e-3); p[0] = a['x'] + dx * k_; p[2] = a['z'] + dz * k_
    p[2] = max(z0, min(z1, p[2]))
    if st == 'street' and p[1] < 2.4: p[2] = min(p[2], 2.05)
    if st == 'street':                       # never parked against a lamp post (they fill the frame)
        for px_ in (-7.5, -3.6, 5.6):
            lx = p[0] - ox
            if abs(lx - px_) < 0.7 and p[2] > 1.2 and p[1] < 4.4: p[0] = ox + px_ + math.copysign(0.7, lx - px_ if lx != px_ else 1)
    n = [0.010 * math.sin(f * 0.21 + i * 1.7) + 0.005 * math.sin(f * 0.53 + i * 2.9) for i in range(3)]
    p = [p[0] + n[0], p[1] + n[1], p[2] + n[2]]; l = [l[0] + n[1] * 0.5, l[1] + n[2] * 0.5, l[2]]
    return {'pos': p, 'look': l, 'fov': fov, 'roll': roll + 0.6 * math.sin(f * 0.07)}

# ---------- actors ----------
def A(who, opts, pos, s=ADULT, ox=0): return {'id': 0, 'who': who, 'opts': opts, 'flip': False, 'x': pos[0] + ox, 'y': pos[1], 'z': pos[2], 's': s}
def blink(f, seed): return ((f + seed * 37) % 97) < 4
def talk(f, on): return (0.35 + 0.45 * abs(math.sin(f * 0.9))) if on else 0
def face(a, b): return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
def path(f, pts):
    if f <= pts[0][0]: return pts[0][1]
    for (f0, p0), (f1, p1) in zip(pts, pts[1:]):
        if f0 <= f <= f1: u = smooth((f - f0) / float(f1 - f0)); return (lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u))
    return pts[-1][1]
def pick(f, keys):
    """Pose-to-pose: keys = [(frame, value), ...] -> the value of the last key at or before f."""
    v = keys[0][1]
    for k, x in keys:
        if f >= k: v = x
    return v
def pip(f, pos, opts, ox=0):   # the imaginary friend floats and bobs, tinted
    o = dict(opts); o['tint'] = ('#b48cf0', 0.45); o.setdefault('blink', blink(f, 5))
    return A('pip', o, (pos[0], 0.12 + 0.06 * math.sin(f * 0.12), pos[1]), PIP, ox)
COP9 = (-1.9, -1.2)
def actors(f, sid):
    out = []; ox = SX[SID[sid][3]]
    if sid == 's01':     # Pip points at the open window; the kid looks at it, then at Pip
        out.append(pip(f, (1.25, -1.7), {'expr': pick(f, [(0, 'scheme'), (56, 'grin'), (74, 'scheme')]), 'L': pick(f, [(0, 'hip'), (56, 'shrug'), (74, 'hip')]),
                                         'R': pick(f, [(0, 'point'), (56, 'shrug'), (74, 'point')]), 'squash': 0.12 if 56 <= f < 64 else 0, 'yaw': -40, 'talk': talk(f, f < 100)}, ox))
        out.append(A('kid', {'expr': pick(f, [(0, 'think'), (56, 'shock'), (90, 'unimpressed')]), 'L': 'hang', 'R': pick(f, [(0, 'chin'), (56, 'hang')]),
                             'look': pick(f, [(0, 0.6), (80, -0.3)]), 'blink': blink(f, 1), 'yaw': pick(f, [(0, 150), (80, 40)])}, (0.35, 0, -0.75), KID))
    elif sid == 's02':   # the kid laughs it off; Pip pouts
        out.append(pip(f, (1.25, -1.7), {'expr': pick(f, [(108, 'neutral'), (126, 'fume')]), 'L': 'behind', 'R': 'behind', 'yaw': -60}, ox))
        out.append(A('kid', {'expr': 'laugh', 'L': 'hip', 'R': pick(f, [(108, 'point'), (140, 'hip')]), 'blink': False, 'squash': 0.06 * abs(math.sin(f * 0.5)),
                             'talk': talk(f, 112 < f < 150), 'yaw': 30}, (0.35, 0, -0.75), KID))
    elif sid in ('s03', 's04'):   # 1977: David strolls the night sidewalk, pleased with himself
        dx, dz = path(f, [(165, (-4.5, 1.0)), (300, (1.6, 1.1))])
        if sid == 's04': dx, dz = path(f, [(261, (-1.6, 1.05)), (300, (1.6, 1.1))])
        out.append(A('david', {'expr': pick(f, [(165, 'sly'), (300, 'scheme')]), 'L': 'pocket', 'R': pick(f, [(165, 'hang'), (266, 'point'), (300, 'hang')]),
                               'blink': blink(f, 2), 'look': -0.3 if 250 < f < 270 else 0, 'yaw': 30 if f >= 300 else None}, (dx, 0, dz), ADULT, ox))
    elif sid == 's06':   # a nervous beat cop; something slides along the wall behind him
        px, pz = path(f, [(416, (-7.0, 0.7)), (547, (1.5, 0.7))])
        out.append(A('cop', {'expr': pick(f, [(416, 'nervous'), (482, 'shock'), (500, 'nervous')]), 'L': 'hang', 'R': pick(f, [(416, 'hang'), (494, 'holdUp'), (520, 'hang')]),
                             'blink': blink(f, 3), 'look': pick(f, [(416, 0.0), (482, -0.6), (510, 0.3)]), 'tremble': 1 if 482 <= f < 500 else 0}, (px, 0, pz), ADULT, ox))
    elif sid == 's08':   # everyone hurries indoors
        cx, cz = path(f, [(630, (-1.5, 0.7)), (700, (2.3, 0.6))])
        out.append(A('cacilia', {'expr': 'nervous', 'L': 'hold', 'R': 'hang', 'blink': blink(f, 4), 'look': -0.5 if 650 < f < 670 else 0}, (cx, 0, cz), ADULT, ox))
    elif sid == 's07':   # the detective pins the map
        out.append(A('cop', {'expr': pick(f, [(548, 'stern'), (600, 'nervous')]), 'L': 'hang', 'R': pick(f, [(548, 'point'), (560, 'hang'), (570, 'point'), (586, 'hang'), (596, 'point'), (622, 'hip')]),
                             'blink': blink(f, 3), 'yaw': -125 if f < 612 else -40}, (-2.55, 0, -3.25), ADULT, ox))
    elif sid == 's09':   # a letter arrives: the detective catches the envelope and holds the letter up
        out.append(A('cop', {'expr': pick(f, [(716, 'neutral'), (740, 'think'), (792, 'shock')]), 'L': pick(f, [(716, 'hang'), (738, 'hold')]), 'R': pick(f, [(716, 'hang'), (738, 'hold')]),
                             'blink': blink(f, 3), 'yaw': 20, 'tremble': 1 if f >= 800 else 0}, (COP9[0], 0, COP9[1]), ADULT, ox))
    elif sid == 's10':   # Cacilia walks Snowy; David pulls the ticket off his car
        cx, cz = path(f, [(830, (-6.0, 0.8)), (899, (-2.7, 0.8))])
        out.append(A('cacilia', {'expr': pick(f, [(830, 'smile'), (899, 'shock'), (940, 'think')]), 'L': 'hold', 'R': pick(f, [(830, 'hang'), (899, 'mouth')]),
                                 'blink': blink(f, 4), 'yaw': 75 if f >= 899 else None}, (cx, 0, cz), ADULT, ox))
        dx, dz = path(f, [(830, (0.9, 1.0)), (880, (-0.45, 1.55))])
        out.append(A('david', {'expr': pick(f, [(830, 'sly'), (940, 'smirk')]), 'L': pick(f, [(830, 'hang'), (955, 'pocket')]), 'R': pick(f, [(830, 'hang'), (915, 'holdUp'), (955, 'pocket')]),
                               'blink': blink(f, 2), 'yaw': pick(f, [(830, None), (880, 160), (950, 60)])}, (dx, 0, dz), ADULT, ox))
    elif sid == 's11':   # the ticket leads a detective to the door
        px, pz = path(f, [(979, (-1.2, 1.1)), (1060, (1.9, 1.05))])
        out.append(A('cop', {'expr': pick(f, [(979, 'stern'), (1063, 'scheme')]), 'L': 'hang', 'R': pick(f, [(979, 'hang'), (1063, 'point')]), 'blink': blink(f, 3),
                             'yaw': 140 if f >= 1060 else None}, (px, 0, pz), ADULT, ox))
    elif sid == 's12':   # the door opens: a quiet postal worker
        out.append(A('cop', {'expr': 'stern', 'L': 'hip', 'R': 'hang', 'blink': blink(f, 3), 'yaw': 125}, (1.9, 0, 1.05), ADULT, ox))
        dz = lerp(-0.1, 0.08, smooth(ramp(f, 1084, 1100)))
        out.append(A('david', {'expr': pick(f, [(1084, 'neutral'), (1108, 'smile'), (1150, 'smugsmile')]), 'L': 'hang', 'R': pick(f, [(1084, 'hang'), (1108, 'holdUp'), (1130, 'hang')]),
                               'blink': blink(f, 2), 'yaw': -20, 'talk': 0}, (3.2, 0.6, dz), ADULT, ox))
    elif sid == 's13a':   # "and his excuse?" in the interview room
        out.append(A('cop', {'pose': 'sit', 'expr': pick(f, [(1194, 'stern'), (1210, 'think')]), 'L': 'desk', 'R': 'desk', 'blink': blink(f, 3), 'yaw': 35}, (-3.4, 0, -2.55), ADULT, ox))
        out.append(A('david', {'expr': pick(f, [(1194, 'scheme'), (1203, 'smirk')]), 'L': pick(f, [(1194, 'hang'), (1203, 'shrug')]), 'R': pick(f, [(1194, 'hang'), (1203, 'shrug')]),
                               'blink': blink(f, 2), 'yaw': -35}, (-2.75, 0, -0.85), ADULT, ox))
    elif sid == 's14':   # interrogation: "the dog gave the orders"
        out.append(A('cop', {'pose': 'sit', 'expr': pick(f, [(1364, 'neutral'), (1393, 'unimpressed'), (1438, 'deadpan'), (1478, 'unimpressed')]), 'L': pick(f, [(1364, 'desk'), (1425, 'chin')]),
                             'R': 'desk', 'blink': blink(f, 3), 'yaw': 35, 'talk': 0}, (-3.4, 0, -2.55), ADULT, ox))
        out.append(A('david', {'expr': pick(f, [(1364, 'sly'), (1393, 'scheme'), (1460, 'grin')]), 'L': pick(f, [(1364, 'hang'), (1478, 'shrug')]), 'R': pick(f, [(1364, 'hang'), (1381, 'point'), (1478, 'shrug')]),
                               'blink': blink(f, 2), 'yaw': -35, 'talk': talk(f, 1370 < f < 1400)}, (-2.75, 0, -0.85), ADULT, ox))
    elif sid == 's15':   # the papers go wild
        out.append(A('cop', {'expr': pick(f, [(1514, 'shock'), (1546, 'fume')]), 'L': 'hold', 'R': pick(f, [(1514, 'hold'), (1546, 'up')]), 'blink': blink(f, 3), 'yaw': 10}, (-1.2, 0, -2.4), ADULT, ox))
    elif sid == 's16':   # the psychiatrist isn't buying it
        out.append(A('doc', {'expr': pick(f, [(1580, 'think'), (1613, 'unimpressed'), (1647, 'stern'), (1690, 'smirk')]), 'L': pick(f, [(1580, 'chin'), (1647, 'hip')]),
                             'R': pick(f, [(1580, 'behind'), (1647, 'point'), (1690, 'hang')]), 'blink': blink(f, 6), 'talk': talk(f, 1647 < f < 1688), 'yaw': 15}, (2.2, 0, -1.05), ADULT, ox))
    elif sid == 's17':   # "Wait... why would anyone fake that?"
        out.append(pip(f, (1.25, -1.7), {'expr': 'nervous', 'L': 'hang', 'R': 'mouth', 'yaw': -50}, ox))
        out.append(A('kid', {'expr': pick(f, [(1705, 'think'), (1747, 'unimpressed')]), 'L': 'hang', 'R': pick(f, [(1705, 'holdUp'), (1720, 'chin')]), 'look': 0.3,
                             'tilt': 10 if f < 1747 else -6, 'blink': blink(f, 1), 'talk': talk(f, f < 1765), 'yaw': 25}, (0.35, 0, -0.75), KID))
    elif sid == 's18':   # "a voice told me": hospital bed... or cell
        out.append(A('david', {'expr': pick(f, [(1769, 'sly'), (1796, 'scheme'), (1845, 'grin'), (1886, 'nervous')]),
                               'L': pick(f, [(1769, 'hang'), (1796, 'mouth'), (1840, 'hang')]), 'R': pick(f, [(1769, 'hang'), (1840, 'point'), (1880, 'hang')]),
                               'blink': blink(f, 2), 'talk': talk(f, 1796 < f < 1822), 'yaw': pick(f, [(1769, 10), (1840, -50), (1880, 60)])}, (7.3, 0, -0.65), ADULT, ox))
    elif sid in ('s19', 's22'):   # in the cell, alone
        out.append(A('david', {'pose': 'sit', 'expr': pick(f, [(1918, 'think'), (1966, 'scheme'), (1994, 'sly')]) if sid == 's19' else pick(f, [(2197, 'bored'), (2235, 'sleepy')]),
                               'L': pick(f, [(1918, 'desk'), (1994, 'hang')]) if sid == 's19' else 'hang', 'R': pick(f, [(1918, 'desk'), (1994, 'holdUp'), (2010, 'hang')]) if sid == 's19' else 'chin',
                               'blink': blink(f, 2), 'yaw': 0}, (9.21, 0.0, -2.75), ADULT, ox))
    elif sid == 's20':   # the hoax letter
        out.append(A('doc', {'pose': 'sit', 'expr': pick(f, [(2048, 'think'), (2064, 'shock'), (2083, 'smugsmile')]), 'L': 'desk', 'R': 'point', 'blink': blink(f, 6), 'yaw': 15}, (2.3, 0, -2.7), ADULT, ox))
    elif sid == 's21':   # daytime: ordinary people, nobody hurt
        cx, cz = path(f, [(2103, (-4.5, 1.0)), (2196, (-1.2, 1.0))])
        out.append(A('cacilia', {'expr': 'smile', 'L': 'hold', 'R': 'hang', 'blink': blink(f, 4)}, (cx, 0, cz), ADULT, ox))
        out.append(A('cop', {'expr': 'smile', 'L': 'hip', 'R': pick(f, [(2103, 'hang'), (2150, 'holdUp'), (2180, 'hang')]), 'blink': blink(f, 3), 'yaw': 60}, (0.6, 0, 0.75), ADULT, ox))
    for a in out:
        if a['opts'].get('yaw') is None: a['opts'].pop('yaw', None)
    return out

def dogs(f, sid):
    """World-space dog states: {name: {x, z, yaw, walk, wag, sit, look, demon, leash, bark}}."""
    ox = SX[SID[sid][3]]; o = {}
    if sid == 's05': o['harvey'] = {'x': ox + 1.7, 'z': -0.6, 'yaw': -15, 'wag': 1.5, 'sit': 1 if f >= 392 else 0, 'look': 0.3 * math.sin(f * 0.05)}
    if sid == 's10':
        cx, cz = path(f, [(830, (-6.0, 0.8)), (899, (-2.7, 0.8))]); w = 0 if f >= 899 else 1
        o['snowy'] = {'x': ox + cx + 0.75, 'z': cz + 0.35, 'yaw': 90 if f < 899 else 70, 'walk': w, 'wag': 2, 'bark': 1 if 899 <= f < 930 else 0}
    if sid == 's13':
        o['harvey'] = {'x': ox + 1.7, 'z': -0.6, 'yaw': -15, 'wag': 1.2 if f < 1234 else 0.4, 'sit': 1, 'look': pick(f, [(1194, 0.0), (1283, 0.4), (1335, -0.2)]),
                       'demon': back(ramp(f, 1234, 1246)) * (1 - smooth(ramp(f, 1350, 1363)))}
    if sid == 's08':
        cx, cz = path(f, [(630, (-1.5, 0.7)), (700, (2.3, 0.6))])
        o['snowy'] = {'x': ox + cx + 0.75, 'z': cz + 0.35, 'yaw': 90, 'walk': 1 if f < 700 else 0, 'wag': 0.5}
    if sid == 's21':
        cx, cz = path(f, [(2103, (-4.5, 1.0)), (2196, (-1.2, 1.0))])
        o['snowy'] = {'x': ox + cx + 0.75, 'z': cz + 0.35, 'yaw': 90, 'walk': 1, 'wag': 2}
    if sid == 's23':
        hx, hz = path(f, [(2292, (1.8, -0.8)), (2345, (0.6, 0.6))])
        o['harvey'] = {'x': ox + hx, 'z': hz, 'yaw': -40 if f < 2345 else 0, 'walk': 1 if 2292 <= f < 2345 else 0, 'wag': 3, 'sit': 1 if f >= 2348 or f < 2292 else 0,
                       'leash': f < 2356, 'bark': 1 if 2356 <= f < 2372 else 0, 'look': 0.2 * math.sin(f * 0.1)}
    return o

def hud(tex, Cm, u, v, frac, w, dist=None, roll=0.0):
    """A card floating in front of the lens: (u, v) frame offsets in -0.5..0.5, frac = share of the frame width."""
    P, Lk = Cm['pos'], Cm['look']; fw = [Lk[i] - P[i] for i in range(3)]; n = math.sqrt(sum(c * c for c in fw)); fw = [c / n for c in fw]
    rt = [-fw[2], 0, fw[0]]; rn = math.hypot(rt[0], rt[2]) or 1; rt = [rt[0] / rn, 0, rt[2] / rn]
    up = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]]
    D = dist or min(1.2, 0.6 * n); Hh = 2 * D * math.tan(math.radians(Cm['fov']) / 2); W = Hh * 9 / 16
    pos = [P[i] + fw[i] * D + rt[i] * u * W + up[i] * v * Hh for i in range(3)]
    return {'tex': tex, 'pos': pos, 'yaw': math.degrees(math.atan2(-fw[0], -fw[2])), 'pitch': math.degrees(math.asin(fw[1])), 'roll': roll, 's': max(0.001, frac * W / w)}
def placed(tex, pos, Cm, s=1.0, roll=0.0, flat=False):
    """A card at a world spot, turned to face the camera (or lying flat on a surface)."""
    P = Cm['pos']; d = [P[i] - pos[i] for i in range(3)]; h = math.hypot(d[0], d[2])
    if flat: return {'tex': tex, 'pos': pos, 'yaw': math.degrees(math.atan2(d[0], d[2])), 'pitch': -90, 'roll': roll, 's': s}
    return {'tex': tex, 'pos': pos, 'yaw': math.degrees(math.atan2(d[0], d[2])), 'pitch': -math.degrees(math.atan2(d[1], h)), 'roll': roll, 's': s}
CW = {'y1977': 1.2, 'y1979': 1.2, 'namecard': 1.6, 'letter': 0.5, 'hoax': 0.5, 'envelope': 0.6, 'ticket': 0.14, 'news1': 0.6, 'news2': 0.6}

def fx(f, sid, Cm):
    st = SID[sid][3]; ox = SX[st]; o = {'dogs': dogs(f, sid)}; cards = []
    if st == 'room':
        if sid == 's01': o['win'] = lerp(0.3, 1.0, easeout(ramp(f, 0, 30))); o['wind'] = 1.0
        if sid == 's02': o['win'] = 1.0 - smooth(ramp(f, 140, 160)); o['wind'] = 1.0 - smooth(ramp(f, 140, 164))
        if sid == 's17': o['win'] = 0.0; o['wind'] = 0.15
    if sid == 's03':
        k = back(ramp(f, 163, 176)) * (1 - smooth(ramp(f, 230, 245)))
        if k > 0.01: cards.append(hud('y1977', Cm, 0, 0.22, 0.62 * k, CW['y1977'], roll=-3 + 3 * math.sin(f * 0.1)))
    if sid == 's06': o['shadow'] = lerp(-9.0, 3.0, ramp(f, 420, 547))
    if sid == 's08': o['lightsout'] = smooth(ramp(f, 640, 700))
    if sid == 's07': o['pins'] = int(6 * ramp(f, 552, 580) + 7 * ramp(f, 586, 620) + 0.001)
    if sid in ('s09', 's13a', 's14', 's15', 's16', 's18', 's19', 's20', 's22') and st == 'office': o.setdefault('pins', 13)
    if st == 'office': o['bars'] = 1.0 if sid in ('s19', 's22') else (back(ramp(f, 1888, 1898)) if sid == 's18' else 0.0)
    if sid == 's09':
        hand = [ox + COP9[0] + 0.05, 0.9, COP9[1] + 0.42]
        if f < 750:   # the envelope sails in from the right and lands in his hands
            u = easeout(ramp(f, 716, 742)); p = [hand[0] + 2.0 * (1 - u), hand[1] + 0.9 * math.sin(math.pi * (1 - u)) * 0.6, hand[2] + 0.6 * (1 - u)]
            c = placed('envelope', p, Cm, 0.6, roll=300 * (1 - u)); cards.append(c)
        else:         # it opens: the letter rises in his hands, facing us, clear of his face
            u = back(ramp(f, 750, 764)); p = [hand[0], lerp(0.9, 0.95, u), hand[2] + 0.02]
            cards.append(placed('letter', p, Cm, lerp(0.3, 0.72, u), roll=-3 * math.sin(f * 0.13)))
    if sid == 's10':   # the ticket on the windshield, then in David's hand
        u = smooth(ramp(f, 919, 940))
        hand = [ox - 0.55, 1.15, 1.85]; ws = [ox - 0.6, 1.04, 2.3]
        if f < 955: c = placed('ticket', L3(ws, hand, u), Cm, 1.2, roll=10 * u); c['pitch'] = lerp(-35, c['pitch'], u); cards.append(c)
    if sid == 's11':
        k = back(ramp(f, 981, 994)) * (1 - smooth(ramp(f, 1008, 1018)))
        if k > 0.01: cards.append(hud('ticket', Cm, 0.22, 0.27, 0.26 * k, CW['ticket'], roll=8 * math.sin(f * 0.15)))
    if sid == 's12':
        k = back(ramp(f, 1108, 1120)) * (1 - smooth(ramp(f, 1176, 1190)))
        if k > 0.01: cards.append(hud('namecard', Cm, 0, -0.3, 0.85 * k, CW['namecard'], roll=-2))
    if sid == 's15':
        k1 = easeout(ramp(f, 1514, 1532)) * (1 - smooth(ramp(f, 1540, 1552)))
        if k1 > 0.01: cards.append(hud('news1', Cm, -0.05, 0.05, 0.72 * k1, CW['news1'], roll=(1 - k1) * 540 - 8))
        k2 = back(ramp(f, 1542, 1560))
        if k2 > 0.01: cards.append(hud('news2', Cm, 0.0, 0.04, 0.8 * k2, CW['news2'], roll=(1 - min(k2, 1)) * 720 + 6 + 2 * math.sin(f * 0.3)))
    if sid == 's19':
        k = back(ramp(f, 1918, 1930)) * (1 - smooth(ramp(f, 1958, 1970)))
        if k > 0.01: cards.append(hud('y1979', Cm, 0, 0.25, 0.62 * k, CW['y1979'], roll=3))
        if f < 1994: cards.append(placed('hoax', [ox + 9.21, 0.62, -2.35], Cm, 0.6, flat=True))
        else:        # the letter slips out between the bars, toward the lens
            u = smooth(ramp(f, 1994, 2040)); P = Cm['pos']; p = L3([ox + 9.21, 0.95, -2.3], [ox + 9.21, 1.2, -1.2], u)
            cards.append(placed('hoax', p, Cm, 0.6, roll=20 * math.sin(u * 6)))
    if sid == 's20':
        u = smooth(ramp(f, 2048, 2060)); c = placed('hoax', [ox + 2.78, lerp(0.85, 1.0, u), -2.0], Cm, 0.62, roll=-6); c['pitch'] = lerp(-80, c['pitch'], u); cards.append(c)
    if sid == 's21': o['day'] = 1
    if sid == 's23': o['day'] = 1
    if sid == 's08':
        sw = o['dogs']['snowy']; ca = actors(f, sid)[0]
        o['leash'] = [[ca['x'] + 0.3, 0.8, ca['z'] + 0.12], [sw['x'] - 0.12, 0.33, sw['z'] + 0.02]]
    if sid == 's10':
        sw = o['dogs']['snowy']; ca = actors(f, sid)[0]
        o['leash'] = [[ca['x'] + 0.3, 0.8, ca['z'] + 0.12], [sw['x'] - 0.12, 0.33, sw['z'] + 0.02]]
    if sid == 's21':
        sw = o['dogs']['snowy']; ca = actors(f, sid)[0]
        o['leash'] = [[ca['x'] + 0.3, 0.8, ca['z'] + 0.12], [sw['x'] - 0.12, 0.33, sw['z'] + 0.02]]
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
