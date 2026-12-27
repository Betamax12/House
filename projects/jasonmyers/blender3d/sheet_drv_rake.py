# Cast design sheet for Jason vs the Rake: lineup + close-ups in a dark shack (lantern key + cold moon rim).
OX = 900.0
def B(p): return Vector((p[0] + OX, -p[2], p[1]))
WOOD = mat_toon('#4a3a2e', 0.9, 0.03); WOODd = mat_toon('#2f251c', 0.9, 0.03)
obj('floor', g_plane(30, 30), WOOD, loc=(OX, 0, 0), rot=(-P2, 0, 0), ink=0)
for k in range(-12, 13): obj('plank', g_box(0.02, 0.01, 30), WOODd, loc=(OX + k * 0.26, 0.005, 0), ink=0)
obj('wall', g_plane(30, 8), mat_toon('#3a2c22', 0.9, 0.05), loc=(OX, 4, -3), ink=0)
for k in range(-14, 15): obj('board', g_box(0.025, 8, 0.03), mat_toon('#24190f', 0.9, 0.05), loc=(OX + k * 0.32, 4, -2.97), ink=0)
obj('beam', g_box(8, 0.22, 0.22), WOODd, loc=(OX, 2.95, -1.0), ink=0.01)
obj('moonwin', g_plane(0.8, 0.9), mat_emit('#b8c8ff', 0.5), loc=(OX + 2.4, 2.9, -2.95), ink=0)
# the bed (iron frame + stained mattress) and the lantern table
IRON = mat_toon('#2a2624', 0.5, 0.4); MAT = mat_toon('#8f846a', 0.95, 0.02); STAIN = mat_toon('#5a3a22', 0.95, 0.02)
bx, bz = OX - 2.3, -1.6
obj('mattress', g_box(1.0, 0.18, 2.0), MAT, loc=(bx, 0.48, bz), ink=0.01)
obj('stain', g_box(0.5, 0.005, 0.6), STAIN, loc=(bx + 0.1, 0.575, bz + 0.3), ink=0)
for sx in (-1, 1):
    for sz in (-1, 1): obj('post', g_cyl(0.025, 0.025, 0.9 if sz < 0 else 0.6, 8), IRON, loc=(bx + sx * 0.5, (0.45 if sz < 0 else 0.3), bz + sz * 1.0), ink=0.004)
obj('table', g_box(0.6, 0.06, 0.5), WOODd, loc=(OX + 2.2, 0.75, -1.4), ink=0.008)
for sx in (-1, 1): obj('tleg', g_box(0.05, 0.75, 0.05), WOODd, loc=(OX + 2.2 + sx * 0.25, 0.375, -1.4), ink=0.004)
obj('lantern', g_cyl(0.08, 0.08, 0.22, 12), mat_emit('#ffb54a', 3.0), loc=(OX + 2.2, 0.9, -1.4), ink=0.004)
W.node_tree.nodes['Background'].inputs[0].default_value = hexc('#140f0c'); W.node_tree.nodes['Background'].inputs[1].default_value = 0.4
def light(kind, loc, rot, e, col, size=1.0):
    d = bpy.data.lights.new(kind, kind); d.energy = e; d.color = hexc(col)[:3]
    if kind == 'SUN': d.angle = 0.2
    elif kind == 'POINT': d.shadow_soft_size = size
    else: d.shape = 'DISK'; d.size = size
    o = bpy.data.objects.new(kind, d); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
light('SUN', (OX, 0, 10), (math.radians(50), 0, math.radians(-35)), 0.9, '#b8c8ff')
light('POINT', B((2.2, 1.1, -1.4)), (0, 0, 0), 260, '#ffa040', 0.2)
light('AREA', (OX + 3, 3, 2.5), (math.radians(60), 0, math.radians(125)), 360, '#ffb070', 3)
light('AREA', (OX - 4, 3, 3), (math.radians(60), 0, math.radians(-125)), 300, '#7a9cff', 4)
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.angle = math.radians(40)
tgt = bpy.data.objects.new('tgt', None); S.collection.objects.link(tgt)
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
JS = make_jason('jason'); blood_jason(JS, 'jason'); RK = make_rake('rake')
STATE = {}
def setup(t):
    pose_jason(JS, (OX - 0.75, 0, 0), 14, t, arms=STATE.get('jarms', 'hang'), hunch=0.14)
    set_blood(JS, STATE.get('bj', 0.6))
    pose_jason(RK, (OX + 0.85, 0, -0.1), -24, t, arms='hands', hands=STATE.get('rhands', [[-0.42, 0.95, 0.42], [0.46, 1.05, 0.46]]),
               hunch=STATE.get('rhunch', 0.75), crouch=STATE.get('rcrouch', 0.5), head_tilt=STATE.get('rtilt', -28), head_turn=STATE.get('rturn', 0))
    set_rake_mouth(RK, STATE.get('mouth', 0)); set_rake_cuts(RK, 0); set_rake_fingers(RK, 0, STATE.get('curl', 0.4))
def headpos(D):
    bpy.context.view_layer.update(); return ROOT.matrix_world.inverted() @ D['head'].matrix_world.translation
SHOTS_ = [('wide', (0.0, 1.35, 6.4), (0.0, 1.05, 0), 0.5, 1600, 900, {}),
          ('face', None, None, 1.0, 540, 960, {}),
          ('mouth', None, None, 1.0, 540, 960, {'mouth': 1, 'rtilt': -12}),
          ('full', (1.9, 1.3, 3.8), (0.85, 1.0, -0.1), 1.0, 540, 960, {'rhands': [[-0.6, 1.6, 0.3], [0.62, 1.7, 0.35]], 'rtilt': -36, 'rcrouch': 0.35, 'mouth': 1, 'curl': 0.8}),
          ('jason', (-0.55, 1.9, 2.4), (-0.75, 1.62, 0), 1.0, 540, 960, {'jarms': 'raise', 'bj': 0.8})]
for i, (nm, c, a, t, w, h, st) in enumerate(SHOTS_):
    STATE.clear(); STATE.update(st)
    setup(t); S.render.resolution_x, S.render.resolution_y = w, h
    if c is None:
        hp = headpos(RK); a = (hp.x - OX, hp.y - 0.02, hp.z); c = (hp.x - OX - 0.25, hp.y + 0.05, hp.z + 0.95)
    cam.location = B(c); tgt.location = B(a)
    S.render.filepath = os.path.join(OUT, f'f{i:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('SHEETDONE')
