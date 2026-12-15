# SCP-096 vs Smile Dog sets (passed to blender/build.py with --sets).
# Set X offsets: stage 0, house 120.

SETS = {}; SET_X = {}; SET_LOOK = {}; ANIM = {}; SPOT = []
RNG = random.Random(1942)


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
def spot(parent, loc, rot, energy=400, col=(1, 1, 1), size=0.6, blend=0.3):
    L = bpy.data.lights.new('sp', 'SPOT'); L.energy = energy; L.color = col; L.spot_size = size; L.spot_blend = blend; L.shadow_soft_size = 0.05
    lo = bpy.data.objects.new('sp', L); S.collection.objects.link(lo); lo.parent = parent; lo.location = loc; lo.rotation_euler = rot; SPOT.append(lo); return lo

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def show(o, v):
    o.hide_render = not v
    for c in o.children_recursive: c.hide_render = not v

# ---------- shared builders ----------
def sign(parent, name, tex, w, h, loc, rot=(0, 0, 0), frame='#2b2a33'):
    G = grp(name, loc, rot, parent)
    obj(name + 'f', g_box(w + 0.05, h + 0.05, 0.03), mat_toon(frame), (0, 0, -0.02), parent=G, ink=0.004)
    obj(name + 'p', g_plane(w, h), mat_tex(tex, unlit=True), (0, 0, 0.0), parent=G, ink=0)
    return G
def clock3d(parent, loc, r, tex, ring='#2b2a33', hand='#2b2a33', mhand='#d23a32', sec=False):
    G = grp('clk', loc, parent=parent)
    obj('clkr', g_torus(r, 0.03 + r * 0.03, 40, 8), mat_toon(ring, 0.3, 0.6), (0, 0, 0.0), parent=G, ink=0.004)
    obj('clkf', g_circle(r, 40), mat_tex(tex, unlit=True), (0, 0, 0.005), parent=G, ink=0)
    HR = grp('hr', (0, 0, 0.02), parent=G); obj('hrh', g_box(r * 0.1, r * 0.55, 0.012), mat_toon(hand), (0, r * 0.24, 0), parent=HR, ink=0.002)
    MN = grp('mn', (0, 0, 0.034), parent=G); obj('mnh', g_box(r * 0.065, r * 0.82, 0.012), mat_toon(mhand), (0, r * 0.37, 0), parent=MN, ink=0.002)
    obj('clkc', g_cyl(r * 0.07, r * 0.07, 0.05, 16), mat_toon(ring), (0, 0, 0.04), (P2, 0, 0), G, ink=0.002)
    SC = None
    if sec: SC = grp('sc', (0, 0, 0.045), parent=G); obj('sch', g_box(r * 0.025, r * 0.9, 0.008), mat_toon('#d23a32'), (0, r * 0.35, 0), parent=SC, ink=0)
    return {'g': G, 'hr': HR, 'mn': MN, 'sc': SC}
def set_clock(C_, mins, secs=None):
    C_['mn'].rotation_euler = (0, 0, -mins / 60.0 * 2 * math.pi); C_['hr'].rotation_euler = (0, 0, -mins / 720.0 * 2 * math.pi)
    if C_['sc'] is not None and secs is not None: C_['sc'].rotation_euler = (0, 0, -secs / 60.0 * 2 * math.pi)
def puff_pool(parent, n=6, col='#f6f3ee'):
    out = []
    for k in range(n):
        m = mat_fade(col); o = obj('stm', g_sphere(1.0, 12, 8), m, parent=parent, ink=0, smooth=True, shadow=False); o.hide_render = True; out.append({'o': o, 'm': m})
    return out
def run_steam(pool, c, f, on=True, drift=(0.0, 0.0), size=0.09, rise=0.7, a=0.55, sp=0.02):
    for k, p in enumerate(pool):
        o = p['o']
        if not on: o.hide_render = True; continue
        ph = ((f * sp) + k / len(pool)) % 1.0; o.hide_render = False
        o.location = (c[0] + drift[0] * ph + 0.05 * math.sin(f * 0.1 + k), c[1] + rise * ph, c[2] + drift[1] * ph)
        s_ = size * (0.5 + 1.5 * ph); o.scale = (s_, s_, s_); set_alpha(p['m'], a * (1 - ph))
def spark_pool(parent, n=10, col='#fff6c8', s=4):
    return [obj('spk', g_octa(1.0), mat_emit(col, s), parent=parent, ink=0, share='spk' + col, shadow=False) for _ in range(n)]
def run_sparks(pool, c, f, on, rad=0.35, size=0.02, sp=0.05):
    for k, o in enumerate(pool):
        if not on: o.hide_render = True; continue
        o.hide_render = False; ph = ((f * sp) + k / len(pool)) % 1.0; a_ = k * 2.39 + f * 0.04
        o.location = (c[0] + math.cos(a_) * rad * (0.4 + ph), c[1] + 0.3 * ph + 0.1 * math.sin(k), c[2] + math.sin(a_) * rad * 0.5)
        s_ = size * math.sin(math.pi * ph) + 0.001; o.scale = (s_, s_, s_); o.rotation_euler = (f * 0.2, k, f * 0.1)
def heart3d(parent, col='#e8506a', s=1.0, name='hrt'):
    G = grp(name, parent=parent); m = mat_toon(col, 0.35, 0.3, col, 0.2)
    for sx in (-1, 1): obj('hl', g_sphere(0.05 * s, 12, 10), m, (sx * 0.035 * s, 0.02 * s, 0), parent=G, ink=0.003, smooth=True, share='hl' + col)
    obj('ht', g_cone(0.07 * s, 0.09 * s, 12), m, (0, -0.045 * s, 0), (math.pi, 0, 0), G, ink=0.003, share='ht' + col)
    return G
def piggy3d(parent, loc, s=1.0, name='pig'):
    G = grp(name, loc, parent=parent); m = mat_toon('#f2a7b8', 0.4, 0.3)
    o = obj('pb', g_sphere(1.0, 18, 12), m, (0, 0.16 * s, 0), parent=G, ink=0.006, smooth=True); o.scale = (0.2 * s, 0.15 * s, 0.14 * s)
    obj('pn', g_cyl(0.05 * s, 0.05 * s, 0.05 * s, 14), mat_toon('#e88aa0'), (0.2 * s, 0.17 * s, 0), (0, 0, P2), G, ink=0.003)
    for sx in (-1, 1):
        for sz in (-1, 1): obj('pl', g_cyl(0.03 * s, 0.03 * s, 0.07 * s, 10), m, (sx * 0.1 * s, 0.035 * s, sz * 0.07 * s), parent=G, ink=0.003, share='pl%d' % int(s * 10))
    for sz in (-1, 1): obj('pe', g_cone(0.04 * s, 0.06 * s, 8), mat_toon('#e88aa0'), (0.12 * s, 0.3 * s, sz * 0.06 * s), parent=G, ink=0.003, share='pe%d' % int(s * 10))
    for sz in (-1, 1): obj('pey', g_sphere(0.014 * s, 8, 6), mat_toon('#2b1f1c'), (0.17 * s, 0.22 * s, sz * 0.05 * s), parent=G, ink=0, share='pey%d' % int(s * 10))
    obj('pslot', g_box(0.1 * s, 0.01 * s, 0.02 * s), mat_toon('#2b1f1c'), (0, 0.31 * s, 0), parent=G, ink=0)
    return G
