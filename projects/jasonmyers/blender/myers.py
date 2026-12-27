# Jason vs Michael Myers cast, locked house look (flat white heads, dot eyes + thick angled brows, small hands, tailored costumes).
# make_michael(name): tall (~1.95 m) slasher in a dark navy mechanic's coverall (collar, zip, chest pocket, rolled cuffs), black work
#   boots, the blank white mask (flat white head, black almond eye holes, flat thin mouth, no brows) with messy brown hair, and a big
#   kitchen knife. Same keys as make_jason so pose_jason() drives it.
#   set_michael_face(D, mode) 'blank' | 'tilt' (same mask, the driver tilts the head) ; set_michael_mask(D, on) (mask-off -> only the
#   floating mask prop is used at the end) ; michael_knife(D, on, blood)
# make_kid(name, costume): ~1.1 m trick-or-treater built on make_chara proportions. costume: 'ghost' | 'pumpkin' | 'witch' | 'skeleton' | 'hero'
#   every kid holds a jack-o'-lantern candy pail in the left hand (D['pail']). Faces: 'calm' (black dot eyes) | 'afraid' | 'grin' (happy).
# make_trike(name): red tricycle; seat at y 0.42. Spin wheels with trike_roll(T, dist).
KID_SC = (0.66, 0.64, 0.66)
def make_michael(name='michael'):
    D = {'name': name, 'shw': 0.27, 'arm': 0.42, 'hipw': 0.12, 'neck_end': (0, -0.12, -0.02)}
    G = grp(name); D['G'] = G; G.scale = (0.95, 0.96, 0.95)
    CO = mat_toon('#2f3a4c', 0.95, 0.03); COd = mat_toon('#222a38', 0.95, 0.03); COl = mat_toon('#3c4a60', 0.95, 0.03)
    SK = mat_toon('#efe9de', 0.9, 0.03, emit='#efe9de', emit_s=0.3)
    MASK = mat_toon('#f6f4f0', 0.9, 0.03, emit='#f6f4f0', emit_s=0.55)
    HAIR = mat_toon('#5b4630', 0.85, 0.05); HAIRd = mat_toon('#3e2e1e', 0.85, 0.05)
    BO = mat_toon('#16151a', 0.7, 0.15); INK = mat_toon('#0c0c10', 0.6, 0.1); ZIP = mat_toon('#9aa0a8', 0.3, 0.6, emit='#9aa0a8', emit_s=0.2)
    seg = lambda k, r0, r1, M: _seg(f'{name}_{k}', r0, r1, M, G)
    D['segs'] = {'uaL': seg('uaL', 0.078, 0.07, CO), 'uaR': seg('uaR', 0.078, 0.07, CO),
                 'faL': seg('faL', 0.066, 0.056, CO), 'faR': seg('faR', 0.066, 0.056, CO),
                 'thL': seg('thL', 0.1, 0.085, CO), 'thR': seg('thR', 0.1, 0.085, CO),
                 'shL': seg('shL', 0.085, 0.078, CO), 'shR': seg('shR', 0.085, 0.078, CO),
                 'neck': seg('neck', 0.07, 0.066, MASK)}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(r, 12, 8), CO, parent=G, smooth=True, ink=0.008)
                  for k, r in (('elL', 0.072), ('elR', 0.072), ('knL', 0.09), ('knR', 0.09))}
    for sd in 'LR':
        D['knobs']['cf' + sd] = _o(f'{name}_cf{sd}', g_cyl(0.07, 0.07, 0.05, 14), COd, parent=G, smooth=True, ink=0.006)   # wrist cuff (placed by pose)
    D['chest'] = grp(name + '_chest', parent=G)
    tw = (0.24, 0.34, 0.165)
    _o(name + '_torso', _ell(1.0, tw), CO, parent=D['chest'], smooth=True, ink=0.009)
    _o(name + '_zip', g_box(0.016, 0.5, 0.012), ZIP, loc=(0, -0.02, tw[2] - 0.004), parent=D['chest'], ink=0)
    _o(name + '_placket', g_box(0.05, 0.52, 0.01), COd, loc=(0, -0.02, tw[2] - 0.012), parent=D['chest'], ink=0.002)
    _o(name + '_pocket', g_box(0.09, 0.09, 0.012), COd, loc=(-0.11, 0.1, tw[2] - 0.035), rot=(0, -0.5, 0), parent=D['chest'], ink=0.003)
    _o(name + '_pen', g_cyl(0.006, 0.006, 0.05, 6), ZIP, loc=(-0.13, 0.15, tw[2] - 0.028), parent=D['chest'], ink=0)
    for sx in (-1, 1):
        _o(f'{name}_collar{sx}', g_box(0.11, 0.012, 0.075), COl, loc=(sx * 0.055, 0.31, 0.09), rot=(0.9, 0, sx * 0.35), parent=D['chest'], ink=0.004)
        _o(f'{name}_shoulder{sx}', _ell(1.0, (0.1, 0.09, 0.11)), CO, loc=(sx * 0.22, 0.21, 0), parent=D['chest'], smooth=True, ink=0.008)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.22, 0.14, 0.15)), CO, parent=G, smooth=True, ink=0.009)
    D['belt'] = _o(name + '_belt', g_cyl(0.2, 0.2, 0.05, 24), COd, parent=G, smooth=True, ink=0.005)
    # head: the blank white mask (flat white, drawn face) with a mop of messy brown hair
    D['head'] = grp(name + '_head', parent=G); D['head'].scale = (1.2, 1.2, 1.2)
    D['face'] = grp(name + '_faceg', parent=D['head'])
    hs = (0.122, 0.158, 0.13)
    _o(name + '_skull', _ell(1.0, hs), MASK, parent=D['face'], smooth=True, ink=0.009)
    cap = _ell(1.0, (0.134, 0.15, 0.142))
    bmesh.ops.delete(cap, geom=[v_ for v_ in cap.verts if (v_.co.z > 0.03 and v_.co.y < 0.09) or v_.co.y < -0.06], context='VERTS')
    _o(name + '_hair', cap, HAIR, loc=(0, 0.035, -0.012), parent=D['face'], smooth=True, ink=0.007)
    R_ = random.Random(31)
    for k in range(9):   # messy flat locks lying on the cap (no lumps sticking up)
        a = R_.uniform(1.15, 2.9) * (1 if k % 2 else -1); yy = R_.uniform(0.05, 0.15)   # sides/back only: nothing on the face
        rr = 0.128 * math.sqrt(max(0.05, 1 - ((yy - 0.035) / 0.15) ** 2))
        _o(f'{name}_tuft{k}', _ell(1.0, (0.03, 0.014, 0.04)), HAIR if k % 3 else HAIRd,
           loc=(rr * math.sin(a), yy + 0.035, -0.012 + rr * math.cos(a) * (0.6 if math.cos(a) > 0 else 1)), rot=(R_.uniform(-0.4, 0.4), a, R_.uniform(-0.3, 0.3)), parent=D['face'], smooth=True, ink=0.003)
    for sx in (-1, 0.25, 1):   # fringe strands over the forehead
        _o(f'{name}_fr{sx}', _ell(1.0, (0.03, 0.04, 0.012)), HAIR, loc=(sx * 0.05, 0.125, 0.085), rot=(-0.75, 0, sx * 0.35), parent=D['face'], smooth=True, ink=0.003)
    def _zs(x, y): return hs[2] * math.sqrt(max(0.0, 1 - (x / hs[0]) ** 2 - (y / hs[1]) ** 2))
    def conform(nm, pts, M, off):
        bm_ = bmesh.new(); cx = sum(p_[0] for p_ in pts) / len(pts); cy = sum(p_[1] for p_ in pts) / len(pts); ring = []
        for f_ in (0.5, 1.0): ring.append([bm_.verts.new((cx + (x - cx) * f_, cy + (y - cy) * f_, _zs(cx + (x - cx) * f_, cy + (y - cy) * f_) + off)) for x, y in pts])
        c_ = bm_.verts.new((cx, cy, _zs(cx, cy) + off)); n_ = len(pts)
        for i in range(n_):
            j = (i + 1) % n_; bm_.faces.new((c_, ring[0][i], ring[0][j])); bm_.faces.new((ring[0][i], ring[1][i], ring[1][j], ring[0][j]))
        return _o(nm, bm_, M, parent=D['face'], ink=0)
    D['eyes'] = []
    for sx in (-1, 1):   # black almond eye holes, slightly drooped at the outer corner; a tiny glint deep inside
        pts = [(sx * (0.046 + 0.03 * math.cos(2 * math.pi * k / 20)), 0.03 + 0.014 * math.sin(2 * math.pi * k / 20) - 0.006 * (math.cos(2 * math.pi * k / 20))) for k in range(20)]
        D['eyes'].append(conform(f'{name}_hole{sx}', pts, INK, 0.003))
        _o(f'{name}_glint{sx}', g_sphere(0.0045, 6, 5), mat_emit('#ffffff', 1.4), loc=(sx * 0.046, 0.032, _zs(sx * 0.046, 0.032) + 0.006), parent=D['face'], ink=0)
    D['brows'] = []
    _o(name + '_nose', _ell(1.0, (0.012, 0.03, 0.014)), MASK, loc=(0, -0.01, hs[2] - 0.004), parent=D['face'], smooth=True, ink=0.002)
    D['mouth'] = conform(name + '_mouth', [(-0.032 + 0.064 * k / 10, -0.072 + 0.002 * math.sin(math.pi * k / 10)) for k in range(11)] + [(0.032 - 0.064 * k / 10, -0.078) for k in range(1, 10)], INK, 0.003)
    D['mask'] = grp(name + '_maskg', parent=D['head']); D['strap'] = D['mask']; D['maskd'] = D['mask']
    D['faceF'] = grp(name + '_faceF', loc=(0, 0, 0.18), parent=D['head'])
    D['shp'] = {sd: grp(f'{name}_shp{sd}', parent=G) for sd in 'LR'}
    D['hand'] = {}
    for sd in ('L', 'R'):
        w = grp(f'{name}_wr{sd}', parent=G); D['hand'][sd] = w; sx = -1 if sd == 'L' else 1
        _o(f'{name}_fist{sd}', _ell(1.0, (0.052, 0.06, 0.048)), SK, loc=(0, -0.06, 0), parent=w, smooth=True, ink=0.005)
        _o(f'{name}_thumb{sd}', _ell(1.0, (0.017, 0.032, 0.017)), SK, loc=(-sx * 0.042, -0.052, 0.022), parent=w, smooth=True, ink=0.003)
    D['foot'] = {}
    for sd in ('L', 'R'):
        f_ = _o(f'{name}_bt{sd}', _ell(1.0, (0.08, 0.06, 0.155)), BO, parent=G, smooth=True, ink=0.006); D['foot'][sd] = f_
        _o(f'{name}_lace{sd}', g_box(0.06, 0.01, 0.06), mat_toon('#3a3630', 0.9, 0.03), loc=(0, 0.045, 0.04), parent=f_, ink=0)
    D['mach'] = grp(name + '_mach', loc=(0, -0.06, 0), parent=D['hand']['R'])
    D['blade'] = _real_knife(name + '_knife', D['mach'], mat_toon('#c3c9d0', 0.25, 0.7, emit='#c3c9d0', emit_s=0.3), mat_toon('#2a1a12', 0.85, 0.05))
    D['blade'].scale = (1.35, 1.35, 1.35)
    D['blood'] = _o(name + '_kbld', _ell(1.0, (0.012, 0.04, 0.1)), mat_toon('#8a1018', 0.5, 0.15, emit='#7a0a10', emit_s=0.2), loc=(0, 0.03, 0.38), parent=D['mach'], smooth=True, ink=0)
    D['blood'].hide_render = True
    return D
