"""Side Door: shot timeline -> data/frames.json for the Blender 3D driver.
Timed to audio/voice.wav (65.9 s; word times in work/words_aligned.json) -> 1985 frames @ 30 fps. World coords: three.js Y-up metres.
Sets: 'lobby' (x 0: sidewalk z>0, facade z=0, lobby z<0; revolving door at the origin, side door at x 1.43..2.45),
      'club' (x 120: the 1942 nightclub, sepia post-grade; its revolving door at local z 5).
Every clause gets a story action (actor opts / fx) and a camera move (keys <= ~50 frames apart). Set changes are moving dissolves."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); TOTAL = 1985
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(f, a, b): return clamp((f - a) / float(b - a))
def smooth(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def easeout(t): t = clamp(t); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def L3(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]
CX = 120   # club x offset

SHOTS = [  # id, first, last, set, dissolve frames into the next shot
    ('s01', 0, 150, 'lobby', 6), ('s02', 151, 230, 'lobby', 6), ('s03', 231, 330, 'lobby', 6), ('s04', 331, 400, 'lobby', 6),
    ('s05', 401, 525, 'lobby', 12), ('s06', 526, 655, 'club', 6), ('s07', 656, 800, 'club', 10), ('s08', 801, 945, 'lobby', 10),
    ('s09', 946, 1080, 'club', 12), ('s10', 1081, 1215, 'lobby', 6), ('s11', 1216, 1340, 'lobby', 8), ('s12', 1341, 1480, 'lobby', 6),
    ('s13', 1481, 1645, 'lobby', 6), ('s14', 1646, 1735, 'lobby', 6), ('s15', 1736, 1820, 'lobby', 8), ('s16', 1821, 1895, 'lobby', 6), ('s17', 1896, 1984, 'lobby', 0)]
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]

# ---------- camera keys: tracked framing. K(frame, target, azimuth, elevation, distance, fov, roll, ease, dy)
# target = actor name, list of names (centroid), or a point; camera = target + dist * (sin az cos el, sin el, cos az cos el)
def K(f, t, az, el, d, fov=44, roll=0.0, ease='smooth', dy=-0.08): return (f, t, az, el, d, fov, roll, ease, dy)
ZONE = {'s01': 'out', 's02': 'out', 's03': 'in', 's04': 'in', 's05': 'in', 's06': 'club', 's07': 'club', 's08': 'in', 's09': 'club',
        's10': 'out', 's11': 'out', 's12': 'in', 's13': 'out', 's14': 'out', 's15': 'out', 's16': 'out', 's17': 'in'}
CAM = {
  's01': [K(0, 'gary', 40, 6, 2.5, 42, -3), K(45, 'gary', 15, 9, 2.7, 44, 2.5, 'easeout'), K(95, 'gary', -32, 8, 2.9, 46, -2),
          K(150, 'gary', -15, 7, 2.6, 42, 2, 'easeout')],
  's02': [K(151, 'gary', 70, 6, 2.6, 42, 3, 'easeout'), K(182, 'gary', 55, 8, 2.8, 44, -2.5), K(198, 'gary', 65, 10, 2.9, 44, 2), K(210, 'gary', 15, 12, 2.8, 44, -2, 'easeout'),
          K(230, (1.95, 1.2, -0.7), -8, 10, 3.2, 46, 2)],
  's03': [K(231, ['brenda', 'tyler', 'w1', 'w2'], -40, 18, 3.6, 48, 2.5, 'easeout'), K(268, ['brenda', 'tyler', 'w1', 'w2'], -5, 22, 3.2, 46, -2),
          K(290, 'brenda', 45, 6, 2.7, 42, 2.5, 'easeout'), K(330, 'brenda', 68, 5, 2.5, 40, -2)],
  's04': [K(331, 'tyler', 40, 5, 2.6, 42, -3, 'easeout'), K(365, 'tyler', 58, 12, 2.5, 44, 3, 'easeout'), K(400, 'tyler', 45, 6, 2.4, 42, -2)],
  's05': [K(401, 'gary', -128, 4, 1.9, 38, 2, 'easeout'), K(444, 'gary', -150, 8, 2.3, 40, -2.5), K(485, 'gary', -150, 7, 2.8, 42, 2, 'easeout'),
          K(525, 'gary', -172, 5, 2.6, 40, -1.5)],
  's06': [K(526, (0.0, 1.6, 0.2), 0, 20, 4.2, 52, -2), K(572, (0.3, 1.6, 0.9), 10, 12, 3.3, 48, 2.5, 'easeout'),
          K(615, ['g4', 'l2'], 22, 6, 2.6, 44, -2.5), K(655, (-2.0, 1.9, -5.2), 22, 6, 3.2, 44, 2, 'easeout')],
  's07': [K(656, (0.0, 1.3, -1.0), 0, 14, 4.4, 50, 3, 'easeout'), K(710, (0.0, 1.3, 0.5), 20, 22, 3.6, 50, -3), K(735, (0.0, 1.3, 1.9), 70, 20, 3.4, 48, 2),
          K(760, (0.0, 1.4, 3.4), 160, 30, 4.4, 50, 2.5, 'easeout'), K(800, (0.0, 1.5, 3.6), 178, 22, 4.6, 48, -2)],
  's08': [K(801, (-2.15, 1.2, -3.6), 90, 10, 3.8, 46, -2.5, 'easeout'), K(845, 'tyler', 150, 12, 2.9, 44, 2.5), K(876, 'brenda', 55, 6, 3.0, 44, -2, 'easeout'),
          K(912, (-2.15, 1.1, -3.6), 70, 24, 4.0, 50, 2.5, 'easeout'), K(945, (-2.15, 1.0, -3.6), 100, 28, 4.6, 52, -2)],
  's09': [K(946, (0.0, 1.3, 3.8), 140, 10, 2.8, 44, 2.5, 'easeout'), K(985, (0.0, 1.3, 4.0), 215, 22, 3.6, 46, -2.5),
          K(1012, (0.4, 0.2, 3.6), 200, 30, 1.8, 40, 2, 'easeout'), K(1046, (0.4, 0.2, 3.6), 150, 38, 1.7, 40, -2), K(1080, (0.4, 0.2, 3.6), 185, 22, 1.35, 38, 2)],
  's10': [K(1081, (0.9, 1.3, 0.3), 0, 14, 5.4, 48, 2.5, 'easeout'), K(1130, 'gary', 28, 6, 2.4, 42, -2.5), K(1175, 'gary', -40, 6, 2.6, 44, 2.5, 'easeout'),
          K(1215, (1.2, 1.2, 0.6), -20, 8, 3.6, 46, -2)],
  's11': [K(1216, 'gary', 22, 10, 2.4, 42, -2.5, 'easeout'), K(1250, 'gary', -40, 18, 2.8, 46, 2.5), K(1292, 'gary', 10, 40, 3.2, 46, -2.5, 'easeout'),
          K(1340, (0.0, 1.1, 0.2), 34, 14, 3.6, 44, 2)],
  's12': [K(1341, (5.6, 1.2, -5.8), -40, 8, 3.0, 44, 2.5, 'easeout'), K(1398, 'w3', -18, 4, 1.9, 38, -2), K(1425, 'w3', 8, 6, 2.1, 40, 2), K(1436, (-1.6, 2.3, -9.3), 10, -4, 2.4, 40, 2.5, 'easeout'),
          K(1462, ['brenda', 'tyler'], -20, 10, 3.4, 48, -2), K(1480, ['brenda', 'tyler'], -40, 12, 3.0, 48, 2)],
  's13': [K(1481, (0.0, 1.2, -1.8), -25, 12, 3.6, 46, -2.5, 'easeout'), K(1530, (0.0, 1.25, -0.7), -33, 10, 2.8, 42, 2.5, 'easeout'),
          K(1580, (0.0, 1.3, -0.6), -30, 8, 2.8, 42, -2.5), K(1620, (0.0, 1.3, -0.6), -36, 6, 2.6, 40, 2.5, 'easeout'), K(1645, (0.0, 1.1, 0.3), -30, 15, 3.4, 46, -2)],
  's14': [K(1646, (0.0, 1.0, 1.4), 20, 16, 4.0, 48, 2.5, 'easeout'), K(1690, (0.1, 0.4, 1.95), 35, 30, 3.4, 46, -2.5), K(1735, (0.1, 0.4, 1.95), -25, 28, 3.4, 46, 2)],
  's15': [K(1736, 'gary', 4, 30, 2.8, 42, -2.5, 'easeout'), K(1768, 'gary', -6, 26, 2.9, 44, 2), K(1790, 'gary', 30, 12, 3.4, 46, 2.5, 'smooth', -0.35), K(1820, 'gary', -40, 6, 2.4, 42, -2, 'easeout')],
  's16': [K(1821, (2.6, 1.2, 2.2), -50, 8, 4.0, 46, 2.5, 'easeout'), K(1862, 'brenda', -60, 4, 2.3, 40, -2.5), K(1876, 'brenda', -45, 6, 2.4, 40, 2), K(1895, 'gary', 0, 6, 2.8, 44, 2.5, 'easeout')],
  's17': [K(1896, (0.0, 1.25, 0.0), 185, 8, 3.4, 46, -2.5, 'easeout'), K(1930, (0.0, 1.25, 0.0), 160, 10, 3.0, 44, 2.5),
          K(1955, 'gary', 195, 6, 2.6, 42, -2, 'easeout'), K(1984, 'gary', 170, 8, 2.3, 40, 2)],
}
EASE = {'smooth': smooth, 'easeout': easeout, 'linear': lambda t: t}
def head(a):
    if a['opts'].get('pose') == 'lie': return (a['x'], a['y'] + 0.3, a['z'])
    return (a['x'], a['y'] + 1.3 * a['s'] / 0.65, a['z'])
def target(t, acts, club):
    if isinstance(t, str): t = [t]
    if isinstance(t, list):
        ps = [head(next(a for a in acts if a['who'] == w)) for w in t]
        return [sum(p[i] for p in ps) / len(ps) for i in range(3)]
    return [t[0] + (CX if club else 0), t[1], t[2]]
def campos(k, T):
    az, el = math.radians(k[2]), math.radians(k[3])
    return [T[0] + k[4] * math.sin(az) * math.cos(el), T[1] + k[4] * math.sin(el), T[2] + k[4] * math.cos(az) * math.cos(el)]
def cam_at(f, sid):
    ks = CAM[sid]; acts = actors(f, sid); club = ZONE[sid] == 'club'
    if f <= ks[0][0]: a = b = ks[0]; u = 0
    elif f >= ks[-1][0]: a = b = ks[-1]; u = 0
    else:
        for a, b in zip(ks, ks[1:]):
            if a[0] <= f <= b[0]: u = EASE[b[7]]((f - a[0]) / float(b[0] - a[0])); break
    Ta, Tb = target(a[1], acts, club), target(b[1], acts, club)
    T = L3(Ta, Tb, u)
    k = (0, 0, lerp(a[2], b[2], u), lerp(a[3], b[3], u), lerp(a[4], b[4], u))
    p = campos(k, T); fov = lerp(a[5], b[5], u); roll = 1.4 * lerp(a[6], b[6], u); l = [T[0], T[1] + lerp(a[8], b[8], u), T[2]]
    z = ZONE[sid]; ox = CX if club else 0
    if z == 'out': p[2] = max(p[2], 0.4)
    if z == 'in': p[2] = min(max(p[2], -9.1), -0.3); p[0] = max(-7.0, min(7.0, p[0]))
    if z == 'club': p[2] = min(max(p[2], -5.7), 4.6); p[0] = ox + max(-6.7, min(6.7, p[0] - ox))
    p[1] = max(0.35, min(p[1], 3.9))
    for a in acts:                                  # never inside a character
        if a['opts'].get('pose') == 'lie' or p[1] > a['y'] + 2.0 * a['s'] / 0.65: continue
        dx, dz = p[0] - a['x'], p[2] - a['z']; dd = math.hypot(dx, dz)
        if dd < 0.75: k_ = 0.75 / max(dd, 1e-3); p[0] = a['x'] + dx * k_; p[2] = a['z'] + dz * k_
    cx_, cz_ = (CX, 5.0) if club else (0.0, 0.0)    # never inside a revolving door drum
    dx, dz = p[0] - cx_, p[2] - cz_; dd = math.hypot(dx, dz)
    if dd < 1.35 and p[1] < 2.9: k_ = 1.35 / max(dd, 1e-3); p[0] = cx_ + dx * k_; p[2] = cz_ + dz * k_
    if z == 'club': p[2] = min(p[2], 4.6)
    n = [0.010 * math.sin(f * 0.21 + i * 1.7) + 0.005 * math.sin(f * 0.53 + i * 2.9) for i in range(3)]
    p = [p[0] + n[0], p[1] + n[1], p[2] + n[2]]; l = [l[0] + n[1] * 0.5, l[1] + n[2] * 0.5, l[2]]
    return {'pos': p, 'look': l, 'fov': fov, 'roll': roll + 0.6 * math.sin(f * 0.07)}

# ---------- actors ----------
def A(who, opts, pos, s=0.65, flip=False): return {'id': 0, 'who': who, 'opts': opts, 'flip': flip, 'x': pos[0], 'y': pos[1], 'z': pos[2], 's': s}
def blink(f, seed): return ((f + seed * 37) % 97) < 4
def talk(f, on): return (0.35 + 0.45 * abs(math.sin(f * 0.9))) if on else 0
def face(a, b): return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
def path(f, pts):
    """Piecewise path: pts = [(frame, (x, z)), ...] eased per segment."""
    if f <= pts[0][0]: return pts[0][1]
    for (f0, p0), (f1, p1) in zip(pts, pts[1:]):
        if f0 <= f <= f1: u = smooth((f - f0) / float(f1 - f0)); return (lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u))
    return pts[-1][1]
def rider(phi, r=0.55): a = math.radians(phi); return (r * math.cos(a), -r * math.sin(a))
def spin_at(f, sid):
    """Absolute wing angle (deg) of the modern revolving door."""
    if sid == 's01': return 150 - 45 + 2.5 * f            # Tyler rides wedge phi = spin + 45: 150 at f0 -> 270 at f48
    if sid in ('s13',): return 45.0
    if sid == 's14': return 45.0
    if sid in ('s16', 's17'): return 225 + (3.0 * min(f - 1890, 60) if f >= 1890 else 0.6 * (f - 1890))
    return 30 + 0.9 * f                                    # a slow, busy idle turn
GARY_IN = (2.4, -1.0)
GROUP = {'brenda': (0.25, -2.75), 'tyler': (-0.65, -2.5), 'w1': (1.05, -3.2), 'w2': (-1.35, -3.1), 'w4': (-0.2, -3.55)}
CRAM = [('brenda', (-0.25, -0.64)), ('tyler', (0.25, -0.64)), ('w1', (0.0, -1.1)), ('w2', (-0.52, -1.28)), ('w3', (0.52, -1.28)), ('w4', (0.0, -1.62))]
PILE = [('brenda', (0.05, 0.0, 2.1)), ('tyler', (-0.35, 0.02, 1.85)), ('w1', (0.5, 0.04, 1.95)), ('w2', (-0.1, 0.22, 2.0)), ('w3', (0.25, 0.3, 1.9)), ('w4', (0.0, 0.48, 1.95))]   # front of the jam flies first, lands first
CRUSH = [(0.0, 4.0), (0.25, 3.4), (-0.25, 3.4), (0.75, 3.4), (-0.75, 3.4), (0.0, 2.8), (0.5, 2.8), (-0.5, 2.8), (-0.5, 4.0), (0.5, 4.0)]   # s07 end slots, no overlaps
RANK = [1, 3, 4, 5, 6, 7, 8, 9, 0, 2]   # s07 start order: front of the room first
def actors(f, sid):
    out = []
    if sid == 's01':     # Gary walks the sidewalk; Tyler spins out of the revolving door, dizzy
        gx, gz = path(f, [(0, (-4.0, 1.75)), (150, (-0.6, 1.6))])
        out.append(A('gary', {'expr': 'deadpan', 'L': 'pocket', 'R': 'hang', 'blink': blink(f, 1), 'look': 0.2}, (gx, 0, gz)))
        phi = spin_at(f, sid) + 45
        if f < 48: tx, tz = rider(phi)
        else: tx, tz = path(f, [(48, rider(270)), (75, (0.9, 1.6)), (150, (3.6, 2.6))])
        out.append(A('tyler', {'expr': 'grin' if f < 48 else 'beam', 'L': 'up' if f < 48 else 'hang', 'R': 'up', 'wobble': 1 if 48 <= f < 72 else 0, 'blink': blink(f, 2)}, (tx, 0, tz)))
        bx, bz = path(f, [(0, (-0.5, -2.5)), (150, (-1.4, -3.4))])
        out.append(A('w2', {'expr': 'neutral', 'R': 'hold', 'blink': blink(f, 3)}, (bx, 0, bz)))
    elif sid == 's02':   # veers right, squeezes through the side door (opened only a crack)
        gx, gz = path(f, [(151, (-0.6, 1.6)), (182, (1.3, 0.8)), (197, (1.3, 0.8)), (205, (1.92, 0.3)), (214, (1.92, -0.4)), (230, (1.95, -0.95))])
        pull = 182 <= f < 198
        sq = 0.1 if 203 <= f < 212 else 0
        out.append(A('gary', {'expr': 'deadpan' if f < 198 else 'smugsmile', 'L': 'pocket', 'R': 'point' if pull else 'hang', 'squash': sq, 'blink': blink(f, 1),
                              'yaw': face((1.3, 0.8), (1.62, 0.2)) if pull else None}, (gx, 0, gz)))
        out.append(A('tyler', {'expr': 'think', 'L': 'hip', 'R': 'hang', 'look': -0.4, 'blink': blink(f, 2)}, (-0.9, 0, 2.7)))
    elif sid in ('s03', 's04'):   # the whole office laughs; Brenda: "Scared of spinning, Gary?"; Tyler: "It's a door, not a roller coaster!"
        gx, gz = path(f, [(231, (1.95, -0.95)), (290, GARY_IN)])
        out.append(A('gary', {'expr': 'deadpan', 'L': 'pocket', 'R': 'pocket', 'blink': blink(f, 1), 'yaw': face((gx, gz), (0, -2.8)) if f > 290 else None}, (gx, 0, gz)))
        laugh = f >= 262
        bt = 287 <= f < 330
        out.append(A('brenda', {'expr': 'scheme' if bt else ('laugh' if laugh else 'smirk'), 'L': 'hip', 'R': 'point' if bt else ('hip' if laugh else 'hang'),
                                'talk': talk(f, bt), 'lean': 0.6 if bt else 0, 'blink': blink(f, 3), 'yaw': face(GROUP['brenda'], GARY_IN)}, (GROUP['brenda'][0], 0, GROUP['brenda'][1])))
        tt = 336 <= f < 398
        coaster = 362 <= f < 398
        out.append(A('tyler', {'expr': 'beam' if tt else ('laugh' if laugh else 'grin'), 'L': 'up' if coaster else ('hip' if tt else 'hang'), 'R': 'up' if coaster else 'thumb',
                               'talk': talk(f, tt), 'spin': 360 * smooth(ramp(f, 362, 384)), 'blink': blink(f, 4), 'yaw': face(GROUP['tyler'], GARY_IN)}, (GROUP['tyler'][0], 0, GROUP['tyler'][1])))
        for k, w in enumerate(('w1', 'w2', 'w4')):
            p = GROUP[w]
            out.append(A(w, {'expr': 'laugh' if laugh and (f + k * 9) % 60 < 44 else 'grin', 'L': 'hang', 'R': 'hip' if k % 2 else 'hang', 'blink': blink(f, 5 + k), 'yaw': face(p, GARY_IN)}, (p[0], 0, p[1])))
    elif sid == 's05':   # Gary just smiles... looks back at the little door
        out.append(A('gary', {'expr': 'deadpan' if f < 420 else 'smugsmile', 'L': 'pocket', 'R': 'pocket' if f < 470 else 'hang', 'look': -0.8 if f >= 446 else 0.15, 'blink': blink(f, 1),
                              'yaw': face(GARY_IN, (0, -2.8)) if f < 446 else face(GARY_IN, (1.95, 0.4))}, (GARY_IN[0], 0, GARY_IN[1])))
        out.append(A('brenda', {'expr': 'laugh' if f < 440 else 'smirk', 'L': 'hip', 'R': 'hip', 'blink': blink(f, 3)}, (GROUP['brenda'][0], 0, GROUP['brenda'][1])))
        out.append(A('tyler', {'expr': 'laugh' if f < 450 else 'grin', 'L': 'hang', 'R': 'thumb', 'blink': blink(f, 4)}, (GROUP['tyler'][0], 0, GROUP['tyler'][1])))
    elif sid == 's06':   # 1942: the club in full swing, then a palm catches fire
        fire = f >= 643
        d = (f * 6) % 360
        for k, (w, base) in enumerate((('g1', (0.2, 0.55)), ('l1', (0.75, 0.55)))):
            a = math.radians(d + k * 180); x = 0.47 + 0.3 * math.cos(a); z = 0.55 + 0.3 * math.sin(a)
            out.append(A(w, {'expr': 'shock' if fire else 'beam', 'L': 'holdUp', 'R': 'up' if k else 'holdUp', 'blink': blink(f, 7 + k), 'yaw': d + k * 180 + 90}, (CX + x, 0, z)))
        out.append(A('g2', {'expr': 'shock' if fire else 'smile', 'L': 'desk', 'R': 'desk', 'blink': blink(f, 9), 'yaw': 0}, (CX - 1.6, 0.5, -4.55)))
        wx, wz = path(f, [(526, (-3.4, 0.4)), (600, (-1.2, -1.0)), (655, (0.8, -1.6))])
        out.append(A('g3', {'expr': 'neutral' if not fire else 'shock', 'L': 'hang', 'R': 'holdUp', 'blink': blink(f, 10)}, (CX + wx, 0, wz)))
        out.append(A('g4', {'expr': 'grin', 'L': 'hold', 'R': 'hang', 'talk': talk(f, 560 <= f < 600), 'blink': blink(f, 11), 'yaw': face((-2.9, -1.0), (-2.1, -1.0))}, (CX - 2.9, 0, -1.0)))
        out.append(A('l2', {'expr': 'laugh' if f < 600 else ('shock' if fire else 'beam'), 'L': 'hip', 'R': 'mouth', 'blink': blink(f, 12), 'yaw': face((-2.1, -1.0), (-2.9, -1.0))}, (CX - 2.1, 0, -1.0)))
        out.append(A('g1', {'expr': 'neutral', 'L': 'hold', 'R': 'hang', 'blink': blink(f, 13)}, (CX + 2.9, 0, 1.2)))
        out.append(A('l1', {'expr': 'smile', 'L': 'hang', 'R': 'hold', 'blink': blink(f, 14)}, (CX + 2.4, 0, 1.4)))
    elif sid == 's07':   # everyone rushes the one revolving door
        crowd = [('g1', -0.9, -1.0), ('l1', 0.6, -1.3), ('g2', -0.3, -2.1), ('g3', 0.9, -2.4), ('l2', -1.2, -2.6), ('g4', 0.2, -3.2),
                 ('g1', 1.3, -3.6), ('l2', -0.6, -3.9), ('g3', -1.4, -0.6), ('l1', 1.4, -1.0)]
        for k, (w, x0, z0) in enumerate(crowd):
            sx, sz = CRUSH[k]; u = smooth(ramp(f, 656 + RANK[k] * 3, 790)); x = lerp(x0, sx, u); z = lerp(z0, sz, u)
            out.append(A(w, {'expr': 'shock', 'L': 'up' if k % 3 == 0 else 'holdUp', 'R': 'up' if k % 2 else 'holdUp', 'blink': False}, (CX + x, 0, z)))
    elif sid == 's08':   # the turnstile shove: Tyler vs Brenda... then a hundred people behind each
        many = f >= 894
        TS = (-2.15, -3.6)
        out.append(A('tyler', {'expr': 'fume', 'L': 'holdUp', 'R': 'holdUp', 'lean': 0.5, 'tremble': 1, 'tint': ('#d9363e', 0.35), 'blink': False, 'yaw': 180}, (TS[0], 0, TS[1] + 0.6)))
        out.append(A('brenda', {'expr': 'fume', 'L': 'holdUp', 'R': 'holdUp', 'lean': 0.5, 'tremble': 1, 'tint': ('#d9363e', 0.35), 'blink': False, 'yaw': 0}, (TS[0], 0, TS[1] - 0.6)))
        if many:
            u = back(ramp(f, 894, 912))
            for k, w in enumerate(('w1', 'w2', 'w4', 'w3', 'w1', 'w2')):
                row = k // 2; sx = -0.3 if k % 2 else 0.3
                out.append(A(w, {'expr': 'fume', 'L': 'holdUp', 'R': 'holdUp', 'lean': 0.3, 'tremble': 1, 'blink': False, 'yaw': 180}, (TS[0] + sx, 0, TS[1] + 1.25 + row * 0.6 + (1 - u) * 0.8)))
            for k, w in enumerate(('w3', 'w4', 'w1', 'w2', 'w3', 'w4')):
                row = k // 2; sx = 0.3 if k % 2 else 0.8          # Brenda's side: clear of the reception desk
                out.append(A(w, {'expr': 'fume', 'L': 'holdUp', 'R': 'holdUp', 'lean': 0.3, 'tremble': 1, 'blink': False, 'yaw': 0}, (TS[0] + sx, 0, TS[1] - 1.25 - row * 0.6 - (1 - u) * 1.5)))
    elif sid == 's09':   # the door locks solid; then smoke, a dropped hat
        if f < 1004:
            jam = [('g1', -0.35, 4.15), ('l1', 0.3, 4.1), ('g2', 0.0, 3.6), ('g3', -0.7, 3.5), ('l2', 0.65, 3.45), ('g4', -0.2, 3.0), ('g1', 0.4, 2.9)]
            for k, (w, x, z) in enumerate(jam):
                out.append(A(w, {'expr': 'shock' if k % 2 else 'fume', 'L': 'holdUp', 'R': 'up' if k % 3 == 0 else 'holdUp', 'lean': 0.9, 'tremble': 1, 'blink': False, 'yaw': 0}, (CX + x, 0, z)))
    elif sid == 's10':   # Gary on the sidewalk: the swinging door has to be right beside it
        out.append(A('gary', {'expr': 'deadpan' if f < 1150 else 'smugsmile', 'L': 'pocket', 'R': 'point' if f >= 1150 else 'hang', 'talk': 0, 'blink': blink(f, 1),
                              'yaw': 50 if f >= 1150 else None}, (0.8, 0, 1.4)))
        out.append(A('w1', {'expr': 'neutral', 'L': 'hold', 'R': 'hang', 'blink': blink(f, 5)}, (-3.6, 0, 2.6 + 0.0)))
    elif sid == 's11':   # Gary shoves a wing: the wings fold flat like a book, two wide open lanes
        gx, gz = path(f, [(1216, (0.55, 1.6)), (1245, (0.45, 1.05))])
        out.append(A('gary', {'expr': 'deadpan' if f < 1262 else 'smugsmile', 'L': 'holdUp' if 1240 <= f < 1270 else 'pocket', 'R': 'holdUp' if 1240 <= f < 1270 else 'point' if 1280 <= f < 1310 else 'hang',
                              'lean': 0.8 if 1240 <= f < 1262 else 0, 'blink': blink(f, 1), 'yaw': 180 if f < 1270 else None}, (gx, 0, gz)))
    elif sid == 's12':   # popcorn burns; the alarm screams; everyone panics
        al = f >= 1432
        out.append(A('w3', {'expr': 'nervous' if f < 1410 else 'shock', 'L': 'hang', 'R': 'shrug' if f < 1420 else 'up', 'blink': blink(f, 6), 'look': 0.6 if f < 1425 else 0}, (5.3, 0, -5.4)))
        for k, (w, p) in enumerate((('brenda', (1.2, -4.2)), ('tyler', (0.2, -4.6)), ('w1', (2.2, -4.9)), ('w2', (-0.8, -4.4)), ('w4', (1.6, -5.6)))):
            if al:
                x, z = path(f, [(1440 + k * 3, p), (1480, (p[0] * 0.5, p[1] + 2.0))])
                out.append(A(w, {'expr': 'shock', 'L': 'up', 'R': 'up', 'blink': False}, (x, 0, z)))
            else:
                out.append(A(w, {'expr': 'neutral' if f < 1400 else 'think', 'L': 'hang', 'R': 'hold', 'look': 0.5 if f > 1400 else 0, 'blink': blink(f, 8 + k)}, (p[0], 0, p[1])))
    elif sid == 's13':   # six coworkers cram into ONE wedge, all pushing at once
        for k, (w, p) in enumerate(CRAM):
            u = smooth(ramp(f, 1481 + k * 4, 1530 + k * 4)); x = lerp(p[0] * 2.4, p[0], u); z = lerp(p[1] - 2.2 - k * 0.3, p[1], u)
            out.append(A(w, {'expr': 'fume' if f > 1560 else 'shock', 'L': 'holdUp', 'R': 'holdUp', 'lean': 0.2 if f > 1540 else 0.1, 'tremble': 1 if f > 1540 else 0, 'squash': 0.1 if f > 1540 else 0,
                             'blink': False, 'yaw': 0}, (x, 0, z)))
    elif sid == 's14':   # the wings fold flat and dump them on the sidewalk in a pile
        for k, (w, (px, py, pz)) in enumerate(PILE):
            c0 = dict(CRAM)[w]; u = ramp(f, 1656 + k * 5, 1702 + k * 3)
            if u < 1:
                ez = easeout(u); z = lerp(c0[1], pz, ez); xm = (0.3, 0.62, 0.4, 0.3, 0.45, 0.36)[k]   # cross the centre line clear of the folded wings (-x)
                x = lerp(c0[0], xm, smooth(min(1, (z - c0[1]) / max(1e-3, -c0[1])))) if z < 0 else lerp(xm, px, smooth(z / pz))
                y = 0.35 * math.sin(math.pi * u) + py * u
                out.append(A(w, {'expr': 'shock', 'L': 'up', 'R': 'up', 'blink': False, 'wobble': 1, 'yaw': 0}, (x, y, z)))
            else:
                out.append(A(w, {'pose': 'lie', 'expr': 'sleepy' if k % 2 else 'shock', 'L': 'hang', 'R': 'hang', 'blink': False}, (px, py, pz)))
    elif sid == 's15':   # Gary strolls out the side door... and holds it open
        gx, gz = path(f, [(1736, (1.9, -0.9)), (1772, (1.9, -0.3)), (1790, (2.05, 0.75))])
        out.append(A('gary', {'expr': 'deadpan' if f < 1790 else 'smugsmile', 'L': 'pocket', 'R': 'holdUp' if f >= 1790 else ('point' if 1748 <= f < 1774 else 'hang'), 'blink': blink(f, 1),
                              'yaw': face((2.05, 0.75), (0.0, 2.0)) if f >= 1790 else None}, (gx, 0, gz)))
        for k, (w, (px, py, pz)) in enumerate(PILE):
            out.append(A(w, {'pose': 'lie', 'expr': 'sleepy' if k % 2 else 'nervous', 'L': 'hang', 'R': 'hang', 'blink': blink(f, k)}, (px, py, pz)))
    elif sid in ('s16', 's17'):   # next morning: a line for the little door; Gary spins through the revolving door alone
        Q = [('brenda', (2.1, 0.95)), ('tyler', (2.35, 1.6)), ('w1', (2.6, 2.25)), ('w2', (2.95, 2.85)), ('w3', (3.4, 3.4)), ('w4', (3.9, 3.85))]
        for k, (w, p) in enumerate(Q):
            step = 0.12 * smooth(ramp(f, 1860 + k * 5, 1880 + k * 5))
            out.append(A(w, {'expr': 'unimpressed' if k % 2 else 'deadpan', 'L': 'hang' if k % 3 else 'hold', 'R': 'pocket' if k % 2 else 'hang', 'blink': blink(f, 6 + k),
                             'yaw': -60}, (p[0] - step * 0.4, 0, p[1] - step)))
        phi = spin_at(f, sid) + 45
        if f < 1890: gx, gz = path(f, [(1821, (-1.6, 2.4)), (1890, rider(270))])
        elif f < 1950: gx, gz = rider(phi)
        else: gx, gz = path(f, [(1950, rider(90)), (1972, (0.15, -1.9))])
        out.append(A('gary', {'expr': 'beam' if f >= 1895 else 'smugsmile', 'L': 'up' if 1905 <= f < 1972 else ('hip' if f >= 1972 else 'pocket'), 'R': 'up' if f >= 1905 else 'hang', 'blink': blink(f, 1)}, (gx, 0, gz)))
    return out

def fx(f, sid):
    o = {}
    st = SHOTS[[s[0] for s in SHOTS].index(sid)][3]
    if st == 'lobby':
        o['spin'] = spin_at(f, sid); o['fold'] = 0.0; o['sdoor'] = 0.0
        if sid == 's02': o['sdoor'] = 0.85 * smooth(ramp(f, 184, 198)) * (1 - smooth(ramp(f, 216, 229)))
        if sid == 's05': o['sdoor'] = 0.0
        if sid == 's10': o['sdoor'] = back(ramp(f, 1150, 1172)) * (1 - smooth(ramp(f, 1200, 1215)))
        if sid == 's11': o['fold'] = smooth(ramp(f, 1252, 1272)) * (1 - smooth(ramp(f, 1318, 1340))); o['spin'] = 30 + 0.9 * 1240
        if sid == 's13': o['rvjam'] = 1 if f > 1540 else 0; o['fold2'] = smooth(ramp(f, 1630, 1645)) * 0.6
        if sid == 's14': o['fold2'] = 0.6 + 0.4 * smooth(ramp(f, 1646, 1656))
        if sid == 's15': o['fold'] = 1.0 - smooth(ramp(f, 1795, 1820)); o['sdoor'] = smooth(ramp(f, 1752, 1772))
        if sid in ('s16', 's17'): o['sdoor'] = 0.0
        if sid == 's08': o['tstrain'] = 1
        if sid == 's12':
            o['mw'] = 1; o['pop'] = 1 if 1368 <= f < 1440 else 0; o['smoke'] = smooth(ramp(f, 1380, 1440)); o['alarm'] = 1 if f >= 1432 else 0
        if sid == 's13': o['alarm'] = 1; o['smoke'] = 0.6
        if sid in ('s16', 's17'): o['morning'] = 1
    else:
        o['cspin'] = 20 + 0.5 * f if sid == 's06' else 20 + 0.5 * 655
        if sid == 's06':
            o['fire'] = 0.25 * smooth(ramp(f, 640, 655)); o['csmoke'] = 0.1 * ramp(f, 645, 655)
            o['y42'] = back(ramp(f, 538, 552)) * (1 - smooth(ramp(f, 610, 625))); o['y42p'] = (0.0, 2.65, 2.3)
        if sid == 's07': o['fire'] = lerp(0.3, 1.0, smooth(ramp(f, 656, 780))); o['csmoke'] = lerp(0.15, 0.7, ramp(f, 656, 800))
        if sid == 's09':
            o['fire'] = 1.0; o['jam'] = 1 if f < 1004 else 0; o['csmoke'] = lerp(0.7, 1.0, ramp(f, 946, 1000)); o['cdark'] = smooth(ramp(f, 990, 1030)); o['hat'] = 1 if f >= 1004 else 0
    return o

def state(f, sid):
    s = [x for x in SHOTS if x[0] == sid][0]; Cm = cam_at(f, sid)
    d = math.dist(Cm['pos'], Cm['look'])
    acts = actors(f, sid)
    for a in acts:
        if a['opts'].get('yaw') is None: a['opts'].pop('yaw', None)
    r = {'sid': sid, 'set': s[3], 'cam': Cm, 'dof': {'focus': d, 'cinf': 0}, 'actors': acts, 'fx': fx(f, sid)}
    if s[3] == 'club': r['grade'] = 1.0
    return r
frames = []
for f in range(TOTAL):
    S_ = shot_at(f); r = {'f': f, **state(f, S_[0])}; i = SHOTS.index(S_); XF = S_[4]
    if XF and i < len(SHOTS) - 1 and f > S_[2] - XF: w = (f - (S_[2] - XF)) / (XF + 1.0); r['blend'] = {'w': w, **state(f, SHOTS[i + 1][0])}
    frames.append(r)
os.makedirs(os.path.join(H, 'data'), exist_ok=True)
json.dump(frames, open(os.path.join(H, 'data', 'frames.json'), 'w'))
print('frames', len(frames))