def bus3d(parent, name='bus'):
    G = grp(name, parent=parent)
    obj('bb', g_rbox(2.2, 1.15, 0.85, 0.08, 2), mat_toon('#e8b83a'), (0, 0.72, 0), parent=G, ink=0.008)
    obj('bside', g_plane(2.12, 1.0), mat_tex('busside', unlit=False), (0, 0.72, 0.43), parent=G, ink=0)
    obj('broof', g_rbox(2.0, 0.08, 0.75, 0.03, 2), mat_toon('#f6f1e6'), (0, 1.33, 0), parent=G, ink=0.004)
    obj('bwind', g_box(0.02, 0.5, 0.7), mat_toon('#9fd0e8', 0.1, 0.6), (-1.1, 0.95, 0), parent=G, ink=0.003)
    for sx in (-1, 1): obj('blite', g_sphere(0.05, 10, 8), mat_emit('#fff3a0', 3), (-1.1, 0.4, sx * 0.3), parent=G, ink=0, share='blite')
    W_ = []
    for x_ in (-0.7, 0.7):
        w = grp('bwh', (x_, 0.2, 0.43), parent=G); W_.append(w)
        obj('bt', g_cyl(0.19, 0.19, 0.12, 18), mat_toon('#1a1418', 0.8), (0, 0, 0), (P2, 0, 0), w, ink=0.004, share='btire')
        obj('bh', g_box(0.22, 0.04, 0.13), mat_toon('#c3cad3'), (0, 0, 0.0), parent=w, ink=0, share='bhub')
    return {'g': G, 'w': W_}
def run_bus(B_, x, f):
    B_['g'].location = (x, 0.0 + 0.008 * math.sin(f * 0.9), -3.0)
    for w in B_['w']: w.rotation_euler = (0, 0, x / 0.19)

# Slender Man's tentacles: chains of tapered black segments, posed every frame (Y-up, under ROOT).
# make_tents(name, n=4, segs=12) -> list ; pose_tents(T, base, yaw, spread, t, reach=None, rw=0.0)
#   base: (x,y,z) shoulder-blade point; yaw: character yaw (deg, 0 = facing +z); spread 0 hidden .. 1 fully out;
#   reach: optional (x,y,z) world target that the first two tips curl to (grab), rw = 0..1 blend toward it.
def make_tents(name='tent', n=4, segs=18):
    M = mat_toon('#141418', 0.8, 0.04); T = []
    for i in range(n):
        chain = []
        for k in range(segs):
            r0 = 0.05 * (1 - k / segs) + 0.012; r1 = 0.05 * (1 - (k + 1) / segs) + 0.012
            o = obj(f'{name}{i}_{k}', g_cyl(r1, r0, 1.0, 10), M, ink=0, smooth=True); o.hide_render = True; chain.append(o)
        T.append(chain)
    return T

def pose_tents(T, base, yaw, spread, t, reach=None, rw=0.0):
    vis = spread > 0.02
    for i, chain in enumerate(T):
        for o in chain: o.hide_render = not vis
        if not vis: continue
        n = len(T); a = math.radians(-70 + 140 * i / max(1, n - 1))           # fan out behind the back
        ya = math.radians(yaw); L = 1.5 * spread
        side = Vector((math.cos(ya), 0, -math.sin(ya))); back = Vector((-math.sin(ya), 0, -math.cos(ya)))
        d0 = (back * 0.55 + side * math.sin(a) * 0.9 + Vector((0, 0.75 - 0.25 * abs(math.sin(a)), 0))).normalized()
        perp = side.cross(d0).normalized() if abs(side.dot(d0)) < 0.99 else Vector((0, 1, 0))
        B = Vector(base); pts = []
        segs = len(chain)
        for k in range(segs + 1):
            s = k / segs
            w = 0.16 * s * math.sin(t * 2.6 + s * 5.0 + i * 1.7)
            w2 = 0.12 * s * math.cos(t * 2.1 + s * 4.0 + i * 2.3)
            p = B + d0 * (L * s) + side * w + perp * w2 + Vector((0, 0.35 * L * s * s, 0))
            if reach is not None and i in (1, 2) and rw > 0:
                q = B.lerp(Vector(reach), s) + Vector((0, 0.25 * math.sin(math.pi * s), 0)) + side * (0.05 * (i - 1.5))
                p = p.lerp(q, rw * (0.3 + 0.7 * s))
            pts.append(p)
        for k, o in enumerate(chain):
            p0, p1 = pts[k], pts[k + 1]; v = p1 - p0; ln = max(v.length, 1e-4)
            o.location = (p0 + p1) / 2; o.rotation_mode = 'QUATERNION'
            o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(v.normalized()); o.scale = (1, ln * 1.25, 1)
# ================================================================== THE WHEEL STAGE ('stage': two card wheels + the VS split) ==================================================================
SET_X['stage'] = 0; SG = grp('set_stage', (0, 0, 0)); SETS['stage'] = SG
SET_LOOK['stage'] = ('#0a0a18', 0.35, 0.25, (0.7, 0.7, 1.0))
obj('gfloor', g_plane(14, 10), mat_toon('#14142a', 0.35, 0.5), (0, 0.001, 0), (-P2, 0, 0), SG, ink=0)
obj('gfloorR', g_plane(7, 10), mat_toon('#3a0d18', 0.35, 0.5), (-3.5, 0.003, 0), (-P2, 0, 0), SG, ink=0)
obj('gfloorB', g_plane(7, 10), mat_toon('#0d1f3e', 0.35, 0.5), (3.5, 0.003, 0), (-P2, 0, 0), SG, ink=0)
obj('gwall', g_box(14, 7, 0.2), mat_toon('#0c0c1c', 0.6, 0.1), (0, 3.5, -4.2), parent=SG, ink=0)
obj('gsplit', g_box(0.05, 7, 0.05), mat_emit('#ffffff', 2.0), (0, 3.5, -4.08), (0, 0, -0.18), SG, ink=0)
WHEELS = {}
obj('gvsbg', g_plane(14, 7.2), mat_tex('vsbg', unlit=True), (0, 3.5, -4.06), parent=SG, ink=0, shadow=False)
VSC = {}
for key, x_, k_, gl in (('R', -1.05, 'scp096', 'glowR'), ('B', 1.05, 'smiledog', 'glowB')):
    G = grp('gvsc' + key, (x_, 3.0, -3.85), parent=SG)
    obj('gvsg', g_plane(2.0, 2.6), mat_tex(gl, alpha=True, unlit=True), (0, 0, -0.04), parent=G, ink=0, shadow=False)
    obj('gvsc', g_plane(1.2, 1.68), mat_tex('card_' + k_, unlit=True), (0, 0, 0), parent=G, ink=0.006, shadow=False)
    VSC[key] = G
