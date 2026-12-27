# ================================================================== HADDONFIELD ON HALLOWEEN NIGHT ('street': x 1080) + THE BOTTOM OF CRYSTAL LAKE ('under': x 1500) ==================================================================
# Set-local Y-up metres. Crystal Lake's shore itself is the existing 'camp' set (x 600, water z < -6.5).
#  STREET: the road runs along x (z -1.35 .. 5.95, centre line z 2.3), north sidewalk z -1.4 .. -3.0, picket fences z -3.2, lawns, house fronts z -6.6
#   (houses at x -11.5, 0.5, 12.5). South sidewalk z 6 .. 7.6, south houses' fronts at z 10.6 (x -6, 6.5). Storm drain manhole at HD_MH.
#   Street lamps, bare trees, jack-o'-lanterns, fallen leaves.
#  UNDER: muddy lake bed y 0 (x -12 .. 12, z -12 .. 12), rising toward +z (the shore side), the surface seen from below at y 6, the big
#   anchor rock at HD_ROCK, weeds, a sunken rowboat, an old tyre, light rays, drifting specks.
# World props: MASKP (Michael's floating mask), CHAIN links, BUBS bubbles, the black screen fade.
# FX: 'manhole' 0..1 (cover slid off), 'maskp' {'pos','rot'}, 'chain' {'a','b','n'}, 'bubbles' [[x,y,z,rate],...], 'black', 'pool', 'blood', 'splash' (camp).
import random as _hr
HR_ = _hr.Random(1978)
SET_X['street'] = 1080; HG_ = grp('set_street', (1080, 0, 0)); SETS['street'] = HG_
SET_LOOK['street'] = ('#141a30', 0.5, 0.4, (0.7, 0.78, 1.0))
HD_MH = (-3.6, 0.0, 1.15); HD_ROCK = (0.0, 0.0, -1.2)
ROAD = mat_toon('#2e2c36', 0.95, 0.02); WALK = mat_toon('#6a6670', 0.95, 0.02); CURB = mat_toon('#8a8690', 0.95, 0.02); GRASS = mat_toon('#2e4a2c', 0.95, 0.02)
obj('hroad', g_box(64, 0.1, 7.3), ROAD, (0, -0.05, 2.3), parent=HG_, ink=0)
for k in range(26): obj('hdash', g_box(1.1, 0.004, 0.1), mat_toon('#d8c040', 0.9, 0.02), (-30 + k * 2.4, 0.003, 2.3), parent=HG_, ink=0)
for zc, zw in ((-2.2, 1.6), (6.8, 1.6)):
    obj('hwalk', g_box(64, 0.08, zw), WALK, (0, 0.04, zc), parent=HG_, ink=0.004)
    for i in range(-30, 31): obj('hjt', g_box(0.02, 0.004, zw), mat_toon('#4e4a54', 0.95, 0.02), (i * 1.0, 0.083, zc), parent=HG_, ink=0)
for zc in (-1.35, 5.95): obj('hcurb', g_box(64, 0.14, 0.15), CURB, (0, 0.07, zc), parent=HG_, ink=0.004)
obj('hlawnN', g_box(64, 0.1, 7.0), GRASS, (0, 0.05, -6.5), parent=HG_, ink=0)
obj('hlawnS', g_box(64, 0.1, 6.0), GRASS, (0, 0.05, 10.6), parent=HG_, ink=0)
# manhole: dark hole + iron cover (slides aside)
obj('hmanh', g_cyl(0.42, 0.42, 0.012, 24), mat_toon('#030306', 0.9, 0.0), (HD_MH[0], 0.006, HD_MH[2]), parent=HG_, ink=0)
MHC = grp('hmanc', (HD_MH[0], 0.012, HD_MH[2]), parent=HG_)
obj('hmancp', g_cyl(0.45, 0.45, 0.04, 24), mat_toon('#3a3a40', 0.5, 0.4), (0, 0.02, 0), parent=MHC, ink=0.004)
for k in range(4): obj('hmang', g_box(0.7, 0.012, 0.03), mat_toon('#2a2a2e', 0.6, 0.3), (0, 0.045, -0.25 + k * 0.17), parent=MHC, ink=0)
HS_COL = ('#5a6a7e', '#7a5a52', '#5e6e5a', '#6a5a7a', '#7a6a4e')
TRIM = mat_toon('#e8e2d4', 0.9, 0.02); ROOF = mat_toon('#2a2230', 0.9, 0.02)
WIN = mat_toon('#ffb04a', 0.8, 0.02, emit='#ffa040', emit_s=2.2); WINd = mat_toon('#2a2a3a', 0.6, 0.2, emit='#141428', emit_s=0.4)
PKM = mat_toon('#f08a1e', 0.9, 0.03, emit='#f08a1e', emit_s=0.3); PKF = mat_emit('#ffcc40', 5.0)
PKLS = []
def _pumpkin(x, y, z, s, ry=0.0):
    g = grp('hpk', (x, y, z), (0, ry, 0), parent=HG_)
    obj('hpkb', _ell(1.0, (s, s * 0.8, s)), PKM, (0, s * 0.8, 0), parent=g, ink=0.005)
    obj('hpks', g_cyl(s * 0.12, s * 0.15, s * 0.3, 6), mat_toon('#4e7a2a', 0.9, 0.03), (0, s * 1.65, 0), parent=g, ink=0.002)
    for sx in (-1, 1): obj('hpke', g_cyl(s * 0.2, s * 0.2, 0.01, 3), PKF, (sx * s * 0.35, s * 1.0, s * 0.98), (P2, 0, 0), g, ink=0)
    obj('hpkm', _ell(1.0, (s * 0.5, s * 0.12, 0.01)), PKF, (0, s * 0.6, s * 0.99), parent=g, ink=0)
    return g
