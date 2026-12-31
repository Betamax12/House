# Ticci Toby: wiry teen proxy (~1.8 m) in the locked house look: flat white head, dot eyes + thick angled brows (seen through
# round orange goggles), a dark mouth guard with a vent grille, messy brown hair under a mustard hoodie (hood up), dark jeans,
# sneakers, small white hands, and a hatchet in each hand. Same dict keys as make_jason, so pose_jason() drives it.
# make_toby(name) -> dict ; set_toby_hatchets(D, l, r) shows/hides each hatchet ; set_toby_cut(D, armL, armR, head) hides lost parts
# and shows bloody stumps ; set_toby_brows(D, angry) tilts the brows.
TOBY_SC = (0.92, 0.92, 0.92)
def _hatchet(name, parent, WOOD, STEEL, GRIP, BLOODM):
    """Hatchet in a grip group: handle runs along local +z from the fist, the axe head at the far end, edge facing local +y."""
    g = grp(name, parent=parent)
    _o(name + '_hdl', g_cyl(0.017, 0.02, 0.46, 10), WOOD, loc=(0, 0, 0.16), rot=(math.pi / 2, 0, 0), parent=g, smooth=True, ink=0.004)
    _o(name + '_wrap', g_cyl(0.022, 0.022, 0.1, 10), GRIP, loc=(0, 0, -0.02), rot=(math.pi / 2, 0, 0), parent=g, smooth=True, ink=0.003)
    bm_ = bmesh.new()   # flat axe head: a poll behind the handle, a flared bit with a curved edge in front (+y)
    P_ = [(0, -0.035, 0.32), (0, -0.035, 0.4), (0, 0.04, 0.405), (0, 0.11, 0.44), (0, 0.135, 0.38), (0, 0.12, 0.3), (0, 0.04, 0.33)]
    vs = [bm_.verts.new((x - 0.011, y, z)) for x, y, z in P_] + [bm_.verts.new((x + 0.011, y, z)) for x, y, z in P_]
    n_ = len(P_); bm_.faces.new(vs[:n_]); bm_.faces.new(vs[n_:][::-1])
    for i in range(n_): j = (i + 1) % n_; bm_.faces.new((vs[i], vs[j], vs[n_ + j], vs[n_ + i]))
    _o(name + '_head', bm_, STEEL, parent=g, ink=0.005)
    _o(name + '_edge', g_box(0.024, 0.006, 0.1), mat_toon('#eef2f5', 0.2, 0.7, emit='#eef2f5', emit_s=0.4), loc=(0, 0.13, 0.37), rot=(0.25, 0, 0), parent=g, ink=0)
    b = _o(name + '_bld', _ell(1.0, (0.014, 0.03, 0.04)), BLOODM, loc=(0, 0.11, 0.37), parent=g, smooth=True, ink=0)
    b.hide_render = True
    return g, b
