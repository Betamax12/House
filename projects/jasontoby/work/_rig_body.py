def wounds_toby(D, name):
    """Hatchet wounds: right shoulder, right knee, three deep chops across the upper back (hidden until they happen)."""
    def gash(par, loc, rot, L, W, nm):
        g = grp(nm, loc, rot, parent=par)
        _o(nm + 'r', _ell(1.0, (L, W, 0.012)), RIM_M, parent=g, smooth=True, ink=0)
        _o(nm + 'h', _ell(1.0, (L * 0.9, W * 0.4, 0.012)), HOLE_M, loc=(0, 0, 0.004), parent=g, smooth=True, ink=0)
        for k in range(3): _o(nm + f'd{k}', _ell(1.0, (0.008, 0.035 + 0.02 * k, 0.006)), RIM_M, loc=((k - 1) * L * 0.5, -0.04 - 0.012 * k, 0.004), parent=g, smooth=True, ink=0)
        _hide_g(g); return g
    D['wsh'] = gash(D['chest'], (0.2, 0.27, 0.1), (-0.5, 0.5, 0.3), 0.07, 0.022, name + '_wsh')
    D['wlg'] = gash(D['knobs']['knR'], (0.0, 0.08, 0.085), (0, 0, 0.4), 0.06, 0.02, name + '_wlg')
    D['wbk'] = []
    for i, (x, y, rz) in enumerate(((0.06, 0.16, 0.5), (-0.05, 0.06, -0.35), (0.03, -0.04, 0.2))):
        zz = -(0.18 * math.sqrt(max(0.0, 1 - (x / 0.27) ** 2 - (y / 0.34) ** 2)) + 0.006)
        D['wbk'].append(gash(D['chest'], (x, y, zz), (0, math.pi, rz), 0.085, 0.026, f'{name}_wbk{i}'))
WOODM = mat_toon('#8a5a32', 0.85, 0.05); STEELM = mat_toon('#9aa2aa', 0.3, 0.6, emit='#9aa2aa', emit_s=0.2); GRIPM = mat_toon('#2a1c12', 0.9, 0.02)
BLOODM_ = mat_toon('#8a1018', 0.5, 0.15, emit='#7a0a10', emit_s=0.2)
def _rig(k):
    if k not in RIGS:
        if k == 'jason':
            D = make_jason('jasR'); blood_jason(D, 'jasR'); wound_back(D, 'jasR'); mask_half(D, 'jasR'); wounds_toby(D, 'jasR')
            D['hj'], D['hjb'] = _hatchet('jasR_hj', D['mach'], WOODM, STEELM, GRIPM, BLOODM_)
        elif k == 'toby': D = make_toby('tobyR')
        else: D = make_rake('rakeR')
        RIGS[k] = D
    return RIGS[k]
def _pose_j(a, t):
    o = a.get('opts') or {}; D = _rig('jason'); arms = o.get('arms', 'hang')
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms=arms, walk=o.get('walk', 0), run=o.get('run', 0),
               hunch=o.get('hunch', 0.12), head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), mask=o.get('mask', 1), swing=o.get('swing', 0),
               hands=o.get('hands'), lean=o.get('lean', 0), crouch=o.get('crouch', 0), mach_roll=o.get('mach_roll', 1.57), kick=o.get('kick', 0), kneel=o.get('kneel', 0),
               breathe=o.get('breathe', 1.0), arms_prev=o.get('arms_prev'), arms_u=o.get('arms_u', 1.0), hands_prev=o.get('hands_prev'))
    _rot(D, o)
    set_blood(D, o.get('blood', 0.0))
    (_show_g if o.get('back') else _hide_g)(D['backw'])
    (_show_g if o.get('wsh') else _hide_g)(D['wsh']); (_show_g if o.get('wlg') else _hide_g)(D['wlg'])
    for i_, g_ in enumerate(D['wbk']): (_show_g if o.get('wbk', 0) > i_ else _hide_g)(g_)
    if o.get('hat'):     # the hatchet he caught, in the machete's grip group (same aiming)
        _show_g(D['mach'])
        for c_ in D['mach'].children:
            if c_ is not D['hj']: c_.hide_render = True
        D['hjb'].hide_render = not o.get('hat_bloody', True)
    else: _hide_g(D['mach'])
    mt = o.get('maskt', 'mask'); half = mt in ('half', 'split')
    _mask_tex(D, 'crack' if half else mt)
    for c_ in D['mask'].children:
        if c_ is not D['eyebl']: c_.hide_render = half or c_.hide_render
    (_show_g if half else _hide_g)(D['mhalf']); (_show_g if half else _hide_g)(D['gore'])
    (_show_g if (o.get('eyes') and not half) else _hide_g)(D['eyebl'])
    return D
