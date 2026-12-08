
# ================================================================== THE DORM (day 'dorm' / night 'dormn') ==================================================================
SET_X['dorm'] = 0; SET_X['dormn'] = 0; DM = grp('set_dorm', (0, 0, 0)); SETS['dorm'] = DM; SETS['dormn'] = DM
SET_LOOK['dorm'] = ('#f2ecf6', 0.75, 1.6, (1.0, 0.95, 0.86))
SET_LOOK['dormn'] = ('#3a4aa8', 0.5, 0.35, (0.65, 0.72, 1.0))
DR = grp('droom', (0, 0, -1.0), parent=DM)
room(DR, 7.2, 6.0, 2.9, mat_tex('dwall', rep=(4, 2)), mat_tex('dfloor', rep=(7, 6)), '#e8e4f4', '#5a4a8a')
obj('drug', g_circle(1.05, 40), mat_toon('#f2c94c'), (0.2, 0.004, -1.9), (-P2, 0, 0), DM, ink=0)
obj('drug2', g_circle(0.8, 40), mat_toon('#e8735a'), (0.2, 0.006, -1.9), (-P2, 0, 0), DM, ink=0)
# your bed (runs along z, head at the back wall)
obj('bedf', g_rbox(1.12, 0.36, 2.12, 0.04, 2), mat_toon('#8a5a34'), (-1.5, 0.2, -2.95), parent=DM, ink=0.006)
obj('matt', g_rbox(1.02, 0.16, 2.0, 0.05, 2), mat_toon('#f4f1ea'), (-1.5, 0.465, -2.95), parent=DM, ink=0.004)
obj('hboard', g_rbox(1.2, 1.05, 0.08, 0.05, 2), mat_toon('#6a4a8a'), (-1.5, 0.52, -3.97), parent=DM, ink=0.006)
for k in range(5): obj('hbstar', g_star(0.05, 0.022, 0.02), mat_toon('#f2c94c'), (-1.9 + k * 0.2, 0.92 + 0.05 * (k % 2), -3.92), parent=DM, ink=0.002, share='hbs')
obj('pillow', g_rbox(0.62, 0.09, 0.3, 0.045, 3), mat_toon('#fbf8f0'), (-1.5, 0.585, -3.66), parent=DM, ink=0.004)
obj('quilt', g_rbox(1.06, 0.07, 0.34, 0.03, 2), mat_toon('#3f8fbf'), (-1.5, 0.575, -2.08), parent=DM, ink=0.004)
for k in range(4): obj('qstripe', g_box(1.07, 0.072, 0.04), mat_toon('#f2c94c'), (-1.5, 0.576, -2.2 + k * 0.08), parent=DM, ink=0, share='qs')
obj('slippers', g_rbox(0.12, 0.05, 0.26, 0.04, 2), mat_toon('#e8506a'), (-0.75, 0.025, -2.2), (0, 0.3, 0), DM, ink=0.003)
obj('slippers2', g_rbox(0.12, 0.05, 0.26, 0.04, 2), mat_toon('#e8506a'), (-0.6, 0.025, -2.1), (0, -0.2, 0), DM, ink=0.003)
# nightstand + the 3:12 clock + lamp
obj('nstand', g_rbox(0.46, 0.5, 0.42, 0.03, 2), mat_toon('#a8703a'), (-0.6, 0.25, -3.62), parent=DM, ink=0.005)
obj('nknob', g_sphere(0.022, 8, 6), mat_toon('#f2c94c'), (-0.6, 0.33, -3.4), parent=DM, ink=0.002)
obj('clkbox', g_rbox(0.24, 0.12, 0.09, 0.02, 2), mat_toon('#1e1e28'), (-0.62, 0.56, -3.63), (-0.45, 0, 0), DM, ink=0.004)
CLK_M = {k: mat_tex('c' + k, unlit=True) for k in ('312', '1100', '700')}
for m_ in CLK_M.values(): m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.6
CLKS = obj('clkscr', g_plane(0.2, 0.1), CLK_M['312'], (-0.62, 0.581, -3.587), (-0.45, 0, 0), DM, ink=0)   # tilted up like a bedside alarm
CLKL = lamp(DM, -0.62, 0.6, -3.45, energy=0, col=(1.0, 0.25, 0.2), r=0.05)
obj('nlbase', g_cyl(0.05, 0.06, 0.18, 12), mat_toon('#f2efe6'), (-0.42, 0.59, -3.75), parent=DM, ink=0.003)
obj('nlshade', g_cyl(0.07, 0.11, 0.13, 16, caps=False), mat_toon('#f2c94c', 0.5, 0.2, '#f2c94c', 0.3), (-0.42, 0.74, -3.75), parent=DM, ink=0.003)
NLAMP = lamp(DM, -0.42, 0.72, -3.7, energy=25, col=(1.0, 0.8, 0.5), r=0.1)
obj('book_ns', g_box(0.16, 0.03, 0.22), mat_toon('#2f7dc0'), (-0.8, 0.515, -3.75), (0, 0.3, 0), DM, ink=0.002)
# calendar + sticky note over the bed, posters
CALM = [mat_tex(f'cal{k}', unlit=True) for k in range(10)]
CAL = obj('cal', g_plane(0.6, 0.76), CALM[9], (-2.3, 1.62, -3.985), parent=DM, ink=0.003)
NOTE = obj('note', g_plane(0.32, 0.32), mat_tex('note', unlit=True), (-1.72, 1.66, -3.98), (0, 0, 0.08), DM, ink=0.002)
obj('poster1', g_plane(0.46, 0.64), mat_tex('poster1', unlit=True), (-0.45, 1.68, -3.985), (0, 0, -0.04), DM, ink=0.003)
obj('poster2', g_plane(0.6, 0.84), mat_tex('poster2', unlit=True), (3.585, 1.65, -3.3), (0, -P2, 0), DM, ink=0.003)
# window (night: moon + city; day: sun) with curtains
WINM = [mat_tex('wday', unlit=True), mat_tex('wnight', unlit=True)]
WIN = obj('dwin', g_plane(0.74, 0.92), WINM[1], (0.38, 1.72, -3.985), parent=DM, ink=0)
obj('dwinf', beams([((0.0, 1.25, -3.95), (0.76, 1.25, -3.95)), ((0.0, 2.19, -3.95), (0.76, 2.19, -3.95)), ((0.0, 1.25, -3.95), (0.0, 2.19, -3.95)),
                    ((0.76, 1.25, -3.95), (0.76, 2.19, -3.95)), ((0.38, 1.25, -3.95), (0.38, 2.19, -3.95))], 0.025), mat_toon('#f6f3ee'), parent=DM, ink=0.003)
