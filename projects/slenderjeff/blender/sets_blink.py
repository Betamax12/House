# Blink Man sets (passed to blender/build.py with --sets).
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

# Under-Bed Bob: round furry purple under-bed monster (Ricks look: flat toon colour, thick ink, big white eyes, flat teeth).
# Y-up, faces +z. make_bob(name, parent, size) -> dict ; pose_bob(b, t, jaw=0, look=0, reach=0, squash=0, blink=0)
def make_bob(name='bob', parent=None, size=1.0):
    M = mat_toon('#7a4fc4', 0.7, 0.1); MD = mat_toon('#5d3a9e', 0.75, 0.05); INK = mat_toon('#16141a', 0.5, 0.2)
    MOUTH = mat_toon('#3a0f22', 0.6, 0.1); TOOTH = mat_toon('#fbf8ee', 0.4, 0.3); WHITE = mat_toon('#ffffff', 0.4, 0.3)
    R = grp(name, (0, 0, 0), (0, 0, 0), parent); B_ = grp(name + '_b', (0, 0, 0), (0, 0, 0), R); B_.scale = (size, size, size)
    body = obj(name + 'body', g_sphere(0.42, 28, 18), M, (0, 0.27, 0), parent=B_, ink=0.014, smooth=True); body.scale = (1.25, 0.66, 1.0)
    # fur tufts round the top and sides
    import random as _r; rr = _r.Random(7)
    for i in range(34):
        a = rr.uniform(0, 2 * math.pi); el = rr.uniform(0.25, 1.2)
        x, y, z = 0.52 * math.cos(a) * math.cos(el * 0.9), 0.27 + 0.28 * math.sin(el), 0.42 * math.sin(a) * math.cos(el * 0.9)
        if z > 0.2 and y < 0.42: continue   # keep the face clear
        n = Vector((x / 1.25, (y - 0.27) / 0.66, z)).normalized()
        q = Vector((0, 1, 0)).rotation_difference(n).to_euler()
        obj(name + 'fur', g_cone(0.05, 0.13, 6), M if i % 3 else MD, (x, y, z), (q.x, q.y, q.z), B_, ink=0.006)
    # eyes on top of the body
    eyes = []
    for sx in (-1, 1):
        E = grp(name + '_e', (sx * 0.17, 0.5, 0.2), (0, 0, 0), B_)
        obj(name + 'eyew', g_sphere(0.11, 16, 12), WHITE, (0, 0, 0), parent=E, ink=0.008, smooth=True)
        p = obj(name + 'eyep', g_sphere(0.045, 12, 8), INK, (0, 0.0, 0.095), parent=E, ink=0, smooth=True)
        lid = obj(name + 'lid', g_sphere(0.116, 16, 12), M, (0, 0, 0), parent=E, ink=0.008, smooth=True); lid.scale = (1, 0.05, 1)
        eyes.append((E, p, lid))
    # antennae with little balls
    ants = []
    for sx in (-1, 1):
        A = grp(name + '_a', (sx * 0.08, 0.55, 0.02), (0, 0, sx * -0.35), B_)
        obj(name + 'ant', g_cyl(0.014, 0.018, 0.22, 8), MD, (0, 0.11, 0), parent=A, ink=0.004)
        obj(name + 'antb', g_sphere(0.04, 10, 8), mat_toon('#f5c518', 0.5, 0.2), (0, 0.23, 0), parent=A, ink=0.005, smooth=True)
        ants.append(A)
    # wide mouth: dark inside, flat top teeth, a jaw that drops with its own teeth
    m = obj(name + 'mouth', g_sphere(0.2, 20, 12), MOUTH, (0, 0.24, 0.34), parent=B_, ink=0.008, smooth=True); m.scale = (1.55, 0.25, 0.45)
    for k in range(-4, 5):
        obj(name + 'tt', g_box(0.05, 0.055, 0.03), TOOTH, (k * 0.058, 0.27, 0.41 - 0.0035 * k * k), parent=B_, ink=0.004)
    J = grp(name + '_j', (0, 0.24, 0.0), (0, 0, 0), B_)
    ch_ = obj(name + 'chin', g_sphere(0.2, 20, 12), M, (0, -0.06, 0.3), parent=J, ink=0.01, smooth=True); ch_.scale = (1.5, 0.32, 0.5)
    for k in range(-3, 4):
        obj(name + 'tb', g_box(0.05, 0.045, 0.03), TOOTH, (k * 0.062, -0.02, 0.385 - 0.0035 * k * k), parent=J, ink=0.004)
    # little arms (long reach when grabbing)
    arms = []
    for sx in (-1, 1):
        Ar = grp(name + '_arm', (sx * 0.48, 0.22, 0.1), (0, 0, sx * -1.1), B_)
        obj(name + 'arm', g_cyl(0.035, 0.04, 0.3, 8), M, (0, -0.15, 0), parent=Ar, ink=0.006)
        h = obj(name + 'hand', g_sphere(0.065, 10, 8), M, (0, -0.32, 0), parent=Ar, ink=0.006, smooth=True); h.scale = (1, 0.8, 1.2)
        arms.append(Ar)
    # the sock hat: a lost striped sock, toe flopped over
    S_ = grp(name + '_sock', (-0.2, 0.43, -0.12), (0.1, 0, 0.35), B_)
    cols = ('#f2efe8', '#d8342c')
    for i in range(5):
        obj(name + 'sk', g_cyl(0.12 - 0.006 * i, 0.125 - 0.006 * i, 0.055, 14), mat_toon(cols[i % 2], 0.6, 0.1), (0, 0.027 + 0.055 * i, 0), parent=S_, ink=0.006)
    obj(name + 'toe', g_sphere(0.1, 12, 10), mat_toon('#d8342c', 0.6, 0.1), (0.09, 0.3, 0), parent=S_, ink=0.006, smooth=True)
    return {'root': R, 'body': B_, 'eyes': eyes, 'ants': ants, 'jaw': J, 'arms': arms, 'sock': S_}

