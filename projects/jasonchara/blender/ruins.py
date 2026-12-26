# ================================================================== THE UNDERGROUND RUINS + THE MOUNTAIN ('ruins' / 'mount': x 1080) ==================================================================
# One set group, two looks. Set-local Y-up metres.
#  RUINS hall: floor y 0, x -5 .. 5, z -9 .. 4, ceiling y 6 with a hole (r 1.3) right above the golden flower bed at (0, 0, 0).
#   Back wall z -9 with a dark archway (x -0.9 .. 0.9). Pillars at x +-3.6. The save star floats at RU_SV. Red leaves by the archway.
#  MOUNTAIN top (z 34 .. 62): rocky night plateau, a pine treeline behind (z 52+), the hole in the ground at RU_HOLE.
# FX: 'star' 0..1 visible, 'starglow' extra glow, 'starcrack' 0..1, 'starbreak' (s since it shattered, -1), 'black' 0..1 screen fade,
#     'petals' (s since Jason landed, -1), 'blood', 'pool', 'hatfly' {'pos','rot'} (the thrown hatchet), 'shards'.
import random as _rr
RR_ = _rr.Random(31)
SET_X['ruins'] = 1080; RG_ = grp('set_ruins', (1080, 0, 0)); SETS['ruins'] = RG_; SETS['mount'] = RG_; SET_X['mount'] = 1080
SET_LOOK['ruins'] = ('#160c22', 0.45, 0.25, (0.8, 0.7, 1.0))
SET_LOOK['mount'] = ('#0d1630', 0.4, 0.4, (0.6, 0.7, 1.0))
RU_SV = (1.75, 0.95, -5.45); RU_HOLE = (0.0, 0.0, 40.0)
STONE = mat_toon('#5a3f78', 0.95, 0.02); STONEd = mat_toon('#43305c', 0.95, 0.02); BRICK = mat_toon('#6e4e92', 0.95, 0.02); PILM = mat_toon('#7d5ca2', 0.9, 0.03)
VINE = mat_toon('#3a6a3a', 0.9, 0.03); LEAF = mat_toon('#b0302a', 0.9, 0.03); DARKR = mat_toon('#140a1e', 0.9, 0.0)
# ---- floor ----
obj('sfloorr', g_box(10.4, 0.1, 13.4), STONE, (0, -0.05, -2.5), parent=RG_, ink=0)
for i in range(12): obj('sseamx', g_box(0.02, 0.004, 13.0), STONEd, (-5 + i * 0.9, 0.003, -2.5), parent=RG_, ink=0)
for k in range(15): obj('sseamz', g_box(10.0, 0.004, 0.02), STONEd, (0, 0.003, 4 - k * 0.9), parent=RG_, ink=0)
# ---- walls (brick rows), archway in the back wall ----
def _wall(name, w, h, loc, ry=0.0): return obj(name, g_box(w, h, 0.5), BRICK, loc, (0, ry, 0), RG_, ink=0.008)
_wall('swbL', 4.1, 6.0, (-2.95, 3.0, -9.25)); _wall('swbR', 4.1, 6.0, (2.95, 3.0, -9.25)); _wall('swbT', 1.8, 3.4, (0, 4.3, -9.25))
_wall('swe', 13.5, 6.0, (5.25, 3.0, -2.5), P2); _wall('sww', 13.5, 6.0, (-5.25, 3.0, -2.5), P2); _wall('swf', 10.5, 6.0, (0, 3.0, 4.25))
obj('sarch', g_cyl(0.9, 0.9, 0.52, 20, ), DARKR, (0, 2.6, -9.25), (P2, 0, 0), RG_, ink=0.006)
obj('sarchd', g_box(1.8, 2.6, 0.52), DARKR, (0, 1.3, -9.25), parent=RG_, ink=0.006)
obj('sbeyond', g_box(1.8, 3.5, 0.1), mat_toon('#05030a', 0.9, 0.0), (0, 1.75, -9.9), parent=RG_, ink=0)
for r in range(10):     # mortar lines on the inside faces
    obj('swmz', g_box(10.0, 0.03, 0.02), STONEd, (0, 0.3 + r * 0.58, -8.99), parent=RG_, ink=0)
    for sx in (-1, 1): obj('swmx', g_box(0.02, 0.03, 13.0), STONEd, (sx * 4.99, 0.3 + r * 0.58, -2.5), parent=RG_, ink=0)
    for c in range(-5, 6):
        obj('swmb', g_box(0.03, 0.55, 0.02), STONEd, (c * 0.9 + (0.45 if r % 2 else 0), 0.3 + r * 0.58 + 0.29, -8.99), parent=RG_, ink=0)
