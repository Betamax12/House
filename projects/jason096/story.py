"""Jason vs SCP-096: shot timeline -> data/frames.json for the Blender 3D driver.
Timed to work/voice_tight.wav (90.55 s; word frames in work/words_aligned.json) -> 2776 frames @ 30 fps. World coords: three.js Y-up metres.
Sets: 'reel' (x -120), 'stage' (x 0: VS cards; Jason on the red platform x -1.6, 096 on the blue one x +1.6),
      'house' = the shower block (x 120: room x -3..3, z -3..3, ceiling 3.0; three shower stalls on the back wall (you hide in stall 1, x -2.3);
               sinks + the water pipe (x 1.43..2.33, y 2.05) on the back wall right; lockers along the left wall (doors at x -2.55, z -1.8..2.1);
               door in the right wall z -0.5..0.5; breakable block panel in the right wall z 1.0..2.2; yard outside x > 3),
      'camp' (x 240: gravel path along z, cabins A (-4.6, 1.5) / B (-4.6, -4) / C (4.8, -1.5), shower block at z -11.5, lake shore z -18).
Every clause gets a story action and a camera move. Bodies act pose-to-pose; camera, face and FX keep frames alive."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); TOTAL = 2776
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(f, a, b): return clamp((f - a) / float(b - a))
def smooth(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def easeout(t): t = clamp(t); return 1 - (1 - t) ** 3
def easein(t): t = clamp(t); return t * t * t
def back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def L3(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]
SX = {'stage': 0, 'house': 120, 'reel': -120, 'camp': 240}
YOU = 0.6; CH = 3.0
SHOTS = [  # id, first, last, set, dissolve frames into the next shot
    ('s01', 0, 54, 'camp', 2), ('s02', 55, 92, 'house', 2), ('s03', 93, 142, 'house',2), ('s04', 143, 166, 'house', 2),
    ('s05', 167, 221, 'reel', 3), ('s06', 222, 280, 'reel', 3),
    ('s07', 281, 320, 'stage', 3), ('s08', 321, 349, 'stage', 3), ('s09', 350, 414, 'stage', 4),
    ('s10', 415, 459, 'camp', 3), ('s11', 460, 497, 'camp', 3), ('s12', 498, 544, 'camp', 3), ('s13', 545, 608, 'camp', 3),
    ('s14', 609, 655, 'camp', 3), ('s15', 656, 697, 'camp', 3),
    ('s16', 698, 738, 'house', 3), ('s17', 739, 790, 'house', 2), ('s18', 791, 841, 'house', 2), ('s19', 842, 883, 'house',2), ('s20', 884, 915, 'house', 2),
    ('s21', 916, 960, 'camp', 2), ('s22', 961, 996, 'camp', 2),
    ('s23', 997, 1046, 'house', 2), ('s24', 1047, 1089, 'house', 2), ('s25', 1090, 1121, 'house', 0), ('s26', 1122, 1158, 'house', 2),
    ('s27', 1159, 1215, 'house',2), ('s28', 1216, 1270, 'house', 2), ('s29', 1271, 1311, 'house', 2), ('s30', 1312, 1366, 'house', 2),
    ('s31', 1367, 1404, 'house',2), ('s32', 1405, 1444, 'house', 2), ('s33', 1445, 1495, 'house', 2), ('s34', 1496, 1552, 'house', 2),
    ('s35', 1553, 1597, 'house',2), ('s36', 1598, 1645, 'house',2), ('s37', 1646, 1667, 'house',2), ('s38', 1668, 1699, 'house', 2),
    ('s39', 1700, 1750, 'house', 2), ('s40', 1751, 1782, 'house',2), ('s41', 1783, 1825, 'house', 2), ('s42', 1826, 1867, 'house', 2),
    ('s43', 1868, 1911, 'house',2), ('s44', 1912, 1977, 'house', 2), ('s45', 1978, 2040, 'house', 2), ('s46', 2041, 2090, 'house', 2),
    ('s47', 2091, 2143, 'house', 2), ('s48', 2144, 2187, 'house', 2), ('s49', 2188, 2245, 'house', 2), ('s50', 2246, 2280, 'house', 2),
    ('s51', 2281, 2313, 'house', 2), ('s52', 2314, 2355, 'house', 2), ('s53', 2356, 2393, 'house', 2), ('s54', 2394, 2446, 'house', 0),
    ('s55', 2447, 2481, 'house',2), ('s56', 2482, 2534, 'house', 2), ('s57', 2535, 2592, 'house', 2), ('s58', 2593, 2630, 'house', 2),
    ('s59', 2631, 2670, 'house', 2), ('s60', 2671, 2730, 'house', 4), ('s61', 2731, 2775, 'reel', 0)]
SID = {s[0]: s for s in SHOTS}
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]
def K(f, t, az, el, d, fov=44, roll=0.0, ease='smooth', dy=-0.08): return (f, t, az, el, d, fov, roll, ease, dy)
WR, WB = (-1.05, 3.0, -3.85), (1.05, 3.0, -3.85)
RC = (0, 3.2, 0)
# ---- shower block marks (room-local) ----
YOUP = (-2.12, 0.0, -2.3)            # you, crouched in stall 1 (facing +z)
YOUH = (-2.12, 0.78, -2.25)          # your head
PH = (-1.75, 0.012, -1.55)            # your phone after you drop it
DOORP = (3.0, 1.3, 0.0)
HOLE = (3.0, 1.2, 1.6)
JR = (1.05, 0.0, -0.45)              # Jason's mark after the door (facing the stall)
SR = (-2.1, 0.0, -1.2)             # 096 at the stall front, reaching for you
JK = (-0.1, 0.0, 0.5)               # Jason knocked flat
SL = (-1.15, 0.0, 0.75)              # 096 by the lockers (facing -x) for the slams
JL = (-0.2, 0.0, 0.95)               # Jason before the leg grab
JP = (1.88, 0.0, -2.22)              # Jason under the pipe (facing the back wall)
JP2 = (1.35, 0.0, -1.35)             # Jason with the pipe
S2 = (0.35, 0.0, -0.55)              # 096 charging into the pipe
S3 = (0.15, 0.0, -0.3)               # 096 for the jaw / mask (faces +x)
J3 = (1.12, 0.0, -0.3)               # Jason for the jaw / mask (faces -x)
MCH = (-0.55, 0.012, 0.35)           # the dropped machete on the floor
J5 = (-0.5, 0.0, -1.0)               # Jason's swing mark
PIPE0 = (1.88, 2.05, -2.9)
# ---- camp marks (camp-local) ----
CDOOR = (-3.05, 1.0, 2.1)            # cabin A door
LAKE = (9.0, 0.0, -17.0)             # 096 on the far shore
SBDOOR = (0.0, 1.2, -9.0)
SIGNP = (2.6, 1.75, 4.4)
SLM = (-1.75, 1.35, 0.1)   # the locker slams
CAM = {
  's01': [K(0, 'jason', 8, -6, 3.4, 46, 0, 'easeout'), K(30, 'jason', 2, -9, 2.8, 44), K(54, 'jason', -4, -10, 2.3, 42)],
  's02': [K(55, 'camper', 22, 14, 2.9, 46, 0, 'easeout'), K(92, 'camper', 16, 10, 2.1, 44)],
  's03': [K(93, 'camper', 12, 6, 2.5, 40, 0, 'easeout'), K(125, 'camper', 6, 4, 2.2, 38), K(142, 'camper', 2, 2, 2.0, 36)],
  's04': [K(143, 'shy', 14, -12, 3.2, 46, 0, 'easeout'), K(166, 'shy', 8, -8, 2.3, 44)],
  's05': [K(167, (0, 3.45, 0), 0, 0, 7.9, 44, 0, 'linear', 0), K(200, (0, 3.5, 0), 1.5, 0, 7.2, 44, 0, 'smooth', 0), K(212, (0, 4.4, 0), 0, 0, 4.6, 42, 0, 'easeout', 0), K(221, (0, 4.4, 0), 0, 0, 4.2, 42, 0, 'smooth', 0)],
  's06': [K(222, (0, 2.85, 0), -2, 0, 6.6, 44, 0, 'linear', 0), K(258, (0, 2.9, 0), 0, 0, 7.3, 44, 0, 'smooth', 0), K(270, (0, 2.0, 0), 0, 0, 4.4, 42, 0, 'easeout', 0), K(280, (0, 2.0, 0), 0, 0, 3.8, 42, 0, 'smooth', 0)],
  's07': [K(281, 'jason', 22, 4, 3.8, 46, 0, 'easeout'), K(300, 'jason', 26, 2, 3.0, 44), K(320, 'jason', 16, 0, 2.5, 42)],
  's08': [K(321, (0, 2.0, -2.4), 0, 2, 4.6, 44, 0, 'easeout'), K(349, (0, 1.9, -1.6), 0, 2, 5.6, 46)],
  's09': [K(350, 'shy', -20, 4, 3.9, 46, 0, 'easeout'), K(385, 'shy', -25, 2, 3.0, 44), K(414, ['jason', 'shy'], 0, 4, 5.6, 48)],
  's10': [K(415, SIGNP, -32, 8, 4.6, 48, 0, 'easeout'), K(459, SIGNP, -22, 5, 3.5, 46)],
  's11': [K(460, 'jason', -30, 16, 6.8, 48, 0, 'easeout'), K(497, 'jason', -24, 12, 5.8, 46)],
  's12': [K(498, 'jason', -28, 2, 3.0, 44, 0, 'easeout'), K(544, 'jason', -20, 0, 2.3, 42)],
  's13': [K(545, 'jason@0.6', -70, 4, 2.6, 42, 0, 'easeout'), K(580, 'jason@0.7', -58, 4, 2.4, 40), K(608, 'jason', -40, 4, 2.7, 44)],
  's14': [K(609, ['jason', CDOOR], 130, 8, 3.5, 46, 0, 'easeout'), K(655, ['jason', CDOOR], 138, 6, 3.0, 44)],
  's15': [K(656, 'jason', 6, 12, 3.6, 46, 0, 'easeout'), K(697, 'jason', -4, 9, 3.0, 46)],
  's16': [K(698, 'camper', 34, 14, 3.6, 46, 0, 'easeout'), K(738, 'camper', 24, 10, 2.5, 44)],
  's17': [K(739, 'camper', 16, 6, 2.6, 40, 0, 'easeout'), K(790, 'camper', 10, 4, 2.15, 38)],
  's18': [K(791, 'camper', 6, 2, 2.4, 40, 0, 'easeout'), K(841, 'camper', 0, 2, 2.1, 38)],
  's19': [K(842, 'camper', -14, 3, 2.2, 38, 0, 'easeout'), K(883, 'camper', -8, 2, 1.95, 36)],
  's20': [K(884, 'camper', 0, 0, 2.4, 38, 0, 'easeout'), K(895, 'camper', 0, 0, 1.7, 36, 0, 'easeout'), K(915, 'camper', 2, 0, 1.6, 36)],
  's21': [K(916, 'shy', -34, -6, 5.0, 46, 0, 'easeout'), K(960, 'shy', -28, -8, 3.8, 44)],
  's22': [K(961, 'shy', -20, -6, 3.2, 44, 0, 'easeout'), K(996, 'shy', -14, -4, 2.5, 42)],
  's23': [K(997, DOORP, -76, 4, 3.2, 46, 0, 'easeout'), K(1014, DOORP, -80, 2, 2.8, 46, 0, 'easeout'), K(1046, 'jason', -84, -6, 2.6, 44)],
  's24': [K(1047, 'jason', -116, -14, 2.7, 46, 0, 'easeout'), K(1089, 'jason', -124, -18, 2.2, 46)],
  's25': [K(1090, ['jason', HOLE], -128, 8, 3.6, 48, 0, 'easeout'), K(1121, ['jason', HOLE], -132, 6, 3.3, 48)],
  's26': [K(1122, HOLE, -98, 0, 3.6, 48, 0, 'easeout'), K(1140, 'shy', -102, -4, 3.0, 46, 0, 'easeout'), K(1158, 'shy', -96, -8, 2.5, 44)],
  's27': [K(1159, ['shy', 'jason'], -58, -4, 4.4, 48, 0, 'easeout'), K(1215, ['shy', 'jason'], -64, -2, 3.8, 48)],
  's28': [K(1216, ['shy', 'jason'], -2, 10, 3.3, 48, 0, 'easeout'), K(1234, 'jason@0.6', 4, 16, 3.0, 48, 0, 'easeout'), K(1252, ['shy', 'camper'], 16, 10, 3.0, 46, 0, 'easeout'), K(1270, ['shy', 'camper'], 20, 8, 2.6, 44)],
  's29': [K(1271, 'jason', 80, 24, 2.8, 46, 0, 'easeout'), K(1311, 'jason', 96, 6, 2.4, 44)],
  's30': [K(1312, 'jason', 120, -4, 2.4, 40, 0, 'easeout'), K(1340, 'jason', 112, -6, 2.1, 38), K(1366, ['jason', 'shy'], 70, 4, 3.4, 46)],
  's31': [K(1367, (-1.85, 1.7, -0.8), 66, 14, 3.7, 46, 0, 'easeout'), K(1390, (-1.9, 1.75, -0.95), 72, 16, 3.4, 46, 0, 'easeout'), K(1404, (-1.95, 1.7, -1.15), 78, 18, 2.9, 44)],
  's32': [K(1405, (-1.95, 1.6, -1.3), 128, 10, 2.4, 44, 0, 'easeout'), K(1444, (-1.95, 1.65, -1.35), 140, 6, 2.1, 42)],
  's33': [K(1445, ['shy', 'jason'], 26, 20, 4.0, 50, 0, 'easeout'), K(1495, ['shy', 'jason'], 34, 18, 3.6, 48)],
  's34': [K(1496, 'shy', 76, -6, 2.8, 44, 0, 'easeout'), K(1530, 'shy', 72, -8, 2.5, 42), K(1552, 'shy', 68, -10, 2.3, 42)],
  's35': [K(1553, SLM, 70, 6, 3.4, 48, 0, 'easeout'), K(1597, SLM, 76, 4, 3.0, 48)],
  's36': [K(1598, (-1.6, 1.55, 0.1), 30, 4, 5.1, 48, 0, 'easeout'), K(1622, (-1.6, 1.5, 0.1), 24, 2, 4.7, 48, 0, 'easeout'), K(1645, (-1.6, 1.55, 0.1), 20, 2, 4.9, 48)],
  's37': [K(1646, (-1.6, 1.55, 0.1), 36, 8, 4.8, 48, 0, 'easeout'), K(1667, (-1.6, 1.5, 0.1), 30, 6, 4.5, 48)],
  's38': [K(1668, (-1.6, 1.55, 0.1), 40, 12, 4.7, 48, 0, 'easeout'), K(1688, (-1.0, 1.4, -0.7), 14, 12, 4.4, 48), K(1694, (0.4, 1.6, -1.5), 4, 14, 4.4, 48), K(1699, (1.5, 1.3, -2.3), -8, 6, 4.4, 48)],
  's39': [K(1700, ['jason', PIPE0], -32, 2, 2.9, 46, 0, 'easeout'), K(1750, ['jason', PIPE0], -26, 0, 2.5, 46)],
  's40': [K(1751, ['jason', 'shy'], -8, 6, 4.0, 48, 0, 'easeout'), K(1782, ['jason', 'shy'], -14, 4, 3.6, 48)],
  's41': [K(1783, 'shy', 58, 0, 2.1, 44, 0, 'easeout'), K(1825, ['shy', 'jason'], 50, 2, 2.9, 46)],
  's42': [K(1826, ['jason', 'shy'], -40, 2, 3.4, 46, 0, 'easeout'), K(1867, ['jason', 'shy'], -36, 0, 3.0, 46)],
  's43': [K(1868, ['jason', 'shy'], 40, -6, 3.7, 48, 0, 'easeout'), K(1911, ['jason', 'shy'], 44, -4, 3.1, 46)],
  's44': [K(1912, 'shy', 46, -10, 2.6, 44, 0, 'easeout'), K(1950, 'shy', 50, -14, 2.3, 44), K(1977, 'shy', 52, -14, 2.15, 42)],
  's45': [K(1978, ['jason', 'shy'], -12, 0, 2.6, 44, 0, 'easeout'), K(2040, ['jason', 'shy'], -6, 2, 2.3, 42)],
  's46': [K(2041, 'jason', -42, 12, 1.9, 40, 0, 'easeout'), K(2090, 'jason', -38, 10, 1.65, 38)],
  's47': [K(2091, ['jason', 'shy'], 8, 6, 3.0, 46, 0, 'easeout'), K(2143, ['jason', 'shy'], 14, 4, 2.6, 44)],
  's48': [K(2144, 'jason', -46, 10, 2.0, 40, 0, 'easeout'), K(2187, 'jason', -40, 8, 1.75, 38)],
  's49': [K(2188, ['jason', 'shy'], -6, 6, 2.8, 46, 0, 'easeout'), K(2245, 'shy', 30, 2, 2.1, 44)],
  's50': [K(2246, 'shy', 56, 0, 2.1, 42, 0, 'easeout'), K(2280, 'shy', 62, 0, 1.8, 40)],
  's51': [K(2281, 'shy', 86, 0, 1.5, 38, 0, 'easeout'), K(2313, 'shy', 90, 0, 1.3, 36)],
  's52': [K(2314, ['shy', 'jason'], 30, 4, 3.3, 46, 0, 'easeout'), K(2355, ['shy', 'jason'], 36, 4, 2.9, 46)],
  's53': [K(2356, 'shy', 70, 2, 1.9, 40, 0, 'easeout'), K(2393, 'shy', 76, 2, 1.65, 38)],
  's54': [K(2394, 'jason', 60, 10, 3.1, 46, 0, 'easeout'), K(2420, 'jason', 66, 14, 2.6, 46), K(2446, ['jason', 'shy'], 50, 6, 3.4, 46)],
  's55': [K(2447, ['jason', 'shy'], 2, 8, 3.2, 48, 0, 'easeout'), K(2464, ['jason', 'shy'], -4, 10, 3.0, 46, 0, 'easeout'), K(2481, 'shy', 20, 38, 2.6, 46)],
  's56': [K(2482, 'jason', 30, -10, 2.5, 44, 0, 'easeout'), K(2534, 'jason', 24, -12, 2.0, 42)],
  's57': [K(2535, 'jason', -56, 8, 3.2, 46, 0, 'easeout'), K(2592, 'jason', -62, 14, 2.6, 44)],
  's58': [K(2593, 'jason@1.5', 56, 20, 2.5, 44, 0, 'easeout'), K(2630, 'jason@1.45', 62, 22, 2.2, 42)],
  's59': [K(2631, 'jason', -150, -18, 1.7, 42, 0, 'easeout'), K(2670, 'jason', -146, -20, 1.4, 40)],
  's60': [K(2671, ['jason', 'camper'], -10, 22, 3.1, 46, 0, 'easeout'), K(2730, ['jason', 'camper'], -4, 20, 2.7, 44)],
  's61': [K(2731, RC, 0, 0, 7.8, 44, 0, 'linear', 0), K(2775, RC, -1.5, 0, 6.9, 44, 0, 'smooth', 0)],
}
def _grammar():
    """Reference camera grammar: each shot stays near one frontal angle (az swing <= +-8 deg), roll ~0."""
    for n, (sid, ks) in enumerate(CAM.items()):
        m = sum(k[2] for k in ks) / len(ks); out = []
        for k in ks:
            k = list(k); k[2] = m + max(-8.0, min(8.0, (k[2] - m) * 0.35)); k[6] = 0.3 * k[6]; out.append(tuple(k))
        CAM[sid] = out
_grammar()
EASE = {'smooth': smooth, 'easeout': easeout, 'linear': lambda t: t}
BOUND = {'reel': (-6.5, 6.5, -3.0, 12.0, 12.0), 'stage': (-6.5, 6.5, -3.0, 6.0, 5.5), 'camp': (-25, 25, -20.0, 12.0, 12.0)}
def BX(x, z, w, d, h, m=0.25): return (x - w / 2 - m, x + w / 2 + m, z - d / 2 - m, z + d / 2 + m, h)
OBST = {'reel': [], 'stage': [BX(-1.6, -0.6, 1.8, 1.8, 0.3), BX(1.6, -0.6, 1.8, 1.8, 0.3)],
        'house': [BX(-2.78, 0.3, 0.5, 4.3, 2.1), BX(0.0, 2.62, 2.6, 0.45, 0.6), BX(1.95, -2.78, 1.4, 0.5, 1.0)],
        'camp': [BX(-4.6, 1.5, 3.2, 3.8, 3.4), BX(-4.6, -4.0, 3.2, 3.8, 3.4), BX(4.8, -1.5, 3.2, 3.8, 3.4), BX(0, -11.5, 7.2, 5.2, 3.6)]}
def _rot(v, pitch, yaw, flip=False):
    x, y, z = v
    if flip: y, z = -y, -z
    p = math.radians(pitch); y, z = y * math.cos(p) - z * math.sin(p), y * math.sin(p) + z * math.cos(p)
    w = math.radians(yaw); return (x * math.cos(w) + z * math.sin(w), y, -x * math.sin(w) + z * math.cos(w))
def shy_head_local(o):
    cr = o.get('crouch', 0.15); hu = o.get('hunch', 0.25) + 0.25 * o.get('run', 0)
    Py = 1.12 - 0.12 * cr; return (0.0, Py + 0.72 * math.cos(hu) + 0.16, 0.04 * o.get('run', 0) + 0.72 * math.sin(hu) + 0.09 + 0.1 * hu)
def head(a):
    o = a['opts']
    if a['who'] == 'jason':
        d = _rot((0, 1.85 - 0.18 * o.get('crouch', 0), 0.05), o.get('pitch', 0), o.get('yaw', 0)); return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    if a['who'] == 'shy':
        d = _rot(shy_head_local(o), o.get('pitch', 0), o.get('yaw', 0)); return (a['x'] + d[0], a['y'] + d[1], a['z'] + d[2])
    if o.get('pose') == 'crouch': return (a['x'], a['y'] + 1.05 * a['s'] / 0.65, a['z'])
    return (a['x'], a['y'] + 1.3 * a['s'] / 0.65, a['z'])
def target(t, acts, ox, want_pts=None):
    if isinstance(t, str): t = [t]
    if isinstance(t, list):
        ps = []
        for w in t:
            if not isinstance(w, str): ps.append((w[0] + ox, w[1], w[2]))
            else:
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
def shake(f):
    a = 0.0
    for c, amp, ln in HITS:
        if c <= f < c + ln: a = max(a, amp * (1 - (f - c) / ln))
    return a
def house_clamp(p, T, ox, f):
    """Shower block walls: inside x -2.85..2.85, z -2.85..2.85, y < 2.85. The right wall (x 2.85..3.4) can only be crossed
    through the open door (|z| < 0.4) or the smashed block panel (z 1.1..2.1). The stalls (z < -1.9, x < 0.7) are entered only at stall 1's opening."""
    lx = p[0] - ox; tx = T[0] - ox
    lx = max(-2.72, lx)
    if tx < 2.95: lx = min(lx, 2.72)
    if 2.85 < lx < 3.4:
        gap = (f >= 1012 and abs(p[2]) < 0.4 and p[1] < 2.05) or (f >= 1124 and 1.1 < p[2] < 2.1 and p[1] < 2.3)
        if not gap: lx = 2.72 if lx < 3.12 else 3.45
    if lx <= 2.85:
        p[2] = max(-2.75, min(2.75, p[2])); p[1] = max(0.18, min(p[1], 2.85))
        if p[2] < -1.82 and lx < 0.8 and not (-2.55 < lx < -1.78): p[2] = -1.82    # never inside a curtained stall / through a partition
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
        if abs(a['opts'].get('pitch', 0)) > 40 or a['opts'].get('legheld'): continue
        if p[1] > a['y'] + (2.6 if a['who'] in ('jason', 'shy') else 1.2): continue
        dx, dz = p[0] - a['x'], p[2] - a['z']; dd = math.hypot(dx, dz); r_ = 0.6 if a['who'] != 'camper' else 0.45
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
def fwdv(y): return (math.sin(math.radians(y)), 0.0, math.cos(math.radians(y)))
def addv(p, v, k=1.0): return (p[0] + v[0] * k, p[1] + v[1] * k, p[2] + v[2] * k)
Y_JY = yaw_to(JR, YOUP); YS_Y = yaw_to(SR, YOUP)
SHL = (SR[0] + 0.2, 0.0, SR[2] - 0.3)            # 096's left shoulder (hunched at the stall)
JB = (SR[0] + 0.3, 0.0, SR[2] + 1.05)       # Jason right behind 096 for the stab (clear of the lockers)
JB2 = (SR[0] + 0.55, 0.0, SR[2] + 1.15)
YJH = yaw_to(JB, SHL)
SL = (-1.6, 0.0, -0.4); JL = (-1.6, 0.0, 0.5)   # the locker slams: 096 faces +z, Jason faces -z (lockers on their left, x -2.55)
MCH = (-0.95, 0.012, 1.0)
J4 = (1.35, 0.0, -1.25)                     # Jason steps aside after the mask
J5 = (-0.5, 0.0, -1.0)
JPH = (-1.45, 0.0, -1.05)                   # Jason by your phone / your stall
YJ3 = yaw_to(J3, S3); YS3 = yaw_to(S3, J3); YJ5 = yaw_to(J5, S3); YS5 = yaw_to(S3, J5)
HOOKS = (0.7, 0.0, 0.4)                     # teaser 096 mark
def jason_camp(f):
    o = {'mask': 1, 'arms': 'hang', 'hunch': 0.14}
    if f < 55:
        p = path(f, [(0, (0.15, 0, -5.2)), (54, (0.0, 0, -3.3))], lambda t: t)
        o.update(yaw=0, walk=1, head_tilt=snapv(f, [(0, 4), (26, -6)]), head_turn=snapv(f, [(0, 0), (39, -10)]))
        return p, o
    if f < 460: return None
    if f < 609:
        p = path(f, [(460, (3.1, 0, -6.4)), (544, (1.1, 0, -0.9)), (606, (-1.7, 0, 1.75))], lambda t: t)
        q = path(f + 3, [(460, (3.1, 0, -6.4)), (544, (1.1, 0, -0.9)), (606, (-1.7, 0, 1.75))], lambda t: t)
        y = yaw_to(p, q) if f < 604 else -90
        o.update(yaw=y, walk=1 if f < 604 else 0, head_turn=snapv(f, [(460, 0), (498, -25), (517, 20), (545, 0), (586, -12)], 5), head_tilt=snapv(f, [(460, 0), (566, 10)]))
        return p, o
    if f < 656:
        JD = (-2.45, 0, 2.98); KN = (-3.02, 0, 2.45)
        p = path(f, [(609, (-1.45, 0, 3.05)), (617, JD)])
        yk = yaw_to(JD, KN)
        if f < 615: y = yaw_to((-1.45, 0, 3.05), JD)
        else: y = snapy(f, [(615, yaw_to((-1.45, 0, 3.05), JD)), (617, yk), (634, yk), (640, yaw_to(JD, (-3.6, 0, 2.1)))], 4)
        hl = (-0.06, 1.42, 0.55) if f < 621 else ((-0.45, 1.25, 0.3) if f < 632 else (-0.42, 0.75, 0.15))
        o.update(yaw=y, walk=1 if f < 617 else 0, arms='hands' if f >= 616 else 'hang', hands=(hl, (0.4, 0.62, 0.1)),
                 lean=snapv(f, [(609, 0), (616, 0.16), (621, -0.14), (630, 0.0), (640, 0.14)], 3), head_turn=snapv(f, [(609, 0), (640, 20), (648, -12)], 5),
                 head_tilt=snapv(f, [(609, 0), (621, -4), (640, 10)], 4))
        return p, o
    if f < 698:
        p = path(f, [(656, (-1.6, 0, 1.3)), (697, (-0.3, 0, -2.4))], lambda t: t)
        o.update(yaw=yaw_to((-1.6, 0, 1.3), (-0.3, 0, -2.4)), walk=1, head_tilt=snapv(f, [(656, 0), (678, -8)]))
        return p, o
    return None
