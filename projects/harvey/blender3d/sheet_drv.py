# Cast design sheet: full lineup + one close-up per character (bedroom/office backdrop, soft 3-point light).
def B(p): return Vector((p[0], -p[2], p[1]))
obj('floor', g_plane(30, 30), mat_toon('#8f8a84', 0.8, 0.1), rot=(-P2, 0, 0), ink=0)
obj('wall', g_plane(30, 8), mat_toon('#cfd8e0', 0.9, 0.05), loc=(0, 4, -3), ink=0)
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
LINE = [('kid', -2.75, 'nervous', {'L': 'hang', 'R': 'hang'}, [None, None]), ('pip', -1.65, 'scheme', {'L': 'hip', 'R': 'point'}, [None, None]),
        ('david', -0.55, 'smugsmile', {'L': 'pocket', 'R': 'pocket'}, [None, None]), ('doc', 0.55, 'think', {'L': 'hang', 'R': 'chin'}, [None, None]),
        ('cop', 1.65, 'deadpan', {'L': 'hip', 'R': 'hip'}, [None, None]), ('cacilia', 2.75, 'shock', {'L': 'hang', 'R': 'mouth'}, [None, None])]
HV = make_dog('harvey', '#1c1a1f', size=0.9, belly='#2a272e'); HV['root'].location = (-1.1, 0, 0.9); HV['root'].rotation_euler = (0, 0.5, 0)
SD = make_dog('snowy', '#f2efe8', size=0.55, collar='#3f86c9'); SD['root'].location = (2.2, 0, 0.9); SD['root'].rotation_euler = (0, -0.6, 0)
pose_dog(HV, 0.3); pose_dog(SD, 1.1)
def setup(t):
    for k, x, ex, arms, props in LINE:
        c = ch[k]; sc = 0.66 if k == 'kid' else 0.88; c.root.scale = (sc, sc, sc); c.place(x, 0, 0, 0)
        c.pose(card_pose(dict(expr=ex, tint=(('#b48cf0', 0.45) if k == 'pip' else None), **arms), t, hash(k) % 7)); c.set_props(props, 0, 0)
SHOTS_ = [((0.0, 1.4, 7.6), (0.0, 0.9, 0), 0.5, 1800, 900), ((-1.1, 1.0, 2.6), (-1.1, 0.6, 0.9), 0.5, 540, 960)] + [((x, 1.55, 1.6), (x, 1.35, 0), 1.0, 540, 960) for _, x, *_ in LINE]
for i, (c, a, t, w, h) in enumerate(SHOTS_):
    setup(t); S.render.resolution_x, S.render.resolution_y = w, h
    cam.location = B(c); tgt.location = B(a)
    S.render.filepath = os.path.join(OUT, f'f{i:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('SHEETDONE')
