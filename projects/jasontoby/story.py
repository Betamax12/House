"""Jason vs the Rake (part 5): shot timeline -> data/frames.json for the Blender 3D driver.
Timed to work/voice_tight.wav (86.89 s; word times in work/words_aligned.json) -> 2606 frames @ 30 fps. World coords: three.js Y-up metres.
Set 'boat' (x 840): the Crystal Lake boathouse + dock (opening shot only). Set 'shack' (x 1080): Jason's one-room shack in a forest clearing
(interior x -3.4..3.4, z -2.9..2.9, ceiling 3.0; cross beam at z 0, bottom y 2.55; bed back-west, table + lantern east; door x 0.6..1.6 in the z +2.95 wall).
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

SX = {'boat': 840, 'shack': 1080}
RKS = 1.13            # the Rake rig scale (RAKE_SC)
# id, first, last, set, dissolve frames into the next shot, inside?
SHOTS = [
    ('s01', 0, 103, 'boat', 6, 0), ('s02', 104, 160, 'shack', 6, 0), ('s03', 161, 212, 'shack', 6, 0), ('s04', 213, 261, 'shack', 6, 1), ('s05', 262, 321, 'shack', 6, 1),
    ('s06', 322, 377, 'shack', 6, 0), ('s07', 378, 428, 'shack', 6, 1), ('s08', 429, 532, 'shack', 6, 1), ('s09', 533, 588, 'shack', 6, 1), ('s10', 589, 627, 'shack', 6, 1),
    ('s11', 628, 692, 'shack', 6, 1), ('s12', 693, 769, 'shack', 6, 1), ('s13', 770, 850, 'shack', 6, 1), ('s14', 851, 923, 'shack', 6, 1), ('s15', 924, 969, 'shack', 6, 1),
    ('s16', 970, 1001, 'shack', 6, 1), ('s17', 1002, 1037, 'shack', 6, 1), ('s18', 1038, 1118, 'shack', 6, 1), ('s19', 1119, 1227, 'shack', 6, 1), ('s20', 1228, 1363, 'shack', 6, 1),
    ('s21', 1364, 1449, 'shack', 6, 1), ('s22', 1450, 1487, 'shack', 6, 1), ('s23', 1488, 1545, 'shack', 6, 1), ('s24', 1546, 1603, 'shack', 6, 1), ('s25', 1604, 1689, 'shack', 6, 1),
    ('s26', 1690, 1790, 'shack', 6, 1), ('s27', 1791, 1854, 'shack', 6, 1), ('s28', 1855, 1973, 'shack', 6, 1), ('s29', 1974, 2021, 'shack', 6, 1), ('s30', 2022, 2082, 'shack', 6, 1),
    ('s31', 2083, 2152, 'shack', 6, 0), ('s32', 2153, 2214, 'shack', 6, 0), ('s33', 2215, 2280, 'shack', 6, 0), ('s34', 2281, 2430, 'shack', 6, 0), ('s35', 2431, 2498, 'shack', 6, 0),
    ('s36', 2499, 2569, 'shack', 6, 1), ('s37', 2570, 2605, 'shack', 0, 0)]
TOTAL = 2606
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
def add(a, b, k=1.0): return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)
# ---- marks (shack-local) ----
JC = (0.3, 0.0, 0.9)                         # Jason stands in the dark, facing the front window
RB = (-2.65, 0.55, -1.15)                    # the Rake crouched on the foot of the bed
YB = yaw_to(RB, JC)
YJB = yaw_to(JC, RB)
YSIT = 75.0; _pb = (-2.42, 0.0, -1.55); RSIT = add(_pb, fwd(YSIT), 0.136)   # middle of the long side, clear of the corner posts   # sitting on the corner of the bed (pelvis on the mattress, feet on the floor)                         # Jason facing the bed
RWALL = (-2.98, 0.85, 1.05)                  # hanging on the west wall
CEILR = (-0.2, 3.0, -1.0)                    # upside down on the ceiling
RBEH = add(JC, fwd(YJB), -0.6)               # right behind him
JB = (-0.3, 0.0, 0.75)                        # under the beam, facing -z
GRIP = (-0.54, 1.85, 0.16)                     # the machete grip when the blade is stuck in the beam bottom
GDIR = (0.0, 1.0, -0.17)
RHANG = (-0.55, 2.55, -0.35)                   # hanging from the beam like a bat
RDROP = (-1.1, 0.0, -0.45)
JL = (0.3, 0.0, 0.6)                         # blind, listening (facing +z)
RL = (JL[0] - 0.8, 0.0, JL[2] + 0.15); RR = (JL[0] + 0.8, 0.0, JL[2] + 0.15); RF = (JL[0], 0.0, JL[2] + 0.62)
RPIN = (0.75, 0.15, 1.15)                    # pinned to the floor (prone, head toward the back wall)
YPIN = 180.0
JT = (2.05, 0.0, -0.8)                       # by the table, kicking the lantern
DOORP = (1.1, 0.0, 2.55); OUTP = (1.05, 0.0, 4.2)
TORCH = (-5.5, 1.4, 15.0)
LAKE = (2.6, -0.6, 6.2)
def rake_hand_w(pos, yaw, loc): return to_world(pos, yaw, loc, RKS)
def pin_pts():
    """Where the machete goes through the pinned Rake: its upper back, blade straight down into the floor."""
    back = to_world(RPIN, YPIN, (0.0, 0.0, 1.32 * RKS), 1.0); back = (back[0], 0.3, back[2])
    return (back[0], 0.3 + 0.76, back[2]), (0.0, -1.0, 0.02)
CAM = {
  's01': [K(0, LAKE, 60, 22, 5.0, 46, 0, 'easeout'), K(50, (0.3, 0.1, 8.5), 30, 26, 4.2, 46), K(103, (0.3, 0.2, 12.5), 10, 18, 4.6, 48)],
  's02': [K(104, (0.9, 0.3, 11.0), 170, 8, 3.0, 50, 0, 'easeout'), K(130, (0.9, 0.4, 7.5), 175, 10, 3.4, 50), K(160, (0.9, 0.8, 4.5), 178, 12, 4.6, 50)],
  's03': [K(161, (0.9, 1.3, 3.2), 25, 8, 6.5, 48, 0, 'easeout'), K(190, (0.6, 1.4, 3.1), 8, 6, 5.2, 48), K(212, (-1.8, 1.4, 3.0), -8, 4, 3.2, 46)],
  's04': [K(213, 'jason', 30, -12, 2.6, 46, 0, 'easeout'), K(240, 'jason', 15, -8, 2.2, 44), K(261, 'jason', 0, -6, 1.9, 42)],
  's05': [K(262, 'rake', 130, 10, 2.6, 48, 0, 'easeout'), K(290, 'rake', 20, 2, 2.0, 44), K(321, 'rake', 8, 0, 1.5, 42)],
  's06': [K(322, (0.0, 1.5, 0.0), 30, 14, 12.0, 50, 0, 'easeout'), K(350, (0.0, 1.5, 0.0), 20, 12, 10.5, 50), K(377, (0.0, 1.4, 1.0), 12, 10, 8.5, 48)],
  's07': [K(378, 'jason', -20, 2, 1.8, 42, 0, 'easeout'), K(405, 'jason', -5, 0, 1.6, 40), K(428, 'jason', 8, -2, 1.5, 40)],
  's08': [K(429, 'jason', 20, 2, 1.6, 42, 0, 'easeout'), K(470, ['jason', 'rake'], 60, 6, 3.2, 48), K(500, 'rake', 70, 4, 2.4, 46), K(532, 'rake', 60, 2, 1.8, 44)],
  's09': [K(533, ('rake', 0.9), 45, -8, 2.2, 46, 0, 'easeout'), K(559, ('rake', 1.5), 55, -4, 1.9, 44), K(588, 'rake', 62, -2, 1.3, 40)],
  's10': [K(589, 'rake', 48, 0, 0.95, 38, 0, 'easeout'), K(610, 'rake', 40, 0, 0.75, 36), K(627, 'rake', 34, 0, 0.62, 34)],
  's11': [K(628, ('rakeR', 0.1), 18, 8, 1.5, 42, 0, 'easeout'), K(660, ['rake', ('rakeR', 0.1)], 5, 4, 1.6, 42), K(692, ['rake', ('rakeR', 0.0)], -8, 2, 1.5, 42)],
  's12': [K(693, 'rake', 20, 4, 1.4, 42, 0, 'easeout'), K(730, 'rake', 35, 2, 1.25, 40), K(769, 'rake', 50, 0, 1.15, 40)],
  's13': [K(770, ['jason', 'rake'], 95, 6, 3.4, 48, 0, 'easeout'), K(811, 'rake', 75, 2, 1.3, 40), K(850, ['jason', 'rake'], 60, 4, 3.0, 46)],
  's14': [K(851, ['jason', 'rake'], 20, 8, 3.2, 48, 0, 'easeout'), K(880, 'jason', 40, 6, 2.6, 46), K(923, ['jason', (RB[0], 0.9, RB[2])], 60, 10, 3.2, 48)],
  's15': [K(924, 'rake', 32, -8, 1.9, 46, 0, 'easeout'), K(950, 'rake', 22, -10, 1.7, 44), K(969, 'rake', 14, -12, 1.6, 44)],
  's16': [K(970, ['jason', 'rake'], 200, -22, 2.8, 50, 0, 'easeout'), K(1001, ['jason', 'rake'], 222, -28, 2.5, 48)],
  's17': [K(1002, ['jason', 'rake'], YJB + 30, 4, 2.6, 46, 0, 'easeout'), K(1037, ['jason', 'rake'], YJB + 5, 2, 2.1, 44)],
  's18': [K(1038, ['jason', 'rake'], YJB + 250, 6, 3.0, 48, 0, 'easeout'), K(1075, ['jason', 'rake'], YJB + 235, 4, 2.4, 46), K(1118, 'jason', YJB + 215, 2, 2.4, 44)],
  's19': [K(1119, 'jason', 230, 4, 2.6, 46, 0, 'easeout'), K(1160, ['jason', 'rake'], 290, -14, 3.0, 52), K(1200, (GRIP[0], 2.3, GRIP[2]), 300, -10, 1.8, 46), K(1227, ['jason', (GRIP[0], 2.5, GRIP[2])], 230, -8, 2.4, 46)],
  's20': [K(1228, ['jason', 'rake'], 80, 14, 3.0, 48, 0, 'easeout'), K(1265, ['jason', 'rake'], 92, 10, 2.4, 46), K(1300, ['jason', 'rake'], 100, 6, 2.1, 44), K(1338, ['jason', 'rake'], 112, 6, 2.0, 44), K(1363, 'jason', 150, 6, 1.9, 42)],
  's21': [K(1364, 'jason', 158, 0, 1.6, 40, 0, 'easeout'), K(1390, 'jason', 150, -2, 1.45, 40), K(1408, 'jason', 140, 2, 2.0, 44), K(1449, 'jason', 130, 4, 2.4, 46)],
  's22': [K(1450, 'jason', 20, 4, 2.0, 44, 0, 'easeout'), K(1487, 'jason', -10, 2, 1.8, 42)],
  's23': [K(1488, ['jason', 'rake'], -30, 6, 2.6, 46, 0, 'easeout'), K(1519, ['jason', 'rake'], -15, 4, 2.4, 46), K(1545, 'jason', -40, 2, 1.6, 42)],
  's24': [K(1546, ['jason', 'rake'], 30, 6, 2.6, 46, 0, 'easeout'), K(1575, ['jason', 'rake'], 15, 4, 2.4, 46), K(1603, 'jason', 40, 2, 1.6, 42)],
  's25': [K(1604, ['jason', 'rake'], 90, 4, 2.8, 46, 0, 'easeout'), K(1648, ['jason', 'rake'], 80, 2, 2.2, 44), K(1689, ['jason', 'rake'], 70, 0, 1.8, 42)],
  's26': [K(1690, ['jason', 'rake'], 100, 6, 2.6, 46, 0, 'easeout'), K(1725, ('rakeR', 0.0), 120, 8, 1.7, 42), K(1766, ['rake', ('rakeR', 0.0)], 140, 6, 1.7, 42), K(1790, ['jason', 'rake'], 60, 4, 2.6, 46)],
  's27': [K(1791, ['rake', ('rakeR', 0.0)], 40, 10, 1.7, 42, 0, 'easeout'), K(1822, ('rakeR', 0.0), 65, 8, 1.4, 40), K(1854, ['jason', 'rake'], 90, 6, 2.6, 46)],
  's28': [K(1855, ['jason', (GRIP[0], 2.35, GRIP[2])], 220, 0, 2.6, 46, 0, 'easeout'), K(1890, 'jason', 240, -6, 2.3, 46), K(1917, ['jason', 'rake'], 120, 26, 2.8, 48), K(1973, ['jason', 'rake'], 100, 30, 2.7, 48)],
  's29': [K(1974, 'rake', 205, 26, 2.1, 46, 0, 'easeout'), K(2000, 'rake', 185, 20, 1.9, 44), K(2021, 'rake', 168, 22, 2.0, 44)],
  's30': [K(2022, 'jason', 300, 6, 2.6, 46, 0, 'easeout'), K(2045, ['jason', (2.6, 0.9, -1.6)], 270, 8, 2.4, 46), K(2062, (2.2, 0.3, -1.1), 250, 24, 1.8, 46), K(2082, ['jason', (2.2, 0.4, -1.1)], 230, 10, 2.6, 48)],
  's31': [K(2083, (1.1, 1.4, 2.4), 20, 6, 5.0, 48, 0, 'easeout'), K(2115, 'jason', 10, 4, 3.6, 46), K(2152, 'jason', 0, 6, 3.2, 46)],
  's32': [K(2153, 'jason', 10, -10, 2.8, 46, 0, 'easeout'), K(2185, 'jason', 0, -12, 2.4, 44), K(2214, 'jason', -10, -10, 2.2, 44)],
  's33': [K(2215, 'jason', 20, 0, 1.7, 40, 0, 'easeout'), K(2240, 'jason', 8, 0, 1.45, 40), K(2280, 'jason', -6, 0, 1.5, 40)],
  's34': [K(2281, 'jason', 25, 6, 3.6, 48, 0, 'easeout'), K(2335, 'jason', 0, 4, 3.0, 46), K(2385, 'jason', -25, 2, 2.4, 44), K(2430, 'jason', -38, 0, 1.9, 42)],
  's35': [K(2431, (0.0, 2.0, 0.0), 28, 12, 15.5, 50, 0, 'easeout'), K(2470, (0.0, 2.0, 0.0), 16, 14, 14.0, 50), K(2498, (0.0, 1.9, 0.5), 6, 12, 12.5, 48)],
  's36': [K(2499, 'rake', 212, 28, 2.2, 46, 0, 'easeout'), K(2535, 'rake', 192, 22, 1.9, 44), K(2569, 'rake', 172, 20, 1.8, 44)],
  's37': [K(2570, (0.5, 2.0, 4.0), 20, 18, 12.0, 52, 0, 'easeout'), K(2605, (0.5, 2.5, 4.0), 10, 28, 17.0, 54)],
}
OBST_OUT = {'shack': [BX(0.0, 0.0, 7.0, 6.0, 4.6, 0.3)], 'boat': [BX(0.0, 0.0, 7.4, 6.2, 5.6, 0.3)]}
BOUND_OUT = (-40.0, 40.0, -40.0, 40.0, 30.0); BOUND_IN = {'shack': (-3.15, 3.15, -2.65, 2.65, 2.35)}
def head(a):
    o = a['opts']
    if a['who'] == 'jason':
        d = _rot((0, 1.85 - 0.18 * o.get('crouch', 0) - 0.44 * o.get('kneel', 0), 0.05), o.get('pitch', 0), o.get('yaw', 0))
        return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    if a['who'] == 'rake':
        hu = o.get('hunch', 0.3); st = min(1.0, o.get('sit', 0)); py = lerp(1.02 - 0.18 * o.get('crouch', 0), 0.56, st)
        hy = py + 0.86 * math.cos(hu); hz = 0.86 * math.sin(hu) - 0.12 * st
        d = _rot((0, RKS * hy, RKS * hz), o.get('pitch', 0), o.get('yaw', 0))
        if 60 < abs(o.get('pitch', 0)) < 120: return (a['x'] + d[0], a['y'] + 0.3, a['z'] + d[2])
        return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    return (a['x'], a['y'] + 1.5, a['z'])
def target(t, acts, ox, want_pts=None):
    if isinstance(t, (str, tuple)) and (isinstance(t, str) or isinstance(t[0], str)): t = [t]
    if isinstance(t, list):
        ps = []
        for w in t:
            if isinstance(w, tuple) and isinstance(w[0], str):
                nm, hy = w
                if nm == 'rakeR':
                    a = next((a for a in acts if a['who'] == 'rake'), None)
                    if a is not None:
                        hs = a['opts'].get('hands')
                        p = rake_hand_w((a['x'], a['y'], a['z']), a['opts'].get('yaw', 0), hs[1]) if hs and not a['opts'].get('pitch') else head(a)
                        ps.append((p[0], p[1] + hy, p[2]))
                    continue
                a = next((a for a in acts if a['who'] == nm), None)
                if a is not None: hp = head(a); ps.append((hp[0], a['y'] + hy, hp[2]))
                continue
            if not isinstance(w, str): ps.append((w[0] + ox, w[1], w[2])); continue
            hy = None
            if '@' in w: w, hy = w.split('@'); hy = float(hy)
            a = next((a for a in acts if a['who'] == w), None)
            if a is not None:
                hp = head(a); ps.append((hp[0], hy if hy is not None else hp[1], hp[2]))
        if not ps: ps = [(ox, 1.2, 0)]
        if want_pts is not None: want_pts.extend(ps)
        return [sum(p[i] for p in ps) / len(ps) for i in range(3)]
    return [t[0] + ox, t[1], t[2]]
def campos(k, T):
    az, el = math.radians(k[2]), math.radians(k[3])
    return [T[0] + k[4] * math.sin(az) * math.cos(el), T[1] + k[4] * math.sin(el), T[2] + k[4] * math.cos(az) * math.cos(el)]
STABS = [1281, 1294, 1309, 1323, 1338]
SNAPS = [1766, 1791, 1822]
HITS = [(866, 0.03, 8), (1069, 0.06, 12), (1181, 0.07, 12), (1253, 0.05, 10)] + [(c, 0.04, 8) for c in STABS] + [(1380, 0.06, 12)] + [(c, 0.05, 8) for c in SNAPS] + \
       [(1889, 0.04, 8), (1930, 0.08, 14), (2045, 0.04, 8), (2062, 0.06, 14), (2240, 0.03, 8)]

def shake(f):
    a = 0.0
    for c, amp, ln in HITS:
        if c <= f < c + ln: a = max(a, amp * (1 - (f - c) / ln))
    return a
def cam_at(f, sid):
    ks = CAM[sid]; S_ = SID[sid]; st = S_[3]; ox = SX[st]; acts = actors(f, sid); inside = S_[5]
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

# ---- Jason ----
def jason(f):
    o = {'mask': 1, 'arms': 'hang', 'hunch': 0.14, 'blood': 0.6, 'mach_drip': 1}
    if f >= 1072: o['back'] = 1; o['blood'] = 0.8
    if f >= STABS[0]: o['eyes'] = 1
    if f >= 1366: o['maskt'] = 'half'
    if f < 213: return None
    if f < 851:      # standing in the dark, facing the window; never sleeps; the whisper turns his head
        o.update(yaw=snapy(f, [(213, 0), (811, 0), (830, -40)], 6), head_tilt=snapv(f, [(213, 6), (262, 0), (378, -4), (429, 2), (533, 0)], 6),
                 head_turn=snapv(f, [(213, 0), (300, 8), (378, -6), (470, 0), (811, 0), (822, -45)], 6), hunch=0.18, breathe=0.6)
        return JC, o
    if f < 1002:     # whirls round and slashes at the bed: nothing there; looks at the wall, the ceiling
        y = snapy(f, [(851, -40), (858, YJB)], 4)
        o.update(yaw=y, arms='swing' if f < 900 else 'raise', swing=V(f, [(851, -0.1), (860, -0.1), (868, 1.15), (900, 1.15)]),
                 head_turn=snapv(f, [(851, 0), (924, -40), (950, -55), (970, 0)], 5), head_tilt=snapv(f, [(851, 4), (924, -6), (970, -50), (990, -45)], 5), crouch=0.12)
        return JC, o
    if f < 1119:     # it's behind him; four claws down his back; he arches
        o.update(yaw=YJB, arms='raise', head_tilt=snapv(f, [(1002, -40), (1020, 0), (1069, -10), (1075, -32), (1095, 10)], 4),
                 hunch=snapv(f, [(1002, 0.14), (1069, -0.15), (1095, 0.3)], 4), head_turn=snapv(f, [(1002, 0), (1095, 25)], 5), lean=snapv(f, [(1069, 0.0), (1072, -0.12), (1095, 0.0)], 4))
        return JC, o
    if f < 1228:     # turns, steps under the beam, chops up at it hanging there; the blade bites into the beam; he tugs
        p = path(f, [(1119, JC), (1150, JB)]); hd = heading(f, [(1119, JC), (1150, JB)])
        y = snapy(f, [(1119, YJB), (1126, hd if hd is not None else 180), (1150, 180)], 5)
        o.update(yaw=y, walk=1 if 1121 < f < 1149 else 0, arms='raise' if f < 1172 else 'hands', head_tilt=snapv(f, [(1119, 0), (1150, -40), (1181, -30)], 4))
        if f >= 1172:
            tug = 0.05 * math.sin((f - 1200) * 0.9) if f >= 1200 else 0.0
            o['hands'] = ((-0.42, 1.05, 0.3), to_local(JB, 180, (GRIP[0], GRIP[1] - tug, GRIP[2]))); o['nomach'] = 1 if f >= 1180 else 0
            o['hunch'] = 0.2 + (0.08 * math.sin((f - 1200) * 0.9) if f >= 1200 else 0)
        return p, o
    if f < 1450:     # it lands on his chest, stabs at the eye holes; he staggers back; the mask cracks; blind
        p = path(f, [(1253, JB), (1300, (-0.35, 0.0, 1.0)), (1363, (-0.4, 0.0, 1.15)), (1420, JL)])
        y = snapy(f, [(1228, 180), (1253, 175), (1300, 185), (1363, 180), (1450, 0)], 5)
        stag = 1 if (1265 < f < 1299 or 1330 < f < 1362 or 1409 < f < 1419) else 0
        o.update(yaw=y, walk=stag, nomach=1, arms='hands', head_tilt=snapv(f, [(1228, -20), (1253, -6), (1281, -18), (1309, -10), (1338, -22), (1364, -8), (1380, -30), (1408, 14)], 3),
                 head_turn=snapv(f, [(1228, 0), (1281, 14), (1294, -14), (1309, 16), (1323, -12), (1338, 10), (1364, 0), (1420, 18), (1435, -18)], 3),
                 hands=(((-0.32, 1.35, 0.42), (0.32, 1.3, 0.4)) if f < 1366 else ((-0.12, 1.85, 0.32), (0.45, 0.75, 0.15))), hunch=snapv(f, [(1228, 0.14), (1253, -0.05), (1366, 0.3), (1420, 0.2)], 4))
        return p, o
    if f < 1690:     # listens: head snaps left at the whisper, right at the whisper, then still
        o.update(yaw=0, nomach=1, arms='hands', hands=((-0.42, 1.0, 0.25), (0.42, 1.0, 0.25)), head_tilt=snapv(f, [(1450, 10), (1488, 4), (1604, -2), (1648, 6)], 5),
                 head_turn=snapv(f, [(1450, 0), (1460, 12), (1519, -55), (1560, -20), (1575, 55), (1611, 0)], 3), hunch=0.22, crouch=snapv(f, [(1450, 0.05), (1604, 0.15)], 6))
        return JL, o
    if f < 1855:     # grabs the hand; snaps every finger back, one by one
        rk = rake(f)
        hw = rake_hand_w(rk[0], rk[1]['yaw'], rk[1]['hands'][1])
        o.update(yaw=0, nomach=1, arms='hands', hands=(to_local(JL, 0, hw), (0.42, 1.05, 0.3)), head_tilt=snapv(f, [(1690, 4), (1725, 12), (1766, 20)], 4),
                 head_turn=snapv(f, [(1690, 0), (1725, -10)], 5), hunch=snapv(f, [(1690, 0.22), (1700, 0.32)], 4), sqz=1)
        return JL, o
    if f < 1974:     # rips the machete out of the beam; stabs down and pins it to the floor
        if f < 1889:
            p = path(f, [(1855, JL), (1872, JB)]); hd = heading(f, [(1855, JL), (1872, JB)])
            o.update(yaw=snapy(f, [(1855, 0), (1858, hd if hd is not None else 180), (1872, 180)], 4), walk=1 if 1856 < f < 1871 else 0, nomach=1, arms='hands',
                     hands=((-0.42, 1.0, 0.28), to_local(JB, 180, (GRIP[0], GRIP[1] - (0.12 * smooth(ramp(f, 1874, 1886))), GRIP[2])) if f >= 1866 else (0.42, 1.2, 0.3)),
                     head_tilt=snapv(f, [(1855, 0), (1872, -25)], 4), hunch=snapv(f, [(1855, 0.2), (1880, 0.4)], 4))
            return p, o
        jp = add(add(RPIN, fwd(YPIN), 0.9), fwd(YPIN + 90), -0.6); jp = (jp[0], 0.0, jp[2])
        p = path(f, [(1889, JB), (1912, jp)]); hd = heading(f, [(1889, JB), (1912, jp)])
        y = snapy(f, [(1889, 180), (1892, hd if hd is not None else 0), (1912, yaw_to(jp, add(RPIN, fwd(YPIN), 1.4)))], 4)
        o.update(yaw=y, walk=1 if 1891 < f < 1911 else 0, arms='chop' if f < 1934 else 'hands', swing=chopv(f, [1930], 14, 6),
                 hands=((-0.35, 0.95, 0.45),) if f < 1934 else ((-0.35, 0.95, 0.45), to_local(jp, y, pin_pts()[0])), nomach=1 if f >= 1930 else 0,
                 hunch=snapv(f, [(1889, 0.2), (1917, 0.4), (1930, 0.9)], 4), crouch=snapv(f, [(1889, 0.0), (1930, 0.3)], 4), head_tilt=snapv(f, [(1889, 0), (1917, 30)], 4))
        if f >= 1950: o.update(arms='hang', hunch=snapv(f, [(1950, 0.9), (1962, 0.3)], 4), crouch=snapv(f, [(1950, 0.3), (1962, 0.0)], 4))
        return p, o
    if f < 2083:     # stands over it; walks to the table; kicks the lantern over
        jp = add(add(RPIN, fwd(YPIN), 0.9), fwd(YPIN + 90), -0.6); jp = (jp[0], 0.0, jp[2])
        if f < 2022: o.update(yaw=yaw_to(jp, RPIN) + 40, nomach=1, head_tilt=22, hunch=0.3); return jp, o
        p = path(f, [(2022, jp), (2040, JT)]); hd = heading(f, [(2022, jp), (2040, JT)])
        ty = yaw_to(JT, (2.6, 0, -1.6))
        o.update(yaw=hd if (hd is not None and f < 2040) else ty, walk=1 if 2023 < f < 2039 else 0, nomach=1, kick=V(f, [(2040, 0.0), (2046, 1.0), (2054, 0.0)]) if 2040 <= f <= 2054 else 0.0,
                 head_tilt=snapv(f, [(2022, 10), (2040, 16), (2062, 26)], 4))
        return p, o
    if f < 2431:     # walks out of the burning shack, down the path; the mask splits; a flashlight in the woods; he turns to it
        pts = [(2083, JT), (2108, DOORP), (2132, OUTP), (2214, (0.95, 0.0, 7.2)), (2300, (0.9, 0.0, 9.2)), (2330, (0.88, 0.0, 9.6))]
        p = path(f, pts, lin); hd = heading(f, pts)
        y = hd if (hd is not None and f < 2330) else 0
        if f >= 2370: y = snapy(f, [(2370, 0), (2385, yaw_to((0.88, 0, 9.6), TORCH) * 0.6)], 8)
        o.update(yaw=y, walk=1 if f < 2328 else 0, nomach=1, head_tilt=snapv(f, [(2083, 6), (2215, 10), (2280, 2), (2385, -4)], 6),
                 head_turn=snapv(f, [(2083, 0), (2385, 0), (2400, yaw_to((0.88, 0, 9.6), TORCH) * 0.4)], 6), blood=0.9)
        return p, o
    if f >= 2570: o.update(yaw=yaw_to((0.88, 0, 9.6), TORCH) * 0.6, nomach=1, blood=0.9); return (0.88, 0.0, 9.6), o
    return None
# ---- the Rake ----
def _arc(f, f0, f1, p0, p1, h, ease=None):
    """Leap from p0 to p1 between f0 and f1 with an arc of height h."""
    u = clamp((f - f0) / float(f1 - f0)); e = (ease or smooth)(u)
    return (lerp(p0[0], p1[0], e), lerp(p0[1], p1[1], e) + h * math.sin(math.pi * u), lerp(p0[2], p1[2], e))
def _chest_cap(o):
    hu = o.get('hunch', 0.3) + o.get('lean', 0); P = (0.0, 1.02 - 0.18 * o.get('crouch', 0), 0.0); sp = (0.0, math.cos(hu), math.sin(hu))
    return add(P, sp, 0.16), add(P, sp, 0.7)
def keep_hands_out(o, r=0.24):
    """Push the Rake's hand targets out of its own torso (a capsule along the spine), so arms never pass through the body."""
    if not o.get('hands'): return o
    a, b = _chest_cap(o); ab = [b[k] - a[k] for k in range(3)]; L2 = sum(c * c for c in ab)
    out = []
    for i, h in enumerate(o['hands']):
        t_ = clamp(sum((h[k] - a[k]) * ab[k] for k in range(3)) / L2); c = [a[k] + ab[k] * t_ for k in range(3)]
        d = [h[k] - c[k] for k in range(3)]; n = math.sqrt(sum(x * x for x in d))
        if n < r:
            if n < 1e-3: d = [(-1 if i == 0 else 1) * 0.5, 0.0, 0.85]; n = math.sqrt(sum(x * x for x in d))
            h = tuple(c[k] + d[k] / n * r for k in range(3))
        out.append(tuple(h))
    o['hands'] = tuple(out); return o
