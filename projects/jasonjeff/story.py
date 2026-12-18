"""Jason vs Jeff the Killer (part 2): shot timeline -> data/frames.json for the Blender 3D driver.
Timed to work/voice_tight.wav (76.89 s; word times in work/words_aligned.json) -> 2310 frames @ 30 fps. World coords: three.js Y-up metres.
Sets: 'house' = the shower block (x 120; room x -3..3, z -3..3; stalls on the back wall (you hide in stall 1, x -2.1), door in the right wall
               at x 3, z 0 (kicked open in part 1), the smashed hole at z 1.1..2.1, lockers on the left wall, 096 dead on the floor);
      'lake'  = the lakeshore in the rain (x 360; shower block back door at (0, 6.0), mud path, fire pit (-1.6, -0.4), Dock 2 x 1.3..2.7 from z -2.4,
               Jeff's pines x -7..-3.4, lake z < -3.2).
Every clause gets a story action and a camera move. Bodies act pose-to-pose; camera, face, rain, fire and FX keep frames alive."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); TOTAL = 2310
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(f, a, b): return clamp((f - a) / float(b - a))
def smooth(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def easeout(t): t = clamp(t); return 1 - (1 - t) ** 3
def easein(t): t = clamp(t); return t * t * t
def back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def L3(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]
SX = {'house': 120, 'lake': 360}
YOU = 0.6; KY = 0.88 * YOU / 0.65        # your scale (Char3D and the halves)
HALF_YC = 0.24; CUTY = KY * (0.7 + HALF_YC)   # height of the waist cut while standing
JSC = 0.88                                # Jeff's rig scale
SHOTS = [  # id, first, last, set, dissolve frames into the next shot
    ('h01', 0, 38, 'house', 2), ('h02', 39, 95, 'house', 3), ('h03', 96, 140, 'house', 3), ('h03b', 141, 178, 'house', 2),
    ('h04', 179, 247, 'house', 0), ('h05', 248, 292, 'lake', 0),
    ('h06', 293, 332, 'house', 2), ('h07', 333, 375, 'house', 2), ('h08', 376, 410, 'house', 2), ('h08b', 411, 442, 'house', 3),
    ('h09', 443, 478, 'house', 2), ('h09b', 479, 514, 'house', 3), ('h10', 515, 556, 'house', 3), ('h10b', 557, 598, 'house', 2),
    ('h11', 599, 640, 'house', 2), ('h11b', 641, 680, 'house', 6), ('h12', 681, 714, 'lake', 3),
    ('l01', 715, 766, 'lake', 3), ('l02', 767, 803, 'lake', 3), ('l03', 804, 841, 'lake', 2), ('l04', 842, 878, 'lake', 3), ('l04b', 879, 914, 'lake', 3),
    ('l05', 915, 949, 'lake', 2), ('l06', 950, 993, 'lake', 2), ('l07', 994, 1049, 'lake', 3), ('l08', 1050, 1093, 'lake', 2), ('l09', 1094, 1137, 'lake', 2),
    ('l10', 1138, 1187, 'lake', 2), ('l11', 1188, 1236, 'lake', 2), ('l12', 1237, 1271, 'lake', 2), ('l12b', 1272, 1306, 'lake', 2),
    ('l13', 1307, 1360, 'lake', 2), ('l14', 1361, 1396, 'lake', 2), ('l15', 1397, 1430, 'lake', 2), ('l15b', 1431, 1463, 'lake', 2),
    ('l16', 1464, 1497, 'lake', 2), ('l17', 1498, 1535, 'lake', 2), ('l17b', 1536, 1578, 'lake', 2), ('l18', 1579, 1635, 'lake', 2),
    ('l19', 1636, 1683, 'lake', 2), ('l20', 1684, 1728, 'lake', 2), ('l21', 1729, 1780, 'lake', 2), ('l22', 1781, 1838, 'lake', 2),
    ('l23', 1839, 1874, 'lake', 2), ('l24', 1875, 1917, 'lake', 2), ('l25', 1918, 1956, 'lake', 2), ('l25b', 1957, 1995, 'lake', 2),
    ('l26', 1996, 2040, 'lake', 2), ('l27', 2041, 2069, 'lake', 2), ('l27b', 2070, 2098, 'lake', 2), ('l28', 2099, 2130, 'lake', 2),
    ('l28b', 2131, 2162, 'lake', 2), ('l29', 2163, 2211, 'lake', 2), ('l30', 2212, 2263, 'lake', 2), ('l31', 2264, 2309, 'lake', 0)]
SID = {s[0]: s for s in SHOTS}
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]
def K(f, t, az, el, d, fov=44, roll=0.0, ease='smooth', dy=-0.08): return (f, t, az, el, d, fov, roll, ease, dy)
def yaw_to(a, b): return math.degrees(math.atan2(b[0] - a[0], b[2] - a[2]))
def ylerp(a, b, u): d = (b - a + 180) % 360 - 180; return a + d * u
# ---- shower block marks (room-local) ----
S3 = (0.15, 0.0, -0.3); YS5 = -137.0                 # 096, dead on his back (part 1's last pose)
SCH = (0.49, 0.0, 0.06)                                # 096's chest (where the machete was)
JH0 = (0.95, 0.0, -0.55); YH0 = yaw_to(JH0, SCH)      # Jason over the body
YOUP = (-2.12, 0.0, -2.3)                              # you, crouched in stall 1
JD = (2.0, 0.0, 0.35)                                 # Jason blocking the door
RUN = [(293, (-2.0, 0.0, -1.6)), (318, (-0.6, 0.0, -1.3)), (345, (0.95, 0.0, -0.75)), (358, (1.5, 0.0, -0.45))]
YJD = yaw_to(JD, (1.3, 0, -0.6))
CUT = (1.5, CUTY, -0.45)
TOPL = (1.15, 0.17, 0.95)                               # your top half after it lands
LEGS = [(358, (1.5, 0.0, -0.45)), (378, (0.6, 0.0, -1.5)), (402, (-1.0, 0.0, -1.4)), (425, (-1.9, 0.0, -0.2)), (450, (-1.5, 0.0, 1.6)),
        (472, (0.3, 0.0, 2.2)), (488, (1.6, 0.0, 2.05)), (500, (2.45, 0.0, 1.6))]
LEGL = (2.25, 0.16, 1.5)
JT0 = (1.65, 0.0, 0.5); JLG = (2.55, 0.0, 1.0)          # Jason by your top half / by your legs
# ---- lake marks (lake-local) ----
FIRE = (-1.6, 0.0, -0.4)
JT = (-3.6, 0.0, -2.9)                                 # Jeff in the pines
JSM = (0.7, 0.0, -1.1)                                 # Jason stops here
DIRJ = ((JT[0] - JSM[0]), (JT[2] - JSM[2])); _n = math.hypot(*DIRJ); DIRJ = (DIRJ[0] / _n, DIRJ[1] / _n)
YJJ = yaw_to(JSM, JT)                                  # Jason facing the pines
JW = (-1.5, 0.0, -1.95)                                # Jeff's slow walk in
JF1 = (JSM[0] + DIRJ[0] * 0.72, 0.0, JSM[2] + DIRJ[1] * 0.72)   # Jeff stabbing range
YFJ = yaw_to(JF1, JSM)
JBK = (JSM[0] - DIRJ[0] * 0.7, 0.0, JSM[2] - DIRJ[1] * 0.7)   # behind Jason (knee slice)
TOPD = (1.75, 0.17, -0.2); LEGD = (1.15, 0.16, 0.55)   # where Jason drops your halves
YJF = yaw_to(JSM, FIRE)
ROLL = (-0.55, 0.0, -1.15)
LAND = (-1.0, 0.2, -0.75)
REL = (0.06, 0.63, -1.145)   # Jeff rig root as Jason's fist lets go (measured from the rig)
JF2 = (JSM[0] - 0.8, 0.0, JSM[2] - 0.03); YF2 = yaw_to(JF2, JSM); YJ2 = yaw_to(JSM, JF2)
JDEAD = (0.0, 0.0, -1.5)
CAM = {
  'h01': [K(0, 'jason', YH0 + 10, -14, 2.3, 48, 0, 'easeout'), K(20, 'jason', YH0 - 4, -10, 1.9, 44), K(38, 'jason', YH0 - 12, -6, 1.75, 42)],
  'h02': [K(39, ['jason', (0.6, 0.35, 0.3)], 30, 16, 3.0, 46, 0, 'easeout'), K(95, ['jason', (0.6, 0.35, 0.3)], 12, 20, 2.7, 44)],
  'h03': [K(96, 'camper', 8, 6, 2.3, 44, 0, 'easeout'), K(140, 'camper', -4, 3, 1.85, 42)],
  'h03b': [K(141, (0.2, 1.1, -0.7), 14, 24, 4.6, 50, 0, 'easeout'), K(178, (0.6, 1.15, -0.5), 4, 18, 4.2, 48)],
  'h04': [K(179, 'jason', YJD + 20, -16, 2.5, 44, 0, 'easeout'), K(222, 'jason', YJD + 8, -14, 2.0, 42), K(247, 'jason', YJD - 4, -12, 1.75, 40)],
  'h05': [K(248, 'jeff', 82, 2, 2.1, 44, 0, 'easeout'), K(292, 'jeff', 70, 0, 1.35, 40)],
  'h06': [K(293, 'camper', 8, 8, 2.6, 50, 0, 'easeout'), K(332, 'camper', -6, 10, 2.3, 48)],
  'h07': [K(333, ['camper', 'jason'], -96, 10, 2.6, 46, 0, 'easeout'), K(375, ['camper', 'jason'], -82, 14, 2.4, 46)],
  'h08': [K(376, ['jason', 'top'], -150, 10, 3.0, 48, 0, 'easeout'), K(410, ['jason', 'top'], -160, 14, 2.8, 46)],
  'h08b': [K(411, 'top', -60, 40, 1.5, 44, 0, 'easeout'), K(442, 'top', -70, 46, 1.2, 42)],
  'h09': [K(443, 'legs', 150, 14, 2.6, 48, 0, 'easeout'), K(478, 'legs', 160, 16, 2.4, 48)],
  'h09b': [K(479, ['legs', 'top'], -84, 14, 3.0, 48, 0, 'easeout'), K(514, ['legs', 'top'], -96, 18, 2.8, 46)],
  'h10': [K(515, 'top@0.25', -80, 40, 1.5, 44, 0, 'easeout'), K(556, 'top@0.3', -66, 34, 1.9, 44)],
  'h10b': [K(557, ['top', 'jason'], -40, 10, 2.4, 46, 0, 'easeout'), K(598, ['top', 'jason'], -54, 6, 2.2, 46)],
  'h11': [K(599, 'jason', -16, 12, 2.8, 48, 0, 'easeout'), K(640, 'jason', -30, 14, 2.6, 46)],
  'h11b': [K(641, 'jason', -64, 10, 3.0, 48, 0, 'easeout'), K(668, 'jason', -84, 8, 2.6, 46), K(680, (3.0, 1.3, 0.0), -90, 4, 1.4, 46, 0, 'easein')],
  'h12': [K(681, 'jason', 186, -2, 3.0, 48, 0, 'easeout'), K(714, 'jason', 176, -6, 3.4, 50)],
  'l01': [K(715, (0.0, 1.0, 3.2), 196, 30, 7.2, 48, 0, 'easeout'), K(766, (0.2, 1.0, 1.8), 206, 24, 5.6, 46)],
  'l02': [K(767, 'jason', 204, 4, 3.8, 46, 0, 'easeout'), K(803, 'jason', 194, 8, 3.0, 44)],
  'l03': [K(804, 'jason', 118, 4, 2.4, 44, 0, 'easeout'), K(841, 'jason', 106, 2, 1.8, 42)],
  'l04': [K(842, ['jason', (-3.6, 1.5, -2.9)], 70, 14, 6.2, 46, 0, 'easeout'), K(878, ['jason', (-3.6, 1.4, -2.9)], 66, 12, 5.4, 44)],
  'l04b': [K(879, 'top', 84, 16, 1.7, 46, 0, 'easeout'), K(914, 'top', 74, 12, 1.5, 44)],
  'l05': [K(915, (-3.35, 0.95, -2.75), 70, -6, 1.5, 44, 0, 'easeout'), K(949, 'jeff', 66, 0, 1.6, 42)],
  'l06': [K(950, 'jeff', 64, 2, 1.25, 40, 0, 'easeout'), K(993, 'jeff', 56, 0, 1.0, 38)],
  'l07': [K(994, 'jeff', 48, 1, 1.0, 36, 0, 'easeout'), K(1049, 'jeff', 40, 0, 0.9, 34)],
  'l08': [K(1050, 'jeff', 96, 8, 2.4, 46, 0, 'easeout'), K(1093, 'jeff', 84, 6, 2.1, 44)],
  'l09': [K(1094, ['jason', 'jeff'], -14, 10, 2.8, 46, 0, 'easeout'), K(1137, ['jason', 'jeff'], -24, 8, 2.5, 44)],
  'l10': [K(1138, ['jeff', 'jason'], 8, 6, 3.2, 48, 0, 'easeout'), K(1187, ['jeff', 'jason'], -6, 8, 2.6, 46)],
  'l11': [K(1188, ['jason', 'jeff'], -24, 6, 2.3, 46, 0, 'easeout'), K(1236, ['jason', 'jeff'], -34, 8, 2.0, 44)],
  'l12': [K(1237, (0.42, 1.35, -1.25), -2, 4, 2.0, 44, 0, 'easeout'), K(1271, (0.42, 1.35, -1.25), 8, 6, 1.8, 42)],
  'l12b': [K(1272, (0.42, 1.4, -1.25), -34, 10, 2.1, 44, 0, 'easeout'), K(1306, (0.42, 1.4, -1.25), -44, 8, 1.9, 42)],
  'l13': [K(1307, 'jason', -40, 6, 2.0, 42, 0, 'easeout'), K(1360, 'jason', -50, 8, 1.7, 40)],
  'l14': [K(1361, ['jason', 'jeff'], 12, 12, 3.4, 48, 0, 'easeout'), K(1396, ['jason', 'jeff'], 2, 14, 3.2, 48)],
  'l15': [K(1397, ['jeff', 'jason'], 62, 8, 2.9, 48, 0, 'easeout'), K(1430, ['jeff', 'jason'], 76, 10, 2.8, 48)],
  'l15b': [K(1431, (1.0, 0.6, -0.95), 205, 8, 2.0, 44, 0, 'easeout'), K(1463, 'jason', 212, 6, 2.6, 46)],
  'l16': [K(1464, 'jason', -74, -4, 2.5, 46, 0, 'easeout'), K(1497, 'jason', -86, -2, 2.1, 44)],
  'l17': [K(1498, 'jason@1.4', 28, 10, 2.8, 48, 0, 'easeout'), K(1535, 'jason@1.4', 16, 12, 2.4, 46)],
  'l17b': [K(1536, 'jason@1.5', 82, 18, 2.3, 46, 0, 'easeout'), K(1578, 'jason@1.5', 94, 16, 2.1, 44)],
  'l18': [K(1579, ['jason@1.3', (1.9, 0.3, -2.6)], 62, 22, 3.6, 46, 0, 'easeout'), K(1635, ['jason@1.3', (1.9, 0.3, -2.6)], 74, 16, 3.2, 46)],
  'l19': [K(1636, 'jason@1.4', -60, 6, 2.2, 46, 0, 'easeout'), K(1683, 'jason@1.5', -48, 8, 2.0, 44)],
  'l20': [K(1684, (-0.4, 1.3, -0.8), 6, 12, 5.8, 50, 0, 'easeout'), K(1712, (-0.9, 0.9, -0.6), -2, 14, 5.0, 50), K(1728, (-1.3, 0.7, -0.5), -6, 16, 4.4, 48)],
  'l21': [K(1729, ['jeff@0.4', (-1.0, 0.4, -0.75)], 40, 40, 3.4, 46, 0, 'easeout'), K(1780, ['jeff@0.4', (-1.0, 0.4, -0.75)], 50, 34, 3.0, 44)],
  'l22': [K(1781, ['jeff@0.4', (-0.9, 0.4, -0.9)], 60, 30, 3.4, 46, 0, 'easeout'), K(1815, ['jeff@0.5', (-0.55, 0.4, -1.15)], 52, 22, 3.0, 46), K(1838, 'jeff', 46, 12, 2.3, 44)],
  'l23': [K(1839, 'jeff', 70, 2, 1.7, 40, 0, 'easeout'), K(1874, 'jeff', 62, 0, 1.4, 38)],
  'l24': [K(1875, ['jeff', 'jason'], 6, 8, 2.8, 48, 0, 'easeout'), K(1917, ['jeff', 'jason'], -6, 8, 2.1, 46)],
  'l25': [K(1918, ['jason', 'jeff'], -22, 6, 2.0, 44, 0, 'easeout'), K(1956, ['jason', 'jeff'], -30, 4, 1.8, 42)],
  'l25b': [K(1957, (0.32, 1.6, -1.12), 14, 2, 1.15, 40, 0, 'easeout'), K(1995, (0.32, 1.62, -1.12), 26, 4, 1.4, 40)],
  'l26': [K(1996, ['jason', 'jeff'], 44, 4, 1.9, 42, 0, 'easeout'), K(2040, ['jason', 'jeff'], 36, 6, 1.8, 42)],
  'l27': [K(2041, 'jason@1.9', -40, -18, 2.6, 46, 0, 'easeout'), K(2069, 'jason@2.0', -46, -20, 2.4, 46)],
  'l27b': [K(2070, (0.15, 1.1, -1.1), 18, 10, 3.0, 48, 0, 'easeout'), K(2098, (-0.2, 0.6, -1.1), 8, 16, 2.8, 48)],
  'l28': [K(2099, (-1.05, 0.2, -1.45), 10, 60, 4.2, 44, 0, 'easeout'), K(2130, (-1.1, 0.2, -1.45), 18, 68, 3.7, 42)],
  'l28b': [K(2131, ['jason', (-1.0, 0.3, -1.45)], 150, 22, 3.2, 46, 0, 'easeout'), K(2162, ['jason', (-1.0, 0.3, -1.45)], 140, 18, 3.6, 46)],
  'l29': [K(2163, 'jason', -96, -10, 3.4, 48, 0, 'easeout'), K(2211, 'jason', -86, -8, 3.0, 46)],
  'l30': [K(2212, ['jason', 'top'], 40, 12, 3.3, 48, 0, 'easeout'), K(2263, ['jason', 'top'], 54, 10, 3.0, 46)],
  'l31': [K(2264, 'jason', 92, 2, 2.2, 44, 0, 'easeout'), K(2309, 'jason', 88, 0, 1.35, 40)],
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
OBST = {'house': [BX(-2.78, 0.3, 0.5, 4.3, 2.1), BX(0.0, 2.62, 2.6, 0.45, 0.6), BX(1.95, -2.78, 1.4, 0.5, 1.0)],
        'lake': [BX(0, 8.5, 7.0, 5.0, 3.6), BX(FIRE[0], FIRE[2], 1.4, 1.4, 0.5)] +
                [BX(x, z, 1.2, 1.2, 6.0, 0.15) for (x, z) in ((-4.0, -2.0), (-4.6, -4.4), (-5.6, -1.0), (-3.5, 0.6), (-6.4, -3.2), (-5.0, 1.8), (-7.2, 0.2), (-6.0, -5.6), (-4.2, 3.6), (-7.6, -2.4))]}
BOUND = {'lake': (-8.5, 8.5, -11.0, 7.0, 8.0)}
def _rot(v, pitch, yaw, roll=0.0):
    x, y, z = v
    r = math.radians(roll); x, y = x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)
    p = math.radians(pitch); y, z = y * math.cos(p) - z * math.sin(p), y * math.sin(p) + z * math.cos(p)
    w = math.radians(yaw); return (x * math.cos(w) + z * math.sin(w), y, -x * math.sin(w) + z * math.cos(w))
def head(a):
    o = a['opts']
    if a['who'] in ('jason', 'jeff'):
        sc = JSC if a['who'] == 'jeff' else 1.0
        d = _rot((0, sc * (1.85 - 0.18 * o.get('crouch', 0 if a['who'] == 'jason' else 0.2) - 0.44 * o.get('kneel', 0)), 0.05), o.get('pitch', 0), o.get('yaw', 0))
        return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    if a['who'] == 'shy': return (a['x'], 0.3, a['z'])
    if a['who'] == 'halves': return tophead(o) or botpt(o)
    if o.get('pose') == 'crouch': return (a['x'], a['y'] + 1.05 * a['s'] / 0.65, a['z'])
    return (a['x'], a['y'] + 1.3 * a['s'] / 0.65, a['z'])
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
                hp = head(a); ps.append((hp[0], hy if hy is not None else hp[1], hp[2]))
        if not ps: ps = [(ox, 1.2, 0)]
        if want_pts is not None: want_pts.extend(ps)
        return [sum(p[i] for p in ps) / len(ps) for i in range(3)]
    return [t[0] + ox, t[1], t[2]]
def campos(k, T):
    az, el = math.radians(k[2]), math.radians(k[3])
    return [T[0] + k[4] * math.sin(az) * math.cos(el), T[1] + k[4] * math.sin(el), T[2] + k[4] * math.cos(az) * math.cos(el)]
HITS = [(4, 0.04, 10), (358, 0.08, 16), (500, 0.04, 10), (624, 0.03, 8), (1190, 0.07, 14), (1237, 0.05, 8), (1253, 0.05, 8), (1272, 0.05, 6), (1278, 0.05, 6),
        (1285, 0.05, 6), (1292, 0.06, 10), (1381, 0.05, 12), (1440, 0.06, 12), (1476, 0.08, 14), (1512, 0.06, 10), (1540, 0.04, 6), (1552, 0.04, 6),
        (1564, 0.04, 6), (1672, 0.04, 8), (1712, 0.09, 16), (1940, 0.06, 12), (2075, 0.1, 18), (2092, 0.05, 10)]
def shake(f):
    a = 0.0
    for c, amp, ln in HITS:
        if c <= f < c + ln: a = max(a, amp * (1 - (f - c) / ln))
    return a
def house_clamp(p, T, ox, f):
    """Shower block walls: inside x -2.85..2.85, z -2.85..2.85, y < 2.85. The right wall can only be crossed through the open door
    (|z| < 0.4) or the smashed hole (z 1.1..2.1). The stalls (z < -1.9, x < 0.7) are entered only at stall 1's opening."""
    lx = p[0] - ox; tx = T[0] - ox
    lx = max(-2.72, lx)
    if tx < 2.95: lx = min(lx, 2.72)
    if 2.85 < lx < 3.4:
        gap = (abs(p[2]) < 0.4 and p[1] < 2.05) or (1.1 < p[2] < 2.1 and p[1] < 2.3)
        if not gap: lx = 2.72 if lx < 3.12 else 3.45
    if lx <= 2.85:
        p[2] = max(-2.75, min(2.75, p[2])); p[1] = max(0.18, min(p[1], 2.85))
        if p[2] < -1.82 and lx < 0.8 and not (-2.55 < lx < -1.78): p[2] = -1.82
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
        p[0] = ox + max(x0, min(x1, p[0] - ox)); p[2] = max(z0, min(z1, p[2])); p[1] = max(0.2, min(p[1], y1))
    for (bx0, bx1, bz0, bz1, h) in OBST[st]:
        lx = p[0] - ox
        if p[1] > h or not (bx0 < lx < bx1 and bz0 < p[2] < bz1): continue
        m_ = min((lx - bx0, 'x0'), (bx1 - lx, 'x1'), (p[2] - bz0, 'z0'), (bz1 - p[2], 'z1'))[1]
        if m_ == 'x0': p[0] = ox + bx0
        elif m_ == 'x1': p[0] = ox + bx1
        elif m_ == 'z0': p[2] = bz0
        else: p[2] = bz1
    for a in acts:
        if a['who'] in ('shy', 'halves') or abs(a['opts'].get('pitch', 0)) > 40: continue
        if p[1] > a['y'] + (2.6 if a['who'] in ('jason', 'jeff') else 1.2): continue
        dx, dz = p[0] - a['x'], p[2] - a['z']; dd = math.hypot(dx, dz); r_ = 0.55 if a['who'] != 'camper' else 0.45
        if dd < r_: k_ = r_ / max(dd, 1e-3); p[0] = a['x'] + dx * k_; p[2] = a['z'] + dz * k_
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
def snap3(f, keys, n=4):
    return tuple(snapv(f, [(k, v[i]) for k, v in keys], n) for i in range(3))
