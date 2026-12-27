# SCP-096: custom emaciated rig (Y-up under ROOT, faces +z at yaw 0, feet on y = 0, ~2.35 m tall). Needs blender/dog.py helpers.
# make_shy(name) -> dict ; pose_shy(D, pos, yaw, t, arms='hang', walk=0, run=0, hunch=0.25, scream=0, show=True, hands=None, head_turn=0)
#   arms: 'hang' | 'up' | 'cover' | 'reach' | 'wide' | 'hands' (then hands=((lx,ly,lz),(rx,ry,rz)) local targets)
SKIN = '#e7e0e0'
def _seg(name, r0, r1, M, parent):
    return _o(name, g_cyl(r1, r0, 1.0, 12), M, parent=parent, smooth=True, ink=0.009)
def _place(o, a, b, k=1.0):
    a = Vector(a); b = Vector(b); v = b - a; ln = max(v.length, 1e-4)
    o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(v.normalized()); o.scale = (1, ln * k, 1)
def _ik2(A, T, l1, l2, pole):
    A = Vector(A); T = Vector(T); d = T - A; L = min(d.length, (l1 + l2) * 0.999); d = d.normalized()
    a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0))
    p = Vector(pole); p = (p - d * p.dot(d)).normalized() if (p - d * p.dot(d)).length > 1e-5 else Vector((0, 0, 1))
    return A + d * a + p * h, A + d * L
def make_shy(name='shy'):
    D = {'name': name}; G = grp(name); D['G'] = G
    M = mat_toon(SKIN, 0.95, 0.0, emit=SKIN, emit_s=0.3); H = mat_toon('#f4f0ee', 0.95, 0.0, emit='#f4f0ee', emit_s=0.45); HAND = mat_toon('#ead2d3', 0.95, 0.0, emit='#ead2d3', emit_s=0.3); D['M'] = M
    D['segs'] = {k: _seg(f'{name}_{k}', *rr, M, G) for k, rr in {
        'uaL': (0.04, 0.032), 'uaR': (0.04, 0.032), 'faL': (0.032, 0.026), 'faR': (0.032, 0.026),
        'thL': (0.05, 0.038), 'thR': (0.05, 0.038), 'shL': (0.038, 0.03), 'shR': (0.038, 0.03),
        'waist': (0.075, 0.1), 'neck': (0.045, 0.04)}.items()}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(0.042, 12, 8), M, parent=G, smooth=True, ink=0.009) for k in ('elL', 'elR', 'knL', 'knR')}
    # ribcage + rib decal, pelvis
    D['chest'] = grp(name + '_chest', parent=G)
    _o(name + '_rib', _ell(1.0, (0.165, 0.23, 0.1)), M, parent=D['chest'], smooth=True, ink=0.009)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'shy_ribs.png'), sc=(0.167, 0.232, 0.102), R0=0.24, zmin=0.0)
    _o(name + '_ribd', bm, m, parent=D['chest'], ink=0, shadow=False)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.13, 0.09, 0.09)), M, parent=G, smooth=True, ink=0.009)
    # head: tall bald skull with face decal; jaw on a pivot that stretches down when screaming
    D['head'] = grp(name + '_head', parent=G)
    _o(name + '_skull', _ell(1.0, (0.105, 0.17, 0.12)), H, parent=D['head'], smooth=True, ink=0.009)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'shy_skull.png'), sc=(0.107, 0.172, 0.122), R0=0.19, zmin=0.0)
    _o(name + '_skd', bm, m, parent=D['head'], ink=0, shadow=False)
    for sx in (-1, 1): _o(name + '_ear', _ell(1.0, (0.018, 0.04, 0.025)), H, loc=(sx * 0.105, 0.0, -0.01), parent=D['head'], smooth=True, ink=0.004)
    D['jawp'] = grp(name + '_jawp', loc=(0, -0.09, 0.015), parent=D['head'])
    _o(name + '_jaw', _ell(1.0, (0.08, 0.085, 0.095)), H, loc=(0, -0.05, 0), parent=D['jawp'], smooth=True, ink=0.009)
    D['jawd'] = {}
    for k, fn in (('c', 'shy_jaw.png'), ('o', 'shy_jaw_open.png')):
        bm, m = _decal_shell(1.0, os.path.join(C3_TEX, fn), sc=(0.082, 0.087, 0.097), R0=0.09, zmin=0.0)
        D['jawd'][k] = _o(f'{name}_jd{k}', bm, m, loc=(0, -0.05, 0), parent=D['jawp'], ink=0, shadow=False)
    # hands: palm + four long fingers + thumb (on a wrist group)
    D['hand'] = {}; D['fing'] = {'L': [], 'R': []}; D['thumb'] = {}
    for sd in ('L', 'R'):
        w = grp(f'{name}_wr{sd}', parent=G); D['hand'][sd] = w; sx = -1 if sd == 'L' else 1
        _o(f'{name}_palm{sd}', _ell(1.0, (0.055, 0.075, 0.022)), HAND, loc=(0, -0.07, 0), parent=w, smooth=True, ink=0.004)
        for i in range(4):
            xo = (i - 1.5) * 0.026; ln = 0.17 - abs(i - 1.5) * 0.02
            f_ = _o(f'{name}_fg{sd}{i}', g_cyl(0.009, 0.012, ln, 8), HAND, parent=w, smooth=True, ink=0.003)
            f_.location = (xo * 1.2, -0.14 - ln / 2, 0.0); f_.rotation_euler = (0, 0, xo * 1.6); D['fing'][sd].append(f_)
        t_ = _o(f'{name}_th{sd}', g_cyl(0.009, 0.012, 0.1, 8), HAND, parent=w, smooth=True, ink=0.003)
        t_.location = (-sx * 0.06, -0.08, 0.02); t_.rotation_euler = (0.3, 0, sx * 0.9); D['thumb'][sd] = t_
    D['foot'] = {sd: _o(f'{name}_ft{sd}', _ell(1.0, (0.05, 0.03, 0.12)), M, parent=G, smooth=True, ink=0.004) for sd in ('L', 'R')}
    return D
