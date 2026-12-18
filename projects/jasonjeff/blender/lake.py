# ================================================================== THE LAKESHORE IN THE RAIN ('lake': x 360) ==================================================================
# Back of the shower block at z +8.5 (door on its -z face at z 6.0, x 0). Mud path from the door to the fire pit (-1.6, -0.4).
# Dock 2 runs out into the lake from the shore (x 1.3..2.7, z -2.4 .. -12, deck y 0.16). Pines crowd the west side (Jeff's trees, x -7..-3.4).
# Lake water z < -3.2. Rain everywhere; ripples on the lake and the puddles.
SET_X['lake'] = 360; LG = grp('set_lake', (360, 0, 0)); SETS['lake'] = LG
SET_LOOK['lake'] = ('#13234a', 0.5, 0.45, (0.6, 0.72, 1.0))
import random as _lr
LR = _lr.Random(2026)
obj('lground', g_plane(70, 70), mat_tex('grass2', rep=(18, 18)), (0, 0, 0), (-P2, 0, 0), LG, ink=0)
for i, (a, b) in enumerate((((0, 6.0), (-0.6, 2.4)), ((-0.6, 2.4), (-1.2, 0.4)), ((-0.4, 1.6), (1.6, -2.4)))):   # mud paths
    ln = math.dist(a, b); cx, cz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; ang = math.atan2(b[0] - a[0], b[1] - a[1])
    obj('lpath', g_plane(1.6, ln + 0.6), mat_tex('mud', rep=(1, ln / 1.5)), (cx, 0.004 + 0.001 * i, cz), (-P2, 0, ang), LG, ink=0)
obj('lshore', g_plane(70, 2.4), mat_tex('mud', rep=(30, 1)), (0, 0.003, -3.0), (-P2, 0, 0), LG, ink=0)
WATM = mat_toon('#1a3466', 0.06, 0.85, emit='#14295a', emit_s=0.7)
obj('lwater', g_plane(90, 50), WATM, (0, -0.12, -28.2), (-P2, 0, 0), LG, ink=0)
obj('lsky', g_plane(140, 46), mat_tex('nightsky', unlit=True), (0, 15, -62), parent=LG, ink=0)
obj('lmoon', g_sphere(2.8, 24, 16), mat_emit('#f2f4ff', 4.0), (12, 21, -58), parent=LG, ink=0, shadow=False, smooth=True)
obj('lmoonr', g_plane(3.2, 22), mat_toon('#c9d6ff', 0.1, 0.5, emit='#a8b8ff', emit_s=1.6), (12, -0.1, -36), (-P2, 0, 0), LG, ink=0, shadow=False)
# rocks along the waterline
for k in range(26):
    x_ = -14 + k * 1.1 + LR.uniform(-0.3, 0.3)
    if 0.9 < x_ < 3.1: continue
    r_ = LR.uniform(0.12, 0.3); obj('lrock', g_sphere(1.0, 10, 7), mat_toon(['#5c5a56', '#6c6862', '#4c4a48'][k % 3], 0.9, 0.05), (x_, r_ * 0.4, -3.3 + LR.uniform(-0.3, 0.3)), parent=LG, ink=0.004, smooth=True).scale = (r_ * 1.3, r_ * 0.7, r_)
# ---- Dock 2 ----
DK = grp('ldock', (2.0, 0, 0), parent=LG)
PLK = mat_tex('planks', rep=(1, 5)); POST = mat_toon('#3e2a1a', 0.9, 0.05)
obj('ldeck', g_box(1.4, 0.08, 9.8), PLK, (0, 0.16, -7.3), parent=DK, ink=0.006)
for z_ in (-2.5, -4.0, -5.5, -7.0, -8.5, -10.0, -11.5):
    for x_ in (-0.66, 0.66):
        obj('ldpost', g_cyl(0.07, 0.08, 1.4 if z_ != -2.5 else 1.5, 8), POST, (x_, -0.4 + (0.35 if z_ == -2.5 else 0.0), z_), parent=DK, ink=0.004, share='ldpost')
