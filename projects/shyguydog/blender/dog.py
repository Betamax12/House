# Smile Dog: a husky built from simple shapes (Y-up, under ROOT), facing +z at yaw 0, ground at y = 0.
# make_dog(name) -> dict ; pose_dog(D, pos, yaw, t, run=0, rip=0, mouth=0, tilt=0, sit=0, show=True)
# The whole dog is split at the mouth line into an UPPER half (skull, ears, back) and a LOWER half (jaw, belly, legs) so it can be ripped apart.
def _half(bm, y, keep_top):
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, y, 0), plane_no=(0, 1, 0), clear_inner=keep_top, clear_outer=not keep_top)
    return bm
def _ell(r, sc, y_cut=None, top=True, u=28, v=18):
    bm = g_sphere(r, u, v); bmesh.ops.scale(bm, vec=sc, verts=bm.verts)
    if y_cut is not None: _half(bm, y_cut, top)
    return bm
def _decal_shell(r, path, y_cut=None, top=True, sc=(1, 1, 1), off=(0, 0, 0), R0=None, zmin=0.25):
    R0 = R0 or r; bm = g_sphere(r, 40, 28); bmesh.ops.scale(bm, vec=sc, verts=bm.verts); uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            co = l.vert.co; l[uv].uv = ((co.x + off[0]) / (2 * R0 * 0.98) + 0.5, (co.y + off[1]) / (2 * R0 * 0.98) + 0.5)
    bmesh.ops.delete(bm, geom=[v_ for v_ in bm.verts if v_.co.z < zmin * r * sc[2]], context='VERTS')
    if y_cut is not None: _half(bm, y_cut, top)
    m = bpy.data.materials.new('decal'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.extension = 'CLIP'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.35
    b.inputs['Roughness'].default_value = 0.8; set_render_method(m, 'BLENDED' if False else 'DITHERED')
    return bm, m
def _static_mat():
    m = bpy.data.materials.new('static'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 180.0; n.inputs['Detail'].default_value = 0.0
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; r.color_ramp.elements[1].position = 0.5
    nt.links.new(n.outputs['Fac'], r.inputs[0]); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(r.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.4
    m['noise'] = n.name; return m
def _o(*a, **k):
    k.setdefault('ink', 0.006); return obj(*a, **k)
def make_dog(name='dog'):
    D = {}; G = grp(name); D['G'] = G
    U = grp(name + '_U', parent=G); L = grp(name + '_L', parent=G); D['U'] = U; D['L'] = L
    FUR = mat_toon('#33221b', 0.9, 0.03); BEL = mat_toon('#f3ebe0', 0.9, 0.03, emit='#f3ebe0', emit_s=0.25); HEAD = mat_toon('#f4ede4', 0.9, 0.03, emit='#f4ede4', emit_s=0.35)
    DARK = mat_toon('#5c6370', 0.85, 0.05); ST = _static_mat(); D['static'] = ST
    by, hy, hz, hr = 0.48, 0.74, 0.32, 0.22; CY = -0.07; cut_h = hy + CY; D['cut'] = (by, cut_h)
    # body: grey back on top, white belly below
    _o(name + '_back', _ell(1.0, (0.2, 0.19, 0.38), 0.0, True), FUR, loc=(0, by, -0.08), parent=U, smooth=True)
    _o(name + '_belly', _ell(1.0, (0.19, 0.17, 0.37), 0.0, False), BEL, loc=(0, by, -0.08), parent=L, smooth=True)
    # head (white face, flat-white style) split at the mouth line
    _o(name + '_skull', _ell(hr, (1, 0.95, 0.92), CY, True), HEAD, loc=(0, hy, hz), parent=U, smooth=True)
    _o(name + '_jaw', _ell(hr, (1, 0.95, 0.92), CY, False), HEAD, loc=(0, hy, hz), parent=L, smooth=True)
    _o(name + '_cap', _ell(hr * 1.015, (1.02, 0.8, 0.95), 0.12 * hr, True), FUR, loc=(0, hy + 0.035, hz - 0.035), parent=U, smooth=True)
    MZ = (0, -0.075, 0.13); MS = (0.125, 0.085, 0.13)
    _o(name + '_mzu', _ell(1.0, MS, CY - MZ[1], True), HEAD, loc=(0, hy + MZ[1], hz + MZ[2]), parent=U, smooth=True, ink=0.005)
    _o(name + '_mzl', _ell(1.0, MS, CY - MZ[1], False), HEAD, loc=(0, hy + MZ[1], hz + MZ[2]), parent=L, smooth=True, ink=0.005)
    _o(name + '_nose', _ell(1.0, (0.038, 0.028, 0.03)), mat_toon('#a8675a', 0.6, 0.2), loc=(0, hy + MZ[1] + 0.06, hz + MZ[2] + 0.115), parent=U, smooth=True, ink=0)
    D['mz'] = (MZ, MS)
    for sx in (-1, 1):   # long dark fur hanging at the sides of the head + white fluffy chest
        _o(name + '_side', _ell(1.0, (0.07, 0.2, 0.13)), FUR, loc=(sx * 0.2, hy - 0.06, hz - 0.06), rot=(0.2, 0, sx * 0.18), parent=U, smooth=True)
    _o(name + '_chest', _ell(1.0, (0.17, 0.2, 0.12), 0.0, False), BEL, loc=(0, by + 0.12, 0.18), parent=L, smooth=True)
    _o(name + '_chestu', _ell(1.0, (0.17, 0.2, 0.12), 0.0, True), BEL, loc=(0, by + 0.12, 0.18), parent=U, smooth=True)
    for sx in (-1, 1):   # pointed husky ears
        _o(name + '_ear', g_cone(0.09, 0.19, 4), FUR, loc=(sx * 0.15, hy + 0.2, hz - 0.08), rot=(-0.5, 0.6, -sx * 0.55), parent=U)
        _o(name + '_eari', g_cone(0.045, 0.12, 4), mat_toon('#c98a80', 0.9, 0.04), loc=(sx * 0.15, hy + 0.19, hz - 0.05), rot=(-0.3, 0.6, -sx * 0.55), parent=U, ink=0)
    # grin decal shells (closed / open), split the same way
    D['face'] = {}
    for k, fn in (('c', 'dog_grin.png'), ('o', 'dog_grin_open.png')):
        p = os.path.join(C3_TEX, fn)
        bu, m = _decal_shell(hr * 1.012, p, CY / 0.95, True); bl, _ = _decal_shell(hr * 1.012, p, CY / 0.95, False)
        D['face'][k] = (_o(f'{name}_fu{k}', bu, m, loc=(0, hy, hz), parent=U, ink=0, shadow=False),
                        _o(f'{name}_fl{k}', bl, m, loc=(0, hy, hz), parent=L, ink=0, shadow=False))
        for o_ in D['face'][k]: o_.scale = (1, 0.95, 0.92)
        MZ, MS = D['mz']; sc = (MS[0] * 1.02, MS[1] * 1.02, MS[2] * 1.02)
        mu, _ = _decal_shell(1.0, p, (CY - MZ[1]), True, sc=sc, off=MZ, R0=hr * 1.012, zmin=0.0)
        ml, _ = _decal_shell(1.0, p, (CY - MZ[1]), False, sc=sc, off=MZ, R0=hr * 1.012, zmin=0.0)
        D['face'][k] += (_o(f'{name}_mu{k}', mu, m, loc=(0, hy + MZ[1], hz + MZ[2]), parent=U, ink=0, shadow=False),
                         _o(f'{name}_ml{k}', ml, m, loc=(0, hy + MZ[1], hz + MZ[2]), parent=L, ink=0, shadow=False))
    # static where it tears (hidden until ripped)
    D['caps'] = [_o(name + '_s1', g_circle(0.19), ST, loc=(0, by, -0.08), rot=(P2, 0, 0), parent=U, ink=0),
                 _o(name + '_s2', g_circle(0.19), ST, loc=(0, by, -0.08), rot=(-P2, 0, 0), parent=L, ink=0),
                 _o(name + '_s3', g_circle(hr * 0.98), ST, loc=(0, cut_h, hz + 0.04), rot=(P2, 0, 0), parent=U, ink=0),
                 _o(name + '_s4', g_circle(hr * 0.98), ST, loc=(0, cut_h, hz + 0.04), rot=(-P2, 0, 0), parent=L, ink=0)]
    for o_ in D['caps']: o_.scale = (1, 1.9, 1) if o_.name.endswith(('s1', 's2')) else (1, 0.92, 1)
    # legs: hip pivots + thin limbs + paws (in the lower half)
    D['legs'] = []
    for sx, zz in ((-1, 0.17), (1, 0.17), (-1, -0.32), (1, -0.32)):
        h = grp(name + '_hip', loc=(sx * 0.11, 0.39, zz), parent=L)
        _o(name + '_leg', g_cyl(0.045, 0.04, 0.36, 10), FUR if zz < 0 else BEL, loc=(0, -0.18, 0), parent=h, smooth=True)
        _o(name + '_paw', _ell(1.0, (0.06, 0.04, 0.075)), BEL, loc=(0, -0.36, 0.02), parent=h, smooth=True)
        D['legs'].append(h)
    # tail: curled up husky tail
    D['muzzle'] = grp(name + '_muz', loc=(0, hy - 0.07, hz + 0.26), parent=U); D['mid'] = grp(name + '_mid', loc=(0, by, 0), parent=G)
    D['jawpt'] = grp(name + '_jpt', loc=(0, hy - 0.235, hz + 0.1), parent=L); D['toppt'] = grp(name + '_tpt', loc=(0, hy + 0.225, hz + 0.06), parent=U)
    # grip axes (points next to the contacts): finger direction over the curve of the head, and the outward normal
    D['jawfd'] = grp(name + '_jfd', loc=(0, hy - 0.235 + 0.12, hz + 0.1 + 0.3), parent=L); D['jawn'] = grp(name + '_jn', loc=(0, hy - 0.335, hz + 0.1), parent=L)
    D['topfd'] = grp(name + '_tfd', loc=(0, hy + 0.225 - 0.14, hz + 0.06 + 0.3), parent=U); D['topn'] = grp(name + '_tn', loc=(0, hy + 0.325, hz + 0.06), parent=U)
    tg = grp(name + '_tailp', loc=(0, by + 0.1, -0.42), parent=U); D['tail'] = tg
    _o(name + '_tail', g_tube([(0, 0, 0), (0, 0.14, -0.1), (0, 0.26, -0.04), (0, 0.28, 0.06)], 0.05), FUR, parent=tg, smooth=True)
    return D
def pose_dog(D, pos, yaw, t, run=0.0, rip=0.0, mouth=0.0, tilt=0.0, sit=0.0, show=True, f=0, pitch=0.0, roll=0.0, glow=0.0, flail=0.0):
    G = D['G']; G.location = pos; G.rotation_mode = 'YXZ'; G.rotation_euler = (math.radians(pitch), math.radians(yaw), math.radians(roll))
    for o_ in G.children_recursive: o_.hide_render = not show
    if not show: return
    op = mouth > 0.5
    for k, fs in D['face'].items():
        for o_ in fs: o_.hide_render = (k == 'o') != op
    by, cut_h = D['cut']
    # running gallop / idle breathing
    for i, h in enumerate(D['legs']):
        ph = t * 14 + (0 if i in (0, 3) else math.pi)
        h.rotation_euler = (0.7 * run * math.sin(ph) - sit * (1.2 if i >= 2 else -0.15) + flail * 0.9 * math.sin(t * 23 + i * 1.7), 0, flail * 0.4 * math.sin(t * 19 + i))
    D['tail'].rotation_euler = (0, 0, 0.4 * math.sin(t * (9 if run else 3)))
    bob = 0.04 * run * abs(math.sin(t * 14)) + 0.008 * math.sin(t * 3)
    D['U'].location = (0, bob + rip * 0.42, -rip * 0.08); D['U'].rotation_euler = (-tilt - rip * 0.45, 0, rip * 0.12)
    D['L'].location = (0, bob - rip * 0.02, rip * 0.1); D['L'].rotation_euler = (rip * 0.3, 0, -rip * 0.1)
    for o_ in D['caps']: o_.hide_render = rip < 0.02
    for k, fs in D['face'].items():   # the grin glows in the dark
        for o_ in fs:
            m = o_.data.materials[0]; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Strength'].default_value = 0.35 + 6.0 * glow
    n = D['static'].node_tree.nodes.get(D['static']['noise'])
    if n:
        n.noise_dimensions = '4D'; n.inputs[1].default_value = f * 0.37 if False else n.inputs[1].default_value
        for inp in n.inputs:
            if inp.name == 'W': inp.default_value = f * 0.37
