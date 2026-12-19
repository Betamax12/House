"""Jason vs Siren Head (part 3): shot timeline -> data/frames.json for the Blender 3D driver.
Timed to work/voice_tight.wav (70.47 s; word times in work/words_aligned.json) -> 2130 frames @ 30 fps. World coords: three.js Y-up metres.
Set 'camp' (x 600): lake z < -6.5, open grass arena between the shore and the cabins, west forest x < -6.5 (Siren Head's woods),
three young pines on Jason's flight line (x 2.5 / 4.0 / 5.5), cabins C1 (4.5, 7.5) with the radio on its porch, C2 (10, 4.5), C3 (-2.5, 10.5),
the dead camp siren pole (-4, 5) and lamp post (1.8, 3.4).
Every clause gets a story action and a camera move. Bodies act pose-to-pose; camera, face, horns, glow and FX keep frames alive."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); TOTAL = 2130
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(f, a, b): return clamp((f - a) / float(b - a))
def smooth(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def easeout(t): t = clamp(t); return 1 - (1 - t) ** 3
def easein(t): t = clamp(t); return t * t * t
def back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def L3(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]
SX = {'camp': 600}
YOU = 0.6; KY = 0.88 * YOU / 0.65
JSC = 0.88
SSC = (3.4, 5.4, 3.4)                     # Siren Head rig scale (x, y, z)
SHOTS = [  # id, first, last, set, dissolve frames into the next shot
    ('s01', 0, 74, 'camp', 3), ('s02', 75, 165, 'camp', 3), ('s03', 166, 207, 'camp', 2), ('s04', 208, 233, 'camp', 2), ('s05', 234, 266, 'camp', 3),
    ('s06', 267, 318, 'camp', 3), ('s07', 319, 398, 'camp', 3), ('s08', 399, 452, 'camp', 2), ('s09', 453, 506, 'camp', 3), ('s10', 507, 563, 'camp', 3),
    ('s11', 564, 661, 'camp', 3), ('s12', 662, 743, 'camp', 2), ('s13', 744, 773, 'camp', 2), ('s14', 774, 849, 'camp', 2), ('s15', 850, 920, 'camp', 2),
    ('s16', 921, 983, 'camp', 2), ('s17', 984, 1018, 'camp', 2), ('s18', 1019, 1110, 'camp', 3), ('s19', 1111, 1148, 'camp', 2), ('s20', 1149, 1211, 'camp', 2),
    ('s21', 1212, 1247, 'camp', 2), ('s22', 1248, 1365, 'camp', 2), ('s23', 1366, 1401, 'camp', 2), ('s24', 1402, 1456, 'camp', 2), ('s25', 1457, 1496, 'camp', 2),
    ('s26', 1497, 1553, 'camp', 3), ('s27', 1554, 1670, 'camp', 3), ('s28', 1671, 1751, 'camp', 2), ('s29', 1752, 1823, 'camp', 3), ('s30', 1824, 1921, 'camp', 3),
    ('s31', 1922, 1972, 'camp', 3), ('s32', 1973, 2129, 'camp', 0)]
SID = {s[0]: s for s in SHOTS}
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]
def K(f, t, az, el, d, fov=44, roll=0.0, ease='smooth', dy=-0.08): return (f, t, az, el, d, fov, roll, ease, dy)
def yaw_to(a, b): return math.degrees(math.atan2(b[0] - a[0], b[2] - a[2]))
def ylerp(a, b, u): d = (b - a + 180) % 360 - 180; return a + d * u
# ---- marks (camp-local) ----
JJ0 = (6.8, 0.0, -3.4)                                   # Jason over Jeff, by the shore
JEFFT = (7.75, 0.0, -3.95); JEFFL = (7.0, 0.0, -4.55); YJEFF = 210.0
DRAG = [(319, JJ0), (345, (5.2, 0.0, -2.3)), (372, (3.3, 0.0, -0.9)), (398, (1.4, 0.0, 0.1)), (412, (0.2, 0.0, 0.5))]
JS0 = (0.2, 0.0, 0.5)                                    # where Jason stops and faces Siren Head
TOPD = (-0.55, 0.17, 1.15); LEGD = (0.35, 0.16, 1.45)    # your halves once he drops them
SRW = (-9.0, 0.0, -0.8)                                  # Siren Head in the trees (pre-reveal)
SRWALK = [(564, (-9.0, 0.0, -0.8)), (640, (-4.6, 0.0, -2.6)), (700, (-0.8, 0.0, -3.5))]
SR0 = (-0.8, 0.0, -3.5); SR0B = (-0.35, 0.0, -2.85)       # out in the open / one step in for the swing
YS0 = yaw_to(SR0B, JS0)
T1, T2, T3 = (2.5, 0.0, 0.62), (4.0, 0.0, 0.78), (5.5, 0.0, 0.92)
FLY = [(905, (0.2, 1.0, 0.5)), (922, (2.4, 1.4, 0.6)), (937, (3.95, 1.3, 0.76)), (950, (5.45, 1.2, 0.9)), (962, (8.5, 1.0, 0.8)), (972, (10.8, 0.25, 0.6))]
JL = (10.8, 0.0, 0.6)                                      # where he lands
JG = (9.4, 0.0, -0.4)                                      # walks back in; grabbed here
SR1 = (6.0, 0.0, -3.6); YS1 = yaw_to(SR1, JG)
def s_local(p, sp, yaw):   # world (camp-local) point -> Siren Head rig-local (unscaled) coordinates
    dx, dy, dz = p[0] - sp[0], p[1] - sp[1], p[2] - sp[2]; w = math.radians(-yaw)
    lx = dx * math.cos(w) + dz * math.sin(w); lz = -dx * math.sin(w) + dz * math.cos(w)
    return (lx / SSC[0], dy / SSC[1], lz / SSC[2])
def s_world(l, sp, yaw):
    x, y, z = l[0] * SSC[0], l[1] * SSC[1], l[2] * SSC[2]; w = math.radians(yaw)
    return (sp[0] + x * math.cos(w) + z * math.sin(w), sp[1] + y, sp[2] - x * math.sin(w) + z * math.cos(w))
GRAB_L = s_local((JG[0], 0.22, JG[2]), SR1, YS1)          # Jason's ankle, in Siren Head's frame
HOLD_L = (0.28, 2.62, 0.62)                               # the fist up in front of the horns
HOLDW = s_world(HOLD_L, SR1, YS1)
JLD = (HOLDW[0], 0.0, HOLDW[2])                            # straight below the fist: where he lands
NECKW = s_world((0.0, 2.0, 0.1), SR1, YS1)
JX = (0.6, 0.0, 2.4)                                      # where he lands after jumping off
FALLDIR = (-math.sin(math.radians(YS1)), -math.cos(math.radians(YS1)))
SPLASH = (SR1[0] + FALLDIR[0] * 9.0, -0.1, SR1[2] + FALLDIR[1] * 9.0)
RADIO = (5.75, 1.05, 5.05)
CHOPS = [1294, 1315, 1341]
CAM = {
  's01': [K(0, 'jeff@0.25', 150, 34, 1.7, 44, 0, 'easeout'), K(40, ['jeff@0.4', 'jason@1.2'], 160, 20, 3.0, 46), K(74, 'jason', 168, 8, 3.2, 46)],
  's02': [K(75, (-9.0, 0.8, -0.8), 88, 6, 6.0, 50, 0, 'easeout'), K(120, (-9.0, 5.0, -0.8), 90, 8, 11.0, 54), K(165, 'siren', 84, 14, 17.0, 50)],
  's03': [K(166, 'jason', -40, 6, 2.0, 44, 0, 'easeout'), K(207, 'jason', -55, 4, 1.6, 42)],
  's04': [K(208, ['jason@1.0', 'siren@10.0'], 98, 8, 17.0, 50, 0, 'easeout'), K(233, ['jason@1.0', 'siren@11.0'], 94, 10, 16.0, 50)],
  's05': [K(234, 'siren', 92, -14, 10.0, 50, 0, 'easeout'), K(266, 'siren', 88, -10, 8.5, 48)],
  's06': [K(267, ['jason', (3.0, 2.0, 3.0)], 205, 14, 14.0, 52, 0, 'easeout'), K(318, ['jason', (3.5, 2.0, 2.0)], 198, 10, 11.0, 50)],
  's07': [K(319, ['jason', 'top'], -15, 12, 4.2, 46, 0, 'easeout'), K(398, ['jason', 'top'], -35, 8, 3.6, 46)],
  's08': [K(399, (-4.0, 7.2, 5.0), 160, -4, 4.5, 44, 0, 'easeout'), K(430, (-4.0, 5.5, 5.0), 168, 0, 7.0, 46), K(452, ['jason', (-4.0, 4.0, 5.0)], 175, 4, 9.0, 48)],
  's09': [K(453, (4.5, 1.6, 5.6), 215, 4, 4.0, 46, 0, 'easeout'), K(480, (4.2, 1.6, 5.4), 211, 4, 3.6, 44), K(506, 'jason', 210, 6, 2.6, 44)],
  's10': [K(507, 'siren@11.5', 88, 4, 15.0, 48, 0, 'easeout'), K(563, 'siren', 92, 2, 12.0, 46)],
  's11': [K(564, (-7.5, 2.0, -0.9), 84, 6, 9.0, 50, 0, 'easeout'), K(610, (-6.0, 7.0, -1.6), 78, 10, 11.0, 54), K(661, 'siren', 70, 14, 15.0, 52)],
  's12': [K(662, ['top', 'siren@5.0'], 20, -4, 3.0, 50, 0, 'easeout'), K(743, ['top', 'siren@7.0'], 12, -8, 3.0, 50)],
  's13': [K(744, 'siren', 4, 2, 9.0, 44, 0, 'easeout'), K(773, 'siren', 12, 2, 8.0, 42)],
  's14': [K(774, 'jason', -160, -6, 2.4, 46, 0, 'easeout'), K(813, 'jason', -168, -10, 2.6, 46), K(849, 'jason', -175, -8, 3.2, 48)],
  's15': [K(850, ['jason', 'siren@7.0'], 100, 4, 12.0, 52, 0, 'easeout'), K(920, ['jason', 'siren@6.0'], 92, 4, 12.5, 52)],
  's16': [K(921, 'jason', 170, 8, 5.0, 50, 0, 'easeout'), K(965, 'jason', 176, 10, 4.6, 50), K(983, 'jason', 180, 14, 3.2, 46)],
  's17': [K(984, 'jason', -150, 6, 2.8, 44, 0, 'easeout'), K(1018, 'jason', -158, 2, 3.4, 46)],
  's18': [K(1019, ['jason', 'siren@6.0'], 120, 6, 11.0, 52, 0, 'easeout'), K(1060, ['jason', 'siren@7.0'], 118, 10, 12.0, 52), K(1110, ['jason', 'siren'], 112, 14, 9.0, 50)],
  's19': [K(1111, ['jason', 'siren'], 66, 4, 5.5, 46, 0, 'easeout'), K(1148, ['jason', 'siren'], 58, 2, 4.8, 46)],
  's20': [K(1149, 'siren@14.0', 30, 2, 7.0, 44, 0, 'easeout'), K(1211, 'siren@14.0', 38, 0, 5.8, 42)],
  's21': [K(1212, 'siren@14.0', 44, -2, 5.6, 40, 0, 'easeout'), K(1247, 'siren@14.0', 40, -2, 4.8, 38)],
  's22': [K(1248, ['jason', 'siren'], 100, 6, 12.0, 48, 0, 'easeout'), K(1300, ['jason', 'siren'], 94, 2, 11.0, 48), K(1365, ['jason', 'siren'], 88, 0, 10.0, 46)],
  's23': [K(1366, ['jason', 'siren'], 100, -6, 5.6, 48, 0, 'easeout'), K(1401, ['jason', 'siren'], 94, -8, 6.0, 48)],
  's24': [K(1402, 'jason', 130, 10, 6.0, 50, 0, 'easeout'), K(1430, 'jason', 132, 8, 7.0, 52), K(1456, 'jason', 136, 4, 6.0, 50)],
  's25': [K(1457, 'jason', -125, 2, 3.6, 48, 0, 'easeout'), K(1496, ['jason', 'siren@4.0'], -135, -6, 6.0, 50)],
  's26': [K(1497, ['jason', 'siren@3.0'], 125, 6, 8.0, 50, 0, 'easeout'), K(1553, ['jason', 'siren@5.5'], 133, 8, 9.0, 50)],
  's27': [K(1554, 'siren', 35, -10, 13.0, 52, 0, 'easeout'), K(1620, 'siren', 45, -8, 15.0, 54), K(1670, ['jason', 'siren'], 50, 0, 9.0, 50)],
  's28': [K(1671, 'jason', 128, 6, 3.6, 46, 0, 'easeout'), K(1751, 'jason', 118, 4, 3.0, 44)],
  's29': [K(1752, 'siren', 60, -4, 12.0, 50, 0, 'easeout'), K(1823, 'siren', 50, -6, 14.0, 52)],
  's30': [K(1824, [(SR1[0], 5.0, SR1[2]), (SPLASH[0], 1.0, SPLASH[2])], 128, 12, 20.0, 54, 0, 'easeout'), K(1921, ['jason@1.0', (SPLASH[0], 1.0, SPLASH[2])], 120, 10, 18.0, 52)],
  's31': [K(1922, 'jason', -150, 2, 3.6, 46, 0, 'easeout'), K(1972, 'jason', -140, -6, 2.8, 44)],
  's32': [K(1973, ['jason', RADIO], 185, 8, 6.0, 48, 0, 'easeout'), K(2040, RADIO, 178, 6, 2.2, 44), K(2090, RADIO, 174, 4, 1.3, 40), K(2129, ['jason', RADIO], 182, 6, 4.5, 46)],
}
def _grammar():
    """Reference camera grammar: each shot stays near one frontal angle (az swing <= +-8 deg), roll ~0."""
    for sid, ks in CAM.items():
        m = sum(k[2] for k in ks) / len(ks); out = []
        for k in ks:
            k = list(k); k[2] = m + max(-8.0, min(8.0, (k[2] - m) * 0.35)); k[6] = 0.3 * k[6]; out.append(tuple(k))
        CAM[sid] = out
_grammar()
EASE = {'smooth': smooth, 'easeout': easeout, 'easein': easein, 'linear': lambda t: t}
def BX(x, z, w, d, h, m=0.25): return (x - w / 2 - m, x + w / 2 + m, z - d / 2 - m, z + d / 2 + m, h)
OBST = {'camp': [BX(4.5, 7.5, 4.6, 5.2, 3.6), BX(10.0, 4.5, 4.8, 4.8, 3.6), BX(-2.5, 10.5, 4.6, 3.8, 3.6), BX(-4.0, 5.0, 0.6, 0.6, 7.6), BX(1.8, 3.4, 0.4, 0.4, 3.7)]}
BOUND = {'camp': (-30.0, 30.0, -34.0, 30.0, 30.0)}
def _rot(v, pitch, yaw, roll=0.0):
    x, y, z = v
    r = math.radians(roll); x, y = x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)
    p = math.radians(pitch); y, z = y * math.cos(p) - z * math.sin(p), y * math.sin(p) + z * math.cos(p)
    w = math.radians(yaw); return (x * math.cos(w) + z * math.sin(w), y, -x * math.sin(w) + z * math.cos(w))
def head(a):
    o = a['opts']
    if a['who'] in ('jason', 'jeff'):
        sc = JSC if a['who'] == 'jeff' else 1.0
        d = _rot((0, sc * (1.85 - 0.18 * o.get('crouch', 0) - 0.44 * o.get('kneel', 0)), 0.05), o.get('pitch', 0), o.get('yaw', 0))
        return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    if a['who'] == 'siren':
        d = _rot((0, SSC[1] * (2.5 - 0.18 * o.get('crouch', 0) - 0.44 * o.get('kneel', 0)), 0.3), o.get('pitch', 0), o.get('yaw', 0))
        return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    if a['who'] == 'halves': return tophead(o) or botpt(o)
    return (a['x'], a['y'] + 1.3, a['z'])
def tophead(o):
    t = o.get('top')
    if not t: return None
    d = _rot((0, KY * 0.6, 0), t.get('pitch', 0), t.get('yaw', 0), t.get('roll', 0)); p = t['pos']
    return (p[0] + d[0], p[1] + d[1], p[2] + d[2])
def botpt(o):
    b = o.get('bot')
    if not b: return None
    d = _rot((0, -KY * 0.45, 0), b.get('pitch', 0), b.get('yaw', 0), b.get('roll', 0)); p = b['pos']
    return (p[0] + d[0], p[1] + d[1], p[2] + d[2])
def target(t, acts, ox, want_pts=None):
    if isinstance(t, str): t = [t]
    if isinstance(t, list):
        ps = []
        for w in t:
            if not isinstance(w, str): ps.append((w[0] + ox, w[1], w[2])); continue
            hy = None
            if '@' in w: w, hy = w.split('@'); hy = float(hy)
            if w in ('top', 'legs'):
                a = next((a for a in acts if a['who'] == 'halves'), None)
                hp = a and (tophead(a['opts']) if w == 'top' else botpt(a['opts']))
                if hp: ps.append((hp[0], hp[1] if hy is None else hy, hp[2]))
                continue
            a = next((a for a in acts if a['who'] == w), None)
            if a is not None:
                hp = head(a)
                if w == 'siren' and hy is not None: ps.append((a['x'], hy, a['z']))
                else: ps.append((hp[0], hy if hy is not None else hp[1], hp[2]))
        if not ps: ps = [(ox, 1.2, 0)]
        if want_pts is not None: want_pts.extend(ps)
        return [sum(p[i] for p in ps) / len(ps) for i in range(3)]
    return [t[0] + ox, t[1], t[2]]
def campos(k, T):
    az, el = math.radians(k[2]), math.radians(k[3])
    return [T[0] + k[4] * math.sin(az) * math.cos(el), T[1] + k[4] * math.sin(el), T[2] + k[4] * math.cos(az) * math.cos(el)]
HITS = [(88, 0.05, 12), (132, 0.05, 12), (905, 0.11, 18), (922, 0.05, 8), (937, 0.05, 8), (950, 0.05, 8), (972, 0.07, 12), (1046, 0.04, 8),
        (1294, 0.05, 8), (1315, 0.05, 8), (1341, 0.06, 10), (1461, 0.1, 16), (1568, 0.03, 90), (1638, 0.07, 14), (1730, 0.06, 10), (1898, 0.13, 26)]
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
    rx, rz = math.cos(az), -math.sin(az); th = math.tan(math.radians(fov) / 2) * 9 / 16; tv = math.tan(math.radians(fov) / 2)
    for pts, wgt in ((pa_, 1 - u), (pb_, u)):
        if len(pts) > 1 and wgt > 0:
            sp = max(abs((q[0] - T[0]) * rx + (q[2] - T[2]) * rz) for q in pts); spv = max(abs(q[1] - T[1]) for q in pts)
            need = max((sp + 0.45) / th, (spv + 0.5) / tv)
            dist = max(dist, lerp(dist, need, min(1.0, wgt * 2)))
    k = (0, 0, lerp(a[2], b[2], u), lerp(a[3], b[3], u), dist)
    p = campos(k, T); roll = lerp(a[6], b[6], u); l = [T[0], T[1] + lerp(a[8], b[8], u), T[2]]
    x0, x1, z0, z1, y1 = BOUND[st]
    p[0] = ox + max(x0, min(x1, p[0] - ox)); p[2] = max(z0, min(z1, p[2])); p[1] = max(0.25, min(p[1], y1))
    for (bx0, bx1, bz0, bz1, h) in OBST[st]:
        lx = p[0] - ox
        if p[1] > h or not (bx0 < lx < bx1 and bz0 < p[2] < bz1): continue
        m_ = min((lx - bx0, 'x0'), (bx1 - lx, 'x1'), (p[2] - bz0, 'z0'), (bz1 - p[2], 'z1'))[1]
        if m_ == 'x0': p[0] = ox + bx0
        elif m_ == 'x1': p[0] = ox + bx1
        elif m_ == 'z0': p[2] = bz0
        else: p[2] = bz1
    for a in acts:
        if a['who'] in ('halves',) or abs(a['opts'].get('pitch', 0)) > 40: continue
        if a['who'] == 'siren':   # keep out of his legs/body (a column of radius ~1 up to his chest)
            if p[1] < a['y'] + 9.5:
                dx, dz = p[0] - a['x'], p[2] - a['z']; dd = math.hypot(dx, dz)
                if dd < 1.4: k_ = 1.4 / max(dd, 1e-3); p[0] = a['x'] + dx * k_; p[2] = a['z'] + dz * k_
            continue
        if p[1] > a['y'] + 2.6: continue
        dx, dz = p[0] - a['x'], p[2] - a['z']; dd = math.hypot(dx, dz); r_ = 0.55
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
# ---- Jeff (dead, two halves, from part 2) ----
def jeff_corpse(f):
    if f > 330: return None
    o = {'yaw': YJEFF, 'pitch': -95, 'crouch': 0.2, 'arms': 'hands', 'hands': ((-0.65, 1.3, 0.1), (0.6, 1.25, 0.1)), 'dead': 1, 'blood': 1.0, 'nosep': 1, 'noknife': 1,
         'head_roll': 20, 'split': {'pos': JEFFL, 'yaw': YJEFF + 20, 'kneel': 1.0, 'crouch': 0.3, 'pitch': -90, 'kick': 0.0}}
    return JEFFT, o
# ---- you (two halves) ----
def halves(f):
    o = {}
    if f < 774:      # dragged: collar in Jason's left fist, ankle in his right
        ex = pick(f, [(0, 'nervous'), (330, 'shock'), (400, 'nervous'), (507, 'shock'), (662, 'shock'), (700, 'nervous'), (744, 'shock')])
        o['top'] = dict(pos=(0, 0.3, 0), yaw=0, pitch=-60, expr=ex, guts=0.6, hands=((-0.35, 0.35, 0.2), (0.35, 0.35, 0.2)),
                        head=(snapv(f, [(0, 0), (400, -20), (507, 10), (662, -10)], 5), snapv(f, [(0, 0), (420, 30), (520, -40), (600, -20)], 5), 0))
        o['bot'] = dict(pos=(0, 0.3, 0), yaw=0, pitch=70, splay=1.0)
        o['dragtop'] = 1; o['dragbot'] = 1
        j = jason(f); y = j[1]['yaw']
        o['top']['yaw'] = y + 180; o['bot']['yaw'] = y + 180
        return A('halves', o, j[0], YOU)
    ex = pick(f, [(774, 'shock'), (905, 'shock'), (960, 'nervous'), (1046, 'shock'), (1165, 'shock'), (1250, 'nervous'), (1383, 'shock'), (1461, 'nervous'),
                  (1568, 'shock'), (1730, 'shock'), (1800, 'nervous'), (1898, 'shock'), (1950, 'nervous'), (2042, 'shock')])
    o['top'] = dict(pos=TOPD, yaw=200, pitch=-72, expr=ex, guts=0.85, head=(snapv(f, [(774, 0), (905, -10), (1461, 10)], 5), snapv(f, [(774, -30), (960, -60), (1461, -40), (1898, -70), (2042, 30)], 6), 0),
                    hands=((-0.38, 0.45, 0.2), (0.4, 0.55 + 0.1 * math.sin(f * 0.15), 0.25)))
    tw = 0.25 * math.sin(f * 0.7) if (f % 120) < 30 else 0.0
    o['bot'] = dict(pos=LEGD, yaw=-30, pitch=-85, splay=1.0 - abs(tw))
    return A('halves', o, TOPD, YOU)
# ---- Jason ----
def jason(f):
    o = {'mask': 1, 'arms': 'hang', 'hunch': 0.14, 'blood': 1.0, 'mach_drip': 1, 'wounds': 7, 'bwounds': 6}
    if f < 319:      # over Jeff's two halves; wipes the machete; looks up at the trees
        o.update(yaw=snapy(f, [(0, yaw_to(JJ0, JEFFT)), (100, yaw_to(JJ0, JEFFT) - 40), (166, yaw_to(JJ0, (0, 0, 0))), (230, yaw_to(JJ0, SRW))], 6),
                 arms=pick(f, [(0, 'chop'), (24, 'hang'), (186, 'raise'), (226, 'hang')]), swing=V(f, [(0, 1.0), (16, 0.85)]),
                 head_tilt=snapv(f, [(0, 22), (40, 10), (90, -12), (140, -4), (230, -14)], 5), head_turn=snapv(f, [(0, 0), (60, 20), (110, -25), (160, 0)], 6))
        return JJ0, o
    if f < 774:      # drags your halves up from the shore, stops dead; the siren; listens; turns to the trees
        p = path(f, DRAG, lin); hd = heading(f, DRAG)
        y = hd if (hd is not None and f < 410) else snapy(f, [(410, yaw_to(DRAG[-2][1], JS0)), (430, yaw_to(JS0, (-4.0, 0, 5.0))), (470, yaw_to(JS0, (4.5, 0, 7.5))),
                                                                  (520, yaw_to(JS0, SRW)), (700, yaw_to(JS0, SR0))], 7)
        o.update(yaw=y, walk=1 if f < 411 else 0, arms='hands', hands=((-0.3, 0.55, -0.25), (0.32, 0.55, -0.25)), hunch=0.2,
                 head_turn=snapv(f, [(319, 0), (410, -10), (432, 0), (470, 15), (520, 0)], 6), head_tilt=snapv(f, [(319, 6), (410, 0), (520, -10), (600, -22), (680, -30)], 5))
        return p, o
    if f < 905:      # drops you, squares up, machete up
        y = snapy(f, [(774, yaw_to(JS0, SR0)), (790, yaw_to(JS0, SR0B))], 6)
        o.update(yaw=y, arms=pick(f, [(774, 'hang'), (813, 'raise')]), crouch=snapv(f, [(774, 0.25), (790, 0.0), (850, 0.15)], 5),
                 head_tilt=snapv(f, [(774, -25), (813, -35), (850, -28)], 5), lean=0.05)
        return JS0, o
    if f < 984:      # swatted: flies through three young pines, tumbles, lands on his back
        if f < 972:
            p = L3s(FLY, f); u = ramp(f, 905, 972)
            o.update(yaw=90, pitch=-360 * easeout(u) * 0.9, arms='hands', hands=((-0.6, 1.6, 0.3), (0.6, 1.7, 0.2)), kick=0.6, nosep=1)
            return p, o
        u = ramp(f, 972, 978)
        o.update(yaw=95, pitch=-90 + 10 * (1 - u), arms='hands', hands=((-0.6, 1.3, 0.2), (0.5, 1.2, 0.3)), crouch=0.2, nosep=1,
                 head_tilt=snapv(f, [(972, 0), (978, 20)], 4))
        return (JL[0] - 0.2 * (1 - u), 0.18, JL[2]), o
    if f < 1046:     # gets up; walks back in
        kn = V(f, [(984, 1.0), (1000, 0.6), (1012, 0.0)])
        p = path(f, [(1012, JL), (1036, JG)])
        o.update(yaw=snapy(f, [(984, yaw_to(JL, SR1)), (1012, yaw_to(JL, JG)), (1036, yaw_to(JG, SR1))], 6), pitch=-90 * (1 - smooth(ramp(f, 984, 998))),
                 kneel=kn, walk=1 if 1013 < f < 1035 else 0, arms=pick(f, [(984, 'hang'), (1036, 'raise')]), head_tilt=snapv(f, [(984, 10), (1012, -20), (1036, -35)], 5), nosep=1)
        if f < 998: return (JL[0], 0.18 * (1 - ramp(f, 984, 998)), JL[2]), o
        return p, o
    if f < 1383:     # grabbed by the ankle, flipped, hoisted to the speakers; hacks at the wrist
        u = smooth(ramp(f, 1046, 1062))
        curl = max([math.sin(math.pi * ramp(f, c - 10, c + 8)) for c in CHOPS] + [0.0])
        o.update(yaw=YS1 + 180 + 10 * math.sin(f * 0.07), pitch=180 * u - 40 * curl, held='R', nosep=1,
                 arms='chop' if f >= 1250 else 'hands', swing=chopv(f, CHOPS), kick=0.0,
                 hands=((-0.45, 0.9 + 0.3 * math.sin(f * 0.3), 0.35), (0.45, 0.95 - 0.3 * math.sin(f * 0.3), 0.3)),
                 head_tilt=snapv(f, [(1046, 0), (1110, 25), (1165, -10), (1250, 15)], 5), head_turn=snapv(f, [(1046, 0), (1150, 20), (1212, -15), (1250, 0)], 6))
        hw = s_world(siren_hand(f), SR1, YS1)
        return (hw[0], max(0.0, hw[1] - 0.2), hw[2]), o
    if f < 1497:     # falls forty feet, flips, lands on his feet
        if f < 1461:
            u = ramp(f, 1383, 1461); e = easein(u) * 0.75 + u * 0.25
            y = lerp(HOLDW[1] - 0.15, 0.0, e) + 2.0 * (1 - smooth(ramp(f, 1383, 1440)))
            o.update(yaw=YS1 + 180, pitch=180 + 180 * smooth(ramp(f, 1395, 1452)), arms='hands', hands=((-0.6, 1.8, 0.2), (0.6, 1.75, 0.25)), kick=0.3 * (1 - u), nosep=1)
            return (JLD[0], y - 2.0 * (1 - smooth(ramp(f, 1383, 1440))) if False else lerp(HOLDW[1] - 2.0, 0.0, e), JLD[2]), o
        o.update(yaw=YS1 + 180, crouch=V(f, [(1461, 0.85), (1475, 0.85), (1490, 0.1)]), kneel=V(f, [(1461, 0.55), (1475, 0.55), (1490, 0.0)]),
                 arms='hands', hands=((-0.5, 0.25, 0.4), (0.45, 0.6, 0.3)), head_tilt=snapv(f, [(1461, 10), (1476, -40)], 5), nosep=1)
        return JLD, o
    if f < 1830:     # climbs the leg like a tree; hangs on through the scream; reaches the neck; chops the wire
        cu = V(f, [(1497, 0.0), (1553, 0.42), (1600, 0.55), (1670, 0.8), (1694, 1.0)])
        ph = f * 0.35
        hands = ((-0.3, 1.6 + 0.15 * math.sin(ph), 0.32), (0.3, 1.6 - 0.15 * math.sin(ph), 0.32))
        arms = 'hands'; sw = 0.35
        if f >= 1700: arms = 'chop'; sw = chopv(f, [1730], 10, 12); hands = ((-0.3, 1.55, 0.32), (0.3, 1.5, 0.3))
        fy = math.radians(YS1); cy = lerp(1.2, 11.2, cu)
        cpos = (SR1[0] + 0.5 * math.sin(fy), cy - 1.3, SR1[2] + 0.5 * math.cos(fy))
        o.update(yaw=YS1 + 180, climb=cu, climb_out=0.34 if cu < 0.9 else 0.5, climb_dy=-0.2, arms=arms, swing=sw, hands=hands, crouch=0.35 if f < 1700 else 0.1,
                 kick=0.4 + 0.3 * math.sin(ph) if f < 1700 else 0.0, nosep=1, head_tilt=snapv(f, [(1497, -30), (1554, -10), (1640, -25), (1700, -10)], 5))
        return cpos, o
    if f < 1922:     # jumps off as the giant tips back; lands
        if f < 1868:
            u = ramp(f, 1830, 1868); p0 = (NECKW[0] + math.sin(math.radians(YS1)) * 0.6, NECKW[1] - 1.4, NECKW[2] + math.cos(math.radians(YS1)) * 0.6)
            p = (lerp(p0[0], JX[0], u), lerp(p0[1], 0.0, easein(u)) + 1.5 * math.sin(math.pi * u), lerp(p0[2], JX[2], u))
            o.update(yaw=YS1 + 180, pitch=-360 * smooth(u), arms='hands', hands=((-0.6, 1.7, 0.2), (0.6, 1.8, 0.2)), kick=0.5, nosep=1)
            return p, o
        o.update(yaw=snapy(f, [(1868, YS1 + 180), (1884, yaw_to(JX, SPLASH))], 6), crouch=V(f, [(1868, 0.8), (1880, 0.8), (1895, 0.0)]), kneel=V(f, [(1868, 0.5), (1882, 0.0)]),
                 head_tilt=snapv(f, [(1868, 0), (1885, -10), (1900, 5)], 5))
        return JX, o
    # winner; the radio
    o.update(yaw=snapy(f, [(1922, yaw_to(JX, SPLASH)), (1990, yaw_to(JX, SPLASH) + 20), (2050, yaw_to(JX, RADIO))], 8), arms=pick(f, [(1922, 'hang'), (1946, 'raise'), (1990, 'hang')]),
             head_turn=snapv(f, [(1922, 0), (2042, 35), (2070, 0)], 6), head_tilt=snapv(f, [(1922, 0), (1946, -12), (1990, 4), (2042, 0)], 5))
    return JX, o
# ---- Siren Head ----
def siren_hand(f):   # right fist (rig-local) while he holds Jason
    hr = L3s([(1019, (0.42, 0.42, 0.15)), (1036, (GRAB_L[0] + 0.1, GRAB_L[1] + 0.25, GRAB_L[2] - 0.1)), (1046, GRAB_L), (1062, (0.3, 1.2, 0.85)),
              (1104, HOLD_L), (1383, HOLD_L)], f)
    hr = (hr[0] + 0.02 * math.sin(f * 0.21), hr[1] + 0.02 * math.sin(f * 0.17), hr[2])
    jolt = max([math.exp(-max(0, f - c) / 4.0) * (f >= c) for c in CHOPS] + [0.0])
    return (hr[0], hr[1] - 0.06 * jolt, hr[2] + 0.05 * jolt)
def siren(f):
    o = {'hunch': 0.3, 'arms': 'hang', 'mouth': 0.0, 'vib': 0.0, 'tsc': 0.7}
    sounding = (399 <= f < 507) or (520 <= f < 772)
    if sounding: o['vib'] = 1.0
    if f < 75: return None
    if f < 166:      # stomping through the woods (the hook's second beat)
        p = path(f, [(75, (-11.5, 0.0, -0.6)), (165, (-9.4, 0.0, -0.8))], lin); o.update(yaw=95, walk=1, hunch=0.4, head_tilt=10)
        return p, o
    if f < 208: return None
    if f < 267:      # VS / name: standing in the trees
        o.update(yaw=90, hunch=0.35, head_tilt=snapv(f, [(208, 8), (240, -6)], 6), head_turn=snapv(f, [(208, 0), (240, 15)], 6), mouth=0.0)
        return SRW, o
    if f < 507: return None
    if f < 564:      # the horns above the treetops
        o.update(yaw=95, hunch=0.25, head_tilt=snapv(f, [(507, -4), (535, 6)], 6), head_turn=snapv(f, [(507, 0), (530, 20)], 6))
        return SRW, o
    if f < 700:      # steps out between the two big pines and walks to the shore
        p = path(f, SRWALK, lin); hd = heading(f, SRWALK)
        o.update(yaw=ylerp(hd if hd is not None else 95, YS0, smooth(ramp(f, 650, 700))), walk=1, hunch=0.4, head_tilt=snapv(f, [(564, 6), (640, 14)], 6))
        return p, o
    if f < 850:      # looms; the siren plays your voice
        o.update(yaw=YS0, hunch=0.42, head_tilt=snapv(f, [(700, 12), (744, 22), (774, 16), (813, 26)], 6), head_turn=snapv(f, [(700, 0), (744, -10), (790, 8)], 6),
                 mouth=0.12 if 744 <= f < 772 else 0.0)
        return SR0, o
    if f < 960:      # one step in; the left arm sweeps across low and swats Jason
        p = path(f, [(850, SR0), (878, SR0B)])
        hl = L3s([(850, (-0.45, 0.42, 0.15)), (872, (-1.05, 0.75, -0.1)), (892, (-0.9, 0.35, 0.55)), (905, (0.0, 0.18, 0.95)), (915, (0.75, 0.35, 0.65)), (940, (0.55, 0.5, 0.35)), (960, (-0.4, 0.42, 0.15))], f)
        o.update(yaw=YS0 + V(f, [(850, 0), (872, 25), (905, -10), (930, -20), (960, 0)]), walk=1 if 852 < f < 876 else 0, arms='hands', hands=(hl, (0.42, 0.42, 0.15)),
                 hunch=V(f, [(850, 0.42), (892, 0.85), (930, 0.5)]), crouch=V(f, [(850, 0.0), (892, 0.45), (930, 0.1)]), head_tilt=snapv(f, [(850, 26), (905, 30)], 5))
        return p, o
    if f < 1019:     # strides over toward where Jason landed
        pts = [(960, SR0B), (1015, SR1)]; p = path(f, pts); hd = heading(f, pts)
        o.update(yaw=ylerp(hd if hd is not None else YS0, YS1, smooth(ramp(f, 1000, 1018))), walk=1 if f < 1014 else 0, hunch=0.45, head_tilt=20)
        return p, o
    if f < 1383:     # bends, grabs the ankle, hoists him to the speakers; the speakers open; static; teeth
        hr = siren_hand(f); jolt = max([math.exp(-max(0, f - c) / 4.0) * (f >= c) for c in CHOPS] + [0.0])
        o.update(yaw=YS1, arms='hands', hands=((-0.42, 0.42, 0.15), hr), crouch=V(f, [(1019, 0.0), (1040, 0.6), (1062, 0.1), (1100, 0.0)]),
                 kneel=V(f, [(1019, 0.0), (1040, 0.55), (1062, 0.0)]), hunch=V(f, [(1019, 0.45), (1040, 1.0), (1070, 0.4), (1110, 0.2)]),
                 head_tilt=snapv(f, [(1019, 25), (1046, 34), (1070, 10), (1110, 4), (1212, -4)], 6), head_turn=snapv(f, [(1019, 0), (1110, -6)], 6),
                 mouth=V(f, [(1149, 0.0), (1170, 1.0)]) if f < 1300 else 1.0, vib=1.0 if 1165 <= f < 1250 else 0.3, head_roll=8 * jolt)
        return SR1, o
    if f < 1554:     # lets go; stands, looks down at him
        hr = L3s([(1383, HOLD_L), (1392, (0.5, 2.5, 0.75)), (1420, (0.45, 1.0, 0.4)), (1460, (0.42, 0.42, 0.15))], f)
        o.update(yaw=YS1, arms='hands', hands=((-0.42, 0.42, 0.15), hr), hunch=0.35, head_tilt=snapv(f, [(1383, 8), (1430, 30), (1497, 36)], 6), mouth=V(f, [(1383, 1.0), (1420, 0.2)]))
        return SR1, o
    if f < 1752:     # screams: head back, arms out, every window bursts
        o.update(yaw=YS1, arms='hands', hands=((-0.95, 1.35 + 0.05 * math.sin(f * 0.4), 0.25), (0.95, 1.35 - 0.05 * math.sin(f * 0.4), 0.25)) if f < 1680 else ((-0.6, 0.9, 0.3), (0.6, 0.9, 0.35)),
                 hunch=V(f, [(1554, 0.35), (1568, 0.05), (1680, 0.05)]), head_tilt=snapv(f, [(1554, 30), (1568, -26), (1680, -12), (1712, -16)], 6), mouth=1.0 if f < 1690 else V(f, [(1690, 1.0), (1720, 0.4)]),
                 vib=1.0 if f < 1690 else 0.4, wirecut=0.0)
        return SR1, o
    if f < 1832:     # the siren cuts out: horns droop, sways
        o.update(yaw=YS1, hunch=V(f, [(1752, 0.25), (1800, 0.5)]), head_tilt=snapv(f, [(1752, 20), (1776, 45)], 6), mouth=V(f, [(1752, 0.4), (1770, 0.0)]),
                 wirecut=ramp(f, 1730, 1745), roll=4 * math.sin(f * 0.09), lean=0.0)
        return SR1, o
    # falls back into the lake
    u = ramp(f, 1832, 1898)
    o.update(yaw=YS1, pitch=-88 * easein(u) if f < 1898 else -88 + 3 * math.exp(-(f - 1898) / 8.0) * math.sin((f - 1898) * 0.9), hunch=0.4, head_tilt=45, wirecut=1.0,
             arms='hands', hands=((-0.8, 1.4, 0.2), (0.8, 1.5, 0.2)))
    return SR1, o
def _cuts(f): return sum(1 for c in CHOPS if f >= c)
def actors(f, sid):
    out = []; ox = SX['camp']
    j = jason(f)
    if j: out.append(A('jason', j[1], j[0], 0.65, ox))
    s = siren(f)
    if s: s[1]['cuts'] = _cuts(f); out.append(A('siren', s[1], s[0], 0.65, ox))
    jc = jeff_corpse(f)
    if jc:
        a_ = A('jeff', dict(jc[1]), jc[0], 0.65, ox); sp = dict(a_['opts']['split']); q = sp['pos']; sp['pos'] = [q[0] + ox, q[1], q[2]]; a_['opts']['split'] = sp
        out.append(a_)
    if f >= 319:
        h = halves(f)
        if h: h = dict(h); h['x'] += ox; _shift_halves(h, ox); out.append(h)
    return out
def _shift_halves(h, ox):
    o = {k: (dict(v) if isinstance(v, dict) else v) for k, v in h['opts'].items()}
    for k in ('top', 'bot'):
        if o.get(k): p = o[k]['pos']; o[k]['pos'] = [p[0] + ox, p[1], p[2]]
    h['opts'] = o
# ---------- FX / cards ----------
def hud(tex, Cm, u, v, frac, w, dist=None, roll=0.0):
    P, Lk = Cm['pos'], Cm['look']; fw = [Lk[i] - P[i] for i in range(3)]; n = math.sqrt(sum(c * c for c in fw)); fw = [c / n for c in fw]
    rt = [-fw[2], 0, fw[0]]; rn = math.hypot(rt[0], rt[2]) or 1; rt = [rt[0] / rn, 0, rt[2] / rn]
    up = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]]
    D = dist or min(2.0, 0.72 * n); Hh = 2 * D * math.tan(math.radians(Cm['fov']) / 2); W = Hh * 9 / 16
    pos = [P[i] + fw[i] * D + rt[i] * u * W + up[i] * v * Hh for i in range(3)]
    return {'tex': tex, 'pos': pos, 'yaw': math.degrees(math.atan2(-fw[0], -fw[2])), 'pitch': math.degrees(math.asin(fw[1])), 'roll': roll, 's': max(0.001, frac * W / w)}
def bill(tex, pos, Cm, size, roll=0.0, toward=0.0):
    P, Lk = Cm['pos'], Cm['look']; fw = [Lk[i] - P[i] for i in range(3)]; n = math.sqrt(sum(c * c for c in fw)); fw = [c / n for c in fw]
    p = [pos[i] - fw[i] * toward for i in range(3)]
    return {'tex': tex, 'pos': p, 'yaw': math.degrees(math.atan2(-fw[0], -fw[2])), 'pitch': math.degrees(math.asin(fw[1])), 'roll': roll, 's': max(0.001, size)}
def pop(f, c, ln=9): return back(ramp(f, c, c + 3)) * (1 - smooth(ramp(f, c + ln - 3, c + ln))) if c <= f < c + ln else 0.0
WINDOWS = [(4.5 - 1.0, 1.55, 7.5 - 1.75), (10.0 - 1.4, 1.55, 4.5 - 1.2), (-2.5 - 1.1, 1.55, 10.5 - 1.6), (4.5 - 2.1, 1.55, 7.5), (10.0 - 1.6, 1.55, 4.5 + 1.6), (-2.5 - 2.1, 1.55, 10.5)]
def fx(f, sid, Cm):
    ox = SX['camp']; o = {}; cards = []
    acts = actors(f, sid)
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
    # tree snaps
    o['tbreak'] = [85 * smooth(ramp(f, c, c + 14)) if f >= c else 0.0 for c in (920, 935, 948)]
    # pools
    pools = [[ox + JEFFT[0] - 0.4, 0.0, JEFFT[2] + 0.2, 0.7], [ox + JEFFL[0], 0.0, JEFFL[2], 0.4]] if f < 340 else []
    if f >= 774: pools.append([ox + TOPD[0] + 0.25, 0.0, TOPD[2] + 0.1, 0.35])
    if f >= 1300: pools.append([ox + JLD[0] + 0.3, 0.0, JLD[2] - 0.2, 0.15 + 0.35 * smooth(ramp(f, 1300, 1400))])
    o['pool'] = pools[:3]
    # blood: Siren Head's wrist (dark), Jason's landing
    for c in CHOPS:
        if c <= f < c + 40: o['blood'] = {'pos': [ox + HOLDW[0], HOLDW[1] + 0.3, HOLDW[2]], 't': (f - c) / 30.0, 'seed': c % 7, 'spd': 2.6, 'out': (0.4, -0.3, 0.6)}
    # the red glow from the horns while it sounds / screams
    sa = next((a for a in acts if a['who'] == 'siren'), None)
    if sa:
        so = sa['opts']; hp = head(sa); lvl = 0.0
        if so.get('vib', 0) > 0.5: lvl = 0.6 + 0.4 * math.sin(f * 0.9)
        lvl = max(lvl, so.get('mouth', 0.0))
        if lvl > 0.05:
            fy = math.radians(so.get('yaw', 0)); o['glow'] = {'pos': [hp[0] + 2.2 * math.sin(fy), hp[1] - 0.8, hp[2] + 2.2 * math.cos(fy)], 'e': 110 * lvl}
        if 1568 <= f < 1690:
            fwd = (math.sin(math.radians(so['yaw'])), 0.15, math.cos(math.radians(so['yaw'])))
            o['srings'] = {'pos': [hp[0], hp[1], hp[2]], 'dir': fwd}
    if 1638 <= f < 1720: o['glass'] = {'t': (f - 1638) / 30.0, 'src': [[ox + w[0], w[1], w[2]] for w in WINDOWS]}
    elif f >= 1720: o['glass'] = {'t': 9.0, 'src': [[ox, -5, 0]]}
    if 1730 <= f < 1790: o['zap'] = [ox + NECKW[0], NECKW[1] + 0.6, NECKW[2]]
    if 1898 <= f < 1990: o['splash'] = {'pos': [ox + SPLASH[0], -0.1, SPLASH[2]], 't': (f - 1898) / 30.0, 'w': 1.6}
    if f >= 2042: o['radio'] = 1.0 if (f // 4) % 5 else 0.5
    # cards
    tag('name_jason', 170, 206, 0, -0.3, 0.86, 1.6, roll=3)
    tag('tag_vs', 210, 233, 0.0, 0.3, 0.42, 1.0, roll=-6)
    tag('name_siren', 238, 266, 0, -0.32, 0.86, 1.6, roll=-3)
    tag('tag_time', 270, 316, 0, 0.3, 0.7, 1.5)
    tag('tag_40ft', 612, 658, 0.2, 0.28, 0.42, 1.0, roll=6)
    tag('tag_help', 744, 773, 0, -0.28, 0.9, 1.6, roll=-3)
    tag('winner', 1925, 1972, 0, 0.3, 0.7, 1.0)
    ja = at('jason'); sh = at('siren')
    burst(88, 'fx_stomp', [ox - 10.6, 0.5, -1.0], 1.4, 0.2, 14)
    burst(132, 'fx_stomp', [ox - 9.8, 0.5, -1.6], 1.4, 0.2, 14)
    if sh: burst(440, 'fx_wail', [ox - 8.0, 8.0, -2.0], 2.4, 0.2, 16)
    burst(905, 'fx_wham', ja and [ja[0], ja[1], ja[2]], 1.2, 0.4, 14)
    for c, t_ in ((920, T1), (935, T2), (948, T3)): burst(c, 'fx_snap', [ox + t_[0], 1.4, t_[2]], 0.9, 0.3, 10)
    burst(972, 'fx_thud', [ox + JL[0], 0.5, JL[2]], 0.8, 0.3)
    burst(1046, 'fx_grab', [ox + JG[0], 0.5, JG[2]], 0.9, 0.3)
    if sh: burst(1185, 'fx_static', [sh[0], sh[1] + 0.6, sh[2]], 2.0, 0.6, 14)
    for c in CHOPS: burst(c, 'fx_hack', [ox + HOLDW[0], HOLDW[1] - 1.6, HOLDW[2]], 0.9, 0.5, 10)
    burst(1461, 'fx_land', [ox + JLD[0], 0.6, JLD[2]], 1.4, 0.4, 14)
    if sh: burst(1570, 'fx_eee', [sh[0], sh[1] + 1.0, sh[2]], 3.0, 0.6, 18)
    burst(1640, 'fx_smash', [ox + 4.5, 2.2, 5.6], 1.4, 0.3, 14)
    burst(1730, 'fx_zap', [ox + NECKW[0], NECKW[1] + 0.6, NECKW[2]], 1.2, 0.5, 12)
    burst(1900, 'fx_splash', [ox + SPLASH[0], 2.5, SPLASH[2]], 4.0, 0.3, 18)
    if cards: o['cards'] = cards
    return o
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
