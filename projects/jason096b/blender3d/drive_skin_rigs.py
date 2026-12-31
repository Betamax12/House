# ---------------- Jason vs the Skinwalker: Char3D extras (stitches, the too-wide smile) + the two rigs and how they touch ----------------
EXTRAS = {}
STM = mat_toon('#3a0608', 0.6, 0.1); STR = mat_toon('#b0121e', 0.4, 0.3, emit='#6a0810', emit_s=0.3)
GUMC = mat_toon('#1a0306', 0.6, 0.1, emit='#2a0508', emit_s=0.2); TTH = mat_toon('#f2ead2', 0.45, 0.05, emit='#f2ead2', emit_s=0.35)
def _stitches(ch):
    g = grp('stitch_' + ch.label, parent=ch.body); ys = 0.2
    ax, az = _body_half(ys); pts = [(ax * 1.03 * math.cos(a), ys + 0.012 * math.sin(3 * a), az * 1.03 * math.sin(a)) for a in [i * math.tau / 40 for i in range(41)]]
    obj('stseam_' + ch.label, g_tube(pts, 0.007, 6), STR, parent=g, ink=0, smooth=True)
    for k in range(22):
        a = k * math.tau / 22; p = Vector((ax * 1.05 * math.cos(a), ys + 0.012 * math.sin(3 * a), az * 1.05 * math.sin(a)))
        o_ = obj('stbar_' + ch.label, g_box(0.006, 0.06, 0.006), STM, loc=tuple(p), rot=(0, -a + P2, 0.5 * (1 if k % 2 else -1)), parent=g, ink=0)
    for k in range(3):   # dribbles
        a = 1.2 + k * 0.4; p = Vector((ax * 1.04 * math.cos(a), ys - 0.04, az * 1.04 * math.sin(a)))
        obj('stdrip_' + ch.label, _ell(1.0, (0.008, 0.035, 0.004)), STR, loc=tuple(p), rot=(0, -a + P2, 0), parent=g, smooth=True, ink=0)
    return g
def _wide(ch):
    """A crescent mouth that runs almost ear to ear, with a row of small teeth, on the front of the head ellipsoid."""
    g = grp('wide_' + ch.label, parent=ch.head); r = C3['RH']
    def surf(x, y): return 0.9 * r * math.sqrt(max(0.0, 1 - (x / r) ** 2 - (y / (0.94 * r)) ** 2)) + 0.004
    bm = bmesh.new(); N = 24; top = []; bot = []
    for i in range(N + 1):
        u = -1 + 2 * i / N; x = u * 0.19; yt = -0.055 + 0.05 * u * u; yb = yt - 0.008 - 0.075 * (1 - u * u) ** 0.7
        top.append(bm.verts.new((x, yt, surf(x, yt)))); bot.append(bm.verts.new((x, yb, surf(x, yb))))
    for i in range(N): bm.faces.new((bot[i], bot[i + 1], top[i + 1], top[i]))
    obj('wgum_' + ch.label, bm, GUMC, parent=g, ink=0.003, shadow=False)
    for i in range(1, 16):
        u = -1 + 2 * i / 16; x = u * 0.18; y = -0.055 + 0.05 * u * u - 0.012
        obj('wtooth_' + ch.label, g_box(0.014, 0.02, 0.006), TTH, loc=(x, y, surf(x, y) + 0.002), rot=(-math.asin(min(0.9, y / r)) * 0.6, math.asin(max(-0.9, min(0.9, x / r))) * 0.9, 0), parent=g, ink=0, shadow=False)
        if i % 2 == 0:
            yb = -0.055 + 0.05 * u * u - 0.008 - 0.075 * (1 - u * u) ** 0.7 + 0.01
            obj('wtoothb_' + ch.label, g_box(0.012, 0.016, 0.006), TTH, loc=(x, yb, surf(x, yb) + 0.002), rot=(0, math.asin(max(-0.9, min(0.9, x / r))) * 0.9, 0), parent=g, ink=0, shadow=False)
    return g
