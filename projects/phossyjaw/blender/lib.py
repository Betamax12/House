"""Shared Blender helpers for Phossy Jaw (semi-realistic painted look)."""
import bpy, math, os
from mathutils import Vector, Matrix, Euler, Quaternion
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TEX = os.path.join(H, 'data', 'tex')
EXPR = ['neutral', 'happy', 'sad', 'scared', 'pain', 'blink']
def sc(): return bpy.context.scene
def hexc(h, a=1.0): h = h.lstrip('#'); return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4)) + (a,)
MATS = {}
def mat(col, rough=0.75, sheen=0.25, emit=None, es=0.0, metal=0.0, alpha=1.0):
    k = (col, rough, emit, es, metal, alpha)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(col); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Specular IOR Level'].default_value = 0.25; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = hexc(emit); b.inputs['Emission Strength'].default_value = es
    if alpha < 1: b.inputs['Alpha'].default_value = alpha; m.blend_method = 'BLEND'; m.shadow_method = 'NONE'
    MATS[k] = m; return m
def emat(col, strength=3.0, alpha=1.0):
    """Pure emission (flames, glows, screens); alpha < 1 blends."""
    m = bpy.data.materials.new('E' + col); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    N.remove(N['Principled BSDF']); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = hexc(col); e.inputs[1].default_value = strength
    out = N['Material Output']
    if alpha < 1:
        t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
        L.new(t.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0]); m.blend_method = 'BLEND'; m.shadow_method = 'NONE'
    else: L.new(e.outputs[0], out.inputs[0])
    return m