def _house(x, zf, face, col, w=8.0, lit=(1, 0, 1)):
    """A clapboard house, front face at z = zf, facing +z (face=1) or -z (face=-1)."""
    d = 5.0; zc = zf - face * d / 2; H = grp('hhouseg', (x, 0, zc), (0, 0 if face > 0 else math.pi, 0), parent=HG_)
    obj('hhouse', g_box(w, 4.4, d), mat_toon(col, 0.95, 0.02), (0, 2.2, 0), parent=H, ink=0.01)
    for k in range(14): obj('hsid', g_box(w + 0.02, 0.025, 0.02), mat_toon('#3e4656', 0.95, 0.02), (0, 0.3 + k * 0.3, d / 2 + 0.01), parent=H, ink=0)
    r_ = obj('hroof', g_cone(w * 0.74, 2.4, 4), ROOF, (0, 5.6, 0), (0, math.pi / 4, 0), H, ink=0.01); r_.scale = (1, 1, d / w * 1.1)
    for i, xw in enumerate((-w * 0.32, w * 0.32)):
        obj('hwin', g_box(1.3, 1.2, 0.05), WIN if lit[i] else WINd, (xw, 2.0, d / 2 + 0.02), parent=H, ink=0.004)
        obj('hwinf', g_box(1.45, 0.08, 0.08), TRIM, (xw, 1.37, d / 2 + 0.05), parent=H, ink=0.003)
        obj('hwinm', g_box(0.05, 1.2, 0.07), TRIM, (xw, 2.0, d / 2 + 0.05), parent=H, ink=0)
        obj('hwinm', g_box(1.3, 0.05, 0.07), TRIM, (xw, 2.0, d / 2 + 0.05), parent=H, ink=0)
        obj('hwin', g_box(1.0, 0.9, 0.05), WIN if lit[2] else WINd, (xw * 0.9, 4.0 + 0.0, d / 2 - 0.4), parent=H, ink=0.003) if False else None
    obj('hdoor', g_box(1.1, 2.2, 0.08), mat_toon('#7a2a24', 0.9, 0.02), (0, 1.1, d / 2 + 0.02), parent=H, ink=0.005)
    obj('hporch', g_box(3.4, 0.3, 1.6), TRIM, (0, 0.15, d / 2 + 0.8), parent=H, ink=0.006)
    obj('hporchl', g_sphere(0.1, 10, 8), mat_emit('#ffd28a', 6.0), (0.8, 2.4, d / 2 + 0.1), parent=H, ink=0)
    for (px, s) in ((-1.2, 0.24), (1.25, 0.3), (1.6, 0.18)): _pumpkin(x + face * px * 1.0, 0.3, zf + face * 0.75, s, 0 if face > 0 else math.pi)
    return H
for x_, c_, lit in ((-11.5, HS_COL[1], (1, 0, 0)), (0.5, HS_COL[0], (1, 1, 0)), (12.5, HS_COL[2], (0, 1, 0)), (-23, HS_COL[3], (1, 1, 0)), (24, HS_COL[4], (1, 0, 0))):
    _house(x_, -6.6, 1, c_, lit=lit)
