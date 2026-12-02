# Laika sets (replaces blender/parts/d_sets_example.py via `python build.py --sets projects/laika/blender/sets_laika.py`).
# Coordinates: three.js Y-up metres under ROOT. One group per set at its own X offset.
SETS = {}; SET_X = {}; SET_LOOK = {}
RNG = random.Random(1957)

# ---------- helpers ----------
def lathe(prof, seg=32):
    """prof = [(radius, y), ...] bottom to top -> closed surface of revolution around Y with UVs (u around, v up)."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); rings = []
    for r, y in prof: rings.append([bm.verts.new((math.cos(j / seg * 2 * math.pi) * r, y, -math.sin(j / seg * 2 * math.pi) * r)) for j in range(seg)])
    n = len(prof)
    for i in range(n - 1):
        for j in range(seg):
            f = bm.faces.new([rings[i][j], rings[i][(j + 1) % seg], rings[i + 1][(j + 1) % seg], rings[i + 1][j]])
            for l, (a, b) in zip(f.loops, [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]): l[uv].uv = (a / seg, b / (n - 1))
    for ring, rev in ((rings[0], True), (rings[-1], False)):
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
obj('peri', g_cyl(0.12, 0.12, 2.0, 10), mat_toon('#3c3f46'), (-2, 4.2, 0.5), parent=BUN, ink=0.006)
obj('ant', beams([((1.5, 3.2, 0), (1.5, 9, 0)), ((1.5, 8, 0), (2.6, 8.6, 0)), ((1.5, 8, 0), (0.4, 8.6, 0))], 0.04), mat_toon('#2c2a33'), parent=BUN, ink=0.004)
for i in range(14): obj('sand', g_sphere(0.45, 10, 6), mat_toon('#b9a676', 0.95), (-4.5 + i * 0.7, 0.25 + (i % 2) * 0.35, 3.7), parent=BUN, ink=0.006, smooth=True).scale = (1.0, 0.45, 0.6)

# fuel trailers, crates, barrels, cable runs, signs, flags: no empty floor
for k, (x, z, ry) in enumerate(((-17, 8, 0.3), (-20, -6, -0.2), (15, 12, 0.1))):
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
def animate_sets(f, setname):
    if setname != 'pad': return
    sun.rotation_euler = (math.radians(74), 0, math.radians(155))
    t = f / 30.0
    for i, b_ in enumerate(BIRDS):     # slow circling flock high over the pad
        a = t * 0.35 + i * 0.9; b_.location = (math.cos(a) * (40 + i * 3), 34 + 3 * math.sin(t + i), -20 + math.sin(a) * (30 + i * 2))
        b_.rotation_euler = (0, -a, 0.25 * math.sin(t * 6 + i))
        for c in b_.children: c.rotation_euler = (0, 0, c.rotation_euler[2] if c.name.startswith('bb') else math.copysign(0.35 + 0.5 * math.sin(t * 9 + i), c.location[0]))
    for i, fl in enumerate(FLAGS): fl.rotation_euler = (0, 0.25 * math.sin(t * 2.2 + i), 0.05 * math.sin(t * 3.1 + i))
    for o_ in STARS: o_.rotation_euler = (0, 0, 0)
    ig, lf = LAUNCH['ignite'], LAUNCH['lift']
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
            o.scale = (s_, s_ * 0.8, s_); set_alpha(m, 0.9 * (1 - age))
        else:
            vx, vy, vz = VENTS[i % 3]; age = (t * 0.25 + r0) % 1.0
            o.location = (vx + r1 * 0.6, vy + age * 4.0, vz + r2 * 0.6); s_ = 0.3 + age * 1.1; o.scale = (s_, s_, s_); set_alpha(m, 0.55 * (1 - age))
        o.hide_render = False
def M_smooth(x): x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10)