SEP = {int(k): v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'sep.json'))).items()} if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'sep.json')) else {}
def rake(f):
    r = _rake(f)
    if r:
        keep_hands_out(r[1])
        if f in SEP and f < 1930:     # measured body-vs-body overlap (work/probe): ease the Rake clear of Jason
            p = r[0]; r = ((p[0] + SEP[f][0], p[1], p[2] + SEP[f][1]),) + tuple(r[1:])
    return r
CORNER = (-1.9, 0.0, -1.7)
RBACK = (JL[0], 0.0, JL[2] - 0.75)
def _rake(f):
    o = {'hunch': 0.75, 'crouch': 0.55, 'hands': ((-0.1, 1.3, 0.4), (0.12, 1.25, 0.42)), 'head_tilt': 18, 'yaw': YB, 'mouth': 0, 'curl': 0.4}
    if f < 104: return None
    if f < 213:      # the opening: something hunched drags the pelt up the trail to the shack door
        u = smooth(ramp(f, 104, 212)); p = (lerp(0.95, 1.05, u), 0.0, lerp(11.5, 3.6, u))
        o.update(yaw=180 + 6 * math.sin(f * 0.21), walk=1, hunch=0.85, crouch=0.35, head_tilt=8, head_turn=snapv(f, [(104, 0), (150, -25), (175, 15), (200, 0)], 5),
                 hands=((-0.35, 0.75, 0.3), (0.32, 0.5, -0.3)), pelt=3, curl=0.6)
        return p, o
    if f < 262: return None
    if f < 862:      # crouched on the foot of the bed, the pelt in its teeth; the hand; chewing; whispers
        chew = 693 <= f < 790
        o.update(head_tilt=snapv(f, [(262, 22), (533, 10), (559, -6), (589, -2), (628, 14), (693, 26), (790, 4), (800, -4)], 5),
                 head_turn=snapv(f, [(262, -20), (533, 0), (790, -10), (800, 12), (811, 22)], 6),
                 mouth=(1 if (chew and (f // 6) % 2 == 0) or (811 <= f < 840) else 0), pelt=(1 if f < 628 else 2) if f < 790 else 0,
                 hands=((-0.24, 1.05, 0.82), (0.24, 1.02, 0.84)) if f >= 628 else ((-0.36, 1.0, 0.55), (0.36, 1.42, 0.66)), curl=0.75)
        if 628 <= f < 693:   # lets go with one hand and holds it up to the light, fingers flexing (the pelt still hangs from its teeth)
            o['hands'] = ((-0.24, 1.05, 0.82), (0.36, 1.6, 0.58)); o['curl'] = 0.3 + 0.5 * abs(math.sin((f - 628) * 0.12))
        if chew: o['head_tilt'] += 7 * math.sin(f * 1.05); o['hands'] = ((-0.24, 1.08 + 0.05 * math.sin(f * 1.05), 0.84), (0.24, 1.06 + 0.05 * math.sin(f * 1.05), 0.86))
        if f >= 790: o['hands'] = ((-0.38, 0.95, 0.5), (0.4, 0.92, 0.52)); o['curl'] = 0.5
        o['sit'] = 1.0; o['crouch'] = 0.0; o['yaw'] = YSIT
        o['hands'] = tuple((h[0], h[1] - 0.42, h[2]) for h in o['hands'])   # seated: everything the hands do happens 0.42 lower
        return RSIT, o
    if f < 924:      # as he swings, it springs off the bed and up onto the west wall (a long low leap), then clings there
        if f < 880:
            u = ramp(f, 862, 880)
            o.update(yaw=ylerp(YB, -90, smooth(u)), hunch=lerp(0.75, 0.35, u), crouch=lerp(0.55, 0.2, u), hands=((-0.4, 1.6, 0.6), (0.4, 1.65, 0.6)), mouth=1, curl=0.8)
            return _arc(f, 862, 880, (RSIT[0], 0.0, RSIT[2]), RWALL, 0.45), o
        o.update(yaw=-90, hunch=0.25, crouch=0.45, hands=((-0.35, 1.95, 0.32), (0.38, 2.05, 0.3)), head_turn=snapv(f, [(880, 40), (905, 90)], 6), head_tilt=-10, mouth=0)
        return RWALL, o
    if f < 956:      # on the west wall, head twisted back over its shoulder
        o.update(yaw=-90, hunch=0.25, crouch=0.45, hands=((-0.35, 1.95 + 0.08 * math.sin(f * 0.4), 0.32), (0.38, 2.05 - 0.08 * math.sin(f * 0.4), 0.3)),
                 head_turn=snapv(f, [(924, 120), (940, 160)], 4), head_tilt=-10, mouth=1 if f >= 948 else 0)
        return RWALL, o
    if f < 978:      # climbs up the wall and rolls over onto the ceiling
        u = ramp(f, 956, 978); p = path(f, [(956, RWALL), (964, (-2.98, 2.3, 0.5)), (978, CEILR)], smooth)
        o.update(yaw=ylerp(-90, YB, smooth(ramp(f, 964, 978))), pitch=180 * smooth(ramp(f, 962, 978)), hunch=lerp(0.25, 1.1, u), crouch=lerp(0.45, 0.75, u),
                 hands=((-0.35, 2.1 - 2.0 * smooth(ramp(f, 962, 978)), 0.35 + 0.27 * u), (0.38, 2.2 - 2.1 * smooth(ramp(f, 962, 978)), 0.32 + 0.3 * u)),
                 head_turn=lerp(160, 170, u), head_tilt=lerp(-10, -80, u), mouth=1)
        return p, o
    if f < 992:      # upside down on the ceiling
        o.update(yaw=YB, pitch=180, hunch=1.1, crouch=0.75, hands=((-0.35, 0.05, 0.62), (0.38, 0.05, 0.66)), head_tilt=snapv(f, [(978, -80), (985, -100)], 4), head_turn=170)
        return CEILR, o
    if f < 1006:     # lets go and drops behind him, flipping over in the air, landing in a crouch
        u = ramp(f, 992, 1006)
        o.update(yaw=ylerp(YB, YJB, smooth(u)), pitch=180 * (1 - smooth(ramp(f, 992, 1003))), hunch=lerp(1.1, 0.9, u), crouch=lerp(0.75, 0.7, u),
                 hands=((-0.45, lerp(0.05, 1.3, u), 0.6), (0.45, lerp(0.05, 1.3, u), 0.6)), head_tilt=lerp(-100, 10, smooth(u)), head_turn=lerp(170, 10, smooth(u)), mouth=1)
        return (lerp(CEILR[0], RBEH[0], smooth(u)), lerp(CEILR[1], 0.0, easein(u)), lerp(CEILR[2], RBEH[2], smooth(u))), o
    if f < 1119:     # rises up behind him; claws down his back
        rise = snapv(f, [(1006, 0.7), (1015, 0.15)], 5)
        hr = path(f, [(1050, (0.35, 1.1, 0.45)), (1062, (0.38, 2.05, 0.35)), (1069, (0.3, 2.0, 0.55)), (1078, (0.05, 0.95, 0.6)), (1095, (0.28, 0.95, 0.45))], smooth)
        o.update(yaw=YJB, hunch=snapv(f, [(1006, 0.9), (1015, 0.35)], 5), crouch=rise, hands=((-0.38, 1.05, 0.5), hr), head_tilt=snapv(f, [(1006, 10), (1015, -10), (1069, 6)], 4),
                 head_turn=10, mouth=1 if 1062 <= f < 1100 else 0, curl=0.8)
        if f >= 1100: u = ramp(f, 1100, 1119); o['crouch'] = lerp(0.15, 0.6, u); o['hunch'] = lerp(0.35, 0.9, u)
        return RBEH, o
    if f < 1150:     # leaps up from behind him and catches the beam, swinging under it upside down
        u = ramp(f, 1119, 1140)
        if f < 1140:
            o.update(yaw=ylerp(YJB, 0, smooth(u)), pitch=180 * smooth(ramp(f, 1128, 1140)), hunch=0.7, crouch=0.5, hands=((-0.3, lerp(1.6, 0.05, u), 0.3), (0.3, lerp(1.6, 0.05, u), 0.3)), mouth=1)
            return _arc(f, 1119, 1140, RBEH, RHANG, 0.25), o
        o.update(yaw=0, pitch=180, hunch=0.6, crouch=0.6, hands=((-0.3, 0.02, 0.1), (0.3, 0.02, 0.12)), head_tilt=-60, head_turn=180, mouth=1)
        return (RHANG[0] + 0.12 * math.sin((f - 1140) * 0.3) * math.exp(-(f - 1140) * 0.05), RHANG[1], RHANG[2]), o
    if 1150 <= f < 1181:   # hangs from the beam, swinging slightly
        o.update(yaw=0, pitch=180, hunch=0.6, crouch=0.6, hands=((-0.3, 0.02, 0.1), (0.3, 0.02, 0.12)), head_tilt=-60, head_turn=180, mouth=1)
        return (RHANG[0] + 0.05 * math.sin(f * 0.3), RHANG[1], RHANG[2]), o
    if 1181 <= f < 1253:   # drops away to the floor, then leaps
        if f < 1192:
            u = ramp(f, 1181, 1192); o.update(yaw=ylerp(0, yaw_to(RDROP, JB), smooth(u)), pitch=180 * (1 - smooth(u)), hunch=0.8, crouch=0.6, hands=((-0.4, 1.4, 0.5), (0.4, 1.4, 0.5)))
            return (lerp(RHANG[0], RDROP[0], u), lerp(RHANG[1] - 1.1, 0.0, easein(u)), lerp(RHANG[2], RDROP[2], u)), o
        if f < 1241:
            o.update(yaw=yaw_to(RDROP, JB), hunch=1.1, crouch=0.7, hands=((-0.32, 0.06, 0.6), (0.34, 0.06, 0.62)), head_tilt=-40, mouth=1 if f > 1228 else 0)
            return RDROP, o
        u = ramp(f, 1241, 1253); tp = add(JB, fwd(180), 0.74); tp = (tp[0], 0.0, tp[2])
        o.update(yaw=yaw_to(RDROP, JB), hunch=lerp(1.1, 0.6, u), crouch=0.6, hands=((-0.5, 1.6, 0.5), (0.5, 1.6, 0.5)), mouth=1)
        return (lerp(RDROP[0], tp[0], u), lerp(0.0, tp[1], u) + 0.6 * math.sin(math.pi * u), lerp(RDROP[2], tp[2], u)), o
    if 1253 <= f < 1366:   # on his chest, driving its claws straight into the eye holes: cock back, thrust, hold in, rip out
        jp = jason(f)[0]; jy = jason(f)[1]['yaw']; me = add(jp, fwd(jy), 0.74); me = (me[0], 0.0, me[2])
        my = jy + 180; eye = add((jp[0], 1.99, jp[2]), fwd(jy), 0.15)
        def eyel(dx): return to_local(me, my, add(eye, (math.cos(math.radians(jy)) * dx, 0, -math.sin(math.radians(jy)) * dx)), RKS)
        hs = []
        for side, sgn in ((0, -1), (1, 1)):
            tgt = eyel(-sgn * 0.055)
            hit = (tgt[0], tgt[1] + 0.02, tgt[2] - 0.15); cock = (tgt[0] + sgn * 0.12, tgt[1] + 0.15, tgt[2] - 0.66)
            u = 0.0
            for c in STABS[side::2]:
                if c - 7 <= f < c - 2: u = max(u, -0.15 * math.sin(math.pi * ramp(f, c - 7, c - 2)))
                elif c - 2 <= f < c: u = max(u, easein(ramp(f, c - 2, c)))
                elif c <= f < c + 3: u = 1.0
                elif c + 3 <= f < c + 9: u = max(u, 1 - smooth(ramp(f, c + 3, c + 9)))
            hs.append(tuple(lerp(b_, t_, u) for b_, t_ in zip(cock, hit)))
        o.update(yaw=my, hunch=0.22, crouch=0.25, hands=tuple(hs), head_tilt=-8, mouth=1, curl=0.0, aim=[eyel(0.055), eyel(-0.055)])
        return me, o
    if 1366 <= f < 1488:   # drops off, slinks away into the dark corner, waits, then creeps up on his left
        jp = jason(min(f, 1366))[0]
        if f < 1380:
            u = ramp(f, 1366, 1380); o.update(yaw=200, hunch=1.0, crouch=0.6, hands=((-0.32, 0.06, 0.6), (0.34, 0.06, 0.62)), mouth=1)
            return (jp[0] + 0.06 - 0.96 * u, 0.0, jp[2] - 0.74 - 0.21 * u), o
        p0 = (jp[0] - 0.9, 0.0, jp[2] - 0.95)
        p = path(f, [(1380, p0), (1420, CORNER), (1455, CORNER), (1488, RL)], smooth)
        mv = (1380 <= f < 1420) or (1455 <= f < 1488); q = path(f + 3, [(1380, p0), (1420, CORNER), (1455, CORNER), (1488, RL)], smooth)
        y = yaw_to(p, q) if mv and math.dist(p, q) > 1e-3 else yaw_to(CORNER, JL)
        ph = f * 0.6
        o.update(yaw=y, hunch=1.2, crouch=0.6, run=1 if mv else 0, mouth=0, head_tilt=-30,
                 hands=((-0.3, 0.06 + (0.1 * max(0, math.sin(ph)) if mv else 0), 0.72 + (0.14 * math.sin(ph) if mv else 0)), (0.32, 0.06 + (0.1 * max(0, math.sin(ph + 1.2)) if mv else 0), 0.75 + (0.14 * math.sin(ph + 1.2) if mv else 0))))
        if f >= 1478: u = ramp(f, 1478, 1488); o.update(hunch=lerp(1.2, 0.55, u), crouch=lerp(0.6, 0.15, u), hands=((-0.35, lerp(0.06, 1.25, u), 0.45), (0.38, lerp(0.06, 1.3, u), 0.48)), run=0)
        return p, o
    if 1488 <= f < 1604:   # whispering at his left ear, slips round behind him, whispers at his right
        if f < 1525: p = RL
        elif f < 1546: p = path(f, [(1525, RL), (1535, RBACK), (1546, RR)], smooth)
        else: p = RR
        y = yaw_to(p, JL)
        o.update(yaw=y, hunch=0.55, crouch=0.15, hands=((-0.35, 1.25, 0.45), (0.38, 1.3, 0.48)), head_tilt=-8,
                 mouth=1 if (1491 <= f < 1515 or 1549 <= f < 1572) else 0, head_turn=snapv(f, [(1488, 20), (1525, 0), (1546, -20)], 4))
        if 1525 <= f < 1546: o.update(hunch=0.9, crouch=0.45, head_turn=0)
        if f >= 1580:   # creeps round to stand right in front of him
            p = path(f, [(1580, RR), (1592, (RR[0], 0.0, RF[2])), (1604, RF)], smooth); o['yaw'] = yaw_to(p, JL); o.update(hunch=0.8, crouch=0.4)
        return p, o
    if 1604 <= f < 1855:   # silence: right in front of him; claws up slowly; grabbed; the fingers snap
        rise = snapv(f, [(1604, 0.55), (1648, 0.25)], 8)
        hr = path(f, [(1648, (0.38, 1.3, 0.48)), (1668, (0.3, 1.75, 0.55))], smooth)
        o.update(yaw=180, hunch=snapv(f, [(1604, 0.6), (1648, 0.25)], 8), crouch=rise, hands=((-0.35, 1.2, 0.45), hr), head_tilt=snapv(f, [(1604, -20), (1648, -5)], 6), curl=0.6,
                 mouth=1 if f >= 1766 else 0, broken=0.0)
        if f >= 1690:
            br = snapv(f, [(1690, 0.0)] + [(c, (k + 1) / 3.0) for k, c in enumerate(SNAPS)], 2)
            o.update(broken=br, hands=((-0.45, 1.0, 0.4), (0.3, 1.75, 0.55)), head_tilt=snapv(f, [(1690, -5), (1766, -30), (1791, -20), (1822, -35)], 3),
                     hunch=snapv(f, [(1690, 0.25), (1766, 0.42)], 4), head_turn=snapv(f, [(1766, 0), (1791, 20), (1822, -20)], 3))
        if f >= 1830: u = ramp(f, 1830, 1855); o['hunch'] = lerp(0.42, 1.2, u); o['crouch'] = lerp(0.25, 0.6, u)
        return RF, o
    if 1855 <= f < 1930:   # flees on all fours toward the door
        pts = [(1855, RF), (1880, RF), (1917, RPIN[:1] + (0.0,) + RPIN[2:])]
        p = path(f, pts, lin); ph = f * 0.75; gal = 1880 <= f < 1917
        hl = (-0.3, 0.05 + (0.12 * max(0, math.sin(ph)) if gal else 0), 0.72 + (0.18 * math.sin(ph) if gal else 0))
        hr_ = (0.32, 0.05 + (0.12 * max(0, math.sin(ph + 1.2)) if gal else 0), 0.75 + (0.18 * math.sin(ph + 1.2) if gal else 0))
        y = snapy(f, [(1855, 180), (1876, YPIN)], 6)
        o.update(yaw=y, hunch=1.3, crouch=0.6, hands=(hl, hr_), run=1 if gal else 0, head_tilt=-50, broken=1.0, mouth=1)
        if f >= 1917: u = ramp(f, 1917, 1930); o.update(pitch=90 * smooth(u), hunch=1.3 - 1.85 * smooth(u), head_tilt=lerp(-50, -65, u)); p = (p[0], 0.15 * u, p[2])
        return p, o
    if f >= 1930:   # pinned: still crawling, claws scraping the boards
        sc = 1 if (1974 <= f < 2022 or f >= 2499) else 0.4
        a1 = math.sin(f * 0.35) * sc; a2 = math.sin(f * 0.35 + 2.0) * sc
        o.update(yaw=YPIN, pitch=90, hunch=-0.55, crouch=0.0, hands=((-0.5, 1.75 + 0.2 * a1, 0.12), (0.5, 1.75 + 0.2 * a2, 0.12)), head_tilt=snapv(f, [(1930, -65), (1974, -75)], 4),
                 head_turn=8 * math.sin(f * 0.2), broken=1.0, mouth=1 if (f // 12) % 3 else 0, cuts=1)
        if f >= 2499: o['mouth'] = 0; o['hands'] = ((-0.5, 1.8, 0.12), (0.5, 1.8 + 0.08 * math.sin(f * 0.9), 0.12)); o['twitch'] = 1
        return RPIN, o
    return None
_RAW = {}
def raw_actors(f):
    if f not in _RAW:
        out = []; S_ = shot_at(f); ox = SX[S_[3]]
        if S_[3] == 'shack':
            for fn, who in ((jason, 'jason'), (rake, 'rake')):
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
            if _jump(pa['opts'], ca['opts']) and not (a['who'] == 'rake' and 1258 <= j < 1366):   # the stabs are authored frame by frame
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

def fx(f, sid, Cm):
    S_ = SID[sid]; st = S_[3]; ox = SX[st]; o = {}; cards = []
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
    W = lambda p: [p[0] + ox, p[1], p[2]]
    if st == 'boat':
        o['trail'] = 1; o['paws'] = 14; o['door'] = 100.0; o['radio'] = 0.0
        if f < 60: o['bubbles'] = W(LAKE)
        if cards: o['cards'] = cards
        return o
    # ---- the shack ----
    o['door'] = 18.0 if f < 2083 else 18.0 + 70.0 * back(ramp(f, 2100, 2110), 1.2)
    fire = 0.0
    if f >= 2058: fire = 0.3 * smooth(ramp(f, 2058, 2083)) + 0.45 * smooth(ramp(f, 2083, 2152)) + 0.25 * smooth(ramp(f, 2152, 2280))
    o['fire'] = fire
    if f >= 2045: o['lantern'] = (f - 2047) / 30.0 if f >= 2047 else None
    if o.get('lantern') is None: o.pop('lantern', None)
    o['lampdim'] = 1.0 if f < 1380 else (0.25 if f < 2058 else 0.25)
    o['moonin'] = 1.0 if f < 1380 else 0.7
    if 1180 <= f < 1889: o['mprop'] = {'pos': W(GRIP), 'dir': GDIR, 'roll': 1.57}
    if f >= 1930:
        pp, pd = pin_pts(); o['mprop'] = {'pos': W(pp), 'dir': pd, 'roll': 0.3, 'bloody': 1}
    if 104 <= f < 213 or 262 <= f < 866:
        rk = rake(f)
        if rk and rk[1].get('pelt'):
            hw = rake_hand_w(rk[0], rk[1]['yaw'], rk[1]['hands'][1]); o['pelt'] = {'pos': [hw[0] - 0.05, hw[1] - 0.12, hw[2]], 'rot': (0.6, math.radians(rk[1]['yaw']), 0.3)}
        else: o['pelt'] = {'pos': [RB[0] + 0.1, 0.6, RB[2] - 0.2], 'rot': (0, 0.4, 0)}
    elif f >= 866: o['pelt'] = {'pos': [RB[0] + 0.1, 0.6, RB[2] - 0.2], 'rot': (0, 0.4, 0)}
    if f >= 1366 and st == 'shack':   # the broken half of the mask: knocked off, tumbles, lands face up on the floor and stays there
        jp = jason(1366)[0]; jy = jason(1366)[1]['yaw']; w_ = math.radians(jy)
        p0 = add(add((jp[0], 1.88, jp[2]), fwd(jy), 0.24), (-math.cos(w_), 0.0, math.sin(w_)), 0.07)
        vy0 = 0.9; tl = (vy0 + math.sqrt(vy0 * vy0 + 2 * 9.8 * (p0[1] - 0.05))) / 9.8; t = (f - 1366) / 30.0; tt = min(t, tl)
        vx, vz = add(fwd(jy), (-math.cos(w_), 0.0, math.sin(w_)), 0.8)[0] * 0.6, add(fwd(jy), (-math.cos(w_), 0.0, math.sin(w_)), 0.8)[2] * 0.6
        sl = 0.15 * (1 - math.exp(-max(0.0, t - tl) * 6))
        y = p0[1] + vy0 * tt - 4.9 * tt * tt if t < tl else 0.05 + 0.06 * abs(math.sin(min(1.0, (t - tl) / 0.3) * math.pi)) * (1 - min(1.0, (t - tl) / 0.3))
        q = clamp(t / tl)
        o['mhalf'] = {'pos': [p0[0] + vx * tt + vx * sl + ox, max(0.05, y), p0[2] + vz * tt + vz * sl], 'rot': [-90 * smooth(q) - 25 * math.sin(math.pi * q), jy + 140 * q, 70 * math.sin(math.pi * q)]}
    if f >= 2300: o['torch'] = smooth(ramp(f, 2300, 2320))
    o['trail'] = 1
    # blood
    pools = []
    if f >= 1072: pools.append([ox + JC[0] - 0.2, 0.0, JC[2] + 0.3, 0.12 + 0.18 * smooth(ramp(f, 1072, 1200))])
    if f >= 1930: pp, _ = pin_pts(); pools.append([pp[0], 0.0, pp[2], 0.2 + 0.4 * smooth(ramp(f, 1930, 2050))])
    if 1766 <= f < 2100: pools.append([ox + RF[0], 0.0, RF[2] + 0.1, 0.06 + 0.08 * smooth(ramp(f, 1766, 1830))])
    o['pool'] = pools[:3]
    ja = at('jason'); ra = at('rake')
    if 1069 <= f < 1110 and ja: o['blood'] = {'pos': [ja[0] - 0.25 * math.sin(math.radians(YJB)), ja[1] - 0.5, ja[2] - 0.25 * math.cos(math.radians(YJB))], 't': (f - 1069) / 30.0, 'seed': 3, 'spd': 2.4, 'out': (0.3, 0.3, 0.6)}
    for c in STABS:
        if c <= f < c + 14 and ja: o['blood'] = {'pos': [ja[0], ja[1], ja[2] + 0.15], 't': (f - c) / 30.0, 'seed': c % 7, 'spd': 1.2, 'out': (0, 0.2, 0.5)}
    if 1930 <= f < 1965: pp, _ = pin_pts(); o['blood'] = {'pos': [pp[0], 0.4, pp[2]], 't': (f - 1930) / 30.0, 'seed': 5, 'spd': 2.0, 'out': (0.2, 0.5, 0.2)}
    # cards
    tag('name_jason', 222, 261, 0, -0.3, 0.86, 1.6, roll=3)
    tag('tag_vs', 264, 292, 0.0, 0.3, 0.42, 1.0, roll=-6)
    tag('name_rake', 294, 321, 0, -0.32, 0.8, 1.6, roll=-3)
    tag('tag_time', 330, 377, 0, 0.3, 0.7, 1.5)
    tag('tag_never', 395, 428, 0, -0.3, 0.86, 1.6, roll=3)
    tag('tag_whisper', 811, 850, 0, 0.32, 0.8, 1.6, roll=-3)
    tag('tag_blind', 1419, 1449, 0, -0.3, 0.8, 1.6, roll=4)
    tag('winner', 2160, 2214, 0, 0.3, 0.7, 1.0)
    tag('tag_40', 2317, 2360, 0, -0.3, 0.8, 1.6, roll=3)
    tag('tag_fair', 2462, 2498, 0, 0.3, 0.75, 1.6, roll=-4)
    tag('tag_comment', 2572, 2606, 0, 0.3, 0.85, 1.6, roll=3)
    burst(892, 'fx_whiff', W((RB[0] + 0.3, 1.0, RB[2] + 0.3)), 0.9, 0.3, 12)
    burst(1069, 'fx_rake', ja and [ja[0], ja[1] - 0.4, ja[2]], 0.9, 0.5, 14)
    burst(1181, 'fx_thunk', W((GRIP[0], 2.6, GRIP[2])), 0.8, 0.3, 14)
    for c in STABS[::2]: burst(c, 'fx_stab', ja and [ja[0], ja[1] + 0.55, ja[2]], 0.45, 0.5, 8)
    burst(1380, 'fx_crack', ja and [ja[0], ja[1] + 0.25, ja[2]], 0.6, 0.4, 14)
    for c in SNAPS: burst(c, 'fx_snap', ra and [ra[0] + 0.3, ra[1] + 0.3, ra[2]], 0.6, 0.5, 12)
    burst(1930, 'fx_pin', W((pin_pts()[0][0], 0.8, pin_pts()[0][2])), 0.9, 0.4, 14)
    burst(2045, 'fx_kick', W((1.7, 0.9, -1.0)), 0.7, 0.3, 10)
    burst(2062, 'fx_fwoosh', W((2.2, 0.7, -1.1)), 1.0, 0.3, 16)
    burst(2240, 'fx_crack', ja and [ja[0], ja[1] + 0.25, ja[2]], 0.5, 0.4, 14)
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