obj('glblR', g_plane(1.3, 0.38), mat_tex('lbl_hunt', alpha=True, unlit=True), (-1.05, 4.15, -3.8), parent=SG, ink=0, shadow=False)
obj('glblB', g_plane(1.3, 0.38), mat_tex('lbl_save', alpha=True, unlit=True), (1.05, 4.15, -3.8), parent=SG, ink=0, shadow=False)
VSM = grp('gvsm', (0, 2.2, -3.7), parent=SG)
obj('gvsmp', g_plane(0.9, 0.9), mat_tex('vs', alpha=True, unlit=True), (0, 0, 0), parent=VSM, ink=0, shadow=False)
VSB = grp('gvs', (0, 1.25, 0.2), parent=SG)
obj('gvsp', g_plane(0.9, 0.9), mat_tex('vs', alpha=True, unlit=True), (0, 0, 0), parent=VSB, ink=0, shadow=False)
PLATF = []
for x_, col in ((-1.6, '#ff3b3b'), (1.6, '#3fa8ff')):
    obj('gplat', g_cyl(0.85, 0.9, 0.12, 40), mat_toon('#1a1a26', 0.3, 0.5), (x_, 0.06, -0.6), parent=SG, ink=0.006)
    PLATF.append(obj('gplring', g_torus(0.87, 0.03, 48, 6), mat_emit(col, 2.5), (x_, 0.12, -0.6), (P2, 0, 0), SG, ink=0))
STAGEL = [lamp(SG, -2.2, 2.6, 0.8, 260, (1.0, 0.25, 0.25), 0.6), lamp(SG, 2.2, 2.6, 0.8, 260, (0.25, 0.55, 1.0), 0.6), lamp(SG, 0, 4.5, 2.5, 60, (0.8, 0.8, 1.0), 2.0)]
def anim_stage(f):
    fill.data.energy = 350
    vi = FXS.get('vsin', 1.0)
    for key, G in VSC.items():
        sg_ = -1 if key == 'R' else 1; G.location.x = sg_ * (1.05 + 5.0 * (1 - vi)); G.rotation_euler = (0, 0, math.radians(sg_ * -4 + 1.5 * math.sin(f * 0.05 + sg_)))
        p_ = 1.0 + 0.03 * math.sin(f * 0.11 + sg_); G.scale = (p_, p_, p_)
    VSM.rotation_euler = (0, 0, math.radians(6 * math.sin(f * 0.13))); m_ = max(0.001, vi) * (1 + 0.06 * math.sin(f * 0.25)); VSM.scale = (m_, m_, m_)
    v = FXS.get('vs', 0.0); show(VSB, v > 0.01); show(VSM, v <= 0.01); VSB.scale = (max(0.001, v),) * 3; VSB.rotation_euler = (0, 0, math.radians(8 * math.sin(f * 0.2)))
ANIM['stage'] = anim_stage

# ================================================================== THE REEL PICKER ('reel': two giant card wheels seen edge-on, top hunts / bottom saves) ==================================================================
SET_X['reel'] = -120; RG = grp('set_reel', (-120, 3.2, 0)); SETS['reel'] = RG
SET_LOOK['reel'] = ('#05060c', 0.2, 0.0, (0.7, 0.7, 1.0))
obj('rbg', g_plane(7.6, 13.5), mat_tex('reelbg', unlit=True), (0, 0, -2.2), parent=RG, ink=0, shadow=False)
RR, RN = 6.0, 36; RDA = 360.0 / RN
REELS = {}
def reel(key, cy, sgn, col, kinds):
    W = grp('rwh' + key, (0, cy, 0), parent=RG); D_ = grp('rwd' + key, (0, 0, 0), parent=W)
    obj('rband', g_torus(RR, 0.72, 160, 10), mat_toon('#0b0b14', 0.5, 0.2), (0, 0, -0.12), (0, 0, 0), W, ink=0, shadow=False).scale = (1, 1, 0.08)
    for rr_ in (RR - 0.74, RR + 0.74): obj('rrim', g_torus(rr_, 0.035, 200, 6), mat_emit(col, 3.0), (0, 0, -0.02), parent=W, ink=0, shadow=False)
    for i in range(RN * 2):   # rim studs, turn with the wheel
        a = math.radians(i * RDA / 2); r_ = RR + 0.74 * sgn
        obj('rstud', g_sphere(0.04, 8, 6), mat_emit('#fff1c4', 4.0), (r_ * math.cos(a), r_ * math.sin(a), 0.02), parent=D_, ink=0, share='rstud' + key, shadow=False)
    cards = []
    for i in range(RN):
        a = math.radians(-sgn * 90 + i * RDA); k = kinds[i % len(kinds)]
        c = grp('rc' + key, (RR * math.cos(a), RR * math.sin(a), 0.0), (0, 0, a + sgn * math.pi / 2), D_)
        pl = [obj('rcp', g_plane(0.86, 1.2), mat_tex('card_' + k + sfx, unlit=True), (0, 0, 0), parent=c, ink=0.004 if not sfx else 0, shadow=False) for sfx in ('', '_b1', '_b2')]
        cards.append((c, pl, i))
    G = grp('rglow' + key, (0, cy - sgn * RR, 0.01), parent=RG)
    obj('rglw', g_plane(1.45, 1.8), mat_tex('glowR' if key == 'T' else 'glowB', alpha=True, unlit=True), (0, 0, -0.03), parent=G, ink=0, shadow=False)
    REELS[key] = {'d': D_, 'cards': cards, 'glow': G}
reel('T', 1.32 + RR, 1, '#ff3b3b', ['scp096', 'rake', 'slender', 'scp173', 'momo', 'hatman'])
reel('B', -1.32 - RR, -1, '#3fa8ff', ['smiledog', 'jeff', 'eyeless', 'ljack', 'toby', 'mary'])
obj('rlblT', g_plane(2.2, 0.65), mat_tex('lbl_hunt', alpha=True, unlit=True), (0, 2.62, 0.05), parent=RG, ink=0, shadow=False)
obj('rlblB', g_plane(2.2, 0.65), mat_tex('lbl_save', alpha=True, unlit=True), (0, -2.62, 0.05), parent=RG, ink=0, shadow=False)
RPT = []
for y_, rx, col in ((0.6, 0, '#ff3b3b'), (-0.6, math.pi, '#3fa8ff')):   # pointer triangles in the gap
    P_ = grp('rptr', (0, y_, 0.1), parent=RG)
    obj('rptrc', g_cone(0.13, 0.22, 3), mat_emit(col, 3.5), (0, 0, 0), (rx, 0, 0), P_, ink=0.003, shadow=False); RPT.append(P_)
REELL = [lamp(RG, 0, 0, 3.0, 120, (0.9, 0.9, 1.0), 2.0)]
def anim_reel(f):
    fill.data.energy = 0
    for key, R_ in REELS.items():
        ang = FXS.get('reel' + key, 0.0); spd = abs(FXS.get('reel' + key + 'v', 0.0))
        R_['d'].rotation_euler = (0, 0, math.radians(ang))
        lv = 2 if spd > 4.0 else 1 if spd > 1.0 else 0
        win = FXS.get('rwin' + key, 0.0); idx = int(round(-ang / RDA)) % RN
        for c, pl, i in R_['cards']:
            for j, o_ in enumerate(pl): o_.hide_render = j != lv
            on = win > 0 and i == idx; s_ = 1.0 + 0.32 * win * on; c.scale = (s_, s_, s_); c.location.z = 0.25 * win * on
        g = R_['glow']; show(g, win > 0.01); sw = max(0.001, win * (1 + 0.05 * math.sin(f * 0.3))); g.scale = (sw, sw, sw)
    for k_, P_ in enumerate(RPT): tk = FXS.get('reel' + 'TB'[k_] + 'v', 0.0); P_.rotation_euler = (0, 0, math.radians(min(25, abs(tk) * 6) * math.sin(f * 1.7)))
