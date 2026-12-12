# ================================================================== KID'S BEDROOM ('room', night) ==================================================================
SET_X['room'] = 0; RM = grp('set_room', (0, 0, 0)); SETS['room'] = RM
SET_LOOK['room'] = ('#22305a', 0.45, 0.5, (0.7, 0.8, 1.0))
obj('rfloor', g_plane(7.5, 7), mat_tex('wood', rep=(3, 3)), (0, 0.001, 0.4), (-P2, 0, 0), RM, ink=0)
KW = mat_tex('kidwall', rep=(3, 1))
# back wall (z = -3) with a window hole x 0.4..1.8, y 0.9..2.3
for (x0, x1, y0, y1) in ((-3.75, 0.4, 0, 3.2), (1.8, 3.75, 0, 3.2), (0.4, 1.8, 0, 0.9), (0.4, 1.8, 2.3, 3.2)):
    obj('rwB', g_box(x1 - x0, y1 - y0, 0.2), KW, ((x0 + x1) / 2, (y0 + y1) / 2, -3.1), parent=RM, ink=0.004)
obj('rwL', g_plane(7, 3.2), KW, (-3.75, 1.6, 0.4), (0, P2, 0), RM, ink=0)
obj('rwR', g_plane(7, 3.2), KW, (3.75, 1.6, 0.4), (0, -P2, 0), RM, ink=0)
obj('NOCEILr', g_plane(7.5, 7), mat_toon('#2c3a62'), (0, 3.2, 0.4), (P2, 0, 0), RM, ink=0)
WOODF = mat_toon('#f4efe6', 0.5, 0.2)
obj('rwinframe', beams([((0.4, 0.9, -2.98), (1.8, 0.9, -2.98)), ((0.4, 2.3, -2.98), (1.8, 2.3, -2.98)), ((0.4, 0.9, -2.98), (0.4, 2.3, -2.98)), ((1.8, 0.9, -2.98), (1.8, 2.3, -2.98))], 0.05), WOODF, parent=RM, ink=0.004)
obj('rsill', g_box(1.6, 0.07, 0.3), WOODF, (1.1, 0.88, -2.9), parent=RM, ink=0.004)
CASE = []
for s_, hx in ((-1, 0.42), (1, 1.78)):   # two casement panes, hinged on the outer edges, swing inward
    hg = grp('rcase', (hx, 0.9, -3.0), (0, 0, 0), RM); CASE.append((hg, s_))
    obj('rcf', beams([((0, 0, 0), (-s_ * 0.68, 0, 0)), ((0, 1.4, 0), (-s_ * 0.68, 1.4, 0)), ((-s_ * 0.68, 0, 0), (-s_ * 0.68, 1.4, 0))], 0.03), WOODF, parent=hg, ink=0.003)
    g_ = mat_fade('#cfe0f5'); set_alpha(g_, 0.18); obj('rcg', g_plane(0.66, 1.38), g_, (-s_ * 0.34, 0.7, 0), parent=hg, ink=0)
CURT = []
for s_, x_ in ((-1, 0.25), (1, 1.95)):
    c_ = grp('rcurt', (x_, 2.45, -2.9), (0, 0, 0), RM); CURT.append(c_)
    obj('rcm', g_rbox(0.4, 1.7, 0.06, 0.02, 1), mat_toon('#e8b04a', 0.7, 0.1), (0, -0.85, 0), parent=c_, ink=0.004)
obj('rrod', g_cyl(0.025, 0.025, 2.2, 8), mat_toon('#5a3420'), (1.1, 2.48, -2.88), (0, 0, P2), RM, ink=0.002)
obj('rsky', g_plane(9, 4.5), mat_tex('skyline', unlit=True), (1.1, 1.8, -7.0), parent=RM, ink=0)
obj('rledge', g_box(3, 0.12, 1.2), mat_toon('#8a8f9c'), (1.1, 0.7, -3.8), parent=RM, ink=0.004)
# bed, desk, lamp, rug, toy chest, poster
bed = grp('rbed', (-2.3, 0, -1.6), parent=RM)
obj('rbf', g_rbox(1.2, 0.35, 2.1, 0.05, 2), mat_toon('#7a4f2a'), (0, 0.25, 0), parent=bed, ink=0.006)
obj('rbm', g_rbox(1.1, 0.18, 2.0, 0.06, 2), mat_toon('#f4efe6'), (0, 0.5, 0), parent=bed, ink=0.005)
obj('rbq', g_rbox(1.14, 0.12, 1.3, 0.06, 2), mat_toon('#3f86c9'), (0, 0.62, 0.35), parent=bed, ink=0.005)
obj('rbp', g_rbox(0.7, 0.16, 0.35, 0.07, 2), mat_toon('#ffffff'), (0, 0.66, -0.75), parent=bed, ink=0.004)
obj('rbh', g_rbox(1.2, 0.9, 0.08, 0.04, 2), mat_toon('#7a4f2a'), (0, 0.6, -1.05), parent=bed, ink=0.005)
dk = grp('rdesk', (2.7, 0, -1.2), (0, -P2, 0), RM)
obj('rdt', g_rbox(1.3, 0.06, 0.6, 0.02, 2), mat_toon('#e8dcc4'), (0, 0.74, 0), parent=dk, ink=0.005)
for sx in (-0.58, 0.58):
    for sz in (-0.25, 0.25): obj('rdl', g_box(0.05, 0.72, 0.05), mat_toon('#5a3420'), (sx, 0.36, sz), parent=dk, ink=0.003)