def shy_camp(f):
    if not (916 <= f < 997): return None
    o = {'hunch': snapv(f, [(916, 1.0), (943, 0.6), (958, 0.25)], 6), 'crouch': snapv(f, [(916, 1.0), (943, 0.5), (958, 0.1)], 6),
         'arms': pick(f, [(916, 'cover'), (958, 'hang'), (969, 'wide'), (985, 'up')]), 'scream': snapv(f, [(916, 0), (958, 0.4), (969, 1.0)], 3),
         'yaw': 20, 'head_turn': snapv(f, [(916, 0), (931, -25), (943, 15), (958, 0)], 5), 'head_tilt': snapv(f, [(969, 0), (980, -10)])}
    return LAKE, o
def camper_house(f):
    if 166 < f < 698: return None
    if f <= 166:
        P1 = [(55, (-0.4, 0, -0.8)), (63, (-2.2, 0, -1.45)), (70, YOUP)]
        p = path(f, P1, lambda t: t); q = path(f + 2, P1, lambda t: t)
        crouch = f >= 70
        ex = pick(f, [(55, 'nervous'), (118, 'shock'), (143, 'shock')])
        o = {'expr': ex, 'L': 'hang', 'R': 'hang', 'propR': 'phone' if f >= 93 else None}
        if f < 69: o.update(yaw=yaw_to(p, q), walk=1)
        if crouch: o.update(pose='crouch', yaw=0, look=pick(f, [(70, 0), (93, -0.3), (118, 0)]))
        if f >= 93: o.update(R='hold')
        return A('camper', o, p, YOU, SX['house'])
    P2 = [(698, (1.6, 0, 0.2)), (713, (-2.2, 0, -1.45)), (721, YOUP)]
    p = path(f, P2, lambda t: t) if f < 997 else YOUP
    o = {'expr': 'nervous', 'L': 'hang', 'R': 'hang'}
    if f < 721: o.update(yaw=yaw_to(p, path(f + 2, P2, lambda t: t)), walk=1)
    if f >= 722 or f >= 997:
        o.update(pose='crouch', yaw=0)
    ex = pick(f, [(698, 'nervous'), (842, 'think'), (884, 'shock'), (1000, 'nervous'), (1010, 'shock'), (1066, 'nervous'), (1122, 'shock'), (1260, 'shock'),
                  (1330, 'nervous'), (1395, 'shock'), (1460, 'nervous'), (1553, 'shock'), (1700, 'nervous'), (1783, 'shock'), (1826, 'nervous'),
                  (1934, 'shock'), (2160, 'shock'), (2246, 'nervous'), (2362, 'think'), (2462, 'shock'), (2534, 'nervous'), (2643, 'shock'), (2690, 'deadpan')])
    o['expr'] = ex
    if 749 <= f < 1251: o.update(propR='phone', R='hold')
    o['look'] = pick(f, [(698, 0), (749, -0.25), (1000, 0.5), (1122, 0.6), (1216, 0.2), (1260, 0), (1312, 0.4), (1553, 0.2), (1700, 0.6), (2041, 0.4), (2535, 0.3)])
    if f >= 997: o['tremble'] = 1 if ex == 'shock' or ex == 'nervous' else 0
    if 1251 <= f < 1395: o.update(L='hang', R='hang')
    return A('camper', o, p, YOU, SX['house'])
