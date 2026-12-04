# Pick Six sets (replaces blender/parts/d_sets_example.py via `python build.py --sets projects/pick6/blender/sets_pick6.py`).
# Set X offsets: track 0 (+ track_dusk), otb 120, lab 240, den 360, class 480, court 600.
# street 0 (+ street_night), studio 120, office 240 (+ office_night), factory 360, court 480, home 600 (+ home_night).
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

# ================================================================== RACE TRACK (sunny championship day / dusk) ==================================================================
SET_X['track'] = 0; TR = grp('set_track', (0, 0, 0)); SETS['track'] = TR
SET_LOOK['track'] = ('#9fd8ff', 1.0, 3.0, (1.0, 0.95, 0.84))
SETS['track_dusk'] = TR; SET_X['track_dusk'] = 0
SET_LOOK['track_dusk'] = ('#f0906a', 0.75, 1.3, (1.0, 0.62, 0.42))
obj('dirt', g_plane(140, 7.6), mat_tex('dirt', rep=(18, 1), rough=0.95), (0, 0.0, -5.6), (-P2, 0, 0), TR, ink=0)
obj('infield', g_plane(140, 40), mat_tex('grass', rep=(14, 4), rough=0.9), (0, -0.01, -29.4), (-P2, 0, 0), TR, ink=0)
obj('apron', g_plane(140, 8), mat_toon('#cfc6b4', 0.9), (0, 0.0, 2.2), (-P2, 0, 0), TR, ink=0)
for k in range(28): obj('seam', g_box(0.03, 0.01, 8), mat_toon('#b4ab98'), (-67 + k * 5, 0.004, 2.2), parent=TR, ink=0, share='seam')
SKYB = obj('hills', g_plane(240, 60), mat_tex('hills', unlit=True), (0, 14, -70), parent=TR, ink=0, shadow=False)
SKYD = obj('dusk', g_plane(240, 60), mat_tex('dusk', unlit=True), (0, 14, -69.9), parent=TR, ink=0, shadow=False)
# white rails: near (apron side) and far (infield side), posts every 2 m
RAILM = mat_toon('#f6f3ec', 0.5)
for z_, h_ in ((-1.7, 1.05), (-9.5, 1.0)):
    obj('rail', g_tube([(-70, h_, z_), (70, h_, z_)], 0.06, 8), RAILM, parent=TR, ink=0.004)
    obj('rail2', g_tube([(-70, h_ - 0.45, z_), (70, h_ - 0.45, z_)], 0.03, 6), RAILM, parent=TR, ink=0.002)
    for k in range(71): obj('rpost', g_box(0.08, h_, 0.08), RAILM, (-70 + k * 2, h_ / 2, z_), parent=TR, ink=0.002, share='rpost%d' % int(h_ * 100))
# hedge + flower beds along the infield rail
obj('hedge', g_box(140, 0.7, 0.8), mat_toon('#3f8a3a', 0.9), (0, 0.35, -10.4), parent=TR, ink=0.006)
for k in range(46):
    x_ = -68 + k * 3; obj('flw', g_sphere(0.22, 8, 6), mat_toon(['#e8506a', '#f2c230', '#f4efe2', '#e86ab0'][k % 4], 0.8), (x_, 0.72, -10.0), parent=TR, ink=0.002, share='flw%d' % (k % 4))
# finish post (near side) with the round FINISH disc, plus the far-side photo-finish mirror
FP = grp('finishpost', (0, 0, -1.35), parent=TR)
obj('fpole', g_cyl(0.07, 0.08, 3.2, 12), mat_toon('#f6f3ec'), (0, 1.6, 0), parent=FP, ink=0.004)
for k in range(6): obj('fband', g_cyl(0.081, 0.081, 0.22, 12), mat_toon('#c62f2f'), (0, 0.4 + k * 0.5, 0), parent=FP, ink=0, share='fband')
obj('fdisc', g_cyl(0.45, 0.45, 0.04, 28), mat_toon('#c62f2f'), (0, 3.35, 0), (P2, 0, 0), FP, ink=0.006)
obj('fsign', g_plane(0.78, 0.39), mat_tex('finish', unlit=True), (0, 3.35, 0.025), parent=FP, ink=0)
obj('fline', g_box(0.12, 0.012, 7.6), mat_toon('#f6f3ec'), (0, 0.006, -4.25), parent=FP, ink=0)
obj('mirror', g_box(0.9, 1.4, 0.08), mat_toon('#9ac0d8', 0.1, 0.9), (0, 1.9, -8.45), parent=FP, ink=0.004)
obj('mpole', g_cyl(0.05, 0.05, 1.2, 8), mat_toon('#f6f3ec'), (0, 0.6, -8.45), parent=FP, ink=0.002)
# the infield tote board (texture swaps by story event) on two pylons, banner on top
TB = grp('tote', (6.0, 0, -20.0), parent=TR)
for s_ in (-1, 1): obj('pylon', g_box(0.6, 3.0, 0.6), mat_toon('#2b2f3d'), (s_ * 3.4, 1.5, 0), parent=TB, ink=0.006)
obj('tframe', g_rbox(9.6, 6.2, 0.6, 0.08, 2), mat_toon('#1c2a55', 0.4), (0, 5.8, -0.1), parent=TB, ink=0.012)
TOTEM = {k: mat_tex(t, unlit=True) for k, t in (('cup', 'tote_odds'), ('r4', 'tote_r4'), ('pot', 'tote_pot'), ('odds', 'tote_odds'), ('off', 'tote_off'))}
TOTE = obj('tface', g_plane(8.8, 5.5), TOTEM['cup'], (0, 5.6, 0.21), parent=TB, ink=0, shadow=False)
obj('tban', g_plane(9.4, 1.0), mat_tex('sign_cup', unlit=True), (0, 9.3, 0.0), parent=TB, ink=0.004)
obj('tbanb', g_box(9.6, 1.15, 0.12), mat_toon('#1c2a55'), (0, 9.3, -0.08), parent=TB, ink=0.006)
for k in range(5): obj('tflag', g_cone(0.25, 0.6, 4), mat_toon(['#c62f2f', '#f2c230', '#1f6a3a', '#1f4fa8', '#f4efe2'][k]), (-3.6 + k * 1.8, 10.2, 0), (0, 0, math.pi), TB, ink=0.003)
TLIGHT = lamp(TB, 0, 5.6, 2.5, energy=0, col=(1.0, 0.8, 0.5), r=2.0)
# six race panels along the near rail (x 10..25), each with a tick that pops on
RPCHK = []
for k in range(6):
    x_ = 12.0 + k * 3.0; rg = grp('rpanel', (x_, 0, -1.45), parent=TR)
    obj('rpp', g_box(0.08, 1.2, 0.08), mat_toon('#2b2f3d'), (0, 0.6, -0.05), parent=rg, ink=0.002)
    obj('rpb', g_box(1.0, 1.0, 0.06), mat_toon('#1c2a55'), (0, 1.65, -0.05), parent=rg, ink=0.006)
    obj('rpf', g_plane(0.92, 0.92), mat_tex('rp%d' % (k + 1), unlit=True), (0, 1.65, -0.015), parent=rg, ink=0)
    RPCHK.append(obj('rpc', g_plane(0.8, 0.8), mat_tex('check', alpha=True, unlit=True), (0.15, 1.85, 0.05), parent=rg, ink=0, shadow=False))
# starting gate (x -22.6, spans the track), green, 5 stalls, front doors swing open
SG = grp('gate', (-21.9, 0, -5.4), parent=TR)
GM = mat_toon('#2f7a4a', 0.5); GDOOR = []; GCHK = []
obj('gtop', g_box(1.6, 0.25, 6.0), GM, (-0.6, 2.75, 0), parent=SG, ink=0.008)
obj('gsign', g_box(0.08, 0.5, 5.6), mat_toon('#f2c230'), (0.22, 2.75, 0), parent=SG, ink=0.004)
for k in range(6):
    z_ = 2.5 - k * 1.0
    obj('gpart', g_box(1.6, 2.6, 0.08), GM, (-0.6, 1.3, z_), parent=SG, ink=0.006, share='gpart')
for k in range(5):
    z_ = 2.0 - k * 1.0
    hg = grp('hinge', (0.2, 0, z_ + 0.5), parent=SG); GDOOR.append(hg)
    obj('door', g_box(0.06, 0.85, 0.95), mat_toon('#d0302a'), (0, 0.72, -0.48), parent=hg, ink=0.004, share='gdoor')
    obj('dnum', g_plane(0.4, 0.4), mat_toon('#f4efe2'), (0.04, 0.85, -0.48), (0, P2, 0), hg, ink=0.002, share='dnum')
    GCHK.append(obj('gchk', g_plane(0.75, 0.75), mat_tex('check', alpha=True, unlit=True), (0.6, 3.35, z_), (0, P2 * 0.6, 0), SG, ink=0, shadow=False))
