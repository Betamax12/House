# Hour Hand sets (passed to blender/build.py with --sets).
# Set X offsets: apartment 0, loop turntable 120, phone feed 240, office 360, clock stage 480, then/now gallery 600.

SETS = {}; SET_X = {}; SET_LOOK = {}; ANIM = {}; SPOT = []
RNG = random.Random(4417)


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

# ================================================================== THE APARTMENT (day 'apt' / night 'aptn') ==================================================================
SET_X['apt'] = 0; SET_X['aptn'] = 0; AP = grp('set_apt', (0, 0, 0)); SETS['apt'] = AP; SETS['aptn'] = AP
SET_LOOK['apt'] = ('#f6ecd8', 0.75, 1.6, (1.0, 0.95, 0.86))
SET_LOOK['aptn'] = ('#2a2a5a', 0.35, 0.25, (0.7, 0.75, 1.0))
AR = grp('aroom', (0, 0, -0.5), parent=AP)
room(AR, 9.0, 7.0, 2.9, mat_tex('awall', rep=(4, 1)), mat_tex('afloor', rep=(9, 7)), '#f2e8d8', '#8a5a34')
obj('rug', g_plane(2.6, 1.7), mat_tex('rug'), (0.75, 0.004, -2.5), (-P2, 0, 0), AP, ink=0)
# desk corner
obj('dtop', g_box(1.4, 0.05, 0.62), mat_toon('#a8703a'), (-2.4, 0.74, -2.75), parent=AP, ink=0.006)
obj('ddraw', g_box(0.45, 0.5, 0.58), mat_toon('#8a5a34'), (-1.9, 0.46, -2.75), parent=AP, ink=0.005)
for sx in (-1, 1): obj('dleg', g_box(0.05, 0.72, 0.05), mat_toon('#5a3420'), (-2.4 - 0.65, 0.36, -2.75 + sx * 0.27), parent=AP, ink=0.003, share='dleg')
obj('chback', g_rbox(0.5, 0.6, 0.06, 0.03, 2), mat_toon('#d9433a'), (-2.4, 0.78, -3.7), parent=AP, ink=0.005)
DIARY = grp('diary', (-2.4, 0.765, -2.6), parent=AP)
obj('dcov', g_box(0.7, 0.02, 0.44), mat_toon('#2f6b8a'), (0, 0, 0), parent=DIARY, ink=0.003)
PAGE_M = [mat_tex(n_, unlit=True) for n_ in ('page0', 'page1', 'page2', 'page3', 'pagelie', 'pagex1', 'pagex2', 'pagex3')]
PAGE = obj('dpage', g_plane(0.66, 0.4125), PAGE_M[3], (0, 0.012, 0), (-P2, 0, 0), DIARY, ink=0)
PGLOW_M = mat_fade('#fff3a0', emit=True); PGLOW = obj('pglow', g_plane(0.86, 0.6), PGLOW_M, (0, 0.006, 0), (-P2, 0, 0), DIARY, ink=0, shadow=False)
STRIKE = grp('strike', (-2.355 + 2.4, 0.016, -2.671 + 2.62), parent=DIARY)
obj('strk', g_box(0.105, 0.004, 0.012), mat_emit('#e0302a', 1.6), (0.0525, 0, 0), parent=STRIKE, ink=0)
PEN = grp('pen3', parent=AP)
obj('penb', g_cyl(0.008, 0.008, 0.16, 8), mat_toon('#2f7dc0'), (0, 0.08, 0), parent=PEN, ink=0.002)
obj('pent', g_cone(0.008, 0.02, 8), mat_toon('#2b1f1c'), (0, -0.01, 0), (math.pi, 0, 0), PEN, ink=0)
for k in range(3): obj('olddia', g_box(0.3, 0.045, 0.4), mat_toon(['#8a3f6a', '#3f8a5a', '#c9883a'][k]), (-1.85 + 0.01 * k, 0.79 + k * 0.047, -2.8), (0, 0.1 * k - 0.1, 0), AP, ink=0.003)
# desk lamp
obj('lbase', g_cyl(0.08, 0.09, 0.03, 16), mat_toon('#2b2a33'), (-3.0, 0.78, -2.85), parent=AP, ink=0.003)
obj('larm', g_tube([(-3.0, 0.78, -2.85), (-3.0, 1.15, -2.9), (-2.85, 1.25, -2.8)], 0.012, 6), mat_toon('#2b2a33'), parent=AP, ink=0.002)
obj('lshade', g_cone(0.11, 0.14, 16, True), mat_toon('#e8b83a', 0.4, 0.3), (-2.8, 1.2, -2.78), (0.4, 0, -0.5), AP, ink=0.004)
LBULB = obj('lbulb', g_sphere(0.035, 10, 8), mat_emit('#fff0b0', 3), (-2.78, 1.16, -2.76), parent=AP, ink=0, shadow=False)
DLAMP = lamp(AP, -2.75, 1.1, -2.7, energy=0, col=(1.0, 0.82, 0.5), r=0.15)
obj('mug', g_cyl(0.045, 0.045, 0.11, 14), mat_toon('#4fa3a0'), (-2.95, 0.82, -2.58), parent=AP, ink=0.003)
for k in range(3): obj('pcl', g_cyl(0.006, 0.006, 0.16, 6), mat_toon(['#f2c230', '#d9433a', '#2f7dc0'][k]), (-2.95 + 0.012 * (k - 1), 0.92, -2.58), (0.15 * (k - 1), 0, 0.12 * (k - 1)), AP, ink=0)
# tally poster + clock on the back wall
obj('tfr', g_box(1.7, 1.04, 0.03), mat_toon('#5a3420'), (-2.6, 1.95, -3.98), parent=AP, ink=0.004)
TALLY_M = [mat_tex(n_, unlit=True) for n_ in ('tally1', 'tally2', 'tally3', 'icons1', 'icons2', 'icons3')]
TPOST = obj('tpost', g_plane(1.6, 0.94), TALLY_M[2], (-2.6, 1.95, -3.96), parent=AP, ink=0)
TSPK = spark_pool(AP, 12, '#ffe68a', 5)
ACLK = clock3d(AP, (-1.55, 2.15, -3.95), 0.26, 'aclock', ring='#2b2a33', sec=True)
RINGM = mat_fade('#ffd84a', emit=True); RING = obj('cring', g_torus(1.0, 0.03, 40, 6), RINGM, (-1.55, 2.15, -3.9), parent=AP, ink=0, shadow=False)
# window, curtains
WIN_M = [mat_tex('winday', unlit=True), mat_tex('winnight', unlit=True)]
AWIN = obj('awin', g_plane(1.3, 1.05), WIN_M[0], (0.7, 1.75, -3.985), parent=AP, ink=0)
obj('awf', beams([((0.05, 1.22, -3.95), (1.35, 1.22, -3.95)), ((0.05, 2.28, -3.95), (1.35, 2.28, -3.95)), ((0.05, 1.22, -3.95), (0.05, 2.28, -3.95)),
                  ((1.35, 1.22, -3.95), (1.35, 2.28, -3.95)), ((0.7, 1.22, -3.95), (0.7, 2.28, -3.95))], 0.035), mat_toon('#f6f1e6'), parent=AP, ink=0.003)
obj('asill', g_box(1.5, 0.06, 0.2), mat_toon('#f6f1e6'), (0.7, 1.18, -3.9), parent=AP, ink=0.003)
CURT = [obj('acurt', g_rbox(0.32, 1.3, 0.06, 0.02, 2), mat_toon('#4fa3a0'), (0.7 + s_ * 0.82, 1.68, -3.9), parent=AP, ink=0.004, share='acurt') for s_ in (-1, 1)]
for k in range(3): obj('splant', g_sphere(0.08, 10, 8), mat_toon('#4f9a4a'), (0.35 + k * 0.35, 1.28, -3.88), parent=AP, ink=0.003, smooth=True, share='splant')
obj('fr1', g_plane(0.32, 0.4), mat_tex('frame1'), (-0.6, 1.75, -3.985), parent=AP, ink=0.004)
# couch, coffee table
obj('cseat', g_rbox(1.9, 0.42, 0.75, 0.06, 2), mat_toon('#2f8f8a'), (0.75, 0.21, -3.55), parent=AP, ink=0.006)
obj('cback', g_rbox(1.9, 0.55, 0.22, 0.06, 2), mat_toon('#2a7a76'), (0.75, 0.66, -3.86), parent=AP, ink=0.006)
for s_ in (-1, 1): obj('carm', g_rbox(0.2, 0.62, 0.75, 0.06, 2), mat_toon('#2a7a76'), (0.75 + s_ * 1.0, 0.31, -3.55), parent=AP, ink=0.005, share='carm')
for k in range(2): obj('cpil', g_rbox(0.4, 0.34, 0.12, 0.08, 2), mat_toon(['#f2c230', '#e8506a'][k]), (0.0 + k * 1.5, 0.62, -3.7), (0.2, 0.3 * (k - 0.5), 0), AP, ink=0.004)
obj('ctab', g_rbox(1.1, 0.05, 0.55, 0.02, 2), mat_toon('#a8703a'), (0.75, 0.38, -2.35), parent=AP, ink=0.005)
for sx in (-1, 1):
    for sz in (-1, 1): obj('ctleg', g_box(0.04, 0.36, 0.04), mat_toon('#5a3420'), (0.75 + sx * 0.48, 0.18, -2.35 + sz * 0.22), parent=AP, ink=0.003, share='ctleg')