obj('dsill', g_box(0.86, 0.05, 0.16), mat_toon('#f6f3ee'), (0.38, 1.22, -3.91), parent=DM, ink=0.003)
obj('cactus', g_cyl(0.035, 0.035, 0.12, 10), mat_toon('#4f9a4a'), (0.6, 1.31, -3.9), parent=DM, ink=0.003)
obj('cpot', g_cyl(0.05, 0.04, 0.07, 12), mat_toon('#e8735a'), (0.6, 1.28, -3.9), parent=DM, ink=0.003)
CURT = [obj('curt', g_rbox(0.16, 1.1, 0.04, 0.02, 2), mat_toon('#e8735a'), (x_, 1.68, -3.92), parent=DM, ink=0.004, share='curt') for x_ in (-0.08, 0.84)]
MOONL = spot(DM, (0.4, 1.9, -3.6), (math.radians(-60), 0, 0), energy=0, col=(0.6, 0.7, 1.0), size=1.2)
# string lights along the top of the back wall (twinkle)
SLITE = [obj('slite', g_sphere(0.028, 8, 6), mat_emit(['#ffd84a', '#ff7aa0', '#7ad8ff'][k % 3], 4), (-3.3 + k * 0.33, 2.55 - 0.08 * abs(math.sin(k * 0.9)), -3.95), parent=DM, ink=0, shadow=False) for k in range(21)]
obj('swire', g_tube([(-3.3 + k * 0.33, 2.58 - 0.08 * abs(math.sin(k * 0.9)), -3.96) for k in range(21)], 0.005, 4), mat_toon('#2b2a33'), parent=DM, ink=0)
# desk corner (you sit behind it facing the room) + the spreadsheet board above it
obj('dtop', g_rbox(1.3, 0.05, 0.62, 0.02, 2), mat_toon('#d9a24a'), (1.45, 0.74, -3.05), parent=DM, ink=0.006)
for sx in (-1, 1): obj('dside', g_box(0.05, 0.72, 0.6), mat_toon('#b07a35'), (1.45 + sx * 0.62, 0.36, -3.05), parent=DM, ink=0.004, share='dsd')
obj('dfront', g_box(1.2, 0.3, 0.03), mat_toon('#b07a35'), (1.45, 0.58, -2.75), parent=DM, ink=0.004)
obj('chair', g_rbox(0.5, 0.62, 0.07, 0.03, 2), mat_toon('#2f9a8a'), (1.45, 0.78, -3.93), parent=DM, ink=0.005)
obj('chairs', g_rbox(0.5, 0.06, 0.46, 0.03, 2), mat_toon('#2f9a8a'), (1.45, 0.43, -3.7), parent=DM, ink=0.005)
LAPG = grp('lap', (1.3, 0.765, -3.0), parent=DM)
obj('lbase', g_box(0.36, 0.02, 0.24), mat_toon('#5a6070'), (0, 0, 0), parent=LAPG, ink=0.003)
obj('llid', g_box(0.36, 0.24, 0.015), mat_toon('#7a8090'), (0, 0.12, -0.12), (-0.25, 0, 0), LAPG, ink=0.003)
obj('lsticker', g_circle(0.04, 16), mat_toon('#e8506a'), (0.05, 0.13, -0.1), (-0.25 + math.pi, 0, 0), LAPG, ink=0)
CANS = []
for k, (x_, y_) in enumerate(((0, 0), (0.08, 0), (0.16, 0), (0.04, 0.13), (0.12, 0.13), (0.08, 0.26))):
    CANS.append(obj('can', g_cyl(0.035, 0.035, 0.12, 12), mat_toon(['#7bc043', '#2f7dc0', '#e8506a'][k % 3], 0.3, 0.6), (1.86 + x_, 0.83 + y_, -2.95), parent=DM, ink=0.003))
EXAMS = []
for k in range(3):
    G = grp('exam', (0.98, 0.77 + k * 0.07, -2.98), (0, 0.15 * (k - 1), 0), DM); EXAMS.append(G)
    obj('eb', g_box(0.36, 0.065, 0.26), mat_toon(['#2f7dc0', '#2f9a4a', '#d64a3a'][k]), (0, 0.0325, 0), parent=G, ink=0.003)
    obj('el', g_plane(0.3, 0.06), mat_tex(f'exam{k + 1}', unlit=True), (0, 0.0325, 0.131), parent=G, ink=0)
