# ================================================================== CAMP BY THE LAKE AT 3:13 AM ('camp': x 600) ==================================================================
# Lake water z < -6.5 (shore -6.5 .. -5). The arena is the open grass between the shore and the cabins. Tall pines (7-10 m) ring it: the west
# forest (x < -6) is where Siren Head comes from. Three young pines (T1..T3) along z ~1 east of the arena snap when Jason is thrown through them.
# Cabins C1 (4.5, 7.5), C2 (10, 4.5), C3 (-2.5, 10) with glass windows (they burst on the scream). The camp siren pole at (-4, 5) and a dead
# lamp post at (2, 3.5); power lines run from the pole to the cabins. The camp radio sits on C1's porch table.
SET_X['camp'] = 600; CG = grp('set_camp', (600, 0, 0)); SETS['camp'] = CG
SET_LOOK['camp'] = ('#0f1c3c', 0.45, 0.5, (0.62, 0.72, 1.0))
import random as _cr
CR = _cr.Random(313)
obj('cground', g_plane(90, 90), mat_tex('grass2', rep=(24, 24)), (0, 0, 0), (-P2, 0, 0), CG, ink=0)
for i, (a, b) in enumerate((((7.5, -3.2), (1.0, 0.8)), ((1.0, 0.8), (4.3, 5.6)), ((1.0, 0.8), (-2.2, 8.0)), ((4.3, 5.6), (9.0, 3.6)))):   # trodden paths
    ln = math.dist(a, b); cx, cz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; ang = math.atan2(b[0] - a[0], b[1] - a[1])
    obj('cpath', g_plane(1.5, ln + 0.8), mat_tex('mud', rep=(1, ln / 1.5)), (cx, 0.004 + 0.001 * i, cz), (-P2, 0, ang), CG, ink=0)
obj('cshore', g_plane(90, 2.6), mat_tex('mud', rep=(36, 1)), (0, 0.003, -5.9), (-P2, 0, 0), CG, ink=0)
CWAT = mat_toon('#1a3466', 0.06, 0.85, emit='#14295a', emit_s=0.7)
obj('cwater', g_plane(120, 70), CWAT, (0, -0.12, -42.0), (-P2, 0, 0), CG, ink=0)
obj('csky', g_plane(700, 260), mat_tex('nightsky', unlit=True), (0, 80, -80), parent=CG, ink=0)
for nm_, lc_, rt_ in (('cskyw', (-110, 80, 0), (0, P2, 0)), ('cskye', (110, 80, 0), (0, -P2, 0)), ('cskyn', (0, 80, 110), (0, math.pi, 0))): obj(nm_, g_plane(700, 260), mat_tex('skyfill', unlit=True), lc_, rt_, CG, ink=0)
obj('cmoon', g_sphere(4.2, 24, 16), mat_emit('#f2f4ff', 4.0), (-7, 24, -74), parent=CG, ink=0, shadow=False, smooth=True)
obj('cmoonr', g_plane(4.4, 34), mat_toon('#c9d6ff', 0.1, 0.5, emit='#a8b8ff', emit_s=1.6), (-6, -0.1, -40), (-P2, 0, 0), CG, ink=0, shadow=False)
for k in range(40):   # rocks along the waterline
    x_ = -22 + k * 1.15 + CR.uniform(-0.3, 0.3); r_ = CR.uniform(0.14, 0.36)
    obj('crock', g_sphere(1.0, 10, 7), mat_toon(['#5c5a56', '#6c6862', '#4c4a48'][k % 3], 0.9, 0.05), (x_, r_ * 0.4, -6.6 + CR.uniform(-0.3, 0.3)), parent=CG, ink=0.004, smooth=True).scale = (r_ * 1.3, r_ * 0.7, r_)
PINEC = mat_toon('#13281e', 0.9, 0.02); PINEC2 = mat_toon('#0f2018', 0.9, 0.02); PINEC3 = mat_toon('#18321f', 0.9, 0.02); TRKC = mat_toon('#2a1a10')
def _cpine(x_, z_, h_, m=PINEC, parent=None):
    T_ = grp('cpine', (x_, 0, z_), parent=parent or CG); r0 = 0.32 * h_
    obj('cptr', g_cyl(0.1 + 0.02 * h_, 0.14 + 0.025 * h_, 0.22 * h_, 8), TRKC, (0, 0.11 * h_, 0), parent=T_, ink=0.004)
    for j in range(4): obj('cpcone', g_cone(r0 * (1 - j * 0.2), h_ * 0.36, 9), m, (0, 0.2 * h_ + j * h_ * 0.18 + h_ * 0.18, 0), parent=T_, ink=0.006)
    return T_
