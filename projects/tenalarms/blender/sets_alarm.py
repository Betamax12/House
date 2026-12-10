# Ten Alarms sets (passed to blender/build.py with --sets).
# Set X offsets: bedroom 0, bathroom 120.

SETS = {}; SET_X = {}; SET_LOOK = {}; ANIM = {}; SPOT = []
RNG = random.Random(5447)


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

# ================================================================== YOUR BEDROOM ('room': dawn / morning, by FXS 'day') ==================================================================
SET_X['room'] = 0; RM = grp('set_room', (0, 0, 0)); SETS['room'] = RM
SET_LOOK['room'] = ('#f6e8d2', 0.55, 0.8, (1.0, 0.94, 0.84))
RR = grp('rroom', (0, 0, -1.0), parent=RM)
room(RR, 7.2, 6.0, 2.9, mat_tex('awall', rep=(5, 2)), mat_tex('afloor', rep=(7, 6)), '#fbf4e6', '#7a4a2a')
obj('rug', g_circle(1.0, 40), mat_toon('#3f9a8a'), (0.2, 0.004, -1.7), (-P2, 0, 0), RM, ink=0)
obj('rug2', g_circle(0.72, 40), mat_toon('#f2efe6'), (0.2, 0.006, -1.7), (-P2, 0, 0), RM, ink=0)
# your bed (along z, head at the back wall)
obj('bedf', g_rbox(1.12, 0.36, 2.12, 0.04, 2), mat_toon('#5a6f8a'), (-1.5, 0.2, -2.95), parent=RM, ink=0.006)
obj('matt', g_rbox(1.02, 0.16, 2.0, 0.05, 2), mat_toon('#f4f1ea'), (-1.5, 0.465, -2.95), parent=RM, ink=0.004)
obj('hboard', g_rbox(1.2, 1.0, 0.08, 0.05, 2), mat_toon('#2f4f6a'), (-1.5, 0.5, -3.97), parent=RM, ink=0.006)
for k in range(6): obj('hbbtn', g_sphere(0.025, 8, 6), mat_toon('#f2c94c'), (-1.95 + k * 0.18, 0.86, -3.92), parent=RM, ink=0.002, share='hbb')
PILLOW = obj('pillow', g_rbox(0.62, 0.09, 0.3, 0.045, 3), mat_toon('#fbf8f0'), (-1.5, 0.585, -3.66), parent=RM, ink=0.004)
obj('quilt', g_rbox(1.06, 0.07, 0.9, 0.03, 2), mat_toon('#e8a33a'), (-1.5, 0.575, -2.35), parent=RM, ink=0.004)
for k in range(5): obj('qstripe', g_box(1.07, 0.072, 0.04), mat_toon('#f6f1e6'), (-1.5, 0.576, -2.7 + k * 0.17), parent=RM, ink=0, share='qs')
obj('slip1', g_rbox(0.12, 0.05, 0.26, 0.04, 2), mat_toon('#3f9a8a'), (-0.75, 0.025, -2.0), (0, 0.3, 0), RM, ink=0.003)
obj('slip2', g_rbox(0.12, 0.05, 0.26, 0.04, 2), mat_toon('#3f9a8a'), (-0.6, 0.025, -1.9), (0, -0.2, 0), RM, ink=0.003)
# nightstand: the phone (screen swaps: ph0..ph10 / phring / phoff) and the red twin-bell alarm clock
obj('nstand', g_rbox(0.5, 0.5, 0.44, 0.03, 2), mat_toon('#c98a4a'), (-0.6, 0.25, -3.62), parent=RM, ink=0.005)
obj('nknob', g_sphere(0.022, 8, 6), mat_toon('#f2c94c'), (-0.6, 0.33, -3.39), parent=RM, ink=0.002)
PHM = {k: mat_tex(k, unlit=True) for k in [f'ph{n}' for n in range(11)] + ['phring', 'phoff']}
for m_ in PHM.values(): m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.3
PHONE = grp('phone', (-0.72, 0.505, -3.52), (-0.3, 0.55, 0), RM)            # leaning back on a little stand, screen toward the bed/camera
obj('phb', g_rbox(0.11, 0.2, 0.012, 0.012, 2), mat_toon('#1e1e28'), (0, 0.1, 0), parent=PHONE, ink=0.002)
PHS = obj('phs', g_plane(0.098, 0.176), PHM['ph0'], (0, 0.1, 0.0065), parent=PHONE, ink=0)
obj('phstand', g_box(0.08, 0.02, 0.06), mat_toon('#2b2a33'), (-0.74, 0.51, -3.56), parent=RM, ink=0.002)
PHL = lamp(RM, -0.66, 0.62, -3.42, energy=0, col=(1.0, 0.6, 0.3), r=0.05)
def alarm_clock(parent, name, s=1.0, limbs=False):
    G = grp(name, parent=parent); red = mat_toon('#e8443c', 0.35, 0.4); gold = mat_toon('#d9b44a', 0.3, 0.6)
    B_ = grp(name + 'b', (0, 0.12 * s, 0), parent=G)
    obj('acb', g_cyl(0.1 * s, 0.1 * s, 0.07 * s, 28), red, (0, 0, 0), (P2, 0, 0), B_, ink=0.004)
    obj('acf', g_circle(0.082 * s, 32), mat_tex('cface', unlit=True), (0, 0, 0.0352 * s), parent=B_, ink=0)
    HR = grp('ahr', (0, 0, 0.038 * s), parent=B_); obj('ahh', g_box(0.008 * s, 0.045 * s, 0.004 * s), mat_toon('#2b1f1c'), (0, 0.02 * s, 0), parent=HR, ink=0)
    MN = grp('amn', (0, 0, 0.041 * s), parent=B_); obj('amh', g_box(0.006 * s, 0.07 * s, 0.004 * s), mat_toon('#d23a32'), (0, 0.032 * s, 0), parent=MN, ink=0)
    for sx in (-1, 1): obj('abell', g_sphere(0.045 * s, 14, 8), gold, (sx * 0.065 * s, 0.09 * s, 0), parent=B_, ink=0.003, smooth=True)
    obj('ahdl', g_torus(0.03 * s, 0.006 * s, 16, 6, math.pi), gold, (0, 0.1 * s, 0), parent=B_, ink=0.002)
    for sx in (-1, 1): obj('afoot', g_cyl(0.012 * s, 0.008 * s, 0.05 * s, 8), mat_toon('#2b2a33'), (sx * 0.06 * s, -0.1 * s, 0), (0, 0, sx * 0.4), B_, ink=0.002)
    L_ = {}
    if limbs:   # stick legs + arms (ink-black, Ricks style), animated by anim_room
        for k_, (x_, y_) in {'lleg': (-0.05, -0.09), 'rleg': (0.05, -0.09), 'larm': (-0.1, 0.0), 'rarm': (0.1, 0.0)}.items():
            P_ = grp(k_, (x_ * s, y_ * s, 0), parent=B_); L_[k_] = P_
            ln = 0.16 if 'leg' in k_ else 0.13
            obj('lmb', g_cyl(0.007 * s, 0.007 * s, ln * s, 8), mat_toon('#2b1f1c'), (0, -ln * s / 2, 0), parent=P_, ink=0)
            obj('lmbh', g_sphere(0.016 * s, 8, 6), mat_toon('#2b1f1c'), (0, -ln * s, 0), parent=P_, ink=0, share='lmbh%d' % int(s * 10))
        for sx in (-1, 1): obj('aeye', g_sphere(0.012 * s, 8, 6), mat_toon('#2b1f1c'), (sx * 0.025 * s, 0.015 * s, 0.043 * s), parent=B_, ink=0, share='aeye%d' % int(s * 10))
    return {'g': G, 'b': B_, 'hr': HR, 'mn': MN, 'l': L_}