APP = grp('app', (1.72, 0.77, -2.85), (-0.15, 0, 0), DM)
obj('phb', g_rbox(0.13, 0.24, 0.015, 0.01, 2), mat_toon('#1e1e28'), (0, 0.12, 0), parent=APP, ink=0.003)
obj('phs', g_plane(0.115, 0.205), mat_tex('sleepapp', unlit=True), (0, 0.12, 0.009), parent=APP, ink=0)
obj('bframe', g_box(1.36, 1.06, 0.04), mat_toon('#2b2a33'), (1.45, 1.78, -3.98), parent=DM, ink=0.005)
SHEETM = [mat_tex(f'sheet{k}', unlit=True) for k in range(10)] + [mat_tex('sheethi', unlit=True)]
for m_ in SHEETM: m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.35
BOARD = obj('board', g_plane(1.3, 0.975), SHEETM[0], (1.45, 1.78, -3.955), parent=DM, ink=0)
STAMP = obj('stamp', g_plane(0.5, 0.18), mat_tex('audited', unlit=True), (1.75, 1.62, -3.93), (0, 0, 0.22), DM, ink=0.002)
ICONS = []
G = grp('ic1', (0.95, 2.45, -3.9), parent=DM); ICONS.append(G); IC1 = clock3d(G, (0, 0, 0), 0.11, 'c1100', ring='#e8506a'); set_clock(IC1, 23 * 60)
G = grp('ic2', (1.45, 2.45, -3.9), parent=DM); ICONS.append(G)
obj('i2', g_torus(0.1, 0.04, 24, 8, math.pi * 1.2), mat_toon('#f2c94c'), (0, 0, 0), (0, 0, 2.3), G, ink=0.003)
G = grp('ic3', (1.95, 2.45, -3.9), parent=DM); ICONS.append(G)
obj('i3b', g_rbox(0.26, 0.08, 0.06, 0.02, 2), mat_toon('#3f8fbf'), (0, -0.04, 0), parent=G, ink=0.003); obj('i3p', g_rbox(0.08, 0.06, 0.06, 0.02, 2), mat_toon('#fbf8f0'), (-0.09, 0.03, 0), parent=G, ink=0.003)
# mini fridge, bookshelf, laundry, guitar
obj('fridge', g_rbox(0.5, 0.62, 0.5, 0.04, 2), mat_toon('#e8e8ee'), (2.95, 0.31, -3.6), parent=DM, ink=0.005)
obj('fhandle', g_box(0.03, 0.2, 0.03), mat_toon('#8a8f96'), (2.75, 0.4, -3.34), parent=DM, ink=0.002)
for k in range(3): obj('fmag', g_rbox(0.06, 0.06, 0.01, 0.01, 2), mat_toon(['#e8506a', '#f2c94c', '#2f7dc0'][k]), (2.9 + k * 0.1, 0.5 - 0.05 * k, -3.345), parent=DM, ink=0.001)
shelf(DM, -3.35, -1.9, P2, 3, 1.1)
obj('laundry', g_sphere(0.3, 14, 10), mat_toon('#8a5ac9'), (-2.85, 0.12, -1.0), parent=DM, ink=0.005, smooth=True).scale = (1, 0.45, 0.8)
obj('sock', g_rbox(0.06, 0.04, 0.2, 0.02, 2), mat_toon('#f2efe6'), (-2.55, 0.03, -0.75), (0, 0.7, 0), DM, ink=0.002)
# the roommate's bed along the right wall
obj('rbedf', g_rbox(1.02, 0.36, 2.02, 0.04, 2), mat_toon('#5a6070'), (2.95, 0.2, -1.85), parent=DM, ink=0.006)
obj('rmatt', g_rbox(0.94, 0.16, 1.92, 0.05, 2), mat_toon('#7bc043'), (2.95, 0.465, -1.85), parent=DM, ink=0.004)
obj('rpil', g_rbox(0.5, 0.09, 0.3, 0.045, 3), mat_toon('#fbf8f0'), (3.05, 0.58, -2.6), parent=DM, ink=0.004)
obj('rhead', g_rbox(1.0, 0.9, 0.08, 0.04, 2), mat_toon('#2b2a33'), (2.95, 0.45, -2.88), parent=DM, ink=0.005)
obj('controller', g_rbox(0.16, 0.03, 0.1, 0.02, 2), mat_toon('#2b2a33'), (3.15, 0.56, -1.2), (0, 0.4, 0), DM, ink=0.002)
for k in range(3): obj('chip', g_sphere(0.03, 8, 6), mat_toon('#f2c94c'), (3.25 + 0.05 * k, 0.56, -1.0 - 0.03 * k), parent=DM, ink=0.001, share='chip')
DPLUS = obj('dplus', g_plane(0.6, 0.4), mat_tex('demonplus', unlit=True), (3.585, 1.95, -1.4), (0, -P2, 0), DM, ink=0.003)
# night FX: dream beam, Zzz, toe sparks, poof, thud
BEAMM = mat_fade('#b9a8ff', emit=True)
BEAM = obj('beam', g_cone(0.42, 0.75, 24, True), BEAMM, (-1.5, 1.12, -3.2), (0.55, 0, 0), DM, ink=0, shadow=False)
ZZ = []
for k in range(3):
    G = grp('z', parent=DM); ZZ.append(G); m_ = mat_toon('#7ad8ff', 0.4, 0.2, '#7ad8ff', 0.5)
    for (x0, y0, x1, y1) in ((-0.05, 0.05, 0.05, 0.05), (0.05, 0.05, -0.05, -0.05), (-0.05, -0.05, 0.05, -0.05)):
        obj('zs', beams([((x0, y0, 0), (x1, y1, 0))], 0.012), m_, parent=G, ink=0.002)
TOES = spark_pool(DM, 8, '#fff6a0', 5)
POOF = [{'o': p['o'], 'm': p['m'], 'r': (RNG.random(), RNG.random(), RNG.random())} for p in puff_pool(DM, 8, '#9a8ac8')]
THUD = [{'o': p['o'], 'm': p['m'], 'r': (RNG.random(), RNG.random(), RNG.random())} for p in puff_pool(DM, 8, '#e8dcc4')]
STARS = [obj('dstar', g_star(0.05, 0.02, 0.015), mat_emit('#ffd84a', 3), parent=DM, ink=0.002, shadow=False, share='dstar') for _ in range(4)]
DAYL = lamp(DM, 0.4, 2.3, -1.5, energy=120, col=(1.0, 0.95, 0.85), r=1.5)
NIGHTL = lamp(DM, -1.0, 2.4, -1.4, energy=30, col=(0.55, 0.6, 1.0), r=1.5)