def pose_bob(b, t, jaw=0.0, look=0.0, reach=0.0, squash=0.0, blink=0.0, chew=0.0):
    j = jaw + chew * (0.5 + 0.5 * math.sin(t * 16))
    b['jaw'].location = (0, 0.24 - 0.13 * j, 0)
    b['body'].scale = tuple(v * s for v, s in zip((1, 1, 1), (1 + 0.08 * squash, 1 - 0.15 * squash + 0.02 * math.sin(t * 2.4), 1 + 0.06 * squash)))
    for i, (E, p, lid) in enumerate(b['eyes']):
        p.location = (0.04 * look, 0.0, 0.095)
        lid.scale = (1, max(0.02, blink), 1); lid.location = (0, 0.11 * (1 - blink), 0); lid.hide_render = blink < 0.05
    for i, A in enumerate(b['ants']):
        sx = -1 if i == 0 else 1
        A.rotation_euler = (0.15 * math.sin(t * 3 + i), 0, sx * -0.35 + 0.12 * math.sin(t * 4.2 + i * 1.3))
    for i, Ar in enumerate(b['arms']):
        sx = -1 if i == 0 else 1
        Ar.rotation_euler = (-1.4 * reach, 0, sx * (-1.1 + 0.7 * reach))
        Ar.scale = (1, 1 + 2.2 * reach, 1)
    b['sock'].rotation_euler = (0.1, 0, 0.35 + 0.06 * math.sin(t * 2.0))
