# The Wendigo: emaciated, hunched, ~2.75 m tall with antlers. Deer-wolf skull head, exposed ribs, very long clawed arms,
# digitigrade legs. Built on the shy.py IK helpers. Y-up under ROOT, faces +z at yaw 0, feet on y = 0.
# make_wendigo(name) -> dict
# pose_wen(D, pos, yaw, t, arms='hang', walk=0, run=0, hunch=0.55, jaw=0, head_turn=0, head_tilt=0, hands=None, crouch=0,
#          split=0, split_dir=1, crawl=0, ceiling=0)
#   arms: 'hang' | 'reach' | 'wide' | 'up' | 'hands' (hands=((l),(r)) local targets)
#   split 0..1: the torso is cut at the waist; the upper half slides and tips off, frost caps show on both cut faces.
#   ceiling 1: hangs upside-down from y = ceiling height given as pos (pos is the ceiling contact point).
WFUR = '#6a5240'
def make_wendigo(name='wen'):
    D = {'name': name}; G = grp(name); D['G'] = G
    U = grp(name + '_U', parent=G); L = grp(name + '_L', parent=G); D['U'] = U; D['L'] = L
    FUR = mat_toon(WFUR, 0.95, 0.02); FURd = mat_toon('#43342a', 0.95, 0.02); SKN = mat_toon('#8d7a68', 0.95, 0.02)
    BONE = mat_toon('#e8dfca', 0.9, 0.05, emit='#e8dfca', emit_s=0.3); ANT = mat_toon('#cdbd9c', 0.9, 0.05, emit='#cdbd9c', emit_s=0.15)
    CLAW = mat_toon('#1c1715', 0.5, 0.2); FROST = mat_toon('#dff4ff', 0.4, 0.3, emit='#bfeaff', emit_s=1.2)
    D['FROST'] = FROST
    up = lambda k, r0, r1, M: _seg(f'{name}_{k}', r0, r1, M, U)
    lo = lambda k, r0, r1, M: _seg(f'{name}_{k}', r0, r1, M, L)
    D['segs'] = {'uaL': up('uaL', 0.05, 0.04, FUR), 'uaR': up('uaR', 0.05, 0.04, FUR), 'faL': up('faL', 0.04, 0.03, SKN), 'faR': up('faR', 0.04, 0.03, SKN),
                 'neck': up('neck', 0.06, 0.07, FUR),
                 'thL': lo('thL', 0.08, 0.05, FUR), 'thR': lo('thR', 0.08, 0.05, FUR), 'shL': lo('shL', 0.045, 0.035, FUR), 'shR': lo('shR', 0.045, 0.035, FUR),
                 'mtL': lo('mtL', 0.035, 0.028, SKN), 'mtR': lo('mtR', 0.035, 0.028, SKN), 'waist': lo('waist', 0.1, 0.085, FUR)}
    D['knobs'] = {}
    for k, r, M, P_ in (('elL', 0.048, FUR, U), ('elR', 0.048, FUR, U), ('knL', 0.06, FUR, L), ('knR', 0.06, FUR, L), ('hkL', 0.04, SKN, L), ('hkR', 0.04, SKN, L)):
        D['knobs'][k] = _o(f'{name}_{k}', g_sphere(r, 12, 8), M, parent=P_, smooth=True, ink=0.008)
    # chest with ragged fur and exposed ribs (front decal), a fur ruff around the shoulders
    D['chest'] = grp(name + '_chest', parent=U)
    _o(name + '_torso', _ell(1.0, (0.21, 0.32, 0.16)), FUR, parent=D['chest'], smooth=True, ink=0.01)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'wen_ribs.png'), sc=(0.212, 0.322, 0.162), R0=0.33, zmin=0.05)
    _o(name + '_ribd', bm, m, parent=D['chest'], ink=0, shadow=False)
    for i in range(9):   # shaggy tufts on the shoulders/back
        a = -1.2 + i * 0.3
        _o(name + '_tuft', g_cone(0.06, 0.2, 5), FURd, loc=(math.sin(a) * 0.2, 0.22 + 0.04 * math.cos(i), -0.06 - 0.06 * math.cos(a)), rot=(-0.9, 0, -a * 0.8), parent=D['chest'], ink=0.006)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.15, 0.11, 0.12)), FUR, parent=L, smooth=True, ink=0.009)
    # frost caps on the cut (hidden until split)
    D['capU'] = _o(name + '_capU', _ell(1.0, (0.1, 0.03, 0.09)), FROST, parent=U, smooth=True, ink=0.006)
    D['capL'] = _o(name + '_capL', _ell(1.0, (0.1, 0.03, 0.09)), FROST, parent=L, smooth=True, ink=0.006)
    # head: deer-wolf skull. Cranium + long muzzle + hinged lower jaw with fangs, black sockets with tiny glowing eyes, antlers.
    D['head'] = grp(name + '_head', parent=U); D['head'].scale = (1.15, 1.15, 1.15)
    _o(name + '_cran', _ell(1.0, (0.105, 0.11, 0.15)), BONE, parent=D['head'], smooth=True, ink=0.009)
    _o(name + '_snout', _ell(1.0, (0.06, 0.06, 0.23)), BONE, loc=(0, -0.03, 0.2), parent=D['head'], smooth=True, ink=0.009)
    _o(name + '_nose', _ell(1.0, (0.03, 0.024, 0.026)), CLAW, loc=(0, -0.01, 0.42), parent=D['head'], smooth=True, ink=0)
    for sx in (-1, 1):
        _o(name + '_sock', _ell(1.0, (0.042, 0.016, 0.02)), mat_toon('#0c090b', 0.9, 0.0), loc=(sx * 0.066, 0.035, 0.12), rot=(0, sx * 0.55, sx * 0.45), parent=D['head'], smooth=True, ink=0)
        _o(name + '_eye', g_sphere(0.009, 8, 6), mat_emit('#ff3b2a', 6.0), loc=(sx * 0.064, 0.035, 0.135), parent=D['head'], ink=0)
        _o(name + '_brow', _ell(1.0, (0.05, 0.014, 0.03)), BONE, loc=(sx * 0.062, 0.058, 0.12), rot=(0, sx * 0.5, sx * 0.5), parent=D['head'], smooth=True, ink=0.004)
        _o(name + '_ear', g_cone(0.035, 0.1, 5), FURd, loc=(sx * 0.1, 0.1, -0.04), rot=(-0.4, 0, -sx * 0.7), parent=D['head'], ink=0.005)
        for k in range(3):   # upper fangs
            D.setdefault('fangs', []).append(_o(name + '_fang', g_cone(0.012, 0.05, 5), BONE, loc=(sx * (0.04 - k * 0.008), -0.08, 0.36 - k * 0.07), rot=(math.pi, 0, 0), parent=D['head'], ink=0.003))
    D['jawp'] = grp(name + '_jawp', loc=(0, -0.07, 0.04), parent=D['head'])
    _o(name + '_jaw', _ell(1.0, (0.05, 0.028, 0.22)), BONE, loc=(0, -0.02, 0.16), parent=D['jawp'], smooth=True, ink=0.008)
    _o(name + '_mouth', _ell(1.0, (0.05, 0.015, 0.17)), mat_toon('#5a1418', 0.9, 0.0), loc=(0, 0.01, 0.13), parent=D['jawp'], smooth=True, ink=0)
    for sx in (-1, 1):
        for k in range(3):
            D.setdefault('fangs', []).append(_o(name + '_lfang', g_cone(0.011, 0.045, 5), BONE, loc=(sx * (0.035 - k * 0.008), 0.02, 0.32 - k * 0.07), parent=D['jawp'], ink=0.003))
    # antlers: curved main beam + tines, bone colour
    for sx in (-1, 1):
        base = Vector((sx * 0.07, 0.1, -0.02)); pts = [base]
        for k in range(1, 6):
            u = k / 5; pts.append(base + Vector((sx * (0.12 * u + 0.28 * u * u), 0.42 * u, -0.08 * u + 0.1 * u * u)))
        for k in range(5):
            c = _o(name + '_ant', g_cyl(0.022 - k * 0.003, 0.026 - k * 0.003, 1.0, 8), ANT, parent=D['head'], smooth=True, ink=0.005)
            _place(c, pts[k], pts[k + 1])
        for k, (j, d) in enumerate(((1, (sx * 0.02, 0.14, 0.1)), (2, (sx * -0.05, 0.17, 0.08)), (3, (sx * 0.1, 0.15, 0.05)), (4, (sx * 0.0, 0.14, 0.09)))):
            c = _o(name + '_tine', g_cyl(0.008, 0.018, 1.0, 7), ANT, parent=D['head'], smooth=True, ink=0.004)
            _place(c, pts[j], pts[j] + Vector(d))
    D['antgrip'] = {}
    for sx in (-1, 1):   # grip points on each antler's main beam (where Jason's fist closes)
        u = 0.4; D['antgrip'][sx] = grp(f'{name}_ag{sx}', loc=(sx * (0.07 + 0.12 * u + 0.28 * u * u), 0.1 + 0.42 * u, -0.02 - 0.08 * u + 0.1 * u * u), parent=D['head'])
    D['bitept'] = grp(name + '_bitept', loc=(0, -0.07, 0.27), parent=D['head'])   # between the fangs
    # hands: narrow palm, four long bony fingers with black claws
    D['hand'] = {}
    for sd in ('L', 'R'):
        w = grp(f'{name}_wr{sd}', parent=U); D['hand'][sd] = w
        _o(f'{name}_palm{sd}', _ell(1.0, (0.05, 0.07, 0.022)), SKN, loc=(0, -0.06, 0), parent=w, smooth=True, ink=0.004)
        for i in range(4):
            xo = (i - 1.5) * 0.024; ln = 0.19 - abs(i - 1.5) * 0.025
            f_ = _o(f'{name}_fg{sd}{i}', g_cyl(0.007, 0.011, ln, 7), SKN, parent=w, smooth=True, ink=0.003)
            f_.location = (xo * 1.3, -0.12 - ln / 2, 0.012 * abs(i - 1.5)); f_.rotation_euler = (0.25, 0, xo * 1.8)
            cl = _o(f'{name}_cl{sd}{i}', g_cone(0.009, 0.06, 6), CLAW, parent=w, ink=0.002)
            cl.location = (xo * 1.3 * 1.25, -0.12 - ln - 0.02, 0.02 + 0.012 * abs(i - 1.5)); cl.rotation_euler = (math.pi + 0.35, 0, xo * 1.8)
    # hooves/claw feet
    D['foot'] = {}
    for sd in ('L', 'R'):
        f = grp(f'{name}_ft{sd}', parent=L); D['foot'][sd] = f
        for i in (-1, 0, 1):
            c = _o(f'{name}_toe{sd}', g_cone(0.02, 0.12, 6), CLAW, loc=(i * 0.035, 0.015, 0.06), rot=(math.pi / 2 - 0.15, 0, -i * 0.25), parent=f, ink=0.003)
    return D