for s_ in (-1, 1): obj('gwheel', g_cyl(0.35, 0.35, 0.2, 16), mat_toon('#2b2a33'), (-0.6, 0.35, s_ * 3.1), (P2, 0, 0), SG, ink=0.004)
# grandstand behind the apron: stepped tiers with a painted crowd, roof on columns, flags
GS = grp('grandstand', (0, 0, 7.0), parent=TR)
for k in range(6): obj('tier', g_box(80, 0.6, 1.3), mat_toon('#d8cfc0', 0.9), (0, 0.3 + k * 0.6, 0.65 + k * 1.3), parent=GS, ink=0.004)
obj('crowdp', g_plane(80, 3.8), mat_tex('crowd', rep=(8, 1)), (0, 2.6, 4.0), (-0.42, math.pi, 0), GS, ink=0)
obj('groof', g_box(82, 0.25, 9), mat_toon('#1c2a55', 0.5), (0, 6.6, 3.8), (-0.08, 0, 0), GS, ink=0.008)
obj('gvalance', g_box(82, 0.5, 0.1), mat_toon('#f4efe2'), (0, 6.25, -0.6), parent=GS, ink=0.004)
for k in range(41): obj('gstripe', g_box(1.0, 0.5, 0.11), mat_toon('#c62f2f'), (-40 + k * 2.0, 6.25, -0.6), parent=GS, ink=0, share='gstripe')
for k in range(9): obj('gcol', g_cyl(0.18, 0.2, 6.5, 12), mat_toon('#f4efe2'), (-36 + k * 9, 3.25, -0.2), parent=GS, ink=0.004, share='gcol')
GFLAGS = []
for k in range(9):
    obj('fpole2', g_cyl(0.04, 0.04, 2.2, 6), mat_toon('#d9a83a', 0.3, 0.6), (-36 + k * 9, 7.8, 0.2), parent=GS, ink=0.002, share='fpole2')
    GFLAGS.append(obj('gflag', g_plane(1.1, 0.7), mat_toon(['#c62f2f', '#f2c230', '#1f6a3a', '#1f4fa8'][k % 4], 0.9), (-35.4 + k * 9, 8.5, 0.2), parent=GS, ink=0.003))
# apron details: benches, bins, betting windows booth, TV camera tower, program litter, flower boxes, winner's circle
for k, x_ in enumerate((-12, -2.5, 9.5, 19)):
    bn = grp('bench', (x_, 0, 4.6), parent=TR)
    obj('seat', g_box(1.8, 0.06, 0.45), mat_tex('wood'), (0, 0.46, 0), parent=bn, ink=0.004, share='bseat')
    obj('back', g_box(1.8, 0.4, 0.05), mat_tex('wood'), (0, 0.75, 0.22), parent=bn, ink=0.004, share='bback')
    for s_ in (-1, 1): obj('bl', g_box(0.06, 0.46, 0.4), mat_toon('#2b2a33'), (s_ * 0.8, 0.23, 0), parent=bn, ink=0.003, share='bleg')
for x_ in (-8.5, 6.8, 15.5):
    obj('bin', g_cyl(0.28, 0.25, 0.85, 14), mat_toon('#1f6a3a', 0.5), (x_, 0.425, 0.6), parent=TR, ink=0.006, smooth=True, share='bin')
for k in range(14):
    obj('prog', g_box(0.2, 0.01, 0.28), mat_toon(['#f4efe2', '#f2c230', '#f4efe2', '#c62f2f'][k % 4]), (-10 + RNG.random() * 22, 0.006, -1.2 + RNG.random() * 4.5), (0, RNG.random() * 3, 0), TR, ink=0.001)
BW = grp('windows', (13.5, 0, 5.4), parent=TR)
obj('bwb', g_box(5.0, 2.8, 1.4), mat_toon('#e8dcc4', 0.9), (0, 1.4, 0), parent=BW, ink=0.008)
obj('bwsign', g_plane(4.4, 0.6), mat_tex('sign_pick6', unlit=True), (0, 2.45, -0.71), (0, math.pi, 0), BW, ink=0)
for k in range(3): obj('bwin', g_plane(1.0, 0.9), mat_toon('#3a4a6a', 0.15, 0.7), (-1.5 + k * 1.5, 1.35, -0.71), (0, math.pi, 0), BW, ink=0.003, share='bwin')
CT = grp('camtower', (-30, 0, 0.6), parent=TR)
obj('ctl', beams([((-0.6, 0, -0.6), (-0.5, 4.5, -0.5)), ((0.6, 0, -0.6), (0.5, 4.5, -0.5)), ((-0.6, 0, 0.6), (-0.5, 4.5, 0.5)), ((0.6, 0, 0.6), (0.5, 4.5, 0.5))], 0.05), mat_toon('#8a8f98'), parent=CT, ink=0.003)
obj('ctp', g_box(1.4, 0.1, 1.4), mat_toon('#5a6070'), (0, 4.5, 0), parent=CT, ink=0.004)
obj('ctc', g_rbox(0.4, 0.4, 0.7, 0.04, 2), mat_toon('#2b2a33'), (0, 4.8, 0), (0, 0.6, 0), CT, ink=0.004)
for x_ in (-14, -5, 4, 21):
    fb = grp('fbox', (x_, 0, -1.25), parent=TR)
    obj('fbx', g_box(1.6, 0.35, 0.35), mat_tex('wood'), (0, 0.18, 0), parent=fb, ink=0.004, share='fbx')
    for j in range(5): obj('fbf', g_sphere(0.13, 8, 6), mat_toon(['#e8506a', '#f2c230', '#f4efe2'][j % 3]), (-0.6 + j * 0.3, 0.42, 0), parent=fb, ink=0.002, share='fbf%d' % (j % 3))
WC = grp('winners', (-6.0, 0, 3.0), parent=TR)
obj('wcring', g_torus(2.3, 0.05, 48, 6), mat_toon('#f6f3ec'), (0, 0.55, 0), (0, 0, 0), WC, ink=0.003)
for k in range(14): a_ = k / 14 * 2 * math.pi; obj('wcp', g_box(0.07, 0.55, 0.07), mat_toon('#f6f3ec'), (2.3 * math.cos(a_), 0.27, 2.3 * math.sin(a_)), parent=WC, ink=0.002, share='wcp')
obj('wcgrass', g_circle(2.3, 40), mat_tex('grass', rep=(2, 2)), (0, 0.01, 0), (-P2, 0, 0), WC, ink=0)
obj('arch', g_torus(1.6, 0.09, 40, 8, math.pi), mat_toon('#3f8a3a'), (0, 0.15, -2.2), (0, 0, 0), WC, ink=0.004)
for k in range(13): a_ = k / 12 * math.pi; obj('archf', g_sphere(0.14, 8, 6), mat_toon(['#e8506a', '#f2c230', '#f4efe2'][k % 3]), (1.6 * math.cos(a_), 0.15 + 1.6 * math.sin(a_), -2.12), parent=WC, ink=0.002, share='archf%d' % (k % 3))
# rose garland draped on Volponi in the dusk shots (a sagging string of blooms)
GARL = grp('garland', (-6.0, 0, 3.05), parent=TR)
for k, p in enumerate(sag((-0.45, 1.15, 0.0), (0.55, 1.15, 0.0), 0.25, 12)):
    obj('rose', g_sphere(0.075, 8, 6), mat_toon(['#d0203a', '#e8506a'][k % 2], 0.7), p, parent=GARL, ink=0.002, share='rose%d' % (k % 2))
# dusk string lights along the grandstand valance
DUSKB = bulbs(GS, [(-20 + k * 1.0, 6.0 - 0.15 * math.sin(k * 0.8), -0.75) for k in range(41)], ['#ffd27a', '#ffefc0', '#ff9a6a'], 0.06)
TRL = lamp(TR, -6.0, 4.0, 5.0, energy=0, col=(1.0, 0.75, 0.5), r=2.0)
FLASHL = lamp(TR, 0.0, 3.5, 1.5, energy=0, col=(1.0, 1.0, 1.0), r=0.5)
def anim_track(f):
    dusk = FXS.get('dusk', 0)
    SKYB.hide_render = bool(dusk); SKYD.hide_render = not dusk
    for b_ in DUSKB: b_.hide_render = not dusk
    TRL.data.energy = 900 if dusk else 0
    show(GARL, bool(FXS.get('garland', 0)))
    swap_tex(TOTE, TOTEM, FXS.get('tote', 'cup')); TLIGHT.data.energy = 300 if dusk else 0
    c_ = FXS.get('checks', 0)
    for k, o in enumerate(RPCHK): o.hide_render = k >= c_
    g_ = FXS.get('gchecks', 0)
    for k, o in enumerate(GCHK): o.hide_render = k >= g_
    u = M_smooth(FXS.get('gate', 0))
    for k, d_ in enumerate(GDOOR): d_.rotation_euler = (0, -1.9 * u * (1 if k % 2 else 0.95), 0)
    FLASHL.data.energy = 5000 if FXS.get('flash', 0) else 0
    for k, fl in enumerate(GFLAGS): fl.rotation_euler = (0, 0.25 * math.sin(f * 0.15 + k), 0)