# ================================================================== THE WHEEL STAGE ('stage': two card wheels + the VS split) ==================================================================
SET_X['stage'] = 0; SG = grp('set_stage', (0, 0, 0)); SETS['stage'] = SG
SET_LOOK['stage'] = ('#0a0a18', 0.35, 0.25, (0.7, 0.7, 1.0))
obj('gfloor', g_plane(14, 10), mat_toon('#14142a', 0.35, 0.5), (0, 0.001, 0), (-P2, 0, 0), SG, ink=0)
obj('gfloorR', g_plane(7, 10), mat_toon('#3a0d18', 0.35, 0.5), (-3.5, 0.003, 0), (-P2, 0, 0), SG, ink=0)
obj('gfloorB', g_plane(7, 10), mat_toon('#0d1f3e', 0.35, 0.5), (3.5, 0.003, 0), (-P2, 0, 0), SG, ink=0)
obj('gwall', g_box(14, 7, 0.2), mat_toon('#0c0c1c', 0.6, 0.1), (0, 3.5, -4.2), parent=SG, ink=0)
obj('gsplit', g_box(0.05, 7, 0.05), mat_emit('#ffffff', 2.0), (0, 3.5, -4.08), (0, 0, -0.18), SG, ink=0)
WHEELS = {}
def wheel(key, x, col, kinds):
    G = grp('gwheel' + key, (x, 2.35, -3.6), parent=SG)
    obj('gwpost', g_box(0.16, 2.35, 0.16), mat_toon('#2a2a3a'), (0, -1.18, -0.2), parent=G, ink=0.004)
    D_ = grp('gwdisc' + key, (0, 0, 0), parent=G)
    obj('gwd', g_cyl(1.45, 1.45, 0.1, 48), mat_toon('#16162a', 0.3, 0.5), (0, 0, 0), (P2, 0, 0), D_, ink=0.006)
    obj('gwrim', g_torus(1.45, 0.05, 48, 8), mat_emit(col, 2.2), (0, 0, 0.04), parent=D_, ink=0)
    cards = []
    for i, k in enumerate(kinds):
        a = P2 + i * 2 * math.pi / len(kinds)
        c = grp('gwc' + key, (1.0 * math.cos(a), 1.0 * math.sin(a), 0.07), (0, 0, a - P2), D_)
        obj('gwcp', g_plane(0.5, 0.7), mat_tex('card_' + k, unlit=True), (0, 0, 0), parent=c, ink=0.003, shadow=False); cards.append(c)
    obj('gwhub', g_cyl(0.18, 0.18, 0.14, 24), mat_toon(col, 0.3, 0.4), (0, 0, 0.08), (P2, 0, 0), D_, ink=0.004)
    obj('gwptr', g_cone(0.13, 0.3, 3), mat_emit('#ffffff', 2.5), (0, 1.62, 0.12), (math.pi, 0, 0), G, ink=0.004)
    WHEELS[key] = {'g': G, 'd': D_, 'cards': cards}
wheel('R', -1.75, '#ff3b3b', ['blink', 'vent', 'knock', 'lamp', 'tooth', 'static'])
wheel('B', 1.75, '#3fa8ff', ['bob', 'moth', 'ned', 'knight', 'dog', 'cat'])
obj('glblR', g_plane(1.7, 0.5), mat_tex('lbl_hunt', alpha=True, unlit=True), (-1.75, 4.35, -3.55), parent=SG, ink=0, shadow=False)
obj('glblB', g_plane(1.7, 0.5), mat_tex('lbl_save', alpha=True, unlit=True), (1.75, 4.35, -3.55), parent=SG, ink=0, shadow=False)
VSB = grp('gvs', (0, 1.25, 0.2), parent=SG)
obj('gvsp', g_plane(0.9, 0.9), mat_tex('vs', alpha=True, unlit=True), (0, 0, 0), parent=VSB, ink=0, shadow=False)
PLATF = []
for x_, col in ((-1.6, '#ff3b3b'), (1.6, '#3fa8ff')):
    obj('gplat', g_cyl(0.85, 0.9, 0.12, 40), mat_toon('#1a1a26', 0.3, 0.5), (x_, 0.06, -0.6), parent=SG, ink=0.006)
    PLATF.append(obj('gplring', g_torus(0.87, 0.03, 48, 6), mat_emit(col, 2.5), (x_, 0.12, -0.6), (P2, 0, 0), SG, ink=0))
