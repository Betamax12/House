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
def _rig(k):
    if k not in RIGS:
        if k == 'jason': D = make_jason('jasR'); blood_jason(D, 'jasR'); wound_back(D, 'jasR'); mask_half(D, 'jasR')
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
    mt = o.get('maskt', 'mask'); half = mt in ('half', 'split')
    _mask_tex(D, 'crack' if half else mt)
    for c_ in D['mask'].children:
        if c_ is not D['eyebl']: c_.hide_render = half or c_.hide_render
    (_show_g if half else _hide_g)(D['mhalf']); (_show_g if half else _hide_g)(D['gore'])
    (_show_g if (o.get('eyes') and not half) else _hide_g)(D['eyebl'])
    return D
def _pose_r(a, t):
    o = a.get('opts') or {}; D = _rig('rake')
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands', walk=o.get('walk', 0), run=o.get('run', 0),
               hunch=o.get('hunch', 0.5), head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), hands=o.get('hands'),
               lean=o.get('lean', 0), crouch=o.get('crouch', 0.3), kick=o.get('kick', 0), kneel=o.get('kneel', 0), breathe=0.6, sit=o.get('sit', 0),
               arms_prev=('hands' if o.get('arms_prev') else None), arms_u=o.get('arms_u', 1.0), hands_prev=o.get('hands_prev'))
    _rot(D, o)
    for i_, sd in enumerate('LR'):   # claws aimed at a point (e.g. the eye holes) instead of along the forearm
        am = (o.get('aim') or [None, None])[i_]
        if am:
            h = D['hand'][sd]; h.rotation_mode = 'QUATERNION'; dv = Vector(am) - h.location
            if dv.length > 1e-4: h.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(dv.normalized())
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
        pm = (ka.get('opts') or {}).get('pelt')
        if pm and 'shack' in SETS:   # the pelt: 1 hangs from its right claws, 2 hangs from its teeth (chewing), 3 dragged flat behind it
            ky = math.radians((ka.get('opts') or {}).get('yaw', 0)); fw_ = Vector((math.sin(ky), 0, math.cos(ky)))
            for c_ in [SPELT] + list(SPELT.children_recursive): c_.hide_render = False
            SPELT.rotation_mode = 'XYZ'
            if pm == 3:
                hw = _w(K_['hand']['R']); SPELT.scale = (0.8, 0.8, 0.8); SPELT.rotation_euler = (0, ky, 0)
                SPELT.location = (hw.x - SET_X['shack'] - fw_.x * 0.36, 0.05, hw.z - fw_.z * 0.36)
            else:   # pinned to the rig in world space: a point on the pelt sits exactly in the claws / between the teeth
                bpy.context.view_layer.update()
                fwW = (ROOT.matrix_world.to_3x3() @ fw_).normalized(); upW = Vector((0, 0, 1))
                if pm == 2:   # snout between the teeth, the body runs down into both hands (eating it)
                    P = K_['mouthg'].matrix_world.translation + fwW * 0.02
                    hm = sum((K_['fingers'][sd][1].matrix_world @ Vector((0, -0.1, 0)) for sd in 'LR'), Vector()) / 2
                    Dv = hm - P
                    if Dv.length < 0.12: Dv = -upW + fwW * 0.4
                    sc_ = max(0.36, min(0.5, (Dv.length + 0.1) / 0.9)); anc = Vector((0, 0.03, 0.5))
                else:         # its top edge closed inside the curled claws of the right hand, hanging, swaying a little
                    P = K_['fingers']['R'][1].matrix_world @ Vector((0, -0.13, 0))
                    Dv = -upW + fwW * (0.12 + 0.06 * math.sin(t * 3)); sc_ = 0.6; anc = Vector((0, 0, 0.4))
                zA = (-Dv).normalized(); yA = fwW - zA * fwW.dot(zA)
                if yA.length < 1e-3: yA = Vector((1, 0, 0)).cross(zA)
                yA.normalize(); xA = yA.cross(zA)
                R3 = Matrix((xA, yA, zA)).transposed() * sc_
                M4 = R3.to_4x4(); M4.translation = P - R3 @ anc
                SPELT.matrix_world = M4
        elif 'shack' in SETS: SPELT.scale = (1, 1, 1)
    mf = FXS.get('mhalf'); R_ = RIGS.get('jason')
    if R_ is not None and 'mfall' in R_:
        (_show_g if mf else _hide_g)(R_['mfall'])
        if mf:
            R_['mfall'].location = tuple(mf['pos']); R_['mfall'].rotation_mode = 'XYZ'; R_['mfall'].rotation_euler = tuple(math.radians(v) for v in mf['rot'])
    hide_occluders()
OCC = []
def hide_occluders():
    """Set pieces between the camera and a character's head/chest are hidden for this frame (never the floor, walls or door)."""
    for o_ in OCC: o_.hide_render = False
    OCC.clear()
    if 'shack' not in SETS: return
    setobjs = set(SETS['shack'].children_recursive)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); co = cam.matrix_world.translation.copy()
    keep = ('sfloor', 'sseam', 'sfound', 'swf', 'swb', 'swe', 'sww', 'sdoor', 'sceil', 'sroof', 'sgable', 'srug', 'strail', 'sgrass', 'sground', 'sclear', 'spfur', 'spsn', 'spear', 'sptuft', 'smb', 'smg', 'sl', 'sflame', 'sfire', 'ssky', 'smoon', 'spath', 'sstain', 'sbed', 'smatt', 'spillow', 'sblank', 'sporch', 'swfr', 'swg')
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
            if src in setobjs and not src.name.startswith(keep) and not src.hide_render:
                src.hide_render = True; OCC.append(src)
                for c_ in src.children_recursive:
                    if not c_.hide_render: c_.hide_render = True; OCC.append(c_)
            step = (loc - org).length + 1e-3; org = loc + d_ * 1e-3; left -= step
            if left <= 0: break