def michael_knife(D, on=1, blood=0):
    for o_ in [D['blade']] + list(D['blade'].children_recursive): o_.hide_render = not on
    D['blood'].hide_render = not (on and blood)
def make_kid(name, costume='ghost'):
    D = make_chara(name); G = D['G']; G.scale = KID_SC
    D['run_rate'] = 13.5; D['run_stride'] = 0.36; D['hip_y'] = 1.07
    EYE = mat_toon('#141418', 0.5, 0.1)
    for e_ in D['eyes']: e_.data.materials.clear(); e_.data.materials.append(EYE)
    set_chara_knife(D, 0)
    PAL = {'ghost': ('#ecebf2', '#cfcfdc', '#7a6a8a'), 'pumpkin': ('#f08a24', '#c86a14', '#3a3a44'), 'witch': ('#3a2a52', '#2a1e3c', '#2a2430'),
           'skeleton': ('#1c1c22', '#101014', '#1c1c22'), 'hero': ('#2a5ad0', '#1e44a8', '#2a5ad0')}[costume]
    TOP = mat_toon(PAL[0], 0.95, 0.03); TOPd = mat_toon(PAL[1], 0.95, 0.03); LEG = mat_toon(PAL[2], 0.95, 0.03)
    def recolor(o_, M):
        if o_.type == 'MESH': o_.data.materials.clear(); o_.data.materials.append(M)
    for k in ('uaL', 'uaR', 'faL', 'faR'): recolor(D['segs'][k], TOP)
    for k in ('thL', 'thR', 'shL', 'shR'): recolor(D['segs'][k], LEG)
    for k in ('elL', 'elR', 'soL', 'soR'): recolor(D['knobs'][k], TOP)
    for k in ('knL', 'knR', 'hpL', 'hpR'): recolor(D['knobs'][k], LEG)
    for k in ('wrL', 'wrR'): recolor(D['knobs'][k], TOPd)
    for o_ in D['chest'].children:
        recolor(o_, TOPd if o_.name.startswith((name + '_hem', name + '_collar')) else TOP)
        if o_.name.startswith(name + '_stripe'): o_.hide_render = True
    recolor(D['pelvis'], LEG); recolor(D['belt'], TOPd)
    D['costume'] = costume; D['extra'] = []
    hairc = {'ghost': '#6a4426', 'pumpkin': '#2a1e16', 'witch': '#c0742a', 'skeleton': '#1e1612', 'hero': '#e0b040'}[costume]
    for o_ in D['face'].children:
        if o_.name.startswith((name + '_bob', name + '_fringe', name + '_tip')): recolor(o_, mat_toon(hairc, 0.85, 0.05))
    X = lambda o_: D['extra'].append(o_) or o_
    if costume == 'ghost':   # a bedsheet over everything: bell shape, two cut-out eyes, ragged hem; head + hair hidden under it
        for o_ in D['head'].children_recursive: o_.hide_render = True
        SHEET = mat_toon('#f4f3f8', 0.95, 0.03, emit='#f4f3f8', emit_s=0.35)
        bm_ = bmesh.new(); prof = [(0.0, 0.78), (0.1, 0.77), (0.16, 0.72), (0.19, 0.62), (0.2, 0.5), (0.24, 0.2), (0.3, -0.12), (0.34, -0.34)]
        rings = []
        for r, y in prof:
            rings.append([bm_.verts.new((r * math.cos(2 * math.pi * k / 24), y + (0.03 * math.sin(k * 2.1) if y < -0.3 else 0), r * math.sin(2 * math.pi * k / 24))) for k in range(24)])
        for a, b in zip(rings, rings[1:]):
            for k in range(24): j = (k + 1) % 24; bm_.faces.new((a[k], a[j], b[j], b[k]))
        D['sheet'] = X(_o(name + '_sheet', bm_, SHEET, parent=D['chest'], smooth=True, ink=0.008))
        for sx in (-1, 1):
            X(_o(f'{name}_seye{sx}', _ell(1.0, (0.035, 0.045, 0.01)), mat_toon('#101014', 0.6, 0.1), loc=(sx * 0.07, 0.6, 0.175), rot=(-0.25, sx * 0.35, 0), parent=D['chest'], smooth=True, ink=0))
        for k in ('uaL', 'uaR', 'faL', 'faR', 'neck'): D['segs'][k].hide_render = True
        for k in ('elL', 'elR', 'soL', 'soR', 'wrL', 'wrR'): D['knobs'][k].hide_render = True
        D['hidden_parts'] = ['uaL', 'uaR', 'faL', 'faR', 'neck']
    if costume == 'pumpkin':   # round orange pumpkin suit with ribs, a carved face, and a green stem cap
        for o_ in D['chest'].children: o_.hide_render = True
        PK = mat_toon('#f28a1e', 0.9, 0.03, emit='#f28a1e', emit_s=0.15); PKd = mat_toon('#cc6610', 0.9, 0.03)
        X(_o(name + '_pk', _ell(1.0, (0.27, 0.27, 0.25)), PK, loc=(0, -0.02, 0), parent=D['chest'], smooth=True, ink=0.008))
        for k in range(8):
            a = k * math.pi / 4; X(_o(f'{name}_rib{k}', _ell(1.0, (0.012, 0.25, 0.012)), PKd, loc=(0.262 * math.sin(a), -0.02, 0.242 * math.cos(a)), parent=D['chest'], ink=0))
        BL = mat_toon('#1a1008', 0.7, 0.1)
        for sx in (-1, 1): X(_o(f'{name}_pke{sx}', g_cyl(0.05, 0.05, 0.01, 3), BL, loc=(sx * 0.08, 0.06, 0.245), rot=(math.pi / 2, 0, 0), parent=D['chest'], ink=0))
        X(_o(name + '_pkm', _ell(1.0, (0.13, 0.03, 0.01)), BL, loc=(0, -0.07, 0.245), parent=D['chest'], ink=0))
        X(_o(name + '_cap', g_cyl(0.07, 0.11, 0.04, 14), mat_toon('#3e8a34', 0.9, 0.03), loc=(0, 0.155, -0.005), parent=D['head'], smooth=True, ink=0.004))
        X(_o(name + '_stem', g_cyl(0.018, 0.024, 0.07, 8), mat_toon('#4e7a2a', 0.9, 0.03), loc=(0, 0.2, -0.005), rot=(0, 0, 0.25), parent=D['head'], ink=0.003))
    if costume == 'witch':   # purple dress flaring out + a tall black pointed hat with a wide brim
        X(_o(name + '_dress', g_cyl(0.3, 0.2, 0.36, 20), TOP, loc=(0, -0.34, 0), parent=D['chest'], smooth=True, ink=0.007))
        HAT = mat_toon('#1c1626', 0.85, 0.05)
        X(_o(name + '_brim', g_cyl(0.25, 0.25, 0.015, 24), HAT, loc=(0, 0.11, 0.0), rot=(-0.12, 0, 0), parent=D['head'], smooth=True, ink=0.005))
        X(_o(name + '_cone', g_cyl(0.0, 0.13, 0.36, 20), HAT, loc=(0, 0.29, -0.03), rot=(-0.3, 0, 0.12), parent=D['head'], smooth=True, ink=0.006))
        X(_o(name + '_band', g_cyl(0.135, 0.135, 0.03, 20), mat_toon('#8a3ac8', 0.85, 0.05), loc=(0, 0.13, -0.004), rot=(-0.12, 0, 0), parent=D['head'], smooth=True, ink=0.003))
    if costume == 'skeleton':   # black suit with white bones painted on: ribs, spine, arm/leg bones
        BONE = mat_toon('#f0ecdf', 0.9, 0.03, emit='#f0ecdf', emit_s=0.4)
        for k in range(4):
            X(_o(f'{name}_rb{k}', g_box(0.24 - 0.03 * k, 0.022, 0.01), BONE, loc=(0, 0.17 - 0.07 * k, 0.142), parent=D['chest'], ink=0))
        X(_o(name + '_sp', g_box(0.025, 0.36, 0.01), BONE, loc=(0, 0.0, 0.147), parent=D['chest'], ink=0))
        D['bones'] = {k: X(_seg(f'{name}_bn{k}', 0.022, 0.02, BONE, G)) for k in ('thL', 'thR', 'shL', 'shR', 'uaL', 'uaR', 'faL', 'faR')}
    if costume == 'hero':   # blue suit, red cape, yellow chest star, red domino mask
        RED = mat_toon('#d0282c', 0.9, 0.03)
        X(_o(name + '_cape', g_box(0.34, 0.5, 0.012), RED, loc=(0, -0.05, -0.17), rot=(0.12, 0, 0), parent=D['chest'], ink=0.005))
        X(_o(name + '_star', g_cyl(0.06, 0.06, 0.01, 5), mat_toon('#f2c83a', 0.8, 0.03, emit='#f2c83a', emit_s=0.3), loc=(0, 0.08, 0.15), rot=(math.pi / 2, 0, 0), parent=D['chest'], ink=0.002))
        X(_o(name + '_dom', _ell(1.0, (0.1, 0.022, 0.02)), RED, loc=(0, 0.024, 0.117), parent=D['face'], smooth=True, ink=0.002))
    # jack-o'-lantern candy pail in the left fist (handle up)
    P = grp(name + '_pail', loc=(0, -0.1, 0), parent=D['hand']['L']); D['pail'] = P
    PO = mat_toon('#f08420', 0.85, 0.05, emit='#f08420', emit_s=0.25)
    _o(name + '_pb', _ell(1.0, (0.09, 0.075, 0.09)), PO, loc=(0, -0.08, 0), parent=P, smooth=True, ink=0.005)
    for sx in (-1, 1): _o(f'{name}_pe{sx}', g_cyl(0.018, 0.018, 0.006, 3), mat_toon('#1a1008', 0.7, 0.1), loc=(sx * 0.03, -0.06, 0.088), rot=(math.pi / 2, 0, 0), parent=P, ink=0)
    _o(name + '_pm', _ell(1.0, (0.045, 0.012, 0.006)), mat_toon('#1a1008', 0.7, 0.1), loc=(0, -0.1, 0.087), parent=P, ink=0)
    _o(name + '_ph', g_torus(0.07, 0.006, 16, 6), mat_toon('#222222', 0.7, 0.1), loc=(0, 0.0, 0), rot=(0, 0, math.pi / 2), parent=P, ink=0)
    CAND = [mat_toon(c, 0.6, 0.2) for c in ('#e83a6a', '#f2d23a', '#4ac0e8', '#8ae84a')]
    for k in range(5): _o(f'{name}_cd{k}', g_sphere(0.018, 6, 5), CAND[k % 4], loc=(-0.04 + 0.02 * k, -0.01, 0.02 * math.sin(k * 2.3)), parent=P, ink=0)
    return D