def objcol_mat(name, emit_k=0.0, rough=0.6):
    """Base colour from the object's (keyable) colour, so cells / props can change colour over time."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N['Principled BSDF']; oi = N.new('ShaderNodeObjectInfo'); L.new(oi.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if emit_k: L.new(oi.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit_k
    return m
def face_mat(name, skin, base, R=1.0, zc=-0.12):
    """Head material: planar face decal on the front; expression switched by the keyable 'expr' value node (EXPR order)."""
    m = bpy.data.materials.new('face_' + name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links
    b = N['Principled BSDF']; b.inputs['Roughness'].default_value = 0.6; b.inputs['Subsurface Weight'].default_value = 0.12
    b.inputs['Subsurface Radius'].default_value = (0.02, 0.01, 0.006); b.inputs['Sheen Weight'].default_value = 0.2
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Object'], sp.inputs[0])
    cb = N.new('ShaderNodeCombineXYZ')
    mx = N.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = 0.5 / R; mx.inputs[2].default_value = 0.5
    Lk.new(sp.outputs['X'], mx.inputs[0]); Lk.new(mx.outputs[0], cb.inputs['X'])
    mz = N.new('ShaderNodeMath'); mz.operation = 'MULTIPLY_ADD'; mz.inputs[1].default_value = 0.5 / R; mz.inputs[2].default_value = 0.5 - zc * 0.5 / R
    Lk.new(sp.outputs['Z'], mz.inputs[0]); Lk.new(mz.outputs[0], cb.inputs['Y'])
    ev = N.new('ShaderNodeValue'); ev.name = 'expr'; ev.outputs[0].default_value = 0.0
    col = None; alp = None
    for i, e in enumerate(EXPR):
        p = os.path.join(TEX, f'face_{base}_{e}.png')
        if not os.path.exists(p): continue
        im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(p, check_existing=True); im.extension = 'CLIP'; Lk.new(cb.outputs[0], im.inputs[0])
        if col is None: col, alp = im.outputs['Color'], im.outputs['Alpha']; continue
        cmp_ = N.new('ShaderNodeMath'); cmp_.operation = 'COMPARE'; cmp_.inputs[1].default_value = float(i); cmp_.inputs[2].default_value = 0.5
        Lk.new(ev.outputs[0], cmp_.inputs[0])
        mc = N.new('ShaderNodeMix'); mc.data_type = 'RGBA'; Lk.new(cmp_.outputs[0], mc.inputs['Factor']); Lk.new(col, mc.inputs['A']); Lk.new(im.outputs['Color'], mc.inputs['B'])
        ma = N.new('ShaderNodeMix'); ma.data_type = 'FLOAT'; Lk.new(cmp_.outputs[0], ma.inputs['Factor']); Lk.new(alp, ma.inputs['A']); Lk.new(im.outputs['Alpha'], ma.inputs['B'])
        col, alp = mc.outputs['Result'], ma.outputs['Result']
    fr = N.new('ShaderNodeMapRange'); fr.inputs['From Min'].default_value = 0.0; fr.inputs['From Max'].default_value = -0.45
    Lk.new(sp.outputs['Y'], fr.inputs['Value'])
    al = N.new('ShaderNodeMath'); al.operation = 'MULTIPLY'; Lk.new(alp, al.inputs[0]); Lk.new(fr.outputs[0], al.inputs[1])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['A'].default_value = hexc(skin)
    Lk.new(al.outputs[0], mix.inputs['Factor']); Lk.new(col, mix.inputs['B']); Lk.new(mix.outputs['Result'], b.inputs['Base Color'])
    if 'glow' in base:   # the phosphorescence actually glows in the dark
        g = N.new('ShaderNodeSeparateColor'); Lk.new(col, g.inputs[0])
        gm = N.new('ShaderNodeMath'); gm.operation = 'SUBTRACT'; Lk.new(g.outputs[1], gm.inputs[0]); Lk.new(g.outputs[0], gm.inputs[1])
        gk = N.new('ShaderNodeMath'); gk.operation = 'MULTIPLY'; gk.inputs[1].default_value = 2.2; Lk.new(gm.outputs[0], gk.inputs[0])
        g2 = N.new('ShaderNodeMath'); g2.operation = 'MULTIPLY'; Lk.new(gk.outputs[0], g2.inputs[0]); Lk.new(al.outputs[0], g2.inputs[1])
        gv = N.new('ShaderNodeValue'); gv.name = 'glow'; gv.outputs[0].default_value = 1.0
        g3 = N.new('ShaderNodeMath'); g3.operation = 'MULTIPLY'; Lk.new(g2.outputs[0], g3.inputs[0]); Lk.new(gv.outputs[0], g3.inputs[1])
        b.inputs['Emission Color'].default_value = hexc('#7dffa0'); Lk.new(g3.outputs[0], b.inputs['Emission Strength'])
    return m
def ob(name, kind, loc, scale=(1, 1, 1), rot=(0, 0, 0), m=None, parent=None, sub=2, seg=24, r1=None, r2=None, depth=1.0):
    if kind == 'sph': bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(8, seg // 2), radius=1)
    elif kind == 'cyl': bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=1, depth=1)
    elif kind == 'cone': bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r1, radius2=r2, depth=depth)
    elif kind == 'cube': bpy.ops.mesh.primitive_cube_add(size=1)
    elif kind == 'plane': bpy.ops.mesh.primitive_plane_add(size=1)
    elif kind == 'tor': bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=r1 or 0.25, major_segments=seg, minor_segments=10)
    o = bpy.context.active_object; o.name = name; o.location = loc; o.scale = scale; o.rotation_euler = rot
    if m: o.data.materials.append(m)
    if sub and kind in ('sph', 'cube', 'cyl', 'cone'):
        md = o.modifiers.new('s', 'SUBSURF'); md.levels = min(sub, 1); md.render_levels = sub
    if kind != 'plane' and kind != 'cube': bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); sc().collection.objects.link(e); e.location = loc; e.rotation_euler = rot
    if parent: e.parent = parent
    return e
def limb(name, a, b, r0, r1, m, parent=None, joints=True):
    a, b = Vector(a), Vector(b); d = b - a
    o = ob(name, 'cone', (a + b) / 2, m=m, parent=parent, sub=0, seg=24, r1=r0, r2=r1)
    o.scale = (1, 1, d.length); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    if joints:
        for p, r in ((a, r0), (b, r1)): ob(name + 'j', 'sph', p, (r * 0.995,) * 3, m=m, parent=parent, sub=0, seg=20)
    return o
def cap(name, a, b, r, m, parent):
    a, b = Vector(a), Vector(b); d = b - a
    o = ob(name, 'sph', (a + b) / 2, (r, r, d.length / 2 + r * 0.55), m=m, parent=parent, sub=1, seg=14)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); return o
def hand(name, side, skin_m, parent, s=1.0, fist=False):
    """Hand in the wrist's local frame: fingers along -Z, palm toward -X*side (the body when the arm hangs), thumb forward (-Y)."""
    P = -side; e = empty(name, (0, 0, -0.012 * s), parent)
    ob(name + 'palm', 'sph', (0, 0, -0.042 * s), (0.018 * s, 0.036 * s, 0.042 * s), m=skin_m, parent=e, sub=1, seg=16)
    for i, (y, L, r) in enumerate([(-0.024, 1.0, 0.0085), (-0.008, 1.08, 0.0088), (0.008, 1.02, 0.0085), (0.023, 0.84, 0.0075)]):
        k0 = Vector((0, y * s, -0.078 * s))
        if fist:
            k1 = k0 + Vector((P * 0.026, 0, -0.012)) * s; k2 = k1 + Vector((P * 0.006, 0, 0.022)) * s
        else:
            k1 = k0 + Vector((P * 0.006, y * 0.08, -0.032 * L)) * s; k2 = k1 + Vector((P * 0.016, y * 0.05, -0.024 * L)) * s
        cap(name + f'f{i}a', k0, k1, r * s, skin_m, e); cap(name + f'f{i}b', k1, k2, r * 0.9 * s, skin_m, e)
    if fist:   # thumb up
        t0 = Vector((P * 0.01, -0.03, -0.045)) * s; t1 = t0 + Vector((0, -0.03, 0.004)) * s; t2 = t1 + Vector((0, -0.026, 0.0)) * s
    else:
        t0 = Vector((P * 0.006, -0.026, -0.018)) * s; t1 = t0 + Vector((P * 0.012, -0.016, -0.028)) * s; t2 = t1 + Vector((P * 0.014, -0.004, -0.024)) * s
    cap(name + 'th0', t0, t1, 0.0115 * s, skin_m, e); cap(name + 'th1', t1, t2, 0.0095 * s, skin_m, e)
    return e