def pose_wen(D, pos, yaw, t, arms='hang', walk=0.0, run=0.0, hunch=0.55, jaw=0.0, head_turn=0.0, head_tilt=0.0, hands=None,
             crouch=0.0, split=0.0, split_dir=1.0, show=True, ceiling=0.0, breathe=1.0, pitch=0.0, fall=0.0, lfall=0.0):
    G = D['G']; G.location = pos; G.rotation_mode = 'XYZ'
    G.rotation_euler = (math.radians(pitch) + (math.pi if ceiling > 0.5 else 0.0), math.radians(yaw) * (1 if ceiling < 0.5 else 1), 0)
    for o_ in G.children_recursive: o_.hide_render = not show
    if not show: return
    gait = max(walk, run); ph = t * (8.0 if run > walk else 4.0)
    P = Vector((0, 1.18 - 0.35 * crouch + 0.03 * gait * abs(math.sin(ph)), -0.05))
    hu = hunch + 0.2 * run; sp = Vector((0, math.cos(hu), math.sin(hu)))
    C = P + sp * 0.5; N0 = C + sp * 0.3
    Hd = N0 + Vector((0, 0.12 - 0.15 * hu, 0.22 + 0.06 * hu))
    br = 0.02 * breathe * math.sin(t * 3.1)
    D['pelvis'].location = P; _place(D['segs']['waist'], P, C + sp * -0.18)
    D['chest'].location = C + sp * 0.04; D['chest'].rotation_mode = 'XYZ'; D['chest'].rotation_euler = (hu, 0, 0)
    D['chest'].scale = (1 + br, 1 + br * 0.5, 1 + br)
    _place(D['segs']['neck'], C + sp * 0.22, Hd + Vector((0, -0.05, -0.1)))
    D['head'].location = Hd; D['head'].rotation_mode = 'XYZ'
    D['head'].rotation_euler = (math.radians(head_tilt) - 0.25 * hu + 0.25 * jaw * -1, math.radians(head_turn), 0.06 * math.sin(t * 1.7))
    D['jawp'].rotation_mode = 'XYZ'; D['jawp'].rotation_euler = (0.95 * jaw, 0, 0)
    fs_ = max(0.0, min(1.0, (jaw - 0.12) / 0.25))   # fangs retract into the gums as the mouth shuts (never poke through the snout)
    for o_ in D.get('fangs', []): o_.scale = (1.0, max(fs_, 0.001), 1.0); o_.hide_render = fs_ < 0.02
    for i, sd in enumerate('LR'):   # digitigrade legs: hip -> knee (forward) -> hock (back) -> toes
        sx = -1 if sd == 'L' else 1; ph2 = ph + (0 if sd == 'L' else math.pi)
        hip = P + Vector((sx * 0.11, -0.03, 0))
        fz = (0.42 if run > walk else 0.28) * gait * math.sin(ph2); fy = 0.15 * gait * max(0, math.cos(ph2))
        toe = Vector((sx * 0.2, 0.02 + fy, fz + 0.12)); hock = toe + Vector((0, 0.36, -0.2))
        K, Hk = _ik2(hip, hock, 0.55, 0.52, (0, 0, 1))
        _place(D['segs']['th' + sd], hip, K); _place(D['segs']['sh' + sd], K, Hk); _place(D['segs']['mt' + sd], Hk, toe)
        D['knobs']['kn' + sd].location = K; D['knobs']['hk' + sd].location = Hk
        D['foot'][sd].location = toe; D['foot'][sd].rotation_euler = (0, 0, 0)
    for i, sd in enumerate('LR'):
        sx = -1 if sd == 'L' else 1; S_ = C + sp * 0.24 + Vector((sx * 0.22, 0, 0))
        sw = 0.25 * gait * math.sin(ph + (math.pi if sd == 'L' else 0))
        tg = {'hang': (sx * 0.4, 0.45, 0.55 + sw), 'reach': (sx * 0.3, 1.85, 1.25), 'wide': (sx * 1.15, 1.85, 0.55),
              'up': (sx * 0.5, 3.0, 0.3)}.get(arms, (sx * 0.4, 0.45, 0.55))
        if arms == 'hands' and hands: tg = hands[i]
        T = Vector(tg) + Vector((0, 0.04 * math.sin(t * 2.3 + i), 0.03 * math.sin(t * 1.7 + i)))
        pole = (sx * 0.7, 0.2, -0.7) if arms in ('hang', 'wide') else (sx * 0.8, -0.4, -0.3)
        E, W_ = _ik2(S_, T, 0.78, 0.76, pole)
        _place(D['segs']['ua' + sd], S_, E); _place(D['segs']['fa' + sd], E, W_); D['knobs']['el' + sd].location = E
        h = D['hand'][sd]; h.location = W_; h.rotation_mode = 'QUATERNION'
        h.rotation_quaternion = Vector((0, -1, 0)).rotation_difference((W_ - E).normalized()); h.scale = (1.25, 1.25, 1.25)
    # waist cut: upper parts live under U positioned in G space; to split, move U's pivot to the cut and slide/tip it
    cut = P + sp * 0.2
    U = D['U']; U.rotation_mode = 'XYZ'
    sp_ = max(0.0, min(1.0, split))
    for o_ in U.children: o_.location = o_.location - cut
    fl = max(0.0, min(1.15, fall))   # after the slide the upper half topples off and hits the floor (fl > 1 = bounce overshoot)
    off = Vector((0.42 * split_dir * sp_ + 0.35 * split_dir * fl, 0.12 * sp_ - 0.3 * sp_ * sp_, 0.12 * sp_ + 0.12 * fl))
    off.y -= (cut.y + off.y - 0.26) * min(1.0, fl)
    U.location = cut + off
    U.rotation_euler = (0.15 * sp_ + 0.25 * fl, 0.0, -0.55 * split_dir * sp_ - 1.02 * split_dir * fl)
    D['capU'].location = Vector((0, -0.02, 0)) + (sp * 0.0); D['capL'].location = cut
    D['capU'].hide_render = D['capL'].hide_render = sp_ <= 0.01
    D['cut'] = cut
    Lg = D['L']; Lg.rotation_mode = 'XYZ'; lf_ = max(0.0, min(1.1, lfall))   # the legs topple backwards onto the floor once the top is gone
    Lg.rotation_euler = (-1.35 * lf_, 0.0, 0.25 * lf_); Lg.location = (0.0, 0.0, -0.1 * lf_)