for x_, c_, lit in ((-6.0, HS_COL[3], (0, 1, 0)), (6.5, HS_COL[4], (1, 1, 0)), (-18, HS_COL[2], (1, 0, 0)), (18.5, HS_COL[0], (0, 1, 0))):
    _house(x_, 10.6, -1, c_, lit=lit)
FEN = mat_toon('#efe9dc', 0.9, 0.02)
for xc in (-11.5, 0.5, 12.5):
    for k in range(-12, 13):
        if abs(k) <= 1: continue
        obj('hpick', g_box(0.09, 0.85, 0.04), FEN, (xc + k * 0.3, 0.52, -3.2), parent=HG_, ink=0.003, share='hpick')
    obj('hrail', g_box(7.6, 0.06, 0.04), FEN, (xc, 0.7, -3.18), parent=HG_, ink=0.002)
    obj('hfront', g_box(1.0, 0.08, 3.4), WALK, (xc, 0.06, -4.9), parent=HG_, ink=0.003)    # front path
for x_, z_ in ((-6.5, -2.8), (7.0, -2.8), (0.0, 7.9), (-15, -2.8), (16, 7.9)):   # street lamps (pole + head over the road)
    L_ = grp('hlamp', (x_, 0, z_), parent=HG_); fz = 1 if z_ < 0 else -1
    obj('hlpole', g_cyl(0.06, 0.08, 4.2, 10), mat_toon('#2a2a30', 0.7, 0.2), (0, 2.1, 0), parent=L_, ink=0.004)
    obj('hlarm', g_box(0.06, 0.06, 0.8), mat_toon('#2a2a30', 0.7, 0.2), (0, 4.15, fz * 0.4), parent=L_, ink=0.003)
    obj('hlhead', g_box(0.3, 0.15, 0.5), mat_toon('#2a2a30', 0.7, 0.2), (0, 4.1, fz * 0.8), parent=L_, ink=0.004)
    obj('hlbulb', g_box(0.22, 0.04, 0.38), mat_emit('#ffe6b0', 8.0), (0, 4.02, fz * 0.8), parent=L_, ink=0)
BARK = mat_toon('#2a1e18', 0.95, 0.02)
for x_, z_, h_ in ((5.2, -4.4, 3.4), (-6.0, 8.8, 3.8), (14.0, 8.8, 3.2), (-16.5, -4.6, 3.6)):   # bare trees
    T_ = grp('htree', (x_, 0, z_), parent=HG_)
    obj('htrunk', g_cyl(0.14, 0.24, h_, 10), BARK, (0, h_ / 2, 0), parent=T_, ink=0.006)
    for k in range(7):
        a = k * 0.9; obj('htbr', g_cyl(0.02, 0.07, 1.6, 6), BARK, (0.5 * math.cos(a), h_ - 0.2 + 0.25 * (k % 3), 0.5 * math.sin(a)), (0.6 * math.sin(a), 0, 0.7 * math.cos(a)), T_, ink=0.003)
for k in range(6):   # hedges along the fences (Michael steps out from behind the tree/hedge at x ~5)
    obj('hhedge', g_sphere(1.0, 10, 7), mat_toon('#22402a', 0.9, 0.02), (4.4 + 0.7 * k, 0.45, -3.6), parent=HG_, ink=0.005, smooth=True).scale = (0.5, 0.5, 0.4)
LEAFM = [mat_toon(c, 0.9, 0.03) for c in ('#d86a1e', '#b83a1a', '#e8a02a')]
for k in range(260):
    z_ = HR_.uniform(-3.0, 7.6); y_ = 0.086 if (z_ < -1.4 or z_ > 6.0) else 0.006
    obj('hleaf', _ell(1.0, (0.05, 0.006, 0.035)), LEAFM[k % 3], (HR_.uniform(-14, 14), y_, z_), (0, HR_.uniform(0, 6), 0), HG_, ink=0, share='hleaf%d' % (k % 3))
