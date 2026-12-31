# The Skinwalker: a ~2.6 m gaunt grey thing with backwards (digitigrade) knees, a ragged coyote pelt over the shoulders and spine,
# very long clawed fingers, and two faces: 'smile' (a too-human head with tiny eyes and an ear-to-ear grin full of teeth)
# and 'skull' (a deer skull with antlers). Same dict keys as make_jason, so pose_jason() drives it; D['kpole'] flips the knees.
# make_skin(name) -> dict ; set_skin_face(D, 'smile'|'skull') ; set_skin_cuts(D, n) shows machete gashes on the chest.
SKIN_SC = (1.3, 1.32, 1.3)
def make_skin(name='skin'):
    D = {'name': name, 'shw': 0.17, 'pole_x': 0.3, 'kpole': (0, 0, -1)}; G = grp(name); D['G'] = G; G.scale = SKIN_SC
    SK = mat_toon('#5a524b', 0.95, 0.02, emit='#5a524b', emit_s=0.06); SKd = mat_toon('#3a332e', 0.95, 0.02)
    FUR = mat_toon('#4e3826', 0.98, 0.02); FURd = mat_toon('#2c1f15', 0.98, 0.02); FURl = mat_toon('#7a5c3c', 0.98, 0.02)
    BONE = mat_toon('#e6dcc4', 0.7, 0.05, emit='#e6dcc4', emit_s=0.25); DARK = mat_toon('#0b0909', 0.9, 0.0)
    GUM = mat_toon('#2a0507', 0.5, 0.15, emit='#3a0508', emit_s=0.2); TEETH = mat_toon('#e8dfc4', 0.45, 0.05, emit='#e8dfc4', emit_s=0.3)
    CLAW = mat_toon('#1c1816', 0.5, 0.25); EYE = mat_emit('#f2f0e0', 2.5)
    seg = lambda k, r0, r1, M: _seg(f'{name}_{k}', r0, r1, M, G)
    D['segs'] = {'uaL': seg('uaL', 0.04, 0.032, SK), 'uaR': seg('uaR', 0.04, 0.032, SK),
                 'faL': seg('faL', 0.032, 0.024, SK), 'faR': seg('faR', 0.032, 0.024, SK),
                 'thL': seg('thL', 0.06, 0.04, SK), 'thR': seg('thR', 0.06, 0.04, SK),
                 'shL': seg('shL', 0.04, 0.028, SK), 'shR': seg('shR', 0.04, 0.028, SK),
                 'neck': seg('neck', 0.04, 0.035, SK)}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(r, 12, 8), M, parent=G, smooth=True, ink=0.004)
                  for k, r, M in (('elL', 0.04, SKd), ('elR', 0.04, SKd), ('knL', 0.055, SKd), ('knR', 0.055, SKd))}
    for sd in 'LR': D['knobs']['cf' + sd] = _o(f'{name}_cf{sd}', g_cyl(0.001, 0.001, 0.001, 6), SKd, parent=G, ink=0)
    # torso: long sunken ribcage, pinched waist; pelt draped over the shoulders with a spiky ridge down the spine
    D['chest'] = grp(name + '_chest', parent=G)
    _o(name + '_torso', _ell(1.0, (0.15, 0.3, 0.1)), SK, parent=D['chest'], smooth=True, ink=0.006)
    for i in range(5):
        y = 0.16 - i * 0.07
        _o(f'{name}_rib{i}', _ell(1.0, (0.15 - abs(i - 1.5) * 0.01, 0.01, 0.105)), SKd, loc=(0, y, 0.004), parent=D['chest'], smooth=True, ink=0.003)
    _o(name + '_pelt', _ell(1.0, (0.21, 0.13, 0.15)), FUR, loc=(0, 0.2, -0.03), parent=D['chest'], smooth=True, ink=0.006)
    _o(name + '_peltb', _ell(1.0, (0.16, 0.3, 0.07)), FURd, loc=(0, -0.02, -0.07), parent=D['chest'], smooth=True, ink=0.005)
    rnd = random.Random(11)
    for i in range(14):   # ragged fur tufts round the pelt edge + a ridge of spikes down the spine
        a = -1.3 + i * 0.2
        _o(f'{name}_tuft{i}', g_cone(0.03, 0.12, 6), FURl if i % 3 == 0 else FURd, loc=(0.2 * math.sin(a), 0.12 - 0.04 * abs(math.cos(a)), -0.03 + 0.11 * math.cos(a) * 0.4),
           rot=(math.pi + rnd.uniform(-0.3, 0.3), 0, a * 0.6), parent=D['chest'], smooth=True, ink=0.003)
    for i in range(7):
        _o(f'{name}_spine{i}', g_cone(0.025, 0.09 - i * 0.007, 6), FURd, loc=(0, 0.27 - i * 0.075, -0.13), rot=(-1.9, 0, 0), parent=D['chest'], smooth=True, ink=0.003)
    for sx in (-1, 1): _o(name + '_shoulder', _ell(1.0, (0.06, 0.05, 0.06)), FUR, loc=(sx * 0.17, 0.24, 0), parent=D['chest'], smooth=True, ink=0.005)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.12, 0.09, 0.09)), SKd, parent=G, smooth=True, ink=0.005)
    D['belt'] = _o(name + '_belt', g_cyl(0.085, 0.1, 0.08, 16), FURd, parent=G, smooth=True, ink=0.004)   # fur loincloth band
    # head
    D['head'] = grp(name + '_head', parent=G)
    D['fsmile'] = grp(name + '_fsmile', parent=D['head'])
    _o(name + '_skull', _ell(1.0, (0.1, 0.145, 0.11)), SK, parent=D['fsmile'], smooth=True, ink=0.006)
    _o(name + '_jaw', _ell(1.0, (0.088, 0.06, 0.09)), SK, loc=(0, -0.07, 0.01), parent=D['fsmile'], smooth=True, ink=0.004)
    def surf(x, y, rz=0.112): return max(0.02, rz * math.sqrt(max(0.0, 1 - (x / 0.1) ** 2 - (y / 0.15) ** 2)))
    for sx in (-1, 1):   # tiny sunken eyes with pin-point pupils, heavy brow ridge
        ex, ey = sx * 0.038, 0.035; ez = surf(ex, ey)
        _o(f'{name}_sock{sx}', _ell(1.0, (0.03, 0.022, 0.012)), DARK, loc=(ex, ey, ez - 0.004), parent=D['fsmile'], smooth=True, ink=0)
        _o(f'{name}_eye{sx}', g_sphere(0.007, 8, 6), EYE, loc=(ex, ey, ez + 0.004), parent=D['fsmile'], ink=0)
        _o(f'{name}_brow{sx}', _ell(1.0, (0.03, 0.009, 0.014)), SKd, loc=(ex, ey + 0.024, ez - 0.002), rot=(0, 0, -sx * 0.25), parent=D['fsmile'], smooth=True, ink=0.002)
    _o(name + '_nose', _ell(1.0, (0.012, 0.022, 0.012)), SKd, loc=(0, 0.0, surf(0, 0) + 0.004), parent=D['fsmile'], smooth=True, ink=0.002)
    # the grin: one continuous crescent mouth hugging the face, thick in the middle and pinched to points at the cheeks,
    # dark wet inside, with a row of narrow pointed teeth hanging from the top lip and a shorter row rising from the bottom lip
    N = 28; top = []; bot = []
    for k in range(N + 1):
        u = -1 + 2 * k / N; x = u * 0.086; yt = -0.044 + 0.026 * u * u; yb = yt - 0.003 - 0.03 * (1 - u * u) ** 0.7
        top.append((x, yt)); bot.append((x, yb))
    bm_ = bmesh.new(); vt = [bm_.verts.new((x, y, surf(x, y) + 0.0015)) for x, y in top]; vb = [bm_.verts.new((x, y, surf(x, y) + 0.0015)) for x, y in bot]
    for k in range(N): bm_.faces.new((vt[k], vt[k + 1], vb[k + 1], vb[k]))
    _o(name + '_mouth', bm_, GUM, parent=D['fsmile'], ink=0.0025)
    for k in range(1, N):
        u = -1 + 2 * k / N; (x, yt), (_, yb) = top[k], bot[k]; gap = yt - yb
        if gap < 0.008: continue
        a = math.atan2(x, max(surf(x, yt), 0.01))
        h = min(0.013, gap * 0.48); _o(f'{name}_tu{k}', g_cone(0.0042, h, 5), TEETH, loc=(x, yt - h / 2, surf(x, yt) + 0.0008), rot=(math.pi, -a, 0), parent=D['fsmile'], smooth=True, ink=0)
        if k % 2 == 0:
            h2 = min(0.009, gap * 0.34); _o(f'{name}_tl{k}', g_cone(0.0038, h2, 5), TEETH, loc=(x, yb + h2 / 2, surf(x, yb) + 0.0008), rot=(0, a, 0), parent=D['fsmile'], smooth=True, ink=0)
    # coyote-pelt hood: the dead animal's head sits on top of the skull like a hat (snout forward, pointed ears, dull glass eyes)
    _o(name + '_hood', _ell(1.0, (0.11, 0.07, 0.12)), FUR, loc=(0, 0.13, -0.01), parent=D['fsmile'], smooth=True, ink=0.005)
    _o(name + '_hsnout', _ell(1.0, (0.035, 0.032, 0.085)), FUR, loc=(0, 0.13, 0.12), rot=(0.25, 0, 0), parent=D['fsmile'], smooth=True, ink=0.004)
    _o(name + '_hnose', g_sphere(0.014, 8, 6), DARK, loc=(0, 0.115, 0.2), parent=D['fsmile'], ink=0)
    for sx in (-1, 1):
        _o(f'{name}_hear{sx}', g_cone(0.03, 0.09, 6), FURd, loc=(sx * 0.06, 0.21, -0.02), rot=(-0.2, 0, -sx * 0.35), parent=D['fsmile'], smooth=True, ink=0.003)
        _o(f'{name}_heye{sx}', g_sphere(0.009, 8, 6), mat_toon('#d8c060', 0.3, 0.3, emit='#a08020', emit_s=0.4), loc=(sx * 0.035, 0.155, 0.09), parent=D['fsmile'], ink=0)
    for k in range(6):   # pelt hanging down the back of the neck
        _o(f'{name}_hback{k}', g_cone(0.03, 0.12, 6), FURd, loc=(0.07 * math.sin(k * 1.1 - 2.7), 0.06, -0.09), rot=(math.pi - 0.3, 0, k * 0.4 - 1.0), parent=D['fsmile'], smooth=True, ink=0.003)
    # deer-skull face: long bone snout, dark eye holes, branching antlers
    D['fskull'] = grp(name + '_fskull', parent=D['head'])
    _o(name + '_cran', _ell(1.0, (0.085, 0.08, 0.09)), BONE, loc=(0, 0.04, -0.01), parent=D['fskull'], smooth=True, ink=0.006)
    _o(name + '_snout', _ell(1.0, (0.045, 0.045, 0.13)), BONE, loc=(0, -0.03, 0.1), rot=(0.45, 0, 0), parent=D['fskull'], smooth=True, ink=0.005)
    _o(name + '_nasal', _ell(1.0, (0.02, 0.012, 0.06)), DARK, loc=(0, -0.0, 0.15), rot=(0.45, 0, 0), parent=D['fskull'], smooth=True, ink=0)
    for sx in (-1, 1):
        _o(f'{name}_hole{sx}', _ell(1.0, (0.022, 0.024, 0.012)), DARK, loc=(sx * 0.05, 0.04, 0.065), rot=(0, sx * 0.5, 0), parent=D['fskull'], smooth=True, ink=0)
        _o(f'{name}_spark{sx}', g_sphere(0.005, 8, 6), EYE, loc=(sx * 0.052, 0.038, 0.072), parent=D['fskull'], ink=0)
        base = Vector((sx * 0.05, 0.1, 0.0))
        def branch(p0, d, L, r, depth, tag):
            p1 = p0 + d.normalized() * L; mid = (p0 + p1) / 2
            o = _o(f'{name}_ant{sx}{tag}', g_cyl(r * 0.7, r, L, 7), BONE, loc=tuple(mid), parent=D['fskull'], smooth=True, ink=0.003)
            o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d.normalized())
            if depth > 0:
                branch(p1, d + Vector((sx * 0.6, 0.4, -0.2)), L * 0.7, r * 0.7, depth - 1, tag + 'a')
                branch(p1, d + Vector((-sx * 0.1, 0.6, 0.5)), L * 0.75, r * 0.7, depth - 1, tag + 'b')
        branch(base, Vector((sx * 0.6, 1.0, -0.15)), 0.12, 0.012, 2, 'r')
    D['face'] = D['fsmile']; D['mask'] = grp(name + '_maskg', parent=D['head']); D['strap'] = D['mask']; D['maskd'] = D['mask']
    D['faceF'] = grp(name + '_faceF', loc=(0, 0, 0.13), parent=D['head'])
    D['shp'] = {sd: grp(f'{name}_shp{sd}', parent=G) for sd in 'LR'}
    D['hand'] = {}
    for sd in ('L', 'R'):   # long four-fingered hands with black hooked claws
        w = grp(f'{name}_wr{sd}', parent=G); D['hand'][sd] = w; sx = -1 if sd == 'L' else 1
        _o(f'{name}_palm{sd}', _ell(1.0, (0.035, 0.05, 0.022)), SK, loc=(0, -0.045, 0), parent=w, smooth=True, ink=0.003)
        for j, (dx, L) in enumerate(((-0.024, 0.12), (-0.008, 0.15), (0.008, 0.15), (0.024, 0.12))):
            _o(f'{name}_fng{sd}{j}', g_cyl(0.006, 0.009, L, 8), SK, loc=(dx, -0.09 - L / 2, 0.004), parent=w, smooth=True, ink=0.002)
            _o(f'{name}_clw{sd}{j}', g_cone(0.008, 0.06, 6), CLAW, loc=(dx, -0.09 - L - 0.026, 0.012), rot=(math.pi + 0.35, 0, 0), parent=w, smooth=True, ink=0)
        _o(f'{name}_thb{sd}', g_cyl(0.006, 0.009, 0.08, 8), SK, loc=(-sx * 0.035, -0.06, 0.02), rot=(0.3, 0, sx * 0.6), parent=w, smooth=True, ink=0.002)
    D['foot'] = {}
    for sd in ('L', 'R'):   # long narrow paw-feet
        D['foot'][sd] = _o(f'{name}_ft{sd}', _ell(1.0, (0.035, 0.025, 0.12)), SKd, parent=G, smooth=True, ink=0.004)
    D['mach'] = grp(name + '_nomach', parent=D['hand']['R'])
    D['blade'] = _o(name + '_noblade', g_sphere(0.001, 4, 3), DARK, parent=D['mach'], ink=0)
    D['blood'] = _o(name + '_nobld', g_sphere(0.001, 4, 3), DARK, parent=D['mach'], ink=0)
    D['blade'].hide_render = True; D['blood'].hide_render = True
    # machete gashes across the chest (hidden until hit)
    GSH = mat_toon('#4a0606', 0.9, 0.05, emit='#5a0808', emit_s=0.25); GSC = mat_toon('#c01818', 0.4, 0.2, emit='#d01a1a', emit_s=0.6)
    D['cuts'] = []
    for k, (y_, rz) in enumerate(((0.12, 0.5), (0.0, -0.45), (-0.12, 0.35))):
        cg = grp(f'{name}_cut{k}', (0, y_, 0.1), parent=D['chest']); cg.rotation_euler = (0, 0, rz)
        _o(f'{name}_cutd{k}', _ell(1.0, (0.12, 0.012, 0.012)), GSH, parent=cg, smooth=True, ink=0.002)
        _o(f'{name}_cutr{k}', _ell(1.0, (0.11, 0.006, 0.01)), GSC, loc=(0, 0, 0.006), parent=cg, smooth=True, ink=0)
        D['cuts'].append(cg)
    set_skin_cuts(D, 0); set_skin_face(D, 'smile')
    return D
def set_skin_face(D, which='smile'):
    for k, g_ in (('smile', D['fsmile']), ('skull', D['fskull'])):
        for o_ in g_.children_recursive: o_.hide_render = (k != which)
def set_skin_cuts(D, n=0):
    for k, cg in enumerate(D['cuts']):
        for o_ in cg.children: o_.hide_render = k >= n
