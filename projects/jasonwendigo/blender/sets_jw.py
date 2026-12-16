# Jason vs the Wendigo sets (passed to blender/build.py with --sets).
# Set X offsets: reel -120, stage 0, cabin ('house') 120.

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
for key, x_, k_, gl in (('R', -1.05, 'wendigo', 'glowR'), ('B', 1.05, 'jason', 'glowB')):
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
reel('T', 1.32 + RR, 1, '#ff3b3b', ['wendigo', 'rake', 'slender', 'scp173', 'momo', 'hatman'])
reel('B', -1.32 - RR, -1, '#3fa8ff', ['jason', 'jeff', 'eyeless', 'ljack', 'toby', 'mary'])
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

# ================================================================== THE CABIN ('house': cabin x -3..3, z -3..3, ceiling 3.4) ==================================================================
# Back wall z=-3: window x -1.0..0.4 (y 1.0..2.2) onto the lake; stone fireplace at x 1.75.
# Left wall: the bed (kid). Right wall x=3: door z -0.5..0.5; breakable log panel z 1.0..2.2 (Jason goes through it); outside x 3..10.
SET_X['house'] = 120; HS = grp('set_house', (120, 0, 0)); SETS['house'] = HS
SET_LOOK['house'] = ('#060a16', 0.25, 0.16, (0.5, 0.6, 1.0))
CH = 3.4
BOARDS = mat_tex('boards', rep=(4, 4))
obj('hfloor', g_plane(6.2, 7), BOARDS, (0, 0.001, 0.5), (-P2, 0, 0), HS, ink=0)
LOGS = mat_tex('logs', rep=(3, 2))
for (x0, x1, y0, y1) in ((-3.1, -1.0, 0, CH), (0.4, 3.1, 0, CH), (-1.0, 0.4, 0, 1.0), (-1.0, 0.4, 2.2, CH)):
    obj('hwB', g_box(x1 - x0, y1 - y0, 0.2), LOGS, ((x0 + x1) / 2, (y0 + y1) / 2, -3.1), parent=HS, ink=0.004)
obj('hwL', g_box(0.2, CH, 7), LOGS, (-3.1, CH / 2, 0.5), parent=HS, ink=0.004)
obj('hwF', g_box(6.4, CH, 0.2), LOGS, (0, CH / 2, 3.1), parent=HS, ink=0.004)   # front wall (camera side): closes the room for reverse angles
for (z0, z1, y0, y1) in ((-3.1, -0.5, 0, CH), (0.5, 1.0, 0, CH), (2.2, 4.0, 0, CH), (-0.5, 0.5, 2.2, CH), (1.0, 2.2, 2.4, CH)):
    obj('hwR', g_box(0.2, y1 - y0, z1 - z0), LOGS, (3.1, (y0 + y1) / 2, (z0 + z1) / 2), parent=HS, ink=0.004)
# breakable panel: 5 stacked logs filling z 1.0..2.2, y 0..2.4; after the break they fly outward (+x)
PANEL = []
for k in range(6):
    PANEL.append(obj('hpanel', g_cyl(0.2, 0.2, 1.2, 12), mat_toon('#6a4428', 0.9, 0.03), (3.08, 0.2 + k * 0.4, 1.6), (P2, 0, 0), HS, ink=0.005, smooth=True))
HOLE = obj('hhole', beams([((3.0, 0, 1.0), (3.0, 2.4, 1.0)), ((3.0, 0, 2.2), (3.0, 2.4, 2.2)), ((3.0, 2.4, 1.0), (3.0, 2.4, 2.2))], 0.07), mat_toon('#d8b48a', 0.9, 0.0), parent=HS, ink=0.004)
HOLE.hide_render = True
SPLINT = []
for k in range(14):
    SPLINT.append(obj('fx_splint', g_box(0.05, 0.05, 0.28 + 0.1 * (k % 3)), mat_toon('#7a5030', 0.9, 0.03), parent=HS, ink=0.003, shadow=False))