def heading(f, pts, d=3):
    p = path(f, pts, lin); q = path(f + d, pts, lin)
    return yaw_to(p, q) if math.hypot(q[0] - p[0], q[2] - p[2]) > 1e-3 else None
# ---- the shower block ----
def shy_house(f):
    if f > 680: return None
    return S3, {'yaw': YS5, 'pitch': -90, 'scream': 0, 'blood': 1.0, 'smask': 1, 'hunch': -0.08, 'arms': 'hang', 'head_tilt': 30, 'nosep': 1}
def camper_house(f):
    if f > 357: return None
    if f < 290:
        ex = pick(f, [(0, 'shock'), (110, 'nervous'), (150, 'shock'), (200, 'nervous'), (262, 'scared' if False else 'shock')])
        o = {'expr': ex, 'L': 'mouth' if 120 <= f < 200 else 'hang', 'R': 'hang', 'pose': 'crouch', 'yaw': 0,
             'look': snapv(f, [(0, 0.0), (100, 0.4), (130, -0.2), (160, 0.5)], 4)}
        return A('camper', o, YOUP, YOU)
    p = path(f, [(290, (-2.12, 0.0, -2.0))] + RUN, lin)
    y = heading(f, [(290, (-2.12, 0.0, -2.0))] + RUN) or 90
    o = {'expr': pick(f, [(290, 'shock'), (345, 'shock')]), 'L': 'up' if f >= 345 else 'hang', 'R': 'up' if f >= 345 else 'hang', 'walk': 1, 'yaw': y}
    return A('camper', o, p, YOU)