def jason_house(f):
    o = {'mask': 1, 'arms': 'hang', 'hunch': 0.12}
    if f < 997: return None
    if f < 1047:     # outside the door, kicks it in, steps through
        p = path(f, [(1018, (3.8, 0, 0.03)), (1040, (2.1, 0, 0.03))])
        kk = 0.0 if f < 999 else (0.55 * smooth(ramp(f, 999, 1004)) if f < 1005 else (lerp(0.55, 1.0, easein(ramp(f, 1005, 1008))) if f < 1011 else 1.0 - smooth(ramp(f, 1011, 1017))))
        o.update(yaw=-90, walk=1 if 1018 <= f < 1040 else 0, kick=kk, lean=snapv(f, [(997, 0), (1003, -0.2), (1008, -0.32), (1017, 0.0)], 3),
                 arms='hands' if 1001 <= f < 1047 else 'hang', hands=((-0.55, 0.9, -0.15), (0.55, 0.85, 0.05)) if f < 1016 else ((-0.3, 0.75, 0.18), (0.32, 0.72, 0.2)),
                 head_tilt=snapv(f, [(997, 0), (1022, 10), (1031, -4)]))
        return p, o
    if f < 1122:
        p = path(f, [(1047, (2.1, 0, 0.03)), (1053, (1.6, 0, 0.0)), (1060, JR)])
        o.update(yaw=ylerp(-90, Y_JY, smooth(ramp(f, 1047, 1058))), walk=1 if f < 1060 else 0, arms='raise' if f >= 1064 else 'hang',
                 head_tilt=snapv(f, [(1047, 0), (1066, -8), (1094, 6)]), lean=snapv(f, [(1047, 0), (1066, 0.08)]))
        return p, o
    if f < 1219:
        y = Y_JY if f < 1140 else snapy(f, [(1140, Y_JY), (1150, yaw_to(JR, (2.3, 0, 1.5))), (1210, yaw_to(JK, JR))], 6)
        o.update(yaw=y, arms='raise', head_turn=snapv(f, [(1122, 0), (1126, 55), (1150, 0)], 3), head_tilt=snapv(f, [(1122, 0), (1150, -6)]),
                 lean=snapv(f, [(1122, 0.08), (1198, -0.12)], 4))
        return JR, o
    if f < 1282:     # 096 barrels past and swats him: stagger, airborne, lands flat on his back, bounces
        yk = yaw_to(JK, JR); JH = L3(JR, JK, 0.22)
        if f < 1223:
            u = easeout(ramp(f, 1219, 1223)); p = L3(JR, JH, u); pt = -25 * u
            o.update(lean=-0.25 * u, arms='hands', hands=((-0.6, 1.3, 0.5), (0.65, 1.2, 0.45)), head_tilt=-18 * u)
        elif f < 1231:
            u = ramp(f, 1223, 1231); xz = L3(JH, JK, easeout(u)); p = (xz[0], 0.2 * easein(u) + 0.3 * math.sin(math.pi * u), xz[2])
            pt = lerp(-25, -90, easeout(u))
            o.update(arms='hands', hands=((-0.75, 1.7, 0.15), (0.8, 1.65, 0.2)), head_tilt=-20 + 25 * u)
        else:
            u = ramp(f, 1231, 1240); p = (JK[0], 0.2 + 0.07 * math.sin(math.pi * u) * (1 - u), JK[2])
            pt = -90 + 9 * math.sin(math.pi * u) * (1 - u)
            o.update(arms='hang', head_tilt=8 + 6 * (1 - u))
        o.update(yaw=yk, pitch=pt)
        return p, o
    if f < 1367:     # sits up stiff (feet pivot), turns, stalks up behind 096
        yk = yaw_to(JK, JR)
        if f < 1312:
            u = smooth(ramp(f, 1284, 1298)); p = (JK[0], 0.2 * (1 - u), JK[2])
            o.update(yaw=yk, pitch=-90 * (1 - u), head_tilt=snapv(f, [(1282, 0), (1300, 10)], 5), head_turn=snapv(f, [(1282, 0), (1302, -30)], 6))
            return p, o
        p = path(f, [(1326, JK), (1362, JB)], lambda t: t)
        o.update(yaw=snapy(f, [(1312, yk), (1322, yaw_to(JK, JB))], 6) if f < 1362 else YS_Y, walk=1 if 1326 <= f < 1362 else 0,
                 head_tilt=snapv(f, [(1312, 10), (1330, -6), (1344, 12)], 5), head_turn=snapv(f, [(1312, -30), (1322, 0)], 5))
        return p, o
    if f < 1445:     # buries the machete in 096's back
        o.update(yaw=YS_Y)
        o['yaw'] = YJH
        if f < 1388:     # winds up: machete cocked back over his right shoulder
            o.update(arms='chop', swing=-0.16 * smooth(ramp(f, 1367, 1376)), lean=snapv(f, [(1367, 0), (1376, -0.14)], 4),
                     head_tilt=snapv(f, [(1367, -6), (1378, -12)], 4))
        elif f < 1395:   # the chop: one arc, over the top and down into 096's left shoulder
            u = ramp(f, 1388, 1395)
            o.update(arms='chop', swing=lerp(-0.16, 0.85, u ** 1.6), lean=lerp(-0.14, 0.08, smooth(u)), head_tilt=lerp(-12, 10, u),
                     hunch=0.12 + 0.12 * u)
        else:            # blade buried in the shoulder; he leans on it, then works it deeper (blade locked to 096's shoulder)
            o.update(hack=1, hack_d=lerp(0.66, 0.6, smooth(ramp(f, 1404, 1412))), lean=snapv(f, [(1395, 0.08), (1404, 0.14), (1412, 0.06)], 4),
                     hunch=0.24, head_tilt=snapv(f, [(1395, 14), (1404, 20), (1420, 8)], 4), blood=0.15)
        return JB, o
    if f < 1496:     # rips it out: blood everywhere
        p = path(f, [(1448, JB), (1456, JB2)], easeout)
        o.update(yaw=YS_Y, nomach=1, arms='hands' if f < 1452 else 'hang', hands=((-0.4, 1.2, 0.35), (0.35, 1.6, 0.45)), lean=snapv(f, [(1445, 0.2), (1452, -0.12), (1462, 0)], 3), blood=0.3, head_tilt=10)
        return p, o
    if f < 1557:     # faces 096 by the lockers, machete up
        o.update(yaw=180, nomach=1, arms='hang' if f < 1530 else 'hands', hands=((-0.32, 1.45, 0.42), (0.32, 1.5, 0.45)), blood=0.3, head_tilt=snapv(f, [(1496, 0), (1517, -10), (1530, -4)]),
                 lean=snapv(f, [(1496, 0), (1517, -0.12), (1530, 0.06)], 4))
        return JL, o
    if f < 1563:     # yanked off his feet onto his back
        u = back(ramp(f, 1557, 1562), 1.0)
        o.update(yaw=180, pitch=-90 * u, nomach=1, blood=0.35, head_tilt=10)
        return (JL[0], 0.2 * u, JL[2] - 0.12 * u), o
    if f < 1688:     # dangling by the ankle from 096's left hand, swung into the lockers
        hp = -90 - 90 * smooth(ramp(f, 1563, 1574))
        bl = 0.35 + 0.15 * (f >= 1622) + 0.15 * (f >= 1654) + 0.15 * (f >= 1677)
        rv = SLAM_ROLL(f + 1) - SLAM_ROLL(f - 1); lag = max(-0.45, min(0.45, rv * 0.012)); hit = SLAM_HIT(f)   # arms dangle past his head and trail the swing
        o.update(yaw=180 + Y096(f), pitch=hp, roll=SLAM_ROLL(f), nomach=1, blood=bl, arms='hands',
                 hands=((-0.32 + lag, 2.25 - 0.25 * hit, 0.12 + 0.2 * hit), (0.32 + lag, 2.2 - 0.25 * hit, 0.02 + 0.2 * hit)) if f >= 1574 else ((-0.35, 0.9, -0.25), (0.35, 0.9, -0.25)),
                 lean=0.3 * hit, head_tilt=12 + 25 * hit + 4 * math.sin(f * 0.4), head_turn=-20 * hit)
        return JL, o
    if f < 1698:     # hurled across the room: one tumble, face-first into the back wall under the pipe
        u = ramp(f, 1688, 1698); e = u ** 0.85; th = math.radians(-180 - 180 * smooth(u)); yj = lerp(180 + YTHROW, 180, smooth(u)); yr = math.radians(yj)
        c = (lerp(-0.93, 1.88, e), lerp(1.29, 2.05, e) + 0.4 * math.sin(math.pi * u), lerp(-1.03, -2.5, e * e))   # body centre, released straight ahead of 096
        bv = (math.sin(th) * math.sin(yr), math.cos(th), math.sin(th) * math.cos(yr))                          # feet->head
        p = (c[0] - 1.05 * bv[0], c[1] - 1.05 * bv[1], c[2] - 1.05 * bv[2])
        fl = math.sin(f * 1.7)
        o.update(yaw=yj, pitch=math.degrees(th), nomach=1, blood=0.8, arms='hands',
                 hands=((-0.65, 1.9 + 0.25 * fl, 0.35), (0.65, 1.7 - 0.25 * fl, 0.3)), head_tilt=20 * fl, lean=0.15)
        return p, o
    if f < 1751:     # rips the pipe off the wall
        hy = 2.05 if f < 1724 else lerp(2.05, 1.5, easeout(ramp(f, 1724, 1730)))
        hz = 0.62 if f < 1724 else lerp(0.62, 0.32, easeout(ramp(f, 1724, 1730)))
        if f < 1740:   # slides down the wall, slumps, pushes up, grabs the pipe
            hnd = ((-0.3, hy, hz), (0.3, hy, hz)) if f >= 1712 else ((-0.35, 1.1 + 0.6 * (f < 1702), 0.45), (0.35, 1.0 + 0.6 * (f < 1702), 0.45))
            o.update(yaw=180, arms='hands', hands=hnd, nomach=1, blood=0.8, pipe=1 if f >= 1724 else 0, pipe_dir=(-9, 0, 0),
                     lean=snapv(f, [(1698, 0.05), (1702, 0.35), (1708, 0.3), (1714, 0.12), (1724, -0.2), (1730, 0.0)], 3), head_tilt=snapv(f, [(1698, -10), (1702, 25), (1709, 12), (1714, -18), (1724, 0)], 3),
                     crouch=snapv(f, [(1698, 0.0), (1703, 0.65), (1708, 0.6), (1715, 0.1), (1724, 0.0)], 3))
            p = path(f, [(1698, (1.88, 1.0, -2.5)), (1703, (1.88, 0.0, -2.32)), (1708, (1.88, 0.0, -2.32)), (1715, JP)], easeout)
            return p, o
        p = path(f, [(1740, JP), (1750, JP2)])
        o.update(yaw=snapy(f, [(1740, 180), (1742, yaw_to(JP2, S2))], 6), walk=1, arms='raise', nomach=1, blood=0.8, pipe=1, head_tilt=-4)
        return p, o
    if f < 1826:     # smashes it across 096's face
        o.update(yaw=yaw_to(JP2, S2), nomach=1, blood=0.8, pipe=1)
        if f < 1776: o.update(arms='raise', head_tilt=snapv(f, [(1751, -4), (1760, 6)]), crouch=snapv(f, [(1751, 0), (1766, 0.15)], 6))
        else:
            if f < 1781:   sw = -0.12 * easeout(ramp(f, 1776, 1780))
            elif f < 1787: sw = lerp(-0.12, 1.15, easein(ramp(f, 1781, 1787)) ** 0.8)
            else:          sw = lerp(1.15, 1.0, smooth(ramp(f, 1787, 1800)))
            o.update(arms='swing', swing=sw, hunch=0.12 + 0.25 * smooth(ramp(f, 1781, 1787)) * (1 - smooth(ramp(f, 1800, 1820))),
                     crouch=0.25 * smooth(ramp(f, 1776, 1781)) * (1 - smooth(ramp(f, 1795, 1815))), head_tilt=snapv(f, [(1776, 0), (1787, 10), (1804, -4)], 4))
            if f >= 1812: o.update(arms='hang', swing=0)
        return JP2, o
    if f < 1912:     # both bleeding; they charge again
        if f < 1880:
            o.update(yaw=yaw_to(JP2, S2), arms='hang', nomach=1, blood=0.9, pipe=1, hunch=0.2 + 0.08 * (math.sin(f * 0.35) > 0),
                     head_tilt=snapv(f, [(1826, 8), (1845, -6), (1868, 4)], 5), head_turn=snapv(f, [(1826, 0), (1845, 10), (1868, 0)], 5))
            return JP2, o
        p = path(f, [(1880, JP2), (1893, J3)], easein)
        o.update(yaw=YJ3, run=1 if f < 1893 else 0, nomach=1, blood=0.9, pipe=1 if f < 1893 else 0, arms='grab' if f >= 1888 else 'hang',
                 lean=snapv(f, [(1880, 0.2), (1893, -0.15), (1898, 0.1)], 3))
        return p, o
    if f < 2116:     # braces 096's jaw open
        o.update(yaw=YJ3, pushjaw=1, nomach=1, blood=0.95, crouch=0.12 + 0.05 * math.sin(f * 0.9), lean=0.1 + 0.03 * math.sin(f * 1.3),
                 head_tilt=snapv(f, [(1912, -8), (1958, -18), (2006, -12), (2058, -4)], 5), head_turn=snapv(f, [(1912, 0), (2045, -8), (2077, 6)], 5))
        return J3, o
    J3b = addv(J3, fwdv(YJ3), -0.3)
    if f < 2193:     # steps back, takes off his mask
        hR = (0.1, 1.86, 0.3) if f < 2152 else ((0.32, 1.55, 0.5) if f < 2172 else (0.3, 1.45, 0.55))
        o.update(yaw=YJ3, arms='hands', hands=((-0.4, 0.95, 0.25), hR), nomach=1, blood=0.95, mask=0 if f >= 2158 else 1,
                 maskat='jasR' if f >= 2158 else None, head_tilt=snapv(f, [(2116, -6), (2158, 6), (2172, 0)], 4))
        return path(f, [(2116, J3), (2124, J3b)], easeout), o
    if f < 2246:     # puts it on 096
        p = path(f, [(2193, J3b), (2200, J3), (2228, J3), (2244, J4)])
        if f < 2215: o.update(maskput=1 if f >= 2200 else 0, arms='hands' if f < 2200 else 'hang', hands=((-0.4, 0.95, 0.25), (0.3, 1.6, 0.6)),
                              maskat='jasR' if f < 2208 else None)
        o.update(yaw=YJ3 if f < 2228 else yaw_to(J3, J4), walk=1 if 2228 <= f < 2244 else 0, nomach=1, blood=0.95, mask=0, head_tilt=snapv(f, [(2193, 0), (2215, 6)]))
        if f >= 2244: o['yaw'] = yaw_to(J4, S3)
        return p, o
    if f < 2394:     # watches 096 go quiet
        o.update(yaw=yaw_to(J4, S3), nomach=1, blood=0.95, mask=0, head_tilt=snapv(f, [(2246, 0), (2282, 10), (2341, -6), (2362, 14), (2375, -10)], 4),
                 head_turn=snapv(f, [(2246, 0), (2314, -12), (2341, 0)], 5))
        return J4, o
    if f < 2447:     # picks up the machete
        p = path(f, [(2396, J4), (2414, (MCH[0] + 0.35, 0, MCH[2] - 0.35)), (2428, (MCH[0] + 0.35, 0, MCH[2] - 0.35)), (2446, J5)], lambda t: t)
        q = path(f + 2, [(2396, J4), (2414, (MCH[0] + 0.35, 0, MCH[2] - 0.35)), (2428, (MCH[0] + 0.35, 0, MCH[2] - 0.35)), (2446, J5)], lambda t: t)
        y = yaw_to(p, q) if (2396 <= f < 2414 or 2428 <= f < 2446) else (yaw_to(p, MCH) if f < 2428 else YJ5)
        has = f >= 2422
        o.update(yaw=y, walk=1 if (2396 <= f < 2414 or 2428 <= f < 2446) else 0, mask=0, blood=0.95, nomach=0 if has else 1,
                 crouch=snapv(f, [(2394, 0), (2416, 0.85), (2424, 0)], 4), hunch=snapv(f, [(2394, 0.12), (2416, 0.6), (2424, 0.12)], 4),
                 arms='hands' if 2416 <= f < 2424 else 'hang', hands=((-0.4, 0.8, 0.2), (0.25, 0.25, 0.55)), head_tilt=snapv(f, [(2394, 0), (2416, 20), (2424, -4)], 4))
        if f >= 2446: o['yaw'] = YJ5
        return p, o
    if f < 2482:     # one swing
        if f < 2452:   arms, sw = 'chop', -0.06 * smooth(ramp(f, 2447, 2451))
        elif f < 2456: arms, sw = 'chop', -0.06 - 0.1 * easeout(ramp(f, 2452, 2455))
        elif f < 2463: arms, sw = 'chop', lerp(-0.16, 1.05, ramp(f, 2456, 2462) ** 1.3)
        else:          arms, sw = 'chop', lerp(1.05, 0.95, smooth(ramp(f, 2463, 2476)))
        o.update(yaw=YJ5 + 12 * (1 - smooth(ramp(f, 2456, 2464))), arms=arms, swing=sw, mask=0, blood=0.95,
                 hunch=0.12 + 0.18 * ramp(f, 2452, 2457) + 0.22 * smooth(ramp(f, 2460, 2465)) - 0.3 * smooth(ramp(f, 2470, 2481)),
                 crouch=0.3 * smooth(ramp(f, 2452, 2457)) * (1 - smooth(ramp(f, 2468, 2481))), head_tilt=snapv(f, [(2447, -4), (2458, 4), (2470, 14)], 5))
        return J5, o
    if f < 2535:     # WINNER
        o.update(yaw=YJ5 - 25, mask=0, blood=0.95, mach_drip=1, head_tilt=snapv(f, [(2482, 14), (2507, -6)], 5), head_turn=snapv(f, [(2482, 0), (2507, 20)], 5),
                 arms=pick(f, [(2482, 'hang'), (2507, 'raise')]))
        return J5, o
    if f < 2593:     # walks over, picks up your phone
        p = path(f, [(2537, J5), (2560, JPH)], lambda t: t)
        y = yaw_to(J5, JPH) if f < 2560 else yaw_to(JPH, PH)
        has = f >= 2576
        o.update(yaw=y, walk=1 if 2537 <= f < 2560 else 0, mask=0, blood=0.95, holdphone=1 if has else 0,
                 crouch=snapv(f, [(2535, 0), (2566, 0.85), (2578, 0)], 4), hunch=snapv(f, [(2535, 0.12), (2566, 0.6), (2578, 0.12)], 4),
                 arms='hands', hands=((-0.4, 0.62, 0.1), (0.25, 0.3, 0.5) if 2566 <= f < 2578 else ((0.2, 1.25, 0.42) if has else (0.4, 0.62, 0.1))),
                 head_tilt=snapv(f, [(2535, 0), (2566, 20), (2578, 22)], 4))
        return p, o
    yph = yaw_to(JPH, PH); yyou = yaw_to(JPH, YOUP)
    if f < 2671:     # looks at the photo, then at you
        o.update(yaw=yph if f < 2650 else snapy(f, [(2650, yph), (2656, yyou)], 6), mask=0, blood=0.95, holdphone=1, arms='hands', hands=((-0.4, 0.62, 0.1), (0.2, 1.25, 0.42)),
                 head_tilt=snapv(f, [(2593, 24), (2608, 30), (2643, 4)], 5), head_turn=snapv(f, [(2593, 0), (2643, -40), (2656, 0)], 4))
        return JPH, o
    # he wants his mask back: crouches to your level, open hand out, nods at the masked 096
    o.update(yaw=yyou, mask=0, blood=0.95, holdphone=1, arms='hands', crouch=snapv(f, [(2671, 0), (2680, 0.45)], 6),
             hands=((-0.08, 1.05, 0.62), (0.3, 1.0, 0.2)), head_tilt=snapv(f, [(2671, 4), (2690, 10), (2702, -4)], 4),
             head_turn=snapv(f, [(2671, 0), (2690, 55), (2702, 0)], 5))
    return JPH, o
