# Chara: a small kid (~1.35 m) in the locked house look: flat white round head, red dot eyes + thin angled brows, rosy cheeks,
# a closed sly smile, a brown bob haircut with a straight fringe, a green sweater with one yellow stripe, brown trousers, brown
# shoes, small white hands and a real knife. Same dict keys as make_jason, so pose_jason() drives it.
# make_chara(name) -> dict ; set_chara_face(D, mode) 'calm' | 'grin' (wide dark grin, black hollow eyes with red pupils) | 'afraid'
# set_chara_knife(D, on) ; set_chara_cut(D, head) / chara_after_pose(D) hide the head and seat a bloody neck stump.
CHARA_SC = (0.78, 0.76, 0.78)
def _real_knife(name, parent, STEEL, GRIP):
    """Kitchen knife held in the fist: grip along local +z, a long single-edged blade, edge toward +y."""
    g = grp(name, parent=parent)
    _o(name + '_grip', g_cyl(0.019, 0.022, 0.13, 10), GRIP, loc=(0, 0, 0.02), rot=(math.pi / 2, 0, 0), parent=g, smooth=True, ink=0.004)
    for k in range(2): _o(f'{name}_rv{k}', g_sphere(0.006, 6, 5), mat_toon('#c9c2b0', 0.4, 0.5), loc=(0.02, 0, -0.01 + 0.05 * k), parent=g, ink=0)
    _o(name + '_bolster', g_box(0.03, 0.03, 0.02), STEEL, loc=(0, 0.004, 0.094), parent=g, ink=0.003)
    bm_ = bmesh.new(); P_ = [(0, -0.014, 0.1), (0, -0.014, 0.36), (0, 0.0, 0.4), (0, 0.04, 0.3), (0, 0.042, 0.1)]
    vs = [bm_.verts.new((x - 0.004, y, z)) for x, y, z in P_] + [bm_.verts.new((x + 0.004, y, z)) for x, y, z in P_]
    n_ = len(P_); bm_.faces.new(vs[:n_]); bm_.faces.new(vs[n_:][::-1])
    for i in range(n_): j = (i + 1) % n_; bm_.faces.new((vs[i], vs[j], vs[n_ + j], vs[n_ + i]))
    _o(name + '_blade', bm_, STEEL, parent=g, ink=0.004)
    _o(name + '_edge', g_box(0.01, 0.005, 0.24), mat_toon('#f2f5f8', 0.2, 0.7, emit='#f2f5f8', emit_s=0.5), loc=(0, 0.04, 0.2), parent=g, ink=0)
    return g