def halves_house(f):
    if f < 358: return None
    o = {}
    # top half: tumbles off the cut, lands on its back, then lies there while the guts spill; dragged by the collar from 624
    if f < 392:
        u = ramp(f, 358, 392); e = easeout(u)
        x = lerp(CUT[0], TOPL[0], e); z = lerp(CUT[2], TOPL[2], e); y = lerp(CUT[1] + 0.05, TOPL[1], u) + 0.75 * math.sin(math.pi * u)
        top = dict(pos=(x, y, z), yaw=lerp(70, -120, e), pitch=-260 * u, roll=40 * math.sin(math.pi * u), expr='shock', head=(0, 0, 0),
                   hands=((-0.4, 0.5, 0.1), (0.4, 0.55, 0.1)), guts=0.12 * u)
    else:
        bo = math.sin(math.pi * ramp(f, 392, 400)) * 0.05
        ex = pick(f, [(392, 'shock'), (420, 'shock'), (450, 'nervous'), (500, 'shock'), (540, 'nervous'), (575, 'shock'), (612, 'shock')])
        flail = 0.08 * math.sin(f * 0.9) if 392 <= f < 600 else 0.0
        top = dict(pos=(TOPL[0], TOPL[1] + bo, TOPL[2]), yaw=-120, pitch=-90, roll=0, expr=ex,
                   head=(snapv(f, [(392, 0), (420, -20), (455, 10), (500, -25), (540, 0)], 5), snapv(f, [(392, 0), (452, 30), (480, -30), (502, 20), (560, 0)], 5), 0),
                   hands=((-0.38, 0.35 + flail, 0.25), (0.38, 0.4 - flail, 0.25)) if f < 515 else ((-0.3, 0.15, 0.32), (0.32, 0.2, 0.3)),
                   guts=0.12 + 0.88 * smooth(ramp(f, 520, 590)))
        if f >= 624: top.update(pitch=-60, yaw=yaw_to(TOPL, JT0) + 180, hands=((-0.3, 0.6, 0.2), (0.3, 0.6, 0.2)))
    o['top'] = top
    if f >= 624: o['dragtop'] = 1
    # legs: keep running in a loop, smack into the wall by the hole, collapse
    if f < 500:
        p = path(f, LEGS, lin); y = heading(f, LEGS) or 0
        bot = dict(pos=(p[0], CUTY + 0.02 * abs(math.sin(f * 0.65)), p[2]), yaw=y, run=1.0, ph=f * 0.65)
    elif f < 512:
        u = ramp(f, 500, 512)
        bot = dict(pos=(lerp(2.45, LEGL[0], u), lerp(CUTY, LEGL[1], easein(u)), lerp(1.6, LEGL[2], u)), yaw=60, pitch=-85 * easein(u), run=0.4 * (1 - u), ph=f * 0.65, splay=u)
    else:
        kick = 0.6 * math.sin(f * 1.1) * (1 - ramp(f, 512, 560)) if f < 560 else 0.0
        bot = dict(pos=LEGL, yaw=60, pitch=-85, run=0.0, splay=1.0 - 0.3 * abs(kick))
        if f >= 650: bot.update(pitch=70, yaw=yaw_to(LEGL, JLG))
    o['bot'] = bot
    if f >= 650: o['dragbot'] = 1
    return A('halves', o, TOPL, YOU)