for x_, z_ in ((-2.0, -3.0), (2.8, -3.0), (9.4, 6.3), (-8.0, 6.3), (-13.0, -3.0)): _pumpkin(x_, 0.08, z_, 0.2 + 0.05 * (k := HR_.random()), HR_.uniform(-0.4, 0.4) + (math.pi if z_ > 0 else 0))
obj('hsky', g_plane(400, 160), mat_tex('nightsky', unlit=True), (0, 40, -60), parent=HG_, ink=0)
obj('hskyS', g_plane(400, 160), mat_tex('nightsky', unlit=True), (0, 40, 70), (0, math.pi, 0), HG_, ink=0)
obj('hmoon', g_sphere(2.4, 20, 14), mat_emit('#fff4d8', 3.0), (-18, 26, -55), parent=HG_, ink=0, shadow=False)
def _hl(kind, loc, e, col, size=1.0, rot=(0, 0, 0)):
    d = bpy.data.lights.new('hl', kind); d.energy = e; d.color = hexc(col)[:3]
    if kind == 'AREA': d.shape = 'DISK'; d.size = size
    elif kind == 'SUN': d.angle = 0.2
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new('hl', d); S.collection.objects.link(o); o.parent = HG_; o.location = loc; o.rotation_euler = rot; return o
HLIGHTS = [_hl('SUN', (0, 30, 0), 0.9, '#a8b8ff', rot=(math.radians(-50), math.radians(-30), 0))]
for x_, z_ in ((-6.5, -2.0), (7.0, -2.0), (0.0, 7.1), (-15, -2.0), (16, 7.1)): HLIGHTS.append(_hl('POINT', (x_, 3.9, z_), 650, '#ffd8a0', 0.5))
for x_ in (-11.5, 0.5, 12.5): HLIGHTS.append(_hl('POINT', (x_ + 0.8, 2.3, -5.9), 140, '#ffc070', 0.3))
HLIGHTS += [_hl('POINT', (x_, 3.0, 2.3), 420, '#9ab0ff', 4.0) for x_ in (-8, 0, 8)]
# ================================================================== THE LAKE BED ('under': x 1500) ==================================================================
SET_X['under'] = 1500; UG_ = grp('set_under', (1500, 0, 0)); SETS['under'] = UG_
SET_LOOK['under'] = ('#05212c', 0.55, 0.5, (0.45, 0.85, 0.9))
MUD = mat_toon('#2e3a30', 0.95, 0.02); MUDd = mat_toon('#222c24', 0.95, 0.02)
bm_ = bmesh.new(); N_ = 24
vs = [[bm_.verts.new((-12 + 24 * i / N_, (0.0 if z < 3 else 0.35 * (z - 3)) + 0.06 * math.sin(i * 1.7 + j), z)) for i in range(N_ + 1) for z in [(-12 + 24 * j / N_)]] for j in range(N_ + 1)]
for j in range(N_):
    for i in range(N_): bm_.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
obj('ubed', bm_, MUD, (0, 0, 0), parent=UG_, ink=0, smooth=True)
obj('usurf', g_plane(60, 60), mat_toon('#5ad0e0', 0.2, 0.3, emit='#2a9ab0', emit_s=0.9), (0, 6.5, 0), (P2, 0, 0), UG_, ink=0, shadow=False)
obj('usky', g_box(80, 30, 2), mat_emit('#04161e', 0.6), (0, 6, -20), parent=UG_, ink=0, shadow=False)
for nm_, lc_, rt_ in (('uwall', (-22, 6, 0), (0, P2, 0)), ('uwall', (22, 6, 0), (0, -P2, 0)), ('uwall', (0, 6, 22), (0, math.pi, 0))): obj(nm_, g_box(80, 30, 2), mat_emit('#04161e', 0.6), lc_, rt_, UG_, ink=0, shadow=False)
RK = [mat_toon(c, 0.9, 0.03) for c in ('#4a5652', '#3e4a46', '#56625c')]
obj('urockA', g_sphere(1.0, 16, 11), RK[0], (HD_ROCK[0], 0.55, HD_ROCK[2]), parent=UG_, ink=0.008, smooth=True).scale = (1.1, 0.85, 0.9)
obj('urockA2', g_sphere(1.0, 12, 9), RK[1], (HD_ROCK[0] - 0.9, 0.35, HD_ROCK[2] - 0.5), parent=UG_, ink=0.006, smooth=True).scale = (0.6, 0.5, 0.6)
obj('uring', g_torus(0.12, 0.03, 16, 6), mat_toon('#6a6a70', 0.35, 0.6), (HD_ROCK[0] + 0.2, 1.0, HD_ROCK[2] + 0.75), (P2 * 0.6, 0, 0), UG_, ink=0.002)
for k in range(28):
    x_, z_ = HR_.uniform(-10, 10), HR_.uniform(-10, 8)
    if math.hypot(x_ - HD_ROCK[0], z_ - HD_ROCK[2]) < 2.4 or (abs(x_) < 1.8 and z_ > 0): continue
    s_ = HR_.uniform(0.2, 0.7); obj('urock', g_sphere(s_, 8, 6), RK[k % 3], (x_, s_ * 0.3 + (0.35 * max(0, z_ - 3)), z_), (HR_.uniform(0, 1), HR_.uniform(0, 6), 0), UG_, ink=0.005).scale = (1.3, 0.7, 1.0)