SLAM_IMP = (1622, 1654, 1677)
YTHROW = 121.0
def Y096(f): return YTHROW * smooth(ramp(f, 1680, 1688))   # 096 pivots to face the throw
def SLAM_HAND(f):   # 096's left hand (local) through the lift, the three slams and the throw: big wind-up over the shoulder, whip down into the lockers, hit-stop, recoil
    W_ = (0.15, 2.45, 0.55); I_ = (-0.62, 2.05, 0.75); H_ = (-0.64, 2.0, 0.75); R_ = (-0.35, 2.3, 0.7)
    keys = [(1557, (-0.3, 0.45, 0.95)), (1574, (-0.3, 2.35, 0.7)), (1608, (-0.25, 2.35, 0.7)), (1616, W_), (1622, I_), (1624, H_), (1632, R_),
            (1646, W_), (1654, I_), (1656, H_), (1663, R_), (1670, W_), (1677, I_), (1679, H_), (1684, (0.25, 2.65, -0.45)), (1688, (0.2, 2.4, 0.9)), (1693, (0.3, 1.8, 1.1)), (1699, (0.4, 1.4, 0.8))]
    for (k0, a), (k1, b) in zip(keys, keys[1:]):
        if k0 <= f < k1:
            u = ramp(f, k0, k1); e = easein(u) if b[0] < -0.55 else smooth(u)
            return L3(a, b, e)
    return list(keys[-1][1]) if f >= keys[-1][0] else list(keys[0][1])