def anim_dorm(f):
    night = FXS.get('moon', 0) > 0 or FXS.get('clock') is not None
    WIN.active_material = WINM[1 if night else 0]
    DAYL.data.energy = 0 if night else 140; NIGHTL.data.energy = 45 if night else 0; MOONL.data.energy = 260 if night else 0
    NLAMP.data.energy = 18 if night else 0
    ck = FXS.get('clock', '312'); CLKS.active_material = CLK_M[ck]
    cg = FXS.get('cglow', 0.4); CLKL.data.energy = (2 + 10 * cg) if night else 0; CLKL.data.color = (1.0, 0.25, 0.2) if ck == '312' else (0.4, 1.0, 0.5) if ck == '1100' else (1.0, 0.85, 0.3)
    CAL.active_material = CALM[int(FXS.get('xs', 9))]
    p_ = 1 + 0.12 * FXS.get('notepulse', 0) * abs(math.sin(f * 0.3)); NOTE.scale = (p_, p_, 1)
    for k, c_ in enumerate(CURT): c_.rotation_euler = (0, 0, 0.03 * math.sin(f * 0.05 + k * 2))
    for k, o in enumerate(SLITE): s_ = 0.7 + 0.5 * abs(math.sin(f * 0.11 + k * 1.3)); o.scale = (s_, s_, s_)
    ex = FXS.get('exams', 3)
    for k, G in enumerate(EXAMS): pop(G, 1.0 if k < ex else 0.001)
    pop(APP, max(0.001, FXS.get('app', 0)) if 'app' in FXS else 0.001)
    rows = FXS.get('rows', 0); BOARD.active_material = SHEETM[10] if FXS.get('hi', 0) else SHEETM[rows]
    st = FXS.get('stamp', 0); STAMP.hide_render = st <= 0.01; s_ = max(0.001, 1.6 - 0.6 * st) if st > 0 else 0.001; STAMP.scale = (s_, s_, 1)
    for k, G in enumerate(ICONS): ic = FXS.get('icons', [0, 0, 0])[k]; pop(G, max(0.001, ic * (1 + 0.08 * math.sin(f * 0.3 + k))))
    show(DPLUS, FXS.get('demonplus', 0) > 0)
    bm = FXS.get('beam', 0); BEAM.hide_render = bm <= 0.01; set_alpha(BEAMM, 0.28 * bm * (0.8 + 0.2 * math.sin(f * 1.3)))
    zz = FXS.get('zzz', 0)
    for k, G in enumerate(ZZ):
        G.hide_render = not zz
        for c in G.children: c.hide_render = not zz
        if zz: ph = ((f * 0.02) + k / 3) % 1.0; G.location = (-1.25 + 0.25 * ph + 0.04 * math.sin(f * 0.2 + k), 1.0 + 0.6 * ph, -3.45); s_ = 0.6 + 0.8 * ph; G.scale = (s_, s_, s_); G.rotation_euler = (0, 0, 0.3 * math.sin(f * 0.1 + k))
    run_sparks(TOES, (-1.5, 0.82, -2.12), f, FXS.get('toe', 0) > 0, rad=0.15, size=0.025, sp=0.08)
    puff_burst(POOF, (-1.5, 0.95, -2.5), FXS.get('poof', -1), size=0.11, spread=0.4)
    th = FXS.get('thud', -1); puff_burst(THUD, (-0.6, 0.05, -2.55), th, size=0.12, spread=0.5)
    for k, o in enumerate(STARS):
        o.hide_render = th < 0
        if th >= 0: a_ = k * 1.57 + f * 0.25; o.location = (-0.6 + 0.22 * math.cos(a_), 0.5, -2.55 + 0.12 * math.sin(a_)); o.rotation_euler = (0, 0, f * 0.3)
ANIM['dorm'] = anim_dorm; ANIM['dormn'] = anim_dorm

# ================================================================== HOME: Mom's kitchen + Grandpa's living room ==================================================================
HO = 120; SET_X['home'] = HO; HM = grp('set_home', (HO, 0, 0)); SETS['home'] = HM
SET_LOOK['home'] = ('#fbf0dc', 0.8, 1.7, (1.0, 0.94, 0.84))
HR_ = grp('hroom', (1.5, 0, -1.0), parent=HM)
room(HR_, 7.0, 6.0, 2.9, mat_tex('hwall', rep=(5, 2)), mat_tex('dfloor', rep=(7, 6)), '#fbf4e6', '#8a5a3a')
obj('hkfloor', g_plane(2.8, 2.6), mat_tex('hfloor', rep=(3, 3)), (0.6, 0.004, -2.6), (-P2, 0, 0), HM, ink=0)
# kitchen: counter, box, fridge, stove, window, hanging pots
obj('counter', g_rbox(1.9, 0.9, 0.6, 0.03, 2), mat_toon('#f6f1e6'), (0.6, 0.45, -2.2), parent=HM, ink=0.006)
obj('ctop', g_rbox(2.0, 0.05, 0.66, 0.02, 2), mat_toon('#3f8fbf'), (0.6, 0.92, -2.2), parent=HM, ink=0.004)
for k in range(3): obj('cdoor', g_box(0.55, 0.65, 0.02), mat_toon('#e8e0cc'), (0.0 + k * 0.6, 0.42, -1.89), parent=HM, ink=0.003, share='cdr')
BOXG = grp('pbox', (0.95, 0.945, -2.15), parent=HM)
obj('pbb', g_box(0.42, 0.3, 0.3), mat_toon('#c49660'), (0, 0.15, 0), parent=BOXG, ink=0.004)
obj('pbl', g_plane(0.34, 0.22), mat_tex('fragile', unlit=True), (0, 0.15, 0.152), parent=BOXG, ink=0)
FLAPS = []
for s_ in (-1, 1):
    G = grp('flap', (s_ * 0.21, 0.3, 0), parent=BOXG); FLAPS.append((G, s_)); obj('fl', g_box(0.21, 0.012, 0.3), mat_toon('#b88a54'), (-s_ * 0.105, 0, 0), parent=G, ink=0.003)
obj('tape', g_cyl(0.06, 0.06, 0.04, 16), mat_toon('#d9c8a0'), (0.4, 0.965, -2.35), (P2, 0, 0), HM, ink=0.003)
obj('hfridge', g_rbox(0.75, 1.85, 0.65, 0.05, 2), mat_toon('#9fd0e8'), (-0.75, 0.93, -3.55), parent=HM, ink=0.006)
for k in range(4): obj('hmag', g_rbox(0.08, 0.08, 0.01, 0.01, 2), mat_toon(['#e8506a', '#f2c94c', '#2f9a4a', '#8a5ac9'][k]), (-0.95 + k * 0.13, 1.3 + 0.1 * (k % 2), -3.22), parent=HM, ink=0.001)
obj('stove', g_rbox(0.7, 0.9, 0.6, 0.03, 2), mat_toon('#f6f1e6'), (0.4, 0.45, -3.65), parent=HM, ink=0.005)
POT = obj('pot', g_cyl(0.16, 0.14, 0.18, 18), mat_toon('#e8735a'), (0.4, 0.99, -3.65), parent=HM, ink=0.004)
PSTEAM = puff_pool(HM, 5)
obj('hwin', g_plane(0.9, 0.8), mat_tex('wday', unlit=True), (1.35, 1.7, -3.985), parent=HM, ink=0)
obj('hwinf', g_box(1.0, 0.9, 0.03), mat_toon('#f6f1e6'), (1.35, 1.7, -3.995), parent=HM, ink=0.004)
for k in range(3):
    obj('pan', g_cyl(0.12, 0.1, 0.05, 16), mat_toon(['#c0392b', '#2f7dc0', '#e8b83a'][k]), (0.1 + k * 0.32, 2.05, -3.75), (P2 * 0.9, 0, 0), HM, ink=0.003)