ACLK = alarm_clock(RM, 'aclk'); ACLK['g'].location = (-0.47, 0.5, -3.52); ACLK['g'].rotation_euler = (0, 0.45, 0)
CARRY = alarm_clock(RM, 'carry', s=3.0, limbs=True)                              # the same clock, grown, with legs and arms
obj('nlamp', g_cyl(0.05, 0.06, 0.18, 12), mat_toon('#f2efe6'), (-0.47, 0.59, -3.78), parent=RM, ink=0.003)
obj('nlshade', g_cyl(0.07, 0.11, 0.13, 16, caps=False), mat_toon('#3f9a8a', 0.5, 0.2), (-0.47, 0.74, -3.78), parent=RM, ink=0.003)
NLAMP = lamp(RM, -0.47, 0.72, -3.72, energy=0, col=(1.0, 0.8, 0.5), r=0.1)
# wall clock (spins to 8:05), memo, poster, window
WCLK = clock3d(RM, (0.55, 2.1, -3.97), 0.3, 'cface', ring='#2f4f6a')
obj('memo', g_plane(0.42, 0.3), mat_tex('memo', unlit=True), (-0.75, 1.55, -3.985), (0, 0, 0.05), RM, ink=0.003)
obj('poster', g_plane(0.5, 0.65), mat_tex('poster', unlit=True), (-2.55, 1.6, -3.985), (0, 0, -0.03), RM, ink=0.003)
WDAWN = obj('wdawn', g_plane(0.9, 1.0), mat_toon('#f6a98a', 0.9, 0.0, '#f6a98a', 1.2), (1.65, 1.65, -3.985), parent=RM, ink=0)
WDAY = obj('wday', g_plane(0.9, 1.0), mat_toon('#bfe6ff', 0.9, 0.0, '#bfe6ff', 1.6), (1.65, 1.65, -3.984), parent=RM, ink=0)
obj('wsun', g_circle(0.12, 24), mat_emit('#ffd84a', 2), (1.9, 1.85, -3.98), parent=RM, ink=0)
obj('wframe', beams([((1.2, 1.15, -3.95), (2.1, 1.15, -3.95)), ((1.2, 2.15, -3.95), (2.1, 2.15, -3.95)), ((1.2, 1.15, -3.95), (1.2, 2.15, -3.95)),
                     ((2.1, 1.15, -3.95), (2.1, 2.15, -3.95)), ((1.65, 1.15, -3.95), (1.65, 2.15, -3.95))], 0.025), mat_toon('#f6f3ee'), parent=RM, ink=0.003)
