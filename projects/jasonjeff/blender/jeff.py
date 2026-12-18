# Jeff the Killer: lanky knife fighter. Builds a dict with the SAME keys as make_jason so pose_jason() drives it
# (shared IK skeleton; G is scaled to ~1.8 m). Flat white face decal (ringed eyes, carved grin), messy black hair,
# white hoodie with hood bunched behind the neck, black jeans, black sneakers, kitchen knife in the right fist (D['mach']).
# make_jeff(name) -> dict ; pose with pose_jason(D, ...) ; set_jeff_face(D, dead) swaps to the X-eyed face.
JEFF_SC = 0.88
def make_jeff(name='jeff'):
    D = {'name': name}; G = grp(name); D['G'] = G; G.scale = (JEFF_SC, JEFF_SC, JEFF_SC)
    HO = mat_toon('#efeee9', 0.9, 0.04, emit='#efeee9', emit_s=0.2); HOd = mat_toon('#d9d7d0', 0.9, 0.04)
    JE = mat_toon('#23262f', 0.9, 0.05); SK = mat_toon('#f6f5f1', 0.9, 0.02, emit='#f6f5f1', emit_s=0.35)
    HAIR = mat_toon('#121214', 0.6, 0.15); SHOE = mat_toon('#1a1a1f', 0.7, 0.15); SOLE = mat_toon('#e9e7e1', 0.8, 0.05)
    seg = lambda k, r0, r1, M: _seg(f'{name}_{k}', r0, r1, M, G)
    D['segs'] = {'uaL': seg('uaL', 0.072, 0.066, HO), 'uaR': seg('uaR', 0.072, 0.066, HO),
                 'faL': seg('faL', 0.064, 0.056, HO), 'faR': seg('faR', 0.064, 0.056, HO),
                 'thL': seg('thL', 0.085, 0.072, JE), 'thR': seg('thR', 0.085, 0.072, JE),
                 'shL': seg('shL', 0.07, 0.062, JE), 'shR': seg('shR', 0.07, 0.062, JE),
                 'neck': seg('neck', 0.055, 0.05, SK)}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(r, 12, 8), M, parent=G, smooth=True, ink=0.008)
                  for k, r, M in (('elL', 0.068, HO), ('elR', 0.068, HO), ('knL', 0.075, JE), ('knR', 0.075, JE))}
    for sd in 'LR':   # hoodie cuff at the wrist end of the forearm (placed at the elbow by pose_jason; kept slim)
        D['knobs']['cf' + sd] = _o(f'{name}_cf{sd}', g_cyl(0.001, 0.001, 0.001, 6), HOd, parent=G, smooth=True, ink=0)
    D['chest'] = grp(name + '_chest', parent=G)
    _o(name + '_torso', _ell(1.0, (0.22, 0.33, 0.15)), HO, parent=D['chest'], smooth=True, ink=0.01)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jeff_hoodie.png'), sc=(0.222, 0.332, 0.152), R0=0.34, zmin=0.05)
    _o(name + '_hoodd', bm, m, parent=D['chest'], ink=0, shadow=False)
    for sx in (-1, 1): _o(name + '_shoulder', _ell(1.0, (0.07, 0.065, 0.08)), HO, loc=(sx * 0.19, 0.22, 0), parent=D['chest'], smooth=True, ink=0.008)
    # hood: thick bunched roll behind the neck + droop down the back
    _o(name + '_hood', _ell(1.0, (0.17, 0.09, 0.1)), HOd, loc=(0, 0.3, -0.12), rot=(0.5, 0, 0), parent=D['chest'], smooth=True, ink=0.009)
    _o(name + '_hood2', _ell(1.0, (0.13, 0.12, 0.05)), HOd, loc=(0, 0.2, -0.17), rot=(0.2, 0, 0), parent=D['chest'], smooth=True, ink=0.007)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.19, 0.13, 0.13)), JE, parent=G, smooth=True, ink=0.01)
    D['belt'] = _o(name + '_belt', g_cyl(0.205, 0.205, 0.07, 24), HO, parent=G, smooth=True, ink=0.006)   # hoodie waistband
    # head: flat white face decal on a white egg + messy black hair tufts
    D['head'] = grp(name + '_head', parent=G); D['head'].scale = (1.25, 1.25, 1.25)
    _o(name + '_skull', _ell(1.0, (0.13, 0.16, 0.14)), SK, parent=D['head'], smooth=True, ink=0.011)
    D['faces'] = {}
    for k, f_ in (('live', 'jeff_face.png'), ('dead', 'jeff_face_dead.png')):
        bm, m = _decal_shell(1.0, os.path.join(C3_TEX, f_), sc=(0.132, 0.162, 0.142), R0=0.165, zmin=0.0)
        D['faces'][k] = _o(f'{name}_face_{k}', bm, m, parent=D['head'], ink=0, shadow=False)
    D['face'] = D['faces']['live']; D['faces']['dead'].hide_render = True
    R_ = __import__('random').Random(13)
    _o(name + '_hcap', _ell(1.0, (0.142, 0.1, 0.15)), HAIR, loc=(0, 0.1, -0.02), parent=D['head'], smooth=True, ink=0.009)
    from mathutils import Vector as _JV
    def spike(nm, base, dirv, r, L):
        o = _o(nm, g_cone(r, L, 8), HAIR, parent=D['head'], smooth=True, ink=0.005)
        d = _JV(dirv).normalized(); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = _JV((0, 1, 0)).rotation_difference(d)
        o.location = _JV(base) + d * (L * 0.5); return o
    for i in range(18):   # messy spikes falling around the sides and back (none in front of the face)
        a = math.radians(-100 + 200 * i / 17) + R_.uniform(-0.08, 0.08)   # a=0 straight back (-z)
        bx, bz = 0.13 * math.sin(a), -0.13 * math.cos(a) - 0.01
        d = (math.sin(a) * 0.55 + R_.uniform(-0.15, 0.15), -1.0, -math.cos(a) * 0.45)
        spike(f'{name}_hair{i}', (bx, 0.06 + R_.uniform(-0.02, 0.03), bz), d, 0.042, R_.uniform(0.12, 0.2))
    for i in range(6):    # top tufts
        a = R_.uniform(0, 6.28); spike(f'{name}_tuft{i}', (0.05 * math.cos(a), 0.17, -0.03 + 0.05 * math.sin(a)), (math.cos(a) * 0.8, 0.5, math.sin(a) * 0.8 - 0.3), 0.04, 0.1)
    for i in range(5):    # bangs over the forehead, falling forward-down
        x = -0.08 + i * 0.04; spike(f'{name}_bang{i}', (x, 0.15, 0.07), (x * 2.5 + R_.uniform(-0.2, 0.2), -0.6, 0.8), 0.032, 0.09)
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
        f_ = _o(f'{name}_bt{sd}', _ell(1.0, (0.07, 0.05, 0.14)), SHOE, parent=G, smooth=True, ink=0.006); D['foot'][sd] = f_
        _o(f'{name}_sole{sd}', _ell(1.0, (0.072, 0.02, 0.142)), SOLE, loc=(0, -0.035, 0), parent=f_, smooth=True, ink=0.004)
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
    return D
def set_jeff_face(D, dead=False):
    D['faces']['live'].hide_render = dead; D['faces']['dead'].hide_render = not dead
def blood_jeff(D, name):
    add_blood(D, name, [
        ('chest', (0.222, 0.332, 0.152), (0, 0, 0), [(0.4, 0.3, 1, 0.045, 0.25), (-0.4, -0.4, 1, 0.05, 0.5), (0.1, 0.0, 1, 0.06, 0.8), (0.8, 0.2, 0.5, 0.04, 0.6)]),
        ('head', (0.132, 0.162, 0.142), (0, 0, 0), [(0.7, 0.5, 0.6, 0.025, 0.55), (-0.6, -0.3, 0.7, 0.022, 0.75)]),
    ], seed=17)
