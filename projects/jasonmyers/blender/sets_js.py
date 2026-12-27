# Jason vs Siren Head sets (passed to blender/build.py with --sets).
# Set X offsets: reel -120, stage 0, shower block ('house') 120, lake 360, camp 600.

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
for key, x_, k_, gl in (('R', -1.05, 'jason', 'glowR'), ('B', 1.05, 'scp096', 'glowB')):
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
reel('T', 1.32 + RR, 1, '#ff3b3b', ['jason', 'rake', 'slender', 'scp173', 'momo', 'hatman'])
reel('B', -1.32 - RR, -1, '#3fa8ff', ['scp096', 'jeff', 'eyeless', 'ljack', 'toby', 'smiledog'])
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

# ================================================================== THE SHOWER BLOCK ('house': x 120; room x -3..3, z -3..3, ceiling 3.0) ==================================================================
# Back wall z=-3: three shower stalls x -2.9..0.7 (you hide in stall 1, x -2.2) + sinks/mirror and the water PIPE (x 1.0..2.9, y 2.05).
# Left wall x=-3: a row of blue lockers (z -1.6..2.4). Right wall x=3: entry door z -0.5..0.5 (kicked in);
# breakable block panel z 1.0..2.2 (096 bursts through). Outside x > 3: night grass + pines.
SET_X['house'] = 120; HS = grp('set_house', (120, 0, 0)); SETS['house'] = HS
SET_LOOK['house'] = ('#05080e', 0.22, 0.10, (0.55, 0.7, 0.9))
CH = 3.0
TILE = mat_tex('tiles', rep=(3, 1.5)); FT = mat_tex('floortiles', rep=(4, 4))
obj('sfloor', g_plane(6.2, 6.4), FT, (0, 0.001, 0), (-P2, 0, 0), HS, ink=0)
obj('sdrain', g_cyl(0.12, 0.12, 0.01, 16), mat_toon('#1a1e20', 0.3, 0.6), (0.2, 0.004, 0.3), parent=HS, ink=0.003)
obj('swB', g_box(6.4, CH, 0.2), TILE, (0, CH / 2, -3.1), parent=HS, ink=0.004)
obj('swL', g_box(0.2, CH, 6.4), TILE, (-3.1, CH / 2, 0), parent=HS, ink=0.004)
obj('swF', g_box(6.4, CH, 0.2), TILE, (0, CH / 2, 3.1), parent=HS, ink=0.004)
for (z0, z1, y0, y1) in ((-3.2, -0.5, 0, CH), (0.5, 0.6, 0, CH), (2.8, 3.2, 0, CH), (-0.5, 0.5, 2.2, CH), (0.6, 2.8, 2.8, CH)):
    obj('swR', g_box(0.2, y1 - y0, z1 - z0), TILE, (3.1, (y0 + y1) / 2, (z0 + z1) / 2), parent=HS, ink=0.004)
obj('hceil', g_plane(6.4, 6.4), mat_toon('#3a423f', 0.9, 0.0), (0, CH, 0), (P2, 0, 0), HS, ink=0)
# breakable wall section z 0.6..2.8, y 0..2.8: 0.2 m bricks behind the tiles. 096 punches a RAGGED hole: bricks inside a noisy outline blow
# inward (centre first), bricks on the rim crack, tilt and sag, the rest stay put -> a torn, jagged opening, never a clean doorway.
BW_ = mat_tex('tiles', rep=(0.09, 0.1)); BRK_ = mat_toon('#8f8a80', 0.95, 0.0); RB_ = mat_toon('#4a3a30', 0.6, 0.3)
def _hole_r(yy, zz):   # <1 inside the ragged hole
    dy, dz = (yy - 1.25) / 1.3, (zz - 1.6) / 0.82; a_ = math.atan2(dy, dz)
    return math.hypot(dy, dz) / (1.0 + 0.16 * math.sin(3 * a_ + 0.7) + 0.1 * math.sin(7 * a_ + 2.1) + 0.06 * math.sin(13 * a_))
PANEL = []
for r_ in range(14):
    for c_ in range(11):
        yy, zz = 0.1 + r_ * 0.2, 0.7 + c_ * 0.2; hr = _hole_r(yy, zz)
        inside = hr < 1.0 or (yy < 0.25 and abs(zz - 1.6) < 0.75); rim = (not inside) and hr < 1.3
        m_ = BRK_ if (inside or rim) and (r_ * 7 + c_ * 3) % 4 == 0 else BW_
        PANEL.append((obj('hpanel', g_box(0.2, 0.2, 0.2), m_, (3.1, yy, zz), parent=HS, ink=0.003, share='hpanel' if m_ is BW_ else 'hpanelb'), (3.1, yy, zz), inside, rim, hr))
