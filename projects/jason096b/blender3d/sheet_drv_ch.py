# Cast design sheet for Jason vs Chara: lineup + close-ups in the Underground ruins (purple stone, golden flowers under the hole, save star).
OX = 900.0
def B(p): return Vector((p[0] + OX, -p[2], p[1]))
import random as _rnd
R_ = _rnd.Random(8)
STONE = mat_toon('#5a3f78', 0.95, 0.02); STONEd = mat_toon('#43305c', 0.95, 0.02); BRICK = mat_toon('#6e4e92', 0.95, 0.02)
obj('ground', g_plane(40, 40), STONE, loc=(OX, 0, 0), rot=(-P2, 0, 0), ink=0)
for i in range(-8, 9):   # floor tiles
    obj('seam', g_box(0.02, 0.004, 20), STONEd, loc=(OX + i * 0.9, 0.003, -4), ink=0)
for k in range(12): obj('seamz', g_box(16, 0.004, 0.02), STONEd, loc=(OX, 0.003, 1.5 - k * 0.9), ink=0)
obj('wall', g_box(18, 5, 0.6), BRICK, loc=(OX, 2.5, -4.2), ink=0.01)
for r in range(9):
    for c in range(-9, 10):
        obj('brk', g_box(0.03, 0.03, 0.02), STONEd, loc=(OX + c * 0.95 + (0.47 if r % 2 else 0), 0.3 + r * 0.55, -3.89), ink=0)
    obj('row', g_box(18, 0.03, 0.02), STONEd, loc=(OX, 0.03 + r * 0.55, -3.89), ink=0)
for x in (-3.2, 3.6):   # pillars
    obj('pil', g_cyl(0.35, 0.38, 4.6, 14), mat_toon('#7d5ca2', 0.9, 0.03), loc=(OX + x, 2.3, -3.3), ink=0.01)
    obj('cap', g_box(0.95, 0.25, 0.95), STONEd, loc=(OX + x, 4.55, -3.3), ink=0.006)
    obj('base', g_box(0.95, 0.25, 0.95), STONEd, loc=(OX + x, 0.12, -3.3), ink=0.006)
VINE = mat_toon('#3a6a3a', 0.9, 0.03)
for k in range(10):
    x = R_.uniform(-6, 6); obj('vine', g_cyl(0.025, 0.02, R_.uniform(1, 2.5), 6), VINE, loc=(OX + x, 4.2 - R_.uniform(0.4, 1.2), -3.85), ink=0.002)
obj('door', g_box(1.4, 2.4, 0.1), mat_toon('#1a1024', 0.9, 0.02), loc=(OX + 0.3, 1.2, -3.88), ink=0.006)
obj('arch', g_cyl(0.7, 0.7, 0.1, 20), mat_toon('#1a1024', 0.9, 0.02), loc=(OX + 0.3, 2.4, -3.88), rot=(P2, 0, 0), ink=0.006)
# golden flower bed in the light from the hole above
obj('bed', g_cyl(1.3, 1.3, 0.06, 28), mat_toon('#3c6e34', 0.95, 0.02), loc=(OX + 0.2, 0.03, -1.2), ink=0.004)
PET = mat_toon('#f5c83a', 0.8, 0.03, emit='#f5c83a', emit_s=0.3); CEN = mat_toon('#b8741a', 0.8, 0.03)
for k in range(40):
    a = R_.uniform(0, 6.28); r = R_.uniform(0, 1.2); x, z = OX + 0.2 + r * math.cos(a), -1.2 + r * math.sin(a)
    obj('stem', g_cyl(0.008, 0.008, 0.12, 5), VINE, loc=(x, 0.1, z), ink=0)
    for p in range(5):
        b = p * 1.2566; obj('pet', _ell(1.0, (0.035, 0.01, 0.022)), PET, loc=(x + 0.03 * math.cos(b), 0.17, z + 0.03 * math.sin(b)), rot=(0, -b, 0), ink=0)
    obj('cen', g_sphere(0.018, 8, 6), CEN, loc=(x, 0.175, z), ink=0)
LEAF = mat_toon('#b0302a', 0.9, 0.03)
for k in range(60): obj('leaf', _ell(1.0, (0.05, 0.006, 0.03)), LEAF, loc=(OX + R_.uniform(-3.5, 3.5), 0.006, R_.uniform(-3.4, 2)), rot=(0, R_.uniform(0, 6), 0), ink=0)
STAR = make_save_star('save', parent=ROOT); STAR.location = (OX + 0.25, 0.95, 0.6)
W.node_tree.nodes['Background'].inputs[0].default_value = hexc('#160c22'); W.node_tree.nodes['Background'].inputs[1].default_value = 0.5
def light(kind, loc, rot, e, col, size=1.0):
    d = bpy.data.lights.new(kind, kind); d.energy = e; d.color = hexc(col)[:3]
    if kind == 'SUN': d.angle = 0.2
    elif kind == 'POINT': d.shadow_soft_size = size
    else: d.shape = 'DISK'; d.size = size
    o = bpy.data.objects.new(kind, d); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