def light(name, kind, loc, rot=(0, 0, 0), e=100, col=(1, 1, 1), size=1.0, spot=None, shadow=True):
    d = bpy.data.lights.new(name, kind); d.energy = e; d.color = col
    if kind == 'AREA': d.size = size
    if kind in ('POINT', 'SPOT'): d.shadow_soft_size = size
    if kind == 'SPOT' and spot: d.spot_size = spot
    d.use_shadow = shadow
    o = bpy.data.objects.new(name, d); sc().collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    return o
def aim(o, target):
    d = Vector(target) - o.location; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('-Z', 'Y')
def text(name, body, loc, size=0.3, m=None, font='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', extrude=0.02, bevel=0.004, align='CENTER', rot=(math.pi / 2, 0, 0), parent=None):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.extrude = extrude; cu.bevel_depth = bevel
    try: cu.font = bpy.data.fonts.load(font, check_existing=True)
    except Exception: pass
    o = bpy.data.objects.new(name, cu); sc().collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def key(o, path, f, val=None, interp='BEZIER', idx=-1, easing=None):
    if val is not None: setattr(o, path, val)
    o.keyframe_insert(path, index=idx, frame=f)
    ad = o.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            if fc.data_path == path and (idx < 0 or fc.array_index == idx):
                for kp in fc.keyframe_points:
                    if abs(kp.co[0] - f) < 0.01:
                        kp.interpolation = interp
                        if easing: kp.easing = easing
def node_key(m, node, f, v, interp='CONSTANT'):
    n = m.node_tree.nodes[node]; n.outputs[0].default_value = v; n.outputs[0].keyframe_insert('default_value', frame=f)
    for fc in m.node_tree.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            if abs(kp.co[0] - f) < 0.01 and fc.data_path.startswith(f'nodes["{node}"]'): kp.interpolation = interp