def _aim(D, grpo, hand, d_local, roll=1.57):
    """Point a held hatchet (its local +z) along d_local (rig G space)."""
    from mathutils import Quaternion as _Q
    bd = Vector(d_local).normalized(); grpo.rotation_mode = 'QUATERNION'
    grpo.rotation_quaternion = hand.rotation_quaternion.inverted() @ (_Q(bd, roll) @ Vector((0, 0, 1)).rotation_difference(bd))
def _pose_t(a, t):
    o = a.get('opts') or {}; D = _rig('toby')
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands', walk=o.get('walk', 0), run=o.get('run', 0),
               hunch=o.get('hunch', 0.2), head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), hands=o.get('hands'),
               lean=o.get('lean', 0), crouch=o.get('crouch', 0.15), kick=o.get('kick', 0), kneel=o.get('kneel', 0), breathe=0.7)
    _rot(D, o)
    D['head'].rotation_euler.z += math.radians(o.get('head_roll', 0.0))
    for sd, grpo, key in (('R', D['mach'], 'mdirR'), ('L', D['hatLg'], 'mdirL')):
        h = D['hand'][sd]; fa = (h.location - D['knobs']['el' + sd].location).normalized()
        dv = o.get(key) or tuple(fa * 0.55 + Vector((0, 0, 1)))
        _aim(D, grpo, h, dv)
    sm = o.get('smile', 0)
    for e_ in D['eyes']: e_.scale = (1.15, 1.0, 0.35) if sm else (1.0, 1.0, 1.0)
    set_toby_brows(D, -0.6 if sm else 1.0)
    set_toby_hatchets(D, o.get('hatL', 1), o.get('hatR', 1))
    set_toby_cut(D, o.get('cutL', 0), o.get('cutR', 0), o.get('cutN', 0)); toby_after_pose(D)
    return D
def _pose_r(a, t):
    o = a.get('opts') or {}; D = _rig('rake')
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands', hunch=o.get('hunch', 0.5), head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0),
               hands=o.get('hands'), crouch=o.get('crouch', 0.3), breathe=0.6)
    _rot(D, o)
    set_rake_mouth(D, o.get('mouth', 0)); set_rake_cuts(D, o.get('cuts', 0)); set_rake_fingers(D, o.get('broken', 0.0), o.get('curl', 0.4))
    if o.get('twitch'):
        for fg in D['fingers']['R']: fg.rotation_euler.x += 0.25 * math.sin(t * 9 + fg.location.x * 40)
    _hide_g(D['mach']); D['blood'].hide_render = True
    return D
# ---- the cut-off parts + the thrown hatchet (ROOT props, built once Toby's rig exists) ----
PROPS = {}
def _clone_tree(src, parent, name):
    """Copy an object tree (shared mesh data, same local transforms, ink outline kept)."""
    def cp(o_, par):
        n_ = bpy.data.objects.new(name + '_' + o_.name, o_.data); bpy.context.scene.collection.objects.link(n_)
        n_.parent = par; n_.rotation_mode = o_.rotation_mode; n_.location = o_.location.copy(); n_.rotation_euler = o_.rotation_euler.copy()
        n_.rotation_quaternion = o_.rotation_quaternion.copy(); n_.scale = o_.scale.copy()
        for md in o_.modifiers:
            if md.type == 'SOLIDIFY':
                m2 = n_.modifiers.new('ink', 'SOLIDIFY'); m2.thickness = md.thickness; m2.offset = md.offset; m2.use_flip_normals = md.use_flip_normals
                m2.use_rim = md.use_rim; m2.material_offset = md.material_offset
        for c_ in o_.children: cp(c_, n_)
        return n_
    return cp(src, parent)