def SLAM_ROLL(f):   # Jason's body lags the hand: swung out wide, whipped flat into the lockers, crumples, rebounds
    keys = [(1563, 0), (1608, 0), (1617, 24), (1622, -14), (1624, -19), (1628, 7), (1632, 2), (1646, 24), (1654, -14), (1656, -19), (1660, 7), (1663, 2),
            (1670, 24), (1677, -14), (1679, -19), (1683, 4), (1688, 0)]
    for (k0, a), (k1, b) in zip(keys, keys[1:]):
        if k0 <= f < k1:
            u = ramp(f, k0, k1); return lerp(a, b, easein(u) if b < a - 10 else smooth(u))
    return keys[-1][1] + 3 * math.sin(f * 0.3)
def SLAM_HIT(f):    # 0..1 impact pulse right after each slam
    return max([max(0.0, 1.0 - abs(f - (i + 1)) / 4.0) for i in SLAM_IMP] + [0.0])
def shy_house(f):
    o = {'hunch': 0.25, 'arms': 'hang', 'scream': 0.0, 'crouch': 0.15}
    if 143 <= f <= 166:  # hook teaser: screaming in the shower block
        o.update(yaw=15, scream=snapv(f, [(143, 0.3), (147, 1.0)], 3), arms='wide', hunch=0.15, head_tilt=snapv(f, [(143, 0), (155, -8)], 3))
        return HOOKS, o
    if f < 1122: return None
    if f < 1198:     # bursts through the wall, screaming
        p = path(f, [(1122, (3.7, 0, 1.6)), (1132, (2.3, 0, 1.5))], easeout)
        o.update(yaw=yaw_to((2.3, 0, 1.5), JR) if f >= 1132 else -95, run=1 if f < 1132 else 0, arms=pick(f, [(1122, 'reach'), (1136, 'wide'), (1170, 'hands')]), hands=((-0.35, 2.3, 0.8), (0.35, 2.3, 0.8)), elbows=1.0 if f < 1170 else 0.2,
                 scream=snapv(f, [(1122, 0.6), (1136, 1.0), (1160, 0.7), (1170, 1.1)], 3), hunch=snapv(f, [(1122, 0.6), (1136, 0.1), (1170, 0.3)], 4),
                 head_turn=snapv(f, [(1136, 0), (1150, -12), (1160, 12), (1170, 0)], 3))
        return p, o
    if f < 1236:     # runs straight through Jason to get to you
        RP = [(1198, (2.2, 0, 1.5)), (1216, (1.45, 0, -0.62)), (1236, SR)]
        p = path(f, RP, lambda t: t); q = path(f + 2, RP, lambda t: t)
        o.update(yaw=yaw_to(p, q) if f < 1234 else YS_Y, run=1, arms='wide' if 1213 <= f < 1226 else 'reach', scream=0.85, hunch=0.45 if not 1213 <= f < 1226 else 0.25, nosep=1, elbows=1.0 if f < 1226 else 0.3)
        return p, o
    if f < 1496:     # clawing at your stall; then the machete
        cl = 0.08 * math.sin(f * 0.9)
        o.update(yaw=YS_Y, arms='hands', hands=((-0.22, 1.55 + cl, 1.35 - cl), (0.22, 1.45 - cl, 1.3 + cl)), crouch=0.35, hunch=0.6, scream=0.5 + 0.25 * math.sin(f * 0.8), elbows=0.25)
        if f >= 1395:
            o.update(arms='hands', hands=((-0.2, 1.75 + 0.15 * math.sin(f * 1.3), 1.05), (0.25, 1.95 - 0.15 * math.sin(f * 1.3), 0.95)) if f < 1445 else ((-0.2, 1.9, 0.75), (0.2, 1.9, 0.75)), hunch=snapv(f, [(1395, 0.6), (1445, 0.3)], 3), scream=1.0 + 0.1 * math.sin(f * 1.1), crouch=0.3 if f < 1445 else 0.1,
                     head_tilt=snapv(f, [(1395, 0), (1410, -14), (1445, 10), (1466, -10)], 3), blood=0.15 if f < 1445 else 0.3, pitch=snapv(f, [(1395, 6), (1400, 0)], 3))
            o['head_turn'] = snapv(f, [(1395, 0), (1400, -100), (1445, -30), (1470, 0), (1480, 60)], 4)
        return SR, o
    if f < 1557:     # screams louder, face to face by the lockers
        o.update(yaw=0, arms='hands', elbows=0.2, hands=((-0.4, 1.6, 0.75), (0.7, 1.6, 0.6)) if f < 1530 else ((-0.3, 2.3, 0.8), (0.4, 2.3, 0.8)), scream=snapv(f, [(1496, 0.8), (1517, 1.25)], 3) + 0.05 * math.sin(f * 1.7),
                 hunch=snapv(f, [(1496, 0.2), (1517, 0.5), (1530, 0.1)], 4), blood=0.35, head_turn=4 * math.sin(f * 2.3),
                 head_tilt=snapv(f, [(1496, 0), (1517, -10), (1540, 6)], 4))
        if f >= 1553: o.update(arms='hands', hands=((-0.5, 1.0, 0.4), (-0.3, 0.45, 0.95)), hunch=0.9, crouch=0.6)
        return SL, o
    if f < 1700:
        hl = SLAM_HAND(f); held = 1563 <= f < 1688
        hit = SLAM_HIT(f)
        o.update(yaw=Y096(f), arms='hands', hands=(tuple(hl), (0.42, 1.2, 0.3)), curl=(0, 1.0), scream=0.7 + 0.2 * math.sin(f * 0.9) + 0.3 * hit, blood=0.45 if f < 1622 else 0.55,
                 hunch=0.25 + 0.25 * smooth(min(1.0, max(0.0, SLAM_ROLL(f) / 24))) + 0.25 * hit, crouch=0.15 + 0.2 * hit, legheld=1 if held else 0, leghand='L', nosep=1, head_tilt=-8, elbows=0.3)
        return SL, o
    if f < 1783:     # stalks after him, then charges the pipe
        if f < 1720:
            p = path(f, [(1700, SL), (1718, (-0.9, 0, 0.7))], smooth)
            o.update(yaw=snapy(f, [(1700, YTHROW), (1704, yaw_to(SL, (-0.9, 0, 0.7)))], 3) if f < 1716 else yaw_to((-0.9, 0, 0.7), S2), walk=1 if f < 1718 else 0, arms='wide', scream=1.0, blood=0.6, hunch=0.3, head_tilt=-10)
            return p, o
        p = path(f, [(1758, (-0.9, 0, 0.7)), (1781, S2)], easein)
        o.update(yaw=yaw_to((-0.9, 0, 0.7), S2), run=1 if 1758 <= f < 1781 else 0, arms='reach', scream=1.0, blood=0.6, hunch=0.4)
        if f < 1758: o.update(run=0, arms='wide', hunch=0.2, head_tilt=-10)
        return p, o
    if f < 1880:     # CRACK: head whipped round, staggers, both bleeding
        S2b = addv(S2, fwdv(yaw_to(JP2, S2)), 0.35)
        p = path(f, [(1784, S2), (1796, S2b)], easeout)
        o.update(yaw=yaw_to(S2, JP2), scream=snapv(f, [(1783, 1.0), (1790, 0.3), (1826, 0.5), (1845, 0.8)], 3), blood=0.8,
                 head_turn=snapv(f, [(1783, 0), (1785, -60), (1805, -25), (1826, 0)], 3), head_tilt=snapv(f, [(1783, 0), (1785, 25), (1805, 10), (1826, -6)], 3),
                 hunch=snapv(f, [(1783, 0.3), (1786, 0.7), (1826, 0.45), (1845, 0.3)], 4), arms=pick(f, [(1783, 'wide'), (1800, 'hang'), (1845, 'wide')]),
                 crouch=snapv(f, [(1783, 0.15), (1786, 0.4), (1810, 0.15)], 4))
        return p, o
    if f < 2193:     # charges; jaw wide over Jason
        S2b = addv(S2, fwdv(yaw_to(JP2, S2)), 0.35)
        p = path(f, [(1880, S2b), (1893, S3)], easein)
        jaw = snapv(f, [(1880, 0.6), (1912, 0.6), (1934, 1.0), (1958, 1.3)], 6) + 0.05 * math.sin(f * 1.3)
        o.update(yaw=YS3, run=1 if f < 1893 else 0, scream=jaw, blood=0.85, hunch=snapv(f, [(1880, 0.3), (1912, 0.4), (1958, 0.5)], 6),
                 arms='reach' if f < 1912 else 'hands', hands=((-0.35, 1.75, 0.55), (0.35, 1.75, 0.55)), sep=0.72 if f < 1978 else 0.66,
                 head_tilt=snapv(f, [(1912, 0), (1958, -12), (2006, -6)], 5))
        return (p if f < 1893 else S3), o
    if f < 2246:     # the mask goes on: the scream cuts off
        o.update(yaw=YS3, scream=lerp(1.25, 0.0, smooth(ramp(f, 2206, 2214))), blood=0.85, smask=1 if f >= 2208 else 0,
                 hunch=snapv(f, [(2193, 0.6), (2214, 0.3)], 5), arms=pick(f, [(2193, 'reach'), (2214, 'hang')]), head_tilt=snapv(f, [(2193, -8), (2214, 0)], 4))
        return S3, o
    if f < 2462:     # quiet. confused.
        o.update(yaw=snapy(f, [(2246, YS3), (2400, YS5)], 8), scream=0, blood=0.85, smask=1, hunch=0.22, arms='hang',
                 head_tilt=snapv(f, [(2246, 0), (2341, 0), (2362, 16), (2375, -16), (2388, 10), (2410, 0)], 4),
                 head_turn=snapv(f, [(2246, 0), (2293, 10), (2314, 0), (2362, -14), (2375, 14), (2388, 0)], 4))
        return S3, o
    # one swing: topples backwards
    u = ramp(f, 2464, 2476)
    o.update(yaw=YS5, scream=0, blood=1.0, smask=1, hunch=0.22 - 0.3 * min(1, ramp(f, 2462, 2466)), arms='wide' if f < 2476 else 'hang',
             pitch=-90 * easein(u) + (6 * math.sin(math.pi * ramp(f, 2476, 2482)) * (1 - ramp(f, 2476, 2482)) if f >= 2476 else 0),
             head_tilt=snapv(f, [(2462, 0), (2464, 30)], 2))
    return (S3[0], 0.2 * min(1, u * 1.4), S3[2]), o
