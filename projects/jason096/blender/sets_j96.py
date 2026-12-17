# Jason vs SCP-096 sets (passed to blender/build.py with --sets).
# Set X offsets: reel -120, stage 0, shower block ('house') 120, camp 240.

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
# ================================================================== CAMP CRYSTAL LAKE AT NIGHT ('camp': x 240) ==================================================================
# Gravel path runs along z from +6 (near) to the shower block at z -11. Cabins: A (-4.6, z 1.5, door faces +x), B (-4.6, z -4), C (4.8, z -1.5, door faces -x).
# Sign at (2.4, z 4.6). Lake shore behind the shower block (z -18..), where 096 screams at (9, 0, -17).
SET_X['camp'] = 240; CG = grp('set_camp', (240, 0, 0)); SETS['camp'] = CG
SET_LOOK['camp'] = ('#0a1226', 0.35, 0.22, (0.55, 0.68, 1.0))
obj('cground', g_plane(60, 60), mat_tex('grass', rep=(14, 14)), (0, 0, -8), (-P2, 0, 0), CG, ink=0)
obj('cpath', g_plane(2.2, 20), mat_tex('gravel', rep=(1.5, 12)), (0, 0.006, -3.5), (-P2, 0, 0), CG, ink=0)
obj('cshore', g_plane(60, 4), mat_toon('#3a3428', 0.95, 0.0), (0, 0.004, -19.5), (-P2, 0, 0), CG, ink=0)
obj('cwater', g_plane(80, 40), mat_toon('#16284a', 0.08, 0.8, emit='#0e1c3a', emit_s=0.6), (0, -0.02, -41), (-P2, 0, 0), CG, ink=0)
obj('csky', g_plane(120, 40), mat_tex('nightsky', unlit=True), (0, 14, -60), parent=CG, ink=0)
obj('cmoon', g_sphere(2.6, 24, 16), mat_emit('#f2f4ff', 4.0), (-14, 22, -58), parent=CG, ink=0, shadow=False, smooth=True)
obj('cmoonr', g_plane(3.0, 18), mat_toon('#c9d6ff', 0.1, 0.5, emit='#a8b8ff', emit_s=1.4), (-14, 0.0, -32), (-P2, 0, 0), CG, ink=0, shadow=False)
LOGM = mat_tex('logs', rep=(1, 3)); ROOFM = mat_toon('#3a2a1e', 0.9, 0.05); WINM = mat_toon('#ffcf7a', 0.4, 0.1, emit='#ff9a3a', emit_s=1.2)
CDOORS = []
def _cabin(name, x, z, face):                         # face: +1 door on the +x side, -1 on the -x side
    C_ = grp(name, (x, 0, z), parent=CG)
    obj(name + 'w', g_box(3.0, 2.3, 3.6), LOGM, (0, 1.15, 0), parent=C_, ink=0.006)
    for s_ in (-1, 1):
        obj(name + 'r', g_box(2.0, 0.12, 4.0), ROOFM, (s_ * 0.8, 2.75, 0), (0, 0, -s_ * 0.62), C_, ink=0.006)
    obj(name + 'gab', g_box(0.12, 0.9, 3.4), LOGM, (0, 2.65, 0), parent=C_, ink=0.004)
    obj(name + 'chim', g_box(0.4, 1.2, 0.4), mat_tex('stone', rep=(0.5, 1)), (-face * 0.7, 3.0, -1.1), parent=C_, ink=0.005)
    obj(name + 'step', g_box(0.6, 0.18, 1.2), mat_toon('#5a3e26'), (face * 1.75, 0.09, 0.6), parent=C_, ink=0.004)
    obj(name + 'win', g_box(0.06, 0.6, 0.7), WINM if name != 'cabB' else mat_toon('#1a1e2a', 0.2, 0.5), (face * 1.51, 1.4, -0.9), parent=C_, ink=0.004)
    D_ = grp(name + 'door', (face * 1.52, 0, 0.15), parent=C_)
    obj(name + 'dp', g_box(0.07, 1.95, 0.9), mat_toon('#6a4426', 0.8, 0.05), (0, 0.98, face * 0.45), parent=D_, ink=0.005)
    obj(name + 'dk', g_sphere(0.04, 8, 6), mat_toon('#c9b070', 0.3, 0.6), (face * 0.06, 1.0, face * 0.8), parent=D_, ink=0.002)
    obj(name + 'dark', g_box(0.012, 1.93, 0.88), mat_emit('#0b0d12', 1.0), (face * 1.514, 0.98, 0.6), parent=C_, ink=0, shadow=False)
    lamp(C_, face * 1.9, 2.2, 0.6, 18 if name != 'cabB' else 0, (1.0, 0.75, 0.45), 0.2)
    CDOORS.append((D_, face))
    return C_