def pose_shy(D, pos, yaw, t, arms='hang', walk=0.0, run=0.0, hunch=0.25, scream=0.0, show=True, hands=None, head_turn=0.0, crouch=0.15, hand_axes=None, curl=(0.0, 0.0), elbows=1.0):
    G = D['G']; G.location = pos; G.rotation_euler = (0, math.radians(yaw), 0)
    for o_ in G.children_recursive: o_.hide_render = not show
    if not show: return
    gait = max(walk, run); ph = t * (7.0 if run > walk else 4.0)
    P = Vector((0, 1.12 - 0.12 * crouch + 0.03 * gait * abs(math.sin(ph)), 0.04 * run))
    hu = hunch + 0.25 * run; sp = Vector((0, math.cos(hu), math.sin(hu)))
    C = P + sp * 0.42; N = C + sp * 0.3; Hd = N + Vector((0, 0.16, 0.09 + 0.1 * hu))
    D['pelvis'].location = P; _place(D['segs']['waist'], P, C + sp * -0.1)
    D['chest'].location = C + sp * 0.05; D['chest'].rotation_mode = 'XYZ'; D['chest'].rotation_euler = (-hu, 0, 0)
    _place(D['segs']['neck'], C + sp * 0.18, Hd + Vector((0, -0.1, -0.03)))
    D['head'].location = Hd; D['head'].rotation_mode = 'XYZ'; D['head'].rotation_euler = (-0.15 * scream, math.radians(head_turn), 0.05 * math.sin(t * 1.3))
    D['jawp'].scale = (1 + 0.15 * scream, 1 + 3.4 * scream, 1)
    for k, o_ in D['jawd'].items(): o_.hide_render = (k == 'o') != (scream > 0.15)
    # legs: gait
    for i, sd in enumerate('LR'):
        sx = -1 if sd == 'L' else 1; ph2 = ph + (0 if sd == 'L' else math.pi)
        hip = P + Vector((sx * 0.1, -0.04, 0))
        fz = (0.34 if run > walk else 0.22) * gait * math.sin(ph2); fy = 0.12 * gait * max(0, math.cos(ph2))
        foot = Vector((sx * 0.19, 0.05 + fy, fz + 0.06))
        K, F = _ik2(hip, foot, 0.55, 0.55, (0, 0, 1)); K = K + Vector((sx * 0.04, 0, 0))
        _place(D['segs']['th' + sd], hip, K); _place(D['segs']['sh' + sd], K, F); D['knobs']['kn' + sd].location = K
        D['foot'][sd].location = F + Vector((0, -0.03, 0.06)); D['foot'][sd].rotation_euler = (0, 0, 0)
    # arms
    for i, sd in enumerate('LR'):
        sx = -1 if sd == 'L' else 1; S_ = C + sp * 0.2 + Vector((sx * 0.19, 0, 0))
        sw = 0.2 * gait * math.sin(ph + (math.pi if sd == 'L' else 0))
        tg = {'hang': (sx * 0.62, 0.34, 0.18 + sw), 'up': (sx * 0.45, 2.85, 0.15), 'reach': (sx * 0.2, 1.75, 1.05),
              'cover': (sx * 0.06, Hd.y + 0.02, Hd.z + 0.16), 'wide': (sx * 0.95, 1.5, 0.45)}.get(arms, (sx * 0.62, 0.34, 0.18))
        if arms == 'hands' and hands: tg = hands[i]
        ax = hand_axes[i] if hand_axes else None
        if ax:   # palm centre sits ON the contact point (just outside the surface), fingers wrap along fd
            fd = Vector(ax[0]).normalized(); nn = Vector(ax[1]).normalized()
            T = Vector(tg) - fd * 0.091 + nn * 0.035
        else: T = Vector(tg) + Vector((0, 0.03 * math.sin(t * 2 + i), 0))
        pole = (sx * 0.6 * elbows, -0.3, -0.6) if arms in ('hang', 'wide') else (sx * 0.8 * elbows, -0.6 - 0.8 * (1 - elbows), -0.2 * elbows)
        E, W_ = _ik2(S_, T, 0.8, 0.78, pole)
        _place(D['segs']['ua' + sd], S_, E); _place(D['segs']['fa' + sd], E, W_); D['knobs']['el' + sd].location = E
        h = D['hand'][sd]; h.location = W_; h.rotation_mode = 'QUATERNION'
        h.rotation_quaternion = Vector((0, -1, 0)).rotation_difference((W_ - E).normalized()); h.scale = (1.3, 1.3, 1.3)
        c_ = curl[i]
        for j in range(4):
            fg = D['fing'][sd][j]
            xo = (j - 1.5) * 0.026; ln = 0.17 - abs(j - 1.5) * 0.02; a_ = 2.6 * c_
            b_ = Vector((xo * 1.2 * (1 - 0.4 * c_), -0.14, 0.0)); dv = Vector((0, -math.cos(a_ * 0.5), -math.sin(a_ * 0.5)))
            # two-phase bend approximated: tip curls under the palm
            fg.location = b_ + dv * ln / 2 * (1 - 0.35 * c_); fg.rotation_mode = 'XYZ'; fg.rotation_euler = (a_ * 0.5, 0, xo * 1.6 * (1 - c_))
            fg.scale = (1, 1 - 0.35 * c_, 1)
        th = D['thumb'][sd]; th.rotation_mode = 'XYZ'; th.rotation_euler = (0.3 + 1.0 * c_, 0, sx * 0.9 * (1 - 0.6 * c_))
        if ax:
            Y = -fd; Z = (nn - Y * nn.dot(Y)).normalized(); X = Y.cross(Z)
            from mathutils import Matrix
            h.rotation_quaternion = Matrix((X, Y, Z)).transposed().to_quaternion()
