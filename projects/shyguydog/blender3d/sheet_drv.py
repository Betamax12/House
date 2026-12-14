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
ch = {k: Char3D(dict(v, name=k), k) for k, v in CAST.items() if k != 'shy'}
LINE = [('you', -1.25, 'nervous', {'L': 'hang', 'R': 'mouth'}, (0.66, 0.66, 0.66), 15),
        ]
DG = make_dog('dog'); SH = make_shy('shy')
STATE = {'shy': 'neutral', 'mouth': 0.0, 'rip': 0.0}
def setup(t):
    for k, x, ex, arms, sc, yaw in LINE:
        c = ch[k]; c.root.scale = sc; c.place(x, 0, 0, yaw)
        if k == 'shy': ex = STATE['shy']; arms = {'L': 'up', 'R': 'up'} if ex == 'shock' else arms
        c.pose(card_pose(dict(expr=ex, **arms), t, hash(k) % 7)); c.set_props([None, None], 0, 0)
    pose_shy(SH, (-0.1, 0, 0), 0, t, arms='up' if STATE['shy'] == 'shock' else 'hang', scream=1.0 if STATE['shy'] == 'shock' else 0.0)
    pose_dog(DG, (1.15, 0, 0.1), -25, t, mouth=STATE['mouth'], rip=STATE['rip'], f=int(t * 30))
SHOTS_ = [((0.0, 1.5, 5.6), (0.0, 1.15, 0), 0.5, 1800, 900, {}),
          ((0.0, 1.6, 4.6), (0.0, 1.25, 0), 0.5, 540, 960, {}),
          ((-1.25, 0.95, 1.3), (-1.25, 0.85, 0), 1.0, 540, 960, {}),
          ((-0.1, 2.0, 2.6), (-0.1, 1.95, 0), 1.0, 540, 960, {}),
          ((0.4, 2.2, 3.0), (-0.1, 2.15, 0), 1.0, 540, 960, {'shy': 'shock'}),
          ((0.95, 0.95, 1.8), (1.1, 0.68, 0), 1.0, 540, 960, {}),
          ((0.95, 0.95, 1.8), (1.1, 0.68, 0), 1.0, 540, 960, {'mouth': 1.0}),
          ((3.3, 1.35, 2.9), (1.15, 0.75, 0.1), 1.0, 540, 960, {'mouth': 1.0, 'rip': 1.0})]
for i, (c, a, t, w, h, st) in enumerate(SHOTS_):
    STATE.update({'shy': 'neutral', 'mouth': 0.0, 'rip': 0.0}); STATE.update(st)
    setup(t); S.render.resolution_x, S.render.resolution_y = w, h
    cam.location = B(c); tgt.location = B(a)
    S.render.filepath = os.path.join(OUT, f'f{i:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('SHEETDONE')