obj('rail', g_cyl(0.012, 0.012, 1.2, 6), mat_toon('#8a8f96'), (0.42, 2.2, -3.78), (0, 0, P2), HM, ink=0)
sign(HM, 'hsign', 'homesign', 0.8, 0.36, (0.4, 2.45, -3.96), frame='#8a5a3a')
obj('photo', g_plane(0.4, 0.32), mat_tex('photo', unlit=True), (2.0, 1.55, -3.98), parent=HM, ink=0.004)
obj('photof', g_box(0.46, 0.38, 0.02), mat_toon('#c49660'), (2.0, 1.55, -3.99), parent=HM, ink=0.003)
# living room: armchair, rocking chair, lamp, broom rule, cat
obj('divider', g_box(0.15, 2.9, 0.3), mat_toon('#c49660'), (2.3, 1.45, -3.85), parent=HM, ink=0.005)
obj('lrug', g_circle(1.0, 40), mat_toon('#c0504a'), (3.35, 0.004, -2.4), (-P2, 0, 0), HM, ink=0)
obj('achair', g_rbox(0.9, 0.5, 0.75, 0.08, 2), mat_toon('#6a8a4a'), (3.35, 0.25, -3.45), parent=HM, ink=0.006)
obj('achairb', g_rbox(0.9, 0.75, 0.2, 0.08, 2), mat_toon('#5a7a3a'), (3.35, 0.8, -3.78), parent=HM, ink=0.006)
for s_ in (-1, 1): obj('aarm', g_rbox(0.18, 0.65, 0.75, 0.06, 2), mat_toon('#5a7a3a'), (3.35 + s_ * 0.5, 0.33, -3.45), parent=HM, ink=0.005, share='aarm')
obj('hlamp', g_cyl(0.02, 0.02, 1.5, 8), mat_toon('#2b2a33'), (4.2, 0.75, -3.5), parent=HM, ink=0.002)
obj('hlshade', g_cyl(0.12, 0.2, 0.25, 18, caps=False), mat_toon('#f2c94c', 0.5, 0.2, '#f2c94c', 0.3), (4.2, 1.55, -3.5), parent=HM, ink=0.003)
lamp(HM, 4.2, 1.5, -3.4, energy=40, col=(1.0, 0.85, 0.6), r=0.2)
sign(HM, 'brule', 'broomrule', 0.5, 0.58, (4.0, 1.75, -3.96), frame='#8a5a3a')
CK3 = clock3d(HM, (2.85, 2.1, -3.96), 0.2, 'c312', ring='#8a5a3a')
CAT = grp('cat', (2.7, 0.0, -2.05), (0, 0.6, 0), HM)
obj('catb', g_sphere(0.16, 14, 10), mat_toon('#e8a33a'), (0, 0.11, 0), parent=CAT, ink=0.004, smooth=True).scale = (1.3, 0.7, 1)
obj('cath', g_sphere(0.09, 12, 10), mat_toon('#e8a33a'), (0.19, 0.14, 0.02), parent=CAT, ink=0.004, smooth=True)
for s_ in (-1, 1): obj('cate', g_cone(0.035, 0.06, 8), mat_toon('#e8a33a'), (0.21, 0.22, s_ * 0.05), parent=CAT, ink=0.003, share='cate')
CTAIL = grp('ctail', (-0.2, 0.1, 0), parent=CAT); obj('catt', g_tube([(0, 0, 0), (-0.12, 0.02, 0.06), (-0.2, 0.08, 0.1)], 0.02, 6), mat_toon('#e8a33a'), parent=CTAIL, ink=0.003)
HPUFF = [obj('hz', g_sphere(0.02, 8, 6), mat_emit('#ffffff', 1), parent=HM, ink=0, shadow=False) for _ in range(3)]
def anim_home(f):
    b = FXS.get('box', 0)
    for G, s_ in FLAPS: G.rotation_euler = (0, 0, s_ * (1.4 * (1 - b)))
    run_steam(PSTEAM, (0.4, 1.1, -3.65), f, True, size=0.06, rise=0.6, a=0.5)
    CTAIL.rotation_euler = (0, 0.5 * math.sin(f * 0.15), 0.2 * math.sin(f * 0.09))
    set_clock(CK3, 15 * 60 + 12 + f / 1800.0, f / 30.0 % 60)
ANIM['home'] = anim_home

# ================================================================== THE RED-EYE FLIGHT ==================================================================
PL = 240; SET_X['plane'] = PL; PN = grp('set_plane', (PL, 0, 0)); SETS['plane'] = PN
SET_LOOK['plane'] = ('#4a5aa8', 0.55, 0.6, (0.8, 0.85, 1.0))
PR_ = grp('proom', (0.2, 0, -2.0), parent=PN)
room(PR_, 3.0, 6.0, 2.3, mat_tex('pwall', rep=(2, 2)), mat_tex('pcarpet', rep=(3, 6)), '#e8ecf4', '#8a8f96')
for z_ in (-0.6, -1.7, -2.8, -3.9):
    obj('pwin', g_rbox(0.04, 0.42, 0.3, 0.12, 3), mat_tex('pwin', unlit=True), (-1.28, 1.25, z_), parent=PN, ink=0.004, share='pwin')
    obj('pwinf', g_rbox(0.03, 0.5, 0.38, 0.14, 3), mat_toon('#f6f8fa'), (-1.29, 1.25, z_), parent=PN, ink=0.003, share='pwinf')
