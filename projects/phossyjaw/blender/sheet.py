"""Phossy Jaw design sheet: semi-realistic stylised cast (reference look: big heads with painted faces, soft shading,
tailored Victorian clothes, warm key + cool rim). blender -b -P blender/sheet.py -- out.png [closeup]"""
import bpy, math, os, sys
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TEX = os.path.join(H, 'data', 'tex')
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/tmp/sheet.png'; MODE = argv[1] if len(argv) > 1 else 'lineup'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def hexc(h, a=1.0): h = h.lstrip('#'); return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4)) + (a,)
MATS = {}
def mat(col, rough=0.75, sheen=0.25, emit=None, es=0.0):
    k = (col, rough, emit, es)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(col); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Specular IOR Level'].default_value = 0.25
    if emit: b.inputs['Emission Color'].default_value = hexc(emit); b.inputs['Emission Strength'].default_value = es
    MATS[k] = m; return m
def skin_mat(name, skin, face_png, R, zc):
    m = bpy.data.materials.new('skin_' + name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links
    b = N['Principled BSDF']; b.inputs['Roughness'].default_value = 0.6; b.inputs['Subsurface Weight'].default_value = 0.15
    b.inputs['Subsurface Radius'].default_value = (0.02, 0.01, 0.006); b.inputs['Sheen Weight'].default_value = 0.2
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Object'], sp.inputs[0])
    cb = N.new('ShaderNodeCombineXYZ')
    mx = N.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = 0.5 / R; mx.inputs[2].default_value = 0.5
    Lk.new(sp.outputs['X'], mx.inputs[0]); Lk.new(mx.outputs[0], cb.inputs['X'])
    mz = N.new('ShaderNodeMath'); mz.operation = 'MULTIPLY_ADD'; mz.inputs[1].default_value = 0.5 / R; mz.inputs[2].default_value = 0.5 - zc * 0.5 / R
    Lk.new(sp.outputs['Z'], mz.inputs[0]); Lk.new(mz.outputs[0], cb.inputs['Y'])
    im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(face_png); im.extension = 'CLIP'; Lk.new(cb.outputs[0], im.inputs[0])
    fr = N.new('ShaderNodeMapRange'); fr.inputs['From Min'].default_value = 0.0; fr.inputs['From Max'].default_value = -0.45
    Lk.new(sp.outputs['Y'], fr.inputs['Value'])          # front of the head only (-Y)
    al = N.new('ShaderNodeMath'); al.operation = 'MULTIPLY'; Lk.new(im.outputs['Alpha'], al.inputs[0]); Lk.new(fr.outputs[0], al.inputs[1])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['A'].default_value = hexc(skin)
    Lk.new(al.outputs[0], mix.inputs['Factor']); Lk.new(im.outputs['Color'], mix.inputs['B']); Lk.new(mix.outputs['Result'], b.inputs['Base Color'])
    return m
def ob(name, kind, loc, scale=(1, 1, 1), rot=(0, 0, 0), m=None, parent=None, sub=2, seg=24, depth=1.0, r1=None, r2=None):
    if kind == 'sph': bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1)
    elif kind == 'cyl': bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=1, depth=1)
    elif kind == 'cone': bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r1, radius2=r2, depth=1)
    elif kind == 'cube': bpy.ops.mesh.primitive_cube_add(size=1)
    elif kind == 'tor': bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.25, major_segments=seg, minor_segments=10)
    o = bpy.context.active_object; o.name = name; o.location = loc; o.scale = scale; o.rotation_euler = rot
    if m: o.data.materials.append(m)
    if sub and kind in ('sph', 'cube', 'cyl', 'cone'):
        md = o.modifiers.new('s', 'SUBSURF'); md.levels = sub; md.render_levels = sub
    bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def limb(name, a, b, r0, r1, m, parent=None):
    a, b = Vector(a), Vector(b); d = b - a
    o = ob(name, 'cone', (a + b) / 2, m=m, parent=parent, sub=0, seg=28, r1=r0, r2=r1)
    o.scale = (1, 1, d.length); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    for p in (a, b): ob(name + 'j', 'sph', p, (r0 * 0.995,) * 3 if p == a else (r1 * 0.995,) * 3, m=m, parent=parent, sub=0, seg=28)
    return o
