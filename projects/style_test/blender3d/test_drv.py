# Style test: two railroad-style characters, pose-to-pose acting, low wide camera. 6 s @ 30 fps.
def B(p): return Vector((p[0], -p[2], p[1]))
obj('ground', g_plane(60, 60), mat_toon('#b9714a', 0.95, 0.05), rot=(-P2, 0, 0), ink=0)
for z in range(-14, 4):   # sleepers + rails running away from camera
    obj('sleeper', g_box(1.9, 0.08, 0.26), mat_toon('#6b4a35', 0.9, 0.05), loc=(0.9, 0.04, z * 0.62), ink=0.004)
for x in (0.35, 1.45):
    obj('rail', g_box(0.07, 0.1, 12), mat_toon('#9aa3ab', 0.35, 0.6), loc=(x, 0.12, -4.5), ink=0.004)
for i in range(60):
    r = random.Random(i); obj('rock', g_sphere(0.05 + 0.05 * r.random(), 8, 6), mat_toon(r.choice(['#c98a6a', '#8f6a5a', '#d9b39a']), 0.9, 0.05), loc=(r.uniform(-3, 4), 0.02, r.uniform(-8, 2)), ink=0.003)
obj('cliff', g_box(14, 7, 1), mat_toon('#d0663e', 0.95, 0.05), loc=(-2, 3.5, -9), ink=0)
W.node_tree.nodes['Background'].inputs[0].default_value = hexc('#7fb2ec'); W.node_tree.nodes['Background'].inputs[1].default_value = 0.9
def light(kind, loc, rot, e, col, size=1.0):
    d = bpy.data.lights.new(kind, kind); d.energy = e; d.color = hexc(col)[:3]
    if kind == 'SUN': d.angle = 0.1
    else: d.shape = 'DISK'; d.size = size
    o = bpy.data.objects.new(kind, d); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
light('SUN', (0, 0, 10), (math.radians(55), 0, math.radians(150)), 4.0, '#ffe2bf')     # warm back-side key (rim on the characters)
light('AREA', (3, 4, 3), (math.radians(60), 0, math.radians(35)), 180, '#bcd4ff', 5)
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.lens = 18
tgt = bpy.data.objects.new('tgt', None); S.collection.objects.link(tgt)
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
import json
CAST = json.load(open(os.path.join(C3_TEX, '..', 'cast.json')))['chars']
ch = {k: Char3D(dict(v, name=k), k) for k, v in CAST.items()}
# beats: (start_s, who, opts)  -- each beat holds until that character's next beat
BEATS = [
 (0.0, 'eng', dict(pose='crouch', expr='smirk', L='knee', R='saw')),
 (0.0, 'boss', dict(expr='stern', L='hip', R='cane')),
 (1.3, 'eng', dict(pose='crouch', expr='scheme', L='knee', R='saw')),
 (1.9, 'boss', dict(expr='fume', L='hip', R='cane', lean=0.0, talk=0.0)),
 (2.2, 'eng', dict(expr='deadpan', L='hang', R='hip')),
 (2.6, 'boss', dict(expr='fume', L='fist', R='cane', lean=0.9, talk=0.8, fume=1.0, tint=0.85)),
 (4.2, 'eng', dict(expr='unimpressed', L='pocket', R='pocket', look=-0.5)),
 (4.5, 'boss', dict(expr='shock', L='shrug', R='shrug', lean=0.0)),
 (5.2, 'eng', dict(expr='grin', L='lapel', R='hip', look=-0.3)),
]
POS = {'eng': (0.6, 0, 0.0), 'boss': (-0.7, 0, -0.35)}
def opts_at(who, t):
    cur, start = None, 0.0
    for s0, w, o in BEATS:
        if w == who and s0 <= t: cur, start = o, s0
    return dict(cur), start
def arm_blend(who, t, o, start):   # arms snap from the previous beat's pose over 0.25 s
    prev = None
    for s0, w, o2 in BEATS:
        if w == who and s0 < start: prev = o2
    if prev:
        u = min(1.0, (t - start) / 0.25)
        for k_ in ('L', 'R'):
            if prev.get(k_) != o.get(k_) and u < 1: o[k_] = {'a': prev.get(k_, 'hang'), 'b': o.get(k_, 'hang'), 't': u}
        for k_ in ('lean', 'tint'):
            a_, b_ = prev.get(k_, 0) or 0, o.get(k_, 0) or 0
            if a_ != b_: o[k_] = a_ + (b_ - a_) * min(1.0, (t - start) / (0.3 if k_ == 'lean' else 0.5))
    return o
CAMK = [(0, (1.9, 0.35, 2.1), (0.3, 0.8, -0.2)), (1.8, (1.3, 0.55, 1.5), (0.0, 0.95, -0.2)), (2.6, (0.15, 0.5, 2.0), (-0.25, 1.0, -0.25)),
        (4.2, (0.3, 0.55, 2.2), (-0.25, 0.95, -0.2)), (6.0, (1.6, 0.9, 2.6), (0.0, 0.85, -0.3))]
def camat(t):
    for i in range(len(CAMK) - 1):
        a, b = CAMK[i], CAMK[i + 1]
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0]); u = 1 - (1 - min(1.0, u * 1.6)) ** 3 * 0.85 - 0.15 * (1 - u)   # fast-in, slow drift
            return [a[1][j] + (b[1][j] - a[1][j]) * u for j in range(3)], [a[2][j] + (b[2][j] - a[2][j]) * u for j in range(3)]
    return CAMK[-1][1], CAMK[-1][2]
for f in FR:
    t = f / 30.0
    for who, c in ch.items():
        o, st0 = opts_at(who, t); o = arm_blend(who, t, o, st0); o['_age'] = t - st0
        x, y, z = POS[who]; cy = math.degrees(math.atan2(0.9 - x, 2.0 - z))
        yaw = cy + (25 if who == 'eng' else -10) + (-35 if who == 'boss' and (o.get('lean') or 0) > 0.3 else 0)
        c.root.scale = (0.88, 0.88, 0.88); c.place(x, y, z, yaw); c.pose(card_pose(o, t, 1.3 if who == 'eng' else 4.1))
    cp, ca = camat(t); cam.location = B(cp); tgt.location = B(ca)
    S.render.filepath = os.path.join(OUT, f'f{f:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('TESTDONE')