def jason_house(f):
    o = {'mask': 1, 'arms': 'hang', 'hunch': 0.14, 'blood': 0.9}
    if f < 96:      # yanks the machete out of 096's chest, straightens, looks around
        y = YH0
        sw = snapv(f, [(0, 1.0), (5, 0.2), (40, -0.1)], 4)
        o.update(yaw=y, arms='chop', swing=sw, crouch=snapv(f, [(0, 0.55), (6, 0.2), (40, 0.0)], 4), mach_drip=1,
                 head_tilt=snapv(f, [(0, 18), (8, 4), (50, -6)], 5), head_turn=snapv(f, [(0, 0), (62, -30), (82, -55)], 6))
        return JH0, o
    if f < 293:     # walks over to block the door, then stands like a wall
        p = path(f, [(150, JH0), (205, JD)]); y = snapy(f, [(96, YH0 - 55), (150, yaw_to(JH0, JD)), (205, YJD)], 6)
        o.update(yaw=y, walk=1 if 152 < f < 203 else 0, mach_drip=1, arms=pick(f, [(96, 'hang'), (230, 'raise'), (262, 'hang')]),
                 head_turn=snapv(f, [(96, 0), (125, -15), (179, 0)], 5), head_tilt=snapv(f, [(96, 0), (180, 10), (224, -8), (262, 6)], 5))
        return p, o
    if f < 400:     # the one swing: wind up as you run at the door, sweep through your waist, follow through
        y = snapy(f, [(293, YJD), (335, yaw_to(JD, CUT))], 6)
        if f < 349: arms, sw = 'swing', lerp(0.45, -0.05, smooth(ramp(f, 320, 347)))
        elif f < 359: arms, sw = 'swing', lerp(-0.05, 1.15, easein(ramp(f, 349, 358)))
        else: arms, sw = 'swing', lerp(1.15, 0.95, smooth(ramp(f, 359, 385)))
        o.update(yaw=y, arms=arms, swing=sw, crouch=snapv(f, [(293, 0.0), (333, 0.3), (358, 0.15)], 4), mach_drip=1, lean=0.12 if 352 <= f < 370 else 0.0,
                 head_tilt=snapv(f, [(293, 0), (340, 8)], 5))
        return JD, o
    if f < 599:     # watches your legs run off without you
        legp = path(min(f, 500), LEGS, lin) if f < 500 else LEGL
        y = snapy(f, [(400, yaw_to(JD, CUT)), (440, yaw_to(JD, TOPL)), (470, yaw_to(JD, (0.3, 0, 2.2))), (500, yaw_to(JD, LEGL)), (530, yaw_to(JD, TOPL))], 7)
        o.update(yaw=y, mach_drip=1, head_turn=snapv(f, [(400, 0), (452, -20), (478, 25), (502, 0)], 6), head_tilt=snapv(f, [(400, 0), (440, 16), (500, 6), (540, 18)], 5))
        return JD, o
    if f < 681:     # grabs your collar, picks up your legs by an ankle, hauls both out of the door
        pts = [(599, JD), (614, JT0), (632, JT0), (645, JLG), (656, JLG), (670, (2.7, 0.0, 0.1)), (681, (3.6, 0.0, 0.0))]
        p = path(f, pts)
        hd = heading(f, pts)
        if f < 614: y = yaw_to(JD, JT0)
        elif f < 632: y = yaw_to(JT0, TOPL)
        elif f < 645: y = yaw_to(JT0, JLG)
        elif f < 656: y = yaw_to(JLG, LEGL)
        else: y = 90
        y = snapy(f, [(599, yaw_to(JD, TOPL)), (603, yaw_to(JD, JT0)), (614, yaw_to(JT0, TOPL)), (632, yaw_to(JT0, JLG)), (645, yaw_to(JLG, LEGL)), (656, 90)], 5)
        walking = (603 < f < 613) or (633 < f < 644) or (657 < f)
        crouch = snapv(f, [(599, 0.0), (616, 0.75), (630, 0.0), (646, 0.7), (657, 0.0)], 5)
        hl = snap3(f, [(599, (-0.4, 0.62, 0.1)), (616, (-0.25, 0.35, 0.6)), (630, (-0.35, 0.55, 0.25))], 5)
        hr = snap3(f, [(599, (0.4, 0.62, 0.1)), (646, (0.25, 0.35, 0.6)), (657, (0.38, 0.6, -0.05))], 5)
        o.update(yaw=y, walk=1 if walking else 0, arms='hands', hands=(hl, hr), crouch=crouch, mach_drip=1, hunch=0.25,
                 head_tilt=snapv(f, [(599, 10), (616, 25), (632, 10), (660, 0)], 5))
        return p, o
    return None
