# ================================================================== THE WHEEL STAGE ('stage': two card wheels + the VS split) ==================================================================
SET_X['stage'] = 0; SG = grp('set_stage', (0, 0, 0)); SETS['stage'] = SG
SET_LOOK['stage'] = ('#0a0a18', 0.35, 0.25, (0.7, 0.7, 1.0))
obj('gfloor', g_plane(14, 10), mat_toon('#14142a', 0.35, 0.5), (0, 0.001, 0), (-P2, 0, 0), SG, ink=0)
obj('gfloorR', g_plane(7, 10), mat_toon('#3a0d18', 0.35, 0.5), (-3.5, 0.003, 0), (-P2, 0, 0), SG, ink=0)
obj('gfloorB', g_plane(7, 10), mat_toon('#0d1f3e', 0.35, 0.5), (3.5, 0.003, 0), (-P2, 0, 0), SG, ink=0)
obj('gwall', g_box(14, 7, 0.2), mat_toon('#0c0c1c', 0.6, 0.1), (0, 3.5, -4.2), parent=SG, ink=0)
obj('gsplit', g_box(0.05, 7, 0.05), mat_emit('#ffffff', 2.0), (0, 3.5, -4.08), (0, 0, -0.18), SG, ink=0)
WHEELS = {}
def wheel(key, x, col, kinds):
    G = grp('gwheel' + key, (x, 2.35, -3.6), parent=SG)
    obj('gwpost', g_box(0.16, 2.35, 0.16), mat_toon('#2a2a3a'), (0, -1.18, -0.2), parent=G, ink=0.004)
    D_ = grp('gwdisc' + key, (0, 0, 0), parent=G)
    obj('gwd', g_cyl(1.45, 1.45, 0.1, 48), mat_toon('#16162a', 0.3, 0.5), (0, 0, 0), (P2, 0, 0), D_, ink=0.006)
    obj('gwrim', g_torus(1.45, 0.05, 48, 8), mat_emit(col, 2.2), (0, 0, 0.04), parent=D_, ink=0)
    cards = []
    for i, k in enumerate(kinds):
        a = P2 + i * 2 * math.pi / len(kinds)
        c = grp('gwc' + key, (1.0 * math.cos(a), 1.0 * math.sin(a), 0.07), (0, 0, a - P2), D_)
        obj('gwcp', g_plane(0.5, 0.7), mat_tex('card_' + k, unlit=True), (0, 0, 0), parent=c, ink=0.003, shadow=False); cards.append(c)
    obj('gwhub', g_cyl(0.18, 0.18, 0.14, 24), mat_toon(col, 0.3, 0.4), (0, 0, 0.08), (P2, 0, 0), D_, ink=0.004)
    obj('gwptr', g_cone(0.13, 0.3, 3), mat_emit('#ffffff', 2.5), (0, 1.62, 0.12), (math.pi, 0, 0), G, ink=0.004)
    WHEELS[key] = {'g': G, 'd': D_, 'cards': cards}
wheel('R', -1.75, '#ff3b3b', ['blink', 'vent', 'knock', 'lamp', 'tooth', 'static'])
wheel('B', 1.75, '#3fa8ff', ['bob', 'moth', 'ned', 'knight', 'dog', 'cat'])
obj('glblR', g_plane(1.7, 0.5), mat_tex('lbl_hunt', alpha=True, unlit=True), (-1.75, 4.35, -3.55), parent=SG, ink=0, shadow=False)
obj('glblB', g_plane(1.7, 0.5), mat_tex('lbl_save', alpha=True, unlit=True), (1.75, 4.35, -3.55), parent=SG, ink=0, shadow=False)
VSB = grp('gvs', (0, 1.25, 0.2), parent=SG)
obj('gvsp', g_plane(0.9, 0.9), mat_tex('vs', alpha=True, unlit=True), (0, 0, 0), parent=VSB, ink=0, shadow=False)
PLATF = []
for x_, col in ((-1.6, '#ff3b3b'), (1.6, '#3fa8ff')):
    obj('gplat', g_cyl(0.85, 0.9, 0.12, 40), mat_toon('#1a1a26', 0.3, 0.5), (x_, 0.06, -0.6), parent=SG, ink=0.006)
    PLATF.append(obj('gplring', g_torus(0.87, 0.03, 48, 6), mat_emit(col, 2.5), (x_, 0.12, -0.6), (P2, 0, 0), SG, ink=0))