obj('rlampb', g_cyl(0.1, 0.12, 0.04, 14), mat_toon('#d8342c'), (0.4, 0.79, -0.1), parent=dk, ink=0.003)
obj('rlampa', g_cyl(0.015, 0.015, 0.4, 6), mat_toon('#d8342c'), (0.4, 1.0, -0.1), parent=dk, ink=0.002)
obj('rlamps', g_cyl(0.08, 0.16, 0.16, 14, caps=False), mat_toon('#f2d27a'), (0.4, 1.22, -0.1), parent=dk, ink=0.003)
obj('rbook', g_box(0.3, 0.05, 0.22), mat_toon('#3f9a5b'), (-0.2, 0.8, 0), parent=dk, ink=0.002)
obj('rrug', g_cyl(1.3, 1.3, 0.01, 32), mat_toon('#c95a6a'), (0, 0.006, 0.2), parent=RM, ink=0)
obj('rtoy', g_rbox(0.8, 0.5, 0.5, 0.04, 2), mat_toon('#f2c94c'), (-3.1, 0.25, 0.9), parent=RM, ink=0.005)
obj('rball', g_sphere(0.14, 14, 10), mat_toon('#e8443c'), (-2.6, 0.14, 1.5), parent=RM, ink=0.004, smooth=True)
obj('rposter', g_plane(0.6, 0.9), mat_tex('poster', unlit=True), (-3.73, 1.8, -0.6), (0, P2, 0), RM, ink=0.003)
ROOML = [lamp(RM, 3.0, 1.4, -1.6, 35, (1.0, 0.8, 0.5), 0.3), lamp(RM, 1.1, 2.2, -4.5, 120, (0.6, 0.7, 1.0), 1.0), lamp(RM, -1, 2.9, 1.5, 40, (0.8, 0.85, 1.0), 1.5)]
def anim_room(f):
    w = FXS.get('win', 0.0); wind = FXS.get('wind', 0.0)
    for hg, s_ in CASE: hg.rotation_euler = (0, s_ * math.radians(75) * w + s_ * 0.06 * wind * math.sin(f * 0.4), 0)
    for k, c_ in enumerate(CURT): c_.rotation_euler = (0.25 * wind * (0.6 + 0.4 * math.sin(f * 0.23 + k)), 0, 0.05 * wind * math.sin(f * 0.31 + k * 2))
ANIM['room'] = anim_room

# ================================================================== 1977 NEW YORK STREET ('street', night; 'day' look by fx) ==================================================================
SET_X['street'] = 120; ST = grp('set_street', (120, 0, 0)); SETS['street'] = ST
SET_LOOK['street'] = ('#1c2448', 0.4, 0.35, (0.65, 0.75, 1.0))
obj('swalk', g_plane(24, 2.4), mat_tex('walk', rep=(12, 1.2)), (0, 0.002, 1.0), (-P2, 0, 0), ST, ink=0)
obj('sroad', g_plane(30, 10), mat_tex('asphalt', rep=(8, 3)), (0, 0.0, 7.2), (-P2, 0, 0), ST, ink=0)
obj('scurb', g_box(24, 0.14, 0.2), mat_toon('#a8a39a'), (0, 0.07, 2.2), parent=ST, ink=0.004)
for k in range(12): obj('sdash', g_box(1.2, 0.01, 0.12), mat_toon('#f2d14a'), (-11 + k * 2.2, 0.005, 7.0), parent=ST, ink=0, share='sdash')
obj('sfac', g_box(24, 9, 0.3), mat_tex('brick', rep=(10, 4)), (0, 4.5, -0.35), parent=ST, ink=0.006)
obj('sfacband', g_box(24, 0.3, 0.45), mat_toon('#c9b89a'), (0, 1.25, -0.25), parent=ST, ink=0.004)
obj('sfacband2', g_box(24, 0.25, 0.45), mat_toon('#c9b89a'), (0, 8.8, -0.25), parent=ST, ink=0.004)
obj('sfar', g_plane(40, 14), mat_tex('skyline', unlit=True), (0, 6, 22), (0, math.pi, 0), ST, ink=0)
WINS = []; WIN_ON = mat_emit('#ffd27a', 1.6); WIN_OFF = mat_toon('#1e2238', 0.4, 0.3)
for row, y_ in enumerate((2.7, 4.6, 6.5)):
    for col in range(13):
        x_ = -9.6 + col * 1.6
        if abs(x_ - 3.2) < 0.7 and row == 0: continue
        obj('swinf', g_box(0.86, 1.16, 0.06), mat_toon('#e8dcc4'), (x_, y_, -0.18), parent=ST, ink=0.003, share='swinf')
        WINS.append((obj('swin', g_plane(0.72, 1.0), WIN_ON, (x_, y_, -0.14), parent=ST, ink=0), (row * 13 + col) * 7 % 37))
