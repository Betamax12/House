# Side Door sets (passed to blender/build.py with --sets).
# Set X offsets: lobby 0, club 120.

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

# ================================================================== OAKMONT TOWER ENTRANCE ('lobby': sidewalk outside z>0, lobby inside z<0) ==================================================================
SET_X['lobby'] = 0; LB = grp('set_lobby', (0, 0, 0)); SETS['lobby'] = LB
SET_LOOK['lobby'] = ('#bfe0f5', 0.95, 2.6, (1.0, 0.95, 0.86))
BRONZE = mat_toon('#7a5a34', 0.35, 0.5); GLASS = mat_fade('#cfe8f5'); set_alpha(GLASS, 0.16)
GLASS2 = mat_fade('#bfe0f0'); set_alpha(GLASS2, 0.22)
# ---- outside: sidewalk, curb, street, skyline across the road
obj('walk', g_plane(24, 5.2), mat_tex('walk', rep=(10, 2)), (0, 0, 2.6), (-P2, 0, 0), LB, ink=0)
obj('curb', g_box(24, 0.14, 0.25), mat_toon('#b9b2a6'), (0, 0.07, 5.2), parent=LB, ink=0.004)
obj('road', g_plane(30, 12), mat_toon('#5d5a5e', 0.9), (0, -0.01, 11.2), (-P2, 0, 0), LB, ink=0)
for k in range(10): obj('dash', g_box(1.1, 0.012, 0.14), mat_toon('#f2d14a'), (-13 + k * 3, 0.0, 9.2), parent=LB, ink=0, share='dash')
obj('skyline', g_plane(46, 16), mat_tex('skyline', unlit=True), (0, 7.2, 19), (0, math.pi, 0), LB, ink=0)
obj('farwalk', g_box(30, 0.14, 2.0), mat_toon('#c9c1b4'), (0, 0.07, 17.6), parent=LB, ink=0.004)
# ---- facade (z = 0): stone band on top, glass storefront below, bronze mullions
FAC = mat_tex('facade', rep=(6, 1))
obj('facadeT', g_box(16, 1.8, 0.35), FAC, (0, 3.9, 0), parent=LB, ink=0.008)
obj('facadeL', g_box(0.6, 4.8, 0.4), FAC, (-7.7, 2.4, 0), parent=LB, ink=0.008)
obj('facadeR', g_box(0.6, 4.8, 0.4), FAC, (7.7, 2.4, 0), parent=LB, ink=0.008)
obj('pierL', g_box(0.3, 3.0, 0.36), FAC, (-1.25, 1.5, 0), parent=LB, ink=0.006)
obj('pierM', g_box(0.22, 3.0, 0.36), FAC, (1.32, 1.5, 0), parent=LB, ink=0.006)
obj('pierR', g_box(0.3, 3.0, 0.36), FAC, (2.6, 1.5, 0), parent=LB, ink=0.006)
for x0, x1 in ((-7.4, -1.4), (2.75, 7.4)):     # storefront glass + mullions
    w = x1 - x0; obj('sglass', g_plane(w, 2.9), GLASS2, ((x0 + x1) / 2, 1.5, 0.0), parent=LB, ink=0)
    n = int(w / 1.5)
    for k in range(n + 1): obj('mull', g_box(0.07, 3.0, 0.12), BRONZE, (x0 + k * w / n, 1.5, 0), parent=LB, ink=0.003, share='mull')
    obj('mullT', g_box(w, 0.1, 0.14), BRONZE, ((x0 + x1) / 2, 2.98, 0), parent=LB, ink=0.003)
    obj('mullB', g_box(w, 0.16, 0.14), BRONZE, ((x0 + x1) / 2, 0.08, 0), parent=LB, ink=0.003)
sign(LB, 'bsign', 'bsign', 3.6, 0.9, (0.6, 3.95, 0.2))
obj('canopy', g_rbox(4.4, 0.16, 1.5, 0.05, 2), BRONZE, (0.6, 3.05, 0.75), parent=LB, ink=0.008)
for x_ in (-1.0, 0.0, 1.0, 2.0): obj('canlamp', g_sphere(0.07, 10, 8), mat_emit('#fff1c4', 3), (x_ + 0.3, 2.95, 1.1), parent=LB, ink=0, share='canl')
# ---- the revolving door (drum at the origin, wings spin around y). Objects named rv* never collide.
RD = 1.0; RH = 2.45
RVG = grp('rvdrum', (0, 0, 0), parent=LB)
for s in (-1, 1):   # curved glass side walls (open to the street and to the lobby)
    for k in range(9):
        a = math.radians(-48 + k * 12); x_ = s * RD * math.cos(a); z_ = RD * math.sin(a)
        obj('rvwall', g_plane(0.22, RH), GLASS, (x_, RH / 2, z_), (0, s * P2 - a * s if s > 0 else -P2 + a, 0), RVG, ink=0)
    obj('rvpostA', g_cyl(0.045, 0.045, RH, 10), BRONZE, (s * RD * math.cos(math.radians(48)), RH / 2, RD * math.sin(math.radians(48))), parent=RVG, ink=0.003)
    obj('rvpostB', g_cyl(0.045, 0.045, RH, 10), BRONZE, (s * RD * math.cos(math.radians(48)), RH / 2, -RD * math.sin(math.radians(48))), parent=RVG, ink=0.003)