def actors(f, sid):
    out = []; st = SID[sid][3]; ox = SX[st]
    if st == 'reel': return out
    if st == 'stage':
        jy = None if f < 284 else lerp(-2.4, 0.12, back(ramp(f, 284, 298)))
        if jy is not None:
            o = {'yaw': 22, 'mask': 1, 'arms': pick(f, [(284, 'hang'), (300, 'raise'), (321, 'hang'), (392, 'raise')]),
                 'head_tilt': snapv(f, [(284, 0), (300, -10), (321, 0)]), 'crouch': snapv(f, [(284, 0.6), (296, 0)], 5), 'hunch': snapv(f, [(284, 0.4), (296, 0.12)], 5),
                 'head_turn': snapv(f, [(284, 0), (360, 20)])}
            out.append(A('jason', o, (-1.6, jy, -0.6), 0.65, ox))
        wy = None if f < 352 else lerp(-2.8, 0.12, back(ramp(f, 352, 366)))
        if wy is not None:
            o = {'yaw': -22, 'hunch': snapv(f, [(352, 0.9), (370, 0.15), (400, 0.4)], 5), 'crouch': snapv(f, [(352, 0.6), (370, 0.1)], 5),
                 'arms': pick(f, [(352, 'cover'), (370, 'wide'), (395, 'up')]), 'scream': snapv(f, [(352, 0.0), (370, 1.0), (408, 0.6)], 3),
                 'head_turn': snapv(f, [(352, 0), (395, -20)]), 'head_tilt': snapv(f, [(352, 0), (380, -10), (400, 0)])}
            out.append(A('shy', o, (1.6, wy, -0.6), 0.65, ox))
        return out
    if st == 'camp':
        j = jason_camp(f)
        if j: out.append(A('jason', j[1], j[0], 0.65, ox))
        s = shy_camp(f)
        if s: out.append(A('shy', s[1], s[0], 0.65, ox))
        return out
    c = camper_house(f)
    if c: out.append(c)
    j = jason_house(f)
    if j: out.append(A('jason', j[1], j[0], 0.65, ox))
    s = shy_house(f)
    if s: out.append(A('shy', s[1], s[0], 0.65, ox))
    return out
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
def pop(f, c, ln=9): return back(ramp(f, c, c + 3)) * (1 - smooth(ramp(f, c + ln - 3, c + ln))) if c <= f < c + ln else 0.0
def keyv(f, keys):
    v = keys[0][1]
    for (k0, a), (k1, b) in zip(keys, keys[1:]):
        if f >= k1: v = b
        elif f >= k0: v = lerp(a, b, back(ramp(f, k0, k0 + 4))) if False else a
    for (k0, a), (k1, b) in zip(keys, keys[1:]):
        if k1 <= f < k1 + 5: return lerp(a, b, easeout(ramp(f, k1, k1 + 5)))
    return v