WEEDM = [mat_toon(c, 0.9, 0.03) for c in ('#2f6a3a', '#3e7a3a', '#245a30')]
WEEDS = []
for k in range(60):
    x_, z_ = HR_.uniform(-9, 9), HR_.uniform(-9, 7)
    if abs(x_) < 1.4 and z_ > -0.4: continue
    if math.hypot(x_ - HD_ROCK[0], z_ - HD_ROCK[2]) < 1.5: continue
    h_ = HR_.uniform(0.6, 2.2); W_ = grp('uweed', (x_, 0.35 * max(0, z_ - 3), z_), parent=UG_)
    obj('uweedb', g_cyl(0.015, 0.035, h_, 6), WEEDM[k % 3], (0, h_ / 2, 0), parent=W_, ink=0.002)
    for j in range(3): obj('uweedl', _ell(1.0, (0.05, 0.12, 0.01)), WEEDM[(k + j) % 3], (0.03, h_ * (0.3 + 0.25 * j), 0), (0, j * 2.1, 0.5), W_, ink=0)
    WEEDS.append((W_, HR_.uniform(0, 6)))
UB = grp('uboat', (3.4, 0.25, -3.6), (0.25, 0.7, 0.3), parent=UG_)   # the sunken rowboat
BW = mat_toon('#4a3a2a', 0.9, 0.03)
obj('uboatb', g_box(1.1, 0.12, 3.0), BW, (0, 0, 0), parent=UB, ink=0.005)
for sx in (-1, 1): obj('uboats', g_box(0.08, 0.5, 3.0), BW, (sx * 0.55, 0.25, 0), (0, 0, sx * -0.25), UB, ink=0.004)
for z_ in (-0.6, 0.6): obj('uboatt', g_box(1.1, 0.06, 0.3), BW, (0, 0.38, z_), parent=UB, ink=0.003)
obj('utyre', g_torus(0.32, 0.12, 18, 8), mat_toon('#1a1a1e', 0.8, 0.1), (-3.8, 0.12, -2.4), (P2 - 0.2, 0, 0), UG_, ink=0.004)
obj('ucan', g_cyl(0.1, 0.1, 0.24, 10), mat_toon('#8a3a2a', 0.6, 0.3), (-2.2, 0.1, 1.8), (P2, 0, 0.4), UG_, ink=0.003)
RAYM = mat_toon('#a0f0ff', 0.3, 0.1, emit='#6ad8e8', emit_s=0.35)
URAYS = []
for k in range(9):
    x_, z_ = -8 + 2 * k + HR_.uniform(-0.6, 0.6), HR_.uniform(-6, 4)
    o_ = obj('uray', g_box(0.35, 9, 0.02), RAYM, (x_, 3.0, z_), (0.0, HR_.uniform(0, 3), 0.25), UG_, ink=0, shadow=False); URAYS.append((o_, HR_.uniform(0, 6)))
    try: set_alpha(RAYM, 0.12); RAYM.blend_method = 'BLEND'
    except Exception: pass
SPECKM = mat_emit('#c8f4ff', 1.6)
SPECKS = [(obj('fx_speck', g_sphere(0.012, 5, 4), SPECKM, (0, 0, 0), parent=UG_, ink=0, shadow=False, share='fx_speck'), (HR_.uniform(-6, 6), HR_.uniform(0.2, 5), HR_.uniform(-6, 5), HR_.uniform(0, 6))) for _ in range(70)]
ULIGHTS = [_hl('SUN', (0, 30, 0), 1.2, '#9ae8ff', rot=(math.radians(-20), math.radians(15), 0))]
for L_ in ULIGHTS: L_.parent = UG_
for x_, z_ in ((-3, 2), (3, 2), (0, -4)):
    l_ = _hl('POINT', (x_, 4.0, z_), 600, '#7ad8e8', 5.0); l_.parent = UG_; ULIGHTS.append(l_)
