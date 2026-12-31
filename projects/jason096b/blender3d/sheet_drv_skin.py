# Cast design sheet for Jason vs the Skinwalker: lineup + close-ups (dark boathouse backdrop, moonlight + warm rim).
OX = 900.0
def B(p): return Vector((p[0] + OX, -p[2], p[1]))
WOOD = mat_toon('#4a3a2e', 0.9, 0.03); WOODd = mat_toon('#33281f', 0.9, 0.03)
obj('floor', g_plane(30, 30), WOOD, loc=(OX, 0, 0), rot=(-P2, 0, 0), ink=0)
for k in range(-12, 13): obj('plank', g_box(0.02, 0.01, 30), WOODd, loc=(OX + k * 0.28, 0.005, 0), ink=0)
obj('wall', g_plane(30, 8), mat_toon('#2c3040', 0.9, 0.05), loc=(OX, 4, -3), ink=0)
for k in range(-10, 11): obj('board', g_box(0.03, 8, 0.03), mat_toon('#1f2230', 0.9, 0.05), loc=(OX + k * 0.45, 4, -2.97), ink=0)
obj('moonwin', g_plane(1.0, 1.2), mat_emit('#c8d8ff', 0.45), loc=(OX + 2.6, 3.0, -2.95), ink=0)
W.node_tree.nodes['Background'].inputs[0].default_value = hexc('#141a2c'); W.node_tree.nodes['Background'].inputs[1].default_value = 0.5
def light(kind, loc, rot, e, col, size=1.0):
    d = bpy.data.lights.new(kind, kind); d.energy = e; d.color = hexc(col)[:3]
    if kind == 'SUN': d.angle = 0.2
    else: d.shape = 'DISK'; d.size = size
    o = bpy.data.objects.new(kind, d); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
light('SUN', (OX, 0, 10), (math.radians(50), 0, math.radians(-35)), 1.8, '#c8d4ff')
light('AREA', (OX - 4, 3, 3), (math.radians(60), 0, math.radians(-125)), 420, '#6fa8ff', 4)
light('AREA', (OX + 4, -2, 2.5), (math.radians(65), 0, math.radians(120)), 300, '#ffb070', 3)
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.angle = math.radians(40)
tgt = bpy.data.objects.new('tgt', None); S.collection.objects.link(tgt)
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
import json
CAST = json.load(open(os.path.join(C3_TEX, '..', 'cast.json')))['chars']
ch = {k: Char3D(dict(v, name=k), k) for k, v in CAST.items()}
JS = make_jason('jason'); blood_jason(JS, 'jason'); SKW = make_skin('skin')
STATE = {}
def setup(t):
    c = ch['camper']; c.root.scale = (0.66, 0.66, 0.66); c.place(OX - 2.15, 0, 0.2, 12)
    c.pose(card_pose(dict(expr=STATE.get('cexpr', 'grin'), L='hang', R='hang', headTilt=STATE.get('ctilt', 8)), t, 3)); c.set_props([None, None], 0, 0)
    m = ch['mom']; m.root.scale = (0.86, 0.86, 0.86); m.place(OX - 1.05, 0, 0.1, 8)
    m.pose(card_pose(dict(expr=STATE.get('mexpr', 'beam'), L='hang', R='hang'), t, 3)); m.set_props([None, None], 0, 0)
    pose_jason(JS, (OX + 0.15, 0, 0), 4, t, arms=STATE.get('jarms', 'hang'), hunch=0.14)
    set_blood(JS, STATE.get('bj', 0.9))
    pose_jason(SKW, (OX + 1.55, 0, -0.1), -20, t, arms='hands', hands=STATE.get('shands', [[-0.34, 1.2, 0.5], [0.4, 1.28, 0.52]]),
               hunch=STATE.get('shunch', 0.7), crouch=STATE.get('scrouch', 0.45), head_tilt=STATE.get('stilt', -18), head_turn=STATE.get('sturn', 0))
    set_skin_face(SKW, STATE.get('face', 'smile')); set_skin_cuts(SKW, STATE.get('cuts', 0))
def headpos(D):
    bpy.context.view_layer.update(); return ROOT.matrix_world.inverted() @ D['head'].matrix_world.translation
SHOTS_ = [('wide', (0.0, 1.45, 7.2), (-0.15, 1.15, 0), 0.5, 1600, 900, {}),
          ('skin', None, None, 1.0, 540, 960, {}),
          ('skull', None, None, 1.0, 540, 960, {'face': 'skull', 'cuts': 3}),
          ('full', (2.4, 1.35, 4.6), (1.55, 1.15, -0.1), 1.0, 540, 960, {'shands': [[-0.55, 1.7, 0.35], [0.6, 1.75, 0.4]], 'stilt': -30, 'scrouch': 0.4}),
          ('camper', (-1.95, 0.95, 1.75), (-2.1, 0.75, 0.2), 1.0, 540, 960, {'cexpr': 'grin'}),
          ('mom', (-0.85, 1.2, 2.0), (-1.03, 0.98, 0.1), 1.0, 540, 960, {}),
          ('jason', (0.3, 1.9, 2.4), (0.15, 1.65, 0), 1.0, 540, 960, {'jarms': 'raise', 'bj': 1.0})]
for i, (nm, c, a, t, w, h, st) in enumerate(SHOTS_):
    STATE.clear(); STATE.update(st)
    setup(t); S.render.resolution_x, S.render.resolution_y = w, h
    if c is None:
        hp = headpos(SKW); sd_ = 0.85 if nm == 'skull' else 0.35; a = (hp.x - OX, hp.y + (0.12 if nm == 'skull' else 0.0), hp.z); c = (hp.x - OX + sd_, hp.y + 0.15, hp.z + (1.45 if nm == 'skull' else 1.15))
    cam.location = B(c); tgt.location = B(a)
    S.render.filepath = os.path.join(OUT, f'f{i:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('SHEETDONE')
