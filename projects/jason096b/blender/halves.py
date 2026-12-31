# "You" cut in half at the waist: two rigs that match the Char3D camper exactly (same body mesh split at the waist, same
# materials, head, cap + hair) so the swap from the whole camper to the halves is seamless. Y-up under ROOT.
# make_halves(cfg) -> dict ; pose_halves(D, k, top=dict|None, bot=dict|None, t)
#   top: pos (ROOT-space cut point), yaw/pitch/roll (deg), expr, hands=((x,y,z),(x,y,z)) top-local, guts 0..1, show
#   bot: pos, yaw/pitch/roll, run 0..1 (running legs), ph (stride phase), splay 0..1 (legs collapsed), show
HALF_YC = 0.24          # cut height in body-local units (waistline)
def _split_body(keep_top):
    import bmesh as _bm
    bm = _body_bm(); geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    r = _bm.ops.bisect_plane(bm, geom=geom, plane_co=(0, HALF_YC, 0), plane_no=(0, 1, 0), clear_inner=keep_top, clear_outer=not keep_top)
    edges = [e for e in r['geom_cut'] if isinstance(e, _bm.types.BMEdge)]
    if edges: _bm.ops.holes_fill(bm, edges=edges, sides=0)
    return bm
def _cap_disc(top):
    ax, az = _body_half(HALF_YC); bm = g_sphere(1.0, 24, 10)
    for v in bm.verts: v.co = Vector((v.co.x * ax * 0.97, v.co.y * 0.018, v.co.z * az * 0.97))
    return bm
def make_halves(cfg, name='halves'):
    D = {'name': name}
    P = C3; MF = mat_toon('#a3121d', 0.35, 0.25, emit='#6a0a12', emit_s=0.35); MI = mat_toon('#5a060c', 0.5, 0.1)
    MG = mat_toon('#e8899a', 0.35, 0.3, emit='#c0607a', emit_s=0.25); MB = mat_toon('#f2ead8', 0.5, 0.1)
    BODY = mat_body('camper', cfg.get('top', '#888888'), cfg.get('pants', '#333344'))
    # ---- top half ----
    T = grp(name + '_top'); D['T'] = T
    tb = grp(name + '_tbody', (0, -HALF_YC, 0), parent=T); D['tbody'] = tb
    _o(name + '_tmesh', _split_body(True), BODY, parent=tb, smooth=True, ink=INKW['body'])
    _o(name + '_tcap', _cap_disc(True), MF, loc=(0, HALF_YC - 0.004, 0), parent=tb, smooth=True, ink=0.004)
    _o(name + '_tcap2', _ell(1.0, (0.09, 0.012, 0.06)), MI, loc=(0, HALF_YC - 0.016, 0.01), parent=tb, smooth=True, ink=0)
    _o(name + '_tspine', g_sphere(0.026, 10, 8), MB, loc=(0, HALF_YC - 0.02, -0.11), parent=tb, smooth=True, ink=0.003)
    hd = _o(name + '_head', _head_bm(), mat_head('camper', 'shock'), loc=(0, P['BH'] + P['RH'] * 0.62, 0), parent=tb, smooth=True, ink=INKW['head'])
    D['head'] = hd
    hat = cfg.get('hat')
    if hat: build_hat(hd, hat, cfg.get('hatCol')); build_hair(hd, 'under', cfg.get('hair', '#3b2418'))
    else: build_hair(hd, cfg.get('hairStyle', 'short'), cfg.get('hair', '#3b2418'))
    D['thands'] = [_o(f'{name}_th{s}', g_sphere(P['HAND'], 12, 8), limb_mat(), parent=T, smooth=True, ink=0) for s in (0, 1)]
    D['tlimbs'] = None; D['guts'] = None; D['expr'] = 'shock'
    # ---- bottom half ----
    B = grp(name + '_bot'); D['B'] = B
    bb = grp(name + '_bbody', (0, -HALF_YC, 0), parent=B); D['bbody'] = bb
    _o(name + '_bmesh', _split_body(False), BODY, parent=bb, smooth=True, ink=INKW['body'])
    _o(name + '_bcap', _cap_disc(False), MF, loc=(0, HALF_YC + 0.004, 0), parent=bb, smooth=True, ink=0.004)
    _o(name + '_bcap2', _ell(1.0, (0.08, 0.012, 0.055)), MI, loc=(0, HALF_YC + 0.016, 0.01), parent=bb, smooth=True, ink=0)
    _o(name + '_bspine', g_sphere(0.026, 10, 8), MB, loc=(0, HALF_YC + 0.02, -0.11), parent=bb, smooth=True, ink=0.003)
    shoe = g_sphere(1.0, 14, 8)
    for v in shoe.verts: v.co = Vector((v.co.x * 0.036, v.co.y * 0.03 + 0.024, v.co.z * 0.06 + 0.022))
    D['shoes'] = [_o(f'{name}_sh{s}', shoe.copy(), mat_soft(cfg.get('shoes', P['LINE']), 0.1), parent=B, smooth=True, ink=0) for s in (0, 1)]
    shoe.free(); D['blimbs'] = None
    D['MG'] = MG
    return D