light('SUN', (OX, 0, 10), (math.radians(40), 0, math.radians(20)), 0.6, '#c8a8ff')
light('SPOT' if False else 'AREA', B((0.2, 6, -1.2)), (0, 0, 0), 900, '#fff0c0', 2.0)
light('POINT', B((0.25, 0.95, 0.75)), (0, 0, 0), 60, '#ffd84a', 0.2)
light('AREA', (OX + 0.3, -6, 2.2), (math.radians(75), 0, 0), 320, '#ffe8f0', 4)
light('AREA', (OX + 3, 3, 2.5), (math.radians(60), 0, math.radians(125)), 380, '#b090ff', 3)
light('AREA', (OX - 4, -6, 3), (math.radians(-60), 0, math.radians(-40)), 300, '#ff90c0', 4)
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.angle = math.radians(40)
tgt = bpy.data.objects.new('tgt', None); S.collection.objects.link(tgt)
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
JS = make_jason('jasR'); blood_jason(JS, 'jasR'); wound_back(JS, 'jasR'); mask_half(JS, 'jasR')
CH = make_chara('ch'); CH2 = make_chara('ch2')
HJg, HJb = _hatchet('jhat', JS['mach'], mat_toon('#8a5a32', 0.85, 0.05), mat_toon('#9aa2aa', 0.3, 0.6, emit='#9aa2aa', emit_s=0.2), mat_toon('#2a1c12', 0.9, 0.02), mat_toon('#8a1018', 0.5, 0.15, emit='#7a0a10', emit_s=0.2))
HL = grp('jhatLg', loc=(0, -0.055, 0), parent=JS['hand']['L'])
HLg, HLb = _hatchet('jhatL', HL, mat_toon('#8a5a32', 0.85, 0.05), mat_toon('#9aa2aa', 0.3, 0.6, emit='#9aa2aa', emit_s=0.2), mat_toon('#2a1c12', 0.9, 0.02), mat_toon('#8a1018', 0.5, 0.15, emit='#7a0a10', emit_s=0.2))
HL.rotation_euler = (math.pi, 0, 0); HJb.hide_render = False; HLb.hide_render = False
def setup(t):
    pose_jason(JS, (OX - 1.1, 0, 0.1), 22, t, arms='hands', hands=[[-0.4, 0.95, 0.22], [0.4, 0.95, 0.22]], hunch=0.16, mach_roll=1.57)
    set_blood(JS, 0.9); _show_g(JS['mhalf']); _show_g(JS['gore']); _mask_tex(JS, 'crack')
    for c_ in JS['mask'].children: c_.hide_render = True
    _show_g(JS['backw'])
    for c_ in JS['mach'].children: c_.hide_render = True
    for g_ in (HJg, HLg):
        g_.hide_render = False; [setattr(c_, 'hide_render', False) for c_ in g_.children_recursive]
    HJb.hide_render = False; HLb.hide_render = False
    pose_jason(CH, (OX + 0.95, 0, 0.1), -25, t, arms='hands', hands=[[-0.26, 0.7, 0.12], [0.24, 0.95, 0.26]], hunch=0.05, head_tilt=-8, head_turn=6, mach_roll=1.57)
    set_chara_face(CH, 'calm'); set_chara_knife(CH, 1)
    pose_jason(CH2, (OX + 2.6, 0, -0.6), -40, t, arms='hands', hands=[[-0.26, 0.72, 0.15], [0.26, 1.15, 0.2]], hunch=0.12, crouch=0.1, head_tilt=12, mach_roll=1.57)
    set_chara_face(CH2, 'grin'); set_chara_knife(CH2, 1)
def headpos(D):
    bpy.context.view_layer.update(); return ROOT.matrix_world.inverted() @ D['head'].matrix_world.translation
SHOTS_ = [('wide', (0.0, 1.25, 5.6), (0.0, 0.95, 0), 0.5, 1600, 900),
          ('ch', 'ch', None, 1.0, 540, 960), ('ch2', 'ch2', None, 1.0, 540, 960), ('jason', 'jason', None, 1.0, 540, 960),
          ('star', (0.45, 1.1, 2.3), (0.25, 0.9, 0.6), 1.0, 540, 960)]
for i, (nm, c, a, t, w, h) in enumerate(SHOTS_):
    setup(t); S.render.resolution_x, S.render.resolution_y = w, h
    if isinstance(c, str):
        D_ = {'ch': CH, 'ch2': CH2, 'jason': JS}[c]; hp = headpos(D_)
        M_ = ROOT.matrix_world.inverted() @ D_['head'].matrix_world; fz = Vector((M_[0][2], 0, M_[2][2])).normalized()
        sd_ = Vector((fz.z, 0, -fz.x)); dd = 1.0 if c == 'jason' else 0.85
        a = (hp.x - OX, hp.y - 0.12, hp.z); e_ = hp + fz * dd + sd_ * 0.12
        c = (e_.x - OX, hp.y + 0.0, e_.z)
    cam.location = B(c); tgt.location = B(a)
    S.render.filepath = os.path.join(OUT, f'f{i:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('SHEETDONE')