obj('NOCEILh', g_plane(6.4, 7.2), mat_toon('#1a120c', 0.9, 0.0), (0, CH, 0.5), (P2, 0, 0), HS, ink=0, shadow=False)
for z_ in (-1.8, -0.2, 1.4):
    obj('hbeam', g_box(6.2, 0.22, 0.24), mat_toon('#3a2616', 0.9, 0.03), (0, CH - 0.15, z_), parent=HS, ink=0.006, share='hbeam')
WF = mat_toon('#8a6038', 0.6, 0.1)
obj('hdframe', beams([((3.0, 0, -0.52), (3.0, 2.22, -0.52)), ((3.0, 0, 0.52), (3.0, 2.22, 0.52)), ((3.0, 2.22, -0.52), (3.0, 2.22, 0.52))], 0.06), WF, parent=HS, ink=0.004)
DOOR = grp('hdoor', (2.98, 0, -0.5), parent=HS)
obj('hdoorp', g_rbox(0.07, 2.15, 0.98, 0.02, 2), mat_toon('#5a3a22', 0.8, 0.05), (0, 1.08, 0.49), parent=DOOR, ink=0.005)
for y_ in (0.5, 1.1, 1.7): obj('hdoorz', g_box(0.08, 0.1, 0.9), mat_toon('#3a2616'), (-0.01, y_, 0.49), parent=DOOR, ink=0.003, share='hdoorz')
obj('hknob', g_sphere(0.04, 10, 8), mat_toon('#2a2a2a', 0.3, 0.6), (-0.07, 1.0, 0.85), parent=DOOR, ink=0.002, smooth=True)
obj('hwinframe', beams([((-1.0, 1.0, -2.98), (0.4, 1.0, -2.98)), ((-1.0, 2.2, -2.98), (0.4, 2.2, -2.98)), ((-1.0, 1.0, -2.98), (-1.0, 2.2, -2.98)), ((0.4, 1.0, -2.98), (0.4, 2.2, -2.98))], 0.05), WF, parent=HS, ink=0.004)
obj('hsky', g_plane(9, 4.5), mat_tex('lake', unlit=True), (-0.3, 1.5, -6.0), parent=HS, ink=0)
CURT = []
for s_, x_ in ((-1, -1.15), (1, 0.55)): CURT.append(obj('hcurt', g_rbox(0.34, 1.5, 0.06, 0.02, 1), mat_toon('#6a2a1e', 0.8, 0.05), (x_, 1.75, -2.9), parent=HS, ink=0.004))
# the bed (left wall): log frame, plaid quilt; the kid lies in it
BED = grp('hbed', (-2.3, 0, -1.4), parent=HS)
BW = mat_toon('#6a4428', 0.85, 0.05)
for sx in (-0.52, 0.52):
    for sz in (-0.98, 0.98): obj('hbleg', g_cyl(0.06, 0.06, 0.55, 10), BW, (sx, 0.27, sz), parent=BED, ink=0.003, share='hbleg')