# ---- the lakeshore ----
WALK = [(681, (0.0, 0.0, 5.85)), (712, (0.0, 0.0, 4.7)), (745, (-0.5, 0.0, 2.9)), (782, (-0.2, 0.0, 0.6)), (812, JSM)]
def jason_lake(f):
    o = {'mask': 1, 'arms': 'hang', 'hunch': 0.14, 'blood': 0.95, 'mach_drip': 1, 'wounds': sum(1 for c in STABS if f >= c), 'bwounds': sum(1 for c in BACKSTABS if f >= c)}
    if f < 248: return None
    if f < 681: return None
    if f < 842:     # walks out of the shower block dragging both halves, stops dead
        p = path(f, WALK, lin); hd = heading(f, WALK)
        y = hd if (hd is not None and f < 810) else snapy(f, [(810, yaw_to(WALK[-2][1], JSM)), (826, yaw_to(WALK[-2][1], JSM) - 25)], 5)
        o.update(yaw=y, walk=1 if f < 811 else 0, arms='hands', hands=((-0.3, 0.55, -0.25), (0.32, 0.55, -0.25)), hunch=0.2,
                 head_turn=snapv(f, [(681, 0), (760, -12), (790, 8), (812, 0), (826, -70)], 6), head_tilt=snapv(f, [(681, 6), (812, 0)], 5))
        return p, o
    if f < 1138:    # drops your halves, turns to the pines, waits
        y = snapy(f, [(842, yaw_to(WALK[-2][1], JSM) - 25), (850, YJJ)], 7)
        o.update(yaw=y, arms=pick(f, [(842, 'hang'), (1100, 'raise')]), head_tilt=snapv(f, [(842, 0), (900, 8), (1050, -4), (1100, 6)], 5),
                 head_turn=snapv(f, [(842, 0), (870, -8), (930, 6), (990, 0)], 6))
        return JSM, o
    if f < 1361:    # takes the stabs. doesn't look down.
        rec = sum(math.exp(-max(0, f - c) / 4.0) * (f >= c) for c in STABS)
        o.update(yaw=YJJ, arms=pick(f, [(1138, 'raise'), (1188, 'hang')]), lean=-0.06 * min(1.0, rec), crouch=0.05,
                 head_tilt=snapv(f, [(1138, 6), (1190, -2), (1307, 0)], 4), head_turn=snapv(f, [(1138, 0), (1330, 6)], 6), blood=1.0)
        return JSM, o
    if f < 1464:    # swings at Jeff, misses; the knee gets cut
        if f < 1371: arms, sw = 'swing', lerp(0.35, -0.05, smooth(ramp(f, 1361, 1370)))
        elif f < 1382: arms, sw = 'swing', lerp(-0.05, 1.15, easein(ramp(f, 1371, 1381)))
        else: arms, sw = 'swing', lerp(1.15, 0.9, smooth(ramp(f, 1382, 1410)))
        y = YJJ + L3s([(1361, (0, 0, 0)), (1370, (-30, 0, 0)), (1382, (22, 0, 0)), (1395, (25, 0, 0)), (1420, (0, 0, 0))], f)[0]
        o.update(yaw=y, arms=arms, swing=sw, lean=0.15 if 1376 <= f < 1395 else 0.0, head_tilt=snapv(f, [(1361, 0), (1410, 12)], 5),
                 head_turn=snapv(f, [(1361, 0), (1420, -40), (1440, -20)], 5), crouch=snapv(f, [(1361, 0.0), (1440, 0.25)], 3))
        return JSM, o
    if f < 1684:    # drops to one knee; Jeff rides his back stabbing; reaches back for the hood
        kn = snapv(f, [(1464, 0.25), (1476, 1.0)], 5)
        o.update(yaw=YJJ, kneel=kn, crouch=0.0, arms='hang', hunch=0.3 if f < 1640 else 0.2, head_tilt=snapv(f, [(1464, 10), (1478, 25), (1512, 8), (1600, 14), (1640, 0)], 4),
                 head_turn=snapv(f, [(1464, 0), (1540, -20), (1570, 15), (1640, -60)], 4), blood=1.0, nosep=1)
        if f >= 1640:
            o.update(arms='hands', handR=(0.42, 0.75, 0.25), grabhood='L')
        return JSM, o
    if f < 1729:    # stands, swings Jeff overhead by the hood, throws him into the fire
        kn = 1.0 - smooth(ramp(f, 1684, 1694)); y = snapy(f, [(1684, YJJ), (1694, YJF)], 8)
        hl = L3s([(1684, (-0.2, 1.95, -0.35)), (1690, (-0.2, 2.15, -0.3)), (1695, (-0.15, 2.5, 0.05)), (1699, (-0.25, 2.05, 0.6)), (1706, (-0.4, 1.2, 0.6)), (1718, (-0.42, 1.0, 0.4))], f)
        o.update(yaw=y, kneel=kn, arms='hands', hands=(hl, (0.42, 0.8, 0.2)), lean=L3s([(1684, (-0.1, 0, 0)), (1693, (-0.15, 0, 0)), (1700, (0.3, 0, 0)), (1716, (0.05, 0, 0))], f)[0],
                 head_tilt=snapv(f, [(1684, -10), (1700, 12)], 4), nosep=1, hoodhand='L')
        return JSM, o
    if f < 1875:    # watches him burn
        o.update(yaw=snapy(f, [(1729, YJF), (1800, yaw_to(JSM, ROLL))], 8), arms=pick(f, [(1729, 'hang'), (1840, 'raise')]),
                 head_tilt=snapv(f, [(1729, 6), (1800, 0)], 6), head_turn=snapv(f, [(1729, 0), (1781, 12), (1815, 0)], 6))
        return JSM, o
    if f < 2163:    # catches the knife bare-handed, pulls Jeff in, chops
        y = snapy(f, [(1875, yaw_to(JSM, ROLL)), (1900, YJ2)], 5)
        pull = smooth(ramp(f, 2000, 2018)) * 0.14
        cp = (-0.08, 1.5, 0.42 - pull)                       # the knife, caught in front of his throat
        hl = L3s([(1875, (-0.42, 0.62, 0.1)), (1928, (-0.4, 0.75, 0.15)), (1934, (-0.25, 1.35, 0.42)), (1939, cp)], f) if f < 1940 else cp
        if f < 2030: arms, sw = 'hands', 0.0
        elif f < 2066: arms, sw = 'chop', lerp(0.35, -0.2, smooth(ramp(f, 2030, 2058)))      # machete climbs up behind his head
        elif f < 2077: arms, sw = 'chop', lerp(-0.2, 1.05, easein(ramp(f, 2066, 2076)))
        else: arms, sw = 'chop', lerp(1.05, 0.85, smooth(ramp(f, 2077, 2100)))
        o['hands'] = (hl if f < 2078 else L3(cp, (-0.42, 0.7, 0.2), smooth(ramp(f, 2078, 2090))), (0.42, 0.7, 0.2))
        o.update(yaw=y, arms=arms, swing=sw, head_tilt=snapv(f, [(1875, 0), (1940, -6), (2000, 10), (2080, 18), (2140, 8)], 5),
                 lean=L3s([(1875, (0, 0, 0)), (1940, (-0.08, 0, 0)), (2000, (-0.02, 0, 0)), (2018, (0.1, 0, 0)), (2058, (-0.05, 0, 0)), (2074, (0.25, 0, 0)), (2100, (0.05, 0, 0))], f)[0])
        if f >= 2080: o['mach_drip'] = 1
        return JSM, o
    if f < 2212:    # Winner.
        o.update(yaw=snapy(f, [(2163, YJ2), (2176, -100)], 6), arms=pick(f, [(2163, 'hang'), (2185, 'raise'), (2200, 'hang')]),
                 head_tilt=snapv(f, [(2163, 10), (2185, -12), (2200, 0)], 5))
        return JSM, o
    # walks over to what's left of you, picks you up by the collar, stares into the camera
    pts = [(2212, JSM), (2240, (TOPD[0] - 0.45, 0.0, TOPD[2] - 0.15))]
    p = path(f, pts)
    y = snapy(f, [(2212, -100), (2216, yaw_to(JSM, TOPD)), (2241, yaw_to(pts[-1][1], TOPD)), (2262, 90)], 6)
    crouch = snapv(f, [(2212, 0.0), (2242, 0.7), (2256, 0.0)], 5)
    hl = snap3(f, [(2212, (-0.42, 0.62, 0.1)), (2242, (-0.2, 0.35, 0.6)), (2256, (-0.45, 1.05, 0.35))], 5)
    o.update(yaw=y, walk=1 if 2215 < f < 2240 else 0, arms='hands', hands=(hl, (0.4, 0.62, 0.1)), crouch=crouch,
             head_tilt=snapv(f, [(2212, 0), (2242, 20), (2262, 0)], 5), head_turn=snapv(f, [(2262, 0), (2280, 4)], 6))
    return p, o
STABS = [1190, 1237, 1253, 1272, 1278, 1285, 1292]
def thrust(f, hits, wind=7, back=7):
    """0 = arm cocked back, 1 = blade fully in. Wind-up eases back, the thrust accelerates in, holds a beat, then pulls out."""
    v = 0.0
    for c in hits:
        if c - wind <= f < c: v = max(v, easein(ramp(f, c - wind, c)))
        elif c <= f < c + 2: v = 1.0
        elif c + 2 <= f < c + 2 + back: v = max(v, 1.0 - smooth(ramp(f, c + 2, c + 2 + back)))
    return v
def L3s(keys, f):
    """Smooth (not snapped) interpolation through 3D keys [(frame, (x,y,z))]."""
    return path(f, keys, smooth)