# ---- ceiling with the hole above the flowers ----
for nm, w, d, x, z in (('sceilN', 10.4, 7.2, 0, -5.9), ('sceilS', 10.4, 2.7, 0, 2.65), ('sceilW', 4.6, 2.6, -2.9, 0), ('sceilE', 4.6, 2.6, 2.9, 0)):
    obj(nm, g_box(w, 0.4, d), STONEd, (x, 6.2, z), parent=RG_, ink=0.006)
obj('sholesky', g_box(3, 0.1, 3), mat_emit('#fff4d0', 2.5), (0, 8.0, 0), parent=RG_, ink=0, shadow=False)
# ---- pillars, vines ----
for x_ in (-3.6, 3.6):
    for z_ in (-7.6, -2.2):
        obj('spil', g_cyl(0.33, 0.36, 5.6, 14), PILM, (x_, 2.8, z_), parent=RG_, ink=0.01)
        obj('scap', g_box(0.9, 0.25, 0.9), STONEd, (x_, 5.6, z_), parent=RG_, ink=0.006); obj('sbase', g_box(0.9, 0.25, 0.9), STONEd, (x_, 0.12, z_), parent=RG_, ink=0.006)
for k in range(18):
    x = RR_.uniform(-4.6, 4.6); L = RR_.uniform(1.0, 3.0)
    obj('svine', g_cyl(0.025, 0.02, L, 6), VINE, (x, 6.0 - L / 2, -8.97), parent=RG_, ink=0.002)
for k in range(10):
    z = RR_.uniform(-8, 3); L = RR_.uniform(1, 2.6); sx = RR_.choice((-1, 1))
    obj('svine', g_cyl(0.025, 0.02, L, 6), VINE, (sx * 4.97, 6.0 - L / 2, z), parent=RG_, ink=0.002)
# ---- the golden flower bed under the hole ----
obj('sbed', g_cyl(1.35, 1.35, 0.06, 28), mat_toon('#3c6e34', 0.95, 0.02), (0, 0.03, 0), parent=RG_, ink=0.004)
PET = mat_toon('#f5c83a', 0.8, 0.03, emit='#f5c83a', emit_s=0.3); CEN = mat_toon('#b8741a', 0.8, 0.03)
FLW = []
for k in range(46):
    a = RR_.uniform(0, 6.28); r = 1.25 * math.sqrt(RR_.random()); x, z = r * math.cos(a), r * math.sin(a)
    g = grp('sflw', (x, 0.06, z), parent=RG_); FLW.append((g, x, z))
    obj('sfstem', g_cyl(0.008, 0.008, 0.12, 5), VINE, (0, 0.06, 0), parent=g, ink=0)
    for p in range(5):
        b = p * 1.2566; obj('sfpet', _ell(1.0, (0.035, 0.01, 0.022)), PET, (0.03 * math.cos(b), 0.11, 0.03 * math.sin(b)), (0, -b, 0), g, ink=0)
    obj('sfcen', g_sphere(0.018, 8, 6), CEN, (0, 0.115, 0), parent=g, ink=0)
PETALS = [obj('fx_petal', _ell(1.0, (0.035, 0.008, 0.022)), PET, parent=RG_, ink=0, shadow=False) for k in range(30)]
for k in range(70):
    obj('sleaf', _ell(1.0, (0.05, 0.006, 0.03)), LEAF, (RR_.uniform(-2.5, 2.5) + (0 if k < 40 else 0), 0.006, RR_.uniform(-8.8, -6.3) if k < 40 else RR_.uniform(-6, 3)), (0, RR_.uniform(0, 6), 0), RG_, ink=0)
