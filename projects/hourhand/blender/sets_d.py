
# ================================================================== THE OFFICE ==================================================================
SET_X['office'] = 360; OF = grp('set_office', (360, 0, 0)); SETS['office'] = OF
SET_LOOK['office'] = ('#b8c2ca', 0.4, 0.8, (1.0, 0.97, 0.9))
ORM = grp('oroom', (0, 0, -0.5), parent=OF)
room(ORM, 8.0, 7.0, 2.9, mat_tex('owall', rep=(4, 1)), mat_tex('ofloor', rep=(10, 9)), '#e8ecee', '#6a7888')
obj('owin', g_plane(1.4, 1.15), mat_tex('sunwin', unlit=True), (-0.85, 1.75, -3.985), parent=OF, ink=0)
obj('owf', beams([((-1.55, 1.17, -3.95), (-0.15, 1.17, -3.95)), ((-1.55, 2.33, -3.95), (-0.15, 2.33, -3.95)), ((-1.55, 1.17, -3.95), (-1.55, 2.33, -3.95)),
                  ((-0.15, 1.17, -3.95), (-0.15, 2.33, -3.95)), ((-0.85, 1.17, -3.95), (-0.85, 2.33, -3.95))], 0.035), mat_toon('#f6f8f8'), parent=OF, ink=0.003)
obj('osill', g_box(1.6, 0.06, 0.26), mat_toon('#f6f8f8'), (-0.85, 1.12, -3.87), parent=OF, ink=0.003)
BEAMM = mat_fade('#fff3b0', emit=True); set_alpha(BEAMM, 0.18)
obj('sunbeam', g_plane(1.3, 3.2), BEAMM, (-0.7, 1.0, -2.9), (-1.0, 0.25, 0), OF, ink=0, shadow=False)
SUNL = spot(OF, (-0.85, 2.6, -3.6), (math.radians(-55), 0, 0), energy=600, col=(1.0, 0.95, 0.7), size=0.7, blend=0.4)
# Nora's dim corner desk
obj('odtop', g_box(1.1, 0.05, 0.6), mat_toon('#c8ccd2'), (0.9, 0.74, -2.55), parent=OF, ink=0.006)
for sx in (-1, 1): obj('odl', g_box(0.04, 0.72, 0.55), mat_toon('#8a8f96'), (0.9 + sx * 0.52, 0.36, -2.55), parent=OF, ink=0.003, share='odl')
obj('omon', g_box(0.42, 0.28, 0.03), mat_toon('#2b2a33'), (0.45, 0.98, -2.6), (0, 0.5, 0), OF, ink=0.004)
obj('omst', g_box(0.04, 0.2, 0.04), mat_toon('#2b2a33'), (0.45, 0.82, -2.6), parent=OF, ink=0.002)
for k in range(4): obj('opap', g_box(0.22, 0.01, 0.3), mat_toon('#f6f8f8'), (1.25 + 0.02 * k, 0.775 + 0.01 * k, -2.5), (0, 0.1 * k, 0), OF, ink=0.002)
obj('ochair', g_rbox(0.48, 0.55, 0.08, 0.03, 2), mat_toon('#2b2a33'), (0.9, 0.78, -3.4), parent=OF, ink=0.004)
obj('ocab', g_rbox(0.5, 0.88, 0.45, 0.02, 2), mat_toon('#9aa2aa'), (0.25, 0.44, -3.45), parent=OF, ink=0.005)
for y_ in (0.25, 0.6): obj('ocabh', g_box(0.16, 0.03, 0.02), mat_toon('#5a5f66'), (0.25, y_, -3.22), parent=OF, ink=0, share='ocabh')
OLAMP = lamp(OF, 0.9, 2.2, -2.8, energy=40, col=(0.9, 0.95, 1.0), r=0.3)
OTUBE = obj('otube', g_box(0.9, 0.05, 0.15), mat_emit('#f2f6ff', 1.5), (0.9, 2.6, -2.8), parent=OF, ink=0.002)
# the plant (gets promoted to the window)
PLANT = grp('plant', parent=OF)
obj('ppot', g_cyl(0.11, 0.08, 0.16, 16), mat_toon('#c4532e'), (0, 0.08, 0), parent=PLANT, ink=0.004)
for k in range(7):
    a_ = k * 0.9; o_ = obj('pleaf', g_sphere(1.0, 10, 8), mat_toon('#3f9a4a'), (0.07 * math.cos(a_), 0.24 + 0.05 * (k % 3), 0.07 * math.sin(a_)), (a_, 0, 0.6), PLANT, ink=0.003, smooth=True, share='pleaf'); o_.scale = (0.05, 0.11, 0.025)
