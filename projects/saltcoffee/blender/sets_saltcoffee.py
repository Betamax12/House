# Salt Coffee sets (replaces blender/parts/d_sets_example.py via `python build.py --sets projects/saltcoffee/blender/sets_saltcoffee.py`).
# Set X offsets: kitchen 0, tongue 120, party 240.
SETS = {}; SET_X = {}; SET_LOOK = {}; ANIM = {}
RNG = random.Random(2002)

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
def lens_fade(loc, size, sx=0.0):
    """1 = fully visible, 0 = hidden when the camera is inside / right next to a transparent FX object"""
    c = FXS.get('_cam')
    if not c: return 1.0
    d = math.dist((c[0] - sx, c[1], c[2]), loc)
    return clamp((d - size * 0.8) / (size * 1.2 + 0.3))
def sag(p0, p1, d=0.6, n=10): return [(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t - d * math.sin(math.pi * t), p0[2] + (p1[2] - p0[2]) * t) for t in [i / n for i in range(n + 1)]]
def flat(name, w, h, loc, tex, parent, ry=0.0, ink=0.003):
    """a flat textured sheet lying on a surface (paper, slip, exam)"""
    return obj(name, g_plane(w, h), mat_tex(tex, unlit=True), loc, (-P2, 0, ry), parent, ink=ink, shadow=False)
def swap_tex(o, mats, key):
    m = mats.get(key)
    if m is not None and o.active_material != m: o.active_material = m
def bulbs(parent, pts, cols, r=0.05):
    out = []
    for k, p in enumerate(pts): out.append(obj('bulb', g_sphere(r, 8, 6), mat_emit(cols[k % len(cols)], 3.0), p, parent=parent, ink=0, shadow=False))
    return out

def lerp(a, b, t): return a + (b - a) * t
def steam_set(parent, n, col='#f6f2ea'):
    out = []
    for k in range(n):
        m = mat_fade(col, emit=True); o = obj('steam', g_sphere(1.0, 10, 8), m, parent=parent, ink=0, smooth=True, shadow=False); out.append({'o': o, 'm': m, 'k': k / n})
    return out
def cam_near(base, f, d=1.3):
    try: return math.dist(globals()['BYF'][f]['cam']['pos'], base) < d
    except Exception: return False
def run_steam(S_, base, f, rate=0.012, rise=0.32, size=0.016, spread=0.02, frozen=False, on=True):
    if on and cam_near(base, f): on = False
    for s in S_:
        o = s['o']
        if not on: o.hide_render = True; continue
        o.hide_render = False; u = ((f if not frozen else 0) * rate + s['k']) % 1.0
        o.location = (base[0] + spread * math.sin(u * 9 + s['k'] * 20), base[1] + u * rise, base[2] + spread * math.cos(u * 7 + s['k'] * 13))
        sc = size * (0.5 + 1.6 * u); o.scale = (sc, sc, sc); set_alpha(s['m'], 0.12 * math.sin(math.pi * u))
def mug(parent, x, z, col, inner='#5a3420', r=0.045, h=0.1, y=0.79):
    g_ = grp('mug', (x, y, z), parent=parent)
    obj('mb', lathe([(r * 0.92, 0), (r, 0.01), (r, h)], 20), mat_toon(col, 0.35), parent=g_, ink=0.003, smooth=True)
    obj('mc', g_cyl(r * 0.9, r * 0.9, 0.004, 20), mat_toon(inner, 0.2, 0.5), (0, h - 0.012, 0), parent=g_, ink=0)
    obj('mh', g_torus(r * 0.5, r * 0.13, 16, 6, math.pi * 1.2), mat_toon(col, 0.35), (r * 0.98, h * 0.5, 0), (0, 0, -P2 * 1.2), g_, ink=0.002)
    return g_
SUN_BEAM = None

# ================================================================== THE KITCHEN (sunny breakfast) ==================================================================
SET_X['kitchen'] = 0; KI = grp('set_kitchen', (0, 0, 0)); SETS['kitchen'] = KI
SET_LOOK['kitchen'] = ('#fff1d6', 0.7, 1.7, (1.0, 0.93, 0.8))
TT = 0.79   # table surface height
KR = grp('kroom', (0, 0, -1.0), parent=KI)
room(KR, 10.0, 8.0, 3.0, mat_tex('kwall', rep=(5, 2)), mat_tex('tiles', rep=(6, 5), rough=0.45), '#f4efe2', '#f4efe2')
obj('crown', g_box(10.0, 0.12, 0.1), mat_toon('#f4efe2'), (0, 2.94, -4.95), parent=KI, ink=0.004)
obj('chair_rail', g_box(10.0, 0.05, 0.04), mat_toon('#e0b070'), (0, 1.0, -4.98), parent=KI, ink=0.002)
obj('rug', g_plane(3.8, 2.5), mat_tex('rug_k'), (0.1, 0.006, -2.0), (-P2, 0, 0), KI, ink=0)
# --- breakfast table, runner, chairs
TB_ = grp('table', (0.1, 0, -1.85), parent=KI)
obj('ttop', g_rbox(3.0, 0.06, 1.15, 0.02, 2), mat_tex('wood', rep=(2, 1)), (0, 0.76, 0), parent=TB_, ink=0.008)
obj('tapron', g_box(2.8, 0.1, 1.0), mat_toon('#7a4a2a'), (0, 0.68, 0), parent=TB_, ink=0.004)
for sx in (-1, 1):
    for sz in (-1, 1): obj('tleg', lathe([(0.045, 0), (0.035, 0.1), (0.05, 0.3), (0.03, 0.55), (0.045, 0.68)], 12), mat_toon('#7a4a2a'), (sx * 1.35, 0, sz * 0.46), parent=TB_, ink=0.003, share='tleg')
obj('runner', g_plane(2.7, 0.36), mat_toon('#2f8f8a', 0.9), (0, TT + 0.002, 0.02), (-P2, 0, 0), TB_, ink=0.001)
for k in range(9): obj('rstripe', g_plane(0.05, 0.36), mat_toon('#f4efe2', 0.9), (-1.2 + k * 0.3, TT + 0.003, 0.02), (-P2, 0, 0), TB_, ink=0, share='rstripe')
CHAIRC = ['#e8506a', '#f2c230', '#2f8f8a', '#3a7ad0', '#c86a3a']
def chair(x, z, col, ry=0.0, booster=False):
    c_ = grp('chair', (x, 0, z), (0, ry, 0), KI)
    m = mat_toon(col, 0.5)
    obj('cs', g_rbox(0.46, 0.06, 0.42, 0.02, 2), m, (0, 0.44, 0), parent=c_, ink=0.004)
    obj('cb', g_rbox(0.44, 0.5, 0.05, 0.03, 2), m, (0, 0.8, -0.2), parent=c_, ink=0.004)
    for k in range(3): obj('cslat', g_box(0.04, 0.32, 0.03), mat_toon('#f4efe2'), (-0.12 + k * 0.12, 0.8, -0.17), parent=c_, ink=0.001, share='cslat')
    for sx in (-1, 1):
        for sz in (-1, 1): obj('cl', g_box(0.04, 0.44, 0.04), mat_toon('#5a3420'), (sx * 0.19, 0.22, sz * 0.17), parent=c_, ink=0.002, share='cleg')
    if booster: obj('boost', g_rbox(0.38, 0.14, 0.34, 0.04, 2), mat_toon('#f6f3ec'), (0, 0.54, 0.02), parent=c_, ink=0.003)
    return c_
for k, (x_, kid) in enumerate(((-1.05, True), (-0.38, False), (0.32, False), (0.98, True))): chair(x_, -2.72, CHAIRC[k], 0.0, kid)
chair(2.15, -1.75, CHAIRC[4], -P2)
# --- 3D mugs (Ben's blue one slides; Marco's gets the sugar), Pia's milk, Leo's cocoa
BENMUG = mug(KI, 1.6, -1.68, '#3f7fc4')
MARMUG = mug(KI, 0.32, -2.12, '#f2c230')
PIAMUG = mug(KI, -1.05, -2.08, '#f6f3ec', inner='#fbfaf6', r=0.035, h=0.12)
LEOMUG = mug(KI, 0.98, -2.08, '#e86ab0', inner='#7a4a2a', r=0.04, h=0.09)
# stirring spoons (Pia, Marco, Leo)
STIR = []
for m_, r_ in ((PIAMUG, 0.035), (MARMUG, 0.045), (LEOMUG, 0.04)):
    sp = grp('stir', (0, 0.06, 0), parent=m_)
    obj('sh', g_cyl(0.004, 0.004, 0.16, 6), mat_toon('#c9ced6', 0.2, 0.8), (r_ * 0.5, 0.05, 0), (0, 0, 0.25), sp, ink=0.001, share='stirh')
    STIR.append(sp)