STAGEL = [lamp(SG, -2.2, 2.6, 0.8, 260, (1.0, 0.25, 0.25), 0.6), lamp(SG, 2.2, 2.6, 0.8, 260, (0.25, 0.55, 1.0), 0.6), lamp(SG, 0, 4.5, 2.5, 60, (0.8, 0.8, 1.0), 2.0)]
def anim_stage(f):
    for k, W_ in WHEELS.items():
        W_['d'].rotation_euler = (0, 0, math.radians(FXS.get('wheel' + k, 0.0)))
        win = FXS.get('win' + k, 0.0)
        for i, c in enumerate(W_['cards']):
            s_ = 1.0 + (0.55 * win if i == 0 else 0.0); c.scale = (s_, s_, s_); c.location.z = 0.07 + (0.25 * win if i == 0 else 0)
    v = FXS.get('vs', 0.0); show(VSB, v > 0.01); VSB.scale = (max(0.001, v),) * 3; VSB.rotation_euler = (0, 0, math.radians(8 * math.sin(f * 0.2)))
ANIM['stage'] = anim_stage

# ================================================================== THE HOUSE ('house': bedroom x -3..3, z -3..3; door in the right wall; hallway x 3..12) ==================================================================
SET_X['house'] = 120; HS = grp('set_house', (120, 0, 0)); SETS['house'] = HS
SET_LOOK['house'] = ('#0e1630', 0.4, 0.3, (0.6, 0.7, 1.0))
BOARDS = mat_tex('boards', rep=(4, 4))
obj('hfloor', g_plane(6.2, 7), BOARDS, (0, 0.001, 0.5), (-P2, 0, 0), HS, ink=0)
SW = mat_tex('starwall', rep=(3, 1.5))
# back wall z=-3 with a window x -1.0..0.4, y 1.0..2.2
for (x0, x1, y0, y1) in ((-3.1, -1.0, 0, 3.0), (0.4, 3.1, 0, 3.0), (-1.0, 0.4, 0, 1.0), (-1.0, 0.4, 2.2, 3.0)):
    obj('hwB', g_box(x1 - x0, y1 - y0, 0.2), SW, ((x0 + x1) / 2, (y0 + y1) / 2, -3.1), parent=HS, ink=0.004)
obj('hwL', g_box(0.2, 3.0, 7), SW, (-3.1, 1.5, 0.5), parent=HS, ink=0.004)
# right wall x=3 with the bedroom door gap z -0.5..0.5, y 0..2.2
for (z0, z1, y0, y1) in ((-3.1, -0.5, 0, 3.0), (0.5, 4.0, 0, 3.0), (-0.5, 0.5, 2.2, 3.0)):
    obj('hwR', g_box(0.2, y1 - y0, z1 - z0), SW, (3.1, (y0 + y1) / 2, (z0 + z1) / 2), parent=HS, ink=0.004)