for x_ in (-0.66, 0.66): obj('ldrail', g_box(0.06, 0.06, 9.0), POST, (x_, 0.62, -7.0), parent=DK, ink=0.004)
obj('ldarch', g_box(1.6, 0.12, 0.12), POST, (0, 1.6, -2.5), parent=DK, ink=0.004)
for x_ in (-0.66, 0.66): obj('ldap', g_cyl(0.07, 0.08, 1.6, 8), POST, (x_, 0.8, -2.5), parent=DK, ink=0.004, share='ldap')
sign(DK, 'ldsign', 'sign_dock', 1.1, 0.55, (0, 1.95, -2.48))
sign(DK, 'lswim', 'sign_swim', 0.9, 0.45, (0.95, 0.75, -2.35), rot=(0, -0.35, 0))
obj('lring', g_torus(0.22, 0.06, 20, 8), mat_toon('#e8e4dc', 0.6, 0.1), (-0.7, 0.85, -4.0), (0, P2, 0), DK, ink=0.004)
for k in range(4): obj('lrstripe', g_torus(0.22, 0.062, 6, 8, 0.45), mat_toon('#d8342c', 0.6, 0.1), (-0.7, 0.85, -4.0), (k * P2, P2, 0), DK, ink=0)
LANT = grp('llant', (0.66, 1.25, -4.0), parent=DK)
obj('llantb', g_box(0.16, 0.22, 0.16), mat_toon('#2a2a2a', 0.6, 0.3), (0, 0, 0), parent=LANT, ink=0.004)
obj('llantg', g_box(0.12, 0.16, 0.12), mat_emit('#ffcf7a', 5.0), (0, 0, 0), parent=LANT, ink=0, shadow=False)
LANTL = lamp(LANT, 0, -0.1, 0.1, 60, (1.0, 0.78, 0.45), 0.15)
obj('lcanoe', g_rbox(0.7, 0.3, 3.4, 0.15, 3), mat_toon('#c84a30', 0.6, 0.1), (1.4, -0.02, -6.5), (0, 0.12, 0.05), DK, ink=0.005)
obj('loar', g_box(0.08, 0.03, 1.6), mat_toon('#9a6a3a'), (1.3, 0.16, -6.0), (0, 0.4, 0), DK, ink=0.003)
obj('lcrate', g_box(0.45, 0.4, 0.45), mat_tex('boards', rep=(0.5, 0.5)), (0.35, 0.4, -5.2), (0, 0.3, 0), DK, ink=0.005)
DOCKB = []   # blood on the planks (revealed by the spray)
for k in range(14):
    z_ = -2.6 - k * 0.32 - LR.uniform(0, 0.2); x_ = LR.uniform(-0.55, 0.5); r_ = LR.uniform(0.05, 0.16) * (1.3 if k < 4 else 1.0)
    o_ = obj('lbld', g_sphere(1.0, 12, 6), mat_toon('#9a101c', 0.3, 0.3, emit='#6a0a12', emit_s=0.3), (x_, 0.205, z_), parent=DK, ink=0, smooth=True, shadow=False)
    o_.scale = (r_, 0.004, r_ * LR.uniform(0.6, 1.6)); o_.rotation_euler = (0, LR.uniform(0, 3), 0); o_.hide_render = True; DOCKB.append((o_, k / 14.0))
# ---- fire pit ----
FIRE = (-1.6, 0.0, -0.4)
FP = grp('lfire', FIRE, parent=LG)
for k in range(10):
    a_ = k * math.tau / 10; obj('lfstone', g_sphere(0.15, 9, 6), mat_toon(['#6a6a66', '#5a5854', '#7a7670'][k % 3]), (0.62 * math.cos(a_), 0.07, 0.62 * math.sin(a_)), parent=FP, ink=0.003, share='lfst%d' % (k % 3)).scale = (1.2, 0.8, 1.0)
for k in range(4):
    a_ = k * math.pi / 4; obj('lflog', g_cyl(0.07, 0.08, 0.9, 9), mat_tex('logs', rep=(1, 1)), (0, 0.18, 0), (0.55, a_, 0), FP, ink=0.004)
obj('lember', g_circle(0.4, 24), mat_emit('#ff5a1a', 2.5), (0, 0.03, 0), (-P2, 0, 0), FP, ink=0, shadow=False)
FLAMES = []
for i, (x_, z_, r_, h_, c_) in enumerate(((0, 0, 0.3, 0.95, '#ff7a1a'), (0.12, 0.08, 0.2, 0.7, '#ffb52a'), (-0.13, -0.05, 0.2, 0.75, '#ff9a22'),
                                          (0.05, -0.12, 0.17, 0.6, '#ffd84a'), (-0.08, 0.12, 0.16, 0.55, '#ffe46a'), (0, 0, 0.14, 0.5, '#fff2a8'))):
    g_ = grp('lflm', (x_, 0.15, z_), parent=FP)
    obj('lflmc', g_cone(r_, h_, 10), mat_emit(c_, 4.0), (0, h_ * 0.5, 0), parent=g_, ink=0.004 if i < 3 else 0, smooth=True, shadow=False)
    FLAMES.append((g_, h_))
