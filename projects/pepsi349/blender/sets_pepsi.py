# Pepsi 349 sets (replaces blender/parts/d_sets_example.py via `python build.py --sets projects/pepsi349/blender/sets_pepsi.py`).
# Coordinates: three.js Y-up metres under ROOT. One group per set at its own X offset:
# street 0 (+ street_night), studio 120, office 240 (+ office_night), factory 360, court 480, home 600 (+ home_night).
SETS = {}; SET_X = {}; SET_LOOK = {}; ANIM = {}
RNG = random.Random(349)

# ---------- helpers ----------
def lathe(prof, seg=32, caps=True):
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
    bm = bmesh.new()
    for p0, p1 in segs:
        a, b = Vector(p0), Vector(p1); d = (b - a).normalized()
        up = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0)); n1 = d.cross(up).normalized(); n2 = d.cross(n1)
        R_ = [[bm.verts.new(p + (n1 * math.cos(j / seg * 6.283 + 0.785) + n2 * math.sin(j / seg * 6.283 + 0.785)) * r) for j in range(seg)] for p in (a, b)]
        for j in range(seg): bm.faces.new([R_[0][j], R_[1][j], R_[1][(j + 1) % seg], R_[0][(j + 1) % seg]])
        bm.faces.new(list(reversed(R_[0]))); bm.faces.new(R_[1])
    return bm
def merged(name, parts, mat, parent, ink=0.01):
    bm = bmesh.new()
    for b, (x, y, z) in parts:
        bmesh.ops.translate(b, vec=(x, y, z), verts=b.verts); me = bpy.data.meshes.new('t'); b.to_mesh(me); b.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    return obj(name, bm, mat, parent=parent, ink=ink)
def panel(name, w, h, loc, rot=(0, 0, 0), parent=None, unlit=True, frame='#3a2a22', fd=0.05):
    """textured board with a thin inked backing"""
    g_ = grp('pn_' + name, loc, rot, parent)
    obj('face', g_plane(w, h), mat_tex(name, unlit=unlit), (0, 0, fd / 2 + 0.003), parent=g_, ink=0)
    if frame: obj('back', g_box(w + 0.06, h + 0.06, fd), mat_toon(frame), parent=g_, ink=0.006)
    return g_
def M_smooth(x): x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10)
def capmesh(r=0.1, h=0.03):
    """crimped bottle cap: 21-sided short cylinder whose top cap carries the face texture (material 1)"""
    bm = g_cyl(r, r * 1.04, h, 21)
    return bm
def make_cap(name, parent, tex, r=0.1, loc=(0, 0, 0), rot=(0, 0, 0), share=None):
    o = obj(name, capmesh(r), [mat_toon('#b9bdc4', 0.3, 0.6), mat_tex(tex, rough=0.35)], loc, rot, parent, ink=0.004, share=share)
    me = o.data
    if not me.get('uvfix'):
        uvl = me.uv_layers.active or me.uv_layers.new()
        for p in me.polygons:
            p.material_index = 1 if p.normal.y > 0.9 else 0
            if p.normal.y > 0.9:
                for li in p.loop_indices: v = me.vertices[me.loops[li].vertex_index].co; uvl.data[li].uv = (0.5 + v.x / (2.2 * r), 0.5 - v.z / (2.2 * r))
        me['uvfix'] = 1
    return o
def lens_fade(loc, size, sx=0.0):
    """1 = fully visible, 0 = hidden when the camera is inside / right next to a transparent FX object"""
    c = FXS.get('_cam')
    if not c: return 1.0
    d = math.dist((c[0] - sx, c[1], c[2]), loc)
    return clamp((d - size * 0.8) / (size * 1.2 + 0.3))
def fire_puffs(lst, base, f, h=2.2, spread=0.8, k=0.0):
    for i, p in enumerate(lst):
        o = p['o']; u = ((f * 0.045 + p['r'][0]) % 1.0)
        o.hide_render = False
        o.location = (base[0] + (p['r'][1] - 0.5) * spread * (1 - u * 0.5), base[1] + u * h, base[2] + (p['r'][2] - 0.5) * spread)
        s = (0.35 + 0.5 * math.sin(u * math.pi)) * (1 + k); o.scale = (s, s * 1.3, s)
        set_alpha(p['m'], 0.8 * (1 - u))

SKYDAY = '#8fd0f5'
# ================================================================== STREET (Manila, hot noon / night) ==================================================================
SET_X['street'] = 0; ST = grp('set_street', (0, 0, 0)); SETS['street'] = ST
SET_LOOK['street'] = ('#9fd8ff', 1.0, 3.2, (1.0, 0.94, 0.82))                   # hot tropical noon
SETS['street_night'] = ST; SET_X['street_night'] = 0
SET_LOOK['street_night'] = ('#2a3c78', 1.0, 0.45, (0.6, 0.7, 1.0))
obj('road', g_plane(120, 7.2), mat_tex('asphalt', rep=(14, 1)), (0, 0, 0), (-P2, 0, 0), ST, ink=0)
for z in (-4.6, 4.6):
    obj('walk', g_box(120, 0.15, 2.0), mat_toon('#b9b2a4'), (0, 0.075, z), parent=ST, ink=0.006)
    obj('walktop', g_plane(120, 2.0), mat_tex('pavement', rep=(60, 1), rough=0.9), (0, 0.1515, z), (-P2, 0, 0), ST, ink=0)
    obj('curb', g_box(120, 0.18, 0.16), mat_toon('#d8d2c4'), (0, 0.09, z - math.copysign(1.0, z)), parent=ST, ink=0.006)
obj('gutter', g_box(120, 0.02, 0.22), mat_toon('#3c4a52', 0.15, 0.6), (0, 0.012, -3.45), parent=ST, ink=0)          # wet gutter strip
GRATE = grp('grate', (-5.2, 0.026, -3.45), parent=ST)
obj('gr', beams([((-0.35, 0, z_), (0.35, 0, z_)) for z_ in (-0.09, -0.03, 0.03, 0.09)] + [((x_, 0, -0.11), (x_, 0, 0.11)) for x_ in (-0.35, 0.35)], 0.018), mat_toon('#2b2a2e'), parent=GRATE, ink=0.002)
WALLS = mat_tex('walls', rep=(2, 2), rough=0.9)
HOUSECOLS = ['#e8c26a', '#e7a08a', '#9fc7b4', '#f2d6a8', '#c9a3c9', '#a9d0e0', '#f0b6a0']
LITWIN = []
def house(parent, x, z, w, floors, col, face=1, seed=0, open_front=False, laundry=False):
    rr = random.Random(seed); fh = 2.9; h = floors * fh + 0.4
    b_ = grp('house', (x, 0, z), (0, 0 if face > 0 else math.pi, 0), parent)
    if open_front:   # ground floor is the store opening: build only the upper floors + side piers
        obj('upper', g_box(w, h - fh, 5), mat_toon(col, 0.85), (0, fh + (h - fh) / 2, -2.5), parent=b_, ink=0.012)
        for s_ in (-1, 1): obj('pier', g_box(1.2, fh, 5), mat_toon(col, 0.85), (s_ * (w / 2 - 0.6), fh / 2, -2.5), parent=b_, ink=0.01)
        obj('back', g_box(w, fh, 0.2), WALLS, (0, fh / 2, -3.2), parent=b_, ink=0.006)
    else:
        obj('wall', g_box(w, h, 5), mat_toon(col, 0.85), (0, h / 2, -2.5), parent=b_, ink=0.012)
    obj('roof', g_box(w + 0.5, 0.12, 5.6), mat_toon('#8a8f98', 0.4, 0.5), (0, h + 0.35, -2.6), (0.12, 0, 0), b_, ink=0.008)   # corrugated tin roof
    for k in range(int(w / 0.35)): obj('rib', g_box(0.04, 0.05, 5.6), mat_toon('#6b707a'), (-w / 2 + 0.2 + k * 0.35, h + 0.43, -2.6), (0.12, 0, 0), b_, ink=0)
    for fl in range(1 if open_front else 0, floors):
        ncol = max(1, int(w / 2.2))
        for c in range(ncol):
            wx = -w / 2 + (c + 0.5) * w / ncol; wy = fl * fh + 1.55
            if fl == 0 and c == ncol // 2:
                obj('door', g_box(1.0, 2.1, 0.08), mat_toon(rr.choice(['#5a3420', '#2f5a3a', '#7a2a2a'])), (wx, 1.05, 0.04), parent=b_, ink=0.006); continue
            lit = rr.random() < 0.5
            gm = mat_emit(rr.choice(['#ffd98a', '#ffe9b8', '#ffc670']), 1.4) if lit else mat_toon('#3a4a6a', 0.15, 0.7)
            gl = obj('glass', g_plane(1.0, 1.1), gm, (wx, wy, 0.02), parent=b_, ink=0, shadow=False)
            if lit: LITWIN.append(gl)
            obj('shut', beams([((wx - 0.55, wy - 0.58, 0.06), (wx + 0.55, wy - 0.58, 0.06)), ((wx - 0.55, wy + 0.58, 0.06), (wx + 0.55, wy + 0.58, 0.06)),
                               ((wx - 0.55, wy - 0.58, 0.06), (wx - 0.55, wy + 0.58, 0.06)), ((wx + 0.55, wy - 0.58, 0.06), (wx + 0.55, wy + 0.58, 0.06)), ((wx, wy - 0.58, 0.06), (wx, wy + 0.58, 0.06))], 0.035), mat_toon('#f4ede0'), parent=b_, ink=0.003)
            if fl >= 1 and rr.random() < 0.5:
                obj('grill', beams([((wx - 0.6, wy - 0.7, 0.3), (wx + 0.6, wy - 0.7, 0.3)), ((wx - 0.6, wy - 0.15, 0.3), (wx + 0.6, wy - 0.15, 0.3))] + [((wx - 0.6 + i * 0.2, wy - 0.7, 0.3), (wx - 0.6 + i * 0.2, wy - 0.15, 0.3)) for i in range(7)], 0.015), mat_toon('#2b2a2e'), parent=b_, ink=0.002)
                obj('ledge', g_box(1.3, 0.08, 0.4), mat_toon('#d8cfbf'), (wx, wy - 0.72, 0.18), parent=b_, ink=0.003)
                if rr.random() < 0.6: obj('pot', g_cyl(0.12, 0.09, 0.2, 10), mat_toon('#b5523e'), (wx + 0.35, wy - 0.58, 0.2), parent=b_, ink=0.003); obj('leaf', g_sphere(0.16, 10, 8), mat_toon('#3aa05a'), (wx + 0.35, wy - 0.38, 0.2), parent=b_, ink=0.003, smooth=True)
    obj('ac', g_box(0.6, 0.4, 0.4), mat_toon('#e9e4d6'), (w / 2 - 0.6, fh + 0.5, 0.2), parent=b_, ink=0.004)
    return b_
# back row (store in the middle) and front row
xs = -42.0; i = 0; STOREX = None
while xs < 44:
    w_ = [6.5, 7.0, 5.5, 7.5][i % 4]
    if abs(xs + w_ / 2 - 0.0) < 3.5 and STOREX is None: w_ = 7.0; STOREX = xs + w_ / 2
    house(ST, xs + w_ / 2, -5.6, w_, 2 + (i % 2), HOUSECOLS[i % len(HOUSECOLS)], 1, seed=i, open_front=(STOREX == xs + w_ / 2)); xs += w_ + 0.15; i += 1
xs = -42.0; i = 0
while xs < 44:
    w_ = [7.0, 6.0, 8.0][i % 3]
    house(ST, xs + w_ / 2, 5.6, w_, 2 + ((i + 1) % 2), HOUSECOLS[(i + 3) % len(HOUSECOLS)], -1, seed=100 + i); xs += w_ + 0.15; i += 1
# ---- Aling Rosa's sari-sari store (ground floor of the store house, front at z=-5.6)
SX = STOREX; RS = grp('store', (SX, 0, -5.6), parent=ST)
obj('floor', g_plane(6.0, 3.2), mat_toon('#a8735a'), (0, 0.16, -1.6), (-P2, 0, 0), RS, ink=0)
obj('counter', g_box(4.2, 1.0, 0.5), mat_tex('wood', rep=(3, 1)), (0, 0.5, -0.3), parent=RS, ink=0.01)
obj('ctop', g_box(4.3, 0.06, 0.58), mat_toon('#d8c4a0'), (0, 1.02, -0.3), parent=RS, ink=0.004)
obj('grille', beams([((-2.1 + k * 0.22, 1.05, -0.05), (-2.1 + k * 0.22, 2.75, -0.05)) for k in range(6)] + [((-2.1, 1.9, -0.05), (-1.0, 1.9, -0.05))], 0.015), mat_toon('#3f6f8f'), parent=RS, ink=0.002)
for k in range(3):
    obj('shelf', g_box(4.4, 0.05, 0.4), mat_toon('#8a5634'), (0, 0.9 + k * 0.6, -2.95), parent=RS, ink=0.004)
    obj('goods', g_plane(4.2, 0.5), mat_tex('snacks', rep=(4, 1)), (0, 1.17 + k * 0.6, -2.9), parent=RS, ink=0)