ANIM['track'] = anim_track; ANIM['track_dusk'] = anim_track

# ================================================================== OFF-TRACK BETTING OFFICE ==================================================================
SET_X['otb'] = 120; OT = grp('set_otb', (120, 0, 0)); SETS['otb'] = OT
SET_LOOK['otb'] = ('#d8c8a0', 0.55, 0.6, (1.0, 0.95, 0.85))
OTR = grp('otbroom', (0, 0, -1.75), parent=OT)
room(OTR, 9.0, 8.5, 3.4, mat_tex('wallpaper', rep=(4, 2)), mat_tex('carpet', rep=(4, 4)), '#e8e0d0', '#5a3420')
# counter with a glass partition, betting windows
obj('cbase', g_box(7.0, 1.05, 0.7), mat_tex('wood', rep=(4, 1)), (0, 0.525, -3.55), parent=OT, ink=0.01)
obj('ctop', g_box(7.1, 0.06, 0.8), mat_toon('#e8dcc4'), (0, 1.08, -3.55), parent=OT, ink=0.004)
obj('ckick', g_box(7.0, 0.12, 0.05), mat_toon('#2b1f1c'), (0, 0.06, -3.18), parent=OT, ink=0)
GLM = mat_fade('#cfe8f4'); set_alpha(GLM, 0.18)
for k in range(5): obj('mullion', g_box(0.06, 1.05, 0.06), mat_toon('#c9ccd2', 0.3, 0.6), (-3.5 + k * 1.75, 1.75, -3.7), parent=OT, ink=0.002, share='mull')
for k in range(4): obj('hole', g_box(0.5, 0.12, 0.04), mat_toon('#2b2a33'), (-2.6 + k * 1.75, 1.16, -3.7), parent=OT, ink=0, share='hole')
# PICK 6 sign hung above the counter
obj('p6', g_plane(2.4, 0.8), mat_tex('sign_pick6', unlit=True), (0, 2.85, -3.1), parent=OT, ink=0)
obj('p6b', g_box(2.5, 0.9, 0.06), mat_toon('#2b1f1c'), (0, 2.85, -3.14), parent=OT, ink=0.004)
for s_ in (-1, 1): obj('p6w', g_cyl(0.006, 0.006, 0.6, 4), mat_toon('#2b2a33'), (s_ * 1.0, 3.25, -3.12), parent=OT, ink=0)
obj('otbsign', g_plane(4.2, 0.78), mat_tex('sign_otb', unlit=True), (0, 3.05, -5.93), parent=OT, ink=0.003)
# TV row on the back wall (live race / race 4 finished)
TVM = {'race': mat_tex('tv_race', unlit=True), 'done': mat_tex('tv_r4done', unlit=True)}
TVS = []
for k, x_ in enumerate((-3.0, 0.0, 3.0)):
    obj('tvb', g_rbox(1.3, 0.98, 0.3, 0.05, 2), mat_toon('#2b2a33'), (x_, 2.2, -5.82), parent=OT, ink=0.006, share='tvb')
    TVS.append(obj('tvs', g_plane(1.16, 0.86), TVM['race'], (x_, 2.2, -5.66), parent=OT, ink=0, shadow=False))