PSPK = spark_pool(OF, 10, '#fff3a0', 5)
PROMO = sign(OF, 'promo', 'promoted', 0.6, 0.21, (-0.85, 2.55, -3.95), frame='#f2c230')
# empty colleague desks
for (x_, z_) in ((-2.6, -2.3), (2.8, -2.1)):
    obj('cdtop', g_box(1.1, 0.05, 0.6), mat_toon('#c8ccd2'), (x_, 0.74, z_), parent=OF, ink=0.006, share='cdtop')
    obj('cdmon', g_box(0.42, 0.28, 0.03), mat_toon('#2b2a33'), (x_, 0.98, z_ - 0.15), parent=OF, ink=0.004, share='cdmon')
    obj('cdscr', g_plane(0.38, 0.24), mat_tex('monitor', unlit=True), (x_, 0.98, z_ - 0.13), parent=OF, ink=0, share='cdscr')
    for sx in (-1, 1): obj('cdl', g_box(0.04, 0.72, 0.55), mat_toon('#8a8f96'), (x_ + sx * 0.52, 0.36, z_), parent=OF, ink=0.003, share='odl')
obj('cooler', g_cyl(0.16, 0.16, 0.9, 16), mat_toon('#f6f8f8'), (2.0, 0.45, -3.6), parent=OF, ink=0.004)
obj('coolb', g_cyl(0.14, 0.12, 0.35, 16), mat_toon('#9fd0e8', 0.1, 0.5), (2.0, 1.07, -3.6), parent=OF, ink=0.003)
for x_ in (-2.0, 2.0): obj('ctl', g_box(1.0, 0.05, 0.2), mat_emit('#f2f6ff', 1.2), (x_, 2.85, -2.2), parent=OF, ink=0, share='ctl')
# Nora's personal rain cloud
CLOUD = grp('cloud', (0.9, 1.8, -3.05), parent=OF)
for k, (dx, dy, r_) in enumerate(((-0.12, 0, 0.12), (0.0, 0.05, 0.15), (0.13, 0.0, 0.11), (0.05, -0.04, 0.1))):
    obj('cl', g_sphere(r_, 12, 10), mat_toon('#6a6f7a'), (dx, dy, 0), parent=CLOUD, ink=0.004, smooth=True)
DROPS = [obj('drop', g_cyl(0.006, 0.006, 0.06, 6), mat_toon('#8fd4ff', 0.2, 0.6), parent=OF, ink=0, share='rdrop', shadow=False) for _ in range(10)]
lamp(OF, 0.0, 2.4, -0.8, energy=80, col=(1.0, 0.97, 0.92), r=1.5)