obj('wsill', g_box(1.0, 0.05, 0.16), mat_toon('#f6f3ee'), (1.65, 1.12, -3.91), parent=RM, ink=0.003)
CURT = [obj('curt', g_rbox(0.18, 1.2, 0.04, 0.02, 2), mat_toon('#3f9a8a'), (x_, 1.62, -3.92), parent=RM, ink=0.004, share='curt') for x_ in (1.05, 2.25)]
obj('plant', g_sphere(0.14, 12, 8), mat_toon('#4f9a4a'), (2.0, 1.27, -3.88), parent=RM, ink=0.003, smooth=True)
obj('ppot', g_cyl(0.07, 0.05, 0.1, 12), mat_toon('#e8735a'), (2.0, 1.19, -3.88), parent=RM, ink=0.003)
# dresser + work bag, coat rack with a tie, the bathroom door on the right wall
obj('dresser', g_rbox(1.1, 0.8, 0.5, 0.03, 2), mat_toon('#c98a4a'), (2.6, 0.4, -3.65), parent=RM, ink=0.006)
for k in range(3): obj('ddraw', g_box(1.0, 0.2, 0.02), mat_toon('#b07a35'), (2.6, 0.15 + k * 0.24, -3.4), parent=RM, ink=0.003, share='ddr')
obj('bag', g_rbox(0.4, 0.28, 0.12, 0.03, 2), mat_toon('#5a3a22'), (2.45, 0.94, -3.65), parent=RM, ink=0.004)
obj('baghd', g_torus(0.07, 0.012, 16, 6, math.pi), mat_toon('#3a2416'), (2.45, 1.08, -3.65), parent=RM, ink=0.002)
obj('mug', g_cyl(0.045, 0.045, 0.1, 12), mat_toon('#f2c94c'), (2.9, 0.85, -3.6), parent=RM, ink=0.003)
obj('rack', g_cyl(0.025, 0.025, 1.7, 8), mat_toon('#5a3420'), (3.2, 0.85, -1.0), parent=RM, ink=0.003)
obj('rackb', g_cyl(0.18, 0.2, 0.04, 16), mat_toon('#5a3420'), (3.2, 0.02, -1.0), parent=RM, ink=0.003)
obj('tie', g_rbox(0.06, 0.4, 0.02, 0.01, 2), mat_toon('#d9443c'), (3.12, 1.45, -1.0), parent=RM, ink=0.002)
obj('jacket', g_rbox(0.34, 0.6, 0.12, 0.05, 2), mat_toon('#3b4a6b'), (3.28, 1.3, -1.0), parent=RM, ink=0.004)
obj('dframe', g_box(0.06, 2.1, 1.0), mat_toon('#f6f3ee'), (3.57, 1.05, -2.5), parent=RM, ink=0.004)
DOOR = grp('door', (3.56, 0, -2.06), parent=RM)
obj('door', g_box(0.04, 2.0, 0.86), mat_toon('#c98a4a'), (0, 1.0, -0.43), parent=DOOR, ink=0.005)
obj('dknob', g_sphere(0.03, 8, 6), mat_toon('#f2c94c'), (-0.04, 1.0, -0.78), parent=DOOR, ink=0.002)
obj('bathsign', g_plane(0.3, 0.14), mat_toon('#3f9a8a', 0.6, 0.1, '#3f9a8a', 0.2), (-0.03, 1.65, -0.43), (0, -P2, 0), DOOR, ink=0.002)
DOOR.rotation_euler = (0, 0.35, 0)
# FX: notes, 10x badge, volume badge, LATE badge, Zzz, pillow bonk, thud dust
NOTES = []
for k in range(6):
    m_ = mat_tex('mnote', alpha=True, unlit=True); o = obj('note', g_plane(0.09, 0.09), m_, parent=RM, ink=0, shadow=False); NOTES.append(o)