STAGEL = [lamp(SG, -2.2, 2.6, 0.8, 260, (1.0, 0.25, 0.25), 0.6), lamp(SG, 2.2, 2.6, 0.8, 260, (0.25, 0.55, 1.0), 0.6), lamp(SG, 0, 4.5, 2.5, 60, (0.8, 0.8, 1.0), 2.0)]
def anim_stage(f):
    for k, W_ in WHEELS.items():
        W_['d'].rotation_euler = (0, 0, math.radians(FXS.get('wheel' + k, 0.0)))
        win = FXS.get('win' + k, 0.0)
        for i, c in enumerate(W_['cards']):
            s_ = 1.0 + (0.55 * win if i == 0 else 0.0); c.scale = (s_, s_, s_); c.location.z = 0.07 + (0.25 * win if i == 0 else 0)
    v = FXS.get('vs', 0.0); show(VSB, v > 0.01); VSB.scale = (max(0.001, v),) * 3; VSB.rotation_euler = (0, 0, math.radians(8 * math.sin(f * 0.2)))
ANIM['stage'] = anim_stage

# ================================================================== THE HOUSE ('house': bedroom x -3..3, z -3..3; door in the right wall; hallway x 3..12) ==================================================================
SET_X['house'] = 120; HS = grp('set_house', (120, 0, 0)); SETS['house'] = HS
SET_LOOK['house'] = ('#0e1630', 0.4, 0.3, (0.6, 0.7, 1.0))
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
obj('NOCEILh', g_plane(6.4, 7.2), mat_toon('#1a2244'), (0, 3.0, 0.5), (P2, 0, 0), HS, ink=0)
WF = mat_toon('#e8e0d0', 0.5, 0.2)
obj('hdframe', beams([((3.0, 0, -0.52), (3.0, 2.22, -0.52)), ((3.0, 0, 0.52), (3.0, 2.22, 0.52)), ((3.0, 2.22, -0.52), (3.0, 2.22, 0.52))], 0.05), WF, parent=HS, ink=0.004)
DOOR = grp('hdoor', (2.98, 0, -0.5), parent=HS)     # hinged at z=-0.5, swings into the bedroom
obj('hdoorp', g_rbox(0.06, 2.15, 0.98, 0.02, 2), mat_toon('#d8cbb4', 0.6, 0.1), (0, 1.08, 0.49), parent=DOOR, ink=0.005)
obj('hknob', g_sphere(0.04, 10, 8), mat_toon('#d8b04a', 0.3, 0.6), (-0.06, 1.0, 0.85), parent=DOOR, ink=0.002, smooth=True)
obj('hwinframe', beams([((-1.0, 1.0, -2.98), (0.4, 1.0, -2.98)), ((-1.0, 2.2, -2.98), (0.4, 2.2, -2.98)), ((-1.0, 1.0, -2.98), (-1.0, 2.2, -2.98)), ((0.4, 1.0, -2.98), (0.4, 2.2, -2.98)), ((-0.3, 1.0, -2.98), (-0.3, 2.2, -2.98))], 0.04), WF, parent=HS, ink=0.004)
obj('hsky', g_plane(6, 3), mat_tex('nightsky', unlit=True), (-0.3, 1.6, -5.0), parent=HS, ink=0)
for s_, x_ in ((-1, -1.15), (1, 0.55)): obj('hcurt', g_rbox(0.34, 1.5, 0.06, 0.02, 1), mat_toon('#3f5aa8', 0.7, 0.1), (x_, 1.75, -2.9), parent=HS, ink=0.004)
# the bed: along the left wall, head at the back; open underneath (y 0..0.5) for Bob
BED = grp('hbed', (-2.3, 0, -1.4), parent=HS)
BW = mat_toon('#6a4a8a', 0.5, 0.2)
for sx in (-0.52, 0.52):
    for sz in (-0.98, 0.98): obj('hbleg', g_box(0.09, 0.5, 0.09), BW, (sx, 0.25, sz), parent=BED, ink=0.003, share='hbleg')