def anim_office(f):
    u = FXS.get('plant', 0)
    a = (0.25, 0.88, -3.4); b = (-0.85, 1.15, -3.82)
    PLANT.location = (lerp(a[0], b[0], u), lerp(a[1], b[1], u) + 0.35 * math.sin(math.pi * u), lerp(a[2], b[2], u)); PLANT.rotation_euler = (0, 2.0 * u, 0.15 * math.sin(math.pi * u * 3))
    run_sparks(PSPK, (PLANT.location[0], PLANT.location[1] + 0.2, PLANT.location[2]), f, 0.02 < u, rad=0.25, size=0.02)
    show(PROMO, u >= 0.98); PROMO.scale = (1, 1, 1) if u < 0.98 else (max(0.01, M_back(clamp((f - 926) / 10))),) * 3
    cl = FXS.get('cloud', 0); show(CLOUD, cl > 0)
    if cl > 0: s_ = max(0.01, M_back(cl)); CLOUD.scale = (s_, s_, s_); CLOUD.location = (0.9 + 0.03 * math.sin(f * 0.1), 1.8, -3.05)
    for k, d in enumerate(DROPS):
        d.hide_render = cl < 1
        if cl >= 1: ph = ((f * 0.06) + k / len(DROPS)) % 1.0; d.location = (0.9 - 0.15 + (k * 0.037) % 0.3, 1.7 - 0.5 * ph, -3.0 + 0.05 * math.sin(k))
    fl = FXS.get('flicker', 0)
    on = 1 if not fl else (0 if (f % 23) < 3 or (f % 41) < 2 else 1)
    OLAMP.data.energy = 40 * on; OTUBE.hide_render = not on
    SUNL.data.energy = 600 + 60 * math.sin(f * 0.05)
ANIM['office'] = anim_office

# ================================================================== THE CLOCK STAGE ==================================================================
SET_X['clock'] = 480; CK = grp('set_clock', (480, 0, 0)); SETS['clock'] = CK
SET_LOOK['clock'] = ('#2a3a6a', 0.55, 1.1, (0.95, 0.95, 1.0))
CRM = grp('croom', (0, 0, -0.5), parent=CK)
room(CRM, 9.0, 7.0, 4.4, mat_tex('cwall', rep=(3, 2)), mat_tex('afloor', rep=(9, 7)), '#1a2448', '#e8b83a')
obj('crug', g_circle(1.6, 40), mat_toon('#c0504a'), (0.6, 0.004, -2.4), (-P2, 0, 0), CK, ink=0)
BIG = clock3d(CK, (0.4, 2.35, -3.92), 1.45, 'bigclock', ring='#e8b83a', hand='#1c2a55', mhand='#d23a32')
HGM = mat_fade('#fff06a', emit=True)
HGLOW = obj('hglow', g_box(0.26, 0.95, 0.01), HGM, (0, 0.33, -0.005), parent=BIG['hr'], ink=0, shadow=False)
for k in range(6):
    gx, gy = (-3.6, 3.4, -3.0, 3.6, -3.9, 3.2)[k], (3.4, 3.3, 1.2, 1.1, 2.2, 2.2)[k]
    obj('gear', g_torus(0.25 + 0.05 * (k % 3), 0.05, 24, 6), mat_toon('#e8b83a', 0.3, 0.6), (gx, gy, -3.95), parent=CK, ink=0.003)
GEARS = [o for o in CK.children if o.name.startswith('gear')]
# the brain
BR = grp('brain', (-1.5, 1.45, -3.2), parent=CK)
obj('ped', g_cyl(0.28, 0.34, 1.1, 20), mat_toon('#f6f1e6'), (0, -0.9, 0), parent=BR, ink=0.006)
BRM = mat_toon('#f2a7b8', 0.45, 0.3)
for k in range(9):
    a_ = k * 0.7; o_ = obj('blob', g_sphere(1.0, 14, 10), BRM, (0.28 * math.cos(a_), 0.05 + 0.12 * math.sin(k * 1.3), 0.12 * math.sin(a_)), (k, 0, 0), BR, ink=0.006, smooth=True, share='blob'); o_.scale = (0.24, 0.2, 0.2)