# David's building door + stoop (x 3.2)
obj('sdoor', g_rbox(1.0, 2.1, 0.12, 0.03, 2), mat_toon('#5a2f1e'), (3.2, 1.05 + 0.6, -0.17), parent=ST, ink=0.005)
obj('sdoorw', g_plane(0.5, 0.5), mat_emit('#ffd27a', 0.8), (3.2, 2.3, -0.1), parent=ST, ink=0)
obj('sknob', g_sphere(0.04, 8, 6), mat_toon('#e5c158', 0.3, 0.6), (3.55, 1.6, -0.1), parent=ST, ink=0)
for k in range(3): obj('sstep', g_box(1.6, 0.2, 0.3), mat_toon('#b8ab92'), (3.2, 0.1 + k * 0.2, 0.75 - k * 0.3), parent=ST, ink=0.004)
obj('slanding', g_box(1.6, 0.6, 0.3), mat_toon('#b8ab92'), (3.2, 0.3, 0.0), parent=ST, ink=0.004)
for sx in (-0.82, 0.82): obj('srail', beams([((3.2 + sx, 0.9, 0.95), (3.2 + sx, 1.5, 0.05))], 0.025), mat_toon('#1e1e24'), parent=ST, ink=0.002)
# street lamps
STL = []
for x_ in (-7.5, -3.6, 5.6):
    obj('slp', g_cyl(0.06, 0.08, 4.2, 10), mat_toon('#2c3a3a'), (x_, 2.1, 1.95), parent=ST, ink=0.004)
    obj('slarm', g_box(0.7, 0.06, 0.06), mat_toon('#2c3a3a'), (x_, 4.2, 2.2), (0, P2, 0), ST, ink=0.003)
    obj('slh', g_rbox(0.4, 0.14, 0.24, 0.04, 2), mat_toon('#2c3a3a'), (x_, 4.15, 2.55), parent=ST, ink=0.003)
    obj('slg', g_box(0.3, 0.03, 0.18), mat_emit('#ffd98a', 6), (x_, 4.07, 2.55), parent=ST, ink=0)
    STL.append(spot(ST, (x_, 4.0, 2.55), (0, 0, 0), 900, (1.0, 0.82, 0.55), 1.4, 0.6))
for lo in STL: lo.rotation_euler = (-P2 + 0.0, 0, 0)
def car(name, x_, col, l=4.2, z_=3.1, galaxie=False):
    G = grp(name, (x_, 0, z_), parent=ST); M_ = mat_toon(col, 0.35, 0.45)
    obj(name + 'b', g_rbox(l, 0.62, 1.7, 0.14, 3), M_, (0, 0.55, 0), parent=G, ink=0.008)
    obj(name + 'c', g_rbox(l * 0.5, 0.5, 1.5, 0.12, 3), M_, (-0.15, 1.08, 0), parent=G, ink=0.008)
    obj(name + 'w', g_box(l * 0.48, 0.38, 1.52), mat_toon('#2b3550', 0.2, 0.6), (-0.15, 1.1, 0), parent=G, ink=0)
    obj(name + 'ch', g_box(l + 0.06, 0.1, 1.74), mat_toon('#d8d8dc', 0.2, 0.8), (0, 0.4, 0), parent=G, ink=0.003)
    for sx in (-l * 0.32, l * 0.32):
        for sz in (-0.78, 0.78): obj(name + 'wh', g_cyl(0.3, 0.3, 0.2, 16), mat_toon('#16161a'), (sx, 0.3, sz), (P2, 0, 0), G, ink=0.004, share='cwh')
    for sz in (-0.55, 0.55): obj(name + 'hl', g_cyl(0.11, 0.11, 0.05, 12), mat_emit('#fff3c8', 1.2), (l / 2 + 0.01, 0.62, sz), (0, 0, P2), G, ink=0, share='chl')
    return G
