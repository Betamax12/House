# ---------------- Jason vs Ticci Toby: the rigs (Jason, Toby, the pinned Rake), their wounds, the hatchets, the cut-off parts ----------------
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
def _crack_x(y): return 0.006 * math.sin(y * 95) + 0.004 * math.sin(y * 230 + 1.0) + 0.003
def _cut_copy(ob, keep_pos, name, parent, loc=None, mat=None):
    """Copy a mask object and keep only one side of a jagged vertical crack (keep_pos: keep x > crack)."""
    me = ob.data.copy(); bm_ = bmesh.new(); bm_.from_mesh(me)
    kill = [v_ for v_ in bm_.verts if (v_.co.x < _crack_x(v_.co.y)) == keep_pos]
    bmesh.ops.delete(bm_, geom=kill, context='VERTS'); bm_.to_mesh(me); bm_.free()
    o_ = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o_)
    o_.parent = parent; o_.rotation_mode = ob.rotation_mode; o_.location = loc if loc is not None else ob.location; o_.rotation_euler = ob.rotation_euler; o_.scale = ob.scale
    if mat is not None: o_.data.materials[0] = mat
    for md in ob.modifiers:   # keep the ink outline
        if md.type == 'SOLIDIFY':
            m2 = o_.modifiers.new('ink', 'SOLIDIFY'); m2.thickness = md.thickness; m2.offset = md.offset; m2.use_flip_normals = md.use_flip_normals
            m2.use_rim = md.use_rim; m2.material_offset = md.material_offset
    return o_
