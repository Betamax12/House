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
JS = make_jason('jason'); WN = make_wendigo('wen')
STATE = {}
def setup(t):
    c = ch['camper']; c.root.scale = (0.66, 0.66, 0.66); c.place(-1.55, 0, 0.2, 15)
    c.pose(card_pose(dict(expr='shock', L='mouth', R='hang'), t, 3)); c.set_props([None, None], 0, 0)
    pose_jason(JS, (-0.45, 0, 0), 8, t, arms=STATE.get('jarms', 'hang'), swing=STATE.get('swing', 0), mask=STATE.get('mask', 1))
    pose_wen(WN, (1.0, 0, -0.1), -22, t, arms=STATE.get('warms', 'hang'), jaw=STATE.get('jaw', 0), split=STATE.get('split', 0))
SHOTS_ = [((0.0, 1.6, 6.6), (0.0, 1.35, 0), 0.5, 1800, 900, {}),
          ((-0.3, 2.05, 1.6), (-0.42, 1.95, 0), 1.0, 540, 960, {}),
          ((-0.2, 1.7, 3.0), (-0.42, 1.45, 0), 1.0, 540, 960, {'jarms': 'raise'}),
          ((-0.3, 2.05, 1.6), (-0.42, 1.95, 0), 1.0, 540, 960, {'mask': 0}),
          ((0.6, 2.3, 2.2), (0.95, 2.3, 0), 1.0, 540, 960, {}),
          ((0.6, 2.3, 2.2), (0.95, 2.3, 0), 1.0, 540, 960, {'jaw': 1.0, 'warms': 'reach'}),
          ((2.6, 1.8, 3.6), (1.0, 1.4, 0), 1.0, 540, 960, {'split': 1.0}),
          ((-1.3, 1.0, 1.6), (-1.55, 0.75, 0.2), 1.0, 540, 960, {})]
for i, (c, a, t, w, h, st) in enumerate(SHOTS_):
    STATE.clear(); STATE.update(st)
    setup(t); S.render.resolution_x, S.render.resolution_y = w, h
    cam.location = B(c); tgt.location = B(a)
    S.render.filepath = os.path.join(OUT, f'f{i:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('SHEETDONE')