obj('hbframe', g_rbox(1.16, 0.14, 2.06, 0.03, 2), BW, (0, 0.55, 0), parent=BED, ink=0.006)
obj('hbmat', g_rbox(1.08, 0.18, 1.98, 0.06, 2), mat_toon('#f4efe6'), (0, 0.71, 0), parent=BED, ink=0.005)
obj('hbhead', g_rbox(1.16, 1.25, 0.1, 0.05, 2), BW, (0, 0.62, -1.06), parent=BED, ink=0.006)
obj('hbfoot', g_rbox(1.16, 0.85, 0.1, 0.05, 2), BW, (0, 0.42, 1.06), parent=BED, ink=0.006)
obj('hbpil', g_rbox(0.7, 0.16, 0.36, 0.07, 2), mat_toon('#ffffff'), (0, 0.86, -0.76), parent=BED, ink=0.004)
QUILT = grp('hquilt', (0, 0, 0), parent=BED)
obj('hbq', g_rbox(1.18, 0.1, 1.45, 0.04, 2), mat_toon('#e8a23a', 0.7, 0.1), (0, 0.84, 0.27), parent=QUILT, ink=0.005)
for k in range(4): obj('hbqs', g_box(1.2, 0.102, 0.08), mat_toon('#3f86c9', 0.7, 0.1), (0, 0.84, -0.3 + k * 0.38), parent=QUILT, ink=0, share='hbqs')
obj('hunder', g_plane(1.0, 1.9), mat_toon('#05050a', 0.9, 0.0), (0, 0.004, 0), (-P2, 0, 0), BED, ink=0, shadow=False)   # the dark under the bed
SOCKPILE = grp('hsocks', (-2.45, 0, -1.3), parent=HS)
for k in range(9):
    obj('hsock', g_rbox(0.09, 0.05, 0.24, 0.02, 1), mat_toon(['#f2efe8', '#d8342c', '#3f86c9', '#5cb85c', '#f2c94c'][k % 5]), (0.05 * math.cos(k * 1.7) * 3, 0.03 + 0.03 * (k % 3), 0.06 * math.sin(k * 2.3) * 3), (0, k * 0.8, 0.2 * (k % 2)), SOCKPILE, ink=0.003)
NS = grp('hstand', (-1.35, 0, -2.7), parent=HS)
obj('hnst', g_rbox(0.5, 0.6, 0.42, 0.03, 2), mat_toon('#8a6a9a'), (0, 0.3, 0), parent=NS, ink=0.005)
CLOCK = grp('hclock', (0.0, 0.68, 0.05), (-0.15, 0.25, 0), NS)
obj('hclkb', g_rbox(0.3, 0.16, 0.12, 0.03, 2), mat_toon('#222230'), (0, 0, 0), parent=CLOCK, ink=0.004)
obj('hclkf', g_plane(0.26, 0.13), mat_tex('clock213', unlit=True), (0, 0, 0.062), parent=CLOCK, ink=0, shadow=False)
CLKL = bpy.data.lights.new('clkl', 'POINT'); CLKL.energy = 1.5; CLKL.color = (1.0, 0.15, 0.1); CLKL.shadow_soft_size = 0.05
_cl = bpy.data.objects.new('clkl', CLKL); S.collection.objects.link(_cl); _cl.parent = CLOCK; _cl.location = (0, 0.05, 0.25)
GLASS = obj('hglass', g_cyl(0.045, 0.04, 0.13, 14), mat_fade('#cfe8f5'), (0.17, 0.665, 0.0), parent=NS, ink=0.002)
obj('hrug', g_cyl(0.9, 0.9, 0.012, 40), mat_tex('rug'), (-0.5, 0.006, -0.1), parent=HS, ink=0)
obj('hchest', g_rbox(0.8, 0.5, 0.5, 0.04, 2), mat_toon('#e8b04a'), (1.9, 0.25, -2.6), parent=HS, ink=0.005)
obj('hball', g_sphere(0.13, 14, 10), mat_toon('#e8443c'), (1.2, 0.13, -2.4), parent=HS, ink=0.004, smooth=True)
obj('hposter', g_plane(0.5, 0.75), mat_tex('poster', unlit=True), (1.6, 1.7, -2.99), parent=HS, ink=0.003)
obj('hlampbase', g_cyl(0.18, 0.2, 0.05, 16), mat_toon('#3f86c9'), (2.6, 0.03, 1.8), parent=HS, ink=0.004)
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
HOUSEL = [lamp(HS, -0.3, 1.8, -2.4, 90, (0.55, 0.65, 1.0), 1.0), lamp(HS, 0.5, 2.7, 1.5, 35, (0.6, 0.7, 1.0), 1.5), lamp(HS, 11.6, 0.5, 0.5, 30, (1.0, 0.75, 0.4), 0.2),
          lamp(HS, 7.5, 2.6, 0.0, 30, (0.55, 0.6, 0.95), 1.0), lamp(HS, 4.0, 2.6, 0.0, 22, (0.55, 0.6, 0.95), 1.0)]