def mask_half(D, name):
    """The mask breaks: the right half (x < crack) drops away; the left half stays on. Gore under it: one eye gone (bloody socket),
    the other eye ruined, seen through the remaining eye hole. Also a loose half-mask prop for the floor."""
    mb = next(c_ for c_ in D['mask'].children if c_.name.startswith(name + '_maskb')); md = D['maskd']
    cm = md.active_material.copy()
    for n_ in cm.node_tree.nodes:
        if n_.type == 'TEX_IMAGE': n_.image = bpy.data.images.load(os.path.join(C3_TEX, 'jason_mask_crack.png'), check_existing=True)
    D['mhalf'] = grp(name + '_mhalf', parent=D['head'])
    _cut_copy(mb, True, name + '_mhb', D['mhalf']); _cut_copy(md, True, name + '_mhd', D['mhalf'], mat=cm)
    BL = mat_toon('#7a0610', 0.5, 0.3, emit='#5a0006', emit_s=0.3); BLD = mat_toon('#2a0204', 0.9, 0.0); BLW = mat_toon('#b3121e', 0.35, 0.35, emit='#a00c16', emit_s=0.45)
    EYEW = mat_toon('#e9c9c3', 0.6, 0.1, emit='#e9c9c3', emit_s=0.2)
    D['gore'] = grp(name + '_gore', parent=D['head'])
    _o(name + '_sock', _ell(1.0, (0.03, 0.024, 0.012)), BLD, loc=(-0.047, 0.02, 0.131), parent=D['gore'], smooth=True, ink=0.002)
    _o(name + '_sockr', _ell(1.0, (0.036, 0.03, 0.01)), BLW, loc=(-0.047, 0.02, 0.127), parent=D['gore'], smooth=True, ink=0)
    for k, (dx, ln) in enumerate(((-0.06, 0.07), (-0.045, 0.1), (-0.032, 0.06))):
        _o(f'{name}_drip{k}', _ell(1.0, (0.006, ln / 2, 0.006)), BLW, loc=(dx, 0.0 - ln / 2, 0.137 - 0.01 * k), parent=D['gore'], smooth=True, ink=0)
    # the other eye, through the remaining eye hole: swollen, blood-red, with blood running out of the hole
    _o(name + '_reye', _ell(1.0, (0.019, 0.016, 0.01)), EYEW, loc=(0.047, 0.007, 0.178), parent=D['gore'], smooth=True, ink=0.002)
    _o(name + '_rblot', _ell(1.0, (0.012, 0.011, 0.006)), BLW, loc=(0.05, 0.004, 0.186), parent=D['gore'], smooth=True, ink=0)
    _o(name + '_rcut', _ell(1.0, (0.017, 0.0025, 0.004)), BLD, loc=(0.046, 0.009, 0.188), rot=(0, 0, 0.6), parent=D['gore'], smooth=True, ink=0)
    _o(name + '_rdrip', _ell(1.0, (0.006, 0.045, 0.006)), BLW, loc=(0.05, -0.04, 0.178), rot=(-0.25, 0, 0), parent=D['gore'], smooth=True, ink=0)
    # blood running out of both eye holes while the mask is still whole (the stabs)
    D['eyebl'] = grp(name + '_eyebl', parent=D['mask'])
    for sx in (-1, 1):
        _o(f'{name}_ehb{sx}', _ell(1.0, (0.02, 0.016, 0.006)), BLW, loc=(sx * 0.047, 0.006, 0.183), parent=D['eyebl'], smooth=True, ink=0)
        _o(f'{name}_ehd{sx}', _ell(1.0, (0.006, 0.05, 0.006)), BLW, loc=(sx * 0.05, -0.045, 0.176), rot=(-0.3, 0, 0), parent=D['eyebl'], smooth=True, ink=0)
    # the half that falls off: a world prop (ROOT child), pivot at the mask centre
    P_ = grp(name + '_mfall', parent=ROOT); D['mfall'] = P_; P_.scale = (1.22, 1.22, 1.22)
    for o_ in (mb, md):
        c_ = _cut_copy(o_, False, name + '_mf' + o_.name[-1], P_, loc=(0, 0, 0), mat=cm if o_ is md else None)
    for g_ in (D['mhalf'], D['gore'], D['eyebl'], P_): _hide_g(g_)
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
            D['hg2'] = grp('jasR_hg2', parent=D['hand']['L'])          # the second hatchet (taken from Toby's severed fist)
            D['hj2'], D['hj2b'] = _hatchet('jasR_hj2', D['hg2'], WOODM, STEELM, GRIPM, BLOODM_); _hide_g(D['hg2'])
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
    if o.get('hat'):     # the hatchet he caught, in the machete's grip group; handle direction from pose_jason, edge leading
        _show_g(D['mach'])
        for c_ in D['mach'].children:
            if c_ is not D['hj']: c_.hide_render = True
        D['hjb'].hide_render = not o.get('hat_bloody', True)
        hR = D['hand']['R']; D['mach'].rotation_mode = 'QUATERNION'
        bd = (hR.rotation_quaternion @ D['mach'].rotation_quaternion) @ Vector((0, 0, 1))
        _aim(D, D['mach'], hR, o.get('mdirR') or tuple(bd))
    else: _hide_g(D['mach'])
    if o.get('hat2'):
        _show_g(D['hg2']); hL = D['hand']['L']; fa = (hL.location - D['knobs']['elL'].location).normalized()
        _aim(D, D['hg2'], hL, o.get('mdirL2') or tuple(fa * 0.55 + Vector((0, 0, 1))))
    else: _hide_g(D['hg2'])
    mt = o.get('maskt', 'mask'); half = mt in ('half', 'split')
    _mask_tex(D, 'crack' if half else mt)
    for c_ in D['mask'].children:
        if c_ is not D['eyebl']: c_.hide_render = half or c_.hide_render
    (_show_g if half else _hide_g)(D['mhalf']); (_show_g if half else _hide_g)(D['gore'])
    (_show_g if (o.get('eyes') and not half) else _hide_g)(D['eyebl'])
    return D
def _aim(D, grpo, hand, d_local, roll=None):
    """Point a held hatchet: handle (local +z) along d_local, blade edge (local +y) leading: forward when the
    handle stands up, down when it points forward, forward when it hangs (rig G space)."""
    from mathutils import Matrix as _M
    bd = Vector(d_local).normalized()
    hint = Vector((0, 0, 1)) if bd.y < -0.35 else Vector((bd.x * 0.0, -bd.z, bd.y))
    if hint.length < 1e-4: hint = Vector((0, 0, 1))
    e = hint - bd * hint.dot(bd)
    if e.length < 1e-4: e = Vector((0, -1, 0)) - bd * bd.y
    e.normalize(); xa = e.cross(bd).normalized()
    q = _M((xa, e, bd)).transposed().to_quaternion()
    grpo.rotation_mode = 'QUATERNION'; grpo.rotation_quaternion = hand.rotation_quaternion.inverted() @ q