GALAXIE = car('galaxie', -1.6, '#e8dcb8', 4.6, galaxie=True)
car('car2', -7.4, '#3f7a5a'); car('car3', 4.9, '#8a2a34', 4.0); car('car4', 10.2, '#c9852e')
hyd = grp('shyd', (4.3, 0, 1.85), parent=ST)
obj('shy', g_cyl(0.13, 0.15, 0.6, 14), mat_toon('#d8342c'), (0, 0.3, 0), parent=hyd, ink=0.005)
obj('shyt', g_sphere(0.14, 12, 8), mat_toon('#d8342c'), (0, 0.6, 0), parent=hyd, ink=0.004, smooth=True)
obj('shyn', g_cyl(0.05, 0.05, 0.36, 8), mat_toon('#d8342c'), (0, 0.38, 0), (0, 0, P2), hyd, ink=0.003)
nb = grp('snewsbox', (-3.4, 0, 1.55), parent=ST)
obj('snb', g_rbox(0.5, 0.9, 0.45, 0.04, 2), mat_toon('#2f6ab0'), (0, 0.45, 0), parent=nb, ink=0.005)
obj('snbw', g_plane(0.38, 0.3), mat_tex('news1', unlit=True), (0, 0.72, 0.23), parent=nb, ink=0)
mb = grp('smailbox', (5.6, 0, 1.55), parent=ST)
obj('smb', g_rbox(0.5, 0.85, 0.45, 0.04, 2), mat_toon('#2c4a8a'), (0, 0.55, 0), parent=mb, ink=0.005)
obj('smbt', g_cyl(0.25, 0.25, 0.45, 16), mat_toon('#2c4a8a'), (0, 0.98, 0), (P2, 0, 0), mb, ink=0.004)
obj('scan', g_cyl(0.25, 0.22, 0.75, 14), mat_toon('#6a6f78', 0.4, 0.5), (-5.0, 0.37, 1.5), parent=ST, ink=0.005)
SHADOW = obj('shadowman', g_plane(1.3, 2.6), mat_tex('shadowman', alpha=True, unlit=True), (0, 1.9, -0.18), parent=ST, ink=0, shadow=False)
def anim_street(f):
    day = FXS.get('day', 0.0); lo_ = FXS.get('lightsout', 0.0)
    for o_, k in WINS:
        on = (k / 37.0) >= lo_ and day < 0.5; o_.active_material = WIN_ON if on else WIN_OFF
    for L_ in STL: L_.data.energy = 0 if day > 0.5 else 900
    if day > 0.5:
        bg.inputs[0].default_value = hexc('#bcd8f0'); bg.inputs[1].default_value = 0.9; sun.data.energy = 2.6; sun.data.color = (1.0, 0.95, 0.86)
    sh = FXS.get('shadow')
    SHADOW.hide_render = sh is None
    if sh is not None: SHADOW.location = (sh, 1.9 + 0.05 * math.sin(f * 0.5), -0.18)
ANIM['street'] = anim_street

# ================================================================== POLICE OFFICE / PSYCHIATRIST / HOSPITAL + CELL ('office') ==================================================================
SET_X['office'] = 240; OF = grp('set_office', (240, 0, 0)); SETS['office'] = OF
SET_LOOK['office'] = ('#e8e0d0', 0.6, 0.9, (1.0, 0.92, 0.8))
obj('ofloor', g_plane(18, 8), mat_tex('lino', rep=(9, 4)), (2, 0.001, -0.5), (-P2, 0, 0), OF, ink=0)
OW = mat_tex('offwall', rep=(6, 1))
obj('owB', g_plane(18, 3.4), OW, (2, 1.7, -4.0), parent=OF, ink=0)
obj('owL', g_plane(8, 3.4), OW, (-7, 1.7, -0.5), (0, P2, 0), OF, ink=0)
obj('NOCEILo', g_plane(18, 8), mat_toon('#efe9dc'), (2, 3.4, -0.5), (P2, 0, 0), OF, ink=0)
# police corner
pdk = grp('pdesk', (-3.4, 0, -1.7), parent=OF)
obj('pdt', g_rbox(1.8, 0.08, 0.9, 0.03, 2), mat_toon('#6a5a48'), (0, 0.76, 0), parent=pdk, ink=0.006)
obj('pdb', g_rbox(0.5, 0.72, 0.85, 0.03, 2), mat_toon('#5a4a3a'), (0.62, 0.36, 0), parent=pdk, ink=0.005)
obj('pdb2', g_rbox(0.5, 0.72, 0.85, 0.03, 2), mat_toon('#5a4a3a'), (-0.62, 0.36, 0), parent=pdk, ink=0.005)
obj('ptw', g_rbox(0.45, 0.16, 0.36, 0.04, 2), mat_toon('#2c3a3a'), (-0.3, 0.88, 0.05), parent=pdk, ink=0.004)
obj('ptwp', g_plane(0.3, 0.3), mat_toon('#f4efe2'), (-0.3, 1.05, -0.1), (-0.3, 0, 0), pdk, ink=0.002)
obj('pmug', g_cyl(0.05, 0.05, 0.11, 10), mat_toon('#f4efe6'), (0.55, 0.86, 0.15), parent=pdk, ink=0.002)
obj('pstack', g_box(0.32, 0.12, 0.24), mat_toon('#f1ecdf'), (0.25, 0.86, -0.15), parent=pdk, ink=0.003)
obj('plamp', g_cyl(0.07, 0.16, 0.14, 14, caps=False), mat_toon('#3f7a5a'), (0.7, 1.15, -0.25), parent=pdk, ink=0.003)
obj('plampa', g_cyl(0.015, 0.015, 0.36, 6), mat_toon('#2b2a33'), (0.7, 0.96, -0.25), parent=pdk, ink=0.002)
BOARD = grp('pboard', (-3.4, 1.85, -3.93), parent=OF)
obj('pbf', g_box(2.6, 1.7, 0.05), mat_toon('#a8794a'), (0, 0, 0), parent=BOARD, ink=0.005)
obj('pbm', g_plane(2.4, 1.5), mat_tex('map', unlit=True), (0, 0, 0.03), parent=BOARD, ink=0)
PINS = []
for k, (u, v) in enumerate(((0.32, 0.6), (0.4, 0.38), (-0.5, 0.2), (0.6, -0.1), (-0.2, -0.35), (0.1, 0.05), (-0.62, 0.45), (0.75, 0.3), (-0.05, 0.42), (0.45, -0.38), (-0.4, -0.15), (0.2, -0.5), (-0.75, -0.3))):
    PINS.append(obj('ppin', g_sphere(0.04, 8, 6), mat_toon('#16161a' if k < 6 else '#d8342c', 0.3, 0.5), (u * 1.1, v * 1.25, 0.07), parent=BOARD, ink=0.002))