for k in range(10):   # hanging snack strips
    obj('strip', g_plane(0.18, 0.9), mat_tex('snacks', rep=(0.35, 1.6)), (-1.7 + k * 0.38, 2.3, -0.15), parent=RS, ink=0.002)
obj('sign', g_plane(5.6, 1.1), mat_tex('sign_store', unlit=True), (0.3, 3.35, 0.12), parent=RS, ink=0)
obj('signb', g_box(5.7, 1.2, 0.08), mat_toon('#4a4038'), (0.3, 3.35, 0.06), parent=RS, ink=0.006)
obj('awning', g_box(6.6, 0.08, 1.4), mat_toon('#3aa05a'), (0.3, 2.85, 0.6), (0.3, 0, 0), RS, ink=0.006)
for k in range(11): obj('astripe', g_box(0.3, 0.09, 1.41), mat_toon('#f4efe2'), (-2.7 + k * 0.6, 2.85, 0.6), (0.3, 0, 0), RS, ink=0)
POSTER = obj('poster', g_plane(1.1, 1.5), mat_tex('poster_fever', unlit=True), (-2.9, 1.75, 0.02), parent=RS, ink=0.004)
# TV on a bracket inside the opening (screen faces the street)
TVG = grp('tv', (1.4, 1.95, -0.45), parent=RS)
obj('tvbox', g_rbox(0.95, 0.75, 0.6, 0.06, 2), mat_toon('#5a4a3a'), (0, 0, -0.3), parent=TVG, ink=0.008)
TVDAY = obj('scr', g_plane(0.72, 0.54), mat_tex('tv_day', unlit=True), (-0.06, 0, 0.005), parent=TVG, ink=0, shadow=False)
TVWAIT = obj('scrw', g_plane(0.72, 0.54), mat_tex('tv_wait', unlit=True), (-0.06, 0, 0.0055), parent=TVG, ink=0, shadow=False)
TV349 = obj('scr349', g_plane(0.72, 0.54), mat_emit('#ffffff', 0.01), (-0.06, 0, 0.006), parent=TVG, ink=0, shadow=False)
TV349.data.materials[0] = mat_tex('tv_349', unlit=True)
for k in range(2): obj('knob', g_cyl(0.03, 0.03, 0.03, 10), mat_toon('#c9ccd2'), (0.37, 0.1 - k * 0.14, 0.01), (P2, 0, 0), TVG, ink=0.002)
obj('ant', beams([((0, 0.37, -0.3), (-0.25, 0.75, -0.3)), ((0, 0.37, -0.3), (0.28, 0.72, -0.3))], 0.008), mat_toon('#c9ccd2'), parent=TVG, ink=0)
TVLIGHT = lamp(TVG, 0, 0, 0.8, energy=0, col=(0.6, 0.75, 1.0), r=0.4)
CALS = obj('calmay', g_plane(0.42, 0.52), mat_tex('cal_may25', unlit=True), (0.9, 2.6, -3.08), parent=RS, ink=0.003)
# fridge cooler on the pavement, glass door, red-cap bottles + ONE blue bottle
CO = grp('cooler', (2.9, 0.15, 0.45), parent=RS)
obj('cbody', g_rbox(0.95, 1.85, 0.7, 0.05, 2), mat_toon('#d0302a'), (0, 0.925, 0), parent=CO, ink=0.01)
obj('cin', g_box(0.8, 1.55, 0.05), mat_toon('#e9eef2'), (0, 1.0, -0.28), parent=CO, ink=0)
obj('chandle', g_box(0.04, 0.6, 0.06), mat_toon('#c9ccd2', 0.3, 0.6), (0.36, 1.1, 0.4), parent=CO, ink=0.002)
BOTM = mat_toon('#3a2420', 0.2, 0.6); REDC = mat_toon('#d0302a', 0.4); BLUC = mat_toon('#1f4fa8', 0.4)
bot_parts_r = []; bot_parts_c = []
for row in range(3):
    obj('cshelf', g_box(0.8, 0.03, 0.5), mat_toon('#c9ccd2'), (0, 0.35 + row * 0.48, -0.02), parent=CO, ink=0)
    for k in range(5):
        if row == 1 and k == 2: continue   # the gap where the blue bottle sits
        bx, by = -0.3 + k * 0.15, 0.37 + row * 0.48
        bot_parts_r.append((lathe([(0.045, 0), (0.045, 0.2), (0.02, 0.3), (0.018, 0.36)], 10), (bx, by, 0.05)))
        bot_parts_c.append((g_cyl(0.022, 0.022, 0.02, 10), (bx, by + 0.37, 0.05)))
merged('cbots', bot_parts_r, BOTM, CO, ink=0.002); merged('ccaps', bot_parts_c, REDC, CO, ink=0)
BLUEB = grp('bluebottle', (0, 0.85, 0.05), parent=CO)
obj('bb', lathe([(0.045, 0), (0.045, 0.2), (0.02, 0.3), (0.018, 0.36)], 12), BOTM, parent=BLUEB, ink=0.003)
obj('bbl', g_cyl(0.047, 0.047, 0.08, 12), BLUC, (0, 0.1, 0), parent=BLUEB, ink=0)
obj('bbc', g_cyl(0.022, 0.022, 0.02, 10), BLUC, (0, 0.37, 0), parent=BLUEB, ink=0)
DUSTM = mat_fade('#cbbfa8'); set_alpha(DUSTM, 0.0)
obj('dust', g_box(0.12, 0.01, 0.1), DUSTM, (0, 0.38, 0), parent=BLUEB, ink=0)
# red crates crushing a blue crate (the market-share gag), next to the cooler
CR = grp('crates', (2.05, 0.15, 0.55), parent=RS)
def bcrate(parent, loc, tex, sy=1.0):
    c_ = grp('cr', loc, parent=parent)
    obj('box', g_box(0.55, 0.3 * sy, 0.4), mat_toon('#7a2a2a' if tex == 'crate_red' else '#163a80'), (0, 0.15 * sy, 0), parent=c_, ink=0.006)
    obj('lab', g_plane(0.5, 0.24 * sy), mat_tex(tex, unlit=True), (0, 0.15 * sy, 0.205), parent=c_, ink=0)
    return c_
bcrate(CR, (0, 0, 0), 'crate_blue', 0.45)
for k in range(5): bcrate(CR, (0.02 * (k % 2), 0.135 + k * 0.3, 0), 'crate_red')
# bench, two bins (Lola's "jewelry store"), power poles + wires, chickens, laundry
BEN = grp('bench', (SX + 4.0, 0.15, -4.95), parent=ST)
obj('seat', g_box(1.6, 0.06, 0.4), mat_tex('wood'), (0, 0.45, 0), parent=BEN, ink=0.004)
for s_ in (-1, 1): obj('bl', g_box(0.06, 0.45, 0.36), mat_toon('#4a3020'), (s_ * 0.7, 0.22, 0), parent=BEN, ink=0.003)
BINS = []
for k in range(2):
    bn = grp('bin', (SX + 5.6 + k * 0.85, 0.15, -4.95), parent=ST)
    obj('drum', g_cyl(0.33, 0.33, 0.9, 18), mat_toon(['#3f6f8f', '#5d7a4a'][k], 0.5), (0, 0.45, 0), parent=bn, ink=0.008, smooth=True)
    for y_ in (0.2, 0.7): obj('hoop', g_torus(0.335, 0.02, 24, 6), mat_toon('#2c2a33'), (0, y_, 0), (P2, 0, 0), bn, ink=0)
    for j in range(6): obj('junk', g_box(0.18, 0.05, 0.14), mat_toon(['#f1ecdf', '#c98a3e', '#d0302a', '#3aa05a', '#f1ecdf', '#2f8fd0'][j]), ((RNG.random() - 0.5) * 0.4, 0.92 + RNG.random() * 0.1, (RNG.random() - 0.5) * 0.4), (RNG.random(), RNG.random() * 3, 0.3), bn, ink=0.002)
    BINS.append(bn)
for j in range(5): obj('litter', g_box(0.16, 0.03, 0.12), mat_toon(['#f1ecdf', '#c98a3e', '#d0302a', '#2f8fd0', '#f1ecdf'][j]), (SX + 5.2 + j * 0.35, 0.17, -4.3 + (j % 2) * 0.2), (0, j, 0), ST, ink=0.002)
for x in (-16, -8, 10.5, 18.5):
    pp = grp('pole', (x, 0.15, -3.85), parent=ST)
    obj('post', g_cyl(0.11, 0.14, 8.0, 10), mat_toon('#7a6a5a'), (0, 4.0, 0), parent=pp, ink=0.006)
    obj('xarm', g_box(1.8, 0.12, 0.12), mat_toon('#5a4a3a'), (0, 7.5, 0), parent=pp, ink=0.004)
    obj('tf', g_cyl(0.28, 0.28, 0.7, 12), mat_toon('#8a8f98', 0.4, 0.5), (0.4, 6.8, 0.2), parent=pp, ink=0.004)
def sag(p0, p1, d=0.6, n=10): return [(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t - d * math.sin(math.pi * t), p0[2] + (p1[2] - p0[2]) * t) for t in [i / n for i in range(n + 1)]]
for k, x in enumerate((-16, -8, 10.5)):
    for dx in (-0.8, 0.0, 0.8): obj('wire', g_tube(sag((x + dx, 7.65, -3.85), (x + 8 + dx, 7.65, -3.85), 0.5), 0.015, 4), mat_toon('#1c1a1e'), parent=ST, ink=0)
    obj('drop', g_tube(sag((x + 0.8, 7.3, -3.85), (x + 2.5, 5.4, -5.6), 0.4, 6), 0.012, 4), mat_toon('#1c1a1e'), parent=ST, ink=0)
LAUND = []
for k, (x0, x1) in enumerate(((SX - 3.2, SX - 0.6), (SX + 6.5, SX + 9.0), (SX - 10.0, SX - 7.5))):
    obj('line', g_tube(sag((x0, 4.6, -5.1), (x1, 4.6, -5.1), 0.15, 6), 0.008, 4), mat_toon('#e9e4d6'), parent=ST, ink=0)
    for j in range(4):
        t_ = 0.15 + j * 0.23; lg = grp('cloth', (x0 + (x1 - x0) * t_, 4.6 - 0.15 * math.sin(math.pi * t_), -5.1), parent=ST)
        obj('c', g_plane(0.42, 0.55), mat_toon(['#e0607a', '#2f8fd0', '#f2c94a', '#f4efe2', '#3aa05a'][(j + k) % 5], 0.9), (0, -0.28, 0), parent=lg, ink=0.002)
        LAUND.append((lg, j + k * 4))
CHICK = []
for k in range(3):
    ch = grp('chick', (SX - 6.2 + k * 0.7, 0.15, -4.3 + (k % 2) * 0.3), (0, k * 1.3, 0), ST)
    obj('cb', g_sphere(0.13, 12, 8), mat_toon(['#f4efe2', '#c98a3e', '#7a4a2a'][k]), (0, 0.18, 0), parent=ch, ink=0.004, smooth=True).scale = (1.3, 1.0, 0.9)
    hd = grp('ch', (0.13, 0.28, 0), parent=ch)
    obj('chh', g_sphere(0.07, 10, 8), mat_toon(['#f4efe2', '#c98a3e', '#7a4a2a'][k]), parent=hd, ink=0.003, smooth=True)
    obj('comb', g_sphere(0.03, 8, 6), mat_toon('#d0302a'), (0, 0.06, 0), parent=hd, ink=0.002, smooth=True)
    obj('beak', g_cone(0.025, 0.06, 8), mat_toon('#f2b13a'), (0.07, 0, 0), (0, 0, -P2), hd, ink=0.002)
    for s_ in (-1, 1): obj('leg', g_cyl(0.01, 0.01, 0.1, 5), mat_toon('#f2b13a'), (0, 0.05, s_ * 0.04), parent=ch, ink=0)
    CHICK.append(hd)
# fiesta bunting (banderitas) across the street + potted plants along the pavements
BUNT = []
BCOL = ['#e8403a', '#f4c430', '#2f8fd0', '#3aa05a', '#f4f1e8', '#e0607a']
for bx in (-12.0, -4.0, 6.5, 13.5):
    pts = sag((bx, 5.3, -5.5), (bx + 1.2, 5.3, 5.2), 0.7, 12)
    obj('bstr', g_tube(pts, 0.012, 4), mat_toon('#2c2a33'), parent=ST, ink=0)
    for k in range(1, 22):
        t = k / 22; x_ = bx + 1.2 * t; y_ = 5.3 - 0.7 * math.sin(math.pi * t); z_ = -5.5 + 10.7 * t
        fg = grp('flag', (x_, y_, z_), parent=ST)
        fl = obj('fl', g_cone(0.16, 0.32, 3), mat_toon(BCOL[(k + int(bx)) % 6], 0.7), (0, -0.16, 0), (math.pi, 0, 0), fg, ink=0.002, share='flag%d' % ((k + int(bx)) % 6))
        fl.scale = (1.0, 1.0, 0.12); BUNT.append((fg, k * 0.7 + bx))