WINT = obj('swR', g_box(0.2, 2.8, 2.2), TILE, (3.1, 1.4, 1.7), parent=HS, ink=0.004)   # the wall; a ragged boolean hole is punched in it at the burst
def _cutter():
    bm = bmesh.new(); ring = []
    for k in range(72):
        a_ = 2 * math.pi * k / 72; rr = 1.0 + 0.16 * math.sin(3 * a_ + 0.7) + 0.1 * math.sin(7 * a_ + 2.1) + 0.06 * math.sin(13 * a_)
        ring.append((max(-0.3, 1.25 + 1.3 * rr * math.sin(a_)), 1.6 + 0.82 * rr * math.cos(a_)))
    A_ = [bm.verts.new((2.85, y, z)) for y, z in ring]; B_ = [bm.verts.new((3.35, y, z)) for y, z in ring]
    bm.faces.new(A_[::-1]); bm.faces.new(B_)
    for k in range(72): j = (k + 1) % 72; bm.faces.new((A_[k], A_[j], B_[j], B_[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
WCUT = obj('hcut', _cutter(), mat_toon('#000000'), parent=HS, ink=0); WCUT.hide_render = True; WCUT.hide_viewport = True
WMOD = WINT.modifiers.new('hole', 'BOOLEAN'); WMOD.operation = 'DIFFERENCE'; WMOD.object = WCUT; WMOD.solver = 'EXACT'
try: WINT.modifiers.move(len(WINT.modifiers) - 1, 0)
except Exception: pass
# bent rebar poking out of the torn rim
HOLE = grp('hhole', parent=HS)
for k_, (yy, zz, ln, ang) in enumerate(((2.45, 1.2, 0.45, 0.5), (2.5, 1.9, 0.4, -0.4), (1.3, 0.62, 0.38, 1.4), (1.0, 2.55, 0.42, -1.3), (2.1, 2.35, 0.35, -0.8), (0.5, 0.9, 0.3, 1.0))):
    obj('hrebar', g_cyl(0.012, 0.012, ln, 6), RB_, (3.02, yy, zz), (ang, 0, 0.4 * ((k_ % 3) - 1)), HOLE, ink=0.002)
HOLE.hide_render = True
CHUNK = [obj('fx_chunk', g_box(0.12, 0.09, 0.1), mat_toon(['#c9d6cc', '#8a8f88', '#bfccc2'][k % 3], 0.9, 0.0), parent=HS, ink=0.003, shadow=False) for k in range(20)]
for o_ in CHUNK: o_.hide_render = True
# door (right wall) — kicked off its hinges, slams flat
WF = mat_toon('#6a6e70', 0.6, 0.2)
obj('hdframe', beams([((3.0, 0, -0.52), (3.0, 2.22, -0.52)), ((3.0, 0, 0.52), (3.0, 2.22, 0.52)), ((3.0, 2.22, -0.52), (3.0, 2.22, 0.52))], 0.06), WF, parent=HS, ink=0.004)
DOOR = grp('hdoor', (2.98, 0, -0.5), parent=HS)
obj('hdoorp', g_rbox(0.07, 2.15, 0.98, 0.02, 2), mat_toon('#8a3a30', 0.7, 0.1), (0, 1.08, 0.49), parent=DOOR, ink=0.005)
obj('hdoorw', g_box(0.08, 0.5, 0.5), mat_toon('#9fb8c8', 0.2, 0.5, emit='#3a4a60', emit_s=0.4), (-0.01, 1.6, 0.49), parent=DOOR, ink=0.003)
obj('hdoorsign', g_box(0.08, 0.16, 0.5), mat_toon('#e8e4d0'), (-0.02, 1.15, 0.49), parent=DOOR, ink=0.002)
obj('hknob', g_sphere(0.04, 10, 8), mat_toon('#c9ccd0', 0.3, 0.6), (-0.07, 1.0, 0.85), parent=DOOR, ink=0.002, smooth=True)
# shower stalls: partitions, shower heads, curtain rods + curtains (stall 1 curtain half open: you hide behind it)
PART = mat_toon('#9fb4b0', 0.6, 0.1)
for x_ in (-2.9, -1.7, -0.5, 0.7):
    obj('spart', g_box(0.06, 2.0, 1.1), PART, (x_, 1.05, -2.45), parent=HS, ink=0.004, share='spart')
for k, x_ in enumerate((-2.3, -1.1, 0.1)):
    obj('shead', g_cyl(0.07, 0.04, 0.08, 12), mat_toon('#b8bcc0', 0.3, 0.6), (x_, 2.25, -2.92), (P2, 0, 0), HS, ink=0.003, share='shead')
    obj('sheadp', g_cyl(0.015, 0.015, 0.3, 6), mat_toon('#b8bcc0', 0.3, 0.6), (x_, 2.38, -2.98), parent=HS, ink=0.002, share='sheadp')
    obj('sknob', g_cyl(0.05, 0.05, 0.04, 10), mat_toon('#c9ccd0', 0.3, 0.6), (x_ + 0.25, 1.2, -2.98), (P2, 0, 0), HS, ink=0.002, share='sknob')
obj('srod', g_cyl(0.015, 0.015, 3.6, 8), mat_toon('#b8bcc0', 0.3, 0.6), (-1.1, 2.1, -1.9), (0, 0, P2), HS, ink=0.002)
CURM = mat_tex('curtain')
CURT = []
for k, (x_, w_) in enumerate(((-2.65, 0.45), (-1.1, 1.1), (0.1, 1.1))):   # stall 1: bunched to the left (you peek out)
    c_ = obj('scurt', g_box(w_, 1.75, 0.03), CURM, (x_, 1.22, -1.9), parent=HS, ink=0.004); CURT.append(c_)
# sinks + mirror + the pipe on the back wall (right part)
for x_ in (1.5, 2.4):
    obj('ssink', g_rbox(0.6, 0.18, 0.42, 0.06, 2), mat_toon('#e8ece8', 0.3, 0.3), (x_, 0.85, -2.78), parent=HS, ink=0.004, share='ssink')
    obj('ssinkp', g_cyl(0.05, 0.05, 0.85, 8), mat_toon('#d8dcd8'), (x_, 0.42, -2.85), parent=HS, ink=0.003, share='ssinkp')
    obj('stap', g_cyl(0.02, 0.02, 0.16, 6), mat_toon('#b8bcc0', 0.3, 0.6), (x_, 1.02, -2.92), parent=HS, ink=0.002, share='stap')
obj('smirror', g_box(1.6, 0.8, 0.03), mat_toon('#8aa0b4', 0.1, 0.8, emit='#2a3a4a', emit_s=0.5), (1.95, 1.55, -2.98), parent=HS, ink=0.005)
obj('smcrack', beams([((1.5, 1.8, -2.96), (1.75, 1.5, -2.96)), ((1.75, 1.5, -2.96), (1.65, 1.25, -2.96)), ((1.75, 1.5, -2.96), (2.05, 1.4, -2.96))], 0.008), mat_toon('#1a2028'), parent=HS, ink=0)
PIPEM = mat_toon('#9a7a52', 0.4, 0.5)
obj('spipeL', g_cyl(0.045, 0.045, 0.55, 10), PIPEM, (1.15, 2.05, -2.9), (0, 0, P2), HS, ink=0.004)
obj('spipeR', g_cyl(0.045, 0.045, 0.6, 10), PIPEM, (2.6, 2.05, -2.9), (0, 0, P2), HS, ink=0.004)
PIPEW = obj('spipeM', g_cyl(0.045, 0.045, 0.9, 10), PIPEM, (1.88, 2.05, -2.9), (0, 0, P2), HS, ink=0.004)   # the piece Jason rips off
for x_ in (0.88, 2.9): obj('spipeV', g_cyl(0.045, 0.045, CH - 2.05, 10), PIPEM, (x_, 2.05 + (CH - 2.05) / 2, -2.9), parent=HS, ink=0.004, share='spipeV')
for x_ in (1.3, 2.45): obj('sbrk', g_box(0.06, 0.12, 0.1), mat_toon('#3a3a3a'), (x_, 2.05, -2.95), parent=HS, ink=0.002, share='sbrk')
# lockers along the left wall (doors dent when Jason is slammed into them)
LOCKM = mat_tex('locker'); LOCKB = mat_toon('#2a4a62', 0.6, 0.2)
LOCK = []
for k in range(8):
    z_ = -1.55 + k * 0.52
    obj('slockb', g_box(0.45, 1.95, 0.5), LOCKB, (-2.78, 0.975, z_), parent=HS, ink=0.004, share='slockb')
    D_ = grp('slockd', (-2.55, 0.0, z_ - 0.24), parent=HS)
    obj('slockdp', g_box(0.03, 1.85, 0.47), LOCKM, (0, 0.975, 0.24), (0, P2, 0), D_, ink=0.003, share='slockdp')
    LOCK.append(D_)
obj('sbench', g_box(2.6, 0.06, 0.45), mat_toon('#8a6038'), (0.0, 0.48, 2.62), parent=HS, ink=0.004)
for x_ in (-1.0, 1.0): obj('sbleg', g_box(0.06, 0.46, 0.35), mat_toon('#3a3a3a'), (x_, 0.23, 2.62), parent=HS, ink=0.003, share='sbleg')
obj('stowel', g_box(0.3, 0.05, 0.4), mat_toon('#e8443c'), (0.6, 0.53, 2.6), (0, 0.4, 0), HS, ink=0.003)
# ceiling: three fluorescent tubes (flicker) + bare pipes
TUBES = []; TUBEL = []
for k, (x_, z_) in enumerate(((-1.2, -1.2), (1.4, -0.6), (0.0, 1.6))):
    obj('stubeh', g_box(1.3, 0.06, 0.22), mat_toon('#c9ccd0', 0.4, 0.3), (x_, CH - 0.05, z_), parent=HS, ink=0.004, share='stubeh')
    TUBES.append(obj('stube', g_cyl(0.035, 0.035, 1.2, 8), mat_emit('#e8fff4', 3.5), (x_, CH - 0.1, z_), (0, 0, P2), HS, ink=0, shadow=False))
    TUBEL.append(lamp(HS, x_, CH - 0.25, z_, 70, (0.82, 1.0, 0.92), 0.6))
obj('sventpipe', g_cyl(0.06, 0.06, 6.2, 10), mat_toon('#6a6e70', 0.5, 0.3), (2.6, CH - 0.15, 0), (P2, 0, 0), HS, ink=0.003)
# blood decals on walls/floor: revealed as the fight goes on (FXS 'bset' 0..1)
BLOODD = []
for k, (loc, rot, s_, thr) in enumerate((((-0.6, 0.004, -1.4), (-P2, 0, 0), 1.1, 0.1), ((-0.2, 1.4, -2.98), (0, 0, 0), 0.9, 0.18), ((-2.53, 1.2, 0.4), (0, P2, 0), 0.9, 0.35),
                                          ((-2.53, 0.9, 1.0), (0, P2, 0), 1.1, 0.5), ((-2.53, 1.5, -0.6), (0, P2, 0), 0.8, 0.65), ((-1.5, 0.004, 0.4), (-P2, 0, 0), 1.3, 0.4),
                                          ((1.0, 0.004, -0.3), (-P2, 0, 0), 1.0, 0.75), ((2.98, 1.3, -1.6), (0, -P2, 0), 0.9, 0.85), ((0.4, 1.7, 3.0), (0, math.pi, 0), 1.0, 0.9),
                                          ((-0.9, 0.004, 1.8), (-P2, 0, 0), 1.2, 0.95))):
    o_ = obj('sblood', g_plane(s_, s_), mat_tex('bloodsplat%d' % (k % 3), alpha=True), loc, rot, HS, ink=0, shadow=False); o_.hide_render = True; BLOODD.append((o_, thr))
# outside the door: grass + pines + moon glow
obj('hhfloor', g_plane(9, 10), mat_tex('grass', rep=(3, 3)), (7.6, 0.0, 0.5), (-P2, 0, 0), HS, ink=0)
for k, (x_, z_, h_) in enumerate(((5.5, -2.5, 4.0), (6.8, 1.0, 5.0), (5.0, 3.6, 3.6), (8.5, -1.0, 5.4), (8.0, 3.0, 4.4), (10.0, 1.5, 5.0))):
    T_ = grp('hpine', (x_, 0, z_), parent=HS)
    obj('hptr', g_cyl(0.1, 0.14, 1.0, 8), mat_toon('#1c120c'), (0, 0.5, 0), parent=T_, ink=0.004)
    for j in range(4): obj('hpcone', g_cone(1.1 - j * 0.22, h_ * 0.35, 9), mat_toon('#0c1a14', 0.9, 0.02), (0, 0.8 + j * h_ * 0.18, 0), parent=T_, ink=0.005)
obj('hhwin', g_plane(14, 6), mat_tex('lake', unlit=True), (12.5, 2.5, 0.5), (0, -P2, 0), HS, ink=0)
HOUSEL = TUBEL + [lamp(HS, 6.0, 3.0, 1.5, 60, (0.5, 0.6, 1.0), 2.0), lamp(HS, -2.2, 1.0, -2.2, 6, (0.5, 0.8, 1.0), 0.3)]
# loose props: the ripped pipe, the dropped machete, your phone
PIPE = grp('lpipe', parent=ROOT); obj('lpipec', g_cyl(0.045, 0.045, 0.9, 10), PIPEM, (0, 0, 0.0), (P2, 0, 0), PIPE, ink=0.004)
for z_ in (-0.45, 0.45): obj('lpipee', g_cyl(0.055, 0.055, 0.05, 10), mat_toon('#6a5a3a'), (0, 0, z_), (P2, 0, 0), PIPE, ink=0.003)
LMACH = grp('lmach', parent=ROOT)
obj('lmgrip', g_cyl(0.022, 0.022, 0.2, 10), mat_toon('#1d1b20'), (0, 0, -0.08), (P2, 0, 0), LMACH, ink=0.004)
_bl = bmesh.new(); _P = [(0, -0.03, 0.02), (0, 0.045, 0.02), (0, 0.065, 0.47), (0, 0.1, 0.66), (0, 0.0, 0.76), (0, -0.04, 0.64)]
_vs = [_bl.verts.new((x - 0.006, y, z)) for x, y, z in _P] + [_bl.verts.new((x + 0.006, y, z)) for x, y, z in _P]; _n = len(_P); _bl.faces.new(_vs[:_n]); _bl.faces.new(_vs[_n:][::-1])
for i in range(_n): j = (i + 1) % _n; _bl.faces.new((_vs[i], _vs[j], _vs[_n + j], _vs[_n + i]))
obj('lmblade', _bl, mat_toon('#c3c7cc', 0.25, 0.6, emit='#c3c7cc', emit_s=0.25), parent=LMACH, ink=0.006)
obj('lmblood', g_box(0.014, 0.09, 0.4), mat_toon('#a3121d', 0.35, 0.2), (0, 0.03, 0.45), parent=LMACH, ink=0)
PHONE = grp('lphone', parent=ROOT)
obj('lphb', g_rbox(0.075, 0.14, 0.012, 0.01, 2), mat_toon('#1a1a22', 0.4, 0.4), (0, 0, 0), parent=PHONE, ink=0.003)
PHS = obj('lphs', g_plane(0.064, 0.125), mat_tex('phone_face', unlit=True), (0, 0, 0.0065), parent=PHONE, ink=0, shadow=False)
PHL = bpy.data.lights.new('phl', 'POINT'); PHL.energy = 0; PHL.color = (0.7, 0.85, 1.0); PHL.shadow_soft_size = 0.05
_phl = bpy.data.objects.new('phl', PHL); S.collection.objects.link(_phl); _phl.parent = PHONE; _phl.location = (0, 0, 0.12)
for g_ in (PIPE, LMACH, PHONE):
    g_.hide_render = True
    for c_ in g_.children_recursive: c_.hide_render = True
# blood droplets + water spray pools
BDROP = [obj('fx_bdrop', g_sphere(0.018, 10, 8), mat_toon('#a3121d', 0.3, 0.3, emit='#5a0008', emit_s=0.4), parent=ROOT, ink=0, shadow=False) for k in range(40)]
WDROP = [obj('fx_wdrop', g_sphere(0.022, 10, 8), mat_toon('#bfe4ff', 0.1, 0.7, emit='#8fc4ff', emit_s=0.8), parent=ROOT, ink=0, shadow=False) for k in range(36)]
for o_ in BDROP + WDROP: o_.hide_render = True
def _flyers(pool, c, t, seed, spd=2.2, g=4.5, out=(0, 0, 1), life=1.6):
    for k, o_ in enumerate(pool):
        if t < 0 or t > life: o_.hide_render = True; continue
        o_.hide_render = False; h = (k * 97 + seed) % 360; e = ((k * 53 + seed) % 70) - 20
        v = (spd * math.cos(math.radians(h)) * 0.6 + out[0] * spd, spd * math.sin(math.radians(e)) * 0.8 + 0.6 + out[1] * spd, spd * math.sin(math.radians(h)) * 0.6 + out[2] * spd)
        tk = t * (0.7 + 0.3 * ((k * 31) % 10) / 10.0)
        y = c[1] + v[1] * tk - 0.5 * g * tk * tk
        if y < 0.02: y = 0.02
        o_.location = (c[0] + v[0] * tk, y, c[2] + v[2] * tk); sc_ = 0.6 + 0.9 * ((k * 0.37) % 1.0); o_.scale = (sc_, sc_ * (1.6 if y > 0.03 else 0.3), sc_)
def _hide_all(g_):
    g_.hide_render = True
    for c_ in g_.children_recursive: c_.hide_render = True
def _place_prop(g_, spec):
    if not spec: _hide_all(g_); return
    g_.hide_render = False
    for c_ in g_.children_recursive: c_.hide_render = False
    g_.location = tuple(spec[:3]); g_.rotation_mode = 'XYZ'; g_.rotation_euler = tuple(math.radians(v) for v in (spec[3] if len(spec) > 3 else (0, 0, 0)))
HBASE = {}
def anim_house(f):
    t = f / 30.0
    d_ = FXS.get('door', 0.0); DOOR.rotation_euler = (0, math.radians(-88 * min(1.06, d_)), 0)
    wb2 = FXS.get('wallbreak', -1.0); HOLE.hide_render = wb2 < 0
    for c_ in HOLE.children: c_.hide_render = wb2 < 0
    WMOD.show_render = WMOD.show_viewport = wb2 >= 0
    WCUT.hide_render = True
    for k, (o_, p0, ins, rim, hr) in enumerate(PANEL):
        o_.hide_render = wb2 < 0 or not (ins or (rim and hr < 1.12)); o_.scale = (1, 1, 1)
        if wb2 < 0 or not (ins or rim): o_.location = p0; o_.rotation_euler = (0, 0, 0); continue
        rnd = ((k * 37) % 11) / 10.0
        if rim:   # cracked rim: jolts on impact, tilts/sags, a few drop out
            j_ = min(1.0, wb2 * 12); sag = (1.3 - hr) / 0.3
            o_.location = (p0[0] - 0.05 * j_ * sag - 0.03 * rnd, p0[1] - 0.04 * j_ * sag * (p0[1] > 1.25), p0[2]); o_.rotation_euler = (0.35 * sag * j_ * (rnd - 0.5), 0.3 * sag * j_ * (0.5 - rnd), 0.25 * sag * j_)
            continue
        tt = max(0.0, min(wb2 - 0.03 * hr, 1.6)); spd = 6.5 - 1.8 * hr; o_.scale = (0.55 + 0.35 * rnd,) * 3
        vx = -spd * (0.8 + 0.4 * rnd); vy = (p0[1] - 1.25) * 1.2 + 0.6 + 0.6 * rnd; vz = (p0[2] - 1.6) * 2.4 + 0.4 * (rnd - 0.5)
        tl = (vy + math.sqrt(vy * vy + 2 * 4.9 * max(0.0, p0[1] - 0.1))) / 4.9   # time it hits the floor
        if tt < tl:
            y = p0[1] + vy * tt - 4.9 * tt * tt; ta = tt; o_.rotation_euler = (tt * (4 + 6 * rnd), tt * (5 - 3 * rnd), tt * (3 + 5 * rnd))
        else:      # landed: short skid, then rest
            y = 0.1; ta = tl + 0.3 * min(tt - tl, 0.35); o_.rotation_euler = (0.0, tl * (5 - 3 * rnd), 0.0)
        o_.location = (max(0.6, p0[0] + vx * ta), y, max(-2.8, min(2.8, p0[2] + vz * ta)))
    if wb2 >= 0: _flyers(CHUNK, (3.0, 1.2, 1.6), wb2, 7, 2.6, 6.0, (-1.0, 0, 0))
    else:
        for o_ in CHUNK: o_.hide_render = True
    # flickering tubes (+ a hard flicker on hits), the dark beat
    dk = FXS.get('dark', 0.0); fl = FXS.get('flicker', 0.0)
    if not HBASE: HBASE.update({id(L_): L_.data.energy for L_ in HOUSEL})
    for k, L_ in enumerate(HOUSEL):
        fk = 1.0
        if k < 3:
            fk = 0.85 + 0.15 * math.sin(f * 0.7 + k * 2)
            if (f * 7 + k * 13) % 97 < 3: fk = 0.6
            if fl > 0 and ((f + k * 3) % 5) < 2: fk *= 1 - 0.9 * fl
        L_.data.energy = HBASE[id(L_)] * fk * (1 - 0.85 * dk)
    for k, o_ in enumerate(TUBES): o_.hide_render = (HOUSEL[k].data.energy < 15)
    bg.inputs[1].default_value = 0.22 * (1 - 0.9 * dk); sun.data.energy = 0.10 * (1 - 0.92 * dk); fill.data.energy = 150 * (1 - 0.95 * dk)
    # blood on the walls / floor
    bs = FXS.get('bset', 0.0)
    for o_, thr in BLOODD: o_.hide_render = bs < thr
    # locker dents: per-locker inward push + tilt
    dn = FXS.get('dent', {})
    for k, D_ in enumerate(LOCK):
        a_ = dn.get(str(k), 0.0); D_.location.x = -2.55 - 0.05 * a_; D_.rotation_euler = (0, math.radians(-14 * a_), math.radians(4 * a_))
    # the pipe piece on the wall disappears once ripped off
    PIPEW.hide_render = FXS.get('piperip', 0) > 0
    # curtain sway
    for k, c_ in enumerate(CURT): c_.rotation_euler = (math.radians(3 * math.sin(f * 0.07 + k) + FXS.get('cwhip', 0) * 25 * (k == 0)), 0, 0)
    # loose props (positions from story fx, unless the rig driver attaches them)
    _place_prop(PIPE, FXS.get('pipeat')); _place_prop(LMACH, FXS.get('machat')); _place_prop(PHONE, FXS.get('phoneat'))
    ph = FXS.get('phoneat'); PHL.energy = 6 if ph else 0
    sc = FXS.get('phonetex')
    if sc and PHS.active_material: pass
    # sprays
    bl = FXS.get('blood')
    if bl: _flyers(BDROP, bl['pos'], bl['t'], 11 + int(bl.get('seed', 0)), bl.get('spd', 2.4), 6.0, tuple(bl.get('out', (0, 0, 0))))
    else:
        for o_ in BDROP: o_.hide_render = True
    wt = FXS.get('water')
    if wt:
        for k, o_ in enumerate(WDROP):
            ph_ = ((f * 0.06 + k * 0.6180339) % 1.0); o_.hide_render = False
            c = wt['pos']; v = wt.get('dir', (0, -0.2, 1.0))
            o_.location = (c[0] + v[0] * ph_ * 1.6 + 0.08 * math.sin(k), max(0.02, c[1] + 0.4 * ph_ - 3.2 * ph_ * ph_), c[2] + v[2] * ph_ * 1.6 + 0.08 * math.cos(k * 1.3))
    else:
        for o_ in WDROP: o_.hide_render = True
ANIM['house'] = anim_house
# ================================================================== THE LAKESHORE IN THE RAIN ('lake': x 360) ==================================================================
# Back of the shower block at z +8.5 (door on its -z face at z 6.0, x 0). Mud path from the door to the fire pit (-1.6, -0.4).
# Dock 2 runs out into the lake from the shore (x 1.3..2.7, z -2.4 .. -12, deck y 0.16). Pines crowd the west side (Jeff's trees, x -7..-3.4).
# Lake water z < -3.2. Rain everywhere; ripples on the lake and the puddles.
SET_X['lake'] = 360; LG = grp('set_lake', (360, 0, 0)); SETS['lake'] = LG
SET_LOOK['lake'] = ('#13234a', 0.5, 0.45, (0.6, 0.72, 1.0))
import random as _lr
LR = _lr.Random(2026)
obj('lground', g_plane(70, 70), mat_tex('grass2', rep=(18, 18)), (0, 0, 0), (-P2, 0, 0), LG, ink=0)
for i, (a, b) in enumerate((((0, 6.0), (-0.6, 2.4)), ((-0.6, 2.4), (-1.2, 0.4)), ((-0.4, 1.6), (1.6, -2.4)))):   # mud paths
    ln = math.dist(a, b); cx, cz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; ang = math.atan2(b[0] - a[0], b[1] - a[1])
    obj('lpath', g_plane(1.6, ln + 0.6), mat_tex('mud', rep=(1, ln / 1.5)), (cx, 0.004 + 0.001 * i, cz), (-P2, 0, ang), LG, ink=0)
obj('lshore', g_plane(70, 2.4), mat_tex('mud', rep=(30, 1)), (0, 0.003, -3.0), (-P2, 0, 0), LG, ink=0)
WATM = mat_toon('#1a3466', 0.06, 0.85, emit='#14295a', emit_s=0.7)
obj('lwater', g_plane(90, 50), WATM, (0, -0.12, -28.2), (-P2, 0, 0), LG, ink=0)
obj('lsky', g_plane(140, 46), mat_tex('nightsky', unlit=True), (0, 15, -62), parent=LG, ink=0)
obj('lmoon', g_sphere(2.8, 24, 16), mat_emit('#f2f4ff', 4.0), (12, 21, -58), parent=LG, ink=0, shadow=False, smooth=True)
obj('lmoonr', g_plane(3.2, 22), mat_toon('#c9d6ff', 0.1, 0.5, emit='#a8b8ff', emit_s=1.6), (12, -0.1, -36), (-P2, 0, 0), LG, ink=0, shadow=False)
# rocks along the waterline
for k in range(26):
    x_ = -14 + k * 1.1 + LR.uniform(-0.3, 0.3)
    if 0.9 < x_ < 3.1: continue
    r_ = LR.uniform(0.12, 0.3); obj('lrock', g_sphere(1.0, 10, 7), mat_toon(['#5c5a56', '#6c6862', '#4c4a48'][k % 3], 0.9, 0.05), (x_, r_ * 0.4, -3.3 + LR.uniform(-0.3, 0.3)), parent=LG, ink=0.004, smooth=True).scale = (r_ * 1.3, r_ * 0.7, r_)
# ---- Dock 2 ----
DK = grp('ldock', (2.0, 0, 0), parent=LG)
PLK = mat_tex('planks', rep=(1, 5)); POST = mat_toon('#3e2a1a', 0.9, 0.05)
obj('ldeck', g_box(1.4, 0.08, 9.8), PLK, (0, 0.16, -7.3), parent=DK, ink=0.006)
for z_ in (-2.5, -4.0, -5.5, -7.0, -8.5, -10.0, -11.5):
    for x_ in (-0.66, 0.66):
        obj('ldpost', g_cyl(0.07, 0.08, 1.4 if z_ != -2.5 else 1.5, 8), POST, (x_, -0.4 + (0.35 if z_ == -2.5 else 0.0), z_), parent=DK, ink=0.004, share='ldpost')
for x_ in (-0.66, 0.66): obj('ldrail', g_box(0.06, 0.06, 9.0), POST, (x_, 0.62, -7.0), parent=DK, ink=0.004)
obj('ldarch', g_box(1.6, 0.12, 0.12), POST, (0, 1.6, -2.5), parent=DK, ink=0.004)
for x_ in (-0.66, 0.66): obj('ldap', g_cyl(0.07, 0.08, 1.6, 8), POST, (x_, 0.8, -2.5), parent=DK, ink=0.004, share='ldap')
sign(DK, 'ldsign', 'sign_dock', 1.1, 0.55, (0, 1.95, -2.48))
sign(DK, 'lswim', 'sign_swim', 0.9, 0.45, (0.95, 0.75, -2.35), rot=(0, -0.35, 0))
obj('lring', g_torus(0.22, 0.06, 20, 8), mat_toon('#e8e4dc', 0.6, 0.1), (-0.7, 0.85, -4.0), (0, P2, 0), DK, ink=0.004)
for k in range(4): obj('lrstripe', g_torus(0.22, 0.062, 6, 8, 0.45), mat_toon('#d8342c', 0.6, 0.1), (-0.7, 0.85, -4.0), (k * P2, P2, 0), DK, ink=0)
LANT = grp('llant', (0.66, 1.25, -4.0), parent=DK)
obj('llantb', g_box(0.16, 0.22, 0.16), mat_toon('#2a2a2a', 0.6, 0.3), (0, 0, 0), parent=LANT, ink=0.004)
obj('llantg', g_box(0.12, 0.16, 0.12), mat_emit('#ffcf7a', 5.0), (0, 0, 0), parent=LANT, ink=0, shadow=False)
LANTL = lamp(LANT, 0, -0.1, 0.1, 60, (1.0, 0.78, 0.45), 0.15)
obj('lcanoe', g_rbox(0.7, 0.3, 3.4, 0.15, 3), mat_toon('#c84a30', 0.6, 0.1), (1.4, -0.02, -6.5), (0, 0.12, 0.05), DK, ink=0.005)
obj('loar', g_box(0.08, 0.03, 1.6), mat_toon('#9a6a3a'), (1.3, 0.16, -6.0), (0, 0.4, 0), DK, ink=0.003)
obj('lcrate', g_box(0.45, 0.4, 0.45), mat_tex('boards', rep=(0.5, 0.5)), (0.35, 0.4, -5.2), (0, 0.3, 0), DK, ink=0.005)
DOCKB = []   # blood on the planks (revealed by the spray)
for k in range(14):
    z_ = -2.6 - k * 0.32 - LR.uniform(0, 0.2); x_ = LR.uniform(-0.55, 0.5); r_ = LR.uniform(0.05, 0.16) * (1.3 if k < 4 else 1.0)
    o_ = obj('lbld', g_sphere(1.0, 12, 6), mat_toon('#9a101c', 0.3, 0.3, emit='#6a0a12', emit_s=0.3), (x_, 0.205, z_), parent=DK, ink=0, smooth=True, shadow=False)
    o_.scale = (r_, 0.004, r_ * LR.uniform(0.6, 1.6)); o_.rotation_euler = (0, LR.uniform(0, 3), 0); o_.hide_render = True; DOCKB.append((o_, k / 14.0))
# ---- fire pit ----
FIRE = (-1.6, 0.0, -0.4)
FP = grp('lfire', FIRE, parent=LG)
for k in range(10):
    a_ = k * math.tau / 10; obj('lfstone', g_sphere(0.15, 9, 6), mat_toon(['#6a6a66', '#5a5854', '#7a7670'][k % 3]), (0.62 * math.cos(a_), 0.07, 0.62 * math.sin(a_)), parent=FP, ink=0.003, share='lfst%d' % (k % 3)).scale = (1.2, 0.8, 1.0)
for k in range(4):
    a_ = k * math.pi / 4; obj('lflog', g_cyl(0.07, 0.08, 0.9, 9), mat_tex('logs', rep=(1, 1)), (0, 0.18, 0), (0.55, a_, 0), FP, ink=0.004)
obj('lember', g_circle(0.4, 24), mat_emit('#ff5a1a', 2.5), (0, 0.03, 0), (-P2, 0, 0), FP, ink=0, shadow=False)
FLAMES = []
for i, (x_, z_, r_, h_, c_) in enumerate(((0, 0, 0.3, 0.95, '#ff7a1a'), (0.12, 0.08, 0.2, 0.7, '#ffb52a'), (-0.13, -0.05, 0.2, 0.75, '#ff9a22'),
                                          (0.05, -0.12, 0.17, 0.6, '#ffd84a'), (-0.08, 0.12, 0.16, 0.55, '#ffe46a'), (0, 0, 0.14, 0.5, '#fff2a8'))):
    g_ = grp('lflm', (x_, 0.15, z_), parent=FP)
    obj('lflmc', g_cone(r_, h_, 10), mat_emit(c_, 4.0), (0, h_ * 0.5, 0), parent=g_, ink=0.004 if i < 3 else 0, smooth=True, shadow=False)
    FLAMES.append((g_, h_))
FIREL = lamp(FP, 0, 0.8, 0, 420, (1.0, 0.55, 0.22), 0.35)
FSPK = spark_pool(FP, 16, '#ffd27a', 5); FSMK = puff_pool(FP, 6, '#6a6670')
sign(LG, 'lsfire', 'sign_fire', 0.8, 0.4, (-1.2, 0.85, 0.62), rot=(0, 0.5, 0))
obj('lsfp', g_cyl(0.04, 0.05, 1.0, 8), POST, (-1.2, 0.5, 0.59), parent=LG, ink=0.003)
for (x_, z_, ry) in ((-2.9, 0.5, 0.9), (-2.6, -1.9, -0.6)):    # log benches
    obj('lbench', g_cyl(0.16, 0.17, 1.6, 10), mat_tex('logs', rep=(1, 1)), (x_, 0.17, z_), (0, ry, P2), LG, ink=0.005)
obj('lpot', g_cyl(0.14, 0.12, 0.2, 12), mat_toon('#2a2a2e', 0.4, 0.5), (-2.3, 0.1, 1.2), parent=LG, ink=0.003)
obj('lmug', g_cyl(0.05, 0.045, 0.1, 10), mat_toon('#2f6fb8', 0.4, 0.2), (-2.1, 0.05, 1.45), parent=LG, ink=0.003)
# ---- back of the shower block + its door ----
SBK = grp('lsb', (0, 0, 8.5), parent=LG)
obj('lsbw', g_box(7.0, 3.2, 5.0), mat_tex('blocks', rep=(3, 1.5)), (0, 1.6, 0), parent=SBK, ink=0.006)
obj('lsbroof', g_box(7.4, 0.25, 5.4), mat_toon('#2a2c2e', 0.9, 0.05), (0, 3.3, 0), parent=SBK, ink=0.006)
obj('lsbdark', g_box(1.0, 2.1, 0.05), mat_emit('#0b0d12', 1.0), (0, 1.05, -2.51), parent=SBK, ink=0, shadow=False)
SBD = grp('lsbdoor', (-0.5, 0, -2.53), parent=SBK)
obj('lsbdp', g_box(1.0, 2.1, 0.06), mat_toon('#8a3a30', 0.7, 0.1), (0.5, 1.05, 0), parent=SBD, ink=0.005)
obj('lsbbulb', g_sphere(0.09, 10, 8), mat_emit('#fff2c0', 6), (0, 2.6, -2.65), parent=SBK, ink=0, shadow=False)
SBKL = lamp(SBK, 0, 2.4, -3.1, 110, (1.0, 0.85, 0.6), 0.3)
sign(SBK, 'lsbdead', 'sign_dead', 1.2, 0.6, (2.0, 1.9, -2.53))
sign(SBK, 'lsblost', 'sign_lost', 0.9, 0.45, (-2.1, 1.7, -2.53))
for x_ in (-3.6, 3.6): obj('lsbbin', g_cyl(0.3, 0.27, 0.8, 12), mat_toon('#3a5a3a', 0.6, 0.2), (x_ * 0.8, 0.4, 5.5), parent=LG, ink=0.004)
# ---- pines: Jeff's thicket (west), the ring around the clearing, the far shore ----
PINEM = mat_toon('#12261c', 0.9, 0.02); PINEM2 = mat_toon('#0e1f17', 0.9, 0.02); TRKM = mat_toon('#2a1a10')
TREES = []
def _pine(x_, z_, h_, m=PINEM):
    T_ = grp('lpine', (x_, 0, z_), parent=LG)
    obj('lptr', g_cyl(0.13, 0.18, 1.3, 8), TRKM, (0, 0.65, 0), parent=T_, ink=0.004, share='lptr')
    for j in range(4): obj('lpcone', g_cone(1.25 - j * 0.24, h_ * 0.34, 9), m, (0, 1.0 + j * h_ * 0.18, 0), parent=T_, ink=0.005, share='lpc%d_%d' % (j, int(h_ * 2)))
    TREES.append(T_); return T_
for (x_, z_) in ((-4.0, -2.0), (-4.6, -4.4), (-5.6, -1.0), (-3.5, 0.6), (-6.4, -3.2), (-5.0, 1.8), (-7.2, 0.2), (-6.0, -5.6), (-4.2, 3.6), (-7.6, -2.4)):
    _pine(x_, z_, 4.2 + LR.uniform(0, 2.2))
for k in range(40):
    a_ = k * 2.39996; r_ = 10.0 + (k % 7) * 1.4; x_ = r_ * math.cos(a_); z_ = 1.5 + r_ * 0.8 * math.sin(a_)
    if z_ < -3.5 or (abs(x_) < 4.5 and z_ > 4.5 and z_ < 12): continue
    _pine(x_, z_, 4.5 + (k % 5) * 0.6, PINEM2)
for k in range(34):
    x_ = -34 + k * 2.1 + LR.uniform(-0.6, 0.6); _pine(x_, -27 - LR.uniform(0, 3), 5 + LR.uniform(0, 3), PINEM2)
# bushes + ferns + mushrooms (ground clutter)
for k in range(30):
    x_, z_ = LR.uniform(-9, 9), LR.uniform(-2.6, 7)
    if abs(x_ + 1.6) < 1.4 and abs(z_ + 0.4) < 1.4: continue
    if -0.8 < x_ < 2.8 and -2.6 < z_ < 2.0: continue
    obj('lbush', g_sphere(1.0, 10, 7), mat_toon(['#1e3a24', '#244a2c', '#1a3020'][k % 3], 0.9, 0.0), (x_, 0.12, z_), parent=LG, ink=0.004, smooth=True).scale = (LR.uniform(0.3, 0.6), LR.uniform(0.2, 0.35), LR.uniform(0.3, 0.6))
for k in range(8):
    x_, z_ = LR.uniform(-4, -2.2), LR.uniform(-3, 2)
    obj('lmush', g_sphere(0.05, 8, 5), mat_toon('#d8402e', 0.5, 0.1), (x_, 0.06, z_), parent=LG, ink=0.003, share='lmush').scale = (1.2, 0.6, 1.2)
# puddles (reflective) with ripple rings
PUDS = [(0.2, 3.4, 0.6), (-0.9, 1.4, 0.45), (0.9, -0.9, 0.5), (-2.6, -2.4, 0.5), (3.6, 0.8, 0.55)]
for x_, z_, r_ in PUDS: obj('lpud', g_circle(r_, 24), mat_toon('#2a3c66', 0.05, 0.9, emit='#1a2a50', emit_s=0.35), (x_, 0.008, z_), (-P2, 0, 0), LG, ink=0, shadow=False).scale = (1.0, 0.7, 1.0)
RIPM = mat_toon('#a8c0ff', 0.2, 0.3, emit='#8aa8ff', emit_s=1.0)
RIPS = []
for k in range(36):
    if k < 14: x_, z_, r_ = PUDS[k % len(PUDS)]; p = (x_ + LR.uniform(-r_, r_) * 0.6, 0.012, z_ + LR.uniform(-r_, r_) * 0.4)
    else: p = (LR.uniform(-8, 9), -0.1, LR.uniform(-12, -3.6))
    o_ = obj('lrip', g_ring(0.9, 1.0, 20), RIPM, p, (-P2, 0, 0), LG, ink=0, shadow=False, share='lrip'); RIPS.append((o_, LR.uniform(0, 1)))
# rain: thin bright streaks falling through a box around the clearing
RAINM = mat_toon('#c8d8ff', 0.2, 0.3, emit='#b8ccff', emit_s=1.2)
RAIN = []
for k in range(520):
    x_, z_ = LR.uniform(-8, 9), LR.uniform(-10, 8)
    o_ = obj('lrain', g_box(0.008, 0.24, 0.008), RAINM, (x_, 3, z_), (0.12, 0, 0.06), LG, ink=0, shadow=False, share='lrain'); RAIN.append((o_, LR.uniform(0, 6.5), LR.uniform(0.85, 1.15)))
# moths around the dock lantern
MOTHS = [obj('lmoth', g_sphere(0.02, 6, 4), mat_emit('#f0e8c8', 2.0), (0, 0, 0), parent=DK, ink=0, shadow=False, share='lmoth') for _ in range(5)]
# lights: moon spot + cool fill so the night stays readable blue
MOONL2 = bpy.data.lights.new('lmoonl', 'SPOT'); MOONL2.energy = 16000; MOONL2.color = (0.55, 0.68, 1.0); MOONL2.spot_size = math.radians(70); MOONL2.spot_blend = 0.6; MOONL2.shadow_soft_size = 0.4
_lm = bpy.data.objects.new('lmoonl', MOONL2); S.collection.objects.link(_lm); _lm.parent = LG; _lm.location = (6, 16, -10)
_lmt = bpy.data.objects.new('lmoont', None); S.collection.objects.link(_lmt); _lmt.parent = LG; _lmt.location = (0, 0, -1)
_c = _lm.constraints.new('TRACK_TO'); _c.target = _lmt; _c.track_axis = 'TRACK_NEGATIVE_Z'; _c.up_axis = 'UP_Y'
lamp(LG, -3, 4.0, 3.0, 220, (0.55, 0.65, 1.0), 2.5); lamp(LG, 3, 4.0, -6.0, 200, (0.6, 0.7, 1.0), 2.5)
def anim_lake(f):
    t = f / 30.0
    for o_, y0, sp in RAIN:
        o_.location.y = 6.4 - ((y0 + 9.0 * sp * t) % 6.6)
    for o_, ph in RIPS:
        u = (t * 1.3 + ph) % 1.0; s_ = 0.04 + 0.22 * u; o_.scale = (s_, s_, 1); o_.hide_render = u > 0.92
    fl = FXS.get('fireflare', 0.0)
    for i, (g_, h_) in enumerate(FLAMES):
        k_ = (1 + 0.6 * fl) * (0.85 + 0.18 * math.sin(t * 17 + i * 1.9) + 0.1 * math.sin(t * 29 + i))
        g_.scale = (1 + 0.3 * fl, k_, 1 + 0.3 * fl); g_.rotation_euler = (0.12 * math.sin(t * 11 + i), 0, 0.12 * math.sin(t * 13 + i * 0.6))
    FIREL.data.energy = 420 * (1 + 1.2 * fl) * (0.82 + 0.14 * math.sin(t * 19) + 0.08 * math.sin(t * 41))
    run_sparks(FSPK, (0, 0.6, 0), f, True, 0.35 + 0.5 * fl, 0.025 + 0.02 * fl, 0.05 + 0.04 * fl)
    run_steam(FSMK, (0, 0.9, 0), f, True, (0.2, -0.3), 0.18, 1.8, 0.45, 0.015)
    LANT.rotation_euler = (0.08 * math.sin(t * 1.7), 0, 0.06 * math.sin(t * 1.3)); LANTL.data.energy = 60 * (0.9 + 0.1 * math.sin(t * 9))
    for i, m_ in enumerate(MOTHS):
        a_ = t * (3 + i * 0.7) + i * 1.3; m_.location = (0.66 + 0.25 * math.cos(a_), 1.3 + 0.12 * math.sin(a_ * 1.7), -4.0 + 0.25 * math.sin(a_))
    db = FXS.get('dockblood', 0.0)
    for o_, th in DOCKB: o_.hide_render = db <= th
    SBD.rotation_euler = (0, math.radians(-100 * FXS.get('sbdoor', 1.0)), 0)
    SBKL.data.energy = 110 * (0.75 + 0.25 * math.sin(f * 0.9)) * (0.25 if (f * 7) % 71 < 3 else 1.0)
    bl = FXS.get('blood')
    if bl: _flyers(BDROP, bl['pos'], bl['t'], 11 + int(bl.get('seed', 0)), bl.get('spd', 2.4), 6.0, tuple(bl.get('out', (0, 0, 0))))
    else:
        for o_ in BDROP: o_.hide_render = True
    anim_pool(f)
ANIM['lake'] = anim_lake
# blood pools (world space, any set): FXS['pool'] = [[x, y, z, r], ...]
POOLM = mat_toon('#8a0c18', 0.15, 0.6, emit='#5a0610', emit_s=0.35)
POOLS = []
for i in range(3):
    g_ = grp('fx_poolg%d' % i, parent=ROOT); RR_ = _lr.Random(70 + i)
    for k in range(7):
        a_ = k * 0.9; r_ = 0.35 + 0.25 * RR_.random(); o_ = obj('fx_pool', g_sphere(1.0, 16, 6), POOLM, (0.45 * math.cos(a_) * (k > 0), 0, 0.45 * math.sin(a_) * (k > 0)), parent=g_, ink=0, smooth=True, shadow=False)
        o_.scale = (r_ * (1.6 if k == 0 else 1.0), 0.006, r_ * (1.2 if k == 0 else 0.8))
    POOLS.append(g_)
def anim_pool(f):
    pl = FXS.get('pool') or []
    for i, g_ in enumerate(POOLS):
        on = i < len(pl)
        for o_ in [g_] + list(g_.children): o_.hide_render = not on
        if on: x_, y_, z_, r_ = pl[i]; g_.location = (x_, y_ + 0.006 + 0.001 * i, z_); g_.scale = (max(0.001, r_), 1, max(0.001, r_)); g_.rotation_euler = (0, i * 1.3, 0)
_ah = ANIM['house']
def _anim_house2(f): _ah(f); anim_pool(f)
ANIM['house'] = _anim_house2
# ================================================================== CAMP BY THE LAKE AT 3:13 AM ('camp': x 600) ==================================================================
# Lake water z < -6.5 (shore -6.5 .. -5). The arena is the open grass between the shore and the cabins. Tall pines (7-10 m) ring it: the west
# forest (x < -6) is where Siren Head comes from. Three young pines (T1..T3) along z ~1 east of the arena snap when Jason is thrown through them.
# Cabins C1 (4.5, 7.5), C2 (10, 4.5), C3 (-2.5, 10) with glass windows (they burst on the scream). The camp siren pole at (-4, 5) and a dead
# lamp post at (2, 3.5); power lines run from the pole to the cabins. The camp radio sits on C1's porch table.
SET_X['camp'] = 600; CG = grp('set_camp', (600, 0, 0)); SETS['camp'] = CG
SET_LOOK['camp'] = ('#0f1c3c', 0.45, 0.5, (0.62, 0.72, 1.0))
import random as _cr
CR = _cr.Random(313)
obj('cground', g_plane(90, 90), mat_tex('grass2', rep=(24, 24)), (0, 0, 0), (-P2, 0, 0), CG, ink=0)
for i, (a, b) in enumerate((((7.5, -3.2), (1.0, 0.8)), ((1.0, 0.8), (4.3, 5.6)), ((1.0, 0.8), (-2.2, 8.0)), ((4.3, 5.6), (9.0, 3.6)))):   # trodden paths
    ln = math.dist(a, b); cx, cz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; ang = math.atan2(b[0] - a[0], b[1] - a[1])
    obj('cpath', g_plane(1.5, ln + 0.8), mat_tex('mud', rep=(1, ln / 1.5)), (cx, 0.004 + 0.001 * i, cz), (-P2, 0, ang), CG, ink=0)
obj('cshore', g_plane(90, 2.6), mat_tex('mud', rep=(36, 1)), (0, 0.003, -5.9), (-P2, 0, 0), CG, ink=0)
CWAT = mat_toon('#1a3466', 0.06, 0.85, emit='#14295a', emit_s=0.7)
obj('cwater', g_plane(120, 70), CWAT, (0, -0.12, -42.0), (-P2, 0, 0), CG, ink=0)
obj('csky', g_plane(700, 260), mat_tex('nightsky', unlit=True), (0, 80, -80), parent=CG, ink=0)
for nm_, lc_, rt_ in (('cskyw', (-110, 80, 0), (0, P2, 0)), ('cskye', (110, 80, 0), (0, -P2, 0)), ('cskyn', (0, 80, 110), (0, math.pi, 0))): obj(nm_, g_plane(700, 260), mat_tex('skyfill', unlit=True), lc_, rt_, CG, ink=0)
obj('cmoon', g_sphere(4.2, 24, 16), mat_emit('#f2f4ff', 4.0), (-7, 24, -74), parent=CG, ink=0, shadow=False, smooth=True)
obj('cmoonr', g_plane(4.4, 34), mat_toon('#c9d6ff', 0.1, 0.5, emit='#a8b8ff', emit_s=1.6), (-6, -0.1, -40), (-P2, 0, 0), CG, ink=0, shadow=False)
for k in range(40):   # rocks along the waterline
    x_ = -22 + k * 1.15 + CR.uniform(-0.3, 0.3); r_ = CR.uniform(0.14, 0.36)
    obj('crock', g_sphere(1.0, 10, 7), mat_toon(['#5c5a56', '#6c6862', '#4c4a48'][k % 3], 0.9, 0.05), (x_, r_ * 0.4, -6.6 + CR.uniform(-0.3, 0.3)), parent=CG, ink=0.004, smooth=True).scale = (r_ * 1.3, r_ * 0.7, r_)
PINEC = mat_toon('#13281e', 0.9, 0.02); PINEC2 = mat_toon('#0f2018', 0.9, 0.02); PINEC3 = mat_toon('#18321f', 0.9, 0.02); TRKC = mat_toon('#2a1a10')
def _cpine(x_, z_, h_, m=PINEC, parent=None):
    T_ = grp('cpine', (x_, 0, z_), parent=parent or CG); r0 = 0.32 * h_
    obj('cptr', g_cyl(0.1 + 0.02 * h_, 0.14 + 0.025 * h_, 0.22 * h_, 8), TRKC, (0, 0.11 * h_, 0), parent=T_, ink=0.004)
    for j in range(4): obj('cpcone', g_cone(r0 * (1 - j * 0.2), h_ * 0.36, 9), m, (0, 0.2 * h_ + j * h_ * 0.18 + h_ * 0.18, 0), parent=T_, ink=0.006)
    return T_
for k in range(26):   # the west forest (Siren Head's woods) - leave a lane at z -4 .. 0 for him to step out of
    x_ = -6.5 - (k % 6) * 2.3 - CR.uniform(0, 1.2); z_ = -5 + (k // 6) * 3.6 + CR.uniform(-1, 1)
    if x_ > -10 and -4.5 < z_ < 0.5: continue
    _cpine(x_, z_, 7.5 + CR.uniform(0, 3.0), [PINEC, PINEC2, PINEC3][k % 3])
for k in range(34):   # the ring behind the cabins + east side
    a_ = math.radians(-20 + k * 6.2); r_ = 15.5 + (k % 4) * 1.7
    x_, z_ = r_ * math.cos(a_) + 1.5, r_ * math.sin(a_) + 2.0
    if z_ < -4.5: continue
    _cpine(x_, z_, 7.0 + (k % 5) * 0.8, [PINEC2, PINEC, PINEC3][k % 3])
for k in range(40):   # the far shore
    x_ = -50 + k * 2.6 + CR.uniform(-0.8, 0.8); _cpine(x_, -48 - CR.uniform(0, 4), 7 + CR.uniform(0, 4), PINEC2)
_cpine(-5.4, -3.2, 9.6, PINEC3); _cpine(-5.9, 1.6, 9.0, PINEC)   # the two pines Siren Head steps out between ("a neck as tall as a pine")
# three young pines that snap (hinge at y 0.9)
TBRK = []
for (x_, z_, h_) in ((2.5, 0.62, 4.8), (4.0, 0.78, 5.2), (5.5, 0.92, 4.6)):
    T_ = grp('ctb', (x_, 0, z_), parent=CG)
    obj('ctbs', g_cyl(0.13, 0.16, 0.9, 8), TRKC, (0, 0.45, 0), parent=T_, ink=0.004)
    obj('ctbj', g_cone(0.16, 0.18, 8), mat_toon('#d8c29a', 0.9, 0.0), (0, 0.92, 0), parent=T_, ink=0.003)    # splintered stump top
    TP = grp('ctbt', (0, 0.9, 0), parent=T_)
    obj('ctbtr', g_cyl(0.1, 0.13, 1.2, 8), TRKC, (0, 0.6, 0), parent=TP, ink=0.004)
    for j in range(3): obj('ctbc', g_cone(1.2 - j * 0.28, h_ * 0.34, 9), PINEC3, (0, 0.6 + j * h_ * 0.2 + h_ * 0.15, 0), parent=TP, ink=0.005)
    TBRK.append(TP)
# cabins
WOODC = mat_tex('boards', rep=(2, 1)); ROOFC = mat_toon('#2c2420', 0.9, 0.05); TRIM = mat_toon('#d9d2c0', 0.7, 0.05)
GLASS = mat_toon('#3a5a8a', 0.05, 0.9, emit='#1c2c4a', emit_s=0.5); DARKW = mat_toon('#05070c', 0.9, 0.0)
PANES = []; CABS = []
def cabin(name, x_, z_, ry, porch=False):
    C_ = grp(name, (x_, 0, z_), (0, ry, 0), CG); CABS.append(C_)
    obj(name + 'b', g_box(4.2, 2.6, 3.4), WOODC, (0, 1.3, 0), parent=C_, ink=0.006)
    for s in (-1, 1): obj(name + 'r', g_box(2.5, 0.12, 3.8), ROOFC, (s * 1.08, 3.15, 0), (0, 0, s * -0.62), C_, ink=0.006)
    obj(name + 'gable', g_box(4.0, 0.9, 3.2), WOODC, (0, 2.85, 0), parent=C_, ink=0.004).scale = (0.62, 1, 1)
    obj(name + 'door', g_box(0.9, 1.9, 0.06), mat_toon('#5a3020', 0.7, 0.1), (0.9, 0.95, -1.73), parent=C_, ink=0.004)
    obj(name + 'step', g_box(1.2, 0.2, 0.6), mat_toon('#4a3a2a'), (0.9, 0.1, -2.0), parent=C_, ink=0.004)
    for wx in (-1.0,):
        obj(name + 'wf', g_box(1.1, 0.95, 0.08), TRIM, (wx, 1.55, -1.72), parent=C_, ink=0.004)
        obj(name + 'wd', g_box(0.95, 0.8, 0.05), DARKW, (wx, 1.55, -1.735), parent=C_, ink=0)
        for px in (-0.24, 0.24):
            for py in (-0.2, 0.2): PANES.append(obj(name + 'pane', g_box(0.44, 0.37, 0.02), GLASS, (wx + px, 1.55 + py, -1.77), parent=C_, ink=0.002, shadow=False))
    for wz in (-0.6, 0.8):   # side windows
        obj(name + 'sf', g_box(0.08, 0.9, 1.0), TRIM, (-2.12, 1.55, wz), parent=C_, ink=0.004)
        PANES.append(obj(name + 'spane', g_box(0.02, 0.76, 0.86), GLASS, (-2.15, 1.55, wz), parent=C_, ink=0.002, shadow=False))
    if porch:
        obj(name + 'porch', g_box(4.2, 0.18, 1.6), mat_tex('planks', rep=(2, 1)), (0, 0.18, -2.5), parent=C_, ink=0.005)
        for px in (-1.9, 1.9): obj(name + 'pp', g_cyl(0.06, 0.06, 2.4, 8), mat_toon('#3e2a1a'), (px, 1.4, -3.2), parent=C_, ink=0.004)
        obj(name + 'pr', g_box(4.2, 0.1, 1.8), ROOFC, (0, 2.62, -2.55), (-0.12, 0, 0), C_, ink=0.005)
    return C_
C1 = cabin('cab1', 4.5, 7.5, math.radians(-8), porch=True); C2 = cabin('cab2', 10.0, 4.5, math.radians(-50)); C3 = cabin('cab3', -2.5, 10.5, math.radians(12))
sign(CG, 'ccamp', 'campsign', 2.2, 1.0, (8.2, 1.6, -1.8), rot=(0, -0.5, 0))
obj('ccampp1', g_cyl(0.06, 0.07, 2.2, 8), mat_toon('#3e2a1a'), (7.25, 1.1, -1.25), parent=CG, ink=0.004)
obj('ccampp2', g_cyl(0.06, 0.07, 2.2, 8), mat_toon('#3e2a1a'), (9.15, 1.1, -2.35), parent=CG, ink=0.004)
# the camp radio on C1's porch table
RAD = grp('cradio', (0.9, 0, -2.6), parent=C1)
obj('crtab', g_box(0.9, 0.08, 0.6), mat_toon('#4a3020', 0.8, 0.05), (0, 0.85, 0), parent=RAD, ink=0.004)
for px, pz in ((-0.38, -0.24), (0.38, -0.24), (-0.38, 0.24), (0.38, 0.24)): obj('crleg', g_cyl(0.025, 0.025, 0.66, 6), mat_toon('#3a2618'), (px, 0.5, pz), parent=RAD, ink=0.002)
obj('crbox', g_rbox(0.5, 0.3, 0.2, 0.04, 3), mat_toon('#7a3a2a', 0.5, 0.2), (0, 1.04, 0), parent=RAD, ink=0.004)
obj('crgrill', g_circle(0.09, 20), mat_toon('#1a1414', 0.8, 0.1), (-0.12, 1.04, -0.105), (P2, 0, 0), RAD, ink=0.002)
RDIAL = obj('crdial', g_box(0.16, 0.08, 0.01), mat_emit('#ffb84a', 3.0), (0.12, 1.06, -0.105), parent=RAD, ink=0, shadow=False)
obj('crant', g_cyl(0.006, 0.006, 0.5, 6), mat_toon('#c8c8c8', 0.3, 0.6), (0.18, 1.42, 0), (0, 0, -0.4), RAD, ink=0.002)
RADL = lamp(RAD, 0, 1.15, -0.4, 0, (1.0, 0.7, 0.35), 0.15)
# the camp siren pole + the dead lamp post + power lines
CSP = grp('csiren', (-4.0, 0, 5.0), parent=CG)
POLEM = mat_toon('#4a3626', 0.9, 0.03); HORNM = mat_toon('#9a9fa3', 0.5, 0.4, emit='#9a9fa3', emit_s=0.1)
obj('cspole', g_cyl(0.13, 0.17, 7.5, 10), POLEM, (0, 3.75, 0), parent=CSP, ink=0.005)
obj('csarm', g_box(1.8, 0.12, 0.12), POLEM, (0, 6.9, 0), parent=CSP, ink=0.004)
CSH = grp('cshorn', (0, 7.35, 0.1), parent=CSP)
obj('csbox', g_cyl(0.22, 0.22, 0.4, 14), HORNM, (0, 0, 0), parent=CSH, ink=0.004)
for k in range(4):
    a_ = k * P2; h_ = grp('csh', (0, 0, 0), (0, a_, 0), CSH)
    obj('cshc', g_cone(0.22, 0.6, 14, True), HORNM, (0, 0, 0.45), (-P2, 0, 0), h_, ink=0.004)
    obj('cshm', g_circle(0.2, 16), DARKW, (0, 0, 0.74), parent=h_, ink=0)
obj('csbox2', g_box(0.4, 0.5, 0.25), mat_toon('#5a6a5a', 0.6, 0.2), (0, 1.6, 0.2), parent=CSP, ink=0.004)
obj('cssign', g_box(0.36, 0.2, 0.02), mat_emit('#ffd23a', 0.0), (0, 1.75, 0.33), parent=CSP, ink=0)
LP = grp('clamp', (1.8, 0, 3.4), parent=CG)
obj('clpp', g_cyl(0.06, 0.08, 3.6, 8), mat_toon('#2a2a2e', 0.5, 0.4), (0, 1.8, 0), parent=LP, ink=0.004)
obj('clph', g_cone(0.28, 0.25, 14, True), mat_toon('#2a2a2e', 0.5, 0.4), (0, 3.6, 0), parent=LP, ink=0.004)
obj('clpb', g_sphere(0.1, 10, 8), mat_toon('#d8d8d0', 0.2, 0.5), (0, 3.52, 0), parent=LP, ink=0)   # dead bulb
def _wire(a, b, sag=0.4, n=10):
    pts = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n - sag * math.sin(math.pi * i / n), a[2] + (b[2] - a[2]) * i / n) for i in range(n + 1)]
    for p, q in zip(pts, pts[1:]):
        ln = math.dist(p, q); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2)
        o_ = obj('cwire', g_cyl(0.012, 0.012, ln, 5), mat_toon('#101010'), m, parent=CG, ink=0, shadow=False)
        d = Vector((q[0] - p[0], q[1] - p[1], q[2] - p[2])).normalized(); o_.rotation_mode = 'QUATERNION'; o_.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d)