FIREL = lamp(FP, 0, 0.8, 0, 420, (1.0, 0.55, 0.22), 0.35)
FSPK = spark_pool(FP, 16, '#ffd27a', 5); FSMK = puff_pool(FP, 6, '#6a6670')
sign(LG, 'lsfire', 'sign_fire', 0.8, 0.4, (-0.3, 0.85, 0.75), rot=(0, 0.5, 0))
obj('lsfp', g_cyl(0.04, 0.05, 1.0, 8), POST, (-0.3, 0.5, 0.72), parent=LG, ink=0.003)
for (x_, z_, ry) in ((-2.9, 0.5, 0.9), (-2.6, -1.9, -0.6)):    # log benches
    obj('lbench', g_cyl(0.16, 0.17, 1.6, 10), mat_tex('logs', rep=(1, 1)), (x_, 0.17, z_), (0, ry, P2), LG, ink=0.005)
obj('lpot', g_cyl(0.14, 0.12, 0.2, 12), mat_toon('#2a2a2e', 0.4, 0.5), (-2.3, 0.1, 1.2), parent=LG, ink=0.003)
obj('lmug', g_cyl(0.05, 0.045, 0.1, 10), mat_toon('#2f6fb8', 0.4, 0.2), (-2.1, 0.05, 1.45), parent=LG, ink=0.003)
# ---- back of the shower block + its door ----
SBK = grp('lsb', (0, 0, 8.5), parent=LG)
obj('lsbw', g_box(7.0, 3.2, 5.0), mat_tex('blocks', rep=(3, 1.5)), (0, 1.6, 0), parent=SBK, ink=0.006)
obj('lsbroof', g_box(7.4, 0.25, 5.4), mat_toon('#2a2c2e', 0.9, 0.05), (0, 3.3, 0), parent=SBK, ink=0.006)
obj('lsbdark', g_box(1.0, 2.1, 0.05), mat_emit('#0b0d12', 1.0), (0, 1.05, -2.51), parent=SBK, ink=0, shadow=False)
SBD = grp('lsbdoor', (-0.5, 0, -2.53), parent=SBK)
obj('lsbdp', g_box(1.0, 2.1, 0.06), mat_toon('#8a3a30', 0.7, 0.1), (0.5, 1.05, 0), parent=SBD, ink=0.005)
obj('lsbbulb', g_sphere(0.09, 10, 8), mat_emit('#fff2c0', 6), (0, 2.6, -2.65), parent=SBK, ink=0, shadow=False)
SBKL = lamp(SBK, 0, 2.4, -3.1, 110, (1.0, 0.85, 0.6), 0.3)
sign(SBK, 'lsbdead', 'sign_dead', 1.2, 0.6, (2.0, 1.9, -2.53))
sign(SBK, 'lsblost', 'sign_lost', 0.9, 0.45, (-2.1, 1.7, -2.53))
for x_ in (-3.6, 3.6): obj('lsbbin', g_cyl(0.3, 0.27, 0.8, 12), mat_toon('#3a5a3a', 0.6, 0.2), (x_ * 0.8, 0.4, 5.5), parent=LG, ink=0.004)
# ---- pines: Jeff's thicket (west), the ring around the clearing, the far shore ----
PINEM = mat_toon('#12261c', 0.9, 0.02); PINEM2 = mat_toon('#0e1f17', 0.9, 0.02); TRKM = mat_toon('#2a1a10')
TREES = []
def _pine(x_, z_, h_, m=PINEM):
    T_ = grp('lpine', (x_, 0, z_), parent=LG)
    obj('lptr', g_cyl(0.13, 0.18, 1.3, 8), TRKM, (0, 0.65, 0), parent=T_, ink=0.004, share='lptr')
    for j in range(4): obj('lpcone', g_cone(1.25 - j * 0.24, h_ * 0.34, 9), m, (0, 1.0 + j * h_ * 0.18, 0), parent=T_, ink=0.005, share='lpc%d_%d' % (j, int(h_ * 2)))
    TREES.append(T_); return T_
for (x_, z_) in ((-4.0, -2.0), (-4.6, -4.4), (-5.6, -1.0), (-3.5, 0.6), (-6.4, -3.2), (-5.0, 1.8), (-7.2, 0.2), (-6.0, -5.6), (-4.2, 3.6), (-7.6, -2.4)):
    _pine(x_, z_, 4.2 + LR.uniform(0, 2.2))
