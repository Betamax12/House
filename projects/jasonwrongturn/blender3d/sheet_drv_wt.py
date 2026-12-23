# Cast design sheet for Jason vs the Wrong Turn brothers: lineup + close-ups in the night forest (cold moon key, the burning shack glowing far back).
OX = 900.0
def B(p): return Vector((p[0] + OX, -p[2], p[1]))
import random as _rnd
GR = mat_toon('#2c3326', 0.95, 0.02); DIRT = mat_toon('#4a3e30', 0.95, 0.02)
obj('ground', g_plane(60, 60), GR, loc=(OX, 0, 0), rot=(-P2, 0, 0), ink=0)
obj('path', g_box(2.2, 0.004, 40), DIRT, loc=(OX + 0.2, 0.002, -6), ink=0)
PIN = [mat_toon(c, 0.9, 0.03) for c in ('#1d2b24', '#223228', '#18241e')]; BARK = mat_toon('#2e2219', 0.9, 0.03)
def pine(x, z, h, m):
    T_ = grp('pine', (x, 0, z)); obj('trunk', g_cyl(0.12 * h / 7, 0.18 * h / 7, h * 0.5, 8), BARK, loc=(0, h * 0.25, 0), parent=T_, ink=0.006)
    for k in range(4):
        r = (0.95 - 0.2 * k) * h / 5.5; obj('tier', g_cone(r, h * 0.32, 10), m, loc=(0, h * (0.32 + 0.16 * k), 0), parent=T_, ink=0.008)
    T_.location = (x + OX, 0, z)
R_ = _rnd.Random(4)
for k in range(46):
    x = R_.uniform(-12, 12); z = R_.uniform(-14, -1.8)
    if abs(x - 0.2) < 1.4: continue
    pine(x, z, R_.uniform(5, 9), PIN[k % 3])
for k in range(10):   # foreground trunks at the sides
    pine(R_.choice((-1, 1)) * R_.uniform(3.2, 7), R_.uniform(-1.5, 2.5), R_.uniform(6, 9), PIN[k % 3])
# far back: the shack burning (orange glow through the trees)
obj('cabin', g_box(4, 2.6, 3), mat_toon('#2a1d14', 0.9, 0.03), loc=(OX + 1.5, 1.3, -9), ink=0.01)
obj('roof', g_cone(3.2, 1.4, 4), mat_toon('#1c1410', 0.9, 0.03), loc=(OX + 1.5, 3.3, -9), rot=(0, math.pi / 4, 0), ink=0.01)
obj('win', g_box(0.7, 0.5, 0.05), mat_emit('#ffb050', 3.0), loc=(OX + 0.6, 1.5, -7.48), ink=0.004)
obj('door', g_box(0.9, 1.8, 0.05), mat_toon('#140e0a', 0.9, 0.03), loc=(OX + 2.2, 0.9, -7.48), ink=0.004)
for k in range(5): obj('skull', g_sphere(0.09, 10, 8), mat_toon('#e8e0c8', 0.8, 0.05), loc=(OX - 0.6 + k * 0.35, 2.2, -7.45), ink=0.003)
for k in range(30):   # fallen leaves / twigs
    obj('leaf', _ell(1.0, (0.05, 0.004, 0.03)), mat_toon('#6a4a22', 0.9, 0.02), loc=(OX + R_.uniform(-2.5, 2.5), 0.004, R_.uniform(-2.5, 1.5)), ink=0)
W.node_tree.nodes['Background'].inputs[0].default_value = hexc('#0c1220'); W.node_tree.nodes['Background'].inputs[1].default_value = 0.5
def light(kind, loc, rot, e, col, size=1.0):
    d = bpy.data.lights.new(kind, kind); d.energy = e; d.color = hexc(col)[:3]
    if kind == 'SUN': d.angle = 0.2
    elif kind == 'POINT': d.shadow_soft_size = size
    else: d.shape = 'DISK'; d.size = size
    o = bpy.data.objects.new(kind, d); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