def cap(name, a, b, r, m, parent):
    a, b = Vector(a), Vector(b); d = b - a
    o = ob(name, 'sph', (a + b) / 2, (r, r, d.length / 2 + r * 0.55), m=m, parent=parent, sub=2, seg=20)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); return o
def hand(name, W, E, side, n, skin_m, parent, s=1.0, fdir=None):
    """Hand at wrist W, fingers continue the forearm (E->W); n = world palm normal."""
    f = (Vector(fdir) if fdir else Vector(W) - Vector(E)).normalized(); Z = -f; n = Vector(n)
    no = (n - n.dot(Z) * Z).normalized(); X = -side * no; Y = Z.cross(X)
    M = Matrix((X, Y, Z)).transposed().to_4x4(); M.translation = Vector(W) + f * 0.012 * s
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.parent = parent; e.matrix_basis = M
    P = -side                      # local +X*P is the palm side
    ob(name + 'palm', 'sph', (0, 0, -0.042 * s), (0.018 * s, 0.036 * s, 0.042 * s), m=skin_m, parent=e, sub=2)
    for i, (y, L, r) in enumerate([(-0.024, 1.0, 0.0085), (-0.008, 1.08, 0.0088), (0.008, 1.02, 0.0085), (0.023, 0.84, 0.0075)]):
        k0 = Vector((0, y * s, -0.078 * s)); k1 = k0 + Vector((P * 0.006, y * 0.08, -0.032 * L)) * s
        k2 = k1 + Vector((P * 0.016, y * 0.05, -0.024 * L)) * s
        cap(name + f'f{i}a', k0, k1, r * s, skin_m, e); cap(name + f'f{i}b', k1, k2, r * 0.9 * s, skin_m, e)
    t0 = Vector((P * 0.006, -0.026, -0.018)) * s; t1 = t0 + Vector((P * 0.012, -0.016, -0.028)) * s; t2 = t1 + Vector((P * 0.014, -0.004, -0.024)) * s
    cap(name + 'th0', t0, t1, 0.0115 * s, skin_m, e); cap(name + 'th1', t1, t2, 0.0095 * s, skin_m, e)