def make_chara(name='chara'):
    D = {'name': name, 'shw': 0.19, 'arm': 0.34, 'hang_y': 0.6, 'hipw': 0.095, 'pole_x': 0.4, 'neck_end': (0, -0.1, -0.02)}
    G = grp(name); D['G'] = G; G.scale = CHARA_SC
    SW = mat_toon('#3f8a52', 0.95, 0.03); SWd = mat_toon('#2c6a3c', 0.95, 0.03); STR = mat_toon('#e8c44a', 0.9, 0.03, emit='#e8c44a', emit_s=0.15)
    PA = mat_toon('#7a5434', 0.95, 0.03); PAd = mat_toon('#5a3c24', 0.95, 0.03)
    SK = mat_toon('#f4f1ea', 0.9, 0.03, emit='#f4f1ea', emit_s=0.35); SKd = mat_toon('#d8d2c6', 0.9, 0.03)
    HAIR = mat_toon('#6a4426', 0.85, 0.05); HAIRd = mat_toon('#4e3018', 0.85, 0.05)
    SHOE = mat_toon('#4a2e1a', 0.85, 0.05); SOLE = mat_toon('#2a1a10', 0.8, 0.05); INK = mat_toon('#101012', 0.6, 0.1)
    RED_E = mat_toon('#d0141c', 0.3, 0.3, emit='#ff1a24', emit_s=1.2); BLUSH = mat_toon('#f0a0a0', 0.9, 0.03, emit='#f0a0a0', emit_s=0.3)
    STEEL = mat_toon('#b4bcc4', 0.25, 0.7, emit='#b4bcc4', emit_s=0.25); GRIP = mat_toon('#5a3a22', 0.85, 0.05)
    seg = lambda k, r0, r1, M: _seg(f'{name}_{k}', r0, r1, M, G)
    D['segs'] = {'uaL': seg('uaL', 0.064, 0.056, SW), 'uaR': seg('uaR', 0.064, 0.056, SW),
                 'faL': seg('faL', 0.058, 0.05, SW), 'faR': seg('faR', 0.058, 0.05, SW),
                 'thL': seg('thL', 0.07, 0.06, PA), 'thR': seg('thR', 0.07, 0.06, PA),
                 'shL': seg('shL', 0.06, 0.052, PA), 'shR': seg('shR', 0.06, 0.052, PA),   # long brown trousers
                 'neck': seg('neck', 0.045, 0.042, SK)}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(r, 12, 8), M, parent=G, smooth=True, ink=0.006)
                  for k, r, M in (('elL', 0.06, SW), ('elR', 0.06, SW), ('knL', 0.064, PA), ('knR', 0.064, PA))}
    for sd in 'LR':
        D['knobs']['cf' + sd] = _o(f'{name}_cf{sd}', g_cyl(0.001, 0.001, 0.001, 6), SWd, parent=G, ink=0)
        D['knobs']['so' + sd] = _o(f'{name}_so{sd}', g_sphere(0.066, 12, 8), SW, parent=G, smooth=True, ink=0.006)
        D['knobs']['hp' + sd] = _o(f'{name}_hp{sd}', g_sphere(0.074, 12, 8), PA, parent=G, smooth=True, ink=0.006)
        D['knobs']['wr' + sd] = _o(f'{name}_wj{sd}', g_cyl(0.056, 0.056, 0.05, 12), SWd, parent=G, smooth=True, ink=0.005)   # ribbed cuff
    # torso: chunky sweater, one wide yellow stripe across the chest, ribbed hem + collar
    D['chest'] = grp(name + '_chest', parent=G)
    tw = (0.2, 0.3, 0.15)
    _o(name + '_torso', _ell(1.0, tw), SW, parent=D['chest'], smooth=True, ink=0.008)
    _o(name + '_stripe', g_cyl(1.0, 1.0, 0.085, 28), STR, loc=(0, 0.06, 0), parent=D['chest'], smooth=True, ink=0.004).scale = (tw[0] * 1.03 * 0.995, 1, tw[2] * 1.06)
    _o(name + '_hem', g_cyl(0.19, 0.19, 0.05, 22), SWd, loc=(0, -0.27, 0), parent=D['chest'], smooth=True, ink=0.005)
    _o(name + '_collar', g_cyl(0.07, 0.075, 0.04, 18), SWd, loc=(0, 0.29, 0), parent=D['chest'], smooth=True, ink=0.004)
    for sx in (-1, 1): _o(f'{name}_shoulder{sx}', _ell(1.0, (0.08, 0.07, 0.08)), SW, loc=(sx * 0.17, 0.21, 0), parent=D['chest'], smooth=True, ink=0.007)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.16, 0.11, 0.12)), PA, parent=G, smooth=True, ink=0.007)
    D['belt'] = _o(name + '_belt', g_cyl(0.15, 0.15, 0.04, 20), PAd, parent=G, smooth=True, ink=0.004)
    # head: big round flat white head, brown bob with a straight fringe
    D['head'] = grp(name + '_head', parent=G); D['head'].scale = (1.3, 1.3, 1.3)
    D['face'] = grp(name + '_faceg', parent=D['head'])
    hs = (0.125, 0.135, 0.125)
    _o(name + '_skull', _ell(1.0, hs), SK, parent=D['face'], smooth=True, ink=0.008)
    bob = _ell(1.0, (0.142, 0.15, 0.142))   # hair shell: open at the face below the fringe line
    kill = [v_ for v_ in bob.verts if (v_.co.z > 0.04 and v_.co.y < 0.06) or v_.co.y < -0.1]
    bmesh.ops.delete(bob, geom=kill, context='VERTS')
    _o(name + '_bob', bob, HAIR, loc=(0, 0.01, -0.012), parent=D['face'], smooth=True, ink=0.007)
    _o(name + '_fringe', _ell(1.0, (0.128, 0.045, 0.05)), HAIR, loc=(0, 0.095, 0.085), rot=(-0.25, 0, 0), parent=D['face'], smooth=True, ink=0.005)
    for sx in (-1, 1): _o(f'{name}_tip{sx}', _ell(1.0, (0.03, 0.075, 0.06)), HAIR, loc=(sx * 0.118, -0.06, 0.02), rot=(0, 0, sx * 0.12), parent=D['face'], smooth=True, ink=0.004)
    ez = hs[2] - 0.004
    D['eyes'] = []; D['face_modes'] = {'calm': [], 'grin': [], 'afraid': []}
    for sx in (-1, 1):   # calm: small red dot eyes with a glint
        e_ = _o(f'{name}_eye{sx}', g_sphere(0.016, 12, 8), RED_E, loc=(sx * 0.046, 0.022, ez), parent=D['face'], smooth=True, ink=0)
        gl = _o(f'{name}_glint{sx}', g_sphere(0.005, 6, 5), mat_emit('#ffffff', 2.0), loc=(sx * 0.046 - 0.006, 0.03, ez + 0.014), parent=D['face'], ink=0)
        D['eyes'].append(e_); D['face_modes']['calm'] += [e_, gl]; D['face_modes']['afraid'] += [e_, gl]
        _o(f'{name}_blush{sx}', _ell(1.0, (0.024, 0.013, 0.006)), BLUSH, loc=(sx * 0.07, -0.025, hs[2] - 0.028), rot=(0, sx * 0.5, 0), parent=D['face'], smooth=True, ink=0)
    D['brows'] = [_o(f'{name}_brow{sx}', g_box(0.05, 0.012, 0.012), INK, loc=(sx * 0.048, 0.062, hs[2] + 0.004), rot=(0, 0, sx * 0.3), parent=D['face'], ink=0) for sx in (-1, 1)]
    def _zs(x, y): return hs[2] * math.sqrt(max(0.0, 1 - (x / hs[0]) ** 2 - (y / hs[1]) ** 2))
    def conform(nm, pts, M, off):
        bm_ = bmesh.new(); cx = sum(p_[0] for p_ in pts) / len(pts); cy = sum(p_[1] for p_ in pts) / len(pts); ring = []
        for f_ in (0.5, 1.0): ring.append([bm_.verts.new((cx + (x - cx) * f_, cy + (y - cy) * f_, _zs(cx + (x - cx) * f_, cy + (y - cy) * f_) + off)) for x, y in pts])
        c_ = bm_.verts.new((cx, cy, _zs(cx, cy) + off)); n_ = len(pts)
        for i in range(n_):
            j = (i + 1) % n_; bm_.faces.new((c_, ring[0][i], ring[0][j])); bm_.faces.new((ring[0][i], ring[1][i], ring[1][j], ring[0][j]))
        return _o(nm, bm_, M, parent=D['face'], ink=0)
    # calm: thin closed sly smile (a crescent)
    sm = [(-0.04 + 0.08 * k / 12, -0.055 - 0.018 * math.sin(math.pi * k / 12)) for k in range(13)] + [(0.04 - 0.08 * k / 12, -0.05 - 0.01 * math.sin(math.pi * k / 12)) for k in range(1, 12)]
    D['face_modes']['calm'].append(conform(name + '_smile', sm, INK, 0.003))
    # grin: black hollow eyes with red pin pupils, a huge dark grin with a row of teeth
    for sx in (-1, 1):
        D['face_modes']['grin'].append(conform(f'{name}_hole{sx}', [(sx * 0.046 + 0.026 * math.cos(2 * math.pi * k / 18), 0.02 + 0.03 * math.sin(2 * math.pi * k / 18)) for k in range(18)], INK, 0.003))
        D['face_modes']['grin'].append(_o(f'{name}_pin{sx}', g_sphere(0.008, 8, 6), mat_emit('#ff2a2a', 4.0), loc=(sx * 0.046, 0.018, ez + 0.006), parent=D['face'], ink=0))
        D['face_modes']['grin'].append(conform(f'{name}_drip{sx}', [(sx * 0.046 - 0.006, 0.0), (sx * 0.046 + 0.006, 0.0), (sx * 0.046 + 0.004, -0.04), (sx * 0.046 - 0.004, -0.04)], INK, 0.0032))
    gr = [(0.085 * math.cos(math.pi + math.pi * k / 16), -0.045 + 0.04 * math.sin(math.pi + math.pi * k / 16)) for k in range(17)]
    D['face_modes']['grin'].append(conform(name + '_grin', gr, INK, 0.003))
    TOOTH = mat_toon('#f2ecd8', 0.7, 0.05, emit='#f2ecd8', emit_s=0.3)
    for k in range(8):
        x0 = -0.07 + k * 0.0175
        D['face_modes']['grin'].append(conform(f'{name}_gt{k}', [(x0, -0.047), (x0 + 0.0165, -0.047), (x0 + 0.0165, -0.062), (x0, -0.062)], TOOTH, 0.0045))
    # afraid: small open 'o' mouth
    D['face_modes']['afraid'].append(conform(name + '_oh', [(0.016 * math.cos(2 * math.pi * k / 16), -0.065 + 0.022 * math.sin(2 * math.pi * k / 16)) for k in range(16)], INK, 0.003))
    D['mask'] = grp(name + '_maskg', parent=D['head']); D['strap'] = D['mask']; D['maskd'] = D['mask']
    D['faceF'] = grp(name + '_faceF', loc=(0, 0, 0.17), parent=D['head'])
    D['shp'] = {sd: grp(f'{name}_shp{sd}', parent=G) for sd in 'LR'}
    D['hand'] = {}
    for sd in ('L', 'R'):
        w = grp(f'{name}_wr{sd}', parent=G); D['hand'][sd] = w; sx = -1 if sd == 'L' else 1
        _o(f'{name}_fist{sd}', _ell(1.0, (0.04, 0.046, 0.034)), SK, loc=(0, -0.05, 0), parent=w, smooth=True, ink=0.004)
        _o(f'{name}_thumb{sd}', _ell(1.0, (0.013, 0.024, 0.013)), SK, loc=(-sx * 0.031, -0.042, 0.018), parent=w, smooth=True, ink=0.003)
    D['foot'] = {}
    for sd in ('L', 'R'):
        f_ = _o(f'{name}_sh{sd}', _ell(1.0, (0.058, 0.044, 0.11)), SHOE, parent=G, smooth=True, ink=0.005); D['foot'][sd] = f_
        _o(f'{name}_sole{sd}', _ell(1.0, (0.06, 0.014, 0.112)), SOLE, loc=(0, -0.032, 0), parent=f_, smooth=True, ink=0.003)
        _o(f'{name}_sock{sd}', g_cyl(0.045, 0.045, 0.04, 12), mat_toon('#efe9dc', 0.9, 0.03), loc=(0, 0.05, -0.03), parent=f_, smooth=True, ink=0.003)
    D['mach'] = grp(name + '_mach', loc=(0, -0.05, 0), parent=D['hand']['R'])
    D['blade'] = _real_knife(name + '_knife', D['mach'], STEEL, GRIP)
    D['blood'] = _o(name + '_kbld', _ell(1.0, (0.01, 0.03, 0.06)), mat_toon('#8a1018', 0.5, 0.15, emit='#7a0a10', emit_s=0.2), loc=(0, 0.02, 0.28), parent=D['mach'], smooth=True, ink=0)
    D['blood'].hide_render = True
    RED = mat_toon('#a0141c', 0.5, 0.2, emit='#b01018', emit_s=0.4); BONE = mat_toon('#efe6cf', 0.6, 0.1)
    D['stump'] = {}
    g_ = grp(f'{name}_stumpN', parent=G)
    _o(f'{name}_stmN', g_cyl(0.043, 0.043, 0.012, 14), RED, parent=g_, smooth=True, ink=0.003)
    _o(f'{name}_boneN', g_sphere(0.016, 8, 6), BONE, loc=(0, 0.008, 0), parent=g_, smooth=True, ink=0)
    D['stump']['N'] = g_; D['cut'] = {'N': 0}
    set_chara_face(D, 'calm'); set_chara_knife(D, 1); set_chara_cut(D, 0)
    return D