# sugar bowl (pink, lid hops), its label, sugar inside
SB = grp('sugarbowl', (0.0, TT, -1.62), parent=KI)
obj('sbb', lathe([(0.05, 0), (0.08, 0.02), (0.095, 0.06), (0.085, 0.1)], 24), mat_toon('#f2a3b5', 0.35), parent=SB, ink=0.004, smooth=True)
obj('sbs', g_sphere(0.08, 16, 8), mat_toon('#fbfaf6'), (0, 0.085, 0), parent=SB, ink=0, smooth=True)
obj('sbl', g_plane(0.11, 0.055), mat_tex('lbl_sugar', unlit=True), (0, 0.055, 0.092), (-0.1, 0, 0), SB, ink=0.001)
LID = grp('lid', (0, 0.1, 0), parent=SB)
obj('lidd', lathe([(0.092, 0), (0.07, 0.025), (0.02, 0.035), (0.0, 0.036)], 24), mat_toon('#f7c6d1', 0.35), parent=LID, ink=0.003, smooth=True)
obj('lidk', g_sphere(0.018, 10, 8), mat_toon('#e86a8a'), (0, 0.045, 0), parent=LID, ink=0.002, smooth=True)
# Marco's sugar spoon (scoops from the bowl into his mug)
SPOON = grp('spoon', (0.3, TT + 0.14, -2.1), parent=KI)
obj('sph', g_cyl(0.005, 0.006, 0.17, 6), mat_toon('#c9ced6', 0.2, 0.8), (0, 0.085, 0), parent=SPOON, ink=0.0015)
SPB = obj('spb', g_sphere(0.022, 12, 8), mat_toon('#c9ced6', 0.2, 0.8), (0, 0, 0.0), parent=SPOON, ink=0.0015, smooth=True); SPB.scale = (1.0, 0.45, 1.4)
SPH = obj('spheap', g_sphere(0.019, 10, 8), mat_toon('#ffffff'), (0, 0.008, 0), parent=SPOON, ink=0.001, smooth=True)
# salt shaker (glass, salt inside, silver cap)
SHK = grp('shaker', (1.38, TT, -1.48), parent=KI)
obj('shg', lathe([(0.03, 0), (0.032, 0.01), (0.028, 0.09), (0.026, 0.1)], 18), mat_toon('#d8eef8', 0.08, 0.7), parent=SHK, ink=0.003, smooth=True)
obj('shs', g_cyl(0.026, 0.028, 0.06, 18), mat_toon('#ffffff'), (0, 0.032, 0), parent=SHK, ink=0)
obj('shc', lathe([(0.028, 0), (0.028, 0.02), (0.02, 0.035), (0.0, 0.038)], 18), mat_toon('#c3cad3', 0.2, 0.9), (0, 0.1, 0), parent=SHK, ink=0.002, smooth=True)
obj('shl', g_plane(0.035, 0.035), mat_tex('lbl_salt', unlit=True), (0, 0.05, 0.031), parent=SHK, ink=0)
# salt grains (pour + burst pools)
GRM = mat_toon('#ffffff', 0.2, 0.6)
GRAINS = [obj('grain', g_box(0.007, 0.007, 0.007), GRM, parent=KI, ink=0, share='grain', shadow=False) for _ in range(24)]
BURST = [obj('bgrain', g_box(0.018, 0.018, 0.018), mat_toon('#ffffff', 0.15, 0.8, '#ffffff', 0.4), parent=KI, ink=0.001, share='bgrain', shadow=False) for _ in range(36)]
BRND = [(R() - 0.5, R(), R() - 0.5, R()) for _ in BURST]
SGR = [obj('sgrain', g_box(0.008, 0.008, 0.008), GRM, parent=KI, ink=0, share='grain', shadow=False) for _ in range(10)]
# breakfast clutter
for k, x_ in enumerate((-1.05, -0.38, 0.32, 0.98)):
    pl = grp('plate', (x_ - 0.18, TT, -2.02), parent=KI)
    obj('pld', g_cyl(0.11, 0.09, 0.014, 24), mat_toon('#f6f3ec'), (0, 0.007, 0), parent=pl, ink=0.002, share='pld')
    obj('plt', g_circle(0.1, 24), mat_tex('plate_toast', alpha=True, unlit=True), (0, 0.016, 0), (-P2, 0, 0), pl, ink=0, share='plt')
CB_ = grp('cereal', (-0.75, TT, -2.25), (0, 0.4, 0), KI)
obj('cbx', g_box(0.16, 0.24, 0.06), mat_toon('#f2c230'), (0, 0.12, 0), parent=CB_, ink=0.003)
obj('cbf', g_plane(0.15, 0.23), mat_tex('cereal', unlit=True), (0, 0.12, 0.031), parent=CB_, ink=0)
obj('milk', lathe([(0.04, 0), (0.045, 0.02), (0.045, 0.14), (0.025, 0.18), (0.022, 0.2)], 16), mat_toon('#f6f6f2', 0.3), (-0.55, TT, -1.45), parent=KI, ink=0.003, smooth=True)
obj('milkcap', g_cyl(0.022, 0.022, 0.02, 12), mat_toon('#3a7ad0'), (-0.55, TT + 0.21, -1.45), parent=KI, ink=0.001)
obj('oj', lathe([(0.04, 0), (0.05, 0.05), (0.045, 0.16), (0.035, 0.18)], 16), mat_toon('#ffb43a', 0.15, 0.4), (-0.95, TT, -1.42), parent=KI, ink=0.003, smooth=True)
FB_ = grp('fruit', (-0.2, TT, -1.38), parent=KI)
obj('fbowl', lathe([(0.04, 0), (0.1, 0.03), (0.12, 0.06)], 20, False), mat_toon('#3a7ad0', 0.4), parent=FB_, ink=0.003, smooth=True)
for k in range(4): obj('apple', g_sphere(0.035, 10, 8), mat_toon(['#d0302a', '#7ac04a'][k % 2]), (0.05 * math.cos(k * 1.6), 0.07, 0.05 * math.sin(k * 1.6)), parent=FB_, ink=0.002, smooth=True, share='apple%d' % (k % 2))
obj('banana', g_torus(0.07, 0.016, 16, 6, 2.0), mat_toon('#f2d24a'), (0, 0.1, 0), (P2, 0.3, 0), FB_, ink=0.002)
VA = grp('vase', (0.9, TT, -1.5), parent=KI)
obj('vb', lathe([(0.03, 0), (0.045, 0.05), (0.025, 0.12), (0.03, 0.14)], 16), mat_toon('#2f8f8a', 0.3), parent=VA, ink=0.003, smooth=True)
for k in range(5):
    a_ = k * 1.25; obj('stem', g_cyl(0.003, 0.003, 0.14, 4), mat_toon('#3f8a3a'), (0.02 * math.cos(a_), 0.2, 0.02 * math.sin(a_)), (0.2 * math.sin(a_), 0, 0.2 * math.cos(a_)), VA, ink=0, share='vstem')
    obj('bloom', g_sphere(0.022, 8, 6), mat_toon(['#e8506a', '#f2c230', '#f4efe2', '#e86ab0', '#ff7a3a'][k]), (0.045 * math.cos(a_), 0.27, 0.045 * math.sin(a_)), parent=VA, ink=0.002, share='bloom%d' % k)
flat('news', 0.28, 0.36, (1.78, TT + 0.004, -1.35), 'news', KI, ry=0.5)
obj('napk', g_box(0.12, 0.08, 0.04), mat_toon('#c9ced6', 0.3, 0.7), (-0.2, TT + 0.04, -1.9), parent=KI, ink=0.002)
for k in range(4): obj('napp', g_box(0.11, 0.07, 0.004), mat_toon('#f6f3ec'), (-0.2, TT + 0.045, -1.9 + 0.006 * (k - 1.5)), parent=KI, ink=0, share='napp')
# cobweb on the untouched sugar bowl (late)
WEB = grp('web', (0.0, TT, -1.62), parent=KI); WEBM = mat_toon('#f6f6f6', 0.3)
for k in range(7):
    a_ = k * 0.9; obj('ws', g_tube([(0.0, 0.17, 0.0), (0.08 * math.cos(a_), 0.11, 0.08 * math.sin(a_)), (0.13 * math.cos(a_), 0.02, 0.13 * math.sin(a_))], 0.0012, 4), WEBM, parent=WEB, ink=0, share='ws%d' % k)
for r_ in (0.04, 0.07, 0.1): obj('wr', g_torus(r_, 0.0011, 24, 3), WEBM, (0, 0.165 - r_ * 0.6, 0), (P2, 0, 0), WEB, ink=0, share='wr%d' % int(r_ * 100))
obj('spider', g_sphere(0.008, 8, 6), mat_toon('#2b2a33'), (0.04, 0.14, 0.02), parent=WEB, ink=0.001)
# --- the back wall: counter run, sink, window, stove + kettle, hood, shelves, hoop, clock, calendar, hutch
CAB = mat_toon('#5fa8a0', 0.6)
obj('base', g_box(5.6, 0.86, 0.6), CAB, (-1.1, 0.43, -4.68), parent=KI, ink=0.008)
for k in range(8):
    x_ = -3.65 + k * 0.7
    if abs(x_ - 1.0) < 0.4: continue
    obj('door', g_rbox(0.62, 0.7, 0.03, 0.02, 2), mat_toon('#7ac0b8', 0.6), (x_, 0.45, -4.37), parent=KI, ink=0.003, share='cdoor')
    obj('knob', g_sphere(0.018, 8, 6), mat_toon('#e0b04a', 0.2, 0.8), (x_ + 0.24, 0.65, -4.34), parent=KI, ink=0.001, share='cknob')
obj('ctop', g_rbox(5.7, 0.05, 0.66, 0.015, 2), mat_toon('#efe8dc', 0.3), (-1.1, 0.885, -4.66), parent=KI, ink=0.004)
obj('splash', g_plane(5.6, 0.62), mat_tex('backsplash', rep=(5, 1)), (-1.1, 1.22, -4.985), parent=KI, ink=0)
obj('sink', g_box(0.7, 0.04, 0.42), mat_toon('#9aa4ae', 0.2, 0.8), (-1.9, 0.9, -4.66), parent=KI, ink=0.004)
obj('sinkin', g_plane(0.62, 0.36), mat_toon('#6a7480', 0.3, 0.7), (-1.9, 0.915, -4.66), (-P2, 0, 0), KI, ink=0)
obj('faucet', g_tube([(-1.9, 0.9, -4.9), (-1.9, 1.15, -4.9), (-1.9, 1.2, -4.8), (-1.9, 1.12, -4.7)], 0.014, 8), mat_toon('#c9ced6', 0.15, 0.9), parent=KI, ink=0.002)
obj('dsoap', lathe([(0.03, 0), (0.03, 0.12), (0.01, 0.15)], 12), mat_toon('#7ac04a', 0.2), (-1.45, 0.91, -4.8), parent=KI, ink=0.002, smooth=True)
for k in range(3): obj('dplate', g_cyl(0.1, 0.1, 0.012, 20), mat_toon('#f6f3ec'), (-2.45, 1.0, -4.8 + k * 0.03), (P2 * 0.9, 0, 0), KI, ink=0.002, share='dplate')
# window + garden view, frame, sill, curtains, plants, birds
WINX = -1.9
obj('wview', g_plane(1.6, 1.15), mat_tex('garden', unlit=True), (WINX, 1.95, -4.99), parent=KI, ink=0, shadow=False)
obj('wframe', beams([((WINX - 0.82, 1.36, -4.97), (WINX + 0.82, 1.36, -4.97)), ((WINX - 0.82, 2.54, -4.97), (WINX + 0.82, 2.54, -4.97)), ((WINX - 0.82, 1.36, -4.97), (WINX - 0.82, 2.54, -4.97)),
                      ((WINX + 0.82, 1.36, -4.97), (WINX + 0.82, 2.54, -4.97)), ((WINX, 1.36, -4.97), (WINX, 2.54, -4.97)), ((WINX - 0.82, 1.95, -4.97), (WINX + 0.82, 1.95, -4.97))], 0.035), mat_toon('#f6f3ec'), parent=KI, ink=0.003)