# light from the hole, the hall fill, the star's glow
def _rl(kind, loc, e, col, size=1.0, rot=(0, 0, 0)):
    d = bpy.data.lights.new('rl', kind); d.energy = e; d.color = hexc(col)[:3]
    if kind == 'AREA': d.shape = 'DISK'; d.size = size
    elif kind == 'SPOT': d.spot_size = math.radians(40); d.spot_blend = 0.5
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new('rl', d); S.collection.objects.link(o); o.parent = RG_; o.location = loc; o.rotation_euler = rot; return o
_rl('AREA', (0, 7.5, 0), 1400, '#fff0c0', 2.4, (-P2, 0, 0))
RFILL = [_rl('POINT', (x, 3.5, z), e, c, 3.0) for x, z, e, c in ((-3, -6, 500, '#b48cff'), (3, -6, 500, '#b48cff'), (0, -1.5, 380, '#d0b0ff'), (-3, 2.5, 300, '#a080ff'), (3, 2.5, 300, '#a080ff'))]
STARG = make_save_star('rstar', parent=RG_); STARG.location = RU_SV
STARL = _rl('POINT', (RU_SV[0], RU_SV[1], RU_SV[2] + 0.25), 70, '#ffd84a', 0.15)
SHARDS = []
for k in range(14):
    bm_ = bmesh.new(); pts = [(0, 0.06), (0.03, -0.02), (-0.03, -0.03)]
    vs = [bm_.verts.new((x, y, -0.01)) for x, y in pts] + [bm_.verts.new((x, y, 0.01)) for x, y in pts]
    bm_.faces.new(vs[:3][::-1]); bm_.faces.new(vs[3:])
    for i in range(3): j = (i + 1) % 3; bm_.faces.new((vs[i], vs[j], vs[3 + j], vs[3 + i]))
    SHARDS.append(obj('fx_shard', bm_, mat_toon('#ffe040', 0.4, 0.2, emit='#ffd820', emit_s=2.0), parent=RG_, ink=0.002, shadow=False))
# the thrown hatchet (world prop under the set)
HATFLY = grp('rhatfly', parent=RG_)
_hatchet('rhf', HATFLY, mat_toon('#8a5a32', 0.85, 0.05), mat_toon('#9aa2aa', 0.3, 0.6, emit='#9aa2aa', emit_s=0.2), mat_toon('#2a1c12', 0.9, 0.02), mat_toon('#8a1018', 0.5, 0.15))
# ---- screen fade: a black plane just in front of the lens ----
FADEM = mat_fade('#000000'); FADE = obj('fx_fade', g_plane(4, 4), FADEM, (0, 0, -0.12), (0, 0, 0), cam, ink=0, shadow=False)
# ---- THE MOUNTAIN TOP ----
ROCK = mat_toon('#5c5a66', 0.95, 0.02); ROCKd = mat_toon('#45434e', 0.95, 0.02); GRASS = mat_toon('#2c3a30', 0.95, 0.02)
obj('sground', g_box(40, 0.1, 34), ROCK, (0, -0.05, 47), parent=RG_, ink=0)
for k in range(40):
    x = RR_.uniform(-12, 12); z = RR_.uniform(34, 60)
    if math.hypot(x, z - RU_HOLE[2]) < 2.2 or abs(x) < 1.0: continue
    s_ = RR_.uniform(0.2, 0.7); obj('mrock', g_sphere(s_, 7, 5), ROCKd if k % 2 else ROCK, (x, s_ * 0.3, z), (RR_.uniform(0, 1), RR_.uniform(0, 6), 0), RG_, ink=0.006).scale = (1.3, 0.6, 1.0)
