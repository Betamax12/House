# Cast design sheet for Jason vs Michael Myers: lineup + close-ups on a Haddonfield street on Halloween night
# (house with lit windows + porch light, picket fence, jack-o'-lanterns, street lamp, orange leaves, bare tree).
OX = 900.0
def B(p): return Vector((p[0] + OX, -p[2], p[1]))
import random as _rnd
R_ = _rnd.Random(8)
ROAD = mat_toon('#2c2a34', 0.95, 0.02); WALK = mat_toon('#6a6670', 0.95, 0.02); GRASS = mat_toon('#2e4a2c', 0.95, 0.02)
obj('road', g_plane(40, 40), ROAD, loc=(OX, 0, 0), rot=(-P2, 0, 0), ink=0)
obj('walk', g_box(30, 0.08, 1.6), WALK, loc=(OX, 0.04, -2.2), ink=0.004)
obj('curb', g_box(30, 0.14, 0.15), mat_toon('#8a8690', 0.95, 0.02), loc=(OX, 0.07, -1.35), ink=0.004)
for i in range(-14, 15): obj('jt', g_box(0.02, 0.004, 1.6), mat_toon('#4e4a54', 0.95, 0.02), loc=(OX + i * 1.0, 0.083, -2.2), ink=0)
obj('lawn', g_box(30, 0.1, 6), GRASS, loc=(OX, 0.05, -6.0), ink=0)
for k in range(9): obj('dash', g_box(0.9, 0.004, 0.1), mat_toon('#d8c040', 0.9, 0.02), loc=(OX - 8 + k * 2.2, 0.003, 1.6), ink=0)
# house facade
HS = mat_toon('#5a6a7e', 0.95, 0.02); TRIM = mat_toon('#e8e2d4', 0.9, 0.02); ROOF = mat_toon('#2a2230', 0.9, 0.02)
obj('house', g_box(9, 4.4, 4), HS, loc=(OX + 0.5, 2.2, -8.6), ink=0.01)
for k in range(14): obj('siding', g_box(9.02, 0.025, 0.02), mat_toon('#4e5c6e', 0.95, 0.02), loc=(OX + 0.5, 0.3 + k * 0.3, -6.59), ink=0)
roof = obj('roof', g_cone(6.6, 2.4, 4), ROOF, loc=(OX + 0.5, 5.6, -8.6), rot=(0, math.pi / 4, 0), ink=0.01); roof.scale = (1, 1, 0.5)
WIN = mat_toon('#ffb04a', 0.8, 0.02, emit='#ffa040', emit_s=2.2)
for x in (-2.6, 3.4):
    obj('win', g_box(1.3, 1.2, 0.05), WIN, loc=(OX + x, 2.0, -6.58), ink=0.004)
    obj('wfr', g_box(1.45, 0.08, 0.08), TRIM, loc=(OX + x, 1.37, -6.55), ink=0.003)
    obj('wmid', g_box(0.05, 1.2, 0.07), TRIM, loc=(OX + x, 2.0, -6.55), ink=0)
    obj('wmid2', g_box(1.3, 0.05, 0.07), TRIM, loc=(OX + x, 2.0, -6.55), ink=0)
obj('door', g_box(1.1, 2.2, 0.08), mat_toon('#7a2a24', 0.9, 0.02), loc=(OX + 0.5, 1.1, -6.58), ink=0.005)
obj('porch', g_box(3.4, 0.3, 1.6), TRIM, loc=(OX + 0.5, 0.15, -5.8), ink=0.006)
obj('plamp', g_sphere(0.1, 10, 8), mat_emit('#ffd28a', 6.0), loc=(OX + 1.3, 2.4, -6.5), ink=0)
FEN = mat_toon('#efe9dc', 0.9, 0.02)
for k in range(-12, 13):
    if abs(k) <= 1: continue
    obj('pick', g_box(0.09, 0.85, 0.04), FEN, loc=(OX + 0.5 + k * 0.3, 0.52, -3.2), ink=0.003)
obj('rail', g_box(7.6, 0.06, 0.04), FEN, loc=(OX + 0.5, 0.7, -3.18), ink=0.002)
PK = mat_toon('#f08a1e', 0.9, 0.03, emit='#f08a1e', emit_s=0.3); FACE = mat_emit('#ffcc40', 5.0)
for x, s in ((-0.9, 0.24), (1.9, 0.3), (2.25, 0.18), (-3.6, 0.22)):
    obj('pk', _ell(1.0, (s, s * 0.8, s)), PK, loc=(OX + x, 0.32 + s * 0.8, -5.6 if abs(x) < 2.5 else -3.0), ink=0.005)
    for sx in (-1, 1): obj('pke', g_cyl(s * 0.2, s * 0.2, 0.01, 3), FACE, loc=(OX + x + sx * s * 0.35, 0.32 + s, (-5.6 if abs(x) < 2.5 else -3.0) + s * 0.98), rot=(P2, 0, 0), ink=0)
    obj('pkm', _ell(1.0, (s * 0.5, s * 0.12, 0.01)), FACE, loc=(OX + x, 0.32 + s * 0.6, (-5.6 if abs(x) < 2.5 else -3.0) + s * 0.99), ink=0)
