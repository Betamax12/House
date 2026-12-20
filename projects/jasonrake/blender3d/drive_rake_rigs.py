# ---------------- Jason vs the Rake: the two rigs (Jason, the Rake), their wounds, the mask crack/split, the pelt in its claws ----------------
EXTRAS = {}
def char_extras(ch, o): pass
RIGQ = []; RIGS = {}
HOLE_M = mat_toon('#2a0306', 0.9, 0.0); RIM_M = mat_toon('#a3101c', 0.35, 0.3, emit='#6a0810', emit_s=0.3)
def wound_back(D, name):
    """Four parallel claw gashes raked diagonally down his back."""
    g = grp(name + '_backw', parent=D['chest']); D['backw'] = g
    for i in range(4):
        for j in range(10):
            u = -1 + 2 * j / 9; x = -0.12 + 0.12 * (u + 1) * 0.9 + (i - 1.5) * 0.055; y = 0.22 - 0.2 * (u + 1)
            zz = -(0.18 * math.sqrt(max(0.0, 1 - (x / 0.27) ** 2 - (y / 0.34) ** 2)) + 0.004)
            n = Vector((x / 0.27 ** 2, y / 0.34 ** 2, zz / 0.18 ** 2)).normalized()
            w_ = 0.02 * (1 - 0.6 * u * u)
            q = Vector((0, 0, 1)).rotation_difference(n) @ Quaternion((0, 0, 1), 0.95)
            o_ = _o(f'{name}_bw{i}{j}', _ell(1.0, (0.03, w_, 0.006)), RIM_M, loc=(x, y, zz), parent=g, smooth=True, ink=0); o_.rotation_mode = 'QUATERNION'; o_.rotation_quaternion = q
            o2 = _o(f'{name}_bwh{i}{j}', _ell(1.0, (0.027, w_ * 0.35, 0.006)), HOLE_M, loc=tuple(Vector((x, y, zz)) + n * 0.002), parent=g, smooth=True, ink=0)
            o2.rotation_mode = 'QUATERNION'; o2.rotation_quaternion = q
    _hide_g(g)
MASK_IMG = {}
def _mask_tex(D, which):
    """Swap the hockey-mask decal: 'mask' (whole), 'crack', 'split'."""
    if D.get('_maskt') == which: return
    fn = {'mask': 'jason_mask.png', 'crack': 'jason_mask_crack.png', 'split': 'jason_mask_split.png'}[which]
    if fn not in MASK_IMG: MASK_IMG[fn] = bpy.data.images.load(os.path.join(C3_TEX, fn), check_existing=True)
    m = D['maskd'].active_material
    if not D.get('_maskm'):
        m = m.copy(); D['maskd'].active_material = m; D['_maskm'] = m
    for n_ in D['_maskm'].node_tree.nodes:
        if n_.type == 'TEX_IMAGE': n_.image = MASK_IMG[fn]
    D['_maskt'] = which
def _rig(k):
    if k not in RIGS:
        if k == 'jason': D = make_jason('jasR'); blood_jason(D, 'jasR'); wound_back(D, 'jasR')
        else: D = make_rake('rakeR')
        RIGS[k] = D
    return RIGS[k]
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
def _pose_j(a, t):
    o = a.get('opts') or {}; D = _rig('jason'); arms = o.get('arms', 'hang')
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms=arms, walk=o.get('walk', 0), run=o.get('run', 0),
               hunch=o.get('hunch', 0.12), head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), mask=o.get('mask', 1), swing=o.get('swing', 0),
               hands=o.get('hands'), lean=o.get('lean', 0), crouch=o.get('crouch', 0), mach_roll=o.get('mach_roll', 1.57), kick=o.get('kick', 0), kneel=o.get('kneel', 0),
               breathe=o.get('breathe', 1.0), arms_prev=o.get('arms_prev'), arms_u=o.get('arms_u', 1.0), hands_prev=o.get('hands_prev'))
    _rot(D, o)
    set_blood(D, o.get('blood', 0.0))
    (_show_g if o.get('back') else _hide_g)(D['backw'])
    if o.get('nomach'): _hide_g(D['mach'])
    else:
        _show_g(D['mach']); D['blood'].hide_render = not o.get('mach_drip')
    _mask_tex(D, o.get('maskt', 'mask'))
    return D
def _pose_r(a, t):
    o = a.get('opts') or {}; D = _rig('rake')
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands', walk=o.get('walk', 0), run=o.get('run', 0),
               hunch=o.get('hunch', 0.5), head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), hands=o.get('hands'),
               lean=o.get('lean', 0), crouch=o.get('crouch', 0.3), kick=o.get('kick', 0), kneel=o.get('kneel', 0), breathe=0.6,
               arms_prev=('hands' if o.get('arms_prev') else None), arms_u=o.get('arms_u', 1.0), hands_prev=o.get('hands_prev'))
    _rot(D, o)
    set_rake_mouth(D, o.get('mouth', 0)); set_rake_cuts(D, o.get('cuts', 0)); set_rake_fingers(D, o.get('broken', 0.0), o.get('curl', 0.4))
    if o.get('twitch'):
        for fg in D['fingers']['R']: fg.rotation_euler.x += 0.25 * math.sin(t * 9 + fg.location.x * 40)
    _hide_g(D['mach']); D['blood'].hide_render = True
    return D
def place_rigs(f, t):
    ja = next((a for a in RIGQ if a['who'] == 'jason'), None); ka = next((a for a in RIGQ if a['who'] == 'rake'), None)
    for k, a in (('jason', ja), ('rake', ka)):
        if a is None and k in RIGS: pose_jason(RIGS[k], (0, -40, 0), 0, t, show=False)
    if ja: _pose_j(ja, t)
    if ka:
        K_ = _pose_r(ka, t)
        if (ka.get('opts') or {}).get('pelt') and 'shack' in SETS:   # the pelt hangs from its right claws
            hw = _w(K_['hand']['R']); SPELT.location = (hw.x - SET_X['shack'], hw.y - 0.15, hw.z)