for k in range(5): obj('fold', g_tube([(-0.4 + 0.18 * k, 0.05, 0.2), (-0.35 + 0.18 * k, 0.18, 0.22), (-0.42 + 0.18 * k, 0.28, 0.12)], 0.012, 5), mat_toon('#d87a90'), parent=BR, ink=0)
SIREN = grp('siren', (-0.35, 0.42, 0), parent=BR)
obj('sb', g_cyl(0.1, 0.1, 0.06, 16), mat_toon('#2b2a33'), (0, 0, 0), parent=SIREN, ink=0.003)
SDM = mat_toon('#ff3a2a', 0.2, 0.4, '#ff3a2a', 1.0); SDOME = obj('sd', g_sphere(0.09, 14, 10), SDM, (0, 0.06, 0), parent=SIREN, ink=0.003, smooth=True)
SBEAM = grp('sbeam', (0, 0.08, 0), parent=SIREN); SBM = mat_fade('#ff5a4a', emit=True); set_alpha(SBM, 0.35)
for s_ in (-1, 1): obj('sbm', g_cone(0.18, 0.9, 12, True), SBM, (s_ * 0.45, 0, 0), (0, 0, s_ * P2), SBEAM, ink=0, shadow=False)
SLIGHT = lamp(CK, -1.85, 2.0, -2.9, energy=0, col=(1.0, 0.2, 0.15), r=0.2)
BULB = grp('bulb', (0.35, 0.45, 0), parent=BR)
BLM = mat_toon('#d8dce2', 0.2, 0.3, '#fff3a0', 0.0); obj('bg', g_sphere(0.08, 14, 10), BLM, (0, 0.05, 0), parent=BULB, ink=0.003, smooth=True)
obj('bbase', g_cyl(0.04, 0.045, 0.06, 12), mat_toon('#8a8f96'), (0, -0.04, 0), parent=BULB, ink=0.002)
for k in range(4): obj('web', g_tube([(-0.05, 0.12, 0.06), (0.0 + 0.03 * k, 0.02 + 0.03 * k, 0.09), (0.08, -0.06, 0.05)], 0.002, 3), mat_toon('#f6f1e6'), parent=BULB, ink=0)
sign(BR, 'chg', 'change', 0.5, 0.16, (-0.45, 0.78, 0.05), frame='#ffffff')
sign(BR, 'prg', 'progress', 0.5, 0.16, (0.45, 0.78, 0.05), frame='#8a8f96')
lamp(CK, 0.3, 3.0, -1.0, energy=180, col=(1.0, 0.95, 0.9), r=1.5)
CSP = spot(CK, (0.4, 4.0, -1.4), (math.radians(-70), 0, 0), energy=500, col=(1.0, 0.95, 0.8), size=0.9, blend=0.5)

def anim_clock(f):
    set_clock(BIG, FXS.get('mins', 608))
    gl = FXS.get('glow', 0); HGLOW.hide_render = gl <= 0; set_alpha(HGM, 0.55 + 0.35 * math.sin(f * 0.5))
    for k, gobj in enumerate(GEARS): gobj.rotation_euler = (0, 0, f * 0.01 * (1 if k % 2 else -1))
    sr = FXS.get('siren', 0); SBEAM.rotation_euler = (0, f * 0.35 * sr, 0); show(SBEAM, sr > 0.5)
    fl = 0.5 + 0.5 * math.sin(f * 0.8)
    SDM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.3 + 2.5 * sr * fl
    SLIGHT.data.energy = 60 * sr * fl
    b_ = FXS.get('bulb', 0); BLM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.15 * b_ * (0.5 + 0.5 * math.sin(f * 0.15))
ANIM['clock'] = anim_clock

