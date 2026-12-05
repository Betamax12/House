# Grown Up sets (replaces blender/parts/d_sets_example.py via `python build.py --sets projects/grownup/blender/sets_grownup.py`).
# Set X offsets: bedroom 0, apartment 120, office 240, concept stage 360, street 480. Day/night looks share one group.
SETS = {}; SET_X = {}; SET_LOOK = {}; ANIM = {}
RNG = random.Random(2034)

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
def g_star(r=0.12, ri=0.05, t=0.03):
    bm = bmesh.new(); pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else ri; pts.append((math.cos(a) * rr, math.sin(a) * rr))
    F = [bm.verts.new((x, y, t / 2)) for x, y in pts]; Bk = [bm.verts.new((x, y, -t / 2)) for x, y in pts]
    cf = bm.verts.new((0, 0, t / 2)); cb = bm.verts.new((0, 0, -t / 2))
    for k in range(10):
        j = (k + 1) % 10; bm.faces.new([cf, F[k], F[j]]); bm.faces.new([cb, Bk[j], Bk[k]]); bm.faces.new([F[k], Bk[k], Bk[j], F[j]])
    return bm
def flat(name, w, h, loc, tex, parent, ry=0.0, ink=0.003, alpha=False):
    return obj(name, g_plane(w, h), mat_tex(tex, alpha=alpha, unlit=True), loc, (-P2, 0, ry), parent, ink=ink, shadow=False)
def M_smooth(x): x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10)
def M_back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def pop(o, u, base=1.0):
    s_ = max(0.001, base * u); o.scale = (s_, s_, s_)
def puff_burst(pool, c, u, size=0.25, spread=0.6):
    for k, p in enumerate(pool):
        o = p['o']
        if u < 0 or u >= 1: o.hide_render = True; continue
        o.hide_render = False; a_ = k * 2.39; r0 = p['r']
        o.location = (c[0] + math.cos(a_) * spread * u * (0.6 + r0[0] * 0.6), c[1] + 0.2 * u + (r0[1] - 0.5) * spread * u, c[2] + math.sin(a_) * spread * 0.5 * u)
        s_ = size * (0.4 + 1.2 * u) * (0.7 + 0.6 * r0[2]); o.scale = (s_, s_, s_); set_alpha(p['m'], 0.85 * (1 - u))
def calendar(parent, loc, nums, start):
    """tear-off countdown pad: face texture swaps, an X slashes on, the old page flips up and away"""
    G = grp('calendar', loc, parent=parent)
    obj('calb', g_box(0.62, 0.8, 0.03), mat_toon('#b07a45'), (0, 0, 0), parent=G, ink=0.004)
    obj('calring', g_box(0.56, 0.04, 0.05), mat_toon('#c3cad3', 0.2, 0.8), (0, 0.38, 0.03), parent=G, ink=0.002)
    for k in range(6): obj('ringl', g_torus(0.018, 0.005, 10, 4), mat_toon('#c3cad3', 0.2, 0.8), (-0.22 + k * 0.088, 0.38, 0.04), (0, P2, 0), G, ink=0, share='ringl')
    for k in range(5): obj('pad', g_box(0.56, 0.71, 0.004), mat_toon('#f4efe2'), (0, -0.02, 0.018 + k * 0.004), parent=G, ink=0.0015, share='pad')
    M_ = {n: mat_tex('cal_' + n, unlit=True) for n in nums}
    face = obj('calf', g_plane(0.56, 0.71), M_[start], (0, -0.02, 0.041), parent=G, ink=0)
    X_ = obj('calx', g_plane(0.5, 0.5), mat_tex('xmark', alpha=True, unlit=True), (0, -0.04, 0.045), parent=G, ink=0, shadow=False)
    FG = grp('flip', (0, 0.335, 0.047), parent=G)
    FP = obj('flipp', g_plane(0.56, 0.71), M_[start], (0, -0.355, 0), parent=FG, ink=0.001, shadow=False)
    FX_ = obj('flipx', g_plane(0.5, 0.5), mat_tex('xmark', alpha=True, unlit=True), (0, -0.375, 0.003), parent=FG, ink=0, shadow=False)
    return {'g': G, 'face': face, 'x': X_, 'fg': FG, 'fp': FP, 'fx': FX_, 'm': M_}
def run_calendar(C, base_loc):
    cal = FXS.get('cal'); m = C['m']
    if cal in m: C['face'].active_material = m[cal]
    xs = FXS.get('x', 0); C['x'].hide_render = xs <= 0.01; pop(C['x'], xs)
    fl = FXS.get('flip', -1)
    if fl < 0: show(C['fg'], False)
    else:
        show(C['fg'], True); C['fp'].active_material = m.get(FXS.get('calprev', cal), C['face'].active_material)
        C['fx'].hide_render = not FXS.get('prevx', 0)
        C['fg'].rotation_euler = (-2.9 * M_smooth(fl), 0, 0.25 * math.sin(fl * 3))
def paper_flight(pool, src, u, f, spread=1.0, up=1.2):
    for k, o in enumerate(pool):
        if u <= 0 or u >= 1: o.hide_render = True; continue
        uu = clamp(u * 1.3 - k * 0.04)
        if uu <= 0: o.hide_render = True; continue
        o.hide_render = False; a_ = k * 1.9
        o.location = (src[0] + math.cos(a_) * spread * uu, src[1] + up * uu - 1.1 * uu * uu, src[2] + 0.4 * math.sin(a_) * uu + 0.3 * uu)
        o.rotation_euler = (f * 0.2 + k, f * 0.15 + k * 2, f * 0.1)
SPOT = []
def spot(parent, loc, rot, energy=400, col=(1, 1, 1), size=0.6, blend=0.3):
    L = bpy.data.lights.new('sp', 'SPOT'); L.energy = energy; L.color = col; L.spot_size = size; L.spot_blend = blend; L.shadow_soft_size = 0.05
    lo = bpy.data.objects.new('sp', L); S.collection.objects.link(lo); lo.parent = parent; lo.location = loc; lo.rotation_euler = rot; SPOT.append(lo); return lo