TEN = obj('ten', g_plane(0.13, 0.065), mat_tex('ten', alpha=True, unlit=True), (-0.66, 0.79, -3.6), (-0.1, 0.55, 0.12), RM, ink=0, shadow=False)
VOLM = [mat_tex(f'vol{n}', alpha=True, unlit=True) for n in range(6)]
VOL = obj('vol', g_plane(0.3, 0.11), VOLM[0], (-0.9, 0.8, -3.4), (-0.2, 0.3, -0.05), RM, ink=0, shadow=False)
LATE = obj('late', g_plane(0.5, 0.22), mat_tex('late', alpha=True, unlit=True), (1.05, 1.62, -3.9), (0, 0, 0.12), RM, ink=0, shadow=False)
ZZ = []
for k in range(3):
    G = grp('z', parent=RM); ZZ.append(G); m_ = mat_toon('#7ad8ff', 0.4, 0.2, '#7ad8ff', 0.5)
    for (x0, y0, x1, y1) in ((-0.05, 0.05, 0.05, 0.05), (0.05, 0.05, -0.05, -0.05), (-0.05, -0.05, 0.05, -0.05)):
        obj('zs', beams([((x0, y0, 0), (x1, y1, 0))], 0.012), m_, parent=G, ink=0.002)
BONK = obj('bonk', g_rbox(0.5, 0.08, 0.26, 0.04, 3), mat_toon('#f2c94c'), parent=RM, ink=0.004)
THUD = [{'o': p['o'], 'm': p['m'], 'r': (RNG.random(), RNG.random(), RNG.random())} for p in puff_pool(RM, 8, '#e8dcc4')]
STARS = [obj('rstar', g_star(0.05, 0.02, 0.015), mat_emit('#ffd84a', 3), parent=RM, ink=0.002, shadow=False, share='rstar') for _ in range(4)]
DAYL = lamp(RM, 0.4, 2.3, -1.5, energy=120, col=(1.0, 0.95, 0.85), r=1.5)
DAWNL = lamp(RM, -1.0, 2.4, -1.6, energy=40, col=(0.75, 0.7, 1.0), r=1.5)
WINL = spot(RM, (1.65, 2.0, -3.6), (math.radians(-55), 0, 0), energy=150, col=(1.0, 0.7, 0.55), size=1.3)

