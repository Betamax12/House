# Cast design sheet for Jason vs SCP-096: The Rematch — Crystal Lake at 2:13 AM: dock over a moonlit lake, canoes on the shore,
# cabins with one lit window, pines, campers hiding behind the canoes. Jason (unmasked, mask cracked in the mud) vs 096 wearing nothing.
OX = 900.0
def B(p): return Vector((p[0] + OX, -p[2], p[1]))
import random as _rnd
R_ = _rnd.Random(11)
MUD = mat_toon('#3a3428', 0.95, 0.02); GR = mat_toon('#24382a', 0.95, 0.02); WATER = mat_toon('#1a2c4a', 0.3, 0.3, emit='#22406a', emit_s=0.25)
LX = 3.4   # shoreline: grass for x < LX, lake for x > LX
obj('shore', g_box(LX + 16, 0.1, 30), GR, loc=(OX + (LX - 16) / 2, -0.05, -6), ink=0)
obj('mud', g_box(LX + 6, 0.012, 1.6), MUD, loc=(OX + (LX - 6) / 2, 0.004, 0.9), ink=0)
obj('bank', g_box(0.4, 0.1, 30), MUD, loc=(OX + LX, -0.04, -6), ink=0.004)
obj('lake', g_plane(40, 40), WATER, loc=(OX + LX + 20, -0.12, -6), rot=(-P2, 0, 0), ink=0)
for k in range(40): obj('ripple', _ell(1.0, (R_.uniform(0.3, 0.9), 0.003, 0.02)), mat_emit('#6a8ac0', 0.8), loc=(OX + LX + R_.uniform(0.6, 14), -0.11, R_.uniform(-12, 4)), ink=0)
W.node_tree.nodes['Background'].inputs[0].default_value = hexc('#10162a'); W.node_tree.nodes['Background'].inputs[1].default_value = 0.6
obj('moon', g_sphere(1.1, 16, 12), mat_emit('#fff4d8', 3.0), loc=(OX + 9, 9, -30), ink=0)
for k in range(12): obj('mstreak', g_box(0.6 - 0.03 * k, 0.003, 0.25), mat_emit('#d8e4ff', 1.2), loc=(OX + 6.5 + R_.uniform(-0.25, 0.25), -0.1, -2 - k * 1.0), ink=0)
# dock: planks on posts running from the bank out into the lake
WOOD = mat_toon('#7a5a3a', 0.95, 0.02); WOODd = mat_toon('#5a4028', 0.95, 0.02)
for k in range(22): obj('plank', g_box(0.22, 0.06, 1.5), WOOD if k % 2 else WOODd, loc=(OX + LX - 0.6 + k * 0.25, 0.3, -1.6), ink=0.003)
for x in (LX, LX + 1.8, LX + 3.6, LX + 4.6):
    for z in (-2.3, -0.9): obj('post', g_cyl(0.07, 0.07, 0.9, 8), WOODd, loc=(OX + x, -0.05, z), ink=0.003)
# canoes on the shore, upturned; the campers crouch behind them
def canoe(x, z, ry, col):
    g = grp('canoe', loc=(OX + x, 0.0, z), rot=(0, math.radians(ry), 0))
    bm_ = _ell(1.0, (1.3, 0.3, 0.32)); bmesh.ops.delete(bm_, geom=[v_ for v_ in bm_.verts if v_.co.y < -0.01], context='VERTS')
    _o('hull', bm_, mat_toon(col, 0.9, 0.03), parent=g, smooth=True, ink=0.008)
    rim = _ell(1.0, (1.32, 0.03, 0.335)); _o('rim', rim, mat_toon('#d8c8a0', 0.9, 0.03), loc=(0, 0.0, 0), parent=g, smooth=True, ink=0.003)
    for k in (-0.5, 0.0, 0.5): _o('rib', _ell(1.0, (0.025, 0.305 * math.sqrt(1 - k * k), 0.33 * math.sqrt(1 - k * k))), mat_toon('#2a2020', 0.9, 0.03), loc=(k * 1.3, 0, 0), parent=g, smooth=True, ink=0)
    return g
canoe(-2.5, 2.05, 6, '#c8402c'); canoe(2.3, 2.0, -8, '#d8a02a')
canoe(-4.4, 0.8, 70, '#2a8a6a')
# cabins in the trees behind
CAB = mat_toon('#6a4a30', 0.95, 0.02); ROOF = mat_toon('#2a2226', 0.9, 0.02)
for i, (x, z, lit) in enumerate(((-5.5, -7, True), (-1.0, -9, False), (4.0, -8, True))):
    obj('cab', g_box(3.4, 2.4, 2.6), CAB, loc=(OX + x, 1.2, z), ink=0.008)
    for k in range(8): obj('log', g_box(3.42, 0.03, 0.03), mat_toon('#4e3420', 0.95, 0.02), loc=(OX + x, 0.2 + k * 0.3, z + 1.31), ink=0)
    r_ = obj('croof', g_cone(2.8, 1.4, 4), ROOF, loc=(OX + x, 3.1, z), rot=(0, math.pi / 4, 0), ink=0.008); r_.scale = (1.0, 1, 0.75)
    obj('cwin', g_box(0.8, 0.7, 0.05), mat_toon('#ffb04a', 0.8, 0.02, emit='#ffa040', emit_s=2.2) if lit else mat_toon('#141820', 0.9, 0.02), loc=(OX + x + 0.7, 1.4, z + 1.32), ink=0.004)
    obj('cdoor', g_box(0.7, 1.6, 0.05), mat_toon('#4a2e1c', 0.9, 0.02), loc=(OX + x - 0.7, 0.8, z + 1.32), ink=0.004)