obj('hbframe', g_rbox(1.16, 0.14, 2.06, 0.03, 2), BW, (0, 0.55, 0), parent=BED, ink=0.006)
BMAT = grp('hbmatg', (0, 0, 0), parent=BED)
obj('hbmat', g_rbox(1.08, 0.18, 1.98, 0.06, 2), mat_toon('#e8e0cc'), (0, 0.71, 0), parent=BMAT, ink=0.005)
obj('hbpil', g_rbox(0.7, 0.16, 0.36, 0.07, 2), mat_toon('#f4efe6'), (0, 0.86, -0.76), parent=BMAT, ink=0.004)
QUILT = grp('hquilt', (0, 0, 0), parent=BMAT)
PL = mat_tex('plaid', rep=(2, 2))
obj('hbq', g_rbox(1.18, 0.1, 1.45, 0.04, 2), PL, (0, 0.84, 0.27), parent=QUILT, ink=0.005)
for x_ in (-0.6, 0.6): obj('hbqside', g_box(0.03, 0.3, 1.45), PL, (x_, 0.71, 0.27), parent=QUILT, ink=0.003, share='hbqside')
obj('hbqfoot', g_box(1.23, 0.3, 0.03), PL, (0, 0.71, 1.0), parent=QUILT, ink=0.003)
BHEAD = grp('hbheadg', (0, 0.0, -1.06), parent=BED); obj('hbhead', g_rbox(1.16, 1.15, 0.12, 0.05, 2), BW, (0, 0.58, 0), parent=BHEAD, ink=0.006)
BFOOT = grp('hbfootg', (0, 0.0, 1.06), parent=BED); obj('hbfoot', g_rbox(1.16, 0.75, 0.12, 0.05, 2), BW, (0, 0.38, 0), parent=BFOOT, ink=0.006)
obj('hunder', g_plane(1.0, 1.9), mat_toon('#05050a', 0.9, 0.0), (0, 0.004, 0), (-P2, 0, 0), BED, ink=0, shadow=False)
# nightstand + 2:13 clock + oil lantern
NS = grp('hstand', (-1.35, 0, -2.7), parent=HS)
obj('hnst', g_rbox(0.5, 0.6, 0.42, 0.03, 2), mat_toon('#7a5030'), (0, 0.3, 0), parent=NS, ink=0.005)
CLOCK = grp('hclock', (0.0, 0.68, 0.05), (-0.15, 0.25, 0), NS)
obj('hclkb', g_rbox(0.3, 0.16, 0.12, 0.03, 2), mat_toon('#222230'), (0, 0, 0), parent=CLOCK, ink=0.004)
obj('hclkf', g_plane(0.26, 0.13), mat_tex('clock307', unlit=True), (0, 0, 0.062), parent=CLOCK, ink=0, shadow=False)
CLKL = bpy.data.lights.new('clkl', 'POINT'); CLKL.energy = 4.0; CLKL.color = (1.0, 0.15, 0.1); CLKL.shadow_soft_size = 0.05
_cl = bpy.data.objects.new('clkl', CLKL); S.collection.objects.link(_cl); _cl.parent = CLOCK; _cl.location = (0, 0.05, 0.25)
# fireplace: fieldstone box + chimney, a firebox opening, flames + embers, a mantle with a lantern
ST = mat_tex('stone', rep=(1.5, 1.5))
FP = grp('hfire', (1.75, 0, -2.72), parent=HS)
for (x0, x1, y0, y1) in ((-0.75, -0.4, 0, 1.2), (0.4, 0.75, 0, 1.2), (-0.4, 0.4, 0.8, 1.2)):
    obj('hfst', g_box(x1 - x0, y1 - y0, 0.6), ST, ((x0 + x1) / 2, (y0 + y1) / 2, 0), parent=FP, ink=0.006)
obj('hfback', g_box(0.8, 0.8, 0.1), mat_toon('#0e0a08', 0.9, 0.0), (0, 0.4, -0.22), parent=FP, ink=0)
obj('hfhearth', g_box(1.7, 0.1, 0.9), ST, (0, 0.05, 0.15), parent=FP, ink=0.005)
obj('hfchim', g_box(1.0, CH - 1.2, 0.5), ST, (0, 1.2 + (CH - 1.2) / 2, -0.05), parent=FP, ink=0.006)
obj('hfmantle', g_box(1.8, 0.1, 0.4), mat_toon('#3a2616'), (0, 1.25, 0.12), parent=FP, ink=0.005)
FLAMES = []
for k in range(5):
    FLAMES.append(obj('hflame', g_cone(0.09 + 0.02 * (k % 2), 0.38, 8), mat_emit(['#ffb21f', '#ff6a1f', '#ffd84a'][k % 3], 4.5), ((k - 2) * 0.11, 0.3, -0.05), parent=FP, ink=0, shadow=False))