CAKE = grp('cake', (0.75, 0.405, -2.35), parent=AP)
obj('cup', g_cyl(0.07, 0.055, 0.07, 16), mat_toon('#f2a7b8'), (0, 0.035, 0), parent=CAKE, ink=0.003)
o_ = obj('icing', g_sphere(1.0, 14, 10), mat_toon('#fbf6e6'), (0, 0.08, 0), parent=CAKE, ink=0.003, smooth=True); o_.scale = (0.075, 0.045, 0.075)
FLAMES = []
for k, x_ in enumerate((-0.022, 0.022)):
    obj('cdl', g_cyl(0.007, 0.007, 0.07, 8), mat_toon(['#e8506a', '#2f7dc0'][k]), (x_, 0.15, 0), parent=CAKE, ink=0.001)
    FLAMES.append(obj('cfl', g_cone(0.01, 0.03, 8), mat_emit('#ffcf6a', 5), (x_, 0.2, 0), parent=CAKE, ink=0, shadow=False, share='cfl'))
CSMOKE = puff_pool(AP, 5, '#d8d4cc')
BALL = []
for k, (tx, loc) in enumerate((('b2', (1.5, 1.7, -3.05)), ('b7', (1.85, 1.85, -3.15)))):
    G = grp('ball', loc, parent=AP); BALL.append(G)
    o_ = obj('bs', g_sphere(1.0, 16, 12), mat_toon('#e8506a', 0.3, 0.5), (0, 0, -0.02), parent=G, ink=0.004, smooth=True, share='bsph'); o_.scale = (0.2, 0.24, 0.12)
    obj('bd', g_plane(0.22, 0.22), mat_tex(tx, unlit=True), (0, 0, 0.105), parent=G, ink=0)
    obj('bstr', g_tube([(0, -0.24, 0), (0.03, -0.6, 0.02), (-0.02, -1.0, 0)], 0.004, 4), mat_toon('#f6f1e6'), parent=G, ink=0, share='bstr')
SHELF = shelf(AP, 1.95, -3.8, 0.0, 4, 0.95)
# door + hallway
obj('dframe', beams([((2.8, 0.0, -3.96), (2.8, 2.15, -3.96)), ((3.8, 0.0, -3.96), (3.8, 2.15, -3.96)), ((2.8, 2.15, -3.96), (3.8, 2.15, -3.96))], 0.05), mat_toon('#f6f1e6'), parent=AP, ink=0.004)
HALL = obj('hall', g_plane(0.96, 2.12), mat_toon('#6a5a4a', 0.8, 0.1, '#6a5a4a', 0.15), (3.3, 1.06, -3.975), parent=AP, ink=0)
DOOR = grp('door', (2.83, 0, -3.94), parent=AP)
obj('dp', g_box(0.94, 2.1, 0.05), mat_toon('#b0503a'), (0.47, 1.05, 0), parent=DOOR, ink=0.005)
for y_ in (0.55, 1.45): obj('dpan', g_box(0.7, 0.6, 0.02), mat_toon('#a0452f'), (0.47, y_, 0.03), parent=DOOR, ink=0.002, share='dpan')
obj('dknob', g_sphere(0.035, 10, 8), mat_toon('#e8b83a', 0.2, 0.8), (0.85, 1.0, 0.05), parent=DOOR, ink=0.002)
HALLL = lamp(AP, 3.3, 1.8, -4.3, energy=0, col=(1.0, 0.9, 0.7), r=0.3)
obj('mat', g_plane(0.9, 0.5), mat_toon('#8a5a34'), (3.3, 0.005, -3.6), (-P2, 0, 0), AP, ink=0)
BAG = grp('bag', parent=AP)
obj('bagb', g_rbox(0.42, 0.32, 0.18, 0.03, 2), mat_toon('#c0392b'), (0, 0.16, 0), parent=BAG, ink=0.005)
obj('bagh', g_torus(0.06, 0.012, 12, 5, math.pi), mat_toon('#2b1f1c'), (0, 0.32, 0), parent=BAG, ink=0)
obj('bagst', g_circle(0.05, 16), mat_toon('#f2c230'), (-0.08, 0.18, 0.092), parent=BAG, ink=0)
BAGDUST = puff_pool(AP, 6, '#e8dcc4')
# old-stuff box
BOX = grp('obox', (-0.6, 0, -2.55), parent=AP)
obj('boxb', g_box(0.62, 0.42, 0.46), mat_toon('#c8a06a'), (0, 0.21, 0), parent=BOX, ink=0.005)
for s_ in (-1, 1): obj('flap', g_box(0.62, 0.02, 0.22), mat_toon('#b8905a'), (0, 0.45, s_ * 0.3), (s_ * 0.9, 0, 0), BOX, ink=0.003, share='flap')
obj('boxl', g_plane(0.42, 0.17), mat_tex('oldstuff', unlit=True), (0, 0.24, 0.232), parent=BOX, ink=0)
BDUST = puff_pool(AP, 8, '#d8ccb0')
lamp(AP, 0.6, 2.4, -1.2, energy=110, col=(1.0, 0.95, 0.85), r=1.5)
ROOML = lamp(AP, -1.0, 2.4, -2.2, energy=60, col=(1.0, 0.92, 0.8), r=1.0)