def _props():
    if PROPS: return PROPS
    D = _rig('toby'); s_ = TOBY_SC[0]
    HO = mat_toon('#b5832e', 0.95, 0.03); SK = mat_toon('#f4f1ea', 0.9, 0.03, emit='#f4f1ea', emit_s=0.35)
    RED = mat_toon('#a0141c', 0.5, 0.2, emit='#b01018', emit_s=0.4); BONE = mat_toon('#efe6cf', 0.6, 0.1)
    for k in ('armL', 'armR'):   # shoulder pivot at the origin, the arm hangs along -y: sleeve, cuff, small white fist, bloody stump at the top
        g = grp('prop_' + k, parent=ROOT); g.scale = (s_, s_, s_)
        _o(g.name + 'ua', g_cyl(0.06, 0.052, 0.34, 12), HO, loc=(0, -0.17, 0), parent=g, smooth=True, ink=0.006)
        _o(g.name + 'el', g_sphere(0.055, 12, 8), HO, loc=(0, -0.35, 0), parent=g, smooth=True, ink=0.006)
        _o(g.name + 'fa', g_cyl(0.052, 0.045, 0.32, 12), HO, loc=(0, -0.51, 0.04), rot=(0.25, 0, 0), parent=g, smooth=True, ink=0.006)
        _o(g.name + 'cf', g_cyl(0.05, 0.05, 0.05, 12), mat_toon('#8a5f1c', 0.95, 0.03), loc=(0, -0.66, 0.08), rot=(0.25, 0, 0), parent=g, smooth=True, ink=0.005)
        _o(g.name + 'fs', _ell(1.0, (0.042, 0.05, 0.036)), SK, loc=(0, -0.72, 0.1), parent=g, smooth=True, ink=0.004)
        _o(g.name + 'st', g_cyl(0.062, 0.062, 0.014, 14), RED, loc=(0, 0.0, 0), parent=g, smooth=True, ink=0.003)
        _o(g.name + 'bn', g_sphere(0.018, 8, 6), BONE, loc=(0, 0.01, 0), parent=g, smooth=True, ink=0)
        if k == 'armL':
            hg = grp(g.name + 'hg', (0, -0.74, 0.1), (math.radians(-60), 0, 0), parent=g); _hatchet(g.name + 'hat', hg, WOODM, STEELM, GRIPM, BLOODM_)
        PROPS[k] = g
    g = grp('prop_head', parent=ROOT); g.scale = (s_ * 1.12, s_ * 1.12, s_ * 1.12)
    for c_ in D['head'].children: _clone_tree(c_, g, 'ph')
    _o('ph_neck', g_cyl(0.046, 0.046, 0.03, 14), RED, loc=(0, -0.13, -0.01), parent=g, smooth=True, ink=0.003)
    _o('ph_neckb', g_sphere(0.016, 8, 6), BONE, loc=(0, -0.145, -0.01), parent=g, smooth=True, ink=0)
    PROPS['thead'] = g
    g = grp('prop_flyhat', parent=ROOT); g.scale = (s_, s_, s_); _hatchet('prop_fh', g, WOODM, STEELM, GRIPM, BLOODM_); PROPS['flyhat'] = g
    for g in PROPS.values(): _hide_g(g)
    return PROPS
def place_props():
    P = _props()
    for k, g in P.items():
        v = FXS.get(k)
        if not v: _hide_g(g); continue
        _show_g(g)
        for c_ in g.children_recursive:
            if c_.name.endswith('_bld'): c_.hide_render = True
        g.location = tuple(v['pos'])
        if k == 'flyhat':
            from mathutils import Quaternion as _Q
            d_ = Vector(v['dir']).normalized(); ax = d_.cross(Vector((0, 1, 0)))
            if ax.length < 1e-3: ax = Vector((1, 0, 0))
            ax.normalize(); g.rotation_mode = 'QUATERNION'
            g.rotation_quaternion = _Q(ax, math.radians(v['spin'])) @ Vector((0, 0, 1)).rotation_difference(d_)
        else:
            g.rotation_mode = 'XYZ'; g.rotation_euler = tuple(math.radians(x) for x in v['rot'])
def place_rigs(f, t):
    q = {w: next((a for a in RIGQ if a['who'] == w), None) for w in ('jason', 'toby', 'rake')}
    for k, a in q.items():
        if a is None and k in RIGS: pose_jason(RIGS[k], (0, -40, 0), 0, t, show=False)
    if q['jason']: _pose_j(q['jason'], t)
    if q['toby']: _pose_t(q['toby'], t)
    if q['rake']: _pose_r(q['rake'], t)
    place_props()
    hide_occluders()
