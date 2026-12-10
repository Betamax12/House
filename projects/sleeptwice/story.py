"""Sleep Paralysis ("Only Once"): shot timeline -> data/frames.json for the Blender 3D driver.
Timed to work/voice_tight.wav (74.8 s) -> 2252 frames @ 30 fps. World coords: three.js Y-up metres.
Set X offsets: dorm 0 ('dorm' day / 'dormn' night), home 120, plane 240, library 360, brain 480, gym 600.
Every clause gets a story action (actor opts / fx) and a camera move (keys). Set changes are moving dissolves (xf)."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); TOTAL = 2252
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(f, a, b): return clamp((f - a) / float(b - a))
def smooth(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def easeout(t): t = clamp(t); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def L3(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]

SHOTS = [  # id, first, last, set, dissolve frames into the next shot
    ('s01', 0, 184, 'dormn', 0), ('s02', 185, 305, 'dormn', 8), ('s03', 306, 430, 'dorm', 0), ('s04', 431, 564, 'dorm', 8),
    ('s05', 565, 620, 'home', 0), ('s06', 621, 686, 'home', 8), ('s07', 687, 742, 'dormn', 8), ('s08', 743, 789, 'plane', 8),
    ('s09', 790, 854, 'library', 8), ('s10', 855, 1058, 'dorm', 0), ('s11', 1059, 1210, 'dorm', 8), ('s12', 1211, 1465, 'brain', 8),
    ('s13', 1466, 1586, 'dormn', 8), ('s14', 1587, 1683, 'gym', 8), ('s15', 1684, 1827, 'library', 8), ('s16', 1828, 1989, 'dormn', 8),
    ('s17', 1990, 2073, 'dorm', 8), ('s18', 2074, 2251, 'dormn', 0)]
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]

# ---------- camera keys: (frame, pos, look, fov, roll, ease into this key) ----------
def K(f, p, l, fov=50, roll=0.0, ease='smooth'): return (f, p, l, fov, roll, ease)
BED = (-1.5, 0.73, -2.2)        # your feet (root) when lying on your back in the dorm bed; head toward the wall (-z)
CHEST = (-1.5, 0.8, -2.5)     # the shadow sits on your legs/stomach, so your face stays in view past it
HO, PL, LB, BR, GY = 120, 240, 360, 480, 600
CAM = {
  's01': [K(0, (-1.3, 2.15, -1.8), (-1.5, 0.78, -2.95), 40, -4), K(22, (-1.15, 2.4, -1.5), (-1.5, 0.76, -2.95), 44, 3), K(52, (-1.2, 2.7, -1.2), (-1.5, 0.75, -3.0), 50, -2, 'easeout'), K(96, (-1.6, 2.75, -1.7), (-1.5, 0.8, -3.0), 48, 2), K(128, (-1.35, 2.75, -1.85), (-1.5, 0.8, -3.05), 46, -1.5, 'easeout'), K(184, (-1.55, 2.7, -1.8), (-1.5, 0.82, -3.1), 44, 1.5)],
  's02': [K(185, (-0.75, 2.25, -0.7), (-1.85, 1.15, -3.6), 52, -2, 'easeout'), K(240, (-0.95, 2.2, -0.9), (-1.9, 1.2, -3.7), 50, 2), K(253, (-1.25, 2.25, -0.95), (-2.1, 1.2, -3.7), 50, -2, 'easeout'), K(282, (-1.1, 2.2, -0.75), (-2.0, 1.15, -3.65), 52, 1.5), K(305, (-0.5, 2.2, -0.3), (-1.8, 1.05, -3.4), 54, -1.5, 'easeout')],
  's03': [K(306, (1.5, 1.35, -0.6), (1.45, 1.15, -3.5), 52, 2, 'easeout'), K(346, (1.75, 1.3, -1.1), (1.5, 1.05, -3.3), 46, -2),
          K(375, (1.1, 1.35, -1.6), (1.35, 1.05, -3.2), 44, 1.5, 'easeout'), K(400, (1.45, 1.2, -1.8), (1.7, 1.0, -3.1), 40, -1.5, 'easeout'),
          K(430, (1.25, 1.3, -1.55), (1.6, 1.05, -3.1), 44, 1.5)],
  's04': [K(431, (0.2, 1.5, 0.4), (2.2, 1.0, -1.9), 52, -2, 'easeout'), K(470, (0.5, 1.4, 0.1), (2.3, 1.0, -1.9), 48, 2),
          K(494, (0.8, 1.3, -0.2), (2.4, 1.0, -1.8), 46, -2, 'easeout'), K(530, (0.7, 1.35, -0.1), (2.35, 0.95, -1.85), 46, 1.5),
          K(564, (0.3, 1.5, 0.3), (1.75, 1.1, -2.0), 52, -1.5, 'easeout')],
  's05': [K(565, (HO + 0.2, 1.55, -0.3), (HO + 0.6, 1.25, -2.6), 50, 2, 'easeout'), K(590, (HO + 0.75, 1.45, -0.7), (HO + 0.6, 1.25, -2.6), 44, -2, 'easeout'),
          K(620, (HO + 1.25, 1.45, -0.6), (HO + 1.0, 1.2, -2.6), 46, 1.5)],
  's06': [K(621, (HO + 2.7, 1.5, -0.4), (HO + 3.4, 1.2, -2.6), 52, -2, 'easeout'), K(652, (HO + 3.0, 1.4, -0.8), (HO + 3.35, 1.25, -2.6), 44, 2, 'easeout'),
          K(686, (HO + 3.55, 1.45, -0.7), (HO + 3.3, 1.25, -2.6), 42, -1.5)],
  's07': [K(687, (-0.55, 2.65, -1.0), (-1.5, 0.6, -3.0), 54, 2, 'easeout'), K(716, (-1.3, 2.75, -1.6), (-1.5, 0.78, -3.0), 48, -2, 'easeout'), K(742, (-1.5, 2.72, -1.75), (-1.5, 0.82, -3.05), 46, 1.5)],
  's08': [K(743, (PL + 1.2, 1.35, -0.4), (PL + 0.15, 1.05, -2.1), 50, -2, 'easeout'), K(764, (PL + 0.75, 1.3, -0.9), (PL + 0.1, 1.05, -2.1), 44, 2, 'easeout'),
          K(789, (PL + 0.6, 1.4, -0.8), (PL + 0.15, 1.05, -2.2), 44, -1.5)],
  's09': [K(790, (LB + 1.0, 1.7, 0.2), (LB + 0.3, 0.95, -2.3), 54, 2, 'easeout'), K(812, (LB + 0.7, 1.55, -0.3), (LB + 0.2, 0.95, -2.3), 48, -2, 'easeout'),
          K(838, (LB + 0.2, 1.5, -0.6), (LB + 0.0, 1.0, -2.3), 44, 2, 'easeout'), K(854, (LB + 0.0, 1.45, -0.7), (LB - 0.1, 1.0, -2.3), 42, -1)],
  's10': [K(855, (1.55, 1.4, -0.35), (1.5, 1.2, -3.4), 50, -2, 'easeout'), K(890, (1.8, 1.55, -0.9), (1.6, 1.6, -3.95), 46, 2, 'easeout'),
          K(925, (1.2, 1.55, -1.1), (1.55, 1.65, -3.95), 44, -2, 'easeout'), K(960, (1.85, 1.35, -1.3), (1.45, 1.1, -3.4), 42, 1.5, 'easeout'),
          K(988, (1.4, 1.5, -0.8), (1.85, 1.4, -3.7), 48, -2, 'easeout'), K(1036, (1.45, 1.6, -1.0), (1.8, 1.45, -3.8), 48, 2.5, 'easeout'),
          K(1058, (1.1, 1.55, -1.25), (1.4, 1.5, -3.95), 46, -1)],
  's11': [K(1059, (1.75, 1.3, -1.3), (1.45, 1.05, -3.4), 38, 2, 'easeout'), K(1090, (1.4, 1.45, -1.0), (1.5, 1.3, -3.6), 46, -2, 'easeout'),
          K(1125, (1.65, 1.7, -1.4), (1.6, 1.55, -3.95), 48, 2, 'easeout'), K(1170, (1.5, 1.65, -1.9), (1.55, 1.5, -3.95), 46, -1.5, 'smooth'),
          K(1210, (1.3, 1.45, -1.4), (1.5, 1.1, -3.4), 44, 1.5, 'easeout')],
  's12': [K(1211, (BR + 0.3, 1.9, 1.2), (BR + 0.0, 1.3, -2.5), 58, -2, 'easeout'), K(1250, (BR - 1.0, 1.5, -0.4), (BR - 1.45, 1.1, -2.5), 46, 2, 'easeout'),
          K(1290, (BR + 0.2, 1.65, -0.3), (BR + 0.9, 1.6, -3.4), 48, -2, 'easeout'), K(1336, (BR + 0.9, 1.55, -0.2), (BR + 1.2, 1.6, -3.4), 46, 2, 'easeout'),
          K(1379, (BR + 0.1, 1.6, 0.3), (BR - 0.2, 1.35, -2.8), 52, -2, 'easeout'), K(1430, (BR - 1.05, 1.4, -0.35), (BR - 1.45, 1.15, -2.5), 44, 2, 'easeout'),
          K(1465, (BR - 0.4, 1.45, -0.2), (BR - 1.4, 1.15, -2.5), 46, -1.5)],
  's13': [K(1466, (-0.4, 2.1, -0.9), (-1.5, 1.2, -3.0), 52, 2, 'easeout'), K(1505, (-0.75, 1.75, -1.4), (-1.5, 1.05, -3.0), 46, -2, 'easeout'),
          K(1524, (0.2, 1.9, -0.2), (-1.3, 1.2, -3.0), 56, 2, 'easeout'), K(1560, (0.0, 2.0, -0.4), (-1.4, 1.15, -3.0), 54, -2),
          K(1586, (-0.3, 2.05, -0.6), (-1.45, 1.15, -3.0), 52, 1.5)],
  's14': [K(1587, (GY + 1.3, 1.45, 0.2), (GY + 0.3, 1.0, -2.3), 52, -2, 'easeout'), K(1619, (GY + 1.2, 1.35, 0.2), (GY + 0.4, 1.0, -1.8), 46, 2, 'easeout'),
          K(1658, (GY + 1.7, 1.45, 0.4), (GY + 0.35, 1.0, -1.5), 46, -2, 'easeout'), K(1683, (GY + 1.8, 1.4, 0.35), (GY + 0.35, 1.0, -1.5), 46, 1.5)],
  's15': [K(1684, (LB - 0.2, 1.8, 0.5), (LB + 0.4, 1.0, -2.3), 56, 2, 'easeout'), K(1734, (LB + 0.5, 1.75, 0.3), (LB + 0.5, 1.3, -2.6), 54, -2, 'easeout'),
          K(1762, (LB + 0.2, 1.55, -0.3), (LB - 0.3, 1.1, -2.3), 46, 2, 'easeout'), K(1790, (LB + 1.3, 1.55, -0.2), (LB + 1.1, 1.1, -2.3), 46, -2, 'easeout'),
          K(1827, (LB + 1.1, 1.6, 0.0), (LB + 0.8, 1.1, -2.3), 50, 1.5)],
  's16': [K(1828, (-0.5, 2.0, -0.6), (-1.0, 1.4, -3.95), 50, -2, 'easeout'), K(1851, (-0.35, 2.2, -2.4), (-1.0, 0.64, -3.6), 46, 2, 'easeout'),
          K(1894, (-1.35, 2.75, -1.6), (-1.5, 0.78, -3.0), 50, -2, 'easeout'), K(1924, (-0.55, 2.1, -1.15), (-1.5, 0.8, -2.6), 50, 2, 'easeout'),
          K(1960, (-0.75, 2.0, -1.35), (-1.5, 0.8, -2.75), 46, -1.5, 'easeout'), K(1989, (-0.6, 1.9, -1.2), (-1.5, 0.95, -2.9), 48, 1.5)],
  's17': [K(1990, (-0.1, 1.35, -0.4), (-1.15, 0.95, -2.6), 48, 2, 'easeout'), K(2020, (-0.35, 1.3, -0.7), (-1.15, 0.95, -2.6), 46, -2, 'easeout'),
          K(2044, (-0.2, 1.4, -0.6), (-1.15, 1.0, -2.6), 46, 2, 'easeout'), K(2073, (-0.15, 1.45, -0.45), (-1.15, 1.0, -2.6), 48, -1)],
  's18': [K(2074, (-0.3, 2.25, -2.3), (-1.0, 0.62, -3.6), 48, -3), K(2100, (-0.4, 2.15, -2.45), (-1.02, 0.64, -3.6), 46, 2), K(2125, (1.0, 1.95, -0.8), (-1.05, 0.8, -2.6), 48, 2, 'easeout'), K(2160, (0.9, 1.9, -0.9), (-1.06, 0.85, -2.65), 46, -2), K(2194, (0.7, 1.8, -1.1), (-1.1, 0.85, -2.7), 46, 2, 'easeout'), K(2222, (0.6, 1.6, -1.3), (-1.2, 0.7, -2.6), 52, -2.5, 'easeout'), K(2251, (0.5, 1.55, -1.25), (-1.2, 0.75, -2.7), 50, 1.5)],
}
EASE = {'smooth': smooth, 'easeout': easeout}
def cam_at(f, sid):
    ks = CAM[sid]
    if f <= ks[0][0]: k = ks[0]; p, l, fov, roll = k[1], k[2], k[3], k[4]
    elif f >= ks[-1][0]: k = ks[-1]; p, l, fov, roll = k[1], k[2], k[3], k[4]
    else:
        for a, b in zip(ks, ks[1:]):
            if a[0] <= f <= b[0]:
                u = EASE[b[5]]((f - a[0]) / float(b[0] - a[0])); p, l = L3(a[1], b[1], u), L3(a[2], b[2], u); fov = lerp(a[3], b[3], u); roll = lerp(a[4], b[4], u); break
    # never parked: a slow drift + subtle handheld noise on every frame
    n = [0.012 * math.sin(f * 0.21 + i * 1.7) + 0.006 * math.sin(f * 0.53 + i * 2.9) for i in range(3)]
    s0 = shot_at(f)[1]; p = [p[0] + n[0] + 0.0012 * (f - s0), p[1] + n[1], p[2] + n[2]]; l = [l[0] + n[1] * 0.5, l[1] + n[2] * 0.5, l[2]]
    return {'pos': p, 'look': l, 'fov': fov, 'roll': roll + 0.6 * math.sin(f * 0.07)}

# ---------- actors ----------
def A(who, opts, pos, s=0.65, flip=False): return {'id': 0, 'who': who, 'opts': opts, 'flip': flip, 'x': pos[0], 'y': pos[1], 'z': pos[2], 's': s}
def blink(f, seed): return ((f + seed * 37) % 97) < 4
def talk(f, on): return (0.35 + 0.45 * abs(math.sin(f * 0.9))) if on else 0
def shake(f, a): return a * math.sin(f * 2.3)
def alt(f, per, a, b): return a if int(f / (per * 30)) % 2 == 0 else b
def actors(f, sid):
    n = int(sid[1:]); out = []
    if sid in ('s01', 's07', 's13', 's16', 's18', 's02'):
        pass
    # ---------------- dorm at night: you in bed, the shadow ----------------
    if sid == 's01':
        # HOOK (RULEBOOK H39): frame 0 already shows the shadow on your sleeping chest; it lunges at your face by 1.6 s,
        # and your eyes snap open on the voice's "wake" (2.15 s = f64; f62 keeps the frames rendered before this edit unchanged)
        wake = f >= 62
        out.append(A('you', {'pose': 'lie', 'expr': 'shock' if wake else 'sleepy', 'frozen': wake, 'tremble': 1 if 96 <= f < 128 else 0, 'L': 'hang', 'R': 'hang', 'blink': False}, BED))
        lunge = math.sin(math.pi * ramp(f, 34, 62)); u = 1 + 0.12 * lunge
        lean = 22 * lunge + 25 * smooth(ramp(f, 128, 160))
        out.append(A('shadow', {'reach': 0.3 + 0.4 * lunge + 0.5 * smooth(ramp(f, 128, 165)), 'lean': lean, 'grow': u}, (CHEST[0], 0.62, CHEST[2]), 0.52))
    elif sid == 's02':
        out.append(A('you', {'pose': 'lie', 'expr': 'shock' if f < 253 else 'nervous', 'frozen': True, 'L': 'hang', 'R': 'hang'}, BED))
        out.append(A('shadow', {'reach': 0.5 + 0.3 * math.sin(f * 0.1), 'lean': 20, 'grow': 1, 'wave': 1 if f >= 260 else 0}, (CHEST[0], 0.62, CHEST[2]), 0.52))
    elif sid == 's07':
        out.append(A('you', {'pose': 'lie', 'expr': 'sleepy' if f < 700 else 'shock', 'frozen': f >= 700, 'L': 'hang', 'R': 'hang'}, BED))
        rise = smooth(ramp(f, 700, 722)); out.append(A('shadow', {'reach': 0.6, 'lean': 20 * rise, 'grow': 0.4 + 0.6 * rise}, (CHEST[0] + 0.55 * (1 - rise), 0.62 - 0.9 * (1 - rise), CHEST[2]), 0.52))
    elif sid == 's13':
        out.append(A('you', {'pose': 'lie', 'expr': 'shock', 'frozen': True, 'L': 'hang', 'R': 'hang'}, BED))
        out.append(A('shadow', {'reach': 0.5, 'lean': 15, 'grow': 1, 'flicker': 1 if f >= 1514 else 0}, (CHEST[0], 0.62, CHEST[2]), 0.52))
    elif sid == 's16':
        if f < 1894:   # bedtime 11:00: you climb in and settle, then the clock jumps to 7:00 (eight hours)
            out.append(A('you', {'pose': 'lie', 'expr': 'smile' if f < 1880 else 'sleepy', 'L': 'hang', 'R': 'hang', 'blink': blink(f, 1)}, BED))
        else:
            st = f >= 1960
            out.append(A('you', {'pose': 'lie', 'expr': 'shock' if f < 1924 else ('think' if f < 1960 else 'beam'), 'frozen': not st, 'toe': 1 if 1924 <= f < 1965 else 0,
                                 'L': 'hang', 'R': 'hang' if not st else 'thumb'}, BED))
            if f < 1972:
                g = back(ramp(f, 1897, 1915)) * (1 - ramp(f, 1960, 1972)); out.append(A('shadow', {'reach': 0.55, 'lean': 18, 'grow': g}, (CHEST[0], 0.62, CHEST[2]), 0.52))
    elif sid == 's18':
        # you sleep on your side (tennis ball on your back); the shadow climbs on, can't sit, slides off and tumbles to the floor
        out.append(A('you', {'pose': 'side', 'expr': 'sleepy', 'snore': 1, 'L': 'hang', 'R': 'hang'}, (-1.5, 0.77, -2.2)))
        if f >= 2112:
            u = smooth(ramp(f, 2121, 2165)); x = lerp(-1.2, -1.55, u); y = lerp(0.0, 0.62, u); z = lerp(-1.6, -2.5, u)
            if f >= 2205: v = ramp(f, 2205, 2232); x = lerp(-1.55, -0.6, v); y = 0.62 + 0.35 * math.sin(math.pi * v) - 0.62 * v * v; z = -2.5 + 0.0 * v
            out.append(A('shadow', {'reach': 0.7 if f < 2181 else (0.2 if f < 2205 else 0.9), 'lean': 25 if f < 2181 else -10, 'grow': 1, 'confused': 1 if 2181 <= f < 2205 else 0,
                                    'tumble': ramp(f, 2205, 2232), 'dazed': 1 if f >= 2232 else 0}, (x, max(0.0, y), z), 0.52))
    # ---------------- dorm by day ----------------
    elif sid in ('s03', 's10', 's11'):
        DESKP = (1.45, 0.46, -3.62)
        if sid == 's03':
            ex = 'bored' if f < 380 else 'sleepy'; R = 'point' if 347 <= f < 380 else 'hold'
            out.append(A('you', {'pose': 'sit', 'expr': ex, 'R': R, 'L': 'chin' if f >= 390 else 'hold', 'look': 0.3, 'blink': blink(f, 1)}, DESKP))
        elif sid == 's10':
            ex = 'think' if f < 986 else ('smirk' if f < 1036 else 'grin'); R = alt(f, 0.35, 'hold', 'desk') if f < 986 else 'point'
            out.append(A('you', {'pose': 'sit', 'expr': ex, 'R': R, 'L': 'hold' if f < 986 else 'hip', 'look': -0.3 if f < 986 else 0.6, 'blink': blink(f, 1), 'tilt': 20 if 946 <= f < 975 else 0}, DESKP))
            if f >= 986:   # the demon peeks out from behind the board, wearing a VISITOR badge
                u = smooth(ramp(f, 988, 1010)); out.append(A('shadow', {'reach': 0.2, 'lean': -8, 'grow': 1, 'nervous': 1 if f >= 1036 else 0}, (lerp(2.6, 2.3, u), 0.85, -3.55), 0.55))
        else:
            ex = 'shock' if f < 1110 else ('think' if f < 1180 else 'shock')
            out.append(A('you', {'pose': 'sit', 'expr': ex, 'R': 'mouth' if f < 1100 else 'point', 'L': 'hold', 'look': 0.6 if f >= 1100 else 0, 'blink': blink(f, 1)}, DESKP))
            out.append(A('shadow', {'reach': 0.1, 'lean': -10, 'grow': 1, 'nervous': 1}, (2.3, 0.85, -3.55), 0.55))
    elif sid == 's04':
        laugh = f >= 471
        out.append(A('roomie', {'pose': 'sit', 'expr': 'laugh' if laugh else 'grin', 'R': 'holdUp' if f < 494 else 'hold', 'propR': 'laptop' if f < 494 else None, 'L': 'mouth' if laugh else 'hang',
                                'talk': talk(f, 494 <= f < 545), 'look': -0.6, 'yaw': -80}, (2.6, 0.55, -1.7)))
        out.append(A('you', {'expr': 'stern' if f < 520 else 'angry', 'R': 'cross', 'L': 'cross', 'look': 0.6, 'blink': blink(f, 1)}, (1.3, 0, -2.2)))
    elif sid == 's17':
        spin = smooth(ramp(f, 2028, 2050)) * (1 - smooth(ramp(f, 2058, 2073)))
        out.append(A('you', {'pose': 'sit', 'expr': 'grin' if f < 2050 else 'beam', 'R': 'holdUp' if f < 2026 else 'thumb', 'propR': 'tennisball' if f < 2026 else None,
                             'L': 'hold' if f < 2026 else 'hip', 'spin': 165 * spin, 'ball': 1 if f >= 2026 else 0, 'look': 0.3, 'yaw': 80}, (-1.1, 0.55, -2.6)))
    # ---------------- home: Mom, Grandpa ----------------
    elif sid == 's05':
        out.append(A('mom', {'expr': 'smile' if f < 600 else 'beam', 'R': 'holdUp' if f < 600 else 'hold', 'propR': 'garlic' if f < 600 else None, 'L': 'hip' if f < 600 else 'hold',
                             'look': 0.3, 'blink': blink(f, 3)}, (HO + 0.6, 0, -2.75)))
    elif sid == 's06':
        out.append(A('grandpa', {'expr': 'stern' if f < 650 else 'smirk', 'R': 'staff', 'propR': 'broom', 'L': 'point' if 653 <= f < 680 else 'hip', 'talk': talk(f, 653 <= f < 680),
                                 'look': -0.3, 'blink': blink(f, 4)}, (HO + 3.35, 0, -2.75), 0.65))
    # ---------------- plane ----------------
    elif sid == 's08':
        out.append(A('you', {'pose': 'sit', 'expr': 'shock', 'frozen': True, 'L': 'lap', 'R': 'lap'}, (PL + 0.1, 0.5, -2.35)))
        out.append(A('shadow', {'reach': 0.6, 'lean': 25, 'grow': back(ramp(f, 745, 762))}, (PL + 0.38, 0.6, -2.45), 0.45))
        out.append(A('ex3', {'pose': 'sit', 'expr': 'sleepy', 'L': 'lap', 'R': 'lap', 'snore': 1}, (PL + 0.65, 0.5, -2.35)))
        out.append(A('ex4', {'pose': 'sit', 'expr': 'sleepy', 'L': 'lap', 'R': 'lap', 'snore': 1}, (PL - 0.45, 0.5, -3.45)))
    # ---------------- library ----------------
    elif sid == 's09':
        out.append(A('you', {'pose': 'sit', 'expr': 'shock' if f >= 797 else 'sleepy', 'frozen': f >= 797, 'L': 'desk', 'R': 'desk'}, (LB + 0.2, 0.46, -2.75)))
        for k, (fa, dx) in enumerate(((797, -0.45), (815, 0.5))):
            if f >= fa: out.append(A('shadow', {'reach': 0.5, 'lean': 10, 'grow': back(ramp(f, fa, fa + 14))}, (LB + 0.2 + dx, 0.55, -3.15), 0.5))
        out.append(A('ex1', {'pose': 'sit', 'expr': 'think', 'L': 'chin', 'R': 'desk', 'blink': blink(f, 5)}, (LB + 1.4, 0.46, -2.75)))
        out.append(A('ex2', {'pose': 'sit', 'expr': 'sleepy', 'L': 'desk', 'R': 'desk', 'snore': 1}, (LB - 1.0, 0.46, -2.75)))
    elif sid == 's15':
        # four students; the one in four (you) gets the shadow, then it comes AGAIN for another
        for k, (who, x) in enumerate((('ex1', -0.6), ('you', 0.2), ('ex2', 1.0), ('ex3', 1.8))):
            hit = (who == 'you' and f >= 1762) or (who == 'ex2' and f >= 1802)
            out.append(A(who, {'pose': 'sit', 'expr': 'shock' if hit else ['think', 'bored', 'smile', 'think'][k], 'frozen': hit, 'L': 'desk', 'R': 'desk', 'blink': blink(f, k)}, (LB + x, 0.46, -2.75)))
        if f >= 1762: out.append(A('shadow', {'reach': 0.5, 'lean': 10, 'grow': back(ramp(f, 1762, 1776))}, (LB + 0.2, 0.55, -3.2), 0.5))
        if f >= 1802: out.append(A('shadow', {'reach': 0.5, 'lean': 10, 'grow': back(ramp(f, 1802, 1816))}, (LB + 1.0, 0.55, -3.2), 0.5))
    # ---------------- brain HQ ----------------
    elif sid == 's12':
        pull = f >= 1256 and f < 1440
        out.append(A('you', {'expr': 'think' if f < 1256 else ('smirk' if f < 1379 else ('shock' if f < 1440 else 'beam')), 'R': 'holdUp' if pull else 'point', 'L': 'holdUp' if pull else 'hip',
                             'look': -0.4, 'blink': blink(f, 1)}, (BR - 1.55, 0, -2.3)))
        out.append(A('ex4', {'expr': 'sleepy' if f < 1379 else 'shock', 'L': 'hang', 'R': 'chin' if f < 1379 else 'up', 'look': 0.4}, (BR + 1.05, 0, -2.75)))
    # ---------------- gym ----------------
    elif sid == 's14':
        off = f >= 1605
        x = GY + 0.3; zz = -2.05 + (0.75 * smooth(ramp(f, 1605, 1620)) if off else 0)
        wob = (math.sin(f * 0.5) * 0.06) if 1619 <= f < 1660 else 0
        out.append(A('you', {'expr': 'smile' if not off else ('shock' if f < 1658 else 'nervous'), 'walk': 1 if not off else 0, 'L': 'hang' if not off else 'up', 'R': 'hang' if not off else 'point',
                             'wobble': 1 if 1619 <= f < 1660 else 0, 'look': 0.3, 'yaw': 70 if not off else None}, (x + wob, 0.19 if not off and f < 1612 else 0, zz)))
        out.append(A('ex1', {'expr': 'grin', 'R': 'holdUp', 'L': 'holdUp', 'look': -0.5, 'blink': blink(f, 6)}, (GY - 1.2, 0, -2.7)))
    return out

def fx(f, sid):
    n = int(sid[1:]); o = {}
    if sid in ('s01', 's02', 's07', 's13', 's16', 's18'):
        o['clock'] = '1100' if (sid == 's16' and f < 1846) else ('700' if sid == 's16' and f < 1880 else '312')
        if sid == 's16' and 1846 <= f < 1867: o['clock'] = '700'
        if sid == 's16' and 1867 <= f < 1894: o['clock'] = '1100'
        o['cglow'] = 1 if sid in ('s01', 's18') and f < (60 if sid == 's01' else 2120) else 0.4
        o['xs'] = 9 if sid != 's02' else min(9, int(ramp(f, 255, 300) * 9.99)); o['notepulse'] = 1 if sid == 's02' and 196 <= f < 240 else 0
        o['beam'] = smooth(ramp(f, 1514, 1530)) if sid == 's13' else 0
        o['ball'] = 1 if sid == 's18' else 0
        o['zzz'] = 1 if sid == 's18' and f >= 2181 else 0
        o['toe'] = 1 if sid == 's16' and 1924 <= f < 1965 else 0
        o['poof'] = ramp(f, 1960, 1985) if sid == 's16' and f >= 1960 else -1
        o['thud'] = ramp(f, 2230, 2251) if sid == 's18' and f >= 2230 else -1
        o['moon'] = 1
    elif sid in ('s03', 's04', 's10', 's11', 's17'):
        o['exams'] = min(3, int(ramp(f, 345, 372) * 3.99)) if sid == 's03' else 3
        o['app'] = back(ramp(f, 388, 402)) if sid == 's03' else 0
        o['rows'] = 0 if sid in ('s03', 's04') else (min(9, int(ramp(f, 877, 985) * 9.99)) if sid == 's10' else 9)
        o['hi'] = 1 if sid == 's11' and f >= 1110 else 0
        o['stamp'] = back(ramp(f, 1034, 1046)) if sid == 's10' and f >= 1034 else (1 if sid == 's11' else 0)
        o['demonplus'] = 1 if sid == 's04' and f >= 520 else 0
        o['icons'] = [1 if f >= a else 0 for a in (901, 923, 946)] if sid == 's10' else [0, 0, 0]
        o['sew'] = 1 if sid == 's17' and f < 2026 else 0
    elif sid in ('s05', 's06'):
        o['box'] = smooth(ramp(f, 600, 615)) if sid == 's05' else 1
        o['cat'] = 1
    elif sid == 's08':
        o['seatbelt'] = 1 if (f // 12) % 2 == 0 else 0
    elif sid in ('s09', 's15'):
        o['one4'] = back(ramp(f, 1738, 1752)) if sid == 's15' else 0
        o['again'] = back(ramp(f, 1786, 1800)) if sid == 's15' and f >= 1786 else 0
    elif sid == 's12':
        o['lever'] = 0 if f < 1256 else (1 if f < 1440 else 1 - back(ramp(f, 1440, 1452)))   # 1 = muscles OFF (pulled down)
        o['mind'] = 1 if 1379 <= f < 1452 else 0
        o['dream'] = 1 if 1290 <= f < 1452 else 0
        o['alarm'] = 1 if 1379 <= f < 1452 else 0
    elif sid == 's14':
        o['belt'] = 1
    return o

def state(f, sid):
    s = [x for x in SHOTS if x[0] == sid][0]; C = cam_at(f, sid)
    d = math.dist(C['pos'], C['look'])
    return {'sid': sid, 'set': s[3], 'cam': C, 'dof': {'focus': d, 'cinf': 0}, 'actors': actors(f, sid), 'fx': fx(f, sid)}
frames = []
for f in range(TOTAL):
    S = shot_at(f); r = {'f': f, **state(f, S[0])}; i = SHOTS.index(S); XF = S[4]
    if XF and i < len(SHOTS) - 1 and f > S[2] - XF: w = (f - (S[2] - XF)) / (XF + 1.0); r['blend'] = {'w': w, **state(f, SHOTS[i + 1][0])}
    frames.append(r)
os.makedirs(os.path.join(H, 'data'), exist_ok=True)
json.dump(frames, open(os.path.join(H, 'data', 'frames.json'), 'w'))
print('frames', len(frames))