obj('NOCEILh', g_plane(6.4, 7.2), mat_toon('#1a2244'), (0, 3.0, 0.5), (P2, 0, 0), HS, ink=0)
WF = mat_toon('#e8e0d0', 0.5, 0.2)
obj('hdframe', beams([((3.0, 0, -0.52), (3.0, 2.22, -0.52)), ((3.0, 0, 0.52), (3.0, 2.22, 0.52)), ((3.0, 2.22, -0.52), (3.0, 2.22, 0.52))], 0.05), WF, parent=HS, ink=0.004)
DOOR = grp('hdoor', (2.98, 0, -0.5), parent=HS)     # hinged at z=-0.5, swings into the bedroom
obj('hdoorp', g_rbox(0.06, 2.15, 0.98, 0.02, 2), mat_toon('#d8cbb4', 0.6, 0.1), (0, 1.08, 0.49), parent=DOOR, ink=0.005)
obj('hknob', g_sphere(0.04, 10, 8), mat_toon('#d8b04a', 0.3, 0.6), (-0.06, 1.0, 0.85), parent=DOOR, ink=0.002, smooth=True)
obj('hwinframe', beams([((-1.0, 1.0, -2.98), (0.4, 1.0, -2.98)), ((-1.0, 2.2, -2.98), (0.4, 2.2, -2.98)), ((-1.0, 1.0, -2.98), (-1.0, 2.2, -2.98)), ((0.4, 1.0, -2.98), (0.4, 2.2, -2.98)), ((-0.3, 1.0, -2.98), (-0.3, 2.2, -2.98))], 0.04), WF, parent=HS, ink=0.004)
obj('hsky', g_plane(6, 3), mat_tex('nightsky', unlit=True), (-0.3, 1.6, -5.0), parent=HS, ink=0)
for s_, x_ in ((-1, -1.15), (1, 0.55)): obj('hcurt', g_rbox(0.34, 1.5, 0.06, 0.02, 1), mat_toon('#3f5aa8', 0.7, 0.1), (x_, 1.75, -2.9), parent=HS, ink=0.004)
# the bed: along the left wall, head at the back; open underneath (y 0..0.5) for Bob
BED = grp('hbed', (-2.3, 0, -1.4), parent=HS)
BW = mat_toon('#6a4a8a', 0.5, 0.2)
for sx in (-0.52, 0.52):
    for sz in (-0.98, 0.98): obj('hbleg', g_box(0.09, 0.5, 0.09), BW, (sx, 0.25, sz), parent=BED, ink=0.003, share='hbleg')
obj('hbframe', g_rbox(1.16, 0.14, 2.06, 0.03, 2), BW, (0, 0.55, 0), parent=BED, ink=0.006)
obj('hbmat', g_rbox(1.08, 0.18, 1.98, 0.06, 2), mat_toon('#f4efe6'), (0, 0.71, 0), parent=BED, ink=0.005)
obj('hbhead', g_rbox(1.16, 1.25, 0.1, 0.05, 2), BW, (0, 0.62, -1.06), parent=BED, ink=0.006)
obj('hbfoot', g_rbox(1.16, 0.85, 0.1, 0.05, 2), BW, (0, 0.42, 1.06), parent=BED, ink=0.006)
obj('hbpil', g_rbox(0.7, 0.16, 0.36, 0.07, 2), mat_toon('#ffffff'), (0, 0.86, -0.76), parent=BED, ink=0.004)
QUILT = grp('hquilt', (0, 0, 0), parent=BED)
obj('hbq', g_rbox(1.18, 0.1, 1.45, 0.04, 2), mat_toon('#e8a23a', 0.7, 0.1), (0, 0.84, 0.27), parent=QUILT, ink=0.005)
for k in range(4): obj('hbqs', g_box(1.2, 0.102, 0.08), mat_toon('#3f86c9', 0.7, 0.1), (0, 0.84, -0.3 + k * 0.38), parent=QUILT, ink=0, share='hbqs')
obj('hunder', g_plane(1.0, 1.9), mat_toon('#05050a', 0.9, 0.0), (0, 0.004, 0), (-P2, 0, 0), BED, ink=0, shadow=False)   # the dark under the bed
SOCKPILE = grp('hsocks', (-2.45, 0, -1.3), parent=HS)
for k in range(9):
    obj('hsock', g_rbox(0.09, 0.05, 0.24, 0.02, 1), mat_toon(['#f2efe8', '#d8342c', '#3f86c9', '#5cb85c', '#f2c94c'][k % 5]), (0.05 * math.cos(k * 1.7) * 3, 0.03 + 0.03 * (k % 3), 0.06 * math.sin(k * 2.3) * 3), (0, k * 0.8, 0.2 * (k % 2)), SOCKPILE, ink=0.003)