# ================================================================== THEN / NOW GALLERY ==================================================================
SET_X['gallery'] = 600; GA = grp('set_gallery', (600, 0, 0)); SETS['gallery'] = GA
SET_LOOK['gallery'] = ('#e8e4dc', 0.7, 1.5, (1.0, 0.96, 0.9))
obj('gfo', g_plane(9, 7), mat_tex('gfloorold', rep=(9, 7)), (-4.5, 0, -0.5), (-P2, 0, 0), GA, ink=0)
obj('gfn', g_plane(9, 7), mat_tex('gfloornew', rep=(9, 7)), (4.5, 0, -0.5), (-P2, 0, 0), GA, ink=0)
obj('gwo', g_plane(9, 4), mat_tex('gold', rep=(3, 1)), (-4.5, 2.0, -3.6), parent=GA, ink=0)
obj('gwn', g_plane(9, 4), mat_tex('gnew', rep=(3, 1)), (4.5, 2.0, -3.6), parent=GA, ink=0)
obj('gdiv', g_box(0.22, 3.4, 1.7), mat_toon('#f6f1e6'), (0, 1.7, -2.75), parent=GA, ink=0.008)
sign(GA, 'sthen', 'then', 1.8, 0.44, (-2.45, 2.75, -3.57), frame='#ffffff')
sign(GA, 'snow', 'now', 1.8, 0.44, (2.45, 2.75, -3.57), frame='#f2c230')
RAIN = [obj('gr', g_cyl(0.005, 0.005, 0.12, 5), mat_toon('#b8c8d8'), parent=GA, ink=0, share='grain', shadow=False) for _ in range(24)]
GSUN = obj('gsun', g_circle(0.35, 32), mat_emit('#fff3a0', 2), (5.6, 3.2, -3.55), parent=GA, ink=0, shadow=False)
GRAYS = [obj('gray', g_box(0.05, 0.5, 0.01), mat_emit('#fff3a0', 2), parent=GA, ink=0, share='gray', shadow=False) for _ in range(10)]
# (1) burnt noodles: stove, pan, smoke
obj('gst', g_rbox(0.6, 0.85, 0.5, 0.03, 2), mat_toon('#d8dce2'), (-4.75, 0.425, -2.35), parent=GA, ink=0.006)
obj('gpan', g_cyl(0.16, 0.14, 0.05, 18), mat_toon('#1a1418'), (-4.75, 0.88, -2.35), parent=GA, ink=0.003)
obj('gpanh', g_box(0.3, 0.025, 0.04), mat_toon('#1a1418'), (-4.45, 0.89, -2.3), (0, 0.4, 0), GA, ink=0.002)
GFL = [obj('gfl', g_cone(0.03, 0.09, 8), mat_emit('#ff8a2a', 4), (-4.75 + 0.1 * math.cos(k * 1.3), 0.93, -2.35 + 0.1 * math.sin(k * 1.3)), parent=GA, ink=0, share='gfl', shadow=False) for k in range(5)]
GSMOKE = puff_pool(GA, 7, '#4a4a52')
# (2) bus stop (old) + leaving bus
sign(GA, 'stop1', 'stopsign', 0.3, 0.3, (-3.35, 1.85, -2.2), frame='#ffffff'); obj('pole1', g_cyl(0.025, 0.025, 1.9, 8), mat_toon('#8a8f96'), (-3.35, 0.95, -2.23), parent=GA, ink=0.002)
BUS1 = bus3d(GA, 'bus1'); BEXH = puff_pool(GA, 5, '#8a8a92')
# (3) ringing phone
obj('gptab', g_cyl(0.25, 0.25, 0.04, 20), mat_toon('#8a8f96'), (-2.25, 0.7, -2.3), parent=GA, ink=0.004); obj('gptl', g_cyl(0.03, 0.05, 0.7, 10), mat_toon('#5a5f66'), (-2.25, 0.35, -2.3), parent=GA, ink=0.002)
GPH = grp('gph', (-2.25, 0.93, -2.3), parent=GA)
obj('gphb', g_rbox(0.24, 0.4, 0.04, 0.03, 2), mat_toon('#1a1418'), (0, 0, 0), parent=GPH, ink=0.004)
obj('gphs', g_plane(0.2, 0.33), mat_tex('ringing', unlit=True), (0, 0, 0.022), parent=GPH, ink=0)
GRINGS = []
for k in range(3):
    m = mat_fade('#ff5a4a', emit=True); GRINGS.append({'o': obj('grg', g_torus(1.0, 0.04, 32, 6, math.pi * 0.7), m, (-2.25, 0.93, -2.27), (0, 0, P2 * 0.35), GA, ink=0, shadow=False), 'm': m})