for k in range(3): obj('hflog', g_cyl(0.06, 0.06, 0.6, 10), mat_toon('#2a1a10'), (0, 0.14 + 0.07 * (k % 2), -0.05 + (k - 1) * 0.08), (0, 0, P2), FP, ink=0.004)
FIREL = lamp(FP, 0, 0.5, 0.6, 140, (1.0, 0.55, 0.2), 0.3)
LANT = grp('hlant', (0.45, 1.3, 0.12), parent=FP)
obj('hlantb', g_cyl(0.07, 0.08, 0.2, 12), mat_toon('#e8c070', 0.3, 0.2, emit='#ffd27a', emit_s=1.5), (0, 0.12, 0), parent=LANT, ink=0.004)
obj('hlantt', g_cone(0.08, 0.08, 12), mat_toon('#2a2a2a'), (0, 0.26, 0), parent=LANT, ink=0.003)
SPK = spark_pool(None, 24, '#ffcf5a', 6)
for _o in SPK: _o.hide_render = True
# table + chair + axe on the wall + antlers trophy over the window (irony)
TB = grp('htable', (-1.0, 0, 1.9), parent=HS)
obj('htt', g_rbox(1.1, 0.07, 0.7, 0.02, 1), mat_toon('#7a5030'), (0, 0.75, 0), parent=TB, ink=0.005)
for sx in (-0.48, 0.48):
    for sz in (-0.28, 0.28): obj('htl', g_box(0.07, 0.74, 0.07), mat_toon('#5a3a22'), (sx, 0.37, sz), parent=TB, ink=0.003, share='htl')
obj('htmug', g_cyl(0.05, 0.05, 0.1, 12), mat_toon('#c9d4dc'), (0.2, 0.84, 0.05), parent=TB, ink=0.003)
obj('htcan', g_cyl(0.03, 0.03, 0.14, 10), mat_toon('#f2ead2', emit='#f2ead2', emit_s=0.2), (-0.25, 0.86, -0.1), parent=TB, ink=0.003)
obj('htcanf', g_cone(0.02, 0.05, 8), mat_emit('#ffd27a', 5), (-0.25, 0.96, -0.1), parent=TB, ink=0, shadow=False)
CANL = lamp(TB, -0.25, 1.05, -0.1, 18, (1.0, 0.75, 0.4), 0.1)
CHR = grp('hchair', (-1.75, 0, 1.75), (0, 1.2, 0), HS)
obj('hchs', g_box(0.45, 0.05, 0.45), mat_toon('#6a4428'), (0, 0.45, 0), parent=CHR, ink=0.004)
obj('hchb', g_box(0.45, 0.5, 0.05), mat_toon('#6a4428'), (0, 0.72, -0.2), parent=CHR, ink=0.004)
for sx in (-0.2, 0.2):
    for sz in (-0.2, 0.2): obj('hchl', g_box(0.04, 0.45, 0.04), mat_toon('#5a3a22'), (sx, 0.22, sz), parent=CHR, ink=0.002, share='hchl')
AX = grp('haxe', (-2.99, 1.7, 1.4), (0, P2, 0.5), HS)
obj('haxeh', g_box(0.04, 0.8, 0.04), mat_toon('#8a6038'), (0, 0, 0), parent=AX, ink=0.003)
obj('haxeb', g_box(0.02, 0.18, 0.22), mat_toon('#a8acb0', 0.3, 0.6), (0, 0.35, 0.1), parent=AX, ink=0.003)
obj('hrug', g_cyl(1.0, 1.0, 0.012, 40), mat_tex('rug'), (0.3, 0.006, -0.3), parent=HS, ink=0)
obj('hclaw1', g_plane(0.6, 0.6), mat_tex('claws', alpha=True), (-0.5, CH - 0.01, -1.2), (P2, 0, 0.6), HS, ink=0, shadow=False)
obj('hclaw2', g_plane(0.5, 0.5), mat_tex('claws', alpha=True), (0.6, CH - 0.01, -0.4), (P2, 0, -0.4), HS, ink=0, shadow=False)
for x_, sc_ in ((-2.7, 1), (2.7, -1)):
    cw = obj('hweb', g_plane(0.62, 0.62), mat_tex('cobweb', alpha=True, unlit=True), (x_, CH - 0.32, -2.98), parent=HS, ink=0, shadow=False); cw.scale = (sc_, 1, 1)