def kid_after_pose(D):
    """pose_jason() un-hides every part each frame: re-apply the costume hides here, and lay the skeleton bones on the limbs."""
    nm = D['name']; c = D.get('costume')
    for o_ in [D['blade']] + list(D['blade'].children_recursive): o_.hide_render = True
    for o_ in D['chest'].children:
        if o_.name.startswith(nm + '_stripe'): o_.hide_render = True
    if c == 'ghost':
        for o_ in D['head'].children_recursive: o_.hide_render = True
        for k in ('uaL', 'uaR', 'faL', 'faR', 'neck'): D['segs'][k].hide_render = True
        for k in ('elL', 'elR', 'soL', 'soR', 'wrL', 'wrR'): D['knobs'][k].hide_render = True
        for sd in 'LR':
            for o_ in D['hand'][sd].children:
                if o_.type == 'MESH': o_.hide_render = True
    if c == 'pumpkin':
        ex = set(id(o_) for o_ in D['extra'])
        for o_ in D['chest'].children: o_.hide_render = id(o_) not in ex
    if c == 'skeleton':
        for k, b in D['bones'].items():
            s_ = D['segs'][k]; b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = s_.rotation_quaternion
            b.location = s_.location + s_.rotation_quaternion @ Vector((0, 0, 0.045)); b.scale = (1, s_.scale[1] * 0.92, 1)
    face = D.get('face_mode', 'calm')
    if c != 'ghost': set_chara_face(D, face)