for k in range(26):   # the west forest (Siren Head's woods) - leave a lane at z -4 .. 0 for him to step out of
    x_ = -6.5 - (k % 6) * 2.3 - CR.uniform(0, 1.2); z_ = -5 + (k // 6) * 3.6 + CR.uniform(-1, 1)
    if x_ > -10 and -4.5 < z_ < 0.5: continue
    _cpine(x_, z_, 7.5 + CR.uniform(0, 3.0), [PINEC, PINEC2, PINEC3][k % 3])
for k in range(34):   # the ring behind the cabins + east side
    a_ = math.radians(-20 + k * 6.2); r_ = 15.5 + (k % 4) * 1.7
    x_, z_ = r_ * math.cos(a_) + 1.5, r_ * math.sin(a_) + 2.0
    if z_ < -4.5: continue
    _cpine(x_, z_, 7.0 + (k % 5) * 0.8, [PINEC2, PINEC, PINEC3][k % 3])
for k in range(40):   # the far shore
    x_ = -50 + k * 2.6 + CR.uniform(-0.8, 0.8); _cpine(x_, -48 - CR.uniform(0, 4), 7 + CR.uniform(0, 4), PINEC2)
_cpine(-5.4, -3.2, 9.6, PINEC3); _cpine(-5.9, 1.6, 9.0, PINEC)   # the two pines Siren Head steps out between ("a neck as tall as a pine")
# three young pines that snap (hinge at y 0.9)
TBRK = []
for (x_, z_, h_) in ((2.5, 0.62, 4.8), (4.0, 0.78, 5.2), (5.5, 0.92, 4.6)):
    T_ = grp('ctb', (x_, 0, z_), parent=CG)
    obj('ctbs', g_cyl(0.13, 0.16, 0.9, 8), TRKC, (0, 0.45, 0), parent=T_, ink=0.004)
    obj('ctbj', g_cone(0.16, 0.18, 8), mat_toon('#d8c29a', 0.9, 0.0), (0, 0.92, 0), parent=T_, ink=0.003)    # splintered stump top
    TP = grp('ctbt', (0, 0.9, 0), parent=T_)
    obj('ctbtr', g_cyl(0.1, 0.13, 1.2, 8), TRKC, (0, 0.6, 0), parent=TP, ink=0.004)
    for j in range(3): obj('ctbc', g_cone(1.2 - j * 0.28, h_ * 0.34, 9), PINEC3, (0, 0.6 + j * h_ * 0.2 + h_ * 0.15, 0), parent=TP, ink=0.005)
    TBRK.append(TP)
# cabins
WOODC = mat_tex('boards', rep=(2, 1)); ROOFC = mat_toon('#2c2420', 0.9, 0.05); TRIM = mat_toon('#d9d2c0', 0.7, 0.05)
GLASS = mat_toon('#3a5a8a', 0.05, 0.9, emit='#1c2c4a', emit_s=0.5); DARKW = mat_toon('#05070c', 0.9, 0.0)
PANES = []; CABS = []
def cabin(name, x_, z_, ry, porch=False):
    C_ = grp(name, (x_, 0, z_), (0, ry, 0), CG); CABS.append(C_)
    obj(name + 'b', g_box(4.2, 2.6, 3.4), WOODC, (0, 1.3, 0), parent=C_, ink=0.006)
    for s in (-1, 1): obj(name + 'r', g_box(2.5, 0.12, 3.8), ROOFC, (s * 1.08, 3.15, 0), (0, 0, s * -0.62), C_, ink=0.006)
    obj(name + 'gable', g_box(4.0, 0.9, 3.2), WOODC, (0, 2.85, 0), parent=C_, ink=0.004).scale = (0.62, 1, 1)
    obj(name + 'door', g_box(0.9, 1.9, 0.06), mat_toon('#5a3020', 0.7, 0.1), (0.9, 0.95, -1.73), parent=C_, ink=0.004)
    obj(name + 'step', g_box(1.2, 0.2, 0.6), mat_toon('#4a3a2a'), (0.9, 0.1, -2.0), parent=C_, ink=0.004)
    for wx in (-1.0,):
        obj(name + 'wf', g_box(1.1, 0.95, 0.08), TRIM, (wx, 1.55, -1.72), parent=C_, ink=0.004)
        obj(name + 'wd', g_box(0.95, 0.8, 0.05), DARKW, (wx, 1.55, -1.735), parent=C_, ink=0)
        for px in (-0.24, 0.24):
            for py in (-0.2, 0.2): PANES.append(obj(name + 'pane', g_box(0.44, 0.37, 0.02), GLASS, (wx + px, 1.55 + py, -1.77), parent=C_, ink=0.002, shadow=False))
    for wz in (-0.6, 0.8):   # side windows
        obj(name + 'sf', g_box(0.08, 0.9, 1.0), TRIM, (-2.12, 1.55, wz), parent=C_, ink=0.004)
        PANES.append(obj(name + 'spane', g_box(0.02, 0.76, 0.86), GLASS, (-2.15, 1.55, wz), parent=C_, ink=0.002, shadow=False))
    if porch:
        obj(name + 'porch', g_box(4.2, 0.18, 1.6), mat_tex('planks', rep=(2, 1)), (0, 0.18, -2.5), parent=C_, ink=0.005)
        for px in (-1.9, 1.9): obj(name + 'pp', g_cyl(0.06, 0.06, 2.4, 8), mat_toon('#3e2a1a'), (px, 1.4, -3.2), parent=C_, ink=0.004)
        obj(name + 'pr', g_box(4.2, 0.1, 1.8), ROOFC, (0, 2.62, -2.55), (-0.12, 0, 0), C_, ink=0.005)
    return C_
C1 = cabin('cab1', 4.5, 7.5, math.radians(-8), porch=True); C2 = cabin('cab2', 10.0, 4.5, math.radians(-50)); C3 = cabin('cab3', -2.5, 10.5, math.radians(12))
sign(CG, 'ccamp', 'campsign', 2.2, 1.0, (8.2, 1.6, -1.8), rot=(0, -0.5, 0))
obj('ccampp1', g_cyl(0.06, 0.07, 2.2, 8), mat_toon('#3e2a1a'), (7.25, 1.1, -1.25), parent=CG, ink=0.004)
obj('ccampp2', g_cyl(0.06, 0.07, 2.2, 8), mat_toon('#3e2a1a'), (9.15, 1.1, -2.35), parent=CG, ink=0.004)
# the camp radio on C1's porch table
RAD = grp('cradio', (0.9, 0, -2.6), parent=C1)
obj('crtab', g_box(0.9, 0.08, 0.6), mat_toon('#4a3020', 0.8, 0.05), (0, 0.85, 0), parent=RAD, ink=0.004)
for px, pz in ((-0.38, -0.24), (0.38, -0.24), (-0.38, 0.24), (0.38, 0.24)): obj('crleg', g_cyl(0.025, 0.025, 0.66, 6), mat_toon('#3a2618'), (px, 0.5, pz), parent=RAD, ink=0.002)
obj('crbox', g_rbox(0.5, 0.3, 0.2, 0.04, 3), mat_toon('#7a3a2a', 0.5, 0.2), (0, 1.04, 0), parent=RAD, ink=0.004)
obj('crgrill', g_circle(0.09, 20), mat_toon('#1a1414', 0.8, 0.1), (-0.12, 1.04, -0.105), (P2, 0, 0), RAD, ink=0.002)
RDIAL = obj('crdial', g_box(0.16, 0.08, 0.01), mat_emit('#ffb84a', 3.0), (0.12, 1.06, -0.105), parent=RAD, ink=0, shadow=False)
obj('crant', g_cyl(0.006, 0.006, 0.5, 6), mat_toon('#c8c8c8', 0.3, 0.6), (0.18, 1.42, 0), (0, 0, -0.4), RAD, ink=0.002)
RADL = lamp(RAD, 0, 1.15, -0.4, 0, (1.0, 0.7, 0.35), 0.15)
# the camp siren pole + the dead lamp post + power lines
CSP = grp('csiren', (-4.0, 0, 5.0), parent=CG)
POLEM = mat_toon('#4a3626', 0.9, 0.03); HORNM = mat_toon('#9a9fa3', 0.5, 0.4, emit='#9a9fa3', emit_s=0.1)
obj('cspole', g_cyl(0.13, 0.17, 7.5, 10), POLEM, (0, 3.75, 0), parent=CSP, ink=0.005)
obj('csarm', g_box(1.8, 0.12, 0.12), POLEM, (0, 6.9, 0), parent=CSP, ink=0.004)
CSH = grp('cshorn', (0, 7.35, 0.1), parent=CSP)
obj('csbox', g_cyl(0.22, 0.22, 0.4, 14), HORNM, (0, 0, 0), parent=CSH, ink=0.004)
for k in range(4):
    a_ = k * P2; h_ = grp('csh', (0, 0, 0), (0, a_, 0), CSH)
    obj('cshc', g_cone(0.22, 0.6, 14, True), HORNM, (0, 0, 0.45), (-P2, 0, 0), h_, ink=0.004)
    obj('cshm', g_circle(0.2, 16), DARKW, (0, 0, 0.74), parent=h_, ink=0)
obj('csbox2', g_box(0.4, 0.5, 0.25), mat_toon('#5a6a5a', 0.6, 0.2), (0, 1.6, 0.2), parent=CSP, ink=0.004)
obj('cssign', g_box(0.36, 0.2, 0.02), mat_emit('#ffd23a', 0.0), (0, 1.75, 0.33), parent=CSP, ink=0)
LP = grp('clamp', (1.8, 0, 3.4), parent=CG)
obj('clpp', g_cyl(0.06, 0.08, 3.6, 8), mat_toon('#2a2a2e', 0.5, 0.4), (0, 1.8, 0), parent=LP, ink=0.004)
obj('clph', g_cone(0.28, 0.25, 14, True), mat_toon('#2a2a2e', 0.5, 0.4), (0, 3.6, 0), parent=LP, ink=0.004)
obj('clpb', g_sphere(0.1, 10, 8), mat_toon('#d8d8d0', 0.2, 0.5), (0, 3.52, 0), parent=LP, ink=0)   # dead bulb
def _wire(a, b, sag=0.4, n=10):
    pts = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n - sag * math.sin(math.pi * i / n), a[2] + (b[2] - a[2]) * i / n) for i in range(n + 1)]
    for p, q in zip(pts, pts[1:]):
        ln = math.dist(p, q); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2)
        o_ = obj('cwire', g_cyl(0.012, 0.012, ln, 5), mat_toon('#101010'), m, parent=CG, ink=0, shadow=False)
        d = Vector((q[0] - p[0], q[1] - p[1], q[2] - p[2])).normalized(); o_.rotation_mode = 'QUATERNION'; o_.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d)