BACKSTABS = [1528, 1540, 1552, 1564, 1576, 1588]
def jeff_lake(f):
    o = {'blood': 0.35, 'crouch': 0.2, 'hunch': 0.18}
    if 248 <= f < 293:   # the teaser: half behind a pine, grinning
        o.update(yaw=72, head_roll=snapv(f, [(248, 0), (262, -14), (280, 10)], 5), head_turn=snapv(f, [(248, 0), (270, -8)], 5),
                 arms='hands', hands=((-0.3, 0.75, 0.2), (0.34, 1.35, 0.35)))
        return (-3.55, 0.0, -2.75), o
    if f < 915: return None
    if f < 1138:    # steps out of the pines, tilts his head, creeps in
        p = path(f, [(915, (-3.9, 0.0, -3.0)), (930, (-3.3, 0.0, -2.8)), (1060, (-3.3, 0.0, -2.8)), (1085, (-2.1, 0.0, -2.9)), (1110, JW)])
        y = snapy(f, [(915, 70), (1060, yaw_to((-3.3, 0, -2.8), JW)), (1110, yaw_to(JW, JSM))], 8)
        o.update(yaw=y, walk=1 if (916 < f < 929 or 1061 < f < 1109) else 0, arms='hands',
                 hands=snap3(f, [(915, (-0.3, 0.75, 0.2)), (1094, (-0.4, 1.1, 0.35))], 5) and (snap3(f, [(915, (-0.3, 0.75, 0.2)), (1094, (-0.45, 1.15, 0.4))], 5),
                                                                                          snap3(f, [(915, (0.32, 0.95, 0.42)), (1094, (0.3, 1.9, 0.25))], 5)),
                 head_roll=snapv(f, [(915, 0), (950, -12), (994, 0), (1050, 18), (1094, -10)], 6), head_tilt=snapv(f, [(915, 0), (994, -6), (1094, 8)], 5),
                 lean=snapv(f, [(1094, 0.0), (1100, 0.3), (1126, 0.1)], 5), crouch=snapv(f, [(915, 0.2), (1094, 0.35)], 5))
        return p, o
    if f < 1188:    # charges
        p = path(f, [(1138, JW), (1186, JF1)], easein)
        o.update(yaw=yaw_to(JW, JSM), run=1, crouch=0.3, hunch=0.35, arms='hands', hands=((-0.4, 1.0, 0.3), (0.32, 1.75, 0.2)))
        return p, o
    if f < 1361:    # stab, stab, stab... six times
        wind = [7, 7, 7, 4, 4, 4, 4]; u = 0.0
        for c, w in zip(STABS, wind): u = max(u, thrust(f, [c], w, 4 if w == 4 else 8))
        if f >= 1300: u = 1.0 if f < 1306 else 1.0 - smooth(ramp(f, 1306, 1320)) * 0.6
        nxt = min([c for c in STABS if c + 6 >= f] or [STABS[-1]])
        d_ = 0.34 * (1 - u)
        o.update(yaw=YFJ, crouch=0.3, hunch=0.3 + 0.12 * u, lean=0.12 * u - 0.05 * (1 - u), stabto=d_, stab_h=0.03 * (STABS.index(nxt) % 3), handL=(-0.4, 1.05, 0.35), knife_drip=1,
                 head_roll=snapv(f, [(1188, 0), (1237, 10), (1272, -10), (1307, 20), (1333, -8)], 4), head_tilt=snapv(f, [(1188, 0), (1307, -18)], 5),
                 blood=0.5)
        return JF1, o
    if f < 1498:    # ducks the swing, scuttles round behind, slices the back of the knee
        a0 = math.atan2(DIRJ[1], DIRJ[0]); SIDE = (JSM[0] + DIRJ[1] * 0.8, 0.0, JSM[2] - DIRJ[0] * 0.8)
        pts = [(1361, JF1), (1400, JF1)] + [(1400 + 5 * i, (JSM[0] + math.cos(a0 - math.pi * i / 6) * (0.8 if i < 6 else 0.7), 0.0, JSM[2] + math.sin(a0 - math.pi * i / 6) * (0.8 if i < 6 else 0.7))) for i in range(1, 7)]
        p = path(f, pts)
        y = snapy(f, [(1361, YFJ), (1401, yaw_to(JF1, SIDE)), (1418, yaw_to(SIDE, JBK)), (1431, yaw_to(JBK, JSM))], 4)
        cr = snapv(f, [(1361, 0.3), (1369, 1.0), (1400, 0.8), (1432, 1.0), (1450, 0.6)], 3)
        kn = snapv(f, [(1361, 0.0), (1369, 0.85), (1398, 0.0), (1434, 0.6), (1452, 0.0)], 3)
        hr = L3s([(1361, (0.32, 1.4, 0.3)), (1368, (0.35, 0.95, 0.25)), (1404, (0.35, 0.9, 0.2)), (1430, (0.5, 0.95, -0.05)), (1436, (0.62, 0.85, -0.2)), (1441, (0.05, 0.55, 0.65)), (1446, (-0.4, 0.6, 0.35)), (1460, (-0.35, 0.7, 0.2))], f)
        o.update(yaw=y, crouch=cr, kneel=kn, hunch=0.5, walk=1 if 1401 < f < 1429 else 0, arms='hands', hands=((-0.45, 0.8, 0.3), hr), knife_drip=1,
                 head_roll=snapv(f, [(1361, 0), (1404, 15), (1440, -12)], 4))
        return p, o
    if f < 1636:    # leaps on Jason's back, stabbing and stabbing
        if f < 1512:
            u = ramp(f, 1498, 1512); p0 = JBK; p1 = (JSM[0] - DIRJ[0] * 0.5, 0.0, JSM[2] - DIRJ[1] * 0.5)
            p = (lerp(p0[0], p1[0], u), 0.9 * math.sin(math.pi * u) * (1 - u) + 0.3 * u, lerp(p0[2], p1[2], u))
            o.update(yaw=YJJ, crouch=lerp(0.9, 0.35, u), hunch=0.4, arms='hands', hands=((-0.4, 1.4, 0.5), (0.3, 2.0, 0.2)), kick=0.0)
            return p, o
        hit = 0.0
        for c in BACKSTABS:
            if c - 6 <= f < c + 5: hit = 1.0 - abs(f - c) / 6.0 if f < c else 1.0 - (f - c) / 5.0
        u = thrust(f, BACKSTABS, 6, 5); down = u > 0.6
        hr = L3(( 0.3, 2.05, 0.05), (0.18, 1.05, 0.42), u)
        o.update(yaw=YJJ, onback=1, back_d=0.5, back_h=-0.34, crouch=0.35, hunch=0.3, arms='hands', hands=((-0.35, 1.25, 0.55), hr), kick=0.0,
                 head_roll=snapv(f, [(1512, 0), (1540, 14), (1576, -14), (1610, 8)], 3), lean=0.25 * u, knife_drip=1, blood=0.7)
        if f >= 1600: o.update(hands=((-0.35, 1.25, 0.45), L3((0.18, 1.05, 0.42), (0.3, 2.05, 0.05), smooth(ramp(f, 1600, 1612)))), lean=0.0)
        return (JSM[0] - DIRJ[0] * 0.34, 0.3, JSM[2] - DIRJ[1] * 0.34), o
    if f < 1699:    # grabbed by the hood, hauled up and over
        o.update(yaw=YJJ if f < 1684 else YJJ + (((YJF + 180 - YJJ) + 180) % 360 - 180) * smooth(ramp(f, 1684, 1694)), crouch=0.5, hunch=0.3, arms='hands', hooded=1 if f >= 1672 else 0,
                 onback=1 if f < 1672 else 0, back_d=0.5, back_h=-0.34, hands=((-0.6, 1.4, 0.3), (0.6, 1.5, 0.2)), kick=1.0 * (f >= 1672), blood=0.7,
                 head_roll=snapv(f, [(1636, 0), (1672, 20)], 3))
        return (JSM[0] - DIRJ[0] * 0.34, 0.3, JSM[2] - DIRJ[1] * 0.34), o
    if f < 1781:    # flies into the campfire (released from Jason's fist at REL); the hoodie goes up
        if f < 1712:
            u = ramp(f, 1698, 1712); p0 = REL; p1 = (LAND[0], 0.35, LAND[2])
            p = (lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u) + 0.15 * math.sin(math.pi * u), lerp(p0[2], p1[2], u))
            o.update(yaw=YJF + 180, pitch=-90 * smooth(u), roll=25 * math.sin(math.pi * u), crouch=0.5, arms='hands', hands=((-0.7, 1.6, 0.0), (0.7, 1.7, 0.1)), kick=1.0, blood=0.7)
            return p, o
        fl = math.sin(f * 0.8)
        o.update(yaw=YJF + 180, pitch=-90, crouch=0.6, arms='hands', hands=((-0.6, 1.7 + 0.2 * fl, 0.4), (0.6, 1.7 - 0.2 * fl, 0.4)), kick=0.6 + 0.4 * fl,
                 burn=smooth(ramp(f, 1714, 1740)), smoke=0.6, blood=0.7, nosep=1, head_roll=12 * math.sin(f * 0.5))
        return LAND, o
    if f < 1875:    # rolls out, smoking, sits up, still smiling, gets up
        if f < 1815:
            u = ramp(f, 1791, 1815); p = (lerp(LAND[0], ROLL[0], smooth(u)), 0.2, lerp(LAND[2], ROLL[2], smooth(u)))
            o.update(yaw=yaw_to(FIRE, ROLL) + 90 + 30 * math.sin(f * 0.6), pitch=-90, crouch=0.6, arms='hands', hands=((-0.3, 1.6, 0.3), (0.3, 1.6, 0.3)),
                     burn=lerp(1.0, 0.25, u), smoke=1.0, blood=0.7, nosep=1)
            return p, o
        u = ramp(f, 1815, 1830)
        o.update(yaw=yaw_to(ROLL, JSM), pitch=-70 * (1 - smooth(u)), crouch=snapv(f, [(1815, 1.0), (1850, 0.6)], 6), hunch=0.4, burn=0.18 * (1 - ramp(f, 1830, 1874)),
                 smoke=lerp(1.0, 0.6, ramp(f, 1815, 1874)), arms='hands', hands=((-0.45, 0.7, 0.3), (0.35, 1.2, 0.4)), blood=0.75,
                 head_roll=snapv(f, [(1830, 0), (1845, -16), (1862, 10)], 5), head_tilt=snapv(f, [(1830, 0), (1851, -8)], 5))
        return ROLL, o
    if f < 2099:    # lunges for the throat; the knife gets caught; pulled in; the chop
        if f < 1940:
            u = ramp(f, 1894, 1932); e = 1 - (1 - u) ** 2
            p = (lerp(ROLL[0], JF2[0], e), 0.12 * math.sin(math.pi * u) if 1894 <= f else 0.0, lerp(ROLL[2], JF2[2], e))
            hr = L3s([(1875, (0.35, 1.2, 0.4)), (1890, (0.4, 1.95, -0.25)), (1898, (0.38, 2.0, -0.15)), (1926, (0.14, 1.78, 0.4)), (1940, (0.1, 1.72, 0.46))], f)
            cr = L3s([(1875, (0.6, 0, 0)), (1892, (1.0, 0, 0)), (1900, (0.25, 0, 0)), (1930, (0.15, 0, 0))], f)[0]
            o.update(yaw=YF2, run=1 if 1896 <= f < 1928 else 0, crouch=cr, hunch=0.35 + 0.15 * (f >= 1896), lean=0.25 * u * (1 - u) * 4 if f >= 1894 else 0.0,
                     arms='hands', hands=((-0.45, 1.2, 0.4), hr), smoke=0.5, blood=0.75, head_roll=snapv(f, [(1875, 0), (1900, -10)], 5))
            return p, o
        if f < 2078:
            pull = smooth(ramp(f, 2000, 2018)) * 0.14
            p = (JF2[0] + pull, 0.0, JF2[2])
            wr = 0.04 * math.sin(f * 1.7) * (f < 2000)
            o.update(yaw=YF2, crouch=0.15, hunch=0.2, arms='hands', hands=((-0.4, 1.25, 0.35), (0.1 + wr, 1.72, 0.46 + 0.03 * math.sin(f * 1.3))), smoke=0.4, blood=0.75, lean=0.1 + 0.05 * math.sin(f * 0.9),
                     head_roll=snapv(f, [(1915, 0), (1945, 14), (2000, -6), (2041, 10)], 4), head_tilt=snapv(f, [(1915, 0), (2041, 14)], 5))
            return p, o
        # cut clean through: the top half slides off backwards and flops down a step away, the legs buckle where he stood
        u = ramp(f, 2076, 2094); ut = easeout(u)
        p = (lerp(JF2[0] + 0.14, JDEAD[0] - 0.5, ut), 0.25 * math.sin(math.pi * u), lerp(JF2[2], JDEAD[2] + 0.08, ut))
        ub = ramp(f, 2078, 2098)
        sp = {'pos': (lerp(JF2[0] + 0.14, JDEAD[0], ub), 0.0, lerp(JF2[2], JDEAD[2], ub)), 'yaw': YF2, 'kneel': min(1.0, ub * 2.2), 'crouch': 0.3, 'pitch': -90 * easein(ramp(f, 2086, 2098))}
        o.update(yaw=YF2 - 30 * ut, pitch=-95 * easein(u), crouch=0.2, arms='hands', hands=((-0.6, 1.5, 0.2), (0.6, 1.45, 0.25)), dead=1, blood=1.0, smoke=0.25, nosep=1, noknife=1,
                 head_roll=20 * u, split=sp)
        return p, o
    tw = 0.5 * math.exp(-max(0, f - 2098) / 18.0) * math.sin(f * 1.4)   # the legs twitch a few times
    o.update(yaw=YF2 - 30, pitch=-95, crouch=0.2, arms='hands', hands=((-0.65, 1.3, 0.1), (0.6, 1.25, 0.1)), dead=1, blood=1.0, smoke=0.15, nosep=1, noknife=1, head_roll=20,
             split={'pos': JDEAD, 'yaw': YF2, 'kneel': 1.0, 'crouch': 0.3, 'pitch': -90, 'kick': max(0.0, tw)})
    return (JDEAD[0] - 0.5, 0.0, JDEAD[2] + 0.08), o