def make_toby(name='toby'):
    D = {'name': name, 'shw': 0.2, 'arm': 0.36, 'hang_y': 0.6, 'hipw': 0.1, 'pole_x': 0.4, 'neck_end': (0, -0.1, -0.02)}
    G = grp(name); D['G'] = G; G.scale = TOBY_SC
    HO = mat_toon('#b5832e', 0.95, 0.03); HOd = mat_toon('#8a5f1c', 0.95, 0.03); HOi = mat_toon('#3a2610', 0.95, 0.02)
    JE = mat_toon('#2f3a52', 0.95, 0.03); JEd = mat_toon('#232c40', 0.95, 0.03)
    SK = mat_toon('#f4f1ea', 0.9, 0.03, emit='#f4f1ea', emit_s=0.35); SKd = mat_toon('#d8d2c6', 0.9, 0.03)
    HAIR = mat_toon('#5a3a22', 0.9, 0.04); SHOE = mat_toon('#2a2a2e', 0.8, 0.1); SOLE = mat_toon('#d9d6cf', 0.8, 0.05)
    INK = mat_toon('#101012', 0.6, 0.1); GUARD = mat_toon('#3a3d42', 0.55, 0.3); GUARDd = mat_toon('#1c1e22', 0.6, 0.2)
    LENS = mat_toon('#ff8a1c', 0.25, 0.5, emit='#ff7a10', emit_s=0.55); RIM = mat_toon('#22201e', 0.5, 0.4)
    WOOD = mat_toon('#8a5a32', 0.85, 0.05); STEEL = mat_toon('#9aa2aa', 0.3, 0.6, emit='#9aa2aa', emit_s=0.2); GRIP = mat_toon('#2a1c12', 0.9, 0.02)
    BLOODM = mat_toon('#8a1018', 0.5, 0.15, emit='#7a0a10', emit_s=0.2)
    seg = lambda k, r0, r1, M: _seg(f'{name}_{k}', r0, r1, M, G)
    D['segs'] = {'uaL': seg('uaL', 0.06, 0.052, HO), 'uaR': seg('uaR', 0.06, 0.052, HO),
                 'faL': seg('faL', 0.052, 0.045, HO), 'faR': seg('faR', 0.052, 0.045, HO),
                 'thL': seg('thL', 0.075, 0.062, JE), 'thR': seg('thR', 0.075, 0.062, JE),
                 'shL': seg('shL', 0.06, 0.05, JE), 'shR': seg('shR', 0.06, 0.05, JE),
                 'neck': seg('neck', 0.045, 0.042, SK)}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(r, 12, 8), M, parent=G, smooth=True, ink=0.006)
                  for k, r, M in (('elL', 0.055, HO), ('elR', 0.055, HO), ('knL', 0.066, JE), ('knR', 0.066, JE))}
    for sd in 'LR':   # sleeve cuffs at the wrist side of the elbow, shoulder + hip balls so the limbs always meet the body
        D['knobs']['cf' + sd] = _o(f'{name}_cf{sd}', g_cyl(0.001, 0.001, 0.001, 6), HOd, parent=G, ink=0)
        D['knobs']['so' + sd] = _o(f'{name}_so{sd}', g_sphere(0.064, 12, 8), HO, parent=G, smooth=True, ink=0.006)
        D['knobs']['hp' + sd] = _o(f'{name}_hp{sd}', g_sphere(0.076, 12, 8), JE, parent=G, smooth=True, ink=0.006)
        D['knobs']['wr' + sd] = _o(f'{name}_wj{sd}', g_cyl(0.05, 0.05, 0.05, 12), HOd, parent=G, smooth=True, ink=0.005)
    # torso: slim hoodie with a kangaroo pocket, drawstrings and a zip line
    D['chest'] = grp(name + '_chest', parent=G)
    _o(name + '_torso', _ell(1.0, (0.2, 0.31, 0.135)), HO, parent=D['chest'], smooth=True, ink=0.008)
    _o(name + '_pocket', _ell(1.0, (0.13, 0.065, 0.02)), HOd, loc=(0, -0.17, 0.122), parent=D['chest'], smooth=True, ink=0.004)
    _o(name + '_hem', g_cyl(0.19, 0.19, 0.05, 20), HOd, loc=(0, -0.28, 0), parent=D['chest'], smooth=True, ink=0.005)
    for sx in (-1, 1):
        _o(f'{name}_str{sx}', g_cyl(0.005, 0.005, 0.14, 6), SKd, loc=(sx * 0.035, 0.13, 0.13), parent=D['chest'], ink=0)
        _o(f'{name}_tip{sx}', g_sphere(0.009, 6, 5), INK, loc=(sx * 0.035, 0.06, 0.132), parent=D['chest'], ink=0)
        _o(f'{name}_shoulder{sx}', _ell(1.0, (0.08, 0.07, 0.08)), HO, loc=(sx * 0.17, 0.22, 0), parent=D['chest'], smooth=True, ink=0.007)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.17, 0.11, 0.12)), JE, parent=G, smooth=True, ink=0.007)
    D['belt'] = _o(name + '_belt', g_cyl(0.16, 0.16, 0.04, 20), JEd, parent=G, smooth=True, ink=0.004)
    # head: flat white egg, hood up around it, messy fringe, goggles (dot eyes behind the orange lenses), thick angled brows, mouth guard
    D['head'] = grp(name + '_head', parent=G); D['head'].scale = (1.12, 1.12, 1.12)
    D['face'] = grp(name + '_faceg', parent=D['head'])
    _o(name + '_skull', _ell(1.0, (0.12, 0.145, 0.125)), SK, parent=D['face'], smooth=True, ink=0.008)
    for sx in (-1, 1): _o(f'{name}_ear{sx}', _ell(1.0, (0.015, 0.035, 0.025)), SK, loc=(sx * 0.118, -0.005, 0), parent=D['face'], smooth=True, ink=0.003)
    for k, (x, y, z, rx, rz) in enumerate(((-0.07, 0.1, 0.085, -0.6, 0.5), (-0.02, 0.115, 0.1, -0.7, 0.15), (0.035, 0.112, 0.098, -0.65, -0.25),
                                            (0.08, 0.095, 0.08, -0.55, -0.6), (0.0, 0.135, 0.04, -0.2, 0.0))):
        _o(f'{name}_hair{k}', g_cone(0.04, 0.11, 7), HAIR, loc=(x, y, z), rot=(rx + math.pi, 0, rz), parent=D['face'], smooth=True, ink=0.004)
    _o(name + '_scalp', _ell(1.0, (0.123, 0.08, 0.125)), HAIR, loc=(0, 0.075, -0.004), parent=D['face'], smooth=True, ink=0.005)
    # goggles: strap all round + two round rims with orange lenses; the eyes are black dots drawn just behind each lens
    _o(name + '_gstrap', g_cyl(0.127, 0.127, 0.03, 28), RIM, loc=(0, 0.035, 0), parent=D['face'], smooth=True, ink=0.003)
    D['eyes'] = []
    for sx in (-1, 1):
        ex = sx * 0.047
        _o(f'{name}_rim{sx}', g_cyl(0.04, 0.04, 0.028, 20), RIM, loc=(ex, 0.035, 0.118), rot=(math.pi / 2, 0, 0), parent=D['face'], smooth=True, ink=0.004)
        _o(f'{name}_lens{sx}', g_cyl(0.033, 0.033, 0.006, 20), LENS, loc=(ex, 0.035, 0.133), rot=(math.pi / 2, 0, 0), parent=D['face'], smooth=True, ink=0)
        D['eyes'].append(_o(f'{name}_eye{sx}', g_cyl(0.011, 0.011, 0.003, 12), INK, loc=(ex - sx * 0.004, 0.033, 0.1372), rot=(math.pi / 2, 0, 0), parent=D['face'], ink=0))
        _o(f'{name}_glint{sx}', g_sphere(0.006, 6, 5), mat_emit('#fff4e0', 2.0), loc=(ex - 0.015, 0.05, 0.137), parent=D['face'], ink=0)
    D['brows'] = [_o(f'{name}_brow{sx}', g_box(0.066, 0.02, 0.016), INK, loc=(sx * 0.05, 0.084, 0.15), rot=(0, 0, sx * 0.35), parent=D['face'], ink=0) for sx in (-1, 1)]
    # mouth guard: rounded dark plate over mouth + jaw, with a raised vent and grille slots, strapped behind the ears
    _o(name + '_guard', _ell(1.0, (0.1, 0.06, 0.05)), GUARD, loc=(0, -0.075, 0.09), parent=D['face'], smooth=True, ink=0.006)
    _o(name + '_vent', _ell(1.0, (0.045, 0.035, 0.02)), GUARDd, loc=(0, -0.08, 0.135), parent=D['face'], smooth=True, ink=0.004)
    for k in range(5): _o(f'{name}_slot{k}', g_box(0.005, 0.042, 0.006), INK, loc=((k - 2) * 0.014, -0.08, 0.153), parent=D['face'], ink=0)
    for sx in (-1, 1): _o(f'{name}_gs{sx}', g_box(0.008, 0.016, 0.1), RIM, loc=(sx * 0.105, -0.06, 0.03), rot=(0, sx * 0.35, 0), parent=D['face'], ink=0)
    # the hood: a shell around the back + top of the head, open at the face, with a thick rim
    hood = _ell(1.0, (0.152, 0.178, 0.158))
    kill = [v_ for v_ in hood.verts if v_.co.z > 0.05 + 0.25 * max(0.0, -v_.co.y)]
    bmesh.ops.delete(hood, geom=kill, context='VERTS')
    D['hood'] = _o(name + '_hood', hood, HO, loc=(0, 0.01, -0.02), parent=D['head'], smooth=True, ink=0.007)
    _o(name + '_hoodin', _ell(1.0, (0.14, 0.165, 0.03)), HOi, loc=(0, 0.01, 0.02), parent=D['head'], smooth=True, ink=0)
    D['mask'] = grp(name + '_maskg', parent=D['head']); D['strap'] = D['mask']; D['maskd'] = D['mask']
    D['faceF'] = grp(name + '_faceF', loc=(0, 0, 0.17), parent=D['head'])
    D['shp'] = {sd: grp(f'{name}_shp{sd}', parent=G) for sd in 'LR'}
    # small white hands (mitten + thumb)
    D['hand'] = {}
    for sd in ('L', 'R'):
        w = grp(f'{name}_wr{sd}', parent=G); D['hand'][sd] = w; sx = -1 if sd == 'L' else 1
        _o(f'{name}_fist{sd}', _ell(1.0, (0.042, 0.05, 0.036)), SK, loc=(0, -0.055, 0), parent=w, smooth=True, ink=0.004)
        _o(f'{name}_thumb{sd}', _ell(1.0, (0.014, 0.026, 0.014)), SK, loc=(-sx * 0.034, -0.045, 0.02), parent=w, smooth=True, ink=0.003)
    D['foot'] = {}
    for sd in ('L', 'R'):
        f_ = _o(f'{name}_sh{sd}', _ell(1.0, (0.058, 0.042, 0.12)), SHOE, parent=G, smooth=True, ink=0.005); D['foot'][sd] = f_
        _o(f'{name}_sole{sd}', _ell(1.0, (0.06, 0.014, 0.122)), SOLE, loc=(0, -0.032, 0), parent=f_, smooth=True, ink=0.003)
    # hatchets: right one is D['mach'] (pose_jason aims it), left one hangs from the left fist (D['hatL'])
    D['mach'] = grp(name + '_mach', loc=(0, -0.055, 0), parent=D['hand']['R'])
    hR, bR = _hatchet(name + '_hatR', D['mach'], WOOD, STEEL, GRIP, BLOODM); D['blade'] = hR; D['blood'] = bR
    D['hatLg'] = grp(name + '_hatLg', loc=(0, -0.055, 0), parent=D['hand']['L'])
    D['hatL'], D['bloodL'] = _hatchet(name + '_hatL', D['hatLg'], WOOD, STEEL, GRIP, BLOODM)
    D['hatLg'].rotation_euler = (math.pi, 0, 0)   # hangs down from the left fist, edge forward
    # stumps for the dismemberment (hidden until set_toby_cut): bloody discs + bone at the shoulder joints and the neck
    RED = mat_toon('#a0141c', 0.5, 0.2, emit='#b01018', emit_s=0.4); BONE = mat_toon('#efe6cf', 0.6, 0.1)
    D['stump'] = {}
    for k in ('L', 'R', 'N'):
        g_ = grp(f'{name}_stump{k}', parent=G)
        _o(f'{name}_stm{k}', g_cyl(0.05 if k != 'N' else 0.043, 0.05 if k != 'N' else 0.043, 0.012, 14), RED, parent=g_, smooth=True, ink=0.003)
        _o(f'{name}_bone{k}', g_sphere(0.016, 8, 6), BONE, loc=(0, 0.008, 0), parent=g_, smooth=True, ink=0)
        D['stump'][k] = g_
    D['cut'] = {'L': 0, 'R': 0, 'N': 0}
    set_toby_hatchets(D, 1, 1); set_toby_cut(D, 0, 0, 0)
    return D