ANIM['reel'] = anim_reel

# ================================================================== THE HOUSE ('house': bedroom x -3..3, z -3..3; door in the right wall; hallway x 3..12) ==================================================================
SET_X['house'] = 120; HS = grp('set_house', (120, 0, 0)); SETS['house'] = HS
SET_LOOK['house'] = ('#060a16', 0.25, 0.16, (0.5, 0.6, 1.0))
BOARDS = mat_tex('boards', rep=(4, 4))
obj('hfloor', g_plane(6.2, 7), BOARDS, (0, 0.001, 0.5), (-P2, 0, 0), HS, ink=0)
SW = mat_tex('starwall', rep=(3, 1.5))
# back wall z=-3 with a window x -1.0..0.4, y 1.0..2.2
for (x0, x1, y0, y1) in ((-3.1, -1.0, 0, 3.0), (0.4, 3.1, 0, 3.0), (-1.0, 0.4, 0, 1.0), (-1.0, 0.4, 2.2, 3.0)):
    obj('hwB', g_box(x1 - x0, y1 - y0, 0.2), SW, ((x0 + x1) / 2, (y0 + y1) / 2, -3.1), parent=HS, ink=0.004)
obj('hwL', g_box(0.2, 3.0, 7), SW, (-3.1, 1.5, 0.5), parent=HS, ink=0.004)
# right wall x=3 with the bedroom door gap z -0.5..0.5, y 0..2.2
for (z0, z1, y0, y1) in ((-3.1, -0.5, 0, 3.0), (0.5, 4.0, 0, 3.0), (-0.5, 0.5, 2.2, 3.0)):
    obj('hwR', g_box(0.2, y1 - y0, z1 - z0), SW, (3.1, (y0 + y1) / 2, (z0 + z1) / 2), parent=HS, ink=0.004)
obj('NOCEILh', g_plane(6.4, 7.2), mat_toon('#0e121c', 0.9, 0.0), (0, 3.0, 0.5), (P2, 0, 0), HS, ink=0, shadow=False)
WF = mat_toon('#e8e0d0', 0.5, 0.2)
obj('hdframe', beams([((3.0, 0, -0.52), (3.0, 2.22, -0.52)), ((3.0, 0, 0.52), (3.0, 2.22, 0.52)), ((3.0, 2.22, -0.52), (3.0, 2.22, 0.52))], 0.05), WF, parent=HS, ink=0.004)
DOOR = grp('hdoor', (2.98, 0, -0.5), parent=HS)     # hinged at z=-0.5, swings into the bedroom
obj('hdoorp', g_rbox(0.06, 2.15, 0.98, 0.02, 2), mat_toon('#d8cbb4', 0.6, 0.1), (0, 1.08, 0.49), parent=DOOR, ink=0.005)
obj('hknob', g_sphere(0.04, 10, 8), mat_toon('#d8b04a', 0.3, 0.6), (-0.06, 1.0, 0.85), parent=DOOR, ink=0.002, smooth=True)
obj('hwinframe', beams([((-1.0, 1.0, -2.98), (0.4, 1.0, -2.98)), ((-1.0, 2.2, -2.98), (0.4, 2.2, -2.98)), ((-1.0, 1.0, -2.98), (-1.0, 2.2, -2.98)), ((0.4, 1.0, -2.98), (0.4, 2.2, -2.98))], 0.04), WF, parent=HS, ink=0.004)
obj('hsky', g_plane(6, 3), mat_tex('nightsky', unlit=True), (-0.3, 1.6, -5.0), parent=HS, ink=0)
# trees at the edge of the yard, seen through the window
obj('hsky2', g_plane(7, 3.4), mat_tex('trees', alpha=True, unlit=True), (-0.3, 1.45, -4.3), parent=HS, ink=0, shadow=False)
CURT = []
for s_, x_ in ((-1, -1.15), (1, 0.55)): CURT.append(obj('hcurt', g_rbox(0.34, 1.5, 0.06, 0.02, 1), mat_toon('#4a1a1e', 0.7, 0.1), (x_, 1.75, -2.9), parent=HS, ink=0.004))
# the bed: along the left wall, head at the back
BED = grp('hbed', (-2.3, 0, -1.4), parent=HS)
BW = mat_toon('#2c3c4a', 0.55, 0.15)
BLEGS = []
for sx in (-0.52, 0.52):
    for sz in (-0.98, 0.98): BLEGS.append(obj('hbleg', g_box(0.09, 0.5, 0.09), BW, (sx, 0.25, sz), parent=BED, ink=0.003, share='hbleg'))