BLOODEV = [(1395, 'back', 2.6, 0), (1452, 'back', 2.2, 1), (1622, 'slam', 2.4, 2), (1654, 'slam', 2.6, 3), (1677, 'slam', 2.8, 4), (1784, 'face', 2.8, 5),
           (1893, 'clash', 1.8, 6), (2462, 'cut', 3.2, 7)]
def fx(f, sid, Cm):
    st = SID[sid][3]; ox = SX[st]; o = {}; cards = []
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
    if st == 'reel':
        def spin(g, t0, t1, tot):
            u = clamp((g - t0) / float(t1 - t0)); return tot * (1 - (1 - u) ** 3)
        if sid == 's61':
            for key, sg_ in (('T', -1), ('B', 1)):
                o['reel' + key] = 30 + sg_ * 14 * (f - 2726); o['reel' + key + 'v'] = sg_ * 14
        else:
            for key, t0, t1, tot, sg_, a0 in (('T', 170, 210, 750, -1, 30), ('B', 226, 268, 810, 1, 30)):
                o['reel' + key] = a0 + sg_ * spin(f, t0, t1, tot); o['reel' + key + 'v'] = sg_ * (spin(f + 0.5, t0, t1, tot) - spin(f - 0.5, t0, t1, tot))
            o['rwinT'] = back(ramp(f, 210, 220)); o['rwinB'] = back(ramp(f, 268, 278))
    if st == 'stage':
        o['vsin'] = back(ramp(f, 281, 296))
        o['vs'] = back(ramp(f, 323, 333)) * (1 - smooth(ramp(f, 342, 349))) if sid == 's08' else 0.0
        for s_, tx, c, v in (('s07', 'name_jason', 286, -0.34), ('s09', 'name_shy', 356, 0.36)):
            if sid == s_:
                k = back(ramp(f, c, c + 10)) * (1 - smooth(ramp(f, c + 30, c + 36)))
                if k > 0.01: cards.append(hud(tx, Cm, 0, v, 0.74 * k, 1.6, roll=3 if v < 0 else -3))
        for s_, tx, c in (('s07', 'tag_cantdie', 300), ('s09', 'tag_dontlook', 385)):
            if sid == s_:
                k = back(ramp(f, c, c + 8)) * (1 - smooth(ramp(f, c + 16 if s_ == 's07' else c + 24, c + 22 if s_ == 's07' else c + 30)))
                if k > 0.01: cards.append(hud(tx, Cm, 0.12, 0.28 if s_ == 's09' else -0.2, 0.62 * k, 1.5, roll=-5))
        burst(370, 'fx_scream', at('shy', None) and [at('shy')[0], at('shy')[1] + 0.5, at('shy')[2]], 0.8, 0.4, 16)
    if st == 'camp':
        o['cdoor'] = {'0': back(ramp(f, 621, 629), 1.2)} if f >= 621 else {}
        if sid == 's10':
            k = back(ramp(f, 420, 430)) * (1 - smooth(ramp(f, 452, 459)))
            if k > 0.01: cards.append(hud('tag_time', Cm, 0, 0.3, 0.7 * k, 1.5, roll=-4))
        if sid == 's22':
            s_ = at('shy')
            burst(969, 'fx_scream', s_ and [s_[0], s_[1] + 0.4, s_[2]], 1.2, 0.4, 20)
    if st == 'house':
        o['door'] = back(ramp(f, 1008, 1014), 1.0) if f >= 1008 else 0.0
        o['wallbreak'] = (f - 1122) / 30.0 if f >= 1122 else -1.0
        fl = 0.0
        for a_, b_, amt in ((143, 167, 0.8), (1136, 1196, 0.55), (1395, 1430, 0.5), (1517, 1553, 1.0), (1622, 1630, 0.8), (1654, 1662, 0.8), (1677, 1685, 0.8), (1934, 1990, 0.6), (2462, 2470, 1.0)):
            if a_ <= f < b_: fl = max(fl, amt)
        o['flicker'] = fl
        o['bset'] = keyv(f, [(0, 0.0), (1395, 0.12), (1445, 0.22), (1460, 0.5), (1622, 0.66), (1654, 0.76), (1677, 0.82), (1784, 0.92), (2462, 1.0)]) if f >= 997 else 0.0
        dn = {}
        for k_, c_ in ((3, 1622), (4, 1654), (2, 1677), (3, 1677)):
            if f >= c_: dn[str(k_)] = min(1.5, dn.get(str(k_), 0) + back(ramp(f, c_, c_ + 4)))
        o['dent'] = dn
        o['piperip'] = 1 if f >= 1724 else 0
        if f >= 1726:
            o['water'] = {'pos': [ox + 1.43, 2.05, -2.85], 'dir': (0.25, 0, 1.0)}
        if 1893 <= f: o['pipeat'] = [ox + 0.75, 0.05, -0.85, (0, 60, 0)]
        if 1445 <= f < 1688: o['machin'] = 1
        if 1688 <= f < 1704: o['machdrop'] = ramp(f, 1688, 1703); o['machend'] = [ox + MCH[0], MCH[1], MCH[2], (0, 25, 90)]
        if 1704 <= f < 2422: o['machat'] = [ox + MCH[0], MCH[1], MCH[2], (0, 25, 90)]
        if 1251 <= f < 2576: o['phoneat'] = [ox + PH[0], PH[1], PH[2], (-90, 30, 0)]
        o['cwhip'] = max(pop(f, 1236, 14), pop(f, 1395, 10), pop(f, 70, 10))
        # blood sprays from the wounds
        ev = None
        for c, kind, spd, sd in BLOODEV:
            if c <= f < c + 48: ev = (c, kind, spd, sd)
        if ev:
            c, kind, spd, sd = ev
            if kind == 'back': p = [ox + SHL[0], 1.75, SHL[2]]; out_ = (0.45, 0.55, 0.25)
            elif kind == 'slam': p = [ox - 2.35, 1.1, 0.3]; out_ = (0.7, 0.2, 0.0)
            elif kind == 'face': p = at('shy') or [ox, 1.9, 0]; out_ = (-0.5, 0.3, 0.4)
            elif kind == 'clash': p = [ox + (J3[0] + S3[0]) / 2, 1.6, (J3[2] + S3[2]) / 2]; out_ = (0, 0.4, 0)
            else: p = [ox + S3[0], 1.6, S3[2]]; out_ = (fwdv(YS5)[0] * -0.8, 0.4, fwdv(YS5)[2] * -0.8)
            o['blood'] = {'pos': p, 't': (f - c) / 30.0, 'seed': sd, 'spd': spd, 'out': out_}
        # phone screen
        if sid == 's18':
            k = back(ramp(f, 793, 803))
            cards.append(hud('phone_load', Cm, 0, 0.02, 0.62 * k, 0.5625, roll=-3 + math.sin(f * 0.1)))
        if sid == 's19':
            k = 1.0 + 0.25 * easeout(ramp(f, 858, 880))
            cards.append(hud('phone_face', Cm, 0, 0.02, 0.62 * k, 0.5625, roll=2 * math.sin(f * 0.13)))
        if sid == 's58':
            k = back(ramp(f, 2600, 2610))
            cards.append(hud('phone_face', Cm, 0.18, -0.2, 0.34 * k, 0.5625, roll=6))
        if 2462 <= f < 2482:
            k = 1.0 - smooth(ramp(f, 2470, 2482))
            if k > 0.01: cards.append(hud('fx_bloodscreen', Cm, 0, 0, 1.02, 0.5625, dist=0.3))
        k = smooth(ramp(f, 2459, 2462)) * (1 - smooth(ramp(f, 2465, 2471))) if 2459 <= f < 2471 else 0.0
        if k > 0.01: cards.append(bill('fx_smear', [ox + S3[0] - 0.2, 1.7, S3[2] - 0.2], Cm, 1.5 * k, roll=-12, toward=0.6))
        k = smooth(ramp(f, 1781, 1784)) * (1 - smooth(ramp(f, 1787, 1792))) if 1781 <= f < 1792 else 0.0
        if k > 0.01: cards.append(bill('fx_smear', [ox + S2[0] + 0.3, 1.95, S2[2] - 0.3], Cm, 1.2 * k, roll=20, toward=0.6))
        if sid == 's53':
            s_ = at('shy')
            k = back(ramp(f, 2362, 2370)) * (1 - smooth(ramp(f, 2386, 2393)))
            if s_ and k > 0.01: cards.append(bill('fx_qmark', [s_[0], s_[1] + 0.5, s_[2]], Cm, 0.55 * k, roll=8 * math.sin(f * 0.3), toward=0.1))
        if sid == 's56':
            k = back(ramp(f, 2486, 2498)) * (1 - smooth(ramp(f, 2526, 2534)))
            if k > 0.01: cards.append(hud('winner', Cm, 0, 0.3, 0.7 * k, 1.0, roll=-4 + 2 * math.sin(f * 0.15)))
        sh = at('shy'); ja = at('jason')
        burst(150, 'fx_scream', sh and [sh[0], sh[1] + 0.45, sh[2]], 0.8, 0.4, 14)
        burst(1008, 'fx_kick', [ox + 2.95, 1.4, 0.0], 0.95, 0.1)
        burst(1122, 'fx_kaboom', [ox + HOLE[0] - 0.1, 1.4, HOLE[2]], 1.1, 0.1, 14)
        burst(1219, 'fx_bam', [ox + JR[0] - 0.2, 2.2, JR[2] + 0.3], 0.7, 0.3)
        burst(1395, 'fx_squelch', [ox + SR[0] - 0.35, 2.45, SR[2] - 0.1], 0.7, 0.5)
        burst(1517, 'fx_scream', sh and [sh[0], sh[1] + 0.45, sh[2]], 0.9, 0.4, 16)
        burst(1622, 'fx_slam', [ox - 2.2, 1.6, 0.3], 0.9, 0.2)
        burst(1654, 'fx_slam', [ox - 2.2, 1.3, 0.4], 0.9, 0.2)
        burst(1677, 'fx_crunch', [ox - 2.2, 1.5, 0.2], 1.0, 0.2)
        burst(1698, 'fx_bam', [ox + 1.88, 1.9, -2.75], 0.9, 0.2)
        burst(1724, 'fx_rip', [ox + PIPE0[0] + 0.5, 2.55, PIPE0[2] + 0.5], 0.7, 0.2)
        burst(1784, 'fx_crack', sh, 0.95, 0.4)
        burst(1893, 'fx_thud', [ox + (J3[0] + S3[0]) / 2, 1.7, (J3[2] + S3[2]) / 2], 0.8, 0.5)
        burst(1960, 'fx_scream', sh and [sh[0], sh[1] + 0.5, sh[2]], 0.8, 0.4, 14)
        burst(2462, 'fx_slash', [ox + S3[0], 1.9, S3[2]], 1.0, 0.6)
    if cards: o['cards'] = cards
    return o
HITS = [(150, 0.04, 12), (969, 0.03, 16), (1009, 0.06, 14), (1122, 0.09, 18), (1219, 0.07, 14), (1395, 0.06, 14), (1517, 0.04, 20), (1622, 0.08, 14),
        (1654, 0.08, 14), (1677, 0.1, 16), (1698, 0.08, 14), (1724, 0.04, 10), (1784, 0.08, 16), (1893, 0.05, 12), (1960, 0.03, 16), (2462, 0.09, 18), (2476, 0.04, 10)]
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