def anim_room(f):
    day = FXS.get('day', 0) > 0
    WDAWN.hide_render = day; WDAY.hide_render = not day
    DAYL.data.energy = 70 if day else 0; DAWNL.data.energy = 15 if day else 35; WINL.data.energy = 110 if day else 90
    WINL.data.color = (1.0, 0.95, 0.85) if day else (1.0, 0.65, 0.5)
    NLAMP.data.energy = 0 if day else 14
    PHS.active_material = PHM[FXS.get('ph', 'ph0')]
    ring = FXS.get('ring', 0); PHL.data.energy = 3 + 6 * ring * abs(math.sin(f * 0.9)) if FXS.get('ph', 'ph0') != 'phoff' else 0
    # phone + clock rattle while ringing
    PHONE.location = (-0.72 + 0.006 * ring * math.sin(f * 2.7), 0.505 + 0.004 * ring * abs(math.sin(f * 3.1)), -3.52)
    PHONE.rotation_euler = (-0.3, 0.55, 0.05 * ring * math.sin(f * 2.3))
    car = FXS.get('carry')
    ACLK['g'].hide_render = car is not None
    for c_ in ACLK['g'].children_recursive: c_.hide_render = car is not None
    ACLK['g'].location = (-0.47 + 0.006 * ring * math.sin(f * 3.3), 0.5 + 0.012 * ring * abs(math.sin(f * 2.1)), -3.52); ACLK['b'].rotation_euler = (0, 0, 0.12 * ring * math.sin(f * 2.9))
    am = FXS.get('aclk', 300); ACLK['mn'].rotation_euler = (0, 0, -am / 60 * 2 * math.pi); ACLK['hr'].rotation_euler = (0, 0, -am / 720 * 2 * math.pi)
    CARRY['g'].hide_render = car is None
    for c_ in CARRY['g'].children_recursive: c_.hide_render = car is None
    if car is not None:
        s_ = max(0.001, car.get('s', 1.0)); w_ = car.get('walk', 0); lift = car.get('lift', 0)
        CARRY['g'].location = (car['x'], abs(math.sin(f * 0.45)) * 0.05 * w_ + 0.39 * s_, car['z']); CARRY['g'].scale = (s_, s_, s_)
        CARRY['g'].rotation_euler = (0, math.radians(car.get('yaw', 0)), 0.08 * w_ * math.sin(f * 0.45) + car.get('strain', 0) * 0.05 * math.sin(f * 1.7))
        L_ = CARRY['l']
        L_['lleg'].rotation_euler = (0, 0, 0.5 * w_ * math.sin(f * 0.45)); L_['rleg'].rotation_euler = (0, 0, -0.5 * w_ * math.sin(f * 0.45))
        up = 2.6 * lift + 0.4 * (1 - lift) * math.sin(f * 0.3)
        L_['larm'].rotation_euler = (0, 0, -up - 0.3); L_['rarm'].rotation_euler = (0, 0, up + 0.3)
        CARRY['mn'].rotation_euler = (0, 0, -485 / 60 * 2 * math.pi); CARRY['hr'].rotation_euler = (0, 0, -485 / 720 * 2 * math.pi)
    wm = FXS.get('wclk', 300); set_clock(WCLK, wm)
    for k, c_ in enumerate(CURT): c_.rotation_euler = (0, 0, 0.03 * math.sin(f * 0.05 + k * 2))
    nt = FXS.get('notes', 0)
    for k, o in enumerate(NOTES):
        o.hide_render = not nt
        if nt:
            ph = ((f * 0.03) + k / len(NOTES)) % 1.0; src = (-0.72, 0.62, -3.5) if k % 2 else (-0.47, 0.72, -3.52); a_ = k * 1.3
            o.location = (src[0] + math.sin(a_) * 0.35 * ph, src[1] + 0.55 * ph, src[2] + 0.25 * ph); o.rotation_euler = (0, math.atan2(FXS['_cam'][0] - o.location[0], FXS['_cam'][2] - o.location[2]), 0.3 * math.sin(f * 0.2 + k))
            s_ = 0.6 + 0.8 * math.sin(math.pi * ph); o.scale = (s_, s_, s_)
    tn = FXS.get('ten', 0); TEN.hide_render = tn <= 0.01; s_ = max(0.001, tn * (1 + 0.05 * math.sin(f * 0.3))); TEN.scale = (s_, s_, s_)
    vb = FXS.get('vol', -1); VOL.hide_render = vb < 0
    if vb >= 0: VOL.active_material = VOLM[int(vb)]; s_ = 1 + (0.08 * abs(math.sin(f * 0.8)) if vb >= 5 else 0); VOL.scale = (s_, s_, s_)
    lt = FXS.get('late', 0); LATE.hide_render = lt <= 0.01; s_ = max(0.001, lt * (1 + 0.06 * math.sin(f * 0.5))); LATE.scale = (s_, s_, s_)
    zz = FXS.get('zzz', 0)
    for k, G in enumerate(ZZ):
        G.hide_render = not zz
        for c in G.children: c.hide_render = not zz
        if zz: ph = ((f * 0.02) + k / 3) % 1.0; G.location = (-1.25 + 0.25 * ph + 0.04 * math.sin(f * 0.2 + k), 0.9 + 0.6 * ph, -3.45); s_ = 0.6 + 0.8 * ph; G.scale = (s_, s_, s_); G.rotation_euler = (0, 0, 0.3 * math.sin(f * 0.1 + k))
    bk = FXS.get('bonk', -1); BONK.hide_render = bk < 0
    if bk >= 0:   # a pillow flies in from the left and bonks your head, then bounces off
        u = min(1.0, bk * 1.6); v = max(0.0, bk * 1.6 - 1.0)
        BONK.location = (lerp(-2.7, -1.55, u) + 0.6 * v, lerp(1.4, 0.82, u) + 0.4 * math.sin(math.pi * min(1, v)), -3.5); BONK.rotation_euler = (0.4, 3 * u + 4 * v, 0.6 * u)
    th = FXS.get('thud', -1); puff_burst(THUD, FXS.get('thudp', (1.6, 0.05, -2.3)), th, size=0.12, spread=0.5)
    for k, o in enumerate(STARS):
        o.hide_render = FXS.get('dizzy', 0) <= 0
        if not o.hide_render: c_ = FXS.get('dizzyp', (2.0, 1.8, -2.3)); a_ = k * 1.57 + f * 0.25; o.location = (c_[0] + 0.22 * math.cos(a_), c_[1], c_[2] + 0.12 * math.sin(a_)); o.rotation_euler = (0, 0, f * 0.3)