obj('pcab', g_rbox(0.6, 1.4, 0.6, 0.03, 2), mat_toon('#8a8f9c', 0.35, 0.5), (-5.8, 0.7, -3.5), parent=OF, ink=0.006)
for k in range(3): obj('pcabh', g_box(0.2, 0.04, 0.04), mat_toon('#d8d8dc'), (-5.8, 0.35 + k * 0.42, -3.19), parent=OF, ink=0.002)
obj('pwin', g_plane(1.4, 1.1), mat_emit('#2c3a6a', 0.6), (-1.2, 2.0, -3.98), parent=OF, ink=0)
for k in range(9): obj('pblind', g_box(1.44, 0.03, 0.04), mat_toon('#e8dcc4'), (-1.2, 1.5 + k * 0.12, -3.95), parent=OF, ink=0.001, share='pblind')
obj('pchair', g_rbox(0.5, 0.08, 0.5, 0.03, 2), mat_toon('#2b2a33'), (-3.4, 0.48, -2.6), parent=OF, ink=0.004)
# psychiatrist corner
ddk = grp('ddesk', (2.4, 0, -2.0), parent=OF)
obj('ddt', g_rbox(1.7, 0.08, 0.85, 0.03, 2), mat_toon('#5a3420'), (0, 0.76, 0), parent=ddk, ink=0.006)
obj('ddb', g_rbox(1.6, 0.68, 0.7, 0.03, 2), mat_toon('#4a2a18'), (0, 0.36, -0.05), parent=ddk, ink=0.005)
obj('ddl', g_cyl(0.08, 0.16, 0.14, 14, caps=False), mat_toon('#3f7a5a'), (-0.6, 1.12, -0.2), parent=ddk, ink=0.003)
obj('ddla', g_cyl(0.015, 0.015, 0.32, 6), mat_toon('#c9a24a'), (-0.6, 0.94, -0.2), parent=ddk, ink=0.002)
obj('ddbk', g_box(0.3, 0.14, 0.22), mat_toon('#8a2a34'), (0.5, 0.87, 0.0), parent=ddk, ink=0.003)
obj('ddpad', g_box(0.3, 0.02, 0.22), mat_toon('#f4efe2'), (0.0, 0.81, 0.15), parent=ddk, ink=0.002)
couch = grp('dcouch', (4.9, 0, -3.0), (0, -0.3, 0), OF)
obj('dcs', g_rbox(2.0, 0.45, 0.85, 0.12, 3), mat_toon('#8a3a2a'), (0, 0.32, 0), parent=couch, ink=0.006)
obj('dcb', g_rbox(2.0, 0.6, 0.25, 0.1, 3), mat_toon('#8a3a2a'), (0, 0.75, -0.32), parent=couch, ink=0.006)
obj('dca', g_rbox(0.3, 0.55, 0.85, 0.1, 3), mat_toon('#7a3022'), (-1.0, 0.5, 0), parent=couch, ink=0.005)
shelf = grp('dshelf', (0.6, 0, -3.75), parent=OF)
obj('dsf', g_box(1.4, 2.2, 0.4), mat_toon('#5a3420'), (0, 1.1, 0), parent=shelf, ink=0.006)
for r_ in range(4):
    for k in range(7): obj('dsb', g_box(0.13, 0.36, 0.28), mat_toon(['#8a2a34', '#2f3d5c', '#3f7a5a', '#c9a24a', '#5a4632'][(r_ * 7 + k) % 5]), (-0.5 + k * 0.16, 0.45 + r_ * 0.5, 0.08), parent=shelf, ink=0.002, share='dsb%d' % ((r_ * 7 + k) % 5))