def set_toby_hatchets(D, l=1, r=1):
    for o_ in [D['blade']] + list(D['blade'].children_recursive): o_.hide_render = not r
    for o_ in [D['hatL']] + list(D['hatL'].children_recursive): o_.hide_render = not l
    D['blood'].hide_render = True; D['bloodL'].hide_render = True
    D['hat_on'] = (l, r)
def set_toby_cut(D, armL=0, armR=0, head=0):
    D['cut'] = {'L': armL, 'R': armR, 'N': head}
    for k in ('L', 'R', 'N'):
        for o_ in D['stump'][k].children_recursive: o_.hide_render = not D['cut'][k]
def toby_after_pose(D):
    """Run after pose_jason(): hide cut-off limbs/head and seat each stump at its joint (shoulder ball / neck base)."""
    for sd in 'LR':
        if D['cut'][sd]:
            for o_ in (D['segs']['ua' + sd], D['segs']['fa' + sd], D['knobs']['el' + sd], D['knobs']['wr' + sd]): o_.hide_render = True
            for o_ in D['hand'][sd].children_recursive: o_.hide_render = True
            st = D['stump'][sd]; so = D['knobs']['so' + sd].location; st.location = so + Vector(((-1 if sd == 'L' else 1) * 0.05, 0, 0))
            st.rotation_euler = (0, 0, -(-1 if sd == 'L' else 1) * math.pi / 2)
    if D['cut']['N']:
        for o_ in [D['segs']['neck']] + list(D['head'].children_recursive): o_.hide_render = True
        st = D['stump']['N']; st.location = D['chest'].location + Vector((0, 0.33 * math.cos(D['chest'].rotation_euler.x), 0.33 * math.sin(D['chest'].rotation_euler.x)))
        st.rotation_euler = (D['chest'].rotation_euler.x, 0, 0)
def set_toby_brows(D, angry=1.0):
    for sx, b in zip((-1, 1), D['brows']): b.rotation_euler = (0, 0, sx * 0.35 * angry)