def halves_lake(f):
    if f < 681: return None
    o = {}
    if f < 842:    # dragged along by Jason: collar in his left fist, ankle in his right
        o['top'] = dict(pos=(0, 0.3, 0), yaw=0, pitch=-60, expr=pick(f, [(681, 'shock'), (740, 'nervous'), (812, 'shock')]), guts=0.6,
                        hands=((-0.35, 0.35, 0.2), (0.35, 0.35, 0.2)), head=(snapv(f, [(681, 0), (760, -20), (812, 10)], 5), snapv(f, [(681, 0), (790, 25), (826, -30)], 5), 0))
        o['bot'] = dict(pos=(0, 0.3, 0), yaw=0, pitch=70, splay=1.0)
        o['dragtop'] = 1; o['dragbot'] = 1
        p = path(f, WALK, lin); hd = heading(f, WALK) or 180
        o['top']['yaw'] = hd + 180; o['bot']['yaw'] = hd + 180
        return A('halves', o, p, YOU)
    # dropped: top half lies watching the fight; legs twitch nearby
    if f < 2245:
        ex = pick(f, [(842, 'shock'), (870, 'nervous'), (915, 'shock'), (1000, 'nervous'), (1190, 'shock'), (1250, 'nervous'), (1380, 'shock'), (1476, 'nervous'),
                      (1579, 'shock'), (1712, 'shock'), (1800, 'nervous'), (1940, 'shock'), (2075, 'shock'), (2120, 'nervous'), (2163, 'shock'), (2212, 'nervous')])
        hy = snapv(f, [(842, 0), (870, -60), (1138, -40), (1700, -70), (1800, -55), (2099, -40), (2212, 10)], 6)
        o['top'] = dict(pos=TOPD, yaw=180 + 15, pitch=-75, expr=ex, guts=0.85, head=(snapv(f, [(842, 0), (1190, -10), (1476, 10), (2075, -15)], 5), hy, 0),
                        hands=((-0.38, 0.45, 0.2), (0.4, 0.55 + 0.1 * math.sin(f * 0.15), 0.25)))
    else:          # picked up by the collar again
        o['top'] = dict(pos=TOPD, yaw=180, pitch=-30, expr='nervous', guts=0.85, head=(0, snapv(f, [(2245, 0), (2264, 40)], 6), 0), hands=((-0.35, 0.3, 0.25), (0.35, 0.3, 0.25)))
        o['dragtop'] = 1
    tw = 0.25 * math.sin(f * 0.7) if (f % 120) < 30 else 0.0
    o['bot'] = dict(pos=LEGD, yaw=-30, pitch=-85, splay=1.0 - abs(tw))
    return A('halves', o, TOPD, YOU)
def actors(f, sid):
    out = []; st = SID[sid][3]; ox = SX[st]
    if st == 'house':
        c = camper_house(f)
        if c: c = dict(c); c['x'] += ox; out.append(c)
        j = jason_house(f)
        if j: out.append(A('jason', j[1], j[0], 0.65, ox))
        s = shy_house(f)
        if s: out.append(A('shy', s[1], s[0], 0.65, ox))
        h = halves_house(f)
        if h: h = dict(h); h['x'] += ox; _shift_halves(h, ox); out.append(h)
        return out
    j = jason_lake(f)
    if j: out.append(A('jason', j[1], j[0], 0.65, ox))
    jf = jeff_lake(f)
    if jf:
        a_ = A('jeff', dict(jf[1]), jf[0], 0.65, ox)
        if a_['opts'].get('split'):
            sp = dict(a_['opts']['split']); q = sp['pos']; sp['pos'] = [q[0] + ox, q[1], q[2]]; a_['opts']['split'] = sp
        out.append(a_)
    h = halves_lake(f)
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
BLOODEV = {'house': [(4, 'chest', 2.2, 0), (358, 'cut', 3.0, 1), (360, 'cut2', 2.4, 2)],
           'lake': [(1190, 'stab', 2.0, 3), (1237, 'stab', 2.0, 4), (1253, 'stab', 2.2, 5), (1272, 'stab', 2.2, 6), (1285, 'stab', 2.4, 7), (1440, 'knee', 2.4, 8),
                    (1528, 'back', 2.6, 9), (1552, 'back', 2.8, 10), (1576, 'back', 3.0, 11), (1588, 'dock', 3.4, 12), (1940, 'hand', 1.4, 13), (2075, 'chop', 3.4, 14), (2096, 'gap', 2.2, 15)]}