# (4) the empty piggy bank
obj('gped1', g_cyl(0.22, 0.25, 0.8, 18), mat_toon('#c8ccd2'), (-1.0, 0.4, -2.35), parent=GA, ink=0.005)
PIG1 = piggy3d(GA, (-1.0, 0.8, -2.35), 1.2, 'pig1')
sign(GA, 'zero', 'zero', 0.8, 0.44, (-1.05, 1.85, -3.55), frame='#ffffff')
MOTH = grp('moth', parent=GA); obj('mb', g_sphere(0.02, 8, 6), mat_toon('#8a7a6a'), parent=MOTH, ink=0.002)
MW = [obj('mw', g_plane(0.05, 0.035), mat_toon('#c8b8a0'), (s_ * 0.028, 0.005, 0), parent=MOTH, ink=0.001, share='mw', shadow=False) for s_ in (-1, 1)]
# (5) lasagna from scratch
obj('gctr', g_rbox(0.8, 0.9, 0.5, 0.03, 2), mat_toon('#f6f1e6'), (1.55, 0.45, -2.35), parent=GA, ink=0.006)
obj('gctt', g_box(0.86, 0.04, 0.55), mat_toon('#4fa3a0'), (1.55, 0.92, -2.35), parent=GA, ink=0.004)
obj('glas', g_box(0.36, 0.08, 0.24), mat_toon('#2f6b8a'), (1.5, 0.98, -2.35), parent=GA, ink=0.004)
obj('glas2', g_box(0.32, 0.05, 0.2), mat_toon('#e8a43a'), (1.5, 1.04, -2.35), parent=GA, ink=0.003)
obj('glas3', g_box(0.32, 0.012, 0.2), mat_toon('#c0392b'), (1.5, 1.03, -2.35), parent=GA, ink=0)
for k in range(3): obj('tom', g_sphere(0.045, 10, 8), mat_toon('#d23a32'), (1.82 + 0.05 * k, 0.985, -2.25 - 0.04 * k), parent=GA, ink=0.003, smooth=True, share='tom')
obj('rpin', g_cyl(0.03, 0.03, 0.4, 10), mat_toon('#d8a05a'), (1.2, 0.97, -2.25), (0, 0.3, P2), GA, ink=0.003)
GLSTEAM = puff_pool(GA, 6)
# (6) bus stop (new) + arriving bus
sign(GA, 'stop2', 'stopsign', 0.3, 0.3, (2.05, 1.85, -2.2), frame='#ffffff'); obj('pole2', g_cyl(0.025, 0.025, 1.9, 8), mat_toon('#8a8f96'), (2.05, 0.95, -2.23), parent=GA, ink=0.002)
BUS2 = bus3d(GA, 'bus2')
# (7) calling the bank
obj('gctab', g_cyl(0.25, 0.25, 0.04, 20), mat_toon('#f6f1e6'), (4.0, 0.7, -2.3), parent=GA, ink=0.004); obj('gctl', g_cyl(0.03, 0.05, 0.7, 10), mat_toon('#5a5f66'), (4.0, 0.35, -2.3), parent=GA, ink=0.002)
obj('gmug', g_cyl(0.05, 0.05, 0.1, 14), mat_toon('#e8506a'), (4.05, 0.77, -2.25), parent=GA, ink=0.003)
BANKP = grp('bankp', (4.05, 1.65, -2.75), parent=GA)
obj('bpb', g_rbox(0.38, 0.6, 0.04, 0.04, 2), mat_toon('#1a1418'), (0, 0, 0), parent=BANKP, ink=0.004)
obj('bps', g_plane(0.33, 0.53), mat_tex('bank', unlit=True), (0, 0, 0.022), parent=BANKP, ink=0)
BSPK = spark_pool(GA, 8, '#9fd0e8', 4)
GMSTEAM = puff_pool(GA, 4)
# (8) $4 a day
obj('gped2', g_cyl(0.24, 0.27, 0.8, 18), mat_toon('#f2c230'), (5.2, 0.4, -2.35), parent=GA, ink=0.005)
PIG2 = piggy3d(GA, (5.2, 0.8, -2.35), 1.6, 'pig2')
CNT_M = {v: mat_tex('c%d' % v, unlit=True) for v in (4, 120, 730, 1460, 2920, 4380)}
CNTG = grp('cnt', (5.05, 2.0, -3.55), parent=GA)
obj('cntf', g_box(1.25, 0.5, 0.03), mat_toon('#f2c230'), (0, 0, -0.02), parent=CNTG, ink=0.004)
CNT = obj('cntp', g_plane(1.2, 0.44), CNT_M[4], (0, 0, 0), parent=CNTG, ink=0)
sign(GA, 'perday', 'perday', 0.6, 0.21, (5.05, 1.5, -3.55), frame='#2f9a4a')
STACKS = []
for k in range(4):
    G = grp('stk', (4.65 + 0.12 * (k % 2), 0.0, -2.05 - 0.13 * k), parent=GA); STACKS.append(G)
    for j in range(8): obj('sc', g_cyl(0.05, 0.05, 0.014, 16), mat_toon('#e8b83a', 0.3, 0.6), (0, 0.007 + j * 0.016, 0), parent=G, ink=0.002, share='stkc')
