# Cast design sheet: full lineup + one close-up per character (bedroom/office backdrop, soft 3-point light).
def B(p): return Vector((p[0], -p[2], p[1]))
obj('floor', g_plane(30, 30), mat_toon('#3a3550', 0.8, 0.1), rot=(-P2, 0, 0), ink=0)
obj('wall', g_plane(30, 8), mat_toon('#2a3558', 0.9, 0.05), loc=(0, 4, -3), ink=0)
for x in (-3, -1, 1, 3): obj('star', g_sphere(0.06, 8, 6), mat_emit('#ffffff', 1.5), loc=(x, 3.2 + 0.3 * (x % 2), -2.95), ink=0)
W.node_tree.nodes['Background'].inputs[0].default_value = hexc('#1a2440'); W.node_tree.nodes['Background'].inputs[1].default_value = 0.5
def light(kind, loc, rot, e, col, size=1.0):
    d = bpy.data.lights.new(kind, kind); d.energy = e; d.color = hexc(col)[:3]
    if kind == 'SUN': d.angle = 0.2
    else: d.shape = 'DISK'; d.size = size
    o = bpy.data.objects.new(kind, d); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
light('SUN', (0, 0, 10), (math.radians(50), 0, math.radians(-35)), 1.6, '#c8d4ff')
light('AREA', (-4, 3, 3), (math.radians(60), 0, math.radians(-125)), 400, '#6fa8ff', 4)
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.angle = math.radians(40)
tgt = bpy.data.objects.new('tgt', None); S.collection.objects.link(tgt)
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
import json
CAST = json.load(open(os.path.join(C3_TEX, '..', 'cast.json')))['chars']
ch = {k: Char3D(dict(v, name=k), k) for k, v in CAST.items()}
JS = make_jason('jason'); JF = make_jeff('jeff'); blood_jason(JS, 'jason'); blood_jeff(JF, 'jeff')
STATE = {}
def setup(t):
    c = ch['camper']; c.root.scale = (0.66, 0.66, 0.66); c.place(-1.7, 0, 0.3, 15)
    c.pose(card_pose(dict(expr='shock', L='mouth', R='holdUp'), t, 3)); c.set_props([None, 'phone'], 0, 0)
    pose_jason(JS, (-0.55, 0, 0), 12, t, arms=STATE.get('jarms', 'hang'), swing=STATE.get('swing', 0), hands=STATE.get('jhands'))
    pose_jason(JF, (0.95, 0, 0.05), -22, t, arms=STATE.get('farms', 'hands'), hands=STATE.get('fhands', [[-0.4, 0.8, 0.25], [0.42, 1.12, 0.5]]),
               hunch=STATE.get('fhunch', 0.18), crouch=STATE.get('fcrouch', 0.25), head_tilt=STATE.get('ftilt', -8), mach_roll=1.57)
    set_blood(JS, STATE.get('bj', 0.6)); set_blood(JF, STATE.get('bf', 0.3)); set_jeff_face(JF, STATE.get('dead', False))
JSC = JEFF_SC
SHOTS_ = [((0.0, 1.5, 6.4), (-0.05, 1.2, 0), 0.5, 1800, 900, {}),
          ((-0.5, 1.75, 3.0), (-0.52, 1.5, 0), 1.0, 540, 960, {'jarms': 'raise', 'bj': 1.0}),
          ((0.6, 1.95, 1.55), (0.9, 1.78, 0.05), 1.0, 540, 960, {'bf': 0.6}),
          ((0.7, 1.6, 2.7), (0.92, 1.25, 0.05), 1.3, 540, 960, {'fhands': [[-0.45, 1.2, 0.45], [0.32, 2.05, 0.1]], 'fcrouch': 0.4, 'bf': 1.0}),
          ((0.6, 1.9, 1.55), (0.9, 1.75, 0.05), 1.0, 540, 960, {'dead': True, 'bf': 1.0, 'ftilt': 12}),
          ((-1.5, 1.0, 1.7), (-1.7, 0.75, 0.3), 1.0, 540, 960, {})]
for i, (c, a, t, w, h, st) in enumerate(SHOTS_):
    STATE.clear(); STATE.update(st)
    setup(t); S.render.resolution_x, S.render.resolution_y = w, h
    cam.location = B(c); tgt.location = B(a)
    S.render.filepath = os.path.join(OUT, f'f{i:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('SHEETDONE')