obj('rvtop', g_cyl(RD + 0.08, RD + 0.08, 0.3, 40), BRONZE, (0, RH + 0.15, 0), parent=RVG, ink=0.008)
obj('rvtopband', g_cyl(RD + 0.1, RD + 0.1, 0.08, 40), mat_toon('#e5c158', 0.3, 0.6), (0, RH + 0.22, 0), parent=RVG, ink=0.003)
obj('rvfloor', g_cyl(RD, RD, 0.02, 40), mat_toon('#3a3236', 0.6), (0, 0.01, 0), parent=RVG, ink=0)
RVW = grp('rvwings', (0, 0, 0), parent=RVG)
obj('rvhub', g_cyl(0.07, 0.07, RH, 14), BRONZE, (0, RH / 2, 0), parent=RVW, ink=0.003)
WINGS = []
for k in range(4):
    Wg = grp(f'rvwing{k}', (0, 0, 0), (0, k * P2, 0), RVW); WINGS.append(Wg)
    obj('rvwglass', g_plane(0.86, RH - 0.2), GLASS, (0.52, RH / 2, 0), parent=Wg, ink=0)
    obj('rvwframe', beams([((0.08, 0.06, 0), (0.96, 0.06, 0)), ((0.08, RH - 0.06, 0), (0.96, RH - 0.06, 0)), ((0.96, 0.06, 0), (0.96, RH - 0.06, 0))], 0.035), BRONZE, parent=Wg, ink=0.003)
    obj('rvwbar', g_box(0.6, 0.06, 0.06), mat_toon('#e5c158', 0.3, 0.6), (0.52, 1.05, 0.05), parent=Wg, ink=0.002)
    obj('rvwbar2', g_box(0.6, 0.06, 0.06), mat_toon('#e5c158', 0.3, 0.6), (0.52, 1.05, -0.05), parent=Wg, ink=0.002)
# ---- the side door (x 1.43..2.45), hinged on its right edge, swings out to the street. Objects named sd* never collide.
SDH = grp('sdhinge', (2.45, 0, 0.05), parent=LB)
obj('sdframe', beams([((1.43, 0.0, 0.06), (1.43, 2.4, 0.06)), ((2.47, 0.0, 0.06), (2.47, 2.4, 0.06)), ((1.43, 2.4, 0.06), (2.47, 2.4, 0.06))], 0.05), BRONZE, parent=LB, ink=0.004)
obj('sdtransom', g_box(1.1, 0.5, 0.3), FAC, (1.95, 2.72, 0), parent=LB, ink=0.006)
obj('sdleaf', g_plane(0.94, 2.28), GLASS2, (-0.5, 1.18, 0), parent=SDH, ink=0)
obj('sdrail', beams([((-0.98, 0.04, 0), (-0.02, 0.04, 0)), ((-0.98, 2.32, 0), (-0.02, 2.32, 0)), ((-0.98, 0.04, 0), (-0.98, 2.32, 0)), ((-0.02, 0.04, 0), (-0.02, 2.32, 0))], 0.04), BRONZE, parent=SDH, ink=0.003)
obj('sdbar', g_box(0.8, 0.07, 0.07), mat_toon('#d8342c'), (-0.5, 1.05, -0.08), parent=SDH, ink=0.003)   # push bar inside (door swings out)
obj('sdpull', g_box(0.05, 0.4, 0.05), mat_toon('#e5c158', 0.3, 0.6), (-0.88, 1.1, 0.08), parent=SDH, ink=0.002)   # pull handle on the street side
obj('sdpush', g_plane(0.3, 0.11), mat_tex('push', unlit=True), (-0.5, 1.3, -0.035), (0, math.pi, 0), parent=SDH, ink=0)
sign(LB, 'exitsgn', 'exit', 0.5, 0.19, (1.95, 2.62, -0.17), (0, math.pi, 0))
# ---- street life outside
for x_ in (-3.2, 4.2):
    pg = grp('planter', (x_, 0, 0.9), parent=LB)
    obj('pbox', g_rbox(0.9, 0.55, 0.6, 0.05, 2), mat_toon('#3a3a42'), (0, 0.28, 0), parent=pg, ink=0.006)
    for k in range(5): obj('shrub', g_sphere(0.28, 12, 8), mat_toon(['#4f9a45', '#5fae52', '#3f8a3c'][k % 3]), (-0.28 + k * 0.14, 0.7 + 0.08 * (k % 2), 0.05 * (k % 3 - 1)), parent=pg, ink=0.006, smooth=True)