for px in (-15.0, -9.6, -6.8, 9.3, 12.2, 17.2):
    pg_ = grp('ppot', (px, 0.15, -5.25), parent=ST)
    obj('pot', g_cyl(0.2, 0.15, 0.32, 12), mat_toon(['#b5523e', '#c98a3e', '#5d7a4a'][int(px) % 3]), (0, 0.16, 0), parent=pg_, ink=0.004)
    for k in range(5): obj('leaf', g_sphere(0.22, 8, 6), mat_toon(['#3aa05a', '#2f8a4a'][k % 2]), (math.cos(k * 1.3) * 0.12, 0.45 + k * 0.08, math.sin(k * 1.9) * 0.1), parent=pg_, ink=0.003, smooth=True, share='pleaf%d' % (k % 2)).scale = (0.5, 1.0, 0.3)
# street lamps (lit at night)
SLAMPS = []
for x in (-12, -4, 4, 12):
    lp = grp('slamp', (x, 0.15, 3.9), parent=ST)
    obj('post', g_cyl(0.06, 0.08, 4.6, 8), mat_toon('#2b2a33'), (0, 2.3, 0), parent=lp, ink=0.005)
    obj('arm', g_box(1.2, 0.07, 0.07), mat_toon('#2b2a33'), (0, 4.55, -0.55), (0, P2, 0), lp, ink=0.003)
    obj('head', g_box(0.45, 0.12, 0.25), mat_toon('#2b2a33'), (0, 4.5, -1.1), parent=lp, ink=0.003)
    gl_ = obj('bulb', g_box(0.38, 0.04, 0.2), mat_emit('#ffcf7a', 0.4), (0, 4.43, -1.1), parent=lp, ink=0, shadow=False)
    SLAMPS.append((gl_, lamp(lp, 0, 4.2, -1.1, energy=0, col=(1.0, 0.75, 0.45), r=0.5)))
# vehicles: jeepney, big red rival truck, small blue truck (the one that burns at night)
def truck(name, parent, L, H, W, body, tex, cab='#e9e4d6'):
    t_ = grp(name, (0, 0, 0), parent=parent)
    obj('box', g_rbox(L * 0.7, H, W, 0.06, 2), mat_toon(body), (-L * 0.15, 0.45 + H / 2, 0), parent=t_, ink=0.012)
    for s_ in (-1, 1): obj('side', g_plane(L * 0.68, H * 0.9), mat_tex(tex), (-L * 0.15, 0.45 + H / 2, s_ * (W / 2 + 0.005)), (0, 0 if s_ > 0 else math.pi, 0), t_, ink=0)
    obj('cab', g_rbox(L * 0.28, H * 0.7, W * 0.95, 0.12, 3, top_x=0.8), mat_toon(body), (L * 0.36, 0.45 + H * 0.35, 0), parent=t_, ink=0.01)
    obj('wind', g_box(0.04, H * 0.3, W * 0.8), mat_toon('#8fd0f5', 0.1, 0.8), (L * 0.5 + 0.01, 0.45 + H * 0.5, 0), (0, 0, -0.2), t_, ink=0)
    obj('bump', g_box(0.1, 0.2, W), mat_toon('#c9ccd2', 0.3, 0.6), (L * 0.5 + 0.05, 0.5, 0), parent=t_, ink=0.004)
    for wx in (-L * 0.35, L * 0.32):
        for s_ in (-1, 1): tire(t_, (wx, 0.4, s_ * (W / 2 - 0.05)), 0.4, False)
    return t_
JEEP = grp('jeepney', (0, 0, 1.6), parent=ST)
obj('jbody', g_rbox(4.6, 1.5, 1.8, 0.08, 2), mat_toon('#e9e4d6'), (-0.3, 1.25, 0), parent=JEEP, ink=0.012)
for s_ in (-1, 1): obj('jside', g_plane(4.4, 0.9), mat_tex('jeep'), (-0.3, 1.0, s_ * 0.905), (0, 0 if s_ > 0 else math.pi, 0), JEEP, ink=0)
obj('jroof', g_box(4.9, 0.12, 2.0), mat_toon('#c9ccd2', 0.3, 0.6), (-0.3, 2.05, 0), parent=JEEP, ink=0.006)
obj('jhood', g_rbox(1.2, 0.7, 1.6, 0.1, 2), mat_toon('#c9ccd2', 0.3, 0.6), (2.5, 0.85, 0), parent=JEEP, ink=0.008)
obj('jhorse', g_cone(0.08, 0.35, 8), mat_toon('#d9a83a', 0.3, 0.6), (3.05, 1.35, 0), (0, 0, -P2), JEEP, ink=0.003)
for wx in (-1.8, 2.3):
    for s_ in (-1, 1): tire(JEEP, (wx, 0.4, s_ * 0.85), 0.4, False)
REDT = truck('redtruck', ST, 7.5, 2.2, 2.3, '#c62b2b', 'truck_red')
BLUET = truck('bluetruck', ST, 3.6, 1.3, 1.6, '#1f4fa8', 'truck_blue')
BURNT = truck('burnttruck', ST, 4.2, 1.6, 1.8, '#1f4fa8', 'truck_blue')
BURNT.location = (-14.0, 0, 0.5); BURNT.rotation_euler = (0, 0.35, 0.04)
FIREM = [mat_fade('#ff8a2a', emit=True) for _ in range(10)]
FIRE = [{'o': obj('flame', g_cone(0.4, 1.1, 10), FIREM[i], parent=ST, ink=0, shadow=False), 'm': FIREM[i], 'r': [R(), R(), R()]} for i in range(10)]
FIRELIGHT = lamp(ST, -14, 2.2, 1.6, energy=0, col=(1.0, 0.55, 0.2), r=1.0)
# the vigil: a dropped placard and a candle on the pavement
VIG = grp('vigil', (-11.5, 0.15, -4.25), parent=ST)
obj('plc', g_plane(0.7, 0.45), mat_tex('placard', unlit=True), (0.1, 0.02, 0), (-P2 + 0.08, 0.5, 0), VIG, ink=0.003)
obj('stick', g_box(0.04, 0.03, 0.9), mat_toon('#7a5a3a'), (0.1, 0.02, 0.6), (0, 0.5, 0), VIG, ink=0.002)
obj('candle', g_cyl(0.04, 0.04, 0.18, 12), mat_toon('#f4efe2'), (-0.35, 0.09, 0.15), parent=VIG, ink=0.003)
CFLAME = obj('cflame', g_sphere(0.03, 10, 8), mat_emit('#ffcf5a', 2.0), (-0.35, 0.22, 0.15), parent=VIG, ink=0, shadow=False)
CFLAME.scale = (0.8, 1.6, 0.8)
CANDLEL = lamp(VIG, -0.35, 0.4, 0.3, energy=0, col=(1.0, 0.7, 0.35), r=0.1)
# CLAIMS booth (the 500-peso queue)
CB_ = grp('claimsbooth', (14.5, 0.15, -5.0), parent=ST)
obj('kiosk', g_rbox(2.4, 2.2, 1.4, 0.05, 2), mat_toon('#1f4fa8'), (0, 1.1, 0), parent=CB_, ink=0.01)
obj('kwin', g_plane(1.6, 0.8), mat_toon('#e9eef2'), (0, 1.4, 0.705), parent=CB_, ink=0)
obj('ksign', g_plane(2.6, 0.7), mat_tex('claims', unlit=True), (0, 2.55, 0.72), parent=CB_, ink=0)
obj('kback', g_box(2.7, 0.8, 0.06), mat_toon('#2b2a33'), (0, 2.55, 0.68), parent=CB_, ink=0.004)
obj('rope', g_tube([(x_, 0.9, 0.9) for x_ in (-1.2, -3, -5, -7)], 0.02, 5), mat_toon('#d0302a'), parent=CB_, ink=0)
for x_ in (-1.2, -3, -5, -7): obj('stanchion', g_cyl(0.03, 0.03, 0.9, 8), mat_toon('#c9ccd2', 0.3, 0.6), (x_, 0.45, 0.9), parent=CB_, ink=0.002)
# the city behind (for the crane-up "next street / whole city"): blocks with windows
CITYGLOW = []
for row, zc in enumerate((-16, -26, -38)):
    for k in range(18):
        x = -50 + k * 6 + (row * 2.3) % 6; w_ = 4 + (k * 7 % 3); h_ = 3 + ((k * 13 + row * 5) % 5) * (1.0 + row * 0.6)
        obj('blk', g_box(w_, h_, 5), mat_toon(HOUSECOLS[(k + row) % 7], 0.9), (x, h_ / 2, zc), parent=ST, ink=0.008)
        obj('broof', g_box(w_ + 0.4, 0.12, 5.4), mat_toon('#8a8f98', 0.4, 0.5), (x, h_ + 0.1, zc), parent=ST, ink=0.004)
        for j in range(3):
            gl = obj('bw', g_plane(0.8, 0.8), mat_emit('#ffd98a', 1.4) if (k + j + row) % 2 else mat_toon('#3a4a6a'), (x - w_ / 3 + j * w_ / 3, h_ * 0.6, zc + 2.51), parent=ST, ink=0, shadow=False)
            if (k + j + row) % 2: LITWIN.append(gl)
    # the street between rows: little crowds of gold glows (caps held up)
CAPGLOW = []
GM_ = mat_emit('#ffd84a', 8.0)
for k in range(260):
    zc = RNG.choice((-11, -21, -32, -44, -3.5)); x = RNG.uniform(-48, 48)
    if zc == -3.5 and abs(x) < 9: continue
    o = obj('cg', g_octa(0.22), GM_, (x, RNG.uniform(1.6, 2.4), zc + RNG.uniform(-1.4, 1.4)), parent=ST, ink=0, share='cg', shadow=False); CAPGLOW.append((o, RNG.random() * 6))
obj('far', g_plane(200, 40), mat_toon('#7dbfe0', 0.9), (0, 12, -60), parent=ST, ink=0, shadow=False)   # distant hazy hills/sky strip
HILLS = [obj('hill', g_sphere(1, 16, 8), mat_toon(['#6aa880', '#5a9a74', '#7ab48a'][i % 3], 0.95), (-90 + i * 30, -4, -56), parent=ST, ink=0.004, smooth=True) for i in range(7)]
for i, h_ in enumerate(HILLS): h_.scale = (22, 14 + (i % 3) * 3, 6)
# FX caps for the street (popping / flying / the fishing cap / Lola's cap)
CAPFLY = make_cap('capfly', ST, 'cap_349', 0.06)
POPCAPS = [make_cap('popcap', ST, 'cap_red' if k % 3 else 'cap_blank', 0.05, share='popcap') for k in range(14)]
FISH = grp('fish', (0, 0, 0), parent=ST)
STICK = obj('stick', g_tube([(0, 0, 0), (0, 1, 0)], 0.014, 6), mat_toon('#7a5a3a'), parent=FISH, ink=0.002)
FISHCAP = make_cap('fishcap', FISH, 'cap_127', 0.05)
STR = obj('string', g_tube([(0, 0, 0), (0, -1, 0)], 0.004, 4), mat_toon('#e9e4d6'), parent=FISH, ink=0)
GLINT = obj('glint', g_octa(0.06), mat_emit('#fff6c8', 6), parent=ST, ink=0, shadow=False)
TICK = obj('ticket', g_plane(0.26, 0.13), mat_tex('ticket_void', unlit=True), (SX + 0.4, 1.057, -5.78), (-P2, 0.12, 0), ST, ink=0.002)

