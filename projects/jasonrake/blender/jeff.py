# Jeff the Killer: lanky knife fighter. Builds a dict with the SAME keys as make_jason so pose_jason() drives it
# (shared IK skeleton; G is scaled to ~1.8 m). Flat white face decal (ringed eyes, carved grin), long straight black hair,
# white hoodie with hood bunched behind the neck, black jeans, black sneakers, kitchen knife in the right fist (D['mach']).
# make_jeff(name) -> dict ; pose with pose_jason(D, ...) ; set_jeff_face(D, dead) swaps to the X-eyed face.
JEFF_SC = 0.88
def make_jeff(name='jeff'):
    D = {'name': name, 'shw': 0.19, 'pole_x': 0.2}; G = grp(name); D['G'] = G; G.scale = (JEFF_SC, JEFF_SC, JEFF_SC)
    HO = mat_toon('#efeee9', 0.9, 0.04, emit='#efeee9', emit_s=0.2); HOd = mat_toon('#d9d7d0', 0.9, 0.04)
    JE = mat_toon('#23262f', 0.9, 0.05); SK = mat_toon('#f6f5f1', 0.9, 0.02, emit='#f6f5f1', emit_s=0.35)
    HAIR = mat_toon('#121214', 0.6, 0.15); SHOE = mat_toon('#1a1a1f', 0.7, 0.15); SOLE = mat_toon('#e9e7e1', 0.8, 0.05)
    seg = lambda k, r0, r1, M: _seg(f'{name}_{k}', r0, r1, M, G)
    D['segs'] = {'uaL': seg('uaL', 0.056, 0.05, HO), 'uaR': seg('uaR', 0.056, 0.05, HO),
                 'faL': seg('faL', 0.05, 0.046, HO), 'faR': seg('faR', 0.05, 0.046, HO),
                 'thL': seg('thL', 0.085, 0.072, JE), 'thR': seg('thR', 0.085, 0.072, JE),
                 'shL': seg('shL', 0.07, 0.062, JE), 'shR': seg('shR', 0.07, 0.062, JE),
                 'neck': seg('neck', 0.055, 0.05, SK)}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(r, 12, 8), M, parent=G, smooth=True, ink=0.008)
                  for k, r, M in (('elL', 0.05, HO), ('elR', 0.05, HO), ('knL', 0.075, JE), ('knR', 0.075, JE))}
    for sd in 'LR':   # hoodie cuff at the wrist end of the forearm (placed at the elbow by pose_jason; kept slim)
        D['knobs']['cf' + sd] = _o(f'{name}_cf{sd}', g_cyl(0.001, 0.001, 0.001, 6), HOd, parent=G, smooth=True, ink=0)
    D['chest'] = grp(name + '_chest', parent=G)
    _o(name + '_torso', _ell(1.0, (0.22, 0.33, 0.15)), HO, parent=D['chest'], smooth=True, ink=0.01)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jeff_hoodie.png'), sc=(0.222, 0.332, 0.152), R0=0.34, zmin=0.05)
    _o(name + '_hoodd', bm, m, parent=D['chest'], ink=0, shadow=False)
    for sx in (-1, 1): _o(name + '_shoulder', _ell(1.0, (0.06, 0.055, 0.065)), HO, loc=(sx * 0.17, 0.2, 0), parent=D['chest'], smooth=True, ink=0.008)
    # hood: thick bunched roll behind the neck + droop down the back
    _o(name + '_hood', _ell(1.0, (0.17, 0.09, 0.1)), HOd, loc=(0, 0.3, -0.12), rot=(0.5, 0, 0), parent=D['chest'], smooth=True, ink=0.009)
    _o(name + '_hood2', _ell(1.0, (0.13, 0.12, 0.05)), HOd, loc=(0, 0.2, -0.17), rot=(0.2, 0, 0), parent=D['chest'], smooth=True, ink=0.007)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.19, 0.13, 0.13)), JE, parent=G, smooth=True, ink=0.01)
    D['belt'] = _o(name + '_belt', g_cyl(0.205, 0.205, 0.07, 24), HO, parent=G, smooth=True, ink=0.006)   # hoodie waistband
    # head: flat white face decal on a white egg + long straight black hair
    D['head'] = grp(name + '_head', parent=G); D['head'].scale = (1.25, 1.25, 1.25)
    _o(name + '_skull', _ell(1.0, (0.13, 0.16, 0.14)), SK, parent=D['head'], smooth=True, ink=0.011)
    D['faces'] = {}
    for k, f_ in (('live', 'jeff_face.png'), ('dead', 'jeff_face_dead.png')):
        bm, m = _decal_shell(1.0, os.path.join(C3_TEX, f_), sc=(0.132, 0.162, 0.142), R0=0.165, zmin=0.0)
        D['faces'][k] = _o(f'{name}_face_{k}', bm, m, parent=D['head'], ink=0, shadow=False)
    D['face'] = D['faces']['live']; D['faces']['dead'].hide_render = True
    R_ = __import__('random').Random(13)
    from mathutils import Vector as _JV
    _o(name + '_hcap', _ell(1.0, (0.143, 0.1, 0.148)), HAIR, loc=(0, 0.088, -0.022), parent=D['head'], smooth=True, ink=0.009)
    from mathutils import Vector as _JV
    def spike(nm, base, dirv, r, L):
        o = _o(nm, g_cone(r, L, 8), HAIR, parent=D['head'], smooth=True, ink=0.005)
        d = _JV(dirv).normalized(); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = _JV((0, 1, 0)).rotation_difference(d)
        o.location = _JV(base) + d * (L * 0.5); return o
    # long straight black hair: centre-parted crown + flat strands hanging to the chest around the sides and back
    for i in range(26):
        a = math.radians(-118 + 236 * i / 25) + R_.uniform(-0.04, 0.04)   # a = 0 straight back (-z); |a| ~ 110 deg frames the cheeks
        L = R_.uniform(0.5, 0.6) if abs(a) > 1.4 else R_.uniform(0.56, 0.68)
        rr = 0.148 if abs(a) > 1.4 else 0.152
        o = _o(f'{name}_hair{i}', _ell(1.0, (0.034, L * 0.5, 0.016)), HAIR, parent=D['head'], smooth=True, ink=0.004)
        out_ = _JV((math.sin(a), 0, -math.cos(a)))
        top = _JV((0, 0.11, -0.01)) + out_ * rr * 0.92
        d = (_JV((0, -1, 0)) + out_ * 0.12).normalized()
        o.rotation_mode = 'QUATERNION'
        q1 = _JV((0, 1, 0)).rotation_difference(-d)
        from mathutils import Quaternion as _JQ
        o.rotation_quaternion = q1 @ _JQ((0, 1, 0), -a)
        o.location = top + d * (L * 0.5 - 0.03)
    D['mask'] = grp(name + '_maskg', parent=D['head'])   # (no mask; kept so pose_jason works)
    D['strap'] = D['mask']
    D['faceF'] = grp(name + '_faceF', loc=(0, 0.0, 0.18), parent=D['head'])
    D['shp'] = {sd: grp(f'{name}_shp{sd}', parent=G) for sd in 'LR'}
    D['hand'] = {}
    for sd in ('L', 'R'):   # small white hands
        w = grp(f'{name}_wr{sd}', parent=G); D['hand'][sd] = w; sx = -1 if sd == 'L' else 1
        _o(f'{name}_fist{sd}', _ell(1.0, (0.058, 0.066, 0.055)), SK, loc=(0, -0.06, 0), parent=w, smooth=True, ink=0.006)
        _o(f'{name}_thumb{sd}', _ell(1.0, (0.02, 0.036, 0.02)), SK, loc=(-sx * 0.048, -0.05, 0.025), parent=w, smooth=True, ink=0.004)
    D['foot'] = {}
    for sd in ('L', 'R'):   # black sneakers with white soles
        f_ = _o(f'{name}_bt{sd}', _ell(1.0, (0.062, 0.045, 0.13)), JE, parent=G, smooth=True, ink=0.006); D['foot'][sd] = f_
    # kitchen knife: black handle with rivets + broad pointed blade (blade along local +z of the group)
    D['mach'] = grp(name + '_knife', loc=(0, -0.06, 0), parent=D['hand']['R'])
    STEEL = mat_toon('#d0d4d9', 0.2, 0.65, emit='#d0d4d9', emit_s=0.3); BO = mat_toon('#151417', 0.7, 0.1)
    _o(name + '_kgrip', _ell(1.0, (0.02, 0.026, 0.07)), BO, loc=(0, 0, 0.0), parent=D['mach'], smooth=True, ink=0.004)
    for z in (-0.03, 0.02): _o(name + '_rivet', g_sphere(0.008, 8, 6), STEEL, loc=(0.02, 0, z), parent=D['mach'], ink=0)
    bl = bmesh.new()
    P_ = [(0, -0.012, 0.07), (0, 0.04, 0.07), (0, 0.035, 0.24), (0, 0.0, 0.34), (0, -0.012, 0.2)]
    vs = [bl.verts.new((x - 0.004, y, z)) for x, y, z in P_] + [bl.verts.new((x + 0.004, y, z)) for x, y, z in P_]
    n_ = len(P_); bl.faces.new(vs[:n_]); bl.faces.new(vs[n_:][::-1])
    for i in range(n_): j = (i + 1) % n_; bl.faces.new((vs[i], vs[j], vs[n_ + j], vs[n_ + i]))
    D['blade'] = _o(name + '_kblade', bl, STEEL, parent=D['mach'], ink=0.005)
    D['blood'] = _o(name + '_kbld', _ell(1.0, (0.006, 0.02, 0.07)), mat_toon('#8a1820', 0.6, 0.1), loc=(0, 0.02, 0.24), parent=D['mach'], smooth=True, ink=0)
    D['blood'].hide_render = True
    # fire on the hoodie (hidden until he lands in the campfire) + smoke puffs
    FL1 = mat_emit('#ff8a1f', 3.5); FL2 = mat_emit('#ffd84a', 4.5); SMK = mat_toon('#5a5560', 0.9, 0.0)
    D['flames'] = []
    for i, (par, loc, r, h) in enumerate([('chest', (0.1, 0.1, -0.12), 0.09, 0.32), ('chest', (-0.12, 0.0, -0.1), 0.08, 0.28), ('chest', (0.0, 0.25, -0.14), 0.1, 0.36),
                                         ('chest', (0.18, -0.15, 0.05), 0.07, 0.24), ('chest', (-0.18, -0.1, 0.06), 0.07, 0.26), ('chest', (0.0, 0.32, 0.05), 0.08, 0.3)]):
        g_ = grp(f'{name}_flg{i}', loc, parent=D[par])
        o1 = _o(f'{name}_fl{i}a', g_cone(r, h, 9), FL1, loc=(0, h * 0.5, 0), parent=g_, smooth=True, ink=0.004)
        o2 = _o(f'{name}_fl{i}b', g_cone(r * 0.55, h * 0.7, 9), FL2, loc=(0, h * 0.35, 0.02), parent=g_, smooth=True, ink=0)
        D['flames'].append(g_)
    D['smoke'] = [_o(f'{name}_smk{i}', g_sphere(0.09, 10, 8), SMK, parent=G, smooth=True, ink=0.004) for i in range(7)]
    D['flamel'] = None
    return D