CLAWARM = mat_toon('#4e3826', 0.98, 0.02); CLAWSK = mat_toon('#5a524b', 0.95, 0.02, emit='#5a524b', emit_s=0.06); CLAWC = mat_toon('#1c1816', 0.5, 0.25)
def _claw_arm(ch, on):
    """Her right arm only turns into the Skinwalker's: a long furred arm with a grey knuckled paw and four hooked black claws."""
    e = EXTRAS.setdefault(ch.label, {})
    if 'clawobjs' not in e:
        e['clawobjs'] = [obj(f'clawc{k}_' + ch.label, g_cone(0.022, 0.24, 8), CLAWC, parent=ch.root, ink=0.003, smooth=True) for k in range(4)]
        e['clawpaw'] = obj('clawpaw_' + ch.label, _ell(1.0, (0.075, 0.06, 0.09)), CLAWSK, parent=ch.root, ink=0.006, smooth=True)
        e['clawtube'] = None
    if e['clawtube']: bpy.data.objects.remove(e['clawtube'], do_unlink=True); e['clawtube'] = None
    vis = on and not ch.root.hide_render
    for o_ in e['clawobjs'] + [e['clawpaw']]: o_.hide_render = not vis
    if not vis: return
    ch.hands[1].hide_render = True
    b = ch.body; Mb = Matrix.Translation(Vector(b.location)) @ Euler(b.rotation_euler, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((*b.scale, 1))
    ys = C3['BH'] - 0.12; S = Mb @ Vector((_body_half(ys)[0] - 0.006, ys, -0.01)); T = Vector(ch.hands[1].location)
    d = (T - S); L = d.length; dn = d.normalized()
    E = S + d * 0.5 + Vector((0.07, -0.05, -0.06)) * min(1.0, 0.6 / max(L, 0.1))
    pts = [S + (E - S) * u for u in (0, 0.33, 0.66)] + [E + (T - E) * u for u in (0, 0.33, 0.66, 1.0)]
    bm = bmesh.new()
    for k_ in range(len(pts) - 1):   # tapering fur: thick at the shoulder, ropey at the wrist
        r_ = 0.06 - 0.025 * k_ / (len(pts) - 1)
        t_ = g_tube([tuple(pts[k_]), tuple(pts[k_ + 1])], r_, 8); me = bpy.data.meshes.new('tmp'); t_.to_mesh(me); t_.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    e['clawtube'] = obj('clawtube_' + ch.label, bm, CLAWARM, parent=ch.root, ink=0.006, smooth=True)
    fd = (T - E).normalized(); up = Vector((0, 1, 0)) if abs(fd.y) < 0.9 else Vector((1, 0, 0)); sd_ = fd.cross(up).normalized(); nd = fd.cross(sd_).normalized()
    pw = e['clawpaw']; pw.location = tuple(T + fd * 0.03); pw.rotation_mode = 'QUATERNION'; pw.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(fd)
    for k_, c_ in enumerate(e['clawobjs']):
        off = (k_ - 1.5) * 0.035; cd = (fd + nd * 0.35 + sd_ * off * 1.5).normalized()
        base = T + fd * 0.08 + sd_ * off
        c_.location = tuple(base + cd * 0.12); c_.rotation_mode = 'QUATERNION'; c_.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(cd)
def char_extras(ch, o):
    e = EXTRAS.setdefault(ch.label, {})
    if o.get('claw') or 'clawobjs' in e: _claw_arm(ch, bool(o.get('claw')))
    for key, fn in (('stitch', _stitches), ('wide', _wide)):
        on = bool(o.get(key))
        if on and key not in e: e[key] = fn(ch)
        if key in e:
            for o_ in [e[key]] + list(e[key].children_recursive): o_.hide_render = not on or ch.root.hide_render

RIGQ = []; RIGS = {}
HOLE_M = mat_toon('#2a0306', 0.9, 0.0); RIM_M = mat_toon('#a3101c', 0.35, 0.3, emit='#6a0810', emit_s=0.3)
def wound_bite(D, name):
    g = grp(name + '_bite', loc=(0, -0.03, 0.0), parent=D['shp']['R']); D['bitew'] = g
    _o(name + '_biter', _ell(1.0, (0.1, 0.03, 0.1)), RIM_M, parent=g, smooth=True, ink=0)
    for k in range(9):
        a = math.radians(-70 + k * 17.5); x, z = 0.075 * math.sin(a), 0.075 * math.cos(a) - 0.02
        _o(f'{name}_biteh{k}', _ell(1.0, (0.012, 0.02, 0.012)), HOLE_M, loc=(x, 0.02, z), parent=g, smooth=True, ink=0)
        _o(f'{name}_biteb{k}', _ell(1.0, (0.012, 0.02, 0.012)), HOLE_M, loc=(x * 0.9, 0.02, -z * 0.8 - 0.04), parent=g, smooth=True, ink=0)
    for k in range(3): _o(f'{name}_bited{k}', _ell(1.0, (0.012, 0.07, 0.01)), RIM_M, loc=(-0.04 + k * 0.04, -0.07, 0.08), parent=g, smooth=True, ink=0)
    _hide_g(g)
def wound_claw(D, name):
    g = grp(name + '_claw', parent=D['chest']); D['claww'] = g
    for i in range(3):
        for j in range(9):
            u = -1 + 2 * j / 8; x = -0.17 + 0.17 * (u + 1) + (i - 1) * 0.05; y = 0.2 - 0.17 * (u + 1) + (i - 1) * 0.05 - 0.02
            zz = 0.18 * math.sqrt(max(0.0, 1 - (x / 0.27) ** 2 - (y / 0.34) ** 2)) + 0.004
            n = Vector((x / 0.27 ** 2, y / 0.34 ** 2, zz / 0.18 ** 2)).normalized()
            w_ = 0.022 * (1 - 0.6 * u * u)
            o_ = _o(f'{name}_cl{i}{j}', _ell(1.0, (0.034, w_, 0.006)), RIM_M, loc=(x, y, zz), parent=g, smooth=True, ink=0)
            o_.rotation_mode = 'QUATERNION'; o_.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(n) @ Quaternion((0, 0, 1), -0.72)
            o2 = _o(f'{name}_clh{i}{j}', _ell(1.0, (0.03, w_ * 0.35, 0.006)), HOLE_M, loc=tuple(Vector((x, y, zz)) + n * 0.002), parent=g, smooth=True, ink=0)
            o2.rotation_mode = 'QUATERNION'; o2.rotation_quaternion = o_.rotation_quaternion
    _hide_g(g)
def _rig(k):
    if k not in RIGS:
        if k == 'jason': D = make_jason('jasR'); blood_jason(D, 'jasR'); wound_bite(D, 'jasR'); wound_claw(D, 'jasR')
        else: D = make_skin('skinR')
        RIGS[k] = D
    return RIGS[k]
def _w(o): bpy.context.view_layer.update(); return ROOT.matrix_world.inverted() @ o.matrix_world.translation
def _to_local(p, a):   # ROOT-space point -> rig local (undo position + yaw)
    ya = math.radians((a.get('opts') or {}).get('yaw', 0)); dx, dy, dz = p[0] - a['x'], p[1] - a['y'], p[2] - a['z']
    return (dx * math.cos(-ya) + dz * math.sin(-ya), dy, -dx * math.sin(-ya) + dz * math.cos(-ya))
def _snap(D, pt, target):
    w = _w(pt); D['G'].location = D['G'].location + (Vector(target) - w)
def _rot(D, o):
    G = D['G']; G.rotation_mode = 'XYZ'
    G.rotation_euler = (math.radians(o.get('pitch', 0)), math.radians(o.get('yaw', 0)), math.radians(o.get('roll', 0)))
def _hide_g(g):
    g.hide_render = True
    for c_ in g.children_recursive: c_.hide_render = True
def _show_g(g):
    g.hide_render = False
    for c_ in g.children_recursive: c_.hide_render = False
def _back_pt(J, d=0.3, h=-0.1):
    bpy.context.view_layer.update(); M = ROOT.matrix_world.inverted() @ J['chest'].matrix_world; return M @ Vector((0, h, -d))
def _pose_j(a, t, hands=None):
    o = a.get('opts') or {}; D = _rig('jason'); arms = o.get('arms', 'hang')
    if hands and arms not in ('chop', 'raise'): arms = 'hands'
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms=arms, walk=o.get('walk', 0), run=o.get('run', 0),
               hunch=o.get('hunch', 0.12), head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), mask=o.get('mask', 1), swing=o.get('swing', 0),
               hands=hands or o.get('hands'), lean=o.get('lean', 0), crouch=o.get('crouch', 0), mach_roll=o.get('mach_roll', 1.57), kick=o.get('kick', 0), kneel=o.get('kneel', 0),
               arms_prev=o.get('arms_prev'), arms_u=o.get('arms_u', 1.0), hands_prev=o.get('hands_prev'))
    _rot(D, o)
    if o.get('tremble'): D['hand']['R'].location = D['hand']['R'].location + Vector((0.006 * math.sin(t * 47), 0.005 * math.sin(t * 39), 0))
    set_blood(D, o.get('blood', 0.0))
    (_show_g if o.get('bite') else _hide_g)(D['bitew']); (_show_g if o.get('claw') else _hide_g)(D['claww'])
    D['blood'].hide_render = not o.get('mach_drip')
    return D
