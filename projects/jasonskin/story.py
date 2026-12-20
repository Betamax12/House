"""Jason vs the Skinwalker (part 4): shot timeline -> data/frames.json for the Blender 3D driver.
Timed to work/voice_tight.wav (89.84 s; word times in work/words_aligned.json) -> 2696 frames @ 30 fps. World coords: three.js Y-up metres.
Set 'boat' (x 840): the boathouse on stilts (interior x -3.6..3.6, z -3..3, ceiling 3.0; door in the z +3 wall; floor hole at (-0.4, -0.8)),
the dock from the door to the shore (z 3..15), the shore + pines (z > 15). 'boatdawn' = the same set at sunrise.
Every clause gets a story action and a camera move. Bodies act pose-to-pose; camera, face, lantern and FX keep frames alive."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); TOTAL = 2696
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(f, a, b): return clamp((f - a) / float(b - a))
def smooth(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def easeout(t): t = clamp(t); return 1 - (1 - t) ** 3
def easein(t): t = clamp(t); return t * t * t
def back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def L3(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]
SX = {'boat': 840, 'boatdawn': 840}
YOU = 0.6; MOM = 0.74; SKS = 1.31
# id, first, last, set, dissolve frames into the next shot, inside the boathouse?
SHOTS = [
    ('s01', 0, 72, 'boat', 6, 0), ('s02', 73, 140, 'boat', 6, 0), ('s03', 141, 187, 'boat', 6, 0), ('s04', 188, 230, 'boat', 6, 0), ('s05', 231, 255, 'boat', 6, 0),
    ('s06', 256, 296, 'boat', 6, 0), ('s07', 297, 352, 'boat', 6, 0), ('s08', 353, 424, 'boat', 6, 0), ('s09', 425, 485, 'boat', 6, 0), ('s10', 486, 537, 'boat', 6, 1),
    ('s11', 538, 599, 'boat', 6, 1), ('s12', 600, 662, 'boat', 6, 1), ('s13', 663, 726, 'boat', 6, 1), ('s14', 727, 828, 'boat', 6, 1), ('s15', 829, 919, 'boat', 6, 1),
    ('s16', 920, 957, 'boat', 6, 1), ('s17', 958, 995, 'boat', 6, 1), ('s18', 996, 1032, 'boat', 6, 1), ('s19', 1033, 1134, 'boat', 6, 1), ('s20', 1135, 1230, 'boat', 6, 1),
    ('s21', 1231, 1300, 'boat', 6, 1), ('s22', 1301, 1424, 'boat', 6, 1), ('s23', 1425, 1525, 'boat', 6, 1), ('s24', 1526, 1665, 'boat', 6, 1), ('s25', 1666, 1711, 'boat', 6, 1),
    ('s26', 1712, 1789, 'boat', 6, 1), ('s27', 1790, 1876, 'boat', 6, 1), ('s28', 1877, 1963, 'boat', 6, 1), ('s29', 1964, 2039, 'boat', 6, 1), ('s30', 2040, 2102, 'boat', 6, 1),
    ('s31', 2103, 2186, 'boat', 6, 1), ('s32', 2187, 2264, 'boat', 6, 1), ('s33', 2265, 2332, 'boat', 6, 0), ('s34', 2333, 2405, 'boat', 6, 0), ('s35', 2406, 2452, 'boatdawn', 6, 0),
    ('s36', 2453, 2496, 'boatdawn', 6, 0), ('s37', 2497, 2555, 'boatdawn', 6, 0), ('s38', 2556, 2660, 'boatdawn', 6, 0), ('s39', 2661, 2695, 'boatdawn', 0, 0)]
SID = {s[0]: s for s in SHOTS}
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]
def K(f, t, az, el, d, fov=44, roll=0.0, ease='smooth', dy=-0.08): return (f, t, az, el, d, fov, roll, ease, dy)
def yaw_to(a, b): return math.degrees(math.atan2(b[0] - a[0], b[2] - a[2]))
def ylerp(a, b, u): d = (b - a + 180) % 360 - 180; return a + d * u
# ---- marks (set-local) ----
RADIO = (-0.55, 0.68, 5.2); HORN = (4.0, 0.3, 7.0)
JD0 = (0.35, 0.0, 8.6)                      # Jason on the dock, over the water where Siren Head went down
JD1 = (0.15, 0.0, 6.3)                      # by the radio
JDOOR = (0.0, 0.0, 4.15)                    # kicking distance from the door
JIN = (0.0, 0.0, 1.9)                       # inside, facing the camper
YC = (0.2, 0.0, -1.6)                       # "you" (the camper) by the back wall
ROOF = (0.0, 5.05, 0.8)                     # the Skinwalker crouched on the roof ridge
CEIL = (0.35, 3.0, 0.75)                    # upside down on the ceiling over Jason
WALLH = (-3.35, 1.35, 0.6)                  # where it hits the west wall
FLOORW = (-2.85, 0.0, 0.6)                  # where it falls
MOMS = (-2.55, 0.0, 0.7); MOMW = (-1.45, 0.0, 1.0); SWIPEM = (-0.47, 0.0, 1.61)
SWIPE = (-0.75, 0.0, 1.25)                  # the Skinwalker's claw swipe mark
JHIT = (0.45, 0.0, 2.25)                    # Jason staggers back to here
LAUGH = (-0.45, 0.0, -0.15)                 # it backs off toward the hole to laugh
JFWD = (0.1, 0.0, 1.25)                     # Jason steps in on "That's the mistake"
JGRAB = (-0.2, 0.0, 0.55)
HOLE = (-0.4, 0.0, -0.8)
JCHOP = (-0.25, 0.0, 0.25)                  # standing over the hole, chopping down into it
DRAG = [(2265, (0.0, 0.0, 3.6)), (2300, (0.15, 0.0, 6.0))]
SPLASH = (2.6, -0.6, 6.2)
JWIN = (0.15, 0.0, 6.0)
SHORE = (0.6, 0.0, 16.4)                    # the Skinwalker at the treeline at sunrise
CHOPS = [1966, 1990, 2016, 2057, 2081, 2100, 2124, 2148, 2195, 2210, 2225, 2240]
FACES = [(1940, 'smile'), (2057, 'skull'), (2081, 'smile'), (2100, 'you'), (2124, 'mom'), (2148, 'skull'), (2195, 'you'), (2205, 'mom'), (2214, 'smile'), (2222, 'you'),
         (2230, 'mom'), (2238, 'skull')]
def face_at(f):
    v = 'smile'
    for k, x in FACES:
        if f >= k: v = x
    return v
CAM = {
  's01': [K(0, ['jason', HORN], 30, 14, 7.0, 46, 0, 'easeout'), K(40, ['jason', HORN], 45, 10, 6.0, 46), K(72, 'jason', 80, 6, 3.6, 44)],
  's02': [K(73, RADIO, 205, 6, 1.4, 42, 0, 'easeout'), K(105, RADIO, 240, 8, 1.6, 42), K(140, ['jason', RADIO], 275, 8, 3.0, 44)],
  's03': [K(141, ['jason', RADIO], 290, 10, 3.6, 46, 0, 'easeout'), K(187, ['jason', RADIO], 302, 6, 3.0, 44)],
  's04': [K(188, 'jason', 125, -6, 3.4, 44, 0, 'easeout'), K(230, 'jason', 138, -12, 2.5, 44)],
  's05': [K(231, ['jason', (0.0, 2.4, 3.0)], 12, 10, 9.0, 50, 0, 'easeout'), K(255, ['jason', (0.0, 2.6, 3.0)], -6, 14, 7.5, 50)],
  's06': [K(256, 'skin', 8, -14, 5.2, 46, 0, 'easeout'), K(296, 'skin', -4, -10, 4.0, 44)],
  's07': [K(297, (0.0, 2.0, 6.0), 62, 12, 19.0, 50, 0, 'easeout'), K(352, (0.0, 2.0, 6.0), 46, 9, 15.0, 50)],
  's08': [K(353, RADIO, 172, 6, 1.3, 40, 0, 'easeout'), K(390, RADIO, 140, 8, 1.6, 42), K(424, ['jason', RADIO], 70, 10, 2.6, 44)],
  's09': [K(425, ['jason', (0.0, 1.6, 3.1)], 16, 10, 3.4, 46, 0, 'easeout'), K(485, ['jason', (0.0, 1.6, 3.1)], 4, 7, 2.7, 46)],
  's10': [K(486, (0.0, 1.3, 3.0), 186, 4, 2.9, 50, 0, 'easeout'), K(515, (0.0, 1.3, 3.0), 180, 2, 2.6, 50), K(537, 'jason', 172, 2, 2.7, 48)],
  's11': [K(538, 'you', 28, 4, 3.4, 46, 0, 'easeout'), K(570, 'you', 18, 4, 2.6, 44), K(599, 'you', 6, 4, 1.7, 42)],
  's12': [K(600, (YC[0], 1.0, YC[2]), 30, 4, 1.7, 40, 0, 'easeout'), K(630, (YC[0], 0.8, YC[2]), 8, 2, 1.25, 38), K(662, (YC[0], 0.78, YC[2]), -14, 0, 1.15, 38)],
  's13': [K(663, 'you', -18, 4, 1.35, 40, 0, 'easeout'), K(700, 'you', -4, 2, 1.0, 38), K(726, 'you', 10, 0, 0.92, 36)],
  's14': [K(727, (YC[0], 0.75, YC[2]), 38, 4, 2.4, 48, 0, 'easeout'), K(790, (YC[0], 0.7, YC[2]), 70, 2, 2.2, 48), K(828, ['you', 'jason'], 92, 6, 4.2, 48)],
  's15': [K(829, (YC[0], 0.9, YC[2]), 60, 12, 3.0, 54, 0, 'easeout'), K(872, (YC[0], 0.8, YC[2]), 70, 8, 2.8, 54), K(919, ['skin@0.8', 'jason'], 140, 4, 3.4, 54)],
  's16': [K(920, ['jason', 'skin@1.0'], 145, 6, 3.6, 50, 0, 'easeout'), K(957, 'jason', 152, 4, 3.0, 46)],
  's17': [K(958, 'jason', 192, 4, 2.6, 46, 0, 'easeout'), K(995, 'jason', 168, 2, 2.1, 44)],
  's18': [K(996, ['jason', 'skin'], 230, -12, 2.4, 54, 0, 'easeout'), K(1032, ['skin', 'jason@1.9'], 250, -28, 2.4, 60)],
  's19': [K(1033, ['jason', 'skin'], 160, 8, 3.6, 50, 0, 'easeout'), K(1080, 'jason@1.7', 205, 10, 2.3, 44), K(1134, 'jason', 222, 6, 2.7, 46)],
  's20': [K(1135, 'jason', 70, 6, 3.0, 46, 0, 'easeout'), K(1170, (-1.9, 1.4, 0.8), 110, 4, 3.6, 50), K(1195, (-2.8, 0.35, -0.8), 104, 18, 3.8, 52), K(1230, (-2.8, 0.35, -0.9), 88, 20, 3.4, 50)],
  's21': [K(1231, 'skin@0.5', 100, 10, 2.8, 46, 0, 'easeout'), K(1265, (MOMS[0], 0.8, MOMS[2]), 92, 8, 2.6, 46), K(1300, 'mom', 86, 4, 2.4, 44)],
  's22': [K(1301, ['mom', 'jason'], 155, 8, 2.6, 48, 0, 'easeout'), K(1360, 'mom', 95, 4, 1.9, 42), K(1424, 'mom', 46, 2, 1.5, 40)],
  's23': [K(1425, 'jason', -118, 4, 2.3, 44, 0, 'easeout'), K(1470, 'jason', -110, 2, 1.8, 40), K(1525, 'jason', -104, 2, 1.4, 38)],
  's24': [K(1526, 'mom', 100, -4, 2.0, 44, 0, 'easeout'), K(1560, 'mom@1.0', 115, 0, 1.7, 44), K(1590, ['mom', 'jason'], 150, 8, 3.4, 48), K(1625, ['mom', 'jason'], 150, 10, 3.6, 48), K(1665, 'jason', 120, 4, 2.6, 44)],
  's25': [K(1666, 'jason@1.5', 225, 12, 1.8, 42, 0, 'easeout'), K(1711, 'jason', 238, 2, 2.2, 44)],
  's26': [K(1712, 'mom', 52, -6, 2.0, 44, 0, 'easeout'), K(1750, 'mom', 38, -4, 1.6, 42), K(1789, 'mom', 26, -2, 1.4, 40)],
  's27': [K(1790, 'jason', 225, -4, 2.2, 42, 0, 'easeout'), K(1830, 'jason', 232, -6, 1.9, 40), K(1876, 'jason', 238, -8, 1.7, 38)],
  's28': [K(1877, ['jason', 'skin'], 96, 8, 4.6, 50, 0, 'easeout'), K(1920, ['jason', 'skin'], 80, 10, 4.2, 50), K(1963, (HOLE[0], 0.4, HOLE[2]), 62, 28, 3.0, 48)],
  's29': [K(1964, 'jason', 210, -6, 2.8, 44, 0, 'easeout'), K(2000, ['jason', (HOLE[0], 0.2, HOLE[2])], 160, 16, 3.0, 46), K(2039, ['jason', (HOLE[0], 0.2, HOLE[2])], 140, 12, 2.8, 46)],
  's30': [K(2040, (HOLE[0], 0.1, HOLE[2]), 150, 58, 2.3, 46, 0, 'easeout'), K(2070, (HOLE[0], 0.1, HOLE[2]), 172, 62, 2.0, 46), K(2102, (HOLE[0], 0.1, HOLE[2]), 190, 64, 1.9, 44)],
  's31': [K(2103, (HOLE[0], 0.1, HOLE[2] + 0.1), 168, 70, 1.55, 42, 0, 'easeout'), K(2145, (HOLE[0], 0.1, HOLE[2] + 0.1), 188, 66, 1.45, 42), K(2186, (HOLE[0], 0.1, HOLE[2]), 204, 60, 1.7, 44)],
  's32': [K(2187, ['jason', (HOLE[0], 0.2, HOLE[2])], -62, 8, 3.6, 46, 0, 'easeout'), K(2225, ['jason', (HOLE[0], 0.2, HOLE[2])], -48, 6, 3.0, 46), K(2264, 'jason', -38, 4, 2.4, 44)],
  's33': [K(2265, 'jason', 60, 12, 5.0, 48, 0, 'easeout'), K(2300, ['jason', SPLASH], 70, 14, 5.6, 50), K(2332, ['jason', SPLASH], 62, 14, 5.8, 50)],
  's34': [K(2333, 'jason', 150, -10, 3.3, 46, 0, 'easeout'), K(2370, 'jason', 160, -12, 2.9, 44), K(2405, 'jason', 170, -14, 2.6, 44)],
  's35': [K(2406, (0.0, 2.0, -2.0), 30, 8, 17.0, 50, 0, 'easeout'), K(2452, (0.0, 1.5, 0.0), 10, 6, 13.0, 50)],
  's36': [K(2453, (0.4, 0.1, 5.5), 15, 30, 5.2, 46, 0, 'easeout'), K(2475, (0.4, 0.1, 8.0), 0, 32, 5.0, 46), K(2496, (0.4, 0.3, 11.5), -12, 26, 4.4, 48)],
  's37': [K(2497, ['skin', 'jason'], 206, 8, 8.5, 46, 0, 'easeout'), K(2530, ['skin', 'jason'], 198, 9, 8.0, 46), K(2555, ['skin', 'jason'], 190, 8, 7.6, 46)],
  's38': [K(2556, 'skin', 175, 0, 2.4, 42, 0, 'easeout'), K(2600, 'skin', 186, -2, 1.9, 40), K(2630, 'skin', 194, -4, 1.7, 40), K(2660, ['skin', 'jason'], 168, 8, 6.0, 48)],
  's39': [K(2661, ['skin', 'jason'], 110, 10, 9.0, 50, 0, 'easeout'), K(2695, ['skin', 'jason'], 95, 18, 11.0, 52)],
}
EASE = {'smooth': smooth, 'easeout': easeout, 'easein': easein, 'linear': lambda t: t}
def BX(x, z, w, d, h, m=0.25): return (x - w / 2 - m, x + w / 2 + m, z - d / 2 - m, z + d / 2 + m, h)
OBST_OUT = [BX(0.0, 0.0, 7.4, 6.2, 5.6, 0.3)]
BOUND_OUT = (-40.0, 40.0, -40.0, 40.0, 30.0); BOUND_IN = (-3.0, 3.0, -2.6, 2.6, 2.7)
def _rot(v, pitch, yaw, roll=0.0):
    x, y, z = v
    r = math.radians(roll); x, y = x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)
    p = math.radians(pitch); y, z = y * math.cos(p) - z * math.sin(p), y * math.sin(p) + z * math.cos(p)
    w = math.radians(yaw); return (x * math.cos(w) + z * math.sin(w), y, -x * math.sin(w) + z * math.cos(w))
def head(a):
    o = a['opts']
    if a['who'] == 'jason':
        d = _rot((0, 1.85 - 0.18 * o.get('crouch', 0) - 0.44 * o.get('kneel', 0), 0.05), o.get('pitch', 0), o.get('yaw', 0))
        return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    if a['who'] == 'skin':
        if o.get('head_at'): return tuple(o['head_at'])
        hu = o.get('hunch', 0.3); hy = (1.02 - 0.18 * o.get('crouch', 0)) + 0.86 * math.cos(hu); hz = 0.86 * math.sin(hu)
        d = _rot((0, SKS * hy, SKS * hz), o.get('pitch', 0), o.get('yaw', 0))
        return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    k = 0.88 * a['s'] / 0.65
    if o.get('pose') == 'lie': return (a['x'], a['y'] + 0.2, a['z'])
    return (a['x'], a['y'] + k * 1.55, a['z'])
def target(t, acts, ox, want_pts=None):
    if isinstance(t, str): t = [t]
    if isinstance(t, list):
        ps = []
        for w in t:
            if not isinstance(w, str): ps.append((w[0] + ox, w[1], w[2])); continue
            hy = None
            if '@' in w: w, hy = w.split('@'); hy = float(hy)
            if w == 'you': w = 'camper'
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
HITS = [(512, 0.05, 10), (930, 0.03, 8), (1047, 0.06, 10), (1068, 0.05, 12), (1180, 0.1, 16), (1258, 0.03, 10), (1526, 0.04, 8), (1580, 0.07, 14), (1898, 0.04, 8),
        (1937, 0.12, 18), (2320, 0.04, 10)] + [(c, 0.05, 8) for c in CHOPS]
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
        x0, x1, z0, z1, y1 = BOUND_IN
        p[0] = ox + max(x0, min(x1, p[0] - ox)); p[2] = max(z0, min(z1, p[2])); p[1] = max(0.3, min(p[1], y1))
    else:
        x0, x1, z0, z1, y1 = BOUND_OUT
        p[0] = ox + max(x0, min(x1, p[0] - ox)); p[2] = max(z0, min(z1, p[2])); p[1] = max(-0.3, min(p[1], y1))
        for (bx0, bx1, bz0, bz1, h) in OBST_OUT:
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
    o = {'mask': 1, 'arms': 'hang', 'hunch': 0.14, 'blood': 0.85, 'mach_drip': 1}
    if f >= 1068: o['bite'] = 1
    if f >= 1580: o['claw'] = 1; o['blood'] = 1.0
    if f < 353:      # on the dock over the bubbles; the radio; name; the roof
        y = snapy(f, [(0, 90), (95, yaw_to(JD0, RADIO)), (231, 180)], 6)
        o.update(yaw=y, arms=pick(f, [(0, 'hang'), (196, 'raise'), (240, 'hang')]), head_tilt=snapv(f, [(0, 24), (60, 14), (95, 4), (150, -4), (196, -8), (240, -14), (256, -24), (297, -6)], 5),
                 head_turn=snapv(f, [(0, 0), (95, 12), (150, 25), (196, 0)], 6), hunch=snapv(f, [(0, 0.3), (95, 0.14)], 5))
        return JD0, o
    if f < 486:      # walks to the radio; it whispers; turns to the boathouse
        p = path(f, [(353, JD0), (410, JD1)]); hd = heading(f, [(353, JD0), (410, JD1)])
        y = hd if (hd is not None and f < 410) else snapy(f, [(410, yaw_to(JD1, RADIO)), (440, 180)], 6)
        o.update(yaw=y, walk=1 if 355 < f < 409 else 0, hunch=0.2, head_tilt=snapv(f, [(353, 4), (397, 18), (430, 0), (460, -6)], 5), head_turn=snapv(f, [(353, 0), (397, -20), (440, 0)], 6))
        return p, o
    if f < 538:      # walks to the door; kicks it open; steps in
        pts = [(486, JD1), (506, JDOOR)]
        if f < 512: p = path(f, pts)
        else: p = path(f, [(518, JDOOR), (536, (JIN[0], 0, 2.6))])
        o.update(yaw=180, walk=1 if (488 < f < 505 or 519 < f < 535) else 0, kick=V(f, [(505, 0.0), (511, 1.0), (518, 0.0)]) if 505 <= f <= 518 else 0.0,
                 arms='hang', head_tilt=-4)
        return p, o
    if f < 920:      # in; faces you; the reveal; it drops on all fours and comes at him
        p = path(f, [(538, (JIN[0], 0, 2.6)), (560, JIN)])
        o.update(yaw=180, walk=1 if 539 < f < 559 else 0, arms=pick(f, [(538, 'hang'), (750, 'raise')]),
                 head_tilt=snapv(f, [(538, 0), (600, 14), (663, 2), (735, 18), (790, 6), (833, 10)], 5), head_turn=snapv(f, [(538, 0), (700, -10), (760, 6), (833, 0)], 6),
                 crouch=snapv(f, [(538, 0.0), (870, 0.2)], 5))
        return p, o
    if f < 996:      # swings at it; it's gone; looks around
        o.update(yaw=180, arms='swing' if f < 950 else 'raise', swing=V(f, [(920, -0.1), (926, -0.1), (934, 1.15), (950, 1.15)]),
                 head_turn=snapv(f, [(920, 0), (962, -40), (976, 40), (990, 0)], 5), head_tilt=snapv(f, [(920, 6), (958, 0)], 5), crouch=0.15)
        return JIN, o
    if f < 1135:     # looks up; it lands on his back; the bite
        o.update(yaw=180, arms=pick(f, [(996, 'raise'), (1047, 'hands')]), hands=((-0.4, 1.3, 0.3), (0.45, 1.45, 0.25)), head_tilt=snapv(f, [(996, -45), (1047, 25), (1068, 35)], 4),
                 head_turn=snapv(f, [(996, 0), (1068, 25)], 5), hunch=snapv(f, [(996, 0.14), (1047, 0.55), (1068, 0.7)], 4), crouch=snapv(f, [(996, 0.1), (1047, 0.35)], 4),
                 roll=6 * math.sin(f * 0.6) if f >= 1068 else 0.0, nosep=1)
        return JIN, o
    if f < 1231:     # reaches back, throws it into the wall
        o.update(yaw=snapy(f, [(1135, 180), (1160, 250)], 5), arms='hands', hands=(((-0.2, 1.95, -0.2) if f < 1160 else (-0.6, 1.4, 0.5)), ((0.25, 2.0, -0.25) if f < 1160 else (0.4, 1.1, 0.35))),
                 hunch=snapv(f, [(1135, 0.6), (1150, 0.75), (1160, -0.1), (1175, 0.2)], 4), head_tilt=snapv(f, [(1135, 30), (1160, 0)], 4), nosep=1)
        return JIN, o
    if f < 1526:     # it becomes his mother; he lowers the machete; he freezes
        y0 = yaw_to(JIN, MOMS)
        o.update(yaw=snapy(f, [(1231, 250), (1262, y0)], 6), arms=pick(f, [(1231, 'raise'), (1390, 'hang')]), head_tilt=snapv(f, [(1231, 10), (1262, 0), (1320, -6), (1390, 4)], 6),
                 head_turn=snapv(f, [(1231, 0), (1300, 8), (1360, -4)], 6), hunch=snapv(f, [(1231, 0.14), (1390, 0.3)], 8), mach_roll=1.57)
        if f >= 1425: o['tremble'] = 1; o['head_tilt'] = 4 + 1.0 * math.sin(f * 1.7)
        return JIN, o
    if f < 1790:     # clawed; staggers back; looks at his chest; it laughs
        p = path(f, [(1580, JIN), (1600, JHIT)])
        yv = yaw_to(JHIT, LAUGH)
        o.update(yaw=snapy(f, [(1526, yaw_to(JIN, MOMW)), (1580, yaw_to(JIN, MOMW) - 25), (1700, yv)], 5), arms='hands', hands=((-0.35, 1.2, 0.3), (0.45, 0.8, 0.25)),
                 hunch=snapv(f, [(1526, 0.3), (1580, 0.6), (1666, 0.45), (1700, 0.25)], 4), head_tilt=snapv(f, [(1526, 0), (1580, 20), (1666, 38), (1700, 6)], 5), crouch=snapv(f, [(1526, 0.0), (1580, 0.25), (1700, 0.1)], 4))
        return p, o
    if f < 1964:     # "That's the mistake": head up, grips; steps in; grabs the throat; slams it through the floor
        yv = yaw_to(JFWD, LAUGH)
        if f < 1887: p = path(f, [(1830, JHIT), (1866, JFWD)])
        else: p = path(f, [(1887, JFWD), (1898, JGRAB)])
        o.update(yaw=snapy(f, [(1790, yaw_to(JHIT, LAUGH)), (1887, yv), (1925, yaw_to(JGRAB, HOLE))], 5), walk=1 if 1832 < f < 1865 else 0,
                 arms='raise' if f < 1887 else 'hands', head_tilt=snapv(f, [(1790, 10), (1802, -10), (1887, 6), (1925, 30)], 3),
                 hands=(((-0.25, 1.85, 0.7) if f < 1925 else (-0.25, 0.4, 0.75)), (0.45, 1.2, 0.2)), hunch=snapv(f, [(1790, 0.2), (1887, 0.3), (1925, 0.95)], 4),
                 crouch=snapv(f, [(1790, 0.0), (1925, 0.35)], 4), throat=1 if f >= 1898 else 0, nosep=1)
        return p, o
    if f < 2265:     # the machete, again and again, into the hole
        o.update(yaw=yaw_to(JCHOP, HOLE), arms='chop', swing=chopv(f, CHOPS), hands=((-0.35, 0.9, 0.45),), hunch=0.55, crouch=0.25,
                 head_tilt=snapv(f, [(1964, 28), (2195, 34), (2245, 20)], 5), blood=1.0)
        if f >= 2245: o.update(arms='hang', swing=0.35, hunch=snapv(f, [(2245, 0.55), (2252, 0.3)], 5))
        return JCHOP, o
    if f < 2333:     # drags the skin out onto the dock and heaves it into the lake
        p = path(f, DRAG); hd = heading(f, DRAG)
        o.update(yaw=hd if (hd is not None and f < 2300) else snapy(f, [(2300, 90)], 5), walk=1 if 2266 < f < 2299 else 0, arms='hands',
                 hands=((-0.35, 0.9, 0.3), ((0.45, 0.4, -0.4) if f < 2306 else (0.55, 1.6, 0.4))), hunch=0.3, head_tilt=snapv(f, [(2265, 8), (2306, -6)], 5), drag=1 if f < 2310 else 0)
        return p, o
    if f < 2406:     # winner
        o.update(yaw=snapy(f, [(2333, 90), (2345, 180)], 6), arms=pick(f, [(2333, 'hang'), (2352, 'raise')]), head_tilt=snapv(f, [(2333, 4), (2352, -10)], 5))
        return JWIN, o
    if 2497 <= f:    # sunrise: Jason on the dock, looking at the lake, then at the shore
        o.update(yaw=snapy(f, [(2497, 120), (2600, 0)], 8), head_tilt=snapv(f, [(2497, 10), (2600, -2)], 6), head_turn=snapv(f, [(2497, 0), (2640, 10)], 6))
        return (0.2, 0.0, 9.0), o
    return None
# ---- the Skinwalker ----
def skin(f):
    o = {'hunch': 0.7, 'crouch': 0.45, 'arms': 'hands', 'hands': ((-0.34, 1.2, 0.5), (0.4, 1.28, 0.52)), 'head_tilt': -18, 'face': face_at(f)}
    if 256 <= f < 297:      # on the roof ridge against the moon
        o.update(yaw=0, hunch=1.1, crouch=0.75, hands=((-0.3, 0.12, 0.55), (0.32, 0.12, 0.6)), head_tilt=snapv(f, [(256, -40), (272, -20)], 5), head_turn=snapv(f, [(256, 0), (280, 20)], 6))
        return ROOF, o
    if 833 <= f < 935:     # down on all fours; gallops at Jason; leaps
        gal = 874 <= f < 925
        p = path(f, [(833, YC), (874, YC), (922, (0.05, 0.0, 0.85))], lin)
        ph = f * 0.75
        hl = (-0.3, 0.05 + (0.12 * max(0, math.sin(ph)) if gal else 0), 0.72 + (0.18 * math.sin(ph) if gal else 0))
        hr = (0.32, 0.05 + (0.12 * max(0, math.sin(ph + 1.2)) if gal else 0), 0.75 + (0.18 * math.sin(ph + 1.2) if gal else 0))
        o.update(yaw=0, hunch=1.3, crouch=0.6, hands=(hl, hr), run=1 if gal else 0, head_tilt=snapv(f, [(833, -55), (850, -48)], 4), head_turn=snapv(f, [(833, 0), (850, 25), (866, -10), (874, 0)], 4))
        if f >= 922: p = (0.05, 0.4 * math.sin(math.pi * ramp(f, 922, 935)), 0.85 + 0.6 * ramp(f, 922, 935)); o.update(hands=((-0.5, 1.6, 0.5), (0.5, 1.6, 0.5)), hunch=0.5, run=0)
        if f >= 931: return None
        return p, o
    if 996 <= f < 1047:     # upside down on the ceiling; drops onto his back
        if f < 1037:
            o.update(yaw=180 + snapv(f, [(996, 0), (1010, 30)], 5), pitch=180, hunch=1.2, crouch=0.8, hands=((-0.35, 0.05, 0.62), (0.38, 0.05, 0.66)),
                     head_tilt=snapv(f, [(996, -70), (1012, -100)], 5), head_turn=snapv(f, [(996, 0), (1012, 160)], 5))
            return CEIL, o
        u = ramp(f, 1037, 1047)
        o.update(yaw=180, pitch=180 * (1 - smooth(u)), hunch=0.9, crouch=0.6, hands=((-0.5, 1.5, 0.5), (0.5, 1.5, 0.5)))
        return (lerp(CEIL[0], JIN[0], u), lerp(CEIL[1] - 1.2, 1.0, u), lerp(CEIL[2], JIN[2] - 0.2, u)), o
    if 1047 <= f < 1160:   # riding Jason's back, biting his shoulder
        o.update(yaw=180, onback=1, hunch=0.55, crouch=0.6, hands=((-0.45, 1.25, 0.6), (0.45, 1.3, 0.62)), head_tilt=snapv(f, [(1047, 10), (1068, 45)], 3),
                 head_turn=snapv(f, [(1047, 0), (1068, 25)], 3), bite=1 if f >= 1064 else 0)
        if f >= 1068: o['head_roll'] = 8 * math.sin(f * 0.9)
        return JIN, o
    if 1160 <= f < 1258:   # thrown into the wall; drops; twitches
        if f < 1180:
            u = ramp(f, 1160, 1180); p = (lerp(JIN[0] - 0.3, WALLH[0], u), lerp(1.9, WALLH[1], u) + 0.6 * math.sin(math.pi * u), lerp(JIN[2], WALLH[2], u))
            o.update(yaw=90 + 90 * u, pitch=60 * u, roll=-200 * u, hunch=0.4, crouch=0.2, hands=((-0.6, 1.6, 0.3), (0.6, 1.5, 0.3)))
            return (p[0], p[1] - 1.0, p[2]), o
        if f < 1195:
            u = ramp(f, 1180, 1195); o.update(yaw=180, pitch=80, roll=0, hunch=0.4, crouch=0.2, hands=((-0.6, 1.4, 0.3), (0.6, 1.5, 0.3)))
            return (lerp(WALLH[0] + 0.3, FLOORW[0], u), lerp(WALLH[1] - 0.6, 0.15, easein(u)), FLOORW[2]), o
        o.update(yaw=180 + 8 * math.sin(f * 0.8) * (f > 1235), pitch=88, hunch=0.5, crouch=0.3, hands=((-0.6, 1.3, 0.3), (0.6, 1.2 + 0.1 * math.sin(f * 1.1), 0.3)),
                 head_tilt=snapv(f, [(1195, 0), (1240, 30), (1250, -10)], 3))
        return (FLOORW[0], 0.15, FLOORW[2]), o
    if 1877 <= f < 1887:   # his mother's face splits back into the Skinwalker, still grinning
        o.update(yaw=yaw_to(LAUGH, JHIT), hunch=snapv(f, [(1877, 0.35), (1879, 0.6)], 3), crouch=0.4, hands=((-0.5, 1.2, 0.45), (0.55, 1.5, 0.4)), head_tilt=snapv(f, [(1877, -30), (1879, 10)], 3))
        return LAUGH, o
    if 1887 <= f < 2265:   # held by the throat, slammed through the floor, chopped in the hole
        if f < 1937:
            o.update(heldby='L', hunch=0.2, crouch=0.0, hands=((-0.35, 1.9, 0.45), (0.35, 1.95, 0.4)), pitch=snapv(f, [(1887, 0), (1925, -70)], 6), yaw=yaw_to(LAUGH, JGRAB))
            return LAUGH, o
        o.update(yaw=yaw_to(HOLE, JCHOP), pitch=-90, hunch=0.2, crouch=0.2, hands=((-0.6, 1.4 + 0.1 * math.sin(f * 0.9), 0.4), (0.6, 1.3, 0.4)), cuts=sum(1 for c in CHOPS if f >= c),
                 head_tilt=8 * math.sin(f * 0.7) * (f < 2245))
        if face_at(f) in ('you', 'mom'): return None
        o['yaw'] = 180; o['snaphead'] = [HOLE[0] + SX['boat'], -0.12, HOLE[2] + 0.3]
        return (HOLE[0], -0.2, HOLE[2] - 2.0), o
    if 2265 <= f < 2320:   # the skin dragged behind him by an ankle, then heaved into the lake
        if f < 2306: o.update(dragged=1, pitch=-90, yaw=0, hunch=0.1, crouch=0.0, hands=((-0.6, 1.9, 0.2), (0.6, 1.9, 0.2)), face='skull', cuts=12); return (0, 0.15, 0), o
        u = ramp(f, 2306, 2320); p = (lerp(0.8, SPLASH[0], u), lerp(1.3, -0.6, easein(u)) + 1.0 * math.sin(math.pi * u), lerp(6.0, SPLASH[2], u))
        o.update(pitch=-90 - 200 * u, yaw=90, hunch=0.1, crouch=0.0, hands=((-0.6, 1.9, 0.2), (0.6, 1.9, 0.2)), face='skull', cuts=12)
        return p, o
    if f >= 2497:          # alive at the treeline at sunrise
        o.update(yaw=180 + 8 * math.sin(f * 0.02), hunch=1.0, crouch=0.65, hands=((-0.32, 0.12, 0.6), (0.34, 0.12, 0.62)), face='smile',
                 head_tilt=snapv(f, [(2497, -30), (2600, -40), (2640, -25)], 5), head_turn=snapv(f, [(2497, 0), (2610, -15), (2650, 10)], 5))
        return SHORE, o
    return None
# ---- you (the stolen face) and his mother ----
def you(f):
    if 538 <= f < 833:
        o = {'yaw': 0, 'expr': pick(f, [(538, 'grin'), (675, 'neutral')]), 'stitch': 1, 'wide': 1 if f >= 675 else 0, 'L': 'hang', 'R': 'hang',
             'headTilt': snapv(f, [(538, 0), (600, 6), (705, 14), (790, 40), (812, 70)], 4), 'look': 0}
        if f >= 749: o['bknees'] = snapv(f, [(749, 0.0), (755, 1.0)], 4)
        return A('camper', o, YC, YOU)
    fc = face_at(f)
    if 2040 <= f < 2265 and fc == 'you':
        o = {'pose': 'lie', 'expr': 'shock', 'stitch': 1, 'blood': 1}
        return A('camper', o, (HOLE[0], -0.2, HOLE[2] + 1.6), YOU)
    return None
def mom(f):
    if 1258 <= f < 1526:
        if f < 1300:
            o = {'yaw': yaw_to(MOMS, JIN), 'expr': 'nervous', 'pose': 'crouch' if f < 1282 else None, 'headTilt': snapv(f, [(1258, 20), (1282, 0)], 4)}
            return A('mom', o, MOMS, MOM)
        p = path(f, [(1320, MOMS), (1400, MOMW)]); w = 1 if 1321 < f < 1399 else 0
        o = {'yaw': yaw_to(MOMS, JIN), 'expr': pick(f, [(1300, 'beam'), (1376, 'grin'), (1500, 'beam')]), 'talk': 1 if (1316 <= f < 1410) else 0, 'walk': w,
             'L': pick(f, [(1300, 'hang'), (1344, 'wave'), (1376, 'point'), (1410, 'hang')]), 'R': 'hang', 'headTilt': snapv(f, [(1300, 0), (1344, 12), (1376, -6), (1440, 8)], 5)}
        return A('mom', o, p, MOM)
    if 1526 <= f < 1877:   # still his mother, but her right arm turns into the Skinwalker's: the swipe, backs off, laughs with its smile
        if f < 1580: p = path(f, [(1526, MOMW), (1566, MOMW), (1580, SWIPEM)])
        elif f < 1712: p = path(f, [(1600, SWIPEM), (1640, LAUGH)])
        else: p = LAUGH
        hr = path(f, [(1552, (0.24, 0.3, 0.08)), (1562, (0.36, 0.95, 0.05)), (1570, (0.36, 0.98, 0.0)), (1575, (0.42, 1.02, -0.18)), (1582, (-0.3, 0.3, 0.48)),
                      (1604, (-0.28, 0.32, 0.45)), (1622, (0.32, 0.4, 0.22))], lambda u: smooth(u) if u > 0 else 0)
        y0 = yaw_to(MOMW, JIN)
        o = {'yaw': snapy(f, [(1526, y0), (1580, yaw_to(SWIPEM, JIN)), (1640, yaw_to(LAUGH, JHIT))], 5), 'claw': 1 if f >= 1556 else 0,
             'expr': pick(f, [(1526, 'grin'), (1712, 'neutral')]), 'walk': 1 if (1567 < f < 1579 or 1601 < f < 1639) else 0,
             'L': pick(f, [(1526, 'hang'), (1562, 'point'), (1600, 'hang')]), 'headTilt': snapv(f, [(1526, 0), (1562, -10), (1582, 8), (1640, 0)], 5)}
        if f >= 1552: o['handR'] = hr
        if f >= 1712:      # laughs with the Skinwalker's ear-to-ear smile: head thrown back, shoulders bobbing
            o['wide'] = 1; lb = abs(math.sin(f * 0.55)) if f < 1789 else 0.0
            o['headpitch'] = snapv(f, [(1712, 0), (1719, -38), (1789, -18), (1858, 12)], 4) - 6 * lb; o['squash'] = 0.05 * lb
        return A('mom', o, p, MOM)
    fc = face_at(f)
    if 2040 <= f < 2265 and fc == 'mom':
        return A('mom', {'pose': 'lie', 'expr': 'shock'}, (HOLE[0], -0.2, HOLE[2] + 1.95), MOM)
    return None
_RAW = {}
def raw_actors(f):
    if f not in _RAW:
        out = []; ox = SX['boat']
        for fn, who, sc in ((jason, 'jason', 0.65), (skin, 'skin', 0.65)):
            r = fn(f)
            if r: out.append(A(who, r[1], r[0], sc, ox))
        for fn in (you, mom):
            r = fn(f)
            if r: r = dict(r); r['x'] += ox; out.append(r)
        _RAW[f] = out
    return _RAW[f]
INB = 10      # in-between frames for any arm pose that would otherwise pop
def _jump(o0, o1):
    if o0.get('arms', 'hands') != o1.get('arms', 'hands'): return True
    h0, h1 = o0.get('hands'), o1.get('hands')
    if bool(h0) != bool(h1): return bool(h1)
    if not h0: return False
    return any(math.dist(p, q) > 0.1 for p, q in zip(h0, h1))
def actors(f, sid):
    out = []
    for a in raw_actors(f):
        if a['who'] in ('jason', 'skin'):
            for j in range(f, f - INB, -1):
                pa = next((b for b in raw_actors(j - 1) if b['who'] == a['who']), None) if j >= 1 else None
                ca = next((b for b in raw_actors(j) if b['who'] == a['who']), None)
                if not pa or not ca: break
                if _jump(pa['opts'], ca['opts']):
                    a = dict(a); o = dict(a['opts']); po = pa['opts']
                    o['arms_prev'] = po.get('arms', 'hands' if a['who'] == 'skin' else 'hang'); o['hands_prev'] = po.get('hands')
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
    ox = SX['boat']; o = {}; cards = []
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
    if f < 100: o['horn'] = smooth(ramp(f, 0, 90)); o['bubbles'] = W(HORN)
    elif f < 300: o['bubbles'] = W(HORN)
    o['door'] = 0.0 if f < 511 else (100.0 * back(ramp(f, 511, 518), 1.2) if f < 2406 else 100.0)
    if f < 2406 and (f < 486 or 2265 <= f): o['radio'] = 0.4 + 0.6 * abs(math.sin(f * 0.4)) if (89 <= f < 190 or 353 <= f < 450) else 0.15
    if f >= 1180: o['snap'] = (f - 1180) / 30.0
    if f >= 1937: o['hole'] = 1
    if 1937 <= f < 1985: o['splinters'] = {'pos': W((HOLE[0], 0.1, HOLE[2])), 't': (f - 1937) / 30.0}
    elif 1180 <= f < 1225: o['splinters'] = {'pos': W((WALLH[0] + 0.2, WALLH[1], WALLH[2])), 't': (f - 1180) / 30.0}
    if 1937 <= f < 2000: o['splash'] = {'pos': W((HOLE[0], -0.5, HOLE[2])), 't': (f - 1937) / 30.0, 'w': 0.7, 'rings': False}
    elif 2316 <= f < 2400: o['splash'] = {'pos': W(SPLASH), 't': (f - 2316) / 30.0, 'w': 1.4}
    if f >= 2290: o['trail'] = 1
    if f >= 1600: o['intrail'] = 0
    if f >= 2470: o['paws'] = min(14, int((f - 2470) / 2))
    # Jason's blood on the floor; the wounds
    pools = []
    if f >= 1600: pools.append([ox + JHIT[0], 0.0, JHIT[2] - 0.2, 0.15 + 0.3 * smooth(ramp(f, 1600, 1700))])
    if f >= 1966: pools.append([ox + HOLE[0] + 0.6, 0.0, HOLE[2] + 0.3, 0.2 + 0.4 * smooth(ramp(f, 1966, 2250))])
    if 1070 <= f < 1600: pools.append([ox + JIN[0] + 0.2, 0.0, JIN[2] + 0.1, 0.12 + 0.2 * smooth(ramp(f, 1070, 1200))])
    o['pool'] = pools[:3]
    ja = at('jason'); sa = at('skin')
    if 1068 <= f < 1120 and ja: o['blood'] = {'pos': [ja[0] + 0.25, ja[1] - 0.3, ja[2]], 't': (f - 1068) / 30.0, 'seed': 3, 'spd': 2.6, 'out': (0.5, 0.2, 0.3)}
    if 1580 <= f < 1650 and ja: o['blood'] = {'pos': [ja[0], ja[1] - 0.55, ja[2]], 't': (f - 1580) / 30.0, 'seed': 5, 'spd': 3.0, 'out': (-0.6, 0.1, -0.5)}
    for c in CHOPS:
        if c <= f < c + 22: o['blood'] = {'pos': W((HOLE[0], 0.2, HOLE[2])), 't': (f - c) / 30.0, 'seed': c % 7, 'spd': 1.5, 'out': (0.5, 0.2, 0.6)}
    # the skin's glinting eyes at the treeline
    if f >= 2497 and sa: o['glint'] = {'pos': [sa[0], sa[1] + 0.1, sa[2] - 0.4], 'e': 6}
    # cards
    tag('tag_voice', 145, 186, 0, 0.3, 0.8, 1.6, roll=-3)
    tag('name_jason', 192, 230, 0, -0.3, 0.86, 1.6, roll=3)
    tag('tag_vs', 233, 255, 0.0, 0.3, 0.42, 1.0, roll=-6)
    tag('name_skin', 260, 296, 0, -0.32, 0.9, 1.6, roll=-3)
    tag('tag_time', 300, 350, 0, 0.3, 0.7, 1.5)
    tag('tag_first', 1468, 1522, 0, -0.3, 0.9, 1.6, roll=3)
    tag('winner', 2336, 2402, 0, 0.3, 0.7, 1.0)
    tag('tag_fair', 2522, 2600, 0, 0.3, 0.75, 1.6, roll=-4)
    tag('tag_comment', 2662, 2696, 0, 0.3, 0.85, 1.6, roll=3)
    burst(512, 'fx_kick', W((0.0, 1.2, 3.0)), 1.0, 0.3, 12)
    burst(930, 'fx_whiff', W((0.0, 1.3, 0.9)), 0.9, 0.3, 10)
    burst(1047, 'fx_thud', ja and [ja[0], ja[1], ja[2]], 0.8, 0.4, 10)
    burst(1068, 'fx_bite', ja and [ja[0] + 0.3, ja[1] - 0.1, ja[2]], 0.8, 0.5, 14)
    burst(1180, 'fx_crash', W((WALLH[0] + 0.4, WALLH[1] + 0.9, WALLH[2] - 0.6)), 0.6, 0.4, 12)
    burst(1258, 'fx_crack', W((MOMS[0], 1.0, MOMS[2])), 0.9, 0.3, 10)
    burst(1580, 'fx_shred', ja and [ja[0], ja[1] - 0.5, ja[2]], 0.9, 0.5, 14)
    ma = at('mom')
    if ma: burst(1719, 'fx_haha', [ma[0] + 0.35, ma[1] + 0.45, ma[2]], 0.5, 0.4, 24)
    burst(1877, 'fx_crack', W((LAUGH[0], 1.3, LAUGH[2])), 0.9, 0.3, 10)
    burst(1898, 'fx_grab', ja and [ja[0] - 0.3, ja[1], ja[2] - 0.3], 0.7, 0.4, 10)
    burst(1937, 'fx_smash', W((HOLE[0], 0.4, HOLE[2])), 1.2, 0.3, 14)
    for c in CHOPS[:3]: burst(c, 'fx_hack', W((HOLE[0] + 0.2, 0.5, HOLE[2] + 0.2)), 0.7, 0.4, 10)
    burst(2318, 'fx_splash', W((SPLASH[0], 0.8, SPLASH[2])), 1.6, 0.3, 16)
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