_cabin('cabA', -4.6, 1.5, 1); _cabin('cabB', -4.6, -4.0, 1); _cabin('cabC', 4.8, -1.5, -1)
# the shower block at the end of the path
SB = grp('cshowerb', (0, 0, -11.5), parent=CG)
obj('sbw', g_box(7.0, 3.2, 5.0), mat_tex('blocks', rep=(3, 1.5)), (0, 1.6, 0), parent=SB, ink=0.006)
obj('sbroof', g_box(7.4, 0.25, 5.4), mat_toon('#2a2c2e', 0.9, 0.05), (0, 3.3, 0), parent=SB, ink=0.006)
obj('sbdoor', g_box(1.0, 2.1, 0.06), mat_toon('#8a3a30', 0.7, 0.1), (0, 1.05, 2.52), parent=SB, ink=0.005)
obj('sbsign', g_box(1.6, 0.35, 0.05), mat_toon('#e8e4d0'), (0, 2.55, 2.53), parent=SB, ink=0.004)
for x_ in (-2.4, 2.4): obj('sbwin', g_box(0.9, 0.35, 0.05), mat_toon('#cfe8ff', 0.2, 0.3, emit='#9fd0ff', emit_s=1.3), (x_, 2.6, 2.53), parent=SB, ink=0.004, share='sbwin')
obj('sbbulb', g_sphere(0.09, 10, 8), mat_emit('#fff2c0', 6), (0, 2.95, 2.65), parent=SB, ink=0, shadow=False)
SBL = lamp(SB, 0, 2.7, 3.2, 90, (1.0, 0.85, 0.6), 0.3)
# camp sign on two posts
SIGN = grp('csign', (2.6, 0, 4.4), parent=CG); SIGN.rotation_euler = (0, math.radians(-25), 0)
for x_ in (-1.0, 1.0): obj('csp', g_cyl(0.08, 0.09, 2.2, 8), mat_toon('#4a3220'), (x_, 1.1, 0), parent=SIGN, ink=0.004, share='csp')
obj('csb', g_box(2.4, 0.8, 0.08), mat_toon('#5e3c22', 0.8, 0.05), (0, 1.75, 0.03), parent=SIGN, ink=0.005)
obj('csbt', g_plane(2.3, 0.72), mat_tex('campsign'), (0, 1.75, 0.075), parent=SIGN, ink=0)
# lamp posts along the path
for z_ in (2.5, -5.5):
    obj('clp', g_cyl(0.05, 0.06, 3.0, 8), mat_toon('#2a2a2a'), (-1.6, 1.5, z_), parent=CG, ink=0.004, share='clp')
    obj('clh', g_cone(0.22, 0.2, 10), mat_toon('#2a2a2a'), (-1.45, 3.0, z_), parent=CG, ink=0.003, share='clh')
    obj('clb', g_sphere(0.07, 8, 6), mat_emit('#fff0c0', 5), (-1.45, 2.9, z_), parent=CG, ink=0, shadow=False, share='clb')
    lamp(CG, -1.3, 2.7, z_, 60, (1.0, 0.82, 0.55), 0.25)
# canoe + fire pit ring
obj('ccanoe', g_rbox(0.7, 0.3, 3.4, 0.15, 3), mat_toon('#b8402e', 0.6, 0.1), (3.0, 0.15, -16.5), (0, 0.4, 0.15), CG, ink=0.005)
for k in range(8):
    a_ = k * math.tau / 8; obj('cfpit', g_sphere(0.16, 8, 6), mat_toon('#6a6a66'), (2.4 + 0.6 * math.cos(a_), 0.08, 2.0 + 0.6 * math.sin(a_)), parent=CG, ink=0.003, share='cfpit')
# pines (many, dark), framing the camp and the shore
PINEM = mat_toon('#0b1913', 0.9, 0.02); TRKM = mat_toon('#1c120c')
for k in range(46):
    h_ = 4.0 + ((k * 37) % 23) / 6.0
    a_ = k * 2.39996; r_ = 9.0 + (k % 9) * 1.6
    x_ = r_ * math.cos(a_); z_ = -6 + r_ * 0.8 * math.sin(a_)
    if abs(x_) < 2.0 and z_ > -14: x_ += 4.0 if x_ >= 0 else -4.0
    if z_ < -18.5: z_ = -18.5 + ((k * 13) % 5) * 0.3 - 1.0 if x_ < 6 or x_ > 12 else -16.0
    if math.hypot(x_ - 9.0, z_ + 17.0) < 5.5 or (x_ > 3 and z_ < -9 and z_ > -16): continue
    T_ = grp('cpine', (x_, 0, z_), parent=CG)
    obj('cptr', g_cyl(0.12, 0.16, 1.2, 8), TRKM, (0, 0.6, 0), parent=T_, ink=0.004, share='cptr')
    for j in range(4): obj('cpcone', g_cone(1.3 - j * 0.25, h_ * 0.35, 9), PINEM, (0, 1.0 + j * h_ * 0.18, 0), parent=T_, ink=0.005, share='cpc%d_%d' % (j, int(h_ * 2)))
MOONL = bpy.data.lights.new('cmoonl', 'SPOT'); MOONL.energy = 14000; MOONL.color = (0.55, 0.68, 1.0); MOONL.spot_size = math.radians(60); MOONL.spot_blend = 0.6; MOONL.shadow_soft_size = 0.3
_cm = bpy.data.objects.new('cmoonl', MOONL); S.collection.objects.link(_cm); _cm.parent = CG; _cm.location = (-8, 18, -8)
_cmt = bpy.data.objects.new('cmoont', None); S.collection.objects.link(_cmt); _cmt.parent = CG; _cmt.location = (0, 0, -4)
_c = _cm.constraints.new('TRACK_TO'); _c.target = _cmt; _c.track_axis = 'TRACK_NEGATIVE_Z'; _c.up_axis = 'UP_Y'
def anim_camp(f):
    od = FXS.get('cdoor', {})
    for k, (D_, face) in enumerate(CDOORS):
        D_.rotation_euler = (0, math.radians(face * 95 * od.get(str(k), 0.0)), 0)
    SBL.data.energy = 90 * (0.75 + 0.25 * math.sin(f * 0.9)) * (0.2 if (f * 11) % 83 < 3 else 1.0)
ANIM['camp'] = anim_camp
lamp(CG, 9.0, 3.0, -14.0, 120, (0.6, 0.7, 1.0), 1.5)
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
                 'fx_kaboom', 'fx_squelch', 'fx_kick', 'fx_qmark', 'fx_smear')) + (('name_jason', 1.6, 0.4), ('name_shy', 1.6, 0.4), ('tag_cantdie', 1.5, 0.5), ('tag_dontlook', 1.5, 0.5),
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