for k in range(40):
    a_ = k * 2.39996; r_ = 10.0 + (k % 7) * 1.4; x_ = r_ * math.cos(a_); z_ = 1.5 + r_ * 0.8 * math.sin(a_)
    if z_ < -3.5 or (abs(x_) < 4.5 and z_ > 4.5 and z_ < 12): continue
    _pine(x_, z_, 4.5 + (k % 5) * 0.6, PINEM2)
for k in range(34):
    x_ = -34 + k * 2.1 + LR.uniform(-0.6, 0.6); _pine(x_, -27 - LR.uniform(0, 3), 5 + LR.uniform(0, 3), PINEM2)
# bushes + ferns + mushrooms (ground clutter)
for k in range(30):
    x_, z_ = LR.uniform(-9, 9), LR.uniform(-2.6, 7)
    if abs(x_ + 1.6) < 1.4 and abs(z_ + 0.4) < 1.4: continue
    if -0.8 < x_ < 2.8 and -2.6 < z_ < 2.0: continue
    obj('lbush', g_sphere(1.0, 10, 7), mat_toon(['#1e3a24', '#244a2c', '#1a3020'][k % 3], 0.9, 0.0), (x_, 0.12, z_), parent=LG, ink=0.004, smooth=True).scale = (LR.uniform(0.3, 0.6), LR.uniform(0.2, 0.35), LR.uniform(0.3, 0.6))
for k in range(8):
    x_, z_ = LR.uniform(-4, -2.2), LR.uniform(-3, 2)
    obj('lmush', g_sphere(0.05, 8, 5), mat_toon('#d8402e', 0.5, 0.1), (x_, 0.06, z_), parent=LG, ink=0.003, share='lmush').scale = (1.2, 0.6, 1.2)
# puddles (reflective) with ripple rings
PUDS = [(0.2, 3.4, 0.6), (-0.9, 1.4, 0.45), (0.9, -0.9, 0.5), (-2.6, -2.4, 0.5), (3.6, 0.8, 0.55)]
for x_, z_, r_ in PUDS: obj('lpud', g_circle(r_, 24), mat_toon('#2a3c66', 0.05, 0.9, emit='#1a2a50', emit_s=0.35), (x_, 0.008, z_), (-P2, 0, 0), LG, ink=0, shadow=False).scale = (1.0, 0.7, 1.0)
RIPM = mat_toon('#a8c0ff', 0.2, 0.3, emit='#8aa8ff', emit_s=1.0)
RIPS = []
for k in range(36):
    if k < 14: x_, z_, r_ = PUDS[k % len(PUDS)]; p = (x_ + LR.uniform(-r_, r_) * 0.6, 0.012, z_ + LR.uniform(-r_, r_) * 0.4)
    else: p = (LR.uniform(-8, 9), -0.1, LR.uniform(-12, -3.6))
    o_ = obj('lrip', g_ring(0.9, 1.0, 20), RIPM, p, (-P2, 0, 0), LG, ink=0, shadow=False, share='lrip'); RIPS.append((o_, LR.uniform(0, 1)))
# rain: thin bright streaks falling through a box around the clearing
RAINM = mat_toon('#c8d8ff', 0.2, 0.3, emit='#b8ccff', emit_s=1.2)
RAIN = []
for k in range(520):
    x_, z_ = LR.uniform(-8, 9), LR.uniform(-10, 8)
    o_ = obj('lrain', g_box(0.008, 0.24, 0.008), RAINM, (x_, 3, z_), (0.12, 0, 0.06), LG, ink=0, shadow=False, share='lrain'); RAIN.append((o_, LR.uniform(0, 6.5), LR.uniform(0.85, 1.15)))
