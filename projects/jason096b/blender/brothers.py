# The three hillbilly brothers (original house-style designs): flat white lumpy heads, dot eyes + thick angled brows,
# tailored work clothes, small white mitten hands. Same dict keys as make_jason/make_toby, so pose_jason() drives them.
#   make_brother(name, kind)  kind: 'tf' Three Finger (lanky, trapper hat, overalls, bow + quiver, three-finger right hand)
#                                   'st' Saw-Tooth (big, bald, red flannel, jagged saw teeth, long axe)
#                                   'oe' One-Eye (short + hunched, beanie, one milky dead eye, giggle mouth, knife)
# set_bro_weapon(D, on) shows/hides the weapon ; set_bro_dead(D, k) shows wounds ; set_bro_brows(D, angry).
BRO_SC = {'tf': (0.95, 1.0, 0.95), 'st': (1.08, 1.0, 1.08), 'oe': (0.9, 0.86, 0.9)}
def _bro_knife(name, parent, STEEL, GRIP):
    g = grp(name, parent=parent)
    _o(name + '_grip', g_cyl(0.02, 0.022, 0.12, 10), GRIP, loc=(0, 0, 0.02), rot=(math.pi / 2, 0, 0), parent=g, smooth=True, ink=0.004)
    _o(name + '_guard', g_box(0.06, 0.012, 0.012), GRIP, loc=(0, 0, 0.085), parent=g, ink=0.003)
    bm_ = bmesh.new(); P_ = [(0, -0.018, 0.09), (0, -0.018, 0.27), (0, 0.0, 0.33), (0, 0.026, 0.24), (0, 0.022, 0.09)]
    vs = [bm_.verts.new((x - 0.005, y, z)) for x, y, z in P_] + [bm_.verts.new((x + 0.005, y, z)) for x, y, z in P_]
    n_ = len(P_); bm_.faces.new(vs[:n_]); bm_.faces.new(vs[n_:][::-1])
    for i in range(n_): j = (i + 1) % n_; bm_.faces.new((vs[i], vs[j], vs[n_ + j], vs[n_ + i]))
    _o(name + '_blade', bm_, STEEL, parent=g, ink=0.004)
    return g
def _bro_axe(name, parent, WOOD, STEEL, GRIP):
    """Long felling axe: handle along local +z from the fist (held near the end), big head at the far end, edge toward +y."""
    g = grp(name, parent=parent)
    _o(name + '_hdl', g_cyl(0.02, 0.024, 0.86, 10), WOOD, loc=(0, 0, 0.33), rot=(math.pi / 2, 0, 0), parent=g, smooth=True, ink=0.004)
    bm_ = bmesh.new(); P_ = [(0, -0.05, 0.68), (0, -0.05, 0.8), (0, 0.05, 0.79), (0, 0.17, 0.86), (0, 0.2, 0.74), (0, 0.17, 0.62), (0, 0.05, 0.69)]
    vs = [bm_.verts.new((x - 0.016, y, z)) for x, y, z in P_] + [bm_.verts.new((x + 0.016, y, z)) for x, y, z in P_]
    n_ = len(P_); bm_.faces.new(vs[:n_]); bm_.faces.new(vs[n_:][::-1])
    for i in range(n_): j = (i + 1) % n_; bm_.faces.new((vs[i], vs[j], vs[n_ + j], vs[n_ + i]))
    _o(name + '_head', bm_, STEEL, parent=g, ink=0.005)
    _o(name + '_edge', g_box(0.034, 0.008, 0.2), mat_toon('#eef2f5', 0.2, 0.7, emit='#eef2f5', emit_s=0.4), loc=(0, 0.195, 0.74), parent=g, ink=0)
    _o(name + '_rust', _ell(1.0, (0.018, 0.04, 0.03)), mat_toon('#7a3a1a', 0.9, 0.05), loc=(0, 0.02, 0.76), parent=g, smooth=True, ink=0)
    return g
