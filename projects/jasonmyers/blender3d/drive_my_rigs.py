# ---------------- Jason vs Michael Myers: the rigs (Jason, Michael, kids, tricycle), wounds, hatchets ----------------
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
def _aim(D, grpo, hand, d_local, roll=None):
    """Point a held weapon: handle (local +z) along d_local, edge (local +y) leading (rig G space)."""
    from mathutils import Matrix as _M
    bd = Vector(d_local).normalized()
    hint = Vector((0, 0, 1)) if bd.y < -0.35 else Vector((bd.x * 0.0, -bd.z, bd.y))
    if hint.length < 1e-4: hint = Vector((0, 0, 1))
    e = hint - bd * hint.dot(bd)
    if e.length < 1e-4: e = Vector((0, -1, 0)) - bd * bd.y
    e.normalize(); xa = e.cross(bd).normalized()
    q = _M((xa, e, bd)).transposed().to_quaternion()
    grpo.rotation_mode = 'QUATERNION'; grpo.rotation_quaternion = hand.rotation_quaternion.inverted() @ q
def _rarrow(name, par, loc=(0, 0, 0), rot=(0, 0, 0), ln=0.7):
    """An arrow: tip at the group origin, shaft back along local -z, white fletching at the end."""
    g = grp(name, loc, rot, parent=par)
    _o(name + 's', g_cyl(0.008, 0.008, ln, 6), mat_toon('#9a7a4a', 0.9, 0.02), loc=(0, 0, -ln / 2), rot=(math.pi / 2, 0, 0), parent=g, ink=0.002)
    _o(name + 'h', g_cone(0.02, 0.06, 6), mat_toon('#8a9096', 0.35, 0.55), loc=(0, 0, 0.0), rot=(math.pi / 2, 0, 0), parent=g, ink=0.002)
    for k in range(3): _o(name + f'f{k}', g_box(0.002, 0.035, 0.11), mat_toon('#d8d0c0', 0.9, 0.02), loc=(0.013 * math.cos(k * 2.1), 0.013 * math.sin(k * 2.1), -ln + 0.07), rot=(0, 0, k * 2.1), parent=g, ink=0)
    _o(name + 'b', _ell(1.0, (0.022, 0.022, 0.03)), BLOODM_, loc=(0, 0, -0.08), parent=g, smooth=True, ink=0)
    return g
JARR = [(-0.08, 0.12, 0.08, (math.pi + 0.25, 0.2, 0)), (0.1, 0.03, 0.09, (math.pi - 0.1, -0.3, 0)), (-0.03, -0.12, 0.1, (math.pi + 0.05, 0.1, 0))]

def _hole(par, loc, nm):
    g = grp(nm, loc, parent=par)
    _o(nm + 'r', _ell(1.0, (0.026, 0.026, 0.008)), RIM_M, parent=g, smooth=True, ink=0)
    _o(nm + 'h', _ell(1.0, (0.015, 0.015, 0.008)), HOLE_M, loc=(0, 0, 0.004), parent=g, smooth=True, ink=0)
    _o(nm + 'd', _ell(1.0, (0.007, 0.04, 0.006)), RIM_M, loc=(0.004, -0.04, 0.003), parent=g, smooth=True, ink=0)
    return g