for s_ in (-1, 1): obj('bin', g_rbox(0.9, 0.38, 6.0, 0.08, 2), mat_toon('#eef0f4'), (0.2 + s_ * 1.05, 1.95, -2.0), parent=PN, ink=0.006, share='bin')
SEATM = mat_tex('seat', rep=(2, 2))
for zr in (-2.35, -3.45):
    for x_ in (-0.45, 0.1, 0.65):
        obj('scush', g_rbox(0.5, 0.14, 0.46, 0.05, 2), SEATM, (x_, 0.42, zr + 0.02), parent=PN, ink=0.004, share='scush')
        obj('sback', g_rbox(0.5, 0.66, 0.12, 0.06, 2), SEATM, (x_, 0.8, zr - 0.3), (-0.12, 0, 0), PN, ink=0.004, share='sback')
        obj('shead', g_rbox(0.4, 0.12, 0.08, 0.04, 2), mat_toon('#f6f8fa'), (x_, 1.08, zr - 0.33), parent=PN, ink=0.003, share='shead')
    for x_ in (-0.72, -0.18, 0.38, 0.92): obj('sarm', g_rbox(0.06, 0.08, 0.44, 0.02, 2), mat_toon('#8a8f96'), (x_, 0.6, zr), parent=PN, ink=0.002, share='sarm')
SBELT = obj('sbelt', g_plane(0.5, 0.25), mat_tex('seatbelt', unlit=True), (0.2, 1.9, -1.33), parent=PN, ink=0.003)
SBM = SBELT.active_material
obj('fmap', g_plane(0.64, 0.4), mat_tex('flightmap', unlit=True), (1.15, 1.35, -3.9), (0, -0.4, 0), PN, ink=0.004)
for x_ in (-0.45, 0.1, 0.65): obj('rlight', g_cone(0.04, 0.06, 10), mat_emit('#fff3c0', 2), (x_, 2.2, -2.1), parent=PN, ink=0, share='rl')
spot(PN, (0.1, 2.25, -1.6), (math.radians(-70), 0, 0), energy=45, col=(1.0, 0.9, 0.7), size=0.9)
lamp(PN, 0.2, 2.0, -1.0, energy=60, col=(0.6, 0.65, 1.0), r=1.0)
obj('blanket', g_rbox(0.5, 0.06, 0.5, 0.03, 2), mat_toon('#8a5ac9'), (0.65, 0.53, -2.25), parent=PN, ink=0.003)
obj('pillowp', g_rbox(0.3, 0.12, 0.12, 0.05, 3), mat_toon('#f2c94c'), (-0.45, 1.0, -3.7), (0, 0, 0.3), PN, ink=0.003)
def anim_plane(f):
    SBM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.2 if FXS.get('seatbelt', 0) else 0.1
    PN.location = (PL, 0.006 * math.sin(f * 0.7), 0)
ANIM['plane'] = anim_plane

# ================================================================== THE LIBRARY (finals week) ==================================================================
LB = 360; SET_X['library'] = LB; LBG = grp('set_lib', (LB, 0, 0)); SETS['library'] = LBG
SET_LOOK['library'] = ('#f2e6d0', 0.7, 1.2, (1.0, 0.92, 0.8))
LR_ = grp('lroom', (0.3, 0, -1.0), parent=LBG)
room(LR_, 8.0, 6.0, 3.2, mat_tex('lwall', rep=(4, 2)), mat_tex('lcarpet', rep=(6, 5)), '#e8dcc4', '#6a3a22')
for x_ in (-2.6, -1.2, 1.8, 3.2): shelf(LBG, x_, -3.75, 0.0, 4, 1.3)
obj('ltable', g_rbox(3.8, 0.06, 0.9, 0.02, 2), mat_toon('#a8703a'), (0.4, 0.74, -2.25), parent=LBG, ink=0.006)
for sx in (-1, 1):
    for sz in (-1, 1): obj('tleg', g_box(0.06, 0.72, 0.06), mat_toon('#6a3a22'), (0.4 + sx * 1.8, 0.36, -2.25 + sz * 0.38), parent=LBG, ink=0.003, share='tleg')
for x_ in (-0.6, 0.2, 1.0, 1.8, -1.0, 1.4):
    obj('lchair', g_rbox(0.45, 0.6, 0.06, 0.03, 2), mat_toon('#6a3a22'), (x_, 0.75, -3.08), parent=LBG, ink=0.004, share='lch')
    obj('lseat', g_rbox(0.45, 0.05, 0.42, 0.03, 2), mat_toon('#8a5a34'), (x_, 0.43, -2.88), parent=LBG, ink=0.004, share='lst')
for x_ in (-0.2, 1.4):
    obj('bank', g_cyl(0.02, 0.02, 0.3, 8), mat_toon('#c9a040'), (x_, 0.92, -2.5), parent=LBG, ink=0.002, share='bk1')
    obj('bankshade', g_cyl(0.05, 0.13, 0.08, 16, caps=False), mat_toon('#2f7a4a', 0.4, 0.3), (x_ + 0.05, 1.08, -2.45), (0, 0, P2 * 0.2), LBG, ink=0.003, share='bk2')
    lamp(LBG, x_ + 0.05, 1.0, -2.4, energy=20, col=(1.0, 0.9, 0.6), r=0.1)
for k, (x_, n_) in enumerate(((0.05, 5), (0.9, 3), (-0.75, 4), (1.75, 6))):
    books(LBG, x_, 0.77, -2.05, n_, 0.35)