PINE = [mat_toon(c, 0.95, 0.02) for c in ('#1a3a2a', '#14301f', '#22442e')]
for k in range(26):
    x = R_.uniform(-12, 12); z = R_.uniform(-14, -4.6)
    if any(abs(x - cx) < 2.2 and abs(z - cz) < 2.0 for cx, cz in ((-5.5, -7), (-1.0, -9), (4.0, -8))): continue
    h = R_.uniform(3.5, 6.5); obj('ptr', g_cyl(0.1, 0.14, h * 0.3, 8), mat_toon('#3a2618', 0.95, 0.02), loc=(OX + x, h * 0.15, z), ink=0.003)
    for j in range(3): obj('pcone', g_cone(h * (0.3 - 0.07 * j), h * 0.4, 10), PINE[k % 3], loc=(OX + x, h * (0.25 + 0.2 * j), z), ink=0.005)
# the cracked mask face-down in the mud + sign
P_ = grp('mudmask', loc=(OX + 0.15, 0.03, 1.3), rot=(math.radians(-80), math.radians(20), 0))
_o('mmb', _ell(1.0, (0.16, 0.2, 0.07)), mat_toon('#ece6d6', 0.6, 0.1, emit='#ece6d6', emit_s=0.3), parent=P_, smooth=True, ink=0.007)
bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_mask_crack.png'), sc=(0.163, 0.204, 0.073), R0=0.204, zmin=0.0)
_o('mmd', bm, m, loc=(0, 0, 0.002), parent=P_, ink=0, shadow=False)
obj('signp', g_cyl(0.05, 0.05, 1.6, 8), WOODd, loc=(OX - 4.4, 0.8, -2.6), ink=0.003)
obj('signb', g_box(1.4, 0.5, 0.06), WOOD, loc=(OX - 4.4, 1.5, -2.57), ink=0.004)
def light(kind, loc, rot, e, col, size=1.0):
    d = bpy.data.lights.new(kind, kind); d.energy = e; d.color = hexc(col)[:3]
    if kind == 'SUN': d.angle = 0.2
    elif kind == 'POINT': d.shadow_soft_size = size
    else: d.shape = 'DISK'; d.size = size
    o = bpy.data.objects.new(kind, d); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
light('SUN', (OX, 0, 10), (math.radians(50), 0, math.radians(150)), 0.9, '#a8c0ff')
light('AREA', (OX + 0.3, -6, 2.2), (math.radians(75), 0, 0), 360, '#e8ecff', 4)
light('AREA', (OX + 5, -2, 2.5), (math.radians(70), 0, math.radians(60)), 300, '#7aa0ff', 3)
light('AREA', (OX - 4, -6, 3), (math.radians(-60), 0, math.radians(-40)), 260, '#ffb070', 4)
light('POINT', B((-5.5 + 0.7, 1.4, -5.4)), (0, 0, 0), 120, '#ffc070', 0.3)
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.angle = math.radians(40)
tgt = bpy.data.objects.new('tgt', None); S.collection.objects.link(tgt)
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
JS = make_jason('jasR'); blood_jason(JS, 'jasR')
SH = make_shy('shy'); blood_shy(SH, 'shy')
CMP = [make_camper('c_ranger', 'ranger'), make_camper('c_beanie', 'beanie'), make_camper('c_cap', 'cap')]
CP = [(-2.95, 1.45, 25), (-2.1, 1.55, 15), (2.5, 1.45, -25)]
def setup(t):
    pose_jason(JS, (OX - 0.9, 0, 0.3), 18, t, arms='hands', hands=[[-0.42, 0.9, 0.18], [0.4, 1.4, 0.3]], hunch=0.16, mask=0.0, mach_roll=1.57)
    set_blood(JS, 0.5)
    pose_shy(SH, (OX + 0.95, 0, 0.2), -20, t, arms='hang', hunch=0.3, scream=0.85, crouch=0.15)
    for D_, (x, z, yw) in zip(CMP, CP):
        pose_jason(D_, (OX + x, 0, z), yw, t, arms='hands', hands=[[-0.22, 0.95, 0.26], [0.22, 1.0, 0.24]], hunch=0.0, crouch=0.35, mach_roll=1.57)
        camper_after_pose(D_, 'afraid')
def headpos(D):
    bpy.context.view_layer.update(); return ROOT.matrix_world.inverted() @ D['head'].matrix_world.translation
SHOTS_ = [('wide', (0.3, 1.25, 7.0), (0.3, 1.15, 0.4), 0.5, 1600, 900),
          ('jason', 'jason', None, 1.0, 400, 700), ('shy', 'shy', None, 1.0, 400, 700),
          ('c0', 'c0', None, 1.0, 400, 700), ('c1', 'c1', None, 1.0, 400, 700), ('c2', 'c2', None, 1.0, 400, 700)]
for i, (nm, c, a, t, w, h) in enumerate(SHOTS_):
    setup(t); S.render.resolution_x, S.render.resolution_y = w, h
    if isinstance(c, str):
        D_ = {'jason': JS, 'shy': SH, 'c0': CMP[0], 'c1': CMP[1], 'c2': CMP[2]}[c]; hp = headpos(D_)
        M_ = ROOT.matrix_world.inverted() @ D_['head'].matrix_world; fz = Vector((M_[0][2], 0, M_[2][2])).normalized()
        sd_ = Vector((fz.z, 0, -fz.x)); dd = {'jason': 1.5, 'shy': 1.9}.get(c, 1.0)
        a = (hp.x - OX, hp.y - (0.3 if c in ('jason', 'shy') else 0.12), hp.z); e_ = hp + fz * dd + sd_ * 0.15
        c = (e_.x - OX, hp.y + 0.05, e_.z)
    cam.location = B(c); tgt.location = B(a)
    S.render.filepath = os.path.join(OUT, f'f{i:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('SHEETDONE')