# ================================================================== world props ==================================================================
# Michael's mask on its own (floats up out of the dark, then lies on the water): white face shell, black eye holes, the brown hair attached
MASKP = grp('fx_maskp', parent=ROOT)
_mk = _ell(1.0, (0.122, 0.158, 0.13)); bmesh.ops.delete(_mk, geom=[v_ for v_ in _mk.verts if v_.co.z < 0.02], context='VERTS')
obj('fx_mpface', _mk, mat_toon('#f6f4f0', 0.9, 0.03, emit='#f6f4f0', emit_s=0.5), parent=MASKP, ink=0.006, smooth=True)
for sx in (-1, 1): obj('fx_mpeye', _ell(1.0, (0.03, 0.016, 0.01)), mat_toon('#0c0c10', 0.6, 0.1), (sx * 0.046, 0.03, 0.124), parent=MASKP, ink=0)
obj('fx_mpmouth', g_box(0.06, 0.006, 0.01), mat_toon('#0c0c10', 0.6, 0.1), (0, -0.075, 0.122), parent=MASKP, ink=0)
_hc = _ell(1.0, (0.134, 0.15, 0.142)); bmesh.ops.delete(_hc, geom=[v_ for v_ in _hc.verts if (v_.co.z > 0.03 and v_.co.y < 0.09) or v_.co.y < -0.06 or v_.co.z < -0.04], context='VERTS')
obj('fx_mphair', _hc, mat_toon('#5b4630', 0.85, 0.05), (0, 0.035, -0.012), parent=MASKP, ink=0.005, smooth=True)
MASKP.scale = (1.15, 1.15, 1.15)
CHAINM = mat_toon('#8a9098', 0.35, 0.6, emit='#6a7078', emit_s=0.2)
CHAIN = [obj('fx_chain', g_torus(0.045, 0.012, 10, 5), CHAINM, (0, 0, 0), parent=ROOT, ink=0.002, share='fx_chain') for _ in range(40)]
BUBM = mat_toon('#d8f8ff', 0.1, 0.5, emit='#a8e8ff', emit_s=0.8)
BUBS = [obj('fx_bub', g_sphere(1.0, 8, 6), BUBM, (0, 0, 0), parent=ROOT, ink=0.002, smooth=True, shadow=False, share='fx_bub') for _ in range(36)]
RIPW = [obj('fx_ripw', g_ring(0.92, 1.0, 32), mat_toon('#c8dcff', 0.2, 0.3, emit='#a8c0ff', emit_s=1.2), (0, 0, 0), (-P2, 0, 0), ROOT, ink=0, shadow=False, share='fx_ripw') for _ in range(4)]
FADEM = mat_fade('#000000'); FADE = obj('fx_fade', g_plane(4, 4), FADEM, (0, 0, -0.12), (0, 0, 0), cam, ink=0, shadow=False)
def anim_props(f):
    t = f / 30.0
    mp = FXS.get('maskp')
    for c_ in [MASKP] + list(MASKP.children_recursive): c_.hide_render = mp is None
    if mp: MASKP.location = tuple(mp['pos']); MASKP.rotation_mode = 'XYZ'; MASKP.rotation_euler = tuple(math.radians(v) for v in mp['rot'])
    ch = FXS.get('chain')
    for k, o_ in enumerate(CHAIN):
        if not ch or k >= ch['n']: o_.hide_render = True; continue
        a, b = Vector(ch['a']), Vector(ch['b']); u = k / 39.0; p = a.lerp(b, u); p.y -= 0.12 * math.sin(math.pi * u) * (b - a).length * 0.3
        o_.hide_render = False; o_.location = p; d_ = (b - a).normalized()
        o_.rotation_mode = 'QUATERNION'; o_.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d_) @ Quaternion((0, 0, 1), (k % 2) * P2)
    bb = FXS.get('bubbles') or []
    for k, o_ in enumerate(BUBS):
        if not bb: o_.hide_render = True; continue
        src = bb[k % len(bb)]; rr = _hr.Random(500 + k); ph = rr.uniform(0, 1); sp = 0.7 + 0.6 * rr.random()
        u = (t * src[3] * sp * 0.25 + ph) % 1.0; o_.hide_render = False
        o_.location = (src[0] + 0.12 * math.sin(t * 3 + k) + rr.uniform(-0.08, 0.08), src[1] + u * 3.5, src[2] + 0.12 * math.cos(t * 2.6 + k))
        s_ = 0.015 + 0.03 * rr.random() * (0.6 + u); o_.scale = (s_, s_, s_)
    rw = FXS.get('ripw')
    for k, o_ in enumerate(RIPW):
        if not rw: o_.hide_render = True; continue
        u = (t * 0.7 + k / 4.0) % 1.0; o_.hide_render = u > 0.92; s_ = 0.15 + 1.2 * u; o_.location = tuple(rw); o_.scale = (s_, s_, 1)
    bk = FXS.get('black', 0.0); set_alpha(FADEM, bk); FADE.hide_render = bk < 0.005
    bl = FXS.get('blood')
    if bl: _flyers(BDROP, bl['pos'], bl['t'], 11 + int(bl.get('seed', 0)), bl.get('spd', 2.4), 6.0, tuple(bl.get('out', (0, 0, 0))))
    else:
        for o_ in BDROP: o_.hide_render = True
    anim_pool(f)