obj('dchair', g_rbox(0.5, 0.08, 0.5, 0.03, 2), mat_toon('#2b2a33'), (2.4, 0.48, -2.75), parent=OF, ink=0.004)
obj('ddip', g_plane(0.6, 0.4), mat_tex('diploma', unlit=True), (2.4, 2.1, -3.97), parent=OF, ink=0.003)
obj('dplant', g_cyl(0.18, 0.14, 0.4, 12), mat_toon('#c9852e'), (3.6, 0.2, -3.5), parent=OF, ink=0.004)
for k in range(5): obj('dleaf', g_sphere(0.2, 10, 8), mat_toon('#4f9a45'), (3.6 + 0.12 * math.cos(k), 0.6 + 0.12 * (k % 2), -3.5 + 0.12 * math.sin(k)), parent=OF, ink=0.004, smooth=True)
# hospital bed (x 6.6) and the cell (x 8.2..10.4)
hb = grp('hbed', (6.4, 0, -2.4), parent=OF)
obj('hbf', g_box(1.0, 0.08, 2.0), mat_toon('#d8d8dc', 0.3, 0.6), (0, 0.55, 0), parent=hb, ink=0.004)
obj('hbm', g_rbox(0.95, 0.18, 1.95, 0.05, 2), mat_toon('#ffffff'), (0, 0.68, 0), parent=hb, ink=0.004)
obj('hbs', g_rbox(0.98, 0.1, 1.2, 0.05, 2), mat_toon('#9cc3dc'), (0, 0.8, 0.35), parent=hb, ink=0.004)
obj('hbp', g_rbox(0.6, 0.14, 0.32, 0.06, 2), mat_toon('#ffffff'), (0, 0.84, -0.75), parent=hb, ink=0.003)
for sx in (-0.45, 0.45):
    for sz in (-0.9, 0.9): obj('hbl', g_cyl(0.025, 0.025, 0.55, 6), mat_toon('#d8d8dc'), (sx, 0.27, sz), parent=hb, ink=0.002)
obj('hiv', g_cyl(0.015, 0.015, 1.8, 6), mat_toon('#d8d8dc'), (0.7, 0.9, -0.8), parent=hb, ink=0.002)
obj('hivb', g_rbox(0.14, 0.22, 0.05, 0.03, 2), mat_fade('#cfe8f5'), (0.7, 1.7, -0.8), parent=hb, ink=0.002)
obj('ccellw', g_box(2.4, 3.4, 0.2), mat_toon('#8a8f9c', 0.6, 0.1), (9.3, 1.7, -3.9), parent=OF, ink=0.004)
obj('ccot', g_rbox(0.8, 0.1, 1.8, 0.03, 2), mat_toon('#5a6070'), (9.3, 0.45, -2.9), parent=OF, ink=0.004)
obj('ccotb', g_rbox(0.75, 0.08, 1.7, 0.04, 2), mat_toon('#b8b8a8'), (9.3, 0.53, -2.9), parent=OF, ink=0.003)
for k in range(6): obj('cbar', g_cyl(0.017, 0.017, 3.0, 8), mat_toon('#3a3f4a', 0.3, 0.7), (9.1 + k * 0.22, 1.5, -1.4), parent=OF, ink=0.002, share='cbar')
for k in range(10): obj('cbarS', g_cyl(0.017, 0.017, 3.0, 8), mat_toon('#3a3f4a', 0.3, 0.7), (8.1, 1.5, -1.4 - k * 0.25), parent=OF, ink=0.002, share='cbar')
obj('cbart', g_box(2.3, 0.08, 0.08), mat_toon('#3a3f4a'), (9.3, 2.95, -1.4), parent=OF, ink=0.002)
CDOOR = grp('cdoor', (0, 0, 0), parent=OF)
for k in range(4): obj('cdbar', g_cyl(0.017, 0.017, 2.6, 8), mat_toon('#3a3f4a', 0.3, 0.7), (6.89 + k * 0.22, 1.3, -1.32), parent=CDOOR, ink=0.002, share='cbar')
obj('cdbt', g_box(1.0, 0.07, 0.07), mat_toon('#3a3f4a'), (7.32, 2.55, -1.32), parent=CDOOR, ink=0.002)
OFFL = [lamp(OF, -3.4, 3.0, -1.0, 140, (1.0, 0.92, 0.8), 1.2), lamp(OF, 2.6, 3.0, -1.2, 140, (1.0, 0.88, 0.72), 1.2), lamp(OF, 8.4, 3.0, -1.6, 120, (0.85, 0.9, 1.0), 1.2)]
def anim_office(f):
    n = FXS.get('pins', 13)
    for k, p in enumerate(PINS): p.hide_render = k >= n
    CDOOR.location = (2.25 - 0.9 * clamp(FXS.get('bars', 0.0)), 0, 0)   # bars 1 = shut across the gap x 8.2..9.0, 0 = slid open behind the fixed bars