def _pose_t(a, t):
    o = a.get('opts') or {}; D = _rig('toby')
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands', walk=o.get('walk', 0), run=o.get('run', 0),
               hunch=o.get('hunch', 0.2), head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), hands=o.get('hands'),
               lean=o.get('lean', 0), crouch=o.get('crouch', 0.15), kick=o.get('kick', 0), kneel=o.get('kneel', 0), breathe=0.7,
               arms_prev=o.get('arms_prev'), arms_u=o.get('arms_u', 1.0), hands_prev=o.get('hands_prev'))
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
        if k == 'armL':
            for c_ in g.children:
                if c_.name.endswith('hg'): (_hide_g if v.get('nohat') else _show_g)(c_)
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
OCC = []
def hide_occluders():
    """Set pieces between the camera and a character's head/chest are hidden for this frame (never the floor, walls or door)."""
    for o_ in OCC: o_.hide_render = False
    OCC.clear()
    if 'shack' not in SETS: return
    setobjs = set(SETS['shack'].children_recursive)
    co0 = cam.matrix_world.translation
    for g_ in [c_ for c_ in SETS['shack'].children if c_.name.startswith(('fpine', 'spine', 'ftslam', 'fthide', 'ffern'))]:   # trees right in front of / around the lens
        wp = g_.matrix_world.translation
        import mathutils; fw = cam.matrix_world.to_quaternion() @ mathutils.Vector((0, 0, -1)); v_ = wp - co0
        al = v_.x * fw.x + v_.y * fw.y; pp = math.hypot(v_.x - fw.x * al, v_.y - fw.y * al) if True else 0
        subj = min([math.hypot(r_.matrix_world.translation.x - co0.x, r_.matrix_world.translation.y - co0.y) for r_ in [D_['chest'] for D_ in RIGS.values() if not D_['chest'].hide_render and D_['chest'].matrix_world.translation.z > -5]] or [8.0])
        inview = 0 < al < subj - 0.3 and pp < 0.55 + 0.3 * al
        story_tree = g_.name.startswith(('ftslam', 'fthide'))
        if story_tree: inview = False
        if (math.hypot(wp.x - co0.x, wp.y - co0.y) < (1.0 if story_tree else 4.0) or inview) and not g_.hide_render:
            for c_ in [g_] + list(g_.children_recursive):
                if not c_.hide_render: c_.hide_render = True; OCC.append(c_)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); co = cam.matrix_world.translation.copy()
    keep = ('sfloor', 'sseam', 'sfound', 'swf', 'swb', 'swe', 'sww', 'sdoor', 'sceil', 'sroof', 'sgable', 'srug', 'strail', 'sgrass', 'sground', 'sclear', 'spfur', 'spsn', 'spear', 'sptuft', 'smb', 'smg', 'sl', 'ssky', 'smoon', 'spath', 'sstain', 'sbed', 'smatt', 'spillow', 'sblank', 'sporch', 'swfr', 'swg', 'fpath', 'fleaf', 'fx_', 'ftslam', 'fthide')
    tg = []
    for k, D in RIGS.items():
        if D['G'].hide_render or D['G'].location.z < -20 or all(c_.hide_render for c_ in D['G'].children): continue
        for part in ('head', 'chest'): tg.append(D[part].matrix_world.translation.copy())
        for sd in 'LR': tg.append(D['hand'][sd].matrix_world.translation.copy())
    for p_ in tg:
        d_ = p_ - co; L_ = d_.length
        if L_ < 1e-3: continue
        d_.normalize(); org = co.copy(); left = L_ - 0.15
        for _ in range(8):
            hit, loc, nrm, idx, ob, mw = bpy.context.scene.ray_cast(dg, org, d_, distance=max(0.0, left))
            if not hit: break
            src = ob.original if hasattr(ob, 'original') else ob
            if src in setobjs and (not src.name.startswith(keep) or src.name.startswith(('fx_fl', 'fx_xf'))) and not src.hide_render:
                top = src
                while top.parent is not None and top.parent.name != 'set_shack': top = top.parent
                if top.name.startswith(('fpine', 'spine', 'frock', 'flog', 'ffern')): src = top
                src.hide_render = True; OCC.append(src)
                for c_ in src.children_recursive:
                    if not c_.hide_render: c_.hide_render = True; OCC.append(c_)
            step = (loc - org).length + 1e-3; org = loc + d_ * 1e-3; left -= step
            if left <= 0: break