def set_kid_face(D, mode='calm'):
    if D.get('costume') == 'ghost': return
    set_chara_face(D, 'calm' if mode == 'grin' else mode)
    for sx, b in zip((-1, 1), D['brows']): b.rotation_euler = (0, 0, sx * (0.15 if mode == 'calm' else -0.45 if mode == 'afraid' else -0.1))
def make_trike(name='trike'):
    T = {'G': grp(name)}; G = T['G']
    RED = mat_toon('#d8262a', 0.6, 0.25); BLK = mat_toon('#16161a', 0.8, 0.1); CHR = mat_toon('#c8ccd2', 0.25, 0.7, emit='#c8ccd2', emit_s=0.2)
    T['front'] = grp(name + '_fw', loc=(0, 0.2, 0.32), parent=G)
    _o(name + '_fwt', g_cyl(0.2, 0.2, 0.05, 24), BLK, rot=(0, 0, math.pi / 2), parent=T['front'], smooth=True, ink=0.004)
    _o(name + '_fwh', g_cyl(0.06, 0.06, 0.07, 12), CHR, rot=(0, 0, math.pi / 2), parent=T['front'], ink=0.002)
    for k in range(4): _o(f'{name}_sp{k}', g_box(0.01, 0.34, 0.01), CHR, rot=(k * math.pi / 4, 0, 0), parent=T['front'], ink=0)
    for sx in (-1, 1): _o(f'{name}_ped{sx}', g_box(0.08, 0.015, 0.04), BLK, loc=(sx * 0.09, -0.08, 0), parent=T['front'], ink=0.002)
    T['back'] = []
    for sx in (-1, 1):
        w = grp(f'{name}_bw{sx}', loc=(sx * 0.2, 0.12, -0.22), parent=G); T['back'].append(w)
        _o(f'{name}_bwt{sx}', g_cyl(0.12, 0.12, 0.04, 20), BLK, rot=(0, 0, math.pi / 2), parent=w, smooth=True, ink=0.004)
        _o(f'{name}_bwh{sx}', g_cyl(0.04, 0.04, 0.05, 10), CHR, rot=(0, 0, math.pi / 2), parent=w, ink=0.002)
    _o(name + '_axle', g_cyl(0.015, 0.015, 0.42, 8), RED, loc=(0, 0.12, -0.22), rot=(0, 0, math.pi / 2), parent=G, ink=0.002)
    _o(name + '_frame', g_cyl(0.025, 0.025, 0.62, 10), RED, loc=(0, 0.3, 0.05), rot=(math.radians(76), 0, 0), parent=G, ink=0.003)
    _o(name + '_fork', g_cyl(0.022, 0.022, 0.42, 10), RED, loc=(0, 0.46, 0.3), rot=(math.radians(-12), 0, 0), parent=G, ink=0.003)
    _o(name + '_seat', _ell(1.0, (0.09, 0.03, 0.11)), BLK, loc=(0, 0.42, -0.1), parent=G, smooth=True, ink=0.004)
    _o(name + '_bar', g_cyl(0.018, 0.018, 0.4, 8), CHR, loc=(0, 0.68, 0.26), rot=(0, 0, math.pi / 2), parent=G, ink=0.002)
    for sx in (-1, 1):
        _o(f'{name}_grip{sx}', g_cyl(0.024, 0.024, 0.07, 8), mat_toon('#f2f2f2', 0.8, 0.05), loc=(sx * 0.22, 0.68, 0.26), rot=(0, 0, math.pi / 2), parent=G, ink=0.002)
        _o(f'{name}_str{sx}', g_cyl(0.004, 0.0, 0.12, 4), mat_toon('#f2d23a', 0.8, 0.05), loc=(sx * 0.27, 0.66, 0.26), rot=(0, 0, sx * 1.2), parent=G, ink=0)
    return T
def trike_roll(T, dist):
    T['front'].rotation_euler = (dist / 0.2, 0, 0)
    for w in T['back']: w.rotation_euler = (dist / 0.12, 0, 0)