ANIM['office'] = anim_office

# ================================================================== SAM CARR'S YARD, YONKERS ('yard', night; 'day' by fx) ==================================================================
SET_X['yard'] = 360; YD = grp('set_yard', (360, 0, 0)); SETS['yard'] = YD
SET_LOOK['yard'] = ('#1e2a52', 0.5, 0.45, (0.7, 0.78, 1.0))
obj('ygrass', g_plane(16, 12), mat_tex('grass', rep=(6, 5)), (0, 0.001, 0), (-P2, 0, 0), YD, ink=0)
obj('yhouse', g_box(9, 4.5, 0.3), mat_toon('#e8dcc4'), (1.5, 2.25, -4.2), parent=YD, ink=0.008)
for k in range(16): obj('yside', g_box(9, 0.03, 0.05), mat_toon('#cfc2a8'), (1.5, 0.3 + k * 0.27, -4.04), parent=YD, ink=0, share='yside')
obj('yroof', g_box(9.6, 0.4, 1.6), mat_toon('#5a3a2a'), (1.5, 4.6, -3.8), (0.3, 0, 0), YD, ink=0.006)
obj('ydoor', g_rbox(0.95, 2.0, 0.1, 0.03, 2), mat_toon('#3f7a5a'), (3.4, 1.0, -4.0), parent=YD, ink=0.005)
YWIN = []
for x_ in (0.2, 1.6, 5.2):
    obj('ywf', g_box(1.0, 1.1, 0.06), mat_toon('#f4efe6'), (x_, 1.9, -4.02), parent=YD, ink=0.003, share='ywf')
    YWIN.append(obj('ywin', g_plane(0.86, 0.96), mat_emit('#ffd27a', 1.2), (x_, 1.9, -3.98), parent=YD, ink=0))
obj('yapt', g_box(4.5, 12, 3), mat_tex('brick', rep=(3, 6)), (-5.5, 6, -6.5), parent=YD, ink=0.008)
APTW = []
for r_ in range(4):
    for c_ in range(2):
        APTW.append(obj('yaw', g_plane(0.8, 1.1), mat_emit('#ffd27a', 1.4) if (r_, c_) == (2, 1) else mat_toon('#1e2238'), (-6.2 + c_ * 1.4, 3 + r_ * 2.2, -4.98), parent=YD, ink=0.003))
for k in range(25):   # picket fence along z = 3, a gate gap at x -0.6..0.6
    x_ = -6 + k * 0.5
    if abs(x_) < 0.6: continue
    obj('ypk', g_box(0.12, 1.0, 0.05), mat_toon('#f4efe6'), (x_, 0.5, 3.0), parent=YD, ink=0.003, share='ypk')
for y_ in (0.3, 0.8):
    for x0, x1 in ((-6, -0.6), (0.6, 6)): obj('yrail', g_box(x1 - x0, 0.08, 0.04), mat_toon('#f4efe6'), ((x0 + x1) / 2, y_, 2.97), parent=YD, ink=0.002)
dh = grp('ydoghouse', (2.2, 0, -1.8), (0, -0.4, 0), YD)
obj('ydh', g_rbox(1.3, 1.0, 1.3, 0.04, 2), mat_toon('#c95a3a'), (0, 0.5, 0), parent=dh, ink=0.006)
obj('ydr1', g_box(1.0, 0.08, 1.5), mat_toon('#5a3a2a'), (-0.38, 1.25, 0), (0, 0, 0.75), dh, ink=0.005)
obj('ydr2', g_box(1.0, 0.08, 1.5), mat_toon('#5a3a2a'), (0.38, 1.25, 0), (0, 0, -0.75), dh, ink=0.005)
obj('ydhole', g_cyl(0.3, 0.3, 0.02, 20), mat_toon('#1e1a1a'), (0, 0.42, 0.66), (P2, 0, 0), dh, ink=0)
obj('ydsign', g_plane(0.6, 0.19), mat_tex('harveysign', unlit=True), (0, 0.9, 0.67), parent=dh, ink=0.002)
obj('ybowl', g_cyl(0.16, 0.12, 0.08, 16), mat_toon('#d8342c'), (1.3, 0.04, -0.8), parent=YD, ink=0.003)
tree = grp('ytree', (-3.2, 0, -1.5), parent=YD)
obj('ytt', g_cyl(0.18, 0.25, 2.6, 12), mat_toon('#6a4a2a'), (0, 1.3, 0), parent=tree, ink=0.005)
for k in range(7): obj('ytl', g_sphere(0.7, 14, 10), mat_toon(['#3f7a3a', '#4f8a45'][k % 2]), (0.6 * math.cos(k * 0.9), 2.9 + 0.3 * (k % 3), 0.6 * math.sin(k * 0.9)), parent=tree, ink=0.006, smooth=True)
obj('ymoon', g_sphere(0.6, 16, 12), mat_emit('#f6efcf', 2.5), (4.5, 8.5, -12), parent=YD, ink=0)
YARDL = [lamp(YD, 3.4, 2.4, -3.2, 60, (1.0, 0.85, 0.6), 0.4), lamp(YD, 0, 4, 3, 50, (0.7, 0.8, 1.0), 2.0)]
YLEASH = grp('yleash', (0, 0, 0), parent=YD)
def anim_yard(f):
    day = FXS.get('day', 0.0)
    if day > 0.5:
        bg.inputs[0].default_value = hexc('#f6c89a'); bg.inputs[1].default_value = 0.9; sun.data.energy = 2.4; sun.data.color = (1.0, 0.85, 0.65)
    for w_ in YWIN: w_.hide_render = day > 0.5