# street lamp + bare tree
obj('pole', g_cyl(0.06, 0.08, 4.2, 10), mat_toon('#2a2a30', 0.7, 0.2), loc=(OX - 4.6, 2.1, -1.6), ink=0.004)
obj('lhead', g_box(0.6, 0.15, 0.25), mat_toon('#2a2a30', 0.7, 0.2), loc=(OX - 4.3, 4.2, -1.6), ink=0.004)
obj('lbulb', g_box(0.45, 0.04, 0.18), mat_emit('#ffe6b0', 8.0), loc=(OX - 4.3, 4.11, -1.6), ink=0)
BARK = mat_toon('#2a1e18', 0.95, 0.02)
obj('trunk', g_cyl(0.14, 0.22, 3.4, 10), BARK, loc=(OX + 5.2, 1.7, -4.4), ink=0.006)
for k in range(7):
    a = k * 0.9; obj('br', g_cyl(0.02, 0.07, 1.6, 6), BARK, loc=(OX + 5.2 + 0.5 * math.cos(a), 3.6 + 0.2 * k % 3, -4.4 + 0.5 * math.sin(a)), rot=(0.6 * math.sin(a), 0, 0.7 * math.cos(a)), ink=0.003)
LEAF = [mat_toon(c, 0.9, 0.03) for c in ('#d86a1e', '#b83a1a', '#e8a02a')]
for k in range(140): obj('leaf', _ell(1.0, (0.05, 0.006, 0.035)), LEAF[k % 3], loc=(OX + R_.uniform(-6, 6), 0.09 if R_.random() < 0.5 else 0.006, R_.uniform(-3, 1.2)), rot=(0, R_.uniform(0, 6), 0), ink=0)
W.node_tree.nodes['Background'].inputs[0].default_value = hexc('#141a30'); W.node_tree.nodes['Background'].inputs[1].default_value = 0.6
obj('moon', g_sphere(0.9, 16, 12), mat_emit('#fff4d8', 3.0), loc=(OX - 6, 9, -20), ink=0)
def light(kind, loc, rot, e, col, size=1.0):
    d = bpy.data.lights.new(kind, kind); d.energy = e; d.color = hexc(col)[:3]
    if kind == 'SUN': d.angle = 0.2
    elif kind == 'POINT': d.shadow_soft_size = size
    else: d.shape = 'DISK'; d.size = size
    o = bpy.data.objects.new(kind, d); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