obj('wsill', g_box(1.8, 0.04, 0.16), mat_toon('#f6f3ec'), (WINX, 1.33, -4.92), parent=KI, ink=0.003)
CURT = []
for s_ in (-1, 1):
    cg = grp('curt', (WINX + s_ * 0.95, 2.6, -4.93), parent=KI)
    obj('cu', g_rbox(0.36, 1.25, 0.04, 0.02, 2), mat_toon('#f2c8c8', 0.9), (0, -0.62, 0), parent=cg, ink=0.004, share='curt')
    for k in range(4): obj('cdot', g_circle(0.03, 10), mat_toon('#e8506a'), (-0.1 + (k % 2) * 0.2, -0.3 - k * 0.25, 0.022), parent=cg, ink=0, share='cdot')
    CURT.append(cg)
obj('crod', g_cyl(0.015, 0.015, 2.3, 8), mat_toon('#b07a45'), (WINX, 2.62, -4.92), (0, 0, P2), KI, ink=0.002)
LEAVES = []
for k, x_ in enumerate((WINX - 0.6, WINX - 0.1, WINX + 0.5)):
    obj('pot', g_cyl(0.07, 0.055, 0.12, 14), mat_toon('#c86a3a'), (x_, 1.41, -4.9), parent=KI, ink=0.003, share='pot')
    lg = grp('plant', (x_, 1.47, -4.9), parent=KI); LEAVES.append(lg)
    for j in range(5): obj('leaf', g_sphere(0.05, 8, 6), mat_toon(['#3f8a3a', '#5aae4a'][j % 2]), (0.04 * math.cos(j * 1.3), 0.04 + 0.03 * j, 0.04 * math.sin(j * 1.3)), parent=lg, ink=0.002, share='leaf%d' % (j % 2))
BIRDS = []
for k in range(3):
    bg_ = grp('bird', (WINX, 2.0, -4.975), parent=KI)
    obj('bb', g_sphere(0.03, 8, 6), mat_toon(['#3a7ad0', '#e8506a', '#f2c230'][k]), parent=bg_, ink=0.002, smooth=True)
    W_ = [obj('bw', g_plane(0.05, 0.02), mat_toon('#2b2a33'), (s_ * 0.03, 0.01, 0), parent=bg_, ink=0, shadow=False) for s_ in (-1, 1)]
    BIRDS.append((bg_, W_))
# stove, kettle, hood
STX = 1.0
obj('stove', g_box(0.76, 0.86, 0.62), mat_toon('#f6f3ec', 0.35), (STX, 0.43, -4.68), parent=KI, ink=0.008)
obj('ovenw', g_rbox(0.5, 0.3, 0.02, 0.03, 2), mat_toon('#2b2a33', 0.2, 0.6), (STX, 0.42, -4.37), parent=KI, ink=0.003)
obj('ovenh', g_cyl(0.012, 0.012, 0.5, 8), mat_toon('#c9ced6', 0.15, 0.9), (STX, 0.66, -4.33), (0, 0, P2), KI, ink=0.001)
for k in range(4): obj('sknob', g_cyl(0.025, 0.025, 0.02, 12), mat_toon('#2b2a33'), (STX - 0.24 + k * 0.16, 0.78, -4.36), (P2, 0, 0), KI, ink=0.001, share='sknob')
for sx in (-1, 1):
    for sz in (-1, 1): obj('burner', g_torus(0.08, 0.012, 20, 6), mat_toon('#2b2a33'), (STX + sx * 0.18, 0.875, -4.68 + sz * 0.15), (P2, 0, 0), KI, ink=0, share='burner')
KET = grp('kettle', (STX - 0.18, 0.88, -4.55), parent=KI)
obj('kb', lathe([(0.08, 0), (0.1, 0.04), (0.09, 0.13), (0.04, 0.17), (0.0, 0.18)], 20), mat_toon('#d0302a', 0.25, 0.5), parent=KET, ink=0.004, smooth=True)
obj('ksp', g_cone(0.025, 0.14, 10), mat_toon('#d0302a', 0.25, 0.5), (0.11, 0.1, 0), (0, 0, -0.9), KET, ink=0.003)
obj('kh', g_torus(0.06, 0.01, 16, 6, math.pi), mat_toon('#2b2a33'), (0, 0.18, 0), parent=KET, ink=0.002)
obj('hood', g_rbox(0.8, 0.3, 0.5, 0.03, 2, 0.6, 0.7), mat_toon('#c9ced6', 0.3, 0.7), (STX, 2.05, -4.75), parent=KI, ink=0.006)
obj('hoodc', g_box(0.3, 0.75, 0.3), mat_toon('#c9ced6', 0.3, 0.7), (STX, 2.6, -4.85), parent=KI, ink=0.004)
# utensil rail + hoop sign (texture swaps at the end) + open jar shelf
obj('urail', g_cyl(0.01, 0.01, 0.8, 8), mat_toon('#c9ced6', 0.15, 0.9), (-0.1, 1.72, -4.94), (0, 0, P2), KI, ink=0.001)
for k, (L_, col_) in enumerate(((0.28, '#c9ced6'), (0.24, '#e8506a'), (0.3, '#3a7ad0'), (0.22, '#c9ced6'))):
    x_ = -0.4 + k * 0.2; obj('ut', g_box(0.02, L_, 0.01), mat_toon('#5a3420'), (x_, 1.72 - L_ / 2, -4.93), parent=KI, ink=0.001)
    obj('uth', g_sphere(0.035, 10, 6) if k % 2 else g_box(0.07, 0.05, 0.01), mat_toon(col_), (x_, 1.72 - L_ - 0.02, -4.93), parent=KI, ink=0.002)
HOOPM = {'sweet': mat_tex('hoop_sweet', alpha=True, unlit=True), 'salty': mat_tex('hoop_salty', alpha=True, unlit=True)}
HOOP = grp('hoopg', (-0.1, 2.3, -4.95), parent=KI)
HOOPF = obj('hoop', g_circle(0.32, 40), HOOPM['sweet'], (0, 0, 0.012), parent=HOOP, ink=0)
obj('hoopr', g_torus(0.32, 0.018, 40, 8), mat_toon('#b07a45'), (0, 0, 0.012), parent=HOOP, ink=0.002)
SH_ = grp('jarshelf', (-3.3, 0, -4.86), parent=KI)
for k, y_ in enumerate((1.5, 1.95)): obj('jsb', g_box(0.9, 0.035, 0.24), mat_toon('#a06a3a'), (0, y_, 0), parent=SH_, ink=0.003, share='jsb')
for s_ in (-1, 1): obj('jbr', g_box(0.03, 0.55, 0.22), mat_toon('#a06a3a'), (s_ * 0.44, 1.72, 0), parent=SH_, ink=0.002, share='jbr')
for k, (lbl, col_) in enumerate((('lbl_sugar', '#ffffff'), ('lbl_flour', '#f2e6c8'), ('lbl_rice', '#f6f3ec'))):
    x_ = -0.28 + k * 0.28
    obj('jar', lathe([(0.07, 0), (0.075, 0.02), (0.075, 0.2), (0.06, 0.22)], 18), mat_toon('#d8eef8', 0.08, 0.7), (x_, 1.52, 0), parent=SH_, ink=0.003, smooth=True, share='jar')
    obj('jfill', g_cyl(0.065, 0.065, 0.14, 16), mat_toon(col_), (x_, 1.6, 0), parent=SH_, ink=0)
    obj('jlid', g_cyl(0.07, 0.07, 0.03, 16), mat_toon('#b07a45'), (x_, 1.755, 0), parent=SH_, ink=0.002, share='jlid')
    obj('jlbl', g_plane(0.1, 0.1), mat_tex(lbl, unlit=True), (x_, 1.62, 0.077), parent=SH_, ink=0)