CUPS = []
for x_ in (0.45, -0.45, 1.25): CUPS.append(obj('lcup', g_cyl(0.04, 0.035, 0.1, 12), mat_toon('#f6f1e6'), (x_, 0.82, -2.0), parent=LBG, ink=0.003, share='lcup'))
LSTEAM = puff_pool(LBG, 6)
sign(LBG, 'finals', 'finals', 2.1, 0.45, (0.4, 2.75, -3.9), frame='#6a3a22')
sign(LBG, 'quiet', 'quiet', 0.5, 0.3, (-1.9, 2.25, -3.9), frame='#6a3a22')
obj('coffeest', g_rbox(0.7, 0.9, 0.45, 0.03, 2), mat_toon('#5a3828'), (3.2, 0.45, -2.2), parent=LBG, ink=0.005)
sign(LBG, 'coffee', 'coffee', 0.5, 0.3, (3.2, 1.25, -2.0), frame='#5a3828')
obj('urn', g_cyl(0.12, 0.12, 0.35, 16), mat_toon('#c3cad3', 0.3, 0.6), (3.1, 1.07, -2.2), parent=LBG, ink=0.003)
USTEAM = puff_pool(LBG, 5)
ONE4 = grp('one4', (0.5, 2.0, -3.3), parent=LBG); obj('o4', g_plane(0.7, 0.6), mat_tex('oneinfour', unlit=True), (0, 0, 0), parent=ONE4, ink=0.004)
obj('o4str', g_cyl(0.006, 0.006, 1.0, 4), mat_toon('#2b2a33'), (0, 0.8, -0.01), parent=ONE4, ink=0)
AGAIN = grp('again', (1.25, 1.75, -3.25), (0, 0, -0.15), LBG); obj('ag', g_plane(0.6, 0.26), mat_tex('again', unlit=True), (0, 0, 0), parent=AGAIN, ink=0.004)
lamp(LBG, 0.4, 2.8, -1.2, energy=140, col=(1.0, 0.92, 0.8), r=2.0)
LMOTE = [obj('mote', g_sphere(0.008, 6, 4), mat_emit('#fff3c0', 2), parent=LBG, ink=0, shadow=False, share='mote') for _ in range(14)]
def anim_lib(f):
    run_steam(LSTEAM, (0.45, 0.88, -2.0), f, True, size=0.04, rise=0.4, a=0.45)
    run_steam(USTEAM, (3.1, 1.3, -2.2), f, True, size=0.05, rise=0.6, a=0.5)
    o4 = FXS.get('one4', 0); ONE4.location = (0.5, 2.0 + 1.6 * (1 - o4), -3.3); ONE4.rotation_euler = (0, 0, 0.06 * math.sin(f * 0.2) * o4)
    ag = FXS.get('again', 0); pop(AGAIN, max(0.001, ag))
    for k, o in enumerate(LMOTE): ph = ((f * 0.004) + k / len(LMOTE)) % 1.0; o.location = (-1.5 + (k * 0.37) % 3.8, 0.9 + 1.8 * ph, -2.6 + 0.5 * math.sin(k + f * 0.02))
ANIM['library'] = anim_lib

# ================================================================== BRAIN HQ (the muscle switch) ==================================================================
BR = 480; SET_X['brain'] = BR; BRG = grp('set_brain', (BR, 0, 0)); SETS['brain'] = BRG
SET_LOOK['brain'] = ('#5a4a9a', 0.6, 0.9, (0.95, 0.9, 1.0))
BRR = grp('brroom', (0, 0, -1.0), parent=BRG)
room(BRR, 7.0, 6.0, 3.0, mat_tex('bwall', rep=(3, 2)), mat_tex('gfloor', rep=(5, 5)), '#3a2a6a', '#f2a7b8')
BRAIN = grp('brain', (0.0, 2.45, -3.55), parent=BRG)
for k in range(14):
    a_ = k * 0.45; obj('lobe', g_sphere(0.22, 14, 10), mat_toon('#f2a7b8', 0.5, 0.2), (0.55 * math.cos(a_) * (0.8 + 0.2 * (k % 2)), 0.25 * math.sin(a_ * 1.3), 0.12 * math.sin(a_)), parent=BRAIN, ink=0.004, smooth=True, share='lobe')
sign(BRG, 'brainhq', 'brainhq', 1.0, 0.26, (0.0, 1.95, -3.9), frame='#f2a7b8')
# lever console (left) with the MUSCLES sign
obj('cons', g_rbox(0.9, 0.95, 0.5, 0.04, 2), mat_toon('#2b2a3a'), (-1.0, 0.48, -2.15), parent=BRG, ink=0.006)
MUSM = [mat_tex('muscon', unlit=True), mat_tex('muscoff', unlit=True)]
MUSS = obj('muss', g_plane(0.6, 0.3), MUSM[0], (-1.0, 0.62, -1.895), parent=BRG, ink=0.003)
LEVER = grp('lever', (-1.0, 0.98, -2.15), parent=BRG)
obj('lvst', g_cyl(0.025, 0.025, 0.5, 10), mat_toon('#c3cad3', 0.3, 0.6), (0, 0.25, 0), parent=LEVER, ink=0.003)
obj('lvk', g_sphere(0.07, 12, 10), mat_toon('#d64a3a', 0.3, 0.4), (0, 0.52, 0), parent=LEVER, ink=0.004, smooth=True)
obj('lvb', g_rbox(0.2, 0.06, 0.2, 0.02, 2), mat_toon('#5a6070'), (-1.0, 0.97, -2.15), parent=BRG, ink=0.003)
for k in range(4): obj('gauge', g_circle(0.06, 20), mat_toon(['#7ad8ff', '#f2c94c', '#7bc043', '#e8506a'][k], 0.4, 0.2, ['#7ad8ff', '#f2c94c', '#7bc043', '#e8506a'][k], 0.4), (-1.3 + k * 0.2, 0.86, -1.895), parent=BRG, ink=0.002)
# screens: dream projector (centre) + the MIND status (right)
DREAMS = obj('dreams', g_plane(1.2, 0.75), mat_tex('dreamscreen', unlit=True), (0.0, 1.2, -3.95), parent=BRG, ink=0.004)
obj('dreamf', g_box(1.3, 0.85, 0.03), mat_toon('#2b2a33'), (0.0, 1.2, -3.97), parent=BRG, ink=0.004)
sign(BRG, 'dproj', 'dreamproj', 0.6, 0.3, (0.0, 0.62, -3.9), frame='#e8506a')
MINDM = [mat_tex('mindasleep', unlit=True), mat_tex('mindawake', unlit=True)]
MINDS = obj('minds', g_plane(0.9, 0.45), MINDM[0], (1.4, 1.6, -3.95), parent=BRG, ink=0.004)
obj('mindf', g_box(1.0, 0.55, 0.03), mat_toon('#2b2a33'), (1.4, 1.6, -3.97), parent=BRG, ink=0.004)
obj('desk2', g_rbox(0.9, 0.75, 0.5, 0.04, 2), mat_toon('#2b2a3a'), (1.05, 0.38, -2.35), parent=BRG, ink=0.006)
obj('mug', g_cyl(0.05, 0.045, 0.1, 12), mat_toon('#f2c94c'), (1.3, 0.8, -2.3), parent=BRG, ink=0.003)
BMUG = puff_pool(BRG, 4)
BEACON = []
for x_ in (-2.8, 2.8):
    G = grp('beacon', (x_, 2.75, -3.6), parent=BRG); BEACON.append(G)
    obj('bcn', g_sphere(0.12, 14, 10), mat_emit('#ff3a3a', 3), (0, 0, 0), parent=G, ink=0.004, smooth=True)