def anim_street(f):
    night = FXS.get('night', 0)
    for gl in LITWIN: gl.hide_render = False
    for gl_, L_ in SLAMPS:
        L_.data.energy = 220 if night else 0
        gl_.active_material = mat_emit('#ffcf7a', 3.0 if night else 0.3)
    # TV: day programme, or the 349 at night
    tvn = FXS.get('tv349', 0)
    TV349.hide_render = tvn != 2; TVWAIT.hide_render = tvn != 1; TVDAY.hide_render = tvn != 0
    TVLIGHT.data.energy = (60 + 15 * math.sin(f * 1.7)) if night else 0
    CALS.hide_render = not FXS.get('calmay', 0)
    # vehicles
    jx = FXS.get('jeep', -99); JEEP.location = (jx, 0, 1.6); JEEP.hide_render = jx < -90; [setattr(c, 'hide_render', jx < -90) for c in JEEP.children_recursive]
    for T_, key, z_ in ((REDT, 'redx', -1.7), (BLUET, 'bluex', -1.5)):
        x_ = FXS.get(key, -99); T_.location = (x_, 0.02 * math.sin(f * 1.3), z_); show(T_, x_ > -90)
    show(BURNT, FXS.get('burn', 0) > 0)
    fire = FXS.get('burn', 0)
    for i, p in enumerate(FIRE):
        o = p['o']
        if not fire: o.hide_render = True; continue
        u = (f * 0.06 + p['r'][0]) % 1.0; o.hide_render = False
        o.location = (-14.6 + p['r'][1] * 2.4, 1.5 + u * 1.6, 0.0 + p['r'][2] * 1.2)
        s_ = (0.7 + 0.5 * math.sin(u * math.pi)) * (1.0 - u * 0.4); o.scale = (s_, s_ * (1.2 + 0.4 * math.sin(f * 0.9 + i)), s_)
        set_alpha(p['m'], (0.9 * (1 - u)) * lens_fade(tuple(o.location), 1.2))
    FIRELIGHT.data.energy = (900 + 300 * math.sin(f * 0.8) + 200 * math.sin(f * 2.3)) if fire else 0
    if fire:
        for i, p in enumerate(SMOKE):
            o = p['o']; u = ((f * 0.02 + p['r'][0]) % 1.0); o.hide_render = False
            o.location = (-14.0 + (p['r'][1] - 0.5) * 2 + u * 1.5, 3.0 + u * 5.0, 0.3 + (p['r'][2] - 0.5) * 2); s_ = 0.8 + u * 1.8; o.scale = (s_, s_, s_)
            set_alpha(p['m'], 0.55 * (1 - u) * lens_fade(tuple(o.location), s_)); p['m'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = hexc('#3a3236')
    vig = FXS.get('vigil', 0); show(VIG, bool(vig) or night)
    CFLAME.scale = (0.8, 1.6 + 0.2 * math.sin(f * 1.9), 0.8); CANDLEL.data.energy = 25 + 6 * math.sin(f * 2.3) if vig else 0
    # gold glows: one street, the next, the whole city
    g_ = FXS.get('glow', 0)
    for o, ph in CAPGLOW:
        d_ = abs(o.location.z + 3.5); vis = g_ > 0 and (d_ < 2 or g_ >= 2 and d_ < 12 or g_ >= 3)
        o.hide_render = not vis
        if vis: s_ = (1.0 + 0.5 * math.sin(f * 0.5 + ph)) * (1.0 + 1.5 * min(1.0, d_ / 30)); o.scale = (s_, s_, s_)
    # laundry flaps, chickens peck, flies around the bins
    for fg, k in BUNT: fg.rotation_euler = (0.35 * math.sin(f * 0.18 + k), 0, 0.08 * math.sin(f * 0.13 + k))
    for lg, k in LAUND: lg.rotation_euler = (0.25 * math.sin(f * 0.21 + k), 0, 0.05 * math.sin(f * 0.17 + k))
    for k, hd in enumerate(CHICK): pk = max(0.0, math.sin(f * 0.35 + k * 2.1)); hd.location = (0.13 + 0.05 * pk, 0.28 - 0.17 * pk ** 3, 0)
    # the flying cap (shot 1)
    cf = FXS.get('capfly', -1)
    CAPFLY.hide_render = cf < 0
    if cf >= 0:
        u = clamp(cf); p0 = Vector((SX + 0.78, 1.42, -4.55)); p1 = Vector((SX + 1.1, 2.7, -3.2))
        CAPFLY.location = p0.lerp(p1, M_smooth(u)) + Vector((0, 0.5 * math.sin(u * math.pi), 0)); CAPFLY.rotation_euler = (f * 0.7, f * 0.3, f * 0.5)
        CAPFLY.scale = (1.6, 1.6, 1.6)
    # popping caps everywhere (shot 11)
    pc = FXS.get('pop', -1)
    for k, o in enumerate(POPCAPS):
        if pc < 0: o.hide_render = True; continue
        t_ = (pc * 1.6 + k * 0.071) % 1.0; o.hide_render = False
        x0, z0 = SX - 6 + (k * 0.97) % 12, -4.3 + (k % 3) * 1.6
        o.location = (x0 + t_ * 0.6, 1.4 + 3.2 * t_ - 3.6 * t_ * t_, z0); o.rotation_euler = (f * 0.8 + k, k, f * 0.4)
    # fishing stick (shot 12)
    fs = FXS.get('fish', -1); show(FISH, fs >= 0)
    if fs >= 0:
        lift = M_smooth(fs); hand = Vector(FXS.get('hand', (-4.3, 1.1, -4.1))); tip = Vector((-5.2, 0.25 + 0.75 * lift, -3.3))
        d_ = tip - hand; STICK.location = hand; STICK.rotation_mode = 'QUATERNION'; STICK.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d_.normalized()); STICK.scale = (1, d_.length, 1)
        hang = 0.35 - 0.2 * lift; sw = 0.06 * math.sin(f * 0.5)
        STR.location = tip; STR.scale = (1, hang, 1); STR.rotation_euler = (sw, 0, 0)
        FISHCAP.location = tip + Vector((0, -hang - 0.03, hang * math.sin(sw))); FISHCAP.rotation_euler = (0.4 * math.sin(f * 0.6), f * 0.1, 0.2)
    # glint on Lola's cap / the poster
    gp = FXS.get('glint')
    GLINT.hide_render = not gp
    if gp: GLINT.location = gp; s_ = 0.6 + 0.6 * abs(math.sin(f * 0.5)); GLINT.scale = (s_, s_, s_); GLINT.rotation_euler = (0, f * 0.2, f * 0.1)
    # dust off the blue bottle (shot 6): bottle comes out of the cooler, dust puffs
    bb = FXS.get('blueout', 0); BLUEB.hide_render = bb > 0.5; [setattr(c, 'hide_render', bb > 0.5) for c in BLUEB.children_recursive]
    dp = FXS.get('dust', -1)
    for i, p in enumerate(PUFFS[14:22]):
        o = p['o']
        if dp < 0 or dp > 1: o.hide_render = True; continue
        o.hide_render = False; u = clamp(dp * 1.3 - i * 0.04)
        o.location = (SX + 2.0 + u * (0.2 + 0.15 * p['r'][0]), 1.55 + u * 0.35 * p['r'][1], -4.45 + u * (0.4 + 0.3 * p['r'][2]))
        s_ = 0.06 + 0.12 * u; o.scale = (s_, s_, s_); set_alpha(p['m'], 0.6 * (1 - u))
        p['m'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = hexc('#cbbfa8')
    show(CB_, True)
    TICK.hide_render = not FXS.get('ticket', 0)
ANIM['street'] = anim_street; ANIM['street_night'] = anim_street

# ================================================================== TV STUDIO ==================================================================
SET_X['studio'] = 120; SU = grp('set_studio', (120, 0, 0)); SETS['studio'] = SU
SET_LOOK['studio'] = ('#1a2140', 0.5, 0.6, (0.9, 0.92, 1.0))
obj('floor', g_plane(16, 12), mat_toon('#2a2f45', 0.35, 0.5), (0, 0, 0), (-P2, 0, 0), SU, ink=0)
obj('bg', g_plane(12, 4.8), mat_tex('studio_bg', unlit=True), (0, 2.4, -4.2), parent=SU, ink=0)
for s_ in (-1, 1): obj('wing', g_plane(5, 4.8), mat_toon('#16346f', 0.6), (s_ * 7.6, 2.4, -2.5), (0, -s_ * 0.9, 0), SU, ink=0)
obj('riser', g_box(7.0, 0.25, 3.5), mat_toon('#3b4f8a', 0.4, 0.4), (0.6, 0.125, -2.8), parent=SU, ink=0.008)
DESK_ = grp('newsdesk', (0, 0.25, -1.9), parent=SU)
obj('dfront', g_rbox(3.4, 0.95, 0.8, 0.08, 3), mat_toon('#1f4fa8', 0.35, 0.5), (0, 0.475, -0.1), parent=DESK_, ink=0.01)
obj('dtop', g_box(3.4, 0.06, 0.9), mat_toon('#e9eef2', 0.3, 0.5), (0, 0.98, -0.15), parent=DESK_, ink=0.006)
obj('dstripe', g_box(3.5, 0.08, 0.02), mat_toon('#ffd84a'), (0, 0.7, 0.33), parent=DESK_, ink=0)
for s_ in (-1, 1): obj('mon', g_box(0.4, 0.28, 0.05), mat_toon('#1c1a1e'), (s_ * 1.2, 1.18, -0.3), (0.2, 0, 0), DESK_, ink=0.003); obj('mons', g_plane(0.36, 0.24), mat_emit('#7ec4f0', 1.2), (s_ * 1.2, 1.18, -0.27), (0.2, 0, 0), DESK_, ink=0, shadow=False)
ENV = grp('envelope', (0.35, 1.03, -0.05), parent=DESK_)
obj('env', g_box(0.3, 0.01, 0.18), mat_toon('#f4efe2'), parent=ENV, ink=0.002)
ENVF = obj('envflap', g_plane(0.3, 0.1), mat_toon('#e9e1d2'), (0, 0.006, -0.09), (-P2, 0, 0), ENV, ink=0.002)
obj('papers', g_box(0.3, 0.02, 0.22), mat_toon('#f4efe2'), (-0.4, 1.02, -0.1), (0, 0.2, 0), DESK_, ink=0.002)
# flip-number board
NB = grp('numboard', (2.4, 0.25, -2.9), parent=SU)
obj('nbf', g_rbox(2.4, 1.9, 0.25, 0.05, 2), mat_toon('#0f2a66', 0.3, 0.5), (0, 1.95, 0), parent=NB, ink=0.01)
obj('nbt', g_plane(2.1, 0.4), mat_tex('board_title', unlit=True), (0, 2.6, 0.13), parent=NB, ink=0)
obj('nbleg', g_box(0.15, 1.0, 0.15), mat_toon('#2b2a33'), (0, 0.5, 0), parent=NB, ink=0.004)
DIGM = [mat_tex(f'dig{d}', unlit=True) for d in range(10)]
for m_ in DIGM:
    try: m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.9
    except Exception: pass
DIGS = []
for k in range(3):
    dg = grp('digit', (-0.65 + k * 0.65, 1.8, 0.14), parent=NB)
    face = obj('dface', g_plane(0.56, 0.84), DIGM[8], parent=dg, ink=0, shadow=False)
    flap = grp('flap', (0, 0.0, 0.01), parent=dg); fo = obj('dflap', g_plane(0.56, 0.42), DIGM[8], (0, 0.21, 0), parent=flap, ink=0, shadow=False)
    DIGS.append((face, flap, fo))
ONAIR = obj('onair', g_plane(0.9, 0.32), mat_tex('onair', unlit=True), (-3.4, 3.4, -4.15), parent=SU, ink=0.003)
# studio camera (foreground parallax), light stands, cables, cue cards
SCAM = grp('studiocam', (-1.5, 0, 1.2), (0, -0.25, 0), SU)
obj('ped', g_cyl(0.1, 0.12, 1.2, 10), mat_toon('#2b2a33'), (0, 0.6, 0), parent=SCAM, ink=0.006)
for k in range(3): obj('foot', g_box(0.7, 0.06, 0.1), mat_toon('#2b2a33'), (0.3 * math.cos(k * 2.09), 0.05, 0.3 * math.sin(k * 2.09)), (0, -k * 2.09, 0), SCAM, ink=0.004)
obj('cbody', g_rbox(0.4, 0.4, 0.75, 0.04, 2), mat_toon('#5a6070'), (0, 1.45, 0), parent=SCAM, ink=0.008)
obj('lens', g_cyl(0.1, 0.12, 0.25, 14), mat_toon('#1c1a1e', 0.2, 0.6), (0, 1.45, -0.45), (P2, 0, 0), SCAM, ink=0.004)
obj('tally', g_sphere(0.03, 8, 6), mat_emit('#ff3a2a', 4), (0, 1.7, -0.2), parent=SCAM, ink=0, shadow=False)
STL = []
for x_ in (-4.5, 4.8):
    ls = grp('lstand', (x_, 0, 1.0), (0, 0.5 * (1 if x_ < 0 else -1), 0), SU)
    obj('pole', g_cyl(0.03, 0.03, 2.8, 6), mat_toon('#2b2a33'), (0, 1.4, 0), parent=ls, ink=0.003)
    obj('head', g_cyl(0.28, 0.2, 0.4, 14), mat_toon('#2b2a33'), (0, 2.85, -0.1), (P2 * 0.8, 0, 0), ls, ink=0.004)
    obj('glow', g_circle(0.26, 16), mat_emit('#fff4dc', 4), (0, 2.75, -0.28), (-P2 * 0.2 + math.pi, 0, 0), ls, ink=0, shadow=False)
    STL.append(lamp(ls, 0, 2.7, -0.6, energy=300, col=(1.0, 0.95, 0.85), r=0.6))
obj('cable', g_tube([(-1.5, 0.02, 1.2), (-1.0, 0.02, 2.2), (0.5, 0.02, 2.6), (2.5, 0.02, 2.0), (4.8, 0.02, 1.0)], 0.025, 5), mat_toon('#1c1a1e'), parent=SU, ink=0)
lamp(SU, 0, 3.5, 1.5, energy=500, col=(0.95, 0.97, 1.0), r=1.5)
def anim_studio(f):
    ONAIR.hide_render = (f // 12) % 2 == 1
    d = FXS.get('digits', [8, 8, 8]); fl = FXS.get('flips', [1, 1, 1])
    for k, (face, flap, fo) in enumerate(DIGS):
        face.active_material = DIGM[d[k]]; u = clamp(fl[k])
        flap.rotation_euler = (-math.pi * M_smooth(u), 0, 0); fo.active_material = DIGM[d[k]] if u > 0.5 else DIGM[FXS.get('prev', [8, 8, 8])[k]]
        flap.hide_render = u >= 1.0; fo.hide_render = u >= 1.0
    ENVF.rotation_euler = (-P2 - 2.2 * clamp(FXS.get('env', 0)), 0, 0)
ANIM['studio'] = anim_studio

# ================================================================== BOARDROOM ==================================================================
SET_X['office'] = 240; OF = grp('set_office', (240, 0, 0)); SETS['office'] = OF
SET_LOOK['office'] = ('#d8e4ee', 0.6, 0.8, (1.0, 0.97, 0.92))
SETS['office_night'] = OF; SET_X['office_night'] = 240
SET_LOOK['office_night'] = ('#1c2448', 0.4, 0.0, (0.6, 0.7, 1.0))
OW, OD, OH = 12.0, 9.0, 4.2; OZ = -4.5
obj('floor', g_plane(OW, OD), mat_tex('carpet', rep=(4, 3), rough=0.95), (0, 0, 0), (-P2, 0, 0), OF, ink=0)
obj('wback', g_plane(OW, OH), mat_toon('#e8e2d2', 0.9), (0, OH / 2, OZ), parent=OF, ink=0)
for s_ in (-1, 1): obj('wside', g_plane(OD, OH), mat_toon('#d8d0bc', 0.9), (s_ * OW / 2, OH / 2, 0), (0, -s_ * P2, 0), OF, ink=0)
obj('NOCEIL', g_plane(OW, OD), mat_toon('#f4f1e8'), (0, OH, 0), (P2, 0, 0), OF, ink=0)
obj('wain', g_box(OW, 1.0, 0.05), mat_tex('wood', rep=(6, 1)), (0, 0.5, OZ + 0.03), parent=OF, ink=0.004)
obj('rail', g_box(OW, 0.06, 0.08), mat_toon('#5a3420'), (0, 1.02, OZ + 0.05), parent=OF, ink=0.003)
WINDAY = obj('win', g_plane(3.4, 2.0), mat_tex('skyline', unlit=True), (-3.4, 2.3, OZ + 0.02), parent=OF, ink=0, shadow=False)
WINNIGHT = obj('winn', g_plane(3.4, 2.0), mat_tex('skyline_night', unlit=True), (-3.4, 2.3, OZ + 0.025), parent=OF, ink=0, shadow=False)
for m_ in (WINDAY.active_material, WINNIGHT.active_material):
    try: m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.8
    except Exception: pass
obj('wframe', beams([((-5.1, 1.3, OZ + 0.06), (-1.7, 1.3, OZ + 0.06)), ((-5.1, 3.3, OZ + 0.06), (-1.7, 3.3, OZ + 0.06)), ((-5.1, 1.3, OZ + 0.06), (-5.1, 3.3, OZ + 0.06)),
                     ((-1.7, 1.3, OZ + 0.06), (-1.7, 3.3, OZ + 0.06)), ((-3.4, 1.3, OZ + 0.06), (-3.4, 3.3, OZ + 0.06))], 0.05), mat_toon('#f4f1e8'), parent=OF, ink=0.004)
BAN = grp('banner', (-1.2, 3.55, OZ + 0.05), parent=OF)
obj('bf', g_plane(3.0, 0.65), mat_tex('banner_fever', unlit=True), (0, 0, 0), parent=BAN, ink=0.003)
BANX = grp('banx', (1.5, 0, 0.005), parent=BAN)
obj('bx', g_plane(2.2, 0.65), mat_tex('banner_ext', unlit=True), (1.1, 0, 0), parent=BANX, ink=0.003)
# calendar (5 flipping pages), at x=2.2 on the back wall
CAL = grp('calendar', (2.2, 2.25, OZ + 0.04), parent=OF)
obj('calback', g_box(0.95, 1.15, 0.03), mat_toon('#5a3420'), (0, 0, 0), parent=CAL, ink=0.004)
CALT = ['calendar', 'cal_w1', 'cal_w2', 'cal_w3', 'cal_w4', 'cal_w5']
CALP = []
for k, t_ in enumerate(CALT):
    pg = grp('page', (0, 0.53, 0.02 + (len(CALT) - k) * 0.003), parent=CAL)
    obj('p', g_plane(0.85, 1.06), mat_tex(t_, unlit=True), (0, -0.53, 0), parent=pg, ink=0.002)
    CALP.append(pg)
STAMPE = obj('stampe', g_plane(0.8, 0.31), mat_tex('stamp_ext', alpha=True, unlit=True), (0, -0.05, 0.05), (0, 0, 0.18), CAL, ink=0, shadow=False)
CLK = grp('clock', (4.6, 3.2, OZ + 0.04), parent=OF)
obj('cf', g_cyl(0.32, 0.32, 0.06, 24), mat_toon('#f4f1e8'), (0, 0, 0), (P2, 0, 0), CLK, ink=0.006)
CLKH = [obj('hand', g_box(0.02, L_, 0.01), mat_toon('#1c1a1e'), (0, 0, 0.04), parent=CLK, ink=0) for L_ in (0.26, 0.18)]
# desk, chair, phone, papers, nameplate
DK = grp('desk', (0, 0, -1.8), parent=OF)
obj('dtop', g_box(2.4, 0.08, 1.0), mat_tex('wood', rep=(2, 1)), (0, 0.76, 0), parent=DK, ink=0.008)
obj('dfront', g_box(2.4, 0.72, 0.06), mat_tex('wood', rep=(2, 1)), (0, 0.38, 0.47), parent=DK, ink=0.006)
for s_ in (-1, 1): obj('dside', g_box(0.06, 0.72, 0.96), mat_tex('wood'), (s_ * 1.17, 0.38, 0), parent=DK, ink=0.006)
CLAIMS_ = obj('claims', g_plane(1.8, 0.48), mat_tex('claims', unlit=True), (0, 0.45, 0.505), parent=DK, ink=0)
PHONE = grp('phone', (0.75, 0.8, -0.15), parent=DK)
obj('pb', g_rbox(0.3, 0.1, 0.22, 0.03, 2), mat_toon('#d0302a'), (0, 0.05, 0), parent=PHONE, ink=0.004)
obj('cord', g_tube([(0.0, 0.08, 0.0), (-0.2, 0.2, 0.1), (-0.4, 0.3, 0.2), (-0.6, 0.6, -0.1)], 0.01, 4), mat_toon('#1c1a1e'), parent=PHONE, ink=0)
obj('dpapers', g_box(0.4, 0.04, 0.3), mat_toon('#f4efe2'), (-0.6, 0.82, 0.0), (0, 0.3, 0), DK, ink=0.002)
obj('npl', g_box(0.5, 0.12, 0.05), mat_toon('#d9a83a', 0.3, 0.6), (-0.2, 0.86, 0.35), (-0.3, 0, 0), DK, ink=0.002)
obj('mug', g_cyl(0.05, 0.05, 0.1, 12), mat_toon('#1f4fa8'), (0.3, 0.85, -0.2), parent=DK, ink=0.002)
CHAIR = grp('chair', (0, 0, -2.8), parent=OF)
obj('seat', g_rbox(0.6, 0.12, 0.6, 0.04, 2), mat_toon('#2b2a33'), (0, 0.5, 0), parent=CHAIR, ink=0.004)
obj('back', g_rbox(0.6, 0.9, 0.12, 0.04, 2), mat_toon('#2b2a33'), (0, 1.0, -0.28), parent=CHAIR, ink=0.004)
# sales chart on an easel + the arrow that shoots up
EZ = grp('easel', (3.4, 0, -3.3), (0, -0.35, 0), OF)
obj('elegs', beams([((-0.5, 0, 0.1), (0, 2.6, 0)), ((0.5, 0, 0.1), (0, 2.6, 0)), ((0, 0, -0.5), (0, 2.4, 0))], 0.025), mat_toon('#5a3420'), parent=EZ, ink=0.003)
obj('chart', g_plane(1.6, 1.2), mat_tex('sales', unlit=True), (0, 1.75, 0.08), parent=EZ, ink=0.004)
ARROW = grp('arrow', (-0.45, 1.25, 0.12), (0, 0, -0.55), EZ)
ARS = obj('shaft', g_box(0.08, 1.0, 0.03), mat_toon('#d0302a', 0.4), (0, 0.5, 0), parent=ARROW, ink=0.004)
ARH = obj('head', g_cone(0.16, 0.3, 3), mat_toon('#d0302a', 0.4), (0, 1.1, 0), parent=ARROW, ink=0.004)
# giant cap press board (security code)
CBD = grp('capboard', (-2.6, 0, -2.9), (0, 0.3, 0), OF)
obj('cblegs', beams([((-0.55, 0, 0.1), (0, 2.6, 0)), ((0.55, 0, 0.1), (0, 2.6, 0)), ((0, 0, -0.5), (0, 2.4, 0))], 0.025), mat_toon('#5a3420'), parent=CBD, ink=0.003)
obj('cbb', g_plane(1.4, 1.4), mat_tex('capboard', unlit=True), (0, 1.75, 0.09), parent=CBD, ink=0.004)
STAMPV = obj('stampv', g_plane(0.9, 0.35), mat_tex('stamp_void', alpha=True, unlit=True), (0.05, 1.9, 0.12), (0, 0, -0.25), CBD, ink=0, shadow=False)
FLASH = lamp(OF, -1.0, 2.2, 1.5, energy=0, col=(1.0, 1.0, 1.0), r=0.2)
# ceiling fan, water cooler, plant, filing cabinets, lamp
FAN = grp('fan', (0, OH - 0.3, -0.5), parent=OF)
obj('fhub', g_cyl(0.1, 0.1, 0.12, 12), mat_toon('#5a3420'), parent=FAN, ink=0.003)
FANB = grp('blades', (0, -0.05, 0), parent=FAN)
for k in range(4): obj('fb', g_box(0.9, 0.02, 0.16), mat_tex('wood'), (0.5 * math.cos(k * P2), 0, 0.5 * math.sin(k * P2)), (0, -k * P2, 0), FANB, ink=0.003)
WC = grp('cooler', (-5.3, 0, -3.8), parent=OF)
obj('wcb', g_rbox(0.4, 1.0, 0.4, 0.03, 2), mat_toon('#e9e4d6'), (0, 0.5, 0), parent=WC, ink=0.005)
obj('jug', g_cyl(0.16, 0.16, 0.45, 16), mat_fade('#8fd0f5'), (0, 1.25, 0), parent=WC, ink=0.004)
BUB = [obj('bub', g_sphere(0.03, 8, 6), mat_toon('#e9f6ff'), (0, 1.1, 0), parent=WC, ink=0) for _ in range(3)]
PL_ = grp('plant', (5.2, 0, -3.8), parent=OF)
obj('pot', g_cyl(0.25, 0.2, 0.45, 14), mat_toon('#b5523e'), (0, 0.22, 0), parent=PL_, ink=0.004)
for k in range(7): obj('leaf', g_sphere(0.35, 10, 6), mat_toon('#3aa05a'), (math.cos(k) * 0.2, 0.7 + k * 0.12, math.sin(k * 1.7) * 0.2), parent=PL_, ink=0.004, smooth=True).scale = (0.4, 1.0, 0.2)
for k in range(2): obj('file', g_rbox(0.5, 1.3, 0.6, 0.02, 2), mat_toon('#7d8590', 0.4, 0.5), (4.0 + k * 0.55, 0.65, -4.1), parent=OF, ink=0.006)
DLAMP = lamp(OF, 0.0, 1.6, -1.6, energy=0, col=(1.0, 0.85, 0.6), r=0.3)
obj('dlampb', g_cyl(0.08, 0.1, 0.03, 10), mat_toon('#2b2a33'), (-0.9, 0.82, -2.0), parent=OF, ink=0.002)
obj('dlampa', g_cyl(0.015, 0.015, 0.45, 6), mat_toon('#2b2a33'), (-0.9, 1.05, -2.0), parent=OF, ink=0)
DLS = obj('dlamps', g_cone(0.16, 0.18, 14, True), mat_toon('#1f6a3a'), (-0.9, 1.3, -2.0), (math.pi, 0, 0), OF, ink=0.003)
OFLAMP = lamp(OF, 0, OH - 0.4, 0.5, energy=600, col=(1.0, 0.97, 0.9), r=2.0)
def anim_office(f):
    night = FXS.get('night', 0)
    WINDAY.hide_render = bool(night); WINNIGHT.hide_render = not night
    OFLAMP.data.energy = 90 if night else 600; DLAMP.data.energy = 120 if night else 0
    BANX.scale = (max(0.001, FXS.get('banner', 0)), 1, 1)
    fp = FXS.get('flip', 0)
    for k, pg in enumerate(CALP): u_ = clamp(fp - k); pg.rotation_euler = (-math.pi * 0.95 * M_smooth(u_), 0, 0); show(pg, u_ < 0.55)
    se = FXS.get('stampext', 0); STAMPE.hide_render = se <= 0; s_ = 1.0 + 0.6 * (1 - clamp(se * 3)); STAMPE.scale = (s_, s_, s_)
    a_ = FXS.get('arrow', 0); ARROW.scale = (1, 0.35 + 3.2 * M_smooth(a_), 1)
    show(CBD, bool(FXS.get('capboard', 0)))
    sv = FXS.get('stampvoid', 0); STAMPV.hide_render = sv <= 0; s_ = 1.0 + 0.6 * (1 - clamp(sv * 3)); STAMPV.scale = (s_, s_, s_)
    fl = FXS.get('flash', 0); FLASH.data.energy = 4000 if fl and (f % 9) < 2 else 0
    CLAIMS_.hide_render = not FXS.get('claims', 0)
    FANB.rotation_euler = (0, f * 0.35, 0)
    CLKH[0].rotation_euler = (0, 0, -f * 0.002); CLKH[1].rotation_euler = (0, 0, -f * 0.1)
    for k, b in enumerate(BUB): u = ((f * 0.03 + k * 0.33) % 1.0); b.location = (0.03 * math.sin(k + f * 0.2), 1.05 + u * 0.4, 0)
    # bills blowing off the desk (shot 4) / one bill sliding to Dado (shot 30)
    bl = FXS.get('bills', -1)
    for k, b in enumerate(BILLS):
        o = b['o']
        if bl < 0: o.hide_render = True; continue
        o.hide_render = False; u = clamp(bl * 1.2 - b['r'][0] * 0.3)
        o.location = ((b['r'][1] - 0.5) * 1.6 + u * (1.5 + b['r'][2]), 0.85 + 1.6 * math.sin(u * math.pi * 0.8) + u * 0.6, -1.8 + u * (1.8 + b['r'][3]))
        o.rotation_euler = (f * 0.3 + k, f * 0.2, f * 0.25 + k); o.scale = (2.5, 2.5, 2.5)
    sl = FXS.get('slide', -1)
    if sl >= 0:
        o = BILLS[0]['o']; o.hide_render = False; u = M_smooth(sl); o.location = (0.2 - 0.5 * u, 0.85, -2.1 + 0.85 * u); o.rotation_euler = (-P2, 0, 0.3); o.scale = (3, 3, 3)
    # sweat drop on the phone call (shot 22)
    sw = FXS.get('sweat')
    for k, d_ in enumerate(SWEAT):
        if not sw: d_.hide_render = True; [setattr(c, 'hide_render', True) for c in d_.children]; continue
        u = ((f * 0.04 + k * 0.5) % 1.0); d_.location = (sw[0] + 0.12 * (1 if k else -1), sw[1] - u * 0.3, sw[2] + 0.05)
        for c in d_.children: c.hide_render = False
ANIM['office'] = anim_office; ANIM['office_night'] = anim_office

# ================================================================== BOTTLING PLANT ==================================================================
SET_X['factory'] = 360; FA = grp('set_factory', (360, 0, 0)); SETS['factory'] = FA
SET_LOOK['factory'] = ('#b8c8d0', 0.5, 0.6, (0.85, 0.92, 1.0))
FW, FD, FH = 24.0, 16.0, 8.0
obj('floor', g_plane(FW, FD), mat_tex('concrete', rep=(4, 3), rough=0.8), (0, 0, 0), (-P2, 0, 0), FA, ink=0)
obj('wback', g_plane(FW, FH), mat_toon('#a9b7bf', 0.9), (0, FH / 2, -6.5), parent=FA, ink=0)
for s_ in (-1, 1): obj('wside', g_plane(FD, FH), mat_toon('#98a6ae', 0.9), (s_ * FW / 2, FH / 2, 0), (0, -s_ * P2, 0), FA, ink=0)
obj('NOCEIL', g_plane(FW, FD), mat_toon('#5a6470'), (0, FH, 0), (P2, 0, 0), FA, ink=0)
for k in range(6): obj('fwin', g_plane(2.2, 1.6), mat_emit('#d8f0ff', 1.2), (-10 + k * 4, 5.8, -6.48), parent=FA, ink=0, shadow=False); obj('fwf', beams([((-11.1 + k * 4, 5.0, -6.45), (-8.9 + k * 4, 5.0, -6.45)), ((-11.1 + k * 4, 6.6, -6.45), (-8.9 + k * 4, 6.6, -6.45)), ((-10 + k * 4, 5.0, -6.45), (-10 + k * 4, 6.6, -6.45))], 0.04), mat_toon('#3c4650'), parent=FA, ink=0.003)
obj('sqc', g_plane(3.4, 0.86), mat_tex('sign_qc', unlit=True), (-3.5, 3.8, -6.45), parent=FA, ink=0.004)
obj('ssafe', g_plane(2.6, 0.84), mat_tex('sign_safe', unlit=True), (3.5, 3.8, -6.45), parent=FA, ink=0.004)
# conveyor along X at z=-1
CZ = -1.0; CY = 0.9
obj('belt', g_box(18, 0.06, 0.7), mat_toon('#2b2a2e', 0.5), (0, CY, CZ), parent=FA, ink=0.006)
for s_ in (-1, 1): obj('brail', g_box(18, 0.12, 0.05), mat_toon('#c9ccd2', 0.3, 0.6), (0, CY + 0.06, CZ + s_ * 0.37), parent=FA, ink=0.004)
for k in range(10): obj('bleg', g_box(0.08, CY, 0.6), mat_toon('#4f5d6a'), (-8.5 + k * 1.9, CY / 2, CZ), parent=FA, ink=0.004)
ROLL = [obj('roller', g_cyl(0.06, 0.06, 0.72, 10), mat_toon('#7d8590', 0.3, 0.6), (-8.8 + k * 0.6, CY - 0.06, CZ), (P2, 0, 0), FA, ink=0) for k in range(30)]
# stamping press at x=0
PR = grp('press', (0, 0, CZ), parent=FA)
for s_ in (-1, 1): obj('col', g_box(0.3, 3.2, 0.3), mat_toon('#e8b83a', 0.5), (s_ * 0.75, 1.6, 0), parent=PR, ink=0.008)
obj('ptop', g_box(1.9, 0.6, 0.8), mat_toon('#e8b83a', 0.5), (0, 3.3, 0), parent=PR, ink=0.01)
obj('pwarn', g_plane(1.6, 0.3), mat_tex('label_349', unlit=True), (0, 3.3, 0.41), parent=PR, ink=0)
PHEAD = grp('phead', (0, 2.4, 0), parent=PR)
obj('ram', g_box(0.5, 0.9, 0.5), mat_toon('#7d8590', 0.3, 0.6), (0, 0, 0), parent=PHEAD, ink=0.006)
obj('die', g_cyl(0.18, 0.18, 0.12, 16), mat_toon('#3c4650'), (0, -0.5, 0), parent=PHEAD, ink=0.004)
obj('lever', g_box(0.06, 0.6, 0.06), mat_toon('#d0302a'), (1.0, 1.6, 0.25), (0, 0, 0.6), PR, ink=0.003)
obj('dial', g_cyl(0.2, 0.2, 0.05, 16), mat_toon('#f4f1e8'), (-1.05, 2.4, 0.2), (P2, 0, 0), PR, ink=0.003)
obj('dialn', g_box(0.02, 0.16, 0.01), mat_toon('#d0302a'), (-1.05, 2.45, 0.23), (0, 0, -0.9), PR, ink=0)
CAPS_BELT = [make_cap('bcap', FA, 'cap_blank', 0.11, share='bcap_b') for k in range(26)]
CAPS_349 = [make_cap('bcap3', FA, 'cap_349', 0.11, share='bcap_3') for k in range(26)]
# hopper + chute + pile of 349 caps
HOP = grp('hopper', (5.5, 0, -3.2), parent=FA)
obj('hbin', lathe([(0.3, 0), (1.1, 1.0), (1.1, 1.6), (0, 1.6)], 16), mat_toon('#c9ccd2', 0.35, 0.6), (0, 3.2, 0), parent=HOP, ink=0.008)
for s_ in (-1, 1):
    for t_ in (-1, 1): obj('hleg', g_box(0.12, 3.2, 0.12), mat_toon('#4f5d6a'), (s_ * 0.8, 1.6, t_ * 0.8), parent=HOP, ink=0.004)
obj('chute', g_box(0.6, 0.08, 2.4), mat_toon('#c9ccd2', 0.35, 0.6), (0, 2.4, 1.0), (-0.55, 0, 0), HOP, ink=0.006)
for s_ in (-1, 1): obj('chw', g_box(0.05, 0.25, 2.4), mat_toon('#c9ccd2', 0.35, 0.6), (s_ * 0.3, 2.5, 1.0), (-0.55, 0, 0), HOP, ink=0.004)
PILE = obj('pile', g_cone(1.0, 1.0, 24), mat_tex('capheap', rep=(3, 2)), (5.5, 0, -1.2), parent=FA, ink=0.006, smooth=True)
POUR = [make_cap('pour', FA, 'cap_349', 0.11, share='pourcap') for k in range(18)]
LOOSE = [make_cap('loose', FA, 'cap_349', 0.11, (5.5 + math.cos(k * 2.4) * (1.2 + (k % 5) * 0.3), 0.02, -1.2 + math.sin(k * 2.4) * (1.0 + (k % 4) * 0.3)), (RNG.random() * 0.4, RNG.random() * 6, 0), share='loosecap') for k in range(24)]
# pallets of sacks/crates labelled 349
PALS = []
for i in range(14):
    x = -10 + (i % 7) * 2.6; z = -4.6 - (i // 7) * 1.4
    pg_ = grp('pallet', (x, 0, z), parent=FA)
    obj('pal', g_box(1.2, 0.14, 1.0), mat_tex('wood'), (0, 0.07, 0), parent=pg_, ink=0.004)
    for j in range(4):
        for k in range(1 + (i + j) % 3):
            obj('box', g_box(0.55, 0.4, 0.45), mat_toon('#c9a46a'), (-0.28 + (j % 2) * 0.56, 0.34 + k * 0.41, -0.23 + (j // 2) * 0.46), parent=pg_, ink=0.004)
            obj('lab', g_plane(0.4, 0.3), mat_tex('label_349', unlit=True), (-0.28 + (j % 2) * 0.56, 0.34 + k * 0.41, -0.23 + (j // 2) * 0.46 + 0.226), parent=pg_, ink=0)
    PALS.append(pg_)
# tanks, pipes, lamps, steam
for k in range(3):
    obj('tank', g_cyl(1.0, 1.0, 3.6, 24), mat_toon('#c9ccd2', 0.3, 0.6), (-9 + k * 2.4, 1.8, -5.4 + (k % 2) * 0.2), parent=FA, ink=0.01, smooth=True)
    obj('tcap', g_sphere(1.0, 24, 10), mat_toon('#c9ccd2', 0.3, 0.6), (-9 + k * 2.4, 3.6, -5.4 + (k % 2) * 0.2), parent=FA, ink=0.006, smooth=True).scale = (1, 0.35, 1)
obj('pipes', beams([((-11, 6.5, -6.2), (11, 6.5, -6.2)), ((-11, 6.9, -6.0), (11, 6.9, -6.0)), ((-9, 3.6, -5.4), (-9, 6.5, -6.2)), ((-6.6, 3.6, -5.2), (-6.6, 6.9, -6.0))], 0.12, 10), mat_toon('#b5523e', 0.5), parent=FA, ink=0.004)
FLAMPS = []
for x in (-6, 0, 6):
    hl = grp('hlamp', (x, FH - 1.2, -1), parent=FA)
    obj('cord', g_cyl(0.01, 0.01, 1.2, 4), mat_toon('#1c1a1e'), (0, 0.6, 0), parent=hl, ink=0)
    obj('shade', g_cone(0.5, 0.4, 16, True), mat_toon('#2f5a3a'), (0, 0, 0), (math.pi, 0, 0), hl, ink=0.004)
    obj('bulb', g_sphere(0.12, 10, 8), mat_emit('#fff4d8', 3), (0, -0.15, 0), parent=hl, ink=0, shadow=False)
    lamp(hl, 0, -0.4, 0, energy=500, col=(1.0, 0.96, 0.88), r=0.4)
def anim_factory(f):
    sp = 0.05
    for k, r_ in enumerate(ROLL): r_.rotation_euler = (P2, f * 0.4, 0)
    mode = FXS.get('belt349', 0)
    for k in range(26):
        x = ((k * 0.62 + f * sp) % 16.0) - 8.0
        b_, c_ = CAPS_BELT[k], CAPS_349[k]
        stamped = x > 0.05 or mode
        b_.hide_render = stamped; c_.hide_render = not stamped
        o = c_ if stamped else b_; o.location = (x, CY + 0.045, CZ + 0.12 * math.sin(k * 1.7)); o.rotation_euler = (0, k, 0)
    cyc = (f % 12) / 12.0; PHEAD.location = (0, 2.4 - 0.85 * max(0.0, math.sin(cyc * math.pi)) ** 3, 0)
    pl = FXS.get('pile', 0.15); s_ = 0.35 + 1.25 * M_smooth(pl); PILE.scale = (1.4 * s_, 0.9 * s_, 1.4 * s_)
    for k, o in enumerate(LOOSE): o.hide_render = pl < 0.3 and k > 6
    pr = FXS.get('pour', 0)
    for k, o in enumerate(POUR):
        if not pr: o.hide_render = True; continue
        u = ((f * 0.05 + k / 18.0) % 1.0); o.hide_render = False
        o.location = (5.5 + 0.15 * math.sin(k * 3.1), 3.1 - 1.9 * u - 0.4 * u * u, -3.0 + 1.9 * u); o.rotation_euler = (f * 0.4 + k, k, f * 0.3)
    for i, p in enumerate(SMOKE):   # steam from the press
        o = p['o']; u = ((f * 0.025 + p['r'][0]) % 1.0); o.hide_render = False
        o.location = (-1.0 + (p['r'][1] - 0.5) * 0.4, 3.7 + u * 2.0, CZ + (p['r'][2] - 0.5) * 0.4); s_ = 0.15 + u * 0.5; o.scale = (s_, s_, s_)
        set_alpha(p['m'], 0.45 * (1 - u) * lens_fade(tuple(o.location), s_, 360)); p['m'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = hexc('#f1eadf')
ANIM['factory'] = anim_factory

# ================================================================== SUPREME COURT ==================================================================
SET_X['court'] = 480; CO_ = grp('set_court', (480, 0, 0)); SETS['court'] = CO_
SET_LOOK['court'] = ('#e8dcc4', 0.55, 1.2, (1.0, 0.92, 0.78))
CW_, CD_, CH_ = 16.0, 14.0, 7.0
obj('floor', g_plane(CW_, CD_), mat_tex('marble', rep=(6, 5), rough=0.3), (0, 0, 0), (-P2, 0, 0), CO_, ink=0)
obj('wback', g_plane(CW_, CH_), mat_toon('#b5523e', 0.9), (0, CH_ / 2, -6.0), parent=CO_, ink=0)
for s_ in (-1, 1): obj('wside', g_plane(CD_, CH_), mat_toon('#e8dcc4', 0.9), (s_ * CW_ / 2, CH_ / 2, 0), (0, -s_ * P2, 0), CO_, ink=0)
obj('NOCEIL', g_plane(CW_, CD_), mat_toon('#f4ede0'), (0, CH_, 0), (P2, 0, 0), CO_, ink=0)
obj('drape', g_plane(6, 5.5), mat_toon('#7a1f24', 0.9), (0, 3.2, -5.95), parent=CO_, ink=0)
for k in range(12): obj('fold', g_cyl(0.08, 0.08, 5.5, 8), mat_toon('#5e161b', 0.9), (-2.75 + k * 0.5, 3.2, -5.9), parent=CO_, ink=0)
SEAL = obj('seal', g_circle(0.9, 40), mat_tex('seal', alpha=True, unlit=True), (0, 4.6, -5.85), parent=CO_, ink=0.004)
for s_ in (-1, 1):
    for k in range(3):
        obj('col', g_cyl(0.35, 0.38, CH_, 20), mat_tex('marble', rep=(1, 3), rough=0.3), (s_ * (4.2 + k * 0.0), CH_ / 2, -5.0 + k * 3.6), parent=CO_, ink=0.008, smooth=True)
        obj('capi', g_box(0.95, 0.3, 0.95), mat_toon('#ece6da'), (s_ * 4.2, CH_ - 0.15, -5.0 + k * 3.6), parent=CO_, ink=0.004)
    obj('flagp', g_cyl(0.03, 0.03, 3.0, 8), mat_toon('#d9a83a', 0.3, 0.6), (s_ * 2.8, 1.5, -5.4), parent=CO_, ink=0.003)
    fl = obj('flag', g_plane(0.9, 0.6), mat_toon(['#1f4fa8', '#d0302a'][max(0, s_)], 0.9), (s_ * 2.8 + 0.46, 2.65, -5.4), parent=CO_, ink=0.003)
# judge's bench on a platform
obj('plat', g_box(6.0, 1.0, 2.6), mat_tex('wood', rep=(3, 1)), (0, 0.5, -4.7), parent=CO_, ink=0.008)
obj('bench', g_box(4.4, 1.25, 0.6), mat_tex('wood', rep=(3, 1)), (0, 0.6 + 0.62, -3.65), parent=CO_, ink=0.01)
obj('btop', g_box(4.6, 0.08, 0.8), mat_toon('#4a2a18'), (0, 1.88, -3.7), parent=CO_, ink=0.004)
obj('bseal', g_circle(0.35, 30), mat_tex('seal', alpha=True, unlit=True), (0, 1.25, -3.34), parent=CO_, ink=0)
obj('blk', g_cyl(0.12, 0.14, 0.06, 14), mat_toon('#4a2a18'), (0.75, 1.95, -3.75), parent=CO_, ink=0.003)
GAV = grp('gavel', (0.75, 2.0, -3.75), parent=CO_)
GAVA = grp('gavarm', (0.35, 0.02, 0), parent=GAV)
obj('ghandle', g_cyl(0.02, 0.025, 0.42, 8), mat_toon('#5a3420'), (-0.2, 0, 0), (0, 0, P2), GAVA, ink=0.002)
obj('ghead', g_cyl(0.06, 0.06, 0.2, 14), mat_toon('#5a3420'), (-0.4, 0, 0), (P2, 0, 0), GAVA, ink=0.003)
obj('jchair', g_rbox(0.9, 1.9, 0.3, 0.05, 2), mat_toon('#3a1a14'), (0, 1.95, -5.4), parent=CO_, ink=0.006)
# year board on an easel
YB = grp('yearboard', (-2.7, 0, -3.0), (0, 0.35, 0), CO_)
obj('ylegs', beams([((-0.55, 0, 0.1), (0, 2.6, 0)), ((0.55, 0, 0.1), (0, 2.6, 0)), ((0, 0, -0.5), (0, 2.4, 0))], 0.025), mat_toon('#5a3420'), parent=YB, ink=0.003)
YEARS = []
for k, t_ in enumerate(('yr1992', 'yr1997', 'yr2001', 'yr2006')):
    pg = grp('ypage', (0, 2.25, 0.08 + (4 - k) * 0.004), parent=YB)
    obj('yp', g_plane(1.3, 0.92), mat_tex(t_, unlit=True), (0, -0.46, 0), parent=pg, ink=0.002); YEARS.append(pg)
# gallery pews + rail, light beams from high windows
for r in range(3):
    for s_ in (-1, 1):
        pw = grp('pew', (s_ * 2.0, 0, -0.4 + r * 1.5), parent=CO_)
        obj('seat', g_box(3.0, 0.08, 0.45), mat_tex('wood', rep=(2, 1)), (0, 0.45, 0), parent=pw, ink=0.004)
        obj('back', g_box(3.0, 0.6, 0.06), mat_tex('wood', rep=(2, 1)), (0, 0.8, 0.22), parent=pw, ink=0.004)
        for t_ in (-1, 1): obj('end', g_box(0.08, 0.95, 0.5), mat_toon('#4a2a18'), (t_ * 1.5, 0.47, 0), parent=pw, ink=0.003)
obj('bar', g_box(9.0, 0.9, 0.08), mat_tex('wood', rep=(4, 1)), (0, 0.45, -1.4), parent=CO_, ink=0.006)
BEAMM = mat_fade('#fff2c8', emit=True); set_alpha(BEAMM, 0.03)
for k in range(3):
    obj('cwin', g_plane(1.2, 2.2), mat_emit('#fff4d8', 2.0), (-7.98, 5.0, -4 + k * 3.2), (0, P2, 0), CO_, ink=0, shadow=False)
    b_ = obj('beam', g_box(0.9, 9.0, 1.6), BEAMM, (-4.5, 2.6, -4 + k * 3.2 + 1.0), (0.0, 0, 0.95), CO_, ink=0, shadow=False)
lamp(CO_, 0, 5.5, 1.0, energy=700, col=(1.0, 0.92, 0.8), r=2.0)
def anim_court(f):
    yp = FXS.get('year', 0)
    for k, pg in enumerate(YEARS[:-1]): u_ = clamp(yp - k); pg.rotation_euler = (-math.pi * 0.95 * M_smooth(u_), 0, 0); show(pg, u_ < 0.55)
    gv = FXS.get('gavel', 0)   # 0 rest, 0..1 raise, 1..2 slam
    a = 0.0 if gv <= 0 else (1.3 * M_smooth(gv) if gv <= 1 else 1.3 * (1 - clamp((gv - 1) * 4)))
    GAVA.rotation_euler = (0, 0, a)
    sl = FXS.get('slam', -1)
    for k, r_ in enumerate(RINGS[:2]):
        o = r_['o']
        if sl < 0 or sl > 1: o.hide_render = True; continue
        o.hide_render = False; u = clamp(sl - k * 0.2); o.location = (0.35, 1.96, -3.75); s_ = 0.1 + 0.6 * u; o.scale = (s_, s_, s_); o.rotation_euler = (P2, 0, k)
        set_alpha(r_['m'], 0.8 * (1 - u))
ANIM['court'] = anim_court

# extra office detail: blinds, framed pictures + award plaques, desk clutter
for k in range(7): obj('blind', g_box(3.3, 0.035, 0.03), mat_toon('#f4f1e8'), (-3.4, 3.22 - k * 0.07, OZ + 0.08), parent=OF, ink=0.001, share='blind')
for k, (fx, fy, fw, fh, c1, c2) in enumerate(((4.15, 2.45, 0.7, 0.55, '#2f8fd0', '#f4c430'), (5.05, 2.45, 0.7, 0.55, '#3aa05a', '#f4f1e8'), (3.6, 3.2, 0.9, 0.45, '#d0302a', '#f4f1e8'))):
    obj('pfr', g_box(fw + 0.08, fh + 0.08, 0.04), mat_toon('#d9a83a', 0.3, 0.6), (fx, fy, OZ + 0.03), parent=OF, ink=0.003)
    obj('pin', g_plane(fw, fh), mat_toon(c1, 0.8), (fx, fy, OZ + 0.055), parent=OF, ink=0)
    obj('pdot', g_circle(min(fw, fh) * 0.3, 20), mat_toon(c2, 0.8), (fx, fy, OZ + 0.06), parent=OF, ink=0.001)
obj('pens', g_cyl(0.04, 0.04, 0.12, 10), mat_toon('#2b2a33'), (-0.35, 0.86, -1.95), parent=OF, ink=0.002)
for k in range(3): obj('pen', g_cyl(0.008, 0.008, 0.16, 5), mat_toon(['#d0302a', '#2f8fd0', '#f4c430'][k]), (-0.35 + (k - 1) * 0.015, 0.95, -1.95), (0.15 * (k - 1), 0, 0.1), OF, ink=0)
for k in range(3): obj('fold', g_box(0.32, 0.03, 0.24), mat_toon(['#f4c430', '#e8e2d2', '#2f8fd0'][k]), (0.55, 0.815 + k * 0.03, -1.65), (0, 0.2 * k - 0.2, 0), OF, ink=0.002)
# ================================================================== ROSA'S HOME ==================================================================
SET_X['home'] = 600; HO = grp('set_home', (600, 0, 0)); SETS['home'] = HO
SET_LOOK['home'] = ('#f0d8b0', 0.55, 0.6, (1.0, 0.9, 0.75))
SETS['home_night'] = HO; SET_X['home_night'] = 600
SET_LOOK['home_night'] = ('#26305a', 0.35, 0.0, (0.6, 0.7, 1.0))
HW_, HD_, HH_ = 7.0, 6.0, 3.0; HZ = -2.6
obj('floor', g_plane(HW_, HD_), mat_tex('wood', rep=(4, 3), rough=0.5), (0, 0, 0), (-P2, 0, 0), HO, ink=0)
obj('wback', g_plane(HW_, HH_), mat_toon('#9fc7b4', 0.9), (0, HH_ / 2, HZ), parent=HO, ink=0)
for s_ in (-1, 1): obj('wside', g_plane(HD_, HH_), mat_toon('#8fb7a4', 0.9), (s_ * HW_ / 2, HH_ / 2, 0.4), (0, -s_ * P2, 0), HO, ink=0)
obj('NOCEIL', g_plane(HW_, HD_), mat_toon('#f4ede0'), (0, HH_, 0), (P2, 0, 0), HO, ink=0)
obj('skirt', g_box(HW_, 0.14, 0.04), mat_toon('#5a3420'), (0, 0.07, HZ + 0.02), parent=HO, ink=0.003)
HWINM_D = mat_emit('#bfe6ff', 1.4); HWINM_N = mat_emit('#3a5aa0', 1.2)
HWIN = obj('hwin', g_plane(1.2, 1.1), HWINM_D, (-1.9, 1.75, HZ + 0.01), parent=HO, ink=0, shadow=False)
obj('hwf', beams([((-2.5, 1.2, HZ + 0.04), (-1.3, 1.2, HZ + 0.04)), ((-2.5, 2.3, HZ + 0.04), (-1.3, 2.3, HZ + 0.04)), ((-2.5, 1.2, HZ + 0.04), (-2.5, 2.3, HZ + 0.04)), ((-1.3, 1.2, HZ + 0.04), (-1.3, 2.3, HZ + 0.04)), ((-1.9, 1.2, HZ + 0.04), (-1.9, 2.3, HZ + 0.04))], 0.03), mat_toon('#f4ede0'), parent=HO, ink=0.003)
MOON = obj('moon', g_circle(0.14, 20), mat_emit('#f4f1d0', 3), (-1.6, 2.05, HZ + 0.015), parent=HO, ink=0, shadow=False)
CURT = []
for s_ in (-1, 1):
    cg = grp('curt', (-1.9 + s_ * 0.7, 2.4, HZ + 0.1), parent=HO); obj('c', g_plane(0.5, 1.3), mat_toon('#e0607a', 0.9), (0, -0.65, 0), parent=cg, ink=0.002); CURT.append(cg)
# extra home detail: family photos, a woven mat, a rice sack, a small altar shelf
for k, (fx, fy, c1) in enumerate(((0.35, 2.15, '#c98a3e'), (1.15, 2.25, '#2f8fd0'), (0.75, 2.6, '#e0607a'))):
    obj('hfr', g_box(0.42, 0.34, 0.03), mat_toon('#5a3420'), (fx, fy, HZ + 0.02), parent=HO, ink=0.003)
    obj('hph', g_plane(0.34, 0.26), mat_toon(c1, 0.8), (fx, fy, HZ + 0.04), parent=HO, ink=0)
    for j in range(2): obj('hfig', g_circle(0.045, 14), mat_toon('#f4ede0'), (fx - 0.06 + j * 0.12, fy + 0.02, HZ + 0.045), parent=HO, ink=0.001, share='hfig')
obj('banig', g_box(2.4, 0.01, 1.6), mat_toon('#d8b878', 0.95), (0, 0.005, -0.6), parent=HO, ink=0.002)
for k in range(6): obj('bstripe', g_box(2.4, 0.012, 0.08), mat_toon(['#c0503a', '#3a7a5a'][k % 2], 0.95), (0, 0.006, -1.25 + k * 0.26), parent=HO, ink=0, share='bstripe%d' % (k % 2))
obj('sack', g_rbox(0.5, 0.7, 0.35, 0.12, 3), mat_toon('#e8dcc0', 0.95), (2.9, 0.35, -2.1), (0, 0.3, 0), HO, ink=0.004)
obj('shelf', g_box(0.7, 0.04, 0.22), mat_toon('#5a3420'), (-0.4, 2.2, HZ + 0.12), parent=HO, ink=0.003)
obj('cand', g_cyl(0.025, 0.025, 0.12, 8), mat_toon('#f4ede0'), (-0.6, 2.28, HZ + 0.12), parent=HO, ink=0.001)
obj('flame', g_sphere(0.02, 8, 6), mat_emit('#ffcf6a', 4), (-0.6, 2.36, HZ + 0.12), parent=HO, ink=0, shadow=False)
obj('vase', g_cyl(0.05, 0.035, 0.16, 10), mat_toon('#2f8fd0'), (-0.25, 2.3, HZ + 0.12), parent=HO, ink=0.002)
for k in range(3): obj('flw', g_sphere(0.04, 8, 6), mat_toon(['#e0607a', '#f4c430', '#f4f1e8'][k]), (-0.25 + (k - 1) * 0.04, 2.42 + (k % 2) * 0.03, HZ + 0.12), parent=HO, ink=0.001)
# dresser with the drawer
DR = grp('dresser', (0.8, 0, -2.25), parent=HO)
obj('dbody', g_rbox(1.5, 1.0, 0.55, 0.03, 2), mat_tex('wood', rep=(2, 1)), (0, 0.5, 0), parent=DR, ink=0.01)
for k in (1, 2): obj('dfr', g_box(1.36, 0.27, 0.03), mat_toon('#6b3f24'), (0, 0.9 - k * 0.31 - 0.04, 0.28), parent=DR, ink=0.004); obj('knob', g_sphere(0.025, 8, 6), mat_toon('#d9a83a', 0.3, 0.6), (0, 0.9 - k * 0.31 - 0.04, 0.31), parent=DR, ink=0.002)
DRAW = grp('drawer', (0, 0.83, 0.0), parent=DR)
obj('dfront', g_box(1.36, 0.25, 0.03), mat_toon('#6b3f24'), (0, 0, 0.28), parent=DRAW, ink=0.004)
obj('dknob', g_sphere(0.025, 8, 6), mat_toon('#d9a83a', 0.3, 0.6), (0, 0, 0.31), parent=DRAW, ink=0.002)
obj('dbot', g_box(1.3, 0.02, 0.5), mat_toon('#c9a46a'), (0, -0.1, 0.02), parent=DRAW, ink=0)
for s_ in (-1, 1): obj('dsd', g_box(0.02, 0.2, 0.5), mat_toon('#c9a46a'), (s_ * 0.65, 0.0, 0.02), parent=DRAW, ink=0.002)
obj('dbk', g_box(1.3, 0.2, 0.02), mat_toon('#c9a46a'), (0, 0.0, -0.23), parent=DRAW, ink=0.002)
HCAP = make_cap('hcap', DRAW, 'cap_349', 0.065, (0.08, -0.065, 0.08), (0, 0.4, 0))
DRL = lamp(DRAW, 0.0, 0.45, 0.45, energy=0, col=(1.0, 0.85, 0.6), r=0.15)
obj('photo', g_plane(0.16, 0.2), mat_tex('photo'), (-0.3, -0.085, 0.0), (-P2, 0, 0.3), DRAW, ink=0.002)
obj('rosary', g_torus(0.08, 0.008, 24, 5), mat_toon('#8a5634'), (0.35, -0.085, 0.05), (P2, 0, 0), DRAW, ink=0)
obj('letter', g_box(0.22, 0.01, 0.14), mat_toon('#f4efe2'), (-0.05, -0.085, -0.12), (0, 0.5, 0), DRAW, ink=0.002)
obj('dtop', g_box(1.56, 0.04, 0.6), mat_toon('#5a3420'), (0, 1.02, 0), parent=DR, ink=0.004)
obj('lampb', g_cyl(0.07, 0.09, 0.3, 12), mat_toon('#d9a83a', 0.3, 0.6), (-0.5, 1.19, -0.05), parent=DR, ink=0.003)
HLS = obj('lamps', g_cone(0.2, 0.25, 16, True), mat_toon('#f4e2b8', 0.9, emit='#ffd98a', emit_s=0.0), (-0.5, 1.45, -0.05), (math.pi, 0, 0), DR, ink=0.003)
HLAMP = lamp(DR, -0.5, 1.4, 0.2, energy=60, col=(1.0, 0.78, 0.45), r=0.2)
obj('frame', g_plane(0.25, 0.3), mat_tex('photo'), (0.45, 1.2, -0.1), (-0.2, 0, 0), DR, ink=0.003)
# table with 10 coin jars (shot 10)
TB = grp('table', (0, 0, -0.9), parent=HO)
obj('ttop', g_box(3.2, 0.06, 0.8), mat_tex('wood', rep=(2, 1)), (0, 0.76, 0), parent=TB, ink=0.008)
for sx in (-1, 1):
    for sz in (-1, 1): obj('leg', g_box(0.06, 0.74, 0.06), mat_toon('#4a3020'), (sx * 1.5, 0.37, sz * 0.34), parent=TB, ink=0.004)
JARS = []
GLASSM = mat_fade('#cfe8f4'); set_alpha(GLASSM, 0.3)
for k in range(10):
    jx = -1.35 + k * 0.3
    obj('jar', lathe([(0.0, 0.0), (0.1, 0.0), (0.11, 0.22), (0.08, 0.27), (0.08, 0.3)], 16, caps=False), GLASSM, (jx, 0.79, 0), parent=TB, ink=0.002)
    obj('lid', g_cyl(0.085, 0.085, 0.03, 14), mat_toon('#d9a83a', 0.3, 0.6), (jx, 1.1, 0), parent=TB, ink=0.002)
    fill_ = obj('coins', g_cyl(0.095, 0.095, 0.2, 14), mat_toon('#d9a32e', 0.3, 0.6), (jx, 0.8, 0), parent=TB, ink=0)
    JARS.append(fill_)
CLKH2 = grp('hclock', (1.9, 2.3, HZ + 0.03), parent=HO)
obj('hcf', g_cyl(0.22, 0.22, 0.04, 20), mat_toon('#f4f1e8'), (0, 0, 0), (P2, 0, 0), CLKH2, ink=0.004)
HCH = [obj('hh', g_box(0.015, L_, 0.01), mat_toon('#1c1a1e'), (0, 0, 0.03), parent=CLKH2, ink=0) for L_ in (0.18, 0.12)]
GECKO = grp('gecko', (2.6, 1.6, HZ + 0.02), parent=HO)
obj('gb', g_sphere(0.05, 10, 6), mat_toon('#7ab48a'), (0, 0, 0), parent=GECKO, ink=0.002, smooth=True).scale = (0.6, 1.8, 0.3)
obj('gt', g_cone(0.025, 0.14, 6), mat_toon('#7ab48a'), (0, -0.15, 0), (math.pi, 0, 0), GECKO, ink=0)
obj('pic', g_plane(0.6, 0.45), mat_toon('#5a8ab0'), (-0.3, 2.3, HZ + 0.02), parent=HO, ink=0.004)
obj('crucifix', beams([((2.4, 2.1, HZ + 0.03), (2.4, 2.5, HZ + 0.03)), ((2.28, 2.38, HZ + 0.03), (2.52, 2.38, HZ + 0.03))], 0.015), mat_toon('#5a3420'), parent=HO, ink=0)
obj('mat', g_plane(1.6, 1.0), mat_toon('#c9a3c9', 0.95), (0.3, 0.005, 0.4), (-P2, 0, 0), HO, ink=0)
HROOM = lamp(HO, 0, 2.6, 0.5, energy=250, col=(1.0, 0.9, 0.75), r=1.0)
def anim_home(f):
    night = FXS.get('night', 0)
    HWIN.active_material = HWINM_N if night else HWINM_D; MOON.hide_render = not night
    HROOM.data.energy = 40 if night else 250; HLAMP.data.energy = 140 if night else 30
    HLS.active_material = mat_toon('#f4e2b8', 0.9, emit='#ffd98a', emit_s=1.2 if night else 0.2)
    dr = FXS.get('drawer', 0); DRAW.location = (0, 0.83, 0.38 * M_smooth(dr)); DRL.data.energy = 18 * M_smooth(dr) if night else 0
    for cg in CURT: cg.rotation_euler = (0.08 * math.sin(f * 0.07), 0, 0.03 * math.sin(f * 0.05))
    HCH[0].rotation_euler = (0, 0, -f * 0.002); HCH[1].rotation_euler = (0, 0, -f * 0.1)
    GECKO.location = (2.6 + 0.15 * math.sin(f * 0.02), 1.6 + 0.1 * math.sin(f * 0.031), HZ + 0.02)
    jf = FXS.get('jars', -1)
    for k, o in enumerate(JARS): lv = 0.15 if jf < 0 else 0.15 + 0.85 * clamp(jf * 10 - k); o.scale = (1, max(0.05, lv), 1); o.location = (o.location.x, 0.8 + 0.1 * max(0.05, lv), 0)
    cf = FXS.get('coindrop', -1)
    for k, c in enumerate(COINS[:4]):
        o = c['o']
        if cf < 0: o.hide_render = True; continue
        u = ((cf * 10 + k * 0.25) % 1.0); jx = -1.35 + int(cf * 10) % 10 * 0.3
        o.hide_render = False; o.location = (jx, 1.55 - 0.65 * u * u, -0.9); o.rotation_euler = (f * 0.5 + k, 0, f * 0.3)
ANIM['home'] = anim_home; ANIM['home_night'] = anim_home

# ---- atmospheric haze (non-scattering, set-coloured; interiors clear)
_W = bpy.context.scene.world; _wnt = _W.node_tree
_wout = [n_ for n_ in _wnt.nodes if n_.type == 'OUTPUT_WORLD'][0]
HAZE = _wnt.nodes.new('ShaderNodeVolumePrincipled'); _wnt.links.new(HAZE.outputs[0], _wout.inputs['Volume'])
HAZE.inputs['Color'].default_value = (0, 0, 0, 1); HAZE.inputs['Density'].default_value = 0.0
try:
    S.eevee.volumetric_start = 1.0; S.eevee.volumetric_end = 60.0; S.eevee.volumetric_tile_size = '16'; S.eevee.volumetric_samples = 16
except Exception: pass
SET_HAZE = {'street': (0.008, '#cfe8f8'), 'street_night': (0.010, '#2a3f80'), 'factory': (0.006, '#c8d6e0'), 'court': (0.004, '#f0e0c0')}
def set_haze(setname):
    d_, col_ = SET_HAZE.get(setname, (0.0, '#ffffff')); c_ = hexc(col_)
    HAZE.inputs['Density'].default_value = d_
    HAZE.inputs['Emission Color'].default_value = c_; HAZE.inputs['Emission Strength'].default_value = d_ * 0.85

def animate_sets(f, setname):
    sun.rotation_euler = (math.radians(50), 0, math.radians(-25))
    for o_ in FXG.children_recursive: o_.hide_render = True
    set_haze(setname)
    if setname in ANIM: ANIM[setname](f)