def anim_street(f):
    t = f / 30.0; mh = FXS.get('manhole', 1.0)
    MHC.location = (HD_MH[0] + 0.85 * mh, 0.012 + 0.04 * math.sin(math.pi * min(1.0, mh)), HD_MH[2] - 0.25 * mh); MHC.rotation_euler = (0, 0.6 * mh, 0)
    anim_props(f)
def anim_under(f):
    t = f / 30.0
    for W_, ph in WEEDS: W_.rotation_euler = (0.12 * math.sin(t * 0.9 + ph), 0, 0.1 * math.sin(t * 0.7 + ph * 1.3))
    for o_, ph in URAYS: o_.scale = (1.0 + 0.3 * math.sin(t * 0.6 + ph), 1, 1)
    for o_, (x_, y_, z_, ph) in SPECKS: o_.location = (x_ + 0.3 * math.sin(t * 0.3 + ph), (y_ + 0.08 * t) % 5.5 + 0.2, z_ + 0.3 * math.cos(t * 0.25 + ph))
    anim_props(f)
_acamp = ANIM['camp']
def _anim_camp2(f): _acamp(f); anim_props(f)
ANIM['street'] = anim_street; ANIM['under'] = anim_under; ANIM['camp'] = _anim_camp2
SET_HAZE['street'] = (0.006, '#7f8cff'); SET_HAZE['under'] = (0.06, '#2a8a9a'); SET_HAZE.setdefault('camp', (0.008, '#6f8cff'))
for tx, w, h in (('name_michael', 1.6, 0.27), ('tag_hween', 1.6, 0.26), ('tag_cool', 1.6, 0.27), ('tag_haddon', 1.6, 0.26), ('tag_norun', 1.6, 0.31), ('tag_notalk', 1.6, 0.31),
                 ('tag_nodie', 1.6, 0.31), ('tag_shot6', 1.6, 0.29), ('tag_fire', 1.6, 0.31), ('tag_slow', 1.6, 0.24), ('tag_10min', 1.6, 0.34), ('tag_1hr', 1.0, 0.26),
                 ('tag_nofall', 1.6, 0.27), ('tag_cantdie2', 1.6, 0.37), ('tag_800', 1.6, 0.34), ('tag_walks', 1.6, 0.34), ('tag_crystal', 1.6, 0.27), ('tag_noair', 1.6, 0.29),
                 ('tag_40yr', 1.6, 0.24), ('tag_lake', 1.6, 0.27), ('tag_beat', 1.6, 0.26), ('tag_comment', 1.6, 0.27), ('fx_bang', 1.0, 1.0), ('fx_ding', 1.0, 1.0),
                 ('fx_punch', 1.0, 1.0), ('fx_clank', 1.0, 1.0), ('fx_bloop', 1.0, 1.0), ('fx_creak', 1.0, 1.0), ('fx_thunk', 1.0, 1.0), ('fx_whoosh', 1.0, 1.0)):
    if tx in HCARDS: continue
    G = grp('card_' + tx, (0, 0, 0)); obj('cardp_' + tx, g_plane(w, h), mat_tex(tx, alpha=True, unlit=True), (0, 0, 0), parent=G, ink=0, shadow=False); HCARDS[tx] = G