BFR = obj('hbframe', g_rbox(1.16, 0.14, 2.06, 0.03, 2), BW, (0, 0.55, 0), parent=BED, ink=0.006)
BMAT = grp('hbmatg', (0, 0, 0), parent=BED)
obj('hbmat', g_rbox(1.08, 0.18, 1.98, 0.06, 2), mat_toon('#f4efe6'), (0, 0.71, 0), parent=BMAT, ink=0.005)
obj('hbpil', g_rbox(0.7, 0.16, 0.36, 0.07, 2), mat_toon('#ffffff'), (0, 0.86, -0.76), parent=BMAT, ink=0.004)
QUILT = grp('hquilt', (0, 0, 0), parent=BMAT)
obj('hbq', g_rbox(1.18, 0.1, 1.45, 0.04, 2), mat_toon('#3a5446', 0.7, 0.1), (0, 0.84, 0.27), parent=QUILT, ink=0.005)
for k in range(4): obj('hbqs', g_box(1.2, 0.102, 0.08), mat_toon('#7a6a3e', 0.7, 0.1), (0, 0.84, -0.3 + k * 0.38), parent=QUILT, ink=0, share='hbqs')
for x_ in (-0.6, 0.6): obj('hbqside', g_box(0.03, 0.3, 1.45), mat_toon('#3a5446', 0.7, 0.1), (x_, 0.71, 0.27), parent=QUILT, ink=0.003, share='hbqside')   # the quilt drapes over the sides
obj('hbqfoot', g_box(1.23, 0.3, 0.03), mat_toon('#3a5446', 0.7, 0.1), (0, 0.71, 1.0), parent=QUILT, ink=0.003)
LUMP = obj('hlump', g_sphere(0.3, 20, 12), mat_toon('#5cb87a', 0.7, 0.1), (0, 0.86, -0.15), parent=BMAT, ink=0.005, smooth=True); LUMP.scale = (1.3, 0.55, 2.2)
BHEAD = grp('hbheadg', (0, 0.0, -1.06), parent=BED); obj('hbhead', g_rbox(1.16, 1.25, 0.1, 0.05, 2), BW, (0, 0.62, 0), parent=BHEAD, ink=0.006)
BFOOT = grp('hbfootg', (0, 0.0, 1.06), parent=BED); obj('hbfoot', g_rbox(1.16, 0.85, 0.1, 0.05, 2), BW, (0, 0.42, 0), parent=BFOOT, ink=0.006)
obj('hunder', g_plane(1.0, 1.9), mat_toon('#05050a', 0.9, 0.0), (0, 0.004, 0), (-P2, 0, 0), BED, ink=0, shadow=False)
NS = grp('hstand', (-1.35, 0, -2.7), parent=HS)
obj('hnst', g_rbox(0.5, 0.6, 0.42, 0.03, 2), mat_toon('#8a6a5a'), (0, 0.3, 0), parent=NS, ink=0.005)
CLOCK = grp('hclock', (0.0, 0.68, 0.05), (-0.15, 0.25, 0), NS)
obj('hclkb', g_rbox(0.3, 0.16, 0.12, 0.03, 2), mat_toon('#222230'), (0, 0, 0), parent=CLOCK, ink=0.004)
obj('hclkf', g_plane(0.26, 0.13), mat_tex('clock307', unlit=True), (0, 0, 0.062), parent=CLOCK, ink=0, shadow=False)
CLKL = bpy.data.lights.new('clkl', 'POINT'); CLKL.energy = 4.0; CLKL.color = (1.0, 0.15, 0.1); CLKL.shadow_soft_size = 0.05
_cl = bpy.data.objects.new('clkl', CLKL); S.collection.objects.link(_cl); _cl.parent = CLOCK; _cl.location = (0, 0.05, 0.25)
obj('hrug', g_cyl(1.0, 1.0, 0.012, 40), mat_tex('rug'), (0.2, 0.006, -0.2), parent=HS, ink=0)
# the dresser (back wall, right) - Jeff sits on it
DR = grp('hdresser', (1.5, 0, -2.7), parent=HS)
obj('hdr', g_rbox(1.1, 1.0, 0.5, 0.03, 2), mat_toon('#b07a4a'), (0, 0.5, 0), parent=DR, ink=0.006)
for k in range(3):
    obj('hdrw', g_rbox(0.98, 0.26, 0.03, 0.02, 1), mat_toon('#c48a56'), (0, 0.2 + k * 0.3, 0.26), parent=DR, ink=0.004, share='hdrw')
    obj('hdrk', g_sphere(0.03, 8, 6), mat_toon('#d8b04a', 0.3, 0.6), (0, 0.2 + k * 0.3, 0.29), parent=DR, ink=0.002, share='hdrk')
# the wardrobe / closet (right wall, behind the door) - doors face the room (-x)
CL = grp('hcloset', (2.72, 0, -1.85), parent=HS)
obj('hclbox', g_rbox(0.6, 2.2, 1.2, 0.03, 2), mat_toon('#8a5a3a'), (0.05, 1.1, 0), parent=CL, ink=0.006)
obj('hclin', g_box(0.02, 2.0, 1.1), mat_toon('#1a120c'), (-0.24, 1.08, 0), parent=CL, ink=0)
CLD = []
for s_ in (-1, 1):   # two doors hinged at the outer edges (z = -/+0.58)
    G = grp('hcldg', (-0.27, 0, s_ * 0.58), parent=CL)
    obj('hcld', g_rbox(0.04, 2.0, 0.57, 0.02, 1), mat_toon('#a86e44'), (0, 1.08, -s_ * 0.29), parent=G, ink=0.005)
    obj('hcldk', g_sphere(0.03, 8, 6), mat_toon('#d8b04a', 0.3, 0.6), (-0.04, 1.1, -s_ * 0.5), parent=G, ink=0.002)
    CLD.append((G, s_))
# the desk + chair (left wall, front)
DK = grp('hdesk', (-2.6, 0, 1.6), parent=HS)
obj('hdkt', g_rbox(0.65, 0.06, 1.1, 0.02, 1), mat_toon('#d8c4a0'), (0, 0.76, 0), parent=DK, ink=0.005)
for sx in (-0.27, 0.27):
    for sz in (-0.5, 0.5): obj('hdkl', g_box(0.05, 0.74, 0.05), mat_toon('#8a7a60'), (sx, 0.37, sz), parent=DK, ink=0.003, share='hdkl')
obj('hdkb', g_rbox(0.3, 0.04, 0.24, 0.01, 1), mat_toon('#e8443c'), (0.05, 0.81, -0.25), parent=DK, ink=0.003)
# posters (clean + shredded copies in the same spots)
POST = {}
for nm, pos, rot in (('pdino', (-2.99, 1.75, 1.0), (0, P2, 0)), ('pband', (1.5, 1.95, -2.99), (0, 0, 0)), ('pspace', (2.99, 1.75, 1.6), (0, -P2, 0))):
    a_ = obj('hposter', g_plane(0.6, 0.9), mat_tex(nm), pos, rot, HS, ink=0.003)
    b_ = obj('hposter', g_plane(0.6, 0.9), mat_tex(nm + '_torn', alpha=True), pos, rot, HS, ink=0); b_.hide_render = True
    POST[nm] = (a_, b_)
# ---------- creepy details ----------
obj('hscrawl', g_plane(1.3, 0.46), mat_tex('scrawl', alpha=True), (-2.1, 2.2, -2.985), parent=HS, ink=0, shadow=False)          # SMILE above the bed
obj('hclaw1', g_plane(0.5, 0.5), mat_tex('claws', alpha=True), (-2.985, 1.15, -0.05), (0, P2, 0.2), HS, ink=0, shadow=False)     # claw marks on the walls
obj('hclaw2', g_plane(0.45, 0.45), mat_tex('claws', alpha=True), (2.985, 0.9, 1.15), (0, -P2, -0.3), HS, ink=0, shadow=False)
obj('hclaw3', g_plane(0.6, 0.6), mat_tex('claws', alpha=True), (-1.55, 0.009, 0.25), (-P2, 0, 0.7), HS, ink=0, shadow=False)
for k, z_ in enumerate((2.0, 2.38, 2.76)):   # kid drawings taped above the desk
    obj('hkid', g_plane(0.32, 0.26), mat_tex('kid%d' % k), (-2.985, 1.45 + 0.12 * (k % 2), z_), (0, P2, math.radians((k - 1) * 6)), HS, ink=0.002)
for x_, sc_ in ((-2.7, 1), (2.7, -1)):         # cobwebs in the top corners
    cw = obj('hweb', g_plane(0.62, 0.62), mat_tex('cobweb', alpha=True, unlit=True), (x_, 2.68, -2.98), parent=HS, ink=0, shadow=False); cw.scale = (sc_, 1, 1)
TB = grp('hteddy', (-2.62, 0, 0.6), (0, math.radians(70), 0), HS)   # one-eyed teddy, slumped against the wall
TBF = mat_toon('#6a4a34', 0.9, 0.03)
obj('htb_b', g_sphere(0.13, 16, 10), TBF, (0, 0.13, 0), parent=TB, ink=0.004, smooth=True).scale = (1, 1.1, 0.85)
obj('htb_h', g_sphere(0.1, 16, 10), TBF, (0.0, 0.3, 0.03), (0.3, 0, 0.35), TB, ink=0.004, smooth=True)
for sx in (-1, 1):
    obj('htb_e', g_sphere(0.04, 10, 8), TBF, (sx * 0.075, 0.38, 0.0), parent=TB, ink=0.003, smooth=True)
    obj('htb_a', g_sphere(0.045, 10, 8), TBF, (sx * 0.13, 0.1, 0.06), parent=TB, ink=0.003, smooth=True).scale = (1, 1.6, 1)
    obj('htb_l', g_sphere(0.05, 10, 8), TBF, (sx * 0.08, 0.04, 0.12), parent=TB, ink=0.003, smooth=True).scale = (1, 0.8, 1.6)