# moonlight through the window
MOON = bpy.data.lights.new('moonspot', 'SPOT'); MOON.energy = 1300; MOON.color = (0.55, 0.68, 1.0); MOON.spot_size = math.radians(38); MOON.spot_blend = 0.25; MOON.shadow_soft_size = 0.05
_mo = bpy.data.objects.new('moonspot', MOON); S.collection.objects.link(_mo); _mo.parent = HS; _mo.location = (-0.15, 2.9, -4.4)
_mo.rotation_mode = 'QUATERNION'; _mo.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(Vector((-0.45, -2.9, 4.2)).normalized())
# outside (beyond the right wall): dark grass, pines, the lake glow
obj('hhfloor', g_plane(9, 10), mat_tex('grass', rep=(3, 3)), (7.6, 0.0, 0.5), (-P2, 0, 0), HS, ink=0)
for k, (x_, z_, h_) in enumerate(((5.5, -2.5, 4.0), (6.8, 1.0, 5.0), (5.0, 3.6, 3.6), (8.5, -1.0, 5.4), (8.0, 3.0, 4.4), (10.0, 1.5, 5.0))):
    T_ = grp('hpine', (x_, 0, z_), parent=HS)
    obj('hptr', g_cyl(0.1, 0.14, 1.0, 8), mat_toon('#1c120c'), (0, 0.5, 0), parent=T_, ink=0.004)
    for j in range(4): obj('hpcone', g_cone(1.1 - j * 0.22, h_ * 0.35, 9), mat_toon('#0c1a14', 0.9, 0.02), (0, 0.8 + j * h_ * 0.18, 0), parent=T_, ink=0.005)
obj('hhwin', g_plane(14, 6), mat_tex('lake', unlit=True), (12.5, 2.5, 0.5), (0, -P2, 0), HS, ink=0)
HOUSEL = [lamp(HS, -0.3, 1.8, -2.4, 55, (0.5, 0.6, 1.0), 1.0), lamp(HS, 0.5, 3.0, 1.5, 22, (0.55, 0.62, 1.0), 1.5), _mo,
          lamp(HS, 6.0, 3.0, 1.5, 60, (0.5, 0.6, 1.0), 2.0)]
# window glass: two hinged sashes that blow inward when the Wendigo crashes through
SASH = []; SGL = []
_gm = mat_fade('#33465e')
try: set_alpha(_gm, 0.07)
except Exception: pass
for hx, sg_ in ((-1.0, 1), (0.4, -1)):
    G = grp('hsash', (hx, 1.6, -2.99), parent=HS)
    obj('hsashf', beams([((0, -0.58, 0), (sg_ * 0.68, -0.58, 0)), ((0, 0.58, 0), (sg_ * 0.68, 0.58, 0)), ((sg_ * 0.68, -0.58, 0), (sg_ * 0.68, 0.58, 0)), ((sg_ * 0.34, -0.58, 0), (sg_ * 0.34, 0.58, 0))], 0.025), WF, parent=G, ink=0.003)
    SGL.append(obj('hsashg', g_plane(0.68, 1.16), _gm, (sg_ * 0.34, 0, 0), parent=G, ink=0, shadow=False)); SASH.append((G, sg_))
SHARDS = []
for k in range(18):
    bm = bmesh.new(); r_ = 0.05 + 0.05 * ((k * 37) % 5) / 5
    vs = [bm.verts.new((r_ * math.cos(a_), r_ * math.sin(a_), 0)) for a_ in (0.3 + k, 2.4 + k * 0.7, 4.4 + k * 0.3)]; bm.faces.new(vs)
    SHARDS.append(obj('fx_shard', bm, mat_toon('#bcd8f2', 0.1, 0.9, emit='#9fc4e8', emit_s=0.6), parent=HS, ink=0.002, shadow=False))
# frost + dead leaves pool (pours out of the Wendigo halves) and a cold light
POUR = []
LEAFM = [mat_toon(c, 0.9, 0.02) for c in ('#8a4a1a', '#a8661e', '#5a3a1a', '#b8862a')]
FRM = mat_toon('#e4f6ff', 0.3, 0.4, emit='#bfeaff', emit_s=1.6)
for k in range(60):
    if k % 2: o_ = obj('fx_leaf', g_plane(0.07, 0.045), LEAFM[k % 4], parent=ROOT, ink=0.002, shadow=False)
    else: o_ = obj('fx_frost', g_octa(0.025), FRM, parent=ROOT, ink=0, shadow=False)
    o_.hide_render = True; POUR.append(o_)