light('SUN', (OX, 0, 10), (math.radians(45), 0, math.radians(-30)), 0.7, '#a8b8ff')
light('POINT', B((-4.3, 3.9, -1.6)), (0, 0, 0), 500, '#ffd8a0', 0.4)
light('POINT', B((1.3, 2.3, -6.3)), (0, 0, 0), 160, '#ffc070', 0.3)
light('AREA', (OX + 0.3, -6, 2.2), (math.radians(75), 0, 0), 340, '#ffe8d8', 4)
light('AREA', (OX + 4, 3, 2.5), (math.radians(60), 0, math.radians(125)), 380, '#ff9a40', 3)
light('AREA', (OX - 4, -6, 3), (math.radians(-60), 0, math.radians(-40)), 300, '#9ab0ff', 4)
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.angle = math.radians(40)
tgt = bpy.data.objects.new('tgt', None); S.collection.objects.link(tgt)
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
JS = make_jason('jasR'); blood_jason(JS, 'jasR'); wound_back(JS, 'jasR'); mask_half(JS, 'jasR')
MM = make_michael('mm')
KIDS = [make_kid('kg', 'ghost'), make_kid('kp', 'pumpkin'), make_kid('kw', 'witch'), make_kid('ks', 'skeleton')]
HERO = make_kid('kh', 'hero'); TR = make_trike('trike')
HJg, HJb = _hatchet('jhat', JS['mach'], mat_toon('#8a5a32', 0.85, 0.05), mat_toon('#9aa2aa', 0.3, 0.6, emit='#9aa2aa', emit_s=0.2), mat_toon('#2a1c12', 0.9, 0.02), mat_toon('#8a1018', 0.5, 0.15, emit='#7a0a10', emit_s=0.2))
HL = grp('jhatLg', loc=(0, -0.055, 0), parent=JS['hand']['L'])
HLg, HLb = _hatchet('jhatL', HL, mat_toon('#8a5a32', 0.85, 0.05), mat_toon('#9aa2aa', 0.3, 0.6, emit='#9aa2aa', emit_s=0.2), mat_toon('#2a1c12', 0.9, 0.02), mat_toon('#8a1018', 0.5, 0.15, emit='#7a0a10', emit_s=0.2))
HL.rotation_euler = (math.pi, 0, 0)
KP = [(-2.9, 0.3, 30), (-2.3, 0.9, 25), (2.6, 0.5, -30), (3.2, 0.0, -35)]
def setup(t):
    pose_jason(JS, (OX - 1.0, 0, 0.1), 22, t, arms='hands', hands=[[-0.4, 0.95, 0.22], [0.4, 0.95, 0.22]], hunch=0.16, mach_roll=1.57)
    set_blood(JS, 0.9); _show_g(JS['mhalf']); _show_g(JS['gore']); _mask_tex(JS, 'crack')
    for c_ in JS['mask'].children: c_.hide_render = True
    _show_g(JS['backw'])
    for c_ in JS['mach'].children: c_.hide_render = True
    for g_ in (HJg, HLg):
        g_.hide_render = False; [setattr(c_, 'hide_render', False) for c_ in g_.children_recursive]
    HJb.hide_render = False; HLb.hide_render = False
    pose_jason(MM, (OX + 0.95, 0, 0.1), -22, t, arms='hands', hands=[[-0.3, 0.92, 0.12], [0.36, 1.0, 0.24]], hunch=0.08, head_tilt=10, head_turn=-4, mach_roll=1.57)
    michael_knife(MM, 1, 0)
    for D_, (x, z, yw), m_ in zip(KIDS, KP, ('calm', 'grin', 'calm', 'afraid')):
        pose_jason(D_, (OX + x, 0, z), yw, t, arms='hands', hands=[[-0.24, 0.62, 0.14], [0.24, 0.7, 0.1]], hunch=0.04, mach_roll=1.57)
        set_kid_face(D_, m_); set_chara_knife(D_, 0); kid_after_pose(D_)
    TR['G'].location = (OX + 0.1, 0, 1.7); TR['G'].rotation_euler = (0, math.radians(70), 0); trike_roll(TR, 0.4)
    HERO['hip_y'] = 1.07
    pose_jason(HERO, (OX + 0.1 - 0.02 * math.sin(math.radians(70)), 0.1, 1.7 - 0.02 * math.cos(math.radians(70))), 70, t, arms='hands', hands=[[-0.3, 0.9, 0.42], [0.3, 0.9, 0.42]], sit=1.0, hunch=0.1, mach_roll=1.57)
    set_kid_face(HERO, 'grin'); kid_after_pose(HERO); HERO['pail'].hide_render = True
    [setattr(c_, 'hide_render', True) for c_ in HERO['pail'].children_recursive]
def headpos(D):
    bpy.context.view_layer.update(); return ROOT.matrix_world.inverted() @ D['head'].matrix_world.translation
SHOTS_ = [('wide', (0.0, 1.35, 7.0), (0.0, 0.95, 0), 0.5, 1600, 900),
          ('mm', 'mm', None, 1.0, 540, 960), ('jason', 'jason', None, 1.0, 540, 960),
          ('kids', (-1.6, 1.05, 2.6), (-2.6, 0.72, 0.5), 1.0, 540, 960), ('trike', (1.2, 0.9, 3.3), (0.1, 0.55, 1.7), 1.0, 540, 960)]
for i, (nm, c, a, t, w, h) in enumerate(SHOTS_):
    setup(t); S.render.resolution_x, S.render.resolution_y = w, h
    if isinstance(c, str):
        D_ = {'mm': MM, 'jason': JS}[c]; hp = headpos(D_)
        M_ = ROOT.matrix_world.inverted() @ D_['head'].matrix_world; fz = Vector((M_[0][2], 0, M_[2][2])).normalized()
        sd_ = Vector((fz.z, 0, -fz.x)); dd = 1.05
        a = (hp.x - OX, hp.y - 0.12, hp.z); e_ = hp + fz * dd + sd_ * 0.12
        c = (e_.x - OX, hp.y + 0.0, e_.z)
    cam.location = B(c); tgt.location = B(a)
    S.render.filepath = os.path.join(OUT, f'f{i:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('SHEETDONE')