def _pose_k(a, t, hands=None):
    o = a.get('opts') or {}; D = _rig('skin')
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands', walk=o.get('walk', 0), run=o.get('run', 0),
               hunch=o.get('hunch', 0.5), head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), hands=hands or o.get('hands'),
               lean=o.get('lean', 0), crouch=o.get('crouch', 0.3), kick=o.get('kick', 0), kneel=o.get('kneel', 0),
               arms_prev=('hands' if o.get('arms_prev') else None), arms_u=o.get('arms_u', 1.0), hands_prev=o.get('hands_prev'))
    _rot(D, o)
    if o.get('head_roll'): D['head'].rotation_euler.z += math.radians(o['head_roll'])
    set_skin_face(D, 'skull' if o.get('face') == 'skull' else 'smile'); set_skin_cuts(D, o.get('cuts', 0))
    _hide_g(D['mach']); D['blood'].hide_render = True
    return D
def place_rigs(f, t):
    ja = next((a for a in RIGQ if a['who'] == 'jason'), None); ka = next((a for a in RIGQ if a['who'] == 'skin'), None)
    for k, a in (('jason', ja), ('skin', ka)):
        if a is None and k in RIGS: pose_jason(RIGS[k], (0, -40, 0), 0, t, show=False)
    jo = (ja.get('opts') or {}) if ja else {}; ko = (ka.get('opts') or {}) if ka else {}
    J = K_ = None
    if ka and not ko.get('heldby') and not ko.get('dragged') and not ko.get('onback') and not ko.get('snaphead'): K_ = _pose_k(ka, t)
    if ja:
        hands = None
        if K_ is not None and jo.get('throat'):
            hands = (_to_local(_w(K_['head']) + Vector((0, -0.25, 0)), ja), (0.45, 1.2, 0.2))
        J = _pose_j(ja, t, hands=hands)
    if ka and K_ is None:
        K_ = _pose_k(ka, t)
        if ko.get('snaphead'): _snap(K_, K_['head'], Vector(ko['snaphead']))
        if J is not None and ko.get('onback'):        # riding his back: pelvis behind his shoulder blades, head down at his right shoulder
            bpy.context.view_layer.update(); Mc = ROOT.matrix_world.inverted() @ J['chest'].matrix_world
            bk = (Mc.to_3x3() @ Vector((0, 0, -1))).normalized(); up = (Mc.to_3x3() @ Vector((0, 1, 0))).normalized()
            _snap(K_, K_['head'], _w(J['shp']['R']) + up * 0.13 + bk * 0.07)   # its jaws right on top of his right shoulder
        if J is not None and ko.get('heldby'):        # held up by the throat in his fist
            _snap(K_, K_['head'], _w(J['hand'][ko['heldby']]) + Vector((0, 0.22, 0)))
        if J is not None and ko.get('dragged'):       # dragged by an ankle
            _snap(K_, K_['foot']['R'], _w(J['hand']['R']) + Vector((0, -0.05, 0)))