lp_ = grp('lamppost', (-5.6, 0, 4.6), parent=LB)
obj('lpp', g_cyl(0.06, 0.08, 3.6, 10), mat_toon('#2c2a33'), (0, 1.8, 0), parent=lp_, ink=0.005)
obj('lpb', g_sphere(0.2, 12, 10), mat_emit('#fff1c4', 2.0), (0, 3.7, 0), parent=lp_, ink=0.004)
bench = grp('bench', (-4.8, 0, 2.6), parent=LB)
obj('bseat', g_rbox(1.6, 0.08, 0.45, 0.03, 2), mat_toon('#9a6a3c'), (0, 0.45, 0), parent=bench, ink=0.005)
obj('bback', g_rbox(1.6, 0.4, 0.06, 0.03, 2), mat_toon('#9a6a3c'), (0, 0.75, -0.2), parent=bench, ink=0.005)
for sx in (-0.7, 0.7): obj('bleg', g_box(0.06, 0.45, 0.4), mat_toon('#2c2a33'), (sx, 0.22, 0), parent=bench, ink=0.003)
hyd = grp('hydrant', (5.6, 0, 4.5), parent=LB)
obj('hy', g_cyl(0.13, 0.15, 0.6, 14), mat_toon('#d8342c'), (0, 0.3, 0), parent=hyd, ink=0.005)
obj('hyt', g_sphere(0.14, 12, 8), mat_toon('#d8342c'), (0, 0.6, 0), parent=hyd, ink=0.004, smooth=True)
obj('hyn', g_cyl(0.05, 0.05, 0.36, 8), mat_toon('#d8342c'), (0, 0.38, 0), (0, 0, P2), hyd, ink=0.003)
PIGEONS = []
for k in range(4):
    pgn = grp('pigeon', (-2.2 + k * 0.5, 0, 3.4 + 0.3 * (k % 2)), parent=LB); PIGEONS.append(pgn)
    obj('pgb', g_sphere(0.09, 10, 8), mat_toon('#8a8f9c'), (0, 0.09, 0), parent=pgn, ink=0.003, smooth=True)
    obj('pgh', g_sphere(0.05, 8, 6), mat_toon('#6a7080'), (0.08, 0.17, 0), parent=pgn, ink=0.002, smooth=True)
    obj('pgk', g_cyl(0.0, 0.015, 0.04, 6), mat_toon('#e5a23a'), (0.13, 0.17, 0), (0, 0, -P2), pgn, ink=0)
CARS = []
for k, (col, z_) in enumerate((('#e8443c', 8.2), ('#3f86c9', 10.6), ('#f2c94c', 8.2))):
    cg = grp('car', (0, 0, z_), parent=LB); CARS.append((cg, k))
    obj('cbody', g_rbox(2.4, 0.6, 1.1, 0.12, 3), mat_toon(col, 0.35, 0.4), (0, 0.5, 0), parent=cg, ink=0.008)
    obj('ccab', g_rbox(1.3, 0.5, 1.0, 0.12, 3), mat_toon(col, 0.35, 0.4), (-0.1, 1.0, 0), parent=cg, ink=0.008)
    obj('cwin', g_box(1.2, 0.34, 1.02), mat_toon('#bfe0f0', 0.2, 0.6), (-0.1, 1.02, 0), parent=cg, ink=0)
    for sx in (-0.75, 0.75):
        for sz in (-0.5, 0.5): obj('cwh', g_cyl(0.22, 0.22, 0.16, 14), mat_toon('#1e1e24'), (sx, 0.22, sz), (P2, 0, 0), cg, ink=0.004, share='cwh')
