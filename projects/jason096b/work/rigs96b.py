# ---------------- Jason vs SCP-096: The Rematch: the rigs (Jason unmasked + coming apart, 096 wearing Jason's mask, three campers) ----------------
EXTRAS = {}
def char_extras(ch, o): pass
RIGQ = []; RIGS = {}
def _w(o): bpy.context.view_layer.update(); return ROOT.matrix_world.inverted() @ o.matrix_world.translation
def _rot(D, o):
    G = D['G']; G.rotation_mode = 'XYZ'
    G.rotation_euler = (math.radians(o.get('pitch', 0)), math.radians(o.get('yaw', 0)), math.radians(o.get('roll', 0)))
def _hide_g(g):
    g.hide_render = True
    for c_ in g.children_recursive: c_.hide_render = True
def _show_g(g):
    g.hide_render = False
    for c_ in g.children_recursive: c_.hide_render = False
def _to_local(p, a):   # ROOT-space point -> rig local (undo position + yaw)
    ya = math.radians((a.get('opts') or {}).get('yaw', 0)); dx, dy, dz = p[0] - a['x'], p[1] - a['y'], p[2] - a['z']
    return (dx * math.cos(-ya) + dz * math.sin(-ya), dy, -dx * math.sin(-ya) + dz * math.cos(-ya))
def _loc_g(D, p):      # ROOT-space point -> the rig group's own local space (honours pitch/roll)
    bpy.context.view_layer.update(); M = ROOT.matrix_world.inverted() @ D['G'].matrix_world
    return tuple(M.inverted() @ Vector(p))
def _dir_g(D, d):
    bpy.context.view_layer.update(); R_ = (ROOT.matrix_world.inverted() @ D['G'].matrix_world).to_3x3().normalized()
    return tuple((R_.inverted() @ Vector(d)).normalized())
def _aim(D, grpo, hand, d_local):
    """Point a held weapon: handle (local +z) along d_local, edge (local +y) leading (rig G space)."""
    from mathutils import Matrix as _M
    bd = Vector(d_local).normalized()
    hint = Vector((0, 0, 1)) if bd.y < -0.35 else Vector((0.0, -bd.z, bd.y))
    if hint.length < 1e-4: hint = Vector((0, 0, 1))
    e = hint - bd * hint.dot(bd)
    if e.length < 1e-4: e = Vector((0, -1, 0)) - bd * bd.y
    e.normalize(); xa = e.cross(bd).normalized()
    q = _M((xa, e, bd)).transposed().to_quaternion()
    grpo.rotation_mode = 'QUATERNION'; grpo.rotation_quaternion = hand.rotation_quaternion.inverted() @ q
CAPM = mat_toon('#a3101c', 0.35, 0.3, emit='#6a0810', emit_s=0.35)
def _rcap(nm, par, loc, rot, r):
    g = grp(nm, loc, rot, parent=par)
    _o(nm + 'c', _ell(1.0, (r, r * 0.35, r)), CAPM, parent=g, smooth=True, ink=0.004)
    _o(nm + 'b', g_sphere(r * 0.38, 8, 6), mat_toon('#efe6d2', 0.8, 0.05, emit='#efe6d2', emit_s=0.2), loc=(0, r * 0.18, 0), parent=g, smooth=True, ink=0.002)
    for k in range(3): _o(nm + 'd', _ell(1.0, (0.012, 0.035 + 0.012 * k, 0.012)), CAPM, loc=(r * 0.7 * math.cos(k * 2.1), -0.04 - 0.01 * k, r * 0.7 * math.sin(k * 2.1)), parent=g, smooth=True, ink=0)
    _hide_g(g); return g
CAMP_ = {'cr': 'ranger', 'cb': 'beanie', 'cc': 'cap'}
def _rig(k):
    if k not in RIGS:
        if k == 'jason':
            D = make_jason('jasR'); blood_jason(D, 'jasR')
            D['caps'] = {'aL': _rcap('jasR_caL', D['chest'], (-0.34, 0.2, 0), (0, 0, P2), 0.085), 'aR': _rcap('jasR_caR', D['chest'], (0.34, 0.2, 0), (0, 0, -P2), 0.085),
                         'lL': _rcap('jasR_clL', D['pelvis'], (-0.12, -0.13, 0), (math.pi, 0, 0), 0.1), 'lR': _rcap('jasR_clR', D['pelvis'], (0.12, -0.13, 0), (math.pi, 0, 0), 0.1),
                         'h': _rcap('jasR_ch', D['chest'], (0, 0.37, 0.02), (0, 0, 0), 0.075)}
        elif k == 'shy':
            D = make_shy('shyR'); blood_shy(D, 'shyR'); shy_mask(D, 'shyR')
        else:
            D = make_camper(k + 'R', CAMP_[k])
        RIGS[k] = D
    return RIGS[k]
