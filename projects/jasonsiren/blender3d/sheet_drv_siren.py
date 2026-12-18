# Cast design sheet: full lineup + one close-up per character (bedroom/office backdrop, soft 3-point light).
OX = 900.0
def B(p): return Vector((p[0] + OX, -p[2], p[1]))
obj('floor', g_plane(80, 80), mat_toon('#3a3550', 0.8, 0.1), loc=B((0, 0, 0)), rot=(-P2, 0, 0), ink=0)
PINE = mat_toon('#1f3b33', 0.9, 0.03); PINE2 = mat_toon('#264a3f', 0.9, 0.03); TRUNK = mat_toon('#3b2c24', 0.9, 0.02)
import random as _r; RR = _r.Random(5)
for k in range(16):
    x = -11 + k * 1.5 + RR.uniform(-0.4, 0.4); z = -5.5 - RR.uniform(0, 4.5); h = RR.uniform(6.0, 8.5)
    obj('trunk', g_cyl(0.12, 0.16, 1.4, 8), TRUNK, loc=(x + OX, 0.7, z), ink=0.01)
    for j in range(3):
        cr = h * (0.24 - 0.05 * j); ch = h * 0.42; cy = 1.0 + j * h * 0.24 + ch / 2
        obj('pine', g_cone(cr, ch, 10), PINE if (k + j) % 2 else PINE2, loc=(x + OX, cy, z), ink=0.012)
for x in (-3, -1, 1, 3): obj('star', g_sphere(0.06, 8, 6), mat_emit('#ffffff', 1.5), loc=B((x * 4, 12 + 2 * (x % 2), -14.9)), ink=0)
W.node_tree.nodes['Background'].inputs[0].default_value = hexc('#141c36'); W.node_tree.nodes['Background'].inputs[1].default_value = 0.5
def light(kind, loc, rot, e, col, size=1.0):
    d = bpy.data.lights.new(kind, kind); d.energy = e; d.color = hexc(col)[:3]
    if kind == 'SUN': d.angle = 0.2
    else: d.shape = 'DISK'; d.size = size
    o = bpy.data.objects.new(kind, d); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
light('SUN', B((0, 10, 0)), (math.radians(40), 0, math.radians(-35)), 4.0, '#c8d4ff')
light('AREA', B((-8, 14, 12)), (math.radians(50), 0, math.radians(-150)), 12000, '#9fc0ff', 14)
light('AREA', B((9, 12, 8)), (math.radians(55), 0, math.radians(140)), 8000, '#ffb89a', 12)
light('AREA', B((-4, 3, 3)), (math.radians(60), 0, math.radians(-125)), 400, '#6fa8ff', 4)
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.angle = math.radians(40)
tgt = bpy.data.objects.new('tgt', None); S.collection.objects.link(tgt)
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
JS = make_jason('jason'); blood_jason(JS, 'jason'); SR = make_siren('siren')
STATE = {}
def setup(t):
    pose_jason(JS, (OX - 1.6, 0, 1.2), 25, t, arms=STATE.get('jarms', 'hang'), hunch=0.14)
    set_blood(JS, 0.9)
    pose_jason(SR, (OX + 1.2, 0, -1.0), -18, t, arms=STATE.get('sarms', 'hang'), hands=STATE.get('shands'), hunch=STATE.get('shunch', 0.35),
               head_tilt=STATE.get('stilt', 8), head_turn=STATE.get('sturn', 0), crouch=STATE.get('scrouch', 0.0))
    set_siren_mouth(SR, STATE.get('mouth', 0.0), t)
SHOTS_ = [((0.0, 6.5, 26.0), (0.0, 6.6, 0), 0.5, 1080, 1920, {}),
          ((1.0, 11.2, 4.6), (1.4, 10.4, -0.9), 1.0, 540, 960, {}),
          ((1.0, 11.0, 3.6), (1.4, 10.4, -0.9), 1.3, 540, 960, {'mouth': 1.0, 'stilt': -4}),
          ((0.0, 6.2, 10.5), (1.2, 6.8, -1.0), 0.8, 540, 960, {'sarms': 'hands', 'shands': [[-0.35, 1.1, 0.5], [0.4, 1.0, 0.55]], 'shunch': 0.5, 'mouth': 1.0}),
          ((-1.8, 1.4, 4.4), (-1.6, 1.15, 1.2), 1.0, 540, 960, {'jarms': 'raise'})]
for i, (c, a, t, w, h, st) in enumerate(SHOTS_):
    STATE.clear(); STATE.update(st)
    setup(t); S.render.resolution_x, S.render.resolution_y = w, h
    if i in (1, 2):   # aim at the horns wherever the rig puts them
        bpy.context.view_layer.update(); hw = ROOT.matrix_world.inverted() @ SR['faceF'].matrix_world.translation
        a = (hw.x - OX, hw.y - 0.6, hw.z); c = (a[0] + (2.8 if i == 1 else 1.6), a[1] + 0.2, a[2] + (3.6 if i == 1 else 2.8))
    cam.location = B(c); tgt.location = B(a)
    S.render.filepath = os.path.join(OUT, f'f{i:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('SHEETDONE')