obj('htb_eye', g_sphere(0.014, 8, 6), mat_toon('#0a0a0a', 0.3, 0.5), (-0.035, 0.33, 0.115), parent=TB, ink=0, smooth=True)
obj('htb_hole', g_sphere(0.016, 8, 6), mat_toon('#e8e2d6', 0.9, 0.0), (0.035, 0.32, 0.115), parent=TB, ink=0, smooth=True)   # stuffing where the eye was
obj('htb_mz', g_sphere(0.035, 10, 8), mat_toon('#b89a7a', 0.9, 0.03), (0.0, 0.29, 0.115), parent=TB, ink=0.002, smooth=True)
for k, (x_, z_, r_) in enumerate(((1.75, -0.85, 20), (1.95, -0.6, 55), (2.15, -0.95, 80))):   # spilled toy blocks
    obj('hblk', g_rbox(0.12, 0.12, 0.12, 0.015, 1), mat_toon(['#7a2a2a', '#2a4a6a', '#7a6a2a'][k], 0.7, 0.1), (x_, 0.06, z_), (0, math.radians(r_), 0), HS, ink=0.003)
# moonlight: a hard cold shaft through the window onto the floor
MOON = bpy.data.lights.new('moonspot', 'SPOT'); MOON.energy = 1400; MOON.color = (0.55, 0.68, 1.0); MOON.spot_size = math.radians(38); MOON.spot_blend = 0.25; MOON.shadow_soft_size = 0.05
_mo = bpy.data.objects.new('moonspot', MOON); S.collection.objects.link(_mo); _mo.parent = HS; _mo.location = (-0.15, 2.9, -4.4)
_mo.rotation_mode = 'QUATERNION'; _mo.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(Vector((-0.45, -2.9, 4.2)).normalized())
# ---------- hallway x 3..12, z -0.85..0.85 ----------
HW = mat_tex('hallwall', rep=(5, 1))
obj('hhfloor', g_plane(9.4, 1.8), BOARDS, (7.6, 0.001, 0), (-P2, 0, 0), HS, ink=0)
obj('hhrun', g_plane(8.6, 0.7), mat_tex('runner', rep=(1, 1)), (7.6, 0.004, 0), (-P2, 0, P2), HS, ink=0)
obj('hhwN', g_box(9.4, 2.8, 0.15), HW, (7.6, 1.4, -0.95), parent=HS, ink=0.004)
obj('hhwS', g_box(9.4, 2.8, 0.15), HW, (7.6, 1.4, 0.95), parent=HS, ink=0.004)
obj('hhend', g_box(0.15, 2.8, 2.0), HW, (12.3, 1.4, 0), parent=HS, ink=0.004)
obj('NOCEILhh', g_box(9.4, 0.1, 2.0), mat_toon('#241c30'), (7.6, 2.8, 0), parent=HS, ink=0)
for k, x_ in enumerate((5.2, 8.4)):
    for zs in (-0.87, 0.87):
        obj('hhdoor', g_rbox(0.95, 2.05, 0.05, 0.02, 2), mat_toon('#5a3a2a'), (x_ + 0.7 * k * (zs > 0), 1.03, zs), parent=HS, ink=0.004)
for x_ in (4.5, 7.0, 9.6):
    obj('hhframe', g_box(0.5, 0.6, 0.03), mat_toon('#d8b04a'), (x_, 1.65, -0.86), parent=HS, ink=0.003)
    obj('hhpic', g_plane(0.4, 0.5), mat_toon('#3a4a6a'), (x_, 1.65, -0.84), parent=HS, ink=0)
obj('hhwin', g_plane(0.7, 0.9), mat_tex('nightsky', unlit=True), (12.21, 1.6, 0), (0, -P2, 0), HS, ink=0.004)
obj('hhnl', g_sphere(0.06, 10, 8), mat_emit('#ffd27a', 4), (12.18, 0.35, 0.6), parent=HS, ink=0)
HOUSEL = [lamp(HS, -0.3, 1.8, -2.4, 55, (0.5, 0.6, 1.0), 1.0), lamp(HS, 0.5, 2.7, 1.5, 18, (0.55, 0.62, 1.0), 1.5), _mo,
          lamp(HS, 7.5, 2.6, 0.0, 30, (0.55, 0.6, 0.95), 1.0)]
HALLD = bpy.data.lights.new('halll', 'POINT'); HALLD.color = (1.0, 0.82, 0.55); HALLD.shadow_soft_size = 0.4; HALLD.energy = 0
_hl = bpy.data.objects.new('halll', HALLD); S.collection.objects.link(_hl); _hl.parent = HS; _hl.location = (4.2, 1.9, 0.0)
# ---- mirror over the dresser (glass + the pale face that fades in), window glass, bedside lamp with cord + socket
MIR = grp('hmirror', (1.5, 1.78, -2.97), parent=HS)
obj('hmirf', g_rbox(0.86, 1.06, 0.05, 0.02, 2), mat_toon('#c9a24a', 0.35, 0.6), (0, 0, 0.0), parent=MIR, ink=0.005)
MGLASS = obj('hmirg', g_plane(0.74, 0.94), mat_tex('mirror', unlit=True), (0, 0, 0.028), parent=MIR, ink=0, shadow=False)
MFACE = obj('hmirface', g_plane(0.74, 0.94), mat_tex('mirror_face', alpha=True, unlit=True).copy(), (0, 0, 0.031), parent=MIR, ink=0, shadow=False)
def _fader(m):
    nt_ = m.node_tree; b_ = nt_.nodes['Principled BSDF']; lk = b_.inputs['Alpha'].links[0]; src = lk.from_socket; nt_.links.remove(lk)
    mm = nt_.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; nt_.links.new(src, mm.inputs[0]); mm.inputs[1].default_value = 1.0
    nt_.links.new(mm.outputs[0], b_.inputs['Alpha']); return mm
MFADE = _fader(MFACE.data.materials[0])
MBACK = obj('hmirback', g_plane(0.74, 0.94), mat_toon('#0b0b10', 0.9, 0.0), (0, 0, 0.026), parent=MIR, ink=0, shadow=False)
SASH = []; SGL = []
_gm = mat_fade('#9fc4e8')
try: set_alpha(_gm, 0.18)
except Exception: pass
for hx, sg_ in ((-1.0, 1), (0.4, -1)):   # sash hinged at its outer edge; its pane spans 0.7 m toward the middle mullion
    G = grp('hsash', (hx, 1.6, -2.99), parent=HS)
    obj('hsashf', beams([((0, -0.58, 0), (sg_ * 0.68, -0.58, 0)), ((0, 0.58, 0), (sg_ * 0.68, 0.58, 0)), ((sg_ * 0.68, -0.58, 0), (sg_ * 0.68, 0.58, 0)), ((sg_ * 0.34, -0.58, 0), (sg_ * 0.34, 0.58, 0))], 0.025), WF, parent=G, ink=0.003)
    SGL.append(obj('hsashg', g_plane(0.68, 1.16), _gm, (sg_ * 0.34, 0, 0), parent=G, ink=0, shadow=False)); SASH.append((G, sg_))