for k in range(30): obj('sgrass', g_cone(0.08, 0.25, 5), GRASS, (RR_.uniform(-6, 6), 0.12, RR_.uniform(42, 56)), parent=RG_, ink=0.002)
obj('spath', g_box(1.4, 0.004, 16), mat_toon('#6a6672', 0.95, 0.02), (0.0, 0.002, 50), parent=RG_, ink=0)
# the hole: a black pit ringed with rocks and roots, golden flowers glowing far below
obj('shole', g_cyl(1.25, 1.25, 0.02, 32), mat_toon('#020104', 0.9, 0.0), (RU_HOLE[0], 0.012, RU_HOLE[2]), parent=RG_, ink=0)
obj('sholeg', g_cyl(0.35, 0.35, 0.01, 16), mat_emit('#f5c83a', 0.6), (RU_HOLE[0] + 0.1, 0.02, RU_HOLE[2] - 0.1), parent=RG_, ink=0, shadow=False)
for k in range(16):
    a = k * math.tau / 16 + RR_.uniform(-0.1, 0.1); s_ = RR_.uniform(0.18, 0.32)
    obj('srim', g_sphere(s_, 7, 5), ROCKd, (RU_HOLE[0] + 1.35 * math.cos(a), s_ * 0.3, RU_HOLE[2] + 1.35 * math.sin(a)), parent=RG_, ink=0.005).scale = (1.4, 0.55, 1.0)
PINEM = [mat_toon(c, 0.9, 0.03) for c in ('#1d2b24', '#223228', '#18241e')]; BARKM = mat_toon('#2e2219', 0.9, 0.03)
for k in range(34):
    x = RR_.uniform(-14, 14); z = RR_.uniform(53, 64) if abs(x) < 6 else RR_.uniform(40, 64)
    if abs(x) < 1.6 and z < 56: continue
    h = RR_.uniform(5, 9); T_ = grp('spine', (x, 0, z), parent=RG_)
    obj('sptr', g_cyl(0.12 * h / 7, 0.18 * h / 7, h * 0.5, 8), BARKM, (0, h * 0.25, 0), parent=T_, ink=0.006)
    for j in range(4): obj('spcn', g_cone((0.95 - 0.2 * j) * h / 5.5, h * 0.32, 10), PINEM[k % 3], (0, h * (0.32 + 0.16 * j), 0), parent=T_, ink=0.008)