BLAMP = [lamp(BRG, x_, 2.5, -3.3, energy=0, col=(1.0, 0.2, 0.2), r=0.2) for x_ in (-2.8, 2.8)]
CABLES = [obj('cable', g_tube([(-1.0, 0.02, -2.4), (-0.4, 0.02, -3.0), (0.0, 0.3, -3.9)], 0.025, 6), mat_toon('#7ad8ff'), parent=BRG, ink=0.002),
          obj('cable', g_tube([(1.05, 0.02, -2.6), (0.6, 0.02, -3.2), (0.3, 0.4, -3.9)], 0.025, 6), mat_toon('#f2c94c'), parent=BRG, ink=0.002)]
SIGNAL = [obj('sig', g_sphere(0.03, 8, 6), mat_emit('#ffffff', 4), parent=BRG, ink=0, shadow=False) for _ in range(4)]
lamp(BRG, 0.0, 2.6, -1.5, energy=120, col=(0.95, 0.85, 1.0), r=2.0)
def anim_brain(f):
    lv = FXS.get('lever', 0); LEVER.rotation_euler = (lerp(-0.6, 0.6, lv), 0, 0); MUSS.active_material = MUSM[1 if lv > 0.5 else 0]
    MINDS.active_material = MINDM[FXS.get('mind', 0)]
    DREAMS.hide_render = not FXS.get('dream', 0)
    al = FXS.get('alarm', 0)
    for k, G in enumerate(BEACON): G.hide_render = not al; [setattr(c, 'hide_render', not al) for c in G.children]; BLAMP[k].data.energy = (60 + 60 * math.sin(f * 0.8)) if al else 0
    for k, o in enumerate(BRAIN.children): o.scale = (1 + 0.04 * math.sin(f * 0.2 + k),) * 3
    run_steam(BMUG, (1.3, 0.88, -2.3), f, True, size=0.035, rise=0.35, a=0.45)
    for k, o in enumerate(SIGNAL):
        ph = ((f * 0.03) + k / 4) % 1.0
        o.location = (lerp(-1.0, 0.0, ph), 0.05 + 0.25 * max(0, ph - 0.7) / 0.3, lerp(-2.4, -3.9, ph)) if k % 2 == 0 else (lerp(1.05, 0.3, ph), 0.05 + 0.35 * max(0, ph - 0.7) / 0.3, lerp(-2.6, -3.9, ph))
ANIM['brain'] = anim_brain

# ================================================================== THE GYM (treadmill analogy) ==================================================================
GY = 600; SET_X['gym'] = GY; GYG = grp('set_gym', (GY, 0, 0)); SETS['gym'] = GYG
SET_LOOK['gym'] = ('#f2f2ee', 0.8, 1.6, (1.0, 0.97, 0.92))
GR_ = grp('groom', (0, 0, -1.0), parent=GYG)
room(GR_, 7.0, 6.0, 3.0, mat_tex('gwall', rep=(3, 1)), mat_tex('gfloor', rep=(5, 5)), '#f2f2ee', '#2b2a33')
sign(GYG, 'gymsign', 'gymsign', 1.2, 0.36, (0.2, 2.45, -3.95), frame='#2b2a33')
obj('mirror', g_plane(3.0, 1.2), mat_toon('#cfe4f2', 0.05, 0.9), (0.6, 1.4, -3.98), parent=GYG, ink=0.004)
obj('tdeck', g_rbox(1.5, 0.18, 0.75, 0.04, 2), mat_toon('#2b2a33'), (0.25, 0.09, -2.05), parent=GYG, ink=0.006)
BELT = obj('tbelt', g_plane(1.36, 0.6), mat_tex('seat', rep=(6, 2)), (0.25, 0.185, -2.05), (-P2, 0, 0), GYG, ink=0)
for s_ in (-1, 1): obj('tpost', g_cyl(0.03, 0.03, 1.0, 8), mat_toon('#8a8f96'), (1.0, 0.65, -2.05 + s_ * 0.32), parent=GYG, ink=0.003, share='tpost')
obj('tcons', g_rbox(0.12, 0.3, 0.7, 0.03, 2), mat_toon('#2b2a33'), (1.02, 1.18, -2.05), parent=GYG, ink=0.004)
obj('tscr', g_plane(0.6, 0.26), mat_tex('tmscreen', unlit=True), (1.085, 1.2, -2.05), (0, P2, 0), GYG, ink=0)
obj('rack', g_box(1.4, 0.06, 0.35), mat_toon('#5a6070'), (-1.6, 0.5, -3.6), parent=GYG, ink=0.004)
for k in range(5):
    for s_ in (-1, 1): obj('dbw', g_cyl(0.07, 0.07, 0.06, 14), mat_toon(['#e8506a', '#2f7dc0', '#f2c94c', '#2f9a4a', '#8a5ac9'][k]), (-2.15 + k * 0.27 + s_ * 0.07, 0.6, -3.6), (0, 0, P2), GYG, ink=0.002)
obj('cooler', g_cyl(0.16, 0.16, 0.9, 16), mat_toon('#f6f8fa'), (2.6, 0.45, -3.5), parent=GYG, ink=0.004)
obj('jug', g_cyl(0.14, 0.14, 0.35, 16), mat_toon('#9fd0e8', 0.1, 0.6), (2.6, 1.07, -3.5), parent=GYG, ink=0.003)
BUB = [obj('bub', g_sphere(0.02, 8, 6), mat_toon('#ffffff', 0.1, 0.6), parent=GYG, ink=0, shadow=False) for _ in range(4)]
obj('ball', g_sphere(0.3, 18, 12), mat_toon('#e8506a'), (-2.6, 0.3, -2.4), parent=GYG, ink=0.005, smooth=True)
lamp(GYG, 0.2, 2.7, -1.2, energy=160, col=(1.0, 0.97, 0.92), r=2.0)
def anim_gym(f):
    BELT.active_material.node_tree.nodes['Mapping'].inputs['Location'].default_value[0] = -f * 0.06
    for k, o in enumerate(BUB): ph = ((f * 0.02) + k / 4) % 1.0; o.location = (2.6 + 0.03 * math.sin(k), 0.95 + 0.25 * ph, -3.5)
ANIM['gym'] = anim_gym
