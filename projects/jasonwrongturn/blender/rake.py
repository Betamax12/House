# The Rake: a pale, hairless, starved humanoid (~2.1 m when it stands, usually crouched or on all fours) with a bald egg head,
# huge glossy black eyes, no nose (two slits), a thin lipless mouth of needle teeth, ribs and spine showing through grey-white skin,
# and arms that end in three very long fingers with hooked black claws, like the tines of a garden rake.
# Same dict keys as make_jason, so pose_jason() drives it. make_rake(name) -> dict ; set_rake_mouth(D, 0..1) opens the mouth;
# set_rake_cuts(D, n) shows machete gashes ; set_rake_fingers(D, broken) bends the fingers backwards (snapped).
RAKE_SC = (1.12, 1.14, 1.12)
def make_rake(name='rake'):
    D = {'name': name, 'shw': 0.16, 'pole_x': 0.3, 'arm': 0.5, 'hang_y': 0.42, 'hipw': 0.075, 'neck_end': (0, -0.085, -0.02)}; G = grp(name); D['G'] = G; G.scale = RAKE_SC
    SK = mat_toon('#d8d6cc', 0.85, 0.06, emit='#d8d6cc', emit_s=0.12); SKd = mat_toon('#a8a397', 0.9, 0.04); SKs = mat_toon('#8c8779', 0.9, 0.03)
    EYE = mat_toon('#040405', 0.15, 0.6); GLINT = mat_emit('#ffffff', 3.0); DARK = mat_toon('#0b0909', 0.9, 0.0)
    GUM = mat_toon('#3a0a0c', 0.5, 0.15, emit='#3a0508', emit_s=0.15); TEETH = mat_toon('#e6e0c8', 0.45, 0.05, emit='#e6e0c8', emit_s=0.3)
    CLAW = mat_toon('#141110', 0.35, 0.35)
    seg = lambda k, r0, r1, M: _seg(f'{name}_{k}', r0, r1, M, G)
    D['segs'] = {'uaL': seg('uaL', 0.034, 0.026, SK), 'uaR': seg('uaR', 0.034, 0.026, SK),
                 'faL': seg('faL', 0.027, 0.02, SK), 'faR': seg('faR', 0.027, 0.02, SK),
                 'thL': seg('thL', 0.05, 0.034, SK), 'thR': seg('thR', 0.05, 0.034, SK),
                 'shL': seg('shL', 0.034, 0.024, SK), 'shR': seg('shR', 0.034, 0.024, SK),
                 'neck': seg('neck', 0.04, 0.034, SK)}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(r, 12, 8), M, parent=G, smooth=True, ink=0.004)
                  for k, r, M in (('elL', 0.034, SK), ('elR', 0.034, SK), ('knL', 0.045, SK), ('knR', 0.045, SK))}
    for sd in 'LR':   # ball joints so the limbs always meet the body: shoulder, hip, wrist
        D['knobs']['so' + sd] = _o(f'{name}_so{sd}', g_sphere(0.04, 12, 8), SK, parent=G, smooth=True, ink=0.004)
        D['knobs']['hp' + sd] = _o(f'{name}_hp{sd}', g_sphere(0.055, 12, 8), SK, parent=G, smooth=True, ink=0.004)
        D['knobs']['wr' + sd] = _o(f'{name}_wj{sd}', g_sphere(0.026, 10, 8), SK, parent=G, smooth=True, ink=0.003)
    for sd in 'LR': D['knobs']['cf' + sd] = _o(f'{name}_cf{sd}', g_cyl(0.001, 0.001, 0.001, 6), SKd, parent=G, ink=0)
    # torso: narrow, starved; ribs in rows, a sunken belly and knobbly spine
    D['chest'] = grp(name + '_chest', parent=G)
    _o(name + '_torso', _ell(1.0, (0.13, 0.28, 0.085)), SK, parent=D['chest'], smooth=True, ink=0.006)
    for i in range(4):
        y = 0.16 - i * 0.06; w = 0.128 - abs(i - 1.5) * 0.008
        for sx in (-1, 1):
            _o(f'{name}_rib{i}{sx}', _ell(1.0, (w * 0.45, 0.006, 0.045)), SKd, loc=(sx * w * 0.42, y, 0.06), rot=(0, sx * 0.55, sx * -0.25), parent=D['chest'], smooth=True, ink=0)
    for i in range(9):
        _o(f'{name}_vert{i}', g_sphere(0.018, 8, 6), SKd, loc=(0, 0.25 - i * 0.06, -0.085), parent=D['chest'], smooth=True, ink=0.002)
    for sx in (-1, 1):
        _o(f'{name}_blade{sx}', _ell(1.0, (0.05, 0.07, 0.015)), SKd, loc=(sx * 0.07, 0.16, -0.075), rot=(0, sx * 0.3, sx * 0.2), parent=D['chest'], smooth=True, ink=0.003)
        _o(f'{name}_shoulder{sx}', _ell(1.0, (0.034, 0.03, 0.034)), SK, loc=(sx * 0.14, 0.245, 0), parent=D['chest'], smooth=True, ink=0.004)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.1, 0.075, 0.07)), SK, parent=G, smooth=True, ink=0.005)
    D['belt'] = _o(name + '_belt', g_cyl(0.07, 0.085, 0.06, 16), SK, parent=G, smooth=True, ink=0.003)
    # head: bald egg, big black eyes, nose slits, thin mouth of needle teeth (closed line until set_rake_mouth opens it)
    D['head'] = grp(name + '_head', parent=G)
    D['face'] = grp(name + '_faceg', parent=D['head'])
    _o(name + '_skull', _ell(1.0, (0.095, 0.135, 0.105)), SK, loc=(0, 0.02, -0.01), parent=D['face'], smooth=True, ink=0.006)
    _o(name + '_jaw', _ell(1.0, (0.068, 0.045, 0.06)), SK, loc=(0, -0.075, 0.0), parent=D['face'], smooth=True, ink=0.004)
    def surf(x, y): return max(0.02, 0.108 * math.sqrt(max(0.0, 1 - (x / 0.096) ** 2 - ((y - 0.02) / 0.14) ** 2)))
    for sx in (-1, 1):
        ex, ey = sx * 0.04, 0.012; ez = surf(ex, ey)
        e = _o(f'{name}_eye{sx}', _ell(1.0, (0.036, 0.024, 0.014)), EYE, loc=(ex, ey, ez - 0.004), rot=(0, sx * 0.35, sx * 0.42), parent=D['face'], smooth=True, ink=0.002)
        _o(f'{name}_glint{sx}', g_sphere(0.0055, 8, 6), GLINT, loc=(ex - 0.008, ey + 0.01, ez + 0.008), parent=D['face'], ink=0)
        _o(f'{name}_brow{sx}', _ell(1.0, (0.038, 0.009, 0.014)), SKs, loc=(ex - sx * 0.004, ey + 0.022, ez + 0.0), rot=(0, sx * 0.3, sx * 0.55), parent=D['face'], smooth=True, ink=0.002)
        _o(f'{name}_nost{sx}', _ell(1.0, (0.003, 0.011, 0.003)), DARK, loc=(sx * 0.007, -0.03, surf(0, -0.03) + 0.002), parent=D['face'], ink=0)
        _o(f'{name}_cheek{sx}', _ell(1.0, (0.02, 0.03, 0.01)), SKd, loc=(sx * 0.06, -0.045, surf(sx * 0.06, -0.045) - 0.008), parent=D['face'], smooth=True, ink=0)
    D['mouthg'] = grp(name + '_mouthg', parent=D['face'])
    N = 20; D['mouth_n'] = N
    def mouth_bm(open_):
        top = []; bot = []
        for k in range(N + 1):
            u = -1 + 2 * k / N; x = u * 0.062; yt = -0.062 + 0.014 * u * u; yb = yt - 0.003 - open_ * 0.04 * (1 - u * u) ** 0.8
            top.append((x, yt)); bot.append((x, yb))
        bm_ = bmesh.new(); vt = [bm_.verts.new((x, y, surf(x, y) + 0.0015)) for x, y in top]; vb = [bm_.verts.new((x, y, surf(x, y) + 0.0015)) for x, y in bot]
        for k in range(N): bm_.faces.new((vt[k], vt[k + 1], vb[k + 1], vb[k]))
        return bm_, top, bot
    D['mouths'] = []
    for j, op in enumerate((0.0, 1.0)):
        g_ = grp(f'{name}_mo{j}', parent=D['mouthg']); bm_, top, bot = mouth_bm(op)
        _o(f'{name}_mouth{j}', bm_, GUM if op > 0 else DARK, parent=g_, ink=0.002)
        if op > 0:
            for k in range(1, N):
                x, yt = top[k]; _, yb = bot[k]; gap = yt - yb
                if gap < 0.006: continue
                h = min(0.017, gap * 0.5)
                _o(f'{name}_tu{k}', g_cone(0.0028, h, 5), TEETH, loc=(x, yt - h / 2, surf(x, yt) + 0.0008), rot=(math.pi, 0, 0), parent=g_, smooth=True, ink=0)
                _o(f'{name}_tl{k}', g_cone(0.0026, h * 0.8, 5), TEETH, loc=(x, yb + h * 0.4, surf(x, yb) + 0.0008), parent=g_, smooth=True, ink=0)
        D['mouths'].append(g_)
    for sx in (-1, 1): _o(f'{name}_ear{sx}', _ell(1.0, (0.01, 0.028, 0.018)), SKd, loc=(sx * 0.094, 0.01, -0.01), parent=D['head'], smooth=True, ink=0.003)
    D['mask'] = grp(name + '_maskg', parent=D['head']); D['strap'] = D['mask']; D['maskd'] = D['mask']
    D['faceF'] = grp(name + '_faceF', loc=(0, 0, 0.12), parent=D['head'])
    D['shp'] = {sd: grp(f'{name}_shp{sd}', parent=G) for sd in 'LR'}
    # hands: narrow palm, three very long rake-tine fingers + short thumb, each ending in a long hooked claw
    D['hand'] = {}; D['fingers'] = {}
    for sd in ('L', 'R'):
        w = grp(f'{name}_wr{sd}', parent=G); D['hand'][sd] = w; sx = -1 if sd == 'L' else 1; D['fingers'][sd] = []
        _o(f'{name}_palm{sd}', _ell(1.0, (0.03, 0.045, 0.016)), SK, loc=(0, -0.04, 0), parent=w, smooth=True, ink=0.003)
        for j, dx in enumerate((-0.02, 0.0, 0.02)):
            L = 0.24 if j == 1 else 0.21
            fg = grp(f'{name}_fg{sd}{j}', loc=(dx, -0.08, 0.0), parent=w); D['fingers'][sd].append(fg)
            _o(f'{name}_fng{sd}{j}', g_cyl(0.0045, 0.0075, L, 8), SK, loc=(0, -L / 2, 0), parent=fg, smooth=True, ink=0.002)
            for kk in (0.33, 0.66): _o(f'{name}_kn{sd}{j}{kk}', g_sphere(0.0075, 8, 6), SK, loc=(0, -L * kk, 0), parent=fg, smooth=True, ink=0)
            _o(f'{name}_clw{sd}{j}', g_cone(0.006, 0.075, 6), CLAW, loc=(0, -L - 0.03, 0.014), rot=(math.pi + 0.45, 0, 0), parent=fg, smooth=True, ink=0)
        _o(f'{name}_thb{sd}', g_cyl(0.005, 0.008, 0.07, 8), SK, loc=(-sx * 0.03, -0.055, 0.018), rot=(0.3, 0, sx * 0.6), parent=w, smooth=True, ink=0.002)
    D['foot'] = {}
    for sd in ('L', 'R'):   # long bony feet with clawed toes
        f_ = _o(f'{name}_ft{sd}', _ell(1.0, (0.032, 0.022, 0.11)), SK, parent=G, smooth=True, ink=0.004); D['foot'][sd] = f_
        for j in range(3): _o(f'{name}_toe{sd}{j}', g_cone(0.006, 0.04, 5), CLAW, loc=((j - 1) * 0.016, -0.01, 0.12), rot=(1.7, 0, 0), parent=f_, smooth=True, ink=0)
    D['mach'] = grp(name + '_nomach', parent=D['hand']['R'])
    D['blade'] = _o(name + '_noblade', g_sphere(0.001, 4, 3), DARK, parent=D['mach'], ink=0)
    D['blood'] = _o(name + '_nobld', g_sphere(0.001, 4, 3), DARK, parent=D['mach'], ink=0)
    D['blade'].hide_render = True; D['blood'].hide_render = True
    GSH = mat_toon('#4a0606', 0.9, 0.05, emit='#5a0808', emit_s=0.25); GSC = mat_toon('#c01818', 0.4, 0.2, emit='#d01a1a', emit_s=0.6)
    D['cuts'] = []
    for k, (y_, rz) in enumerate(((0.1, 0.5), (-0.02, -0.4), (-0.13, 0.3))):
        cg = grp(f'{name}_cut{k}', (0, y_, 0.085), parent=D['chest']); cg.rotation_euler = (0, 0, rz)
        _o(f'{name}_cutd{k}', _ell(1.0, (0.11, 0.011, 0.012)), GSH, parent=cg, smooth=True, ink=0.002)
        _o(f'{name}_cutr{k}', _ell(1.0, (0.1, 0.006, 0.01)), GSC, loc=(0, 0, 0.006), parent=cg, smooth=True, ink=0)
        D['cuts'].append(cg)
    set_rake_cuts(D, 0); set_rake_mouth(D, 0); set_rake_fingers(D, 0)
    return D
def set_rake_mouth(D, op=0.0):
    for j, g_ in enumerate(D['mouths']):
        for o_ in g_.children_recursive: o_.hide_render = (j == 1) != (op >= 0.5)
def set_rake_cuts(D, n=0):
    for k, cg in enumerate(D['cuts']):
        for o_ in cg.children: o_.hide_render = k >= n
def set_rake_fingers(D, broken=0.0, curl=0.0):
    # curl > 0 hooks the fingers forward (grab); broken 0..1 bends them back past straight (snapped), one finger at a time
    for sd in 'LR':
        for j, fg in enumerate(D['fingers'][sd]):
            b = max(0.0, min(1.0, broken * 3 - j)) if sd == 'R' else 0.0
            fg.rotation_euler = (-0.35 * curl + 1.6 * b, 0, (j - 1) * 0.12 * (1 + curl))
