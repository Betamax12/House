# Laika sets (replaces blender/parts/d_sets_example.py via `python build.py --sets projects/laika/blender/sets_laika.py`).
# Coordinates: three.js Y-up metres under ROOT. One group per set at its own X offset.
SETS = {}; SET_X = {}; SET_LOOK = {}
RNG = random.Random(1957)

# ---------- helpers ----------
def lathe(prof, seg=32, caps=True):
    """prof = [(radius, y), ...] bottom to top -> closed surface of revolution around Y with UVs (u around, v up)."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); rings = []
    for r, y in prof: rings.append([bm.verts.new((math.cos(j / seg * 2 * math.pi) * r, y, -math.sin(j / seg * 2 * math.pi) * r)) for j in range(seg)])
    n = len(prof)
    for i in range(n - 1):
        for j in range(seg):
            f = bm.faces.new([rings[i][j], rings[i][(j + 1) % seg], rings[i + 1][(j + 1) % seg], rings[i + 1][j]])
            for l, (a, b) in zip(f.loops, [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]): l[uv].uv = (a / seg, b / (n - 1))
    for ring, rev in ((rings[0], True), (rings[-1], False)) if caps else ():
        if ring[0].co.xz.length > 1e-4: bm.faces.new(list(reversed(ring)) if rev else ring)
    return bm
def beams(segs, r=0.08, seg=4):
    """Many straight beams [(p0, p1), ...] in one mesh (square section by default)."""
    bm = bmesh.new()
    for p0, p1 in segs:
        a, b = Vector(p0), Vector(p1); d = (b - a).normalized()
        up = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0)); n1 = d.cross(up).normalized(); n2 = d.cross(n1)
        R_ = [[bm.verts.new(p + (n1 * math.cos(j / seg * 6.283 + 0.785) + n2 * math.sin(j / seg * 6.283 + 0.785)) * r) for j in range(seg)] for p in (a, b)]
        for j in range(seg): bm.faces.new([R_[0][j], R_[1][j], R_[1][(j + 1) % seg], R_[0][(j + 1) % seg]])
        bm.faces.new(list(reversed(R_[0]))); bm.faces.new(R_[1])
    return bm
def lattice(w, d, h, step=2.0, r=0.07):
    """Square lattice tower (4 legs + X bracing), base centred at the origin."""
    c = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]; S_ = []
    for x, z in c: S_.append(((x, 0, z), (x, h, z)))
    k = 0; y = 0.0
    while y < h - 1e-6:
        y1 = min(h, y + step)
        for i in range(4):
            (x0, z0), (x1, z1) = c[i], c[(i + 1) % 4]
            S_.append(((x0, y1, z0), (x1, y1, z1)))
            S_.append(((x0, y, z0), (x1, y1, z1)) if k % 2 == 0 else ((x1, y, z1), (x0, y1, z0)))
        y = y1; k += 1
    return beams(S_, r)
def merged(name, parts, mat, parent, ink=0.01):
    """parts = [(bm, (x, y, z)), ...] -> one object (fast to render, one ink shell)."""
    bm = bmesh.new()
    for b, (x, y, z) in parts:
        bmesh.ops.translate(b, vec=(x, y, z), verts=b.verts); me = bpy.data.meshes.new('t'); b.to_mesh(me); b.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    return obj(name, bm, mat, parent=parent, ink=ink)
def sign(name, w, h, loc, ry=0.0, parent=None, post=True):
    g_ = grp('sign_' + name, loc, (0, ry, 0), parent)
    obj('face', g_plane(w, h), mat_tex(name, unlit=True), (0, 0, 0.031), parent=g_, ink=0)
    obj('back', g_box(w + 0.06, h + 0.06, 0.06), mat_toon('#4a4038'), parent=g_, ink=0.008)
    if post:
        for s in (-1, 1): obj('post', g_box(0.08, loc[1] + h / 2, 0.08), mat_toon('#4a4038'), (s * w * 0.38, -(loc[1]) / 2 - h / 4, -0.05), parent=g_, ink=0.006)
    return g_
def crate(parent, x, z, s=1.0, col='#6f7a46', ry=0.0, y=0.0):
    c_ = grp('crate', (x, y, z), (0, ry, 0), parent)
    obj('box', g_rbox(0.8 * s, 0.6 * s, 0.6 * s, 0.03, 2), mat_toon(col), (0, 0.3 * s, 0), parent=c_, ink=0.01)
    for k in (-1, 1): obj('slat', g_box(0.82 * s, 0.07 * s, 0.62 * s), mat_toon('#4f5732'), (0, 0.3 * s + k * 0.18 * s, 0), parent=c_, ink=0.004)
    obj('star', g_cyl(0.07 * s, 0.07 * s, 0.01, 5), mat_toon('#c63a2f'), (0, 0.3 * s, 0.305 * s), (P2, 0, 0), c_, ink=0)
    return c_
def barrel(parent, x, z, col='#3f6f8f', y=0.0, lying=False):
    b_ = grp('barrel', (x, y + (0.3 if lying else 0), z), (P2 if lying else 0, RNG.random() * 3, 0), parent)
    obj('can', g_cyl(0.29, 0.29, 0.86, 20), mat_toon(col, 0.5), (0, 0 if lying else 0.43, 0), parent=b_, ink=0.01, smooth=True)
    for k in (0.2, 0.66): obj('hoop', g_torus(0.295, 0.018, 24, 6), mat_toon('#2c2a33'), (0, (k - 0.43) if lying else k, 0), (P2, 0, 0), b_, ink=0)
    return b_
STARS = []
NOV3PAGE = None

# ================================================================== LAUNCH PAD (pre-dawn, Nov 3 1957) ==================================================================
SET_X['pad'] = 0; PAD = grp('set_pad', (0, 0, 0)); SETS['pad'] = PAD
SET_LOOK['pad'] = ('#5a7fd0', 1.0, 2.8, (1.0, 0.6, 0.38))       # saturated blue pre-dawn sky, warm low dawn key from behind the pad
# ground: concrete apron on textured steppe, far hills, horizon glow, stars, moon
obj('steppe', g_plane(600, 600), mat_tex('steppe', rep=(60, 60), rough=0.95), (0, -0.02, 0), (-P2, 0, 0), PAD, ink=0)
obj('apron', g_plane(70, 50), mat_tex('concrete', rep=(7, 5), rough=0.9), (0, 0, 0), (-P2, 0, 0), PAD, ink=0)
obj('curb', g_box(70.6, 0.25, 0.3), mat_toon('#d8d2c4'), (0, 0.1, 25), parent=PAD, ink=0.01)
obj('pit', g_box(14, 0.05, 9), mat_toon('#2a2622'), (0, 0.005, -1), parent=PAD, ink=0.02)
obj('pitglow', g_box(13, 0.02, 8), mat_emit('#ff8a3d', 0.0), (0, 0.03, -1), parent=PAD, ink=0)
HILLS = [obj('hill', g_sphere(1, 18, 10), mat_toon(['#3a4470', '#323c66', '#45507a'][i % 3], 0.95), (-260 + i * 52, -6, -240 - (i % 3) * 25), parent=PAD, ink=0.004, smooth=True) for i in range(11)]
for i, h_ in enumerate(HILLS): s_ = 22 + (i * 37 % 17); h_.scale = (s_ * 1.8, s_ * 0.3, s_)
def mat_sky(name):
    m = bpy.data.materials.new('sky_' + name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeTexImage')
    p_ = os.path.join(DATA, 'tex', name + '.png')
    if os.path.exists(p_): t.image = img(p_); nt.links.new(t.outputs['Color'], e.inputs[0])
    e.inputs[1].default_value = 1.0; nt.links.new(e.outputs[0], o.inputs[0]); return m
SKY = obj('skydome', lathe([(338, -5), (338, 16), (312, 78), (247, 169), (130, 247), (0, 280)], 48), mat_sky('sky'), (0, 0, 0), parent=PAD, ink=0, shadow=False)
for p_ in SKY.data.polygons: p_.use_smooth = True
obj('moon', g_sphere(9, 24, 16), mat_emit('#fff4d6', 2.2), (70, 95, -290), parent=PAD, ink=0.004, shadow=False, smooth=True)
stm = mat_emit('#ffffff', 4.0)
STARS.append(merged('stars', [(g_octa(0.35 + RNG.random() * 0.5), (RNG.uniform(-240, 240), RNG.uniform(70, 200), RNG.uniform(-300, -250))) for _ in range(260)], stm, PAD, ink=0))

# the rocket: core stage + 4 conical strap-on boosters, nozzles, nose shroud; everything under ROCKET so it can lift off
ROCKET = grp('ROCKET', (0, 0, -1), parent=PAD)
RKM = mat_tex('rocket', rep=(1, 1), rough=0.45); GREY = mat_toon('#3c3f46', 0.4)
obj('core', lathe([(1.05, 3.0), (1.2, 4), (1.25, 20), (1.25, 25), (1.0, 26), (1.0, 31), (0.85, 32), (0.55, 34.5), (0.0, 36.2)], 40), RKM, parent=ROCKET, ink=0.03)
obj('interstage', g_cyl(1.03, 1.03, 1.2, 40), GREY, (0, 25.6, 0), parent=ROCKET, ink=0.02)
BOOST = []
for k in range(4):
    a = k * P2 + math.pi / 4; bx, bz = math.cos(a) * 2.05, -math.sin(a) * 2.05
    b_ = grp('booster', (bx, 0, bz), (0, a, 0), ROCKET); BOOST.append(b_)
    obj('bst', lathe([(0.95, 3.0), (1.05, 4.0), (0.95, 10), (0.55, 17), (0.18, 19.5), (0.0, 20.3)], 28), RKM, parent=b_, ink=0.025)
    obj('fin', g_box(0.06, 1.6, 1.0), mat_toon('#c63a2f'), (0.95, 3.9, 0), parent=b_, ink=0.008)
    for n in range(4):
        ang = n * P2 + 0.4; obj('noz', lathe([(0.32, 1.6), (0.22, 2.4), (0.18, 3.0)], 16), GREY, (math.cos(ang) * 0.45, 0, -math.sin(ang) * 0.45), parent=b_, ink=0.01)
for n in range(4):
    ang = n * P2 + 0.785; obj('cnoz', lathe([(0.34, 1.5), (0.24, 2.4), (0.2, 3.0)], 16), GREY, (math.cos(ang) * 0.5, 0, -math.sin(ang) * 0.5), parent=ROCKET, ink=0.01)
obj('noseport', g_torus(0.42, 0.07, 28, 8), mat_toon('#7d8590', 0.3, 0.6), (0, 31.6, 1.02), parent=ROCKET, ink=0.004)
obj('noseglass', g_cyl(0.42, 0.42, 0.02, 28), mat_toon('#1c2040', 0.1, 0.8), (0, 31.6, 0.99), (P2, 0, 0), ROCKET, ink=0)
FLAMES = []
fm = mat_emit('#ffb14a', 9.0); fm2 = mat_emit('#fff1b0', 14.0)
for k in range(5):
    p_ = (0, 0, 0) if k == 4 else (math.cos(k * P2 + math.pi / 4) * 2.05, 0, -math.sin(k * P2 + math.pi / 4) * 2.05)
    fg = grp('flame', p_, parent=ROCKET); FLAMES.append(fg)
    obj('fo', g_cone(0.9, 6.0, 16), fm, (0, -1.6, 0), (math.pi, 0, 0), fg, ink=0, shadow=False)
    obj('fi', g_cone(0.5, 4.0, 12), fm2, (0, -0.8, 0), (math.pi, 0, 0), fg, ink=0, shadow=False)
FLAMELIGHT = lamp(PAD, 0, 2, 3, energy=0, col=(1.0, 0.62, 0.3), r=2.0)

# launch support "tulip": 4 leaning lattice arms that hold the rocket and swing open at liftoff
ARMS = []
ARMM = mat_toon('#5a6b4a', 0.7)
for k in range(4):
    a = k * P2 + math.pi / 4
    pv = grp('armpivot', (math.cos(a) * 5.2, 0.3, -1 - math.sin(a) * 5.2), (0, a, 0), PAD); ARMS.append(pv)
    obj('arm', lattice(0.9, 0.9, 15, 1.5, 0.06), ARMM, (0, 0, 0), (0, 0, 0.18), pv, ink=0.006)
    obj('foot', g_box(1.6, 0.6, 1.6), mat_toon('#6a6458'), (0, 0.3, 0), parent=pv, ink=0.01)

# service gantry with platforms, stairs, lamps, a red-star banner
GAN = grp('gantry', (-10.5, 0, -2), parent=PAD)
GM = mat_toon('#b5523e', 0.65)
obj('tower', lattice(3.2, 3.2, 38, 2.0, 0.09), GM, parent=GAN, ink=0.008)
for y_ in (8, 16, 24, 31):
    obj('deck', g_box(6.0, 0.18, 3.0), mat_toon('#6d6a62'), (3.6, y_, 0), parent=GAN, ink=0.01)
    obj('rail', beams([((0.6, y_ + 0.9, 1.5), (6.6, y_ + 0.9, 1.5)), ((0.6, y_ + 0.9, -1.5), (6.6, y_ + 0.9, -1.5))] + [((0.6 + i, y_, 1.5), (0.6 + i, y_ + 0.9, 1.5)) for i in range(7)], 0.03), mat_toon('#e8c84a'), parent=GAN, ink=0.004)
    obj('glamp', g_sphere(0.16, 10, 8), mat_emit('#fff0c0', 6.0), (6.4, y_ + 1.3, 1.4), parent=GAN, ink=0.004, shadow=False)
obj('stairs', beams([((-1.6, i * 0.9, 1.7), (1.6, i * 0.9 + 0.9, 1.7)) for i in range(40)], 0.05), mat_toon('#3a3530'), parent=GAN, ink=0.004)
obj('cap', g_box(3.8, 1.4, 3.8), GM, (0, 38.7, 0), parent=GAN, ink=0.012)
obj('beacon', g_sphere(0.35, 12, 10), mat_emit('#ff3b2f', 8.0), (0, 39.7, 0), parent=GAN, ink=0.004, shadow=False)
BANNER = obj('banner', g_plane(2.4, 3.4), mat_tex('poster40', unlit=True), (0, 21, 1.65), parent=GAN, ink=0)

# floodlight towers aimed at the rocket (real light + glowing lamp banks)
FLOODS = []
for (x, z) in ((-24, 14), (24, 14), (-26, -20), (26, -20)):
    t_ = grp('flood', (x, 0, z), parent=PAD)
    obj('pole', lattice(1.0, 1.0, 18, 1.5, 0.05), mat_toon('#4a4f58'), parent=t_, ink=0.005)
    obj('bank', g_box(2.6, 1.6, 0.4), mat_toon('#2c2a33'), (0, 18.8, 0), (0, math.atan2(-x, -1 - z), 0), t_, ink=0.01)
    for i in range(3):
        for j in range(2): obj('lens', g_cyl(0.32, 0.32, 0.1, 14), mat_emit('#fff6dc', 7.0), (-0.8 + i * 0.8, 18.4 + j * 0.8, 0), (P2, math.atan2(-x, -1 - z), 0), t_, ink=0, shadow=False)
    L_ = bpy.data.lights.new('spot', 'SPOT'); L_.energy = 9000; L_.spot_size = math.radians(40); L_.spot_blend = 0.6; L_.color = (1.0, 0.95, 0.85); L_.shadow_soft_size = 0.15
    lo = bpy.data.objects.new('spot', L_); S.collection.objects.link(lo); lo.parent = t_; lo.location = (0, 18.4, 0)
    tgt = Vector((-x, 14 - 18.4, -1 - z)); lo.rotation_mode = 'QUATERNION'; lo.rotation_quaternion = tgt.to_track_quat('-Z', 'Y'); FLOODS.append(lo)

# bunker with lit slit windows, periscope and antennas
BUN = grp('bunker', (18, 0, -6), (0, -0.5, 0), PAD)
obj('dome', g_rbox(9, 3.2, 6, 0.6, 3), mat_toon('#8d8a7e'), (0, 1.6, 0), parent=BUN, ink=0.02)
for i in range(4): obj('slit', g_box(1.3, 0.28, 0.1), mat_emit('#ffd98a', 3.0), (-3 + i * 2, 2.1, 3.01), parent=BUN, ink=0.005, shadow=False)
obj('door', g_box(1.2, 2.0, 0.12), mat_toon('#4b5a3e'), (3.6, 1.0, 3.02), parent=BUN, ink=0.008)
N3 = grp('nov3post', (12.0, 0, 4.0), parent=PAD)
obj('n3post', g_box(0.12, 1.5, 0.12), mat_toon('#4a4038'), (0, 0.75, -0.08), parent=N3, ink=0.004)
obj('n3board', g_box(0.8, 0.95, 0.05), mat_toon('#5a3420'), (0, 1.6, -0.04), parent=N3, ink=0.006)
obj('nov3cal', g_plane(0.6, 0.75), mat_tex('nov3', unlit=True), (0, 1.6, 0.0), parent=N3, ink=0.003)
NOV3PAGE = obj('nov3page', g_plane(0.6, 0.75), mat_tex('nov3', unlit=True), (0, 1.6, 0.02), parent=N3, ink=0.003)
obj('peri', g_cyl(0.12, 0.12, 2.0, 10), mat_toon('#3c3f46'), (-2, 4.2, 0.5), parent=BUN, ink=0.006)
obj('ant', beams([((1.5, 3.2, 0), (1.5, 9, 0)), ((1.5, 8, 0), (2.6, 8.6, 0)), ((1.5, 8, 0), (0.4, 8.6, 0))], 0.04), mat_toon('#2c2a33'), parent=BUN, ink=0.004)
for i in range(14): obj('sand', g_sphere(0.45, 10, 6), mat_toon('#b9a676', 0.95), (-4.5 + i * 0.7, 0.25 + (i % 2) * 0.35, 3.7), parent=BUN, ink=0.006, smooth=True).scale = (1.0, 0.45, 0.6)

# fuel trailers, crates, barrels, cable runs, signs, flags: no empty floor
for k, (x, z, ry) in enumerate(((-17, 8, 0.3), (-20, -6, -0.2), (25, 15, 0.1))):
    tr = grp('fuel', (x, 0, z), (0, ry, 0), PAD)
    obj('tank', lathe([(0.0, -3.2), (1.0, -3.0), (1.1, -2.6), (1.1, 2.6), (1.0, 3.0), (0.0, 3.2)], 24), mat_toon(['#d8d4c8', '#7fa36b', '#d8d4c8'][k], 0.4), (0, 1.75, 0), (0, 0, P2), tr, ink=0.015)
    obj('frame', g_box(6.4, 0.25, 1.4), mat_toon('#2c2a33'), (0, 0.6, 0), parent=tr, ink=0.008)
    for s in (-1, 1):
        for xx in (-2.2, 2.2): tire(tr, (xx, 0.42, s * 0.75))
    obj('band', g_cyl(1.13, 1.13, 0.3, 24), mat_toon('#c63a2f'), (0, 1.75, 0), (0, 0, P2), tr, ink=0.004)
for i in range(16):
    x, z = RNG.uniform(-30, 30), RNG.uniform(-18, 22)
    if abs(x) < 8 and -10 < z < 8: continue
    crate(PAD, x, z, RNG.uniform(0.9, 1.3), RNG.choice(['#6f7a46', '#7d6a4a', '#5f6f7a']), RNG.random() * 3)
    if RNG.random() < 0.5: crate(PAD, x + 0.1, z, 0.9, '#6f7a46', RNG.random() * 3, y=0.62)
for i in range(18):
    x, z = RNG.uniform(-28, 28), RNG.uniform(-16, 22)
    if abs(x) < 8 and -10 < z < 8: continue
    barrel(PAD, x, z, RNG.choice(['#3f6f8f', '#c63a2f', '#e0b03a', '#5d7a4a']), lying=RNG.random() < 0.25)
CAB = mat_toon('#22201f', 0.6)
for k in range(7):
    x0, z0 = RNG.uniform(-14, 14), RNG.uniform(-12, 14); pts = [(x0, 0.06, z0)]
    for j in range(8): pts.append((pts[-1][0] + RNG.uniform(-2.5, 2.5), 0.06, pts[-1][2] + RNG.uniform(-1, 2.5)))
    obj('cable', g_tube(pts, 0.07, 6), CAB, parent=PAD, ink=0.004)
sign('sign_smoke', 2.8, 1.0, (-6.5, 1.6, 7.5), 0.25, PAD)
sign('sign_days', 2.6, 1.0, (9.5, 1.8, 6.5), -0.35, PAD)
sign('sign_pad', 3.2, 0.95, (-1.5, 1.4, 14.5), 0.0, PAD)
FLAGS = []
for i, x in enumerate((-30, -24, 24, 30)):
    fp = grp('flagpole', (x, 0, 22), parent=PAD)
    obj('pole', g_cyl(0.05, 0.07, 7, 8), mat_toon('#d8d2c4'), (0, 3.5, 0), parent=fp, ink=0.005)
    f_ = obj('flag', g_plane(2.2, 1.4), mat_toon('#c63a2f', 0.8), (1.1, 6.2, 0), parent=fp, ink=0.006); FLAGS.append(f_)
    obj('fstar', g_cyl(0.18, 0.18, 0.02, 5), mat_toon('#f0c75a'), (0.45, 6.5, 0.01), (P2, 0, 0), fp, ink=0)
# living environment: a searchlight sweep, birds (dark 3D gulls) circling, steam vents
BIRDS = []
for i in range(7):
    b_ = grp('bird', (0, 0, 0), parent=PAD); BIRDS.append(b_)
    obj('bb', g_sphere(0.16, 10, 8), mat_toon('#2b2a33'), parent=b_, ink=0.004, smooth=True)
    for s in (-1, 1): obj('wing', g_box(0.55, 0.03, 0.18), mat_toon('#2b2a33'), (s * 0.3, 0, 0), (0, 0, s * 0.35), b_, ink=0.004)
VENTS = [(-3.5, 0.4, 3.5), (3.8, 0.4, 3.2), (0.5, 0.4, -6.2)]

# ================================================================== per-frame life ==================================================================
LAUNCH = {'ignite': 10 ** 9, 'lift': 10 ** 9}   # set by the story once the timeline exists
if os.environ.get('LAIKA_LAUNCH'): LAUNCH['ignite'], LAUNCH['lift'] = map(int, os.environ['LAIKA_LAUNCH'].split(','))
def anim_pad(f):
    t = f / 30.0
    for i, b_ in enumerate(BIRDS):     # slow circling flock high over the pad
        a = t * 0.35 + i * 0.9; b_.location = (math.cos(a) * (40 + i * 3), 34 + 3 * math.sin(t + i), -20 + math.sin(a) * (30 + i * 2))
        b_.rotation_euler = (0, -a, 0.25 * math.sin(t * 6 + i))
        for c in b_.children: c.rotation_euler = (0, 0, c.rotation_euler[2] if c.name.startswith('bb') else math.copysign(0.35 + 0.5 * math.sin(t * 9 + i), c.location[0]))
    for i, fl in enumerate(FLAGS): fl.rotation_euler = (0, 0.25 * math.sin(t * 2.2 + i), 0.05 * math.sin(t * 3.1 + i))
    for o_ in STARS: o_.rotation_euler = (0, 0, 0)
    ig, lf = FXS.get('ignite', LAUNCH['ignite']), FXS.get('lift', LAUNCH['lift'])
    if NOV3PAGE: t3 = FXS.get('nov3', 0.0); NOV3PAGE.location = (-2.5 * t3, 1.6 + 2.8 * t3, 0.02 - 2.0 * t3); NOV3PAGE.rotation_euler = (t3 * 2, t3 * 5, t3 * 3); NOV3PAGE.hide_render = t3 >= 0.99
    burn = clamp((f - ig) / 12.0); rise = max(0.0, f - lf) / 30.0
    ROCKET.location = (0, 0.5 * 9.0 * rise * rise + 2.0 * rise, -1)
    for fg in FLAMES:
        fg.hide_render = burn <= 0
        fg.scale = (1, (0.6 + 0.5 * burn) * (1 + 0.12 * math.sin(f * 1.7 + fg.location[0])), 1)
    FLAMELIGHT.data.energy = 9000 * burn
    for i, pv in enumerate(ARMS): pv.rotation_euler = (0, pv.rotation_euler[1], 0.18 + 0.55 * M_smooth(clamp((f - lf + 6) / 20.0)))
    # steam (pre-launch) and exhaust smoke (after ignition) from the 3D puff pool
    for i, p in enumerate(PUFFS):
        o, m, (r0, r1, r2) = p['o'], p['m'], p['r']
        if burn > 0:
            age = ((f - ig) * 0.03 + r0) % 1.0; ang = r1 * 6.283
            o.location = (math.cos(ang) * (2 + age * 22), 0.8 + age * 5 + r2 * 2, -1 - math.sin(ang) * (2 + age * 18)); s_ = 1.2 + age * 4.5
            o.scale = (s_, s_ * 0.8, s_); set_alpha(m, 0.9 * (1 - age) * lens_fade(o.location, s_) * clamp((f - ig) / 18.0))   # exhaust builds up after ignition (no whiteout on frame 0)
        else:
            vx, vy, vz = VENTS[i % 3]; age = (t * 0.25 + r0) % 1.0
            o.location = (vx + r1 * 0.6, vy + age * 4.0, vz + r2 * 0.6); s_ = 0.3 + age * 1.1; o.scale = (s_, s_, s_); set_alpha(m, 0.55 * (1 - age) * lens_fade(o.location, s_))
        o.hide_render = False
def M_smooth(x): x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10)
def lens_fade(loc, size, sx=0.0):
    """0 when a puff would wrap the camera (whiteout), 1 when it is comfortably in front of it."""
    c = FXS.get('_cam')
    if not c: return 1.0
    d = math.sqrt((loc[0] + sx - c[0]) ** 2 + (loc[1] - c[1]) ** 2 + (loc[2] - c[2]) ** 2)
    return clamp((d - size * 1.1 - 0.5) / 4.0)

# ================================================================== KREMLIN OFFICE (evening, Oct 1957) ==================================================================
SET_X['office'] = 120; OF = grp('set_office', (120, 0, 0)); SETS['office'] = OF
SET_LOOK['office'] = ('#e8cfa6', 0.55, 0.5, (1.0, 0.9, 0.75))
RW, RD, RH = 12.0, 9.0, 4.6; BZ = -4.5
WOOD = mat_toon('#6b3f24', 0.55); WOOD2 = mat_toon('#8a5634', 0.55); GOLD = mat_toon('#d9a83a', 0.3, 0.6); VELVET = mat_toon('#8e1f24', 0.9)
obj('floor', g_plane(RW, RD), mat_tex('parquet', rep=(4, 3), rough=0.4), (0, 0, 0), (-P2, 0, 0), OF, ink=0)
obj('rug', g_plane(6.0, 3.8), mat_tex('rug', rough=0.95), (0, 0.012, -1.2), (-P2, 0, 0), OF, ink=0.004)
for nm, w_, loc, ry in (('wb', RW, (0, 0, BZ), 0.0), ('wl', RD, (-RW / 2, 0, 0), P2), ('wr', RD, (RW / 2, 0, 0), -P2)):
    wg = grp(nm, loc, (0, ry, 0), OF)
    obj('damask', g_plane(w_, RH - 1.3), mat_tex('damask', rep=(w_ / 1.6, (RH - 1.3) / 1.6)), (0, 1.3 + (RH - 1.3) / 2, 0), parent=wg, ink=0)
    obj('wains', g_box(w_, 1.3, 0.08), WOOD, (0, 0.65, 0.04), parent=wg, ink=0.008)
    for i in range(int(w_ / 1.2)): obj('panel', g_box(0.9, 0.8, 0.04), WOOD2, (-w_ / 2 + 0.6 + i * 1.2, 0.65, 0.1), parent=wg, ink=0.004)
    obj('chair_rail', g_box(w_, 0.1, 0.14), GOLD, (0, 1.32, 0.07), parent=wg, ink=0.004)
    obj('crown', g_box(w_, 0.22, 0.2), WOOD, (0, RH - 0.11, 0.1), parent=wg, ink=0.006)
obj('ceiling', g_plane(RW, RD), mat_toon('#efe2c8', 0.8), (0, RH, 0), (P2, 0, 0), OF, ink=0)
for k in range(3): obj('coffer', g_box(RW - 1.2 - k * 1.6, 0.06, RD - 1.2 - k * 1.6), mat_toon(['#e5d3b0', '#efe2c8', '#d9a83a'][k], 0.6), (0, RH - 0.03 - k * 0.04, -0.3), parent=OF, ink=0.004)
obj('rose', g_cyl(0.5, 0.35, 0.08, 24), GOLD, (0, RH - 0.15, -1.2), parent=OF, ink=0.003)
# tall windows with mullions, snowy Kremlin skyline outside, velvet curtains, radiators below
for x in (-3.4, 3.4):
    wn = grp('window', (x, 0, BZ + 0.05), parent=OF)
    obj('view', g_plane(1.7, 2.7), mat_sky('skyline'), (0, 2.55, 0.0), parent=wn, ink=0, shadow=False)
    obj('frame', beams([((-0.85, 1.2, 0.05), (0.85, 1.2, 0.05)), ((-0.85, 3.9, 0.05), (0.85, 3.9, 0.05)), ((-0.85, 1.2, 0.05), (-0.85, 3.9, 0.05)), ((0.85, 1.2, 0.05), (0.85, 3.9, 0.05)),
                       ((0, 1.2, 0.05), (0, 3.9, 0.05)), ((-0.85, 2.55, 0.05), (0.85, 2.55, 0.05)), ((-0.85, 3.2, 0.05), (0.85, 3.2, 0.05))], 0.05), mat_toon('#efe6d2'), parent=wn, ink=0.004)
    obj('sill', g_box(2.0, 0.08, 0.35), mat_toon('#efe6d2'), (0, 1.16, 0.15), parent=wn, ink=0.006)
    for s in (-1, 1):
        cg = grp('curtain', (s * 1.15, 0, 0.18), parent=wn)
        for k in range(5): obj('fold', g_cyl(0.09, 0.11, 3.5, 10), VELVET, (s * k * 0.08, 2.35, 0.03 * (k % 2)), parent=cg, ink=0.004, smooth=True)
        obj('tie', g_torus(0.2, 0.03, 16, 6), GOLD, (s * 0.15, 1.8, 0.1), (P2, 0, 0), cg, ink=0)
    obj('pelmet', g_box(2.8, 0.45, 0.25), VELVET, (0, 4.1, 0.2), parent=wn, ink=0.008)
    obj('trim', g_box(2.85, 0.07, 0.27), GOLD, (0, 3.88, 0.2), parent=wn, ink=0)
    obj('radiator', beams([((-0.7 + i * 0.1, 0.25, 0.25), (-0.7 + i * 0.1, 0.95, 0.25)) for i in range(15)], 0.04, 8), mat_toon('#d9d2c2'), parent=wn, ink=0.003)
    lamp(OF, x, 2.6, BZ - 1.2, energy=220, col=(0.6, 0.7, 1.0), r=1.0)
# wall calendar between the windows (the "NOV 7 ★ 40" hero prop)
CAL = grp('calendar', (0, 2.45, BZ + 0.06), parent=OF)
obj('cal', g_plane(0.85, 1.06), mat_tex('calendar', unlit=True), (0, 0, 0.012), parent=CAL, ink=0)
obj('calb', g_box(0.9, 1.12, 0.02), mat_toon('#5a3420'), parent=CAL, ink=0.004)
obj('nail', g_sphere(0.025, 8, 6), GOLD, (0, 0.6, 0.02), parent=CAL, ink=0)
CALPAGES = [obj('page', g_plane(0.85, 1.06), mat_toon('#f4efe2'), (0, 0, 0.02 + k * 0.002), parent=CAL, ink=0.003) for k in range(3)]
for pg in CALPAGES: pg.hide_render = True
# fireplace on the left wall, map above it
FP = grp('fireplace', (-RW / 2 + 0.05, 0, -0.8), (0, P2, 0), OF)
obj('surround', g_box(2.4, 1.5, 0.4), mat_toon('#cdbfa6', 0.5), (0, 0.75, 0.2), parent=FP, ink=0.012)
obj('mantel', g_box(2.8, 0.14, 0.6), mat_toon('#d6ccb8', 0.4), (0, 1.55, 0.3), parent=FP, ink=0.008)
obj('box', g_box(1.3, 0.95, 0.12), mat_toon('#1d1512'), (0, 0.55, 0.36), parent=FP, ink=0.006)
for i in range(3): obj('log', g_cyl(0.08, 0.08, 0.9, 10), mat_toon('#5a3420'), (0, 0.15 + i * 0.05, 0.45), (0, 0, P2 + (i - 1) * 0.3), FP, ink=0.004)
FIRE = []
for i in range(5): FIRE.append(obj('flame', g_cone(0.13 - 0.01 * (i % 2), 0.5, 10), mat_emit(['#ffb14a', '#ff7a2a', '#ffd46a'][i % 3], 6.0), (-0.36 + i * 0.18, 0.42, 0.45), parent=FP, ink=0, shadow=False))
FIRELIGHT = lamp(FP, 0, 0.5, 0.9, energy=120, col=(1.0, 0.55, 0.25), r=0.4)
obj('map', g_plane(2.2, 1.4), mat_tex('worldmap', unlit=True), (0, 2.7, 0.06), parent=FP, ink=0.006)
for x in (-1.0, 1.0): obj('candle', g_cyl(0.035, 0.035, 0.3, 10), mat_toon('#f4efe2'), (x, 1.77, 0.35), parent=FP, ink=0.003); obj('cfl', g_cone(0.03, 0.08, 8), mat_emit('#ffd46a', 6), (x, 1.98, 0.35), parent=FP, ink=0, shadow=False)
obj('mclock', g_rbox(0.45, 0.35, 0.18, 0.05, 2), GOLD, (0, 1.8, 0.35), parent=FP, ink=0.004)
# big desk: leather top, drawers, brass handles; props on top
DK = grp('desk', (0, 0, -1.5), parent=OF)
obj('top', g_rbox(2.8, 0.1, 1.3, 0.03, 2), WOOD, (0, 0.82, 0), parent=DK, ink=0.01)
obj('leather', g_box(2.3, 0.012, 0.9), mat_toon('#2f5a3a', 0.8), (0, 0.876, 0), parent=DK, ink=0)
for s in (-1, 1):
    obj('ped', g_box(0.8, 0.78, 1.1), WOOD2, (s * 0.92, 0.39, 0), parent=DK, ink=0.01)
    for k in range(3): obj('drawer', g_box(0.66, 0.2, 0.02), WOOD, (s * 0.92, 0.17 + k * 0.24, 0.56), parent=DK, ink=0.004); obj('handle', g_box(0.14, 0.03, 0.03), GOLD, (s * 0.92, 0.17 + k * 0.24, 0.58), parent=DK, ink=0)
obj('modesty', g_box(1.04, 0.6, 0.05), WOOD2, (0, 0.5, -0.4), parent=DK, ink=0.006)
lmp = grp('bankerlamp', (-0.9, 0.88, -0.2), parent=DK)
obj('base', g_cyl(0.11, 0.13, 0.04, 16), GOLD, (0, 0.02, 0), parent=lmp, ink=0.003); obj('stem', g_cyl(0.015, 0.015, 0.38, 8), GOLD, (0, 0.2, 0), parent=lmp, ink=0)
obj('shade', g_cyl(0.06, 0.2, 0.14, 20, caps=False), mat_toon('#1f7a4a', 0.2, 0.6, '#3fae6a', 0.5), (0, 0.42, 0), parent=lmp, ink=0.004)
obj('bulb', g_sphere(0.04, 8, 6), mat_emit('#fff1c4', 8), (0, 0.37, 0), parent=lmp, ink=0, shadow=False)
lamp(lmp, 0, 0.3, 0.1, energy=60, col=(1.0, 0.85, 0.6), r=0.1)
for i, col in enumerate(('#1c1a1e', '#b52a32', '#ece4cf')):
    ph = grp('phone', (0.6 + i * 0.32, 0.88, -0.3 + (i % 2) * 0.12), (0, -0.3 + i * 0.2, 0), DK)
    obj('body', g_rbox(0.22, 0.1, 0.2, 0.03, 2), mat_toon(col, 0.3), (0, 0.05, 0), parent=ph, ink=0.004)
    obj('dial', g_cyl(0.06, 0.06, 0.01, 16), mat_toon('#d8d2c4'), (0, 0.1, 0.03), (0.5, 0, 0), ph, ink=0)
    obj('hand', g_tube([(-0.11, 0.13, 0), (-0.06, 0.15, 0), (0.06, 0.15, 0), (0.11, 0.13, 0)], 0.025, 8), mat_toon(col, 0.3), parent=ph, ink=0.003)
TEA = grp('tea', (0.25, 0.88, 0.25), parent=DK)
obj('glass', g_cyl(0.045, 0.04, 0.13, 14), mat_toon('#a8481e', 0.1, 0.6), (0, 0.075, 0), parent=TEA, ink=0.003)
obj('holder', g_cyl(0.05, 0.045, 0.1, 14, caps=False), GOLD, (0, 0.05, 0), parent=TEA, ink=0.003)
obj('hhandle', g_torus(0.035, 0.008, 12, 6, math.pi), GOLD, (0.06, 0.07, 0), (P2, 0, -P2), TEA, ink=0)
for k in range(4): obj('papers', g_box(0.34, 0.012, 0.44), mat_toon('#f1ecdf'), (-0.35 + k * 0.02, 0.89 + k * 0.012, 0.15), (0, 0.1 * k - 0.1, 0), DK, ink=0.002)
TOY = grp('toyrocket', (0.0, 0.88, 0.05), parent=DK)
obj('tbody', lathe([(0.0, 0.0), (0.04, 0.02), (0.045, 0.06), (0.045, 0.24), (0.03, 0.3), (0.0, 0.35)], 16), mat_toon('#e9e6dc', 0.3), parent=TOY, ink=0.003)
obj('tband', g_cyl(0.047, 0.047, 0.03, 16), mat_toon('#c63a2f'), (0, 0.18, 0), parent=TOY, ink=0)
for k in range(3): obj('tfin', g_box(0.004, 0.07, 0.06), mat_toon('#c63a2f'), (math.cos(k * 2.09) * 0.045, 0.05, -math.sin(k * 2.09) * 0.045), (0, k * 2.09, 0), TOY, ink=0.002)
obj('nameplate', g_box(0.4, 0.07, 0.04), GOLD, (0, 0.92, 0.5), (-0.4, 0, 0), DK, ink=0.003)
obj('inkwell', g_cyl(0.05, 0.05, 0.06, 12), mat_toon('#1c2a4a', 0.2), (-0.45, 0.91, -0.35), parent=DK, ink=0.003)
obj('pen', g_cyl(0.008, 0.008, 0.18, 6), mat_toon('#1c1a1e'), (-0.45, 0.98, -0.35), (0.3, 0, 0.2), DK, ink=0)
# chairs
def armchair(parent, loc, ry, col='#6b2a24', h=1.3):
    c_ = grp('chair', loc, (0, ry, 0), parent)
    obj('seat', g_rbox(0.75, 0.18, 0.7, 0.06, 2), mat_toon(col, 0.5), (0, 0.48, 0), parent=c_, ink=0.008)
    obj('back', g_rbox(0.75, h - 0.5, 0.16, 0.06, 2), mat_toon(col, 0.5), (0, 0.5 + (h - 0.5) / 2, -0.3), parent=c_, ink=0.008)
    for s in (-1, 1): obj('arm', g_rbox(0.12, 0.25, 0.66, 0.04, 2), mat_toon(col, 0.5), (s * 0.38, 0.68, 0), parent=c_, ink=0.006)
    for sx in (-1, 1):
        for sz in (-1, 1): obj('leg', g_cyl(0.03, 0.025, 0.4, 8), WOOD, (sx * 0.3, 0.2, sz * 0.28), parent=c_, ink=0.003)
    for k in range(5): obj('stud', g_sphere(0.018, 6, 4), GOLD, (-0.3 + k * 0.15, 0.5 + h - 0.55, -0.21), parent=c_, ink=0)
armchair(OF, (0, 0, -2.75), 0.0, '#3a2a22', 1.7)
armchair(OF, (-1.1, 0, 0.3), math.pi + 0.35); armchair(OF, (1.1, 0, 0.3), math.pi - 0.35)
# grandfather clock with a swinging pendulum
GC = grp('gclock', (-5.2, 0, BZ + 0.45), (0, 0.4, 0), OF)
obj('case', g_rbox(0.6, 2.3, 0.4, 0.04, 2), WOOD, (0, 1.15, 0), parent=GC, ink=0.01)
obj('hood', g_rbox(0.72, 0.6, 0.46, 0.06, 2), WOOD2, (0, 2.55, 0), parent=GC, ink=0.01)
obj('face', g_cyl(0.24, 0.24, 0.02, 32), mat_toon('#f4efe2'), (0, 2.55, 0.23), (P2, 0, 0), GC, ink=0.003)
def g_hand(L_):
    bm = g_box(0.02, L_, 0.01); bmesh.ops.translate(bm, vec=(0, L_ / 2 - 0.02, 0), verts=bm.verts); return bm
HANDS = [obj('hand', g_hand(L_), mat_toon('#1c1a1e'), (0, 2.55, 0.25), parent=GC, ink=0) for L_ in (0.2, 0.14)]
obj('window', g_box(0.36, 1.2, 0.02), mat_toon('#2a1d16', 0.2, 0.6), (0, 1.25, 0.2), parent=GC, ink=0.003)
PEND = grp('pend', (0, 1.85, 0.21), parent=GC)
obj('rod', g_box(0.02, 0.9, 0.01), GOLD, (0, -0.45, 0), parent=PEND, ink=0); obj('bob', g_cyl(0.1, 0.1, 0.02, 20), GOLD, (0, -0.9, 0), (P2, 0, 0), PEND, ink=0.003)
# bookshelves + door + coat rack on the right wall
RWg = grp('rwall', (RW / 2 - 0.05, 0, 0), (0, -P2, 0), OF)
for zc in (-2.6, -1.0):
    sh = grp('bookcase', (zc, 0, 0.3), parent=RWg)
    obj('carc', g_box(1.5, 3.2, 0.5), WOOD, (0, 1.6, 0), parent=sh, ink=0.01)
    for k in range(5):
        obj('shelf', g_box(1.38, 0.04, 0.42), WOOD2, (0, 0.35 + k * 0.62, 0.05), parent=sh, ink=0.003)
        x_ = -0.62
        while x_ < 0.6:
            bw = RNG.uniform(0.05, 0.1); bh = RNG.uniform(0.32, 0.5)
            obj('book', g_box(bw, bh, 0.28), mat_toon(RNG.choice(['#8e1f24', '#1f3a6b', '#2f5a3a', '#d9a83a', '#5a3420', '#e9e0cf'])), (x_ + bw / 2, 0.37 + k * 0.62 + bh / 2, 0.08), (0, 0, RNG.uniform(-0.05, 0.05)), sh, ink=0.002); x_ += bw + 0.008
DOOR = grp('door', (2.6, 0, 0.05), parent=RWg)
obj('leaf', g_box(1.1, 2.4, 0.06), WOOD2, (0, 1.2, 0), parent=DOOR, ink=0.008)
for y_ in (0.6, 1.7): obj('dpanel', g_box(0.8, 0.8, 0.03), WOOD, (0, y_, 0.04), parent=DOOR, ink=0.003)
obj('knob', g_sphere(0.05, 10, 8), GOLD, (0.42, 1.1, 0.07), parent=DOOR, ink=0.002)
obj('dframe', g_box(1.4, 2.6, 0.04), WOOD, (0, 1.3, -0.02), parent=DOOR, ink=0.006)
obj('poster', g_plane(0.75, 1.0), mat_tex('poster40', unlit=True), (0.8, 2.3, 0.06), parent=RWg, ink=0.004)
CR = grp('coatrack', (4.6, 0, 2.5), parent=OF)
obj('cpole', g_cyl(0.03, 0.04, 1.9, 8), WOOD, (0, 0.95, 0), parent=CR, ink=0.004)
obj('cfoot', g_cyl(0.25, 0.25, 0.05, 12), WOOD, (0, 0.03, 0), parent=CR, ink=0.004)
obj('coat', g_rbox(0.5, 1.0, 0.25, 0.1, 2), mat_toon('#3a3d48', 0.8), (0.05, 1.35, 0), parent=CR, ink=0.006)
obj('hat', lathe([(0.0, 0.0), (0.22, 0.0), (0.22, 0.02), (0.12, 0.03), (0.12, 0.14), (0.0, 0.16)], 18), mat_toon('#2a2428'), (0, 1.9, 0), parent=CR, ink=0.004)
# globe, flags, plant, chandelier
GL = grp('globe', (4.0, 0, -3.2), parent=OF)
obj('gstand', g_cyl(0.05, 0.25, 0.8, 12), WOOD, (0, 0.4, 0), parent=GL, ink=0.005)
obj('gring', g_torus(0.36, 0.015, 32, 6), GOLD, (0, 1.12, 0), (0, 0, 0.4), GL, ink=0)
GLOBE = obj('gball', g_sphere(0.33, 24, 16), mat_tex('worldmap'), (0, 1.12, 0), (0, 0, 0.4), GL, ink=0.004, smooth=True)
for i, x in enumerate((-5.3, 5.3)):
    fl = grp('flagstand', (x, 0, BZ + 0.6), parent=OF)
    obj('fpole', g_cyl(0.025, 0.025, 2.6, 8), GOLD, (0, 1.3, 0), parent=fl, ink=0.003); obj('ftop', g_cone(0.05, 0.15, 8), GOLD, (0, 2.65, 0), parent=fl, ink=0)
    obj('fcloth', g_box(0.04, 1.3, 0.9), VELVET, (0, 1.9, 0.45), (0, 0, 0.08), fl, ink=0.006)
PL = grp('plant', (-4.6, 0, 2.6), parent=OF)
obj('pot', lathe([(0.0, 0.0), (0.22, 0.0), (0.3, 0.45), (0.32, 0.5), (0.0, 0.5)], 18), mat_toon('#b5523e'), parent=PL, ink=0.006)
for k in range(9): obj('leaf', g_sphere(0.28, 10, 8), mat_toon(['#3f8a45', '#2f6f3a', '#57a050'][k % 3]), (math.cos(k * 0.7) * 0.25, 0.9 + (k % 4) * 0.28, math.sin(k * 0.7) * 0.25), parent=PL, ink=0.005, smooth=True).scale = (1.0, 0.6, 1.0)
CH = grp('chandelier', (0, RH - 0.9, -1.2), parent=OF)
obj('chain', g_cyl(0.015, 0.015, 0.9, 6), GOLD, (0, 0.45, 0), parent=CH, ink=0)
obj('chring', g_torus(0.6, 0.03, 32, 6), GOLD, (0, 0, 0), (P2, 0, 0), CH, ink=0.003)
for k in range(8):
    a = k * math.pi / 4; obj('cbulb', g_sphere(0.06, 8, 6), mat_emit('#fff1c4', 6), (math.cos(a) * 0.6, 0.1, math.sin(a) * 0.6), parent=CH, ink=0, shadow=False)
    obj('crystal', g_octa(0.035), mat_toon('#e8f4ff', 0.05, 0.9), (math.cos(a + 0.4) * 0.5, -0.18, math.sin(a + 0.4) * 0.5), parent=CH, ink=0)
CHL = lamp(CH, 0, -0.35, 0, energy=380, col=(1.0, 0.88, 0.68), r=0.6)

def anim_office(f):
    t = f / 30.0
    TOY.hide_render = FXS.get('toyhide', 0) > 0
    pgt = FXS.get('pages', 0.0)
    for k, pg in enumerate(CALPAGES):
        u = clamp(pgt * 3 - k); pg.hide_render = not (0 < u < 1)
        pg.location = (0.3 * u, 0.5 * u, 0.02 + k * 0.002 + 0.6 * u); pg.rotation_euler = (-u * 2.5, u * 0.6, u * 0.8)
    PEND.rotation_euler = (0, 0, 0.22 * math.sin(t * math.pi))                       # 1 s tick
    HANDS[0].rotation_euler = (0, 0, -t * 0.105); HANDS[1].rotation_euler = (0, 0, -t * 0.009)
    for i, fl in enumerate(FIRE): fl.scale = (1, 0.75 + 0.35 * abs(math.sin(t * 7.3 + i * 1.9)) + 0.15 * math.sin(t * 13 + i), 1)
    FIRELIGHT.data.energy = 110 + 30 * math.sin(t * 9) + 15 * math.sin(t * 23)
    GLOBE.rotation_euler = (0, t * 0.3, 0.4)
    # tea steam: 3 small puffs rising from the glass
    tea = Vector((120 + 0.25, 0.88 + 0.16, -1.5 + 0.25))
    for i, p in enumerate(PUFFS[:4]):
        o, m, (r0, r1, r2) = p['o'], p['m'], p['r']; age = (t * 0.45 + i / 4) % 1.0
        o.location = (tea.x - 120 + 0.03 * math.sin(t * 2 + i), tea.y + age * 0.32, tea.z + 0.02 * math.cos(t * 2 + i)); s_ = 0.006 + age * 0.018
        o.scale = (s_, s_ * 1.4, s_); set_alpha(m, 0.25 * (1 - age)); o.hide_render = False
ANIM = {'pad': anim_pad, 'office': anim_office}

# ================================================================== DESIGN-BUREAU WORKSHOP (hangar, Oct 1957) ==================================================================
SET_X['shop'] = 240; SH = grp('set_shop', (240, 0, 0)); SETS['shop'] = SH
SET_LOOK['shop'] = ('#b8c8d0', 0.45, 0.6, (0.85, 0.92, 1.0))
HW, HD, HH = 22.0, 16.0, 9.0
STEEL = mat_toon('#4f5d6a', 0.5); SILVER = mat_toon('#c9ccd2', 0.25, 0.6); YEL = mat_toon('#e8b83a', 0.5)
obj('floor', g_plane(HW, HD), mat_tex('concrete', rep=(3, 2), rough=0.8), (0, 0, 0), (-P2, 0, 0), SH, ink=0)
for k in (-1, 1): obj('line', g_box(HW - 2, 0.01, 0.12), YEL, (0, 0.006, k * 4.5), parent=SH, ink=0)
for nm, w_, loc, ry in (('wb', HW, (0, 0, -HD / 2), 0.0), ('wl', HD, (-HW / 2, 0, 0), P2), ('wr', HD, (HW / 2, 0, 0), -P2), ('wf', HW, (0, 0, HD / 2), math.pi)):
    wg = grp(nm, loc, (0, ry, 0), SH)
    obj('sheet', g_plane(w_, HH), mat_tex('corrugated', rep=(w_ / 3, HH / 3)), (0, HH / 2, 0), parent=wg, ink=0)
    for i in range(int(w_ / 4) + 1): obj('col', g_box(0.3, HH, 0.3), STEEL, (-w_ / 2 + i * 4, HH / 2, 0.15), parent=wg, ink=0.008)
    obj('kick', g_box(w_, 0.5, 0.1), mat_toon('#8a8f86'), (0, 0.25, 0.05), parent=wg, ink=0.004)
obj('roof', g_plane(HW, HD), mat_toon('#3a4048', 0.8), (0, HH, 0), (P2, 0, 0), SH, ink=0)
for k in range(5):
    z = -6 + k * 3; obj('truss', beams([((-HW / 2, HH - 0.2, z), (HW / 2, HH - 0.2, z)), ((-HW / 2, HH - 1.4, z), (HW / 2, HH - 1.4, z))] +
                 [((-HW / 2 + i * 1.1, HH - 1.4, z), (-HW / 2 + (i + 1) * 1.1, HH - 0.2, z)) for i in range(20)], 0.06), STEEL, parent=SH, ink=0.005)
    if k % 2 == 0: obj('skylight', g_plane(6, 1.6), mat_emit('#cfe4ff', 2.0), (0, HH - 0.02, z + 1.5), (P2, 0, 0), SH, ink=0, shadow=False)
# overhead crane: rails, bridge, trolley, chain, hook
obj('rails', beams([((-HW / 2, 7.2, -5), (HW / 2, 7.2, -5)), ((-HW / 2, 7.2, 3), (HW / 2, 7.2, 3))], 0.15), YEL, parent=SH, ink=0.006)
CRANE = grp('crane', (0, 7.2, 0), parent=SH)
obj('bridge', g_box(0.6, 0.6, 8.6), YEL, (0, 0.1, -1), parent=CRANE, ink=0.01)
obj('stripe', g_box(0.62, 0.15, 8.62), mat_toon('#2b2a2e'), (0, 0.1, -1), parent=CRANE, ink=0)
obj('trolley', g_box(1.0, 0.5, 1.0), mat_toon('#c63a2f'), (0, -0.45, -1.2), parent=CRANE, ink=0.008)
obj('chain', g_cyl(0.03, 0.03, 3.2, 6), mat_toon('#2b2a2e'), (0, -2.3, -1.2), parent=CRANE, ink=0)
obj('hook', g_torus(0.18, 0.04, 16, 6, math.pi * 1.4), mat_toon('#2b2a2e'), (0, -4.05, -1.2), (0, 0, 0.6), CRANE, ink=0.003)
# the capsule (Sputnik-2-ish cone) on its stand, in scaffolding, a panel off
CAP = grp('capsule', (0, 0, -1.2), parent=SH)
obj('stand', g_cyl(1.4, 1.5, 0.6, 32), STEEL, (0, 0.3, 0), parent=CAP, ink=0.01)
obj('cbody', lathe([(1.05, 0.6), (1.05, 1.8), (0.85, 2.9), (0.62, 3.6), (0.4, 4.1), (0.0, 4.25)], 36), SILVER, parent=CAP, ink=0.02)
for y_ in (1.2, 2.3, 3.2): obj('seam', g_torus([1.06, 0.95, 0.72][[1.2, 2.3, 3.2].index(y_)], 0.02, 36, 6), mat_toon('#7d8590'), (0, y_, 0), (P2, 0, 0), CAP, ink=0)
obj('hatch', g_box(0.9, 0.9, 0.06), mat_toon('#1c1a1e'), (0, 1.35, 1.0), (0.05, 0, 0), CAP, ink=0.006)      # open hatch hole
obj('panel_off', g_box(0.9, 0.9, 0.04), SILVER, (1.7, 0.6, 1.4), (-1.2, 0.4, 0), CAP, ink=0.006)
obj('sph', g_sphere(0.3, 20, 14), mat_toon('#e9eef4', 0.15, 0.8), (0, 4.45, 0), parent=CAP, ink=0.004, smooth=True)
obj('ants', beams([((0, 4.45, 0), (math.cos(a) * 1.4, 2.9, -math.sin(a) * 1.4)) for a in (0.6, 2.2, 3.8, 5.4)], 0.012, 6), mat_toon('#d8dde4'), parent=CAP, ink=0)
obj('stencil', g_plane(0.9, 0.23), mat_tex('stencil_sp2', unlit=True), (0, 2.5, 0.92), (-0.2, 0, 0), CAP, ink=0)
SC = mat_toon('#8a8f86')
for s in (-1, 1):
    obj('scaff', lattice(1.2, 2.2, 3.6, 1.2, 0.035), SC, (s * 2.2, 0, 0), parent=CAP, ink=0.003)
    obj('plank', g_box(1.4, 0.06, 2.4), mat_toon('#a8743f'), (s * 2.2, 2.4, 0), parent=CAP, ink=0.004)
# washing-machine drum dog cabin in a cradle, with the plaid dog bed + squeaky toy inside
DRUM = grp('drum', (2.9, 0.0, 1.6), (0, -0.5, 0), SH)
obj('cradle', g_box(1.4, 0.7, 1.4), mat_toon('#6f7a46'), (0, 0.35, 0), parent=DRUM, ink=0.008)
obj('shell', lathe([(0.6, -0.6), (0.6, 0.6)], 36, caps=False), mat_tex('drum', rough=0.3), (0, 1.3, 0), (P2, 0, 0), DRUM, ink=0.012)
obj('back', g_cyl(0.6, 0.6, 0.02, 36), mat_toon('#9aa2ac', 0.3), (0, 1.3, -0.6), (P2, 0, 0), DRUM, ink=0)
obj('rim', g_torus(0.6, 0.05, 36, 8), mat_toon('#7d8590', 0.3), (0, 1.3, 0.6), parent=DRUM, ink=0.004)
obj('label', g_plane(0.5, 0.24), mat_tex('laundry', unlit=True), (0, 1.915, 0.22), (-1.4, 0, 0), DRUM, ink=0.003)
BED = grp('dogbed', (0, 0.82, 0), parent=DRUM)
obj('cushion', g_box(0.7, 0.12, 0.8), mat_toon('#b7322e', 0.9), (0, 0.06, 0), parent=BED, ink=0.004)
obj('bolster', g_torus(0.33, 0.07, 20, 8), mat_toon('#2a3d6b'), (0, 0.13, 0), parent=BED, ink=0.004).scale = (1.0, 1.2, 1.0)
for k in range(3):
    obj('stripe', g_box(0.71, 0.005, 0.05), mat_toon('#2a3d6b'), (0, 0.123, -0.25 + k * 0.25), parent=BED, ink=0)
    obj('stripe', g_box(0.05, 0.005, 0.81), mat_toon('#f2c94a'), (-0.22 + k * 0.22, 0.124, 0), parent=BED, ink=0)
TOYB = obj('squeaky', g_sphere(0.06, 10, 8), mat_toon('#f2c94a'), (0.15, 0.2, 0.15), parent=BED, ink=0.003, smooth=True)
# workbenches with tools along the left wall
def bench(parent, x, z, ry=P2):
    b_ = grp('bench', (x, 0, z), (0, ry, 0), parent)
    obj('top', g_box(2.6, 0.1, 0.9), mat_toon('#8a5a34'), (0, 0.9, 0), parent=b_, ink=0.008)
    for sx in (-1, 1):
        for sz in (-1, 1): obj('leg', g_box(0.08, 0.9, 0.08), STEEL, (sx * 1.2, 0.45, sz * 0.38), parent=b_, ink=0.004)
    obj('shelfb', g_box(2.5, 0.05, 0.8), mat_toon('#6b4a2a'), (0, 0.3, 0), parent=b_, ink=0.004)
    obj('vise', g_box(0.25, 0.2, 0.3), mat_toon('#2f5a8a'), (0.9, 1.05, 0.2), parent=b_, ink=0.004)
    obj('pegboard', g_box(2.6, 1.3, 0.04), mat_toon('#c9a978'), (0, 1.75, -0.43), parent=b_, ink=0.004)
    for i in range(6):
        obj('wrench', g_box(0.04, 0.35 + 0.05 * (i % 3), 0.015), mat_toon('#9aa2ac', 0.3), (-1.0 + i * 0.18, 1.8, -0.4), parent=b_, ink=0.002)
        obj('saw' if i % 2 else 'ham', g_box(0.2, 0.06, 0.02), mat_toon(['#c63a2f', '#2f5a8a'][i % 2]), (0.3 + i * 0.12, 2.15 - (i % 3) * 0.3, -0.4), parent=b_, ink=0.002)
    obj('toolbox', g_rbox(0.5, 0.25, 0.25, 0.03, 2), mat_toon('#c63a2f'), (-0.6, 1.08, 0.1), parent=b_, ink=0.004)
    obj('hammer', g_cyl(0.02, 0.02, 0.35, 6), mat_toon('#8a5a34'), (0.2, 0.97, 0.2), (0, 0, P2), b_, ink=0.002)
    obj('head', g_box(0.06, 0.12, 0.06), mat_toon('#3c3f46'), (0.38, 0.97, 0.2), parent=b_, ink=0.002)
    return b_
for z in (-4.0, -0.5, 3.0): bench(SH, -HW / 2 + 0.6, z)
# blueprint wall + chalkboard + deadline sign on the back wall; drafting tables
BPW = grp('bpwall', (-5.0, 0, -HD / 2 + 0.32), parent=SH)
BLUEPRINT = obj('blueprint', g_plane(2.9, 2.04), mat_tex('blueprint', unlit=True), (0, 2.4, 0.02), parent=BPW, ink=0.004)
for x_, y_ in ((-1.4, 3.38), (1.4, 3.38), (-1.4, 1.42), (1.4, 1.42)): obj('pin', g_sphere(0.04, 8, 6), mat_toon('#c63a2f'), (x_, y_, 0.05), parent=BPW, ink=0)
obj('chalk', g_plane(3.0, 1.75), mat_tex('chalk', unlit=True), (4.0, 2.4, 0.02), parent=BPW, ink=0.006)
sign('sign_deadline', 3.0, 1.05, (8.5, 5.0, -HD / 2 + 0.2), 0.0, SH, post=False)
for i, x in enumerate((-5.5, 0.8)):
    dt = grp('drafting', (x, 0, -5.6), (0, 0.1 * (i - 0.5), 0), SH)
    obj('dtop', g_box(1.6, 0.04, 1.1), mat_toon('#e9e0cf'), (0, 1.1, 0), (0.45, 0, 0), dt, ink=0.006)
    obj('dpaper', g_plane(1.3, 0.9), mat_tex('blueprint', unlit=True), (0, 1.13, 0.02), (0.45 - P2, 0, 0), dt, ink=0)
    obj('dleg', g_box(0.1, 1.0, 0.1), STEEL, (0, 0.5, 0), parent=dt, ink=0.004); obj('dfoot', g_box(1.0, 0.06, 0.6), STEEL, (0, 0.03, 0), parent=dt, ink=0.004)
    obj('stool', g_cyl(0.2, 0.2, 0.06, 14), mat_toon('#c63a2f'), (0.3, 0.75, 0.8), parent=dt, ink=0.004); obj('sleg', g_cyl(0.03, 0.05, 0.72, 8), STEEL, (0.3, 0.36, 0.8), parent=dt, ink=0.003)
# gas bottles, crates, barrels, cable spools, sheet-metal stack, ladder
for i in range(7):
    col = ['#3f8a45', '#2f5a8a', '#c63a2f', '#3f8a45', '#e0b03a', '#2f5a8a', '#3f8a45'][i]
    gb = grp('gas', (7.6 + (i % 4) * 0.42, 0, -6.6 + (i // 4) * 0.45), parent=SH)
    obj('cyl', lathe([(0.0, 0.0), (0.17, 0.0), (0.17, 1.35), (0.12, 1.5), (0.04, 1.56), (0.0, 1.56)], 16), mat_toon(col, 0.4), parent=gb, ink=0.005)
    obj('valve', g_cyl(0.035, 0.035, 0.1, 8), GOLD, (0, 1.6, 0), parent=gb, ink=0)
for i in range(9):
    x, z = RNG.uniform(-9, 9.5), RNG.uniform(-6.8, 6.5)
    if abs(x) < 4 and -4 < z < 3.5: continue
    (crate if i % 2 else barrel)(SH, x, z, *(() if i % 2 == 0 else (RNG.uniform(0.8, 1.2),)))
for i in range(3): obj('spool', g_cyl(0.5, 0.5, 0.45, 20), mat_toon('#8a5a34'), (-7.5 + i * 1.2, 0.5, 6.2), (P2, 0, 0), SH, ink=0.006); obj('wire', g_cyl(0.35, 0.35, 0.46, 20), mat_toon('#c66a2a', 0.3), (-7.5 + i * 1.2, 0.5, 6.2), (P2, 0, 0), SH, ink=0)
for k in range(8): obj('sheetmetal', g_box(2.2, 0.03, 1.1), SILVER, (6.5, 0.05 + k * 0.035, 4.6), (0, 0.04 * k, 0), SH, ink=0.002)
obj('ladder', beams([((-0.25, 0, 0), (-0.25, 3.2, 0.6)), ((0.25, 0, 0), (0.25, 3.2, 0.6))] + [((-0.25, 0.35 * i, 0.066 * i), (0.25, 0.35 * i, 0.066 * i)) for i in range(1, 9)], 0.03), mat_toon('#a8743f'), (9.8, 0, 1.2), (0, -P2, 0), SH, ink=0.003)
# hanging lamps (swing), wall fans (spin), welding sparks, pigeons in the rafters
HLAMPS = []
for (x, z) in ((-4.5, -3), (0, -3), (4.5, -3), (-4.5, 2.5), (4.5, 2.5)):
    hl = grp('hlamp', (x, HH - 1.4, z), parent=SH); HLAMPS.append(hl)
    obj('cord', g_cyl(0.01, 0.01, 2.6, 6), mat_toon('#1c1a1e'), (0, -1.3, 0), parent=hl, ink=0)
    obj('shade', g_cone(0.45, 0.35, 20), mat_toon('#2f6f5a', 0.3), (0, -2.65, 0), parent=hl, ink=0.006)
    obj('bulb', g_sphere(0.09, 10, 8), mat_emit('#fff4d6', 8), (0, -2.85, 0), parent=hl, ink=0, shadow=False)
    lamp(hl, 0, -3.0, 0, energy=260, col=(1.0, 0.92, 0.78), r=0.2)
FANS = []
for (x, z, ry) in ((-HW / 2 + 0.3, 5.5, P2), (HW / 2 - 0.3, -2.5, -P2)):
    fg = grp('fan', (x, 4.2, z), (0, ry, 0), SH)
    obj('cage', g_torus(0.6, 0.03, 32, 6), STEEL, (0, 0, 0.25), parent=fg, ink=0.003); obj('hub', g_sphere(0.12, 10, 8), STEEL, (0, 0, 0.2), parent=fg, ink=0.003)
    bl = grp('blades', (0, 0, 0.22), parent=fg); FANS.append(bl)
    for k in range(4): obj('blade', g_box(0.16, 0.55, 0.02), mat_toon('#c9ccd2'), (math.cos(k * P2) * 0.3, math.sin(k * P2) * 0.3, 0), (0, 0.3, k * P2 + P2), bl, ink=0.002)
WELD = Vector((-1.6, 1.0, 0.2))                # weld point on the capsule stand
WELDLIGHT = lamp(SH, WELD.x, WELD.y + 0.2, WELD.z + 0.4, energy=0, col=(0.6, 0.8, 1.0), r=0.05)
PIGEONS = []
for i in range(5):
    pg_ = grp('pigeon', (-8 + i * 3.7, HH - 1.3, -6 + (i % 3) * 3), (0, RNG.random() * 6, 0), SH); PIGEONS.append(pg_)
    obj('pb', g_sphere(0.16, 10, 8), mat_toon('#8a93a6'), (0, 0.12, 0), parent=pg_, ink=0.004, smooth=True).scale = (1.3, 1.0, 1.0)
    obj('ph', g_sphere(0.08, 8, 6), mat_toon('#5f6a80'), (0.2, 0.26, 0), parent=pg_, ink=0.003, smooth=True)
    obj('pbk', g_cone(0.025, 0.07, 6), mat_toon('#e0b03a'), (0.3, 0.25, 0), (0, 0, -P2), pg_, ink=0)

def anim_shop(f):
    t = f / 30.0
    for i, hl in enumerate(HLAMPS): hl.rotation_euler = (0.04 * math.sin(t * 1.3 + i), 0, 0.04 * math.sin(t * 1.1 + i * 2))
    for bl in FANS: bl.rotation_euler = (0, 0, t * 9.0)
    for i, pg_ in enumerate(PIGEONS): pg_.children[1].location = (0.2, 0.26 + 0.03 * max(0, math.sin(t * 5 + i * 1.7)), 0.03 * math.sin(t * 3 + i))
    on = (math.sin(t * 2.1) > -0.2)                           # welder works in bursts
    WELDLIGHT.data.energy = (600 + 400 * math.sin(f * 2.7)) if on else 0
    for i, a in enumerate(AMB):                                # sparks spray from the weld point
        o, k = a['o'], a['k']; age = (t * 1.6 + k / 6.0) % 1.0
        dx, dz = math.cos(k * 3.1), math.sin(k * 2.3)
        o.location = (WELD.x + dx * age * 1.2, WELD.y + age * 0.9 - 2.2 * age * age, WELD.z + 0.3 + abs(dz) * age * 0.9)
        o.scale = (0.025 * (1 - age),) * 3; o.hide_render = not on
    TOYB.location = (0.15, 0.2 + 0.03 * abs(math.sin(t * 4)), 0.15)
    dr = M_smooth(FXS.get('drum', 0.0)); DRUM.location = (2.9 - 1.6 * dr, 0.25 * math.sin(dr * math.pi), 1.6 - 0.8 * dr)
ANIM['shop'] = anim_shop

# ================================================================== MOSCOW STREET, WINTER (day: stray + kiosk; night: ending) ==================================================================
SET_X['street'] = 360; ST = grp('set_street', (360, 0, 0)); SETS['street'] = ST
SET_LOOK['street'] = ('#c9d6ea', 0.9, 1.6, (0.92, 0.95, 1.0))                   # overcast snowy day
SETS['street_night'] = ST; SET_X['street_night'] = 360
SET_LOOK['street_night'] = ('#2f4a9a', 0.7, 0.35, (0.6, 0.7, 1.0))            # saturated readable blue night
SNOWM = mat_tex('snow', rep=(1, 1), rough=0.9); SNOWC = mat_toon('#eef3fb', 0.9)
obj('road', g_plane(90, 9), mat_tex('snowroad', rep=(9, 1)), (0, 0, 0), (-P2, 0, 0), ST, ink=0)
for z in (-5.6, 5.6):
    obj('walk', g_box(90, 0.16, 3.2), mat_tex('snow', rep=(30, 1)), (0, 0.08, z), parent=ST, ink=0.006)
    obj('walktop', g_plane(90, 3.2), mat_tex('snow', rep=(28, 1), rough=0.9), (0, 0.1615, z), (-P2, 0, 0), ST, ink=0)   # properly tiled 3.2 m snow (footprints, paws, grit)
    obj('curb', g_box(90, 0.2, 0.2), mat_toon('#9a948c'), (0, 0.1, z - math.copysign(1.6, z)), parent=ST, ink=0.006)
for z in (-1.9, -0.6, 0.6, 1.9): obj('rail', g_box(90, 0.03, 0.08), mat_toon('#5a5652', 0.3, 0.6), (0, 0.016, z), parent=ST, ink=0)
for i in range(12): obj('drift', g_sphere(1, 12, 8), SNOWC, (-40 + i * 7.3, 0.05, -4.1 + (i % 2) * 8.2), parent=ST, ink=0.006, smooth=True).scale = (1.4, 0.25, 0.5)
FACADES = ['#e8c26a', '#e7a08a', '#9fc7b4', '#efe1b8', '#c9a3c9', '#e8c26a', '#a9c4e0']
LITWIN = []
def building(parent, x, z, w, floors, col, face=1, shop=None, seed=0):
    rr = random.Random(seed); fh = 3.0; h = floors * fh + 0.8
    b_ = grp('bldg', (x, 0, z), (0, 0 if face > 0 else math.pi, 0), parent)
    obj('wall', g_box(w, h, 6), mat_toon(col, 0.8), (0, h / 2, -3), parent=b_, ink=0.012)
    obj('plinth', g_box(w + 0.1, 1.0, 6.05), mat_toon('#8a7f74'), (0, 0.5, -3), parent=b_, ink=0.008)
    for k in range(1, floors): obj('band', g_box(w + 0.1, 0.14, 0.18), mat_toon('#f4ede0'), (0, k * fh + 0.4, 0.06), parent=b_, ink=0.004)
    obj('cornice', g_box(w + 0.5, 0.45, 0.6), mat_toon('#f4ede0'), (0, h - 0.1, 0.1), parent=b_, ink=0.008)
    obj('roofsnow', g_box(w + 0.6, 0.18, 6.4), SNOWC, (0, h + 0.2, -3), parent=b_, ink=0.006)
    obj('roof', g_box(w + 0.3, 1.4, 5.0), mat_toon('#5a5f6a'), (0, h + 0.8, -3.2), (0.0, 0, 0), b_, ink=0.008)
    obj('roofsnow2', g_box(w + 0.35, 0.15, 5.05), SNOWC, (0, h + 1.55, -3.2), parent=b_, ink=0.004)
    for cx in (-w / 3, w / 4):
        obj('chim', g_box(0.6, 1.4, 0.6), mat_toon('#9a5a44'), (cx, h + 2.0, -3.5), parent=b_, ink=0.006); obj('chsnow', g_box(0.66, 0.1, 0.66), SNOWC, (cx, h + 2.75, -3.5), parent=b_, ink=0.003)
    ncol = max(2, int(w / 1.9))
    for fl in range(floors):
        for c in range(ncol):
            wx = -w / 2 + (c + 0.5) * w / ncol; wy = fl * fh + 1.6
            if fl == 0 and shop: continue
            wg = grp('win', (wx, wy, 0.02), parent=b_)
            lit = rr.random() < 0.45
            gm = mat_emit(rr.choice(['#ffd98a', '#ffe9b8', '#ffc670']), 1.6) if lit else mat_toon('#3a4a7a', 0.15, 0.7)
            gl = obj('glass', g_plane(0.9, 1.5), gm, (0, 0, 0.01), parent=wg, ink=0, shadow=False)
            if lit: LITWIN.append(gl)
            obj('frame', beams([((-0.5, -0.78, 0.04), (0.5, -0.78, 0.04)), ((-0.5, 0.78, 0.04), (0.5, 0.78, 0.04)), ((-0.5, -0.78, 0.04), (-0.5, 0.78, 0.04)), ((0.5, -0.78, 0.04), (0.5, 0.78, 0.04)), ((0, -0.78, 0.04), (0, 0.78, 0.04)), ((-0.5, 0.3, 0.04), (0.5, 0.3, 0.04))], 0.04), mat_toon('#f4ede0'), parent=wg, ink=0.003)
            obj('sill', g_box(1.2, 0.08, 0.25), mat_toon('#f4ede0'), (0, -0.84, 0.12), parent=wg, ink=0.003); obj('sillsnow', g_box(1.15, 0.07, 0.22), SNOWC, (0, -0.77, 0.13), parent=wg, ink=0.002)
            obj('lintel', g_box(1.25, 0.18, 0.12), mat_toon('#f4ede0'), (0, 0.92, 0.06), parent=wg, ink=0.003)
            if fl >= 1 and rr.random() < 0.25:
                obj('balc', g_box(1.6, 0.12, 0.8), mat_toon('#d8cfbf'), (0, -0.95, 0.4), parent=wg, ink=0.004); obj('bsnow', g_box(1.55, 0.1, 0.75), SNOWC, (0, -0.85, 0.4), parent=wg, ink=0.002)
                obj('brail', beams([((-0.8, -0.85, 0.8), (0.8, -0.85, 0.8)), ((-0.8, -0.3, 0.8), (0.8, -0.3, 0.8))] + [((-0.8 + i * 0.2, -0.85, 0.8), (-0.8 + i * 0.2, -0.3, 0.8)) for i in range(9)], 0.02), mat_toon('#2b2a2e'), parent=wg, ink=0.002)
    if not shop:
        obj('door', g_box(1.3, 2.2, 0.1), mat_toon('#5a3420'), (w * 0.15, 1.1 + 0.05, 0.05), parent=b_, ink=0.006)
        obj('canopy', g_box(1.8, 0.12, 0.8), mat_toon('#2b2a2e'), (w * 0.15, 2.45, 0.4), parent=b_, ink=0.004); obj('csnow', g_box(1.75, 0.1, 0.75), SNOWC, (w * 0.15, 2.55, 0.4), parent=b_, ink=0.002)
    return b_
# back row (faces +z) and front row (faces -z)
xs = -36.0; i = 0
while xs < 36:
    w_ = [8.5, 7.0, 9.5, 7.5][i % 4]
    building(ST, xs + w_ / 2, -7.2, w_, 4 + (i % 2), FACADES[i % len(FACADES)], 1, shop=(i == 4), seed=i); xs += w_ + 0.2; i += 1
xs = -36.0; i = 0
while xs < 36:
    w_ = [7.5, 9.0, 8.0][i % 3]
    building(ST, xs + w_ / 2, 7.2, w_, 4, FACADES[(i + 3) % len(FACADES)], -1, seed=100 + i); xs += w_ + 0.2; i += 1
# the bakery shopfront (building #4 on the back row: x ~ -1.3 .. 7)
BK = grp('bakery', (-0.2, 0, -7.15), parent=ST)
obj('shopwin', g_plane(5.0, 2.0), mat_emit('#ffcf7a', 1.8), (0, 1.6, 0.03), parent=BK, ink=0, shadow=False)
for k in range(7): obj('loaf', g_sphere(0.18, 10, 8), mat_toon('#c98a3e'), (-1.8 + k * 0.6, 1.0, 0.25), parent=BK, ink=0.004, smooth=True).scale = (1.4, 0.7, 0.8)
obj('shelfb', g_box(5.0, 0.06, 0.4), mat_toon('#8a5a34'), (0, 0.85, 0.2), parent=BK, ink=0.003)
obj('mull', beams([((x_, 0.6, 0.06), (x_, 2.6, 0.06)) for x_ in (-2.5, -0.8, 0.8, 2.5)] + [((-2.5, 2.6, 0.06), (2.5, 2.6, 0.06)), ((-2.5, 0.6, 0.06), (2.5, 0.6, 0.06))], 0.06), mat_toon('#2f5a3a'), parent=BK, ink=0.004)
sign('sign_bread', 4.6, 1.1, (0, 3.25, 0.1), 0.0, BK, post=False)
obj('awning', g_box(5.4, 0.1, 1.3), mat_toon('#c63a2f'), (0, 2.85, 0.65), (0.35, 0, 0), BK, ink=0.006)
for k in range(9): obj('stripe', g_box(0.3, 0.11, 1.31), mat_toon('#f4efe2'), (-2.4 + k * 0.6, 2.85, 0.65), (0.35, 0, 0), BK, ink=0)
obj('bdoor', g_box(1.0, 2.2, 0.08), mat_toon('#2f5a3a'), (3.1, 1.1, 0.05), parent=BK, ink=0.005)
lamp(BK, 0, 1.6, 1.2, energy=180, col=(1.0, 0.8, 0.5), r=1.0)
# bins by the bakery (Laika's sniffing spot), poster, bench, snowman, trees, lamps
for k in range(2):
    bn = grp('bin', (-4.4 + k * 0.9, 0.16, -6.2), parent=ST)
    obj('can', lathe([(0.0, 0.0), (0.33, 0.0), (0.38, 0.85), (0.0, 0.85)], 18), mat_toon(['#5d7a4a', '#7d8590'][k], 0.5), parent=bn, ink=0.006)
    obj('lid', g_cyl(0.42, 0.42, 0.05, 18), mat_toon('#4a4f58'), (0.05, 0.9, 0), (0, 0, 0.15 * k), bn, ink=0.004); obj('lsnow', g_cyl(0.4, 0.4, 0.06, 18), SNOWC, (0.05, 0.95, 0), (0, 0, 0.15 * k), bn, ink=0.002)
for k in range(4): obj('trash', g_box(0.2, 0.05, 0.14), mat_toon(['#f1ecdf', '#c98a3e', '#c63a2f', '#f1ecdf'][k]), (-4.7 + k * 0.35, 0.2, -5.6 + (k % 2) * 0.2), (0, k, 0), ST, ink=0.002)
obj('fishbone', beams([((-3.8, 0.19, -5.3), (-3.4, 0.19, -5.3))] + [((-3.75 + i * 0.08, 0.19, -5.3), (-3.75 + i * 0.08 - 0.04, 0.19, -5.18)) for i in range(5)] + [((-3.75 + i * 0.08, 0.19, -5.3), (-3.75 + i * 0.08 - 0.04, 0.19, -5.42)) for i in range(5)], 0.008), mat_toon('#f4efe2'), parent=ST, ink=0)
obj('poster', g_plane(1.1, 1.55), mat_tex('poster_strays', unlit=True), (-6.6, 2.0, -7.1), parent=ST, ink=0.004)
for x in (-24, -12, 12, 24):
    lp = grp('slamp', (x, 0.16, -4.3), parent=ST)
    obj('post', g_cyl(0.07, 0.1, 4.2, 10), mat_toon('#2b2a33'), (0, 2.1, 0), parent=lp, ink=0.005)
    obj('arm', g_box(0.8, 0.08, 0.08), mat_toon('#2b2a33'), (0.35, 4.1, 0), parent=lp, ink=0.003)
    obj('globe', g_sphere(0.24, 12, 10), mat_emit('#fff1c4', 3.0), (0.7, 3.85, 0), parent=lp, ink=0.004, shadow=False)
    obj('cap', g_cone(0.3, 0.2, 12), mat_toon('#2b2a33'), (0.7, 4.15, 0), parent=lp, ink=0.003); obj('capsnow', g_cone(0.28, 0.12, 12), SNOWC, (0.7, 4.26, 0), parent=lp, ink=0)
for k, x in enumerate((-18, -7.5, 9, 18, 30)):
    tr = grp('tree', (x, 0.16, -5.0 + (k % 2) * 10), parent=ST)
    br = [((0, 0, 0), (0, 3.2, 0))] + [((0, 1.6 + j * 0.4, 0), (math.cos(j * 2.4) * (1.4 - j * 0.15), 2.6 + j * 0.45, math.sin(j * 2.4) * (1.4 - j * 0.15))) for j in range(6)]
    obj('branches', beams(br, 0.07, 6), mat_toon('#4a3428'), parent=tr, ink=0.004)
    for (a_, b_) in br[1:]: obj('bsnow', g_sphere(0.16, 8, 6), SNOWC, b_, parent=tr, ink=0.003, smooth=True).scale = (1.4, 0.5, 1.4)
SNOWMAN = grp('snowman', (7.8, 0.16, -5.0), parent=ST)
for r_, y_ in ((0.5, 0.45), (0.36, 1.15), (0.26, 1.65)): obj('ball', g_sphere(r_, 16, 12), SNOWC, (0, y_, 0), parent=SNOWMAN, ink=0.008, smooth=True)
obj('nose', g_cone(0.05, 0.25, 8), mat_toon('#f08a2a'), (0, 1.65, 0.35), (P2, 0, 0), SNOWMAN, ink=0.002)
for s_ in (-1, 1): obj('eye', g_sphere(0.035, 6, 6), mat_toon('#1c1a1e'), (s_ * 0.09, 1.72, 0.23), parent=SNOWMAN, ink=0)
obj('smhat', lathe([(0.0, 0.0), (0.3, 0.0), (0.3, 0.03), (0.18, 0.04), (0.18, 0.3), (0.0, 0.3)], 16), mat_toon('#4a4038'), (0, 1.86, 0), (0, 0, 0.15), SNOWMAN, ink=0.004)
obj('scarf', g_torus(0.25, 0.06, 18, 8), mat_toon('#c63a2f'), (0, 1.42, 0), parent=SNOWMAN, ink=0.003)
obj('sarms', beams([((-0.3, 1.2, 0), (-0.9, 1.6, 0)), ((0.3, 1.2, 0), (0.85, 1.4, 0.1))], 0.03, 5), mat_toon('#4a3428'), parent=SNOWMAN, ink=0.002)
BENCH = grp('bench', (14.5, 0.16, -6.4), parent=ST)
for k in range(3): obj('slat', g_box(2.0, 0.06, 0.14), mat_toon('#2f5a3a'), (0, 0.5, -0.2 + k * 0.17), parent=BENCH, ink=0.003)
for k in range(2): obj('bslat', g_box(2.0, 0.14, 0.06), mat_toon('#2f5a3a'), (0, 0.75 + k * 0.2, -0.32), parent=BENCH, ink=0.003)
for s_ in (-1, 1): obj('bleg', g_box(0.08, 0.5, 0.5), mat_toon('#2b2a2e'), (s_ * 0.85, 0.25, -0.05), parent=BENCH, ink=0.003)
obj('bsnow', g_box(1.9, 0.08, 0.5), SNOWC, (0, 0.57, 0), parent=BENCH, ink=0.002)
# the newspaper kiosk (shots 3, 23-26)
KI = grp('kiosk', (4.8, 0.16, -5.2), (0, -0.25, 0), ST)
obj('booth', g_box(2.6, 2.4, 1.8), mat_toon('#2f6f5a', 0.5), (0, 1.2, 0), parent=KI, ink=0.01)
obj('kwin', g_plane(1.8, 1.0), mat_emit('#ffe2a8', 1.2), (0, 1.5, 0.91), parent=KI, ink=0, shadow=False)
obj('counter', g_box(2.4, 0.08, 0.6), mat_toon('#8a5a34'), (0, 0.95, 1.15), parent=KI, ink=0.004)
obj('kroof', g_box(3.2, 0.25, 2.4), mat_toon('#c63a2f'), (0, 2.55, 0.1), parent=KI, ink=0.008); obj('krsnow', g_box(3.1, 0.12, 2.3), SNOWC, (0, 2.74, 0.1), parent=KI, ink=0.003)
sign('sign_news', 2.6, 0.62, (0, 3.05, 0.95), 0.0, KI, post=False)
PAPERS = []
for k, nm in enumerate(('paper_great', 'paper_calm', 'paper_eating', 'paper_great', 'paper_calm')):
    pp = obj('front', g_plane(0.5, 0.67), mat_tex(nm, unlit=True), (-1.05 + k * 0.52, 1.75 if k < 3 else 0.62, 0.93 if k < 3 else 0.92), (0, 0, (k - 2) * 0.03), KI, ink=0.003); PAPERS.append(pp)
for k in range(6): obj('stack', g_box(0.5, 0.25, 0.4), mat_toon('#f1ecdf'), (-1.0 + (k % 3) * 0.55, 1.1 + (k // 3) * 0.26, 1.2), (0, 0.1 * k, 0), KI, ink=0.003)
obj('urn', lathe([(0.0, 0.0), (0.22, 0.0), (0.26, 0.4), (0.2, 0.55), (0.06, 0.62), (0.0, 0.62)], 16), GOLD, (1.4, 0.99, 1.2), parent=KI, ink=0.004)
URN = Vector((4.8 + 1.4, 0.16 + 1.65, -5.2 + 1.2))
# tram on overhead wire, laundry line, pigeons, falling snow
for x in range(-36, 40, 12):
    obj('wpole', g_cyl(0.08, 0.1, 6.5, 8), mat_toon('#2b2a33'), (x, 3.25, -4.0), parent=ST, ink=0.004)
    obj('span', g_cyl(0.015, 0.015, 4.2, 4), mat_toon('#1c1a1e'), (x, 6.2, -2.0), (P2, 0, 0), ST, ink=0)
obj('wire', g_cyl(0.012, 0.012, 90, 4), mat_toon('#1c1a1e'), (0, 6.1, -1.25), (0, 0, P2), ST, ink=0)
TRAM = grp('tram', (0, 0, -1.25), parent=ST)
obj('tbody', g_rbox(11, 2.4, 2.4, 0.3, 3), mat_toon('#c63a2f', 0.5), (0, 1.75, 0), parent=TRAM, ink=0.014)
obj('tband', g_box(11.05, 0.9, 2.42), mat_toon('#f1e6c8', 0.5), (0, 2.35, 0), parent=TRAM, ink=0)
for k in range(8):
    for s_ in (-1, 1): obj('twin', g_plane(0.95, 0.7), mat_emit('#ffe2a8', 1.2), (-4.5 + k * 1.28, 2.35, s_ * 1.22), (0, 0 if s_ > 0 else math.pi, 0), TRAM, ink=0, shadow=False)
obj('troof', g_box(10.6, 0.25, 2.2), mat_toon('#8a8f86'), (0, 3.05, 0), parent=TRAM, ink=0.006); obj('trsnow', g_box(10.4, 0.1, 2.1), SNOWC, (0, 3.22, 0), parent=TRAM, ink=0.002)
obj('panto', beams([((-0.6, 3.2, 0), (0, 4.8, 0)), ((0.6, 3.2, 0), (0, 4.8, 0)), ((-0.5, 4.8, 0), (0.5, 4.8, 0))], 0.03), mat_toon('#2b2a33'), parent=TRAM, ink=0.002)
for x_ in (-3.5, 3.5):
    for s_ in (-1, 1): tire(TRAM, (x_, 0.4, s_ * 1.1), R_=0.35, white=False)
obj('tlight', g_sphere(0.16, 10, 8), mat_emit('#fff1c4', 4), (5.55, 1.2, 0), parent=TRAM, ink=0.003, shadow=False)
LINE_CLOTHES = []
obj('cline', g_cyl(0.008, 0.008, 6.5, 4), mat_toon('#2b2a2e'), (-14.0, 7.6, -6.4), (0, 0, P2), ST, ink=0)
for k in range(6):
    cl = obj('cloth', g_plane(0.6, 0.8), mat_toon(['#f4efe2', '#2f6fb0', '#c63a2f', '#f2c94a', '#3f8a45', '#f4efe2'][k], 0.9), (-16.6 + k * 1.0, 7.18, -6.4), parent=ST, ink=0.003); LINE_CLOTHES.append(cl)
SPIGEONS = []
for k in range(5):
    pg_ = grp('spigeon', (-2.5 + k * 0.7, 0.16, -4.6 + (k % 2) * 0.4), (0, k * 1.3, 0), ST); SPIGEONS.append(pg_)
    obj('pb', g_sphere(0.13, 10, 8), mat_toon('#8a93a6'), (0, 0.15, 0), parent=pg_, ink=0.004, smooth=True).scale = (1.3, 1.0, 1.0)
    obj('ph', g_sphere(0.07, 8, 6), mat_toon('#5f6a80'), (0.16, 0.27, 0), parent=pg_, ink=0.003, smooth=True)
    obj('pbk', g_cone(0.02, 0.06, 6), mat_toon('#e0b03a'), (0.24, 0.26, 0), (0, 0, -P2), pg_, ink=0)
FLAKEM = mat_emit('#ffffff', 1.2)
FLAKES = [merged('flakes', [(g_octa(0.018 + RNG.random() * 0.02), (RNG.uniform(-18, 18), RNG.uniform(0, 14), RNG.uniform(-8, 10))) for _ in range(700)], FLAKEM, ST, ink=0) for _ in range(2)]
for fk in FLAKES: fk.visible_shadow = False

def anim_street(f, night=False):
    t = f / 30.0
    for k, fk in enumerate(FLAKES): fk.location = (0.3 * math.sin(t * 0.7 + k), -((t * 1.1 + k * 7.0) % 14.0) + (7.0 if k else 0.0) + 3.5, 0)
    tx = FXS.get('tram', -999); TRAM.location = (tx, 0, -1.25); TRAM.hide_render = tx < -100
    for o_ in TRAM.children_recursive: o_.hide_render = TRAM.hide_render
    for k, cl in enumerate(LINE_CLOTHES): cl.rotation_euler = (0.35 * math.sin(t * 2.3 + k), 0, 0.08 * math.sin(t * 3.1 + k))
    for k, pg_ in enumerate(SPIGEONS):
        peck = max(0.0, math.sin(t * 4 + k * 1.9)); pg_.children[1].location = (0.16 + 0.05 * peck, 0.27 - 0.12 * peck, 0)
        pg_.location = (-2.5 + k * 0.7 + 0.2 * math.sin(t * 0.5 + k), 0.16, pg_.location[2])
    SNOWMAN.rotation_euler = (0, 0.03 * math.sin(t * 0.8), 0)
    for i, p in enumerate(PUFFS[:3]):                         # tea-urn steam at the kiosk
        o, m, _ = p['o'], p['m'], p['r']; age = (t * 0.5 + i / 3) % 1.0
        o.location = (URN.x - 360 + 0.05 * math.sin(t + i), URN.y + age * 0.6, URN.z); s_ = 0.03 + age * 0.08; o.scale = (s_, s_, s_); set_alpha(m, 0.35 * (1 - age)); o.hide_render = False
    for i, p in enumerate(PUFFS[3:9]):                        # chimney smoke drifting
        o, m, (r0, r1, r2) = p['o'], p['m'], p['r']; age = (t * 0.18 + r0) % 1.0; cx = -20 + i * 7.5
        o.location = (cx + age * 2.5, 18.5 + age * 4, -10.2); s_ = 0.4 + age * 1.3; o.scale = (s_, s_ * 0.8, s_); set_alpha(m, 0.5 * (1 - age)); o.hide_render = False
ANIM['street'] = anim_street
ANIM['street_night'] = lambda f: anim_street(f, True)

# ================================================================== DOCTOR'S APARTMENT (cosy evening) ==================================================================
SET_X['flat'] = 480; FL = grp('set_flat', (480, 0, 0)); SETS['flat'] = FL
SET_LOOK['flat'] = ('#f0d8b0', 0.5, 0.4, (1.0, 0.9, 0.75))
AW, AD, AH = 9.0, 7.0, 3.2; ABZ = -3.5
obj('floor', g_plane(AW, AD), mat_tex('planks', rep=(3, 2), rough=0.5), (0, 0, 0), (-P2, 0, 0), FL, ink=0)
for nm, w_, loc, ry in (('wb', AW, (0, 0, ABZ), 0.0), ('wl', AD, (-AW / 2, 0, 0), P2), ('wr', AD, (AW / 2, 0, 0), -P2), ('wf', AW, (0, 0, -ABZ), math.pi)):
    wg = grp(nm, loc, (0, ry, 0), FL)
    obj('paper', g_plane(w_, AH), mat_tex('floral', rep=(w_ / 1.4, AH / 1.4)), (0, AH / 2, 0), parent=wg, ink=0)
    obj('skirt', g_box(w_, 0.16, 0.05), mat_toon('#6b4a2a'), (0, 0.08, 0.03), parent=wg, ink=0.004)
    obj('picrail', g_box(w_, 0.06, 0.06), mat_toon('#6b4a2a'), (0, AH - 0.35, 0.03), parent=wg, ink=0.003)
obj('ceiling', g_plane(AW, AD), mat_toon('#f4ecd8', 0.8), (0, AH, 0), (P2, 0, 0), FL, ink=0)
# Soviet wall rug above the sofa (left of the back wall), sofa, cat
obj('wallrug', g_plane(2.6, 1.7), mat_tex('rug'), (-2.2, 1.75, ABZ + 0.03), parent=FL, ink=0.004)
SOFA = grp('sofa', (-2.2, 0, ABZ + 0.55), parent=FL)
obj('sseat', g_rbox(2.4, 0.4, 0.85, 0.08, 2), mat_toon('#5a7a9a', 0.8), (0, 0.42, 0), parent=SOFA, ink=0.008)
obj('sback', g_rbox(2.4, 0.6, 0.25, 0.08, 2), mat_toon('#4f6d8a', 0.8), (0, 0.85, -0.32), parent=SOFA, ink=0.008)
for s_ in (-1, 1): obj('sarm', g_rbox(0.25, 0.5, 0.85, 0.08, 2), mat_toon('#4f6d8a', 0.8), (s_ * 1.25, 0.55, 0), parent=SOFA, ink=0.006)
for k in range(2): obj('pillow', g_rbox(0.5, 0.4, 0.15, 0.06, 2), mat_toon(['#e8b83a', '#c63a2f'][k]), (-0.8 + k * 1.5, 0.82, -0.18), (0.2, 0, 0.2 - 0.4 * k), SOFA, ink=0.004)
for k in range(4): obj('sleg', g_cyl(0.04, 0.03, 0.22, 8), mat_toon('#3a2a1e'), ((-1.1, 1.1)[k % 2], 0.11, (-0.35, 0.35)[k // 2]), parent=SOFA, ink=0.002)
CAT = grp('cat', (0.6, 0.62, 0.05), parent=SOFA)
obj('cbody', g_sphere(0.2, 12, 10), mat_toon('#e08a3a'), (0, 0.1, 0), parent=CAT, ink=0.005, smooth=True).scale = (1.5, 0.8, 0.9)
obj('chead', g_sphere(0.13, 12, 10), mat_toon('#e08a3a'), (0.3, 0.2, 0.05), parent=CAT, ink=0.004, smooth=True)
for s_ in (-1, 1): obj('cear', g_cone(0.05, 0.09, 6), mat_toon('#e08a3a'), (0.3, 0.33, 0.05 + s_ * 0.07), parent=CAT, ink=0.002)
CATTAIL = grp('ctail', (-0.28, 0.12, 0), parent=CAT); obj('tail', g_tube([(0, 0, 0), (-0.15, 0.05, 0.05), (-0.25, 0.18, 0.1), (-0.22, 0.3, 0.12)], 0.035, 6), mat_toon('#e08a3a'), parent=CATTAIL, ink=0.003)
for k in range(3): obj('cstripe', g_box(0.04, 0.12, 0.3), mat_toon('#b5602a'), (-0.15 + k * 0.12, 0.2, 0), parent=CAT, ink=0)
# tiled stove (kachelofen) with glowing fire door, right of centre
STV = grp('stove', (2.2, 0, ABZ + 0.45), parent=FL)
obj('tiles', g_rbox(1.3, 2.6, 0.9, 0.05, 2), mat_toon('#f1ead8', 0.3, 0.4), (0, 1.3, 0), parent=STV, ink=0.01)
for r_ in range(7):
    for c_ in range(4): obj('tile', g_box(0.28, 0.32, 0.02), mat_toon(['#3f7fb0', '#f1ead8'][(r_ + c_) % 2], 0.25, 0.4), (-0.45 + c_ * 0.3, 0.3 + r_ * 0.34, 0.46), parent=STV, ink=0.002)
obj('stcap', g_box(1.45, 0.15, 1.0), mat_toon('#d9a83a', 0.3, 0.6), (0, 2.65, 0), parent=STV, ink=0.004)
obj('firedoor', g_box(0.4, 0.32, 0.04), mat_toon('#2b2a2e'), (0, 0.55, 0.48), parent=STV, ink=0.003)
STOVEGLOW = obj('glow', g_box(0.3, 0.12, 0.02), mat_emit('#ff8a3d', 6), (0, 0.55, 0.505), parent=STV, ink=0, shadow=False)
STOVELIGHT = lamp(STV, 0, 0.5, 0.9, energy=60, col=(1.0, 0.55, 0.25), r=0.3)
# window with snowy night + plant, curtains
AWIN = grp('awin', (0.0, 0, ABZ + 0.04), parent=FL)
obj('aview', g_plane(1.4, 1.6), mat_sky('skyline'), (0, 1.75, 0), parent=AWIN, ink=0, shadow=False)
obj('aframe', beams([((-0.7, 0.95, 0.05), (0.7, 0.95, 0.05)), ((-0.7, 2.55, 0.05), (0.7, 2.55, 0.05)), ((-0.7, 0.95, 0.05), (-0.7, 2.55, 0.05)), ((0.7, 0.95, 0.05), (0.7, 2.55, 0.05)), ((0, 0.95, 0.05), (0, 2.55, 0.05)), ((-0.7, 2.0, 0.05), (0.7, 2.0, 0.05))], 0.04), mat_toon('#f4efe2'), parent=AWIN, ink=0.003)
obj('asill', g_box(1.7, 0.06, 0.3), mat_toon('#f4efe2'), (0, 0.92, 0.15), parent=AWIN, ink=0.003)
obj('apot', g_cyl(0.1, 0.08, 0.16, 12), mat_toon('#b5523e'), (0.45, 1.03, 0.15), parent=AWIN, ink=0.003)
for k in range(5): obj('aleaf', g_sphere(0.08, 8, 6), mat_toon('#3f8a45'), (0.45 + math.cos(k * 1.3) * 0.07, 1.18 + k * 0.03, 0.15 + math.sin(k * 1.3) * 0.07), parent=AWIN, ink=0.002, smooth=True)
ACURT = []
for s_ in (-1, 1):
    cg = grp('acurt', (s_ * 0.85, 0, 0.12), parent=AWIN); ACURT.append(cg)
    for k in range(4): obj('afold', g_cyl(0.06, 0.07, 1.9, 8), mat_toon('#f2e6c4', 0.9), (s_ * k * 0.06, 1.75, 0.02 * (k % 2)), parent=cg, ink=0.003, smooth=True)
lamp(FL, 0, 1.8, ABZ - 1.0, energy=90, col=(0.6, 0.7, 1.0), r=0.8)
# cuckoo clock above the stove
CK = grp('cuckoo', (3.6, 2.2, ABZ + 0.05), parent=FL)
obj('house', g_box(0.4, 0.45, 0.2), mat_toon('#6b4a2a'), (0, 0, 0.1), parent=CK, ink=0.004)
obj('croof', g_box(0.5, 0.06, 0.25), mat_toon('#3a2a1e'), (0, 0.26, 0.1), (0, 0, 0.3), CK, ink=0.002); obj('croof2', g_box(0.5, 0.06, 0.25), mat_toon('#3a2a1e'), (0, 0.26, 0.1), (0, 0, -0.3), CK, ink=0.002)
obj('cface', g_cyl(0.12, 0.12, 0.01, 20), mat_toon('#f4efe2'), (0, -0.02, 0.21), (P2, 0, 0), CK, ink=0.002)
CPEND = grp('cpend', (0, -0.22, 0.12), parent=CK); obj('crod', g_box(0.01, 0.45, 0.01), GOLD, (0, -0.22, 0), parent=CPEND, ink=0); obj('cbob', g_cyl(0.05, 0.05, 0.01, 12), GOLD, (0, -0.45, 0), (P2, 0, 0), CPEND, ink=0)
for s_ in (-1, 1): obj('pinecone', g_cyl(0.025, 0.03, 0.12, 8), mat_toon('#5a3420'), (s_ * 0.1, -0.6 - 0.1 * s_, 0.1), parent=CK, ink=0.002)
# fridge with the kids' drawing, dining table with teapot and toys, radio, standard lamp, door with coats
FR_ = grp('fridge', (AW / 2 - 0.45, 0, -1.6), (0, -P2, 0), FL)
obj('fbody', g_rbox(0.8, 1.5, 0.7, 0.12, 3), mat_toon('#f4f1ea', 0.25, 0.5), (0, 0.75, 0), parent=FR_, ink=0.008)
obj('fhandle', g_box(0.05, 0.25, 0.06), mat_toon('#c9ccd2', 0.2, 0.7), (0.3, 1.05, 0.37), parent=FR_, ink=0.002)
obj('fbadge', g_box(0.3, 0.05, 0.01), GOLD, (0, 1.35, 0.355), parent=FR_, ink=0)
obj('drawing', g_plane(0.42, 0.33), mat_tex('drawing', unlit=True), (-0.05, 0.95, 0.36), (0, 0, 0.06), FR_, ink=0.002)
obj('magnet', g_sphere(0.025, 8, 6), mat_toon('#c63a2f'), (-0.05, 1.11, 0.37), parent=FR_, ink=0)
TB = grp('table', (1.0, 0, 0.6), parent=FL)
obj('ttop', g_cyl(0.65, 0.65, 0.05, 28), mat_toon('#8a5a34'), (0, 0.75, 0), parent=TB, ink=0.006)
obj('cloth', g_cyl(0.7, 0.72, 0.1, 28, caps=False), mat_toon('#f4efe2'), (0, 0.72, 0), parent=TB, ink=0.004); obj('clothtop', g_cyl(0.69, 0.69, 0.01, 28), mat_toon('#f4efe2'), (0, 0.78, 0), parent=TB, ink=0)
obj('tleg', g_cyl(0.06, 0.1, 0.72, 10), mat_toon('#6b4a2a'), (0, 0.36, 0), parent=TB, ink=0.003)
obj('teapot', lathe([(0.0, 0.0), (0.12, 0.0), (0.15, 0.08), (0.12, 0.16), (0.05, 0.19), (0.0, 0.2)], 16), mat_toon('#2f6fb0', 0.2, 0.5), (0.15, 0.79, 0.05), parent=TB, ink=0.003)
obj('spout', g_tube([(0.27, 0.86, 0.05), (0.33, 0.92, 0.05), (0.37, 0.96, 0.05)], 0.02, 6), mat_toon('#2f6fb0'), parent=TB, ink=0.002)
for k in range(3): obj('cup', g_cyl(0.045, 0.035, 0.07, 12), mat_toon('#f4efe2'), (-0.3 + k * 0.2, 0.82, -0.3 + 0.1 * k), parent=TB, ink=0.002)
for k in range(2): obj('chairf', g_box(0.42, 0.05, 0.42), mat_toon('#8a5a34'), (-0.85 + 1.7 * k, 0.45, 0.2), parent=TB, ink=0.004); obj('chairb', g_box(0.42, 0.5, 0.05), mat_toon('#8a5a34'), (-0.85 + 1.7 * k, 0.72, 0.2 + (0.21 if k == 0 else -0.21)), parent=TB, ink=0.004)
LETTERS = ['#c63a2f', '#2f6fb0', '#f2c94a', '#3f8a45', '#e08a3a', '#c9a3c9']
for k in range(6): obj('block', g_box(0.14, 0.14, 0.14), mat_toon(LETTERS[k]), (-1.3 + (k % 3) * 0.16, 0.07 + (k // 3) * 0.14, 1.4), (0, k * 0.4, 0), FL, ink=0.003)
TRAIN = grp('toytrain', (-0.6, 0, 1.9), (0, 0.4, 0), FL)
for k in range(3):
    obj('car', g_box(0.3, 0.16, 0.16), mat_toon(['#c63a2f', '#2f6fb0', '#3f8a45'][k]), (-k * 0.34, 0.12, 0), parent=TRAIN, ink=0.003)
    for s_ in (-1, 1): obj('w', g_cyl(0.04, 0.04, 0.02, 10), mat_toon('#2b2a2e'), (-k * 0.34 + s_ * 0.09, 0.04, 0.09), (P2, 0, 0), TRAIN, ink=0)
obj('chim', g_cyl(0.035, 0.035, 0.1, 8), mat_toon('#2b2a2e'), (0.08, 0.25, 0), parent=TRAIN, ink=0.002)
BALL = obj('ball', g_sphere(0.12, 16, 12), mat_toon('#d9332e', 0.3), (0.3, 0.12, 1.6), parent=FL, ink=0.004, smooth=True)
obj('ballstripe', g_torus(0.121, 0.015, 24, 6), mat_toon('#f4efe2'), (0.3, 0.12, 1.6), (0.4, 0, 0.3), FL, ink=0)
RAD = grp('radio', (-4.0, 0, -1.0), (0, P2, 0), FL)
obj('rtable', g_box(0.7, 0.75, 0.45), mat_toon('#6b4a2a'), (0, 0.375, 0), parent=RAD, ink=0.004)
obj('rbody', g_rbox(0.6, 0.4, 0.3, 0.06, 2), mat_toon('#8a5a34', 0.3), (0, 0.95, 0), parent=RAD, ink=0.004)
obj('rgrill', g_plane(0.3, 0.25), mat_toon('#e9d9b0', 0.8), (-0.1, 0.97, 0.155), parent=RAD, ink=0.002)
obj('rdial', g_cyl(0.06, 0.06, 0.01, 14), mat_emit('#ffd98a', 1.5), (0.18, 0.97, 0.155), (P2, 0, 0), RAD, ink=0)
SL = grp('stdlamp', (-3.8, 0, 1.6), parent=FL)
obj('spole', g_cyl(0.025, 0.025, 1.6, 8), GOLD, (0, 0.8, 0), parent=SL, ink=0.002); obj('sfoot', g_cyl(0.2, 0.22, 0.04, 14), GOLD, (0, 0.02, 0), parent=SL, ink=0.002)
obj('sshade', g_cyl(0.18, 0.32, 0.35, 20, caps=False), mat_toon('#f2c94a', 0.6, 0.1, '#f2c94a', 0.6), (0, 1.7, 0), parent=SL, ink=0.004)
lamp(SL, 0, 1.6, 0, energy=200, col=(1.0, 0.85, 0.6), r=0.3)
ADOOR = grp('adoor', (-AW / 2 + 0.05, 0, 1.8), (0, P2, 0), FL)
obj('dleaf', g_box(0.95, 2.1, 0.05), mat_toon('#8a5a34'), (0, 1.05, 0.02), parent=ADOOR, ink=0.006)
obj('dknob', g_sphere(0.04, 8, 6), GOLD, (0.38, 1.0, 0.07), parent=ADOOR, ink=0)
for k in range(3): obj('hook', g_sphere(0.03, 6, 6), GOLD, (-1.0 + k * 0.25, 1.8, 0.04), parent=ADOOR, ink=0)
obj('acoat', g_rbox(0.4, 0.8, 0.18, 0.08, 2), mat_toon('#4a4f58'), (-1.0, 1.45, 0.1), parent=ADOOR, ink=0.004)
obj('scarfh', g_box(0.12, 0.6, 0.04), mat_toon('#c63a2f'), (-0.75, 1.5, 0.1), parent=ADOOR, ink=0.003)
obj('ushanka', g_sphere(0.15, 12, 8), mat_toon('#6b5a48'), (-0.5, 1.82, 0.12), parent=ADOOR, ink=0.003, smooth=True)
obj('frug', g_cyl(1.4, 1.4, 0.01, 32), mat_toon('#c95a3a', 0.9), (0.2, 0.005, 0.8), parent=FL, ink=0.003).scale = (1.0, 1.0, 0.7)
for k in range(4): obj('frug_ring', g_torus(1.15 - k * 0.25, 0.04, 32, 4), mat_toon(['#f2c94a', '#2f5a3a', '#f4efe2', '#2f5a3a'][k]), (0.2, 0.012, 0.8), (P2, 0, 0), FL, ink=0).scale = (1.0, 0.7, 1.0)
CEILL = grp('ceillamp', (0.5, AH - 0.5, 0), parent=FL)
obj('ccord', g_cyl(0.01, 0.01, 0.5, 4), mat_toon('#1c1a1e'), (0, 0.25, 0), parent=CEILL, ink=0)
obj('cshade', g_cyl(0.12, 0.4, 0.25, 20, caps=False), mat_toon('#f2a65a', 0.6, 0.1, '#f2a65a', 0.5), (0, -0.1, 0), parent=CEILL, ink=0.004)
lamp(CEILL, 0, -0.3, 0, energy=220, col=(1.0, 0.85, 0.6), r=0.4)

def anim_flat(f):
    t = f / 30.0
    CPEND.rotation_euler = (0, 0, 0.3 * math.sin(t * 2 * math.pi * 0.8))
    CATTAIL.rotation_euler = (0, 0.4 * math.sin(t * 2.2), 0.2 * math.sin(t * 1.3))
    CAT.children[0].scale = (1.5, 0.8 + 0.03 * math.sin(t * 3), 0.9)              # breathing
    STOVELIGHT.data.energy = 55 + 15 * math.sin(t * 7) + 8 * math.sin(t * 17)
    for k, cg in enumerate(ACURT): cg.rotation_euler = (0.03 * math.sin(t * 1.2 + k), 0, 0)

FLYP = [obj('flypaper', g_plane(0.42, 0.56), mat_tex(['paper_great', 'paper_calm', 'paper_eating'][k % 3], unlit=True), (0, -5, 0), parent=ST, ink=0.003) for k in range(12)]
STARG = grp('shootingstar', (0, -50, 0), parent=ST)
obj('head', g_sphere(0.5, 16, 10), mat_emit('#fff2c8', 2.2), parent=STARG, ink=0, shadow=False, smooth=True)
obj('halo', g_sphere(0.85, 16, 10), (lambda m_: (set_alpha(m_, 0.35), m_)[1])(mat_fade('#ffd98a', emit=True)), parent=STARG, ink=0, shadow=False, smooth=True)
for (r_, h_, col_, a_) in ((0.5, 5.0, '#ffd98a', 0.75), (0.8, 11.0, '#ff8a3d', 0.45)):   # tail along local -X, wide at the head
    m_ = mat_fade(col_, emit=True); set_alpha(m_, a_)
    obj('tail', g_cone(r_, h_, 24, open_end=True), m_, (-h_ / 2, 0, 0), (0, 0, P2), STARG, ink=0, shadow=False)
def street_fx(f):
    t = f / 30.0; pt = FXS.get('papers', -1.0)
    for k, pp in enumerate(FLYP):
        if pt < 0: pp.hide_render = True; continue
        pp.hide_render = False; u = (pt * 1.3 + k / 12.0) % 1.0; a_ = k * 2.4 + t * 1.5
        pp.location = (4.8 + math.cos(a_) * (0.8 + 2.5 * u), 1.5 + 4.0 * u + 0.4 * math.sin(t * 3 + k), -3.4 + math.sin(a_) * (0.6 + 1.5 * u))
        pp.rotation_euler = (t * 3 + k, t * 2 + k * 0.7, t * 1.3)
    st_ = FXS.get('star', -1.0)
    STARG.hide_render = st_ < 0
    if st_ >= 0:   # starts high in the middle of the opening tilt, crosses into the open sky above the street as the camera settles
        a_, b_ = Vector((49.0, 40.0, -5.5)), Vector((55.8, 17.8, -21.4)); p_ = a_.lerp(b_, st_)
        STARG.location = p_; STARG.rotation_mode = 'QUATERNION'; STARG.rotation_quaternion = (a_ - b_).to_track_quat('-X', 'Y'); STARG.scale = (2.6,) * 3
_anim_street_orig = anim_street
def anim_street(f, night=False):
    _anim_street_orig(f, night); street_fx(f)
    for o_ in STARG.children_recursive: o_.hide_render = STARG.hide_render
ANIM['street'] = anim_street
ANIM['street_night'] = lambda f: anim_street(f, True)

ANIM['flat'] = anim_flat

# ================================================================== ORBIT (capsule over Earth) ==================================================================
def g_usphere(r, seg=48, rings=24):
    return lathe([(math.sin(i / rings * math.pi) * r, -math.cos(i / rings * math.pi) * r) for i in range(rings + 1)], seg, caps=False)
SET_X['orbit'] = 600; OB = grp('set_orbit', (600, 0, 0)); SETS['orbit'] = OB
SET_LOOK['orbit'] = ('#0b1430', 0.25, 2.6, (1.0, 0.97, 0.9))
obj('spacedome', g_usphere(330, 48, 24), mat_sky('space'), (0, 0, 0), parent=OB, ink=0, shadow=False)
OSTARS = merged('ostars', [(g_octa(0.4 + RNG.random() * 0.7), (math.cos(a_) * math.cos(b_) * 300, math.sin(b_) * 300, math.sin(a_) * math.cos(b_) * 300))
                           for a_, b_ in ((RNG.uniform(0, 6.283), RNG.uniform(-1.2, 1.4)) for _ in range(500))], mat_emit('#ffffff', 5.0), OB, ink=0)
OSTARS.visible_shadow = False
EARTHG = grp('earth', (0, -47, -12), parent=OB)
EARTH = obj('earth', g_usphere(40, 96, 48), mat_tex('earth', rough=0.6), (0, 0, 0), (0.4, 0, 0.2), EARTHG, ink=0.004, smooth=True)
CLOUDS = obj('clouds', g_usphere(40.35, 96, 48), mat_tex('clouds', alpha=True, rough=0.9), (0, 0, 0), (0.4, 0, 0.2), EARTHG, ink=0, smooth=True, shadow=False)
ATM = mat_fade('#8fc8ff'); set_alpha(ATM, 0.07)
obj('atmo', g_usphere(41.6, 96, 48), ATM, parent=EARTHG, ink=0, smooth=True, shadow=False)
obj('sundisc', g_sphere(9, 24, 16), mat_emit('#fff6d8', 12.0), (230, 70, -200), parent=OB, ink=0, shadow=False, smooth=True)
CAPO = grp('capsule_o', (0, 0, 0), parent=OB)
obj('obody', lathe([(1.05, -1.6), (1.05, -0.4), (0.85, 0.7), (0.62, 1.4), (0.4, 1.9), (0.0, 2.05)], 36), mat_toon('#d9dde4', 0.2, 0.7), parent=CAPO, ink=0.02)
for y_, r_ in ((-1.0, 1.06), (0.1, 0.95), (1.0, 0.72)): obj('oseam', g_torus(r_, 0.02, 36, 6), mat_toon('#7d8590'), (0, y_, 0), (P2, 0, 0), CAPO, ink=0)
obj('osph', g_sphere(0.3, 20, 14), mat_toon('#eef2f8', 0.1, 0.9), (0, 2.25, 0), parent=CAPO, ink=0.004, smooth=True)
obj('oants', beams([((0, 2.25, 0), (math.cos(a) * 2.8, 0.2, -math.sin(a) * 2.8)) for a in (0.6, 2.2, 3.8, 5.4)], 0.015, 6), mat_toon('#e8ecf2'), parent=CAPO, ink=0)
obj('port_ring', g_torus(0.3, 0.06, 28, 8), mat_toon('#7d8590', 0.3, 0.6), (0, -0.55, 1.07), parent=CAPO, ink=0.004)
obj('port_hole', g_cyl(0.3, 0.3, 0.02, 28), mat_toon('#1c2040', 0.1, 0.8), (0, -0.55, 1.05), (P2, 0, 0), CAPO, ink=0)
obj('ostencil', g_plane(0.9, 0.23), mat_tex('stencil_sp2', unlit=True), (0, 0.35, 0.93), (-0.25, 0, 0), CAPO, ink=0)
obj('obase', g_cyl(1.07, 1.07, 0.2, 36), mat_toon('#5a5f6a'), (0, -1.65, 0), parent=CAPO, ink=0.006)
for o_ in CAPO.children_recursive:                      # the capsule never shadows the planet (scale cheat)
    if o_.type == 'MESH':
        for i_, m_ in enumerate(o_.data.materials):
            if m_ and m_ != INK:
                m2 = m_.copy(); m2.shadow_method = 'NONE'; o_.data.materials[i_] = m2
FALLGLOW = mat_emit('#ff5a1f', 1.7)
FALLG = obj('fallglow', g_sphere(1.2, 24, 14), FALLGLOW, (0, -1.75, 0), parent=CAPO, ink=0, shadow=False, smooth=True)
FALLTM = mat_fade('#ff9a3d', emit=True); set_alpha(FALLTM, 0.55)
FALLT = obj('falltrail', g_cone(1.25, 7.0, 32, open_end=True), FALLTM, (0, -1.6 + 3.5, 0), parent=CAPO, ink=0, shadow=False)
FALLT2M = mat_fade('#ffd36a', emit=True); set_alpha(FALLT2M, 0.5)
FALLT2 = obj('falltrail2', g_cone(0.8, 4.0, 24, open_end=True), FALLT2M, (0, -1.6 + 2.0, 0), parent=CAPO, ink=0, shadow=False)
COUNTER = obj('counter', g_plane(2.4, 0.98), mat_tex('counter', unlit=True), (2.4, 1.6, 0.6), (0, -0.4, 0), OB, ink=0.006)
GLINT = obj('glint', g_octa(0.12), mat_emit('#ffffff', 8.0), (0.6, 0.9, 0.7), parent=CAPO, ink=0, shadow=False)
def anim_orbit(f):
    t = f / 30.0
    _et = float(os.environ.get('LAIKA_EARTH', '-0.35,0').split(',')[0]); _eo = float(os.environ.get('LAIKA_EARTH', '-0.35,0').split(',')[1])
    EARTH.rotation_euler = (_et, _eo + t * 0.05, 0.2); CLOUDS.rotation_euler = (_et, _eo + t * 0.065, 0.2)   # pole tipped away: continents face the camera, no flat ice-cap disc
    rot = FXS.get('caprot', 1)
    CAPO.rotation_euler = (0.08 * math.sin(t * 0.4) * rot, t * 0.12 * rot, 0.05 * math.sin(t * 0.3) * rot)
    fall = FXS.get('fall', 0.0); CAPO.location = (0, -fall * 9.0, -fall * 4.0)
    FALLG.hide_render = fall <= 0; FALLG.scale = (1.0 + 0.2 * fall, 0.35 + 0.35 * fall, 1.0 + 0.2 * fall)
    fl_ = 1 + 0.08 * math.sin(t * 40)
    for tr_, k_ in ((FALLT, 1.0), (FALLT2, 0.8)):
        tr_.hide_render = fall <= 0.02; tr_.scale = (fl_, max(0.01, min(1.0, fall * 1.6)) * k_ * fl_, fl_)
        tr_.location = (0, -1.6 + tr_.scale[1] * (3.5 if tr_ is FALLT else 2.0), 0)
    cpop = FXS.get('counter', 0.0); COUNTER.hide_render = cpop <= 0; COUNTER.scale = (max(0.01, M_smooth(cpop) * (1 + 0.15 * math.sin(cpop * 9) * (1 - cpop))),) * 3
    GLINT.scale = (max(0.0, math.sin(t * 2.5)) ** 4,) * 3
    sun.rotation_euler = (math.radians(50), 0, math.radians(25))
ANIM['orbit'] = anim_orbit

# ================================================================== CAPSULE INTERIOR (cutaway cabin) ==================================================================
SET_X['cabin'] = 720; CB = grp('set_cabin', (720, 0, 0)); SETS['cabin'] = CB
SET_LOOK['cabin'] = ('#2a2f4a', 0.3, 0.0, (1.0, 1.0, 1.0))
CBR = 0.85
shell = obj('cshell', lathe([(CBR, -0.8), (CBR, 0.8)], 40, caps=False), mat_tex('quilt', rep=(6, 2)), (0, CBR, 0), (P2, 0, 0), CB, ink=0)
obj('crim', g_torus(CBR, 0.05, 40, 8), mat_toon('#9aa2ac', 0.3), (0, CBR, 0.8), parent=CB, ink=0.006)
obj('crim2', g_torus(CBR + 0.06, 0.04, 40, 8), mat_toon('#d9dde4', 0.3), (0, CBR, 0.8), parent=CB, ink=0.004)
obj('outer', lathe([(CBR + 0.1, -0.85), (CBR + 0.1, 0.8)], 40, caps=False), mat_toon('#d9dde4', 0.2, 0.7), (0, CBR, 0), (P2, 0, 0), CB, ink=0.01)
obj('cback', g_cyl(CBR, CBR, 0.02, 40), mat_toon('#5a5f6a'), (0, CBR, -0.8), (P2, 0, 0), CB, ink=0)
obj('panel', g_plane(0.9, 0.34), mat_tex('dials', unlit=True), (0.15, CBR + 0.28, -0.78), parent=CB, ink=0.003)
obj('cport', g_circle(0.2, 28), mat_sky('earth'), (-0.45, CBR + 0.15, -0.785), parent=CB, ink=0)
obj('cportring', g_torus(0.2, 0.035, 28, 6), mat_toon('#9aa2ac', 0.3), (-0.45, CBR + 0.15, -0.775), parent=CB, ink=0.003)
CFLOOR = obj('cfloor', g_box(1.4, 0.06, 1.5), mat_toon('#7d8590'), (0, 0.22, 0), parent=CB, ink=0.004)
CBED = grp('cbed', (0, 0.26, -0.1), parent=CB)
obj('cushion', g_box(0.8, 0.1, 0.9), mat_toon('#b7322e', 0.9), (0, 0.05, 0), parent=CBED, ink=0.004)
for k in range(3):
    obj('stripe', g_box(0.81, 0.005, 0.05), mat_toon('#2a3d6b'), (0, 0.103, -0.3 + k * 0.3), parent=CBED, ink=0)
    obj('stripe', g_box(0.05, 0.005, 0.91), mat_toon('#f2c94a'), (-0.25 + k * 0.25, 0.104, 0), parent=CBED, ink=0)
obj('tray', g_box(0.3, 0.06, 0.18), mat_toon('#9aa2ac', 0.3), (0.5, 0.32, -0.5), parent=CB, ink=0.003)
for k in range(3): obj('jelly', g_box(0.07, 0.06, 0.07), mat_toon('#e8b83a', 0.1, 0.6), (0.42 + k * 0.08, 0.38, -0.5), parent=CB, ink=0.002)
WARN = obj('warn', g_sphere(0.07, 12, 8), mat_emit('#ff3b2f', 6.0), (0.0, 2 * CBR - 0.08, -0.3), parent=CB, ink=0.002, shadow=False)
WARNL = lamp(CB, 0, 2 * CBR - 0.25, -0.2, energy=40, col=(1.0, 0.25, 0.2), r=0.1)
lamp(CB, 0.2, CBR + 0.4, 0.4, energy=35, col=(1.0, 0.9, 0.75), r=0.2)
TH = grp('thermo', (-0.62, CBR + 0.25, -0.45), (0, 0.6, 0), CB)
obj('ttube', g_cyl(0.035, 0.035, 0.6, 12), mat_toon('#eef4fa', 0.05, 0.9), (0, 0, 0), parent=TH, ink=0.003)
obj('tbulb', g_sphere(0.06, 12, 8), mat_toon('#e0302a'), (0, -0.32, 0), parent=TH, ink=0.002)
THCOL = grp('tcol', (0, -0.3, 0.0), parent=TH); obj('tred', g_box(0.03, 1.0, 0.03), mat_emit('#ff3b2f', 1.5), (0, 0.5, 0), parent=THCOL, ink=0, shadow=False)
for k in range(6): obj('tick', g_box(0.05, 0.008, 0.01), mat_toon('#2b1f1c'), (0.04, -0.2 + k * 0.08, 0.03), parent=TH, ink=0)
FANC = grp('cfan', (0.55, CBR + 0.55, -0.6), parent=CB)
obj('fring', g_torus(0.13, 0.015, 20, 6), mat_toon('#5a5f6a'), parent=FANC, ink=0.002)
FANB = grp('fblades', (0, 0, 0.01), parent=FANC)
for k in range(3): obj('fb', g_box(0.05, 0.11, 0.01), mat_toon('#c9ccd2'), (math.cos(k * 2.09) * 0.06, math.sin(k * 2.09) * 0.06, 0), (0, 0, k * 2.09 + P2), FANB, ink=0)
CABIN_HEAT = {'f0': 10 ** 9, 'f1': 10 ** 9 + 1}   # frames over which the thermometer climbs (set by the story)
if os.environ.get('LAIKA_HEAT'): CABIN_HEAT['f0'], CABIN_HEAT['f1'] = map(int, os.environ['LAIKA_HEAT'].split(','))
def anim_cabin(f):
    t = f / 30.0
    heat = FXS.get('heat', clamp((f - CABIN_HEAT['f0']) / max(1, CABIN_HEAT['f1'] - CABIN_HEAT['f0'])))
    THCOL.scale = (1, 0.25 + 0.3 * heat + 0.02 * math.sin(t * 9), 1)
    on = (math.sin(t * (6 + 10 * heat)) > 0)
    WARN.hide_render = not on; WARNL.data.energy = 40 if on else 0
    FANB.rotation_euler = (0, 0, t * (14 * (1 - heat) + 2 * heat * (1 + math.sin(t * 5))))
ANIM['cabin'] = anim_cabin

# ================================================================== WORLD SPACE CONGRESS, HOUSTON 2002 ==================================================================
SET_X['hall'] = 840; HA = grp('set_hall', (840, 0, 0)); SETS['hall'] = HA
SET_LOOK['hall'] = ('#3a4070', 0.9, 0.0, (1.0, 1.0, 1.0))
LW_, LD_, LH_ = 18.0, 20.0, 7.5
obj('floor', g_plane(LW_, LD_), mat_tex('carpet', rep=(6, 7), rough=0.95), (0, 0, 0), (-P2, 0, 0), HA, ink=0)
ACW = mat_toon('#5a3a2a', 0.7); ACW2 = mat_toon('#6b4a34', 0.7)
for nm, w_, loc, ry in (('wb', LW_, (0, 0, -LD_ / 2), 0.0), ('wl', LD_, (-LW_ / 2, 0, 0), P2), ('wr', LD_, (LW_ / 2, 0, 0), -P2), ('wf', LW_, (0, 0, LD_ / 2), math.pi)):
    wg = grp(nm, loc, (0, ry, 0), HA)
    obj('wall', g_plane(w_, LH_), mat_toon('#3a3048', 0.8), (0, LH_ / 2, 0), parent=wg, ink=0)
    for i in range(int(w_ / 1.6)): obj('acoustic', g_rbox(1.3, 3.0, 0.1, 0.04, 2), ACW if i % 2 else ACW2, (-w_ / 2 + 0.8 + i * 1.6, 3.2, 0.06), parent=wg, ink=0.004)
    obj('wsconce', g_box(w_, 0.12, 0.12), GOLD, (0, 5.0, 0.07), parent=wg, ink=0.002)
obj('ceiling', g_plane(LW_, LD_), mat_toon('#22202c'), (0, LH_, 0), (P2, 0, 0), HA, ink=0)
# stage, curtains, screen, banner, lectern, panel table, flags
obj('stage', g_box(14, 0.9, 5.0), mat_toon('#2b2a33'), (0, 0.45, -7.4), parent=HA, ink=0.012)
obj('stagelip', g_box(14.1, 0.12, 0.2), GOLD, (0, 0.92, -4.92), parent=HA, ink=0.003)
for k in range(3): obj('step', g_box(2.0, 0.3, 0.35), mat_toon('#2b2a33'), (5.5, 0.15 + k * 0.3, -4.6 + 0.35 * (2 - k) - 0.35), parent=HA, ink=0.004)
for s_ in (-1, 1):
    cg = grp('curtain', (s_ * 6.2, 0.9, -9.6), parent=HA)
    for k in range(9): obj('fold', g_cyl(0.18, 0.2, 6.2, 10), mat_toon('#1f3a8a', 0.85), (s_ * k * 0.17, 3.1, 0.06 * (k % 2)), parent=cg, ink=0.004, smooth=True)
obj('valance', g_box(14.2, 0.9, 0.4), mat_toon('#1f3a8a', 0.85), (0, LH_ - 0.5, -9.5), parent=HA, ink=0.006)
SCREEN = obj('screen', g_plane(7.2, 4.05), mat_tex('chart', unlit=True), (0, 3.9, -9.75), parent=HA, ink=0.006)
obj('screenframe', g_box(7.5, 4.3, 0.06), mat_toon('#1c1a1e'), (0, 3.9, -9.8), parent=HA, ink=0.004)
obj('banner', g_plane(10, 1.46), mat_tex('banner_wsc', unlit=True), (0, LH_ - 0.5, -9.28), parent=HA, ink=0.004)
LECT = grp('lectern', (-4.2, 0.9, -6.0), (0, 0.35, 0), HA)
obj('lbody', lathe([(0.0, 0.0), (0.45, 0.0), (0.4, 1.05), (0.0, 1.05)], 4), mat_toon('#6b4a34', 0.5), (0, 0, 0), (0, math.pi / 4, 0), LECT, ink=0.008)
obj('ltop', g_box(0.8, 0.06, 0.55), mat_toon('#5a3a2a'), (0, 1.1, 0), (0.25, 0, 0), LECT, ink=0.004)
obj('lseal', g_cyl(0.18, 0.18, 0.02, 20), GOLD, (0, 0.6, 0.38), (P2 - 0.05, 0, 0), LECT, ink=0.002)
obj('laptop', g_box(0.36, 0.02, 0.25), mat_toon('#9aa2ac', 0.3), (0, 1.16, 0.02), (0.25, 0, 0), LECT, ink=0.002)
obj('lscreen', g_box(0.36, 0.24, 0.015), mat_toon('#2b2a33'), (0, 1.29, -0.12), (-0.2, 0, 0), LECT, ink=0.002)
obj('lglow', g_plane(0.32, 0.2), mat_emit('#9fc8ff', 1.5), (0, 1.29, -0.11), (-0.2, 0, 0), LECT, ink=0, shadow=False)
obj('mic', g_tube([(0.1, 1.12, 0.1), (0.15, 1.3, 0.15), (0.12, 1.45, 0.25)], 0.012, 6), mat_toon('#1c1a1e'), parent=LECT, ink=0)
obj('micb', g_sphere(0.035, 8, 6), mat_toon('#2b2a33'), (0.12, 1.47, 0.27), parent=LECT, ink=0)
PT = grp('paneltable', (2.4, 0.9, -7.2), parent=HA)
obj('ptop', g_box(4.0, 0.06, 0.9), mat_toon('#f4f6fa'), (0, 0.75, 0), parent=PT, ink=0.004)
obj('pskirt', g_box(4.0, 0.7, 0.04), mat_toon('#1f3a6b'), (0, 0.4, 0.44), parent=PT, ink=0.004)
for k in range(4):
    obj('jug' if k == 1 else 'glass', g_cyl(0.05, 0.04, 0.14, 12) if k != 1 else lathe([(0.0, 0.0), (0.09, 0.0), (0.1, 0.18), (0.06, 0.26), (0.0, 0.26)], 14), mat_toon('#cfe8ff', 0.05, 0.9), (-1.4 + k * 0.9, 0.85, 0.1), parent=PT, ink=0.002)
    obj('nameplate', g_box(0.4, 0.12, 0.02), mat_toon('#f4efe2'), (-1.4 + k * 0.9, 0.84, 0.35), (-0.3, 0, 0), PT, ink=0.002)
    obj('pchair', g_rbox(0.55, 1.0, 0.1, 0.05, 2), mat_toon('#2b2a33'), (-1.4 + k * 0.9, 0.5, -0.6), parent=PT, ink=0.004)
FLAGC = [['#b22234', '#f4f6fa', '#3c3b6e'], ['#f4f6fa', '#1f5fb0', '#d0302a'], ['#d0302a', '#f4f6fa', '#d0302a'], ['#1f3a8a', '#f2c94a', '#1f3a8a'], ['#3f8a45', '#f4f6fa', '#d0302a']]
for i, cols in enumerate(FLAGC):
    fg = grp('flag', (-6.6 + i * 0.6, 0.9, -8.6), parent=HA)
    obj('fpole', g_cyl(0.02, 0.02, 2.6, 8), GOLD, (0, 1.3, 0), parent=fg, ink=0.002)
    for k, c in enumerate(cols): obj('fband', g_box(0.03, 0.3, 0.75), mat_toon(c), (0, 2.35 - k * 0.3, 0.38), (0, 0, 0.08), fg, ink=0.002)
for s_ in (-1, 1):
    pl = grp('plant', (s_ * 6.8, 0.9, -5.4), parent=HA)
    obj('pot', g_cyl(0.25, 0.2, 0.5, 14), mat_toon('#e0d8c8'), (0, 0.25, 0), parent=pl, ink=0.004)
    for k in range(7): obj('frond', g_sphere(0.3, 10, 8), mat_toon(['#3f8a45', '#2f6f3a'][k % 2]), (math.cos(k) * 0.25, 0.8 + (k % 3) * 0.25, math.sin(k) * 0.25), parent=pl, ink=0.004, smooth=True).scale = (1.0, 0.5, 1.0)
# audience seating rows (cards sit in them), aisle, projector + beam, exit signs, stage rig lights
SEATM = mat_toon('#8a1f2a', 0.8)
for r_ in range(7):
    for c_ in range(16):
        x = -7.5 + c_ * 1.0 + (0.8 if c_ >= 8 else 0)
        if x > 7.6: continue
        z = -2.6 + r_ * 1.4; seat = grp('seat', (x, 0.15 * r_, z), parent=HA)
        obj('sb', g_rbox(0.7, 0.5, 0.12, 0.05, 2), SEATM, (0, 0.85, 0.3), parent=seat, ink=0.003, share='seatback')
        obj('ss', g_rbox(0.7, 0.12, 0.5, 0.05, 2), SEATM, (0, 0.45, 0.05), parent=seat, ink=0.003, share='seatseat')
    obj('riser', g_box(LW_, 0.15 * r_ + 0.01, 1.4), mat_tex('carpet', rep=(6, 1)), (0, (0.15 * r_) / 2, -2.6 + r_ * 1.4), parent=HA, ink=0.003)
PROJ = grp('projector', (0.4, 0.15 * 4 + 0.9, 3.0), parent=HA)
obj('pbody', g_rbox(0.5, 0.18, 0.4, 0.04, 2), mat_toon('#2b2a33'), (0, 0, 0), parent=PROJ, ink=0.003)
obj('plens', g_cyl(0.07, 0.07, 0.08, 12), mat_toon('#1c1a1e', 0.1, 0.9), (0, 0, -0.24), (P2, 0, 0), PROJ, ink=0.002)
obj('pstand', g_cyl(0.03, 0.05, 1.5, 8), mat_toon('#2b2a33'), (0, -0.8, 0), parent=PROJ, ink=0.002)
BEAMM = mat_fade('#cfe4ff', emit=True); set_alpha(BEAMM, 0.06)
bv = Vector((0, 3.9, -9.7)) - Vector((0.4, 0.15 * 4 + 0.9, 3.0)); bl_ = bv.length
BEAM = obj('beam', g_cone(1.9, bl_, 24, open_end=True), BEAMM, (0.4 + bv.x / 2, 0.15 * 4 + 0.9 + bv.y / 2, 3.0 + bv.z / 2), (0, 0, 0), HA, ink=0, shadow=False)
BEAM.rotation_mode = 'QUATERNION'; BEAM.rotation_quaternion = (-bv).to_track_quat('Y', 'Z')
for (x, z, ry) in ((-LW_ / 2 + 0.05, 6.0, P2), (LW_ / 2 - 0.05, 6.0, -P2)): obj('exit', g_plane(0.6, 0.3), mat_emit('#ffffff', 1.0) if False else mat_tex('sign_exit', unlit=True), (x, 2.6, z), (0, ry, 0), HA, ink=0.003)
obj('truss', beams([((-7, 6.6, -4.4), (7, 6.6, -4.4)), ((-7, 6.2, -4.4), (7, 6.2, -4.4))] + [((-7 + i, 6.2, -4.4), (-6 + i, 6.6, -4.4)) for i in range(14)], 0.04), mat_toon('#2b2a33'), parent=HA, ink=0.002)
for k in range(5):
    sp = grp('spotcan', (-5 + k * 2.5, 6.0, -4.4), parent=HA)
    obj('can', g_cyl(0.16, 0.2, 0.4, 12), mat_toon('#1c1a1e'), (0, 0, 0), (0.8, 0, 0), sp, ink=0.003)
    obj('lensg', g_cyl(0.15, 0.15, 0.01, 12), mat_emit('#fff4d6', 4), (0, -0.16, -0.18), (0.8, 0, 0), sp, ink=0, shadow=False)
STAGESPOT = []
for (x, e) in ((-4.2, 3500), (2.4, 2200), (0, 1500)):
    L_ = bpy.data.lights.new('sspot', 'SPOT'); L_.energy = e; L_.spot_size = math.radians(35); L_.spot_blend = 0.5; L_.color = (1.0, 0.95, 0.85); L_.shadow_soft_size = 0.3
    lo = bpy.data.objects.new('sspot', L_); S.collection.objects.link(lo); lo.parent = HA; lo.location = (x, 6.0, -2.5)
    tgt = Vector((x, 1.6 - 6.0, -6.6 + 2.5)); lo.rotation_mode = 'QUATERNION'; lo.rotation_quaternion = tgt.to_track_quat('-Z', 'Y'); STAGESPOT.append(lo)
lamp(HA, 0, 6.5, 4.0, energy=1100, col=(0.8, 0.85, 1.0), r=3.0)
lamp(HA, 0, 5.5, -3.0, energy=700, col=(1.0, 0.92, 0.8), r=3.0)
FLASHES = [lamp(HA, -5 + k * 4, 2.2, 1.5 + k, energy=0, col=(1, 1, 1), r=0.1) for k in range(3)]
def anim_hall(f):
    t = f / 30.0
    for i, a in enumerate(AMB):                       # dust motes drifting in the projector beam
        o, k = a['o'], a['k']; u = ((t * 0.05 + k / 6.0) % 1.0)
        p_ = Vector((0.4, 1.5, 3.0)) + bv * u + Vector((0.3 * math.sin(k * 3 + t), 0.3 * math.cos(k * 2 + t * 0.7), 0.2 * math.sin(k + t)))
        o.location = (p_.x, p_.y, p_.z); o.scale = (0.012,) * 3; o.hide_render = False
    for k, L_ in enumerate(FLASHES): L_.data.energy = 2500 if (f + k * 37) % 71 < 2 else 0
    set_alpha(BEAMM, 0.06 * FXS.get('beam', 1.0)); BEAM.hide_render = FXS.get('beam', 1.0) <= 0.01
ANIM['hall'] = anim_hall

# ================================================================== JULY PARKING LOT (the analogy) ==================================================================
SET_X['lot'] = 960; LO = grp('set_lot', (960, 0, 0)); SETS['lot'] = LO
SET_LOOK['lot'] = ('#9fd0ff', 1.0, 3.6, (1.0, 0.92, 0.7))
obj('ground', g_plane(80, 60), mat_tex('asphalt', rep=(8, 6), rough=0.9), (0, 0, 0), (-P2, 0, 0), LO, ink=0)
SKYL = mat_sky('skyday') if False else mat_toon('#9fd0ff')
obj('kerb', g_box(40, 0.25, 0.4), mat_toon('#d8d2c4'), (0, 0.12, -9.0), parent=LO, ink=0.006)
obj('grass', g_box(40, 0.1, 3.0), mat_toon('#6aae4a', 0.9), (0, 0.05, -10.7), parent=LO, ink=0.004)
SHOP = grp('shop', (0, 0, -16), parent=LO)
obj('sbody', g_box(26, 6.5, 6), mat_toon('#f1e6c8', 0.8), (0, 3.25, 0), parent=SHOP, ink=0.012)
obj('sfascia', g_box(26.3, 1.2, 0.4), mat_toon('#c63a2f'), (0, 5.9, 3.1), parent=SHOP, ink=0.008)
obj('ssign', g_plane(12, 1.0), mat_tex('sign_shop', unlit=True), (0, 5.9, 3.31), parent=SHOP, ink=0)
for k in range(6): obj('swin', g_plane(3.2, 2.6), mat_toon('#7fb4d9', 0.1, 0.8), (-10 + k * 4, 1.9, 3.01), parent=SHOP, ink=0.004)
for k in range(5): obj('swmull', g_box(0.12, 2.7, 0.08), mat_toon('#2b2a2e'), (-8 + k * 4, 1.9, 3.05), parent=SHOP, ink=0.002)
obj('sdoor', g_box(2.2, 2.6, 0.06), mat_toon('#aed4ef', 0.1, 0.8), (6.0, 1.3, 3.04), parent=SHOP, ink=0.004)
for k in range(4): obj('sac', g_box(1.2, 0.7, 0.8), mat_toon('#c9ccd2'), (-10 + k * 6, 6.9, 1.0), parent=SHOP, ink=0.006)
TSIGN = grp('thermosign', (-9.5, 0, -10.0), parent=LO)
obj('tpole', g_cyl(0.12, 0.12, 6, 10), mat_toon('#9aa2ac'), (0, 3, 0), parent=TSIGN, ink=0.004)
obj('tbox', g_box(1.8, 3.1, 0.3), mat_toon('#3c3f46'), (0, 6.5, 0), parent=TSIGN, ink=0.008)
obj('tface', g_plane(1.6, 2.8), mat_tex('sign_temp', unlit=True), (0, 6.5, 0.16), parent=TSIGN, ink=0)
sign('sign_free', 2.2, 0.9, (8.5, 2.2, -8.6), -0.2, LO)
CARG = grp('carg', (0.0, 0, -2.5), parent=LO)
CAR2, WHEELS2 = make_car(CARG, body='#e8823a', roof='#f6efe0', loc=(0, 0, 0), ry=0.0)
CARFL = []
for s_ in (-1, 1):
    nz = grp('booster', (s_ * 0.6, 0.55, -2.4), parent=CARG)
    obj('nozzle', lathe([(0.18, 0.0), (0.28, -0.35), (0.3, -0.4)], 16), mat_toon('#3c3f46', 0.3), (0, 0, 0), (P2, 0, 0), nz, ink=0.003)
    fl = obj('cflame', g_cone(0.3, 1.8, 14), mat_emit('#ffb14a', 9.0), (0, 0, -1.3), (-P2, 0, 0), nz, ink=0, shadow=False); fl.hide_render = True; CARFL.append(fl)
    nz.hide_render = True; CARFL.append(nz)
for k in range(5):
    cg_ = grp('cloud', (-30 + k * 15, 18 + (k % 2) * 4, -45), parent=LO)
    for j in range(4): obj('puff', g_sphere(2.6 - j * 0.4, 14, 10), mat_toon('#ffffff', 0.9), (j * 2.2 - 3.3, 0.5 * (j % 2), 0), parent=cg_, ink=0.012, smooth=True)
for k, (x, z, c) in enumerate(((-6, -3.5, '#2f6fb0'), (6, -2.0, '#3f8a45'), (12, -4.0, '#c9ccd2'))):
    cg_ = grp('ocar', (x, 0, z), parent=LO); make_car(cg_, body=c, roof='#f6efe0', loc=(0, 0, 0), ry=0.0)
ICT = grp('icetruck', (-12.5, 0, 2.5), (0, 0.5, 0), LO)
obj('ibody', g_rbox(5.5, 2.6, 2.3, 0.2, 3), mat_toon('#f6efe0', 0.5), (0, 1.75, 0), parent=ICT, ink=0.012)
obj('ibelt', g_box(5.55, 0.4, 2.32), mat_toon('#f2a6c4'), (0, 1.3, 0), parent=ICT, ink=0)
obj('iwin', g_box(1.8, 1.0, 0.04), mat_toon('#2b2a33'), (0.5, 2.1, 1.17), parent=ICT, ink=0.003)
obj('isign', g_plane(2.8, 0.82), mat_tex('sign_icecream', unlit=True), (0.5, 3.35, 0.3), (-0.3, 0, 0), ICT, ink=0)
obj('icone', g_cone(0.4, 1.0, 14), mat_toon('#d9a35a'), (-1.8, 3.4, 0), (math.pi, 0, 0), ICT, ink=0.006)
obj('iscoop', g_sphere(0.45, 14, 10), mat_toon('#f2a6c4'), (-1.8, 4.05, 0), parent=ICT, ink=0.006, smooth=True)
for x_ in (-1.7, 1.7):
    for s_ in (-1, 1): tire(ICT, (x_, 0.42, s_ * 1.05), R_=0.42)
SPR = grp('sprinkler', (5.5, 0.1, -10.5), parent=LO)
obj('shead', g_cyl(0.06, 0.08, 0.25, 10), mat_toon('#3f8a45'), (0, 0.12, 0), parent=SPR, ink=0.002)
DROPS = [obj('drop', g_sphere(0.05, 8, 6), mat_toon('#9fd8ff', 0.05, 0.8), parent=SPR, ink=0.002, smooth=True, share='drop') for _ in range(24)]
for k in range(4):
    tr = grp('ltree', (-15 + k * 10, 0.1, -11.2), parent=LO)
    obj('trunk', g_cyl(0.15, 0.2, 2.4, 8), mat_toon('#6b4a2a'), (0, 1.2, 0), parent=tr, ink=0.004)
    for j in range(3): obj('crown', g_sphere(1.2 - j * 0.2, 14, 10), mat_toon(['#4f9a45', '#5aae4f', '#3f8a3a'][j]), (0.3 * (j - 1), 2.8 + j * 0.6, 0.2 * j), parent=tr, ink=0.008, smooth=True)
for k in range(3):
    cart = grp('cart', (3.5 + k * 0.7, 0, -6.5), (0, 0.15 * k, 0), LO)
    obj('basket', lattice(0.6, 0.9, 0.5, 0.25, 0.012), mat_toon('#c9ccd2'), (0, 0.4, 0), parent=cart, ink=0)
    obj('handle', g_cyl(0.02, 0.02, 0.6, 6), mat_toon('#c63a2f'), (0, 1.05, 0.45), (0, 0, P2), cart, ink=0)
for k in range(3): obj('cone', g_cone(0.22, 0.6, 12), mat_toon('#f08a2a'), (-3 + k * 1.2, 0.3, 4.0), parent=LO, ink=0.004); obj('cband', g_cyl(0.13, 0.15, 0.1, 12), mat_toon('#f4f1e6'), (-3 + k * 1.2, 0.35, 4.0), parent=LO, ink=0)
SHIM = []
for k in range(4):
    m_ = mat_fade('#ffffff'); set_alpha(m_, 0.05)
    SHIM.append(obj('shimmer', g_plane(30, 0.6), m_, (0, 0.3 + k * 0.15, -6 + k * 1.5), (0, 0, 0), LO, ink=0, shadow=False))
CAR_LAUNCH = {'f0': 10 ** 9}
if os.environ.get('LAIKA_CARLAUNCH'): CAR_LAUNCH['f0'] = int(os.environ['LAIKA_CARLAUNCH'])
def anim_lot(f):
    t = f / 30.0
    sun.rotation_euler = (math.radians(20), 0, math.radians(30))
    for k, sh in enumerate(SHIM): sh.location = (0.4 * math.sin(t * 3 + k), 0.3 + k * 0.15 + 0.03 * math.sin(t * 5 + k), -6 + k * 1.5)
    for k, d in enumerate(DROPS):
        a = t * 2.0 + k * 0.26; u = (t * 1.2 + k / 24.0) % 1.0
        d.location = (math.cos(a) * 3.0 * u, 0.25 + 3.0 * u - 3.4 * u * u, math.sin(a) * 3.0 * u)
    lt = FXS.get('carlaunch', max(0.0, f - CAR_LAUNCH['f0']) / 30.0)
    for o_ in CARFL: o_.hide_render = lt <= 0
    CARG.location = (0.0, 0.5 * 12.0 * lt * lt, -2.5 - 3.0 * lt * lt)
    CARG.rotation_euler = (min(0.6, lt * 0.8), 0, 0)
ANIM['lot'] = anim_lot


# ================================================================== DETAIL PASS (RULEBOOK 49: props in every corner, ground clutter, life) ==================================================================
DRNG = random.Random(4957)
SNOWL = mat_toon('#dde7f4', 0.9)
def lump(parent, x, y, z, sx, sy, sz, mat, ry=0.0):
    mat = SNOWL if mat is SNOWC else mat
    o_ = obj('lump', g_sphere(1, 12, 8), mat, (x, y, z), (0, ry, 0), parent, ink=0.004, smooth=True); o_.scale = (sx, sy, sz); return o_
# ---- street: snow piles along the curb and walls, everyday clutter, layered wall posters, a crow and a cat
for k in range(26):
    x_ = -16 + k * 1.3 + DRNG.uniform(-0.3, 0.3)
    if 1.5 < x_ < 7.8 or -5.0 < x_ < -2.4: continue                              # keep the kiosk crowd and Laika's spot clear
    lump(ST, x_, 0.16, -4.2 + DRNG.uniform(-0.12, 0.12), 0.35 + DRNG.random() * 0.4, 0.12 + DRNG.random() * 0.14, 0.22 + DRNG.random() * 0.12, SNOWC, DRNG.random() * 3)
for k in range(18):
    x_ = -16 + k * 1.9 + DRNG.uniform(-0.4, 0.4)
    lump(ST, x_, 0.16, -7.05, 0.5 + DRNG.random() * 0.5, 0.18 + DRNG.random() * 0.22, 0.25, SNOWC, DRNG.random() * 0.4)
WOODM = mat_toon('#8a5a34', 0.8); DARKM = mat_toon('#2b2a2e', 0.5); RED_ = mat_toon('#c63a2f', 0.7)
sp_ = grp('shovel', (-1.6, 0.16, -6.75), (0.25, 0.4, 0.12), ST)                      # shovel stuck in a snow pile
lump(ST, -1.6, 0.16, -6.75, 0.55, 0.35, 0.4, SNOWC)
obj('shaft', g_cyl(0.025, 0.025, 1.3, 8), WOODM, (0, 0.75, 0), parent=sp_, ink=0.003)
obj('blade', g_box(0.32, 0.4, 0.03), mat_toon('#6d7a86', 0.35, 0.6), (0, 0.1, 0), parent=sp_, ink=0.004)
mc_ = grp('milkcrate', (-6.3, 0.16, -6.7), (0, 0.3, 0), ST)                           # milk crate with bottles
obj('crate', g_box(0.6, 0.3, 0.4), mat_toon('#3f6f8f'), (0, 0.15, 0), parent=mc_, ink=0.006)
for i in range(3):
    for j in range(2):
        obj('bottle', g_cyl(0.045, 0.06, 0.28, 10), mat_toon('#f6f3ee', 0.2, 0.5), (-0.18 + i * 0.18, 0.4, -0.1 + j * 0.2), parent=mc_, ink=0.002, smooth=True)
        obj('foil', g_cyl(0.047, 0.047, 0.03, 10), mat_toon('#d9a83a', 0.2, 0.8), (-0.18 + i * 0.18, 0.555, -0.1 + j * 0.2), parent=mc_, ink=0)
sl_ = grp('sled', (-8.1, 0.16, -6.95), (-1.1, 0, 0), ST)                              # kid's sled leaning on the wall
for s2_ in (-1, 1): obj('runner', g_torus(0.5, 0.02, 16, 5, arc=math.pi * 0.6), mat_toon('#5a5f6a', 0.3, 0.6), (s2_ * 0.2, 0.1, 0), (0, P2, 0), sl_, ink=0.002)
for i in range(5): obj('slat', g_box(0.5, 0.025, 0.08), RED_, (0, 0.28, -0.3 + i * 0.15), parent=sl_, ink=0.002)
br_ = grp('broom', (1.0, 0.16, -7.0), (0, 0, 0.25), ST)                               # birch-twig broom
obj('stick', g_cyl(0.02, 0.02, 1.3, 6), WOODM, (0, 0.85, 0), parent=br_, ink=0.002)
obj('twigs', g_cone(0.16, 0.5, 10), mat_toon('#b08850', 0.9), (0, 0.22, 0), (math.pi, 0, 0), br_, ink=0.004)
for (x_, z_, r_) in ((-0.9, -4.9, 0.45), (9.6, -5.3, 0.6), (-11.5, -5.0, 0.5)):        # frozen puddles
    obj('ice', g_circle(r_, 24), mat_toon('#bcd6ee', 0.05, 0.9), (x_, 0.17, z_), (-P2, 0, DRNG.random()), ST, ink=0.002).scale = (1.0, 0.6, 1.0)
obj('mitten', g_rbox(0.14, 0.04, 0.2, 0.02, 2), RED_, (0.3, 0.18, -5.0), (0, 0.6, 0), ST, ink=0.002)       # a lost red mitten
for k in range(7):                                                                      # dropped newspapers around the kiosk
    nm_ = ('paper_great', 'paper_calm', 'paper_eating')[k % 3]
    obj('dpaper', g_plane(0.32, 0.42), mat_tex(nm_, unlit=True), (2.0 + k * 0.85 + DRNG.uniform(-0.2, 0.2), 0.175, -4.7 - DRNG.random() * 1.8), (-P2, 0, DRNG.uniform(-1, 1)), ST, ink=0.002)
pm_ = grp('pump', (10.6, 0.16, -4.45), parent=ST)                                     # cast-iron street water pump
obj('body', g_cyl(0.14, 0.18, 1.0, 12), mat_toon('#3c5a48', 0.5), (0, 0.5, 0), parent=pm_, ink=0.006)
obj('cap', g_sphere(0.17, 12, 8), mat_toon('#3c5a48', 0.5), (0, 1.02, 0), parent=pm_, ink=0.004, smooth=True)
obj('spout', g_cyl(0.04, 0.04, 0.3, 8), mat_toon('#3c5a48', 0.5), (0, 0.7, 0.18), (P2, 0, 0), pm_, ink=0.003)
obj('icicle', g_cone(0.03, 0.25, 6), mat_toon('#cfe3f6', 0.05, 0.8), (0, 0.55, 0.32), (math.pi, 0, 0), pm_, ink=0)
fw_ = grp('firewood', (11.4, 0.16, -6.85), parent=ST)                                 # firewood stack under snow
for i in range(4):
    for j in range(6 - i): obj('log', g_cyl(0.09, 0.09, 0.7, 8), mat_toon('#9a6a40', 0.9), (-0.45 + j * 0.19 + i * 0.09, 0.09 + i * 0.16, 0), (P2, 0, 0), fw_, ink=0.003)
lump(fw_, 0.05, 0.75, 0, 0.6, 0.12, 0.4, SNOWC)
bb_ = barrel(ST, -10.0, -6.75, '#5d7a4a', y=0.16); lump(bb_, 0, 0.88, 0, 0.3, 0.07, 0.3, SNOWC)
for k in range(3): obj('tray', g_box(0.7, 0.1, 0.45), mat_toon('#c98a3e'), (0.2, 0.21 + k * 0.11, -6.85), (0, 0.1 * k, 0), ST, ink=0.003)   # bread trays at the bakery door
for k, (x_, y_, nm_) in enumerate(((-9.2, 1.7, 'poster_strays'), (-8.5, 1.95, 'sign_news'), (8.9, 1.6, 'paper_calm'), (9.5, 1.85, 'poster_strays'), (-7.6, 1.5, 'paper_eating'))):   # posters layered on posters
    obj('poster', g_plane(0.8 if 'paper' not in nm_ else 0.5, 1.0 if 'paper' not in nm_ else 0.65), mat_tex(nm_, unlit=True), (x_, y_, -7.17 + k * 0.004), (0, 0, DRNG.uniform(-0.08, 0.08)), ST, ink=0.003)
for k in range(9):                                                                      # icicles along the bakery canopy and shop sills
    obj('icicle', g_cone(0.035 + DRNG.random() * 0.03, 0.2 + DRNG.random() * 0.35, 6), mat_toon('#cfe3f6', 0.05, 0.8), (-1.2 + k * 0.42, 2.25 - DRNG.random() * 0.1, -6.45), (math.pi, 0, 0), ST, ink=0)
CROW = grp('crow', (-11.3, 4.36, -4.3), (0, 0.6, 0), ST)                              # a crow on the street lamp, bobbing
obj('body', g_sphere(0.14, 12, 8), DARKM, (0, 0.12, 0), parent=CROW, ink=0.004, smooth=True).scale = (1.5, 0.9, 0.9)
CROWH = grp('crowhead', (0.17, 0.25, 0), parent=CROW)
obj('head', g_sphere(0.08, 10, 8), DARKM, parent=CROWH, ink=0.003, smooth=True)
obj('beak', g_cone(0.03, 0.1, 6), mat_toon('#3a3530'), (0.1, 0, 0), (0, 0, -P2), CROWH, ink=0)
obj('tail', g_box(0.18, 0.03, 0.1), DARKM, (-0.22, 0.1, 0), (0, 0, 0.3), CROW, ink=0.002)
CAT = grp('cat', (-10.0, 1.06, -6.75), (0, 0.7, 0), ST)                               # a ginger cat on the barrel, tail swishing
CATM = mat_toon('#d98a3a', 0.8)
obj('body', g_sphere(0.16, 12, 8), CATM, (0, 0.14, 0), parent=CAT, ink=0.005, smooth=True).scale = (1.0, 1.1, 0.8)
obj('head', g_sphere(0.11, 12, 8), CATM, (0.06, 0.36, 0), parent=CAT, ink=0.004, smooth=True)
for s2_ in (-1, 1): obj('ear', g_cone(0.04, 0.08, 4), CATM, (0.06, 0.47, s2_ * 0.06), parent=CAT, ink=0.002)
for s2_ in (-1, 1): obj('eye', g_sphere(0.018, 6, 6), mat_toon('#2b1f1c'), (0.16, 0.38, s2_ * 0.04), parent=CAT, ink=0)
CATT = grp('cattail', (-0.13, 0.05, 0), parent=CAT)
obj('tail', g_tube([(0, 0, 0), (-0.1, 0.05, 0.05), (-0.16, 0.18, 0.08), (-0.12, 0.3, 0.06)], 0.025, 6), CATM, parent=CATT, ink=0.003)
_anim_street_d = ANIM['street']
def _street_detail(f):
    t = f / 30.0
    CROWH.rotation_euler = (0, 0, 0.35 * max(0.0, math.sin(t * 2.7)) ** 3 - 0.1); CROW.rotation_euler = (0, 0.6 + 0.4 * math.sin(t * 0.5), 0)
    CATT.rotation_euler = (0.5 * math.sin(t * 1.9), 0, 0.2 * math.sin(t * 1.3))
ANIM['street'] = lambda f: (_anim_street_d(f), _street_detail(f))
_anim_night_d = ANIM['street_night']
ANIM['street_night'] = lambda f: (_anim_night_d(f), _street_detail(f))

# ---- capsule cabin: ribs, rivets, cable looms, TV camera, air regenerator, labelled hardware
for z_ in (-0.45, 0.0, 0.45): obj('rib', g_torus(CBR - 0.02, 0.018, 40, 6), mat_toon('#8a9099', 0.3, 0.6), (0, CBR, z_), parent=CB, ink=0.002)
for i in range(28):
    a_ = i / 28 * 2 * math.pi; obj('rivet', g_sphere(0.012, 6, 4), mat_toon('#c9ccd2', 0.3, 0.7), (math.cos(a_) * (CBR + 0.06), CBR + math.sin(a_) * (CBR + 0.06), 0.82), parent=CB, ink=0)
for (a0_, col_) in ((2.5, '#2a3d6b'), (2.65, '#c63a2f'), (0.55, '#e8b83a')):            # cable looms running along the hull
    pts_ = [(math.cos(a0_ + 0.04 * math.sin(k)) * (CBR - 0.04), CBR + math.sin(a0_ + 0.04 * math.sin(k)) * (CBR - 0.04), -0.78 + k * 0.2) for k in range(9)]
    obj('cable', g_tube(pts_, 0.014, 6), mat_toon(col_, 0.6), parent=CB, ink=0.002)
    for k in range(1, 8, 2): obj('clip', g_box(0.04, 0.03, 0.03), mat_toon('#5a5f6a'), pts_[k], parent=CB, ink=0)
TVC = grp('tvcam', (0.5, CBR + 0.55, -0.15), (0.6, 0.9, 0), CB)                        # the TV camera that watched her
obj('box', g_rbox(0.14, 0.12, 0.2, 0.01, 2), mat_toon('#3a3f4a', 0.4, 0.5), parent=TVC, ink=0.003)
obj('lens', g_cyl(0.04, 0.045, 0.08, 14), mat_toon('#1c2040', 0.1, 0.9), (0, 0, 0.13), (P2, 0, 0), TVC, ink=0.002)
TVREC = obj('rec', g_sphere(0.012, 6, 4), mat_emit('#ff3b2f', 2.0), (0.05, 0.05, 0.1), parent=TVC, ink=0, shadow=False)
AIR = grp('aircan', (-0.62, 0.3, 0.1), parent=CB)                                      # air regenerator canister + O2 label
obj('can', g_cyl(0.09, 0.09, 0.42, 16), mat_toon('#7fa36b', 0.4, 0.4), (0, 0.21, 0), parent=AIR, ink=0.004, smooth=True)
obj('band', g_cyl(0.092, 0.092, 0.08, 16), mat_toon('#f4efe2'), (0, 0.3, 0), parent=AIR, ink=0)
obj('valve', g_cyl(0.03, 0.03, 0.06, 8), mat_toon('#c9ccd2', 0.3, 0.7), (0, 0.45, 0), parent=AIR, ink=0.002)
obj('hose', g_tube([(0, 0.46, 0), (0.08, 0.5, 0.05), (0.18, 0.12, 0.1), (0.4, 0.0, 0.05)], 0.012, 6), mat_toon('#2b2a2e'), parent=AIR, ink=0.002)
for k in range(4): obj('strap', g_box(0.04, 0.005, 0.9), mat_toon('#6b4a2a', 0.8), (-0.3 + k * 0.2, 0.37, -0.1), parent=CB, ink=0.001)   # harness tie-down straps on the bed
_anim_cabin_d = ANIM['cabin']
def _cabin_detail(f): _anim_cabin_d(f); TVREC.hide_render = (f // 15) % 2 == 1
ANIM['cabin'] = _cabin_detail

# ---- July parking lot: lamp posts, trash can with flies, newspaper box, parking meters, melting ice cream, puddle, pigeons, bags
for x_ in (-8.0, 9.0):
    lp_ = grp('lotlamp', (x_, 0, -8.4), parent=LO)
    obj('pole', g_cyl(0.07, 0.09, 6.0, 10), mat_toon('#5a5f6a', 0.4, 0.5), (0, 3.0, 0), parent=lp_, ink=0.004)
    obj('arm', g_box(1.2, 0.08, 0.08), mat_toon('#5a5f6a', 0.4, 0.5), (0.55, 5.9, 0), parent=lp_, ink=0.003)
    obj('head', g_box(0.6, 0.12, 0.3), mat_toon('#d8d2c4'), (1.1, 5.82, 0), parent=lp_, ink=0.004)
TC_ = grp('trashcan', (7.4, 0, -6.6), parent=LO)
obj('can', g_cyl(0.32, 0.28, 0.95, 16), mat_toon('#2f6f4a', 0.5), (0, 0.475, 0), parent=TC_, ink=0.006, smooth=True)
obj('lid', g_cyl(0.35, 0.35, 0.06, 16), mat_toon('#2b2a2e'), (0, 0.98, 0), parent=TC_, ink=0.003)
obj('cup', g_cyl(0.06, 0.045, 0.16, 10), mat_toon('#c63a2f'), (0.12, 1.09, 0.05), (0.3, 0, 0.2), TC_, ink=0.002)
FLIES = [obj('fly', g_octa(0.025), mat_toon('#1c1a1e'), (0, 1.3, 0), parent=TC_, ink=0, shadow=False) for _ in range(4)]
NB_ = grp('newsbox', (8.4, 0, -6.4), (0, -0.2, 0), LO)
obj('box', g_box(0.5, 0.9, 0.45), mat_toon('#2f6fb0', 0.5), (0, 0.75, 0), parent=NB_, ink=0.006)
obj('legs', g_box(0.4, 0.3, 0.35), DARKM, (0, 0.15, 0), parent=NB_, ink=0.003)
obj('window', g_plane(0.34, 0.3), mat_tex('paper_great', unlit=True), (0, 0.95, 0.23), parent=NB_, ink=0.002)
for k in range(4):
    pm2_ = grp('meter', (-7.0 + k * 1.6, 0.25, -8.6), parent=LO)
    obj('post', g_cyl(0.035, 0.035, 1.0, 8), mat_toon('#5a5f6a', 0.4, 0.5), (0, 0.5, 0), parent=pm2_, ink=0.003)
    obj('head', g_rbox(0.18, 0.28, 0.14, 0.03, 2), mat_toon('#c9ccd2', 0.3, 0.6), (0, 1.12, 0), parent=pm2_, ink=0.004)
    obj('dial', g_plane(0.1, 0.1), mat_toon('#f4f1e6'), (0, 1.16, 0.072), parent=pm2_, ink=0.001)
    obj('flag', g_box(0.06, 0.03, 0.01), RED_, (0.02, 1.18, 0.08), (0, 0, 0.6), pm2_, ink=0)
IC_ = grp('droppedcone', (0.4, 0, 2.6), (0, 0.9, 0), LO)                              # a dropped ice cream melting in the heat
obj('puddle', g_circle(0.28, 18), mat_toon('#f2a6c4', 0.2, 0.5), (0, 0.012, 0), (-P2, 0, 0), IC_, ink=0.002).scale = (1.0, 0.7, 1.0)
obj('scoop', g_sphere(0.1, 10, 6), mat_toon('#f2a6c4', 0.2, 0.5), (0.05, 0.05, 0), parent=IC_, ink=0.003, smooth=True).scale = (1.2, 0.6, 1.0)
obj('cone', g_cone(0.07, 0.24, 10), mat_toon('#d9a35a'), (0.2, 0.06, 0), (0, 0, -P2 - 0.2), IC_, ink=0.003)
obj('waterpuddle', g_circle(1.2, 28), mat_toon('#7fb6e0', 0.05, 0.8), (6.5, 0.011, -9.6), (-P2, 0, 0), LO, ink=0).scale = (1.4, 0.6, 1.0)
LPIG = []; LPIGH = []
for k in range(4):                                                                      # pigeons pecking by the kerb
    pg_ = grp('lpigeon', (-5.5 + k * 0.6, 0, -7.6 + (k % 2) * 0.3), (0, k * 1.7, 0), LO); LPIG.append(pg_)
    obj('body', g_sphere(0.1, 10, 6), mat_toon('#8a8f9c'), (0, 0.1, 0), parent=pg_, ink=0.003, smooth=True).scale = (1.4, 0.9, 0.9)
    LPIGH.append(obj('head', g_sphere(0.05, 8, 6), mat_toon('#6b7080'), (0.12, 0.17, 0), parent=pg_, ink=0.002, smooth=True))
for k, c_ in enumerate(('#f1ecdf', '#c9a36b')):                                         # shopping bags
    obj('bag', g_rbox(0.3, 0.38, 0.18, 0.03, 2), mat_toon(c_, 0.9), (-2.4 + k * 0.35, 0.19, -7.3), (0, k * 0.5, 0), LO, ink=0.004)
_anim_lot_d = ANIM['lot']
def _lot_detail(f):
    _anim_lot_d(f); t = f / 30.0
    for k, fl_ in enumerate(FLIES): fl_.location = (0.25 * math.cos(t * 7 + k * 1.6), 1.25 + 0.15 * math.sin(t * 9 + k), 0.25 * math.sin(t * 6 + k * 1.6))
    for k, ph_ in enumerate(LPIGH): ph_.location = (0.12 + 0.03 * max(0.0, math.sin(t * 6 + k * 2)), 0.17 - 0.08 * max(0.0, math.sin(t * 6 + k * 2)) ** 4, 0)
ANIM['lot'] = _lot_detail


# ---- workshop: wall dressing where the cameras look (back-left wall, left wall) + floor clutter around the capsule
sign('banner_plan', 7.0, 1.0, (-5.5, 6.2, -HD / 2 + 0.2), 0.0, SH, post=False)
sign('poster_nodogs', 0.9, 1.2, (-8.6, 2.2, -HD / 2 + 0.2), 0.05, SH, post=False)
sign('poster_faster', 0.9, 1.2, (-HW / 2 + 0.2, 2.3, -2.5), P2, SH, post=False)
sign('poster_nodogs', 0.9, 1.2, (-HW / 2 + 0.2, 2.1, 1.5), P2, SH, post=False)
for k in range(6):                                                                          # stacked sheet-metal and pipe racks on the left wall
    obj('pipe', g_cyl(0.06, 0.06, 4.0, 10), mat_toon(['#c9ccd2', '#c63a2f', '#4f5d6a'][k % 3], 0.35, 0.5), (-HW / 2 + 0.6, 0.5 + (k // 3) * 0.16, -1.0 + (k % 3) * 0.16), (P2, 0, 0), SH, ink=0.003)
for k in range(3): obj('rackarm', g_box(0.8, 0.06, 0.06), STEEL, (-HW / 2 + 0.4, 0.42 + k * 0.4, -1.0), (0, P2, 0), SH, ink=0.003)
OILM = mat_toon('#2b2a2e', 0.05, 0.6)
obj('drippan', g_box(0.9, 0.06, 0.6), mat_toon('#6d7a86', 0.4, 0.5), (-2.4, 0.03, 1.4), (0, 0.3, 0), SH, ink=0.004)
obj('oil', g_circle(0.6, 24), OILM, (-2.1, 0.008, 1.9), (-P2, 0, 0.4), SH, ink=0).scale = (1.4, 0.7, 1)
for k in range(5): obj('chalkx', g_box(0.5, 0.004, 0.05), mat_toon('#f4efe2', 0.9), (0.8 + (k % 2) * 0.1, 0.006, 2.6 + k * 0.02), (0, 0.8 * (1 if k % 2 else -1), 0), SH, ink=0)   # chalk X marks
for k in range(40):                                                                         # bolts, nuts, shavings
    x_, z_ = DRNG.uniform(-3.2, 4.0), DRNG.uniform(0.3, 3.8)
    if any(abs(x_ - ax) < 0.45 and abs(z_ - az) < 0.45 for ax, az in ((-1.3, -0.1), (1.9, -0.2), (2.3, 1.5), (2.9, 0.9), (2.9, 1.9))): continue
    if k % 3 == 0: obj('nut', g_cyl(0.035, 0.035, 0.025, 6), mat_toon('#9aa2ac', 0.3, 0.7), (x_, 0.013, z_), (0, DRNG.random(), 0), SH, ink=0)
    elif k % 3 == 1: obj('bolt', g_cyl(0.012, 0.012, 0.12, 6), mat_toon('#9aa2ac', 0.3, 0.7), (x_, 0.012, z_), (P2, DRNG.random() * 3, 0), SH, ink=0)
    else: obj('shaving', g_torus(0.04, 0.006, 10, 4, math.pi * 1.5), mat_toon('#d8dde4', 0.2, 0.8), (x_, 0.01, z_), (DRNG.random(), DRNG.random() * 3, 0), SH, ink=0)
cpts_ = [(-HW / 2 + 1, 0.03, 3.0)]                                                           # a welding cable snaking across the floor
for k in range(9): cpts_.append((cpts_[-1][0] + 1.0, 0.03, 3.0 + 0.5 * math.sin(k * 1.3)))
obj('wcable', g_tube(cpts_, 0.03, 6), mat_toon('#1c1a1e'), parent=SH, ink=0.003)
tb_ = grp('blueprintroll', (-1.9, 0.05, 2.9), (0, 0.6, 0), SH)
obj('roll', g_cyl(0.05, 0.05, 0.7, 12), mat_toon('#2f5fa0', 0.8), (0, 0, 0), (0, 0, P2), tb_, ink=0.003)
obj('rollend', g_circle(0.05, 12), mat_toon('#f4efe2'), (0.351, 0, 0), (0, P2, 0), tb_, ink=0)
for k in range(2): barrel(SH, -6.0 + k * 0.7, -6.6, ['#c63a2f', '#3f6f8f'][k], lying=(k == 1))
for k in range(3): crate(SH, 5.8 + k * 0.9, -6.9, 1.0, '#6f7a46', 0.2 * k)

# ---- atmospheric haze (RULEBOOK 49 / docs/08: distance fades into set-coloured haze; interiors stay clear)
_W = bpy.context.scene.world; _wnt = _W.node_tree
_wout = [n_ for n_ in _wnt.nodes if n_.type == 'OUTPUT_WORLD'][0]
HAZE = _wnt.nodes.new('ShaderNodeVolumePrincipled'); _wnt.links.new(HAZE.outputs[0], _wout.inputs['Volume'])
HAZE.inputs['Color'].default_value = (0, 0, 0, 1)   # no scattering: lamps never bloom into glare, distance just fades; HAZE.inputs['Density'].default_value = 0.0
try:
    S.eevee.volumetric_start = 1.0; S.eevee.volumetric_end = 60.0   # caps the fog: sky domes beyond it get at most this much haze; S.eevee.volumetric_tile_size = '16'; S.eevee.volumetric_samples = 16
except Exception: pass
SET_HAZE = {'pad': (0.005, '#e8c0b4'), 'street': (0.014, '#d6e0ee'), 'street_night': (0.010, '#3a55a0'), 'lot': (0.005, '#fff0c8'),
            'shop': (0.007, '#c8d6e0'), 'hall': (0.007, '#6a7898'), 'office': (0.0, '#ffffff'), 'flat': (0.0, '#ffffff'), 'orbit': (0.0, '#ffffff'), 'cabin': (0.0, '#ffffff')}
def set_haze(setname):
    d_, col_ = SET_HAZE.get(setname, (0.0, '#ffffff')); c_ = hexc(col_)
    HAZE.inputs['Density'].default_value = d_
    HAZE.inputs['Emission Color'].default_value = c_; HAZE.inputs['Emission Strength'].default_value = d_ * 0.85   # fades to the haze colour, never to black





def animate_sets(f, setname):
    sun.rotation_euler = (math.radians(74), 0, math.radians(155)) if setname == 'pad' else (math.radians(45), 0, math.radians(-30))
    for o_ in FXG.children_recursive: o_.hide_render = True
    set_haze(setname)
    if setname in ANIM: ANIM[setname](f)