WGLASS = SGL[0]
SOCK = obj('hsocket', g_rbox(0.08, 0.12, 0.02, 0.01, 1), mat_toon('#f2efe6'), (-0.6, 0.56, -2.99), parent=HS, ink=0.003)
CORD = obj('hcord', g_tube([(-1.42, 0.62, -2.84), (-1.32, 0.5, -2.95), (-1.0, 0.55, -2.96), (-0.6, 0.56, -2.975)], 0.012), mat_toon('#1c1c22'), parent=HS, ink=0, smooth=True)
SHARDS = []
for k in range(16):
    bm = bmesh.new(); r_ = 0.05 + 0.05 * ((k * 37) % 5) / 5
    vs = [bm.verts.new((r_ * math.cos(a_), r_ * math.sin(a_), 0)) for a_ in (0.3 + k, 2.4 + k * 0.7, 4.4 + k * 0.3)]; bm.faces.new(vs)
    SHARDS.append(obj('fx_shard', bm, mat_toon('#bcd8f2', 0.1, 0.9, emit='#9fc4e8', emit_s=0.6), parent=HS, ink=0.002, shadow=False))
STATIC = []
for k in range(42):
    STATIC.append(obj('fx_static', g_box(0.05, 0.05, 0.05), mat_tex('static%d' % (k % 3), unlit=True), parent=ROOT, ink=0, shadow=False))
STL = bpy.data.lights.new('stl', 'POINT'); STL.color = (0.85, 0.9, 1.0); STL.shadow_soft_size = 0.3; STL.energy = 0
STLO = bpy.data.objects.new('stl', STL); S.collection.objects.link(STLO); STLO.parent = ROOT
SPK = spark_pool(None, 12, '#fff3a0', 5)
for _o in SPK: _o.hide_render = True
def _flyers(pool, c, t, seed, spd=2.2, g=4.5, out=(0, 0, 1)):
    for k, o_ in enumerate(pool):
        if t < 0 or t > 1.6: o_.hide_render = True; continue
        o_.hide_render = False; h = (k * 97 + seed) % 360; e = ((k * 53 + seed) % 70) - 20
        v = (spd * math.cos(math.radians(h)) * 0.6 + out[0] * spd, spd * math.sin(math.radians(e)) * 0.8 + 0.6, spd * math.sin(math.radians(h)) * 0.6 + out[2] * spd)
        y = c[1] + v[1] * t - 0.5 * g * t * t
        if y < 0.02: y = 0.02
        o_.location = (c[0] + v[0] * t, y, c[2] + v[2] * t); o_.rotation_euler = (t * (3 + k), t * (2 + k % 3), t * 5)
HBASE = {}
def anim_house(f):
    DOOR.rotation_euler = (0, math.radians(-100 * FXS.get('door', 0.0)), 0)
    q = FXS.get('covers', 0.0); QUILT.location = (0, 0.2 * q, -0.06 * q)
    show(LUMP, FXS.get('lump', 0) > 0.5)
    c = FXS.get('closet', 0.0); w = FXS.get('closetw', 0.0)
    for G, s_ in CLD: G.rotation_euler = (0, math.radians(s_ * (105 * c + 4 * w * math.sin(f * 1.7))), 0)
    u = FXS.get('bedbreak', 0.0); sh = FXS.get('bedshake', 0.0)
    BED.location = (-2.3 + 0.02 * sh * math.sin(f * 2.1), 0.03 * sh * abs(math.sin(f * 1.7)) - 0.12 * u, -1.4)
    BED.rotation_euler = (math.radians(-6 * u), math.radians(5 * u), 0)
    for i, L_ in enumerate(BLEGS): L_.hide_render = u > 0.5 and i in (1, 3)
    BHEAD.rotation_euler = (math.radians(-22 * u), 0, math.radians(8 * u)); BFOOT.rotation_euler = (math.radians(80 * u), 0, math.radians(-10 * u))
    BFOOT.location = (0.1 * u, 0, 1.06 + 0.15 * u); BMAT.rotation_euler = (math.radians(3 * u), math.radians(-9 * u), math.radians(4 * u)); BMAT.location = (0.12 * u, -0.08 * u, 0.1 * u)
    sd = FXS.get('shred', {})
    for nm, (a_, b_) in POST.items(): t_ = sd.get(nm, 0) > 0.5; a_.hide_render = t_; b_.hide_render = not t_
    cu = FXS.get('curtain', 0.0)
    for k, o_ in enumerate(CURT): o_.rotation_euler = (math.radians(-35 * cu * (0.7 + 0.3 * math.sin(f * 0.9 + k))), 0, 0); o_.location.z = -2.9 + 0.35 * cu
    HALLD.energy = 260 * FXS.get('hall', 0.0)
    # blackout: every light in the room falls to a trace of moonlight; the world goes almost black
    dk = FXS.get('dark', 0.0)
    if not HBASE: HBASE.update({id(L_): L_.data.energy for L_ in HOUSEL}); HBASE['clk'] = CLKL.energy
    for L_ in HOUSEL: L_.data.energy = HBASE[id(L_)] * (1 - 0.93 * dk)
    CLKL.energy = HBASE['clk'] * (1 - dk)
    bg.inputs[1].default_value = 0.25 * (1 - 0.9 * dk); sun.data.energy = 0.16 * (1 - 0.92 * dk); fill.data.energy = 170 * (1 - 0.95 * dk)
    # mirror: the face fades in; then the glass explodes
    mf = FXS.get('mface', 0.0); mb = FXS.get('mbreak', -1.0)
    MFACE.hide_render = mf < 0.02 or mb >= 0; MFACE.scale = (1, 1, 1)
    MFADE.inputs[1].default_value = max(0.0, min(1.0, mf))
    MGLASS.hide_render = mb >= 0
    wb = FXS.get('wbreak', -1.0)
    for g_ in SGL: g_.hide_render = wb >= 0
    for k_, (G, sg_) in enumerate(SASH):   # blown open: fast swing out, overshoot, damped bounce (spring physics)
        th = 0.0
        if wb >= 0: th = math.radians(78) * (1 - math.exp(-wb * 5.5) * math.cos(wb * (11 + 2 * k_)))
        G.rotation_euler = (0, sg_ * th, 0)
    for k_, c_ in enumerate(CURT):        # curtains flap in the draught
        c_.rotation_euler = (math.radians(-25 * math.exp(-wb * 1.5) * abs(math.sin(wb * 6 + k_)) if wb >= 0 else 0), 0, 0)
    if mb >= 0: _flyers(SHARDS, (1.5, 1.78, -2.9), mb, 11, 2.6, 5.0, (0, 0, 0.9))
    elif wb >= 0: _flyers(SHARDS, (-0.3, 1.6, -2.95), wb, 29, 1.8, 5.0, (0, 0, -0.6))
    else:
        for o_ in SHARDS: o_.hide_render = True
    _nc = bpy.data.objects.get('NOCEILh')
    if _nc: _nc.hide_render = False   # dark ceiling always on in the bedroom (it casts no shadow)
    zp = FXS.get('zap'); run_sparks(SPK, (120 - 0.66, 0.6, -2.9) if zp else (0, -9, 0), f, zp is not None)