def anim_apt(f):
    night = FXS.get('night', 0)
    AWIN.active_material = WIN_M[1] if night else WIN_M[0]
    DLAMP.data.energy = 60 if night else 0; LBULB.hide_render = not night
    ROOML.data.energy = 12 if night else 70
    for k, c_ in enumerate(CURT): c_.rotation_euler = (0, 0, 0.03 * math.sin(f * 0.05 + k * 2))
    PAGE.active_material = PAGE_M[4] if FXS.get('lie', 0) > 0.5 and (f // 6) % 2 == 0 else PAGE_M[FXS.get('page', 3)]
    gl = FXS.get('glow', 0); PGLOW.hide_render = gl <= 0.01; set_alpha(PGLOW_M, 0.6 * gl)
    st = FXS.get('strike', 0); show(STRIKE, False)
    if st > 0: PAGE.active_material = PAGE_M[5 + min(2, int(st * 3 - 1e-6))]
    show(PEN, FXS.get('pen', 0) > 0)
    if FXS.get('writing', 0):
        if st > 0: px = -2.38 + 0.24 * st; pz = -2.71
        else: ln = min(2, int((f % 90) / 30)); px = -2.38 + 0.2 * ((f % 30) / 30) + 0.01 * math.sin(f * 1.3); pz = -2.71 + 0.077 * ln
        PEN.location = (px, 0.79 + 0.01 * abs(math.sin(f * 1.7)), pz); PEN.rotation_euler = (0.5, 0, -0.5 + 0.1 * math.sin(f * 1.1))
    else: PEN.location = (-2.05, 0.78, -2.5); PEN.rotation_euler = (P2, 0.4, 0)
    t = FXS.get('tally', 3); ic = FXS.get('icons', 0)
    TPOST.active_material = TALLY_M[3 + ic - 1] if ic > 0 else TALLY_M[t - 1 if t > 0 else 0]
    run_sparks(TSPK, (-2.6, 1.85, -3.85), f, ic > 0, rad=0.7, size=0.03)
    mins = 22 * 60 + 41 + f / 1800.0
    if FXS.get('tick', 0) > 0: mins += 60 * FXS['tick']
    set_clock(ACLK, mins, (f / 30.0) % 60 // 1)
    rg = FXS.get('ring', -1); RING.hide_render = rg < 0
    if rg >= 0: s_ = 0.3 + 0.35 * rg; RING.scale = (s_, s_, s_); set_alpha(RINGM, 0.9 * (1 - rg))
    ck = FXS.get('cake', 0); show(CAKE, ck > 0)
    for G in BALL: show(G, ck > 0)
    for k, G in enumerate(BALL): G.rotation_euler = (0, 0, 0.1 * math.sin(f * 0.07 + k)); G.location.y = (1.7, 1.85)[k] + 0.05 * math.sin(f * 0.09 + k)
    for fl in FLAMES: fl.hide_render = not (ck and FXS.get('candles', 0) > 0.5); fl.scale = (1, 0.8 + 0.4 * abs(math.sin(f * 0.8)), 1)
    run_steam(CSMOKE, (0.75, 0.62, -2.35), f, FXS.get('smoke', -1) >= 0, drift=(0.1, -0.1), size=0.03, rise=0.5, a=0.5, sp=0.04)
    dr = FXS.get('door', 0); DOOR.rotation_euler = (0, -1.45 * dr, 0); HALLL.data.energy = 40 * dr
    bg = FXS.get('bag', -1); show(BAG, bg >= 0)
    if bg >= 0: BAG.location = (3.0, lerp(0.75, 0.0, bg), -3.2); BAG.rotation_euler = (0, 0.3, 0.6 * (1 - bg))
    run_steam(BAGDUST, (3.0, 0.02, -3.2), f, 0.98 <= bg and f < 1150, drift=(0.3, 0.2), size=0.06, rise=0.15, a=0.5, sp=0.05)
    show(BOX, FXS.get('box', 0) > 0)
    du = FXS.get('dust', -1)
    run_steam(BDUST, (-0.6, 0.5, -2.55), f, du >= 0, drift=(0.4, 0.3), size=0.08, rise=0.6, a=0.6 * (1 - max(0, du)), sp=0.04)
ANIM['apt'] = anim_apt; ANIM['aptn'] = anim_apt

# ================================================================== THE SAME-DAY TURNTABLE ==================================================================
SET_X['loop'] = 120; LP = grp('set_loop', (120, 0, 0)); SETS['loop'] = LP
SET_LOOK['loop'] = ('#5a6a8a', 0.6, 1.4, (0.95, 0.95, 1.0))
obj('lfloor', g_plane(16, 14), mat_toon('#3a4258'), (0, 0, -2), (-P2, 0, 0), LP, ink=0)
obj('lback', g_plane(16, 7), mat_tex('lwall', rep=(4, 2)), (0, 3.5, -6.0), parent=LP, ink=0)
obj('calb', g_box(1.3, 1.6, 0.05), mat_toon('#2b2a33'), (-1.7, 2.6, -5.95), parent=LP, ink=0.004)
obj('calp', g_plane(1.2, 1.5), mat_tex('calpage', unlit=True), (-1.7, 2.6, -5.92), parent=LP, ink=0)
PAGES = [obj('calfly', g_plane(1.2, 1.5), mat_tex('calpage', unlit=True), parent=LP, ink=0, share='calfly', shadow=False) for _ in range(6)]
LCLK = clock3d(LP, (1.9, 2.7, -5.93), 0.75, 'aclock', ring='#f2c230')
TT = grp('tt', (0, 0, -2.8), parent=LP)
obj('ttdisk', g_cyl(2.05, 2.05, 0.12, 48), mat_toon('#6a7aa0'), (0, 0.06, 0), parent=TT, ink=0.008)
obj('tttop', g_circle(2.0, 48), mat_toon('#8a9ac0'), (0, 0.125, 0), (-P2, 0, 0), TT, ink=0)
for k in range(24): obj('ttrim', g_box(0.24, 0.13, 0.05), mat_toon('#f2c230' if k % 2 else '#2b2a33'), (2.05 * math.sin(k * math.pi / 12), 0.06, 2.05 * math.cos(k * math.pi / 12)), (0, k * math.pi / 12, 0), TT, ink=0, share='ttrim%d' % (k % 2))
def station(k):
    G = grp('st%d' % k, (0, 0.12, 0), (0, math.radians(120 * k), 0), TT)
    if k == 0:   # office desk + laptop + seat
        obj('sdesk', g_box(0.9, 0.05, 0.45), mat_toon('#d8dce2'), (0, 0.62, 1.35), parent=G, ink=0.005)
        for sx in (-1, 1): obj('sdl', g_box(0.04, 0.62, 0.4), mat_toon('#8a8f96'), (sx * 0.42, 0.31, 1.35), parent=G, ink=0.003, share='sdl')
        obj('lapb', g_box(0.3, 0.015, 0.2), mat_toon('#8a8f96'), (0.1, 0.65, 1.3), parent=G, ink=0.002)
        obj('lapl', g_box(0.3, 0.2, 0.01), mat_toon('#5a5f66'), (0.1, 0.75, 1.21), (-0.2, 0, 0), G, ink=0.002)
        obj('lapsc', g_plane(0.27, 0.17), mat_tex('sheet', unlit=True), (0.1, 0.75, 1.2), (-0.2, math.pi, 0), G, ink=0)
        obj('scup', g_cyl(0.035, 0.035, 0.09, 12), mat_toon('#f6f1e6'), (-0.3, 0.69, 1.4), parent=G, ink=0.002)
        obj('schair', g_rbox(0.45, 0.5, 0.08, 0.03, 2), mat_toon('#2b2a33'), (0, 0.55, 0.62), parent=G, ink=0.004)
    elif k == 1:   # bus seat, pole, window
        obj('bseat', g_rbox(0.6, 0.12, 0.45, 0.03, 2), mat_toon('#2f5aa0'), (0, 0.3, 0.95), parent=G, ink=0.004)
        obj('bseatb', g_rbox(0.6, 0.6, 0.08, 0.03, 2), mat_toon('#2f5aa0'), (0, 0.6, 0.7), parent=G, ink=0.004)
        obj('bpole', g_cyl(0.02, 0.02, 2.0, 10), mat_toon('#f2c230', 0.3, 0.6), (0.45, 1.0, 1.35), parent=G, ink=0.002)
        obj('bwin', g_plane(1.1, 0.55), mat_tex('city', unlit=True), (0, 1.55, 0.45), parent=G, ink=0.004)
        obj('bwf', g_box(1.2, 0.65, 0.04), mat_toon('#d8dce2'), (0, 1.55, 0.43), parent=G, ink=0.004)
        obj('bstop', g_cyl(0.04, 0.04, 0.03, 12), mat_emit('#ff3a2a', 2), (0.45, 1.3, 1.37), (P2, 0, 0), G, ink=0)
    else:   # noodle table + 7 PM clock
        obj('ntab', g_cyl(0.32, 0.32, 0.04, 24), mat_toon('#f6f1e6'), (0, 0.6, 1.35), parent=G, ink=0.004)
        obj('ntleg', g_cyl(0.03, 0.05, 0.6, 10), mat_toon('#2b2a33'), (0, 0.3, 1.35), parent=G, ink=0.002)
        obj('ncup', g_cyl(0.07, 0.055, 0.12, 16), mat_toon('#f6f1e6'), (-0.08, 0.68, 1.42), parent=G, ink=0.003)
        obj('nband', g_cyl(0.071, 0.064, 0.035, 16), mat_toon('#d23a32'), (-0.08, 0.69, 1.42), parent=G, ink=0)
        obj('nfork', g_cyl(0.005, 0.005, 0.18, 6), mat_toon('#c3cad3'), (-0.06, 0.78, 1.42), (0.3, 0, -0.3), G, ink=0)
        obj('pmbox', g_box(0.26, 0.12, 0.08), mat_toon('#1a1e2a'), (0.15, 0.68, 1.45), parent=G, ink=0.003)
        obj('pm', g_plane(0.24, 0.1), mat_tex('pm7', unlit=True), (0.15, 0.68, 1.491), parent=G, ink=0)
        obj('nstool', g_cyl(0.18, 0.18, 0.05, 16), mat_toon('#d9433a'), (0, 0.42, 0.95), parent=G, ink=0.003)
    return G
STATIONS = [station(k) for k in range(3)]
NSTEAM = puff_pool(LP, 5)
lamp(LP, 0, 3.2, -0.5, energy=160, col=(1.0, 0.95, 0.9), r=1.5)
LSPOT = spot(LP, (0, 4.5, -1.0), (math.radians(-60), 0, 0), energy=500, col=(1.0, 0.95, 0.85), size=1.0, blend=0.5)

def anim_loop(f):
    th = math.radians(FXS.get('theta', 0)); TT.rotation_euler = (0, th, 0)
    a2 = th + math.radians(240); r2 = 1.42
    run_steam(NSTEAM, (math.sin(a2) * r2 - 0.08 * math.cos(a2), 0.95, -2.8 + math.cos(a2) * r2 + 0.08 * math.sin(a2)), f, True, size=0.04, rise=0.4, a=0.5)
    cal = FXS.get('cal', 0)
    for k, o in enumerate(PAGES):
        ph = ((f * 0.035) + k / len(PAGES)) % 1.0
        o.location = (-1.7 + 3.4 * ph + 0.3 * math.sin(k), 2.6 + 0.9 * math.sin(math.pi * ph) - 1.2 * ph * ph, -5.85 + 0.25 * ph); o.scale = (0.7, 0.7, 0.7)
        o.rotation_euler = (0.8 * ph, 2.5 * ph * (1 if k % 2 else -1), 1.5 * ph); o.hide_render = False
    mins = (f - 403) * (6 + 30 * FXS.get('spin', 0)); set_clock(LCLK, mins)
ANIM['loop'] = anim_loop

# ================================================================== THE PHONE FEED ==================================================================
SET_X['phone'] = 240; PH = grp('set_phone', (240, 0, 0)); SETS['phone'] = PH
SET_LOOK['phone'] = ('#3a2a5a', 0.6, 1.3, (1.0, 0.92, 0.95))
obj('pfloor', g_plane(14, 10), mat_toon('#4a3a6a'), (0, 0, -1), (-P2, 0, 0), PH, ink=0)
HX0, HX1, HY0, HY1, WZ = 0.15, 1.65, 0.25, 2.95, -2.75
PW = mat_tex('pwall', rep=(2, 2))
for (x0, x1, y0, y1) in ((-6, HX0, 0, 6), (HX1, 7, 0, 6), (HX0, HX1, 0, HY0), (HX0, HX1, HY1, 6)):
    obj('pwall', g_box(x1 - x0, y1 - y0, 0.1), PW, ((x0 + x1) / 2, (y0 + y1) / 2, WZ - 0.05), parent=PH, ink=0)
BZ = mat_toon('#15151a', 0.25, 0.6)
obj('bez', beams([((HX0 - 0.07, HY0 - 0.07, WZ + 0.02), (HX1 + 0.07, HY0 - 0.07, WZ + 0.02)), ((HX0 - 0.07, HY1 + 0.07, WZ + 0.02), (HX1 + 0.07, HY1 + 0.07, WZ + 0.02)),
                  ((HX0 - 0.07, HY0 - 0.07, WZ + 0.02), (HX0 - 0.07, HY1 + 0.07, WZ + 0.02)), ((HX1 + 0.07, HY0 - 0.07, WZ + 0.02), (HX1 + 0.07, HY1 + 0.07, WZ + 0.02))], 0.1), BZ, parent=PH, ink=0.006)
obj('notch', g_rbox(0.4, 0.08, 0.06, 0.03, 2), BZ, (0.9, HY1 - 0.03, WZ + 0.03), parent=PH, ink=0)
for y_ in (2.2, 1.8): obj('pbtn', g_box(0.05, 0.25, 0.06), BZ, (HX1 + 0.2, y_, WZ + 0.02), parent=PH, ink=0.003, share='pbtn')
obj('sbar', g_plane(1.5, 0.16), mat_tex('statusbar', unlit=True), (0.9, HY1 - 0.09, WZ + 0.06), parent=PH, ink=0)
obj('lbar', g_plane(1.5, 0.26), mat_tex('likebar', unlit=True), (0.9, HY0 + 0.14, WZ + 0.06), parent=PH, ink=0)
STRIP = grp('strip', (0, 0, 0), parent=PH)
for k, tx in enumerate(('wedding', 'paris', 'puproom')):
    cx = 0.9 + 1.8 * k
    obj('vbd', g_plane(1.75, 2.9), mat_tex(tx, unlit=True), (cx, 1.6, -3.6), parent=STRIP, ink=0)
    obj('vfl', g_plane(1.75, 0.9), mat_toon(['#e8f0d8', '#c8b890', '#b88a5a'][k]), (cx, 0.3, -3.15), (-P2, 0, 0), STRIP, ink=0)
CONF = [obj('conf', g_plane(0.04, 0.025), mat_toon(['#e8506a', '#f6f1e6', '#f2c230', '#9fd0e8'][k % 4]), parent=STRIP, ink=0, shadow=False, share='conf%d' % (k % 4)) for k in range(18)]
# the sofa-sized puppy next to the actual sofa
PX = 0.9 + 3.6
SOFA = grp('sofa', (PX + 0.45, 0.3, -3.3), parent=STRIP)
obj('sfs', g_rbox(0.58, 0.18, 0.32, 0.04, 2), mat_toon('#c0392b'), (0, 0.12, 0), parent=SOFA, ink=0.004)
obj('sfb', g_rbox(0.58, 0.24, 0.1, 0.04, 2), mat_toon('#a8302a'), (0, 0.3, -0.14), parent=SOFA, ink=0.004)
for s_ in (-1, 1): obj('sfa', g_rbox(0.08, 0.26, 0.32, 0.03, 2), mat_toon('#a8302a'), (s_ * 0.3, 0.16, 0), parent=SOFA, ink=0.004, share='sfa')
PUP = grp('pup', (PX - 0.1, 0.3, -3.2), parent=STRIP); PM_ = mat_toon('#e2b06a', 0.5, 0.2)
o_ = obj('pbody', g_sphere(1.0, 16, 12), PM_, (0, 0.24, 0), parent=PUP, ink=0.006, smooth=True); o_.scale = (0.3, 0.17, 0.16)
PHEAD = grp('phead', (0.3, 0.4, 0.02), parent=PUP)
o_ = obj('phd', g_sphere(1.0, 14, 10), PM_, parent=PHEAD, ink=0.005, smooth=True); o_.scale = (0.14, 0.13, 0.13)
for s_ in (-1, 1): o_ = obj('pear', g_sphere(1.0, 10, 8), mat_toon('#a8743a'), (0.0, 0.05, s_ * 0.12), (s_ * 0.5, 0, 0), PHEAD, ink=0.003, smooth=True, share='pear'); o_.scale = (0.05, 0.1, 0.03)
for s_ in (-1, 1): obj('peye', g_sphere(0.018, 8, 6), mat_toon('#2b1f1c'), (0.1, 0.03, s_ * 0.05), parent=PHEAD, ink=0, share='peye')
obj('pnose', g_sphere(0.025, 8, 6), mat_toon('#2b1f1c'), (0.14, -0.01, 0), parent=PHEAD, ink=0)
for sx in (-1, 1):
    for sz in (-1, 1): obj('pleg', g_cyl(0.035, 0.035, 0.14, 10), PM_, (sx * 0.17, 0.07, sz * 0.09), parent=PUP, ink=0.003, share='pleg')
PTAIL = grp('ptail', (-0.29, 0.3, 0), parent=PUP); obj('ptl', g_cyl(0.02, 0.012, 0.16, 8), PM_, (0, 0.08, 0), parent=PTAIL, ink=0.003)
HEARTS = [heart3d(PH, ['#e8506a', '#ff8fb0', '#f2c230'][k % 3], 0.8 + 0.3 * (k % 2), 'phrt%d' % k) for k in range(8)]
obj('bean', g_sphere(1.0, 16, 12), mat_toon('#f2c230'), (-1.7, 0.3, -1.9), parent=PH, ink=0.006, smooth=True).scale = (0.4, 0.3, 0.38)
obj('flamp', g_cyl(0.015, 0.015, 1.6, 8), mat_toon('#2b2a33'), (-2.1, 0.8, -2.3), parent=PH, ink=0.002)
obj('flsh', g_cone(0.18, 0.22, 16, True), mat_toon('#f6f1e6', 0.4, 0.2, '#fff0c0', 0.6), (-2.1, 1.65, -2.3), parent=PH, ink=0.004)
lamp(PH, -2.1, 1.55, -2.1, energy=40, col=(1.0, 0.85, 0.6), r=0.3)
SCRL = lamp(PH, 0.9, 1.6, -2.3, energy=120, col=(0.95, 0.97, 1.0), r=1.0)
lamp(PH, -0.5, 2.6, 0.5, energy=120, col=(1.0, 0.92, 0.9), r=1.5)

def anim_phone(f):
    sw = FXS.get('swipe', 0); STRIP.location = (sw, 0, 0)
    for k, o in enumerate(STRIP.children):
        pass
    cf = FXS.get('conf', -1)
    for k, o in enumerate(CONF):
        if cf < 0: o.hide_render = True; continue
        o.hide_render = False; ph = (cf * 1.6 + k / len(CONF)) % 1.0
        o.location = (0.9 - 0.65 + (k * 0.37) % 1.3, 2.9 - 2.5 * ph, -3.2 + 0.1 * math.sin(k)); o.rotation_euler = (f * 0.2 + k, f * 0.15, k)
    PTAIL.rotation_euler = (0, 0, 0.6 * math.sin(f * 0.9)); PHEAD.rotation_euler = (0, 0.15 * math.sin(f * 0.13), 0.08 * math.sin(f * 0.3))
    lk = FXS.get('likes', 0)
    for k, H in enumerate(HEARTS):
        ph = ((f * 0.02) + k / len(HEARTS)) % 1.0; on = lk > 0 and f > 560
        show(H, on)
        if on: H.location = (0.9 + 0.95 * math.sin(k * 2.1) + 0.08 * math.sin(f * 0.1 + k), 0.5 + 2.6 * ph, -2.55); s_ = 0.6 + 0.8 * math.sin(math.pi * ph); H.scale = (s_, s_, s_); H.rotation_euler = (0, 0, 0.3 * math.sin(f * 0.1 + k))
    SCRL.data.energy = 110 + 25 * math.sin(f * 0.3)
ANIM['phone'] = anim_phone

# ================================================================== THE OFFICE ==================================================================
SET_X['office'] = 360; OF = grp('set_office', (360, 0, 0)); SETS['office'] = OF
SET_LOOK['office'] = ('#b8c2ca', 0.4, 0.8, (1.0, 0.97, 0.9))
ORM = grp('oroom', (0, 0, -0.5), parent=OF)
room(ORM, 8.0, 7.0, 2.9, mat_tex('owall', rep=(4, 1)), mat_tex('ofloor', rep=(10, 9)), '#e8ecee', '#6a7888')
obj('owin', g_plane(1.4, 1.15), mat_tex('sunwin', unlit=True), (-0.85, 1.75, -3.985), parent=OF, ink=0)
obj('owf', beams([((-1.55, 1.17, -3.95), (-0.15, 1.17, -3.95)), ((-1.55, 2.33, -3.95), (-0.15, 2.33, -3.95)), ((-1.55, 1.17, -3.95), (-1.55, 2.33, -3.95)),
                  ((-0.15, 1.17, -3.95), (-0.15, 2.33, -3.95)), ((-0.85, 1.17, -3.95), (-0.85, 2.33, -3.95))], 0.035), mat_toon('#f6f8f8'), parent=OF, ink=0.003)
obj('osill', g_box(1.6, 0.06, 0.26), mat_toon('#f6f8f8'), (-0.85, 1.12, -3.87), parent=OF, ink=0.003)
BEAMM = mat_fade('#fff3b0', emit=True); set_alpha(BEAMM, 0.18)
obj('sunbeam', g_plane(1.3, 3.2), BEAMM, (-0.7, 1.0, -2.9), (-1.0, 0.25, 0), OF, ink=0, shadow=False)
SUNL = spot(OF, (-0.85, 2.6, -3.6), (math.radians(-55), 0, 0), energy=600, col=(1.0, 0.95, 0.7), size=0.7, blend=0.4)
# Nora's dim corner desk
obj('odtop', g_box(1.1, 0.05, 0.6), mat_toon('#c8ccd2'), (0.9, 0.74, -2.55), parent=OF, ink=0.006)
for sx in (-1, 1): obj('odl', g_box(0.04, 0.72, 0.55), mat_toon('#8a8f96'), (0.9 + sx * 0.52, 0.36, -2.55), parent=OF, ink=0.003, share='odl')
obj('omon', g_box(0.42, 0.28, 0.03), mat_toon('#2b2a33'), (0.45, 0.98, -2.6), (0, 0.5, 0), OF, ink=0.004)
obj('omst', g_box(0.04, 0.2, 0.04), mat_toon('#2b2a33'), (0.45, 0.82, -2.6), parent=OF, ink=0.002)
for k in range(4): obj('opap', g_box(0.22, 0.01, 0.3), mat_toon('#f6f8f8'), (1.25 + 0.02 * k, 0.775 + 0.01 * k, -2.5), (0, 0.1 * k, 0), OF, ink=0.002)
obj('ochair', g_rbox(0.48, 0.55, 0.08, 0.03, 2), mat_toon('#2b2a33'), (0.9, 0.78, -3.4), parent=OF, ink=0.004)
obj('ocab', g_rbox(0.5, 0.88, 0.45, 0.02, 2), mat_toon('#9aa2aa'), (0.25, 0.44, -3.45), parent=OF, ink=0.005)
for y_ in (0.25, 0.6): obj('ocabh', g_box(0.16, 0.03, 0.02), mat_toon('#5a5f66'), (0.25, y_, -3.22), parent=OF, ink=0, share='ocabh')
OLAMP = lamp(OF, 0.9, 2.2, -2.8, energy=40, col=(0.9, 0.95, 1.0), r=0.3)
OTUBE = obj('otube', g_box(0.9, 0.05, 0.15), mat_emit('#f2f6ff', 1.5), (0.9, 2.6, -2.8), parent=OF, ink=0.002)
# the plant (gets promoted to the window)
PLANT = grp('plant', parent=OF)
obj('ppot', g_cyl(0.11, 0.08, 0.16, 16), mat_toon('#c4532e'), (0, 0.08, 0), parent=PLANT, ink=0.004)
for k in range(7):
    a_ = k * 0.9; o_ = obj('pleaf', g_sphere(1.0, 10, 8), mat_toon('#3f9a4a'), (0.07 * math.cos(a_), 0.24 + 0.05 * (k % 3), 0.07 * math.sin(a_)), (a_, 0, 0.6), PLANT, ink=0.003, smooth=True, share='pleaf'); o_.scale = (0.05, 0.11, 0.025)
PSPK = spark_pool(OF, 10, '#fff3a0', 5)
PROMO = sign(OF, 'promo', 'promoted', 0.6, 0.21, (-0.85, 2.55, -3.95), frame='#f2c230')
# empty colleague desks
for (x_, z_) in ((-2.6, -2.3), (2.8, -2.1)):
    obj('cdtop', g_box(1.1, 0.05, 0.6), mat_toon('#c8ccd2'), (x_, 0.74, z_), parent=OF, ink=0.006, share='cdtop')
    obj('cdmon', g_box(0.42, 0.28, 0.03), mat_toon('#2b2a33'), (x_, 0.98, z_ - 0.15), parent=OF, ink=0.004, share='cdmon')
    obj('cdscr', g_plane(0.38, 0.24), mat_tex('monitor', unlit=True), (x_, 0.98, z_ - 0.13), parent=OF, ink=0, share='cdscr')
    for sx in (-1, 1): obj('cdl', g_box(0.04, 0.72, 0.55), mat_toon('#8a8f96'), (x_ + sx * 0.52, 0.36, z_), parent=OF, ink=0.003, share='odl')
obj('cooler', g_cyl(0.16, 0.16, 0.9, 16), mat_toon('#f6f8f8'), (2.0, 0.45, -3.6), parent=OF, ink=0.004)
obj('coolb', g_cyl(0.14, 0.12, 0.35, 16), mat_toon('#9fd0e8', 0.1, 0.5), (2.0, 1.07, -3.6), parent=OF, ink=0.003)
for x_ in (-2.0, 2.0): obj('ctl', g_box(1.0, 0.05, 0.2), mat_emit('#f2f6ff', 1.2), (x_, 2.85, -2.2), parent=OF, ink=0, share='ctl')
# Nora's personal rain cloud
CLOUD = grp('cloud', (0.9, 1.8, -3.05), parent=OF)
for k, (dx, dy, r_) in enumerate(((-0.12, 0, 0.12), (0.0, 0.05, 0.15), (0.13, 0.0, 0.11), (0.05, -0.04, 0.1))):
    obj('cl', g_sphere(r_, 12, 10), mat_toon('#6a6f7a'), (dx, dy, 0), parent=CLOUD, ink=0.004, smooth=True)
DROPS = [obj('drop', g_cyl(0.006, 0.006, 0.06, 6), mat_toon('#8fd4ff', 0.2, 0.6), parent=OF, ink=0, share='rdrop', shadow=False) for _ in range(10)]
lamp(OF, 0.0, 2.4, -0.8, energy=80, col=(1.0, 0.97, 0.92), r=1.5)

def anim_office(f):
    u = FXS.get('plant', 0)
    a = (0.25, 0.88, -3.4); b = (-0.85, 1.15, -3.82)
    PLANT.location = (lerp(a[0], b[0], u), lerp(a[1], b[1], u) + 0.35 * math.sin(math.pi * u), lerp(a[2], b[2], u)); PLANT.rotation_euler = (0, 2.0 * u, 0.15 * math.sin(math.pi * u * 3))
    run_sparks(PSPK, (PLANT.location[0], PLANT.location[1] + 0.2, PLANT.location[2]), f, 0.02 < u, rad=0.25, size=0.02)
    show(PROMO, u >= 0.98); PROMO.scale = (1, 1, 1) if u < 0.98 else (max(0.01, M_back(clamp((f - 926) / 10))),) * 3
    cl = FXS.get('cloud', 0); show(CLOUD, cl > 0)
    if cl > 0: s_ = max(0.01, M_back(cl)); CLOUD.scale = (s_, s_, s_); CLOUD.location = (0.9 + 0.03 * math.sin(f * 0.1), 1.8, -3.05)
    for k, d in enumerate(DROPS):
        d.hide_render = cl < 1
        if cl >= 1: ph = ((f * 0.06) + k / len(DROPS)) % 1.0; d.location = (0.9 - 0.15 + (k * 0.037) % 0.3, 1.7 - 0.5 * ph, -3.0 + 0.05 * math.sin(k))
    fl = FXS.get('flicker', 0)
    on = 1 if not fl else (0 if (f % 23) < 3 or (f % 41) < 2 else 1)
    OLAMP.data.energy = 40 * on; OTUBE.hide_render = not on
    SUNL.data.energy = 600 + 60 * math.sin(f * 0.05)
ANIM['office'] = anim_office

# ================================================================== THE CLOCK STAGE ==================================================================
SET_X['clock'] = 480; CK = grp('set_clock', (480, 0, 0)); SETS['clock'] = CK
SET_LOOK['clock'] = ('#2a3a6a', 0.55, 1.1, (0.95, 0.95, 1.0))
CRM = grp('croom', (0, 0, -0.5), parent=CK)
room(CRM, 9.0, 7.0, 4.4, mat_tex('cwall', rep=(3, 2)), mat_tex('afloor', rep=(9, 7)), '#1a2448', '#e8b83a')
obj('crug', g_circle(1.6, 40), mat_toon('#c0504a'), (0.6, 0.004, -2.4), (-P2, 0, 0), CK, ink=0)
BIG = clock3d(CK, (0.4, 2.35, -3.92), 1.45, 'bigclock', ring='#e8b83a', hand='#1c2a55', mhand='#d23a32')
HGM = mat_fade('#fff06a', emit=True)
HGLOW = obj('hglow', g_box(0.26, 0.95, 0.01), HGM, (0, 0.33, -0.005), parent=BIG['hr'], ink=0, shadow=False)
for k in range(6):
    gx, gy = (-3.6, 3.4, -3.0, 3.6, -3.9, 3.2)[k], (3.4, 3.3, 1.2, 1.1, 2.2, 2.2)[k]
    obj('gear', g_torus(0.25 + 0.05 * (k % 3), 0.05, 24, 6), mat_toon('#e8b83a', 0.3, 0.6), (gx, gy, -3.95), parent=CK, ink=0.003)
GEARS = [o for o in CK.children if o.name.startswith('gear')]
# the brain
BR = grp('brain', (-1.5, 1.45, -3.2), parent=CK)
obj('ped', g_cyl(0.28, 0.34, 1.1, 20), mat_toon('#f6f1e6'), (0, -0.9, 0), parent=BR, ink=0.006)
BRM = mat_toon('#f2a7b8', 0.45, 0.3)
for k in range(9):
    a_ = k * 0.7; o_ = obj('blob', g_sphere(1.0, 14, 10), BRM, (0.28 * math.cos(a_), 0.05 + 0.12 * math.sin(k * 1.3), 0.12 * math.sin(a_)), (k, 0, 0), BR, ink=0.006, smooth=True, share='blob'); o_.scale = (0.24, 0.2, 0.2)
for k in range(5): obj('fold', g_tube([(-0.4 + 0.18 * k, 0.05, 0.2), (-0.35 + 0.18 * k, 0.18, 0.22), (-0.42 + 0.18 * k, 0.28, 0.12)], 0.012, 5), mat_toon('#d87a90'), parent=BR, ink=0)
SIREN = grp('siren', (-0.35, 0.42, 0), parent=BR)
obj('sb', g_cyl(0.1, 0.1, 0.06, 16), mat_toon('#2b2a33'), (0, 0, 0), parent=SIREN, ink=0.003)
SDM = mat_toon('#ff3a2a', 0.2, 0.4, '#ff3a2a', 1.0); SDOME = obj('sd', g_sphere(0.09, 14, 10), SDM, (0, 0.06, 0), parent=SIREN, ink=0.003, smooth=True)
SBEAM = grp('sbeam', (0, 0.08, 0), parent=SIREN); SBM = mat_fade('#ff5a4a', emit=True); set_alpha(SBM, 0.35)
for s_ in (-1, 1): obj('sbm', g_cone(0.18, 0.9, 12, True), SBM, (s_ * 0.45, 0, 0), (0, 0, s_ * P2), SBEAM, ink=0, shadow=False)
SLIGHT = lamp(CK, -1.85, 2.0, -2.9, energy=0, col=(1.0, 0.2, 0.15), r=0.2)
BULB = grp('bulb', (0.35, 0.45, 0), parent=BR)
BLM = mat_toon('#d8dce2', 0.2, 0.3, '#fff3a0', 0.0); obj('bg', g_sphere(0.08, 14, 10), BLM, (0, 0.05, 0), parent=BULB, ink=0.003, smooth=True)
obj('bbase', g_cyl(0.04, 0.045, 0.06, 12), mat_toon('#8a8f96'), (0, -0.04, 0), parent=BULB, ink=0.002)
for k in range(4): obj('web', g_tube([(-0.05, 0.12, 0.06), (0.0 + 0.03 * k, 0.02 + 0.03 * k, 0.09), (0.08, -0.06, 0.05)], 0.002, 3), mat_toon('#f6f1e6'), parent=BULB, ink=0)
sign(BR, 'chg', 'change', 0.5, 0.16, (-0.45, 0.78, 0.05), frame='#ffffff')
sign(BR, 'prg', 'progress', 0.5, 0.16, (0.45, 0.78, 0.05), frame='#8a8f96')
lamp(CK, 0.3, 3.0, -1.0, energy=180, col=(1.0, 0.95, 0.9), r=1.5)
CSP = spot(CK, (0.4, 4.0, -1.4), (math.radians(-70), 0, 0), energy=500, col=(1.0, 0.95, 0.8), size=0.9, blend=0.5)

def anim_clock(f):
    set_clock(BIG, FXS.get('mins', 608))
    gl = FXS.get('glow', 0); HGLOW.hide_render = gl <= 0; set_alpha(HGM, 0.55 + 0.35 * math.sin(f * 0.5))
    for k, gobj in enumerate(GEARS): gobj.rotation_euler = (0, 0, f * 0.01 * (1 if k % 2 else -1))
    sr = FXS.get('siren', 0); SBEAM.rotation_euler = (0, f * 0.35 * sr, 0); show(SBEAM, sr > 0.5)
    fl = 0.5 + 0.5 * math.sin(f * 0.8)
    SDM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.3 + 2.5 * sr * fl
    SLIGHT.data.energy = 60 * sr * fl
    b_ = FXS.get('bulb', 0); BLM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.15 * b_ * (0.5 + 0.5 * math.sin(f * 0.15))
ANIM['clock'] = anim_clock

# ================================================================== THEN / NOW GALLERY ==================================================================
SET_X['gallery'] = 600; GA = grp('set_gallery', (600, 0, 0)); SETS['gallery'] = GA
SET_LOOK['gallery'] = ('#e8e4dc', 0.7, 1.5, (1.0, 0.96, 0.9))
obj('gfo', g_plane(9, 7), mat_tex('gfloorold', rep=(9, 7)), (-4.5, 0, -0.5), (-P2, 0, 0), GA, ink=0)
obj('gfn', g_plane(9, 7), mat_tex('gfloornew', rep=(9, 7)), (4.5, 0, -0.5), (-P2, 0, 0), GA, ink=0)
obj('gwo', g_plane(9, 4), mat_tex('gold', rep=(3, 1)), (-4.5, 2.0, -3.6), parent=GA, ink=0)
obj('gwn', g_plane(9, 4), mat_tex('gnew', rep=(3, 1)), (4.5, 2.0, -3.6), parent=GA, ink=0)
obj('gdiv', g_box(0.22, 3.4, 1.7), mat_toon('#f6f1e6'), (0, 1.7, -2.75), parent=GA, ink=0.008)
sign(GA, 'sthen', 'then', 1.8, 0.44, (-2.45, 2.75, -3.57), frame='#ffffff')
sign(GA, 'snow', 'now', 1.8, 0.44, (2.45, 2.75, -3.57), frame='#f2c230')
RAIN = [obj('gr', g_cyl(0.005, 0.005, 0.12, 5), mat_toon('#b8c8d8'), parent=GA, ink=0, share='grain', shadow=False) for _ in range(24)]
GSUN = obj('gsun', g_circle(0.35, 32), mat_emit('#fff3a0', 2), (5.6, 3.2, -3.55), parent=GA, ink=0, shadow=False)
GRAYS = [obj('gray', g_box(0.05, 0.5, 0.01), mat_emit('#fff3a0', 2), parent=GA, ink=0, share='gray', shadow=False) for _ in range(10)]
# (1) burnt noodles: stove, pan, smoke
obj('gst', g_rbox(0.6, 0.85, 0.5, 0.03, 2), mat_toon('#d8dce2'), (-4.75, 0.425, -2.35), parent=GA, ink=0.006)
obj('gpan', g_cyl(0.16, 0.14, 0.05, 18), mat_toon('#1a1418'), (-4.75, 0.88, -2.35), parent=GA, ink=0.003)
obj('gpanh', g_box(0.3, 0.025, 0.04), mat_toon('#1a1418'), (-4.45, 0.89, -2.3), (0, 0.4, 0), GA, ink=0.002)
GFL = [obj('gfl', g_cone(0.03, 0.09, 8), mat_emit('#ff8a2a', 4), (-4.75 + 0.1 * math.cos(k * 1.3), 0.93, -2.35 + 0.1 * math.sin(k * 1.3)), parent=GA, ink=0, share='gfl', shadow=False) for k in range(5)]
GSMOKE = puff_pool(GA, 7, '#4a4a52')
# (2) bus stop (old) + leaving bus
sign(GA, 'stop1', 'stopsign', 0.3, 0.3, (-3.35, 1.85, -2.2), frame='#ffffff'); obj('pole1', g_cyl(0.025, 0.025, 1.9, 8), mat_toon('#8a8f96'), (-3.35, 0.95, -2.23), parent=GA, ink=0.002)
BUS1 = bus3d(GA, 'bus1'); BEXH = puff_pool(GA, 5, '#8a8a92')
# (3) ringing phone
obj('gptab', g_cyl(0.25, 0.25, 0.04, 20), mat_toon('#8a8f96'), (-2.25, 0.7, -2.3), parent=GA, ink=0.004); obj('gptl', g_cyl(0.03, 0.05, 0.7, 10), mat_toon('#5a5f66'), (-2.25, 0.35, -2.3), parent=GA, ink=0.002)
GPH = grp('gph', (-2.25, 0.93, -2.3), parent=GA)
obj('gphb', g_rbox(0.24, 0.4, 0.04, 0.03, 2), mat_toon('#1a1418'), (0, 0, 0), parent=GPH, ink=0.004)
obj('gphs', g_plane(0.2, 0.33), mat_tex('ringing', unlit=True), (0, 0, 0.022), parent=GPH, ink=0)
GRINGS = []
for k in range(3):
    m = mat_fade('#ff5a4a', emit=True); GRINGS.append({'o': obj('grg', g_torus(1.0, 0.04, 32, 6, math.pi * 0.7), m, (-2.25, 0.93, -2.27), (0, 0, P2 * 0.35), GA, ink=0, shadow=False), 'm': m})
# (4) the empty piggy bank
obj('gped1', g_cyl(0.22, 0.25, 0.8, 18), mat_toon('#c8ccd2'), (-1.0, 0.4, -2.35), parent=GA, ink=0.005)
PIG1 = piggy3d(GA, (-1.0, 0.8, -2.35), 1.2, 'pig1')
sign(GA, 'zero', 'zero', 0.8, 0.44, (-1.05, 1.85, -3.55), frame='#ffffff')
MOTH = grp('moth', parent=GA); obj('mb', g_sphere(0.02, 8, 6), mat_toon('#8a7a6a'), parent=MOTH, ink=0.002)
MW = [obj('mw', g_plane(0.05, 0.035), mat_toon('#c8b8a0'), (s_ * 0.028, 0.005, 0), parent=MOTH, ink=0.001, share='mw', shadow=False) for s_ in (-1, 1)]
# (5) lasagna from scratch
obj('gctr', g_rbox(0.8, 0.9, 0.5, 0.03, 2), mat_toon('#f6f1e6'), (1.55, 0.45, -2.35), parent=GA, ink=0.006)
obj('gctt', g_box(0.86, 0.04, 0.55), mat_toon('#4fa3a0'), (1.55, 0.92, -2.35), parent=GA, ink=0.004)
obj('glas', g_box(0.36, 0.08, 0.24), mat_toon('#2f6b8a'), (1.5, 0.98, -2.35), parent=GA, ink=0.004)
obj('glas2', g_box(0.32, 0.05, 0.2), mat_toon('#e8a43a'), (1.5, 1.04, -2.35), parent=GA, ink=0.003)
obj('glas3', g_box(0.32, 0.012, 0.2), mat_toon('#c0392b'), (1.5, 1.03, -2.35), parent=GA, ink=0)
for k in range(3): obj('tom', g_sphere(0.045, 10, 8), mat_toon('#d23a32'), (1.82 + 0.05 * k, 0.985, -2.25 - 0.04 * k), parent=GA, ink=0.003, smooth=True, share='tom')
obj('rpin', g_cyl(0.03, 0.03, 0.4, 10), mat_toon('#d8a05a'), (1.2, 0.97, -2.25), (0, 0.3, P2), GA, ink=0.003)
GLSTEAM = puff_pool(GA, 6)
# (6) bus stop (new) + arriving bus
sign(GA, 'stop2', 'stopsign', 0.3, 0.3, (2.05, 1.85, -2.2), frame='#ffffff'); obj('pole2', g_cyl(0.025, 0.025, 1.9, 8), mat_toon('#8a8f96'), (2.05, 0.95, -2.23), parent=GA, ink=0.002)
BUS2 = bus3d(GA, 'bus2')
# (7) calling the bank
obj('gctab', g_cyl(0.25, 0.25, 0.04, 20), mat_toon('#f6f1e6'), (4.0, 0.7, -2.3), parent=GA, ink=0.004); obj('gctl', g_cyl(0.03, 0.05, 0.7, 10), mat_toon('#5a5f66'), (4.0, 0.35, -2.3), parent=GA, ink=0.002)
obj('gmug', g_cyl(0.05, 0.05, 0.1, 14), mat_toon('#e8506a'), (4.05, 0.77, -2.25), parent=GA, ink=0.003)
BANKP = grp('bankp', (4.05, 1.65, -2.75), parent=GA)
obj('bpb', g_rbox(0.38, 0.6, 0.04, 0.04, 2), mat_toon('#1a1418'), (0, 0, 0), parent=BANKP, ink=0.004)
obj('bps', g_plane(0.33, 0.53), mat_tex('bank', unlit=True), (0, 0, 0.022), parent=BANKP, ink=0)
BSPK = spark_pool(GA, 8, '#9fd0e8', 4)
GMSTEAM = puff_pool(GA, 4)
# (8) $4 a day
obj('gped2', g_cyl(0.24, 0.27, 0.8, 18), mat_toon('#f2c230'), (5.2, 0.4, -2.35), parent=GA, ink=0.005)
PIG2 = piggy3d(GA, (5.2, 0.8, -2.35), 1.6, 'pig2')
CNT_M = {v: mat_tex('c%d' % v, unlit=True) for v in (4, 120, 730, 1460, 2920, 4380)}
CNTG = grp('cnt', (5.05, 2.0, -3.55), parent=GA)
obj('cntf', g_box(1.25, 0.5, 0.03), mat_toon('#f2c230'), (0, 0, -0.02), parent=CNTG, ink=0.004)
CNT = obj('cntp', g_plane(1.2, 0.44), CNT_M[4], (0, 0, 0), parent=CNTG, ink=0)
sign(GA, 'perday', 'perday', 0.6, 0.21, (5.05, 1.5, -3.55), frame='#2f9a4a')
STACKS = []
for k in range(4):
    G = grp('stk', (4.65 + 0.12 * (k % 2), 0.0, -2.05 - 0.13 * k), parent=GA); STACKS.append(G)
    for j in range(8): obj('sc', g_cyl(0.05, 0.05, 0.014, 16), mat_toon('#e8b83a', 0.3, 0.6), (0, 0.007 + j * 0.016, 0), parent=G, ink=0.002, share='stkc')
DCOINS = [obj('dc', g_cyl(0.045, 0.045, 0.012, 16), mat_toon('#e8b83a', 0.3, 0.6), parent=GA, ink=0.002, share='dcoin') for _ in range(8)]
CONF2 = [obj('conf2', g_plane(0.05, 0.03), mat_toon(['#e8506a', '#f6f1e6', '#f2c230', '#2f9a4a'][k % 4]), parent=GA, ink=0, shadow=False, share='cnf%d' % (k % 4)) for k in range(24)]
lamp(GA, -3.0, 2.8, -0.8, energy=110, col=(0.85, 0.9, 1.0), r=2.0)
lamp(GA, 3.0, 2.8, -0.8, energy=170, col=(1.0, 0.92, 0.75), r=2.0)

def anim_gallery(f):
    for k, d in enumerate(RAIN):
        ph = ((f * 0.05) + k / len(RAIN)) % 1.0; d.location = (-6.8 + (k * 0.27) % 6.5, 3.4 - 3.3 * ph, -3.3 + 0.9 * ((k * 0.37) % 1.0)); d.rotation_euler = (0, 0, 0.15)
    GSUN.scale = (1 + 0.05 * math.sin(f * 0.2),) * 3
    for k, r_ in enumerate(GRAYS):
        a_ = k * 0.628 + f * 0.01; r_.location = (5.6 + 0.55 * math.cos(a_), 3.2 + 0.55 * math.sin(a_), -3.56); r_.rotation_euler = (0, 0, a_ - P2)
    sm = FXS.get('smoke', 0)
    run_steam(GSMOKE, (-4.75, 0.95, -2.35), f, True, drift=(0.3, -0.2), size=0.1, rise=1.0, a=0.7)
    for k, fl in enumerate(GFL): fl.scale = (1, 0.7 + 0.6 * abs(math.sin(f * 0.7 + k)), 1)
    bo = FXS.get('busOld', 596.5) - 600; run_bus(BUS1, bo, f)
    run_steam(BEXH, (bo + 1.15, 0.25, -2.75), f, True, drift=(0.6, 0.0), size=0.07, rise=0.2, a=0.5, sp=0.05)
    rg = FXS.get('ring', 0)
    GPH.location = (-2.25 + (0.01 * math.sin(f * 3.1) if rg else 0), 0.93, -2.3); GPH.rotation_euler = (-0.3, 0, (0.08 * math.sin(f * 2.7) if rg else 0))
    for k, p in enumerate(GRINGS):
        o = p['o']; o.hide_render = not rg
        if rg: ph = ((f * 0.06) + k / 3) % 1.0; s_ = 0.15 + 0.35 * ph; o.scale = (s_, s_, s_); set_alpha(p['m'], 0.9 * (1 - ph))
    a_ = f * 0.12; MOTH.location = (-1.0 + 0.25 * math.cos(a_), 1.25 + 0.12 * math.sin(f * 0.21), -2.3 + 0.15 * math.sin(a_))
    for s_, w in zip((-1, 1), MW): w.rotation_euler = (0, s_ * 0.9 * math.sin(f * 2.5), 0)
    run_steam(GLSTEAM, (1.5, 1.08, -2.35), f, True, size=0.06, rise=0.6, a=0.55)
    bn = FXS.get('busNew', 607.8) - 600; run_bus(BUS2, bn, f)
    BANKP.location = (4.05, 1.65 + 0.04 * math.sin(f * 0.1), -2.75); BANKP.rotation_euler = (0, 0, 0.05 * math.sin(f * 0.07))
    run_sparks(BSPK, (4.05, 1.65, -2.7), f, FXS.get('sparkle', 0) > 0, rad=0.4, size=0.02)
    run_steam(GMSTEAM, (4.05, 0.85, -2.25), f, True, size=0.03, rise=0.35, a=0.45)
    cnt = FXS.get('count', 0); CNTG.hide_render = cnt == 0
    for o in CNTG.children: o.hide_render = cnt == 0
    if cnt: CNT.active_material = CNT_M[cnt]; pulse = 1 + 0.06 * max(0, math.sin(f * 0.6)); CNTG.scale = (pulse, pulse, 1)
    st = FXS.get('stack', 0)
    for k, G in enumerate(STACKS): s_ = max(0.01, clamp(st * 4 - k)); G.scale = (1, s_, 1)
    co = FXS.get('coins', 0)
    for k, c_ in enumerate(DCOINS):
        c_.hide_render = not co
        if co: ph = ((f * 0.05) + k / len(DCOINS)) % 1.0; c_.location = (5.2 + 0.02 * math.sin(k), 2.2 - 1.6 * ph, -2.35); c_.rotation_euler = (P2, f * 0.3 + k, 0)
    PIG2.rotation_euler = (0, 0, 0.05 * math.sin(f * 0.4)) if co else (0, 0, 0)
    pt = FXS.get('party', -1)
    for k, o in enumerate(CONF2):
        if pt < 0: o.hide_render = True; continue
        o.hide_render = False; ph = (pt * 1.8 + k / len(CONF2)) % 1.0
        o.location = (4.4 + (k * 0.29) % 1.6, 2.8 - 2.6 * ph, -2.4 + 0.5 * ((k * 0.41) % 1.0)); o.rotation_euler = (f * 0.2 + k, f * 0.17, k)
ANIM['gallery'] = anim_gallery

# ---- atmospheric haze (non-scattering, set-coloured)
_W = bpy.context.scene.world; _wnt = _W.node_tree
_wout = [n_ for n_ in _wnt.nodes if n_.type == 'OUTPUT_WORLD'][0]
HAZE = _wnt.nodes.new('ShaderNodeVolumePrincipled'); _wnt.links.new(HAZE.outputs[0], _wout.inputs['Volume'])
HAZE.inputs['Color'].default_value = (0, 0, 0, 1); HAZE.inputs['Density'].default_value = 0.0
try:
    S.eevee.volumetric_start = 1.0; S.eevee.volumetric_end = 80.0; S.eevee.volumetric_tile_size = '16'; S.eevee.volumetric_samples = 16
except Exception: pass
SET_HAZE = {'apt': (0.003, '#fff0d8'), 'aptn': (0.006, '#3a3a7a'), 'loop': (0.008, '#5a6a8a'), 'phone': (0.008, '#5a3a8a'), 'office': (0.004, '#f2f6f8'),
            'clock': (0.008, '#3a4a9a'), 'gallery': (0.003, '#f2eee6')}
def set_haze(setname):
    d_, col_ = SET_HAZE.get(setname, (0.0, '#ffffff')); c_ = hexc(col_)
    HAZE.inputs['Density'].default_value = d_
    HAZE.inputs['Emission Color'].default_value = c_; HAZE.inputs['Emission Strength'].default_value = d_ * 0.85
def animate_sets(f, setname):
    sun.rotation_euler = (math.radians(50), 0, math.radians(-25))
    for o_ in FXG.children_recursive: o_.hide_render = True
    set_haze(setname)
    if setname in ANIM: ANIM[setname](f)