for b in ((4.5, 3.0, 5.6), (9.0, 2.9, 3.2), (-2.5, 3.0, 8.6), (1.8, 3.5, 3.4)): _wire((-4.0 + 0.85, 6.9, 5.0), b)
# ground clutter: bushes, ferns, a canoe rack, a firewood pile, fireflies
for k in range(36):
    x_, z_ = CR.uniform(-12, 13), CR.uniform(-5, 12)
    if -3 < x_ < 8 and -5 < z_ < 3.5: continue
    obj('cbush', g_sphere(1.0, 10, 7), mat_toon(['#1e3a24', '#244a2c', '#1a3020'][k % 3], 0.9, 0.0), (x_, 0.14, z_), parent=CG, ink=0.004, smooth=True).scale = (CR.uniform(0.35, 0.7), CR.uniform(0.22, 0.4), CR.uniform(0.35, 0.7))
obj('ccanoe', g_rbox(0.7, 0.3, 3.6, 0.15, 3), mat_toon('#2f6fb8', 0.6, 0.1), (9.5, 0.16, -5.3), (0, 0.3, 0), CG, ink=0.005)
obj('ccanoe2', g_rbox(0.7, 0.3, 3.4, 0.15, 3), mat_toon('#c84a30', 0.6, 0.1), (11.0, 0.16, -4.6), (0, 0.5, 0), CG, ink=0.005)
for k in range(9): obj('clog', g_cyl(0.11, 0.11, 1.0, 9), mat_tex('logs', rep=(1, 1)), (12.2 + (k % 3) * 0.23, 0.12 + (k // 3) * 0.2, 1.5), (P2, 0, 0), CG, ink=0.003)
FFLY = [obj('cffly', g_sphere(0.03, 6, 4), mat_emit('#d8ff7a', 4.0), (0, 0, 0), parent=CG, ink=0, shadow=False, share='cffly') for _ in range(14)]
FFP = [(CR.uniform(-6, 12), CR.uniform(0.5, 2.2), CR.uniform(-4, 9), CR.uniform(0, 6)) for _ in range(14)]
# FX pools: glass shards, splash, lake ripples, sparks (wire), static rings
SHARDM = mat_toon('#bcd8ff', 0.05, 0.9, emit='#8ab4ff', emit_s=1.2)
SHARDS = [obj('cshard', g_box(0.08, 0.06, 0.005), SHARDM, (0, 0, 0), parent=ROOT, ink=0, shadow=False, share='cshard') for _ in range(60)]
SPLM = mat_toon('#e8f2ff', 0.2, 0.4, emit='#c8dcff', emit_s=1.4)
SPL = [obj('csplash', g_sphere(1.0, 10, 7), SPLM, (0, 0, 0), parent=ROOT, ink=0.003, smooth=True, shadow=False, share='csplash') for _ in range(36)]
SPLR = [obj('csplr', g_ring(0.92, 1.0, 40), SPLM, (0, 0, 0), (-P2, 0, 0), ROOT, ink=0, shadow=False, share='csplr') for _ in range(3)]
RIPC = [obj('crip', g_ring(0.9, 1.0, 20), mat_toon('#a8c0ff', 0.2, 0.3, emit='#8aa8ff', emit_s=1.0), (CR.uniform(-14, 14), -0.1, CR.uniform(-20, -7)), (-P2, 0, 0), CG, ink=0, shadow=False, share='crip') for _ in range(18)]
RIPPH = [CR.uniform(0, 1) for _ in RIPC]
ZAP = spark_pool(None, 18, '#bfe8ff', 6)
SRING = [obj('csring', g_torus(1.0, 0.03, 40, 6), mat_emit('#ff5a3a', 2.5), (0, 0, 0), parent=ROOT, ink=0, shadow=False, share='csring') for _ in range(4)]
MOONC = bpy.data.lights.new('cmoonl', 'SPOT'); MOONC.energy = 30000; MOONC.color = (0.55, 0.68, 1.0); MOONC.spot_size = math.radians(80); MOONC.spot_blend = 0.6; MOONC.shadow_soft_size = 0.5
_cm = bpy.data.objects.new('cmoonl', MOONC); S.collection.objects.link(_cm); _cm.parent = CG; _cm.location = (-8, 26, -18)
_cmt = bpy.data.objects.new('cmoont', None); S.collection.objects.link(_cmt); _cmt.parent = CG; _cmt.location = (1, 0, 0)
_c = _cm.constraints.new('TRACK_TO'); _c.target = _cmt; _c.track_axis = 'TRACK_NEGATIVE_Z'; _c.up_axis = 'UP_Y'
CAMPL = [lamp(CG, -2, 9.0, 6.0, 900, (0.55, 0.65, 1.0), 4.0), lamp(CG, 6, 7.0, -3.0, 700, (0.6, 0.7, 1.0), 4.0), lamp(CG, -6, 10.0, -6.0, 900, (0.5, 0.6, 1.0), 5.0),
         lamp(CG, 2, 3.0, 2.0, 160, (0.6, 0.7, 1.0), 3.0)]
GLOWL = lamp(ROOT, 0, -50, 0, 0, (1.0, 0.25, 0.15), 1.5)   # red light from Siren Head's horns (placed per frame)
def anim_camp(f):
    t = f / 30.0
    tb = FXS.get('tbreak') or [0, 0, 0]
    for i, TP in enumerate(TBRK):
        a_ = tb[i] if i < len(tb) else 0; TP.rotation_euler = (0, 0, math.radians(-a_))
    for o_, ph in zip(RIPC, RIPPH):
        u = (t * 0.6 + ph) % 1.0; s_ = 0.2 + 1.4 * u; o_.scale = (s_, s_, 1); o_.hide_render = u > 0.9
    for o_, (x_, y_, z_, ph) in zip(FFLY, FFP):
        o_.location = (x_ + 0.4 * math.sin(t * 0.7 + ph), y_ + 0.25 * math.sin(t * 1.3 + ph * 2), z_ + 0.4 * math.cos(t * 0.6 + ph)); o_.hide_render = (math.sin(t * 2.1 + ph * 3) < -0.3)
    cs = FXS.get('csiren', 0.0); CSH.rotation_euler = (0, t * 3.0 * (cs > 0), 0.03 * cs * math.sin(t * 60))
    rd = FXS.get('radio', 0.0); RDIAL.hide_render = rd < 0.05; RADL.data.energy = 40 * rd * (0.7 + 0.3 * math.sin(t * 23))
    gl = FXS.get('glass')
    for o_ in PANES: o_.hide_render = gl is not None
    if gl is not None:
        g_t = gl['t']
        for k, o_ in enumerate(SHARDS):
            src = gl['src'][k % len(gl['src'])]; rr = _cr.Random(900 + k)
            v = (rr.uniform(-1.2, 1.2), rr.uniform(1.0, 3.2), rr.uniform(-1.2, 1.2)); tt = g_t * (0.8 + 0.4 * rr.random())
            y_ = src[1] + v[1] * tt - 4.9 * tt * tt
            o_.hide_render = y_ < 0.01 or g_t > 2.5
            o_.location = (src[0] + v[0] * tt * 2.2, max(0.01, y_), src[2] + v[2] * tt * 2.2); o_.rotation_euler = (tt * 9 + k, tt * 7, k)
    else:
        for o_ in SHARDS: o_.hide_render = True
    sp = FXS.get('splash')
    if sp:
        s_t = sp['t']; p = sp['pos']
        for k, o_ in enumerate(SPL):
            rr = _cr.Random(700 + k); a_ = rr.uniform(0, math.tau); r0 = rr.uniform(0.5, 4.5) * sp.get('w', 1.0)
            vy = rr.uniform(5, 11); y_ = vy * s_t - 4.9 * s_t * s_t; o_.hide_render = y_ < -0.1 or s_t > 3.0
            sz = rr.uniform(0.25, 0.6) * (1 + s_t)
            o_.location = (p[0] + math.cos(a_) * r0 * (1 + s_t * 0.6) * (1 if k % 2 else 0.6), max(-0.1, y_), p[2] + math.sin(a_) * r0 * 0.6 * (1 + s_t * 0.6)); o_.scale = (sz, sz * 1.3, sz)
        for k, o_ in enumerate(SPLR):
            u = s_t * 0.8 - k * 0.3; o_.hide_render = not (0 < u < 2.5); s2 = 1 + 7 * max(0, u); o_.location = (p[0], -0.08, p[2]); o_.scale = (s2 * 1.4, s2, 1)
    else:
        for o_ in SPL + SPLR: o_.hide_render = True
    zp = FXS.get('zap'); run_sparks(ZAP, tuple(zp) if zp else (0, -50, 0), f, zp is not None, 0.5, 0.04, 0.08)
    sr = FXS.get('srings')
    for k, o_ in enumerate(SRING):
        if not sr: o_.hide_render = True; continue
        u = ((t * 1.6 + k / len(SRING)) % 1.0); o_.hide_render = False; c_ = sr['pos']; d_ = sr['dir']
        o_.location = (c_[0] + d_[0] * u * 6, c_[1] + d_[1] * u * 6, c_[2] + d_[2] * u * 6); s2 = 0.5 + 3.5 * u; o_.scale = (s2, s2, s2)
        o_.rotation_mode = 'QUATERNION'; o_.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(d_))
    gp = FXS.get('glow')
    if gp: GLOWL.location = tuple(gp['pos']); GLOWL.data.energy = gp['e']
    else: GLOWL.data.energy = 0
    bl = FXS.get('blood')
    if bl: _flyers(BDROP, bl['pos'], bl['t'], 11 + int(bl.get('seed', 0)), bl.get('spd', 2.4), 6.0, tuple(bl.get('out', (0, 0, 0))))
    else:
        for o_ in BDROP: o_.hide_render = True
    anim_pool(f)
ANIM['camp'] = anim_camp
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
for tx, w, h in tuple((n_, 1.0, 1.0) for n_ in ('fx_burst', 'fx_smash', 'fx_crash', 'fx_slam', 'fx_crunch', 'fx_rip', 'fx_scream', 'fx_slash', 'fx_bam', 'fx_thud', 'fx_crack', 'fx_whack',
                 'fx_kaboom', 'fx_squelch', 'fx_kick', 'fx_qmark', 'fx_smear', 'fx_stab', 'fx_shnk', 'fx_giggle', 'fx_fwoosh', 'fx_grab', 'fx_shlick', 'fx_whump', 'fx_slice', 'fx_catch', 'fx_chop', 'fx_squish', 'fx_wham', 'fx_snap', 'fx_static', 'fx_hack', 'fx_eee', 'fx_splash', 'fx_zap', 'fx_stomp', 'fx_wail', 'fx_land')) + (('name_jason', 1.6, 0.4), ('name_shy', 1.6, 0.4), ('name_jeff', 1.6, 0.4), ('name_siren', 1.6, 0.4), ('tag_help', 1.6, 0.4), ('tag_40ft', 1.0, 0.5), ('tag_vs', 1.0, 0.5), ('tag_x6', 1.0, 0.5), ('tag_sleep', 1.6, 0.4), ('tag_cantdie', 1.5, 0.5), ('tag_dontlook', 1.5, 0.5),
                 ('tag_time', 1.5, 0.5), ('winner', 1.0, 0.5), ('clock307', 1.0, 0.5), ('phone_load', 0.5625, 1.0), ('phone_face', 0.5625, 1.0), ('fx_bloodscreen', 0.5625, 1.0), ('black', 1.0, 1.0), ('black2', 1.0, 1.0)):
    G = grp('card_' + tx, (0, 0, 0)); obj('cardp_' + tx, g_plane(w, h), mat_tex(tx, alpha=tx not in ('black', 'black2', 'clock307', 'phone_load', 'phone_face'), unlit=True), (0, 0, 0), parent=G, ink=0, shadow=False); HCARDS[tx] = G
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
SET_HAZE = {'stage': (0.012, '#3a2a6a'), 'house': (0.006, '#7f9cff'), 'lake': (0.012, '#6f8cff')}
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