CUTS = {'aL': (('uaL', 'faL'), ('elL', 'cfL'), 'L', None), 'aR': (('uaR', 'faR'), ('elR', 'cfR'), 'R', None),
        'lL': (('thL', 'shL'), ('knL',), None, 'L'), 'lR': (('thR', 'shR'), ('knR',), None, 'R')}
def _pose_j(a, t, hands=None):
    o = a.get('opts') or {}; D = _rig('jason')
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands' if hands else o.get('arms', 'hands'), walk=o.get('walk', 0), run=o.get('run', 0),
               hunch=o.get('hunch', 0.12), head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), mask=0, swing=o.get('swing', 0),
               hands=hands or o.get('hands'), lean=o.get('lean', 0), crouch=o.get('crouch', 0), mach_roll=o.get('mach_roll', 1.57), kick=o.get('kick', 0), kneel=o.get('kneel', 0),
               breathe=o.get('breathe', 1.0), arms_prev=None if hands else o.get('arms_prev'), arms_u=o.get('arms_u', 1.0), hands_prev=None if hands else o.get('hands_prev'), sit=o.get('sit', 0))
    _rot(D, o)
    return D
def _finish_j(D, o):
    set_blood(D, o.get('blood', 0.0))
    if not o.get('mach', 1): _hide_g(D['mach'])
    else:
        if o.get('mdirR'): _aim(D, D['mach'], D['hand']['R'], o['mdirR'])
    cut = o.get('cut') or {}
    for k, (segs, knobs, hand, foot) in CUTS.items():
        on = bool(cut.get(k))
        for s_ in segs: D['segs'][s_].hide_render = on or D['segs'][s_].hide_render
        for n_ in knobs: D['knobs'][n_].hide_render = on or D['knobs'][n_].hide_render
        if on and hand: _hide_g(D['hand'][hand])
        if on and foot: D['foot'][foot].hide_render = True
        (_show_g if on else _hide_g)(D['caps'][k])
    if cut.get('aR'): _hide_g(D['mach'])
    if cut.get('h'):
        _hide_g(D['head']); D['segs']['neck'].hide_render = True
    (_show_g if cut.get('h') else _hide_g)(D['caps']['h'])
def _pose_s(a, t, hands=None, axes=None):
    o = a.get('opts') or {}; D = _rig('shy')
    pose_shy(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands' if hands else o.get('arms', 'hang'), walk=o.get('walk', 0), run=o.get('run', 0),
             hunch=o.get('hunch', 0.25), scream=o.get('scream', 0), hands=hands or o.get('hands'), head_turn=o.get('head_turn', 0), crouch=o.get('crouch', 0.15),
             hand_axes=axes, elbows=o.get('elbows', 1.0), curl=tuple(o.get('curl', (0, 0))), sit=o.get('sit', 0))
    _rot(D, o)
    if o.get('head_tilt'): D['head'].rotation_euler.x += math.radians(o['head_tilt'])
    set_blood(D, o.get('blood', 0.0))
    sm = o.get('smask', 0)
    (_show_g if sm else _hide_g)(D['smask'])
    if sm:
        want = 'crack' if sm >= 2 else 'whole'
        if D.get('_smt') != want:
            fn = 'jason_mask_crack.png' if want == 'crack' else 'jason_mask.png'
            for n_ in D['smaskd'].active_material.node_tree.nodes:
                if n_.type == 'TEX_IMAGE': n_.image = bpy.data.images.load(os.path.join(C3_TEX, fn), check_existing=True)
            D['_smt'] = want
        if sm < 2 and 'jawd' in D:
            for o_ in D['jawd'].values(): o_.hide_render = True
    return D