# ---- inside: the lobby
obj('lfloor', g_plane(15, 9.5), mat_tex('lfloor', rep=(6, 4)), (0, 0.001, -4.75), (-P2, 0, 0), LB, ink=0)
obj('lwallB', g_plane(15, 4.4), mat_tex('lwall', rep=(5, 1)), (0, 2.2, -9.5), parent=LB, ink=0)
obj('lwallL', g_plane(9.5, 4.4), mat_tex('lwall', rep=(3, 1)), (-7.4, 2.2, -4.75), (0, P2, 0), LB, ink=0)
obj('lwallR', g_plane(9.5, 4.4), mat_tex('lwall', rep=(3, 1)), (7.4, 2.2, -4.75), (0, -P2, 0), LB, ink=0)
obj('NOCEILl', g_plane(15, 9.5), mat_toon('#f4efe6'), (0, 4.4, -4.75), (P2, 0, 0), LB, ink=0)
obj('lrug', g_rbox(3.0, 0.01, 2.2, 0.02, 1), mat_toon('#8a2a34'), (0.3, 0.005, -1.9), parent=LB, ink=0)
for k in range(3):     # elevators on the back wall
    ex = 1.0 + k * 1.9; obj('elevf', g_box(1.4, 2.6, 0.1), BRONZE, (ex, 1.3, -9.44), parent=LB, ink=0.006)
    for s in (-1, 1): obj('elevd', g_box(0.6, 2.4, 0.06), mat_toon('#c9ccd2', 0.25, 0.6), (ex + s * 0.31, 1.22, -9.38), parent=LB, ink=0.003)
    obj('elevl', g_sphere(0.05, 8, 6), mat_emit('#ffcf5a', 2), (ex, 2.75, -9.38), parent=LB, ink=0)
desk_ = grp('rdesk', (-3.6, 0, -5.6), parent=LB)
obj('rdk', g_rbox(2.8, 1.1, 0.8, 0.08, 3), mat_toon('#2f3d5c'), (0, 0.55, 0), parent=desk_, ink=0.008)
obj('rdtop', g_rbox(3.0, 0.08, 0.95, 0.04, 2), mat_toon('#e9e1d2'), (0, 1.12, 0), parent=desk_, ink=0.006)
obj('rdmon', g_rbox(0.55, 0.36, 0.05, 0.02, 2), mat_toon('#1e1e28'), (0.5, 1.45, -0.1), parent=desk_, ink=0.004)
obj('rdlogo', g_plane(1.4, 0.35), mat_tex('bsign', unlit=True), (0, 0.65, 0.41), parent=desk_, ink=0)
for x_, z_ in ((-6.6, -8.7), (6.6, -8.7), (-6.6, -0.8), (6.6, -0.8)):
    pl = grp('lplant', (x_, 0, z_), parent=LB)
    obj('lpot', g_cyl(0.32, 0.24, 0.6, 16), mat_toon('#e9e1d2'), (0, 0.3, 0), parent=pl, ink=0.005)
    for k in range(6): obj('lleaf', g_sphere(0.3, 10, 8), mat_toon(['#4f9a45', '#3f8a3c'][k % 2]), (0.18 * math.cos(k), 0.9 + 0.22 * (k % 3), 0.18 * math.sin(k)), parent=pl, ink=0.006, smooth=True)
TSTILE = []
for x_ in (-2.6, -1.7, 3.6, 4.5):     # security turnstiles (tripod arms), set back from the doors
    tg = grp('tstile', (x_, 0, -3.6), parent=LB)
    obj('tsbox', g_rbox(0.24, 1.0, 0.9, 0.04, 2), mat_toon('#c9ccd2', 0.3, 0.5), (0, 0.5, 0), parent=tg, ink=0.005)
    obj('tslight', g_box(0.1, 0.03, 0.2), mat_emit('#5aff7a', 2), (0, 1.02, 0.2), parent=tg, ink=0)
    arm = grp('tsarm', (0.14, 0.95, 0), (0, 0, -0.6), tg)
    for k in range(3):
        a3 = grp('tsa', (0, 0, 0), (k * 2.094, 0, 0), arm)
        obj('tsrod', g_cyl(0.02, 0.02, 0.42, 8), mat_toon('#e9ecf0', 0.2, 0.7), (0.21, 0, 0), (0, 0, P2), a3, ink=0.002)
    TSTILE.append((tg, arm))