ANIM['room'] = anim_room

# ================================================================== THE FRIEND'S BATHROOM ('bath') ==================================================================
BA = 120; SET_X['bath'] = BA; BH = grp('set_bath', (BA, 0, 0)); SETS['bath'] = BH
SET_LOOK['bath'] = ('#dfeaf2', 0.4, 0.6, (1.0, 0.97, 0.92))
BR_ = grp('broom', (0, 0, -1.0), parent=BH)
room(BR_, 5.6, 5.0, 2.8, mat_tex('btile', rep=(4, 2)), mat_tex('bfloor', rep=(5, 5)), '#f6f9fc', '#b9aed6')
# walk-in shower corner on the left: tray, glass panel, pipe + head, tiled niche with bottles, a rubber duck
obj('tray', g_rbox(1.3, 0.08, 1.3, 0.03, 2), mat_toon('#f6f9fc'), (-1.95, 0.04, -2.85), parent=BH, ink=0.005)
obj('drain', g_circle(0.06, 16), mat_toon('#9aa3ad', 0.3, 0.7), (-1.95, 0.085, -2.85), (-P2, 0, 0), BH, ink=0)
GLM = mat_fade('#9fd6ff'); set_alpha(GLM, 0.3)
obj('glass', g_box(0.6, 2.0, 0.03), GLM, (-2.3, 1.08, -2.22), parent=BH, ink=0.004)
obj('gframe', beams([((-2.6, 0.08, -2.2), (-2.6, 2.08, -2.2)), ((-2.0, 0.08, -2.2), (-2.0, 2.08, -2.2)), ((-2.6, 2.08, -2.2), (-2.0, 2.08, -2.2))], 0.018), mat_toon('#c3cad3', 0.25, 0.8), parent=BH, ink=0.002)
obj('pipe', g_cyl(0.025, 0.025, 1.2, 10), mat_toon('#c3cad3', 0.25, 0.8), (-1.95, 1.65, -3.47), parent=BH, ink=0.003)
obj('arm', g_cyl(0.022, 0.022, 0.4, 10), mat_toon('#c3cad3', 0.25, 0.8), (-1.95, 2.25, -3.3), (P2, 0, 0), BH, ink=0.003)
SHEAD = obj('shead', g_cyl(0.12, 0.07, 0.06, 20), mat_toon('#c3cad3', 0.25, 0.8), (-1.95, 2.21, -3.1), parent=BH, ink=0.003)
for k in range(2): obj('valve', g_cyl(0.05, 0.05, 0.04, 12), mat_toon('#e8443c' if k == 0 else '#2f7dc0'), (-2.12 + 0.34 * k, 1.1, -3.48), (P2, 0, 0), BH, ink=0.002)
obj('niche', g_box(0.6, 0.3, 0.04), mat_toon('#b9aed6'), (-2.15, 1.35, -3.48), parent=BH, ink=0.003)
for k in range(3): obj('bottle', g_rbox(0.08, 0.2, 0.06, 0.02, 2), mat_toon(['#f29bb8', '#7fd1b9', '#f2c94c'][k]), (-2.35 + k * 0.17, 1.4, -3.44), parent=BH, ink=0.002)
DUCK = grp('duck', (-1.6, 0.09, -2.4), (0, 0.6, 0), BH)
obj('db', g_sphere(0.09, 14, 10), mat_toon('#f5d23a'), (0, 0.07, 0), parent=DUCK, ink=0.003, smooth=True).scale = (1.2, 0.8, 1)
obj('dh', g_sphere(0.055, 12, 8), mat_toon('#f5d23a'), (0.06, 0.16, 0), parent=DUCK, ink=0.003, smooth=True)
obj('dbk', g_cone(0.025, 0.05, 8), mat_toon('#ee8a2a'), (0.12, 0.155, 0), (0, 0, -P2), DUCK, ink=0.002)
# sink + mirror (fogs up), towel rail, laundry, toilet
obj('vanity', g_rbox(1.0, 0.8, 0.5, 0.03, 2), mat_toon('#7fd1b9'), (0.6, 0.4, -3.2), parent=BH, ink=0.006)
obj('basin', g_rbox(0.6, 0.1, 0.4, 0.05, 3), mat_toon('#f6f9fc'), (0.6, 0.85, -3.2), parent=BH, ink=0.004)
obj('tap', g_tube([(0.6, 0.88, -3.38), (0.6, 1.02, -3.38), (0.6, 1.02, -3.25)], 0.018, 8), mat_toon('#c3cad3', 0.25, 0.8), parent=BH, ink=0.002)
obj('mirror', g_rbox(0.8, 0.9, 0.03, 0.06, 3), mat_toon('#d8eef8', 0.1, 0.7), (0.6, 1.65, -3.48), parent=BH, ink=0.005)
FOG = obj('fog', g_plane(0.72, 0.82), mat_fade('#ffffff'), (0.6, 1.65, -3.46), parent=BH, ink=0, shadow=False)
obj('rail', g_cyl(0.02, 0.02, 0.8, 8), mat_toon('#c3cad3', 0.25, 0.8), (1.75, 1.3, -3.45), (0, 0, P2), BH, ink=0.002)
obj('towel', g_rbox(0.5, 0.6, 0.04, 0.02, 2), mat_toon('#f29bb8'), (1.75, 1.02, -3.43), parent=BH, ink=0.003)
obj('toilet', g_rbox(0.4, 0.42, 0.55, 0.1, 3), mat_toon('#f6f9fc'), (2.3, 0.21, -2.6), parent=BH, ink=0.005)
obj('tank', g_rbox(0.42, 0.45, 0.18, 0.04, 2), mat_toon('#f6f9fc'), (2.3, 0.6, -2.98), parent=BH, ink=0.004)
obj('bmat', g_rbox(0.8, 0.02, 0.5, 0.04, 2), mat_toon('#7fd1b9'), (-0.6, 0.01, -2.2), parent=BH, ink=0.002)
obj('clothes', g_sphere(0.25, 12, 8), mat_toon('#3b4a6b'), (1.3, 0.1, -1.5), parent=BH, ink=0.004, smooth=True).scale = (1, 0.4, 0.8)
WCLK2 = clock3d(BH, (1.75, 2.15, -3.48), 0.2, 'cface', ring='#b9aed6'); set_clock(WCLK2, 485)
OTW = obj('otw', g_plane(1.1, 0.29), mat_tex('otw', alpha=True, unlit=True), (-1.3, 2.25, -2.3), (0, 0.25, 0), BH, ink=0, shadow=False)
CHATM = mat_tex('phchat', unlit=True); CHATM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.1
CHAT = grp('chat', (-0.95, 1.5, -2.0), (0, 0.15, 0), BH)
obj('chb', g_rbox(0.36, 0.64, 0.03, 0.04, 2), mat_toon('#1e1e28'), (0, 0, -0.016), parent=CHAT, ink=0.004)
obj('chs', g_plane(0.33, 0.6), CHATM, (0, 0, 0.0), parent=CHAT, ink=0)
DROPS = [obj('drop', g_sphere(0.012, 6, 4), mat_toon('#8fd3ff', 0.1, 0.6, '#8fd3ff', 0.3), parent=BH, ink=0, shadow=False, share='drop') for _ in range(40)]
STEAM = [{'o': p['o'], 'm': p['m']} for p in puff_pool(BH, 10, '#ffffff')]
BLAMP = lamp(BH, 0.0, 2.4, -1.8, energy=45, col=(1.0, 0.97, 0.92), r=1.5)
BSPOT = spot(BH, (-1.95, 2.5, -2.4), (math.radians(-80), 0, 0), energy=50, col=(0.85, 0.95, 1.0), size=1.0)