ANIM['house'] = anim_house

# ================================================================== TENTACLES, THE DESK LAMP, FLOATING CARDS (world space) ==================================================================
TENTS = make_tents('tent', 4)
WLAMP = grp('wlamp', (0, 0, 0))
obj('wlb', g_cyl(0.09, 0.1, 0.03, 16), mat_toon('#2a2a30'), (0, 0.015, 0), parent=WLAMP, ink=0.003)
obj('wls', g_cyl(0.012, 0.012, 0.38, 8), mat_toon('#2a2a30'), (0, 0.2, 0), parent=WLAMP, ink=0.003)
obj('wlh', g_cone(0.11, 0.14, 16, True), mat_toon('#e8443c', 0.5, 0.2), (0, 0.4, 0.04), (0.5, 0, 0), WLAMP, ink=0.004)
obj('wlbulb', g_sphere(0.035, 10, 8), mat_emit('#fff2c0', 5), (0, 0.37, 0.07), parent=WLAMP, ink=0)
LMPD = bpy.data.lights.new('lmpl', 'POINT'); LMPD.energy = 25; LMPD.color = (1.0, 0.85, 0.55); LMPD.shadow_soft_size = 0.08
_ll = bpy.data.objects.new('lmpl', LMPD); S.collection.objects.link(_ll); _ll.parent = WLAMP; _ll.location = (0, 0.33, 0.12)
HCARDS = {}
for tx, w, h in (('fx_burst', 1.0, 1.0), ('fx_bonk', 1.0, 1.0), ('fx_pow', 1.0, 1.0), ('fx_smash', 1.0, 1.0), ('fx_crash', 1.0, 1.0), ('fx_splat', 1.0, 1.0), ('fx_smear', 1.0, 1.0), ('fx_slam', 1.0, 1.0), ('fx_crunch', 1.0, 1.0), ('fx_chomp', 1.0, 1.0), ('fx_rip', 1.0, 1.0), ('fx_zap', 1.0, 1.0), ('fx_scream', 1.0, 1.0), ('name_096', 1.6, 0.4), ('name_dog', 1.6, 0.4), ('winner', 1.0, 0.5), ('clock307', 1.0, 0.5),
                 ('glitch0', 0.5625, 1.0), ('glitch1', 0.5625, 1.0), ('glitch2', 0.5625, 1.0), ('black', 1.0, 1.0), ('black2', 1.0, 1.0)):
    G = grp('card_' + tx, (0, 0, 0)); obj('cardp_' + tx, g_plane(w, h), mat_tex(tx, alpha=tx not in ('black', 'black2', 'clock307'), unlit=True), (0, 0, 0), parent=G, ink=0, shadow=False); HCARDS[tx] = G
DUST = puff_pool(None, 10, '#cdbfa8')
def anim_world(f):
    t = f / 30.0; tn = FXS.get('tent')
    du = FXS.get('dust'); run_steam(DUST, du['pos'] if du else (0, -9, 0), f, du is not None, (0.0, 0.0), du.get('s', 0.16) if du else 0.16, 0.45, 0.6, 0.08)
    pose_tents(TENTS, (0, -9, 0), 0, 0, t)
    lp = FXS.get('lamp')
    if lp: WLAMP.location = tuple(lp['pos']); WLAMP.rotation_mode = 'ZXY'; WLAMP.rotation_euler = tuple(math.radians(v) for v in lp.get('rot', (0, 0, 0)))
    show(WLAMP, lp is not None); LMPD.energy = (25 if FXS.get('lampon', 1) else 0) if lp else 0
    for o_ in WLAMP.children:
        if o_.name.startswith('wlbulb'): o_.hide_render = not FXS.get('lampon', 1)
    st_ = FXS.get('static')
    if st_:
        c = st_['pos']; amt = st_.get('amt', 1.0); n_ = int(len(STATIC) * amt)
        for k, o_ in enumerate(STATIC):
            if k >= n_: o_.hide_render = True; continue
            o_.hide_render = False; ph = ((f * 0.045 + k * 0.6180339) % 1.0); sd = (k * 0.7548776) % 1.0
            src = c[k % len(c)] if isinstance(c[0], (list, tuple)) else c
            o_.location = (src[0] + 0.22 * (sd - 0.5) + 0.05 * math.sin(f * 0.3 + k), max(0.02, src[1] - 1.5 * ph * ph - 0.1 * ph), src[2] + 0.22 * (((k * 0.5698) % 1.0) - 0.5))
            sc_ = 0.6 + 0.8 * ((k * 0.39) % 1.0); o_.scale = (sc_, sc_, sc_); o_.rotation_euler = (f * 0.2 + k, k, f * 0.13)
        src = c[0] if isinstance(c[0], (list, tuple)) else c
        STLO.location = (src[0], src[1] + 0.2, src[2]); STL.energy = st_.get('light', 60) * (0.75 + 0.25 * math.sin(f * 1.9) * math.sin(f * 0.7))
    else:
        STL.energy = 0
        for o_ in STATIC: o_.hide_render = True
    on = {c['tex']: c for c in FXS.get('cards', [])}
    for tx, G in HCARDS.items():
        c = on.get(tx); show(G, c is not None)
        if c is None: continue
        G.location = tuple(c['pos']); s_ = max(0.001, c.get('s', 1.0)); G.scale = (s_, s_, s_)
        G.rotation_mode = 'ZXY'; G.rotation_euler = (math.radians(c.get('pitch', 0)), math.radians(c.get('yaw', 0)), math.radians(c.get('roll', 0)))
# ---- atmospheric haze (non-scattering, set-coloured)
_W = bpy.context.scene.world; _wnt = _W.node_tree
_wout = [n_ for n_ in _wnt.nodes if n_.type == 'OUTPUT_WORLD'][0]
HAZE = _wnt.nodes.new('ShaderNodeVolumePrincipled'); _wnt.links.new(HAZE.outputs[0], _wout.inputs['Volume'])
HAZE.inputs['Color'].default_value = (0, 0, 0, 1); HAZE.inputs['Density'].default_value = 0.0
try:
    S.eevee.volumetric_start = 1.0; S.eevee.volumetric_end = 80.0; S.eevee.volumetric_tile_size = '16'; S.eevee.volumetric_samples = 16
except Exception: pass
SET_HAZE = {'stage': (0.012, '#3a2a6a'), 'house': (0.006, '#7f9cff')}
def set_haze(setname):
    d_, col_ = SET_HAZE.get(setname, (0.0, '#ffffff')); c_ = hexc(col_)
    HAZE.inputs['Density'].default_value = d_
    HAZE.inputs['Emission Color'].default_value = c_; HAZE.inputs['Emission Strength'].default_value = d_ * 0.85
def animate_sets(f, setname):
    sun.rotation_euler = (math.radians(50), 0, math.radians(-25))
    for o_ in FXG.children_recursive: o_.hide_render = True
    set_haze(setname)
    if setname in ANIM: ANIM[setname](f)
    anim_world(f)