books(SH_, 0.0, 1.97, 0.0, 6, 0.6)
# clock
CLK = grp('clock', (1.8, 2.45, -4.95), parent=KI)
obj('cf', g_cyl(0.2, 0.2, 0.05, 28), mat_toon('#f6f3ec'), (0, 0, 0), (P2, 0, 0), CLK, ink=0.006)
obj('cr', g_torus(0.2, 0.02, 28, 6), mat_toon('#e8506a'), (0, 0, 0.02), parent=CLK, ink=0.002)
for k in range(12): obj('tick', g_box(0.012, 0.03, 0.005), mat_toon('#2b1f1c'), (0.16 * math.sin(k * 0.5236), 0.16 * math.cos(k * 0.5236), 0.03), (0, 0, -k * 0.5236), CLK, ink=0, share='tick')
CLKH = [grp('h', (0, 0, 0.035), parent=CLK) for _ in range(2)]
obj('hh', g_box(0.018, 0.1, 0.008), mat_toon('#2b1f1c'), (0, 0.05, 0), parent=CLKH[0], ink=0)
obj('hm', g_box(0.012, 0.15, 0.008), mat_toon('#2b1f1c'), (0, 0.075, 0), parent=CLKH[1], ink=0)
# calendar (page texture swaps; the old page flips up on each new day)
CALM = {k: mat_tex('cal_' + k, unlit=True) for k in ('mon', 'd1', 'd2', 'd5', 'd30')}
CALG = grp('calendar', (2.7, 1.75, -4.96), parent=KI)
obj('calb', g_box(0.8, 1.06, 0.03), mat_toon('#b07a45'), (0, 0, 0), parent=CALG, ink=0.004)
CALF = obj('calf', g_plane(0.74, 0.99), CALM['mon'], (0, 0, 0.018), parent=CALG, ink=0)
obj('nail', g_sphere(0.015, 8, 6), mat_toon('#2b2a33'), (0, 0.52, 0.02), parent=CALG, ink=0.001)
FLIPG = grp('flip', (0, 0.495, 0.024), parent=CALG)
FLIPP = obj('flipp', g_plane(0.74, 0.99), CALM['mon'], (0, -0.495, 0), parent=FLIPG, ink=0.001, shadow=False)
# hutch with plates and cups
HU = grp('hutch', (3.9, 0, -4.72), parent=KI)
obj('hb', g_box(1.3, 0.9, 0.5), mat_toon('#e8506a', 0.6), (0, 0.45, 0), parent=HU, ink=0.008)
for s_ in (-1, 1): obj('hd', g_rbox(0.58, 0.7, 0.03, 0.02, 2), mat_toon('#f07a8a', 0.6), (s_ * 0.31, 0.45, 0.26), parent=HU, ink=0.003, share='hd')
obj('hut', g_box(1.3, 1.2, 0.3), mat_toon('#e8506a', 0.6), (0, 1.55, -0.1), parent=HU, ink=0.006)
for k in range(2): obj('hsh', g_box(1.2, 0.03, 0.26), mat_toon('#f6f3ec'), (0, 1.3 + k * 0.45, -0.06), parent=HU, ink=0.002, share='hsh')
for k in range(6):
    obj('hplate', g_cyl(0.13, 0.13, 0.015, 20), mat_toon(['#3a7ad0', '#f2c230', '#2f8f8a'][k % 3]), (-0.45 + (k % 3) * 0.45, 1.45 + (k // 3) * 0.45, 0.02), (P2 * 0.85, 0, 0), HU, ink=0.002, share='hplate%d' % (k % 3))
obj('radio', g_rbox(0.4, 0.22, 0.16, 0.04, 2), mat_toon('#2f8f8a'), (0.2, 1.01, 0.05), parent=HU, ink=0.004)
obj('rgrill', g_circle(0.07, 16), mat_toon('#f6f3ec'), (0.1, 1.02, 0.135), parent=HU, ink=0.001)
# fridge (left), magnets, kid drawing
FR_ = grp('fridge', (-4.4, 0, -4.4), parent=KI)
obj('fb', g_rbox(0.85, 1.95, 0.7, 0.08, 3), mat_toon('#d8eee8', 0.35), (0, 0.975, 0), parent=FR_, ink=0.01)
obj('fsplit', g_box(0.86, 0.02, 0.01), mat_toon('#a8bcb6'), (0, 1.35, 0.355), parent=FR_, ink=0)
obj('fhand', g_rbox(0.04, 0.4, 0.05, 0.015, 2), mat_toon('#c9ced6', 0.15, 0.9), (0.33, 1.6, 0.38), parent=FR_, ink=0.002)
obj('fart', g_plane(0.3, 0.38), mat_tex('fridge_art', unlit=True), (-0.08, 1.0, 0.357), (0, 0, 0.05), FR_, ink=0.002)
for k in range(6): obj('mag', g_cyl(0.025, 0.025, 0.015, 10), mat_toon(['#e8506a', '#f2c230', '#3a7ad0', '#7ac04a'][k % 4]), (-0.3 + (k % 3) * 0.2, 1.55 + (k // 3) * 0.2, 0.36), (P2, 0, 0), FR_, ink=0.001, share='mag%d' % (k % 4))
# right wall: door, coat hooks, family photo, backpack, sneakers
obj('door', g_rbox(0.05, 2.1, 0.9, 0.02, 2), mat_toon('#c88a4a'), (4.96, 1.05, -2.6), parent=KI, ink=0.006)
obj('dknob', g_sphere(0.03, 8, 6), mat_toon('#e0b04a', 0.2, 0.8), (4.92, 1.0, -2.25), parent=KI, ink=0.001)
obj('hooks', g_box(0.04, 0.08, 1.0), mat_toon('#5a3420'), (4.97, 1.7, -0.9), parent=KI, ink=0.002)
for k, col_ in enumerate(('#e8506a', '#3a7ad0', '#f2c230')): obj('coat', g_rbox(0.1, 0.65, 0.3, 0.05, 2), mat_toon(col_, 0.9), (4.88, 1.35, -1.25 + k * 0.33), parent=KI, ink=0.004)
obj('photo', g_box(0.02, 0.45, 0.6), mat_toon('#e0b04a'), (4.97, 1.9, 0.6), parent=KI, ink=0.002)
obj('photoi', g_plane(0.52, 0.38), mat_toon('#7ac8ff'), (4.955, 1.9, 0.6), (0, -P2, 0), KI, ink=0)
obj('bpack', g_rbox(0.35, 0.42, 0.2, 0.06, 2), mat_toon('#3a7ad0'), (4.5, 0.21, -3.6), (0, 0.3, 0), KI, ink=0.004)
for k in range(2): obj('shoe', g_rbox(0.1, 0.07, 0.24, 0.03, 2), mat_toon('#e8506a'), (4.3 + k * 0.14, 0.035, -1.6), (0, 0.2 * k, 0), KI, ink=0.002, share='shoe')
BALL = obj('ball', g_sphere(0.09, 14, 10), mat_toon('#f2c230'), (-1.9, 0.09, -0.4), parent=KI, ink=0.003, smooth=True)
# the cat (alive: tail swishes, head bobs; freezes with the kitchen)
CAT = grp('cat', (-2.15, 0, -1.35), (0, 0.5, 0), KI); CATC = mat_toon('#e8963a', 0.8)
obj('cbody', g_sphere(0.16, 14, 10), CATC, (0, 0.17, 0), parent=CAT, ink=0.004, smooth=True).scale = (1.0, 0.95, 1.35)
CATH = grp('chead', (0, 0.36, 0.17), parent=CAT)
obj('ch', g_sphere(0.1, 14, 10), CATC, parent=CATH, ink=0.004, smooth=True)
for s_ in (-1, 1):
    obj('ear', g_cone(0.04, 0.07, 6), CATC, (s_ * 0.055, 0.09, 0), (0, 0, -s_ * 0.3), CATH, ink=0.002, share='ear')
    obj('ceye', g_sphere(0.014, 8, 6), mat_toon('#2b2a33'), (s_ * 0.035, 0.015, 0.088), parent=CATH, ink=0, share='ceye')
obj('cnose', g_sphere(0.01, 6, 4), mat_toon('#e8506a'), (0, -0.01, 0.1), parent=CATH, ink=0)
TAIL = [obj('tail', g_sphere(0.028, 8, 6), CATC, parent=CAT, ink=0.002, smooth=True, share='tail') for _ in range(8)]
obj('cbowl', g_cyl(0.08, 0.07, 0.05, 16), mat_toon('#3a7ad0'), (-2.6, 0.025, -1.0), parent=KI, ink=0.002)
# pendant lamps over the table
PEND = []
for x_ in (-0.55, 0.75):
    pg = grp('pend', (x_, 3.0, -1.85), parent=KI); PEND.append(pg)
    obj('cord', g_cyl(0.006, 0.006, 0.65, 6), mat_toon('#2b2a33'), (0, -0.33, 0), parent=pg, ink=0)
    obj('shade', g_cyl(0.06, 0.22, 0.2, 20, False), mat_toon('#2f8f8a', 0.4), (0, -0.74, 0), parent=pg, ink=0.004)
    obj('bulb', g_sphere(0.05, 10, 8), mat_emit('#fff2c8', 4.0), (0, -0.84, 0), parent=pg, ink=0, shadow=False)
    lamp(pg, 0, -0.9, 0, energy=25, col=(1.0, 0.88, 0.65), r=0.2)
# sun beams through the window
BEAMM_K = mat_fade('#fff4d0', emit=True); set_alpha(BEAMM_K, 0.02)
for k in range(2): obj('kbeam', g_box(0.5, 3.4, 0.9), BEAMM_K, (WINX + 0.6 + k * 0.5, 1.3, -3.6), (0.55, 0, -0.45), KI, ink=0, shadow=False)
# steam (Ben's mug, Marco's mug, kettle)
BSTEAM = steam_set(KI, 5); KSTEAM = steam_set(KI, 6); MSTEAM = steam_set(KI, 4)
# chat bubble (Leo's group chat), reaction balls
BUBM = {'chat1': mat_tex('chat1', unlit=True), 'chat2': mat_tex('chat2', unlit=True)}
BUB = grp('bubble', (1.02, 1.75, -2.3), parent=KI)
obj('bubb', g_rbox(0.66, 0.5, 0.05, 0.06, 3), mat_toon('#ffffff', 0.4), (0, 0, -0.03), parent=BUB, ink=0.006)
BUBF = obj('bubf', g_plane(0.62, 0.465), BUBM['chat1'], (0, 0, 0.0), parent=BUB, ink=0, shadow=False)
obj('bubt', g_cone(0.06, 0.14, 4), mat_toon('#ffffff', 0.4), (-0.2, -0.3, -0.03), (0, 0, 2.6), BUB, ink=0.004)
REACT = [obj('react', g_sphere(0.05, 14, 10), mat_tex('chat_react', unlit=True), parent=KI, ink=0.002, smooth=True, share='react', shadow=False) for _ in range(6)]
HEARTS = [obj('heart', g_plane(0.12, 0.12), mat_tex('heart_t', alpha=True, unlit=True), parent=KI, ink=0, share='heart', shadow=False) for _ in range(6)]
lamp(KI, WINX + 0.3, 2.2, -3.4, energy=150, col=(1.0, 0.92, 0.75), r=1.2)
lamp(KI, 1.5, 2.6, -0.2, energy=110, col=(1.0, 0.95, 0.85), r=1.5)
lamp(KI, -2.8, 2.4, -1.0, energy=70, col=(1.0, 0.9, 0.8), r=1.5)

def k_place(o, p): o.location = p
def anim_kitchen(f):
    fz = FXS.get('freeze', 0)
    CLKH[0].rotation_euler = (0, 0, -f * 0.003); CLKH[1].rotation_euler = (0, 0, -f * 0.04)
    for k, pg in enumerate(PEND): pg.rotation_euler = (0.03 * math.sin(f * 0.05 + k) * (0 if fz else 1), 0, 0.03 * math.cos(f * 0.04 + k) * (0 if fz else 1))
    for k, cg in enumerate(CURT): cg.rotation_euler = (0.03 * math.sin(f * 0.06 + k * 2), 0, 0.02 * math.sin(f * 0.05 + k))
    for k, lg in enumerate(LEAVES): lg.rotation_euler = (0.08 * math.sin(f * 0.07 + k), 0, 0.06 * math.sin(f * 0.05 + k * 2))
    for k, (bg_, W_) in enumerate(BIRDS):
        u = ((f * 0.006 + k * 0.37) % 1.0); bg_.location = (WINX - 0.75 + 1.5 * u, 1.55 + 0.75 * ((k * 0.31) % 1) + 0.06 * math.sin(f * 0.2 + k), -4.975)
        bg_.hide_render = False
        for s_, w in zip((-1, 1), W_): w.rotation_euler = (0, s_ * 0.9 * math.sin(f * 1.3 + k), 0)
    # cat
    tw = 0 if fz else 1
    CATH.rotation_euler = (0.08 * math.sin(f * 0.06) * tw, 0.3 * math.sin(f * 0.025) * tw, 0)
    for j, t in enumerate(TAIL):
        u = j / 7; sw = math.sin((f if not fz else 452) * 0.12 - j * 0.6) * 0.06 * u
        t.location = (sw, 0.1 + 0.32 * u * u, -0.2 - 0.1 * u)
    BALL.location = (-1.9 + 0.05 * math.sin(f * 0.03), 0.09, -0.4)
    BALL.rotation_euler = (f * 0.03, 0, 0)
    # mugs
    sl = FXS.get('slide', 0); show(BENMUG, FXS.get('benmug', 0) and not FXS.get('anahold', 0))
    BENMUG.location = (lerp(1.6, -0.38, sl), TT, lerp(-1.68, -2.08, sl)); BENMUG.rotation_euler = (0, sl * 1.6, 0)
    show(MARMUG, FXS.get('marcomug', 0)); stand = FXS.get('stand', 0)
    show(PIAMUG, not stand); show(LEOMUG, not stand)
    for k, sp in enumerate(STIR):
        sp.rotation_euler = (0, f * 0.35 + k if FXS.get('stir', 0) else k * 1.3, 0)
    sp_ = STIR[1]; sp_.hide_render = FXS.get('scoop', -1) >= 0
    for c in sp_.children_recursive: c.hide_render = sp_.hide_render
    run_steam(BSTEAM, (BENMUG.location[0], TT + 0.12, BENMUG.location[2]), f, frozen=fz, on=bool(FXS.get('benmug', 0)) and not FXS.get('anahold', 0))
    run_steam(MSTEAM, (0.32, TT + 0.12, -2.12), f + 20, frozen=fz, on=bool(FXS.get('marcomug', 0)))
    run_steam(KSTEAM, (STX - 0.03, 1.02, -4.52), f, rate=0.018, rise=0.6, size=0.05, spread=0.05, frozen=False)
    # salt shaker on the table (hidden while Ben holds it as a card prop), hop and spin when five hands reach for it
    show(SHK, not FXS.get('held', 0))
    rc = FXS.get('reach', 0)
    if FXS.get('shaker', 'ben') == 'center':
        hop_ = 0.14 * math.sin(math.pi * clamp(rc)) if rc < 1 else 0.02 * abs(math.sin(f * 0.3))
        SHK.location = (0.35, TT + hop_, -1.5); SHK.rotation_euler = (0, rc * 6.283 + (f * 0.05 if rc >= 1 else 0), 0.15 * math.sin(f * 0.4) * (1 if rc > 0 else 0))
    else: SHK.location = (1.38, TT, -1.48); SHK.rotation_euler = (0, 0.3, 0)
    # salt grains pouring from Ben's hand into his mug
    po = FXS.get('pour', 0); src = (1.7, 0.98, -1.7); dst = (BENMUG.location[0] + 0.01, TT + 0.1, BENMUG.location[2])
    nvis = int(len(GRAINS) * po)
    for k, gr in enumerate(GRAINS):
        if k >= nvis: gr.hide_render = True; continue
        gr.hide_render = False; u = ((f * 0.07 + k * 0.137) % 1.0)
        gr.location = (lerp(src[0], dst[0], u) + 0.012 * math.sin(k * 7.1), lerp(src[1], dst[1], u * u), lerp(src[2], dst[2], u) + 0.012 * math.cos(k * 3.3)); gr.rotation_euler = (f * 0.3 + k, k, f * 0.2)
    # Marco's spoonfuls of sugar
    sc = FXS.get('scoop', -1)
    if sc < 0:
        show(SPOON, False)
        for gr in SGR: gr.hide_render = True
    else:
        show(SPOON, True); k_, t_ = int(sc), sc - int(sc)
        bowl, cup = (0.0, TT + 0.13, -1.62), (0.3, TT + 0.17, -2.1)
        if k_ >= 4: p_, tilt, heap = cup, 1.2, False
        elif t_ < 0.3: u = t_ / 0.3; p_, tilt, heap = (bowl[0], bowl[1] - 0.05 * math.sin(math.pi * u), bowl[2]), 0.3, u > 0.5
        elif t_ < 0.75: u = M_smooth((t_ - 0.3) / 0.45); p_, tilt, heap = (lerp(bowl[0], cup[0], u), lerp(bowl[1], cup[1], u) + 0.12 * math.sin(math.pi * u), lerp(bowl[2], cup[2], u)), 0.3, True
        else: u = (t_ - 0.75) / 0.25; p_, tilt, heap = cup, 0.3 + 1.0 * u, u < 0.5
        SPOON.location = p_; SPOON.rotation_euler = (tilt, 0.4, 0.2); SPH.hide_render = not heap
        pouring = t_ >= 0.75 and k_ < 4
        for j, gr in enumerate(SGR):
            if not pouring: gr.hide_render = True; continue
            gr.hide_render = False; u2 = ((t_ - 0.75) * 4 * 1.6 + j * 0.1) % 1.0
            gr.location = (cup[0] + 0.01 * math.sin(j * 3), cup[1] - 0.02 - u2 * 0.08, cup[2] + 0.01 * math.cos(j * 5))
    # calendar
    CALF.active_material = CALM.get(FXS.get('cal', 'mon'), CALM['mon'])
    fl = FXS.get('flip', -1)
    if fl < 0: show(FLIPG, False)
    else:
        show(FLIPG, True); FLIPP.active_material = CALM.get(FXS.get('calprev', 'mon'), CALM['mon']); FLIPG.rotation_euler = (-2.9 * M_smooth(fl), 0, 0.2 * math.sin(fl * 3))
    cp = FXS.get('calpulse', 0); s_ = 1 + 0.12 * math.sin(math.pi * cp) if cp > 0 else 1.0; CALG.scale = (s_, s_, s_)
    CALG.rotation_euler = (0, 0, 0.05 * math.sin(math.pi * cp * 3) if cp > 0 else 0)
    # chat bubble + reactions
    b = FXS.get('bub', 0)
    if not b: show(BUB, False)
    else:
        show(BUB, True); BUBF.active_material = BUBM[FXS.get('bubk', 'chat1')]
        s_ = max(0.001, FXS.get('bubs', 1)) * (1.0 if b == 1 else 1.25); BUB.scale = (s_, s_, s_)
        BUB.location = (1.02, 1.75 + 0.02 * math.sin(f * 0.1), -2.3) if b == 1 else (0.25, 1.95 + 0.02 * math.sin(f * 0.1), -2.3)
        BUB.rotation_euler = (0, 0.15 * math.sin(f * 0.05), 0.03 * math.sin(f * 0.07))
    rx = FXS.get('react', 0); pool = REACT if b == 1 else HEARTS
    for o_ in REACT + HEARTS: o_.hide_render = True
    if b and rx > 0:
        cx, cy = (BUB.location[0], BUB.location[1])
        for k, o_ in enumerate(pool):
            u = clamp(rx * 1.6 - k * 0.12)
            if u <= 0: continue
            o_.hide_render = False; a_ = k * 1.05
            o_.location = (cx + (0.3 + 0.12 * u) * math.cos(a_) * (1.25 if b == 2 else 1), cy + (0.22 + 0.25 * u) * math.sin(a_) * 0.8 + 0.15 * u, -2.25)
            sc_ = min(1.0, u * 4); o_.scale = (sc_, sc_, sc_); o_.rotation_euler = (0, 0.3 * math.sin(f * 0.2 + k), 0.2 * math.sin(f * 0.15 + k))
    # the bet: bills (and a few coins) slapped onto the table between Marco and Leo
    bl = FXS.get('bills', -1)
    for k, b_ in enumerate(BILLS):
        o = b_['o']
        if bl < 0 or k >= 6: o.hide_render = True; continue
        o.hide_render = False; u = clamp(bl * 1.4 - k * 0.08); land = (0.6 + 0.12 * math.cos(k * 2.1), TT + 0.004 + k * 0.002, -2.0 + 0.08 * math.sin(k * 1.7))
        o.location = (land[0], lerp(1.35, land[1], M_smooth(u)), land[2]); o.rotation_euler = (-P2, 0, k * 0.7 + (1 - u) * 4); o.scale = (1.3, 1.3, 1.3)
    for k, c_ in enumerate(COINS):
        o = c_['o']
        if bl < 0 or k >= 5: o.hide_render = True; continue
        o.hide_render = False; u = clamp(bl * 1.3 - k * 0.1 - 0.2)
        o.location = (0.75 + 0.06 * k, lerp(1.2, TT + 0.007, M_smooth(u)) + 0.04 * math.sin(math.pi * u), -1.88 + 0.03 * k); o.rotation_euler = (0, u * 8 + k, 0)
    # sugar bowl lid pops off ("no sugar in it": it's still full)
    ld = FXS.get('lid', -1)
    if ld < 0: LID.location = (0, 0.1, 0); LID.rotation_euler = (0, 0, 0)
    else: LID.location = (0.06 * ld, 0.1 + 0.16 * math.sin(math.pi * min(1, ld * 1.2)), 0.04 * ld); LID.rotation_euler = (0.5 * ld, 0, -0.9 * ld)
    show(WEB, FXS.get('web', 0))
    # sparkles
    sp = FXS.get('spark', 0)
    for k, a in enumerate(AMB):
        o = a['o']
        if not sp: o.hide_render = True; continue
        o.hide_render = False; ang = f * 0.09 + k * 0.45
        c0, rr = {1: ((0.0, 1.45, -2.3), (1.1, 0.25)), 2: ((-0.38, 1.35, -2.4), (0.35, 0.25)), 3: ((0.35, 1.0, -1.5), (0.35, 0.3))}[sp]
        o.location = (c0[0] + rr[0] * math.cos(ang), c0[1] + rr[1] * math.sin(ang * 1.3 + k), c0[2] + 0.15 * math.sin(ang)); s_ = 0.012 + 0.012 * abs(math.sin(f * 0.4 + k)); o.scale = (s_, s_, s_)
    # the fly buzzing around the sugar bowl
    if FXS.get('fly', 0):
        show(FLY, True); a_ = f * 0.21
        FLY.location = (0.15 * math.cos(a_) + 0.03 * math.sin(f * 1.3), TT + 0.22 + 0.06 * math.sin(f * 0.37), -1.62 + 0.12 * math.sin(a_ * 1.4))
        for s_, w in zip((-1, 1), WINGS): w.rotation_euler = (0, 0, s_ * 0.8 * math.sin(f * 3.1))
    # salt burst when everyone reaches
    bu = FXS.get('burst', -1)
    for k, o in enumerate(BURST):
        if bu < 0: o.hide_render = True; continue
        rx_, ry_, rz_, rs = BRND[k]; t = clamp(bu * 1.2 - rs * 0.15)
        if t <= 0: o.hide_render = True; continue
        o.hide_render = False
        o.location = (0.35 + rx_ * 1.2 * t, TT + 0.15 + (0.6 + ry_ * 0.6) * t - 1.0 * t * t, -1.5 + rz_ * 0.9 * t); o.rotation_euler = (f * 0.3 + k, f * 0.2, k)
    # hoop sign: HOME SWEET HOME -> HOME SALTY HOME (spins once)
    HOOPF.active_material = HOOPM.get(FXS.get('hoop', 'sweet'), HOOPM['sweet'])
    hf = FXS.get('hoopflip', -1); HOOP.rotation_euler = (0, 6.283 * M_smooth(hf) if hf >= 0 else 0.0, 0.04 * math.sin(f * 0.05))
ANIM['kitchen'] = anim_kitchen

# ================================================================== INSIDE THE MOUTH (taste-sensor land) ==================================================================
SET_X['tongue'] = 120; TO = grp('set_tongue', (120, 0, 0), parent=None); SETS['tongue'] = TO
SET_LOOK['tongue'] = ('#3a0f1a', 0.6, 1.4, (1.0, 0.8, 0.82))
TCX = 0.6   # mouth centre (local x)
# tongue surface: wide pink slab with a centre groove, papillae bumps
obj('tongue', g_rbox(9.6, 0.4, 10.0, 0.18, 3), mat_tex('tongue', rep=(3, 3), rough=0.35), (TCX, -0.2, -2.0), parent=TO, ink=0.01)
obj('groove', g_box(0.12, 0.02, 8.5), mat_toon('#c85a72', 0.4), (TCX, 0.002, -2.2), parent=TO, ink=0)
PAPM = mat_toon('#f08aa0', 0.35, 0.4)
for k in range(110):
    x_ = TCX + (R() - 0.5) * 9.0; z_ = -6.6 + R() * 8.5
    if abs(x_ - TCX) < 0.15: continue
    obj('pap', g_sphere(0.05, 8, 6), PAPM, (x_, 0.0, z_), parent=TO, ink=0.002, smooth=True, share='pap').scale = (1, 0.6, 1)
# mouth cave: squashed dark-red dome around everything, glossy back wall + throat
cave = obj('cave', g_sphere(1.0, 32, 20), mat_tex('mouthwall', rep=(4, 2), rough=0.3), (TCX, 1.0, -2.0), parent=TO, ink=0, smooth=True); cave.scale = (7.0, 5.5, 9.0)
for p in cave.data.polygons: p.flip()
obj('throat', g_sphere(1.0, 24, 16), mat_toon('#2a0610', 0.9, 0.0), (TCX, 1.6, -9.2), parent=TO, ink=0, smooth=True).scale = (1.8, 1.6, 0.4)
UVU = grp('uvula', (TCX, 4.6, -7.2), parent=TO)
obj('uvs', g_cyl(0.16, 0.3, 1.0, 16), mat_toon('#e0607a', 0.3, 0.4), (0, -0.5, 0), parent=UVU, ink=0.008, smooth=True)
obj('uvb', g_sphere(0.3, 16, 12), mat_toon('#e0607a', 0.3, 0.4), (0, -1.0, 0), parent=UVU, ink=0.008, smooth=True)
# teeth rows down both sides (upper and lower), big glossy molars
TEETH = mat_toon('#fbf8f0', 0.15, 0.6)
for s_ in (-1, 1):
    for k in range(6):
        z_ = -6.0 + k * 1.45; x_ = TCX + s_ * (4.6 - 0.25 * abs(k - 2.5) * 0.4)
        obj('tlo', g_rbox(0.8, 0.9, 1.1, 0.25, 3), TEETH, (x_, 0.35, z_), parent=TO, ink=0.012, share='tooth')
        obj('tup', g_rbox(0.8, 0.9, 1.1, 0.25, 3), TEETH, (x_ - s_ * 0.2, 4.0, z_), parent=TO, ink=0.012, share='tooth')
    obj('gum', g_rbox(1.2, 0.5, 9.0, 0.25, 3), mat_toon('#d84a68', 0.35, 0.3), (TCX + s_ * 4.8, -0.05, -2.6), parent=TO, ink=0.008, share='gum')
    obj('gumu', g_rbox(1.2, 0.5, 9.0, 0.25, 3), mat_toon('#d84a68', 0.35, 0.3), (TCX + s_ * 4.6, 4.5, -2.6), parent=TO, ink=0.008, share='gum')
# pedestals for the sensors
PEDM = mat_toon('#e8708e', 0.3, 0.4)
BSP = [(-1.3, -2.9), (-0.5, -3.2), (0.3, -3.0), (1.1, -3.3)]; SWP = [(1.6, -0.9), (2.3, -1.3)]
for x_, z_ in BSP + SWP:
    obj('ped', lathe([(0.32, 0), (0.3, 0.05), (0.26, 0.25), (0.3, 0.3), (0.0, 0.3)], 24), PEDM, (x_, 0, z_), parent=TO, ink=0.006, smooth=True, share='ped')
    obj('pedr', g_torus(0.29, 0.02, 24, 6), mat_toon('#e86a8a'), (x_, 0.29, z_), (P2, 0, 0), TO, ink=0, share='pedr')
# signs: BITTER (red, flashes while screaming) and SWEET (pink)
SGB = grp('sgb', (-0.1, 2.25, -4.1), parent=TO)
obj('sgbb', g_rbox(2.3, 0.75, 0.08, 0.06, 2), mat_toon('#3a1018'), (0, 0, -0.05), parent=SGB, ink=0.008)
SGBF = obj('sgbf', g_plane(2.2, 0.66), mat_tex('sign_bitter', unlit=True), (0, 0, 0), parent=SGB, ink=0)
for s_ in (-1, 1): obj('sgbp', g_cyl(0.025, 0.025, 2.0, 8), mat_toon('#c9ced6', 0.2, 0.8), (s_ * 0.9, -1.2, -0.08), parent=SGB, ink=0.002, share='sgp')
BLB = bulbs(SGB, [(-1.1 + k * 0.2, 0.42, 0.02) for k in range(12)], ['#ff4a4a', '#ffd84a'])
SGS = grp('sgs', (2.4, 1.6, -2.1), (0, -0.5, 0), TO)
obj('sgsb', g_rbox(1.5, 0.55, 0.08, 0.06, 2), mat_toon('#fbd0dc'), (0, 0, -0.05), parent=SGS, ink=0.008)
obj('sgsf', g_plane(1.42, 0.48), mat_tex('sign_sweet', unlit=True), (0, 0, 0), parent=SGS, ink=0)
obj('sgsp', g_cyl(0.025, 0.025, 1.3, 8), mat_toon('#c9ced6', 0.2, 0.8), (0, -0.9, -0.08), parent=SGS, ink=0.002, share='sgp')
# coffee drops (dark brown, falling from above onto the bitter sensors, splash rings)
DRM = mat_toon('#5a3420', 0.1, 0.7)
DROPS = []
for k in range(8):
    g_ = grp('cdrop', parent=TO); obj('dd', g_sphere(0.09, 12, 10), DRM, parent=g_, ink=0.004, smooth=True, share='cdd'); obj('dc', g_cone(0.088, 0.16, 12), DRM, (0, 0.11, 0), parent=g_, ink=0.004, share='cdc')
    DROPS.append((g_, BSP[k % 4][0] + (R() - 0.5) * 0.9, BSP[k % 4][1] + 0.5 + (R() - 0.5) * 0.4, R()))
PUDM = mat_toon('#6a4026', 0.1, 0.7)
PUD = [obj('pud', g_circle(0.3, 20), PUDM, (x_ + 0.3, 0.012, z_ + 0.45), (-P2, 0, 0), TO, ink=0.002, share='pud') for x_, z_ in BSP]
# sugar cubes (rain toward the sweet sensors) and salt crystals (slide toward the bitter ones)
CUBEM = mat_toon('#ffffff', 0.4, 0.3)
CUBES = [(obj('cube', g_rbox(0.16, 0.16, 0.16, 0.02, 2), CUBEM, parent=TO, ink=0.006, share='cube'), SWP[k % 2][0] + (R() - 0.5) * 0.7, SWP[k % 2][1] + 0.4 + (R() - 0.5) * 0.4, R()) for k in range(10)]
SALTM = mat_toon('#eef8ff', 0.08, 0.9, '#ffffff', 0.25)
SALTS = [(obj('xtal', g_octa(0.11), SALTM, parent=TO, ink=0.006, share='xtal'), BSP[k % 4][0] + (R() - 0.5) * 0.5, BSP[k % 4][1] + 0.55 + (R() - 0.5) * 0.3, R()) for k in range(10)]
# big 3D chocolate bar and caramel blob that rise out of the tongue in s22
CHOC = grp('choc3d', (-0.2, 0, -1.0), (0, 0.4, 0), TO)
obj('cbar', g_rbox(0.9, 0.16, 0.5, 0.03, 2), mat_toon('#5a3018', 0.3, 0.4), (0, 0.08, 0), parent=CHOC, ink=0.008)
for i in range(3):
    for j in range(2): obj('csq', g_rbox(0.26, 0.06, 0.2, 0.02, 2), mat_toon('#6a3a1e', 0.3, 0.4), (-0.3 + i * 0.3, 0.18, -0.11 + j * 0.22), parent=CHOC, ink=0.004, share='csq')
obj('cwrap', g_box(0.92, 0.18, 0.3), mat_tex('choc', unlit=True), (0.25, 0.08, 0.0), parent=CHOC, ink=0.004)
CARA = grp('cara3d', (1.6, 0, -0.4), parent=TO); CARM = mat_toon('#e0962a', 0.1, 0.8)
obj('cblob', g_sphere(0.3, 20, 14), CARM, (0, 0.2, 0), parent=CARA, ink=0.008, smooth=True).scale = (1.2, 0.7, 1.0)
for k in range(4): obj('cdrip', g_tube([(0.25 * math.cos(k * 1.6), 0.25, 0.22 * math.sin(k * 1.6)), (0.34 * math.cos(k * 1.6), 0.1, 0.3 * math.sin(k * 1.6)), (0.36 * math.cos(k * 1.6), 0.0, 0.32 * math.sin(k * 1.6))], 0.05, 8), CARM, parent=CARA, ink=0.004)
# warm wet highlights
lamp(TO, TCX, 3.6, -1.5, energy=320, col=(1.0, 0.75, 0.78), r=1.5)
lamp(TO, TCX - 2.5, 2.0, 1.0, energy=180, col=(1.0, 0.85, 0.85), r=1.2)
lamp(TO, TCX + 2.5, 2.4, -5.0, energy=160, col=(1.0, 0.55, 0.6), r=1.2)
SENL = lamp(TO, -0.1, 1.6, -2.5, energy=0, col=(1.0, 0.3, 0.3), r=0.6)

def anim_tongue(f):
    UVU.rotation_euler = (0.12 * math.sin(f * 0.11), 0, 0.15 * math.sin(f * 0.07))
    scream = FXS.get('rings', 0) and not FXS.get('calm', 0)
    for k, b in enumerate(BLB if isinstance(BLB, list) else []):
        b.hide_render = bool(scream and (k + f // 4) % 2)
    SGB.rotation_euler = (0, 0, 0.05 * math.sin(f * 0.9) if scream else 0.01 * math.sin(f * 0.05))
    try: SENL.data.energy = 220 * (0.5 + 0.5 * math.sin(f * 0.8)) if scream else 0
    except Exception: pass
    # coffee rain
    dr = FXS.get('drops', 0)
    for g_, x_, z_, ph in DROPS:
        if not dr: show(g_, False); continue
        show(g_, True); u = (f * 0.035 + ph) % 1.0; g_.location = (x_, 3.8 - 3.6 * u * u, z_); s_ = 1 + 0.15 * math.sin(f * 0.5 + ph * 9); g_.scale = (1 / s_, s_, 1 / s_)
    for k, p in enumerate(PUD): s_ = min(1.0, max(0.05, (f - 1360) / 60.0)); p.scale = (s_, s_, s_)
    # sugar cubes: -1 hidden, ramp 0..1 fall + bounce, then sit
    sg = FXS.get('sugar', -1)
    for o, x_, z_, ph in CUBES:
        if sg < 0: o.hide_render = True; continue
        o.hide_render = False; u = clamp(sg * 1.5 - ph * 0.5)
        y_ = 3.2 * (1 - u) ** 2 + 0.38 + 0.1 * abs(math.sin(u * 9)) * (1 - u)
        o.location = (x_, y_, z_); o.rotation_euler = ((1 - u) * 6 + ph, ph * 3 + (1 - u) * 4, 0)
    # salt crystals slide in from the front, bounce onto the bitter pedestals and glow
    sa = FXS.get('salt', -1)
    for o, x_, z_, ph in SALTS:
        if sa < 0: o.hide_render = True; continue
        o.hide_render = False; u = M_smooth(clamp(sa * 1.4 - ph * 0.4))
        o.location = (x_ + 1.6 * (1 - u), 0.08 + 0.35 * math.sin(math.pi * u) + 0.25 * u, z_ + 3.0 * (1 - u)); o.rotation_euler = (f * 0.1 + ph, f * 0.15, ph)
        s_ = 1.0 + (0.15 * math.sin(f * 0.3 + ph * 6) if u >= 1 else 0); o.scale = (s_, s_, s_)
    # shock rings: angry rings over the bitter sensors, happy ones over the sweet sensors
    ra = FXS.get('rings', 0); swr = FXS.get('sweetrings', 0)
    for k, r_ in enumerate(RINGS):
        o = r_['o']
        if k < 2 and ra:
            c_ = BSP[(k * 2 + int(f // 18)) % 4]; u = (f * 0.055 + k * 0.5) % 1.0
            o.hide_render = False; o.location = (c_[0], 1.4, c_[1]); s_ = 0.15 + 0.6 * u; o.scale = (s_, s_, s_); o.rotation_euler = (0, 0, k * 1.3 + f * 0.05); set_alpha(r_['m'], 0.85 * (1 - u))
        elif k >= 2 and swr:
            c_ = SWP[k - 2]; u = (f * 0.05 + (k - 2) * 0.5) % 1.0
            o.hide_render = False; o.location = (c_[0], 1.4, c_[1]); s_ = 0.15 + 0.5 * u; o.scale = (s_, s_, s_); o.rotation_euler = (0, 0, f * 0.05); set_alpha(r_['m'], 0.85 * (1 - u))
    ch = FXS.get('choc', -1); ca = FXS.get('cara', -1)
    if ch < 0: show(CHOC, False)
    else: show(CHOC, True); u = M_smooth(ch); CHOC.location = (-0.2, -0.3 * (1 - u) + 0.05 * math.sin(f * 0.1), -1.0); CHOC.rotation_euler = (0, 0.4 + 0.2 * math.sin(f * 0.04), 0)
    if ca < 0: show(CARA, False)
    else: show(CARA, True); u = M_smooth(ca); s_ = max(0.01, u) * (1 + 0.05 * math.sin(f * 0.2)); CARA.scale = (s_, s_ * (1 + 0.06 * math.sin(f * 0.25)), s_)
    if FXS.get('spark', 0):
        for k, a in enumerate(AMB):
            o = a['o']; o.hide_render = False; ang = f * 0.07 + k * 0.45
            o.location = (0.6 + 1.6 * math.cos(ang), 1.3 + 0.6 * math.sin(ang * 1.3 + k), -1.6 + 0.6 * math.sin(ang)); s_ = 0.02 + 0.02 * abs(math.sin(f * 0.4 + k)); o.scale = (s_, s_, s_)
ANIM['tongue'] = anim_tongue

# ================================================================== THE TOO-LOUD PARTY (volume knob = salt) ==================================================================
SET_X['party'] = 240; PA = grp('set_party', (240, 0, 0)); SETS['party'] = PA
SET_LOOK['party'] = ('#1a1036', 0.5, 0.8, (0.7, 0.6, 1.0))
PR = grp('proom', (0, 0, -1.0), parent=PA)
room(PR, 9.0, 7.0, 3.0, mat_tex('partywall', rep=(4, 2)), mat_tex('partyfloor', rep=(5, 4), rough=0.3), '#2a1a4a', '#f2c230')
obj('pwin', g_plane(1.8, 1.2), mat_tex('night', unlit=True), (-1.6, 1.8, -4.49), parent=PA, ink=0, shadow=False)
obj('pwinf', beams([((-2.5, 1.2, -4.47), (-0.7, 1.2, -4.47)), ((-2.5, 2.4, -4.47), (-0.7, 2.4, -4.47)), ((-2.5, 1.2, -4.47), (-2.5, 2.4, -4.47)), ((-0.7, 1.2, -4.47), (-0.7, 2.4, -4.47)), ((-1.6, 1.2, -4.47), (-1.6, 2.4, -4.47))], 0.035), mat_toon('#f6f3ec'), parent=PA, ink=0.003)
obj('banner', g_plane(2.6, 0.55), mat_tex('banner', alpha=True, unlit=True), (0.9, 2.6, -4.45), parent=PA, ink=0)
LIGHTS = bulbs(PA, [p for p in sag((-4.3, 2.8, -4.4), (4.3, 2.8, -4.4), 0.35, 22)], ['#ff4a8a', '#4ad8ff', '#ffd84a', '#7aff6a'])
LIGHTS2 = bulbs(PA, [p for p in sag((-4.3, 2.85, -0.5), (-4.3, 2.85, -4.3), 0.3, 14)], ['#ff4a8a', '#4ad8ff', '#ffd84a'])
DISCO = grp('disco', (1.0, 2.6, -2.4), parent=PA)
obj('dball', g_sphere(0.28, 14, 10), mat_toon('#d8dce6', 0.05, 1.0), parent=DISCO, ink=0.004)
obj('dcord', g_cyl(0.006, 0.006, 0.4, 6), mat_toon('#2b2a33'), (0, 0.48, 0), parent=DISCO, ink=0)
DLAMPS = []
for k, col_ in enumerate(((1.0, 0.3, 0.6), (0.3, 0.8, 1.0), (1.0, 0.85, 0.3))): DLAMPS.append(lamp(PA, 1.0, 2.2, -2.4, energy=180, col=col_, r=0.3))
DOTS = []
for k in range(14):
    m_ = mat_emit(['#ff4a8a', '#4ad8ff', '#ffd84a', '#7aff6a'][k % 4], 3.0); DOTS.append(obj('ddot', g_circle(0.08, 12), m_, parent=PA, ink=0, shadow=False))
# speakers (cones pump), DJ table with mixer, VOLUME label, dial + knob
SPK = []
for x_ in (0.65, 2.3):
    sg_ = grp('spk', (x_, 0, -3.55), (0, -0.2 if x_ > 1.5 else 0.2, 0), PA)
    obj('sb', g_rbox(0.6, 1.3, 0.5, 0.04, 2), mat_toon('#1e1a2a', 0.5), (0, 0.65, 0), parent=sg_, ink=0.008, share='spkb')
    obj('sf', g_plane(0.56, 1.26), mat_tex('speaker', unlit=False), (0, 0.65, 0.252), parent=sg_, ink=0, share='spkf')
    cones = [obj('cone', g_cyl(0.2 - 0.08 * j, 0.06, 0.08, 20), mat_toon('#3a3448', 0.3, 0.5), (0, 0.42 + j * 0.5, 0.27), (P2, 0, 0), sg_, ink=0.004) for j in range(2)]
    SPK.append(cones)
DJ = grp('dj', (1.45, 0, -3.2), parent=PA)
obj('djt', g_rbox(1.0, 0.9, 0.55, 0.04, 2), mat_toon('#3a2a5a', 0.5), (0, 0.45, 0), parent=DJ, ink=0.008)
obj('djf', g_plane(0.96, 0.4), mat_toon('#ff4a8a', 0.4, 0, '#ff4a8a', 1.5), (0, 0.5, 0.277), parent=DJ, ink=0)
MIX = grp('mixer', (0, 1.0, 0.0), (0.5, 0, 0), DJ)
obj('mb', g_rbox(0.8, 0.12, 0.45, 0.03, 2), mat_toon('#2b2a33', 0.3, 0.5), parent=MIX, ink=0.006)
obj('vlab', g_plane(0.4, 0.1), mat_tex('volume', alpha=True, unlit=True), (0.0, 0.065, -0.14), (-P2, 0, 0), MIX, ink=0)
obj('dial', g_circle(0.15, 32), mat_tex('dial', alpha=True, unlit=True), (0.0, 0.064, 0.06), (-P2, 0, 0), MIX, ink=0)
KNOB = grp('knob', (0.0, 0.07, 0.06), parent=MIX)
obj('kb', g_cyl(0.07, 0.08, 0.07, 24), mat_toon('#e8e2f0', 0.2, 0.6), (0, 0.035, 0), parent=KNOB, ink=0.004)
obj('kp', g_box(0.014, 0.012, 0.06), mat_toon('#ff2a4a', 0.3, 0, '#ff2a4a', 1.0), (0, 0.075, 0.03), parent=KNOB, ink=0)
for k in range(6): obj('fader', g_box(0.03, 0.03, 0.05), mat_toon(['#4ad8ff', '#ffd84a'][k % 2]), (-0.33 + k * 0.03 if k < 3 else 0.27 + (k - 3) * 0.03, 0.07, 0.05), parent=MIX, ink=0.001, share='fader%d' % (k % 2))
# balloons, couch, snack table, confetti
BALLS_ = []
for k in range(9):
    x_ = -4.0 + k * 1.0 if k < 5 else 3.0 + (k - 5) * 0.35; z_ = -4.2 if k < 5 else -1.0 - (k - 5) * 0.6
    bg_ = grp('balloon', (x_, 2.2 + 0.25 * (k % 3), z_), parent=PA); BALLS_.append(bg_)
    obj('bl', g_sphere(0.2, 14, 10), mat_toon(['#ff4a8a', '#4ad8ff', '#ffd84a', '#7aff6a', '#c86aff'][k % 5], 0.15, 0.6), parent=bg_, ink=0.004, smooth=True).scale = (1, 1.2, 1)
    obj('bs', g_cyl(0.003, 0.003, 0.9, 4), mat_toon('#f6f3ec'), (0, -0.7, 0), parent=bg_, ink=0)
obj('couch', g_rbox(2.0, 0.5, 0.8, 0.12, 3), mat_toon('#e8506a', 0.8), (-2.8, 0.25, -3.7), parent=PA, ink=0.008)
obj('couchb', g_rbox(2.0, 0.6, 0.25, 0.1, 3), mat_toon('#e8506a', 0.8), (-2.8, 0.75, -4.05), parent=PA, ink=0.008)
for s_ in (-1, 1): obj('carm', g_rbox(0.25, 0.65, 0.8, 0.1, 3), mat_toon('#e8506a', 0.8), (-2.8 + s_ * 1.0, 0.33, -3.7), parent=PA, ink=0.006, share='carm')
obj('snt', g_rbox(1.2, 0.08, 0.6, 0.03, 2), mat_toon('#f6f3ec'), (3.3, 0.74, -3.6), parent=PA, ink=0.006)
for s_ in (-1, 1): obj('snl', g_box(0.05, 0.72, 0.5), mat_toon('#f6f3ec'), (3.3 + s_ * 0.55, 0.36, -3.6), parent=PA, ink=0.003, share='snl')
for k in range(4): obj('cup', g_cyl(0.045, 0.035, 0.12, 12), mat_toon('#e83a4a'), (2.9 + k * 0.22, 0.84, -3.5), parent=PA, ink=0.003, share='pcup')
obj('chips', g_sphere(0.18, 14, 8), mat_toon('#ffd84a'), (3.5, 0.82, -3.7), parent=PA, ink=0.004, smooth=True).scale = (1, 0.4, 1)
CONF = [obj('conf', g_plane(0.04, 0.025), mat_emit(['#ff4a8a', '#4ad8ff', '#ffd84a', '#7aff6a'][k % 4], 1.5), parent=PA, ink=0, share='conf%d' % (k % 4), shadow=False) for k in range(40)]
CRND = [(R() * 7 - 3.5, R(), R() * 4 - 4.0, R()) for _ in CONF]
# sound rings out of the speakers (PRING pool, fades with fx.rings)
PRING = []
for k in range(6):
    m = mat_fade('#ff7af0', emit=True); PRING.append({'o': obj('pring', g_torus(1.0, 0.04, 40, 6), m, parent=PA, ink=0, shadow=False), 'm': m, 'k': k / 3.0})
lamp(PA, 0.0, 2.6, -1.0, energy=120, col=(0.8, 0.6, 1.0), r=1.5)
lamp(PA, 1.45, 1.8, -2.4, energy=90, col=(1.0, 0.8, 0.9), r=0.6)

def anim_party(f):
    kn = FXS.get('knob', 1.0); rg = FXS.get('rings', 1.0); beat = abs(math.sin(f * 0.42)) * (0.3 + 0.7 * kn)
    KNOB.rotation_euler = (0, -(-2.4 + 4.8 * kn), 0)
    DISCO.rotation_euler = (0, f * 0.05, 0)
    for k, L in enumerate(DLAMPS):
        a_ = f * 0.08 + k * 2.1; L.location = (1.0 + 1.5 * math.cos(a_), 2.0, -2.4 + 1.2 * math.sin(a_))
        try: L.data.energy = 60 + 200 * kn * (0.5 + 0.5 * math.sin(f * 0.3 + k))
        except Exception: pass
    for k, d in enumerate(DOTS):
        a_ = f * 0.03 + k * 0.45; d.location = (1.0 + 3.6 * math.cos(a_), 1.1 + 0.9 * math.sin(a_ * 1.7 + k), -4.48); d.rotation_euler = (0, 0, 0)
    for k, b in enumerate(LIGHTS + LIGHTS2 if isinstance(LIGHTS, list) else []): b.hide_render = bool((k + f // (3 if kn > 0.5 else 9)) % 3 == 0)
    for cones in SPK:
        for j, c in enumerate(cones): s_ = 1 + 0.25 * beat * (1 if j == 0 else 0.6); c.scale = (s_, 1 + 0.6 * beat, s_)
    for k, bg_ in enumerate(BALLS_): bg_.rotation_euler = (0.06 * math.sin(f * 0.05 + k) + 0.05 * beat * kn, 0, 0.06 * math.cos(f * 0.04 + k))
    for k, o in enumerate(CONF):
        x_, ph, z_, r_ = CRND[k]; u = (f * (0.004 + 0.004 * r_) + ph) % 1.0
        o.location = (x_ + 0.2 * math.sin(f * 0.05 + k), 2.9 - 2.9 * u, z_); o.rotation_euler = (f * 0.1 + k, f * 0.13, k)
    for r_ in PRING:
        o = r_['o']
        if rg <= 0.01: o.hide_render = True; continue
        o.hide_render = False; side = int(r_['k'] * 3) % 2; u = (f * 0.06 * (0.4 + 0.6 * kn) + r_['k']) % 1.0
        o.location = ((0.65, 2.3)[side], 0.9, -3.2 + 0.5 * u); s_ = 0.12 + 0.4 * u * (0.4 + 0.6 * kn); o.scale = (s_, s_, s_); set_alpha(r_['m'], 0.8 * (1 - u) * rg)
ANIM['party'] = anim_party

# ---- atmospheric haze (non-scattering, set-coloured)
_W = bpy.context.scene.world; _wnt = _W.node_tree
_wout = [n_ for n_ in _wnt.nodes if n_.type == 'OUTPUT_WORLD'][0]
HAZE = _wnt.nodes.new('ShaderNodeVolumePrincipled'); _wnt.links.new(HAZE.outputs[0], _wout.inputs['Volume'])
HAZE.inputs['Color'].default_value = (0, 0, 0, 1); HAZE.inputs['Density'].default_value = 0.0
try:
    S.eevee.volumetric_start = 1.0; S.eevee.volumetric_end = 80.0; S.eevee.volumetric_tile_size = '16'; S.eevee.volumetric_samples = 16
except Exception: pass
SET_HAZE = {'kitchen': (0.004, '#fff2d8'), 'tongue': (0.003, '#f8c0c8'), 'party': (0.01, '#7a5ad8')}
def set_haze(setname):
    d_, col_ = SET_HAZE.get(setname, (0.0, '#ffffff')); c_ = hexc(col_)
    HAZE.inputs['Density'].default_value = d_
    HAZE.inputs['Emission Color'].default_value = c_; HAZE.inputs['Emission Strength'].default_value = d_ * 0.85

def animate_sets(f, setname):
    sun.rotation_euler = (math.radians(50), 0, math.radians(-25))
    for o_ in FXG.children_recursive: o_.hide_render = True
    set_haze(setname)
    if setname in ANIM: ANIM[setname](f)