def anim_bath(f):
    wet = FXS.get('water', 0)
    for k, o in enumerate(DROPS):
        o.hide_render = not wet
        if wet:
            ph = ((f * 0.07) + k * 0.618) % 1.0; a_ = k * 2.39; r_ = 0.03 + 0.18 * ((k * 0.37) % 1.0)
            o.location = (-1.95 + math.cos(a_) * r_ * (0.6 + ph), 2.15 - 2.1 * ph, -3.1 + 0.25 + math.sin(a_) * r_ * (0.6 + ph))
    run_steam(STEAM, (-2.3, 1.0, -3.3), f, on=FXS.get('steam', 0) > 0, drift=(-0.2, 0.1), size=0.16, rise=1.4, a=0.3, sp=0.012)
    set_alpha(FOG.active_material, 0.55 * FXS.get('fog', 0)); FOG.hide_render = FXS.get('fog', 0) <= 0.01
    o_ = FXS.get('otw', 0); OTW.hide_render = o_ <= 0.01; s_ = max(0.001, o_ * (1 + 0.04 * math.sin(f * 0.4))); OTW.scale = (s_, s_, s_)
    c_ = FXS.get('chat', 0); s_ = max(0.001, c_); CHAT.scale = (s_, s_, s_)
    for o in CHAT.children_recursive: o.hide_render = c_ <= 0.01
    DUCK.rotation_euler = (0.08 * math.sin(f * 0.2), 0.6 + 0.2 * math.sin(f * 0.07), 0.06 * math.sin(f * 0.25))