KIDS_ = {'kg': 'ghost', 'kp': 'pumpkin', 'kw': 'witch', 'ks': 'skeleton', 'kh': 'hero'}
FIREM = [mat_emit(c, 5.0) for c in ('#ff6a10', '#ffb020', '#ff3a08')]
def _rig(k):
    if k not in RIGS:
        if k == 'jason':
            D = make_jason('jasR'); blood_jason(D, 'jasR'); wound_back(D, 'jasR'); mask_half(D, 'jasR'); wounds_toby(D, 'jasR')
            D['hj'], D['hjb'] = _hatchet('jasR_hj', D['mach'], WOODM, STEELM, GRIPM, BLOODM_)
            D['hg2'] = grp('jasR_hg2', parent=D['hand']['L'])
            D['hj2'], D['hj2b'] = _hatchet('jasR_hj2', D['hg2'], WOODM, STEELM, GRIPM, BLOODM_); _hide_g(D['hg2'])
            D['holes'] = grp('jasR_holes', parent=D['chest'])          # the three arrow holes (Wrong Turn) + Chara's three knife wounds
            for i, (x, y, z, r) in enumerate(JARR):
                zz = 0.2 * math.sqrt(max(0.0, 1 - (x / 0.27) ** 2 - (y / 0.34) ** 2)) + 0.004
                _hole(D['holes'], (x, y, zz), f'jasR_ah{i}')
            for i, (x, y) in enumerate(((-0.17, 0.24), (0.04, -0.14), (-0.07, -0.2))):
                zz = 0.2 * math.sqrt(max(0.0, 1 - (x / 0.27) ** 2 - (y / 0.34) ** 2)) + 0.006
                _hole(D['holes'], (x, y, zz), f'jasR_kw{i}')
            x, y = 0.12, 0.08; zz = 0.2 * math.sqrt(max(0.0, 1 - (x / 0.27) ** 2 - (y / 0.34) ** 2)) + 0.008
            D['mkw'] = _hole(D['chest'], (x, y, zz), 'jasR_mkw'); _hide_g(D['mkw'])                 # Michael's knife wound (centre chest)
        elif k == 'mm':
            D = make_michael('mmR')
            D['shots'] = []                                            # six bullet holes in the coverall
            for i, (x, y) in enumerate(((-0.1, 0.18), (0.09, 0.14), (-0.02, 0.02), (0.13, -0.06), (-0.12, -0.12), (0.04, -0.2))):
                zz = 0.165 * math.sqrt(max(0.0, 1 - (x / 0.24) ** 2 - (y / 0.34) ** 2)) + 0.005
                g_ = _hole(D['chest'], (x, y, zz), f'mmR_sh{i}'); _hide_g(g_); D['shots'].append(g_)
            D['hstuck'] = grp('mmR_hst', loc=(-0.2, 0.3, 0.02), parent=D['chest']); D['hstuck'].rotation_euler = (math.radians(-35), 0, math.radians(25))
            hg_, hb_ = _hatchet('mmR_hsh', D['hstuck'], WOODM, STEELM, GRIPM, BLOODM_); hg_.location = (0, 0.0, -0.36); hb_.hide_render = False
            D['hwound'] = _hole(D['chest'], (-0.19, 0.29, 0.08), 'mmR_hw'); _hide_g(D['hwound']); _hide_g(D['hstuck'])
            D['fire'] = grp('mmR_fire', parent=D['chest']); D['flames'] = []
            for i in range(14):
                a_ = i * 2.4; r_ = 0.2 + 0.05 * (i % 3)
                g_ = grp(f'mmR_fl{i}', loc=(r_ * math.sin(a_), -0.25 + 0.06 * (i % 9), r_ * 0.75 * math.cos(a_)), parent=D['fire'])
                _o(f'mmR_flc{i}', g_cone(0.07 + 0.02 * (i % 2), 0.32, 8), FIREM[i % 3], loc=(0, 0.16, 0), parent=g_, ink=0.003, shadow=False)
                D['flames'].append(g_)
            D['soot'] = []
            for i in range(9):
                a_ = i * 1.9; o_ = _o(f'mmR_soot{i}', _ell(1.0, (0.06, 0.05, 0.01)), mat_toon('#121216', 0.9, 0.0), loc=(0.2 * math.sin(a_), -0.2 + 0.05 * i, 0.16 * math.cos(a_)), parent=D['chest'], smooth=True, ink=0)
                D['soot'].append(o_)
            _hide_g(D['fire'])
            for o_ in D['soot']: o_.hide_render = True
        elif k == 'trike':
            D = make_trike('trkR'); D['chest'] = D['G']; D['head'] = D['G']; D['hand'] = {'L': D['G'], 'R': D['G']}
        else:
            D = make_kid(k + 'R', KIDS_[k])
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
    _show_g(D['backw']); _show_g(D['wsh']); _show_g(D['wlg']); _show_g(D['holes'])
    for g_ in D['wbk']: _show_g(g_)
    (_show_g if o.get('mkw') else _hide_g)(D['mkw'])
    if o.get('hat'):
        _show_g(D['mach'])
        for c_ in D['mach'].children:
            if c_ is not D['hj']: c_.hide_render = True
        hR = D['hand']['R']; D['mach'].rotation_mode = 'QUATERNION'
        bd = (hR.rotation_quaternion @ D['mach'].rotation_quaternion) @ Vector((0, 0, 1))
        _aim(D, D['mach'], hR, o.get('mdirR') or tuple(bd))
        D['hjb'].hide_render = False
    else: _hide_g(D['mach'])
    if o.get('hat2'):
        _show_g(D['hg2']); hL = D['hand']['L']; fa = (hL.location - D['knobs']['elL'].location).normalized()
        _aim(D, D['hg2'], hL, o.get('mdirL2') or tuple(fa * 0.55 + Vector((0, 0, 1))))
        D['hj2b'].hide_render = False
    else: _hide_g(D['hg2'])
    _mask_tex(D, 'crack')
    for c_ in D['mask'].children:
        if c_ is not D['eyebl']: c_.hide_render = True
    _show_g(D['mhalf']); _show_g(D['gore']); _hide_g(D['eyebl'])
    return D