def _tube_obj(D, key, parent, segs, r, M):
    if D.get(key): bpy.data.objects.remove(D[key], do_unlink=True); D[key] = None
    if not segs: return
    bm = bmesh.new()
    for pts, rr in segs:
        t_ = g_tube(pts, rr, 8); me = bpy.data.meshes.new('tmp'); t_.to_mesh(me); t_.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    D[key] = _o(D['name'] + '_' + key, bm, M, parent=parent, smooth=True, ink=0.003 if key == 'guts' else 0)
def _place_g(G, o, k):
    G.location = tuple(o['pos']); G.rotation_mode = 'ZXY'
    G.rotation_euler = (math.radians(o.get('pitch', 0)), math.radians(o.get('yaw', 0)), math.radians(o.get('roll', 0))); G.scale = (k, k, k)
def _vis(G, v):
    for o_ in [G] + list(G.children_recursive): o_.hide_render = not v
def pose_halves(D, k, top=None, bot=None, t=0.0):
    P = C3
    _vis(D['T'], bool(top)); _vis(D['B'], bool(bot))
    if top:
        _place_g(D['T'], top, k)
        ex = top.get('expr', 'shock')
        if ex != D['expr']: D['head'].data.materials[0] = mat_head('camper', ex); D['expr'] = ex
        D['head'].rotation_mode = 'YXZ'; D['head'].rotation_euler = tuple(math.radians(v) for v in top.get('head', (0, 0, 0)))
        segs = []
        hs = top.get('hands') or ((-0.32, 0.25, 0.12), (0.32, 0.25, 0.12))
        for i, s in enumerate((-1, 1)):
            ys = P['BH'] - 0.12; ax, _ = _body_half(ys); S_ = Vector((s * (ax - 0.006), ys - HALF_YC, -0.01)); T_ = Vector(hs[i])
            K_ = _ik(S_, T_, P['ARM'] * 2.1, Vector((s * 1.0, -0.3, -0.5)))
            segs.append((_noodle(S_, K_, T_), P['ARM'])); D['thands'][i].location = tuple(T_)
        _tube_obj(D, 'tlimbs', D['T'], segs, P['ARM'], limb_mat())
        g = top.get('guts', 0.0)
        if g > 0.01:
            gs = []
            for j in range(3):   # loops of intestine spilling out of the cut and along the floor (top-local -y, then out along +/-x/z)
                L = 0.12 + 0.75 * g * (1.0 - 0.22 * j); n = 22; pts = []
                for i in range(n):
                    u = i / (n - 1); d = u * L
                    x = 0.05 * (j - 1) + 0.04 * math.sin(u * 9 + j * 2) + d * 0.18 * (j - 1)
                    z = 0.03 * math.cos(u * 7 + j) + d * (0.15 if j == 1 else -0.1)
                    pts.append((x, -d - 0.005, z))
                gs.append((pts, 0.022 - 0.003 * j))
            _tube_obj(D, 'guts', D['T'], gs, 0.02, D['MG'])
        elif D.get('guts'): bpy.data.objects.remove(D['guts'], do_unlink=True); D['guts'] = None
    if bot:
        _place_g(D['B'], bot, k)
        run = bot.get('run', 0.0); ph = bot.get('ph', 0.0); sp = bot.get('splay', 0.0); segs = []
        for i, s in enumerate((-1, 1)):
            H_ = Vector((s * 0.07, 0.05 - HALF_YC, 0)); ph2 = ph + (0 if i == 0 else math.pi)
            fz = 0.26 * run * math.sin(ph2); fy = 0.09 * run * max(0.0, math.cos(ph2))
            F_ = Vector((s * 0.09, -P['LEG'] - HALF_YC + 0.035 + fy, fz))
            if sp > 0: F_ = F_.lerp(Vector((s * (0.25 + 0.1 * i), -0.55 - HALF_YC, 0.35 + 0.1 * i)), sp)
            if bot.get('feet'): F_ = Vector(bot['feet'][i])
            K_ = _ik(H_, F_, P['LEG'] * 1.03, Vector((0, 0, 1)))
            segs.append((_noodle(H_, K_, F_), P['LIMB'])); D['shoes'][i].location = tuple(F_ - Vector((0, 0.035, 0)))
        _tube_obj(D, 'blimbs', D['B'], segs, P['LIMB'], limb_mat())