ANIM['bath'] = anim_bath
# ---- atmospheric haze (non-scattering, set-coloured)
_W = bpy.context.scene.world; _wnt = _W.node_tree
_wout = [n_ for n_ in _wnt.nodes if n_.type == 'OUTPUT_WORLD'][0]
HAZE = _wnt.nodes.new('ShaderNodeVolumePrincipled'); _wnt.links.new(HAZE.outputs[0], _wout.inputs['Volume'])
HAZE.inputs['Color'].default_value = (0, 0, 0, 1); HAZE.inputs['Density'].default_value = 0.0
try:
    S.eevee.volumetric_start = 1.0; S.eevee.volumetric_end = 80.0; S.eevee.volumetric_tile_size = '16'; S.eevee.volumetric_samples = 16
except Exception: pass
SET_HAZE = {'room': (0.004, '#ffe8d0'), 'bath': (0.006, '#e8f4ff')}
def set_haze(setname):
    d_, col_ = SET_HAZE.get(setname, (0.0, '#ffffff')); c_ = hexc(col_)
    HAZE.inputs['Density'].default_value = d_
    HAZE.inputs['Emission Color'].default_value = c_; HAZE.inputs['Emission Strength'].default_value = d_ * 0.85
def animate_sets(f, setname):
    sun.rotation_euler = (math.radians(50), 0, math.radians(-25))
    for o_ in FXG.children_recursive: o_.hide_render = True
    set_haze(setname)
    if setname in ANIM: ANIM[setname](f)
