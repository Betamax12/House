# Cast design sheet: full lineup + one close-up per character (bedroom/office backdrop, soft 3-point light).
def B(p): return Vector((p[0], -p[2], p[1]))
obj('floor', g_plane(30, 30), mat_toon('#c79a66', 0.8, 0.1), rot=(-P2, 0, 0), ink=0)
obj('wall', g_plane(30, 8), mat_toon('#f0d9a8', 0.9, 0.05), loc=(0, 4, -3), ink=0)
for x in (-3, -1, 1, 3): obj('star', g_sphere(0.06, 8, 6), mat_emit('#ffffff', 1.5), loc=(x, 3.2 + 0.3 * (x % 2), -2.95), ink=0)
W.node_tree.nodes['Background'].inputs[0].default_value = hexc('#e8e0f0'); W.node_tree.nodes['Background'].inputs[1].default_value = 0.6
def light(kind, loc, rot, e, col, size=1.0):
    d = bpy.data.lights.new(kind, kind); d.energy = e; d.color = hexc(col)[:3]
    if kind == 'SUN': d.angle = 0.2
    else: d.shape = 'DISK'; d.size = size
    o = bpy.data.objects.new(kind, d); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
light('SUN', (0, 0, 10), (math.radians(50), 0, math.radians(-35)), 3.2, '#fff1dc')
light('AREA', (-4, 3, 3), (math.radians(60), 0, math.radians(-125)), 250, '#cfe0ff', 4)
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.angle = math.radians(40)
tgt = bpy.data.objects.new('tgt', None); S.collection.objects.link(tgt)
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
import json
CAST = json.load(open(os.path.join(C3_TEX, '..', 'cast.json')))['chars']
ch = {k: Char3D(dict(v, name=k), k) for k, v in CAST.items()}
LINE = [('you', -1.8, 'shock', {'L': 'up', 'R': 'holdUp'}, [None, 'alarmclock']), ('boss', -0.6, 'angry', {'L': 'hip', 'R': 'point'}, [None, None]),
        ('tropa', 0.6, 'grin', {'L': 'hang', 'R': 'holdUp'}, [None, 'phone']), ('cowork', 1.75, 'smile', {'L': 'hang', 'R': 'wave'}, [None, None])]
def setup(t):
    for k, x, ex, arms, props in LINE:
        c = ch[k]; c.root.scale = (0.88, 0.88, 0.88); c.place(x, 0, 0, 0)
        c.pose(card_pose(dict(expr=ex, **arms), t, hash(k) % 7)); c.set_props(props, 0, 0)
SHOTS_ = [((0.0, 1.2, 4.9), (0.0, 0.95, 0), 0.5, 1600, 900)] + [((x, 1.55, 1.6), (x, 1.35, 0), 1.0, 540, 960) for _, x, *_ in LINE]
for i, (c, a, t, w, h) in enumerate(SHOTS_):
    setup(t); S.render.resolution_x, S.render.resolution_y = w, h
    cam.location = B(c); tgt.location = B(a)
    S.render.filepath = os.path.join(OUT, f'f{i:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('SHEETDONE')