# moths around the dock lantern
MOTHS = [obj('lmoth', g_sphere(0.02, 6, 4), mat_emit('#f0e8c8', 2.0), (0, 0, 0), parent=DK, ink=0, shadow=False, share='lmoth') for _ in range(5)]
# lights: moon spot + cool fill so the night stays readable blue
MOONL2 = bpy.data.lights.new('lmoonl', 'SPOT'); MOONL2.energy = 16000; MOONL2.color = (0.55, 0.68, 1.0); MOONL2.spot_size = math.radians(70); MOONL2.spot_blend = 0.6; MOONL2.shadow_soft_size = 0.4
_lm = bpy.data.objects.new('lmoonl', MOONL2); S.collection.objects.link(_lm); _lm.parent = LG; _lm.location = (6, 16, -10)
_lmt = bpy.data.objects.new('lmoont', None); S.collection.objects.link(_lmt); _lmt.parent = LG; _lmt.location = (0, 0, -1)
_c = _lm.constraints.new('TRACK_TO'); _c.target = _lmt; _c.track_axis = 'TRACK_NEGATIVE_Z'; _c.up_axis = 'UP_Y'
lamp(LG, -3, 4.0, 3.0, 220, (0.55, 0.65, 1.0), 2.5); lamp(LG, 3, 4.0, -6.0, 200, (0.6, 0.7, 1.0), 2.5)
def anim_lake(f):
    t = f / 30.0
    for o_, y0, sp in RAIN:
        o_.location.y = 6.4 - ((y0 + 9.0 * sp * t) % 6.6)
    for o_, ph in RIPS:
        u = (t * 1.3 + ph) % 1.0; s_ = 0.04 + 0.22 * u; o_.scale = (s_, s_, 1); o_.hide_render = u > 0.92
    fl = FXS.get('fireflare', 0.0)
    for i, (g_, h_) in enumerate(FLAMES):
        k_ = (1 + 0.6 * fl) * (0.85 + 0.18 * math.sin(t * 17 + i * 1.9) + 0.1 * math.sin(t * 29 + i))
        g_.scale = (1 + 0.3 * fl, k_, 1 + 0.3 * fl); g_.rotation_euler = (0.12 * math.sin(t * 11 + i), 0, 0.12 * math.sin(t * 13 + i * 0.6))
    FIREL.data.energy = 420 * (1 + 1.2 * fl) * (0.82 + 0.14 * math.sin(t * 19) + 0.08 * math.sin(t * 41))
    run_sparks(FSPK, (0, 0.6, 0), f, True, 0.35 + 0.5 * fl, 0.025 + 0.02 * fl, 0.05 + 0.04 * fl)
    run_steam(FSMK, (0, 0.9, 0), f, True, (0.2, -0.3), 0.18, 1.8, 0.45, 0.015)
    LANT.rotation_euler = (0.08 * math.sin(t * 1.7), 0, 0.06 * math.sin(t * 1.3)); LANTL.data.energy = 60 * (0.9 + 0.1 * math.sin(t * 9))
    for i, m_ in enumerate(MOTHS):
        a_ = t * (3 + i * 0.7) + i * 1.3; m_.location = (0.66 + 0.25 * math.cos(a_), 1.3 + 0.12 * math.sin(a_ * 1.7), -4.0 + 0.25 * math.sin(a_))
    db = FXS.get('dockblood', 0.0)
    for o_, th in DOCKB: o_.hide_render = db <= th
    SBD.rotation_euler = (0, math.radians(-100 * FXS.get('sbdoor', 1.0)), 0)
    SBKL.data.energy = 110 * (0.75 + 0.25 * math.sin(f * 0.9)) * (0.25 if (f * 7) % 71 < 3 else 1.0)
    bl = FXS.get('blood')
    if bl: _flyers(BDROP, bl['pos'], bl['t'], 11 + int(bl.get('seed', 0)), bl.get('spd', 2.4), 6.0, tuple(bl.get('out', (0, 0, 0))))
    else:
        for o_ in BDROP: o_.hide_render = True
    anim_pool(f)
ANIM['lake'] = anim_lake
# blood pools (world space, any set): FXS['pool'] = [[x, y, z, r], ...]
POOLM = mat_toon('#8a0c18', 0.15, 0.6, emit='#5a0610', emit_s=0.35)
POOLS = []
for i in range(3):
    g_ = grp('fx_poolg%d' % i, parent=ROOT); RR_ = _lr.Random(70 + i)
    for k in range(7):
        a_ = k * 0.9; r_ = 0.35 + 0.25 * RR_.random(); o_ = obj('fx_pool', g_sphere(1.0, 16, 6), POOLM, (0.45 * math.cos(a_) * (k > 0), 0, 0.45 * math.sin(a_) * (k > 0)), parent=g_, ink=0, smooth=True, shadow=False)
        o_.scale = (r_ * (1.6 if k == 0 else 1.0), 0.006, r_ * (1.2 if k == 0 else 0.8))
    POOLS.append(g_)
def anim_pool(f):
    pl = FXS.get('pool') or []
    for i, g_ in enumerate(POOLS):
        on = i < len(pl)
        for o_ in [g_] + list(g_.children): o_.hide_render = not on
        if on: x_, y_, z_, r_ = pl[i]; g_.location = (x_, y_ + 0.006 + 0.001 * i, z_); g_.scale = (max(0.001, r_), 1, max(0.001, r_)); g_.rotation_euler = (0, i * 1.3, 0)
_ah = ANIM['house']
def _anim_house2(f): _ah(f); anim_pool(f)
ANIM['house'] = _anim_house2