def set_jeff_fire(D, burn, smoke, t):
    for i, g_ in enumerate(D['flames']):
        on = burn > 0.02 and i < 2 + int(5 * burn)
        for o_ in [g_] + list(g_.children): o_.hide_render = not on
        k_ = max(0.001, burn) * (0.8 + 0.3 * math.sin(t * 23 + i * 1.7)); g_.scale = (k_ * (0.9 + 0.15 * math.sin(t * 31 + i)), k_ * (1.0 + 0.25 * math.sin(t * 19 + i * 2.3)), k_)
        g_.rotation_euler = (0.25 * math.sin(t * 13 + i), 0, 0.2 * math.sin(t * 17 + i * 0.7))
    ch = D['chest'].location
    for i, o_ in enumerate(D['smoke']):
        u = (t * 0.9 + i / len(D['smoke'])) % 1.0; o_.hide_render = smoke <= 0.02
        o_.location = (ch.x + 0.12 * math.sin(i * 2.1 + u * 3), ch.y + 0.3 + 1.1 * u, ch.z - 0.08 + 0.1 * math.cos(i * 1.3))
        s_ = smoke * (0.6 + 1.6 * u) * (1 - 0.6 * u); o_.scale = (s_, s_, s_)
def set_jeff_face(D, dead=False):
    D['faces']['live'].hide_render = dead; D['faces']['dead'].hide_render = not dead
def blood_jeff(D, name):
    add_blood(D, name, [
        ('chest', (0.222, 0.332, 0.152), (0, 0, 0), [(0.4, 0.3, 1, 0.045, 0.25), (-0.4, -0.4, 1, 0.05, 0.5), (0.1, 0.0, 1, 0.06, 0.8), (0.8, 0.2, 0.5, 0.04, 0.6)]),
        ('head', (0.132, 0.162, 0.142), (0, 0, 0), [(0.7, 0.5, 0.6, 0.025, 0.55), (-0.6, -0.3, 0.7, 0.022, 0.75)]),
        (('hand', 'R'), (0.058, 0.066, 0.055), (0, -0.06, 0), [(1, 0, 0.3, 0.03, 0.0), (-0.5, -0.5, 1, 0.025, 0.0), (0, -1, -0.4, 0.025, 0.2)]),
        (('hand', 'L'), (0.058, 0.066, 0.055), (0, -0.06, 0), [(-1, 0, 0.3, 0.03, 0.0), (0.4, -0.6, 1, 0.025, 0.1)]),
    ], seed=17)