def person(name, x, P):
    """P: height h, head r, skin, face, outfit colours, hair style, hat, skirt."""
    root = bpy.data.objects.new(name, None); sc.collection.objects.link(root); root.location = (x, 0, 0)
    h = P['h']; hr = P['hr']; k = h / 1.5
    sk = skin_mat(name, P['skin'], os.path.join(TEX, f"face_{P["face"]}.png"), 1.0, -0.12); skp = mat(P['skin'], 0.6, 0.2)
    hz = h - hr * 1.05
    head = ob(name + '_head', 'sph', (0, 0, hz), (hr * 0.84, hr * 0.86, hr), m=sk, parent=root, sub=2, seg=48)
    pass
    if P.get('swell'): ob(name + '_swell', 'sph', (-hr * 0.42, -hr * 0.42, hz - hr * 0.35), (hr * 0.3, hr * 0.25, hr * 0.3), m=skp, parent=root, sub=2)
    for sx in (-1, 1): ob(name + '_ear', 'sph', (sx * hr * 0.86, 0.0, hz - hr * 0.05), (hr * 0.1, hr * 0.06, hr * 0.17), m=skp, parent=root, sub=1)
    ob(name + '_nose', 'sph', (0, -hr * 0.8, hz - hr * 0.36), (hr * 0.07, hr * 0.07, hr * 0.11), m=skp, parent=root, sub=2)
    nz = hz - hr * 0.95
    limb(name + '_neck', (0, 0.01, nz - 0.08 * k), (0, 0.01, nz + 0.05), 0.042 * k, 0.038 * k, skp, root)
    sz = nz - 0.1 * k; wz = sz - 0.32 * k; shw = P.get('shw', 0.16) * k
    top = mat(P['top']); bot = mat(P['bottom'])
    ob(name + '_torso', 'cyl', (0, 0.0, (sz + wz) / 2 - 0.01), (shw * 0.92, 0.095 * k, (sz - wz) + 0.1 * k), m=top, parent=root, sub=2, seg=24)
    ob(name + '_chest', 'sph', (0, 0.0, sz - 0.04 * k), (shw * 1.02, 0.1 * k, 0.09 * k), m=top, parent=root, sub=2)
    if P.get('skirt'):
        sk_ = ob(name + '_skirt', 'cone', (0, 0, wz / 2 + 0.03), m=bot, parent=root, sub=0, seg=48, r1=0.27 * k, r2=0.13 * k); sk_.scale = (1, 0.85, wz + 0.02)
        if P.get('apron'):
            ap = ob(name + '_apron', 'cube', (0, -0.165 * k, wz * 0.55), (0.24 * k, 0.012, wz * 0.95), (math.radians(-12), 0, 0), m=mat(P['apron'], 0.9), parent=root, sub=0)
            ob(name + '_bib', 'cube', (0, -0.1 * k, wz + 0.11 * k), (0.15 * k, 0.012, 0.16 * k), m=mat(P['apron'], 0.9), parent=root, sub=0)
        for sx in (-1, 1): ob(name + '_boot', 'sph', (sx * 0.06 * k, -0.05 * k, 0.03), (0.04 * k, 0.08 * k, 0.035 * k), m=mat('#2a1d16', 0.5), parent=root, sub=1)
    else:
        hip = wz - 0.04 * k; kz = hip * 0.5 + 0.02
        for sx in (-1, 1):
            limb(name + '_th', (sx * 0.07 * k, 0, hip), (sx * 0.075 * k, -0.01, kz), 0.06 * k, 0.05 * k, bot, root)
            leg = mat(P.get('socks', P['bottom']))
            limb(name + '_sh', (sx * 0.075 * k, -0.01, kz), (sx * 0.075 * k, 0.0, 0.07), 0.045 * k, 0.038 * k, leg, root)
            ob(name + '_boot', 'sph', (sx * 0.075 * k, -0.05 * k, 0.04), (0.045 * k, 0.09 * k, 0.04 * k), m=mat('#2a1d16', 0.5), parent=root, sub=1)
        ob(name + '_hips', 'sph', (0, 0, hip + 0.03), (shw * 0.85, 0.09 * k, 0.09 * k), m=bot, parent=root, sub=2)
    arm = mat(P.get('sleeve', P['top'])); pose = P.get('pose', 'hang')
    for sx in (-1, 1):
        S = (sx * shw, 0.0, sz - 0.02 * k)
        if pose == 'hips': E = (sx * (shw + 0.12 * k), -0.02, sz - 0.2 * k); W = (sx * (shw * 0.98), -0.02, wz + 0.05)
        elif pose == 'clasp': E = (sx * (shw + 0.03 * k), -0.03, sz - 0.25 * k); W = (sx * 0.035 * k, -0.15 * k + (0.012 * k if sx == 1 else 0), wz + 0.06 * k + (0.022 * k if sx == 1 else 0))
        elif pose == 'wave' and sx == 1: E = (sx * (shw + 0.16 * k), -0.02, sz - 0.08 * k); W = (sx * (shw + 0.2 * k), -0.04, sz + 0.2 * k)
        else: E = (sx * (shw + 0.03 * k), 0.0, sz - 0.25 * k); W = (sx * (shw + 0.04 * k), -0.03, sz - 0.5 * k)
        limb(name + '_ua', S, E, 0.045 * k, 0.038 * k, arm, root); limb(name + '_fa', E, W, 0.037 * k, 0.03 * k, arm, root)
        ob(name + '_cuff', 'sph', W, (0.032 * k,) * 3, m=arm, parent=root, sub=1)
        if pose == 'wave' and sx == 1: nn = (0, -1, 0)
        elif pose == 'clasp': nn = (0, 0.2, -1) if sx == 1 else (0, 0.2, 1)
        elif pose == 'hips': nn = (-sx, 0.0, 0)
        else: nn = (-sx, 0, 0)
        hand(name + f'_h{sx}', W, E, sx, nn, skp, root, k * 0.95, (sx * -0.25, -0.55, -1) if pose == 'hips' else None)
    # hair / hats
    hc = mat(P['hair'], 0.55, 0.4)
    st = P['hairstyle']
    if st in ('bun', 'girl'):
        ob(name + '_hair', 'sph', (0, hr * 0.1, hz + hr * 0.2), (hr * 0.9, hr * 0.94, hr * 0.92), (math.radians(14), 0, 0), m=hc, parent=root, sub=2)
        for sx in (-1, 1): ob(name + '_side', 'sph', (sx * hr * 0.6, -hr * 0.25, hz + hr * 0.5), (hr * 0.36, hr * 0.4, hr * 0.26), (0, sx * 0.6, 0), m=hc, parent=root, sub=2)
        ob(name + '_bun', 'sph', (0, hr * 0.85, hz + hr * 0.25), (hr * 0.38,) * 3, m=hc, parent=root, sub=2)
        if st == 'girl':
            for sx in (-1, 1): ob(name + '_lock', 'sph', (sx * hr * 0.82, -hr * 0.25, hz - hr * 0.5), (hr * 0.12, hr * 0.12, hr * 0.45), (0, -sx * 0.15, 0), m=hc, parent=root, sub=2)
            ob(name + '_scarf', 'sph', (0, hr * 0.3, hz + hr * 0.45), (hr * 0.94, hr * 0.85, hr * 0.62), (math.radians(30), 0, 0), m=mat(P['scarf'], 0.9), parent=root, sub=2)
    elif st == 'boy':
        ob(name + '_hair', 'sph', (0, hr * 0.1, hz + hr * 0.2), (hr * 0.9, hr * 0.94, hr * 0.9), (math.radians(14), 0, 0), m=hc, parent=root, sub=2)
    if P.get('hat') == 'flatcap':
        hm = mat(P['hatc'], 0.9)
        ob(name + '_cap', 'sph', (0, 0.0, hz + hr * 0.6), (hr * 1.0, hr * 1.05, hr * 0.42), m=hm, parent=root, sub=2)
        ob(name + '_peak', 'sph', (0, -hr * 0.85, hz + hr * 0.5), (hr * 0.6, hr * 0.35, hr * 0.08), (0.15, 0, 0), m=hm, parent=root, sub=2)
    if P.get('hat') == 'bowler':
        hm = mat('#1d1a1a', 0.45, 0.2)
        ob(name + '_crown', 'sph', (0, 0, hz + hr * 0.72), (hr * 0.82, hr * 0.85, hr * 0.62), m=hm, parent=root, sub=2)
        b_ = ob(name + '_brim', 'cyl', (0, 0, hz + hr * 0.52), (hr * 1.15, hr * 1.2, 0.012), m=hm, parent=root, sub=1)
        ob(name + '_band', 'cyl', (0, 0, hz + hr * 0.6), (hr * 0.84, hr * 0.87, 0.03), m=mat('#4a1e1e', 0.6), parent=root, sub=0)
    if P.get('shawl'):
        sh = ob(name + '_shawl', 'sph', (0, 0.0, sz - 0.03 * k), (shw * 1.25, 0.14 * k, 0.12 * k), m=mat(P['shawl'], 0.95), parent=root, sub=2)
    if P.get('braces'):
        for sx in (-1, 1): ob(name + '_brace', 'cube', (sx * 0.05 * k, -0.098 * k, (sz + wz) / 2), (0.014 * k, 0.01, sz - wz), m=mat('#3a2a20'), parent=root, sub=0)
    if P.get('waistcoat'):
        ob(name + '_vest', 'cyl', (0, -0.006, (sz + wz) / 2 - 0.02), (shw * 0.8, 0.093 * k, (sz - wz) * 0.9), m=mat(P['waistcoat'], 0.7), parent=root, sub=2, seg=24)
        ob(name + '_shirt', 'cube', (0, -0.104 * k, sz - 0.06 * k), (0.06 * k, 0.01, 0.12 * k), m=mat('#eeeae0'), parent=root, sub=0)
        pass  # ob(name + '_chain', 'tor', (0.04 * k, -0.11 * k, wz + 0.1 * k), (0.035 * k, 0.01, 0.02 * k), (math.pi / 2, 0, 0), m=mat('#d4a640', 0.3), parent=root)
    root.rotation_euler = (0, 0, math.radians(P.get('turn', 0)))
    return root