# the hold tray on the counter (stack grows), its label, the yellow AFTER RACE 4 sign behind the clerk
TRAY = grp('tray', (-1.7, 1.11, -3.45), parent=OT)
obj('trb', g_box(0.5, 0.03, 0.36), mat_toon('#5a6070'), (0, 0, 0), parent=TRAY, ink=0.003)
for s_ in (-1, 1): obj('trs', g_box(0.5, 0.1, 0.02), mat_toon('#5a6070'), (0, 0.05, s_ * 0.18), parent=TRAY, ink=0.002, share='trs')
obj('trl', g_plane(0.48, 0.15), mat_tex('sign_tray', unlit=True), (0, 0.05, 0.192), parent=TRAY, ink=0)
TSLIPS = [obj('tslip', g_box(0.3, 0.012, 0.22), mat_toon(['#f8f3e4', '#f2dccc'][k % 2]), (0.02 * math.sin(k * 2.1), 0.022 + k * 0.014, 0.02 * math.cos(k * 1.7)), (0, 0.3 * math.sin(k * 1.3), 0), TRAY, ink=0.001) for k in range(9)]
HOLD = obj('hold', g_plane(2.2, 0.6), mat_tex('sign_hold', unlit=True), (-2.4, 1.75, -5.92), parent=OT, ink=0.003)
HOLDL = lamp(OT, -2.4, 1.8, -5.2, energy=0, col=(1.0, 0.9, 0.4), r=0.4)
# the clerk's terminal (shows WINNERS: 1 in shot 27), phone, slip stacks, pencils
TERMG = grp('term', (0.8, 1.11, -3.5), parent=OT)
obj('tmb', g_rbox(0.5, 0.42, 0.42, 0.04, 2), mat_toon('#d8d2c4'), (0, 0.24, -0.08), parent=TERMG, ink=0.006)
TERMS = obj('tms', g_plane(0.4, 0.3), mat_tex('screen_code', unlit=True), (0, 0.26, 0.135), parent=TERMG, ink=0, shadow=False)
TERMW = mat_tex('term_win', unlit=True); TERMC = TERMS.active_material
obj('phone', g_rbox(0.24, 0.08, 0.18, 0.03, 2), mat_toon('#2b2a33'), (2.2, 1.15, -3.45), parent=OT, ink=0.004)
obj('handset', g_rbox(0.26, 0.06, 0.07, 0.03, 2), mat_toon('#2b2a33'), (2.2, 1.22, -3.45), parent=OT, ink=0.003)
for k in range(6): obj('pslip', g_box(0.22, 0.012, 0.3), mat_toon('#f8f3e4'), (-0.4 + (k % 3) * 0.35, 1.12 + (k // 3) * 0.012, -3.25), (0, 0.2 * k, 0), OT, ink=0.001, share='pslip')
obj('pcup', g_cyl(0.05, 0.045, 0.12, 10), mat_toon('#c62f2f'), (1.6, 1.17, -3.3), parent=OT, ink=0.002)
for k in range(4): obj('pencil', g_cyl(0.007, 0.007, 0.18, 5), mat_toon('#f2c230'), (1.6 + (k - 1.5) * 0.015, 1.27, -3.3), (0.2 * (k - 1.5), 0, 0.1), OT, ink=0, share='pencil')
# odds board (left wall), wall clock, ceiling fan, stools, water cooler, plant, bin of torn tickets, racing forms
obj('odds', g_plane(3.2, 1.6), mat_tex('odds_wall', unlit=True), (-4.47, 2.0, -1.0), (0, P2, 0), OT, ink=0.003)
CLK = grp('clock', (1.5, 1.6, -5.92), parent=OT)
obj('cface', g_cyl(0.28, 0.28, 0.05, 28), mat_toon('#f6f3ec'), (0, 0, 0), (P2, 0, 0), CLK, ink=0.006)
for k in range(12): obj('ctick', g_box(0.02, 0.05, 0.01), mat_toon('#2b1f1c'), (0.22 * math.sin(k * 0.5236), 0.22 * math.cos(k * 0.5236), 0.03), (0, 0, -k * 0.5236), CLK, ink=0, share='ctick')
CLKH = [grp('hand', (0, 0, 0.035), parent=CLK) for _ in range(2)]
obj('hh', g_box(0.025, 0.14, 0.01), mat_toon('#2b1f1c'), (0, 0.07, 0), parent=CLKH[0], ink=0)
obj('mh', g_box(0.018, 0.21, 0.01), mat_toon('#c62f2f'), (0, 0.1, 0), parent=CLKH[1], ink=0)
FAN = grp('fan', (0, 3.25, -1.0), parent=OT)
obj('fhub', g_cyl(0.1, 0.1, 0.12, 10), mat_toon('#5a3420'), (0, 0, 0), parent=FAN, ink=0.003)
for k in range(4): obj('blade', g_box(0.9, 0.02, 0.16), mat_toon('#8a5a34'), (0.5 * math.cos(k * P2), -0.04, 0.5 * math.sin(k * P2)), (0, -k * P2, 0), FAN, ink=0.002, share='blade')
for k, x_ in enumerate((-2.8, -1.1, 1.1, 2.8)):
    st = grp('stool', (x_, 0, -2.5), parent=OT)
    obj('ss', g_cyl(0.2, 0.2, 0.06, 16), mat_toon('#c62f2f'), (0, 0.72, 0), parent=st, ink=0.003, share='ss')
    obj('sp', g_cyl(0.035, 0.035, 0.7, 8), mat_toon('#c9ccd2', 0.3, 0.6), (0, 0.36, 0), parent=st, ink=0.002, share='sp')
    obj('sb', g_cyl(0.18, 0.2, 0.04, 14), mat_toon('#2b2a33'), (0, 0.02, 0), parent=st, ink=0.002, share='sb')
WC_ = grp('cooler', (3.9, 0, -5.4), parent=OT)
obj('wcb', g_box(0.4, 1.0, 0.4), mat_toon('#f4efe2'), (0, 0.5, 0), parent=WC_, ink=0.004)
obj('wcj', g_cyl(0.16, 0.16, 0.45, 14), mat_toon('#8fd0f5', 0.15, 0.7), (0, 1.25, 0), parent=WC_, ink=0.003, smooth=True)
PL = grp('plant', (-4.0, 0, 1.6), parent=OT)
obj('pot', g_cyl(0.25, 0.2, 0.45, 14), mat_toon('#b5523e'), (0, 0.225, 0), parent=PL, ink=0.004)
for k in range(7): obj('leaf', g_sphere(0.22, 8, 6), mat_toon('#3a8a4a'), (0.18 * math.cos(k), 0.6 + 0.12 * (k % 3), 0.18 * math.sin(k)), parent=PL, ink=0.002, share='leaf')
obj('tbin', g_cyl(0.22, 0.2, 0.55, 14), mat_toon('#5a6070'), (-3.7, 0.275, -2.6), parent=OT, ink=0.004)
for k in range(5): obj('torn', g_box(0.1, 0.01, 0.08), mat_toon('#f8f3e4'), (-3.7 + RNG.random() * 0.2 - 0.1, 0.56, -2.6 + RNG.random() * 0.2 - 0.1), (RNG.random(), RNG.random() * 3, 0), OT, ink=0.001)
for k in range(6): obj('floorslip', g_box(0.16, 0.006, 0.22), mat_toon('#f8f3e4'), (-3 + RNG.random() * 6, 0.004, -2.2 + RNG.random() * 3), (0, RNG.random() * 3, 0), OT, ink=0.001, share='fslip')
# customer-side easel with the big slip (the official's evidence, shots 32-33) + highlight rings
EAS = grp('easel', (122.8 - 120, 0, 0.5), (0, -0.15, 0), OT)
obj('elegs', beams([((-0.45, 0, 0.12), (0, 2.25, 0)), ((0.45, 0, 0.12), (0, 2.25, 0)), ((0, 0, -0.45), (0, 2.1, 0))], 0.025), mat_toon('#5a3420'), parent=EAS, ink=0.003)
obj('eslip', g_plane(0.9, 1.27), mat_tex('slip6', unlit=True), (0, 1.45, 0.06), parent=EAS, ink=0.003)
RING4 = obj('ring4', g_torus(1.0, 0.025, 36, 6), mat_emit('#2fd84a', 2.0), (0.0, 1.6, 0.09), (P2, 0, 0), EAS, ink=0, shadow=False); RING4.scale = (0.46, 1, 0.33)
RING2 = obj('ring2', g_torus(1.0, 0.025, 36, 6), mat_emit('#ff4a3a', 2.0), (0.0, 1.1, 0.09), (P2, 0, 0), EAS, ink=0, shadow=False); RING2.scale = (0.46, 1, 0.2)
lamp(OT, 0, 3.0, 0.5, energy=350, col=(1.0, 0.92, 0.8), r=1.5)
lamp(OT, 0, 2.6, -4.6, energy=120, col=(1.0, 0.9, 0.75), r=1.0)
def anim_otb(f):
    for s_ in TVS: s_.active_material = TVM.get(FXS.get('tv', 'race'), TVM['race'])
    h_ = FXS.get('hold', 0); HOLDL.data.energy = 160 if h_ else 0
    n_ = FXS.get('tray', 3)
    for k, o in enumerate(TSLIPS): o.hide_render = k >= n_
    TERMS.active_material = TERMW if FXS.get('term', 0) else TERMC
    show(EAS, bool(FXS.get('easel', 0)))
    r_ = FXS.get('rows', 0); RING4.hide_render = not (EAS and FXS.get('easel', 0) and r_ >= 1); RING2.hide_render = not (FXS.get('easel', 0) and r_ >= 2)
    FAN.rotation_euler = (0, f * 0.3, 0)
    CLKH[0].rotation_euler = (0, 0, -f * 0.003); CLKH[1].rotation_euler = (0, 0, -f * 0.04)
ANIM['otb'] = anim_otb

# ================================================================== CHRIS'S COMPUTER ROOM (bet processing center, evening) ==================================================================
SET_X['lab'] = 240; LB = grp('set_lab', (240, 0, 0)); SETS['lab'] = LB
SET_LOOK['lab'] = ('#2a3c78', 0.45, 0.25, (0.7, 0.8, 1.0))
LBR = grp('labroom', (0, 0, -1.0), parent=LB)
room(LBR, 10.0, 8.0, 3.2, mat_toon('#c9d2dc', 0.9), mat_tex('carpet', rep=(5, 4)), '#e8eef2', '#3a4a5a')
for k in range(9): obj('ctile', g_box(10, 0.02, 0.03), mat_toon('#aab4be'), (0, 3.18, -4.8 + k * 1.0), parent=LB, ink=0, share='ctile')
obj('signt', g_plane(2.6, 0.56), mat_tex('sign_tote', unlit=True), (0, 2.45, -4.93), parent=LB, ink=0.003)
obj('poster', g_plane(0.8, 1.12), mat_tex('poster_lab', unlit=True), (3.2, 1.7, -4.93), parent=LB, ink=0.003)
# desk, CRT, keyboard, mouse, mug, floppies, phone, desk lamp, chair
obj('dtop', g_box(2.0, 0.06, 0.9), mat_toon('#c9b48a'), (0, 0.76, -3.4), parent=LB, ink=0.008)
for s_ in (-1, 1): obj('dside', g_box(0.06, 0.74, 0.86), mat_toon('#8a7a5a'), (s_ * 0.96, 0.37, -3.4), parent=LB, ink=0.004, share='dside')
CRT = grp('crt', (0, 0.79, -3.55), parent=LB)
obj('crtb', g_rbox(0.56, 0.48, 0.5, 0.05, 2), mat_toon('#e0d8c4'), (0, 0.27, -0.05), parent=CRT, ink=0.008)
obj('crtbz', g_box(0.48, 0.38, 0.02), mat_toon('#3a3a42'), (0, 0.27, 0.205), parent=CRT, ink=0.002)
SCRM = {k: mat_tex('screen_' + k, unlit=True) for k in ('code', 'hole', 'x', 'ok')}
SCR = obj('scr', g_plane(0.42, 0.315), SCRM['code'], (0, 0.27, 0.217), parent=CRT, ink=0, shadow=False)
obj('crtstand', g_cyl(0.12, 0.14, 0.04, 14), mat_toon('#e0d8c4'), (0, 0.02, -0.05), parent=CRT, ink=0.003)
SCRL = lamp(CRT, 0, 0.3, 0.6, energy=40, col=(0.5, 1.0, 0.7), r=0.3)
obj('kbd', g_rbox(0.48, 0.035, 0.17, 0.01, 2), mat_toon('#e0d8c4'), (0, 0.81, -3.12), parent=LB, ink=0.003)
for r_ in range(4): obj('keys', g_box(0.44, 0.012, 0.025), mat_toon('#b8b0a0'), (0, 0.832, -3.18 + r_ * 0.035), parent=LB, ink=0, share='keys')
obj('mouse', g_rbox(0.06, 0.03, 0.1, 0.015, 2), mat_toon('#e0d8c4'), (0.38, 0.81, -3.1), parent=LB, ink=0.002)
obj('mug', g_cyl(0.045, 0.04, 0.1, 12), mat_toon('#1f4fa8'), (-0.6, 0.84, -3.2), parent=LB, ink=0.003)
for k in range(3): obj('floppy', g_box(0.09, 0.006, 0.09), mat_toon(['#2b2a33', '#c62f2f', '#1f4fa8'][k]), (-0.75 + k * 0.04, 0.795 + k * 0.006, -3.55), (0, 0.3 * k, 0), LB, ink=0.001)
obj('lphone', g_rbox(0.2, 0.07, 0.16, 0.03, 2), mat_toon('#d9d2c2'), (0.7, 0.82, -3.45), parent=LB, ink=0.003)
DLG = grp('dlamp', (-0.8, 0.79, -3.7), parent=LB)
obj('dlb', g_cyl(0.09, 0.1, 0.03, 12), mat_toon('#2b2a33'), (0, 0.015, 0), parent=DLG, ink=0.002)
obj('dla', g_cyl(0.012, 0.012, 0.45, 6), mat_toon('#2b2a33'), (0.05, 0.22, 0.05), (0.3, 0, -0.2), DLG, ink=0.001)
obj('dlh', g_cone(0.09, 0.14, 12, True), mat_toon('#c62f2f'), (0.15, 0.44, 0.18), (2.4, 0, 0), DLG, ink=0.002)
lamp(DLG, 0.15, 0.36, 0.25, energy=60, col=(1.0, 0.85, 0.6), r=0.2)
CH = grp('chair', (0, 0, -2.45), parent=LB)
obj('cseat', g_rbox(0.5, 0.08, 0.48, 0.03, 2), mat_toon('#2b2a33'), (0, 0.46, 0), parent=CH, ink=0.004)
obj('cback', g_rbox(0.46, 0.42, 0.06, 0.03, 2), mat_toon('#2b2a33'), (0, 0.72, -0.24), parent=CH, ink=0.004)
obj('cpost', g_cyl(0.03, 0.03, 0.4, 8), mat_toon('#8a8f98'), (0, 0.22, 0), parent=CH, ink=0.002)
for k in range(5): obj('cleg', g_box(0.3, 0.03, 0.04), mat_toon('#8a8f98'), (0.14 * math.cos(k * 1.2566), 0.04, 0.14 * math.sin(k * 1.2566)), (0, -k * 1.2566, 0), CH, ink=0.001, share='cleg')
# server racks along the left wall, with blinking LEDs; cable runs; a second desk with printer; bin of printouts
LEDS = []
for k in range(3):
    rk = grp('rack', (-4.2, 0, -3.8 + k * 1.15), (0, P2, 0), LB)
    obj('rkb', g_box(0.9, 2.1, 0.8), mat_toon('#2a2e38', 0.4), (0, 1.05, 0), parent=rk, ink=0.008, share='rkb')
    obj('rkf', g_plane(0.8, 2.0), mat_tex('servers'), (0, 1.05, 0.405), parent=rk, ink=0, share='rkf')
    for j in range(10):
        for i in range(2):
            m = mat_emit(['#3aff7a', '#ffb43a', '#ff4a3a', '#3aa0ff'][(j + i + k) % 4], 3.0)
            LEDS.append((obj('led', g_box(0.025, 0.025, 0.01), m, (0.28 + i * 0.06, 0.27 + j * 0.2, 0.41), parent=rk, ink=0, shadow=False), RNG.random() * 6, 0.2 + RNG.random() * 0.5))
obj('cable', g_tube([(-3.8, 0.02, -3.0), (-2.6, 0.02, -2.6), (-1.2, 0.02, -3.3), (-0.2, 0.02, -3.6)], 0.03, 5), mat_toon('#1c1a1e'), parent=LB, ink=0)
obj('cable2', g_tube([(-3.8, 0.03, -2.0), (-2.2, 0.03, -1.8), (-0.6, 0.03, -3.3)], 0.022, 5), mat_toon('#2f4fa8'), parent=LB, ink=0)
desk(LB, 2.9, -3.9, '#c9b48a', 1.6, 0.7, 0.76)
obj('printer', g_rbox(0.6, 0.25, 0.45, 0.04, 2), mat_toon('#e0d8c4'), (2.9, 0.92, -3.95), parent=LB, ink=0.006)
for k in range(5): obj('printout', g_box(0.38, 0.006, 0.5), mat_toon('#f6f3ec'), (2.9 + 0.01 * k, 1.05 + k * 0.004, -3.75 + 0.05 * k), (0.1 * k, 0, 0), LB, ink=0.001, share='printout')
obj('wbin', g_cyl(0.18, 0.16, 0.4, 12), mat_toon('#5a6070'), (1.3, 0.2, -3.7), parent=LB, ink=0.003)
for k in range(4): obj('wball', g_sphere(0.07, 8, 6), mat_toon('#f6f3ec'), (1.3 + 0.06 * math.cos(k * 1.6), 0.42, -3.7 + 0.06 * math.sin(k * 1.6)), parent=LB, ink=0.002, share='wball')
# window with night city on the right wall
obj('lwin', g_plane(1.6, 1.2), mat_emit('#1c2a55', 1.0), (4.97, 1.8, -2.0), (0, -P2, 0), LB, ink=0.004)
for k in range(8): obj('lwl', g_box(0.04, 0.04 + (k % 3) * 0.05, 0.08), mat_emit('#ffd98a', 2.0), (4.95, 1.4 + (k % 4) * 0.2, -2.6 + k * 0.17), parent=LB, ink=0, share='lwl')
for k in range(10): obj('lblind', g_box(0.03, 0.035, 1.6), mat_toon('#f4f1e8'), (4.92, 2.35 - k * 0.11, -2.0), parent=LB, ink=0.001, share='lblind')
lamp(LB, 0, 2.9, -1.5, energy=260, col=(0.9, 0.95, 1.0), r=1.5)
def anim_lab(f):
    SCR.active_material = SCRM.get(FXS.get('screen', 'code'), SCRM['code'])
    SCRL.data.energy = 40 + 8 * math.sin(f * 0.9)
    for o, ph, sp in LEDS: o.hide_render = math.sin(f * sp + ph) < -0.3
    bl = FXS.get('bills', -1)   # money raining over the desk (shot 2)
    for k, b in enumerate(BILLS):
        o = b['o']
        if bl < 0: o.hide_render = True; continue
        o.hide_render = False; u = clamp(bl * 1.3 - b['r'][0] * 0.3)
        o.location = (-0.9 + b['r'][1] * 1.8, 2.8 - u * 2.6 + 0.1 * math.sin(f * 0.3 + k), -3.2 + b['r'][2] * 1.4)
        o.rotation_euler = (f * 0.25 + k, f * 0.18, f * 0.2 + k); o.scale = (2.6, 2.6, 2.6)
ANIM['lab'] = anim_lab

# ================================================================== THE FRIENDS' DEN (frat-house living room) ==================================================================
SET_X['den'] = 360; DN = grp('set_den', (360, 0, 0)); SETS['den'] = DN
SET_LOOK['den'] = ('#f0d8b0', 0.55, 0.5, (1.0, 0.9, 0.75))
DNR = grp('denroom', (0, 0, -1.0), parent=DN)
room(DNR, 9.0, 8.0, 3.0, mat_toon('#6a8aa0', 0.9), mat_tex('floorboards', rep=(4, 4)), '#e8e0d0', '#f4efe2')
obj('rug', g_plane(3.4, 2.4), mat_tex('rug'), (0, 0.006, -2.1), (-P2, 0, 0), DN, ink=0)
# couch
CO2 = grp('couch', (0, 0, -3.75), parent=DN)
CM_ = mat_toon('#8a4a2a', 0.8)
obj('cbase', g_rbox(2.8, 0.42, 0.95, 0.08, 2), CM_, (0, 0.21, 0), parent=CO2, ink=0.008)
obj('cback', g_rbox(2.8, 0.55, 0.28, 0.08, 2), CM_, (0, 0.68, -0.36), parent=CO2, ink=0.008)
for s_ in (-1, 1): obj('carm', g_rbox(0.28, 0.62, 0.95, 0.08, 2), CM_, (s_ * 1.4, 0.31, 0), parent=CO2, ink=0.006, share='carm')
for k in range(2): obj('cush', g_rbox(1.25, 0.14, 0.75, 0.06, 2), mat_toon('#a05a34', 0.8), (-0.64 + k * 1.28, 0.49, 0.05), parent=CO2, ink=0.004, share='cush')
obj('pillow', g_rbox(0.4, 0.36, 0.14, 0.06, 2), mat_toon('#f2c230'), (1.05, 0.72, -0.12), (0.2, 0, 0.3), CO2, ink=0.003)
# coffee table, slip, pizza box, cans, remote
obj('ctab', g_box(1.4, 0.06, 0.75), mat_tex('wood'), (0, 0.4, -2.0), parent=DN, ink=0.006)
for sx in (-1, 1):
    for sz in (-1, 1): obj('ctl', g_box(0.06, 0.38, 0.06), mat_toon('#4a3020'), (sx * 0.62, 0.19, -2.0 + sz * 0.3), parent=DN, ink=0.002, share='ctl')
SLIPM = {k: mat_tex(t, unlit=True) for k, t in ((0, 'slip0'), (1, 'slip1'), (2, 'slip2'), (3, 'slip3'), (4, 'slip4'), (5, 'slip5'), (6, 'slip6'), (7, 'slipwin'))}
SLIP = obj('slip', g_plane(0.42, 0.59), SLIPM[0], (0.0, 0.434, -2.0), (-P2, 0, 0), DN, ink=0.002, shadow=False)
PEN = grp('pen', (0.28, 0.44, -1.85), parent=DN)
obj('penb', g_cyl(0.011, 0.011, 0.16, 8), mat_toon('#1f4fa8'), (0, 0.08, 0), parent=PEN, ink=0.0015)
obj('pent', g_cone(0.011, 0.025, 8, True), mat_toon('#2b2a33'), (0, -0.012, 0), (math.pi, 0, 0), PEN, ink=0.001)
PZ = grp('pizza', (-0.45, 0.43, -2.1), (0, 0.4, 0), DN)
obj('pzb', g_box(0.4, 0.04, 0.4), mat_toon('#c9a46a'), (0, 0.02, 0), parent=PZ, ink=0.003)
obj('pzt', g_plane(0.38, 0.38), mat_tex('pizza', unlit=True), (0, 0.042, 0), (-P2, 0, 0), PZ, ink=0)
for k in range(3): obj('can', g_cyl(0.033, 0.033, 0.12, 12), mat_toon(['#c62f2f', '#1f4fa8', '#3aa05a'][k]), (0.45 + 0.08 * k, 0.49, -2.2 + 0.07 * (k % 2)), parent=DN, ink=0.002)
obj('remote', g_box(0.05, 0.02, 0.16), mat_toon('#2b2a33'), (0.35, 0.44, -2.25), (0, 0.5, 0), DN, ink=0.001)
# walls: horse poster, DRAGONS pennant, framed photo, shelf; TV on a stand; floor lamp; mini fridge; guitar
obj('dposter', g_plane(0.84, 1.2), mat_tex('poster_den', unlit=True), (-2.2, 1.8, -4.95), parent=DN, ink=0.003)
obj('pennant', g_plane(1.3, 0.5), mat_tex('pennant', alpha=True, unlit=True), (1.6, 2.15, -4.95), parent=DN, ink=0)
obj('pframe', g_box(0.5, 0.4, 0.03), mat_toon('#d9a83a'), (0.2, 2.15, -4.97), parent=DN, ink=0.002)
obj('pphoto', g_plane(0.42, 0.32), mat_toon('#7ac8ff'), (0.2, 2.15, -4.95), parent=DN, ink=0)
obj('dshelf', g_box(1.4, 0.04, 0.25), mat_toon('#5a3420'), (2.9, 1.5, -4.87), parent=DN, ink=0.003)
for k in range(4): obj('trophy', g_cyl(0.05, 0.07, 0.25, 10), mat_toon('#e0a01a', 0.3, 0.7), (2.4 + k * 0.32, 1.645, -4.87), parent=DN, ink=0.002, share='trophy')
TVG2 = grp('dtv', (3.4, 0, -2.6), (0, -1.2, 0), DN)
obj('tvst', g_box(1.2, 0.5, 0.45), mat_toon('#2b2a33'), (0, 0.25, 0), parent=TVG2, ink=0.004)
obj('tvb2', g_rbox(0.9, 0.7, 0.55, 0.06, 2), mat_toon('#3a3a42'), (0, 0.86, 0), parent=TVG2, ink=0.006)
obj('tvs2', g_plane(0.72, 0.52), mat_tex('tv_race', unlit=True), (0, 0.86, 0.28), parent=TVG2, ink=0, shadow=False)
FL = grp('flamp', (-3.4, 0, -3.8), parent=DN)
obj('flp', g_cyl(0.02, 0.02, 1.6, 6), mat_toon('#2b2a33'), (0, 0.8, 0), parent=FL, ink=0.002)
obj('fls', g_cyl(0.18, 0.25, 0.3, 14, False), mat_toon('#f4e6c4'), (0, 1.7, 0), parent=FL, ink=0.003)
lamp(FL, 0, 1.6, 0, energy=120, col=(1.0, 0.85, 0.6), r=0.3)
obj('fridge', g_rbox(0.55, 0.85, 0.55, 0.04, 2), mat_toon('#d8d2c4'), (-3.6, 0.425, -1.4), parent=DN, ink=0.005)
obj('stick', g_plane(0.2, 0.2), mat_toon('#f2c230'), (-3.6, 0.6, -1.12), parent=DN, ink=0.001)
DSTR = bulbs(DN, [p for p in sag((-4.3, 2.8, -4.85), (4.3, 2.8, -4.85), 0.35, 30)], ['#ff5a5a', '#ffd84a', '#5ad8ff', '#7aff7a'], 0.045)
RINGL = lamp(DN, -0.6, 1.1, -3.0, energy=0, col=(0.6, 0.9, 1.0), r=0.3)
lamp(DN, 0, 2.7, -0.5, energy=260, col=(1.0, 0.92, 0.8), r=1.5)
def anim_den(f):
    SLIP.active_material = SLIPM.get(FXS.get('slip', 0), SLIPM[0])
    pr = FXS.get('pen', -1)
    if pr < 0: PEN.location = (0.28, 0.44, -1.85); PEN.rotation_euler = (0, 0, P2)
    else:
        w = FXS.get('pw', 0)
        PEN.location = (0.07 + w * 0.035 * math.sin(f * 1.9), 0.445 + 0.03 * (1 - w) + 0.006 * abs(math.sin(f * 2.3)), -2.19 + pr * 0.076 + w * 0.008 * math.sin(f * 3.1))
        PEN.rotation_euler = (0.45 + 0.08 * math.sin(f * 0.7), 0, -0.5 + 0.1 * w * math.sin(f * 1.3))
    for k, b_ in enumerate(DSTR): b_.hide_render = ((f // 8 + k) % 4) == 0
    RINGL.data.energy = 80 * (0.5 + 0.5 * math.sin(f * 1.4)) if FXS.get('ring', 0) else 0
    sp = FXS.get('sparks', 0)
    for k, a in enumerate(AMB):
        o = a['o']
        if not sp: o.hide_render = True; continue
        o.hide_render = False; ang = f * 0.08 + k * 0.45
        o.location = (0.3 * math.cos(ang), 0.5 + 0.05 * ((k * 7) % 5) + 0.03 * math.sin(f * 0.3 + k), -2.0 + 0.4 * math.sin(ang)); s_ = 0.015 + 0.012 * abs(math.sin(f * 0.4 + k)); o.scale = (s_, s_, s_)
    bl = FXS.get('bills', -1)
    for k, b in enumerate(BILLS):
        o = b['o']
        if bl < 0: o.hide_render = True; continue
        o.hide_render = False; u = clamp(bl * 1.3 - b['r'][0] * 0.3)
        o.location = (-1.2 + b['r'][1] * 2.4, 2.7 - u * 2.3 + 0.1 * math.sin(f * 0.3 + k), -3.2 + b['r'][2] * 1.8)
        o.rotation_euler = (f * 0.25 + k, f * 0.18, f * 0.2 + k); o.scale = (2.6, 2.6, 2.6)
ANIM['den'] = anim_den

# ================================================================== CLASSROOM (the exam gag) ==================================================================
SET_X['class'] = 480; CL = grp('set_class', (480, 0, 0)); SETS['class'] = CL
SET_LOOK['class'] = ('#f6e8c8', 0.6, 0.9, (1.0, 0.95, 0.85))
CLR = grp('clroom', (0, 0, -1.0), parent=CL)
room(CLR, 10.0, 8.0, 3.2, mat_toon('#f0d890', 0.9), mat_tex('floorboards', rep=(5, 4)), '#f4efe2', '#5a3420')
obj('cbframe', g_box(3.8, 2.0, 0.06), mat_toon('#8a5a34'), (0, 1.75, -4.96), parent=CL, ink=0.006)
CHALK = obj('chalk', g_plane(3.6, 1.8), mat_tex('chalk'), (0, 1.75, -4.92), parent=CL, ink=0)
obj('ledge', g_box(3.8, 0.05, 0.12), mat_toon('#8a5a34'), (0, 0.82, -4.88), parent=CL, ink=0.003)
for k in range(4): obj('chalkp', g_cyl(0.012, 0.012, 0.08, 6), mat_toon('#f4f1e8'), (-1.2 + k * 0.15, 0.86, -4.86), (0, 0, P2), CL, ink=0, share='chalkp')
obj('nocheat', g_plane(1.8, 0.44), mat_tex('sign_exam', unlit=True), (4.97, 2.3, -2.5), (0, -P2, 0), CL, ink=0.003)
# teacher's desk with apple, books and globe
desk(CL, -1.8, -3.3, '#8a5a34', 1.5, 0.75, 0.76)
obj('apple', g_sphere(0.06, 10, 8), mat_toon('#d0302a'), (-1.4, 0.84, -3.3), parent=CL, ink=0.002, smooth=True)
obj('stem', g_cyl(0.006, 0.006, 0.04, 4), mat_toon('#4a3020'), (-1.4, 0.91, -3.3), parent=CL, ink=0)
books(CL, -2.15, 0.79, -3.4, 5, 0.4)
GLB = grp('globe', (-2.3, 0.79, -3.15), parent=CL)
obj('gst', g_cyl(0.06, 0.08, 0.04, 10), mat_toon('#2b2a33'), (0, 0.02, 0), parent=GLB, ink=0.002)
GLOBE = obj('gball', g_sphere(0.14, 14, 10), mat_toon('#3a8ad0'), (0, 0.2, 0), parent=GLB, ink=0.003, smooth=True)
obj('gland', g_sphere(0.143, 10, 8), mat_toon('#5aa64a'), (0.03, 0.22, 0.03), (0.4, 0.6, 0), GLB, ink=0)
# student desks in rows; Chris's desk holds the exam that fills in
DESKS = [(1.0, -1.2), (-1.0, -1.2), (-3.0, -1.2), (3.0, -1.2), (1.0, 0.6), (-1.0, 0.6), (3.0, 0.6)]
for k, (x_, z_) in enumerate(DESKS):
    sd = grp('sdesk', (x_, 0, z_), parent=CL)
    obj('sdt', g_box(0.9, 0.04, 0.6), mat_toon('#c9a46a'), (0, 0.72, 0), parent=sd, ink=0.004, share='sdt')
    obj('sdl', g_box(0.06, 0.7, 0.06), mat_toon('#5a6070'), (0, 0.36, 0), parent=sd, ink=0.002, share='sdl')
    obj('sdc', g_rbox(0.44, 0.05, 0.42, 0.02, 2), mat_toon(['#d0302a', '#1f4fa8', '#3aa05a', '#f2c230'][k % 4]), (0, 0.44, 0.5), parent=sd, ink=0.003, share='sdc%d' % (k % 4))
    obj('sdcb', g_rbox(0.44, 0.4, 0.04, 0.02, 2), mat_toon(['#d0302a', '#1f4fa8', '#3aa05a', '#f2c230'][k % 4]), (0, 0.68, 0.72), parent=sd, ink=0.003, share='sdcb%d' % (k % 4))
    if k: flat('paper', 0.26, 0.34, (0.0, 0.742, 0.0), 'exam', sd, ry=0.2 * (k % 3 - 1))
EXAMM = {0: mat_tex('exam', unlit=True), 1: mat_tex('exam_done', unlit=True)}
EXAM = obj('exam', g_plane(0.3, 0.39), EXAMM[0], (1.0, 0.743, -1.2), (-P2, 0, 0.1), CL, ink=0.002, shadow=False)
obj('pencil2', g_cyl(0.008, 0.008, 0.17, 6), mat_toon('#f2c230'), (1.22, 0.75, -1.1), (0, 0, P2), CL, ink=0.001)
# wall: clock, alphabet strip, windows with sunlight, bookshelf, flag
CLK2 = grp('clk2', (2.4, 2.55, -4.95), parent=CL)
obj('c2f', g_cyl(0.25, 0.25, 0.05, 28), mat_toon('#f6f3ec'), (0, 0, 0), (P2, 0, 0), CLK2, ink=0.006)
CLK2H = [grp('h2', (0, 0, 0.035), parent=CLK2) for _ in range(2)]
obj('h2h', g_box(0.022, 0.12, 0.01), mat_toon('#2b1f1c'), (0, 0.06, 0), parent=CLK2H[0], ink=0)
obj('h2m', g_box(0.016, 0.19, 0.01), mat_toon('#2b1f1c'), (0, 0.09, 0), parent=CLK2H[1], ink=0)
for k in range(13): obj('abc', g_plane(0.42, 0.3), mat_toon(['#d0302a', '#1f4fa8', '#3aa05a', '#f2c230', '#8a3a7a'][k % 5]), (-4.6 + k * 0.72, 2.95, -4.95), parent=CL, ink=0.002, share='abc%d' % (k % 5))
for k in range(2):
    obj('cwin', g_plane(1.3, 1.5), mat_emit('#d8f0ff', 1.6), (-4.97, 1.7, -3.0 + k * 2.2), (0, P2, 0), CL, ink=0.004, shadow=False)
    obj('cwinf', beams([((-4.95, 0.95, -3.65 + k * 2.2), (-4.95, 2.45, -3.65 + k * 2.2)), ((-4.95, 0.95, -2.35 + k * 2.2), (-4.95, 2.45, -2.35 + k * 2.2)), ((-4.95, 1.7, -3.65 + k * 2.2), (-4.95, 1.7, -2.35 + k * 2.2)), ((-4.95, 0.95, -3.0 + k * 2.2), (-4.95, 2.45, -3.0 + k * 2.2))], 0.03), mat_toon('#f6f3ec'), parent=CL, ink=0.002)
shelf(CL, 4.3, -4.5, -0.3, 3, 1.2)
obj('fpole3', g_cyl(0.02, 0.02, 2.2, 6), mat_toon('#d9a83a'), (-3.6, 1.1, -4.6), parent=CL, ink=0.002)
obj('flag3', g_plane(0.7, 0.45), mat_toon('#1f4fa8'), (-3.24, 1.95, -4.6), parent=CL, ink=0.002)
lamp(CL, -3.5, 2.0, -2.0, energy=300, col=(1.0, 0.95, 0.8), r=1.5)
lamp(CL, 0.5, 2.9, -0.5, energy=300, col=(1.0, 0.95, 0.88), r=1.5)
def anim_class(f):
    EXAM.active_material = EXAMM[1 if FXS.get('exam', 0) else 0]
    GLOBE.rotation_euler = (0, f * 0.05, 0)
    CLK2H[0].rotation_euler = (0, 0, -f * 0.003); CLK2H[1].rotation_euler = (0, 0, -f * 0.04)
ANIM['class'] = anim_class

# ================================================================== FEDERAL COURT ==================================================================
SET_X['court'] = 600; CO_ = grp('set_court', (600, 0, 0)); SETS['court'] = CO_
SET_LOOK['court'] = ('#e8dcc4', 0.55, 1.0, (1.0, 0.92, 0.8))
CW_, CD_, CH_ = 14.0, 14.0, 6.5
obj('floor', g_plane(CW_, CD_), mat_tex('marble', rep=(6, 5), rough=0.3), (0, 0, 0), (-P2, 0, 0), CO_, ink=0)
obj('wback', g_plane(CW_, CH_), mat_toon('#3a5a7a', 0.9), (0, CH_ / 2, -6.0), parent=CO_, ink=0)
obj('wfront', g_plane(CW_, CH_), mat_toon('#e8dcc4', 0.9), (0, CH_ / 2, 7.0), (0, math.pi, 0), CO_, ink=0)
for s_ in (-1, 1): obj('wside', g_plane(CD_, CH_), mat_toon('#e8dcc4', 0.9), (s_ * CW_ / 2, CH_ / 2, 0), (0, -s_ * P2, 0), CO_, ink=0)
obj('NOCEIL', g_plane(CW_, CD_), mat_toon('#f4ede0'), (0, CH_, 0), (P2, 0, 0), CO_, ink=0)
obj('wpanel', g_box(CW_, 1.2, 0.05), mat_tex('wood', rep=(6, 1)), (0, 0.6, -5.95), parent=CO_, ink=0.004)
SEAL = obj('seal', g_circle(0.9, 40), mat_tex('seal', alpha=True, unlit=True), (0, 4.6, -5.9), parent=CO_, ink=0.004)
for s_ in (-1, 1):
    for k in range(2): obj('col', g_cyl(0.3, 0.33, CH_, 20), mat_tex('marble', rep=(1, 3), rough=0.3), (s_ * 4.0, CH_ / 2, -5.4 + k * 4.0), parent=CO_, ink=0.008, smooth=True, share='ccol')
    obj('flagp', g_cyl(0.03, 0.03, 3.0, 8), mat_toon('#d9a83a', 0.3, 0.6), (s_ * 2.8, 1.5, -5.4), parent=CO_, ink=0.003)
    obj('flag', g_plane(0.9, 0.6), mat_toon(['#1f4fa8', '#c62f2f'][max(0, s_)], 0.9), (s_ * 2.8 + 0.46, 2.65, -5.4), parent=CO_, ink=0.003)
obj('plat', g_box(6.0, 1.0, 2.6), mat_tex('wood', rep=(3, 1)), (0, 0.5, -4.7), parent=CO_, ink=0.008)
obj('bench', g_box(4.4, 1.25, 0.6), mat_tex('wood', rep=(3, 1)), (0, 0.6 + 0.62, -3.65), parent=CO_, ink=0.01)
obj('btop', g_box(4.6, 0.08, 0.8), mat_toon('#4a2a18'), (0, 1.88, -3.7), parent=CO_, ink=0.004)
obj('bseal', g_circle(0.35, 30), mat_tex('seal', alpha=True, unlit=True), (0, 1.25, -3.34), parent=CO_, ink=0)
obj('jchair', g_rbox(0.9, 1.9, 0.3, 0.05, 2), mat_toon('#3a1a14'), (0, 1.95, -5.4), parent=CO_, ink=0.006)
obj('blk', g_cyl(0.12, 0.14, 0.06, 14), mat_toon('#4a2a18'), (0.75, 1.95, -3.75), parent=CO_, ink=0.003)
GAV = grp('gavel', (0.75, 2.0, -3.75), parent=CO_); GAVA = grp('gavarm', (0.35, 0.02, 0), parent=GAV)
obj('ghandle', g_cyl(0.02, 0.025, 0.42, 8), mat_toon('#5a3420'), (-0.2, 0, 0), (0, 0, P2), GAVA, ink=0.002)
obj('ghead', g_cyl(0.06, 0.06, 0.2, 14), mat_toon('#5a3420'), (-0.4, 0, 0), (P2, 0, 0), GAVA, ink=0.003)
obj('lampg', g_cyl(0.02, 0.02, 0.3, 6), mat_toon('#d9a83a'), (-1.2, 2.07, -3.75), parent=CO_, ink=0.002)
obj('lamps', g_cyl(0.06, 0.18, 0.14, 14, False), mat_toon('#2f7a4a', 0.3, 0.6), (-1.2, 2.25, -3.75), parent=CO_, ink=0.003)
# defence table with the slip (FORFEITED stamp lands on it), docket easel, gallery pews, rail, windows with light beams
obj('dtab', g_box(3.2, 0.06, 0.9), mat_tex('wood', rep=(2, 1)), (0, 0.76, -1.75), parent=CO_, ink=0.006)
obj('dtabf', g_box(3.2, 0.7, 0.05), mat_tex('wood', rep=(2, 1)), (0, 0.4, -2.18), parent=CO_, ink=0.004)
for s_ in (-1, 1): obj('dtl', g_box(0.06, 0.74, 0.8), mat_toon('#4a2a18'), (s_ * 1.55, 0.37, -1.75), parent=CO_, ink=0.003, share='dtl')
CSLIP = obj('cslip', g_plane(0.3, 0.42), mat_tex('slipwin', unlit=True), (0.0, 0.795, -1.7), (-P2, 0, 0.15), CO_, ink=0.002, shadow=False)
STAMP = obj('stamp', g_plane(0.42, 0.16), mat_tex('stamp_void', alpha=True, unlit=True), (0.0, 0.8, -1.68), (-P2, 0, -0.25), CO_, ink=0, shadow=False)
for k in range(3): obj('fold', g_box(0.3, 0.02, 0.22), mat_toon(['#f2c230', '#e8e2d2', '#1f4fa8'][k]), (-1.1 + k * 0.05, 0.8 + k * 0.02, -1.8), (0, 0.15 * k, 0), CO_, ink=0.002)
obj('water', g_cyl(0.05, 0.04, 0.2, 10), mat_toon('#cfe8f4', 0.1, 0.8), (1.1, 0.89, -1.8), parent=CO_, ink=0.002)
YB = grp('docket', (-3.0, 0, -2.6), (0, 0.45, 0), CO_)
obj('ylegs', beams([((-0.55, 0, 0.1), (0, 2.5, 0)), ((0.55, 0, 0.1), (0, 2.5, 0)), ((0, 0, -0.5), (0, 2.3, 0))], 0.025), mat_toon('#5a3420'), parent=YB, ink=0.003)
obj('dk', g_plane(1.2, 0.84), mat_tex('docket', unlit=True), (0, 1.8, 0.08), parent=YB, ink=0.003)
for r in range(3):
    for s_ in (-1, 1):
        pw = grp('pew', (s_ * 2.0, 0, 0.9 + r * 1.5), parent=CO_)
        obj('seat', g_box(3.0, 0.08, 0.45), mat_tex('wood', rep=(2, 1)), (0, 0.45, 0), parent=pw, ink=0.004, share='pseat')
        obj('back', g_box(3.0, 0.6, 0.06), mat_tex('wood', rep=(2, 1)), (0, 0.8, 0.22), parent=pw, ink=0.004, share='pback')
        for t_ in (-1, 1): obj('end', g_box(0.08, 0.95, 0.5), mat_toon('#4a2a18'), (t_ * 1.5, 0.47, 0), parent=pw, ink=0.003, share='pend')
obj('bar', g_box(9.0, 0.9, 0.08), mat_tex('wood', rep=(4, 1)), (0, 0.45, 0.1), parent=CO_, ink=0.006)
for k in range(10): obj('bpost', g_cyl(0.04, 0.04, 0.9, 8), mat_toon('#4a2a18'), (-4.4 + k * 0.98, 0.45, 0.15), parent=CO_, ink=0.002, share='bpost')
BEAMM = mat_fade('#fff2c8', emit=True); set_alpha(BEAMM, 0.03)
for k in range(3):
    obj('cwin', g_plane(1.1, 2.0), mat_emit('#fff4d8', 2.0), (-6.98, 4.4, -4 + k * 3.2), (0, P2, 0), CO_, ink=0, shadow=False)
    obj('beam', g_box(0.9, 8.0, 1.6), BEAMM, (-4.0, 2.4, -4 + k * 3.2 + 1.0), (0.0, 0, 0.95), CO_, ink=0, shadow=False)
lamp(CO_, 0, 5.0, 0.0, energy=650, col=(1.0, 0.92, 0.8), r=2.0)
lamp(CO_, 0, 3.0, -2.6, energy=150, col=(1.0, 0.9, 0.75), r=1.0)
def anim_court(f):
    st = FXS.get('stamp', -1); STAMP.hide_render = st < 0
    if st >= 0: s_ = 1.0 + 0.8 * (1 - M_smooth(st)); STAMP.scale = (s_, s_, s_)
    gv = FXS.get('gavel', 0); a = 0.0 if gv <= 0 else (1.3 * M_smooth(gv) if gv <= 1 else 1.3 * (1 - clamp((gv - 1) * 4)))
    GAVA.rotation_euler = (0, 0, a)
    sl = FXS.get('slam', -1)
    for k, r_ in enumerate(RINGS[:2]):
        o = r_['o']
        if sl < 0 or sl > 1: o.hide_render = True; continue
        o.hide_render = False; u = clamp(sl - k * 0.2); o.location = (0.35, 1.96, -3.75); s_ = 0.1 + 0.6 * u; o.scale = (s_, s_, s_); o.rotation_euler = (P2, 0, k)
        set_alpha(r_['m'], 0.8 * (1 - u))
ANIM['court'] = anim_court

# ---- atmospheric haze (non-scattering, set-coloured; interiors clear)
_W = bpy.context.scene.world; _wnt = _W.node_tree
_wout = [n_ for n_ in _wnt.nodes if n_.type == 'OUTPUT_WORLD'][0]
HAZE = _wnt.nodes.new('ShaderNodeVolumePrincipled'); _wnt.links.new(HAZE.outputs[0], _wout.inputs['Volume'])
HAZE.inputs['Color'].default_value = (0, 0, 0, 1); HAZE.inputs['Density'].default_value = 0.0
try:
    S.eevee.volumetric_start = 1.0; S.eevee.volumetric_end = 80.0; S.eevee.volumetric_tile_size = '16'; S.eevee.volumetric_samples = 16
except Exception: pass
SET_HAZE = {'track': (0.006, '#d8eefa'), 'track_dusk': (0.008, '#f0b090'), 'court': (0.004, '#f0e0c0')}
def set_haze(setname):
    d_, col_ = SET_HAZE.get(setname, (0.0, '#ffffff')); c_ = hexc(col_)
    HAZE.inputs['Density'].default_value = d_
    HAZE.inputs['Emission Color'].default_value = c_; HAZE.inputs['Emission Strength'].default_value = d_ * 0.85

def animate_sets(f, setname):
    sun.rotation_euler = (math.radians(50), 0, math.radians(-25 if setname != 'track_dusk' else -70))
    for o_ in FXG.children_recursive: o_.hide_render = True
    set_haze(setname)
    if setname in ANIM: ANIM[setname](f)