def _bro_bow(name, parent, WOOD, GRIP):
    """Hunting bow held at the grip: limbs along local +-z curving back (-y), string straight on the -y side."""
    g = grp(name, parent=parent); N = 12
    pts = [(0, -0.16 * (abs(k / N * 2 - 1) ** 1.6) + 0.02, (k / N * 2 - 1) * 0.62) for k in range(N + 1)]
    for k in range(N):
        a, b = Vector(pts[k]), Vector(pts[k + 1]); m = (a + b) / 2; d = b - a; r = 0.022 - 0.012 * abs(k / N * 2 - 1 + 1 / N)
        o_ = _o(f'{name}_l{k}', g_cyl(r, r, d.length * 1.05, 8), WOOD, loc=tuple(m), parent=g, smooth=True, ink=0.003)
        o_.rotation_mode = 'QUATERNION'; o_.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()) @ Quaternion((0.7071, 0.7071, 0, 0))
    _o(name + '_grip', g_cyl(0.028, 0.028, 0.12, 10), GRIP, loc=(0, 0.02, 0), rot=(math.pi / 2, 0, 0), parent=g, smooth=True, ink=0.003)
    _o(name + '_str', g_cyl(0.003, 0.003, 1.2, 4), mat_toon('#e8e0c8', 0.8, 0.02), loc=(0, -0.14, 0), rot=(math.pi / 2, 0, 0), parent=g, ink=0)
    return g