obj('smoon', g_sphere(2.2, 20, 14), mat_emit('#f2f0e0', 2.0), (-14, 22, 80), parent=RG_, ink=0, shadow=False)
for k in range(60): obj('sstar', g_sphere(0.08, 6, 4), mat_emit('#ffffff', 3.0), (RR_.uniform(-50, 50), RR_.uniform(18, 50), RR_.uniform(85, 95)), parent=RG_, ink=0, shadow=False)
MOONL = _rl('SUN', (0, 30, 60), 0.0, '#a8bcff'); MOONL.rotation_euler = (math.radians(-140), math.radians(30), 0)
MFILL = [_rl('POINT', (x, 4, z), 0, '#9ab0ff', 4.0) for x, z in ((-4, 44), (4, 44), (0, 50))]
def anim_ruins(f):
    t = f / 30.0; mt = FXS.get('mount', 0)
    MOONL.data.energy = 1.6 if mt else 0.0
    for l_ in MFILL: l_.data.energy = 900 if mt else 0
    for l_ in RFILL: l_.data.energy = 0 if mt else l_.get('e0', None) or l_.data.energy
    sv = FXS.get('star', 1.0); gl = FXS.get('starglow', 0.0); cr = FXS.get('starcrack', 0.0); br = FXS.get('starbreak', -1.0)
    on = sv > 0.01 and br < 0
    for c_ in [STARG] + list(STARG.children_recursive): c_.hide_render = not on
    if on:
        s_ = (1.0 + 0.06 * math.sin(t * 4.0) + 0.5 * gl) * (1 + 0.15 * cr * math.sin(t * 60))
        STARG.scale = (s_, s_, s_); STARG.location = (RU_SV[0] + 0.02 * cr * math.sin(t * 70), RU_SV[1] + 0.05 * math.sin(t * 2.2), RU_SV[2])
        STARG.rotation_euler = (0, t * 1.2, 0.15 * math.sin(t * 1.7))
    STARL.data.energy = (90 + 260 * gl + 40 * math.sin(t * 4)) if on else (600 * max(0.0, 1 - br * 4) if br >= 0 else 0)
    for k, o_ in enumerate(SHARDS):
        if br < 0 or br > 1.4: o_.hide_render = True; continue
        rr = _rr.Random(300 + k); o_.hide_render = False; a = rr.uniform(0, 6.28); v = rr.uniform(1.2, 3.0); vy = rr.uniform(0.5, 2.5)
        y_ = max(0.02, RU_SV[1] + vy * br - 4.9 * br * br)
        o_.location = (RU_SV[0] + math.cos(a) * v * min(br, 0.9), y_, RU_SV[2] + math.sin(a) * v * min(br, 0.9) * 0.7 + 0.4 * br)
        o_.rotation_euler = (br * rr.uniform(-15, 15), br * rr.uniform(-15, 15), 0)
    pt = FXS.get('petals', -1.0)
    for k, o_ in enumerate(PETALS):
        if pt < 0 or pt > 2.2: o_.hide_render = True; continue
        rr = _rr.Random(700 + k); o_.hide_render = False; a = rr.uniform(0, 6.28); v = rr.uniform(0.4, 1.4)
        y_ = 0.1 + rr.uniform(1.0, 2.2) * min(pt, 0.5) - 0.6 * max(0.0, pt - 0.5) + 0.06 * math.sin(pt * 6 + k)
        o_.location = (math.cos(a) * v * min(pt, 1.2), max(0.02, y_), math.sin(a) * v * min(pt, 1.2)); o_.rotation_euler = (pt * 3 + k, pt * 2, 0)
    for g, x, z in FLW:   # the flowers sway (and flatten where Jason landed)
        fl = FXS.get('flat', 0.0) * max(0.0, 1 - math.hypot(x, z) / 0.7)
        g.rotation_euler = (0.08 * math.sin(t * 1.3 + x * 3) + 1.2 * fl, 0, 0.08 * math.sin(t * 1.1 + z * 3))
    hf = FXS.get('hatfly')
    for c_ in [HATFLY] + list(HATFLY.children_recursive): c_.hide_render = hf is None
    if hf: HATFLY.location = tuple(hf['pos']); HATFLY.rotation_mode = 'XYZ'; HATFLY.rotation_euler = tuple(math.radians(v) for v in hf['rot'])
    bk = FXS.get('black', 0.0); set_alpha(FADEM, bk); FADE.hide_render = bk < 0.005
    bl = FXS.get('blood')
    if bl: _flyers(BDROP, bl['pos'], bl['t'], 11 + int(bl.get('seed', 0)), bl.get('spd', 2.4), 6.0, tuple(bl.get('out', (0, 0, 0))))
    else:
        for o_ in BDROP: o_.hide_render = True
    anim_pool(f)
for l_ in RFILL: l_['e0'] = l_.data.energy
ANIM['ruins'] = anim_ruins; ANIM['mount'] = anim_ruins
SET_HAZE['ruins'] = (0.01, '#9a70ff'); SET_HAZE['mount'] = (0.008, '#6f8cff')
for tx, w, h in (('name_chara', 1.6, 0.4), ('tag_greet', 1.6, 0.32), ('tag_999', 1.0, 0.33), ('tag_load', 1.6, 0.4), ('tag_saved', 1.6, 0.4), ('tag_x50', 1.0, 0.4),
                 ('tag_x100', 1.0, 0.33), ('tag_forever', 1.6, 0.37), ('tag_noload', 1.6, 0.37), ('tag_noreset', 1.6, 0.34), ('tag_det', 1.6, 0.26), ('tag_40', 1.6, 0.27),
                 ('tag_beat', 1.6, 0.26), ('tag_comment', 1.6, 0.27), ('tag_ug', 1.6, 0.26), ('tag_holes', 1.6, 0.27), ('fx_haha', 1.0, 1.0), ('fx_shatter', 1.0, 1.0),
                 ('fx_whoosh', 1.0, 1.0), ('fx_roll', 1.0, 1.0), ('fx_thunk', 1.0, 1.0)):
    if tx in HCARDS: continue
    G = grp('card_' + tx, (0, 0, 0)); obj('cardp_' + tx, g_plane(w, h), mat_tex(tx, alpha=True, unlit=True), (0, 0, 0), parent=G, ink=0, shadow=False); HCARDS[tx] = G