def anim_house(f):
    DOOR.rotation_euler = (0, math.radians(-100 * FXS.get('door', 0.0)), 0)       # opens into the bedroom
    q = FXS.get('covers', 0.0); QUILT.location = (0, 0.2 * q, -0.06 * q)
    sh = FXS.get('bedshake', 0.0); BED.location = (-2.3 + 0.02 * sh * math.sin(f * 2.1), 0.03 * sh * abs(math.sin(f * 1.7)), -1.4)
    GLASS.hide_render = FXS.get('noglass', 0) > 0.5
ANIM['house'] = anim_house

# ================================================================== BOB, THE SOCK, BURP PUFF, FLOATING CARDS (world space) ==================================================================
BOB = make_bob('bob', size=0.62)
SOCK = grp('wsock', (0, 0, 0))
obj('wsk', g_rbox(0.1, 0.06, 0.28, 0.03, 1), mat_toon('#3f86c9'), (0, 0.03, 0), parent=SOCK, ink=0.003)
obj('wsks', g_box(0.104, 0.064, 0.05), mat_toon('#f2efe8'), (0, 0.03, -0.1), parent=SOCK, ink=0)
obj('wskt', g_box(0.104, 0.064, 0.05), mat_toon('#f2efe8'), (0, 0.03, 0.04), parent=SOCK, ink=0)
BURP = puff_pool(None, 6, '#d8ccf0')
HCARDS = {}
for tx, w, h in (('name_blink', 1.6, 0.4), ('name_bob', 1.6, 0.4), ('y2019', 1.0, 0.5), ('black', 1.0, 1.0), ('black2', 1.0, 1.0)):
    G = grp('card_' + tx, (0, 0, 0)); obj('cardp_' + tx, g_plane(w, h), mat_tex(tx, alpha=tx != 'black', unlit=True), (0, 0, 0), parent=G, ink=0, shadow=False); HCARDS[tx] = G
def anim_world(f):
    t = f / 30.0; b = FXS.get('bob')
    show(BOB['root'], b is not None)
    if b is not None:
        BOB['root'].location = (b['x'], b.get('y', 0.0), b['z']); BOB['root'].rotation_euler = (0, math.radians(b.get('yaw', 0)), 0)
        s_ = b.get('size', 1.0); BOB['root'].scale = (s_, s_, s_)
        pose_bob(BOB, t, b.get('jaw', 0), b.get('look', 0), b.get('reach', 0), b.get('squash', 0), b.get('blink', 0), b.get('chew', 0))
    sk = FXS.get('sock'); show(SOCK, sk is not None)
    if sk: SOCK.location = tuple(sk['pos']); SOCK.rotation_euler = (0, math.radians(sk.get('yaw', 0)), math.radians(sk.get('roll', 0)))
    bp = FXS.get('burp'); run_steam(BURP, bp['pos'] if bp else (0, 0, 0), f, bp is not None, (0.0, 0.25), 0.07, 0.35, 0.7, 0.05)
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