PRL = bpy.data.lights.new('prl', 'POINT'); PRL.color = (0.7, 0.9, 1.0); PRL.shadow_soft_size = 0.3; PRL.energy = 0
PRLO = bpy.data.objects.new('prl', PRL); S.collection.objects.link(PRLO); PRLO.parent = ROOT
# the hockey mask as a loose prop (in the Wendigo's claw / on the floor / in Jason's hand)
WMASK = grp('wmask', parent=ROOT)
obj('wmaskb', g_sphere(1.0, 20, 14), mat_toon('#ece6d6', 0.6, 0.1, emit='#ece6d6', emit_s=0.3), (0, 0, 0), parent=WMASK, ink=0.006, smooth=True).scale = (0.155, 0.195, 0.07)
for sx in (-1, 1): obj('wmaske', g_sphere(0.028, 10, 8), mat_toon('#0c080c'), (sx * 0.06, 0.03, 0.06), parent=WMASK, ink=0)
obj('wmaskr', g_cone(0.03, 0.04, 3), mat_toon('#c42228'), (0, 0.12, 0.065), (P2, 0, math.pi), WMASK, ink=0)
WMASK.hide_render = True
for c_ in WMASK.children: c_.hide_render = True
def _flyers(pool, c, t, seed, spd=2.2, g=4.5, out=(0, 0, 1)):
    for k, o_ in enumerate(pool):
        if t < 0 or t > 1.6: o_.hide_render = True; continue
        o_.hide_render = False; h = (k * 97 + seed) % 360; e = ((k * 53 + seed) % 70) - 20
        v = (spd * math.cos(math.radians(h)) * 0.6 + out[0] * spd, spd * math.sin(math.radians(e)) * 0.8 + 0.6, spd * math.sin(math.radians(h)) * 0.6 + out[2] * spd)
        y = c[1] + v[1] * t - 0.5 * g * t * t
        if y < 0.03: y = 0.03
        o_.location = (c[0] + v[0] * t, y, c[2] + v[2] * t); o_.rotation_euler = (t * (3 + k), t * (2 + k % 3), t * 5)