def fx(f, sid, Cm):
    st = SID[sid][3]; ox = SX[st]; o = {}; cards = []
    acts = actors(f, sid)
    def at(who, h=None):
        if who in ('top', 'legs'):
            a = next((a for a in acts if a['who'] == 'halves'), None)
            if not a: return None
            hp = tophead(a['opts']) if who == 'top' else botpt(a['opts'])
            return hp and [hp[0], hp[1] if h is None else h, hp[2]]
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
    ev = None
    for c, kind, spd, sd in BLOODEV[st]:
        if c <= f < c + 48: ev = (c, kind, spd, sd)
    if st == 'house':
        o['door'] = 1.06; o['wallbreak'] = 9.0; o['bset'] = 1.0; o['dent'] = {'2': 1.5, '3': 1.5, '4': 1.5}; o['piperip'] = 1
        o['water'] = {'pos': [ox + 1.43, 2.05, -2.85], 'dir': (0.25, 0, 1.0)}; o['pipeat'] = [ox + 0.75, 0.05, -0.85, (0, 60, 0)]
        o['flicker'] = 0.9 if 356 <= f < 368 else (0.5 if 500 <= f < 506 else 0.0)
        o['cwhip'] = pop(f, 290, 12)
        if f >= 360:
            r1 = 0.18 + 0.5 * smooth(ramp(f, 392, 590)); r2 = 0.12 + 0.25 * smooth(ramp(f, 512, 600))
            pools = [[ox + TOPL[0] - 0.25, 0.0, TOPL[2] - 0.05, r1], [ox + LEGL[0] - 0.2, 0.0, LEGL[2], r2]]
            if f < 624: o['pool'] = pools
            else: o['pool'] = pools
        if ev:
            c, kind, spd, sd = ev
            if kind == 'chest': p = [ox + SCH[0], 0.4, SCH[2]]; out_ = (0.0, 0.8, 0.0)
            elif kind == 'cut': p = [ox + CUT[0], CUT[1], CUT[2]]; out_ = (0.4, 0.5, 0.6)
            else: p = [ox + CUT[0] + 0.2, CUT[1] - 0.1, CUT[2] + 0.2]; out_ = (0.6, 0.2, 0.8)
            o['blood'] = {'pos': p, 't': (f - c) / 30.0, 'seed': sd, 'spd': spd, 'out': out_}
        ja = at('jason')
        burst(4, 'fx_shlick', [ox + SCH[0], 0.8, SCH[2]], 0.7, 0.3, 12)
        tag('name_jason', 184, 240, 0, -0.3, 0.86, 1.6, roll=3)
        tag('tag_vs', 224, 247, 0.0, 0.3, 0.42, 1.0, roll=-6)
        burst(358, 'fx_slice', [ox + CUT[0], CUT[1] + 0.25, CUT[2]], 0.9, 0.4, 14)
        burst(500, 'fx_bonk' if False else 'fx_thud', [ox + 2.55, 1.0, 1.6], 0.7, 0.2)
        burst(540, 'fx_squish', [ox + TOPL[0] - 0.4, 0.45, TOPL[2]], 0.6, 0.2)
        burst(624, 'fx_grab', [ox + TOPL[0], 0.9, TOPL[2]], 0.6, 0.2)
        if 248 <= f < 293: pass
    if st == 'lake':
        o['sbdoor'] = 1.0
        o['fireflare'] = max(math.exp(-max(0, f - 1712) / 14.0) * (f >= 1712), 0.0)
        o['dockblood'] = smooth(ramp(f, 1585, 1630)) if f >= 1585 else 0.0
        pools = []
        if f >= 1192: pools.append([ox + JSM[0] + 0.15, 0.0, JSM[2] - 0.1, 0.12 + 0.28 * smooth(ramp(f, 1192, 1640))])
        if f >= 2080: pools.append([ox + JDEAD[0] - 1.05, 0.0, JDEAD[2] + 0.04, 0.2 + 0.6 * smooth(ramp(f, 2080, 2200))]); pools.append([ox + JDEAD[0] - 0.75, 0.0, JDEAD[2], 0.12 + 0.3 * smooth(ramp(f, 2085, 2180))])
        if f >= 842: pools.append([ox + TOPD[0] + 0.25, 0.0, TOPD[2] + 0.1, 0.35])
        o['pool'] = pools
        if ev:
            c, kind, spd, sd = ev; ja = at('jason'); jf = at('jeff')
            if kind == 'stab': p = [ox + JSM[0] + DIRJ[0] * 0.25, 1.3, JSM[2] + DIRJ[1] * 0.25]; out_ = (DIRJ[0] * 0.6, 0.3, DIRJ[1] * 0.6)
            elif kind == 'knee': p = [ox + JSM[0] - DIRJ[0] * 0.15, 0.55, JSM[2] - DIRJ[1] * 0.15]; out_ = (-DIRJ[0] * 0.6, 0.2, -DIRJ[1] * 0.6)
            elif kind in ('back', 'dock'): p = [ox + JSM[0] - DIRJ[0] * 0.25, 1.25, JSM[2] - DIRJ[1] * 0.25]; out_ = (0.7, 0.45, -0.6)
            elif kind == 'hand': p = [ox + JSM[0] + DIRJ[0] * 0.4, 1.6, JSM[2]]; out_ = (0, 0.1, 0)
            elif kind == 'gap': p = [ox + JDEAD[0] - 1.0, 0.25, JDEAD[2]]; out_ = (0.0, 0.9, 0.2)
            else: p = [ox + JF2[0] + 0.15, 1.0, JF2[2]]; out_ = (-0.6, 0.6, 0.0)
            o['blood'] = {'pos': p, 't': (f - c) / 30.0, 'seed': sd, 'spd': spd, 'out': out_}
        tag('name_jeff', 254, 290, 0, -0.32, 0.86, 1.6, roll=-3)
        tag('tag_time', 720, 764, 0, 0.3, 0.7, 1.5)
        tag('name_jeff', 1056, 1092, 0, -0.32, 0.86, 1.6, roll=3)
        tag('tag_x6', 1285, 1306, 0.22, 0.24, 0.42, 1.0, roll=-8)
        tag('winner', 2166, 2210, 0, 0.3, 0.7, 1.0)
        jf = at('jeff'); ja = at('jason')
        burst(866, 'fx_giggle', [ox - 3.6, 1.8, -2.9], 0.9, 0.1, 16)
        burst(890, 'fx_giggle', [ox - 4.2, 1.3, -2.2], 0.7, 0.1, 14)
        for c in STABS[:3] + [STABS[3], STABS[5]]:
            burst(c, 'fx_stab', [ox + JSM[0] + DIRJ[0] * 0.3, 1.45, JSM[2] + DIRJ[1] * 0.3], 0.6, 0.4, 8)
        burst(1381, 'fx_whump' if False else 'fx_slash', [ox + JSM[0] + DIRJ[0] * 0.6, 1.3, JSM[2] + DIRJ[1] * 0.6], 0.7, 0.3)
        burst(1440, 'fx_slice', [ox + JSM[0] - DIRJ[0] * 0.2, 0.6, JSM[2] - DIRJ[1] * 0.2], 0.7, 0.3)
        burst(1476, 'fx_thud', [ox + JSM[0], 0.4, JSM[2]], 0.7, 0.3)
        for c in BACKSTABS[::2]: burst(c, 'fx_shnk', [ox + JSM[0] - DIRJ[0] * 0.2, 1.6, JSM[2] - DIRJ[1] * 0.2], 0.55, 0.4, 8)
        burst(1672, 'fx_grab', ja and [ja[0], ja[1] + 0.3, ja[2]], 0.6, 0.4)
        burst(1712, 'fx_whump', [ox + FIRE[0], 0.9, FIRE[2]], 0.9, 0.3, 14)
        burst(1736, 'fx_fwoosh', [ox + FIRE[0], 1.3, FIRE[2]], 0.9, 0.3, 16)
        burst(1940, 'fx_catch', [ox + JSM[0] - 0.35, 2.05, JSM[2]], 0.5, 0.4)
        burst(2075, 'fx_chop', [ox + JF2[0] + 0.15, 1.6, JF2[2]], 1.0, 0.6, 14)
        if 2075 <= f < 2093:
            k = 1.0 - smooth(ramp(f, 2082, 2093))
            if k > 0.01: cards.append(hud('fx_bloodscreen', Cm, 0, 0, 1.02, 0.5625, dist=0.3))
        k = smooth(ramp(f, 2071, 2074)) * (1 - smooth(ramp(f, 2077, 2083))) if 2071 <= f < 2083 else 0.0
        if k > 0.01: cards.append(bill('fx_smear', [ox + JF2[0] + 0.1, 1.6, JF2[2] - 0.1], Cm, 1.4 * k, roll=-30, toward=0.6))
        k = smooth(ramp(f, 1378, 1381)) * (1 - smooth(ramp(f, 1384, 1390))) if 1378 <= f < 1390 else 0.0
        if k > 0.01: cards.append(bill('fx_smear', [ox + JSM[0] + DIRJ[0] * 0.5, 1.4, JSM[2] + DIRJ[1] * 0.5], Cm, 1.3 * k, roll=10, toward=0.6))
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