def make_brother(name, kind):
    D = {'name': name, 'kind': kind, 'shw': 0.22 if kind != 'st' else 0.25, 'arm': 0.36, 'hang_y': 0.6, 'hipw': 0.1, 'pole_x': 0.4, 'neck_end': (0, -0.1, -0.02)}
    G = grp(name); D['G'] = G; G.scale = BRO_SC[kind]
    SK = mat_toon('#f4f1ea', 0.9, 0.03, emit='#f4f1ea', emit_s=0.35); SKd = mat_toon('#d8d2c6', 0.9, 0.03)
    LUMP = mat_toon('#e2b9a8', 0.9, 0.03, emit='#e2b9a8', emit_s=0.2); LUMP2 = mat_toon('#cfa48c', 0.9, 0.03)
    INK = mat_toon('#101012', 0.6, 0.1); DIRT = mat_toon('#5a4630', 0.95, 0.02)
    WOOD = mat_toon('#7a5030', 0.85, 0.05); STEEL = mat_toon('#9aa2aa', 0.3, 0.6, emit='#9aa2aa', emit_s=0.2); GRIP = mat_toon('#2a1c12', 0.9, 0.02)
    BLOODM = mat_toon('#8a1018', 0.5, 0.15, emit='#7a0a10', emit_s=0.2); TOOTH = mat_toon('#e9dfb0', 0.7, 0.05, emit='#e9dfb0', emit_s=0.2)
    SHOE = mat_toon('#3a2a1e', 0.85, 0.05); SOLE = mat_toon('#1e1610', 0.8, 0.05)
    if kind == 'tf':   # dirty long-sleeve undershirt + tan overalls
        SL = mat_toon('#c9b48e', 0.95, 0.03); SLd = mat_toon('#a08c68', 0.95, 0.03); TOP = mat_toon('#a07a3e', 0.95, 0.03); TOPd = mat_toon('#7a5a2a', 0.95, 0.03)
        PA = TOP; PAd = TOPd
    elif kind == 'st':  # red-black flannel, faded jeans
        SL = mat_toon('#b0322a', 0.95, 0.03); SLd = mat_toon('#7a221c', 0.95, 0.03); TOP = SL; TOPd = SLd
        PA = mat_toon('#3e4a62', 0.95, 0.03); PAd = mat_toon('#2c3548', 0.95, 0.03)
    else:              # olive field coat, brown work pants
        SL = mat_toon('#6e7a48', 0.95, 0.03); SLd = mat_toon('#4c5532', 0.95, 0.03); TOP = SL; TOPd = SLd
        PA = mat_toon('#5c4a36', 0.95, 0.03); PAd = mat_toon('#43362a', 0.95, 0.03)
    th = 1.15 if kind == 'st' else 0.9 if kind == 'tf' else 1.0
    seg = lambda k, r0, r1, M: _seg(f'{name}_{k}', r0, r1, M, G)
    D['segs'] = {'uaL': seg('uaL', 0.062 * th, 0.054 * th, SL), 'uaR': seg('uaR', 0.062 * th, 0.054 * th, SL),
                 'faL': seg('faL', 0.054 * th, 0.046 * th, SL), 'faR': seg('faR', 0.054 * th, 0.046 * th, SL),
                 'thL': seg('thL', 0.078 * th, 0.064 * th, PA), 'thR': seg('thR', 0.078 * th, 0.064 * th, PA),
                 'shL': seg('shL', 0.062 * th, 0.052 * th, PA), 'shR': seg('shR', 0.062 * th, 0.052 * th, PA),
                 'neck': seg('neck', 0.05 * th, 0.047 * th, SK)}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(r * th, 12, 8), M, parent=G, smooth=True, ink=0.006)
                  for k, r, M in (('elL', 0.057, SL), ('elR', 0.057, SL), ('knL', 0.068, PA), ('knR', 0.068, PA))}
    for sd in 'LR':
        D['knobs']['cf' + sd] = _o(f'{name}_cf{sd}', g_cyl(0.001, 0.001, 0.001, 6), SLd, parent=G, ink=0)
        D['knobs']['so' + sd] = _o(f'{name}_so{sd}', g_sphere(0.066 * th, 12, 8), SL, parent=G, smooth=True, ink=0.006)
        D['knobs']['hp' + sd] = _o(f'{name}_hp{sd}', g_sphere(0.078 * th, 12, 8), PA, parent=G, smooth=True, ink=0.006)
        D['knobs']['wr' + sd] = _o(f'{name}_wj{sd}', g_cyl(0.05 * th, 0.05 * th, 0.05, 12), SLd, parent=G, smooth=True, ink=0.005)
    # torso
    D['chest'] = grp(name + '_chest', parent=G)
    tw = {'tf': (0.19, 0.31, 0.12), 'st': (0.27, 0.32, 0.19), 'oe': (0.2, 0.29, 0.15)}[kind]
    _o(name + '_torso', _ell(1.0, tw), SL, parent=D['chest'], smooth=True, ink=0.008)
    for sx in (-1, 1): _o(f'{name}_shoulder{sx}', _ell(1.0, (0.085 * th, 0.075, 0.085 * th)), SL, loc=(sx * (tw[0] - 0.02), 0.22, 0), parent=D['chest'], smooth=True, ink=0.007)
    if kind == 'tf':   # overall bib + straps + buttons
        _o(name + '_bib', _ell(1.0, (0.15, 0.17, 0.03)), TOP, loc=(0, -0.08, tw[2] - 0.012), parent=D['chest'], smooth=True, ink=0.005)
        for sx in (-1, 1):
            _o(f'{name}_strap{sx}', g_box(0.04, 0.3, 0.02), TOP, loc=(sx * 0.08, 0.1, tw[2] - 0.01), rot=(0.12, 0, 0), parent=D['chest'], ink=0.003)
            _o(f'{name}_btn{sx}', g_sphere(0.014, 8, 6), STEEL, loc=(sx * 0.08, 0.04, tw[2] + 0.02), parent=D['chest'], ink=0)
        _o(name + '_pock', g_box(0.08, 0.06, 0.01), TOPd, loc=(0, -0.05, tw[2] + 0.02), parent=D['chest'], ink=0.002)
        # quiver on the back, a few fletched arrows sticking out
        q = grp(name + '_quiver', loc=(0.06, 0.0, -tw[2] - 0.04), rot=(0, 0, -0.35), parent=D['chest']); D['quiver'] = q
        _o(name + '_qv', g_cyl(0.05, 0.045, 0.5, 12), mat_toon('#6a4a2a', 0.9, 0.03), parent=q, smooth=True, ink=0.005)
        D['qarrows'] = []
        for k in range(4):
            a_ = grp(f'{name}_qa{k}', loc=((k - 1.5) * 0.018, 0.3, 0.01 * (k % 2)), parent=q)
            _o(f'{name}_qas{k}', g_cyl(0.005, 0.005, 0.18, 5), WOOD, parent=a_, ink=0)
            _o(f'{name}_qaf{k}', g_box(0.004, 0.06, 0.03), mat_toon('#c84a2a', 0.8, 0.03), loc=(0, 0.06, 0), parent=a_, ink=0)
            D['qarrows'].append(a_)
    elif kind == 'st':   # flannel check stripes + rolled collar
        for k in range(5):
            _o(f'{name}_chk{k}', g_box(tw[0] * 2.02, 0.016, tw[2] * 2.02), SLd, loc=(0, -0.24 + k * 0.11, 0), parent=D['chest'], ink=0)
        for k in range(3):
            for sx in (-1, 1): _o(f'{name}_vchk{k}{sx}', g_box(0.022, tw[1] * 1.9, 0.01), SLd, loc=(sx * (0.06 + 0.08 * k), -0.01, tw[2] - 0.02 * k - 0.005), parent=D['chest'], ink=0)
        for sx in (-1, 1): _o(f'{name}_col{sx}', g_box(0.09, 0.03, 0.06), SLd, loc=(sx * 0.06, 0.3, 0.1), rot=(0.5, 0, sx * 0.4), parent=D['chest'], ink=0.003)
        for k in range(4): _o(f'{name}_sb{k}', g_sphere(0.012, 6, 5), mat_toon('#2a2622', 0.7, 0.05), loc=(0, 0.2 - k * 0.12, tw[2] + 0.005), parent=D['chest'], ink=0)
    else:                # field coat: pocket flaps, toggles, a grime patch
        for sx in (-1, 1): _o(f'{name}_flap{sx}', g_box(0.1, 0.03, 0.02), SLd, loc=(sx * 0.09, -0.1, tw[2] - 0.004), parent=D['chest'], ink=0.003)
        _o(name + '_zip', g_box(0.012, 0.5, 0.01), SLd, loc=(0, -0.02, tw[2] + 0.004), parent=D['chest'], ink=0)
        _o(name + '_grime', _ell(1.0, (0.06, 0.05, 0.01)), DIRT, loc=(-0.06, -0.18, tw[2] - 0.006), parent=D['chest'], smooth=True, ink=0)
        _o(name + '_sheath', g_box(0.04, 0.14, 0.03), GRIP, loc=(0.16, -0.3, 0.05), parent=D['chest'], ink=0.003)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.17 * th, 0.11, 0.12 * th)), PA, parent=G, smooth=True, ink=0.007)
    D['belt'] = _o(name + '_belt', g_cyl(0.16 * th, 0.16 * th, 0.04, 20), PAd if kind == 'tf' else mat_toon('#2a1e14', 0.9, 0.03), parent=G, smooth=True, ink=0.004)
    # head: flat white lumpy egg, dot eyes, thick angled brows, bad teeth
    D['head'] = grp(name + '_head', parent=G); D['head'].scale = (1.12, 1.12, 1.12)
    D['face'] = grp(name + '_faceg', parent=D['head'])
    hs = {'tf': (0.115, 0.155, 0.12), 'st': (0.14, 0.14, 0.13), 'oe': (0.125, 0.135, 0.12)}[kind]
    _o(name + '_skull', _ell(1.0, hs), SK, parent=D['face'], smooth=True, ink=0.008)
    for sx in (-1, 1): _o(f'{name}_ear{sx}', _ell(1.0, (0.016, 0.04, 0.028)), SK, loc=(sx * (hs[0] - 0.002), -0.01, 0), parent=D['face'], smooth=True, ink=0.003)
    R_ = random.Random({'tf': 3, 'st': 7, 'oe': 11}[kind])
    lumps = {'tf': [(-0.07, 0.07, 0.07, 0.045), (0.06, 0.1, 0.04, 0.035), (-0.085, -0.04, 0.07, 0.03), (0.08, -0.02, 0.07, 0.03)],
             'st': [(0.08, 0.08, 0.05, 0.05), (-0.05, 0.11, 0.02, 0.04), (-0.1, 0.0, 0.06, 0.035), (0.0, 0.13, -0.04, 0.04)],
             'oe': [(-0.07, 0.05, 0.08, 0.04), (-0.09, -0.04, 0.06, 0.03), (0.04, 0.11, 0.03, 0.035)]}[kind]
    for k, (x, y, z, r) in enumerate(lumps):
        _o(f'{name}_lump{k}', _ell(1.0, (r, r * 0.8, r * 0.7)), LUMP if k % 2 == 0 else LUMP2, loc=(x, y, z), parent=D['face'], smooth=True, ink=0.003)
    D['eyes'] = []
    ez = hs[2] - 0.005
    for sx in (-1, 1):
        ex = sx * 0.045
        if kind == 'oe' and sx == 1:   # dead milky eye with a scar through it
            _o(f'{name}_milk', g_sphere(0.024, 12, 8), mat_toon('#d9e2dc', 0.5, 0.2, emit='#d9e2dc', emit_s=0.3), loc=(ex, 0.03, ez - 0.005), parent=D['face'], smooth=True, ink=0.003)
            _o(f'{name}_scar', g_box(0.012, 0.11, 0.008), mat_toon('#b04a4a', 0.8, 0.05), loc=(ex, 0.03, ez + 0.016), rot=(0, 0, 0.25), parent=D['face'], ink=0)
            continue
        r = 0.016 if not (kind == 'tf' and sx == -1) else 0.021
        D['eyes'].append(_o(f'{name}_eye{sx}', g_sphere(r, 12, 8), INK, loc=(ex, 0.03 + (0.01 if kind == 'tf' and sx == -1 else 0), ez), parent=D['face'], smooth=True, ink=0))
        _o(f'{name}_glint{sx}', g_sphere(0.005, 6, 5), mat_emit('#ffffff', 2.0), loc=(ex - 0.006, 0.04, ez + 0.014), parent=D['face'], ink=0)
    D['brows'] = [_o(f'{name}_brow{sx}', g_box(0.07, 0.024, 0.018), INK, loc=(sx * 0.048, 0.078, hs[2] + 0.01), rot=(0, 0, sx * 0.4), parent=D['face'], ink=0) for sx in (-1, 1)]
    # mouths: flat shapes conformed onto the skull surface (no floating parts), teeth drawn flush inside the black
    def _zs(x, y): return hs[2] * math.sqrt(max(0.0, 1 - (x / hs[0]) ** 2 - (y / hs[1]) ** 2))
    def conform(nm, pts, M, off):
        bm_ = bmesh.new(); cx = sum(p_[0] for p_ in pts) / len(pts); cy = sum(p_[1] for p_ in pts) / len(pts)
        ring = []
        for f_ in (0.5, 1.0):
            ring.append([bm_.verts.new((cx + (x - cx) * f_, cy + (y - cy) * f_, _zs(cx + (x - cx) * f_, cy + (y - cy) * f_) + off)) for x, y in pts])
        c_ = bm_.verts.new((cx, cy, _zs(cx, cy) + off)); n_ = len(pts)
        for i in range(n_):
            j = (i + 1) % n_; bm_.faces.new((c_, ring[0][i], ring[0][j])); bm_.faces.new((ring[0][i], ring[1][i], ring[1][j], ring[0][j]))
        return _o(nm, bm_, M, parent=D['face'], ink=0)
    def oval(cx, cy, rx, ry, n=22, sk=0.0, bend=0.0):
        return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n) + sk * rx * math.cos(2 * math.pi * k / n) + bend * (math.cos(2 * math.pi * k / n) ** 2) * ry) for k in range(n)]
    TONG = mat_toon('#c04a5a', 0.8, 0.05)
    if kind == 'st':   # wide grin full of jagged saw teeth
        my, rx, ry = -0.065, 0.085, 0.034
        conform(name + '_mouth', oval(0, my, rx, ry, 28, bend=0.35), INK, 0.003)
        for k in range(7):   # upper row hangs from the top edge, lower row points up from the bottom edge
            x0 = -0.07 + k * 0.02; xm = x0 + 0.01
            yt = my + ry * math.sqrt(max(0, 1 - (xm / rx) ** 2)) + 0.35 * ry * (xm / rx) ** 2 - 0.006
            conform(f'{name}_tu{k}', [(x0, yt), (x0 + 0.02, yt), (xm, yt - 0.026)], TOOTH, 0.0045)
            yb = my - ry * math.sqrt(max(0, 1 - (xm / rx) ** 2)) + 0.35 * ry * (xm / rx) ** 2 + 0.006
            if k < 6: conform(f'{name}_tl{k}', [(x0 + 0.01, yb), (x0 + 0.03, yb), (x0 + 0.02, yb + 0.022)], TOOTH, 0.0045)
    elif kind == 'tf':   # crooked lopsided grin, three tall teeth on the top edge
        conform(name + '_mouth', oval(0.012, -0.078, 0.058, 0.022, 24, sk=-0.25, bend=0.5), INK, 0.003)
        for k, x in enumerate((-0.028, 0.004, 0.036)):
            yt = -0.078 + 0.022 * math.sqrt(max(0, 1 - ((x - 0.012) / 0.058) ** 2)) - 0.25 * (x - 0.012) + 0.011 * ((x - 0.012) / 0.058) ** 2 - 0.004
            conform(f'{name}_tt{k}', [(x - 0.008, yt), (x + 0.008, yt), (x + 0.008, yt - 0.02), (x - 0.008, yt - 0.02)], TOOTH, 0.0045)
    else:   # open giggling mouth: tall oval, two buck teeth on top, tongue at the bottom
        conform(name + '_mouth', oval(0, -0.068, 0.042, 0.034, 24), INK, 0.003)
        conform(name + '_tongue', oval(0, -0.088, 0.026, 0.011, 16), TONG, 0.0045)
        for k, x in enumerate((-0.01, 0.01)):
            conform(f'{name}_ot{k}', [(x - 0.009, -0.038), (x + 0.009, -0.038), (x + 0.009, -0.056), (x - 0.009, -0.056)], TOOTH, 0.0045)
    # hats / hair
    if kind == 'tf':   # fur trapper hat with ear flaps
        FUR = mat_toon('#6e5236', 0.95, 0.02); FURd = mat_toon('#4c3824', 0.95, 0.02)
        _o(name + '_hat', _ell(1.0, (0.128, 0.08, 0.13)), FUR, loc=(0, 0.1, -0.01), parent=D['face'], smooth=True, ink=0.007)
        _o(name + '_hatb', g_cyl(0.13, 0.13, 0.04, 20), FURd, loc=(0, 0.07, -0.01), parent=D['face'], smooth=True, ink=0.005)
        for sx in (-1, 1): _o(f'{name}_flapE{sx}', _ell(1.0, (0.02, 0.07, 0.05)), FURd, loc=(sx * 0.125, -0.005, -0.01), rot=(0, 0, sx * 0.12), parent=D['face'], smooth=True, ink=0.004)
    elif kind == 'oe':   # rolled-up dirty beanie
        BEA = mat_toon('#8a6a3a', 0.95, 0.02)
        _o(name + '_hat', _ell(1.0, (0.13, 0.085, 0.128)), BEA, loc=(0, 0.115, -0.012), parent=D['face'], smooth=True, ink=0.007)
        _o(name + '_hatb', g_cyl(0.131, 0.131, 0.035, 20), mat_toon('#6e5230', 0.95, 0.02), loc=(0, 0.095, -0.008), parent=D['face'], smooth=True, ink=0.005)
    else:   # bald with a few stringy tufts
        HA = mat_toon('#4a3a2a', 0.9, 0.03)
        for k, (x, z) in enumerate(((-0.1, -0.04), (0.1, -0.03), (-0.04, -0.11), (0.06, -0.1))):
            _o(f'{name}_tuft{k}', g_cone(0.012, 0.06, 5), HA, loc=(x, 0.05, z), rot=(math.pi + 0.4, 0, x * 4), parent=D['face'], ink=0.002)
    D['mask'] = grp(name + '_maskg', parent=D['head']); D['strap'] = D['mask']; D['maskd'] = D['mask']
    D['faceF'] = grp(name + '_faceF', loc=(0, 0, 0.17), parent=D['head'])
    D['shp'] = {sd: grp(f'{name}_shp{sd}', parent=G) for sd in 'LR'}
    D['hand'] = {}
    for sd in ('L', 'R'):
        w = grp(f'{name}_wr{sd}', parent=G); D['hand'][sd] = w; sx = -1 if sd == 'L' else 1
        if kind == 'tf' and sd == 'R':   # three fingers
            _o(f'{name}_palm{sd}', _ell(1.0, (0.04, 0.035, 0.034)), SK, loc=(0, -0.04, 0), parent=w, smooth=True, ink=0.004)
            for k in range(3): _o(f'{name}_fng{k}', g_cyl(0.011, 0.01, 0.05, 6), SK, loc=((k - 1) * 0.022, -0.085, 0.006), parent=w, smooth=True, ink=0.002)
        else:
            _o(f'{name}_fist{sd}', _ell(1.0, (0.043, 0.05, 0.037)), SK, loc=(0, -0.055, 0), parent=w, smooth=True, ink=0.004)
        _o(f'{name}_thumb{sd}', _ell(1.0, (0.014, 0.026, 0.014)), SK, loc=(-sx * 0.034, -0.045, 0.02), parent=w, smooth=True, ink=0.003)
    D['foot'] = {}
    for sd in ('L', 'R'):
        f_ = _o(f'{name}_sh{sd}', _ell(1.0, (0.062, 0.046, 0.125)), SHOE, parent=G, smooth=True, ink=0.005); D['foot'][sd] = f_
        _o(f'{name}_sole{sd}', _ell(1.0, (0.064, 0.016, 0.127)), SOLE, loc=(0, -0.034, 0), parent=f_, smooth=True, ink=0.003)
    # weapons: right fist = D['mach'] (pose_jason aims it); Three Finger's bow sits in his LEFT fist
    D['mach'] = grp(name + '_mach', loc=(0, -0.055, 0), parent=D['hand']['R'])
    D['blood'] = _o(name + '_wbld', _ell(1.0, (0.014, 0.03, 0.04)), BLOODM, loc=(0, 0.1, 0.35), parent=D['mach'], smooth=True, ink=0); D['blood'].hide_render = True
    if kind == 'st': D['blade'] = _bro_axe(name + '_axe', D['mach'], WOOD, STEEL, GRIP)
    elif kind == 'oe': D['blade'] = _bro_knife(name + '_knife', D['mach'], STEEL, GRIP)
    else:
        D['blade'] = grp(name + '_noweap', parent=D['mach'])
        D['bowg'] = grp(name + '_bowg', loc=(0, -0.055, 0), rot=(math.pi / 2, 0, math.pi / 2), parent=D['hand']['L'])
        D['bow'] = _bro_bow(name + '_bow', D['bowg'], WOOD, GRIP)
    # wounds (hidden): neck gash (Saw-Tooth), chest arrows hole (Three Finger), trap blood (One-Eye)
    RED = mat_toon('#a0141c', 0.5, 0.2, emit='#b01018', emit_s=0.4)
    D['wound'] = grp(name + '_wound', parent=D['chest'])
    if kind == 'st':
        for k in range(2): _o(f'{name}_gash{k}', _ell(1.0, (0.05, 0.02, 0.03)), RED, loc=((k * 2 - 1) * 0.07, 0.3, 0.1), parent=D['wound'], smooth=True, ink=0)
    else:
        for k in range(4): _o(f'{name}_spl{k}', _ell(1.0, (0.04, 0.035, 0.012)), RED, loc=((k - 1.5) * 0.06, 0.05 - 0.06 * (k % 2), tw[2] + 0.004), parent=D['wound'], smooth=True, ink=0)
    for o_ in D['wound'].children_recursive: o_.hide_render = True
    D['weap_on'] = 1
    return D
def set_bro_weapon(D, on=1):
    for o_ in [D['blade']] + list(D['blade'].children_recursive): o_.hide_render = not on
    if 'bow' in D:
        for o_ in [D['bow']] + list(D['bow'].children_recursive): o_.hide_render = not on
    D['blood'].hide_render = True; D['weap_on'] = on
def set_bro_dead(D, k=1):
    for o_ in D['wound'].children_recursive: o_.hide_render = not k
def set_bro_brows(D, angry=1.0):
    for sx, b in zip((-1, 1), D['brows']): b.rotation_euler = (0, 0, sx * 0.4 * angry)