HBASE = {}
def anim_house(f):
    t = f / 30.0
    d_ = FXS.get('door', 0.0); DOOR.rotation_euler = (0, 0, math.radians(88 * min(1.0, d_)))   # kicked off its hinges: slams flat onto the floor
    HALLD_e = 0
    # wall break: the panel logs fly out into the yard (+x) and tumble; the hole frame appears
    wb2 = FXS.get('wallbreak', -1.0)
    HOLE.hide_render = wb2 < 0
    for k, o_ in enumerate(PANEL):
        if wb2 < 0: o_.location = (3.08, 0.2 + k * 0.4, 1.6); o_.rotation_euler = (P2, 0, 0); o_.hide_render = False; continue
        tt = min(wb2, 1.2); vx = 3.0 + 0.6 * k; vy = 1.2 + 0.4 * ((k * 3) % 4)
        y = 0.2 + k * 0.4 + vy * tt - 4.9 * tt * tt
        if y < 0.2: y = 0.2
        o_.location = (3.08 + vx * tt, y, 1.6 + (k - 2.5) * 0.35 * tt); o_.rotation_euler = (P2 + tt * (2 + k), tt * 3, tt * (1 + k % 2))
    _flyers(SPLINT, (3.05, 1.2, 1.6), wb2, 7, 2.4, 6.0, (1.0, 0, 0)) if wb2 >= 0 else [setattr(o_, 'hide_render', True) for o_ in SPLINT]
    # dark (silence beat)
    dk = FXS.get('dark', 0.0)
    if not HBASE: HBASE.update({id(L_): L_.data.energy for L_ in HOUSEL}); HBASE['clk'] = CLKL.energy
    for L_ in HOUSEL: L_.data.energy = HBASE[id(L_)] * (1 - 0.85 * dk)
    CLKL.energy = HBASE['clk'] * (1 - dk)
    bg.inputs[1].default_value = 0.25 * (1 - 0.9 * dk); sun.data.energy = 0.16 * (1 - 0.92 * dk); fill.data.energy = 170 * (1 - 0.95 * dk)
    # fire: flicker; a flare when the skull hits it
    fl = FXS.get('flare', 0.0)
    FIREL.data.energy = (140 + 40 * math.sin(f * 0.9) * math.sin(f * 0.37) + 900 * fl) * (1 - 0.6 * dk)
    for k, o_ in enumerate(FLAMES):
        s_ = 1.0 + 0.25 * math.sin(f * (0.7 + 0.13 * k) + k) + 1.6 * fl; o_.scale = (1 + 0.4 * fl, s_, 1 + 0.4 * fl)
    sp = FXS.get('sparks'); run_sparks(SPK, (120 + 1.75, 0.6, -2.4) if sp else (0, -9, 0), f, sp is not None, rad=0.9 * (sp or 0.5), size=0.035, sp=0.07)
    CANL.data.energy = 18 * (1 - 0.7 * dk)
    # window blast
    wb = FXS.get('wbreak', -1.0)
    for g_ in SGL: g_.hide_render = wb >= 0
    for k_, (G, sg_) in enumerate(SASH):
        th = 0.0
        if wb >= 0: th = math.radians(-82) * (1 - math.exp(-wb * 5.5) * math.cos(wb * (11 + 2 * k_)))
        G.rotation_euler = (0, sg_ * th, 0)
    for k_, c_ in enumerate(CURT):
        c_.rotation_euler = (math.radians(35 * math.exp(-wb * 1.2) * abs(math.sin(wb * 6 + k_)) if wb >= 0 else 0), 0, 0)
    if wb >= 0: _flyers(SHARDS, (-0.3, 1.6, -2.95), wb, 29, 2.4, 5.0, (0, 0, 0.9))
    else:
        for o_ in SHARDS: o_.hide_render = True
    _nc = bpy.data.objects.get('NOCEILh')
    if _nc: _nc.hide_render = False
    # frost + leaves pouring from the cut
    pr = FXS.get('pour')
    if pr:
        srcs = pr['pos']; amt = pr.get('amt', 1.0); n_ = int(len(POUR) * amt)
        for k, o_ in enumerate(POUR):
            if k >= n_: o_.hide_render = True; continue
            o_.hide_render = False; ph = ((f * 0.04 + k * 0.6180339) % 1.0); src = srcs[k % len(srcs)]
            sd = (k * 0.7548776) % 1.0
            o_.location = (src[0] + 0.35 * (sd - 0.5) * (0.3 + ph) + 0.06 * math.sin(f * 0.2 + k), max(0.02, src[1] - 1.3 * ph * ph + 0.1 * ph), src[2] + 0.35 * (((k * 0.5698) % 1.0) - 0.5) * (0.3 + ph))
            o_.rotation_euler = (f * 0.15 + k, k * 0.7, f * 0.11 + k); sc_ = 0.7 + 0.8 * ((k * 0.39) % 1.0); o_.scale = (sc_, sc_, sc_)
        PRLO.location = tuple(srcs[0]); PRL.energy = 70 * amt * (0.85 + 0.15 * math.sin(f * 1.3))
    else:
        PRL.energy = 0
        for o_ in POUR: o_.hide_render = True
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
for tx, w, h in (('fx_burst', 1.0, 1.0), ('fx_bonk', 1.0, 1.0), ('fx_pow', 1.0, 1.0), ('fx_smash', 1.0, 1.0), ('fx_crash', 1.0, 1.0), ('fx_splat', 1.0, 1.0), ('fx_smear', 1.0, 1.0), ('fx_slam', 1.0, 1.0), ('fx_crunch', 1.0, 1.0), ('fx_chomp', 1.0, 1.0), ('fx_rip', 1.0, 1.0), ('fx_zap', 1.0, 1.0), ('fx_scream', 1.0, 1.0), ('name_wen', 1.6, 0.4), ('name_jason', 1.6, 0.4), ('fx_slash', 1.0, 1.0), ('fx_bam', 1.0, 1.0), ('fx_thud', 1.0, 1.0), ('tag_9ft', 1.5, 0.5), ('tag_11x', 1.5, 0.5), ('tag_mom', 1.5, 0.5), ('winner', 1.0, 0.5), ('clock307', 1.0, 0.5),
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