light('SUN', (OX, 0, 10), (math.radians(48), 0, math.radians(30)), 1.1, '#a8bcff')
light('POINT', B((0.6, 1.5, -7.0)), (0, 0, 0), 1500, '#ff9a40', 1.0)
light('AREA', (OX + 0.3, -6, 2.2), (math.radians(75), 0, 0), 300, '#ffe8d0', 4)
light('AREA', (OX + 3, 3, 2.5), (math.radians(60), 0, math.radians(125)), 380, '#9ab0ff', 3)
light('AREA', (OX - 4, -6, 3), (math.radians(-60), 0, math.radians(-40)), 420, '#ff9a50', 4)
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.angle = math.radians(40)
tgt = bpy.data.objects.new('tgt', None); S.collection.objects.link(tgt)
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
JS = make_jason('jasR'); blood_jason(JS, 'jasR'); wound_back(JS, 'jasR'); mask_half(JS, 'jasR')
TF = make_brother('tf', 'tf'); ST = make_brother('st', 'st'); OE = make_brother('oe', 'oe')
HJg, HJb = _hatchet('jhat', JS['mach'], mat_toon('#8a5a32', 0.85, 0.05), mat_toon('#9aa2aa', 0.3, 0.6, emit='#9aa2aa', emit_s=0.2), mat_toon('#2a1c12', 0.9, 0.02), mat_toon('#8a1018', 0.5, 0.15, emit='#7a0a10', emit_s=0.2))
HL = grp('jhatLg', loc=(0, -0.055, 0), parent=JS['hand']['L'])
HLg, HLb = _hatchet('jhatL', HL, mat_toon('#8a5a32', 0.85, 0.05), mat_toon('#9aa2aa', 0.3, 0.6, emit='#9aa2aa', emit_s=0.2), mat_toon('#2a1c12', 0.9, 0.02), mat_toon('#8a1018', 0.5, 0.15, emit='#7a0a10', emit_s=0.2))
HL.rotation_euler = (math.pi, 0, 0); HJb.hide_render = False; HLb.hide_render = False
STATE = {}
def setup(t):
    pose_jason(JS, (OX - 1.35, 0, 0.1), 18, t, arms='hands', hands=[[-0.4, 0.95, 0.22], [0.4, 0.95, 0.22]], hunch=0.16, mach_roll=1.57)
    set_blood(JS, 0.9); _show_g(JS['mhalf']); _show_g(JS['gore']); _mask_tex(JS, 'crack')
    for c_ in JS['mask'].children: c_.hide_render = True
    _show_g(JS['backw'])
    for c_ in JS['mach'].children: c_.hide_render = True
    for g_ in (HJg, HLg):
        g_.hide_render = False; [setattr(c_, 'hide_render', False) for c_ in g_.children_recursive]
    HJb.hide_render = False; HLb.hide_render = False
    pose_jason(TF, (OX - 0.2, 0, -0.25), -10, t, arms='hands', hands=STATE.get('tfh', [[-0.3, 1.05, 0.25], [0.3, 0.75, 0.05]]), hunch=0.22, head_tilt=-6, mach_roll=1.57)
    pose_jason(ST, (OX + 0.85, 0, -0.1), -22, t, arms='hands', hands=STATE.get('sth', [[-0.3, 0.8, 0.2], [0.34, 1.0, 0.25]]), hunch=0.3, crouch=0.1, head_tilt=-4, mach_roll=1.57)
    pose_jason(OE, (OX + 1.75, 0, 0.15), -32, t, arms='hands', hands=STATE.get('oeh', [[-0.3, 0.85, 0.25], [0.3, 0.95, 0.3]]), hunch=0.4, crouch=0.25, head_tilt=10, head_turn=-8, mach_roll=1.57)
    for D_ in (TF, ST, OE): set_bro_weapon(D_, 1); set_bro_dead(D_, 0)
def headpos(D):
    bpy.context.view_layer.update(); return ROOT.matrix_world.inverted() @ D['head'].matrix_world.translation
SHOTS_ = [('wide', (0.25, 1.35, 6.2), (0.25, 1.0, 0), 0.5, 1600, 900),
          ('tf', 'tf', None, 1.0, 540, 960), ('st', 'st', None, 1.0, 540, 960), ('oe', 'oe', None, 1.0, 540, 960), ('jason', 'jason', None, 1.0, 540, 960)]
for i, (nm, c, a, t, w, h) in enumerate(SHOTS_):
    setup(t); S.render.resolution_x, S.render.resolution_y = w, h
    if isinstance(c, str):
        D_ = {'tf': TF, 'st': ST, 'oe': OE, 'jason': JS}[c]; hp = headpos(D_)
        M_ = ROOT.matrix_world.inverted() @ D_['head'].matrix_world; fz = Vector((M_[0][2], 0, M_[2][2])).normalized()
        sd_ = Vector((fz.z, 0, -fz.x))
        a = (hp.x - OX, hp.y - 0.1, hp.z); e_ = hp + fz * 1.0 + sd_ * 0.12
        c = (e_.x - OX, hp.y + 0.0, e_.z)
    cam.location = B(c); tgt.location = B(a)
    S.render.filepath = os.path.join(OUT, f'f{i:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('SHEETDONE')