CAST = [
    ('Ada', dict(h=1.5, hr=0.165, skin='#eecbb4', face='ada', top='#6d5a4e', sleeve='#6d5a4e', bottom='#4e4440', skirt=1, apron='#d8cdb8', hair='#8a4a2a',
                 hairstyle='girl', scarf='#8a6a55', shawl='#5b4a52', pose='clasp', turn=8)),
    ('Tom', dict(h=1.12, hr=0.15, skin='#f0d0b8', face='tom', top='#d9d2c0', bottom='#5a4c3e', socks='#6a6a72', hair='#b07040', hairstyle='boy', hat='flatcap',
                 hatc='#5a5248', braces=1, pose='wave', shw=0.13, turn=-6)),
    ('Mother', dict(h=1.62, hr=0.16, skin='#e2bea4', face='mother', top='#2c3550', sleeve='#2c3550', bottom='#2c3550', skirt=1, hair='#5a3a28', hairstyle='bun',
                    shawl='#7c7a78', pose='clasp', turn=10)),
    ('Foreman', dict(h=1.78, hr=0.165, skin='#d6a88c', face='foreman', top='#3a3430', sleeve='#3a3430', bottom='#2e2a28', hair='#2a2220', hairstyle='boy',
                     hat='bowler', waistcoat='#5a3a2a', pose='hips', shw=0.19, turn=-10)),
]
if MODE == 'sick':
    CAST = [('Ada', dict(CAST[0][1], face='ada', turn=0)), ('Ada2', dict(CAST[0][1], face='ada_sick', swell=1, turn=0)), ('Ada3', dict(CAST[0][1], face='ada_glow', swell=1, turn=0))]