def _pose_c(a, t):
    o = a.get('opts') or {}; D = _rig(a['who'])
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands', walk=o.get('walk', 0), run=o.get('run', 0), hunch=o.get('hunch', 0.05),
               head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), hands=o.get('hands'), lean=o.get('lean', 0), crouch=o.get('crouch', 0), sit=o.get('sit', 0),
               breathe=0.8, arms_prev=o.get('arms_prev'), arms_u=o.get('arms_u', 1.0), hands_prev=o.get('hands_prev'), mach_roll=1.57)
    _rot(D, o); camper_after_pose(D, o.get('face', 'afraid'))
    if 'flash' in D: (_show_g if o.get('flash', 1) else _hide_g)(D['flash'])
    return D
RIG_WHO = ('jason', 'shy', 'cr', 'cb', 'cc')
def place_rigs(f, t):
    q = {w: next((a for a in RIGQ if a['who'] == w), None) for w in RIG_WHO}
    for k, a in q.items():
        if a is None and k in RIGS:
            (pose_shy if k == 'shy' else pose_jason)(RIGS[k], (0, -40, 0), 0, t, show=False)
    ja, sa = q['jason'], q['shy']; jo = (ja.get('opts') or {}) if ja else {}; so = (sa.get('opts') or {}) if sa else {}
    J = W = None
    if ja and sa and so.get('grab'):            # 096's fists closed round Jason's wrists (his left on Jason's right)
        J = _pose_j(ja, t); _finish_j(J, jo); cut = jo.get('cut') or {}
        hs = []
        for sd, jd in (('L', 'R'), ('R', 'L')):
            if cut.get('a' + jd): hs.append(so['hands'][0 if sd == 'L' else 1] if so.get('hands') else (0.0, 1.2, 0.6))
            else: hs.append(_to_local(tuple(_w(J['hand'][jd]) + Vector((0, -0.05, 0))), sa))
        W = _pose_s(sa, t, hands=tuple(hs))
    elif ja and sa and so.get('legs'):          # 096 bent over, fists on Jason's boots
        J = _pose_j(ja, t); _finish_j(J, jo)
        hs = (_to_local(tuple(_w(J['foot']['R'])), sa), _to_local(tuple(_w(J['foot']['L'])), sa))
        W = _pose_s(sa, t, hands=hs)
    elif ja and sa and so.get('headgrab'):      # 096's right fist on top of Jason's head
        J = _pose_j(ja, t); _finish_j(J, jo)
        hp = tuple(_w(J['head']) + Vector((0, 0.18, 0)))
        W = _pose_s(sa, t, hands=(so['hands'][0] if so.get('hands') else (-0.5, 0.5, 0.3), _to_local(hp, sa)))
    elif ja and sa and jo.get('bite'):          # the machete blade clamped in 096's teeth
        W = _pose_s(sa, t); bpy.context.view_layer.update()
        mouth = _w(W['jawp']) + Vector((0, -0.12, 0))
        J0 = _pose_j(ja, t); sh = _w(J0['shp']['R']) if 'shp' in J0 else _w(J0['chest'])
        d = (mouth - sh); d.y *= 0.4; d.normalize()
        hand = mouth - d * 0.74
        J = _pose_j(ja, t, hands=(jo['hands'][0], _loc_g(J0, tuple(hand))))
        _finish_j(J, dict(jo, mdirR=None)); _aim(J, J['mach'], J['hand']['R'], _dir_g(J, tuple(d)))
    elif ja and sa and jo.get('maskput'):       # Jason presses the mask onto 096's face with both hands
        W = _pose_s(sa, t); bpy.context.view_layer.update()
        fw = Vector((math.sin(math.radians(so.get('yaw', 0))), 0, math.cos(math.radians(so.get('yaw', 0)))))
        fc = _w(W['head']) + fw * 0.2
        J = _pose_j(ja, t, hands=(_loc_g(_rig('jason'), tuple(fc + Vector((0, 0.0, 0)) - fw.cross(Vector((0, 1, 0))) * 0.12)),
                                  _loc_g(_rig('jason'), tuple(fc + fw.cross(Vector((0, 1, 0))) * 0.12))))
        _finish_j(J, jo)
    else:
        if ja: J = _pose_j(ja, t); _finish_j(J, jo)
        if sa: W = _pose_s(sa, t)
    for k in ('cr', 'cb', 'cc'):
        if q[k]: _pose_c(q[k], t)
    place_parts(f)
    hide_occluders()