ANIM['yard'] = anim_yard

# ================================================================== HDOGS + FLOATING HCARDS (world space, any set) ==================================================================
HDOGS = {'harvey': make_dog('harvey', '#1c1a1f', size=0.9, belly='#2a272e'), 'snowy': make_dog('snowy', '#f2efe8', size=0.55, collar='#3f86c9')}
HV_ = HDOGS['harvey']
DEMON = grp('hdemon', (0, 0, 0), parent=HV_['head'])
for sx in (-1, 1):
    obj('hhorn', g_cone(0.05, 0.16, 10), mat_toon('#d8342c', 0.3, 0.4), (sx * 0.1, 0.19, -0.02), (0, 0, -sx * 0.35), DEMON, ink=0.004)
    obj('hglow', g_sphere(0.03, 8, 6), mat_emit('#ff2a1a', 8), (sx * 0.082, 0.06, 0.205), parent=DEMON, ink=0)
DLEASH = grp('dleash', (0, 0, 0), parent=HV_['head'])
obj('dlh', g_torus(0.08, 0.014, 16, 6), mat_toon('#d8342c'), (0.0, -0.2, 0.36), (0, P2, 0), DLEASH, ink=0.002)   # handle loop hangs from the mouth, side-on
obj('dlr', g_cyl(0.012, 0.012, 0.36, 6), mat_toon('#d8342c'), (0.0, -0.44, 0.38), (0.15, 0, 0), DLEASH, ink=0.002)
LEASH = obj('leash', g_cyl(0.008, 0.008, 1.0, 6), mat_toon('#3f86c9'), (0, 0, 0), parent=None, ink=0, shadow=False)
HCARDS = {}
for tx, w, h in (('y1977', 1.2, 0.6), ('y1979', 1.2, 0.6), ('namecard', 1.6, 0.4), ('letter', 0.5, 0.62), ('hoax', 0.5, 0.62), ('envelope', 0.6, 0.3),
                 ('ticket', 0.14, 0.28), ('news1', 0.6, 0.8), ('news2', 0.6, 0.8)):
    G = grp('card_' + tx, (0, 0, 0)); obj('cardp_' + tx, g_plane(w, h), mat_tex(tx, unlit=True), (0, 0, 0), parent=G, ink=0.004, shadow=False); HCARDS[tx] = G
def anim_world(f):
    t = f / 30.0; ds = FXS.get('dogs', {})
    for k, d in HDOGS.items():
        st_ = ds.get(k); show(d['root'], st_ is not None)
        if st_ is None: continue
        d['root'].location = (st_['x'], st_.get('y', 0.0), st_['z']); d['root'].rotation_euler = (0, math.radians(st_.get('yaw', 0)), 0)
        pose_dog(d, t, st_.get('walk', 0), st_.get('wag', 1), st_.get('look', 0), 0, st_.get('sit', 0))
        d['head'].scale = (1, 1 + 0.08 * st_.get('bark', 0) * abs(math.sin(t * 18)), 1)
    hv = ds.get('harvey') or {}
    show(DEMON, bool(hv.get('demon'))); show(DLEASH, bool(hv.get('leash')))
    if hv.get('demon'): DEMON.scale = (hv['demon'],) * 3
    ln = FXS.get('leash')
    LEASH.hide_render = ln is None
    if ln:
        a, b = Vector(ln[0]), Vector(ln[1]); dv = b - a
        LEASH.location = tuple((a + b) / 2); LEASH.scale = (1, dv.length, 1)
        LEASH.rotation_mode = 'QUATERNION'; LEASH.rotation_quaternion = dv.normalized().to_track_quat('Y', 'Z') if dv.length > 1e-4 else Quaternion()
    on = {c['tex']: c for c in FXS.get('cards', [])}
    for tx, G in HCARDS.items():
        c = on.get(tx); show(G, c is not None)
        if c is None: continue
        G.location = tuple(c['pos']); s_ = max(0.001, c.get('s', 1.0)); G.scale = (s_, s_, s_)
        G.rotation_mode = 'ZXY'; G.rotation_euler = (math.radians(c.get('pitch', 0)), math.radians(c.get('yaw', 0)), math.radians(c.get('roll', 0)))