def _pose_m(a, t):
    o = a.get('opts') or {}; D = _rig('mm')
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands', walk=o.get('walk', 0), hunch=o.get('hunch', 0.06),
               head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), hands=o.get('hands'), lean=o.get('lean', 0), crouch=o.get('crouch', 0),
               kneel=o.get('kneel', 0), breathe=0.5, arms_prev=o.get('arms_prev'), arms_u=o.get('arms_u', 1.0), hands_prev=o.get('hands_prev'), mach_roll=1.57, sit=o.get('sit', 0))
    _rot(D, o)
    pass  # head_roll disabled: rolling the head pushes the hair cap through the mask
    michael_knife(D, o.get('knife', 1), o.get('kblood', 0))
    if o.get('knife', 1):
        h = D['hand']['R']; fa = (h.location - D['knobs']['elR'].location).normalized()
        _aim(D, D['mach'], h, o.get('mdirR') or tuple(fa * 0.55 + Vector((0, 0, 1))))
    for i_, g_ in enumerate(D['shots']): (_show_g if o.get('shots', 0) > i_ else _hide_g)(g_)
    (_show_g if o.get('hstuck') else _hide_g)(D['hstuck']); (_show_g if o.get('hwound') else _hide_g)(D['hwound'])
    fi = o.get('fire', 0.0)
    if fi > 0.01:
        _show_g(D['fire'])
        for i_, g_ in enumerate(D['flames']):
            k_ = fi * (0.75 + 0.35 * math.sin(t * 17 + i_ * 1.7) + 0.15 * math.sin(t * 31 + i_)); g_.scale = (fi, max(0.01, k_), fi)
    else: _hide_g(D['fire'])
    for o_ in D['soot']: o_.hide_render = not o.get('soot', 0)
    return D
def _pose_k(a, t):
    o = a.get('opts') or {}; D = _rig(a['who'])
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands', walk=o.get('walk', 0), hunch=o.get('hunch', 0.05),
               head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), hands=o.get('hands'), lean=o.get('lean', 0), sit=o.get('sit', 0),
               breathe=0.8, arms_prev=o.get('arms_prev'), arms_u=o.get('arms_u', 1.0), hands_prev=o.get('hands_prev'), mach_roll=1.57)
    _rot(D, o); D['face_mode'] = o.get('face', 'calm'); set_kid_face(D, D['face_mode']); kid_after_pose(D)
    if a['who'] == 'kh':
        for o_ in [D['pail']] + list(D['pail'].children_recursive): o_.hide_render = True
        T = _rig('trike'); tr = o.get('trike')
        for c_ in [T['G']] + list(T['G'].children_recursive): c_.hide_render = tr is None
        if tr:
            T['G'].location = tuple(tr['pos']); T['G'].rotation_mode = 'XYZ'; T['G'].rotation_euler = (0, math.radians(tr['yaw']), 0); trike_roll(T, tr.get('dist', 0))
    return D