DCOINS = [obj('dc', g_cyl(0.045, 0.045, 0.012, 16), mat_toon('#e8b83a', 0.3, 0.6), parent=GA, ink=0.002, share='dcoin') for _ in range(8)]
CONF2 = [obj('conf2', g_plane(0.05, 0.03), mat_toon(['#e8506a', '#f6f1e6', '#f2c230', '#2f9a4a'][k % 4]), parent=GA, ink=0, shadow=False, share='cnf%d' % (k % 4)) for k in range(24)]
lamp(GA, -3.0, 2.8, -0.8, energy=110, col=(0.85, 0.9, 1.0), r=2.0)
lamp(GA, 3.0, 2.8, -0.8, energy=170, col=(1.0, 0.92, 0.75), r=2.0)

def anim_gallery(f):
    for k, d in enumerate(RAIN):
        ph = ((f * 0.05) + k / len(RAIN)) % 1.0; d.location = (-6.8 + (k * 0.27) % 6.5, 3.4 - 3.3 * ph, -3.3 + 0.9 * ((k * 0.37) % 1.0)); d.rotation_euler = (0, 0, 0.15)
    GSUN.scale = (1 + 0.05 * math.sin(f * 0.2),) * 3
    for k, r_ in enumerate(GRAYS):
        a_ = k * 0.628 + f * 0.01; r_.location = (5.6 + 0.55 * math.cos(a_), 3.2 + 0.55 * math.sin(a_), -3.56); r_.rotation_euler = (0, 0, a_ - P2)
    sm = FXS.get('smoke', 0)
    run_steam(GSMOKE, (-4.75, 0.95, -2.35), f, True, drift=(0.3, -0.2), size=0.1, rise=1.0, a=0.7)
    for k, fl in enumerate(GFL): fl.scale = (1, 0.7 + 0.6 * abs(math.sin(f * 0.7 + k)), 1)
    bo = FXS.get('busOld', 596.5) - 600; run_bus(BUS1, bo, f)
    run_steam(BEXH, (bo + 1.15, 0.25, -2.75), f, True, drift=(0.6, 0.0), size=0.07, rise=0.2, a=0.5, sp=0.05)
    rg = FXS.get('ring', 0)
    GPH.location = (-2.25 + (0.01 * math.sin(f * 3.1) if rg else 0), 0.93, -2.3); GPH.rotation_euler = (-0.3, 0, (0.08 * math.sin(f * 2.7) if rg else 0))
    for k, p in enumerate(GRINGS):
        o = p['o']; o.hide_render = not rg
        if rg: ph = ((f * 0.06) + k / 3) % 1.0; s_ = 0.15 + 0.35 * ph; o.scale = (s_, s_, s_); set_alpha(p['m'], 0.9 * (1 - ph))
    a_ = f * 0.12; MOTH.location = (-1.0 + 0.25 * math.cos(a_), 1.25 + 0.12 * math.sin(f * 0.21), -2.3 + 0.15 * math.sin(a_))
    for s_, w in zip((-1, 1), MW): w.rotation_euler = (0, s_ * 0.9 * math.sin(f * 2.5), 0)
    run_steam(GLSTEAM, (1.5, 1.08, -2.35), f, True, size=0.06, rise=0.6, a=0.55)
    bn = FXS.get('busNew', 607.8) - 600; run_bus(BUS2, bn, f)
    BANKP.location = (4.05, 1.65 + 0.04 * math.sin(f * 0.1), -2.75); BANKP.rotation_euler = (0, 0, 0.05 * math.sin(f * 0.07))
    run_sparks(BSPK, (4.05, 1.65, -2.7), f, FXS.get('sparkle', 0) > 0, rad=0.4, size=0.02)
    run_steam(GMSTEAM, (4.05, 0.85, -2.25), f, True, size=0.03, rise=0.35, a=0.45)
    cnt = FXS.get('count', 0); CNTG.hide_render = cnt == 0
    for o in CNTG.children: o.hide_render = cnt == 0
    if cnt: CNT.active_material = CNT_M[cnt]; pulse = 1 + 0.06 * max(0, math.sin(f * 0.6)); CNTG.scale = (pulse, pulse, 1)
    st = FXS.get('stack', 0)
    for k, G in enumerate(STACKS): s_ = max(0.01, clamp(st * 4 - k)); G.scale = (1, s_, 1)
    co = FXS.get('coins', 0)
    for k, c_ in enumerate(DCOINS):
        c_.hide_render = not co
        if co: ph = ((f * 0.05) + k / len(DCOINS)) % 1.0; c_.location = (5.2 + 0.02 * math.sin(k), 2.2 - 1.6 * ph, -2.35); c_.rotation_euler = (P2, f * 0.3 + k, 0)
    PIG2.rotation_euler = (0, 0, 0.05 * math.sin(f * 0.4)) if co else (0, 0, 0)
    pt = FXS.get('party', -1)
    for k, o in enumerate(CONF2):
        if pt < 0: o.hide_render = True; continue
        o.hide_render = False; ph = (pt * 1.8 + k / len(CONF2)) % 1.0
        o.location = (4.4 + (k * 0.29) % 1.6, 2.8 - 2.6 * ph, -2.4 + 0.5 * ((k * 0.41) % 1.0)); o.rotation_euler = (f * 0.2 + k, f * 0.17, k)
