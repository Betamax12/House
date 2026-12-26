# Jason: big slasher built on the shy.py IK skeleton (Y-up under ROOT, faces +z at yaw 0, feet on y = 0, ~2.05 m tall).
# Needs shy.py (_seg/_place/_ik2) and dog.py (_ell/_decal_shell/_o) helpers.
# make_jason(name) -> dict
# pose_jason(D, pos, yaw, t, arms='hang', walk=0, hunch=0.12, head_turn=0, head_tilt=0, mask=1, swing=0, hands=None, lean=0, crouch=0)
#   arms: 'hang' | 'raise' (machete up behind the head) | 'swing' (swing=0 wound up -> 1 follow-through) | 'hands' (hands=((l),(r)) local targets)
#         | 'grab' (both fists forward at chest height)
JSKIN = '#b79a8c'
def make_jason(name='jason'):
    D = {'name': name}; G = grp(name); D['G'] = G
    SH = mat_toon('#4f6b4a', 0.95, 0.03); SHd = mat_toon('#3f573b', 0.95, 0.03); PA = mat_toon('#8a8780', 0.95, 0.03)
    SK = mat_toon(JSKIN, 0.95, 0.02, emit=JSKIN, emit_s=0.15); BO = mat_toon('#1d1b20', 0.7, 0.15)
    HEADM = mat_toon('#6f665a', 0.95, 0.02)
    seg = lambda k, r0, r1, M: _seg(f'{name}_{k}', r0, r1, M, G)
    D['segs'] = {'uaL': seg('uaL', 0.085, 0.075, SH), 'uaR': seg('uaR', 0.085, 0.075, SH),
                 'faL': seg('faL', 0.07, 0.058, SK), 'faR': seg('faR', 0.07, 0.058, SK),
                 'thL': seg('thL', 0.11, 0.09, PA), 'thR': seg('thR', 0.11, 0.09, PA),
                 'shL': seg('shL', 0.09, 0.075, PA), 'shR': seg('shR', 0.09, 0.075, PA),
                 'neck': seg('neck', 0.075, 0.07, HEADM)}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(r, 12, 8), M, parent=G, smooth=True, ink=0.009)
                  for k, r, M in (('elL', 0.078, SH), ('elR', 0.078, SH), ('knL', 0.095, PA), ('knR', 0.095, PA))}
    for sd in 'LR':   # rolled-up sleeve cuff at the elbow
        D['knobs']['cf' + sd] = _o(f'{name}_cf{sd}', g_cyl(0.085, 0.085, 0.06, 14), SHd, parent=G, smooth=True, ink=0.007)
    # torso: broad barrel chest + shirt front decal + belt + hips
    D['chest'] = grp(name + '_chest', parent=G)
    _o(name + '_torso', _ell(1.0, (0.27, 0.34, 0.18)), SH, parent=D['chest'], smooth=True, ink=0.01)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_shirt.png'), sc=(0.272, 0.342, 0.182), R0=0.36, zmin=0.05)
    _o(name + '_shirtd', bm, m, parent=D['chest'], ink=0, shadow=False)
    for sx in (-1, 1): _o(name + '_shoulder', _ell(1.0, (0.11, 0.1, 0.12)), SH, loc=(sx * 0.25, 0.2, 0), parent=D['chest'], smooth=True, ink=0.009)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.24, 0.15, 0.16)), PA, parent=G, smooth=True, ink=0.01)
    D['belt'] = _o(name + '_belt', g_cyl(0.215, 0.215, 0.06, 24), BO, parent=G, smooth=True, ink=0.006)
    # head: bald rotten scalp + hockey mask (front decal, cracked variant), mask can be torn off (mask=0)
    D['head'] = grp(name + '_head', parent=G); D['head'].scale = (1.22, 1.22, 1.22)
    _o(name + '_skull', _ell(1.0, (0.135, 0.165, 0.145)), HEADM, parent=D['head'], smooth=True, ink=0.01)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_face.png'), sc=(0.137, 0.167, 0.147), R0=0.17, zmin=0.0)
    D['face'] = _o(name + '_faced', bm, m, parent=D['head'], ink=0, shadow=False)
    for i in range(7):   # lumpy scalp
        a = i * 0.9; _o(name + '_lump', _ell(1.0, (0.04, 0.03, 0.04)), HEADM, loc=(0.1 * math.sin(a), 0.1 + 0.04 * math.cos(a * 1.7), -0.05 + 0.06 * math.cos(a)), parent=D['head'], smooth=True, ink=0.004)
    D['mask'] = grp(name + '_maskg', parent=D['head'])
    _o(name + '_maskb', _ell(1.0, (0.128, 0.162, 0.06)), mat_toon('#ece6d6', 0.6, 0.1, emit='#ece6d6', emit_s=0.3), loc=(0, -0.005, 0.12), parent=D['mask'], smooth=True, ink=0.008)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_mask.png'), sc=(0.131, 0.165, 0.063), R0=0.165, zmin=0.0)
    D['maskd'] = _o(name + '_maskd', bm, m, loc=(0, -0.005, 0.122), parent=D['mask'], ink=0, shadow=False)
    D['strap'] = _o(name + '_strap', g_cyl(0.14, 0.14, 0.025, 24), BO, loc=(0, 0.06, 0.0), rot=(0.15, 0, 0), parent=D['mask'], smooth=True, ink=0.004)
    D['faceF'] = grp(name + '_faceF', loc=(0, 0.0, 0.2), parent=D['head'])   # just in front of the mask (contact point for grabs)
    D['shp'] = {sd: grp(f'{name}_shp{sd}', parent=G) for sd in 'LR'}          # top of each shoulder (bite point)
    # fists: knuckle ball + thumb; boots
    D['hand'] = {}
    for sd in ('L', 'R'):
        w = grp(f'{name}_wr{sd}', parent=G); D['hand'][sd] = w; sx = -1 if sd == 'L' else 1
        _o(f'{name}_fist{sd}', _ell(1.0, (0.075, 0.085, 0.07)), SK, loc=(0, -0.07, 0), parent=w, smooth=True, ink=0.006)
        _o(f'{name}_thumb{sd}', _ell(1.0, (0.025, 0.045, 0.025)), SK, loc=(-sx * 0.06, -0.06, 0.03), parent=w, smooth=True, ink=0.004)
    D['foot'] = {sd: _o(f'{name}_bt{sd}', _ell(1.0, (0.085, 0.06, 0.16)), BO, parent=G, smooth=True, ink=0.006) for sd in ('L', 'R')}
    # machete in the right fist: black grip + long blade (blade runs along local +z of the grip group)
    D['mach'] = grp(name + '_mach', loc=(0, -0.07, 0), parent=D['hand']['R'])
    STEEL = mat_toon('#c3c7cc', 0.25, 0.6, emit='#c3c7cc', emit_s=0.25)
    _o(name + '_grip', g_cyl(0.022, 0.022, 0.2, 10), BO, rot=(math.pi / 2, 0, 0), parent=D['mach'], ink=0.004)
    bl = bmesh.new()   # flat blade: wide near the tip, slight curve
    P_ = [(0, -0.03, 0.1), (0, 0.045, 0.1), (0, 0.065, 0.55), (0, 0.1, 0.74), (0, 0.0, 0.84), (0, -0.04, 0.72)]
    vs = [bl.verts.new((x - 0.006, y, z)) for x, y, z in P_] + [bl.verts.new((x + 0.006, y, z)) for x, y, z in P_]
    n_ = len(P_); bl.faces.new(vs[:n_]); bl.faces.new(vs[n_:][::-1])
    for i in range(n_): j = (i + 1) % n_; bl.faces.new((vs[i], vs[j], vs[n_ + j], vs[n_ + i]))
    D['blade'] = _o(name + '_blade', bl, STEEL, parent=D['mach'], ink=0.006)
    D['blood'] = _o(name + '_bld', _ell(1.0, (0.008, 0.03, 0.12)), mat_toon('#8a1820', 0.6, 0.1), loc=(0, 0.035, 0.6), parent=D['mach'], smooth=True, ink=0)
    D['blood'].hide_render = True
    return D