RIG_WHO = ('jason', 'mm', 'kg', 'kp', 'kw', 'ks', 'kh')
def place_rigs(f, t):
    q = {w: next((a for a in RIGQ if a['who'] == w), None) for w in RIG_WHO}
    for k, a in q.items():
        if a is None and k in RIGS: pose_jason(RIGS[k], (0, -40, 0), 0, t, show=False)
    if q['kh'] is None and 'trike' in RIGS:
        for c_ in [RIGS['trike']['G']] + list(RIGS['trike']['G'].children_recursive): c_.hide_render = True
    if q['jason']: _pose_j(q['jason'], t)
    if q['mm']: _pose_m(q['mm'], t)
    for k in ('kg', 'kp', 'kw', 'ks', 'kh'):
        if q[k]: _pose_k(q[k], t)
    hide_occluders()
OCC = []
OCC_KEEP = ('hroad', 'hwalk', 'hcurb', 'hlawn', 'hdash', 'hdrive', 'hhouse', 'hroof', 'hsid', 'hporch', 'hwin', 'hdoor', 'hsky', 'hmoon', 'hman', 'hleaf', 'hjt',
            'cground', 'cpath', 'cshore', 'cwater', 'csky', 'cmoon', 'ubed', 'usurf', 'uwall', 'usky', 'uray', 'fx_', 'hfront')
def hide_occluders():
    """Set pieces between the camera and a character's head/chest are hidden for this frame (never the ground, road, house fronts or water)."""
    for o_ in OCC: o_.hide_render = False
    OCC.clear()
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); co = cam.matrix_world.translation.copy()
    import mathutils
    setobjs = set()
    for g_ in set(SETS.values()):
        if not g_.hide_render: setobjs |= set(g_.children_recursive)
    tg = []
    for k, D in RIGS.items():
        if k == 'trike': continue
        if D['G'].hide_render or D['G'].location.z < -20 or all(c_.hide_render for c_ in D['G'].children): continue
        for part in ('head', 'chest'): tg.append(D[part].matrix_world.translation.copy())
        _rt = cam.matrix_world.to_quaternion() @ mathutils.Vector((1, 0, 0)); _up = mathutils.Vector((0, 0, 1))
        _h = D['head'].matrix_world.translation; _c = D['chest'].matrix_world.translation
        tg += [_h + _up * 0.2, _h + _rt * 0.18, _h - _rt * 0.18, _c + _rt * 0.25, _c - _rt * 0.25]
    for p_ in tg:
        d_ = p_ - co; L_ = d_.length
        if L_ < 1e-3: continue
        d_.normalize(); org = co.copy(); left = L_ - 0.15
        for _ in range(8):
            hit, loc, nrm, idx, ob, mw = bpy.context.scene.ray_cast(dg, org, d_, distance=max(0.0, left))
            if not hit: break
            src = ob.original if hasattr(ob, 'original') else ob
            if src in setobjs and not src.name.startswith(OCC_KEEP) and not src.hide_render:
                top = src
                while top.parent is not None and not top.parent.name.startswith('set_'): top = top.parent
                if top.name.startswith(('cpine', 'htree', 'hlamp', 'upl', 'urock', 'uboat', 'uweed')): src = top
                src.hide_render = True; OCC.append(src)
                for c_ in src.children_recursive:
                    if not c_.hide_render: c_.hide_render = True; OCC.append(c_)
            step = (loc - org).length + 1e-3; org = loc + d_ * 1e-3; left -= step
            if left <= 0: break