ANIM['gallery'] = anim_gallery

# ---- atmospheric haze (non-scattering, set-coloured)
_W = bpy.context.scene.world; _wnt = _W.node_tree
_wout = [n_ for n_ in _wnt.nodes if n_.type == 'OUTPUT_WORLD'][0]
HAZE = _wnt.nodes.new('ShaderNodeVolumePrincipled'); _wnt.links.new(HAZE.outputs[0], _wout.inputs['Volume'])
HAZE.inputs['Color'].default_value = (0, 0, 0, 1); HAZE.inputs['Density'].default_value = 0.0
try:
    S.eevee.volumetric_start = 1.0; S.eevee.volumetric_end = 80.0; S.eevee.volumetric_tile_size = '16'; S.eevee.volumetric_samples = 16
except Exception: pass
SET_HAZE = {'apt': (0.003, '#fff0d8'), 'aptn': (0.006, '#3a3a7a'), 'loop': (0.008, '#5a6a8a'), 'phone': (0.008, '#5a3a8a'), 'office': (0.004, '#f2f6f8'),
            'clock': (0.008, '#3a4a9a'), 'gallery': (0.003, '#f2eee6')}
def set_haze(setname):
    d_, col_ = SET_HAZE.get(setname, (0.0, '#ffffff')); c_ = hexc(col_)
    HAZE.inputs['Density'].default_value = d_
    HAZE.inputs['Emission Color'].default_value = c_; HAZE.inputs['Emission Strength'].default_value = d_ * 0.85
def animate_sets(f, setname):
    sun.rotation_euler = (math.radians(50), 0, math.radians(-25))
    for o_ in FXG.children_recursive: o_.hide_render = True
    set_haze(setname)
    if setname in ANIM: ANIM[setname](f)
