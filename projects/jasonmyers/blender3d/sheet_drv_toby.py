# Cast design sheet for Jason vs Ticci Toby: lineup + close-ups in the night forest (cold moon key, the burning shack glowing far back).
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
obj('shack', g_box(3, 2.4, 2.6), mat_toon('#1a120c', 0.9, 0.03), loc=(OX - 1.5, 1.2, -16), ink=0.01)
for k in range(6): obj('flame', g_cone(0.6 - 0.06 * k, 1.6 + 0.3 * k, 8), mat_emit('#ff8a20', 4.0), loc=(OX - 2.6 + k * 0.45, 2.6 + 0.2 * (k % 2), -15.6), ink=0)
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
light('POINT', B((-1.5, 3.0, -14.5)), (0, 0, 0), 9000, '#ff8a30', 2.0)
light('AREA', (OX + 3, 3, 2.5), (math.radians(60), 0, math.radians(125)), 380, '#9ab0ff', 3)
light('AREA', (OX - 4, -6, 3), (math.radians(-60), 0, math.radians(-40)), 420, '#ff9a50', 4)
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.angle = math.radians(40)
tgt = bpy.data.objects.new('tgt', None); S.collection.objects.link(tgt)
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
JS = make_jason('jasR'); blood_jason(JS, 'jasR'); wound_back(JS, 'jasR'); mask_half(JS, 'jasR'); TB = make_toby('toby')
STATE = {}
def setup(t):
    pose_jason(JS, (OX - 0.8, 0, 0), 16, t, arms=STATE.get('jarms', 'hang'), hunch=0.16, hands=STATE.get('jhands'), swing=STATE.get('jswing', 0), mach_roll=STATE.get('jroll', 1.57))
    set_blood(JS, STATE.get('bj', 0.9)); _show_g(JS['mhalf']); _show_g(JS['gore']); _mask_tex(JS, 'crack')
    for c_ in JS['mask'].children:
        c_.hide_render = True
    _show_g(JS['backw'])
    (_show_g if STATE.get('jhat') else _hide_g)(JS['mach'])
    if STATE.get('jhat'):
        for c_ in JS['mach'].children: c_.hide_render = True
        HJ['g'].hide_render = False; [setattr(c_, 'hide_render', False) for c_ in HJ['g'].children_recursive]; HJ['b'].hide_render = False
    else:
        HJ['g'].hide_render = True; [setattr(c_, 'hide_render', True) for c_ in HJ['g'].children_recursive]
    pose_jason(TB, (OX + 0.8, 0, -0.1), -26, t, arms=STATE.get('tarms', 'hands'), hands=STATE.get('thands', [[-0.36, 0.95, 0.3], [0.38, 1.05, 0.34]]),
               hunch=STATE.get('thunch', 0.3), crouch=STATE.get('tcrouch', 0.25), head_tilt=STATE.get('ttilt', -8), head_turn=STATE.get('tturn', 0), mach_roll=STATE.get('troll', 1.57), swing=STATE.get('tswing', 0))
    set_toby_cut(TB, *STATE.get('cut', (0, 0, 0))); set_toby_hatchets(TB, *STATE.get('hats', (1, 1))); toby_after_pose(TB)
    if STATE.get('tz'): TB['head'].rotation_euler.z = math.radians(STATE['tz'])
# Jason's hatchet (the one he catches): a copy in his right fist, on the machete grip group
HJg, HJb = _hatchet('jhat', JS['mach'], mat_toon('#8a5a32', 0.85, 0.05), mat_toon('#9aa2aa', 0.3, 0.6, emit='#9aa2aa', emit_s=0.2), mat_toon('#2a1c12', 0.9, 0.02), mat_toon('#8a1018', 0.5, 0.15, emit='#7a0a10', emit_s=0.2))
HJ = {'g': HJg, 'b': HJb}
def headpos(D):
    bpy.context.view_layer.update(); return ROOT.matrix_world.inverted() @ D['head'].matrix_world.translation
SHOTS_ = [('wide', (0.0, 1.3, 6.0), (0.0, 1.0, 0), 0.5, 1600, 900, {}),
          ('tface', 'toby', None, 1.0, 540, 960, {'tz': -10}),
          ('tfull', (1.9, 1.2, 3.6), (0.8, 1.0, -0.1), 1.0, 540, 960, {'tarms': 'raise', 'thands': [[-0.5, 1.7, 0.3], [0.5, 1.7, 0.3]], 'ttilt': -4, 'tcrouch': 0.35}),
          ('jface', 'jason', None, 1.0, 540, 960, {}),
          ('jhat', (-0.2, 1.5, 3.2), (-0.45, 1.05, 0), 1.0, 540, 960, {'jarms': 'raise', 'jhat': 1, 'cut': (1, 1, 1), 'hats': (0, 0)})]
for i, (nm, c, a, t, w, h, st) in enumerate(SHOTS_):
    STATE.clear(); STATE.update(st)
    setup(t); S.render.resolution_x, S.render.resolution_y = w, h
    if isinstance(c, str):
        D_ = TB if c == 'toby' else JS; hp = headpos(D_); a = (hp.x - OX, hp.y - 0.02, hp.z)
        c = (hp.x - OX + (-0.3 if c == 'toby' else 0.25), hp.y + 0.05, hp.z + 0.9)
    cam.location = B(c); tgt.location = B(a)
    S.render.filepath = os.path.join(OUT, f'f{i:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('SHEETDONE')