MACH_PREV = [None]
def pose_jason(D, pos, yaw, t, arms='hang', walk=0.0, hunch=0.12, head_turn=0.0, head_tilt=0.0, mask=1.0, swing=0.0, hands=None,
               lean=0.0, crouch=0.0, show=True, breathe=1.0, run=0.0, mach_roll=1.57, kick=0.0, kneel=0.0, arms_prev=None, arms_u=1.0, hands_prev=None, sit=0.0):
    G = D['G']; G.location = pos; G.rotation_euler = (0, math.radians(yaw), 0)
    for o_ in G.children_recursive: o_.hide_render = not show
    D['blood'].hide_render = True
    if not show: return
    gait = max(walk, run); ph = t * (D.get('run_rate', 6.5) if run > walk else 4.2)
    P = Vector((0, D.get('hip_y', 1.02) - 0.18 * crouch - 0.44 * kneel + 0.025 * gait * abs(math.sin(ph)), 0.0))
    if sit > 0: P = P.lerp(Vector((0, 0.56, -0.12)), min(1.0, sit))   # sitting: pelvis down and back onto the seat
    hu = hunch + 0.15 * run + lean; sp = Vector((0, math.cos(hu), math.sin(hu)))
    tw = 0.0
    if arms == 'swing': tw = (0.55 - 1.25 * max(-0.1, min(1.15, swing)))   # shoulders wind back for the wind-up, drive through on the slash
    C = P + sp * 0.36; Hd = C + sp * 0.5 + Vector((0, 0.05, 0.04))
    br = 0.012 * breathe * math.sin(t * 2.1)
    D['pelvis'].location = P + Vector((0, 0.02, 0)); D['belt'].location = P + sp * 0.12
    D['belt'].rotation_mode = 'XYZ'; D['belt'].rotation_euler = (hu, 0, 0)
    D['chest'].location = C + sp * 0.06; D['chest'].rotation_mode = 'XYZ'; D['chest'].rotation_euler = (hu, tw * 0.5, 0)
    D['chest'].scale = (1 + br, 1 + br, 1 + br)
    D['head'].location = Hd; D['head'].rotation_mode = 'XYZ'
    D['head'].rotation_euler = (math.radians(head_tilt) + 0.6 * hu, math.radians(head_turn) + tw * 0.3, 0.03 * math.sin(t * 0.9))
    from mathutils import Euler as _E
    ne = Vector(D.get('neck_end', (0, -0.12, -0.02)))   # the neck always ends inside the (rotated) head, so the head stays attached
    _place(D['segs']['neck'], C + sp * 0.33, Hd + _E(D['head'].rotation_euler, 'XYZ').to_matrix() @ ne)
    D['mask'].hide_render = mask < 0.5
    for o_ in D['mask'].children: o_.hide_render = mask < 0.5
    for i, sd in enumerate('LR'):
        sx = -1 if sd == 'L' else 1; ph2 = ph + (0 if sd == 'L' else math.pi)
        hip = P + Vector((sx * D.get('hipw', 0.13), -0.06, 0))
        if 'hp' + sd in D['knobs']: D['knobs']['hp' + sd].location = hip
        fz = (D.get('run_stride', 0.36) if run > walk else 0.26) * gait * math.sin(ph2); fy = 0.12 * gait * max(0, math.cos(ph2))
        foot = Vector((sx * 0.17, 0.07 + fy, fz + 0.02))
        if sit > 0: foot = foot.lerp(Vector((sx * 0.15, 0.07, 0.34)), min(1.0, sit))
        if sd == 'R' and kick > 0: foot = foot.lerp(Vector((0.12, 0.62, 0.78)) if kick <= 1 else Vector((0.12, 0.5, 0.95)), min(1.0, kick))
        pole_ = D.get('kpole', (0, 0, 1))
        if kneel > 0:
            fk = Vector((0.17, 0.06, -0.44)) if sd == 'R' else Vector((-0.17, 0.07, 0.36))
            foot = foot.lerp(fk, min(1.0, kneel)); pole_ = (0, -0.6, 1) if sd == 'R' else (0, 0.3, 1)
        K, F = _ik2(hip, foot, 0.5, 0.5, pole_)
        _place(D['segs']['th' + sd], hip, K); _place(D['segs']['sh' + sd], K, F); D['knobs']['kn' + sd].location = K
        D['foot'][sd].location = F + Vector((0, -0.01, 0.06)); D['foot'][sd].rotation_euler = (0, 0, 0)
    cz, sz = math.cos(tw * 0.5), math.sin(tw * 0.5)
    rot = lambda v: Vector((v.x * cz + v.z * sz, v.y, -v.x * sz + v.z * cz))
    mach = None
    for i, sd in enumerate('LR'):
        sx = -1 if sd == 'L' else 1; S_ = C + sp * 0.24 + rot(Vector((sx * D.get('shw', 0.3), 0, 0)))
        D['shp'][sd].location = S_ + Vector((0, 0.1, 0))
        sw = 0.25 * gait * math.sin(ph + (math.pi if sd == 'L' else 0))
        def _tg(arms, hands, mach=None):
            if arms == 'raise':
                tg = (0.38, 2.2, -0.08)
                if sd == 'L': tg = hands[0] if hands else (-0.42, 1.05, 0.28)
                mach = (0.0, 0.5, -0.9)
            elif arms == 'swing':   # wide flat slash with the arm at full length, measured from the (twisting) right shoulder
                u_ = max(-0.1, min(1.15, swing)); q_ = max(0.0, u_) / 1.15
                KD = [(0.0, (0.25, 0.75, -0.6)), (0.3, (0.85, 0.2, 0.2)), (0.55, (0.45, -0.05, 0.9)), (0.8, (-0.45, -0.15, 0.88)), (1.0, (-0.85, -0.3, 0.45))]
                for (q0, a0), (q1, a1) in zip(KD, KD[1:]):
                    if q0 <= q_ <= q1:
                        w_ = (q_ - q0) / (q1 - q0); w_ = w_ * w_ * (3 - 2 * w_); dv = Vector(a0).normalized().lerp(Vector(a1).normalized(), w_).normalized(); break
                if sd == 'R':
                    tg = tuple(S_ + dv * 0.8)
                    mach = tuple((dv + Vector((0, 0.15, 0))).normalized())
                else: tg = (-0.4, 1.0 + 0.1 * q_, 0.32 - 0.1 * q_)
            elif arms == 'chop':      # overhead diagonal chop: fist rides a vertical arc from up-behind to low-front-left, blade radial
                th = math.radians(125 - 165 * swing)
                tg = (0.38 - 0.55 * min(1.0, max(0.0, swing)), 1.58 + 0.7 * math.sin(th), 0.7 * math.cos(th)) if sd == 'R' else (-0.42, 1.0 + 0.1 * swing, 0.3)
                mach = (-0.35 * swing, math.sin(th), math.cos(th))
                if sd == 'L' and hands: tg = hands[0]
            elif arms == 'grab': tg = (sx * 0.22, 1.42, 0.62)
            elif arms == 'hands' and hands: tg = hands[i]
            else: tg = (sx * (D.get('shw', 0.3) + 0.1), D.get('hang_y', 0.62), 0.1 + sw)
            return tg, mach
        tg, mach = _tg(arms, hands)
        if arms_prev is not None and arms_u < 1.0:   # in-between: ease from the old arm pose to the new one along an outward arc
            tg0, m0 = _tg(arms_prev, hands_prev if hands_prev else hands)
            u_ = arms_u; arc = math.sin(math.pi * u_)
            tg = tuple(a0 + (a1 - a0) * u_ for a0, a1 in zip(tg0, tg)); tg = (tg[0] + sx * 0.12 * arc, tg[1] + 0.08 * arc, tg[2] + 0.18 * arc)
            if sd == 'R': MACH_PREV[0] = m0
        T = Vector(tg) + Vector((0, 0.01 * math.sin(t * 2 + i), 0))
        pole = (sx * D.get('pole_x', 0.5), -0.4, -0.6) if arms == 'hang' else (sx * 0.8, -0.5, -0.3)
        if arms == 'swing' and sd == 'R':   # elbow points down and away from the body all through the slash
            q2 = max(0.0, min(1.0, swing / 1.15)); pole = (0.7 - 0.9 * q2, -1.0, -0.35 + 0.2 * q2)
        if arms == 'hands' and sd == 'L' and hands and hands[0][1] > 1.2: pole = (-0.9, -0.6, 0.1)   # raised hand (catch): elbow out to the side, not back
        E, W_ = _ik2(S_, T, D.get('arm', 0.42), D.get('arm', 0.42), pole)
        if 'so' + sd in D['knobs']: D['knobs']['so' + sd].location = S_
        if 'wr' + sd in D['knobs']: D['knobs']['wr' + sd].location = W_
        _place(D['segs']['ua' + sd], S_, E); _place(D['segs']['fa' + sd], E, W_); D['knobs']['el' + sd].location = E
        cf = D['knobs']['cf' + sd]; cf.location = E + (W_ - E).normalized() * 0.05; cf.rotation_mode = 'QUATERNION'
        cf.rotation_quaternion = Vector((0, 1, 0)).rotation_difference((W_ - E).normalized())
        h = D['hand'][sd]; h.location = W_; h.rotation_mode = 'QUATERNION'
        h.rotation_quaternion = Vector((0, -1, 0)).rotation_difference((W_ - E).normalized())
        h.scale = (1.0, 1.0, 1.0)
    # machete: blade direction in G space (default: hanging down-forward from the fist)
    fa = (D['hand']['R'].location - D['knobs']['elR'].location).normalized()
    bd = Vector(mach).normalized() if mach else (fa * 0.55 + Vector((0, 0, 1))).normalized()
    if arms_prev is not None and arms_u < 1.0:
        m0 = MACH_PREV[0]; b0 = Vector(m0).normalized() if m0 else (fa * 0.55 + Vector((0, 0, 1))).normalized()
        bd = b0.lerp(bd, arms_u).normalized()
    M_ = D['mach']; M_.rotation_mode = 'QUATERNION'
    q_world = Vector((0, 0, 1)).rotation_difference(bd)
    from mathutils import Quaternion as _Q
    q_roll = _Q(bd, mach_roll)
    M_.rotation_quaternion = D['hand']['R'].rotation_quaternion.inverted() @ (q_roll @ q_world)