for b in ((4.5, 3.0, 5.6), (9.0, 2.9, 3.2), (-2.5, 3.0, 8.6), (1.8, 3.5, 3.4)): _wire((-4.0 + 0.85, 6.9, 5.0), b)
# ground clutter: bushes, ferns, a canoe rack, a firewood pile, fireflies
for k in range(36):
    x_, z_ = CR.uniform(-12, 13), CR.uniform(-5, 12)
    if -3 < x_ < 8 and -5 < z_ < 3.5: continue
    obj('cbush', g_sphere(1.0, 10, 7), mat_toon(['#1e3a24', '#244a2c', '#1a3020'][k % 3], 0.9, 0.0), (x_, 0.14, z_), parent=CG, ink=0.004, smooth=True).scale = (CR.uniform(0.35, 0.7), CR.uniform(0.22, 0.4), CR.uniform(0.35, 0.7))
obj('ccanoe', g_rbox(0.7, 0.3, 3.6, 0.15, 3), mat_toon('#2f6fb8', 0.6, 0.1), (9.5, 0.16, -5.3), (0, 0.3, 0), CG, ink=0.005)
obj('ccanoe2', g_rbox(0.7, 0.3, 3.4, 0.15, 3), mat_toon('#c84a30', 0.6, 0.1), (11.0, 0.16, -4.6), (0, 0.5, 0), CG, ink=0.005)
for k in range(9): obj('clog', g_cyl(0.11, 0.11, 1.0, 9), mat_tex('logs', rep=(1, 1)), (12.2 + (k % 3) * 0.23, 0.12 + (k // 3) * 0.2, 1.5), (P2, 0, 0), CG, ink=0.003)
FFLY = [obj('cffly', g_sphere(0.03, 6, 4), mat_emit('#d8ff7a', 4.0), (0, 0, 0), parent=CG, ink=0, shadow=False, share='cffly') for _ in range(14)]
FFP = [(CR.uniform(-6, 12), CR.uniform(0.5, 2.2), CR.uniform(-4, 9), CR.uniform(0, 6)) for _ in range(14)]
# FX pools: glass shards, splash, lake ripples, sparks (wire), static rings
SHARDM = mat_toon('#bcd8ff', 0.05, 0.9, emit='#8ab4ff', emit_s=1.2)
SHARDS = [obj('cshard', g_box(0.08, 0.06, 0.005), SHARDM, (0, 0, 0), parent=ROOT, ink=0, shadow=False, share='cshard') for _ in range(60)]
SPLM = mat_toon('#e8f2ff', 0.2, 0.4, emit='#c8dcff', emit_s=1.4)
SPL = [obj('csplash', g_sphere(1.0, 10, 7), SPLM, (0, 0, 0), parent=ROOT, ink=0.003, smooth=True, shadow=False, share='csplash') for _ in range(36)]
SPLR = [obj('csplr', g_ring(0.92, 1.0, 40), SPLM, (0, 0, 0), (-P2, 0, 0), ROOT, ink=0, shadow=False, share='csplr') for _ in range(3)]
RIPC = [obj('crip', g_ring(0.9, 1.0, 20), mat_toon('#a8c0ff', 0.2, 0.3, emit='#8aa8ff', emit_s=1.0), (CR.uniform(-14, 14), -0.1, CR.uniform(-20, -7)), (-P2, 0, 0), CG, ink=0, shadow=False, share='crip') for _ in range(18)]
RIPPH = [CR.uniform(0, 1) for _ in RIPC]
ZAP = spark_pool(None, 18, '#bfe8ff', 6)
SRING = [obj('csring', g_torus(1.0, 0.03, 40, 6), mat_emit('#ff5a3a', 2.5), (0, 0, 0), parent=ROOT, ink=0, shadow=False, share='csring') for _ in range(4)]
MOONC = bpy.data.lights.new('cmoonl', 'SPOT'); MOONC.energy = 30000; MOONC.color = (0.55, 0.68, 1.0); MOONC.spot_size = math.radians(80); MOONC.spot_blend = 0.6; MOONC.shadow_soft_size = 0.5
_cm = bpy.data.objects.new('cmoonl', MOONC); S.collection.objects.link(_cm); _cm.parent = CG; _cm.location = (-8, 26, -18)
_cmt = bpy.data.objects.new('cmoont', None); S.collection.objects.link(_cmt); _cmt.parent = CG; _cmt.location = (1, 0, 0)
_c = _cm.constraints.new('TRACK_TO'); _c.target = _cmt; _c.track_axis = 'TRACK_NEGATIVE_Z'; _c.up_axis = 'UP_Y'
CAMPL = [lamp(CG, -2, 9.0, 6.0, 900, (0.55, 0.65, 1.0), 4.0), lamp(CG, 6, 7.0, -3.0, 700, (0.6, 0.7, 1.0), 4.0), lamp(CG, -6, 10.0, -6.0, 900, (0.5, 0.6, 1.0), 5.0),
         lamp(CG, 2, 3.0, 2.0, 160, (0.6, 0.7, 1.0), 3.0)]
GLOWL = lamp(ROOT, 0, -50, 0, 0, (1.0, 0.25, 0.15), 1.5)   # red light from Siren Head's horns (placed per frame)
def anim_camp(f):
    t = f / 30.0
    tb = FXS.get('tbreak') or [0, 0, 0]
    for i, TP in enumerate(TBRK):
        a_ = tb[i] if i < len(tb) else 0; TP.rotation_euler = (0, 0, math.radians(-a_))
    for o_, ph in zip(RIPC, RIPPH):
        u = (t * 0.6 + ph) % 1.0; s_ = 0.2 + 1.4 * u; o_.scale = (s_, s_, 1); o_.hide_render = u > 0.9
    for o_, (x_, y_, z_, ph) in zip(FFLY, FFP):
        o_.location = (x_ + 0.4 * math.sin(t * 0.7 + ph), y_ + 0.25 * math.sin(t * 1.3 + ph * 2), z_ + 0.4 * math.cos(t * 0.6 + ph)); o_.hide_render = (math.sin(t * 2.1 + ph * 3) < -0.3)
    cs = FXS.get('csiren', 0.0); CSH.rotation_euler = (0, t * 3.0 * (cs > 0), 0.03 * cs * math.sin(t * 60))
    rd = FXS.get('radio', 0.0); RDIAL.hide_render = rd < 0.05; RADL.data.energy = 40 * rd * (0.7 + 0.3 * math.sin(t * 23))
    gl = FXS.get('glass')
    for o_ in PANES: o_.hide_render = gl is not None
    if gl is not None:
        g_t = gl['t']
        for k, o_ in enumerate(SHARDS):
            src = gl['src'][k % len(gl['src'])]; rr = _cr.Random(900 + k)
            v = (rr.uniform(-1.2, 1.2), rr.uniform(1.0, 3.2), rr.uniform(-1.2, 1.2)); tt = g_t * (0.8 + 0.4 * rr.random())
            y_ = src[1] + v[1] * tt - 4.9 * tt * tt
            o_.hide_render = y_ < 0.01 or g_t > 2.5
            o_.location = (src[0] + v[0] * tt * 2.2, max(0.01, y_), src[2] + v[2] * tt * 2.2); o_.rotation_euler = (tt * 9 + k, tt * 7, k)
    else:
        for o_ in SHARDS: o_.hide_render = True
    sp = FXS.get('splash')
    if sp:
        s_t = sp['t']; p = sp['pos']
        for k, o_ in enumerate(SPL):
            rr = _cr.Random(700 + k); a_ = rr.uniform(0, math.tau); r0 = rr.uniform(0.5, 4.5) * sp.get('w', 1.0)
            vy = rr.uniform(5, 11); y_ = vy * s_t - 4.9 * s_t * s_t; o_.hide_render = y_ < -0.1 or s_t > 3.0
            sz = rr.uniform(0.25, 0.6) * (1 + s_t)
            o_.location = (p[0] + math.cos(a_) * r0 * (1 + s_t * 0.6) * (1 if k % 2 else 0.6), max(-0.1, y_), p[2] + math.sin(a_) * r0 * 0.6 * (1 + s_t * 0.6)); o_.scale = (sz, sz * 1.3, sz)
        for k, o_ in enumerate(SPLR):
            u = s_t * 0.8 - k * 0.3; o_.hide_render = not (0 < u < 2.5); s2 = 1 + 7 * max(0, u); o_.location = (p[0], -0.08, p[2]); o_.scale = (s2 * 1.4, s2, 1)
    else:
        for o_ in SPL + SPLR: o_.hide_render = True
    zp = FXS.get('zap'); run_sparks(ZAP, tuple(zp) if zp else (0, -50, 0), f, zp is not None, 0.5, 0.04, 0.08)
    sr = FXS.get('srings')
    for k, o_ in enumerate(SRING):
        if not sr: o_.hide_render = True; continue
        u = ((t * 1.6 + k / len(SRING)) % 1.0); o_.hide_render = False; c_ = sr['pos']; d_ = sr['dir']
        o_.location = (c_[0] + d_[0] * u * 6, c_[1] + d_[1] * u * 6, c_[2] + d_[2] * u * 6); s2 = 0.5 + 3.5 * u; o_.scale = (s2, s2, s2)
        o_.rotation_mode = 'QUATERNION'; o_.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(d_))
    gp = FXS.get('glow')
    if gp: GLOWL.location = tuple(gp['pos']); GLOWL.data.energy = gp['e']
    else: GLOWL.data.energy = 0
    bl = FXS.get('blood')
    if bl: _flyers(BDROP, bl['pos'], bl['t'], 11 + int(bl.get('seed', 0)), bl.get('spd', 2.4), 6.0, tuple(bl.get('out', (0, 0, 0))))
    else:
        for o_ in BDROP: o_.hide_render = True
    anim_pool(f)
ANIM['camp'] = anim_camp