xs = [-1.1, -0.35, 0.4, 1.2] if MODE == 'lineup' else [-0.6, 0.0, 0.6]
for (n, P), x in zip(CAST, xs): person(n, x, P)
# stage: brick wall + floorboards (factory)
wall = mat('#5a3f34', 0.95, 0.0); floor_ = mat('#3a2c24', 0.9, 0.0)
ob('floor', 'cube', (0, 0.5, -0.01), (8, 6, 0.02), m=floor_, sub=0)
ob('wall', 'cube', (0, 1.6, 2), (8, 0.1, 4), m=wall, sub=0)
for r in range(26):
    ob(f'mort{r}', 'cube', (0, 1.54, 0.08 + r * 0.15), (8, 0.01, 0.012), m=mat('#3a2a24', 1.0, 0.0), sub=0)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = hexc('#1a1820'); w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
def light(kind, loc, rot, e, col, size=1.0):
    d = bpy.data.lights.new(kind, kind); d.energy = e; d.color = col
    if kind == 'AREA': d.size = size
    o = bpy.data.objects.new(kind, d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
light('AREA', (-2.0, -2.6, 2.6), (math.radians(55), 0, math.radians(-38)), 260, (1.0, 0.86, 0.7), 3.0)      # warm key (window/gas lamp)
light('AREA', (2.6, 0.8, 2.2), (math.radians(70), 0, math.radians(110)), 200, (0.6, 0.75, 1.0), 1.5)      # cool rim
light('AREA', (0.5, -3.5, 1.0), (math.radians(85), 0, 0), 90, (1.0, 0.95, 0.9), 3.0)                      # soft fill
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
if MODE == 'lineup': co.location = (0.05, -4.6, 1.05); co.rotation_euler = (math.radians(88), 0, 0); cam.lens = 40
elif MODE == 'hands': co.location = (0.05, -2.4, 1.0); co.rotation_euler = (math.radians(90), 0, 0); cam.lens = 42
else: co.location = (0.0, -3.0, 1.2); co.rotation_euler = (math.radians(90), 0, 0); cam.lens = 75
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 48
try: sc.eevee.use_gtao = True; sc.eevee.use_soft_shadows = True
except Exception: pass
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
sc.render.resolution_x, sc.render.resolution_y = (1600, 1000) if MODE == 'lineup' else (1500, 700)
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