# ================================================================== THE BEDROOM (Milo, age 8) ==================================================================
SET_X['bedroom'] = 0; SET_X['bedroom_night'] = 0; BR = grp('set_bedroom', (0, 0, 0)); SETS['bedroom'] = BR; SETS['bedroom_night'] = BR
SET_LOOK['bedroom'] = ('#fff1dc', 0.7, 1.6, (1.0, 0.94, 0.82)); SET_LOOK['bedroom_night'] = ('#2a3a7a', 0.35, 0.25, (0.6, 0.7, 1.0))
BRR = grp('broom', (0, 0, -1.0), parent=BR)
room(BRR, 7.0, 6.0, 2.8, mat_tex('bwall', rep=(4, 2)), mat_tex('bfloor', rep=(4, 3)), '#f4efe2', '#f4efe2')
obj('crown', g_box(7.0, 0.1, 0.08), mat_toon('#f4efe2'), (0, 2.75, -3.96), parent=BR, ink=0.003)
obj('rug', g_circle(1.15, 40), mat_tex('rug_b', alpha=True), (0.3, 0.006, -2.2), (-P2, 0, 0), BR, ink=0)
# bed: frame, quilt, pillow, headboard with star cut-outs
BED = grp('bed', (-1.65, 0, -3.45), parent=BR)
obj('bframe', g_rbox(1.95, 0.28, 1.0, 0.04, 2), mat_toon('#3a7ad0'), (0, 0.18, 0), parent=BED, ink=0.006)
MATT = obj('matt', g_rbox(1.88, 0.16, 0.94, 0.06, 3), mat_tex('quilt', rep=(2, 1)), (0, 0.4, 0), parent=BED, ink=0.005)
obj('pillow', g_rbox(0.36, 0.12, 0.7, 0.06, 3), mat_toon('#f6f3ec'), (-0.72, 0.52, 0), (0, 0, 0.15), BED, ink=0.004)
obj('headb', g_rbox(0.08, 0.95, 1.0, 0.04, 2), mat_toon('#3a7ad0'), (-0.98, 0.5, 0), parent=BED, ink=0.006)
for k in range(3): obj('hstar', g_star(0.07, 0.03, 0.02), mat_toon('#f2c230'), (-0.93, 0.75, -0.3 + k * 0.3), (0, P2, 0), BED, ink=0.002, share='hstar')
obj('footb', g_rbox(0.08, 0.55, 1.0, 0.04, 2), mat_toon('#3a7ad0'), (0.98, 0.3, 0), parent=BED, ink=0.005)
TEDDY = grp('teddy', (-0.55, 0.5, 0.15), parent=BED)
obj('tb', g_sphere(0.09, 12, 10), mat_toon('#b07a45'), (0, 0.08, 0), parent=TEDDY, ink=0.003, smooth=True)
obj('th', g_sphere(0.07, 12, 10), mat_toon('#b07a45'), (0, 0.22, 0), parent=TEDDY, ink=0.003, smooth=True)
for s_ in (-1, 1): obj('te', g_sphere(0.03, 8, 6), mat_toon('#8a5a34'), (s_ * 0.05, 0.28, 0), parent=TEDDY, ink=0.002, share='tear')
# nightstand + rocket lamp + kid's clock
obj('nstand', g_rbox(0.45, 0.5, 0.4, 0.03, 2), mat_toon('#f2c230'), (-3.0, 0.25, -2.55), parent=BR, ink=0.005)
RLAMP = grp('rlamp', (-3.0, 0.5, -2.55), parent=BR)
obj('rl', lathe([(0.0, 0), (0.06, 0.02), (0.07, 0.15), (0.05, 0.28), (0.0, 0.38)], 16), mat_toon('#f6f3ec', 0.3, 0.3, '#fff2c8', 0.6), parent=RLAMP, ink=0.003, smooth=True)
for k in range(3): obj('rfin', g_box(0.01, 0.1, 0.07), mat_toon('#e2453c'), (0.06 * math.cos(k * 2.09), 0.05, 0.06 * math.sin(k * 2.09)), (0, -k * 2.09, 0), RLAMP, ink=0.002, share='rfin')
RL_LIGHT = lamp(RLAMP, 0, 0.25, 0.15, energy=8, col=(1.0, 0.85, 0.5), r=0.1)
# the countdown calendar (taped low, at kid height), tape strips
BNUMS = ['3652', '3651', '3650', '3649', '3648', '3500', '3001', '2500', '2001', '1500', '1001', '500', '101', '30', '2', '1', '2914', '2913']
BCAL = calendar(BR, (0.3, 1.15, -3.95), BNUMS, '3652')
TAPE = [obj('tape', g_plane(0.12, 0.05), mat_fade('#f4e8b0'), (sx * 0.28, sy * 0.37, 0.05), (0, 0, sx * sy * 0.6), BCAL['g'], ink=0, shadow=False) for sx, sy in ((-1, 1), (1, 1), (-1, -1), (1, -1))]
for t_ in TAPE: set_alpha(t_.active_material, 0.8)
BPAGES = [obj('bpage', g_plane(0.28, 0.36), mat_tex('cal_' + BNUMS[k % 12], unlit=True), parent=BR, ink=0.001, shadow=False) for k in range(10)]
# the list poster + check marks
LIST = grp('list', (1.6, 1.55, -3.96), parent=BR)
obj('lf', g_plane(0.75, 1.0), mat_tex('list', unlit=True), (0, 0, 0.012), parent=LIST, ink=0)
obj('lb', g_box(0.8, 1.05, 0.02), mat_toon('#e8506a'), (0, 0, 0), parent=LIST, ink=0.004)
CHECKS = [obj('chk', g_plane(0.13, 0.13), mat_tex('check', alpha=True, unlit=True), (-0.29, y_, 0.02), parent=LIST, ink=0, share='chk', shadow=False) for y_ in (0.225, -0.025, -0.275)]
for k in range(4): obj('pin', g_sphere(0.015, 8, 6), mat_toon(['#e2453c', '#3a7ad0', '#f2c230', '#7ac04a'][k]), ((k % 2 - 0.5) * 0.7, (k // 2 - 0.5) * -0.95, 0.03), parent=LIST, ink=0.001, share='pin%d' % k)
# desk with homework, crayons, piggy bank, globe; small chair
desk(BR, 1.6, -3.62, '#f2c230', 1.1, 0.5, 0.62)
flat('hwd', 0.22, 0.28, (1.35, 0.651, -3.55), 'hw', BR, ry=0.3)
CRAY = grp('cray', (1.95, 0.645, -3.7), parent=BR)
obj('cup', g_cyl(0.05, 0.045, 0.1, 14), mat_toon('#3a7ad0'), (0, 0.05, 0), parent=CRAY, ink=0.002)
for k in range(5): obj('cr', g_cyl(0.008, 0.008, 0.14, 6), mat_toon(['#e2453c', '#f2c230', '#7ac04a', '#3a7ad0', '#8a5bc4'][k]), (0.02 * math.cos(k * 1.3), 0.11, 0.02 * math.sin(k * 1.3)), (0.15 * math.sin(k), 0, 0.15 * math.cos(k)), CRAY, ink=0.001, share='cr%d' % k)
PIG = grp('pig', (1.75, 0.645, -3.45), parent=BR)
obj('pgb', g_sphere(0.08, 14, 10), mat_toon('#f59ab8', 0.4), (0, 0.08, 0), parent=PIG, ink=0.003, smooth=True).scale = (1.25, 1.0, 1.0)
obj('pgs', g_cyl(0.03, 0.03, 0.03, 10), mat_toon('#e27098'), (0.1, 0.08, 0), (0, 0, P2), PIG, ink=0.002)
GLOBE = grp('globe', (1.15, 0.645, -3.75), parent=BR)
obj('gst', g_cyl(0.05, 0.06, 0.03, 12), mat_toon('#5a3420'), (0, 0.015, 0), parent=GLOBE, ink=0.002)
GLB = obj('gball', g_sphere(0.1, 16, 12), mat_tex('dayview'), (0, 0.15, 0), parent=GLOBE, ink=0.003, smooth=True)
CH_ = grp('kchair', (2.2, 0, -3.1), (0, -0.5, 0), BR)
obj('kcs', g_rbox(0.36, 0.05, 0.34, 0.02, 2), mat_toon('#e2453c'), (0, 0.36, 0), parent=CH_, ink=0.004)
obj('kcb', g_rbox(0.34, 0.34, 0.04, 0.03, 2), mat_toon('#e2453c'), (0, 0.6, -0.16), parent=CH_, ink=0.004)
for sx in (-1, 1):
    for sz in (-1, 1): obj('kcl', g_box(0.035, 0.36, 0.035), mat_toon('#f6f3ec'), (sx * 0.15, 0.18, sz * 0.14), parent=CH_, ink=0.002, share='kcl')
# window (left wall), curtains, sill rocket
BWIN = {'day': mat_tex('dayview', unlit=True), 'night': mat_tex('nightsky', unlit=True)}
BWV = obj('bwview', g_plane(1.0, 0.9), BWIN['day'], (-3.48, 1.6, -1.3), (0, P2, 0), BR, ink=0, shadow=False)
obj('bwframe', beams([((-3.46, 1.15, -1.8), (-3.46, 1.15, -0.8)), ((-3.46, 2.05, -1.8), (-3.46, 2.05, -0.8)), ((-3.46, 1.15, -1.8), (-3.46, 2.05, -1.8)), ((-3.46, 1.15, -0.8), (-3.46, 2.05, -0.8)),
                      ((-3.46, 1.15, -1.3), (-3.46, 2.05, -1.3)), ((-3.46, 1.6, -1.8), (-3.46, 1.6, -0.8))], 0.03), mat_toon('#f6f3ec'), parent=BR, ink=0.003)
obj('bsill', g_box(0.16, 0.04, 1.15), mat_toon('#f6f3ec'), (-3.42, 1.13, -1.3), parent=BR, ink=0.003)
BCURT = []
for s_ in (-1, 1):
    cg = grp('bcurt', (-3.42, 2.15, -1.3 + s_ * 0.62), parent=BR)
    obj('bcu', g_rbox(0.04, 1.05, 0.3, 0.02, 2), mat_toon('#f2c230', 0.9), (0, -0.52, 0), parent=cg, ink=0.004, share='bcurt'); BCURT.append(cg)
obj('brod', g_cyl(0.012, 0.012, 1.7, 8), mat_toon('#e2453c'), (-3.42, 2.17, -1.3), (P2, 0, 0), BR, ink=0.002)
TROCK = grp('trock', (-3.38, 1.15, -1.0), parent=BR)
obj('trb', lathe([(0.0, 0), (0.035, 0.02), (0.04, 0.1), (0.025, 0.18), (0.0, 0.24)], 12), mat_toon('#f6f3ec'), parent=TROCK, ink=0.002, smooth=True)
obj('trn', g_cone(0.026, 0.06, 10), mat_toon('#e2453c'), (0, 0.23, 0), parent=TROCK, ink=0.002)
# toy shelf (right wall), toy box, blocks, football, toy car
TSH = grp('tshelf', (3.32, 0, -2.4), (0, -P2, 0), BR)
obj('tsf', g_box(1.2, 1.5, 0.3), mat_toon('#7ac04a'), (0, 0.75, 0), parent=TSH, ink=0.008)
for k in range(3): obj('tsb', g_box(1.12, 0.04, 0.32), mat_toon('#f6f3ec'), (0, 0.35 + k * 0.45, 0.02), parent=TSH, ink=0.002, share='tsb')
books(TSH, -0.25, 0.37, 0.03, 5, 0.5)
DINO = grp('dino', (0.3, 0.37, 0.03), parent=TSH)
obj('db', g_sphere(0.09, 12, 10), mat_toon('#3aa05a'), (0, 0.09, 0), parent=DINO, ink=0.003, smooth=True).scale = (1.4, 1.0, 1.0)
obj('dh', g_sphere(0.06, 12, 10), mat_toon('#3aa05a'), (0.14, 0.2, 0), parent=DINO, ink=0.003, smooth=True)
for k in range(3): obj('dsp', g_cone(0.025, 0.06, 6), mat_toon('#f2c230'), (-0.06 + k * 0.06, 0.18, 0), parent=DINO, ink=0.001, share='dsp')
ROBOT = grp('robot', (-0.2, 0.82, 0.03), parent=TSH)
obj('rb', g_rbox(0.14, 0.16, 0.1, 0.02, 2), mat_toon('#c3cad3', 0.3, 0.7), (0, 0.08, 0), parent=ROBOT, ink=0.003)
obj('rh', g_rbox(0.11, 0.09, 0.09, 0.02, 2), mat_toon('#c3cad3', 0.3, 0.7), (0, 0.22, 0), parent=ROBOT, ink=0.003)
RANT = obj('rant', g_sphere(0.018, 8, 6), mat_emit('#e2453c', 3), (0, 0.3, 0), parent=ROBOT, ink=0)
obj('trophy', lathe([(0.05, 0), (0.05, 0.03), (0.015, 0.05), (0.015, 0.1), (0.06, 0.13), (0.07, 0.2)], 16), mat_toon('#f2c230', 0.2, 0.8), (0.3, 0.82, 0.03), parent=TSH, ink=0.003, smooth=True)
obj('tbox', g_rbox(0.7, 0.42, 0.45, 0.04, 2), mat_toon('#e2453c'), (2.65, 0.21, -3.65), parent=BR, ink=0.006)
obj('tboxl', g_rbox(0.74, 0.05, 0.48, 0.02, 2), mat_toon('#f2c230'), (2.65, 0.44, -3.62), (0.25, 0, 0), BR, ink=0.004)
BLOCKS = []
for k in range(6):
    o = obj('blk', g_box(0.1, 0.1, 0.1), mat_toon(['#e2453c', '#f2c230', '#3a7ad0', '#7ac04a'][k % 4]), (-0.3 + (k % 3) * 0.12, 0.05 + (k // 3) * 0.1, -1.45 + (k % 2) * 0.03), (0, k * 0.4, 0), BR, ink=0.002, share='blk%d' % (k % 4)); BLOCKS.append(o)
BBALL = obj('bball', g_sphere(0.11, 16, 12), mat_toon('#f6f3ec'), (2.1, 0.11, -1.55), parent=BR, ink=0.003, smooth=True)
for k in range(5): obj('bpat', g_sphere(0.035, 8, 6), mat_toon('#2b2a33'), (0.1 * math.cos(k * 1.26), 0.03 * (k % 2), 0.1 * math.sin(k * 1.26)), parent=BBALL, ink=0, share='bpat')
TCAR = grp('tcar', (-0.9, 0, -1.2), (0, 0.8, 0), BR)
obj('tcb', g_rbox(0.12, 0.06, 0.24, 0.02, 2), mat_toon('#e2453c'), (0, 0.05, 0), parent=TCAR, ink=0.002)
obj('tcc', g_rbox(0.1, 0.05, 0.12, 0.02, 2), mat_toon('#9fd6f5'), (0, 0.1, -0.01), parent=TCAR, ink=0.002)
for sx in (-1, 1):
    for sz in (-1, 1): obj('tcw', g_cyl(0.025, 0.025, 0.02, 10), mat_toon('#2b2a33'), (sx * 0.065, 0.025, sz * 0.08), (0, 0, P2), TCAR, ink=0, share='tcw')
# door (right wall, open), hallway glow
obj('bdframe', beams([((3.47, 0, -1.08), (3.47, 2.12, -1.08)), ((3.47, 0, -0.12), (3.47, 2.12, -0.12)), ((3.47, 2.12, -1.08), (3.47, 2.12, -0.12))], 0.05), mat_toon('#f6f3ec'), parent=BR, ink=0.004)
obj('bhall', g_plane(0.94, 2.1), mat_toon('#f6e0b0', 0.9, 0.1, '#f6e0b0', 0.35), (3.52, 1.05, -0.6), (0, -P2, 0), BR, ink=0)
BDOOR = grp('bdoor', (3.45, 0, -0.12), (0, -1.2, 0), BR)
obj('bdp', g_rbox(0.92, 2.08, 0.05, 0.02, 2), mat_toon('#f6f3ec'), (-0.46, 1.04, 0), parent=BDOOR, ink=0.005)
obj('bdk', g_sphere(0.03, 8, 6), mat_toon('#e0b04a', 0.2, 0.8), (-0.82, 1.0, 0.04), parent=BDOOR, ink=0.001)
# wall dressing: rocket poster, pennant, glow stars
obj('rposter', g_plane(0.45, 0.62), mat_tex('rocket', unlit=True), (-0.55, 1.75, -3.97), parent=BR, ink=0.002)
obj('penn', g_plane(0.7, 0.27), mat_tex('pennant', alpha=True, unlit=True), (-1.6, 2.15, -3.97), (0, 0, -0.08), BR, ink=0, shadow=False)
GSTARS = [obj('gstar', g_star(0.05, 0.02, 0.01), mat_toon('#f2e88a', 0.5, 0.1, '#f2e88a', 0.2), (-3.0 + k * 0.9 + 0.3 * math.sin(k * 3), 2.45 + 0.2 * math.sin(k * 1.7), -3.97), (0, 0, k), BR, ink=0, share='gstar', shadow=False) for k in range(8)]
GSM = GSTARS[0].active_material
# paper sheets thrown (homework)
PAPERS = [obj('paper', g_plane(0.21, 0.27), mat_tex('hw', unlit=True), parent=BR, ink=0.001, share='paper', shadow=False) for _ in range(8)]
BLAMP = [lamp(BR, 0.3, 2.5, -1.6, energy=140, col=(1.0, 0.95, 0.85), r=1.4), lamp(BR, -2.6, 1.8, -1.3, energy=70, col=(0.95, 0.97, 1.0), r=1.0), lamp(BR, 2.2, 2.2, -2.6, energy=60, col=(1.0, 0.9, 0.8), r=1.0)]
NIGHTL = lamp(BR, 0.3, 1.6, -2.9, energy=0, col=(1.0, 0.78, 0.45), r=0.4)

def anim_bedroom(f):
    night = FXS.get('night', 0)
    BWV.active_material = BWIN['night' if night else 'day']
    for k, L in enumerate(BLAMP): L.data.energy = [140, 70, 60][k] * (0.18 if night else 1.0)
    NIGHTL.data.energy = 40 if night else 0; RL_LIGHT.data.energy = 30 if night else 8
    GSM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3.0 if night else 0.2
    for k, cg in enumerate(BCURT): cg.rotation_euler = (0.04 * math.sin(f * 0.06 + k * 2), 0, 0.03 * math.sin(f * 0.05 + k))
    TEDDY.rotation_euler = (0, 0.1 * math.sin(f * 0.04), 0.05 * math.sin(f * 0.07))
    RANT.hide_render = (f // 8) % 2 == 0
    GLB.rotation_euler = (0, f * 0.02, 0.4)
    DINO.rotation_euler = (0, 0.15 * math.sin(f * 0.05), 0.05 * math.sin(f * 0.09))
    TCAR.location = (-0.9 + 0.25 * math.sin(f * 0.03), 0, -1.2 + 0.12 * math.cos(f * 0.03)); TCAR.rotation_euler = (0, 0.8 + 0.6 * math.cos(f * 0.03), 0)
    BBALL.rotation_euler = (f * 0.02, 0, 0)
    for k, o in enumerate(GSTARS): o.rotation_euler = (0, 0, k + 0.1 * math.sin(f * 0.05 + k))
    # bed bounce
    bb = FXS.get('bedbounce', 0); sq = 1 - 0.12 * abs(math.sin(f * 0.32)) * bb
    MATT.scale = (1, sq, 1)
    # calendar: slap onto the wall, wobble, pulse, flurry
    sl = FXS.get('slap', 1.0); wob = FXS.get('wob', 0); cp = FXS.get('calpulse', 0); sl_ = FXS.get('slam', -1)
    G = BCAL['g']; G.location = (0.3, 1.15, -3.95 + 0.12 * (1 - M_smooth(sl)))
    rz = 0.25 * (1 - M_smooth(sl)) + 0.08 * math.sin(f * 0.7) * wob + (0.06 * math.sin(f * 1.3) * (1 - sl_) if sl_ >= 0 else 0)
    G.rotation_euler = (0, 0, rz); s_ = 1 + 0.1 * math.sin(math.pi * cp) + (0.08 * math.sin(math.pi * clamp(sl_ * 2)) if sl_ >= 0 else 0); G.scale = (s_, s_, s_)
    tp = FXS.get('tape', 1)
    for k, t_ in enumerate(TAPE): t_.hide_render = tp < (0.5 if k < 2 else 1.0)
    run_calendar(BCAL, None)
    # loose pages flying off during the flurry
    pg = FXS.get('pages', 0)
    for k, o in enumerate(BPAGES):
        if not pg: o.hide_render = True; continue
        o.hide_render = False; u = ((f * 0.045 + k * 0.1) % 1.0); a_ = k * 2.4
        o.location = (0.3 + math.cos(a_) * 1.4 * u, 1.3 + 1.1 * u - 1.6 * u * u, -3.85 + 1.5 * u)
        o.rotation_euler = (f * 0.25 + k, f * 0.2 + k * 2, f * 0.15)
    # list checks
    ln = FXS.get('list', 0); lp = FXS.get('listpop', 1)
    for k, o in enumerate(CHECKS):
        if k + 1 > ln: o.hide_render = True; continue
        o.hide_render = False; pop(o, M_back(lp) if k + 1 == ln else 1.0)
    paper_flight(PAPERS, (1.15, 0.95, -3.2), FXS.get('papers', 0), f, 1.1, 1.6)
    # poof (grown-up Milo appears / vanishes), knee creak
    po = FXS.get('poof', -1)
    puff_burst(PUFFS[:10], (0.78, 1.0, -3.3), po if po is not None else -1, 0.28, 0.9)
    cr = FXS.get('creak', -1)
    if cr >= 0:
        show(BANG, True); BANG.location = (2.25, 0.75, -0.3); pop(BANG, M_back(clamp(cr * 3)) * (1 - clamp((cr - 0.7) / 0.3)) * 0.8); BANG.rotation_euler = (0, 0, 0.4 * math.sin(f * 0.8))
    if FXS.get('slam', -1) >= 0:
        u = FXS['slam']
        for k, a in enumerate(AMB[:8]):
            o = a['o']; o.hide_render = u >= 1; ang = k * 0.785
            o.location = (0.3 + math.cos(ang) * 0.5 * u, 1.15 + math.sin(ang) * 0.5 * u, -3.8); s_ = 0.04 * (1 - u) + 0.005; o.scale = (s_, s_, s_); o.rotation_euler = (f * 0.2, f * 0.3, 0)
ANIM['bedroom'] = anim_bedroom; ANIM['bedroom_night'] = anim_bedroom

# ================================================================== THE APARTMENT (Milo, 18: first place) ==================================================================
SET_X['apartment'] = 120; SET_X['apt_night'] = 120; AP = grp('set_apartment', (120, 0, 0)); SETS['apartment'] = AP; SETS['apt_night'] = AP
SET_LOOK['apartment'] = ('#e8eef8', 0.65, 1.5, (1.0, 0.96, 0.9)); SET_LOOK['apt_night'] = ('#2a3060', 0.3, 0.2, (0.6, 0.7, 1.0))
APR = grp('aroom', (0, 0, -1.0), parent=AP)
room(APR, 7.0, 6.0, 2.8, mat_tex('awall', rep=(4, 2)), mat_tex('afloor', rep=(4, 3)), '#e8e4dc', '#d8d0c0')
ACAL = calendar(AP, (0.9, 1.45, -3.95), ['1', '0'], '1')
obj('anail', g_sphere(0.012, 8, 6), mat_toon('#2b2a33'), (0.9, 1.86, -3.95), parent=AP, ink=0.001)
TEARP = obj('tearp', g_plane(0.56, 0.71), mat_tex('cal_1', unlit=True), parent=AP, ink=0.001, shadow=False)
# couch, throw pillow, blanket
COUCH = grp('couch', (-0.8, 0, -3.45), parent=AP); CC = mat_toon('#d8a03a', 0.9)
obj('cbase', g_rbox(2.1, 0.36, 0.85, 0.06, 3), CC, (0, 0.2, 0), parent=COUCH, ink=0.008)
for k in range(3): obj('ccush', g_rbox(0.66, 0.12, 0.72, 0.05, 3), mat_toon('#e8b44a', 0.9), (-0.68 + k * 0.68, 0.42, 0.04), parent=COUCH, ink=0.004, share='ccush')
obj('cback', g_rbox(2.1, 0.55, 0.22, 0.08, 3), CC, (0, 0.65, -0.32), parent=COUCH, ink=0.008)
for s_ in (-1, 1): obj('carm', g_rbox(0.2, 0.55, 0.85, 0.08, 3), CC, (s_ * 1.08, 0.36, 0), parent=COUCH, ink=0.006, share='carm')
obj('cpil', g_rbox(0.3, 0.3, 0.1, 0.06, 3), mat_toon('#3a7ad0', 0.9), (0.7, 0.62, -0.18), (0, 0, 0.3), COUCH, ink=0.003)
# coffee table: pizza box, soda cans, remote, tubs (pile up)
CT = grp('ctable', (-0.8, 0, -2.5), parent=AP)
obj('ctt', g_rbox(1.1, 0.05, 0.55, 0.02, 2), mat_toon('#7a5a3a'), (0, 0.38, 0), parent=CT, ink=0.005)
for sx in (-1, 1):
    for sz in (-1, 1): obj('ctl', g_box(0.04, 0.38, 0.04), mat_toon('#5a3a22'), (sx * 0.5, 0.19, sz * 0.22), parent=CT, ink=0.002, share='ctl')
obj('pbox', g_box(0.36, 0.04, 0.36), mat_toon('#f6f0e4'), (-0.3, 0.425, 0.02), (0, 0.2, 0), CT, ink=0.003)
flat('pboxt', 0.34, 0.34, (-0.3, 0.447, 0.02), 'pizza', CT, ry=0.2, ink=0)
for k in range(2): obj('can', g_cyl(0.03, 0.03, 0.11, 12), mat_toon(['#e2453c', '#3a7ad0'][k]), (0.15 + k * 0.1, 0.46, -0.12), parent=CT, ink=0.002, share='can%d' % k)
obj('remote', g_rbox(0.05, 0.02, 0.16, 0.01, 2), mat_toon('#2b2a33'), (0.05, 0.415, 0.15), (0, 0.6, 0), CT, ink=0.001)
TUBS = []
for k in range(3):
    t_ = grp('etub', (0.3 + (k % 2) * 0.14 - 0.1 * (k // 2), 0.405 + 0.0, 0.1 - k * 0.08), (0.0, 0, 0.3 * (k - 1)), CT)
    obj('tb', g_cyl(0.07, 0.055, 0.11, 16), mat_toon('#f6f3ee'), (0, 0.055, 0), parent=t_, ink=0.002, share='etb')
    obj('ts', g_cyl(0.071, 0.071, 0.03, 16), mat_toon('#f59ab8'), (0, 0.06, 0), parent=t_, ink=0, share='ets'); TUBS.append(t_)
# TV (turned toward the couch) + glow
TV = grp('tv', (-2.3, 0, -1.4), (0, 2.51, 0), AP)
obj('tvs', g_box(0.9, 0.4, 0.4), mat_toon('#5a4a3a'), (0, 0.2, 0), parent=TV, ink=0.005)
obj('tvb', g_rbox(1.0, 0.6, 0.08, 0.02, 2), mat_toon('#1c1a22'), (0, 0.72, 0), parent=TV, ink=0.005)
TVSCR = obj('tvscr', g_plane(0.92, 0.52), mat_tex('tv', unlit=True), (0, 0.72, 0.045), parent=TV, ink=0)
TVL = lamp(AP, -1.9, 0.9, -1.9, energy=0, col=(0.5, 0.75, 1.0), r=0.6)
# kitchenette (back-left): fridge, counter, microwave, sink, dishes
obj('afridge', g_rbox(0.7, 1.8, 0.65, 0.06, 3), mat_toon('#e8ecee', 0.35), (-3.05, 0.9, -3.55), parent=AP, ink=0.009)
obj('afh', g_rbox(0.04, 0.4, 0.05, 0.015, 2), mat_toon('#9aa4ae', 0.15, 0.9), (-2.75, 1.25, -3.2), parent=AP, ink=0.002)
for k in range(4): obj('amag', g_cyl(0.02, 0.02, 0.012, 8), mat_toon(['#e2453c', '#f2c230', '#3a7ad0', '#7ac04a'][k]), (-3.2 + (k % 2) * 0.22, 1.3 + (k // 2) * 0.2, -3.22), (P2, 0, 0), AP, ink=0, share='amag%d' % k)
obj('acount', g_box(1.2, 0.86, 0.6), mat_toon('#8a9aa8', 0.6), (-2.05, 0.43, -3.65), parent=AP, ink=0.007)
obj('actop', g_box(1.24, 0.04, 0.64), mat_toon('#efe8dc', 0.3), (-2.05, 0.88, -3.65), parent=AP, ink=0.004)
obj('amicro', g_rbox(0.42, 0.26, 0.32, 0.02, 2), mat_toon('#2b2a33'), (-1.75, 1.03, -3.7), parent=AP, ink=0.004)
obj('amicw', g_plane(0.24, 0.16), mat_toon('#3a3a48', 0.2, 0.5), (-1.8, 1.03, -3.535), parent=AP, ink=0)
for k in range(5): obj('dish', g_cyl(0.1, 0.1, 0.012, 16), mat_toon('#f6f3ec'), (-2.35, 0.91 + k * 0.014, -3.6), (0, 0, 0.1 * (k % 2)), AP, ink=0.001, share='dish')
for k in range(3): obj('cbx', g_box(0.12, 0.18, 0.06), mat_toon(['#e2453c', '#f2c230', '#3a7ad0'][k]), (-2.6 + k * 0.14, 0.99, -3.8), parent=AP, ink=0.002, share='cbx%d' % k)
# window above the couch (city day/night)
AWIN = {'day': mat_tex('cityday', unlit=True), 'night': mat_tex('citynight', unlit=True)}
AWV = obj('awview', g_plane(1.4, 0.95), AWIN['day'], (-0.8, 1.75, -3.98), parent=AP, ink=0, shadow=False)
obj('awframe', beams([((-1.52, 1.27, -3.96), (-0.08, 1.27, -3.96)), ((-1.52, 2.23, -3.96), (-0.08, 2.23, -3.96)), ((-1.52, 1.27, -3.96), (-1.52, 2.23, -3.96)), ((-0.08, 1.27, -3.96), (-0.08, 2.23, -3.96)),
                      ((-0.8, 1.27, -3.96), (-0.8, 2.23, -3.96))], 0.03), mat_toon('#f6f3ec'), parent=AP, ink=0.003)
# mattress on the floor, crate nightstand, alarm clock
obj('amatt', g_rbox(1.0, 0.24, 1.7, 0.06, 3), mat_toon('#f6f3ec', 0.9), (2.45, 0.12, -3.1), parent=AP, ink=0.006)
obj('ablank', g_rbox(0.95, 0.06, 1.0, 0.05, 3), mat_toon('#5a7ac0', 0.9), (2.45, 0.26, -2.75), (0.05, 0, 0.04), AP, ink=0.003)
obj('apill', g_rbox(0.6, 0.1, 0.3, 0.05, 3), mat_toon('#f6f3ec'), (2.45, 0.29, -3.75), parent=AP, ink=0.003)
obj('crate', g_box(0.42, 0.34, 0.36), mat_toon('#c8a070'), (1.55, 0.17, -3.5), parent=AP, ink=0.005)
for k in range(3): obj('cslat', g_box(0.43, 0.02, 0.37), mat_toon('#a07a4a'), (1.55, 0.06 + k * 0.11, -3.5), parent=AP, ink=0, share='cslat')
ALARM = grp('alarm', (1.55, 0.36, -3.45), parent=AP)
obj('alb', g_cyl(0.09, 0.09, 0.06, 24), mat_toon('#e2453c', 0.35), (0, 0.11, 0), (P2, 0, 0), ALARM, ink=0.004)
obj('alf', g_circle(0.075, 24), mat_tex('clockface', unlit=True), (0, 0.11, 0.032), parent=ALARM, ink=0)
AHR = grp('ahr', (0, 0.11, 0.036), parent=ALARM); AMN = grp('amn', (0, 0.11, 0.038), parent=ALARM)
obj('ah', g_box(0.008, 0.04, 0.004), mat_toon('#2b1f1c'), (0, 0.02, 0), parent=AHR, ink=0)
obj('am', g_box(0.006, 0.06, 0.004), mat_toon('#2b1f1c'), (0, 0.03, 0), parent=AMN, ink=0)
ABELL = []
for s_ in (-1, 1):
    b_ = grp('abell', (s_ * 0.06, 0.21, 0), parent=ALARM)
    obj('ab', g_sphere(0.035, 12, 8), mat_toon('#c3cad3', 0.2, 0.9), parent=b_, ink=0.002, smooth=True, share='abell'); ABELL.append(b_)
    obj('afoot', g_sphere(0.015, 8, 6), mat_toon('#2b2a33'), (s_ * 0.06, 0.03, 0), parent=ALARM, ink=0, share='afoot')
ZZ = [obj('zz', g_plane(0.14, 0.14), mat_tex('zz', alpha=True, unlit=True), parent=AP, ink=0, share='zz', shadow=False) for _ in range(3)]
# front door (right wall) + mail envelope sliding in, the wall clock, boxes, dead plant, laundry
obj('adoor', g_rbox(0.05, 2.05, 0.92, 0.02, 2), mat_toon('#8a6a4a'), (3.47, 1.025, -1.6), parent=AP, ink=0.006)
obj('adk', g_sphere(0.03, 8, 6), mat_toon('#e0b04a', 0.2, 0.8), (3.42, 1.0, -1.25), parent=AP, ink=0.001)
obj('apeep', g_cyl(0.012, 0.012, 0.02, 8), mat_toon('#2b2a33'), (3.44, 1.6, -1.6), (0, 0, P2), AP, ink=0)
MAIL = obj('mail', g_plane(0.3, 0.18), mat_tex('envelope', unlit=True), parent=AP, ink=0.002, shadow=False)
ACLK = grp('aclock', (2.0, 2.05, -3.96), parent=AP)
obj('acf', g_cyl(0.17, 0.17, 0.04, 24), mat_toon('#f6f3ec'), (0, 0, 0), (P2, 0, 0), ACLK, ink=0.005)
obj('acfc', g_circle(0.15, 24), mat_tex('clockface', unlit=True), (0, 0, 0.022), parent=ACLK, ink=0)
ACH = [grp('ach', (0, 0, 0.026), parent=ACLK) for _ in range(2)]
obj('achh', g_box(0.014, 0.08, 0.005), mat_toon('#2b1f1c'), (0, 0.04, 0), parent=ACH[0], ink=0)
obj('achm', g_box(0.01, 0.12, 0.005), mat_toon('#2b1f1c'), (0, 0.06, 0), parent=ACH[1], ink=0)
for k, (x_, z_, y_) in enumerate(((-2.75, -0.5, 0.0), (-2.75, -0.5, 0.42), (-2.2, -0.35, 0.0))):
    obj('mbox', g_box(0.55, 0.42, 0.45), mat_toon('#c8a070'), (x_, y_ + 0.21, z_), (0, 0.2 * k, 0), AP, ink=0.005, share='mbox')
    obj('mbl', g_plane(0.32, 0.16), mat_tex('boxlbl', unlit=True), (x_ + 0.0, y_ + 0.24, z_ + 0.227), (0, 0.2 * k, 0), AP, ink=0, share='mbl')
PLANT = grp('dplant', (0.15, 0, -3.72), parent=AP)
obj('dpot', g_cyl(0.11, 0.08, 0.22, 14), mat_toon('#c86a3a'), (0, 0.11, 0), parent=PLANT, ink=0.003)
for k in range(4): obj('dstem', g_tube([(0, 0.22, 0), (0.05 * math.cos(k * 1.6), 0.4, 0.05 * math.sin(k * 1.6)), (0.15 * math.cos(k * 1.6), 0.3, 0.15 * math.sin(k * 1.6))], 0.008, 5), mat_toon('#8a7a3a'), parent=PLANT, ink=0.001, share='dst%d' % k)
for k in range(5): obj('laund', g_sphere(0.14, 10, 8), mat_toon(['#3a7ad0', '#f6f3ec', '#e2453c', '#2f9a6a', '#f2c230'][k]), (1.75 + 0.15 * math.cos(k * 1.7), 0.08 + 0.04 * (k % 2), -1.0 + 0.15 * math.sin(k * 1.7)), parent=AP, ink=0.003, smooth=True).scale = (1.3, 0.5, 1.0)
obj('abulbc', g_cyl(0.006, 0.006, 0.5, 6), mat_toon('#2b2a33'), (0.4, 2.55, -2.2), parent=AP, ink=0)
ABULB = obj('abulb', g_sphere(0.06, 10, 8), mat_emit('#fff2c8', 4.0), (0.4, 2.27, -2.2), parent=AP, ink=0, shadow=False)
CONF = [obj('conf', g_box(0.035, 0.035, 0.005), mat_toon(['#e2453c', '#f2c230', '#3a7ad0', '#7ac04a', '#e86ab0'][k % 5], 0.4, 0.3, ['#e2453c', '#f2c230', '#3a7ad0', '#7ac04a', '#e86ab0'][k % 5], 0.4), parent=AP, ink=0, share='conf%d' % (k % 5), shadow=False) for k in range(40)]
CRND = [(RNG.random(), RNG.random(), RNG.random()) for _ in CONF]
ALAMP = [lamp(AP, 0.4, 2.2, -2.2, energy=130, col=(1.0, 0.92, 0.78), r=0.8), lamp(AP, -0.8, 1.9, -3.2, energy=60, col=(0.95, 0.97, 1.0), r=1.2), lamp(AP, 2.3, 2.0, -1.2, energy=60, col=(1.0, 0.9, 0.8), r=1.2)]

def clock_set(hr_g, mn_g, h, m):
    mn_g.rotation_euler = (0, 0, -m / 60 * 2 * math.pi); hr_g.rotation_euler = (0, 0, -((h % 12) + m / 60) / 12 * 2 * math.pi)
def anim_apartment(f):
    night = FXS.get('night', 0)
    AWV.active_material = AWIN['night' if night else 'day']
    for k, L in enumerate(ALAMP): L.data.energy = [130, 60, 60][k] * (0.35 if night else 1.0)
    TVL.data.energy = (90 + 60 * math.sin(f * 0.9) * math.sin(f * 0.37)) if night else 0
    run_calendar(ACAL, None)
    te = FXS.get('tear', -1)
    if te < 0: TEARP.hide_render = True
    else:
        TEARP.hide_render = te >= 1; u = te
        TEARP.location = (0.9 + 1.2 * u, 1.43 + 0.6 * u - 1.9 * u * u, -3.9 + 0.9 * u); TEARP.rotation_euler = (f * 0.3, f * 0.2, f * 0.25)
    cf = FXS.get('confetti', -1)
    for k, o in enumerate(CONF):
        if cf is None or cf < 0 or cf >= 1: o.hide_render = True; continue
        o.hide_render = False; a_, b_, c_ = CRND[k]; u = cf
        o.location = (0.9 + (a_ - 0.5) * 2.6 * u, 1.5 + (1.0 + b_) * u - 2.2 * u * u, -3.8 + c_ * 1.8 * u); o.rotation_euler = (f * 0.3 + k, f * 0.2, k)
    nt = FXS.get('tubs', 0)
    for k, t_ in enumerate(TUBS): show(t_, k < nt)
    cs = FXS.get('clockspin', 0); m_tot = 21 * 60 + 15 + cs * 24 * 60 + f * 0.05
    clock_set(ACH[0], ACH[1], m_tot // 60, m_tot % 60)
    # alarm: 9:15 -> 5:40 spin, then ring
    al = FXS.get('alarm', 0); minutes = 9 * 60 + 15 + M_smooth(al) * 505
    clock_set(AHR, AMN, minutes // 60, minutes % 60)
    rg = FXS.get('ring', 0)
    ALARM.location = (1.55, 0.36 + (0.02 * abs(math.sin(f * 2.1)) if rg else 0), -3.45); ALARM.rotation_euler = (0, 0.3, 0.12 * math.sin(f * 2.3) * rg)
    for k, b_ in enumerate(ABELL): b_.rotation_euler = (0, 0, 0.4 * math.sin(f * 2.7 + k) * rg)
    for k, rr in enumerate(RINGS):
        o = rr['o']
        if not rg: o.hide_render = True; continue
        o.hide_render = False; u = ((f * 0.07 + k * 0.25) % 1.0); o.location = (1.55, 0.5, -3.4); s_ = 0.05 + 0.4 * u; o.scale = (s_, s_, s_); o.rotation_euler = (0, 0, 0); set_alpha(rr['m'], 0.8 * (1 - u))
    zz = FXS.get('zz', 0)
    for k, o in enumerate(ZZ):
        if not zz: o.hide_render = True; continue
        o.hide_render = False; u = ((f * 0.02 + k / 3) % 1.0); o.location = (2.35 + 0.25 * u + 0.05 * math.sin(f * 0.1 + k), 1.05 + 0.7 * u, -3.1); s_ = 0.6 + 0.8 * u; o.scale = (s_, s_, s_); o.rotation_euler = (0, 0, 0.3 * math.sin(f * 0.08 + k))
    ml = FXS.get('mail', -1)
    if ml < 0: MAIL.hide_render = True
    else:
        MAIL.hide_render = False; u = M_smooth(ml); MAIL.location = (3.42 - 0.85 * u, 0.006, -1.55 + 0.25 * u); MAIL.rotation_euler = (-P2, 0, 0.6 * u)
    PLANT.rotation_euler = (0.03 * math.sin(f * 0.05), 0, 0)
ANIM['apartment'] = anim_apartment; ANIM['apt_night'] = anim_apartment

# ================================================================== THE OFFICE (Milo, 34) ==================================================================
SET_X['office'] = 240; OF = grp('set_office', (240, 0, 0)); SETS['office'] = OF
SET_LOOK['office'] = ('#eef2f6', 0.7, 1.4, (1.0, 0.97, 0.92))
OFR = grp('oroom', (0, 0, -1.0), parent=OF)
room(OFR, 7.0, 6.0, 2.8, mat_tex('owall', rep=(4, 2)), mat_tex('carpet', rep=(4, 3)), '#e8e4dc', '#9aa4ae')
# window wall (left): city view, mullions, blinds
obj('ownview', g_plane(3.4, 1.8), mat_tex('cityday', unlit=True), (-3.47, 1.65, -2.0), (0, P2, 0), OF, ink=0, shadow=False)
segs = [((-3.45, 0.75, -3.7), (-3.45, 0.75, -0.3)), ((-3.45, 2.55, -3.7), (-3.45, 2.55, -0.3))] + [((-3.45, 0.75, z_), (-3.45, 2.55, z_)) for z_ in (-3.7, -2.85, -2.0, -1.15, -0.3)]
obj('owframe', beams(segs, 0.04), mat_toon('#c3cad3', 0.3, 0.7), parent=OF, ink=0.003)
obj('owsill', g_box(0.2, 0.05, 3.5), mat_toon('#c3cad3', 0.3, 0.7), (-3.38, 0.73, -2.0), parent=OF, ink=0.003)
SLATS = [obj('slat', g_box(0.06, 0.012, 3.35), mat_toon('#f4f2ec', 0.5), (-3.36, 2.45 - k * 0.08, -2.0), (0.0, 0, 0.6), OF, ink=0.0008, share='slat') for k in range(12)]
# Milo's cubicle: desk, monitor, keyboard, mug, photo, chair; partitions
FAB = mat_tex('cubefab', rep=(2, 1))
def partition(x, z, w, ry=0.0, h=1.35):
    p_ = grp('part', (x, 0, z), (0, ry, 0), OF)
    obj('pp', g_box(w, h, 0.06), FAB, (0, h / 2, 0), parent=p_, ink=0.006)
    obj('ptrim', g_box(w + 0.02, 0.04, 0.08), mat_toon('#6a7480'), (0, h, 0), parent=p_, ink=0.002)
    return p_
partition(-1.2, -3.45, 1.7); partition(-0.33, -2.75, 1.4, P2); partition(1.35, -3.45, 1.7); partition(2.22, -2.75, 1.4, P2)
def odesk(x, z):
    d_ = grp('odesk', (x, 0, z), parent=OF)
    obj('odt', g_rbox(1.4, 0.04, 0.7, 0.02, 2), mat_toon('#efe8dc', 0.4), (0, 0.74, 0), parent=d_, ink=0.005)
    for sx in (-1, 1): obj('odl', g_box(0.04, 0.74, 0.62), mat_toon('#9aa4ae', 0.4, 0.5), (sx * 0.66, 0.37, 0), parent=d_, ink=0.003, share='odl')
    mon = grp('mon', (-0.45, 0.76, -0.05), (0, 0.5, 0), d_)
    obj('mst', g_box(0.06, 0.18, 0.06), mat_toon('#2b2a33'), (0, 0.09, 0), parent=mon, ink=0.002, share='mst')
    obj('mbx', g_rbox(0.56, 0.36, 0.04, 0.02, 2), mat_toon('#2b2a33'), (0, 0.36, 0), parent=mon, ink=0.004, share='mbx')
    scr = obj('mscr', g_plane(0.52, 0.32), mat_tex('xl', unlit=True), (0, 0.36, 0.022), parent=mon, ink=0, share='mscr')
    obj('kbd', g_rbox(0.42, 0.02, 0.14, 0.01, 2), mat_toon('#3a3a48'), (0.05, 0.77, 0.18), parent=d_, ink=0.002, share='kbd')
    obj('omug', lathe([(0.035, 0), (0.04, 0.09)], 16), mat_toon('#3a7ad0'), (0.5, 0.76, 0.1), parent=d_, ink=0.002, smooth=True, share='omug')
    obj('ochs', g_rbox(0.5, 0.08, 0.48, 0.03, 2), mat_toon('#2b2a33'), (0, 0.44, -0.42), parent=d_, ink=0.004, share='ochs')
    obj('ochb', g_rbox(0.48, 0.6, 0.06, 0.04, 2), mat_toon('#2b2a33'), (0, 0.8, -0.66), parent=d_, ink=0.004, share='ochb')
    obj('ochp', g_cyl(0.025, 0.025, 0.36, 8), mat_toon('#9aa4ae', 0.3, 0.7), (0, 0.22, -0.42), parent=d_, ink=0.001, share='ochp')
    for k in range(5): obj('ochl', g_box(0.03, 0.02, 0.26), mat_toon('#2b2a33'), (0.12 * math.sin(k * 1.257), 0.03, -0.42 + 0.12 * math.cos(k * 1.257)), (0, k * 1.257, 0), d_, ink=0, share='ochl')
    return d_, scr
MD, MSCR = odesk(-1.2, -2.6); CD, CSCR = odesk(1.35, -2.6)
obj('photo', g_rbox(0.12, 0.15, 0.02, 0.01, 2), mat_toon('#f2c230'), (-0.65, 0.84, -2.85), (0.2, 0.3, 0), OF, ink=0.002)
SADPL = grp('sadpl', (-1.75, 0.76, -2.4), parent=OF)
obj('sp', g_cyl(0.05, 0.04, 0.08, 12), mat_toon('#c86a3a'), (0, 0.04, 0), parent=SADPL, ink=0.002)
obj('spl', g_tube([(0, 0.08, 0), (0.02, 0.2, 0), (0.08, 0.15, 0.02)], 0.006, 5), mat_toon('#8a9a3a'), parent=SADPL, ink=0.001)
# the paper stack (the "homework"), sheets fall on the desk
STACK = grp('stack', (-0.8, 0.76, -2.45), parent=OF)
for k in range(10): obj('ssh', g_box(0.3, 0.05, 0.22), mat_toon('#f6f3ec' if k % 3 else '#e8e0c8'), (0.01 * math.sin(k * 2.1), 0.025 + k * 0.05, 0.01 * math.cos(k * 1.3)), (0, 0.05 * math.sin(k), 0), STACK, ink=0.002, share='ssh%d' % (k % 3 != 0))
obj('stag', g_plane(0.14, 0.06), mat_toon('#e2453c'), (0, 0.4, 0.112), parent=STACK, ink=0)
# rules poster, teamwork poster, wall clock, employee-of-the-month chart, boss door, water cooler, printer, ceiling panels
obj('rules', g_plane(0.4, 0.56), mat_tex('rules', unlit=True), (0.7, 1.05, -3.41), parent=OF, ink=0.002)
obj('teamw', g_plane(0.6, 0.43), mat_tex('teamwork', unlit=True), (-1.2, 1.95, -3.97), parent=OF, ink=0.003)
OCLK = grp('oclock', (-0.1, 2.15, -3.96), parent=OF)
obj('ocb', g_cyl(0.2, 0.2, 0.04, 28), mat_toon('#2b2a33'), (0, 0, 0), (P2, 0, 0), OCLK, ink=0.004)
obj('ocf', g_circle(0.18, 28), mat_tex('wclock', unlit=True), (0, 0, 0.022), parent=OCLK, ink=0)
OCH = [grp('och', (0, 0, 0.026), parent=OCLK) for _ in range(2)]
obj('och1', g_box(0.016, 0.1, 0.005), mat_toon('#2b1f1c'), (0, 0.05, 0), parent=OCH[0], ink=0)
obj('och2', g_box(0.01, 0.15, 0.005), mat_toon('#2b1f1c'), (0, 0.075, 0), parent=OCH[1], ink=0)
CHART = grp('chart', (1.05, 1.75, -3.96), parent=OF)
obj('chf', g_plane(0.8, 0.6), mat_tex('chart', unlit=True), (0, 0, 0.012), parent=CHART, ink=0)
obj('chb', g_box(0.85, 0.65, 0.02), mat_toon('#2f5aa0'), (0, 0, 0), parent=CHART, ink=0.004)
obj('bdoor2', g_rbox(0.95, 2.1, 0.05, 0.02, 2), mat_toon('#8a6a4a'), (2.75, 1.05, -3.96), parent=OF, ink=0.006)
obj('bdplate', g_plane(0.36, 0.13), mat_tex('bossdoor', unlit=True), (2.75, 1.7, -3.93), parent=OF, ink=0.001)
obj('bdkn', g_sphere(0.03, 8, 6), mat_toon('#e0b04a', 0.2, 0.8), (3.1, 1.0, -3.92), parent=OF, ink=0.001)
WC = grp('cooler', (2.8, 0, -1.95), parent=OF)
obj('wcb', g_rbox(0.32, 0.9, 0.32, 0.03, 2), mat_toon('#f4f2ec'), (0, 0.45, 0), parent=WC, ink=0.005)
obj('wcbt', lathe([(0.12, 0), (0.13, 0.05), (0.13, 0.3), (0.05, 0.38), (0.03, 0.42)], 18), mat_toon('#7ac8f6', 0.1, 0.6), (0, 0.9, 0), parent=WC, ink=0.003, smooth=True)
BUBS = [obj('wbub', g_sphere(0.012, 6, 4), mat_toon('#ffffff'), parent=WC, ink=0, share='wbub', shadow=False) for _ in range(4)]
obj('printer', g_rbox(0.5, 0.3, 0.4, 0.03, 2), mat_toon('#c3cad3', 0.4, 0.5), (2.9, 0.75, -3.6), parent=OF, ink=0.005)
obj('prtab', g_box(0.6, 0.6, 0.45), mat_toon('#9aa4ae'), (2.9, 0.3, -3.6), parent=OF, ink=0.004)
for k in range(3):
    obj('cpanel', g_box(1.2, 0.04, 0.3), mat_emit('#f6fbff', 2.2), (-1.5 + k * 1.6, 2.72, -2.2), parent=OF, ink=0.002, share='cpanel', shadow=False)
BARS = [obj('bars', g_plane(1.6, 1.3), mat_tex('bars', alpha=True, unlit=True), (-1.2, 0.68, -3.41), parent=OF, ink=0, shadow=False),
        obj('bars2', g_plane(1.4, 0.7), mat_tex('bars', alpha=True, unlit=True), (-1.2, 0.785, -2.6), (-P2, 0, 0.2), OF, ink=0, shadow=False)]
GSTAR = obj('gstar', g_star(0.1, 0.045, 0.03), mat_toon('#f7c933', 0.3, 0.6, '#f7c933', 0.6), parent=OF, ink=0.003)
OLAMP = [lamp(OF, -1.0, 2.5, -2.2, energy=150, col=(0.97, 1.0, 1.0), r=1.5), lamp(OF, 1.5, 2.5, -2.2, energy=110, col=(0.97, 1.0, 1.0), r=1.5), lamp(OF, -3.0, 1.7, -2.0, energy=90, col=(1.0, 0.95, 0.85), r=0.8)]

def anim_office(f):
    for k, s in enumerate(SLATS): s.rotation_euler = (0, 0, 0.6 + 0.03 * math.sin(f * 0.05 + k * 0.3))
    clock_set(OCH[0], OCH[1], 19, 45 + (f % 600) * 0.01)
    MSCR.hide_render = False; CSCR.rotation_euler = (0, 0, 0)
    for k, b in enumerate(BUBS): u = ((f * 0.03 + k * 0.25) % 1.0); b.location = (0.02 * math.sin(k * 3), 0.95 + 0.3 * u, 0.02 * math.cos(k * 2)); b.hide_render = False
    SADPL.rotation_euler = (0, 0, 0.04 * math.sin(f * 0.05))
    st = FXS.get('stack', 0)
    STACK.location = (-0.8, 0.76 + 1.4 * (1 - M_smooth(st)) ** 2, -2.45); STACK.rotation_euler = (0, 0.3 * (1 - st), 0.1 * (1 - st))
    land = (f - 1247) / 22.0 if 1247 <= f < 1269 else -1
    puff_burst(PUFFS[:12], (-0.8, 0.8, -2.4), land, 0.12, 0.6)
    bl = FXS.get('blinds', 0)
    for b in BARS: b.hide_render = bl <= 0.01
    if bl > 0.01: BARS[0].scale = (1, bl, 1); BARS[1].scale = (bl, 1, 1)
    # gold star: floats from the boss toward Milo, then swerves onto the boss's own chart
    sr = FXS.get('star', -1)
    if sr is not None and sr >= 0:
        GSTAR.hide_render = False
        a_, b_, c_ = (-0.2, 1.4, -2.4), (-0.85, 1.4, -2.7), (1.3, 1.85, -3.92)
        if sr < 0.45: u = M_smooth(sr / 0.45); p = (lerp(a_[0], b_[0], u), lerp(a_[1], b_[1], u) + 0.1 * math.sin(math.pi * u), lerp(a_[2], b_[2], u))
        else: u = M_smooth((sr - 0.45) / 0.55); p = (lerp(b_[0], c_[0], u), lerp(b_[1], c_[1], u) + 0.25 * math.sin(math.pi * u), lerp(b_[2], c_[2], u))
        GSTAR.location = p; GSTAR.rotation_euler = (0, f * 0.15 if sr < 1 else 0, 0.2 * math.sin(f * 0.2))
    elif FXS.get('stars', 0): GSTAR.hide_render = False; GSTAR.location = (1.3, 1.85, -3.92); GSTAR.rotation_euler = (0, 0, 0)
    else: GSTAR.hide_render = True
ANIM['office'] = anim_office

# ================================================================== THE CONCEPT STAGE (time vs money) ==================================================================
SET_X['concept'] = 360; SET_X['concept_night'] = 360; CO = grp('set_concept', (360, 0, 0)); SETS['concept'] = CO; SETS['concept_night'] = CO
SET_LOOK['concept'] = ('#f0e0c8', 0.7, 1.4, (1.0, 0.95, 0.85)); SET_LOOK['concept_night'] = ('#1a2050', 0.35, 0.35, (0.6, 0.7, 1.0))
obj('cfloor', g_circle(7.0, 64), mat_tex('stage'), (0, 0.0, -2.0), (-P2, 0, 0), CO, ink=0)
obj('crim', g_torus(7.0, 0.08, 64, 8), mat_toon('#f2c230', 0.3, 0.7), (0, 0.02, -2.0), (P2, 0, 0), CO, ink=0)
CSKY = {'day': mat_tex('csky', unlit=True), 'night': mat_tex('cnight', unlit=True)}
CYC = obj('cyc', g_cyl(10.0, 10.0, 9.0, 64, False), CSKY['day'], (0, 4.0, -1.5), parent=CO, ink=0, shadow=False)
# the balance scale
GOLD = mat_toon('#e0a83a', 0.3, 0.8)
obj('sbase', g_cyl(0.55, 0.65, 0.18, 32), GOLD, (0, 0.09, -2.6), parent=CO, ink=0.006)
obj('spil', lathe([(0.12, 0), (0.08, 0.3), (0.07, 2.6), (0.1, 2.85)], 20), GOLD, (0, 0.18, -2.6), parent=CO, ink=0.005, smooth=True)
BEAM = grp('beam', (0, 2.95, -2.6), parent=CO)
obj('bm', g_rbox(3.8, 0.1, 0.12, 0.04, 2), GOLD, (0, 0, 0), parent=BEAM, ink=0.005)
obj('bpiv', g_sphere(0.13, 16, 12), GOLD, (0, 0, 0), parent=BEAM, ink=0.004, smooth=True)
for s_ in (-1, 1): obj('bend', g_sphere(0.07, 12, 10), GOLD, (s_ * 1.8, 0, 0), parent=BEAM, ink=0.003, smooth=True, share='bend')
PANS = []
for s_ in (-1, 1):
    pg = grp('pan', (s_ * 1.8, 0.95, -2.6), parent=CO)
    obj('pd', g_cyl(0.72, 0.62, 0.07, 32), GOLD, (0, 0, 0), parent=pg, ink=0.005, share='pd')
    for k in range(3): a_ = k * 2.094 + 0.5; obj('chn', g_tube([(0.62 * math.cos(a_), 0.03, 0.62 * math.sin(a_)), (0, 2.0, 0)], 0.012, 5), mat_toon('#c09030', 0.3, 0.8), parent=pg, ink=0.001, share='chn%d' % k)
    PANS.append(pg)
def hourglass(parent, loc, h, col='#f2c66a'):
    g_ = grp('hg', loc, parent=parent)
    for y_ in (0.0, h): obj('hgd', g_cyl(h * 0.32, h * 0.32, h * 0.05, 24), mat_toon('#8a5a34'), (0, y_, 0), parent=g_, ink=0.004)
    for k in range(3): a_ = k * 2.094; obj('hgp', g_cyl(h * 0.025, h * 0.025, h, 8), mat_toon('#8a5a34'), (h * 0.27 * math.cos(a_), h / 2, h * 0.27 * math.sin(a_)), parent=g_, ink=0.002)
    obj('hgg', lathe([(h * 0.22, h * 0.03), (h * 0.24, h * 0.2), (h * 0.04, h * 0.5), (h * 0.24, h * 0.8), (h * 0.22, h * 0.97)], 24, False), mat_toon('#d8eef8', 0.05, 0.6, '#d8eef8', 0.1), parent=g_, ink=0.002, smooth=True)
    sm = mat_toon(col, 0.8, 0.1, col, 0.25)
    top = obj('hgt', g_cone(h * 0.2, h * 0.26, 20), sm, (0, h * 0.53, 0), (math.pi, 0, 0), g_, ink=0)
    bot = obj('hgb', g_cone(h * 0.21, h * 0.24, 20), sm, (0, h * 0.04, 0), parent=g_, ink=0)
    stream = obj('hgs', g_cyl(h * 0.01, h * 0.01, h * 0.45, 6), sm, (0, h * 0.27, 0), parent=g_, ink=0)
    return {'g': g_, 'top': top, 'bot': bot, 's': stream, 'h': h}
def run_hourglass(H, amt, flowing, f):
    h = H['h']; a = max(0.02, amt); b = max(0.02, 1 - amt)
    H['top'].scale = (a ** 0.5, a, a ** 0.5); H['top'].location = (0, h * 0.5 - h * 0.25 * (1 - a) + h * 0.03, 0)
    H['bot'].scale = (b ** 0.5, b, b ** 0.5); H['s'].hide_render = not flowing
HGL = hourglass(PANS[0], (-0.42, 0.035, 0.05), 1.15)
HGR = hourglass(PANS[1], (0.42, 0.035, 0.05), 0.55)
GLOWL = lamp(PANS[0], -0.42, 0.7, 0.4, energy=0, col=(1.0, 0.85, 0.5), r=0.3)
PIGC = grp('pigc', (0.4, 0.035, 0.3), (0, 0.6, 0), PANS[0])
obj('pcb', g_sphere(0.16, 16, 12), mat_toon('#f59ab8', 0.4), (0, 0.16, 0), parent=PIGC, ink=0.004, smooth=True).scale = (1.25, 1.0, 1.0)
obj('pcs', g_cyl(0.05, 0.05, 0.05, 12), mat_toon('#e27098'), (0.2, 0.16, 0), (0, 0, P2), PIGC, ink=0.002)
for s_ in (-1, 1): obj('pce', g_cone(0.04, 0.06, 6), mat_toon('#e27098'), (0.12, 0.3, s_ * 0.06), parent=PIGC, ink=0.002, share='pce')
for sx in (-1, 1):
    for sz in (-1, 1): obj('pcl', g_cyl(0.025, 0.025, 0.06, 8), mat_toon('#e27098'), (sx * 0.09, 0.03, sz * 0.07), parent=PIGC, ink=0.001, share='pcl')
obj('pcslot', g_box(0.08, 0.01, 0.015), mat_toon('#2b2a33'), (0, 0.32, 0), parent=PIGC, ink=0)
MBAG = grp('mbag', (-0.38, 0.035, 0.3), parent=PANS[1])
obj('mbb', g_sphere(0.2, 16, 12), mat_toon('#c8a070', 0.8), (0, 0.19, 0), parent=MBAG, ink=0.004, smooth=True).scale = (1.0, 1.05, 0.9)
obj('mbt', g_cone(0.08, 0.12, 10), mat_toon('#c8a070', 0.8), (0, 0.42, 0), (math.pi, 0, 0), MBAG, ink=0.003)
obj('mbs', g_circle(0.09, 20), mat_tex('coin', unlit=True), (0, 0.2, 0.185), parent=MBAG, ink=0)
# sun + summer banner, moon, RENT envelope, worry cloud, rain
SUN = grp('csun', (-2.6, -1.0, -7.0), parent=CO)
obj('sunb', g_circle(1.0, 40), mat_emit('#ffd84a', 2.5), (0, 0, 0), parent=SUN, ink=0, shadow=False)
SRAYS = grp('srays', (0, 0, -0.02), parent=SUN)
for k in range(12): obj('sray', g_box(0.12, 0.5, 0.01), mat_emit('#ffb43a', 2.2), (1.35 * math.sin(k * 0.5236), 1.35 * math.cos(k * 0.5236), 0), (0, 0, -k * 0.5236), SRAYS, ink=0, share='sray', shadow=False)
BANNER = grp('banner', (-1.8, 3.4, -3.3), parent=CO)
obj('bnf', g_plane(1.6, 0.46), mat_tex('summer', unlit=True), (0, -0.25, 0.012), parent=BANNER, ink=0)
obj('bnb', g_box(1.66, 0.5, 0.02), mat_toon('#e8506a'), (0, -0.25, 0), parent=BANNER, ink=0.004)
for s_ in (-1, 1): obj('bnr', g_cyl(0.006, 0.006, 0.6, 4), mat_toon('#2b2a33'), (s_ * 0.75, 0.3, 0), parent=BANNER, ink=0, share='bnr')
MOON = grp('moon', (-2.2, 3.7, -7.0), parent=CO)
obj('mn', g_circle(0.7, 40), mat_emit('#fff6d0', 2.5), (0, 0, 0), parent=MOON, ink=0, shadow=False)
obj('mnc', g_circle(0.62, 40), mat_toon('#1a2050'), (0.3, 0.2, 0.01), parent=MOON, ink=0, shadow=False)
RENT = obj('rent', g_plane(0.4, 0.26), mat_tex('rent', unlit=True), parent=CO, ink=0.002, shadow=False)
CLOUD = grp('cloud', (1.8, 3.2, -2.6), parent=CO)
for k in range(6): obj('cl', g_sphere(0.22 + 0.06 * (k % 3), 12, 10), mat_toon('#6a6f80', 0.9), (-0.45 + k * 0.18, 0.08 * math.sin(k * 2.1), 0.08 * math.cos(k * 1.7)), parent=CLOUD, ink=0.004, smooth=True, share='cl%d' % (k % 3))
RAIN = [obj('rain', g_cyl(0.006, 0.006, 0.12, 4), mat_toon('#7ac8f6', 0.2, 0.5), parent=CO, ink=0, share='rain', shadow=False) for _ in range(14)]
# the beach patch: sand, ocean, umbrella, palm, beach chair
BEACH = grp('beach', (3.75, 0, -1.1), parent=CO)
obj('bsand', g_cyl(1.15, 1.2, 0.08, 40), mat_tex('sand'), (0, 0.04, 0), parent=BEACH, ink=0.004)
OCEAN = obj('bocean', g_rbox(2.2, 0.06, 0.55, 0.03, 2), mat_tex('ocean', rep=(2, 1)), (0.1, 0.06, -0.95), parent=BEACH, ink=0.003)
UMB = grp('umb', (0.45, 0.08, -0.4), (0.1, 0, -0.12), BEACH)
obj('upole', g_cyl(0.02, 0.02, 1.7, 8), mat_toon('#f6f3ee'), (0, 0.85, 0), parent=UMB, ink=0.002)
obj('ucan', g_cone(0.85, 0.35, 16), mat_tex('awning', rep=(4, 1)), (0, 1.55, 0), parent=UMB, ink=0.005)
PALM = grp('palm', (0.95, 0.08, -0.7), parent=BEACH)
obj('ptr', g_tube([(0, 0, 0), (0.08, 0.6, 0), (0.0, 1.2, 0), (-0.15, 1.8, 0)], 0.07, 8), mat_toon('#a0703a'), parent=PALM, ink=0.004)
PFR = grp('pfr', (-0.15, 1.8, 0), parent=PALM)
for k in range(6): a_ = k * 1.047; obj('pleaf', g_tube([(0, 0, 0), (0.4 * math.cos(a_), 0.15, 0.4 * math.sin(a_)), (0.75 * math.cos(a_), -0.2, 0.75 * math.sin(a_))], 0.05, 6), mat_toon('#3aa05a'), parent=PFR, ink=0.003, share='pleaf%d' % k)
for k in range(3): obj('coco', g_sphere(0.06, 10, 8), mat_toon('#6a4a2a'), (0.05 * math.cos(k * 2.1), -0.05, 0.05 * math.sin(k * 2.1)), parent=PFR, ink=0.002, smooth=True, share='coco')
BCH = grp('bchair', (-0.2, 0.08, -0.05), (0, 0.25, 0), BEACH)
obj('bcs', g_box(0.5, 0.04, 0.45), mat_tex('awning', rep=(2, 1)), (0, 0.26, 0), (-0.15, 0, 0), BCH, ink=0.003)
obj('bcb', g_box(0.5, 0.6, 0.04), mat_tex('awning', rep=(2, 1)), (0, 0.55, -0.28), (-0.35, 0, 0), BCH, ink=0.003)
for sx in (-1, 1): obj('bcf', g_tube([(sx * 0.25, 0, 0.22), (sx * 0.25, 0.26, 0.0), (sx * 0.25, 0.8, -0.4)], 0.015, 5), mat_toon('#f6f3ee'), parent=BCH, ink=0.001, share='bcf')
CLAMP = [lamp(CO, 0, 4.0, 0.5, energy=260, col=(1.0, 0.95, 0.88), r=2.0), lamp(CO, -2.5, 2.5, -1.0, energy=90, col=(1.0, 0.9, 0.7), r=1.0), lamp(CO, 2.5, 2.5, -1.0, energy=90, col=(0.9, 0.95, 1.0), r=1.0)]

def anim_concept(f):
    nt = FXS.get('night', 0); CYC.active_material = CSKY['night' if nt > 0.5 else 'day']
    for k, L in enumerate(CLAMP): L.data.energy = [260, 90, 90][k] * (1 - 0.55 * nt)
    tip = FXS.get('tip', 0); th = -0.21 * tip + 0.01 * math.sin(f * 0.08)
    BEAM.rotation_euler = (0, 0, th)
    for s_, pg in zip((-1, 1), PANS):
        pg.location = (s_ * 1.8 * math.cos(th), 2.95 + s_ * 1.8 * math.sin(th) - 2.0, -2.6); pg.rotation_euler = (0, 0.03 * math.sin(f * 0.05 + s_), 0)
    run_hourglass(HGL, FXS.get('sandL', 1), True, f); run_hourglass(HGR, FXS.get('sandR', 0.85), FXS.get('sandR', 0.85) > 0.05, f)
    HGL['g'].rotation_euler = (0, f * 0.01, 0); GLOWL.data.energy = 60 * FXS.get('glowL', 0)
    PIGC.rotation_euler = (0, 0.6, 0.08 * math.sin(f * 0.6) * (1 if f < 1590 else 0))
    mo = FXS.get('moth', -1)
    if mo is not None and mo >= 0:
        show(FLY, True); FLY.location = (-1.8 + 0.4 + 0.6 * mo, 1.3 + 1.0 * mo + 0.08 * math.sin(f * 0.6), -2.3 + 0.3 * math.sin(f * 0.3))
        for s_, w in zip((-1, 1), WINGS): w.rotation_euler = (0, s_ * 0.9 * math.sin(f * 1.8), 0)
        FLY.scale = (2.5, 2.5, 2.5)
    su = FXS.get('sun', 0); SUN.location = (-2.6, -1.2 + 4.6 * su, -7.0); SRAYS.rotation_euler = (0, 0, f * 0.02); show(SUN, su > 0.01)
    bn = FXS.get('banner', -1)
    if bn is None or bn < 0: show(BANNER, False)
    else: show(BANNER, True); BANNER.location = (-1.8, 4.6 - 1.6 * bn, -3.3); BANNER.rotation_euler = (0, 0, 0.06 * math.sin(f * 0.15))
    show(MOON, nt > 0.5)
    for k, a in enumerate(AMB):
        o = a['o']; o.hide_render = not FXS.get('stars', 0)
        if not o.hide_render:
            o.location = (-4.0 + (k % 7) * 1.2, 2.6 + 1.6 * ((k * 0.37) % 1), -5.5); s_ = 0.04 + 0.03 * abs(math.sin(f * 0.1 + k)); o.scale = (s_, s_, s_); o.rotation_euler = (f * 0.05, f * 0.07, 0)
    re = FXS.get('rent', -1)
    if re is None or re < 0: RENT.hide_render = True
    else:
        RENT.hide_render = re >= 1; head_y = PANS[0].location[1] + 1.25
        if re < 0.45: u = re / 0.45; RENT.location = (-1.8, 4.2 - (4.2 - head_y) * u * u, -2.4); RENT.rotation_euler = (0.3 * math.sin(f * 0.2), 0, 0.4 * math.sin(f * 0.15))
        else: u = (re - 0.45) / 0.55; RENT.location = (-1.8 - 2.6 * u, head_y + 1.4 * u - 1.0 * u * u, -2.4 + 0.5 * u); RENT.rotation_euler = (f * 0.3, f * 0.25, f * 0.2)
    co = FXS.get('coins', -1); base_y = PANS[1].location[1] + 0.05
    for k, c in enumerate(COINS[:48]):
        o = c['o']
        if co is None or co < 0: o.hide_render = True; continue
        r_ = c['r']; t0 = (k / 48) * 0.6; u = clamp((co - t0) / 0.35)
        if u <= 0: o.hide_render = True; continue
        o.hide_render = False; tx, tz = 1.8 + (r_[0] - 0.5) * 0.9, -2.6 + (r_[1] - 0.5) * 0.8; ty = base_y + 0.01 + (k % 12) * 0.012
        o.location = (tx, lerp(4.5, ty, u * u), tz); o.rotation_euler = ((1 - u) * (f * 0.4 + k), 0, (1 - u) * k + r_[2] * 0.3)
    cl = FXS.get('cloud', -1)
    if cl is None or cl < 0: show(CLOUD, False)
    else:
        show(CLOUD, True); pop(CLOUD, M_back(cl)); CLOUD.location = (1.8 * math.cos(th) + 0.05 * math.sin(f * 0.05), PANS[1].location[1] + 2.35, -2.6)
    for k, o in enumerate(RAIN):
        if cl is None or cl < 0.5: o.hide_render = True; continue
        o.hide_render = False; u = ((f * 0.06 + k * 0.071) % 1.0); o.location = (CLOUD.location[0] - 0.45 + (k % 7) * 0.15, CLOUD.location[1] - 0.2 - 1.6 * u, -2.6 + 0.12 * ((k * 3) % 5 - 2))
    orb = FXS.get('orbit', 0)
    for k, b in enumerate(BILLS[:6]):
        o = b['o']
        if not orb: o.hide_render = True; continue
        o.hide_render = False; a_ = f * 0.07 + k * 1.047; o.location = (1.8 + 0.6 * math.cos(a_), PANS[1].location[1] + 1.7 + 0.12 * math.sin(a_ * 2), -2.6 + 0.6 * math.sin(a_)); o.rotation_euler = (P2 * 0.4, -a_, 0.2 * math.sin(f * 0.2 + k))
    OCEAN.location = (0.1, 0.06 + 0.015 * math.sin(f * 0.12), -0.95)
    PFR.rotation_euler = (0.06 * math.sin(f * 0.05), f * 0.004, 0.06 * math.cos(f * 0.04))
    UMB.rotation_euler = (0.1, 0.02 * math.sin(f * 0.06), -0.12)
ANIM['concept'] = anim_concept; ANIM['concept_night'] = anim_concept

# ================================================================== THE STREET (seen from his office window) ==================================================================
SET_X['street'] = 480; STR = grp('set_street', (480, 0, 0)); SETS['street'] = STR
SET_LOOK['street'] = ('#cfe6f8', 0.8, 2.0, (1.0, 0.96, 0.88))
obj('sky', g_plane(80, 40), mat_toon('#a8d8f8', 0.9, 0.1, '#a8d8f8', 0.6), (0, 10, -30), parent=STR, ink=0, shadow=False)
obj('road', g_plane(30, 3.6), mat_tex('road', rep=(8, 1)), (0, 0.0, 0.8), (-P2, 0, 0), STR, ink=0)
obj('walkn', g_box(30, 0.12, 2.2), mat_tex('pave', rep=(12, 1)), (0, 0.06, -2.1), parent=STR, ink=0.004)
obj('walkf', g_box(30, 0.12, 1.2), mat_tex('pave', rep=(12, 1)), (0, 0.06, 3.2), parent=STR, ink=0.004)
for z_ in (-1.0, 2.6): obj('curb', g_box(30, 0.14, 0.12), mat_toon('#d8d4cc'), (0, 0.07, z_), parent=STR, ink=0.003, share='curb')
# the brick wall building (where the kid plays)
obj('brick', g_plane(30, 8), mat_tex('brick', rep=(14, 4)), (0, 4.0, -3.2), parent=STR, ink=0)
obj('bcornice', g_box(30, 0.25, 0.3), mat_toon('#c9bfb0'), (0, 7.9, -3.1), parent=STR, ink=0.004)
for k, x_ in enumerate((-6.5, -3.5, 3.5, 6.5)):
    for y_ in (2.6, 5.2):
        obj('bwin', g_box(1.0, 1.3, 0.06), mat_toon('#3a4a6a', 0.2, 0.5), (x_, y_, -3.17), parent=STR, ink=0.004, share='bwin')
        obj('bwsill', g_box(1.15, 0.08, 0.18), mat_toon('#d8d4cc'), (x_, y_ - 0.7, -3.1), parent=STR, ink=0.002, share='bwsill')
        obj('bwmul', g_box(0.05, 1.3, 0.08), mat_toon('#f6f3ee'), (x_, y_, -3.14), parent=STR, ink=0, share='bwmul')
obj('chalk', g_plane(1.0, 1.0), mat_tex('chalk', alpha=True, unlit=True), (0.6, 0.75, -3.18), parent=STR, ink=0, shadow=False)
obj('drain', g_cyl(0.05, 0.05, 7.6, 8), mat_toon('#6a7480', 0.3, 0.7), (2.2, 3.9, -3.1), parent=STR, ink=0.002)
obj('shopsign', g_plane(2.2, 0.55), mat_tex('shop', unlit=True), (-5.0, 2.0, -3.16), parent=STR, ink=0.003)
AWN = grp('awn', (-5.0, 1.65, -3.2), parent=STR)
obj('awnc', g_box(2.4, 0.04, 0.8), mat_tex('awning', rep=(4, 1)), (0, 0, 0.4), (0.35, 0, 0), AWN, ink=0.004)
obj('shopwin', g_box(2.0, 1.2, 0.05), mat_toon('#9fd6f5', 0.1, 0.6), (-5.0, 0.8, -3.17), parent=STR, ink=0.004)
obj('sdoor', g_box(0.9, 2.0, 0.06), mat_toon('#2f8f6a'), (-2.8, 1.12, -3.17), parent=STR, ink=0.004)
# the office building (near side), with Milo's open window and a little lit room behind it
FAC = mat_tex('facade', rep=(1, 1))
for (cx, cy, w, h) in ((-4.0, 4.5, 8.4, 9.0), (5.4, 4.5, 7.2, 9.0), (1.0, 2.7, 1.6, 5.4), (1.0, 8.1, 1.6, 1.8)):
    obj('fac', g_plane(w, h), FAC, (cx, cy, 3.6), (0, math.pi, 0), STR, ink=0)
obj('wframe2', beams([((0.2, 5.4, 3.58), (1.8, 5.4, 3.58)), ((0.2, 7.2, 3.58), (1.8, 7.2, 3.58)), ((0.2, 5.4, 3.58), (0.2, 7.2, 3.58)), ((1.8, 5.4, 3.58), (1.8, 7.2, 3.58))], 0.06), mat_toon('#f6f3ee'), parent=STR, ink=0.004)
obj('wsill2', g_box(1.8, 0.08, 0.25), mat_toon('#f6f3ee'), (1.0, 5.36, 3.5), parent=STR, ink=0.003)
obj('ofloor', g_box(2.0, 0.1, 1.6), mat_tex('carpet'), (1.0, 5.07, 4.4), parent=STR, ink=0)
obj('oback', g_plane(2.0, 2.4), mat_tex('owall'), (1.0, 6.2, 5.2), (0, math.pi, 0), STR, ink=0)
for s_ in (-1, 1): obj('oside', g_plane(1.6, 2.4), mat_tex('owall'), (1.0 + s_ * 1.0, 6.2, 4.4), (0, -s_ * P2, 0), STR, ink=0, share='oside')
obj('oceil', g_plane(2.0, 1.6), mat_toon('#e8e4dc'), (1.0, 7.4, 4.4), (P2, 0, 0), STR, ink=0)
obj('opanel', g_box(0.9, 0.03, 0.25), mat_emit('#f6fbff', 2.0), (1.0, 7.35, 4.6), parent=STR, ink=0, shadow=False)
lamp(STR, 1.0, 6.9, 4.2, energy=60, col=(0.97, 1.0, 1.0), r=0.6)
# street props: lamp posts, tree, hydrant, bench, bin, parked car, passing car, pigeons
for x_ in (-4.0, 4.5):
    lp = grp('lpost', (x_, 0.12, -1.3), parent=STR)
    obj('lpp', g_cyl(0.05, 0.07, 3.6, 10), mat_toon('#2b3a4a', 0.3, 0.6), (0, 1.8, 0), parent=lp, ink=0.003, share='lpp')
    obj('lph', g_rbox(0.3, 0.2, 0.3, 0.05, 2), mat_toon('#2b3a4a', 0.3, 0.6), (0, 3.65, 0), parent=lp, ink=0.003, share='lph')
    obj('lpb', g_sphere(0.1, 10, 8), mat_toon('#fff2c8', 0.3, 0.1, '#fff2c8', 0.5), (0, 3.52, 0), parent=lp, ink=0, share='lpb')
TREE = grp('tree', (3.2, 0.12, -2.4), parent=STR)
obj('trk', g_cyl(0.1, 0.14, 1.6, 10), mat_toon('#7a5a3a'), (0, 0.8, 0), parent=TREE, ink=0.004)
CAN = grp('canopy', (0, 1.9, 0), parent=TREE)
for k in range(6): obj('lv', g_sphere(0.5 - 0.05 * (k % 3), 12, 10), mat_toon(['#4f9a4a', '#5fae52', '#3f8a3e'][k % 3]), (0.4 * math.cos(k * 1.05), 0.2 * (k % 2) + 0.1, 0.35 * math.sin(k * 1.05)), parent=CAN, ink=0.005, smooth=True, share='lv%d' % (k % 3))
HYD = grp('hyd', (1.7, 0.12, -1.35), parent=STR)
obj('hb', g_cyl(0.09, 0.1, 0.45, 14), mat_toon('#e2453c'), (0, 0.22, 0), parent=HYD, ink=0.003)
obj('hc', g_sphere(0.09, 12, 8), mat_toon('#e2453c'), (0, 0.45, 0), parent=HYD, ink=0.003, smooth=True)
for s_ in (-1, 1): obj('hn', g_cyl(0.035, 0.035, 0.08, 8), mat_toon('#e2453c'), (s_ * 0.11, 0.3, 0), (0, 0, P2), HYD, ink=0.002, share='hn')
BEN_ = grp('bench', (-2.2, 0.12, -2.75), parent=STR)
obj('bs_', g_box(1.4, 0.05, 0.4), mat_toon('#a06a3a'), (0, 0.45, 0), parent=BEN_, ink=0.004)
obj('bb_', g_box(1.4, 0.3, 0.05), mat_toon('#a06a3a'), (0, 0.7, -0.2), (-0.15, 0, 0), BEN_, ink=0.004)
for s_ in (-1, 1): obj('bl_', g_box(0.05, 0.45, 0.4), mat_toon('#2b3a4a'), (s_ * 0.6, 0.22, 0), parent=BEN_, ink=0.002, share='bl_')
obj('bin', g_cyl(0.2, 0.18, 0.6, 14), mat_toon('#3a6a4a'), (-0.9, 0.42, -2.9), parent=STR, ink=0.004)
make_car(STR, '#e8506a', '#f6efe0', (-4.0, 0, 0.0), P2)
CAR2 = make_car(STR, '#3a7ad0', '#f6efe0', (0, 0, 1.7), -P2)[0]
PIGEONS = []
for k in range(3):
    pg = grp('pigeon', (-1.2 + k * 0.5, 0.12, -1.6 - 0.2 * k), parent=STR)
    obj('pgb', g_sphere(0.07, 10, 8), mat_toon('#8a92a0'), (0, 0.07, 0), parent=pg, ink=0.002, smooth=True, share='pgb').scale = (1.0, 0.85, 1.4)
    obj('pgh', g_sphere(0.04, 8, 6), mat_toon('#6a7290'), (0, 0.14, 0.08), parent=pg, ink=0.002, smooth=True, share='pgh')
    PIGEONS.append(pg)
SBALL = obj('sball', g_sphere(0.11, 16, 12), mat_toon('#f6f3ee'), parent=STR, ink=0.003, smooth=True)
for k in range(6): obj('sbp', g_sphere(0.035, 8, 6), mat_toon('#2b2a33'), (0.1 * math.cos(k * 1.05) * (1 if k % 2 else 0.9), 0.1 * math.sin(k * 1.05), 0.03 * (k % 3 - 1)), parent=SBALL, ink=0, share='sbp')
lamp(STR, 0.5, 3.0, -0.5, energy=120, col=(1.0, 0.95, 0.85), r=2.0)

def anim_street(f):
    ph = ((f - 2123) % 34) / 34.0
    foot, wall, ground = (0.32, 0.12 + 0.11, -2.0), (0.6, 0.75, -3.08), (0.34, 0.12 + 0.11, -2.05)
    if ph < 0.45: u = ph / 0.45; p = (lerp(foot[0], wall[0], u), lerp(foot[1], wall[1], u) + 0.35 * math.sin(math.pi * u), lerp(foot[2], wall[2], u))
    else: u = (ph - 0.45) / 0.55; p = (lerp(wall[0], ground[0], u), lerp(wall[1], ground[1], u) + 0.25 * math.sin(math.pi * u) - 0.1 * u, lerp(wall[2], ground[2], u))
    SBALL.location = (p[0], max(0.23, p[1]), p[2]); SBALL.rotation_euler = (f * 0.4, 0, f * 0.1)
    if 0.43 < ph < 0.5:
        for k, a in enumerate(AMB[:5]):
            o = a['o']; o.hide_render = False; u2 = (ph - 0.43) / 0.07; ang = k * 1.256; o.location = (0.6 + 0.3 * math.cos(ang) * u2, 0.75 + 0.3 * math.sin(ang) * u2, -3.1); s_ = 0.03 * (1 - u2) + 0.005; o.scale = (s_, s_, s_)
    CAN.rotation_euler = (0.03 * math.sin(f * 0.04), 0, 0.03 * math.cos(f * 0.05))
    CAR2.location = (-14 + ((f * 0.12) % 28), 0, 1.7)
    for k, pg in enumerate(PIGEONS):
        peck = abs(math.sin(f * 0.25 + k * 2)); pg.location = (-1.2 + k * 0.5 + 0.2 * math.sin(f * 0.02 + k), 0.12 + 0.03 * (peck > 0.95), -1.6 - 0.2 * k); pg.rotation_euler = (0.4 * peck, 1.0 * math.sin(f * 0.01 + k), 0)
ANIM['street'] = anim_street

# ---- atmospheric haze (non-scattering, set-coloured)
_W = bpy.context.scene.world; _wnt = _W.node_tree
_wout = [n_ for n_ in _wnt.nodes if n_.type == 'OUTPUT_WORLD'][0]
HAZE = _wnt.nodes.new('ShaderNodeVolumePrincipled'); _wnt.links.new(HAZE.outputs[0], _wout.inputs['Volume'])
HAZE.inputs['Color'].default_value = (0, 0, 0, 1); HAZE.inputs['Density'].default_value = 0.0
try:
    S.eevee.volumetric_start = 1.0; S.eevee.volumetric_end = 80.0; S.eevee.volumetric_tile_size = '16'; S.eevee.volumetric_samples = 16
except Exception: pass
SET_HAZE = {'bedroom': (0.003, '#fff2d8'), 'bedroom_night': (0.004, '#4a5aaa'), 'apartment': (0.003, '#eef2f8'), 'apt_night': (0.005, '#3a4a9a'),
            'office': (0.003, '#f2f6fa'), 'concept': (0.006, '#f8d8a8'), 'concept_night': (0.008, '#4a4aa8'), 'street': (0.004, '#d8ecfa')}
def set_haze(setname):
    d_, col_ = SET_HAZE.get(setname, (0.0, '#ffffff')); c_ = hexc(col_)
    HAZE.inputs['Density'].default_value = d_
    HAZE.inputs['Emission Color'].default_value = c_; HAZE.inputs['Emission Strength'].default_value = d_ * 0.85

def animate_sets(f, setname):
    sun.rotation_euler = (math.radians(50), 0, math.radians(-25))
    for o_ in FXG.children_recursive: o_.hide_render = True
    set_haze(setname)
    if setname in ANIM: ANIM[setname](f)