# breakroom corner: microwave on a cart (the popcorn), fire alarm bell + strobe on the back wall
mw = grp('mwcart', (6.0, 0, -6.2), (0, -0.6, 0), LB)
obj('mwc', g_rbox(1.0, 0.9, 0.6, 0.04, 2), mat_toon('#9aa3ad'), (0, 0.45, 0), parent=mw, ink=0.006)
MWB = obj('mwb', g_rbox(0.7, 0.42, 0.45, 0.04, 2), mat_toon('#f4f1ea'), (0, 1.12, 0), parent=mw, ink=0.006)
obj('mwdoor', g_plane(0.42, 0.3), mat_toon('#2b2a33', 0.3, 0.4), (-0.1, 1.12, 0.226), parent=mw, ink=0)
obj('mwdisp', g_plane(0.15, 0.06), mat_tex('mwave', unlit=True), (0.24, 1.22, 0.226), parent=mw, ink=0)
MWL = lamp(mw, -0.1, 1.12, 0.3, energy=0, col=(1.0, 0.8, 0.4), r=0.1)
SMOKE = [{'o': p['o'], 'm': p['m']} for p in puff_pool(LB, 12, '#5a5658')]
KERNELS = spark_pool(LB, 12, '#fff3c8', 1.5)
BELL = grp('fbell', (-1.6, 2.6, -9.45), parent=LB)
obj('fbb', g_cyl(0.2, 0.2, 0.08, 20), mat_toon('#d8342c', 0.3, 0.5), (0, 0, 0.04), (P2, 0, 0), BELL, ink=0.004)
obj('fbd', g_sphere(0.17, 16, 10), mat_toon('#d8342c', 0.3, 0.5), (0, 0, 0.1), parent=BELL, ink=0.004, smooth=True)
STROBE = obj('fstrobe', g_rbox(0.18, 0.12, 0.06, 0.02, 2), mat_emit('#ffffff', 0.2), (-1.6, 2.2, -9.44), parent=LB, ink=0.003)
STROBEM = STROBE.active_material
ALARML = lamp(LB, -1.0, 2.6, -6.0, energy=0, col=(1.0, 0.15, 0.1), r=2.0)
LOBL = [lamp(LB, -3, 3.9, -3, 160), lamp(LB, 3, 3.9, -3, 160), lamp(LB, 0, 3.9, -7, 160), lamp(LB, 0.5, 3.2, 2.0, 60)]
def anim_lobby(f):
    spin = FXS.get('spin', 0.0); fold = FXS.get('fold', 0.0); jam = FXS.get('rvjam', 0.0)
    # book-fold: the wings swing parallel to the walking direction (all along the z axis), opening two wide lanes
    RVW.rotation_euler = (0, math.radians(spin) * (1 - fold) + jam * 0.02 * math.sin(f * 2.3), 0)
    F2 = FXS.get('fold2', 0.0)
    for k, Wg in enumerate(WINGS):
        tgt = math.radians(90 if k < 2 else 270); base = k * P2
        Wg.rotation_euler = (0, base + (tgt - base) * fold, 0)
        if F2:   # fold all four wings flat onto the -x radius, each swinging the long way round so none sweeps the jammed lobby-side wedge
            a0 = math.radians(spin) + base; a1 = math.radians((-180, 180, 180, 180)[k])
            Wg.rotation_euler = (0, a0 + (a1 - a0) * F2 - math.radians(spin), 0)
    if F2: RVW.rotation_euler = (0, math.radians(spin) + jam * 0.02 * math.sin(f * 2.3), 0)
    SDH.rotation_euler = (0, math.radians(100) * FXS.get('sdoor', 0.0), 0)
    for i, (cg, k) in enumerate(CARS):
        d = 1 if k != 1 else -1; x = ((f * 0.09 * (1 + 0.3 * k) + k * 13) % 34) - 17
        cg.location = (x * d, 0, cg.location[2]); cg.rotation_euler = (0, 0 if d > 0 else math.pi, 0)
    for k, p in enumerate(PIGEONS):
        hop = abs(math.sin(f * 0.18 + k * 1.3)) * 0.04
        p.location = (p.location[0], hop, p.location[2]); p.rotation_euler = (0, 0.6 * math.sin(f * 0.05 + k), 0.4 * max(0, math.sin(f * 0.21 + k * 2)))
    ts = FXS.get('tstrain', 0.0)
    for k, (tg, arm) in enumerate(TSTILE): arm.rotation_euler = (f * 0.0 + ts * 0.06 * math.sin(f * 2.1 + k) + FXS.get('tsrot', 0.0) * (k == 1), 0, -0.6)
    mwon = FXS.get('mw', 0.0) > 0; MWL.data.energy = 8 * mwon
    MWB.location = (0, 1.12 + (0.006 * math.sin(f * 2.7) if mwon else 0), 0)
    sm = FXS.get('smoke', 0.0)
    run_steam(SMOKE, (6.0 - 0.1, 1.4, -6.1), f, on=sm > 0.01, drift=(-1.2 * sm, 0.6 * sm), size=0.2 + 0.25 * sm, rise=1.4 + 1.6 * sm, a=0.25 + 0.4 * sm, sp=0.03)
    run_sparks(KERNELS, (5.9, 1.4, -6.0), f, FXS.get('pop', 0) > 0, rad=0.45, size=0.04, sp=0.06)
    al = FXS.get('alarm', 0.0) > 0; blinkon = al and (f // 4) % 2 == 0
    STROBEM.node_tree.nodes['Emission'].inputs[1].default_value = 18 if blinkon else 0.2
    ALARML.data.energy = 900 if blinkon else (250 if al else 0)
    BELL.rotation_euler = (0, 0, 0.12 * math.sin(f * 3.1) if al else 0)
    mor = FXS.get('morning', 0.0)
    for L_ in LOBL: L_.data.energy = 160 if L_ is not LOBL[3] else 60
ANIM['lobby'] = anim_lobby

# ================================================================== THE 1942 NIGHTCLUB ('club', sepia by post-grade) ==================================================================
SET_X['club'] = 120; CB = grp('set_club', (120, 0, 0)); SETS['club'] = CB
SET_LOOK['club'] = ('#ffd9a0', 0.55, 0.6, (1.0, 0.85, 0.65))
obj('cfl', g_plane(14, 12), mat_tex('cfloor', rep=(5, 5)), (0, 0.001, 0), (-P2, 0, 0), CB, ink=0)
CWAL = mat_tex('cwall', rep=(4, 1))
obj('cwB', g_plane(14, 3.8), CWAL, (0, 1.9, -6), parent=CB, ink=0)
obj('cwL', g_plane(12, 3.8), CWAL, (-7, 1.9, 0), (0, P2, 0), CB, ink=0)
obj('cwR', g_plane(12, 3.8), CWAL, (7, 1.9, 0), (0, -P2, 0), CB, ink=0)
obj('NOCEILc', g_plane(14, 12), mat_toon('#3a1c1c'), (0, 3.8, 0), (P2, 0, 0), CB, ink=0)
for x0, x1 in ((-7, -1.1), (1.1, 7)): obj('cwF', g_box(x1 - x0, 3.8, 0.2), CWAL, ((x0 + x1) / 2, 1.9, 5.0), parent=CB, ink=0.006)
obj('cwFt', g_box(2.2, 1.2, 0.2), CWAL, (0, 3.2, 5.0), parent=CB, ink=0.006)
sign(CB, 'csign', 'csign', 2.6, 0.65, (0, 3.2, 4.85), (0, math.pi, 0))
# the club's front revolving door (same build as the modern one, darker wood + brass)
CRV = grp('rvclub', (0, 0, 5.0), parent=CB); CWOOD = mat_toon('#5a3420', 0.5, 0.2); CGL = mat_fade('#f0dcb0'); set_alpha(CGL, 0.2)
for s in (-1, 1):
    for k in range(9):
        a = math.radians(-48 + k * 12); obj('rvcw', g_plane(0.22, 2.4), CGL, (s * math.cos(a), 1.2, math.sin(a)), (0, s * P2 - a * s if s > 0 else -P2 + a, 0), CRV, ink=0)
obj('rvctop', g_cyl(1.08, 1.08, 0.3, 40), CWOOD, (0, 2.55, 0), parent=CRV, ink=0.008)
CRVW = grp('rvcwings', (0, 0, 0), parent=CRV); CWINGS = []
obj('rvchub', g_cyl(0.07, 0.07, 2.4, 14), mat_toon('#c9a24a', 0.3, 0.6), (0, 1.2, 0), parent=CRVW, ink=0.003)
for k in range(4):
    Wg = grp(f'rvcwing{k}', (0, 0, 0), (0, k * P2 + 0.785, 0), CRVW); CWINGS.append(Wg)
    obj('rvcwp', g_box(0.88, 2.2, 0.06), CWOOD, (0.52, 1.2, 0), parent=Wg, ink=0.004)
    obj('rvcwg', g_box(0.6, 1.2, 0.07), CGL, (0.52, 1.5, 0), parent=Wg, ink=0)
# fake palm-tree columns, tables, bandstand, string lights
PALMS = []
for x_, z_ in ((-4.5, -3.5), (4.5, -3.5), (-4.5, 1.5), (4.5, 1.5), (-2.0, -5.2), (2.0, -5.2)):
    pg = grp('palm', (x_, 0, z_), parent=CB); PALMS.append(pg)
    for k in range(7): obj('ptr', g_cyl(0.16, 0.2, 0.42, 12), mat_toon('#a8794a' if k % 2 else '#8f633a'), (0, 0.21 + k * 0.42, 0), parent=pg, ink=0.004, share='ptr%d' % (k % 2))
    for k in range(7):
        a = k * 0.9; obj('pfr', g_rbox(1.3, 0.05, 0.3, 0.02, 1, 0.3, 0.6), mat_toon('#5f8a3a' if k % 2 else '#4f7a30'), (0.55 * math.cos(a), 3.05, 0.55 * math.sin(a)), (0.35 * math.sin(a), -a, 0.35), pg, ink=0.004)
for x_, z_ in ((-2.5, -1.5), (2.5, -1.5), (-2.8, 1.8), (2.8, 1.8)):
    tg = grp('ctable', (x_, 0, z_), parent=CB)
    obj('ctop', g_cyl(0.5, 0.5, 0.05, 20), mat_toon('#f6efe0'), (0, 0.75, 0), parent=tg, ink=0.004)
    obj('ccloth', g_cyl(0.52, 0.56, 0.3, 20, caps=False), mat_toon('#f6efe0'), (0, 0.6, 0), parent=tg, ink=0.004)
    obj('cleg', g_cyl(0.05, 0.05, 0.75, 8), mat_toon('#3a2a1a'), (0, 0.37, 0), parent=tg, ink=0.003)
    obj('ccandle', g_cyl(0.03, 0.03, 0.14, 8), mat_toon('#f6efe0'), (0, 0.84, 0), parent=tg, ink=0.002)
    obj('cflame', g_sphere(0.03, 8, 6), mat_emit('#ffcf6a', 4), (0, 0.94, 0), parent=tg, ink=0, share='cflm')
obj('stage', g_rbox(6.0, 0.5, 2.0, 0.05, 2), mat_toon('#6e1f24'), (0, 0.25, -5.0), parent=CB, ink=0.008)
drum_ = grp('bdrum', (1.4, 0.5, -5.0), parent=CB)
obj('bdr', g_cyl(0.42, 0.42, 0.32, 24), mat_toon('#f6efe0'), (0, 0.42, 0), (P2, 0, 0), drum_, ink=0.006)
obj('bdrr', g_torus(0.42, 0.03, 24, 6), mat_toon('#c9a24a'), (0, 0.42, 0.17), parent=drum_, ink=0)
pno = grp('piano', (-1.6, 0.5, -5.2), parent=CB)
obj('pnb', g_rbox(1.4, 1.1, 0.6, 0.04, 2), mat_toon('#1e1a1a'), (0, 0.55, 0), parent=pno, ink=0.008)
obj('pnk', g_box(1.3, 0.05, 0.25), mat_toon('#f6efe0'), (0, 0.75, 0.4), parent=pno, ink=0.003)
for k in range(3): obj('mstand', g_cyl(0.02, 0.02, 1.0, 6), mat_toon('#c9a24a'), (-0.4 + k * 0.6, 1.0, -4.5), parent=CB, ink=0.002)
BULBS = []
for k in range(26):
    x_ = -6.5 + k * 0.52; y_ = 3.4 - 0.25 * math.sin(math.pi * ((k % 13) / 12.0))
    BULBS.append(obj('bulb', g_sphere(0.05, 8, 6), mat_emit('#ffd98a', 3), (x_, y_, -0.5), parent=CB, ink=0, share='bulb'))
CLUBL = [lamp(CB, -3, 3.2, 0, 110, (1.0, 0.8, 0.55)), lamp(CB, 3, 3.2, 0, 110, (1.0, 0.8, 0.55)), lamp(CB, 0, 3.0, -4.5, 140, (1.0, 0.7, 0.45)), lamp(CB, 0, 2.8, 4.0, 90, (1.0, 0.8, 0.55))]
# the fire: flames climb the back-left palm and roll along the ceiling; smoke banks down
FIREG = grp('fire', (-2.0, 0, -5.2), parent=CB); FLAMES = []
for k in range(14):
    a = k * 2.39; r_ = 0.12 + 0.05 * (k % 3); y_ = 0.6 + (k % 7) * 0.4
    FLAMES.append(obj('flame', g_cyl(0.0, 0.16, 0.5, 8), mat_emit(['#ffb43a', '#ff7a2a', '#ffd25a'][k % 3], 6), (r_ * math.cos(a), y_, r_ * math.sin(a)), parent=FIREG, ink=0, shadow=False))
CEILF = [obj('cflamesheet', g_rbox(1.4, 0.06, 0.9, 0.03, 1), mat_emit('#ff8a2a', 4), (-2.0 + k * 1.2, 3.72, -4.6 + k * 0.6), parent=CB, ink=0, shadow=False) for k in range(6)]
FIREL = [lamp(CB, -2.0, 2.0, -4.6, 0, (1.0, 0.5, 0.15), 0.8), lamp(CB, 0.5, 3.0, -2.0, 0, (1.0, 0.45, 0.12), 1.2)]
CSMOKE = [{'o': p['o'], 'm': p['m']} for p in puff_pool(CB, 16, '#3a3032')]
HAT = grp('lonehat', (0.4, 0, 3.6), (0, 0.5, 0), CB)
obj('lhd', g_sphere(0.13, 14, 10), mat_toon('#2b2a33'), (0, 0.06, 0), parent=HAT, ink=0.004, smooth=True)
obj('lhb', g_cyl(0.22, 0.22, 0.02, 24), mat_toon('#2b2a33'), (0, 0.02, 0), parent=HAT, ink=0.004)
Y42 = grp('y42', (0, 0, 0), parent=CB)
obj('y42c', g_plane(1.2, 0.6), mat_tex('y1942', unlit=True), (0, 0, 0), parent=Y42, ink=0.006)
def anim_club(f):
    fire = FXS.get('fire', 0.0); t = f / 30.0
    CRVW.rotation_euler = (0, math.radians(FXS.get('cspin', 0.0)) + FXS.get('jam', 0.0) * 0.025 * math.sin(f * 2.9), 0)
    for k, o in enumerate(FLAMES):
        on = fire > (k / 14.0) * 0.8; o.hide_render = not on
        if on: s_ = (0.7 + 0.5 * abs(math.sin(f * 0.7 + k * 1.3))) * min(1.0, fire * 1.6); o.scale = (s_, s_ * (1.2 + 0.4 * math.sin(f * 1.1 + k)), s_)
    for k, o in enumerate(CEILF):
        on = fire > 0.55 + k * 0.07; o.hide_render = not on
        if on: o.scale = (1.0 + 0.15 * math.sin(f * 0.6 + k), 1, 1.0 + 0.1 * math.sin(f * 0.8 + k))
    for k, L_ in enumerate(FIREL): L_.data.energy = (220 if k == 0 else 320) * fire * (0.75 + 0.25 * math.sin(f * 1.3 + k * 2))
    dark = FXS.get('cdark', 0.0)
    for L_ in CLUBL: L_.data.energy = 110 * (1 - 0.7 * dark)
    for k, b in enumerate(BULBS): b.hide_render = dark > 0.5 and (k * 7 + f // 6) % 5 == 0
    sm = FXS.get('csmoke', 0.0)
    run_steam(CSMOKE, (-1.5, 2.2, -4.2), f, on=sm > 0.01, drift=(2.5 * sm, 5.0 * sm), size=0.35 + 0.5 * sm, rise=1.2, a=0.2 + 0.45 * sm, sp=0.02)
    for k, p in enumerate(PALMS): p.rotation_euler = (0, 0, 0.01 * math.sin(f * 0.05 + k))
    HAT.hide_render = not FXS.get('hat', 0)
    for c_ in HAT.children: c_.hide_render = not FXS.get('hat', 0)
    y = FXS.get('y42', 0.0); vis = y > 0.01
    for c_ in Y42.children: c_.hide_render = not vis
    if vis:
        cp = FXS['_cam']; Y42.location = tuple(FXS.get('y42p', (0, 2.4, 2.0)))
        s_ = max(0.001, M_back(y)); Y42.scale = (s_, s_, s_)
        Y42.rotation_euler = (0, math.atan2(cp[0] - (Y42.location[0] + 120), cp[2] - Y42.location[2]), 0.05 * math.sin(f * 0.2))
ANIM['club'] = anim_club
# ---- atmospheric haze (non-scattering, set-coloured)
_W = bpy.context.scene.world; _wnt = _W.node_tree
_wout = [n_ for n_ in _wnt.nodes if n_.type == 'OUTPUT_WORLD'][0]
HAZE = _wnt.nodes.new('ShaderNodeVolumePrincipled'); _wnt.links.new(HAZE.outputs[0], _wout.inputs['Volume'])
HAZE.inputs['Color'].default_value = (0, 0, 0, 1); HAZE.inputs['Density'].default_value = 0.0
try:
    S.eevee.volumetric_start = 1.0; S.eevee.volumetric_end = 80.0; S.eevee.volumetric_tile_size = '16'; S.eevee.volumetric_samples = 16
except Exception: pass
SET_HAZE = {'lobby': (0.003, '#fff4e4'), 'club': (0.012, '#ffd9a0')}
def set_haze(setname):
    d_, col_ = SET_HAZE.get(setname, (0.0, '#ffffff')); c_ = hexc(col_)
    HAZE.inputs['Density'].default_value = d_
    HAZE.inputs['Emission Color'].default_value = c_; HAZE.inputs['Emission Strength'].default_value = d_ * 0.85
def animate_sets(f, setname):
    sun.rotation_euler = (math.radians(50), 0, math.radians(-25))
    for o_ in FXG.children_recursive: o_.hide_render = True
    set_haze(setname)
    if setname in ANIM: ANIM[setname](f)
