"""Ten Alarms: shot timeline -> data/frames.json for the Blender 3D driver.
Timed to Raw/voice.mp3 (28.4 s; word times in work/words_aligned.json) -> 860 frames @ 30 fps. World coords: three.js Y-up metres.
Set X offsets: bedroom 0 ('room', dawn or day by fx 'day'), bathroom 120 ('bath').
Every clause gets a story action (actor opts / fx) and a camera move (keys). Set changes are moving dissolves (xf)."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); TOTAL = 860
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ramp(f, a, b): return clamp((f - a) / float(b - a))
def smooth(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def easeout(t): t = clamp(t); return 1 - (1 - t) ** 3
def back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def L3(a, b, t): return [lerp(x, y, t) for x, y in zip(a, b)]

SHOTS = [  # id, first, last, set, dissolve frames into the next shot
    ('s01', 0, 135, 'room', 8), ('s02', 136, 228, 'room', 8), ('s03', 229, 330, 'room', 8), ('s04', 331, 400, 'room', 0),
    ('s05', 401, 437, 'room', 6), ('s06', 438, 520, 'room', 8), ('s07', 521, 578, 'room', 8), ('s08', 579, 685, 'room', 8),
    ('s09', 686, 725, 'room', 8), ('s10', 726, 859, 'bath', 0)]
def shot_at(f):
    for s in SHOTS:
        if s[1] <= f <= s[2]: return s
    return SHOTS[-1]

# ---------- camera keys: (frame, pos, look, fov, roll, ease into this key) ----------
def K(f, p, l, fov=50, roll=0.0, ease='smooth'): return (f, p, l, fov, roll, ease)
BED = (-1.5, 0.73, -2.2)        # your feet (root) lying on your back in bed; head toward the back wall (-z)
FACE = (-1.5, 0.75, -3.45)      # roughly where your face is when lying in bed
PHONE = (-0.72, 0.6, -3.5); ACLK = (-0.47, 0.6, -3.52); WCLK = (0.55, 2.1, -3.97)
BA = 120
CAM = {
  's01': [K(0, (-0.85, 1.55, -1.85), (-1.15, 0.62, -3.5), 50, -4), K(52, (-0.3, 0.82, -3.1), (-0.72, 0.6, -3.52), 26, 3, 'smooth'),
          K(75, (-0.15, 0.95, -3.0), (-0.7, 0.62, -3.52), 30, -2), K(108, (-0.38, 0.8, -3.15), (-0.72, 0.6, -3.52), 24, 2.5, 'easeout'), K(135, (-0.5, 1.4, -2.05), (-1.1, 0.64, -3.5), 46, -1.5)],
  's02': [K(136, (0.9, 1.25, -0.3), (0.45, 1.55, -3.2), 52, 3, 'easeout'), K(180, (0.55, 1.45, -0.7), (0.45, 1.7, -3.4), 48, -2), K(228, (0.25, 1.35, -0.9), (0.4, 1.6, -3.3), 44, 2.5)],
  's03': [K(229, (-0.7, 1.1, -2.55), (-0.6, 0.64, -3.6), 46, -3, 'easeout'), K(270, (-0.6, 0.95, -2.85), (-0.6, 0.66, -3.6), 38, 3), K(300, (-0.9, 1.25, -2.45), (-0.62, 0.7, -3.55), 48, -2.5, 'easeout'), K(330, (-0.75, 1.05, -2.7), (-0.6, 0.72, -3.6), 40, 2)],
  's04': [K(331, (-0.6, 2.4, -1.3), (-1.5, 0.75, -3.0), 50, 2, 'easeout'), K(368, (-1.0, 2.55, -1.6), (-1.5, 0.8, -3.1), 46, -2), K(400, (-0.8, 2.3, -1.9), (-1.4, 0.8, -3.2), 42, 1.5)],
  's05': [K(401, (-1.1, 2.05, -2.3), (-1.5, 0.78, -3.3), 46, -3, 'easeout'), K(437, (-1.25, 1.8, -2.6), (-1.5, 0.8, -3.4), 42, 2)],
  's06': [K(438, (-0.55, 1.6, -1.9), (-1.0, 0.7, -3.4), 48, 2, 'easeout'), K(470, (-0.6, 1.5, -2.25), (-0.85, 0.65, -3.5), 42, -2.5), K(498, (-1.0, 1.85, -2.0), (-1.5, 0.78, -3.3), 46, 2, 'easeout'), K(520, (-1.1, 1.7, -2.2), (-1.5, 0.8, -3.4), 42, -1.5)],
  's07': [K(521, (0.35, 1.5, -0.6), (0.5, 1.9, -3.6), 46, -3, 'easeout'), K(548, (0.5, 1.4, 0.1), (-0.4, 1.25, -2.4), 54, 2.5, 'easeout'), K(578, (0.3, 1.35, 0.2), (-0.5, 1.1, -2.3), 52, -1.5)],
  's08': [K(579, (0.9, 1.6, -0.6), (-0.6, 0.8, -2.8), 50, 2, 'easeout'), K(615, (0.6, 1.5, -0.8), (-0.4, 1.0, -2.6), 46, -2.5), K(645, (1.2, 1.55, -0.5), (0.3, 1.1, -2.4), 50, 2, 'easeout'),
          K(685, (1.9, 1.5, -0.4), (2.0, 1.0, -2.3), 52, -2)],
  's09': [K(686, (1.3, 1.45, 0.3), (2.3, 0.95, -1.9), 52, -3, 'easeout'), K(705, (1.1, 1.3, 0.1), (2.3, 0.9, -1.85), 50, 2.5), K(725, (0.9, 1.35, 0.2), (2.2, 1.0, -1.85), 48, -1.5)],
  's10': [K(726, (BA - 0.2, 1.6, 0.4), (BA - 1.6, 1.3, -2.6), 50, 3, 'easeout'), K(770, (BA - 0.8, 1.5, -0.1), (BA - 1.45, 1.4, -2.4), 48, -2.5), K(800, (BA - 1.1, 1.75, 0.1), (BA - 1.55, 1.75, -2.5), 52, 2, 'easeout'),
          K(830, (BA - 0.6, 1.45, -0.4), (BA - 1.75, 1.25, -2.7), 44, -2), K(859, (BA - 0.4, 1.5, 0.0), (BA - 1.6, 1.3, -2.6), 48, 1.5)],
}
EASE = {'smooth': smooth, 'easeout': easeout, 'linear': lambda t: t}
def cam_at(f, sid):
    ks = CAM[sid]
    if f <= ks[0][0]: k = ks[0]; p, l, fov, roll = k[1], k[2], k[3], k[4]
    elif f >= ks[-1][0]: k = ks[-1]; p, l, fov, roll = k[1], k[2], k[3], k[4]
    else:
        for a, b in zip(ks, ks[1:]):
            if a[0] <= f <= b[0]:
                u = EASE[b[5]]((f - a[0]) / float(b[0] - a[0])); p, l = L3(a[1], b[1], u), L3(a[2], b[2], u); fov = lerp(a[3], b[3], u); roll = lerp(a[4], b[4], u); break
    n = [0.010 * math.sin(f * 0.21 + i * 1.7) + 0.005 * math.sin(f * 0.53 + i * 2.9) for i in range(3)]
    s0 = shot_at(f)[1]; p = [p[0] + n[0] + 0.0012 * (f - s0), p[1] + n[1], p[2] + n[2]]; l = [l[0] + n[1] * 0.5, l[1] + n[2] * 0.5, l[2]]
    return {'pos': p, 'look': l, 'fov': fov, 'roll': roll + 0.6 * math.sin(f * 0.07)}

# ---------- actors ----------
def A(who, opts, pos, s=0.65, flip=False): return {'id': 0, 'who': who, 'opts': opts, 'flip': flip, 'x': pos[0], 'y': pos[1], 'z': pos[2], 's': s}
def blink(f, seed): return ((f + seed * 37) % 97) < 4
def talk(f, on): return (0.35 + 0.45 * abs(math.sin(f * 0.9))) if on else 0
def asleep(f, extra=None):
    o = {'pose': 'lie', 'expr': 'sleepy', 'snore': 1, 'L': 'hang', 'R': 'hang', 'blink': False}; o.update(extra or {}); return o
CARRY0 = (-0.35, -2.75); DOORP = (2.55, -2.15)
def carry_path(f):
    """Clock position (x, z), scale, walk, lift, strain for the carry gag (s08-s09)."""
    s = back(ramp(f, 590, 612)); lift = smooth(ramp(f, 618, 640)); w = ramp(f, 640, 646) * (1 - ramp(f, 683, 690))
    u = smooth(ramp(f, 642, 688)); x = lerp(CARRY0[0], DOORP[0] - 0.55, u); z = lerp(CARRY0[1], DOORP[1] - 0.2, u)
    return {'x': x, 'z': z, 's': s, 'walk': w, 'lift': lift, 'strain': 1 if 625 <= f < 690 else 0, 'yaw': -15 + 30 * u}
def actors(f, sid):
    out = []
    if sid == 's01':
        out.append(A('you', asleep(f), BED))
    elif sid == 's02':     # flash-forward: dressed, ID badge up, shocked, the clock already says 8:05
        sh = f >= 158
        out.append(A('you', {'expr': 'shock' if sh else 'neutral', 'L': 'up' if sh else 'hang', 'R': 'holdUp', 'talk': 0, 'blink': blink(f, 2), 'look': 0.3 if f < 158 else -0.2,
                             'wobble': 1 if 160 <= f < 176 else 0}, (0.25, 0, -2.45)))
    elif sid == 's03':
        out.append(A('you', asleep(f), BED))
    elif sid == 's04':
        out.append(A('you', asleep(f, {'R': 'lap' if f > 372 else 'hang'}), BED))
    elif sid == 's05':     # one eye on the camera: "Do you know why?"
        out.append(A('you', {'pose': 'lie', 'expr': 'think', 'look': 0.6, 'L': 'hang', 'R': 'hang', 'blink': f > 425 and f < 429}, BED))
    elif sid == 's06':     # swipe the alarm off, flop back, Zzz; "dummy": the pillow bonk
        sw = 440 <= f < 462
        out.append(A('you', {'pose': 'lie', 'expr': 'sleepy' if f < 500 else ('shock' if f < 512 else 'nervous'), 'snore': 1 if 466 <= f < 500 else 0,
                             'L': 'hang', 'R': 'point' if sw else 'hang', 'blink': False, 'tremble': 1 if 502 <= f < 512 else 0}, BED))
    elif sid == 's07':     # "Of course you're late": the clock jumps to 8:05, you leap out of bed
        hop = 0.35 * math.sin(math.pi * ramp(f, 548, 562))
        out.append(A('you', {'expr': 'shock', 'L': 'up', 'R': 'up', 'blink': False, 'wobble': 1 if f >= 562 else 0, 'look': -0.3}, (-0.55, hop, -2.25)))
    elif sid in ('s08', 's09'):
        c = carry_path(f)
        if sid == 's08' and f < 618:
            out.append(A('you', asleep(f, {'snore': 1}), BED))
        elif f < 690:     # lifted and carried, still asleep on top of the clock
            lift = smooth(ramp(f, 618, 640)); top = 0.39 + 0.8 * c['s'] + 0.19
            x = lerp(BED[0], c['x'], lift); y = lerp(BED[1], top + 0.06 * math.sin(f * 0.45) * c['walk'], lift); z = lerp(BED[2], c['z'] + 0.7, lift)
            out.append(A('you', asleep(f, {'snore': 1}), (x, y, z)))
        elif f < 698:     # dropped
            u = ramp(f, 690, 698); out.append(A('you', asleep(f, {'expr': 'shock', 'snore': 0}), (DOORP[0] - 0.55, lerp(1.4, 0.2, u * u), DOORP[1] + 0.5)))
        else:             # lands on your feet, grumpy, awake
            sq = 0.12 * max(0, 1 - (f - 698) / 8.0)
            out.append(A('you', {'expr': 'angry' if f >= 704 else 'shock', 'L': 'hip', 'R': 'hip' if f < 712 else 'point', 'blink': blink(f, 3), 'squash': sq, 'look': -0.4}, (DOORP[0] - 0.3, 0, DOORP[1] + 0.35)))
    elif sid == 's10':    # the friend, "on the way", still in the shower
        out.append(A('tropa', {'expr': 'grin' if f < 790 else ('laugh' if f < 820 else 'beam'), 'L': 'wave' if 800 <= f < 830 else 'hang', 'R': 'holdUp', 'propR': 'phone',
                               'talk': talk(f, 760 <= f < 790), 'blink': blink(f, 4), 'look': 0.4 if f < 760 else 0.0}, (BA - 1.95, 0.08, -2.8)))
    return out

def fx(f, sid):
    o = {}
    if SHOTS[[s[0] for s in SHOTS].index(sid)][3] == 'room':
        day = sid in ('s02', 's07', 's08', 's09'); o['day'] = 1 if day else 0
        o['wclk'] = 300 if not day else (485 if sid != 's07' else lerp(300, 485, smooth(ramp(f, 525, 545))))
        if sid == 's02': o['wclk'] = lerp(300, 485, easeout(ramp(f, 140, 175)))
        o['aclk'] = 360 if sid in ('s03', 's04', 's05', 's06') else 300
        o['ph'] = 'ph0'
        if sid == 's01': o['ph'] = 'ph%d' % min(10, max(0, int((f - 34) / 9) + 1)) if f >= 34 else 'ph0'; o['ten'] = back(ramp(f, 62, 76)) if f >= 62 else 0
        if sid == 's02': o['late'] = back(ramp(f, 182, 196)) if f >= 182 else 0; o['ph'] = 'ph10'
        if sid in ('s03', 's04', 's05'): o['ph'] = 'phring'; o['ring'] = 1; o['notes'] = 1
        if sid == 's03': o['vol'] = min(5, int(ramp(f, 270, 318) * 5.99))
        if sid == 's04': o['vol'] = 5 if f < 345 else -1
        if sid == 's06': o['ph'] = 'phring' if f < 452 else 'phoff'; o['ring'] = 1 if f < 452 else 0; o['notes'] = 1 if f < 452 else 0
        if sid in ('s01', 's04') or (sid == 's06' and 466 <= f < 500): o['zzz'] = 1
        if sid == 's08' and f < 618: o['zzz'] = 1
        if sid == 's06' and f >= 488: o['bonk'] = ramp(f, 488, 522)
        if sid == 's06' and f >= 512: o['dizzy'] = 1; o['dizzyp'] = (-1.5, 1.0, -3.45)
        if sid == 's07': o['late'] = back(ramp(f, 548, 560)) if f >= 548 else 0; o['thud'] = ramp(f, 562, 585) if f >= 562 else -1; o['thudp'] = (-0.55, 0.05, -2.25)
        if sid in ('s08', 's09') and f >= 586: o['carry'] = carry_path(f)
        if sid == 's09': o['thud'] = ramp(f, 698, 722) if f >= 698 else -1; o['thudp'] = (DOORP[0] - 0.3, 0.05, DOORP[1] + 0.35)
    else:
        o['water'] = 1; o['steam'] = 1; o['fog'] = smooth(ramp(f, 726, 820)); o['chat'] = back(ramp(f, 752, 768)) if f >= 752 else 0
        o['otw'] = back(ramp(f, 780, 794)) if f >= 780 else 0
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