NS = grp('hstand', (-1.35, 0, -2.7), parent=HS)
obj('hnst', g_rbox(0.5, 0.6, 0.42, 0.03, 2), mat_toon('#8a6a9a'), (0, 0.3, 0), parent=NS, ink=0.005)
CLOCK = grp('hclock', (0.0, 0.68, 0.05), (-0.15, 0.25, 0), NS)
obj('hclkb', g_rbox(0.3, 0.16, 0.12, 0.03, 2), mat_toon('#222230'), (0, 0, 0), parent=CLOCK, ink=0.004)
obj('hclkf', g_plane(0.26, 0.13), mat_tex('clock213', unlit=True), (0, 0, 0.062), parent=CLOCK, ink=0, shadow=False)
CLKL = bpy.data.lights.new('clkl', 'POINT'); CLKL.energy = 1.5; CLKL.color = (1.0, 0.15, 0.1); CLKL.shadow_soft_size = 0.05
_cl = bpy.data.objects.new('clkl', CLKL); S.collection.objects.link(_cl); _cl.parent = CLOCK; _cl.location = (0, 0.05, 0.25)
GLASS = obj('hglass', g_cyl(0.045, 0.04, 0.13, 14), mat_fade('#cfe8f5'), (0.17, 0.665, 0.0), parent=NS, ink=0.002)
obj('hrug', g_cyl(0.9, 0.9, 0.012, 40), mat_tex('rug'), (-0.5, 0.006, -0.1), parent=HS, ink=0)
obj('hchest', g_rbox(0.8, 0.5, 0.5, 0.04, 2), mat_toon('#e8b04a'), (1.9, 0.25, -2.6), parent=HS, ink=0.005)
obj('hball', g_sphere(0.13, 14, 10), mat_toon('#e8443c'), (1.2, 0.13, -2.4), parent=HS, ink=0.004, smooth=True)
obj('hposter', g_plane(0.5, 0.75), mat_tex('poster', unlit=True), (1.6, 1.7, -2.99), parent=HS, ink=0.003)
obj('hlampbase', g_cyl(0.18, 0.2, 0.05, 16), mat_toon('#3f86c9'), (2.6, 0.03, 1.8), parent=HS, ink=0.004)
# ---------- hallway x 3..12, z -0.85..0.85 ----------
HW = mat_tex('hallwall', rep=(5, 1))
obj('hhfloor', g_plane(9.4, 1.8), BOARDS, (7.6, 0.001, 0), (-P2, 0, 0), HS, ink=0)
obj('hhrun', g_plane(8.6, 0.7), mat_tex('runner', rep=(1, 1)), (7.6, 0.004, 0), (-P2, 0, P2), HS, ink=0)
obj('hhwN', g_box(9.4, 2.8, 0.15), HW, (7.6, 1.4, -0.95), parent=HS, ink=0.004)
obj('hhwS', g_box(9.4, 2.8, 0.15), HW, (7.6, 1.4, 0.95), parent=HS, ink=0.004)
obj('hhend', g_box(0.15, 2.8, 2.0), HW, (12.3, 1.4, 0), parent=HS, ink=0.004)
obj('NOCEILhh', g_box(9.4, 0.1, 2.0), mat_toon('#241c30'), (7.6, 2.8, 0), parent=HS, ink=0)
for k, x_ in enumerate((5.2, 8.4)):
    for zs in (-0.87, 0.87):
        obj('hhdoor', g_rbox(0.95, 2.05, 0.05, 0.02, 2), mat_toon('#5a3a2a'), (x_ + 0.7 * k * (zs > 0), 1.03, zs), parent=HS, ink=0.004)
for x_ in (4.5, 7.0, 9.6):
    obj('hhframe', g_box(0.5, 0.6, 0.03), mat_toon('#d8b04a'), (x_, 1.65, -0.86), parent=HS, ink=0.003)
    obj('hhpic', g_plane(0.4, 0.5), mat_toon('#3a4a6a'), (x_, 1.65, -0.84), parent=HS, ink=0)