def set_chara_face(D, mode='calm'):
    on = set(id(o_) for o_ in D['face_modes'][mode])
    for m_, L_ in D['face_modes'].items():
        for o_ in L_: o_.hide_render = id(o_) not in on
    for sx, b in zip((-1, 1), D['brows']): b.rotation_euler = (0, 0, sx * (0.3 if mode == 'calm' else 0.55 if mode == 'grin' else -0.45))
    D['face_mode'] = mode
def set_chara_knife(D, on=1):
    for o_ in [D['blade']] + list(D['blade'].children_recursive): o_.hide_render = not on
    D['blood'].hide_render = True; D['knife_on'] = on
def set_chara_cut(D, head=0):
    D['cut']['N'] = head
    for o_ in D['stump']['N'].children_recursive: o_.hide_render = not head
def chara_after_pose(D):
    if D['cut']['N']:
        for o_ in [D['segs']['neck']] + list(D['head'].children_recursive): o_.hide_render = True
        st = D['stump']['N']; st.location = D['chest'].location + Vector((0, 0.32 * math.cos(D['chest'].rotation_euler.x), 0.32 * math.sin(D['chest'].rotation_euler.x)))
        st.rotation_euler = (D['chest'].rotation_euler.x, 0, 0)
def make_save_star(name, parent=None):
    """The glowing yellow save point: a chunky 4-point twinkle star with a soft halo (spin + bob it in the driver)."""
    g = grp(name, parent=parent)
    bm_ = bmesh.new(); P_ = []
    for k in range(8):
        a = math.pi / 2 + k * math.pi / 4; r = 0.2 if k % 2 == 0 else 0.06
        P_.append((r * math.cos(a), r * math.sin(a)))
    vs = [bm_.verts.new((x, y, -0.02)) for x, y in P_] + [bm_.verts.new((x, y, 0.02)) for x, y in P_]
    c0 = bm_.verts.new((0, 0, -0.04)); c1 = bm_.verts.new((0, 0, 0.04)); n_ = len(P_)
    for i in range(n_):
        j = (i + 1) % n_; bm_.faces.new((c0, vs[j], vs[i])); bm_.faces.new((c1, vs[n_ + i], vs[n_ + j])); bm_.faces.new((vs[i], vs[j], vs[n_ + j], vs[n_ + i]))
    _o(name + '_star', bm_, mat_toon('#ffe040', 0.4, 0.2, emit='#ffd820', emit_s=2.5), parent=g, ink=0.006)
    for k in range(4):   # little sparkles around it
        a = k * math.pi / 2 + 0.4
        _o(f'{name}_sp{k}', g_sphere(0.014, 6, 5), mat_emit('#fff4c0', 3.0), loc=(0.27 * math.cos(a), 0.27 * math.sin(a), 0), parent=g, ink=0)
    return g
