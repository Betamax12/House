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
YJB = yaw_to(JC, RB)                         # Jason facing the bed
RWALL = (-3.15, 0.85, 1.05)                  # hanging on the west wall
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
  's05': [K(262, ['jason', 'rake'], 40, 8, 4.0, 50, 0, 'easeout'), K(290, 'rake', 60, 2, 2.0, 44), K(321, 'rake', 50, 0, 1.5, 42)],
  's06': [K(322, (0.0, 1.5, 0.0), 30, 14, 12.0, 50, 0, 'easeout'), K(350, (0.0, 1.5, 0.0), 20, 12, 10.5, 50), K(377, (0.0, 1.4, 1.0), 12, 10, 8.5, 48)],
  's07': [K(378, 'jason', -20, 2, 1.8, 42, 0, 'easeout'), K(405, 'jason', -5, 0, 1.6, 40), K(428, 'jason', 8, -2, 1.5, 40)],
  's08': [K(429, 'jason', 20, 2, 1.6, 42, 0, 'easeout'), K(470, ['jason', 'rake'], 60, 6, 3.2, 48), K(500, 'rake', 70, 4, 2.4, 46), K(532, 'rake', 60, 2, 1.8, 44)],
  's09': [K(533, ('rake', 0.9), 45, -8, 2.2, 46, 0, 'easeout'), K(559, ('rake', 1.5), 55, -4, 1.9, 44), K(588, 'rake', 62, -2, 1.3, 40)],
  's10': [K(589, 'rake', 48, 0, 0.95, 38, 0, 'easeout'), K(610, 'rake', 40, 0, 0.75, 36), K(627, 'rake', 34, 0, 0.62, 34)],
  's11': [K(628, ('rakeR', 0.1), 70, 8, 1.5, 42, 0, 'easeout'), K(660, ['rake', ('rakeR', 0.1)], 50, 4, 1.6, 42), K(692, ['rake', ('rakeR', 0.0)], 38, 2, 1.5, 42)],
  's12': [K(693, 'rake', 20, 4, 1.4, 42, 0, 'easeout'), K(730, 'rake', 35, 2, 1.25, 40), K(769, 'rake', 50, 0, 1.15, 40)],
  's13': [K(770, ['jason', 'rake'], 95, 6, 3.4, 48, 0, 'easeout'), K(811, 'rake', 75, 2, 1.3, 40), K(850, ['jason', 'rake'], 60, 4, 3.0, 46)],
  's14': [K(851, ['jason', 'rake'], 20, 8, 3.2, 48, 0, 'easeout'), K(880, 'jason', 40, 6, 2.6, 46), K(923, ['jason', (RB[0], 0.9, RB[2])], 60, 10, 3.2, 48)],
  's15': [K(924, 'rake', 125, -10, 2.0, 46, 0, 'easeout'), K(950, 'rake', 135, -14, 1.8, 44), K(969, 'rake', 142, -16, 1.6, 44)],
  's16': [K(970, ['jason', 'rake'], 200, -22, 2.8, 50, 0, 'easeout'), K(1001, ['jason', 'rake'], 222, -28, 2.5, 48)],
  's17': [K(1002, ['jason', 'rake'], YJB + 30, 4, 2.6, 46, 0, 'easeout'), K(1037, ['jason', 'rake'], YJB + 5, 2, 2.1, 44)],
  's18': [K(1038, ['jason', 'rake'], YJB + 150, 6, 3.0, 48, 0, 'easeout'), K(1075, 'jason', YJB + 175, 4, 2.2, 44), K(1118, 'jason', YJB + 200, 2, 2.4, 44)],
  's19': [K(1119, 'jason', 230, 4, 2.6, 46, 0, 'easeout'), K(1160, ['jason', 'rake'], 250, -14, 3.0, 52), K(1200, (GRIP[0], 2.45, GRIP[2]), 260, -20, 1.6, 46), K(1227, ['jason', (GRIP[0], 2.5, GRIP[2])], 230, -8, 2.4, 46)],
  's20': [K(1228, ['jason', 'rake'], 150, 6, 3.0, 48, 0, 'easeout'), K(1265, ['jason', 'rake'], 120, 4, 2.4, 46), K(1300, 'jason', 160, 2, 1.7, 42), K(1338, 'jason', 175, 0, 1.4, 40), K(1363, 'jason', 185, 0, 1.5, 40)],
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
        hu = o.get('hunch', 0.3); hy = (1.02 - 0.18 * o.get('crouch', 0)) + 0.86 * math.cos(hu); hz = 0.86 * math.sin(hu)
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