obj('hhwin', g_plane(0.7, 0.9), mat_tex('nightsky', unlit=True), (12.21, 1.6, 0), (0, -P2, 0), HS, ink=0.004)
obj('hhnl', g_sphere(0.06, 10, 8), mat_emit('#ffd27a', 4), (12.18, 0.35, 0.6), parent=HS, ink=0)
HOUSEL = [lamp(HS, -0.3, 1.8, -2.4, 90, (0.55, 0.65, 1.0), 1.0), lamp(HS, 0.5, 2.7, 1.5, 35, (0.6, 0.7, 1.0), 1.5), lamp(HS, 11.6, 0.5, 0.5, 30, (1.0, 0.75, 0.4), 0.2),
          lamp(HS, 7.5, 2.6, 0.0, 30, (0.55, 0.6, 0.95), 1.0), lamp(HS, 4.0, 2.6, 0.0, 22, (0.55, 0.6, 0.95), 1.0)]
def anim_house(f):
    DOOR.rotation_euler = (0, math.radians(-100 * FXS.get('door', 0.0)), 0)       # opens into the bedroom
    q = FXS.get('covers', 0.0); QUILT.location = (0, 0.2 * q, -0.06 * q)
    sh = FXS.get('bedshake', 0.0); BED.location = (-2.3 + 0.02 * sh * math.sin(f * 2.1), 0.03 * sh * abs(math.sin(f * 1.7)), -1.4)
    GLASS.hide_render = FXS.get('noglass', 0) > 0.5
ANIM['house'] = anim_house

# ================================================================== BOB, THE SOCK, BURP PUFF, FLOATING CARDS (world space) ==================================================================
BOB = make_bob('bob', size=0.62)
SOCK = grp('wsock', (0, 0, 0))
obj('wsk', g_rbox(0.1, 0.06, 0.28, 0.03, 1), mat_toon('#3f86c9'), (0, 0.03, 0), parent=SOCK, ink=0.003)
obj('wsks', g_box(0.104, 0.064, 0.05), mat_toon('#f2efe8'), (0, 0.03, -0.1), parent=SOCK, ink=0)
obj('wskt', g_box(0.104, 0.064, 0.05), mat_toon('#f2efe8'), (0, 0.03, 0.04), parent=SOCK, ink=0)
BURP = puff_pool(None, 6, '#d8ccf0')
HCARDS = {}
for tx, w, h in (('name_blink', 1.6, 0.4), ('name_bob', 1.6, 0.4), ('y2019', 1.0, 0.5), ('black', 1.0, 1.0), ('black2', 1.0, 1.0)):
    G = grp('card_' + tx, (0, 0, 0)); obj('cardp_' + tx, g_plane(w, h), mat_tex(tx, alpha=tx != 'black', unlit=True), (0, 0, 0), parent=G, ink=0, shadow=False); HCARDS[tx] = G
def anim_world(f):
    t = f / 30.0; b = FXS.get('bob')
    show(BOB['root'], b is not None)
    if b is not None:
        BOB['root'].location = (b['x'], b.get('y', 0.0), b['z']); BOB['root'].rotation_euler = (0, math.radians(b.get('yaw', 0)), 0)
        s_ = b.get('size', 1.0); BOB['root'].scale = (s_, s_, s_)
        pose_bob(BOB, t, b.get('jaw', 0), b.get('look', 0), b.get('reach', 0), b.get('squash', 0), b.get('blink', 0), b.get('chew', 0))
    sk = FXS.get('sock'); show(SOCK, sk is not None)
    if sk: SOCK.location = tuple(sk['pos']); SOCK.rotation_euler = (0, math.radians(sk.get('yaw', 0)), math.radians(sk.get('roll', 0)))
    bp = FXS.get('burp'); run_steam(BURP, bp['pos'] if bp else (0, 0, 0), f, bp is not None, (0.0, 0.25), 0.07, 0.35, 0.7, 0.05)
    on = {c['tex']: c for c in FXS.get('cards', [])}
    for tx, G in HCARDS.items():
        c = on.get(tx); show(G, c is not None)
        if c is None: continue
        G.location = tuple(c['pos']); s_ = max(0.001, c.get('s', 1.0)); G.scale = (s_, s_, s_)
        G.rotation_mode = 'ZXY'; G.rotation_euler = (math.radians(c.get('pitch', 0)), math.radians(c.get('yaw', 0)), math.radians(c.get('roll', 0)))
