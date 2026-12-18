# Blender stage, part 1: render setup, toon materials, ink outlines, geometry helpers.
# The 3D world is built from simple shapes in three.js Y-up coordinates (under ROOT) so the camera plan from the browser
# drops straight in. Characters stay 2D cards; everything else is real 3D.
# Run (after build.py):  blender -b -P scene.py -- --data data --out frames --frames 0-449 [--engine EEVEE|CYCLES|WORKBENCH] [--scale 1.0] [--samples 16] [--resume]
#              demo:     blender -b -P scene.py -- --demo --out demo [--demo-n 3]  (no browser export needed: an orbit of each example set, N frames each)
import bpy, bmesh, json, math, os, sys, random
from mathutils import Vector, Quaternion, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d):
    return argv[argv.index(k) + 1] if k in argv else d
DATA = os.path.abspath(arg('--data', 'out')); OUT = os.path.abspath(arg('--out', 'frames'))
ENGINE = arg('--engine', 'EEVEE'); SCALE = float(arg('--scale', '1')); SAMPLES = int(arg('--samples', '16'))
spec = arg('--frames', '0-449'); FR = []
for part in spec.split(','):
    if '-' in part: a, b = map(int, part.split('-')); FR += list(range(a, b + 1))
    else: FR.append(int(part))
RESUME = '--resume' in argv
INKX = float(arg('--ink', '2.6'))
os.makedirs(OUT, exist_ok=True)
DEMO = '--demo' in argv
FRAMES = [] if DEMO else json.load(open(os.path.join(DATA, 'frames.json')))
ASPECT = arg('--aspect', '9:16')   # 9:16 Shorts or 16:9 longform

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.resolution_x, S.render.resolution_y = (int(1080 * SCALE), int(1920 * SCALE)) if ASPECT == '9:16' else (int(1920 * SCALE), int(1080 * SCALE))
S.render.fps = 30
S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; S.view_settings.exposure = 0.45
if ENGINE == 'WORKBENCH':   # fast motion proxy for the QA gate only
    S.render.engine = 'BLENDER_WORKBENCH'; S.display.shading.light = 'STUDIO'; S.display.shading.color_type = 'TEXTURE'
    S.display.render_aa = 'OFF'
elif ENGINE == 'CYCLES':
    S.render.engine = 'CYCLES'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True
    try:
        pref = bpy.context.preferences.addons['cycles'].preferences; pref.compute_device_type = 'CUDA'; pref.get_devices()
        for d in pref.devices: d.use = True
        S.cycles.device = 'GPU' if any(d.type != 'CPU' for d in pref.devices) else 'CPU'
    except Exception: S.cycles.device = 'CPU'
else:
    S.render.engine = 'BLENDER_EEVEE'
    ee = S.eevee
    for k, v in [('taa_render_samples', SAMPLES), ('use_shadows', True), ('use_raytracing', True), ('shadow_ray_count', 2), ('shadow_step_count', 6), ('use_gtao', True)]:
        try: setattr(ee, k, v)
        except Exception: pass
    try: ee.ray_tracing_options.resolution_scale = '2'
    except Exception: pass

def hexc(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (a,)   # sRGB -> linear

# ---------------- world light ----------------
W = bpy.data.worlds.new('W'); S.world = W; W.use_nodes = True
bg = W.node_tree.nodes['Background']; bg.inputs[0].default_value = hexc('#c9b8b0'); bg.inputs[1].default_value = 0.5

# ---------------- materials ----------------
MATS = {}
def set_render_method(m, mode):
    """Transparency mode that works on Blender 4.2+ (surface_render_method) and older EEVEE (blend_method)."""
    try: m.surface_render_method = mode; return
    except Exception: pass
    try: m.blend_method = {'DITHERED': 'HASHED', 'BLENDED': 'BLEND'}.get(mode, mode); m.shadow_method = 'HASHED'
    except Exception: pass
def mat_toon(col, rough=0.62, spec=0.18, emit=None, emit_s=0.0):
    key = ('t', col, rough, spec, emit, emit_s)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('m_' + col); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = rough
    try: b.inputs['Specular IOR Level'].default_value = spec
    except Exception: pass
    if emit: b.inputs['Emission Color'].default_value = hexc(emit); b.inputs['Emission Strength'].default_value = emit_s
    MATS[key] = m; return m
def mat_emit(col, s=3.0):
    key = ('e', col, s)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('e_' + col); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = hexc(col); e.inputs[1].default_value = s
    nt.links.new(e.outputs[0], o.inputs[0]); MATS[key] = m; return m
IMGS = {}
def img(path):
    if path not in IMGS: IMGS[path] = bpy.data.images.load(path, check_existing=True)
    return IMGS[path]
def mat_tex(name, rep=(1, 1), alpha=False, unlit=False, rough=0.62):
    key = ('x', name, rep, alpha, unlit)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('x_' + name); m.use_nodes = True; nt = m.node_tree
    p = os.path.join(DATA, 'tex', name + '.png')
    if not os.path.exists(p): return mat_toon('#d9a32e' if name == 'coin' else '#8fbf6a' if name == 'bill' else '#e9e1d2')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(p)
    if rep != (1, 1):
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (rep[0], rep[1], 1)
        nt.links.new(tc.outputs['UV'], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0])
    b = nt.nodes['Principled BSDF']; nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if unlit: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.12
    if alpha:
        nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
        set_render_method(m, 'DITHERED')
    MATS[key] = m; return m
def mat_fade(col, emit=False):
    m = bpy.data.materials.new('f_' + col); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = 0.8
    if emit: b.inputs['Emission Color'].default_value = hexc(col); b.inputs['Emission Strength'].default_value = 1.2
    set_render_method(m, 'BLENDED')
    return m
def set_alpha(m, a): m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = max(0.0, min(1.0, a))
# ink outline (inverted hull): dark where the hull faces away from us, invisible where it faces us
INK = bpy.data.materials.new('ink'); INK.use_nodes = True; nt = INK.node_tree; nt.nodes.clear()
_o = nt.nodes.new('ShaderNodeOutputMaterial'); _e = nt.nodes.new('ShaderNodeEmission'); _e.inputs[0].default_value = hexc('#1c1410'); _e.inputs[1].default_value = 1.0
_t = nt.nodes.new('ShaderNodeBsdfTransparent'); _g = nt.nodes.new('ShaderNodeNewGeometry'); _mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(_g.outputs['Backfacing'], _mx.inputs[0]); nt.links.new(_e.outputs[0], _mx.inputs[1]); nt.links.new(_t.outputs[0], _mx.inputs[2]); nt.links.new(_mx.outputs[0], _o.inputs[0])
set_render_method(INK, 'DITHERED')
INK.use_backface_culling = False
try: INK.use_backface_culling_shadow = True
except Exception: pass

# ---------------- geometry (built in three.js Y-up coordinates under a root rotated +90 deg on X) ----------------
ROOT = bpy.data.objects.new('ROOT', None); S.collection.objects.link(ROOT); ROOT.rotation_euler = (math.pi / 2, 0, 0)
def grp(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); S.collection.objects.link(e); e.parent = parent or ROOT; e.rotation_mode = 'ZYX'; e.location = loc; e.rotation_euler = rot; return e
def bm_rotx(bm, ang): bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, 'X'))
def g_box(w, h, d):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True); bmesh.ops.scale(bm, vec=(w, h, d), verts=bm.verts); return bm
def g_cyl(rt, rb, h, seg=20, caps=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=rb, radius2=rt, depth=h, calc_uvs=True); bm_rotx(bm, -math.pi / 2); return bm
def g_sphere(r, u=16, v=10):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r, calc_uvs=True); return bm
def g_plane(w, h):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
    for l, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): l[uv].uv = c
    return bm
def g_circle(r, seg=48):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); c = bm.verts.new((0, 0, 0)); ring = [bm.verts.new((math.cos(a) * r, math.sin(a) * r, 0)) for a in [i / seg * 2 * math.pi for i in range(seg)]]
    for i in range(seg):
        f = bm.faces.new([c, ring[i], ring[(i + 1) % seg]])
        for l in f.loops: x, y, _ = l.vert.co; l[uv].uv = (0.5 + x / (2 * r), 0.5 + y / (2 * r))
    return bm
def g_ring(ri, ro, seg=32):
    bm = bmesh.new(); A = [bm.verts.new((math.cos(i / seg * 2 * math.pi) * ri, math.sin(i / seg * 2 * math.pi) * ri, 0)) for i in range(seg)]
    B = [bm.verts.new((math.cos(i / seg * 2 * math.pi) * ro, math.sin(i / seg * 2 * math.pi) * ro, 0)) for i in range(seg)]
    for i in range(seg): bm.faces.new([A[i], B[i], B[(i + 1) % seg], A[(i + 1) % seg]])
    return bm
def g_torus(R, r, tseg=32, rseg=8, arc=2 * math.pi):
    bm = bmesh.new(); closed = arc >= 2 * math.pi - 1e-6; n = tseg if closed else tseg + 1; rows = []
    for i in range(n):
        a = i / tseg * arc; row = []
        for j in range(rseg):
            b = j / rseg * 2 * math.pi; row.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        rows.append(row)
    for i in range(tseg if closed else tseg):
        A, B = rows[i], rows[(i + 1) % n]
        for j in range(rseg): bm.faces.new([A[j], B[j], B[(j + 1) % rseg], A[(j + 1) % rseg]])
    return bm
def g_cone(r, h, seg=12, open_end=False):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=not open_end, cap_tris=True, segments=seg, radius1=r, radius2=0.0, depth=h); bm_rotx(bm, -math.pi / 2); return bm
def g_octa(r):
    bm = bmesh.new(); P = [(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)]; v = [bm.verts.new(p) for p in P]
    for a, b, c in [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]: bm.faces.new([v[a], v[b], v[c]])
    return bm
def g_tube(pts, r, seg=8):
    bm = bmesh.new(); rings = []
    for i, p in enumerate(pts):
        p = Vector(p); d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0)); n1 = d.cross(up).normalized(); n2 = d.cross(n1)
        rings.append([bm.verts.new(p + (n1 * math.cos(j / seg * 6.283) + n2 * math.sin(j / seg * 6.283)) * r) for j in range(seg)])
    for i in range(len(rings) - 1):
        for j in range(seg): bm.faces.new([rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % seg], rings[i][(j + 1) % seg]])
    return bm
MESHES = {}
def obj(name, bm, mats, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, ink=0.012, share=None, smooth=False, shadow=True):
    if share and share in MESHES: me = MESHES[share]
    else:
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        if smooth:
            for p in me.polygons: p.use_smooth = True
        for m in (mats if isinstance(mats, list) else [mats]): me.materials.append(m)
        if ink: me.materials.append(INK)
        if share: MESHES[share] = me
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.parent = parent or ROOT; o.rotation_mode = 'ZYX'; o.location = loc; o.rotation_euler = rot
    if ink:
        md = o.modifiers.new('ink', 'SOLIDIFY'); md.thickness = ink * INKX; md.offset = 1.0; md.use_flip_normals = True; md.use_rim = False
        md.material_offset = len(me.materials) - 1
    if not shadow:   # Blender 4.2+: object flag; Blender < 4.2 EEVEE: shadows are per material
        try: o.visible_shadow = False
        except Exception: pass
        for m in me.materials:
            try: m.shadow_method = 'NONE'
            except Exception: pass
    return o
def mesh_from(bm, name='tmp'): return bm
R = random.Random(11).random
P2 = math.pi / 2


# 3D Ricks-style characters (replaces the flat 2D cards). Appended after parts/a_lib.py.
# Look (matched to the user's 2026-12 reference clip): pear-shaped soft-shaded body with the outfit painted on the front,
# round white head with a thick ink outline and the rick.js face as a decal, 3D bowl hair / hats, thin black noodle limbs
# with small dark hands and shoes. Characters can be seen from any angle, walk with bent knees, lean, kneel, bend over
# laughing, stand hands-on-hips, point, scratch their head.
# Coordinates: three.js Y-up under ROOT (x right, y up, +z = the character's front at yaw 0). Units: metres.
# Textures: tools/faces3d.cjs renders face_<char>_<expr>.png and body_<char>_<front|back>.png from the project's toon.js.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Euler

C3 = dict(LEG=0.7, BH=0.68, BWB=0.25, BWT=0.17, BD=0.2, RH=0.255, LIMB=0.025, ARM=0.024, HAND=0.034, LINE='#2b1f1c')
# 2026-12 railroad-reference pass: flat unshaded white heads (a drawn face, not a plastic ball), thinner ink, small hands,
# small shoes, hats on most characters, face-tint + steam gags, and pose-to-pose acting (snap, then hold) instead of wobble.
INKW = dict(head=0.0088, body=0.0076)   # measured on the reference: head ink ~3.3% of head width (thick), limbs solid with no outline
HEAD_WHITE = '#f6f4f0'
C3_TEX = os.path.abspath(arg('--chars', 'chars' if DEMO else os.path.join(DATA, 'chars')))

def _soften(m, edge=0.25, rough=0.9, spec=0.04, sheen=0.12):
    """Soft rounded look (user's reference): matte surface, colour darkens gently toward the silhouette, faint sheen."""
    nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    if b is None or m.get('soft'): return m
    m['soft'] = 1; b.inputs['Roughness'].default_value = rough
    for k_, v_ in (('Specular IOR Level', spec), ('Sheen Weight', sheen), ('Sheen Roughness', 0.6), ('Coat Weight', 0.0)):
        try: b.inputs[k_].default_value = v_
        except Exception: pass
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.45
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 1.0 - edge
    nt.links.new(lw.outputs['Facing'], mr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    bc = b.inputs['Base Color']
    if bc.is_linked: src = bc.links[0].from_socket; nt.links.remove(bc.links[0]); nt.links.new(src, mx.inputs['A'])
    else: mx.inputs['A'].default_value = tuple(bc.default_value)
    cb = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(mr.outputs[0], cb.inputs[i]) for i in range(3)]
    nt.links.new(cb.outputs[0], mx.inputs['B']); nt.links.new(mx.outputs['Result'], bc)
    return m
SOFT = {}
def mat_soft(col, edge=0.22):
    k = (col, edge)
    if k not in SOFT:
        m = SOFT[k] = _soften(mat_toon(col, 0.9, 0.04).copy(), edge, rough=0.8, spec=0.06, sheen=0.0)
        try: m.shadow_method = 'NONE'
        except Exception: pass
    return SOFT[k]

def _img(path):
    return bpy.data.images.load(path, check_existing=True) if os.path.exists(path) else None

def _proj_uv(nt, sx, ox, sy, oy):
    """UV from object coords: u = x*sx + ox, v = y*sy + oy."""
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = sx; mu.inputs[2].default_value = ox; nt.links.new(sp.outputs['X'], mu.inputs[0])
    mv = nt.nodes.new('ShaderNodeMath'); mv.operation = 'MULTIPLY_ADD'; mv.inputs[1].default_value = sy; mv.inputs[2].default_value = oy; nt.links.new(sp.outputs['Y'], mv.inputs[0])
    cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(mu.outputs[0], cb.inputs[0]); nt.links.new(mv.outputs[0], cb.inputs[1])
    return cb.outputs[0], tc

def _front_mask(nt, tc, lo=-0.05, hi=0.25):
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Normal'], sp.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = lo; mr.inputs['From Max'].default_value = hi
    nt.links.new(sp.outputs['Z'], mr.inputs['Value']); return mr.outputs['Result']

def mat_body(name, top, pants):
    """Outfit texture on the front, plain top/pants on the back, soft shading."""
    m = bpy.data.materials.new('body_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.7
    try: b.inputs['Specular IOR Level'].default_value = 0.15
    except Exception: pass
    fr, bk = _img(os.path.join(C3_TEX, f'body_{name}_front.png')), _img(os.path.join(C3_TEX, f'body_{name}_back.png'))
    if not fr: b.inputs['Base Color'].default_value = hexc(top); return _soften(m, 0.28)
    # texture: 220 x 330 rick units; the body box (132 x 225) sits centred; body mesh y 0..BH, half-width BWB at the bottom
    k = (132 / 220) / (2 * C3['BWB'])
    uv, tc = _proj_uv(nt, k, 0.5, (225 / 330) / C3['BH'], 0.5 - 112.5 / 330)
    tf = nt.nodes.new('ShaderNodeTexImage'); tf.image = fr; tf.extension = 'EXTEND'; nt.links.new(uv, tf.inputs[0])
    tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bk or fr; tb.extension = 'EXTEND'; nt.links.new(uv, tb.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(_front_mask(nt, tc, -0.25, 0.05), mx.inputs['Factor'])
    nt.links.new(tb.outputs['Color'], mx.inputs['A']); nt.links.new(tf.outputs['Color'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    return _soften(m, 0.28)

def _flat(m, emit=0.78):
    """Make a material read as flat ink-and-paint: mostly emission of its own base colour + a little diffuse for form."""
    nt = m.node_tree; b = nt.nodes.get('Principled BSDF'); out = nt.nodes.get('Material Output')
    bc = b.inputs['Base Color']; src = bc.links[0].from_socket if bc.is_linked else None
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
    if src: nt.links.new(src, em.inputs['Color'])
    else: em.inputs['Color'].default_value = tuple(bc.default_value)
    ms = nt.nodes.new('ShaderNodeMixShader'); ms.inputs['Fac'].default_value = emit
    nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs['Surface'])
    return m

def mat_head(name, expr, tint=None):
    """FLAT white head (no 3D shading, like the reference's drawn faces); the rick.js face projected onto the front
    (canvas spans head units -150..150, head radius = 100). tint=(hex, amount) recolours the skin for gags (purple rage)."""
    key = f'head_{name}_{expr}' + (f'_{tint[0]}_{round(tint[1], 2)}' if tint else '')
    if key in bpy.data.materials: return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.9
    try: b.inputs['Specular IOR Level'].default_value = 0.0
    except Exception: pass
    skin = hexc(HEAD_WHITE)
    if tint: tc_ = hexc(tint[0]); skin = tuple(skin[i] + (tc_[i] - skin[i]) * tint[1] for i in range(3)) + (1,)
    f = _img(os.path.join(C3_TEX, f'face_{name}_{expr}.png')) or _img(os.path.join(C3_TEX, f"face_{name}_{expr.split('_')[0]}.png")) or _img(os.path.join(C3_TEX, f'face_{name}_neutral.png'))
    if not f: b.inputs['Base Color'].default_value = skin; return _flat(m)
    R = C3['RH']; uv, tc = _proj_uv(nt, 1 / (2.55 * R), 0.5, 1 / (2.55 * R), 0.47)
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = f; t.extension = 'CLIP'; nt.links.new(uv, t.inputs[0])
    am = nt.nodes.new('ShaderNodeMath'); am.operation = 'MULTIPLY'; nt.links.new(t.outputs['Alpha'], am.inputs[0]); nt.links.new(_front_mask(nt, tc, 0.0, 0.3), am.inputs[1])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(am.outputs[0], mx.inputs['Factor'])
    mx.inputs['A'].default_value = skin; nt.links.new(t.outputs['Color'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    return _flat(m)

def mat_stripe(c1, c2, n=9.0):
    """Vertical pin-stripes (engineer cap) in object space."""
    k = ('stripe', c1, c2, n)
    if k in SOFT: return SOFT[k]
    m = bpy.data.materials.new(f'stripe_{c1}_{c2}'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.85
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    at = nt.nodes.new('ShaderNodeMath'); at.operation = 'ARCTAN2'; nt.links.new(sp.outputs['X'], at.inputs[0]); nt.links.new(sp.outputs['Z'], at.inputs[1])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = n; nt.links.new(at.outputs[0], mu.inputs[0])
    sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'; nt.links.new(mu.outputs[0], sn.inputs[0])
    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.25; nt.links.new(sn.outputs[0], gt.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(gt.outputs[0], mx.inputs['Factor'])
    mx.inputs['A'].default_value = hexc(c1); mx.inputs['B'].default_value = hexc(c2); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    SOFT[k] = _soften(m, 0.22); return SOFT[k]

def _body_half(yl):
    """Body half-extents (x, z) at body-local height yl (matches _body_bm)."""
    P = C3; ny = max(-1.0, min(1.0, 2 * yl / P['BH'] - 1)); t = (ny + 1) / 2; c = math.sqrt(max(0.0, 1 - ny * ny))
    return (P['BWB'] + (P['BWT'] - P['BWB']) * t ** 1.3) * c, P['BD'] * (0.85 + 0.15 * (1 - t)) * c
def _push_out(pt, Mb, Mi, margin, side):
    """Move a root-space point to just outside the body (arms never pass through the torso)."""
    q = Mi @ Vector(pt)
    if q.y < -margin or q.y > C3['BH'] + margin: return Vector(pt)
    ax, az = _body_half(min(max(q.y, 0.0), C3['BH'])); ax += margin; az += margin
    e = (q.x / ax) ** 2 + (q.z / az) ** 2
    if e >= 1.0: return Vector(pt)
    if e < 1e-6: q.x = side * ax
    else: k = 1 / math.sqrt(e); q.x *= k; q.z *= k
    return Mb @ q

def _body_bm():
    P = C3; bm = g_sphere(1.0, 32, 22)
    for v in bm.verts:
        x, y, z = v.co; t = (y + 1) / 2                         # 0 bottom .. 1 top
        w = P['BWB'] + (P['BWT'] - P['BWB']) * t ** 1.3
        sq = 1 - 0.12 * max(0, -y) ** 3                         # slightly flatter bottom
        v.co = Vector((x * w, (y * sq + 1) / 2 * P['BH'], z * P['BD'] * (0.85 + 0.15 * (1 - t))))
    return bm

def _head_bm(r=None, sy=0.94, sz=0.9):
    r = r or C3['RH']; bm = g_sphere(1.0, 32, 22)
    for v in bm.verts: v.co = Vector((v.co.x * r, v.co.y * r * sy, v.co.z * r * sz))
    return bm

def _cap_bm(r, cut, nt=72, nph=18):
    """Clean-edged shell over the top of the head; cut(theta) = lowest y (units of r) by angle around the head (0 = front)."""
    bm = bmesh.new(); top = bm.verts.new((0, r * 0.95, 0)); cols = []
    for i in range(nt):
        th = i / nt * 2 * math.pi; pm = math.asin(max(-0.95, min(0.95, cut(math.degrees(th if th <= math.pi else th - 2 * math.pi)))))
        col = []
        for j in range(nph):
            ph = pm + (math.pi / 2 - pm) * (j / nph) ** 0.9
            col.append(bm.verts.new((math.cos(ph) * math.sin(th) * r, math.sin(ph) * r * 0.95, math.cos(ph) * math.cos(th) * r * 0.92)))
        cols.append(col)
    for i in range(nt):
        a, b = cols[i], cols[(i + 1) % nt]
        for j in range(nph - 1): bm.faces.new([a[j], a[j + 1], b[j + 1], b[j]])
        bm.faces.new([a[-1], top, b[-1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def _lerp(a, b, t): t = max(0.0, min(1.0, t)); t = t * t * (3 - 2 * t); return a + (b - a) * t
def _cut3(front, side, back, w=48):   # front fringe (above the brows) -> sides -> back of the head
    return lambda th: _lerp(front, side, (abs(th) - w) / 34) if abs(th) < 110 else _lerp(side, back, (abs(th) - 110) / 50)
HAIRCUTS = {
    'bob': _cut3(0.66, -0.32, -0.75),
    'short': _cut3(0.66, 0.0, -0.7),
    'bowl': _cut3(0.64, -0.05, -0.7),
    'under': _cut3(0.72, 0.3, 0.0, 30),     # what shows under a hat
}

def _orient(o, n):
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(n).to_track_quat('Y', 'Z')
def build_hair(parent, style, col):
    if style in (None, 'bald'): return []
    R = C3['RH']; extra = []
    if style == 'spiky':      # short cut + a crown of spikes
        for i in range(11):
            a = math.radians(-150 + i * 30); el = math.radians(38 + 30 * (i % 2))
            n = Vector((math.cos(el) * math.sin(a), math.sin(el), math.cos(el) * math.cos(a) * 0.9)).normalized()
            o = obj('spike', g_cone(0.055, 0.17, 10), mat_soft(col), loc=tuple(n * R * 1.02), parent=parent, ink=0.005, smooth=True); _orient(o, n); extra.append(o)
        style = 'short'
    if style == 'curly':      # bumpy curls around the hairline and over the top
        for i in range(16):
            a = math.radians(-160 + i * 21.3); el = math.radians(22 + 26 * (i % 3) / 2)
            n = Vector((math.cos(el) * math.sin(a), math.sin(el), math.cos(el) * math.cos(a) * 0.9)).normalized()
            if abs(math.degrees(a)) < 40 and el < math.radians(40): continue   # keep the forehead clear
            extra.append(obj('curl', g_sphere(0.075, 12, 8), mat_soft(col), loc=tuple(n * R * 1.04), parent=parent, ink=0.005, smooth=True))
        style = 'short'
    if style == 'messy':      # bedhead: a short cut with tufts sticking out in all directions
        for i, (az, el, ln, tw) in enumerate(((-150, 62, 0.13, 0.5), (-95, 48, 0.11, -0.4), (-40, 70, 0.15, 0.3), (15, 80, 0.14, -0.6), (60, 58, 0.12, 0.4),
                                             (120, 50, 0.13, -0.3), (175, 60, 0.12, 0.2), (-10, 52, 0.1, 0.8))):
            a = math.radians(az); e = math.radians(el)
            n = Vector((math.cos(e) * math.sin(a) + tw * 0.3, math.sin(e), math.cos(e) * math.cos(a) * 0.9)).normalized()
            o = obj('tuft', g_cone(0.05, ln, 10), mat_soft(col), loc=tuple(n * R * 1.0), parent=parent, ink=0.005, smooth=True); _orient(o, n); extra.append(o)
        style = 'short'
    if style == 'bun':        # neat short hair pulled back + a round bun on the crown with a hair tie
        extra.append(obj('bun', g_sphere(0.1, 16, 12), mat_soft(col), loc=(0, R * 1.02, -R * 0.38), parent=parent, ink=0.005, smooth=True))
        extra.append(obj('btie', g_torus(0.07, 0.014, 20, 6), mat_soft('#e8506a'), loc=(0, R * 0.93, -R * 0.33), rot=(-0.6, 0, 0), parent=parent, ink=0, smooth=True))
        style = 'short'
    if style == 'horseshoe':  # bald on top: fluffy tufts around the sides and back only
        for i in range(13):
            a = math.radians(70 + i * 220 / 12); n = Vector((math.sin(a), 0.05 + 0.12 * (i % 2), math.cos(a) * 0.9)).normalized()
            extra.append(obj('fluff', g_sphere(0.068, 12, 8), mat_soft(col), loc=tuple(n * R * 1.02), parent=parent, ink=0.005, smooth=True))
        return extra
    cut = HAIRCUTS.get(style, HAIRCUTS['short'])
    o = obj('hair', _cap_bm(C3['RH'] * 1.09, cut), mat_soft(col), parent=parent, ink=0.006, smooth=True)
    sd = o.modifiers.new('thick', 'SOLIDIFY'); sd.thickness = 0.03; sd.offset = -1
    o.modifiers.move(len(o.modifiers) - 1, 0)
    return [o] + extra

def build_hat(parent, hat, col):
    if not hat: return []
    R = C3['RH']; out = []; dflt = col is None; col = col or '#2f4f9a'
    if hat == 'cap':   # police / flat cap: dome + front visor
        d = obj('capdome', _cap_bm(R * 1.12, lambda th: _lerp(0.64, 0.3, (abs(th) - 45) / 60)), mat_soft(col), parent=parent, ink=0.006, smooth=True)
        sd = d.modifiers.new('thick', 'SOLIDIFY'); sd.thickness = 0.02; sd.offset = -1; d.modifiers.move(len(d.modifiers) - 1, 0); out.append(d)
        bm = g_cyl(R * 0.82, R * 0.82, 0.018, 28); bmesh.ops.scale(bm, vec=(1, 1, 0.62), verts=bm.verts)
        kill = [v for v in bm.verts if v.co.z < 0.0]; bmesh.ops.delete(bm, geom=kill, context='VERTS')
        out.append(obj('visor', bm, mat_soft('#1d2a4a'), loc=(0, R * 0.7, R * 0.66), rot=(0.22, 0, 0), parent=parent, ink=0.005, smooth=True))
    elif hat == 'sunhat':   # wide straw brim + crown + red band
        out.append(obj('brim', g_cyl(R * 1.6, R * 1.6, 0.016, 40), mat_soft('#e9c86f'), loc=(0, R * 0.55, 0), rot=(-0.1, 0, 0.05), parent=parent, ink=0.005, smooth=True))
        c = obj('crown', _cap_bm(R * 1.1, lambda th: 0.5), mat_soft('#e9c86f'), loc=(0, R * 0.08, 0), parent=parent, ink=0.006, smooth=True); out.append(c)
        out.append(obj('hband', g_cyl(R * 1.115, R * 1.1, 0.04, 32, caps=False), mat_soft(col if col != '#2f4f9a' else '#d9433a'), loc=(0, R * 0.64, 0), parent=parent, ink=0, smooth=True))
        out.append(obj('flower', g_sphere(0.04, 10, 8), mat_soft('#f6f3ee'), loc=(-R * 0.7, R * 0.7, R * 0.55), parent=parent, ink=0.004, smooth=True))
    elif hat == 'beret':    # flat floppy disc tilted on the crown + tiny stalk
        bm = g_sphere(1.0, 28, 12)
        for v in bm.verts: v.co = Vector((v.co.x * R * 1.12, v.co.y * R * 0.32, v.co.z * R * 1.05))
        out.append(obj('beret', bm, mat_soft(col), loc=(R * 0.12, R * 0.8, -R * 0.05), rot=(0, 0, -0.28), parent=parent, ink=0.006, smooth=True))
        out.append(obj('stalk', g_cyl(0.008, 0.012, 0.05, 8), mat_soft(col), loc=(R * 0.05, R * 1.13, 0), rot=(0, 0, -0.28), parent=parent, ink=0.003))
    elif hat == 'beanie':   # knitted beanie: ribbed dome, folded cuff, pompom
        d = obj('beanie', _cap_bm(R * 1.13, lambda th: _lerp(0.5, 0.3, (abs(th) - 40) / 70)), mat_soft(col), parent=parent, ink=0.006, smooth=True)
        sd = d.modifiers.new('thick', 'SOLIDIFY'); sd.thickness = 0.025; sd.offset = -1; d.modifiers.move(len(d.modifiers) - 1, 0); out.append(d)
        out.append(obj('cuff', g_cyl(R * 1.16, R * 1.12, 0.07, 36, caps=False), mat_soft('#f2c230'), loc=(0, R * 0.47, -R * 0.02), rot=(-0.12, 0, 0), parent=parent, ink=0.004, smooth=True))
        out.append(obj('pom', g_sphere(0.07, 14, 10), mat_soft('#f6f1e6'), loc=(0, R * 1.2, 0), parent=parent, ink=0.005, smooth=True))
    elif hat == 'bowler':   # round black bowler: tall egg dome + band + a wide, upturned brim (reads clearly as a bowler)
        c_ = '#2a2428' if dflt else col; Y = R * 0.74
        bm = g_sphere(1.0, 32, 16)
        for v in bm.verts: v.co = Vector((v.co.x * R * 0.8, max(v.co.y, -0.02) * R * 0.78, v.co.z * R * 0.78))
        out.append(obj('bowl', bm, mat_soft(c_), loc=(0, Y, -R * 0.03), rot=(-0.1, 0, 0), parent=parent, ink=0.006, smooth=True))
        out.append(obj('bband', g_cyl(R * 0.805, R * 0.805, R * 0.14, 32, caps=False), mat_soft('#121016'), loc=(0, Y + R * 0.06, -R * 0.03), rot=(-0.1, 0, 0), parent=parent, ink=0, smooth=True))
        bm = g_cyl(R * 1.22, R * 1.22, R * 0.04, 40)
        for v in bm.verts:   # curl the brim up at the sides
            d = math.hypot(v.co.x, v.co.z) / (R * 1.22); v.co.y += R * 0.16 * max(0.0, d - 0.62) ** 2 * 4 * (abs(v.co.x) / (R * 1.22)) ** 2
        out.append(obj('bbrim', bm, mat_soft(c_), loc=(0, Y + R * 0.01, -R * 0.03), rot=(-0.1, 0, 0), parent=parent, ink=0.005, smooth=True))
    elif hat == 'tophat':   # tall black top hat with a red band
        c_ = '#24222a' if dflt else col
        out.append(obj('tcrown', g_cyl(R * 0.74, R * 0.8, R * 1.35, 32), mat_soft(c_), loc=(0, R * 1.25, -R * 0.02), rot=(-0.06, 0, 0), parent=parent, ink=0.006, smooth=True))
        out.append(obj('tband', g_cyl(R * 0.815, R * 0.815, R * 0.24, 32, caps=False), mat_soft('#7c2630'), loc=(0, R * 0.72, -R * 0.02), rot=(-0.06, 0, 0), parent=parent, ink=0, smooth=True))
        out.append(obj('tbrim', g_cyl(R * 1.28, R * 1.28, R * 0.05, 36), mat_soft(c_), loc=(0, R * 0.6, -R * 0.02), rot=(-0.06, 0, 0), parent=parent, ink=0.005, smooth=True))
    elif hat == 'engineer': # puffy pin-striped railroad cap with a short visor
        d = obj('edome', _cap_bm(R * 1.2, lambda th: _lerp(0.6, 0.36, (abs(th) - 45) / 60)), mat_stripe('#33508a', '#eef0f4'), loc=(0, R * 0.04, 0), parent=parent, ink=0.006, smooth=True)
        sd = d.modifiers.new('thick', 'SOLIDIFY'); sd.thickness = 0.02; sd.offset = -1; d.modifiers.move(len(d.modifiers) - 1, 0); out.append(d)
        out.append(obj('ebtn', g_sphere(0.022, 10, 8), mat_soft('#33508a'), loc=(0, R * 1.18, 0), parent=parent, ink=0.003, smooth=True))
        bm = g_cyl(R * 0.8, R * 0.8, 0.016, 28); bmesh.ops.scale(bm, vec=(1, 1, 0.55), verts=bm.verts)
        kill = [v for v in bm.verts if v.co.z < 0.0]; bmesh.ops.delete(bm, geom=kill, context='VERTS')
        out.append(obj('evisor', bm, mat_stripe('#33508a', '#eef0f4'), loc=(0, R * 0.68, R * 0.7), rot=(0.25, 0, 0), parent=parent, ink=0.005, smooth=True))
    elif hat == 'flatcap':  # tweed flat cap: low puffy crown pulled forward, button, short visor (plain colour, no stripes)
        c_ = '#6b5136' if dflt else col
        d = obj('fdome', _cap_bm(R * 1.18, lambda th: _lerp(0.5, 0.3, (abs(th) - 45) / 60)), mat_soft(c_), loc=(0, R * 0.02, R * 0.06), rot=(0.12, 0, 0), parent=parent, ink=0.006, smooth=True)
        sd = d.modifiers.new('thick', 'SOLIDIFY'); sd.thickness = 0.02; sd.offset = -1; d.modifiers.move(len(d.modifiers) - 1, 0); out.append(d)
        out.append(obj('fbtn', g_sphere(0.02, 10, 8), mat_soft(c_), loc=(0, R * 1.08, R * 0.2), parent=parent, ink=0.003, smooth=True))
        bm = g_cyl(R * 0.78, R * 0.78, 0.016, 28); bmesh.ops.scale(bm, vec=(1, 1, 0.5), verts=bm.verts)
        kill = [v for v in bm.verts if v.co.z < 0.0]; bmesh.ops.delete(bm, geom=kill, context='VERTS')
        out.append(obj('fvisor', bm, mat_soft(c_), loc=(0, R * 0.64, R * 0.72), rot=(0.3, 0, 0), parent=parent, ink=0.005, smooth=True))
    elif hat == 'conductor': # flat-topped cylinder cap, black visor, gold badge
        c_ = '#1f2b4a' if dflt else col
        out.append(obj('ccap', g_cyl(R * 1.02, R * 1.0, R * 0.5, 32), mat_soft(c_), loc=(0, R * 0.9, -R * 0.02), rot=(-0.1, 0, 0), parent=parent, ink=0.006, smooth=True))
        bm = g_cyl(R * 0.85, R * 0.85, 0.016, 28); bmesh.ops.scale(bm, vec=(1, 1, 0.55), verts=bm.verts)
        kill = [v for v in bm.verts if v.co.z < 0.0]; bmesh.ops.delete(bm, geom=kill, context='VERTS')
        out.append(obj('cvisor', bm, mat_soft('#121418'), loc=(0, R * 0.68, R * 0.74), rot=(0.3, 0, 0), parent=parent, ink=0.005, smooth=True))
        out.append(obj('cbadge', g_sphere(0.03, 10, 8), mat_soft('#e5c158'), loc=(0, R * 0.95, R * 1.0), parent=parent, ink=0.003, smooth=True))
    elif hat == 'veil':     # bridal veil hanging behind the head + small tiara
        bm = g_cyl(R * 0.95, R * 1.55, R * 3.2, 28, caps=False); kill = [v for v in bm.verts if v.co.z > R * 0.25]
        bmesh.ops.delete(bm, geom=kill, context='VERTS')
        out.append(obj('veil', bm, mat_soft('#fbfaf7'), loc=(0, -R * 0.75, -R * 0.12), parent=parent, ink=0.004, smooth=True))
        out.append(obj('tiara', g_torus(R * 0.62, 0.012, 24, 6), mat_soft('#e5c158'), loc=(0, R * 0.86, -R * 0.05), rot=(P2 * 0.9, 0, 0), parent=parent, ink=0, smooth=True))
    return out

def _ik(H, F, L, bend):
    """Two-bone joint between H and F (each bone L/2) bending toward `bend`."""
    d = F - H; n = d.length; half = L / 2
    if n >= L * 0.999: return H + d * 0.5
    h = math.sqrt(max(0.0, half * half - (n / 2) ** 2)); u = d.normalized()
    b = bend - u * bend.dot(u)
    if b.length < 1e-6: b = Vector((0, 0, 1)) - u * u.z
    return H + d * 0.5 + b.normalized() * h

def _noodle(H, K, F, n=18, r=0.42):
    """Two nearly straight segments with a small rounded joint at K (stilt limbs like the reference)."""
    A = H + (K - H) * (1 - r); Bp = K + (F - K) * r; out = [tuple(H)]
    for i in range(1, 4): out.append(tuple(H + (A - H) * (i / 4)))
    for i in range(n - 6): t = i / (n - 7); out.append(tuple((1 - t) ** 2 * A + 2 * (1 - t) * t * K + t * t * Bp))
    for i in range(1, 4): out.append(tuple(Bp + (F - Bp) * (i / 3)))
    return out

def _hose_arm(S, T, bend, Mb, Mi, margin, s, n=16):
    """Rubber-hose arm (railroad reference): ONE smooth arc from the shoulder to the hand, the elbow always swinging OUT
    to the side, never a straight bone + kink, never tracing the body outline. Arm length adapts to the reach so a hand
    near the shoulder gives a soft curve instead of a folded zig-zag."""
    d = (T - S).length; L = min(0.58, max(d * 1.03, d * 1.3))
    b = Mb.to_3x3() @ (Vector(bend).normalized() * 0.35 + Vector((s * 0.9, -0.7, 0.08)))   # elbows hang OUT and DOWN (gravity)
    E = _ik(S, T, L, b)
    q = Mi @ E   # elbow: clear of the body by a full arm thickness
    ax, az = _body_half(min(max(q.y, 0.0), C3['BH'])); ax += margin * 2.6; az += margin * 2.6
    if q.y > -margin and q.y < C3['BH'] + margin:
        e = (q.x / ax) ** 2 + (q.z / az) ** 2
        if e < 1.0:
            k = 1 / math.sqrt(max(e, 1e-6)); q.x = q.x * k if abs(q.x) > 1e-4 else s * ax; q.z *= k; E = Mb @ q
    C = E * 2 - (S + T) * 0.5      # quadratic Bezier through E at u = 0.5
    out = []
    for j in range(n + 1):
        u = j / n; P_ = (1 - u) ** 2 * S + 2 * (1 - u) * u * C + u * u * T
        out.append(_push_out(P_, Mb, Mi, margin, s) if 0 < j < n else P_)
    # smooth once so any push-out doesn't leave a dent
    return [out[0]] + [(out[j - 1] + out[j] * 2 + out[j + 1]) / 4 for j in range(1, n)] + [out[-1]]

LIMB_MAT = None
def limb_mat():
    global LIMB_MAT
    # flat ink (reference: limbs are solid near-black strokes, no shine, no sky-blue tint)
    if LIMB_MAT is None: LIMB_MAT = _flat(mat_toon('#120d0c', 0.9, 0.0).copy(), 0.88); LIMB_MAT.name = 'limb_ink'
    return LIMB_MAT

# props: real-world size (largest side, metres) and grip point inside the item's outline (0..1 from left / top)
PROP_SPEC = {'diary': (0.25, 0.5, 0.82), 'phonebook': (0.3, 0.5, 0.84), 'suitcase': (0.44, 0.5, 0.07), 'bouquet': (0.42, 0.5, 0.88),
             'lasagna': (0.36, 0.5, 0.92), 'phone': (0.16, 0.5, 0.72), 'piggy': (0.3, 0.5, 0.92),
             'garlic': (0.4, 0.5, 0.12), 'broom': (0.8, 0.5, 0.3), 'laptop': (0.36, 0.5, 0.85), 'tennisball': (0.1, 0.5, 0.5), 'alarmclock': (0.2, 0.5, 0.75)}
PROP_GEOM = {}; PROP_MAT = {}
def _prop_mat(nm, tint):
    k = (nm, tint)
    if k in PROP_MAT: return PROP_MAT[k]
    im = _img(os.path.join(C3_TEX, f'prop_{nm}.png'))
    if not im: return None
    x0, y0, x1, y1 = PROP_GEOM[nm][4]; Wp, Hp = im.size
    m = bpy.data.materials.new(f'prop_{nm}_{tint}'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    uv = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Location'].default_value = (x0 / Wp, 1 - y1 / Hp, 0); mp.inputs['Scale'].default_value = ((x1 - x0) / Wp, (y1 - y0) / Hp, 1)
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.extension = 'CLIP'
    nt.links.new(uv.outputs['UV'], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    nt.links.new(t.outputs['Color'], mx.inputs['A']); mx.inputs['B'].default_value = (tint, tint, tint, 1)
    nt.links.new(mx.outputs['Result'], b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = 0.85
    try: b.inputs['Specular IOR Level'].default_value = 0.05
    except Exception: pass
    m.blend_method = 'HASHED'
    try: m.shadow_method = 'HASHED'
    except Exception: pass
    PROP_MAT[k] = m; return m
def _prop_geom(nm):
    if nm in PROP_GEOM: return PROP_GEOM[nm]
    path = os.path.join(C3_TEX, f'prop_{nm}.png'); im = _img(path)
    if not im: return None
    import numpy as np
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); al = a[3::4].reshape(h, w)[::-1]   # top row first
    ys, xs = np.nonzero(al > 0.1); x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1
    size, gx, gy = PROP_SPEC.get(nm, (0.3, 0.5, 0.85)); sc = size / max(x1 - x0, y1 - y0)
    PROP_GEOM[nm] = ((x1 - x0) * sc, (y1 - y0) * sc, gx, gy, (x0, y0, x1, y1)); return PROP_GEOM[nm]
def _build_prop(nm, label, parent):
    g = _prop_geom(nm)
    if not g: return []
    W, H = g[0], g[1]; out = []
    for j, tint in enumerate((1.0, 0.55, 0.45, 0.4)):      # front + darker layers behind = thickness along the outline
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
        vs = [bm.verts.new((x * W, y * H, 0)) for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))]
        fc = bm.faces.new(vs)
        for lp, (u, v) in zip(fc.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = (u, v)
        mt = _prop_mat(nm, tint)
        o = obj(f'prop_{label}_{j}', bm, mt, parent=parent, ink=0); out.append(o)
    return out

class Char3D:
    """One character. cfg: name, top, pants, hair, hairStyle, hat, hatCol, shoes. Pose with .pose(...) each frame."""
    def __init__(self, cfg, label='c'):
        P = C3; self.cfg = cfg; self.name = cfg['name']
        self.root = grp('chr_' + label)
        self.body = obj('body_' + label, _body_bm(), mat_body(self.name, cfg.get('top', '#888888'), cfg.get('pants', '#333344')), parent=self.root, ink=INKW['body'], smooth=True)
        self.head = obj('head_' + label, _head_bm(), mat_head(self.name, 'neutral'), parent=self.body, ink=INKW['head'], smooth=True)
        hat, st, hc = cfg.get('hat'), cfg.get('hairStyle'), cfg.get('hair', '#3b2418')
        if not hat: self.extra = build_hair(self.head, st or 'short', hc)
        else:
            self.extra = build_hat(self.head, hat, cfg.get('hatCol'))
            if hat == 'veil': self.extra += build_hair(self.head, 'bob', hc)
            elif hat not in ('beret', 'tophat') or cfg.get('hair'): self.extra += build_hair(self.head, 'under', hc)
        self.weight = cfg.get('weight', 1.0)
        self.props = [[], []]; self.prop_name = [None, None]   # built on demand by set_props
        self.hands = [obj(f'hand{s}_' + label, g_sphere(P['HAND'], 12, 8), limb_mat(), parent=self.root, ink=0, smooth=True) for s in (0, 1)]
        shoe = g_sphere(1.0, 14, 8)
        for v in shoe.verts: v.co = Vector((v.co.x * 0.036, v.co.y * 0.03 + 0.024, v.co.z * 0.06 + 0.022))
        self.shoes = [obj(f'shoe{s}_' + label, shoe.copy(), mat_soft(cfg.get('shoes', P['LINE']), 0.1), parent=self.root, ink=0, smooth=True) for s in (0, 1)]
        shoe.free()
        self.limbs = None; self.label = label; self.expr = 'neutral'; self.tint = None; self.collide = None
        # steam puffs (rage gag): little white clouds that pop off the top of the head and rise
        self.puffs = [obj(f'puff{i}_' + label, g_sphere(0.05, 12, 8), _flat(mat_toon('#f4f4f2', 0.9, 0.0).copy(), 0.85), parent=self.root, ink=0.004, smooth=True) for i in range(6)]
        for o_ in self.puffs: o_.hide_render = True
        # '!' surprise mark (pops above the head)
        bm = g_sphere(1.0, 12, 10)
        for v in bm.verts: v.co = Vector((v.co.x * 0.035, v.co.y * 0.08 + 0.115, v.co.z * 0.02))
        dot = g_sphere(0.026, 10, 8); me = bpy.data.meshes.new('t'); dot.to_mesh(me); dot.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
        self.bang = obj('bang_' + label, bm, mat_toon('#f5c518', 0.5, 0.2, '#f5c518', 0.6), parent=self.root, ink=0.006, smooth=True); self.bang.hide_render = True

    def show(self, v):
        for o in [self.root] + list(self.root.children_recursive): o.hide_render = not v
        if v: self.bang.hide_render = True; [setattr(o_, 'hide_render', True) for o_ in self.puffs]
        if not v: self.prop_name = [None, None]; [bpy.data.objects.remove(o, do_unlink=True) for l in self.props for o in l]; self.props = [[], []]
    def set_props(self, names, cam_yaw_deg, yaw_deg):
        """names: [left, right] prop names or None. The prop is gripped: its grip point sits in the hand, the hand stays
        in front, and the item faces the camera. Layered copies behind the front give it thickness that follows its outline."""
        for i, nm in enumerate(names):
            if nm != self.prop_name[i]:
                for o in self.props[i]: bpy.data.objects.remove(o, do_unlink=True)
                self.props[i] = _build_prop(nm, f'{self.label}_{i}', self.root) if nm else []; self.prop_name[i] = nm
            if not nm or not self.props[i]: continue
            W, H, gx, gy = PROP_GEOM[nm][:4]; a = math.radians(cam_yaw_deg - yaw_deg)
            Ry = Matrix.Rotation(a, 3, 'Y'); T = Vector(self.hands[i].location)
            for j, o in enumerate(self.props[i]):
                o.hide_render = False
                o.location = tuple(T + Ry @ Vector(((0.5 - gx) * W, (gy - 0.5) * H, -0.02 - 0.0075 * j)))
                o.rotation_mode = 'XYZ'; o.rotation_euler = (0, a, 0)
    def place(self, x, y, z, yaw_deg):
        self.root.location = (x, y, z); self.root.rotation_euler = (0, math.radians(yaw_deg), 0)

    def pose(self, p):
        """p: dict with hip (height), pitch/roll (body, deg), head (pitch,yaw,roll deg), feet [L,R], hands [L,R] (char-local),
        hands_body (True: hand targets in body space), knees/elbows bend dirs, expr."""
        P = C3; hipy = p.get('hip', P['LEG']); pit, rol = math.radians(p.get('pitch', 0)), math.radians(p.get('roll', 0))
        self.body.location = (p.get('hipx', 0), hipy, p.get('hipz', 0)); self.body.rotation_mode = 'XYZ'; self.body.rotation_euler = (pit, math.radians(p.get('twist', 0)), rol)
        sq = p.get('sq', 0.0); w = self.weight; self.body.scale = ((1 - sq * 0.5) * w, 1 + sq, (1 - sq * 0.5) * w); self.head.scale = tuple(1 / v for v in self.body.scale)
        hp, hyw, hr = p.get('head', (0, 0, 0)); R = P['RH']
        self.head.location = (0, P['BH'] + R * 0.62, 0); self.head.rotation_mode = 'YXZ'; self.head.rotation_euler = (math.radians(hp), math.radians(hyw), math.radians(hr))
        ex = p.get('expr', 'neutral'); tn = p.get('tint')
        tn = (tn[0], round(tn[1] * 8) / 8) if tn and tn[1] > 0.04 else None      # quantised: few materials
        if ex != self.expr or tn != self.tint: self.head.data.materials[0] = mat_head(self.name, ex, tn); self.expr = ex; self.tint = tn
        Mb = Matrix.Translation(Vector(self.body.location)) @ Euler(self.body.rotation_euler, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((*self.body.scale, 1))
        if self.bang:
            k = p.get('bang') or 0.0; self.bang.hide_render = k <= 0.01; self.bang.scale = (k, k, k)
            self.bang.location = tuple(Mb @ Vector((C3['RH'] * 1.1, C3['BH'] + C3['RH'] * 2.1, 0.05)))
        fm = p.get('fume') or 0.0; tt = p.get('t', 0.0)
        for i, o_ in enumerate(self.puffs):      # puffs rise from both sides of the crown and fade by shrinking
            u = (tt * 1.6 + i / len(self.puffs)) % 1.0; sd = -1 if i % 2 else 1
            o_.hide_render = fm <= 0.02
            o_.location = tuple(Mb @ Vector((sd * (C3['RH'] * (0.75 + 0.6 * u)), C3['BH'] + C3['RH'] * (1.5 + 1.3 * u), -0.02)))
            k_ = fm * (0.6 + 0.9 * math.sin(math.pi * u)); o_.scale = (k_, k_ * 0.8, k_ * 0.7)
        segs = []
        # legs
        for i, s in enumerate((-1, 1)):
            H = Mb @ Vector((s * 0.07, 0.05, 0)); F = Vector(p['feet'][i]); F.y += 0.035
            if self.collide: F = self.collide(self, F, 0.04, True)
            K = _ik(H, F, P['LEG'] * 1.03, Vector(p.get('knees', [(0, 0, 1), (0, 0, 1)])[i]))
            segs.append(_noodle(H, K, F)); sh = self.shoes[i]; sh.location = tuple(F - Vector((0, 0.035, 0)))
            sh.rotation_euler = (0, math.radians(p.get('feet_yaw', (0, 0))[i]), 0)
        # arms
        Mi = Mb.inverted(); mA = P['ARM'] + 0.022
        for i, s in enumerate((-1, 1)):
            ys = P['BH'] - 0.12; S = Mb @ Vector((s * (_body_half(ys)[0] - 0.006), ys, -0.01)); T = Vector(p['hands'][i])
            if p.get('hands_body', (True, True))[i]: T = Mb @ T
            T = _push_out(T, Mb, Mi, P['HAND'] + 0.012, s)
            if self.collide: T = self.collide(self, T, P['HAND'] + 0.012, False)
            pts = _hose_arm(S, T, Vector(p.get('elbows', [(-1, -0.2, -0.4), (1, -0.2, -0.4)])[i]), Mb, Mi, mA, s)
            segs.append([tuple(q) for q in pts]); self.hands[i].location = tuple(T); self.hands[i].hide_render = bool(p.get('hide_hands', (False, False))[i]) or self.root.hide_render
        if self.limbs: bpy.data.objects.remove(self.limbs, do_unlink=True)
        bm = bmesh.new()
        for k, pts in enumerate(segs):
            t = g_tube(pts, P['LIMB'] if k < 2 else P['ARM'], 8); me = bpy.data.meshes.new('tmp'); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
        self.limbs = obj('limbs_' + self.label, bm, limb_mat(), parent=self.root, ink=0, smooth=True)

class Shadow3D:
    """The sleep-paralysis 'shadow': a soft dark blob with a hooded head, two glowing eyes, a jagged grin and a smoky tail.
    It's a dream character (not a person), so it is the one figure that isn't white-faced. place(x, y, z, yaw); pose(t, reach, lean)."""
    def __init__(self, label='shadow', col='#2b2442'):
        self.root = grp('shd_' + label); m = mat_soft(col, 0.35); self.m = m
        bm = g_sphere(1.0, 28, 18)
        for v in bm.verts:   # pear body that thins into a wavy smoke tail at the bottom
            y = v.co.y; w = 0.34 if y > 0 else 0.34 * (1 + y * 0.75)
            v.co = Vector((v.co.x * w, y * 0.55 + 0.75, v.co.z * w * 0.85))
        self.body = obj('shbody', bm, m, parent=self.root, ink=0.006, smooth=True)
        hb = g_sphere(1.0, 24, 16)
        for v in hb.verts: v.co = Vector((v.co.x * 0.3, v.co.y * 0.28 + max(0, v.co.y) * 0.08, v.co.z * 0.28))
        self.head = obj('shhead', hb, m, loc=(0, 1.45, 0), parent=self.root, ink=0.007, smooth=True)
        for s in (-1, 1):
            o = obj('shhorn', g_cone(0.06, 0.18, 10), m, loc=(s * 0.17, 0.24, -0.02), rot=(0, 0, -s * 0.5), parent=self.head, ink=0.005, smooth=True)
            e = g_sphere(1.0, 14, 10)
            for v in e.verts: v.co = Vector((v.co.x * 0.065, v.co.y * 0.045, v.co.z * 0.02))
            obj('sheye', e, mat_emit('#ffd84a', 6), loc=(s * 0.11, 0.04, 0.27), rot=(0, 0, s * 0.35), parent=self.head, ink=0.003, shadow=False)
        pts = [(-0.11, -0.08, 0.27), (-0.07, -0.12, 0.275), (-0.03, -0.09, 0.28), (0.01, -0.13, 0.28), (0.05, -0.09, 0.28), (0.09, -0.12, 0.275), (0.12, -0.08, 0.27)]
        obj('shgrin', g_tube(pts, 0.009, 6), mat_emit('#ffd84a', 4), parent=self.head, ink=0, shadow=False)
        self.wisps = [obj('shwisp', g_sphere(0.07 - 0.012 * i, 10, 8), m, parent=self.root, ink=0.004, smooth=True) for i in range(4)]
        self.arms = None
    def place(self, x, y, z, yaw_deg):
        self.root.location = (x, y, z); self.root.rotation_euler = (0, math.radians(yaw_deg), 0)
    def show(self, v):
        for o in [self.root] + list(self.root.children_recursive): o.hide_render = not v
    def pose(self, t, reach=0.0, lean=0.0):
        self.body.rotation_euler = (math.radians(lean), 0, 0.05 * math.sin(t * 1.3))
        self.head.location = (0.02 * math.sin(t * 0.9), 1.45 + 0.03 * math.sin(t * 1.7), 0.15 * lean / 30)
        for i, w in enumerate(self.wisps):   # smoke curling off the tail
            u = (t * 0.5 + i * 0.25) % 1.0; w.location = (0.12 * math.sin(t * 2 + i * 1.7), 0.35 - u * 0.3, -0.05 + 0.08 * math.cos(t * 1.5 + i))
            sc = 1.0 - u * 0.7; w.scale = (sc, sc, sc)
        if self.arms: bpy.data.objects.remove(self.arms, do_unlink=True)
        bm = bmesh.new()
        for s in (-1, 1):   # long claw-less noodle arms reaching forward/down
            S_ = Vector((s * 0.3, 1.1, 0)); T = Vector((s * (0.42 - 0.18 * reach), 0.75 + 0.35 * reach + 0.04 * math.sin(t * 2 + s), 0.1 + 0.45 * reach))
            E = (S_ + T) / 2 + Vector((s * 0.12, -0.08, 0)); t_ = g_tube([tuple(S_), tuple(E), tuple(T)], 0.024, 8)
            me = bpy.data.meshes.new('t'); t_.to_mesh(me); t_.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
            h = g_sphere(0.045, 10, 8); bmesh.ops.translate(h, vec=T, verts=h.verts); me = bpy.data.meshes.new('t'); h.to_mesh(me); h.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
        self.arms = obj('sharms', bm, self.m, parent=self.root, ink=0.005, smooth=True)

# ---------------- pose library (character-local; body-space hands are relative to the hip pivot) ----------------
def _bh(x, y, z): return (x, y, z)
def P_stand(expr='neutral', head=(0, 0, 0)):
    # relaxed contrapposto (reference): weight on the left leg, right knee soft and a touch forward, hips dropped a little
    return dict(hip=C3['LEG'] - 0.012, roll=-2, hipx=-0.015, feet=[(-0.09, 0, 0.0), (0.12, 0, 0.07)], knees=[(0, 0, 1), (0.25, 0, 1)],
                hands=[(-0.25, 0.08, 0.07), (0.25, 0.08, 0.07)], elbows=[(-1, 0.15, -0.2), (1, 0.15, -0.2)], expr=expr, head=head)
def P_crouch(expr='smirk', head=(-10, 0, 0)):
    # deep work crouch (sawing a rail, inspecting the ground): hips low, knees wide and forward, body pitched over
    return dict(hip=0.24, pitch=34, hipz=-0.12, feet=[(-0.14, 0, 0.16), (0.15, 0, 0.22)], knees=[(-0.9, 0.45, 0.45), (0.9, 0.45, 0.45)],
                hands=[(-0.17, 0.33, 0.24), (0.2, 0.3, 0.26)], hands_body=(False, False), elbows=[(-1, -0.4, 0.2), (1, -0.4, 0.2)], expr=expr, head=head)
def P_hips(expr='smirk', head=(0, 0, 0)):
    return dict(feet=[(-0.13, 0, 0.02), (0.13, 0, 0.02)], hands=[(-0.24, 0.27, 0.06), (0.24, 0.27, 0.06)],
                elbows=[(-1, 0.25, -0.5), (1, 0.25, -0.5)], expr=expr, head=head)
def P_walk(ph, expr='neutral', head=(0, 0, 0), stride=0.17):
    s = math.sin(2 * math.pi * ph); c = math.cos(2 * math.pi * ph)
    lift = lambda k: max(0.0, k) * 0.09
    bob = 0.02 * abs(c)
    return dict(hip=C3['LEG'] - 0.03 + bob, pitch=4, roll=2 * s,
                feet=[(-0.08, lift(-c), stride * s), (0.08, lift(c), -stride * s)],
                hands=[(-0.25, 0.12, -0.16 * s + 0.02), (0.25, 0.12, 0.16 * s + 0.02)], expr=expr, head=head)
def P_kneel(expr='angry', head=(-6, 0, 0)):
    return dict(hip=0.36, pitch=14, feet=[(-0.09, 0, -0.36), (0.11, 0, 0.3)], knees=[(0, -1, 1.2), (0, 1, 0.4)],
                hands=[(-0.2, C3['LEG'] * 0.18, 0.12), (0.2, 0.42, 0.18)], hands_body=(False, False), elbows=[(-1, 0, -0.3), (1, 0, -0.3)], expr=expr, head=head)
def P_laugh(expr='laugh', head=(-34, 0, 0)):
    return dict(hip=C3['LEG'] - 0.06, pitch=28, hipz=-0.05, feet=[(-0.14, 0, 0.04), (0.14, 0, 0.04)], knees=[(-0.3, 0, 1), (0.3, 0, 1)],
                hands=[(-0.17, C3['LEG'] - 0.28, 0.2), (0.17, C3['LEG'] - 0.28, 0.2)], hands_body=(False, False),
                elbows=[(-1, 0, 0.2), (1, 0, 0.2)], expr=expr, head=head)
def P_point(expr='grin', head=(0, 18, 0)):
    return dict(feet=[(-0.12, 0, 0.0), (0.12, 0, 0.06)], pitch=-3, hands=[(-0.24, 0.27, 0.06), (0.56, 0.56, 0.24)],
                elbows=[(-1, 0.25, -0.5), (1, 0, -0.3)], expr=expr, head=head)
def P_scratch(expr='nervous', head=(4, 0, -8)):
    R = C3['RH']
    return dict(feet=[(-0.1, 0, 0.02), (0.1, 0, 0.02)], roll=-3, hands=[(-0.27, 0.12, 0.03), (0.24, C3['BH'] + R * 1.75, 0.1)],
                elbows=[(-1, -0.2, -0.4), (1, 0.4, 0.1)], expr=expr, head=head)
def P_backstep(expr='shock', head=(-8, 0, 0)):
    return dict(pitch=-12, hipz=-0.04, feet=[(-0.11, 0, -0.18), (0.11, 0, 0.1)], hands=[(-0.12, 0.34, 0.2), (0.14, 0.36, 0.2)],
                elbows=[(-1, -0.5, 0), (1, -0.5, 0)], expr=expr, head=head)
POSES = dict(crouch=P_crouch, stand=P_stand, hips=P_hips, walk=P_walk, kneel=P_kneel, laugh=P_laugh, point=P_point, scratch=P_scratch, backstep=P_backstep)

def blend_pose(a, b, t):
    """Smoothly mix two pose dicts (numbers / vectors lerp, expression switches at the midpoint)."""
    t = max(0.0, min(1.0, t)); s = t * t * (3 - 2 * t); out = {}
    def mix(x, y):
        if isinstance(x, (int, float)) and isinstance(y, (int, float)): return x + (y - x) * s
        if isinstance(x, (list, tuple)) and isinstance(y, (list, tuple)) and len(x) == len(y): return [mix(p, q) for p, q in zip(x, y)]
        return y if s >= 0.5 else x
    DEF = dict(hip=C3['LEG'], pitch=0, roll=0, hipx=0, hipz=0, twist=0, sq=0, bang=0, head=(0, 0, 0), knees=[(0, 0, 1), (0, 0, 1)], elbows=[(-1, -0.2, -0.4), (1, -0.2, -0.4)],
               hands_body=(True, True), feet_yaw=(0, 0))
    for k in set(a) | set(b):
        x, y = a.get(k, DEF.get(k)), b.get(k, DEF.get(k))
        if k == 'hands_body' and x != y:   # convert by snapping at the midpoint (rare)
            out[k] = y if s >= 0.5 else x; continue
        out[k] = mix(x, y)
    if 'expr' in a or 'expr' in b: out['expr'] = (b if s >= 0.5 else a).get('expr', 'neutral')
    return out

# ---------------- acting (matched to the user's reference clip, 2026-12) ----------------
# Every action returns a pose for local time t (seconds). Nothing ever freezes: breathing, blinks and weight shifts run under all of them.
def _ss(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def _ease_back(t, k=1.7):   # overshoot then settle
    t = max(0.0, min(1.0, t)); t -= 1; return 1 + t * t * ((k + 1) * t + k)
def blink_at(t, seed=0.0):
    u = (t + seed * 1.7) % 3.1; return u < 0.1
def mouth_at(t, seed=0.0):
    """Lip-sync stand-in: syllables at ~4.5/s; each shape holds >= 3 frames. Returns '', 'm1', 'm2', 'm3' or 'mo'."""
    f = int(t * 30 + seed * 37); k = f // 3                      # change shape at most every 3 frames
    u = k * 0.1 + seed
    a = 0.55 * math.sin(2 * math.pi * 1.5 * u) + 0.35 * math.sin(2 * math.pi * 0.83 * u + 1.3) + 0.25 * math.sin(2 * math.pi * 2.9 * u + 0.4)
    if (k % 11) in (5, 6) or a < -0.35: return ''                 # short pauses between words
    lvl = 'm1' if a < 0.05 else 'm2' if a < 0.45 else 'm3'
    if lvl == 'm3' and (k % 7) == 3: lvl = 'mo'
    return lvl
def _face(expr, t, talk=False, seed=0.0, rate=7.5):
    if talk:
        m = mouth_at(t, seed)
        if m: return expr + '_' + m
    if blink_at(t, seed) and expr not in ('laugh', 'beam'): return expr + '_blink'
    return expr
def life(p, t, seed=0.0, amt=1.0):
    """Breathing + tiny weight shift + head drift on top of any pose."""
    p = dict(p); b = math.sin(t * 2.4 + seed) * amt
    p['sq'] = p.get('sq', 0) + 0.012 * b
    p['roll'] = p.get('roll', 0) + 1.6 * math.sin(t * 0.9 + seed) * amt
    h = list(p.get('head', (0, 0, 0))); h[0] += 1.5 * math.sin(t * 1.3 + seed); h[2] += 2.0 * math.sin(t * 0.7 + seed * 2); p['head'] = h
    return p

WALK_T = 0.8   # seconds per full cycle (two steps)
def act_walk(t, speed=1.1, expr='neutral', talk=False, seed=0.0):
    """Stilt walk: long strides, planted feet (no sliding at `speed` m/s), hip sway, bob, body twist, big arm swing."""
    ph = (t / WALK_T) % 1.0; stride = speed * WALK_T / 4
    def foot(phase, x):
        if phase < 0.5:   # stance: moves back at exactly the walking speed
            z = stride - 4 * stride * phase; y = 0.0
        else:             # swing: lift and reach forward
            u = (phase - 0.5) / 0.5; z = -stride + 2 * stride * _ss(u); y = 0.1 * math.sin(math.pi * u)
        return (x, y, z)
    fl, fr = foot(ph, -0.08), foot((ph + 0.5) % 1, 0.08)
    s2 = math.sin(2 * math.pi * ph); bob = -0.03 * (1 - abs(math.cos(2 * math.pi * ph)))
    p = dict(hip=C3['LEG'] - 0.012 + bob, pitch=6, roll=6 * s2, twist=-9 * s2, sq=-0.02 + 0.03 * abs(math.cos(2 * math.pi * ph)),
             feet=[fl, fr], knees=[(0, 0.2, 1), (0, 0.2, 1)],
             hands=[(-0.31, 0.17, 0.22 * s2 + 0.02), (0.31, 0.17, -0.22 * s2 + 0.02)], elbows=[(-1, -0.3, -0.6), (1, -0.3, -0.6)],
             head=(-4 + 3 * math.cos(4 * math.pi * ph), 0, -4 * s2), expr=_face(expr, t, talk, seed))
    return p
def act_turn(t, dur, expr='neutral', seed=0.0):
    """Stepping turn in place (returns pose + yaw fraction 0..1): feet lift alternately while the body rotates."""
    u = max(0.0, min(1.0, t / dur)); n = max(2, int(dur / 0.22))
    k = (u * n) % 1.0; left = int(u * n) % 2 == 0; lift = 0.09 * math.sin(math.pi * k) if u < 1 else 0
    p = P_stand(expr); p['feet'] = [(-0.1, lift if left else 0, 0.02), (0.1, 0 if left else lift, 0.02)]
    p['hip'] = C3['LEG'] - 0.02 - 0.02 * math.sin(math.pi * k); p['roll'] = (5 if left else -5) * math.sin(math.pi * k)
    p['expr'] = _face(expr, t, False, seed); return p, _ss(u)
def act_stop(t, expr='neutral', seed=0.0):
    """Walk -> stand with a forward overshoot (body tips forward then settles)."""
    a = act_walk(0.0, expr=expr); b = life(P_stand(expr), t, seed); u = min(1.0, t / 0.35)
    p = blend_pose(a, b, u); p['pitch'] = p.get('pitch', 0) + 12 * math.sin(math.pi * min(1.0, t / 0.45)) * (1 - min(1.0, t / 0.6))
    return p
def act_talk(t, expr='smirk', base=None, gesture=1.0, seed=0.0):
    """Talking: head bobs/tilts on the syllables, body bounces, one open arm gestures out and back."""
    p = life(base or P_stand(expr), t, seed)
    h = list(p['head']); h[0] += 5 * math.sin(t * 9.0) ; h[2] += 6 * math.sin(t * 3.1 + 1); h[1] += 8 * math.sin(t * 1.7); p['head'] = h
    p['sq'] = p.get('sq', 0) + 0.02 * max(0, math.sin(t * 9.0)); p['pitch'] = p.get('pitch', 0) - 3 * math.sin(t * 1.7)
    g = _ss(0.5 + 0.5 * math.sin(t * 2.6 - 1.2)) * gesture
    hand = list(p['hands'][1]); out = (0.5, 0.46, 0.3)
    p['hands'] = [p['hands'][0], [hand[i] + (out[i] - hand[i]) * g for i in range(3)]]
    p['elbows'] = [p.get('elbows', [(-1, -0.2, -0.4)] * 2)[0], (1, -0.4, -0.2)]
    p['expr'] = _face(expr, t, True, seed); return p
def act_take(t, expr='shock', seed=0.0):
    """Surprise: quick squash down (anticipation), then jump back leaning away with a leg up and arms up; '!' pops."""
    a = min(1.0, t / 0.12); b = _ease_back(min(1.0, max(0.0, (t - 0.12) / 0.3))); c = _ss((t - 0.9) / 0.6)
    p = life(P_stand(expr), t, seed, 0.5)
    p['sq'] = -0.09 * a * (1 - b) + 0.07 * b * (1 - c)
    p['hip'] = C3['LEG'] - 0.06 * a * (1 - b) + 0.05 * b * (1 - c)
    p['pitch'] = -16 * b * (1 - 0.6 * c); p['hipz'] = -0.1 * b
    p['feet'] = [(-0.12, 0, 0.02 - 0.12 * b), (0.12, 0.14 * b * (1 - c), 0.12 * b)]
    p['knees'] = [(0, 0, 1), (0, 0.4, 1)]
    p['hands'] = [(-0.3 - 0.06 * b, 0.2 + 0.32 * b, 0.12 * b), (0.3 + 0.06 * b, 0.2 + 0.32 * b, 0.12 * b)]
    p['elbows'] = [(-1, -0.6, 0), (1, -0.6, 0)]
    p['head'] = (-10 * b, 0, 4 * b); p['bang'] = _ease_back(min(1.0, max(0.0, (t - 0.1) / 0.25)), 2.5) * (1 - _ss((t - 1.6) / 0.25))
    p['expr'] = expr; return p
def act_scratch(t, expr='nervous', seed=0.0):
    """Puzzled head scratch: arm comes up beside the head, elbow out, hand scratches; head tilts."""
    R = C3['RH']; u = _ss(t / 0.3); w = 0.03 * math.sin(t * 2 * math.pi * 4.5) * u
    p = life(P_stand(expr), t, seed)
    hand = (0.31 + w, C3['BH'] + R * 1.05, 0.24)
    p['hands'] = [p['hands'][0], [p['hands'][1][i] + (hand[i] - p['hands'][1][i]) * u for i in range(3)]]
    p['elbows'] = [p['elbows'][0] if 'elbows' in p else (-1, -0.2, -0.4), (1, -0.2, 0.6)]
    p['head'] = (4, -6, -12 * u + 2 * math.sin(t * 3)); p['roll'] = p.get('roll', 0) - 3 * u
    p['expr'] = _face(expr, t, False, seed); return p
def act_laugh(t, expr='laugh', seed=0.0):
    """Belly laugh: bends over, rocks forward/back, head thrown up, hands on the belly/knees, bouncing."""
    u = _ss(t / 0.35); r = math.sin(t * 2 * math.pi * 2.2)
    p = blend_pose(life(P_stand(expr), t, seed), P_laugh(expr), u)
    p['pitch'] = p.get('pitch', 0) + 8 * r * u; p['hip'] = p.get('hip', C3['LEG']) - 0.025 * max(0, r) * u
    p['sq'] = 0.03 * r * u; h = list(p['head']); h[0] -= 8 * r * u; h[2] += 6 * math.sin(t * 5) * u; p['head'] = h
    p['expr'] = expr if (int(t * 30) // 4) % 2 == 0 else expr + '_m2'; return p   # 'ha-ha': wide laugh <-> slightly smaller
def act_hips(t, expr='smirk', seed=0.0, talk=False):
    p = life(P_hips(expr), t, seed); p['expr'] = _face(expr, t, talk, seed); return p
def act_stagger(t, expr='angry', seed=0.0):
    """Carrying something heavy: deep forward lean, bent knees, wobbling side to side, short shuffling steps."""
    p = act_walk(t * 0.6, speed=0.35, expr=expr, seed=seed); w = math.sin(t * 5)
    p['pitch'] = 24 + 5 * w; p['roll'] = 9 * w; p['hip'] = C3['LEG'] - 0.12; p['knees'] = [(-0.3, 0, 1), (0.3, 0, 1)]
    p['hands'] = [(-0.2, 0.5, 0.3), (0.2, 0.5, 0.3)]; p['elbows'] = [(-1, -0.5, 0), (1, -0.5, 0)]
    p['head'] = (-18, 0, 6 * w); return p

# ---------------- story cards -> 3D poses (the exporter writes each actor's rick.js opts) ----------------
SEAT_H = 0.46
def _arm_target(name, s, t, R=None):
    """Body-space hand target for a rick.js arm pose name (s = -1 left, +1 right)."""
    R = C3['RH']; BH = C3['BH']; hy = BH + R * 0.62        # head centre (body space)
    T = {
        'hang':   (s * 0.27, 0.03, 0.07),           # arm hugs the body side, hand resting by the pants (reference)
        'lap':    (s * 0.16, 0.07, 0.26),
        'desk':   (s * 0.13, 0.3, 0.42),            # seated 'hold': hand forward on the desk / book           # seated: hand resting on the thigh
        'hip':    (s * 0.23, 0.34, 0.05),          # knuckles on the waist, elbow out level with it
        'wave':   (s * (0.42 + 0.06 * math.sin(t * 2 * math.pi * 2.2)), 0.98, 0.1),
        'up':     (s * 0.3, 1.12, 0.06),
        'point':  (s * 0.62, 0.56, 0.24),
        'hold':   (s * 0.14, 0.34, 0.3),
        'holdUp': (s * 0.3, 0.5, 0.28),             # chest height, beside (never in front of) the face
        'staff':  (s * 0.32, 0.36, 0.14),
        'chin':   (s * 0.09, hy - R * 0.88, R * 1.0),   # knuckles under the chin, in front of the neck
        'mouth':  (s * 0.24, hy - R * 0.42, R * 0.78),   # hand at the cheek beside the mouth (arm never crosses the face)
        'cross':  (-s * 0.11, 0.36, 0.25),
        'thumb':  (s * 0.4, 0.5, 0.22),
        # 2026-12 railroad-reference poses
        'cane':   (s * 0.2, 0.02, 0.22),            # hand resting on a cane / umbrella planted in front-side
        'behind': (s * 0.1, 0.18, -0.24),           # hands clasped behind the back (lecturing, inspecting)
        'shrug':  (s * 0.4, 0.4, 0.14),             # palms out at the sides, elbows tucked
        'fist':   (s * 0.24, 0.62, 0.3),            # raised fist in front of the chest (rage, triumph)
        'lapel':  (s * 0.09, 0.5, 0.21),            # thumb hooked in the vest / lapel (smug boss)
        'saw':    (s * 0.16, 0.06 + 0.04 * math.sin(t * 2 * math.pi * 2.4), 0.36 + 0.13 * math.sin(t * 2 * math.pi * 2.4)),   # working stroke
        'knee':   (s * 0.16, -0.04, 0.24),          # hand on the knee (crouched / leaning in)
        'pocket': (s * 0.17, 0.2, 0.13),            # hands tucked into the front pockets (relaxed, smug) - hand hidden
    }
    E = {'hang': (s, 0.15, -0.2), 'lap': (s, -0.3, -0.2), 'desk': (s, -0.5, -0.2), 'hip': (s, 0.25, -0.5), 'wave': (s, -0.6, 0), 'up': (s, -0.3, 0), 'point': (s, 0, -0.3), 'hold': (s, -0.6, -0.2),
         'holdUp': (s, -0.8, 0), 'staff': (s, -0.4, -0.2), 'chin': (s * 0.7, -1, 0.1), 'mouth': (s, -1, 0.05), 'cross': (s, -0.5, 0.3), 'thumb': (s, -0.5, 0),
         'cane': (s, -0.3, -0.3), 'behind': (s, -0.4, -0.6), 'shrug': (s, -1, -0.1), 'fist': (s, -0.8, 0), 'lapel': (s, -0.6, 0.1), 'saw': (s, 0.2, -0.6), 'knee': (s, -0.2, -0.3), 'pocket': (s, 0.1, -0.7)}
    if isinstance(name, dict):    # {a, b, t} blend between two arm poses
        A, Ea = _arm_target(name.get('a', 'hang'), s, t); B_, Eb = _arm_target(name.get('b', 'hang'), s, t); u = _snap(name.get('t', 0))
        return tuple(a + (b - a) * u for a, b in zip(A, B_)), tuple(a + (b - a) * u for a, b in zip(Ea, Eb))
    return T.get(name, T['hang']), E.get(name, E['hang'])

def _snap(u):
    """Pose-to-pose timing: most of the move happens in the first ~40%, a small overshoot, then a settle (snap + hold)."""
    u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3 + 0.12 * math.sin(math.pi * min(1.0, u * 1.25)) * (1 - u)
def _rnd(k, seed):
    v = math.sin(k * 12.9898 + seed * 78.233) * 43758.5453; return (v - math.floor(v)) * 2 - 1
def _held(t, period, seed):
    """Smooth random value in [-1, 1] that moves quickly, then holds (glances and weight shifts, not a sine wobble)."""
    x = t / period + seed * 0.37; k = math.floor(x); u = min(1.0, (x - k) * 3.5); e = u * u * (3 - 2 * u)
    return _rnd(k, seed) + (_rnd(k + 1, seed) - _rnd(k, seed)) * e

def acting(p, o, t, seed, sit, walking, ex):
    """Life on top of every pose, POSE-TO-POSE (railroad reference, 2026-12): the body holds still between beats; motion comes
    from held weight shifts and glances that snap then hold, slow breathing, talk beats that snap the head on accents, and a
    one-off 'hit' when the expression changes (head pop + squash + settle). No continuous jitter or sine wobble."""
    talk = o.get('talk', 0) or 0; face_hand = any(o.get(k_) in ('chin', 'mouth') for k_ in ('L', 'R'))
    hk = 0.35 if face_hand else 1.0; age = o.get('_age', 9.0)
    br = math.sin(t * 2.2 + seed)
    p['sq'] = p.get('sq', 0) + 0.008 * br; p['pitch'] = p.get('pitch', 0) + 0.5 * br
    h = list(p.get('head', (0, 0, 0)))
    if not walking:
        h[1] += 10 * _held(t, 2.3, seed + 3) * hk; h[0] += 3 * _held(t, 2.9, seed + 5) * hk
        if not sit:      # weight shift: hips slide over one foot and HOLD there
            w = _held(t, 3.4, seed * 1.7)
            p['hipx'] = p.get('hipx', 0) + 0.03 * w; p['roll'] = p.get('roll', 0) + 3 * w
            p['hip'] = p.get('hip', C3['LEG']) - 0.01 * abs(w)
        else:            # seated: lean in and out on holds, legs dangle and swing slowly
            p['pitch'] = p.get('pitch', 0) + 3 * _held(t, 3.1, seed + 7)
            fe = [list(v) for v in p['feet']]
            for i in range(2): fe[i][2] += 0.035 * math.sin(t * 1.6 + seed + i * 2.5)
            p['feet'] = [tuple(v) for v in fe]
    if talk > 0.05:      # talking: the head SNAPS to a new angle on accents and holds; free hands make held gestures
        h[0] += 6 * talk * _held(t, 0.55, seed + 11) * hk; h[2] += 5 * talk * _held(t, 0.8, seed + 13) * hk
        p['pitch'] = p.get('pitch', 0) + 3
        hs = [list(v) for v in p['hands']]
        for i, k_ in enumerate(('L', 'R')):
            if o.get(k_, 'hang') in ('hang', 'lap', 'hip') and not o.get('prop' + k_):
                g = max(0.0, _held(t, 0.9, seed + 17 + i * 5)) * talk
                hs[i][1] += 0.16 * g; hs[i][2] += 0.16 * g; hs[i][0] += (-1 if i == 0 else 1) * 0.06 * g
        p['hands'] = [tuple(v) for v in hs]
    base = ex.split('_')[0]
    hit = math.exp(-age * 9.0)            # 'hit' on every expression change, gone after ~0.35 s
    p['sq'] = p.get('sq', 0) - 0.05 * hit * math.cos(age * 26); h[0] -= 9 * hit
    if base in ('shock', 'nervous'):
        p['pitch'] = p.get('pitch', 0) - 6 * min(1.0, age * 6); h[0] -= 4
        p['roll'] = p.get('roll', 0) + 3 * hit * math.sin(age * 45)
    elif base in ('angry', 'stern', 'fume'):
        p['pitch'] = p.get('pitch', 0) + 5; h[0] -= 5
        p['roll'] = p.get('roll', 0) + (3.5 if base == 'fume' else 2) * hit * math.sin(age * 40)
    elif base in ('smile', 'beam', 'grin', 'laugh', 'smirk', 'smugsmile', 'scheme', 'sly'):
        h[2] += 6 * hk; p['pitch'] = p.get('pitch', 0) - 2          # head cocked, chest up: smug, not bouncy
    elif base in ('sleepy', 'bored', 'deadpan', 'unimpressed'):
        p['pitch'] = p.get('pitch', 0) + 3; h[0] += 4
    elif base == 'think':
        h[2] += 9 * hk; h[0] -= 5 * hk
    hs = [list(v) for v in p['hands']]   # hands ride the breath very slightly
    for i in range(2): hs[i][1] += 0.006 * math.sin(t * 2.2 + seed + i * 0.8)
    p['hands'] = [tuple(v) for v in hs]; p['head'] = h
    return p

def card_pose(o, t, seed=0.0, speed=0.0, k=1.0):
    """rick.js card opts -> 3D pose (+ acting on top): pose stand|sit, expr, look, L/R arms, talk, blink, headTilt, walking."""
    ex = o.get('expr', 'neutral'); sit = o.get('pose') == 'sit'
    if speed > 0.18 and not sit:
        p = act_walk(t, max(0.5, min(1.6, speed)), ex, seed=seed)
    elif o.get('pose') == 'crouch':
        p = P_crouch(ex)
    elif sit:
        # thighs run forward over the seat edge, shins hang down in front of it (a straight hip-to-floor leg cut through sofas)
        p = dict(hip=0.0, pitch=-2, feet=[(-0.12, -0.42, 0.3), (0.12, -0.42, 0.3)], knees=[(-0.05, 1, 0.3), (0.05, 1, 0.3)])
        p = life(p, t, seed, 0.7); p['hands'] = [(-0.16, 0.07, 0.26), (0.16, 0.07, 0.26)]
    else:
        p = life(P_stand(ex), t, seed)
    # arms from the card (walk keeps its own swing unless the card asks for something specific)
    hands, elbows = list(p['hands']), list(p.get('elbows', [(-1, -0.2, -0.4), (1, -0.2, -0.4)]))
    for i, (k_, s_) in enumerate((('L', -1), ('R', 1))):
        nm = o.get(k_, 'hang')
        if sit and nm == 'hang': nm = 'lap'
        if sit and nm == 'hold': nm = 'desk'
        if o.get('pose') == 'crouch' and nm == 'hang': continue
        if speed > 0.18 and not sit and nm in ('hang', None): continue
        hands[i], elbows[i] = _arm_target(nm, s_, t)
    p['hands'], p['elbows'] = hands, elbows; p['hands_body'] = (True, True)
    p['hide_hands'] = tuple(o.get(k_) == 'pocket' for k_ in ('L', 'R'))
    # headTilt: story idle values are small degrees (|v| up to 1.5); Theo's laugh rock uses radians (|v| <= 0.1)
    ht = o.get('headTilt', 0) or 0; ht = ht * 57.3 * 0.6 if abs(ht) <= 0.1 and ht != round(ht, 1) else ht * 1.5
    face_hand = any(o.get(k_) in ('chin', 'mouth') for k_ in ('L', 'R'))
    h = list(p.get('head', (0, 0, 0))); h[1] += 28 * o.get('look', 0) * (0.25 if face_hand else 1); h[2] += ht
    p['head'] = h
    # face: lip-sync from the story's talk value, blinks from the story
    tk = o.get('talk', 0) or 0
    m = 'm3' if tk > 0.7 else 'm2' if tk > 0.4 else 'm1' if tk > 0.1 else ''
    if m: p['expr'] = ex + '_' + m
    elif o.get('blink') and ex not in ('laugh', 'beam', 'bored', 'sleepy'): p['expr'] = ex + '_blink'
    else: p['expr'] = ex
    if ex == 'laugh' and not m: p['expr'] = ex if (int(t * 30) // 4) % 2 == 0 else ex + '_m2'
    if o.get('squash'): p['sq'] = p.get('sq', 0) + o['squash']
    p = acting(p, o, t, seed, sit, speed > 0.18 and not sit, ex)
    ln = o.get('lean', 0) or 0
    if ln:   # lean IN toward the camera / the other character to make a point (whole body tips from the ankles, head stays up)
        p['pitch'] = p.get('pitch', 0) + 24 * ln; p['hipz'] = p.get('hipz', 0) + 0.06 * ln
        h = list(p['head']); h[0] -= 16 * ln; p['head'] = h
    if o.get('fume'): p['fume'] = o['fume']
    if o.get('tint'): p['tint'] = o['tint'] if isinstance(o['tint'], (list, tuple)) else ('#7b3fa6', float(o['tint']))
    p['t'] = t
    return p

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
    # small snout bump ABOVE the lip line (never covers the grin) + nose on its tip
    MZ = (0, 0.008, 0.15); MS = (0.058, 0.045, 0.075)
    _o(name + '_mzu', _ell(1.0, MS), HEAD, loc=(0, hy + MZ[1], hz + MZ[2]), parent=U, smooth=True, ink=0.004)
    _o(name + '_nose', _ell(1.0, (0.036, 0.026, 0.028)), mat_toon('#a8675a', 0.6, 0.2), loc=(0, hy + MZ[1] + 0.02, hz + MZ[2] + 0.07), parent=U, smooth=True, ink=0)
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
    G = D['G']; G.location = pos; G.rotation_mode = 'YXZ'; G.rotation_euler = (math.radians(pitch) - 0.35 * tilt, math.radians(yaw), math.radians(roll))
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
    D['U'].location = (0, bob + rip * 0.42, -rip * 0.08); D['U'].rotation_euler = (-rip * 0.45, 0, rip * 0.12)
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

# SCP-096: custom emaciated rig (Y-up under ROOT, faces +z at yaw 0, feet on y = 0, ~2.35 m tall). Needs blender/dog.py helpers.
# make_shy(name) -> dict ; pose_shy(D, pos, yaw, t, arms='hang', walk=0, run=0, hunch=0.25, scream=0, show=True, hands=None, head_turn=0)
#   arms: 'hang' | 'up' | 'cover' | 'reach' | 'wide' | 'hands' (then hands=((lx,ly,lz),(rx,ry,rz)) local targets)
SKIN = '#e7e0e0'
def _seg(name, r0, r1, M, parent):
    return _o(name, g_cyl(r1, r0, 1.0, 12), M, parent=parent, smooth=True, ink=0.009)
def _place(o, a, b, k=1.0):
    a = Vector(a); b = Vector(b); v = b - a; ln = max(v.length, 1e-4)
    o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(v.normalized()); o.scale = (1, ln * k, 1)
def _ik2(A, T, l1, l2, pole):
    A = Vector(A); T = Vector(T); d = T - A; L = min(d.length, (l1 + l2) * 0.999); d = d.normalized()
    a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0))
    p = Vector(pole); p = (p - d * p.dot(d)).normalized() if (p - d * p.dot(d)).length > 1e-5 else Vector((0, 0, 1))
    return A + d * a + p * h, A + d * L
def make_shy(name='shy'):
    D = {'name': name}; G = grp(name); D['G'] = G
    M = mat_toon(SKIN, 0.95, 0.0, emit=SKIN, emit_s=0.3); H = mat_toon('#f4f0ee', 0.95, 0.0, emit='#f4f0ee', emit_s=0.45); HAND = mat_toon('#ead2d3', 0.95, 0.0, emit='#ead2d3', emit_s=0.3); D['M'] = M
    D['segs'] = {k: _seg(f'{name}_{k}', *rr, M, G) for k, rr in {
        'uaL': (0.04, 0.032), 'uaR': (0.04, 0.032), 'faL': (0.032, 0.026), 'faR': (0.032, 0.026),
        'thL': (0.05, 0.038), 'thR': (0.05, 0.038), 'shL': (0.038, 0.03), 'shR': (0.038, 0.03),
        'waist': (0.075, 0.1), 'neck': (0.045, 0.04)}.items()}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(0.042, 12, 8), M, parent=G, smooth=True, ink=0.009) for k in ('elL', 'elR', 'knL', 'knR')}
    # ribcage + rib decal, pelvis
    D['chest'] = grp(name + '_chest', parent=G)
    _o(name + '_rib', _ell(1.0, (0.165, 0.23, 0.1)), M, parent=D['chest'], smooth=True, ink=0.009)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'shy_ribs.png'), sc=(0.167, 0.232, 0.102), R0=0.24, zmin=0.0)
    _o(name + '_ribd', bm, m, parent=D['chest'], ink=0, shadow=False)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.13, 0.09, 0.09)), M, parent=G, smooth=True, ink=0.009)
    # head: tall bald skull with face decal; jaw on a pivot that stretches down when screaming
    D['head'] = grp(name + '_head', parent=G)
    _o(name + '_skull', _ell(1.0, (0.105, 0.17, 0.12)), H, parent=D['head'], smooth=True, ink=0.009)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'shy_skull.png'), sc=(0.107, 0.172, 0.122), R0=0.19, zmin=0.0)
    _o(name + '_skd', bm, m, parent=D['head'], ink=0, shadow=False)
    for sx in (-1, 1): _o(name + '_ear', _ell(1.0, (0.018, 0.04, 0.025)), H, loc=(sx * 0.105, 0.0, -0.01), parent=D['head'], smooth=True, ink=0.004)
    D['jawp'] = grp(name + '_jawp', loc=(0, -0.09, 0.015), parent=D['head'])
    _o(name + '_jaw', _ell(1.0, (0.08, 0.085, 0.095)), H, loc=(0, -0.05, 0), parent=D['jawp'], smooth=True, ink=0.009)
    D['jawd'] = {}
    for k, fn in (('c', 'shy_jaw.png'), ('o', 'shy_jaw_open.png')):
        bm, m = _decal_shell(1.0, os.path.join(C3_TEX, fn), sc=(0.082, 0.087, 0.097), R0=0.09, zmin=0.0)
        D['jawd'][k] = _o(f'{name}_jd{k}', bm, m, loc=(0, -0.05, 0), parent=D['jawp'], ink=0, shadow=False)
    # hands: palm + four long fingers + thumb (on a wrist group)
    D['hand'] = {}
    for sd in ('L', 'R'):
        w = grp(f'{name}_wr{sd}', parent=G); D['hand'][sd] = w; sx = -1 if sd == 'L' else 1
        _o(f'{name}_palm{sd}', _ell(1.0, (0.055, 0.075, 0.022)), HAND, loc=(0, -0.07, 0), parent=w, smooth=True, ink=0.004)
        for i in range(4):
            xo = (i - 1.5) * 0.026; ln = 0.17 - abs(i - 1.5) * 0.02
            f_ = _o(f'{name}_fg{sd}{i}', g_cyl(0.009, 0.012, ln, 8), HAND, parent=w, smooth=True, ink=0.003)
            f_.location = (xo * 1.2, -0.14 - ln / 2, 0.0); f_.rotation_euler = (0, 0, xo * 1.6)
        t_ = _o(f'{name}_th{sd}', g_cyl(0.009, 0.012, 0.1, 8), HAND, parent=w, smooth=True, ink=0.003)
        t_.location = (-sx * 0.06, -0.08, 0.02); t_.rotation_euler = (0.3, 0, sx * 0.9)
    D['foot'] = {sd: _o(f'{name}_ft{sd}', _ell(1.0, (0.05, 0.03, 0.12)), M, parent=G, smooth=True, ink=0.004) for sd in ('L', 'R')}
    return D
def pose_shy(D, pos, yaw, t, arms='hang', walk=0.0, run=0.0, hunch=0.25, scream=0.0, show=True, hands=None, head_turn=0.0, crouch=0.15, hand_axes=None):
    G = D['G']; G.location = pos; G.rotation_euler = (0, math.radians(yaw), 0)
    for o_ in G.children_recursive: o_.hide_render = not show
    if not show: return
    gait = max(walk, run); ph = t * (7.0 if run > walk else 4.0)
    P = Vector((0, 1.12 - 0.12 * crouch + 0.03 * gait * abs(math.sin(ph)), 0.04 * run))
    hu = hunch + 0.25 * run; sp = Vector((0, math.cos(hu), math.sin(hu)))
    C = P + sp * 0.42; N = C + sp * 0.3; Hd = N + Vector((0, 0.16, 0.09 + 0.1 * hu))
    D['pelvis'].location = P; _place(D['segs']['waist'], P, C + sp * -0.1)
    D['chest'].location = C + sp * 0.05; D['chest'].rotation_mode = 'XYZ'; D['chest'].rotation_euler = (-hu, 0, 0)
    _place(D['segs']['neck'], C + sp * 0.18, Hd + Vector((0, -0.1, -0.03)))
    D['head'].location = Hd; D['head'].rotation_mode = 'XYZ'; D['head'].rotation_euler = (-0.15 * scream, math.radians(head_turn), 0.05 * math.sin(t * 1.3))
    D['jawp'].scale = (1 + 0.15 * scream, 1 + 3.4 * scream, 1)
    for k, o_ in D['jawd'].items(): o_.hide_render = (k == 'o') != (scream > 0.15)
    # legs: gait
    for i, sd in enumerate('LR'):
        sx = -1 if sd == 'L' else 1; ph2 = ph + (0 if sd == 'L' else math.pi)
        hip = P + Vector((sx * 0.1, -0.04, 0))
        fz = (0.34 if run > walk else 0.22) * gait * math.sin(ph2); fy = 0.12 * gait * max(0, math.cos(ph2))
        foot = Vector((sx * 0.19, 0.05 + fy, fz + 0.06))
        K, F = _ik2(hip, foot, 0.55, 0.55, (0, 0, 1)); K = K + Vector((sx * 0.04, 0, 0))
        _place(D['segs']['th' + sd], hip, K); _place(D['segs']['sh' + sd], K, F); D['knobs']['kn' + sd].location = K
        D['foot'][sd].location = F + Vector((0, -0.03, 0.06)); D['foot'][sd].rotation_euler = (0, 0, 0)
    # arms
    for i, sd in enumerate('LR'):
        sx = -1 if sd == 'L' else 1; S_ = C + sp * 0.2 + Vector((sx * 0.19, 0, 0))
        sw = 0.2 * gait * math.sin(ph + (math.pi if sd == 'L' else 0))
        tg = {'hang': (sx * 0.62, 0.34, 0.18 + sw), 'up': (sx * 0.45, 2.85, 0.15), 'reach': (sx * 0.2, 1.75, 1.05),
              'cover': (sx * 0.06, Hd.y + 0.02, Hd.z + 0.16), 'wide': (sx * 0.95, 1.5, 0.45)}.get(arms, (sx * 0.62, 0.34, 0.18))
        if arms == 'hands' and hands: tg = hands[i]
        ax = hand_axes[i] if hand_axes else None
        if ax:   # palm centre sits ON the contact point (just outside the surface), fingers wrap along fd
            fd = Vector(ax[0]).normalized(); nn = Vector(ax[1]).normalized()
            T = Vector(tg) - fd * 0.091 + nn * 0.035
        else: T = Vector(tg) + Vector((0, 0.03 * math.sin(t * 2 + i), 0))
        pole = (sx * 0.6, -0.3, -0.6) if arms in ('hang', 'wide') else (sx * 0.8, -0.6, -0.2)
        E, W_ = _ik2(S_, T, 0.8, 0.78, pole)
        _place(D['segs']['ua' + sd], S_, E); _place(D['segs']['fa' + sd], E, W_); D['knobs']['el' + sd].location = E
        h = D['hand'][sd]; h.location = W_; h.rotation_mode = 'QUATERNION'
        h.rotation_quaternion = Vector((0, -1, 0)).rotation_difference((W_ - E).normalized()); h.scale = (1.3, 1.3, 1.3)
        if ax:
            Y = -fd; Z = (nn - Y * nn.dot(Y)).normalized(); X = Y.cross(Z)
            from mathutils import Matrix
            h.rotation_quaternion = Matrix((X, Y, Z)).transposed().to_quaternion()

# Jason: big slasher built on the shy.py IK skeleton (Y-up under ROOT, faces +z at yaw 0, feet on y = 0, ~2.05 m tall).
# Needs shy.py (_seg/_place/_ik2) and dog.py (_ell/_decal_shell/_o) helpers.
# make_jason(name) -> dict
# pose_jason(D, pos, yaw, t, arms='hang', walk=0, hunch=0.12, head_turn=0, head_tilt=0, mask=1, swing=0, hands=None, lean=0, crouch=0)
#   arms: 'hang' | 'raise' (machete up behind the head) | 'swing' (swing=0 wound up -> 1 follow-through) | 'hands' (hands=((l),(r)) local targets)
#         | 'grab' (both fists forward at chest height)
JSKIN = '#b79a8c'
def make_jason(name='jason'):
    D = {'name': name}; G = grp(name); D['G'] = G
    SH = mat_toon('#4f6b4a', 0.95, 0.03); SHd = mat_toon('#3f573b', 0.95, 0.03); PA = mat_toon('#8a8780', 0.95, 0.03)
    SK = mat_toon(JSKIN, 0.95, 0.02, emit=JSKIN, emit_s=0.15); BO = mat_toon('#1d1b20', 0.7, 0.15)
    HEADM = mat_toon('#6f665a', 0.95, 0.02)
    seg = lambda k, r0, r1, M: _seg(f'{name}_{k}', r0, r1, M, G)
    D['segs'] = {'uaL': seg('uaL', 0.085, 0.075, SH), 'uaR': seg('uaR', 0.085, 0.075, SH),
                 'faL': seg('faL', 0.07, 0.058, SK), 'faR': seg('faR', 0.07, 0.058, SK),
                 'thL': seg('thL', 0.11, 0.09, PA), 'thR': seg('thR', 0.11, 0.09, PA),
                 'shL': seg('shL', 0.09, 0.075, PA), 'shR': seg('shR', 0.09, 0.075, PA),
                 'neck': seg('neck', 0.075, 0.07, HEADM)}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(r, 12, 8), M, parent=G, smooth=True, ink=0.009)
                  for k, r, M in (('elL', 0.078, SH), ('elR', 0.078, SH), ('knL', 0.095, PA), ('knR', 0.095, PA))}
    for sd in 'LR':   # rolled-up sleeve cuff at the elbow
        D['knobs']['cf' + sd] = _o(f'{name}_cf{sd}', g_cyl(0.085, 0.085, 0.06, 14), SHd, parent=G, smooth=True, ink=0.007)
    # torso: broad barrel chest + shirt front decal + belt + hips
    D['chest'] = grp(name + '_chest', parent=G)
    _o(name + '_torso', _ell(1.0, (0.27, 0.34, 0.18)), SH, parent=D['chest'], smooth=True, ink=0.01)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_shirt.png'), sc=(0.272, 0.342, 0.182), R0=0.36, zmin=0.05)
    _o(name + '_shirtd', bm, m, parent=D['chest'], ink=0, shadow=False)
    for sx in (-1, 1): _o(name + '_shoulder', _ell(1.0, (0.11, 0.1, 0.12)), SH, loc=(sx * 0.25, 0.2, 0), parent=D['chest'], smooth=True, ink=0.009)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.24, 0.15, 0.16)), PA, parent=G, smooth=True, ink=0.01)
    D['belt'] = _o(name + '_belt', g_cyl(0.215, 0.215, 0.06, 24), BO, parent=G, smooth=True, ink=0.006)
    # head: bald rotten scalp + hockey mask (front decal, cracked variant), mask can be torn off (mask=0)
    D['head'] = grp(name + '_head', parent=G); D['head'].scale = (1.22, 1.22, 1.22)
    _o(name + '_skull', _ell(1.0, (0.135, 0.165, 0.145)), HEADM, parent=D['head'], smooth=True, ink=0.01)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_face.png'), sc=(0.137, 0.167, 0.147), R0=0.17, zmin=0.0)
    D['face'] = _o(name + '_faced', bm, m, parent=D['head'], ink=0, shadow=False)
    for i in range(7):   # lumpy scalp
        a = i * 0.9; _o(name + '_lump', _ell(1.0, (0.04, 0.03, 0.04)), HEADM, loc=(0.1 * math.sin(a), 0.1 + 0.04 * math.cos(a * 1.7), -0.05 + 0.06 * math.cos(a)), parent=D['head'], smooth=True, ink=0.004)
    D['mask'] = grp(name + '_maskg', parent=D['head'])
    _o(name + '_maskb', _ell(1.0, (0.128, 0.162, 0.06)), mat_toon('#ece6d6', 0.6, 0.1, emit='#ece6d6', emit_s=0.3), loc=(0, -0.005, 0.12), parent=D['mask'], smooth=True, ink=0.008)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_mask.png'), sc=(0.131, 0.165, 0.063), R0=0.165, zmin=0.0)
    D['maskd'] = _o(name + '_maskd', bm, m, loc=(0, -0.005, 0.122), parent=D['mask'], ink=0, shadow=False)
    D['strap'] = _o(name + '_strap', g_cyl(0.14, 0.14, 0.025, 24), BO, loc=(0, 0.06, 0.0), rot=(0.15, 0, 0), parent=D['mask'], smooth=True, ink=0.004)
    D['faceF'] = grp(name + '_faceF', loc=(0, 0.0, 0.2), parent=D['head'])   # just in front of the mask (contact point for grabs)
    D['shp'] = {sd: grp(f'{name}_shp{sd}', parent=G) for sd in 'LR'}          # top of each shoulder (bite point)
    # fists: knuckle ball + thumb; boots
    D['hand'] = {}
    for sd in ('L', 'R'):
        w = grp(f'{name}_wr{sd}', parent=G); D['hand'][sd] = w; sx = -1 if sd == 'L' else 1
        _o(f'{name}_fist{sd}', _ell(1.0, (0.075, 0.085, 0.07)), SK, loc=(0, -0.07, 0), parent=w, smooth=True, ink=0.006)
        _o(f'{name}_thumb{sd}', _ell(1.0, (0.025, 0.045, 0.025)), SK, loc=(-sx * 0.06, -0.06, 0.03), parent=w, smooth=True, ink=0.004)
    D['foot'] = {sd: _o(f'{name}_bt{sd}', _ell(1.0, (0.085, 0.06, 0.16)), BO, parent=G, smooth=True, ink=0.006) for sd in ('L', 'R')}
    # machete in the right fist: black grip + long blade (blade runs along local +z of the grip group)
    D['mach'] = grp(name + '_mach', loc=(0, -0.07, 0), parent=D['hand']['R'])
    STEEL = mat_toon('#c3c7cc', 0.25, 0.6, emit='#c3c7cc', emit_s=0.25)
    _o(name + '_grip', g_cyl(0.022, 0.022, 0.2, 10), BO, rot=(math.pi / 2, 0, 0), parent=D['mach'], ink=0.004)
    bl = bmesh.new()   # flat blade: wide near the tip, slight curve
    P_ = [(0, -0.03, 0.1), (0, 0.045, 0.1), (0, 0.065, 0.55), (0, 0.1, 0.74), (0, 0.0, 0.84), (0, -0.04, 0.72)]
    vs = [bl.verts.new((x - 0.006, y, z)) for x, y, z in P_] + [bl.verts.new((x + 0.006, y, z)) for x, y, z in P_]
    n_ = len(P_); bl.faces.new(vs[:n_]); bl.faces.new(vs[n_:][::-1])
    for i in range(n_): j = (i + 1) % n_; bl.faces.new((vs[i], vs[j], vs[n_ + j], vs[n_ + i]))
    D['blade'] = _o(name + '_blade', bl, STEEL, parent=D['mach'], ink=0.006)
    D['blood'] = _o(name + '_bld', _ell(1.0, (0.008, 0.03, 0.12)), mat_toon('#8a1820', 0.6, 0.1), loc=(0, 0.035, 0.6), parent=D['mach'], smooth=True, ink=0)
    D['blood'].hide_render = True
    return D
def pose_jason(D, pos, yaw, t, arms='hang', walk=0.0, hunch=0.12, head_turn=0.0, head_tilt=0.0, mask=1.0, swing=0.0, hands=None,
               lean=0.0, crouch=0.0, show=True, breathe=1.0, run=0.0, mach_roll=1.57):
    G = D['G']; G.location = pos; G.rotation_euler = (0, math.radians(yaw), 0)
    for o_ in G.children_recursive: o_.hide_render = not show
    D['blood'].hide_render = True
    if not show: return
    gait = max(walk, run); ph = t * (6.5 if run > walk else 4.2)
    P = Vector((0, 1.02 - 0.18 * crouch + 0.025 * gait * abs(math.sin(ph)), 0.0))
    hu = hunch + 0.15 * run + lean; sp = Vector((0, math.cos(hu), math.sin(hu)))
    tw = 0.0
    if arms == 'swing': tw = (-0.6 + 1.4 * swing)   # torso twist through the swing
    C = P + sp * 0.36; Hd = C + sp * 0.5 + Vector((0, 0.05, 0.04))
    br = 0.012 * breathe * math.sin(t * 2.1)
    D['pelvis'].location = P + Vector((0, 0.02, 0)); D['belt'].location = P + sp * 0.12
    D['belt'].rotation_mode = 'XYZ'; D['belt'].rotation_euler = (hu, 0, 0)
    D['chest'].location = C + sp * 0.06; D['chest'].rotation_mode = 'XYZ'; D['chest'].rotation_euler = (hu, tw * 0.5, 0)
    D['chest'].scale = (1 + br, 1 + br, 1 + br)
    _place(D['segs']['neck'], C + sp * 0.33, Hd + Vector((0, -0.12, -0.02)))
    D['head'].location = Hd; D['head'].rotation_mode = 'XYZ'
    D['head'].rotation_euler = (math.radians(head_tilt) + 0.6 * hu, math.radians(head_turn) + tw * 0.3, 0.03 * math.sin(t * 0.9))
    D['mask'].hide_render = mask < 0.5
    for o_ in D['mask'].children: o_.hide_render = mask < 0.5
    for i, sd in enumerate('LR'):
        sx = -1 if sd == 'L' else 1; ph2 = ph + (0 if sd == 'L' else math.pi)
        hip = P + Vector((sx * 0.13, -0.06, 0))
        fz = (0.36 if run > walk else 0.26) * gait * math.sin(ph2); fy = 0.12 * gait * max(0, math.cos(ph2))
        foot = Vector((sx * 0.17, 0.07 + fy, fz + 0.02))
        K, F = _ik2(hip, foot, 0.5, 0.5, (0, 0, 1))
        _place(D['segs']['th' + sd], hip, K); _place(D['segs']['sh' + sd], K, F); D['knobs']['kn' + sd].location = K
        D['foot'][sd].location = F + Vector((0, -0.01, 0.06)); D['foot'][sd].rotation_euler = (0, 0, 0)
    cz, sz = math.cos(tw * 0.5), math.sin(tw * 0.5)
    rot = lambda v: Vector((v.x * cz + v.z * sz, v.y, -v.x * sz + v.z * cz))
    mach = None
    for i, sd in enumerate('LR'):
        sx = -1 if sd == 'L' else 1; S_ = C + sp * 0.24 + rot(Vector((sx * 0.3, 0, 0)))
        D['shp'][sd].location = S_ + Vector((0, 0.1, 0))
        sw = 0.25 * gait * math.sin(ph + (math.pi if sd == 'L' else 0))
        if arms == 'raise':
            tg = (0.38, 2.2, -0.08)
            if sd == 'L': tg = (-0.42, 1.05, 0.28)
            mach = (0.0, 0.5, -0.9)
        elif arms == 'swing':
            a = math.radians(-120 + 230 * swing)   # right fist sweeps from back-right, across the front, to the left
            tg = (0.62 * math.cos(a) * -1 if sd == 'R' else -0.42, 1.35 if sd == 'R' else 1.0, 0.55 * math.sin(-a) if sd == 'R' else 0.3)
            b = math.radians(-30 + 180 * min(swing, 1.1))   # fist rides an arc OUTSIDE the torso: right side -> front -> left side
            if sd == 'R': tg = (0.6 * math.cos(b), 1.45 - 0.2 * swing, 0.25 + 0.45 * math.sin(b))
            mach = (math.cos(b), 0.05, math.sin(b) + 0.2)
        elif arms == 'grab': tg = (sx * 0.22, 1.42, 0.62)
        elif arms == 'hands' and hands: tg = hands[i]
        else: tg = (sx * 0.4, 0.62, 0.1 + sw)
        T = Vector(tg) + Vector((0, 0.01 * math.sin(t * 2 + i), 0))
        pole = (sx * 0.5, -0.4, -0.6) if arms == 'hang' else (sx * 0.8, -0.5, -0.3)
        E, W_ = _ik2(S_, T, 0.42, 0.42, pole)
        _place(D['segs']['ua' + sd], S_, E); _place(D['segs']['fa' + sd], E, W_); D['knobs']['el' + sd].location = E
        cf = D['knobs']['cf' + sd]; cf.location = E + (W_ - E).normalized() * 0.05; cf.rotation_mode = 'QUATERNION'
        cf.rotation_quaternion = Vector((0, 1, 0)).rotation_difference((W_ - E).normalized())
        h = D['hand'][sd]; h.location = W_; h.rotation_mode = 'QUATERNION'
        h.rotation_quaternion = Vector((0, -1, 0)).rotation_difference((W_ - E).normalized())
        h.scale = (1.0, 1.0, 1.0)
    # machete: blade direction in G space (default: hanging down-forward from the fist)
    fa = (D['hand']['R'].location - D['knobs']['elR'].location).normalized()
    bd = Vector(mach).normalized() if mach else (fa * 0.55 + Vector((0, 0, 1))).normalized()
    M_ = D['mach']; M_.rotation_mode = 'QUATERNION'
    q_world = Vector((0, 0, 1)).rotation_difference(bd)
    from mathutils import Quaternion as _Q
    q_roll = _Q(bd, mach_roll)
    M_.rotation_quaternion = D['hand']['R'].rotation_quaternion.inverted() @ (q_roll @ q_world)

# Cartoon blood splats on the rigs. add_blood(D, name, spec) builds hidden splats; set_blood(D, level 0..1) reveals them
# progressively (each splat has a threshold). spec: [(group, (rx, ry, rz), (cx, cy, cz), [(dx, dy, dz, size, thr), ...]), ...]
import random as _brnd
from mathutils import Vector as _V
BLOOD_M = {}
def _blood_mat():
    if 'm' not in BLOOD_M: BLOOD_M['m'] = mat_toon('#a3121d', 0.35, 0.2, emit='#7a0c14', emit_s=0.25)
    return BLOOD_M['m']
def _surf(rad, cen, d):
    d = _V(d).normalized(); a, b, c = rad
    s = 1.0 / math.sqrt((d.x / a) ** 2 + (d.y / b) ** 2 + (d.z / c) ** 2)
    p = d * s; n = _V((p.x / a ** 2, p.y / b ** 2, p.z / c ** 2)).normalized()
    return _V(cen) + p, n
def add_blood(D, name, spec, seed=7):
    R = _brnd.Random(seed); M = _blood_mat(); out = D.setdefault('bsplat', [])
    for gk, rad, cen, dots in spec:
        par = D[gk] if not isinstance(gk, tuple) else D[gk[0]][gk[1]]
        for k, (dx, dy, dz, sz, thr) in enumerate(dots):
            p, n = _surf(rad, cen, (dx, dy, dz)); q = n.to_track_quat('Z', 'Y')
            from mathutils import Quaternion as _Q
            base = n.to_track_quat('Z', 'Y'); dn = _V((0, -1, 0)) - n * (-n.y)
            # main puddle (irregular: 2 overlapping flat ovals), radial spikes, 1-2 drips running down
            parts = [((0, 0), (sz, sz * R.uniform(0.75, 0.95)), R.uniform(0, 3.1)), ((sz * 0.35, sz * 0.2), (sz * 0.7, sz * 0.55), R.uniform(0, 3.1))]
            for k2 in range(R.randint(5, 7)):
                ang = k2 * 6.283 / 6 + R.uniform(-0.4, 0.4); r = sz * R.uniform(1.15, 1.6)
                parts.append(((math.cos(ang) * r, math.sin(ang) * r), (sz * R.uniform(0.32, 0.5), sz * R.uniform(0.07, 0.11)), ang))
                if R.random() < 0.5: parts.append(((math.cos(ang) * r * 1.45, math.sin(ang) * r * 1.45), (sz * 0.09, sz * 0.09), 0))
            for k2 in range(R.choice((1, 2))):
                ox = R.uniform(-0.5, 0.5) * sz; ln = sz * R.uniform(0.9, 1.6)
                parts.append(('drip', (ox, ln), None))
            for j, (off, rr, ang) in enumerate(parts):
                if off == 'drip':
                    ox, ln = rr; q = base; ty = q @ _V((0, 1, 0))
                    # orient the drip along the surface's downhill direction
                    dd = dn.normalized() if dn.length > 1e-3 else -(q @ _V((0, 1, 0)))
                    tx = dd.cross(n).normalized(); qd = _V(tx).to_track_quat('X', 'Z') if False else None
                    o = _o(f'{name}_bl{len(out)}', _ell(1.0, (sz * 0.16, ln * 0.5, 0.004)), M, parent=par, smooth=True, ink=0)
                    m3 = __import__('mathutils').Matrix((tx, -dd, n)).transposed()
                    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = m3.to_quaternion()
                    o.location = p + n * 0.003 + tx * ox + dd * (sz * 0.6 + ln * 0.5)
                    out.append((o, thr)); t2 = _o(f'{name}_bl{len(out)}', _ell(1.0, (sz * 0.2, sz * 0.22, 0.005)), M, parent=par, smooth=True, ink=0)
                    t2.location = p + n * 0.003 + tx * ox + dd * (sz * 0.6 + ln); t2.rotation_mode = 'QUATERNION'; t2.rotation_quaternion = m3.to_quaternion()
                    t2.hide_render = True; o.hide_render = True; out.append((t2, thr)); continue
                q = base @ _Q((0, 0, 1), ang)
                o = _o(f'{name}_bl{len(out)}', _ell(1.0, (rr[0], rr[1], 0.0035)), M, parent=par, smooth=True, ink=0)
                o.location = p + n * 0.003 + (base @ _V((off[0], off[1], 0)))
                o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
                o.hide_render = True; out.append((o, thr))
def set_blood(D, level):
    for o, thr in D.get('bsplat', []): o.hide_render = level < thr
    if 'blood' in D: D['blood'].hide_render = level < 0.15
def blood_jason(D, name):
    add_blood(D, name, [
        ('chest', (0.272, 0.342, 0.182), (0, 0, 0), [(0.3, 0.2, 1, 0.055, 0.2), (-0.5, -0.3, 1, 0.05, 0.45), (0.1, -0.6, 1, 0.05, 0.7), (0.9, 0.3, 0.4, 0.05, 0.55),
                                                     (-0.8, 0.5, 0.3, 0.045, 0.85), (0.2, 0.4, -1, 0.07, 0.35), (-0.3, -0.2, -1, 0.06, 0.6)]),
        ('mask', (0.131, 0.165, 0.066), (0, -0.005, 0.12), [(0.55, 0.75, 1, 0.022, 0.3), (-0.6, -0.55, 1, 0.02, 0.6), (0.5, -0.7, 1, 0.016, 0.8)]),
        ('head', (0.137, 0.167, 0.147), (0, 0, 0), [(0.9, 0.4, -0.3, 0.04, 0.5), (-0.7, 0.6, -0.4, 0.035, 0.75)]),
    ], seed=11)
def blood_shy(D, name):
    add_blood(D, name, [
        ('chest', (0.167, 0.232, 0.102), (0, 0, 0), [(0.3, 0.3, 1, 0.05, 0.25), (-0.4, -0.2, 1, 0.045, 0.5), (0.2, -0.6, 1, 0.04, 0.75),
                                                     (0.1, 0.2, -1, 0.06, 0.15), (-0.3, -0.3, -1, 0.05, 0.4)]),   # back: machete wound first
        ('head', (0.107, 0.172, 0.122), (0, 0, 0), [(0.5, 0.3, 0.9, 0.035, 0.45), (-0.6, 0.6, 0.6, 0.03, 0.65), (0.8, -0.1, 0.4, 0.03, 0.8)]),
        ('jawp', (0.082, 0.087, 0.097), (0, -0.05, 0), [(0.4, -0.5, 1, 0.03, 0.4), (-0.3, -0.7, 1, 0.025, 0.7)]),
    ], seed=23)
def add_mask(D, name):
    """Jason's hockey mask strapped on 096's face (hidden until set_mask(D, True))."""
    g = grp(name + '_wmask', parent=D['head']); g.scale = (0.98, 1.0, 1.0)
    _o(name + '_wmaskb', _ell(1.0, (0.128, 0.162, 0.06)), mat_toon('#ece6d6', 0.6, 0.1, emit='#ece6d6', emit_s=0.3), loc=(0, 0.0, 0.1), parent=g, smooth=True, ink=0.008)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_mask.png'), sc=(0.131, 0.165, 0.063), R0=0.165, zmin=0.0)
    _o(name + '_wmaskd', bm, m, loc=(0, 0.0, 0.102), parent=g, ink=0, shadow=False)
    _o(name + '_wstrap', g_cyl(0.125, 0.125, 0.022, 24), mat_toon('#2a2622', 0.8, 0.0), loc=(0, 0.04, 0.0), rot=(0.15, 0, 0), parent=g, smooth=True, ink=0.004)
    D['wmask'] = g; set_mask(D, False)
def set_mask(D, on):
    if 'wmask' not in D: return
    D['wmask'].hide_render = not on
    for o in D['wmask'].children: o.hide_render = not on
    for k in ('_skd',):
        for o in D['head'].children:
            if o.name.endswith(k): o.hide_render = on   # face decal hidden under the mask


# 3D Ricks-style characters (replaces the flat 2D cards). Appended after parts/a_lib.py.
# Look (matched to the user's 2026-12 reference clip): pear-shaped soft-shaded body with the outfit painted on the front,
# round white head with a thick ink outline and the rick.js face as a decal, 3D bowl hair / hats, thin black noodle limbs
# with small dark hands and shoes. Characters can be seen from any angle, walk with bent knees, lean, kneel, bend over
# laughing, stand hands-on-hips, point, scratch their head.
# Coordinates: three.js Y-up under ROOT (x right, y up, +z = the character's front at yaw 0). Units: metres.
# Textures: tools/faces3d.cjs renders face_<char>_<expr>.png and body_<char>_<front|back>.png from the project's toon.js.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Euler

C3 = dict(LEG=0.7, BH=0.68, BWB=0.25, BWT=0.17, BD=0.2, RH=0.255, LIMB=0.025, ARM=0.024, HAND=0.034, LINE='#2b1f1c')
# 2026-12 railroad-reference pass: flat unshaded white heads (a drawn face, not a plastic ball), thinner ink, small hands,
# small shoes, hats on most characters, face-tint + steam gags, and pose-to-pose acting (snap, then hold) instead of wobble.
INKW = dict(head=0.0088, body=0.0076)   # measured on the reference: head ink ~3.3% of head width (thick), limbs solid with no outline
HEAD_WHITE = '#f6f4f0'
C3_TEX = os.path.abspath(arg('--chars', 'chars' if DEMO else os.path.join(DATA, 'chars')))

def _soften(m, edge=0.25, rough=0.9, spec=0.04, sheen=0.12):
    """Soft rounded look (user's reference): matte surface, colour darkens gently toward the silhouette, faint sheen."""
    nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    if b is None or m.get('soft'): return m
    m['soft'] = 1; b.inputs['Roughness'].default_value = rough
    for k_, v_ in (('Specular IOR Level', spec), ('Sheen Weight', sheen), ('Sheen Roughness', 0.6), ('Coat Weight', 0.0)):
        try: b.inputs[k_].default_value = v_
        except Exception: pass
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.45
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 1.0 - edge
    nt.links.new(lw.outputs['Facing'], mr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    bc = b.inputs['Base Color']
    if bc.is_linked: src = bc.links[0].from_socket; nt.links.remove(bc.links[0]); nt.links.new(src, mx.inputs['A'])
    else: mx.inputs['A'].default_value = tuple(bc.default_value)
    cb = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(mr.outputs[0], cb.inputs[i]) for i in range(3)]
    nt.links.new(cb.outputs[0], mx.inputs['B']); nt.links.new(mx.outputs['Result'], bc)
    return m
SOFT = {}
def mat_soft(col, edge=0.22):
    k = (col, edge)
    if k not in SOFT:
        m = SOFT[k] = _soften(mat_toon(col, 0.9, 0.04).copy(), edge, rough=0.8, spec=0.06, sheen=0.0)
        try: m.shadow_method = 'NONE'
        except Exception: pass
    return SOFT[k]

def _img(path):
    return bpy.data.images.load(path, check_existing=True) if os.path.exists(path) else None

def _proj_uv(nt, sx, ox, sy, oy):
    """UV from object coords: u = x*sx + ox, v = y*sy + oy."""
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = sx; mu.inputs[2].default_value = ox; nt.links.new(sp.outputs['X'], mu.inputs[0])
    mv = nt.nodes.new('ShaderNodeMath'); mv.operation = 'MULTIPLY_ADD'; mv.inputs[1].default_value = sy; mv.inputs[2].default_value = oy; nt.links.new(sp.outputs['Y'], mv.inputs[0])
    cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(mu.outputs[0], cb.inputs[0]); nt.links.new(mv.outputs[0], cb.inputs[1])
    return cb.outputs[0], tc

def _front_mask(nt, tc, lo=-0.05, hi=0.25):
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Normal'], sp.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = lo; mr.inputs['From Max'].default_value = hi
    nt.links.new(sp.outputs['Z'], mr.inputs['Value']); return mr.outputs['Result']

def mat_body(name, top, pants):
    """Outfit texture on the front, plain top/pants on the back, soft shading."""
    m = bpy.data.materials.new('body_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.7
    try: b.inputs['Specular IOR Level'].default_value = 0.15
    except Exception: pass
    fr, bk = _img(os.path.join(C3_TEX, f'body_{name}_front.png')), _img(os.path.join(C3_TEX, f'body_{name}_back.png'))
    if not fr: b.inputs['Base Color'].default_value = hexc(top); return _soften(m, 0.28)
    # texture: 220 x 330 rick units; the body box (132 x 225) sits centred; body mesh y 0..BH, half-width BWB at the bottom
    k = (132 / 220) / (2 * C3['BWB'])
    uv, tc = _proj_uv(nt, k, 0.5, (225 / 330) / C3['BH'], 0.5 - 112.5 / 330)
    tf = nt.nodes.new('ShaderNodeTexImage'); tf.image = fr; tf.extension = 'EXTEND'; nt.links.new(uv, tf.inputs[0])
    tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bk or fr; tb.extension = 'EXTEND'; nt.links.new(uv, tb.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(_front_mask(nt, tc, -0.25, 0.05), mx.inputs['Factor'])
    nt.links.new(tb.outputs['Color'], mx.inputs['A']); nt.links.new(tf.outputs['Color'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    return _soften(m, 0.28)

def _flat(m, emit=0.78):
    """Make a material read as flat ink-and-paint: mostly emission of its own base colour + a little diffuse for form."""
    nt = m.node_tree; b = nt.nodes.get('Principled BSDF'); out = nt.nodes.get('Material Output')
    bc = b.inputs['Base Color']; src = bc.links[0].from_socket if bc.is_linked else None
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
    if src: nt.links.new(src, em.inputs['Color'])
    else: em.inputs['Color'].default_value = tuple(bc.default_value)
    ms = nt.nodes.new('ShaderNodeMixShader'); ms.inputs['Fac'].default_value = emit
    nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs['Surface'])
    return m

def mat_head(name, expr, tint=None):
    """FLAT white head (no 3D shading, like the reference's drawn faces); the rick.js face projected onto the front
    (canvas spans head units -150..150, head radius = 100). tint=(hex, amount) recolours the skin for gags (purple rage)."""
    key = f'head_{name}_{expr}' + (f'_{tint[0]}_{round(tint[1], 2)}' if tint else '')
    if key in bpy.data.materials: return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.9
    try: b.inputs['Specular IOR Level'].default_value = 0.0
    except Exception: pass
    skin = hexc(HEAD_WHITE)
    if tint: tc_ = hexc(tint[0]); skin = tuple(skin[i] + (tc_[i] - skin[i]) * tint[1] for i in range(3)) + (1,)
    f = _img(os.path.join(C3_TEX, f'face_{name}_{expr}.png')) or _img(os.path.join(C3_TEX, f"face_{name}_{expr.split('_')[0]}.png")) or _img(os.path.join(C3_TEX, f'face_{name}_neutral.png'))
    if not f: b.inputs['Base Color'].default_value = skin; return _flat(m)
    R = C3['RH']; uv, tc = _proj_uv(nt, 1 / (2.55 * R), 0.5, 1 / (2.55 * R), 0.47)
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = f; t.extension = 'CLIP'; nt.links.new(uv, t.inputs[0])
    am = nt.nodes.new('ShaderNodeMath'); am.operation = 'MULTIPLY'; nt.links.new(t.outputs['Alpha'], am.inputs[0]); nt.links.new(_front_mask(nt, tc, 0.0, 0.3), am.inputs[1])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(am.outputs[0], mx.inputs['Factor'])
    mx.inputs['A'].default_value = skin; nt.links.new(t.outputs['Color'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    return _flat(m)

def mat_stripe(c1, c2, n=9.0):
    """Vertical pin-stripes (engineer cap) in object space."""
    k = ('stripe', c1, c2, n)
    if k in SOFT: return SOFT[k]
    m = bpy.data.materials.new(f'stripe_{c1}_{c2}'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.85
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    at = nt.nodes.new('ShaderNodeMath'); at.operation = 'ARCTAN2'; nt.links.new(sp.outputs['X'], at.inputs[0]); nt.links.new(sp.outputs['Z'], at.inputs[1])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = n; nt.links.new(at.outputs[0], mu.inputs[0])
    sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'; nt.links.new(mu.outputs[0], sn.inputs[0])
    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.25; nt.links.new(sn.outputs[0], gt.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(gt.outputs[0], mx.inputs['Factor'])
    mx.inputs['A'].default_value = hexc(c1); mx.inputs['B'].default_value = hexc(c2); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    SOFT[k] = _soften(m, 0.22); return SOFT[k]

def _body_half(yl):
    """Body half-extents (x, z) at body-local height yl (matches _body_bm)."""
    P = C3; ny = max(-1.0, min(1.0, 2 * yl / P['BH'] - 1)); t = (ny + 1) / 2; c = math.sqrt(max(0.0, 1 - ny * ny))
    return (P['BWB'] + (P['BWT'] - P['BWB']) * t ** 1.3) * c, P['BD'] * (0.85 + 0.15 * (1 - t)) * c
def _push_out(pt, Mb, Mi, margin, side):
    """Move a root-space point to just outside the body (arms never pass through the torso)."""
    q = Mi @ Vector(pt)
    if q.y < -margin or q.y > C3['BH'] + margin: return Vector(pt)
    ax, az = _body_half(min(max(q.y, 0.0), C3['BH'])); ax += margin; az += margin
    e = (q.x / ax) ** 2 + (q.z / az) ** 2
    if e >= 1.0: return Vector(pt)
    if e < 1e-6: q.x = side * ax
    else: k = 1 / math.sqrt(e); q.x *= k; q.z *= k
    return Mb @ q

def _body_bm():
    P = C3; bm = g_sphere(1.0, 32, 22)
    for v in bm.verts:
        x, y, z = v.co; t = (y + 1) / 2                         # 0 bottom .. 1 top
        w = P['BWB'] + (P['BWT'] - P['BWB']) * t ** 1.3
        sq = 1 - 0.12 * max(0, -y) ** 3                         # slightly flatter bottom
        v.co = Vector((x * w, (y * sq + 1) / 2 * P['BH'], z * P['BD'] * (0.85 + 0.15 * (1 - t))))
    return bm

def _head_bm(r=None, sy=0.94, sz=0.9):
    r = r or C3['RH']; bm = g_sphere(1.0, 32, 22)
    for v in bm.verts: v.co = Vector((v.co.x * r, v.co.y * r * sy, v.co.z * r * sz))
    return bm

def _cap_bm(r, cut, nt=72, nph=18):
    """Clean-edged shell over the top of the head; cut(theta) = lowest y (units of r) by angle around the head (0 = front)."""
    bm = bmesh.new(); top = bm.verts.new((0, r * 0.95, 0)); cols = []
    for i in range(nt):
        th = i / nt * 2 * math.pi; pm = math.asin(max(-0.95, min(0.95, cut(math.degrees(th if th <= math.pi else th - 2 * math.pi)))))
        col = []
        for j in range(nph):
            ph = pm + (math.pi / 2 - pm) * (j / nph) ** 0.9
            col.append(bm.verts.new((math.cos(ph) * math.sin(th) * r, math.sin(ph) * r * 0.95, math.cos(ph) * math.cos(th) * r * 0.92)))
        cols.append(col)
    for i in range(nt):
        a, b = cols[i], cols[(i + 1) % nt]
        for j in range(nph - 1): bm.faces.new([a[j], a[j + 1], b[j + 1], b[j]])
        bm.faces.new([a[-1], top, b[-1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def _lerp(a, b, t): t = max(0.0, min(1.0, t)); t = t * t * (3 - 2 * t); return a + (b - a) * t
def _cut3(front, side, back, w=48):   # front fringe (above the brows) -> sides -> back of the head
    return lambda th: _lerp(front, side, (abs(th) - w) / 34) if abs(th) < 110 else _lerp(side, back, (abs(th) - 110) / 50)
HAIRCUTS = {
    'bob': _cut3(0.66, -0.32, -0.75),
    'short': _cut3(0.66, 0.0, -0.7),
    'bowl': _cut3(0.64, -0.05, -0.7),
    'under': _cut3(0.72, 0.3, 0.0, 30),     # what shows under a hat
}

def _orient(o, n):
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(n).to_track_quat('Y', 'Z')
def build_hair(parent, style, col):
    if style in (None, 'bald'): return []
    R = C3['RH']; extra = []
    if style == 'spiky':      # short cut + a crown of spikes
        for i in range(11):
            a = math.radians(-150 + i * 30); el = math.radians(38 + 30 * (i % 2))
            n = Vector((math.cos(el) * math.sin(a), math.sin(el), math.cos(el) * math.cos(a) * 0.9)).normalized()
            o = obj('spike', g_cone(0.055, 0.17, 10), mat_soft(col), loc=tuple(n * R * 1.02), parent=parent, ink=0.005, smooth=True); _orient(o, n); extra.append(o)
        style = 'short'
    if style == 'curly':      # bumpy curls around the hairline and over the top
        for i in range(16):
            a = math.radians(-160 + i * 21.3); el = math.radians(22 + 26 * (i % 3) / 2)
            n = Vector((math.cos(el) * math.sin(a), math.sin(el), math.cos(el) * math.cos(a) * 0.9)).normalized()
            if abs(math.degrees(a)) < 40 and el < math.radians(40): continue   # keep the forehead clear
            extra.append(obj('curl', g_sphere(0.075, 12, 8), mat_soft(col), loc=tuple(n * R * 1.04), parent=parent, ink=0.005, smooth=True))
        style = 'short'
    if style == 'messy':      # bedhead: a short cut with tufts sticking out in all directions
        for i, (az, el, ln, tw) in enumerate(((-150, 62, 0.13, 0.5), (-95, 48, 0.11, -0.4), (-40, 70, 0.15, 0.3), (15, 80, 0.14, -0.6), (60, 58, 0.12, 0.4),
                                             (120, 50, 0.13, -0.3), (175, 60, 0.12, 0.2), (-10, 52, 0.1, 0.8))):
            a = math.radians(az); e = math.radians(el)
            n = Vector((math.cos(e) * math.sin(a) + tw * 0.3, math.sin(e), math.cos(e) * math.cos(a) * 0.9)).normalized()
            o = obj('tuft', g_cone(0.05, ln, 10), mat_soft(col), loc=tuple(n * R * 1.0), parent=parent, ink=0.005, smooth=True); _orient(o, n); extra.append(o)
        style = 'short'
    if style == 'bun':        # neat short hair pulled back + a round bun on the crown with a hair tie
        extra.append(obj('bun', g_sphere(0.1, 16, 12), mat_soft(col), loc=(0, R * 1.02, -R * 0.38), parent=parent, ink=0.005, smooth=True))
        extra.append(obj('btie', g_torus(0.07, 0.014, 20, 6), mat_soft('#e8506a'), loc=(0, R * 0.93, -R * 0.33), rot=(-0.6, 0, 0), parent=parent, ink=0, smooth=True))
        style = 'short'
    if style == 'horseshoe':  # bald on top: fluffy tufts around the sides and back only
        for i in range(13):
            a = math.radians(70 + i * 220 / 12); n = Vector((math.sin(a), 0.05 + 0.12 * (i % 2), math.cos(a) * 0.9)).normalized()
            extra.append(obj('fluff', g_sphere(0.068, 12, 8), mat_soft(col), loc=tuple(n * R * 1.02), parent=parent, ink=0.005, smooth=True))
        return extra
    cut = HAIRCUTS.get(style, HAIRCUTS['short'])
    o = obj('hair', _cap_bm(C3['RH'] * 1.09, cut), mat_soft(col), parent=parent, ink=0.006, smooth=True)
    sd = o.modifiers.new('thick', 'SOLIDIFY'); sd.thickness = 0.03; sd.offset = -1
    o.modifiers.move(len(o.modifiers) - 1, 0)
    return [o] + extra

def build_hat(parent, hat, col):
    if not hat: return []
    R = C3['RH']; out = []; dflt = col is None; col = col or '#2f4f9a'
    if hat == 'cap':   # police / flat cap: dome + front visor
        d = obj('capdome', _cap_bm(R * 1.12, lambda th: _lerp(0.64, 0.3, (abs(th) - 45) / 60)), mat_soft(col), parent=parent, ink=0.006, smooth=True)
        sd = d.modifiers.new('thick', 'SOLIDIFY'); sd.thickness = 0.02; sd.offset = -1; d.modifiers.move(len(d.modifiers) - 1, 0); out.append(d)
        bm = g_cyl(R * 0.82, R * 0.82, 0.018, 28); bmesh.ops.scale(bm, vec=(1, 1, 0.62), verts=bm.verts)
        kill = [v for v in bm.verts if v.co.z < 0.0]; bmesh.ops.delete(bm, geom=kill, context='VERTS')
        out.append(obj('visor', bm, mat_soft('#1d2a4a'), loc=(0, R * 0.7, R * 0.66), rot=(0.22, 0, 0), parent=parent, ink=0.005, smooth=True))
    elif hat == 'sunhat':   # wide straw brim + crown + red band
        out.append(obj('brim', g_cyl(R * 1.6, R * 1.6, 0.016, 40), mat_soft('#e9c86f'), loc=(0, R * 0.55, 0), rot=(-0.1, 0, 0.05), parent=parent, ink=0.005, smooth=True))
        c = obj('crown', _cap_bm(R * 1.1, lambda th: 0.5), mat_soft('#e9c86f'), loc=(0, R * 0.08, 0), parent=parent, ink=0.006, smooth=True); out.append(c)
        out.append(obj('hband', g_cyl(R * 1.115, R * 1.1, 0.04, 32, caps=False), mat_soft(col if col != '#2f4f9a' else '#d9433a'), loc=(0, R * 0.64, 0), parent=parent, ink=0, smooth=True))
        out.append(obj('flower', g_sphere(0.04, 10, 8), mat_soft('#f6f3ee'), loc=(-R * 0.7, R * 0.7, R * 0.55), parent=parent, ink=0.004, smooth=True))
    elif hat == 'beret':    # flat floppy disc tilted on the crown + tiny stalk
        bm = g_sphere(1.0, 28, 12)
        for v in bm.verts: v.co = Vector((v.co.x * R * 1.12, v.co.y * R * 0.32, v.co.z * R * 1.05))
        out.append(obj('beret', bm, mat_soft(col), loc=(R * 0.12, R * 0.8, -R * 0.05), rot=(0, 0, -0.28), parent=parent, ink=0.006, smooth=True))
        out.append(obj('stalk', g_cyl(0.008, 0.012, 0.05, 8), mat_soft(col), loc=(R * 0.05, R * 1.13, 0), rot=(0, 0, -0.28), parent=parent, ink=0.003))
    elif hat == 'beanie':   # knitted beanie: ribbed dome, folded cuff, pompom
        d = obj('beanie', _cap_bm(R * 1.13, lambda th: _lerp(0.5, 0.3, (abs(th) - 40) / 70)), mat_soft(col), parent=parent, ink=0.006, smooth=True)
        sd = d.modifiers.new('thick', 'SOLIDIFY'); sd.thickness = 0.025; sd.offset = -1; d.modifiers.move(len(d.modifiers) - 1, 0); out.append(d)
        out.append(obj('cuff', g_cyl(R * 1.16, R * 1.12, 0.07, 36, caps=False), mat_soft('#f2c230'), loc=(0, R * 0.47, -R * 0.02), rot=(-0.12, 0, 0), parent=parent, ink=0.004, smooth=True))
        out.append(obj('pom', g_sphere(0.07, 14, 10), mat_soft('#f6f1e6'), loc=(0, R * 1.2, 0), parent=parent, ink=0.005, smooth=True))
    elif hat == 'bowler':   # round black bowler: tall egg dome + band + a wide, upturned brim (reads clearly as a bowler)
        c_ = '#2a2428' if dflt else col; Y = R * 0.74
        bm = g_sphere(1.0, 32, 16)
        for v in bm.verts: v.co = Vector((v.co.x * R * 0.8, max(v.co.y, -0.02) * R * 0.78, v.co.z * R * 0.78))
        out.append(obj('bowl', bm, mat_soft(c_), loc=(0, Y, -R * 0.03), rot=(-0.1, 0, 0), parent=parent, ink=0.006, smooth=True))
        out.append(obj('bband', g_cyl(R * 0.805, R * 0.805, R * 0.14, 32, caps=False), mat_soft('#121016'), loc=(0, Y + R * 0.06, -R * 0.03), rot=(-0.1, 0, 0), parent=parent, ink=0, smooth=True))
        bm = g_cyl(R * 1.22, R * 1.22, R * 0.04, 40)
        for v in bm.verts:   # curl the brim up at the sides
            d = math.hypot(v.co.x, v.co.z) / (R * 1.22); v.co.y += R * 0.16 * max(0.0, d - 0.62) ** 2 * 4 * (abs(v.co.x) / (R * 1.22)) ** 2
        out.append(obj('bbrim', bm, mat_soft(c_), loc=(0, Y + R * 0.01, -R * 0.03), rot=(-0.1, 0, 0), parent=parent, ink=0.005, smooth=True))
    elif hat == 'tophat':   # tall black top hat with a red band
        c_ = '#24222a' if dflt else col
        out.append(obj('tcrown', g_cyl(R * 0.74, R * 0.8, R * 1.35, 32), mat_soft(c_), loc=(0, R * 1.25, -R * 0.02), rot=(-0.06, 0, 0), parent=parent, ink=0.006, smooth=True))
        out.append(obj('tband', g_cyl(R * 0.815, R * 0.815, R * 0.24, 32, caps=False), mat_soft('#7c2630'), loc=(0, R * 0.72, -R * 0.02), rot=(-0.06, 0, 0), parent=parent, ink=0, smooth=True))
        out.append(obj('tbrim', g_cyl(R * 1.28, R * 1.28, R * 0.05, 36), mat_soft(c_), loc=(0, R * 0.6, -R * 0.02), rot=(-0.06, 0, 0), parent=parent, ink=0.005, smooth=True))
    elif hat == 'engineer': # puffy pin-striped railroad cap with a short visor
        d = obj('edome', _cap_bm(R * 1.2, lambda th: _lerp(0.6, 0.36, (abs(th) - 45) / 60)), mat_stripe('#33508a', '#eef0f4'), loc=(0, R * 0.04, 0), parent=parent, ink=0.006, smooth=True)
        sd = d.modifiers.new('thick', 'SOLIDIFY'); sd.thickness = 0.02; sd.offset = -1; d.modifiers.move(len(d.modifiers) - 1, 0); out.append(d)
        out.append(obj('ebtn', g_sphere(0.022, 10, 8), mat_soft('#33508a'), loc=(0, R * 1.18, 0), parent=parent, ink=0.003, smooth=True))
        bm = g_cyl(R * 0.8, R * 0.8, 0.016, 28); bmesh.ops.scale(bm, vec=(1, 1, 0.55), verts=bm.verts)
        kill = [v for v in bm.verts if v.co.z < 0.0]; bmesh.ops.delete(bm, geom=kill, context='VERTS')
        out.append(obj('evisor', bm, mat_stripe('#33508a', '#eef0f4'), loc=(0, R * 0.68, R * 0.7), rot=(0.25, 0, 0), parent=parent, ink=0.005, smooth=True))
    elif hat == 'flatcap':  # tweed flat cap: low puffy crown pulled forward, button, short visor (plain colour, no stripes)
        c_ = '#6b5136' if dflt else col
        d = obj('fdome', _cap_bm(R * 1.18, lambda th: _lerp(0.5, 0.3, (abs(th) - 45) / 60)), mat_soft(c_), loc=(0, R * 0.02, R * 0.06), rot=(0.12, 0, 0), parent=parent, ink=0.006, smooth=True)
        sd = d.modifiers.new('thick', 'SOLIDIFY'); sd.thickness = 0.02; sd.offset = -1; d.modifiers.move(len(d.modifiers) - 1, 0); out.append(d)
        out.append(obj('fbtn', g_sphere(0.02, 10, 8), mat_soft(c_), loc=(0, R * 1.08, R * 0.2), parent=parent, ink=0.003, smooth=True))
        bm = g_cyl(R * 0.78, R * 0.78, 0.016, 28); bmesh.ops.scale(bm, vec=(1, 1, 0.5), verts=bm.verts)
        kill = [v for v in bm.verts if v.co.z < 0.0]; bmesh.ops.delete(bm, geom=kill, context='VERTS')
        out.append(obj('fvisor', bm, mat_soft(c_), loc=(0, R * 0.64, R * 0.72), rot=(0.3, 0, 0), parent=parent, ink=0.005, smooth=True))
    elif hat == 'conductor': # flat-topped cylinder cap, black visor, gold badge
        c_ = '#1f2b4a' if dflt else col
        out.append(obj('ccap', g_cyl(R * 1.02, R * 1.0, R * 0.5, 32), mat_soft(c_), loc=(0, R * 0.9, -R * 0.02), rot=(-0.1, 0, 0), parent=parent, ink=0.006, smooth=True))
        bm = g_cyl(R * 0.85, R * 0.85, 0.016, 28); bmesh.ops.scale(bm, vec=(1, 1, 0.55), verts=bm.verts)
        kill = [v for v in bm.verts if v.co.z < 0.0]; bmesh.ops.delete(bm, geom=kill, context='VERTS')
        out.append(obj('cvisor', bm, mat_soft('#121418'), loc=(0, R * 0.68, R * 0.74), rot=(0.3, 0, 0), parent=parent, ink=0.005, smooth=True))
        out.append(obj('cbadge', g_sphere(0.03, 10, 8), mat_soft('#e5c158'), loc=(0, R * 0.95, R * 1.0), parent=parent, ink=0.003, smooth=True))
    elif hat == 'veil':     # bridal veil hanging behind the head + small tiara
        bm = g_cyl(R * 0.95, R * 1.55, R * 3.2, 28, caps=False); kill = [v for v in bm.verts if v.co.z > R * 0.25]
        bmesh.ops.delete(bm, geom=kill, context='VERTS')
        out.append(obj('veil', bm, mat_soft('#fbfaf7'), loc=(0, -R * 0.75, -R * 0.12), parent=parent, ink=0.004, smooth=True))
        out.append(obj('tiara', g_torus(R * 0.62, 0.012, 24, 6), mat_soft('#e5c158'), loc=(0, R * 0.86, -R * 0.05), rot=(P2 * 0.9, 0, 0), parent=parent, ink=0, smooth=True))
    return out

def _ik(H, F, L, bend):
    """Two-bone joint between H and F (each bone L/2) bending toward `bend`."""
    d = F - H; n = d.length; half = L / 2
    if n >= L * 0.999: return H + d * 0.5
    h = math.sqrt(max(0.0, half * half - (n / 2) ** 2)); u = d.normalized()
    b = bend - u * bend.dot(u)
    if b.length < 1e-6: b = Vector((0, 0, 1)) - u * u.z
    return H + d * 0.5 + b.normalized() * h

def _noodle(H, K, F, n=18, r=0.42):
    """Two nearly straight segments with a small rounded joint at K (stilt limbs like the reference)."""
    A = H + (K - H) * (1 - r); Bp = K + (F - K) * r; out = [tuple(H)]
    for i in range(1, 4): out.append(tuple(H + (A - H) * (i / 4)))
    for i in range(n - 6): t = i / (n - 7); out.append(tuple((1 - t) ** 2 * A + 2 * (1 - t) * t * K + t * t * Bp))
    for i in range(1, 4): out.append(tuple(Bp + (F - Bp) * (i / 3)))
    return out

def _hose_arm(S, T, bend, Mb, Mi, margin, s, n=16):
    """Rubber-hose arm (railroad reference): ONE smooth arc from the shoulder to the hand, the elbow always swinging OUT
    to the side, never a straight bone + kink, never tracing the body outline. Arm length adapts to the reach so a hand
    near the shoulder gives a soft curve instead of a folded zig-zag."""
    d = (T - S).length; L = min(0.58, max(d * 1.03, d * 1.3))
    b = Mb.to_3x3() @ (Vector(bend).normalized() * 0.35 + Vector((s * 0.9, -0.7, 0.08)))   # elbows hang OUT and DOWN (gravity)
    E = _ik(S, T, L, b)
    q = Mi @ E   # elbow: clear of the body by a full arm thickness
    ax, az = _body_half(min(max(q.y, 0.0), C3['BH'])); ax += margin * 2.6; az += margin * 2.6
    if q.y > -margin and q.y < C3['BH'] + margin:
        e = (q.x / ax) ** 2 + (q.z / az) ** 2
        if e < 1.0:
            k = 1 / math.sqrt(max(e, 1e-6)); q.x = q.x * k if abs(q.x) > 1e-4 else s * ax; q.z *= k; E = Mb @ q
    C = E * 2 - (S + T) * 0.5      # quadratic Bezier through E at u = 0.5
    out = []
    for j in range(n + 1):
        u = j / n; P_ = (1 - u) ** 2 * S + 2 * (1 - u) * u * C + u * u * T
        out.append(_push_out(P_, Mb, Mi, margin, s) if 0 < j < n else P_)
    # smooth once so any push-out doesn't leave a dent
    return [out[0]] + [(out[j - 1] + out[j] * 2 + out[j + 1]) / 4 for j in range(1, n)] + [out[-1]]

LIMB_MAT = None
def limb_mat():
    global LIMB_MAT
    # flat ink (reference: limbs are solid near-black strokes, no shine, no sky-blue tint)
    if LIMB_MAT is None: LIMB_MAT = _flat(mat_toon('#120d0c', 0.9, 0.0).copy(), 0.88); LIMB_MAT.name = 'limb_ink'
    return LIMB_MAT

# props: real-world size (largest side, metres) and grip point inside the item's outline (0..1 from left / top)
PROP_SPEC = {'diary': (0.25, 0.5, 0.82), 'phonebook': (0.3, 0.5, 0.84), 'suitcase': (0.44, 0.5, 0.07), 'bouquet': (0.42, 0.5, 0.88),
             'lasagna': (0.36, 0.5, 0.92), 'phone': (0.16, 0.5, 0.72), 'piggy': (0.3, 0.5, 0.92),
             'garlic': (0.4, 0.5, 0.12), 'broom': (0.8, 0.5, 0.3), 'laptop': (0.36, 0.5, 0.85), 'tennisball': (0.1, 0.5, 0.5), 'alarmclock': (0.2, 0.5, 0.75)}
PROP_GEOM = {}; PROP_MAT = {}
def _prop_mat(nm, tint):
    k = (nm, tint)
    if k in PROP_MAT: return PROP_MAT[k]
    im = _img(os.path.join(C3_TEX, f'prop_{nm}.png'))
    if not im: return None
    x0, y0, x1, y1 = PROP_GEOM[nm][4]; Wp, Hp = im.size
    m = bpy.data.materials.new(f'prop_{nm}_{tint}'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    uv = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Location'].default_value = (x0 / Wp, 1 - y1 / Hp, 0); mp.inputs['Scale'].default_value = ((x1 - x0) / Wp, (y1 - y0) / Hp, 1)
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.extension = 'CLIP'
    nt.links.new(uv.outputs['UV'], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    nt.links.new(t.outputs['Color'], mx.inputs['A']); mx.inputs['B'].default_value = (tint, tint, tint, 1)
    nt.links.new(mx.outputs['Result'], b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = 0.85
    try: b.inputs['Specular IOR Level'].default_value = 0.05
    except Exception: pass
    m.blend_method = 'HASHED'
    try: m.shadow_method = 'HASHED'
    except Exception: pass
    PROP_MAT[k] = m; return m
def _prop_geom(nm):
    if nm in PROP_GEOM: return PROP_GEOM[nm]
    path = os.path.join(C3_TEX, f'prop_{nm}.png'); im = _img(path)
    if not im: return None
    import numpy as np
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); al = a[3::4].reshape(h, w)[::-1]   # top row first
    ys, xs = np.nonzero(al > 0.1); x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1
    size, gx, gy = PROP_SPEC.get(nm, (0.3, 0.5, 0.85)); sc = size / max(x1 - x0, y1 - y0)
    PROP_GEOM[nm] = ((x1 - x0) * sc, (y1 - y0) * sc, gx, gy, (x0, y0, x1, y1)); return PROP_GEOM[nm]
def _build_prop(nm, label, parent):
    g = _prop_geom(nm)
    if not g: return []
    W, H = g[0], g[1]; out = []
    for j, tint in enumerate((1.0, 0.55, 0.45, 0.4)):      # front + darker layers behind = thickness along the outline
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
        vs = [bm.verts.new((x * W, y * H, 0)) for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))]
        fc = bm.faces.new(vs)
        for lp, (u, v) in zip(fc.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = (u, v)
        mt = _prop_mat(nm, tint)
        o = obj(f'prop_{label}_{j}', bm, mt, parent=parent, ink=0); out.append(o)
    return out

class Char3D:
    """One character. cfg: name, top, pants, hair, hairStyle, hat, hatCol, shoes. Pose with .pose(...) each frame."""
    def __init__(self, cfg, label='c'):
        P = C3; self.cfg = cfg; self.name = cfg['name']
        self.root = grp('chr_' + label)
        self.body = obj('body_' + label, _body_bm(), mat_body(self.name, cfg.get('top', '#888888'), cfg.get('pants', '#333344')), parent=self.root, ink=INKW['body'], smooth=True)
        self.head = obj('head_' + label, _head_bm(), mat_head(self.name, 'neutral'), parent=self.body, ink=INKW['head'], smooth=True)
        hat, st, hc = cfg.get('hat'), cfg.get('hairStyle'), cfg.get('hair', '#3b2418')
        if not hat: self.extra = build_hair(self.head, st or 'short', hc)
        else:
            self.extra = build_hat(self.head, hat, cfg.get('hatCol'))
            if hat == 'veil': self.extra += build_hair(self.head, 'bob', hc)
            elif hat not in ('beret', 'tophat') or cfg.get('hair'): self.extra += build_hair(self.head, 'under', hc)
        self.weight = cfg.get('weight', 1.0)
        self.props = [[], []]; self.prop_name = [None, None]   # built on demand by set_props
        self.hands = [obj(f'hand{s}_' + label, g_sphere(P['HAND'], 12, 8), limb_mat(), parent=self.root, ink=0, smooth=True) for s in (0, 1)]
        shoe = g_sphere(1.0, 14, 8)
        for v in shoe.verts: v.co = Vector((v.co.x * 0.036, v.co.y * 0.03 + 0.024, v.co.z * 0.06 + 0.022))
        self.shoes = [obj(f'shoe{s}_' + label, shoe.copy(), mat_soft(cfg.get('shoes', P['LINE']), 0.1), parent=self.root, ink=0, smooth=True) for s in (0, 1)]
        shoe.free()
        self.limbs = None; self.label = label; self.expr = 'neutral'; self.tint = None; self.collide = None
        # steam puffs (rage gag): little white clouds that pop off the top of the head and rise
        self.puffs = [obj(f'puff{i}_' + label, g_sphere(0.05, 12, 8), _flat(mat_toon('#f4f4f2', 0.9, 0.0).copy(), 0.85), parent=self.root, ink=0.004, smooth=True) for i in range(6)]
        for o_ in self.puffs: o_.hide_render = True
        # '!' surprise mark (pops above the head)
        bm = g_sphere(1.0, 12, 10)
        for v in bm.verts: v.co = Vector((v.co.x * 0.035, v.co.y * 0.08 + 0.115, v.co.z * 0.02))
        dot = g_sphere(0.026, 10, 8); me = bpy.data.meshes.new('t'); dot.to_mesh(me); dot.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
        self.bang = obj('bang_' + label, bm, mat_toon('#f5c518', 0.5, 0.2, '#f5c518', 0.6), parent=self.root, ink=0.006, smooth=True); self.bang.hide_render = True

    def show(self, v):
        for o in [self.root] + list(self.root.children_recursive): o.hide_render = not v
        if v: self.bang.hide_render = True; [setattr(o_, 'hide_render', True) for o_ in self.puffs]
        if not v: self.prop_name = [None, None]; [bpy.data.objects.remove(o, do_unlink=True) for l in self.props for o in l]; self.props = [[], []]
    def set_props(self, names, cam_yaw_deg, yaw_deg):
        """names: [left, right] prop names or None. The prop is gripped: its grip point sits in the hand, the hand stays
        in front, and the item faces the camera. Layered copies behind the front give it thickness that follows its outline."""
        for i, nm in enumerate(names):
            if nm != self.prop_name[i]:
                for o in self.props[i]: bpy.data.objects.remove(o, do_unlink=True)
                self.props[i] = _build_prop(nm, f'{self.label}_{i}', self.root) if nm else []; self.prop_name[i] = nm
            if not nm or not self.props[i]: continue
            W, H, gx, gy = PROP_GEOM[nm][:4]; a = math.radians(cam_yaw_deg - yaw_deg)
            Ry = Matrix.Rotation(a, 3, 'Y'); T = Vector(self.hands[i].location)
            for j, o in enumerate(self.props[i]):
                o.hide_render = False
                o.location = tuple(T + Ry @ Vector(((0.5 - gx) * W, (gy - 0.5) * H, -0.02 - 0.0075 * j)))
                o.rotation_mode = 'XYZ'; o.rotation_euler = (0, a, 0)
    def place(self, x, y, z, yaw_deg):
        self.root.location = (x, y, z); self.root.rotation_euler = (0, math.radians(yaw_deg), 0)

    def pose(self, p):
        """p: dict with hip (height), pitch/roll (body, deg), head (pitch,yaw,roll deg), feet [L,R], hands [L,R] (char-local),
        hands_body (True: hand targets in body space), knees/elbows bend dirs, expr."""
        P = C3; hipy = p.get('hip', P['LEG']); pit, rol = math.radians(p.get('pitch', 0)), math.radians(p.get('roll', 0))
        self.body.location = (p.get('hipx', 0), hipy, p.get('hipz', 0)); self.body.rotation_mode = 'XYZ'; self.body.rotation_euler = (pit, math.radians(p.get('twist', 0)), rol)
        sq = p.get('sq', 0.0); w = self.weight; self.body.scale = ((1 - sq * 0.5) * w, 1 + sq, (1 - sq * 0.5) * w); self.head.scale = tuple(1 / v for v in self.body.scale)
        hp, hyw, hr = p.get('head', (0, 0, 0)); R = P['RH']
        self.head.location = (0, P['BH'] + R * 0.62, 0); self.head.rotation_mode = 'YXZ'; self.head.rotation_euler = (math.radians(hp), math.radians(hyw), math.radians(hr))
        ex = p.get('expr', 'neutral'); tn = p.get('tint')
        tn = (tn[0], round(tn[1] * 8) / 8) if tn and tn[1] > 0.04 else None      # quantised: few materials
        if ex != self.expr or tn != self.tint: self.head.data.materials[0] = mat_head(self.name, ex, tn); self.expr = ex; self.tint = tn
        Mb = Matrix.Translation(Vector(self.body.location)) @ Euler(self.body.rotation_euler, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((*self.body.scale, 1))
        if self.bang:
            k = p.get('bang') or 0.0; self.bang.hide_render = k <= 0.01; self.bang.scale = (k, k, k)
            self.bang.location = tuple(Mb @ Vector((C3['RH'] * 1.1, C3['BH'] + C3['RH'] * 2.1, 0.05)))
        fm = p.get('fume') or 0.0; tt = p.get('t', 0.0)
        for i, o_ in enumerate(self.puffs):      # puffs rise from both sides of the crown and fade by shrinking
            u = (tt * 1.6 + i / len(self.puffs)) % 1.0; sd = -1 if i % 2 else 1
            o_.hide_render = fm <= 0.02
            o_.location = tuple(Mb @ Vector((sd * (C3['RH'] * (0.75 + 0.6 * u)), C3['BH'] + C3['RH'] * (1.5 + 1.3 * u), -0.02)))
            k_ = fm * (0.6 + 0.9 * math.sin(math.pi * u)); o_.scale = (k_, k_ * 0.8, k_ * 0.7)
        segs = []
        # legs
        for i, s in enumerate((-1, 1)):
            H = Mb @ Vector((s * 0.07, 0.05, 0)); F = Vector(p['feet'][i]); F.y += 0.035
            if self.collide: F = self.collide(self, F, 0.04, True)
            K = _ik(H, F, P['LEG'] * 1.03, Vector(p.get('knees', [(0, 0, 1), (0, 0, 1)])[i]))
            segs.append(_noodle(H, K, F)); sh = self.shoes[i]; sh.location = tuple(F - Vector((0, 0.035, 0)))
            sh.rotation_euler = (0, math.radians(p.get('feet_yaw', (0, 0))[i]), 0)
        # arms
        Mi = Mb.inverted(); mA = P['ARM'] + 0.022
        for i, s in enumerate((-1, 1)):
            ys = P['BH'] - 0.12; S = Mb @ Vector((s * (_body_half(ys)[0] - 0.006), ys, -0.01)); T = Vector(p['hands'][i])
            if p.get('hands_body', (True, True))[i]: T = Mb @ T
            T = _push_out(T, Mb, Mi, P['HAND'] + 0.012, s)
            if self.collide: T = self.collide(self, T, P['HAND'] + 0.012, False)
            pts = _hose_arm(S, T, Vector(p.get('elbows', [(-1, -0.2, -0.4), (1, -0.2, -0.4)])[i]), Mb, Mi, mA, s)
            segs.append([tuple(q) for q in pts]); self.hands[i].location = tuple(T); self.hands[i].hide_render = bool(p.get('hide_hands', (False, False))[i]) or self.root.hide_render
        if self.limbs: bpy.data.objects.remove(self.limbs, do_unlink=True)
        bm = bmesh.new()
        for k, pts in enumerate(segs):
            t = g_tube(pts, P['LIMB'] if k < 2 else P['ARM'], 8); me = bpy.data.meshes.new('tmp'); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
        self.limbs = obj('limbs_' + self.label, bm, limb_mat(), parent=self.root, ink=0, smooth=True)

class Shadow3D:
    """The sleep-paralysis 'shadow': a soft dark blob with a hooded head, two glowing eyes, a jagged grin and a smoky tail.
    It's a dream character (not a person), so it is the one figure that isn't white-faced. place(x, y, z, yaw); pose(t, reach, lean)."""
    def __init__(self, label='shadow', col='#2b2442'):
        self.root = grp('shd_' + label); m = mat_soft(col, 0.35); self.m = m
        bm = g_sphere(1.0, 28, 18)
        for v in bm.verts:   # pear body that thins into a wavy smoke tail at the bottom
            y = v.co.y; w = 0.34 if y > 0 else 0.34 * (1 + y * 0.75)
            v.co = Vector((v.co.x * w, y * 0.55 + 0.75, v.co.z * w * 0.85))
        self.body = obj('shbody', bm, m, parent=self.root, ink=0.006, smooth=True)
        hb = g_sphere(1.0, 24, 16)
        for v in hb.verts: v.co = Vector((v.co.x * 0.3, v.co.y * 0.28 + max(0, v.co.y) * 0.08, v.co.z * 0.28))
        self.head = obj('shhead', hb, m, loc=(0, 1.45, 0), parent=self.root, ink=0.007, smooth=True)
        for s in (-1, 1):
            o = obj('shhorn', g_cone(0.06, 0.18, 10), m, loc=(s * 0.17, 0.24, -0.02), rot=(0, 0, -s * 0.5), parent=self.head, ink=0.005, smooth=True)
            e = g_sphere(1.0, 14, 10)
            for v in e.verts: v.co = Vector((v.co.x * 0.065, v.co.y * 0.045, v.co.z * 0.02))
            obj('sheye', e, mat_emit('#ffd84a', 6), loc=(s * 0.11, 0.04, 0.27), rot=(0, 0, s * 0.35), parent=self.head, ink=0.003, shadow=False)
        pts = [(-0.11, -0.08, 0.27), (-0.07, -0.12, 0.275), (-0.03, -0.09, 0.28), (0.01, -0.13, 0.28), (0.05, -0.09, 0.28), (0.09, -0.12, 0.275), (0.12, -0.08, 0.27)]
        obj('shgrin', g_tube(pts, 0.009, 6), mat_emit('#ffd84a', 4), parent=self.head, ink=0, shadow=False)
        self.wisps = [obj('shwisp', g_sphere(0.07 - 0.012 * i, 10, 8), m, parent=self.root, ink=0.004, smooth=True) for i in range(4)]
        self.arms = None
    def place(self, x, y, z, yaw_deg):
        self.root.location = (x, y, z); self.root.rotation_euler = (0, math.radians(yaw_deg), 0)
    def show(self, v):
        for o in [self.root] + list(self.root.children_recursive): o.hide_render = not v
    def pose(self, t, reach=0.0, lean=0.0):
        self.body.rotation_euler = (math.radians(lean), 0, 0.05 * math.sin(t * 1.3))
        self.head.location = (0.02 * math.sin(t * 0.9), 1.45 + 0.03 * math.sin(t * 1.7), 0.15 * lean / 30)
        for i, w in enumerate(self.wisps):   # smoke curling off the tail
            u = (t * 0.5 + i * 0.25) % 1.0; w.location = (0.12 * math.sin(t * 2 + i * 1.7), 0.35 - u * 0.3, -0.05 + 0.08 * math.cos(t * 1.5 + i))
            sc = 1.0 - u * 0.7; w.scale = (sc, sc, sc)
        if self.arms: bpy.data.objects.remove(self.arms, do_unlink=True)
        bm = bmesh.new()
        for s in (-1, 1):   # long claw-less noodle arms reaching forward/down
            S_ = Vector((s * 0.3, 1.1, 0)); T = Vector((s * (0.42 - 0.18 * reach), 0.75 + 0.35 * reach + 0.04 * math.sin(t * 2 + s), 0.1 + 0.45 * reach))
            E = (S_ + T) / 2 + Vector((s * 0.12, -0.08, 0)); t_ = g_tube([tuple(S_), tuple(E), tuple(T)], 0.024, 8)
            me = bpy.data.meshes.new('t'); t_.to_mesh(me); t_.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
            h = g_sphere(0.045, 10, 8); bmesh.ops.translate(h, vec=T, verts=h.verts); me = bpy.data.meshes.new('t'); h.to_mesh(me); h.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
        self.arms = obj('sharms', bm, self.m, parent=self.root, ink=0.005, smooth=True)

# ---------------- pose library (character-local; body-space hands are relative to the hip pivot) ----------------
def _bh(x, y, z): return (x, y, z)
def P_stand(expr='neutral', head=(0, 0, 0)):
    # relaxed contrapposto (reference): weight on the left leg, right knee soft and a touch forward, hips dropped a little
    return dict(hip=C3['LEG'] - 0.012, roll=-2, hipx=-0.015, feet=[(-0.09, 0, 0.0), (0.12, 0, 0.07)], knees=[(0, 0, 1), (0.25, 0, 1)],
                hands=[(-0.25, 0.08, 0.07), (0.25, 0.08, 0.07)], elbows=[(-1, 0.15, -0.2), (1, 0.15, -0.2)], expr=expr, head=head)
def P_crouch(expr='smirk', head=(-10, 0, 0)):
    # deep work crouch (sawing a rail, inspecting the ground): hips low, knees wide and forward, body pitched over
    return dict(hip=0.24, pitch=34, hipz=-0.12, feet=[(-0.14, 0, 0.16), (0.15, 0, 0.22)], knees=[(-0.9, 0.45, 0.45), (0.9, 0.45, 0.45)],
                hands=[(-0.17, 0.33, 0.24), (0.2, 0.3, 0.26)], hands_body=(False, False), elbows=[(-1, -0.4, 0.2), (1, -0.4, 0.2)], expr=expr, head=head)
def P_hips(expr='smirk', head=(0, 0, 0)):
    return dict(feet=[(-0.13, 0, 0.02), (0.13, 0, 0.02)], hands=[(-0.24, 0.27, 0.06), (0.24, 0.27, 0.06)],
                elbows=[(-1, 0.25, -0.5), (1, 0.25, -0.5)], expr=expr, head=head)
def P_walk(ph, expr='neutral', head=(0, 0, 0), stride=0.17):
    s = math.sin(2 * math.pi * ph); c = math.cos(2 * math.pi * ph)
    lift = lambda k: max(0.0, k) * 0.09
    bob = 0.02 * abs(c)
    return dict(hip=C3['LEG'] - 0.03 + bob, pitch=4, roll=2 * s,
                feet=[(-0.08, lift(-c), stride * s), (0.08, lift(c), -stride * s)],
                hands=[(-0.25, 0.12, -0.16 * s + 0.02), (0.25, 0.12, 0.16 * s + 0.02)], expr=expr, head=head)
def P_kneel(expr='angry', head=(-6, 0, 0)):
    return dict(hip=0.36, pitch=14, feet=[(-0.09, 0, -0.36), (0.11, 0, 0.3)], knees=[(0, -1, 1.2), (0, 1, 0.4)],
                hands=[(-0.2, C3['LEG'] * 0.18, 0.12), (0.2, 0.42, 0.18)], hands_body=(False, False), elbows=[(-1, 0, -0.3), (1, 0, -0.3)], expr=expr, head=head)
def P_laugh(expr='laugh', head=(-34, 0, 0)):
    return dict(hip=C3['LEG'] - 0.06, pitch=28, hipz=-0.05, feet=[(-0.14, 0, 0.04), (0.14, 0, 0.04)], knees=[(-0.3, 0, 1), (0.3, 0, 1)],
                hands=[(-0.17, C3['LEG'] - 0.28, 0.2), (0.17, C3['LEG'] - 0.28, 0.2)], hands_body=(False, False),
                elbows=[(-1, 0, 0.2), (1, 0, 0.2)], expr=expr, head=head)
def P_point(expr='grin', head=(0, 18, 0)):
    return dict(feet=[(-0.12, 0, 0.0), (0.12, 0, 0.06)], pitch=-3, hands=[(-0.24, 0.27, 0.06), (0.56, 0.56, 0.24)],
                elbows=[(-1, 0.25, -0.5), (1, 0, -0.3)], expr=expr, head=head)
def P_scratch(expr='nervous', head=(4, 0, -8)):
    R = C3['RH']
    return dict(feet=[(-0.1, 0, 0.02), (0.1, 0, 0.02)], roll=-3, hands=[(-0.27, 0.12, 0.03), (0.24, C3['BH'] + R * 1.75, 0.1)],
                elbows=[(-1, -0.2, -0.4), (1, 0.4, 0.1)], expr=expr, head=head)
def P_backstep(expr='shock', head=(-8, 0, 0)):
    return dict(pitch=-12, hipz=-0.04, feet=[(-0.11, 0, -0.18), (0.11, 0, 0.1)], hands=[(-0.12, 0.34, 0.2), (0.14, 0.36, 0.2)],
                elbows=[(-1, -0.5, 0), (1, -0.5, 0)], expr=expr, head=head)
POSES = dict(crouch=P_crouch, stand=P_stand, hips=P_hips, walk=P_walk, kneel=P_kneel, laugh=P_laugh, point=P_point, scratch=P_scratch, backstep=P_backstep)

def blend_pose(a, b, t):
    """Smoothly mix two pose dicts (numbers / vectors lerp, expression switches at the midpoint)."""
    t = max(0.0, min(1.0, t)); s = t * t * (3 - 2 * t); out = {}
    def mix(x, y):
        if isinstance(x, (int, float)) and isinstance(y, (int, float)): return x + (y - x) * s
        if isinstance(x, (list, tuple)) and isinstance(y, (list, tuple)) and len(x) == len(y): return [mix(p, q) for p, q in zip(x, y)]
        return y if s >= 0.5 else x
    DEF = dict(hip=C3['LEG'], pitch=0, roll=0, hipx=0, hipz=0, twist=0, sq=0, bang=0, head=(0, 0, 0), knees=[(0, 0, 1), (0, 0, 1)], elbows=[(-1, -0.2, -0.4), (1, -0.2, -0.4)],
               hands_body=(True, True), feet_yaw=(0, 0))
    for k in set(a) | set(b):
        x, y = a.get(k, DEF.get(k)), b.get(k, DEF.get(k))
        if k == 'hands_body' and x != y:   # convert by snapping at the midpoint (rare)
            out[k] = y if s >= 0.5 else x; continue
        out[k] = mix(x, y)
    if 'expr' in a or 'expr' in b: out['expr'] = (b if s >= 0.5 else a).get('expr', 'neutral')
    return out

# ---------------- acting (matched to the user's reference clip, 2026-12) ----------------
# Every action returns a pose for local time t (seconds). Nothing ever freezes: breathing, blinks and weight shifts run under all of them.
def _ss(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def _ease_back(t, k=1.7):   # overshoot then settle
    t = max(0.0, min(1.0, t)); t -= 1; return 1 + t * t * ((k + 1) * t + k)
def blink_at(t, seed=0.0):
    u = (t + seed * 1.7) % 3.1; return u < 0.1
def mouth_at(t, seed=0.0):
    """Lip-sync stand-in: syllables at ~4.5/s; each shape holds >= 3 frames. Returns '', 'm1', 'm2', 'm3' or 'mo'."""
    f = int(t * 30 + seed * 37); k = f // 3                      # change shape at most every 3 frames
    u = k * 0.1 + seed
    a = 0.55 * math.sin(2 * math.pi * 1.5 * u) + 0.35 * math.sin(2 * math.pi * 0.83 * u + 1.3) + 0.25 * math.sin(2 * math.pi * 2.9 * u + 0.4)
    if (k % 11) in (5, 6) or a < -0.35: return ''                 # short pauses between words
    lvl = 'm1' if a < 0.05 else 'm2' if a < 0.45 else 'm3'
    if lvl == 'm3' and (k % 7) == 3: lvl = 'mo'
    return lvl
def _face(expr, t, talk=False, seed=0.0, rate=7.5):
    if talk:
        m = mouth_at(t, seed)
        if m: return expr + '_' + m
    if blink_at(t, seed) and expr not in ('laugh', 'beam'): return expr + '_blink'
    return expr
def life(p, t, seed=0.0, amt=1.0):
    """Breathing + tiny weight shift + head drift on top of any pose."""
    p = dict(p); b = math.sin(t * 2.4 + seed) * amt
    p['sq'] = p.get('sq', 0) + 0.012 * b
    p['roll'] = p.get('roll', 0) + 1.6 * math.sin(t * 0.9 + seed) * amt
    h = list(p.get('head', (0, 0, 0))); h[0] += 1.5 * math.sin(t * 1.3 + seed); h[2] += 2.0 * math.sin(t * 0.7 + seed * 2); p['head'] = h
    return p

WALK_T = 0.8   # seconds per full cycle (two steps)
def act_walk(t, speed=1.1, expr='neutral', talk=False, seed=0.0):
    """Stilt walk: long strides, planted feet (no sliding at `speed` m/s), hip sway, bob, body twist, big arm swing."""
    ph = (t / WALK_T) % 1.0; stride = speed * WALK_T / 4
    def foot(phase, x):
        if phase < 0.5:   # stance: moves back at exactly the walking speed
            z = stride - 4 * stride * phase; y = 0.0
        else:             # swing: lift and reach forward
            u = (phase - 0.5) / 0.5; z = -stride + 2 * stride * _ss(u); y = 0.1 * math.sin(math.pi * u)
        return (x, y, z)
    fl, fr = foot(ph, -0.08), foot((ph + 0.5) % 1, 0.08)
    s2 = math.sin(2 * math.pi * ph); bob = -0.03 * (1 - abs(math.cos(2 * math.pi * ph)))
    p = dict(hip=C3['LEG'] - 0.012 + bob, pitch=6, roll=6 * s2, twist=-9 * s2, sq=-0.02 + 0.03 * abs(math.cos(2 * math.pi * ph)),
             feet=[fl, fr], knees=[(0, 0.2, 1), (0, 0.2, 1)],
             hands=[(-0.31, 0.17, 0.22 * s2 + 0.02), (0.31, 0.17, -0.22 * s2 + 0.02)], elbows=[(-1, -0.3, -0.6), (1, -0.3, -0.6)],
             head=(-4 + 3 * math.cos(4 * math.pi * ph), 0, -4 * s2), expr=_face(expr, t, talk, seed))
    return p
def act_turn(t, dur, expr='neutral', seed=0.0):
    """Stepping turn in place (returns pose + yaw fraction 0..1): feet lift alternately while the body rotates."""
    u = max(0.0, min(1.0, t / dur)); n = max(2, int(dur / 0.22))
    k = (u * n) % 1.0; left = int(u * n) % 2 == 0; lift = 0.09 * math.sin(math.pi * k) if u < 1 else 0
    p = P_stand(expr); p['feet'] = [(-0.1, lift if left else 0, 0.02), (0.1, 0 if left else lift, 0.02)]
    p['hip'] = C3['LEG'] - 0.02 - 0.02 * math.sin(math.pi * k); p['roll'] = (5 if left else -5) * math.sin(math.pi * k)
    p['expr'] = _face(expr, t, False, seed); return p, _ss(u)
def act_stop(t, expr='neutral', seed=0.0):
    """Walk -> stand with a forward overshoot (body tips forward then settles)."""
    a = act_walk(0.0, expr=expr); b = life(P_stand(expr), t, seed); u = min(1.0, t / 0.35)
    p = blend_pose(a, b, u); p['pitch'] = p.get('pitch', 0) + 12 * math.sin(math.pi * min(1.0, t / 0.45)) * (1 - min(1.0, t / 0.6))
    return p
def act_talk(t, expr='smirk', base=None, gesture=1.0, seed=0.0):
    """Talking: head bobs/tilts on the syllables, body bounces, one open arm gestures out and back."""
    p = life(base or P_stand(expr), t, seed)
    h = list(p['head']); h[0] += 5 * math.sin(t * 9.0) ; h[2] += 6 * math.sin(t * 3.1 + 1); h[1] += 8 * math.sin(t * 1.7); p['head'] = h
    p['sq'] = p.get('sq', 0) + 0.02 * max(0, math.sin(t * 9.0)); p['pitch'] = p.get('pitch', 0) - 3 * math.sin(t * 1.7)
    g = _ss(0.5 + 0.5 * math.sin(t * 2.6 - 1.2)) * gesture
    hand = list(p['hands'][1]); out = (0.5, 0.46, 0.3)
    p['hands'] = [p['hands'][0], [hand[i] + (out[i] - hand[i]) * g for i in range(3)]]
    p['elbows'] = [p.get('elbows', [(-1, -0.2, -0.4)] * 2)[0], (1, -0.4, -0.2)]
    p['expr'] = _face(expr, t, True, seed); return p
def act_take(t, expr='shock', seed=0.0):
    """Surprise: quick squash down (anticipation), then jump back leaning away with a leg up and arms up; '!' pops."""
    a = min(1.0, t / 0.12); b = _ease_back(min(1.0, max(0.0, (t - 0.12) / 0.3))); c = _ss((t - 0.9) / 0.6)
    p = life(P_stand(expr), t, seed, 0.5)
    p['sq'] = -0.09 * a * (1 - b) + 0.07 * b * (1 - c)
    p['hip'] = C3['LEG'] - 0.06 * a * (1 - b) + 0.05 * b * (1 - c)
    p['pitch'] = -16 * b * (1 - 0.6 * c); p['hipz'] = -0.1 * b
    p['feet'] = [(-0.12, 0, 0.02 - 0.12 * b), (0.12, 0.14 * b * (1 - c), 0.12 * b)]
    p['knees'] = [(0, 0, 1), (0, 0.4, 1)]
    p['hands'] = [(-0.3 - 0.06 * b, 0.2 + 0.32 * b, 0.12 * b), (0.3 + 0.06 * b, 0.2 + 0.32 * b, 0.12 * b)]
    p['elbows'] = [(-1, -0.6, 0), (1, -0.6, 0)]
    p['head'] = (-10 * b, 0, 4 * b); p['bang'] = _ease_back(min(1.0, max(0.0, (t - 0.1) / 0.25)), 2.5) * (1 - _ss((t - 1.6) / 0.25))
    p['expr'] = expr; return p
def act_scratch(t, expr='nervous', seed=0.0):
    """Puzzled head scratch: arm comes up beside the head, elbow out, hand scratches; head tilts."""
    R = C3['RH']; u = _ss(t / 0.3); w = 0.03 * math.sin(t * 2 * math.pi * 4.5) * u
    p = life(P_stand(expr), t, seed)
    hand = (0.31 + w, C3['BH'] + R * 1.05, 0.24)
    p['hands'] = [p['hands'][0], [p['hands'][1][i] + (hand[i] - p['hands'][1][i]) * u for i in range(3)]]
    p['elbows'] = [p['elbows'][0] if 'elbows' in p else (-1, -0.2, -0.4), (1, -0.2, 0.6)]
    p['head'] = (4, -6, -12 * u + 2 * math.sin(t * 3)); p['roll'] = p.get('roll', 0) - 3 * u
    p['expr'] = _face(expr, t, False, seed); return p
def act_laugh(t, expr='laugh', seed=0.0):
    """Belly laugh: bends over, rocks forward/back, head thrown up, hands on the belly/knees, bouncing."""
    u = _ss(t / 0.35); r = math.sin(t * 2 * math.pi * 2.2)
    p = blend_pose(life(P_stand(expr), t, seed), P_laugh(expr), u)
    p['pitch'] = p.get('pitch', 0) + 8 * r * u; p['hip'] = p.get('hip', C3['LEG']) - 0.025 * max(0, r) * u
    p['sq'] = 0.03 * r * u; h = list(p['head']); h[0] -= 8 * r * u; h[2] += 6 * math.sin(t * 5) * u; p['head'] = h
    p['expr'] = expr if (int(t * 30) // 4) % 2 == 0 else expr + '_m2'; return p   # 'ha-ha': wide laugh <-> slightly smaller
def act_hips(t, expr='smirk', seed=0.0, talk=False):
    p = life(P_hips(expr), t, seed); p['expr'] = _face(expr, t, talk, seed); return p
def act_stagger(t, expr='angry', seed=0.0):
    """Carrying something heavy: deep forward lean, bent knees, wobbling side to side, short shuffling steps."""
    p = act_walk(t * 0.6, speed=0.35, expr=expr, seed=seed); w = math.sin(t * 5)
    p['pitch'] = 24 + 5 * w; p['roll'] = 9 * w; p['hip'] = C3['LEG'] - 0.12; p['knees'] = [(-0.3, 0, 1), (0.3, 0, 1)]
    p['hands'] = [(-0.2, 0.5, 0.3), (0.2, 0.5, 0.3)]; p['elbows'] = [(-1, -0.5, 0), (1, -0.5, 0)]
    p['head'] = (-18, 0, 6 * w); return p

# ---------------- story cards -> 3D poses (the exporter writes each actor's rick.js opts) ----------------
SEAT_H = 0.46
def _arm_target(name, s, t, R=None):
    """Body-space hand target for a rick.js arm pose name (s = -1 left, +1 right)."""
    R = C3['RH']; BH = C3['BH']; hy = BH + R * 0.62        # head centre (body space)
    T = {
        'hang':   (s * 0.27, 0.03, 0.07),           # arm hugs the body side, hand resting by the pants (reference)
        'lap':    (s * 0.16, 0.07, 0.26),
        'desk':   (s * 0.13, 0.3, 0.42),            # seated 'hold': hand forward on the desk / book           # seated: hand resting on the thigh
        'hip':    (s * 0.23, 0.34, 0.05),          # knuckles on the waist, elbow out level with it
        'wave':   (s * (0.42 + 0.06 * math.sin(t * 2 * math.pi * 2.2)), 0.98, 0.1),
        'up':     (s * 0.3, 1.12, 0.06),
        'point':  (s * 0.62, 0.56, 0.24),
        'hold':   (s * 0.14, 0.34, 0.3),
        'holdUp': (s * 0.3, 0.5, 0.28),             # chest height, beside (never in front of) the face
        'staff':  (s * 0.32, 0.36, 0.14),
        'chin':   (s * 0.09, hy - R * 0.88, R * 1.0),   # knuckles under the chin, in front of the neck
        'mouth':  (s * 0.24, hy - R * 0.42, R * 0.78),   # hand at the cheek beside the mouth (arm never crosses the face)
        'cross':  (-s * 0.11, 0.36, 0.25),
        'thumb':  (s * 0.4, 0.5, 0.22),
        # 2026-12 railroad-reference poses
        'cane':   (s * 0.2, 0.02, 0.22),            # hand resting on a cane / umbrella planted in front-side
        'behind': (s * 0.1, 0.18, -0.24),           # hands clasped behind the back (lecturing, inspecting)
        'shrug':  (s * 0.4, 0.4, 0.14),             # palms out at the sides, elbows tucked
        'fist':   (s * 0.24, 0.62, 0.3),            # raised fist in front of the chest (rage, triumph)
        'lapel':  (s * 0.09, 0.5, 0.21),            # thumb hooked in the vest / lapel (smug boss)
        'saw':    (s * 0.16, 0.06 + 0.04 * math.sin(t * 2 * math.pi * 2.4), 0.36 + 0.13 * math.sin(t * 2 * math.pi * 2.4)),   # working stroke
        'knee':   (s * 0.16, -0.04, 0.24),          # hand on the knee (crouched / leaning in)
        'pocket': (s * 0.17, 0.2, 0.13),            # hands tucked into the front pockets (relaxed, smug) - hand hidden
    }
    E = {'hang': (s, 0.15, -0.2), 'lap': (s, -0.3, -0.2), 'desk': (s, -0.5, -0.2), 'hip': (s, 0.25, -0.5), 'wave': (s, -0.6, 0), 'up': (s, -0.3, 0), 'point': (s, 0, -0.3), 'hold': (s, -0.6, -0.2),
         'holdUp': (s, -0.8, 0), 'staff': (s, -0.4, -0.2), 'chin': (s * 0.7, -1, 0.1), 'mouth': (s, -1, 0.05), 'cross': (s, -0.5, 0.3), 'thumb': (s, -0.5, 0),
         'cane': (s, -0.3, -0.3), 'behind': (s, -0.4, -0.6), 'shrug': (s, -1, -0.1), 'fist': (s, -0.8, 0), 'lapel': (s, -0.6, 0.1), 'saw': (s, 0.2, -0.6), 'knee': (s, -0.2, -0.3), 'pocket': (s, 0.1, -0.7)}
    if isinstance(name, dict):    # {a, b, t} blend between two arm poses
        A, Ea = _arm_target(name.get('a', 'hang'), s, t); B_, Eb = _arm_target(name.get('b', 'hang'), s, t); u = _snap(name.get('t', 0))
        return tuple(a + (b - a) * u for a, b in zip(A, B_)), tuple(a + (b - a) * u for a, b in zip(Ea, Eb))
    return T.get(name, T['hang']), E.get(name, E['hang'])

def _snap(u):
    """Pose-to-pose timing: most of the move happens in the first ~40%, a small overshoot, then a settle (snap + hold)."""
    u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3 + 0.12 * math.sin(math.pi * min(1.0, u * 1.25)) * (1 - u)
def _rnd(k, seed):
    v = math.sin(k * 12.9898 + seed * 78.233) * 43758.5453; return (v - math.floor(v)) * 2 - 1
def _held(t, period, seed):
    """Smooth random value in [-1, 1] that moves quickly, then holds (glances and weight shifts, not a sine wobble)."""
    x = t / period + seed * 0.37; k = math.floor(x); u = min(1.0, (x - k) * 3.5); e = u * u * (3 - 2 * u)
    return _rnd(k, seed) + (_rnd(k + 1, seed) - _rnd(k, seed)) * e

def acting(p, o, t, seed, sit, walking, ex):
    """Life on top of every pose, POSE-TO-POSE (railroad reference, 2026-12): the body holds still between beats; motion comes
    from held weight shifts and glances that snap then hold, slow breathing, talk beats that snap the head on accents, and a
    one-off 'hit' when the expression changes (head pop + squash + settle). No continuous jitter or sine wobble."""
    talk = o.get('talk', 0) or 0; face_hand = any(o.get(k_) in ('chin', 'mouth') for k_ in ('L', 'R'))
    hk = 0.35 if face_hand else 1.0; age = o.get('_age', 9.0)
    br = math.sin(t * 2.2 + seed)
    p['sq'] = p.get('sq', 0) + 0.008 * br; p['pitch'] = p.get('pitch', 0) + 0.5 * br
    h = list(p.get('head', (0, 0, 0)))
    if not walking:
        h[1] += 10 * _held(t, 2.3, seed + 3) * hk; h[0] += 3 * _held(t, 2.9, seed + 5) * hk
        if not sit:      # weight shift: hips slide over one foot and HOLD there
            w = _held(t, 3.4, seed * 1.7)
            p['hipx'] = p.get('hipx', 0) + 0.03 * w; p['roll'] = p.get('roll', 0) + 3 * w
            p['hip'] = p.get('hip', C3['LEG']) - 0.01 * abs(w)
        else:            # seated: lean in and out on holds, legs dangle and swing slowly
            p['pitch'] = p.get('pitch', 0) + 3 * _held(t, 3.1, seed + 7)
            fe = [list(v) for v in p['feet']]
            for i in range(2): fe[i][2] += 0.035 * math.sin(t * 1.6 + seed + i * 2.5)
            p['feet'] = [tuple(v) for v in fe]
    if talk > 0.05:      # talking: the head SNAPS to a new angle on accents and holds; free hands make held gestures
        h[0] += 6 * talk * _held(t, 0.55, seed + 11) * hk; h[2] += 5 * talk * _held(t, 0.8, seed + 13) * hk
        p['pitch'] = p.get('pitch', 0) + 3
        hs = [list(v) for v in p['hands']]
        for i, k_ in enumerate(('L', 'R')):
            if o.get(k_, 'hang') in ('hang', 'lap', 'hip') and not o.get('prop' + k_):
                g = max(0.0, _held(t, 0.9, seed + 17 + i * 5)) * talk
                hs[i][1] += 0.16 * g; hs[i][2] += 0.16 * g; hs[i][0] += (-1 if i == 0 else 1) * 0.06 * g
        p['hands'] = [tuple(v) for v in hs]
    base = ex.split('_')[0]
    hit = math.exp(-age * 9.0)            # 'hit' on every expression change, gone after ~0.35 s
    p['sq'] = p.get('sq', 0) - 0.05 * hit * math.cos(age * 26); h[0] -= 9 * hit
    if base in ('shock', 'nervous'):
        p['pitch'] = p.get('pitch', 0) - 6 * min(1.0, age * 6); h[0] -= 4
        p['roll'] = p.get('roll', 0) + 3 * hit * math.sin(age * 45)
    elif base in ('angry', 'stern', 'fume'):
        p['pitch'] = p.get('pitch', 0) + 5; h[0] -= 5
        p['roll'] = p.get('roll', 0) + (3.5 if base == 'fume' else 2) * hit * math.sin(age * 40)
    elif base in ('smile', 'beam', 'grin', 'laugh', 'smirk', 'smugsmile', 'scheme', 'sly'):
        h[2] += 6 * hk; p['pitch'] = p.get('pitch', 0) - 2          # head cocked, chest up: smug, not bouncy
    elif base in ('sleepy', 'bored', 'deadpan', 'unimpressed'):
        p['pitch'] = p.get('pitch', 0) + 3; h[0] += 4
    elif base == 'think':
        h[2] += 9 * hk; h[0] -= 5 * hk
    hs = [list(v) for v in p['hands']]   # hands ride the breath very slightly
    for i in range(2): hs[i][1] += 0.006 * math.sin(t * 2.2 + seed + i * 0.8)
    p['hands'] = [tuple(v) for v in hs]; p['head'] = h
    return p

def card_pose(o, t, seed=0.0, speed=0.0, k=1.0):
    """rick.js card opts -> 3D pose (+ acting on top): pose stand|sit, expr, look, L/R arms, talk, blink, headTilt, walking."""
    ex = o.get('expr', 'neutral'); sit = o.get('pose') == 'sit'
    if speed > 0.18 and not sit:
        p = act_walk(t, max(0.5, min(1.6, speed)), ex, seed=seed)
    elif o.get('pose') == 'crouch':
        p = P_crouch(ex)
    elif sit:
        # thighs run forward over the seat edge, shins hang down in front of it (a straight hip-to-floor leg cut through sofas)
        p = dict(hip=0.0, pitch=-2, feet=[(-0.12, -0.42, 0.3), (0.12, -0.42, 0.3)], knees=[(-0.05, 1, 0.3), (0.05, 1, 0.3)])
        p = life(p, t, seed, 0.7); p['hands'] = [(-0.16, 0.07, 0.26), (0.16, 0.07, 0.26)]
    else:
        p = life(P_stand(ex), t, seed)
    # arms from the card (walk keeps its own swing unless the card asks for something specific)
    hands, elbows = list(p['hands']), list(p.get('elbows', [(-1, -0.2, -0.4), (1, -0.2, -0.4)]))
    for i, (k_, s_) in enumerate((('L', -1), ('R', 1))):
        nm = o.get(k_, 'hang')
        if sit and nm == 'hang': nm = 'lap'
        if sit and nm == 'hold': nm = 'desk'
        if o.get('pose') == 'crouch' and nm == 'hang': continue
        if speed > 0.18 and not sit and nm in ('hang', None): continue
        hands[i], elbows[i] = _arm_target(nm, s_, t)
    p['hands'], p['elbows'] = hands, elbows; p['hands_body'] = (True, True)
    p['hide_hands'] = tuple(o.get(k_) == 'pocket' for k_ in ('L', 'R'))
    # headTilt: story idle values are small degrees (|v| up to 1.5); Theo's laugh rock uses radians (|v| <= 0.1)
    ht = o.get('headTilt', 0) or 0; ht = ht * 57.3 * 0.6 if abs(ht) <= 0.1 and ht != round(ht, 1) else ht * 1.5
    face_hand = any(o.get(k_) in ('chin', 'mouth') for k_ in ('L', 'R'))
    h = list(p.get('head', (0, 0, 0))); h[1] += 28 * o.get('look', 0) * (0.25 if face_hand else 1); h[2] += ht
    p['head'] = h
    # face: lip-sync from the story's talk value, blinks from the story
    tk = o.get('talk', 0) or 0
    m = 'm3' if tk > 0.7 else 'm2' if tk > 0.4 else 'm1' if tk > 0.1 else ''
    if m: p['expr'] = ex + '_' + m
    elif o.get('blink') and ex not in ('laugh', 'beam', 'bored', 'sleepy'): p['expr'] = ex + '_blink'
    else: p['expr'] = ex
    if ex == 'laugh' and not m: p['expr'] = ex if (int(t * 30) // 4) % 2 == 0 else ex + '_m2'
    if o.get('squash'): p['sq'] = p.get('sq', 0) + o['squash']
    p = acting(p, o, t, seed, sit, speed > 0.18 and not sit, ex)
    ln = o.get('lean', 0) or 0
    if ln:   # lean IN toward the camera / the other character to make a point (whole body tips from the ankles, head stays up)
        p['pitch'] = p.get('pitch', 0) + 24 * ln; p['hipz'] = p.get('hipz', 0) + 0.06 * ln
        h = list(p['head']); h[0] -= 16 * ln; p['head'] = h
    if o.get('fume'): p['fume'] = o['fume']
    if o.get('tint'): p['tint'] = o['tint'] if isinstance(o['tint'], (list, tuple)) else ('#7b3fa6', float(o['tint']))
    p['t'] = t
    return p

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
    # small snout bump ABOVE the lip line (never covers the grin) + nose on its tip
    MZ = (0, 0.008, 0.15); MS = (0.058, 0.045, 0.075)
    _o(name + '_mzu', _ell(1.0, MS), HEAD, loc=(0, hy + MZ[1], hz + MZ[2]), parent=U, smooth=True, ink=0.004)
    _o(name + '_nose', _ell(1.0, (0.036, 0.026, 0.028)), mat_toon('#a8675a', 0.6, 0.2), loc=(0, hy + MZ[1] + 0.02, hz + MZ[2] + 0.07), parent=U, smooth=True, ink=0)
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
    G = D['G']; G.location = pos; G.rotation_mode = 'YXZ'; G.rotation_euler = (math.radians(pitch) - 0.35 * tilt, math.radians(yaw), math.radians(roll))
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
    D['U'].location = (0, bob + rip * 0.42, -rip * 0.08); D['U'].rotation_euler = (-rip * 0.45, 0, rip * 0.12)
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

# SCP-096: custom emaciated rig (Y-up under ROOT, faces +z at yaw 0, feet on y = 0, ~2.35 m tall). Needs blender/dog.py helpers.
# make_shy(name) -> dict ; pose_shy(D, pos, yaw, t, arms='hang', walk=0, run=0, hunch=0.25, scream=0, show=True, hands=None, head_turn=0)
#   arms: 'hang' | 'up' | 'cover' | 'reach' | 'wide' | 'hands' (then hands=((lx,ly,lz),(rx,ry,rz)) local targets)
SKIN = '#e7e0e0'
def _seg(name, r0, r1, M, parent):
    return _o(name, g_cyl(r1, r0, 1.0, 12), M, parent=parent, smooth=True, ink=0.009)
def _place(o, a, b, k=1.0):
    a = Vector(a); b = Vector(b); v = b - a; ln = max(v.length, 1e-4)
    o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(v.normalized()); o.scale = (1, ln * k, 1)
def _ik2(A, T, l1, l2, pole):
    A = Vector(A); T = Vector(T); d = T - A; L = min(d.length, (l1 + l2) * 0.999); d = d.normalized()
    a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0))
    p = Vector(pole); p = (p - d * p.dot(d)).normalized() if (p - d * p.dot(d)).length > 1e-5 else Vector((0, 0, 1))
    return A + d * a + p * h, A + d * L
def make_shy(name='shy'):
    D = {'name': name}; G = grp(name); D['G'] = G
    M = mat_toon(SKIN, 0.95, 0.0, emit=SKIN, emit_s=0.3); H = mat_toon('#f4f0ee', 0.95, 0.0, emit='#f4f0ee', emit_s=0.45); HAND = mat_toon('#ead2d3', 0.95, 0.0, emit='#ead2d3', emit_s=0.3); D['M'] = M
    D['segs'] = {k: _seg(f'{name}_{k}', *rr, M, G) for k, rr in {
        'uaL': (0.04, 0.032), 'uaR': (0.04, 0.032), 'faL': (0.032, 0.026), 'faR': (0.032, 0.026),
        'thL': (0.05, 0.038), 'thR': (0.05, 0.038), 'shL': (0.038, 0.03), 'shR': (0.038, 0.03),
        'waist': (0.075, 0.1), 'neck': (0.045, 0.04)}.items()}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(0.042, 12, 8), M, parent=G, smooth=True, ink=0.009) for k in ('elL', 'elR', 'knL', 'knR')}
    # ribcage + rib decal, pelvis
    D['chest'] = grp(name + '_chest', parent=G)
    _o(name + '_rib', _ell(1.0, (0.165, 0.23, 0.1)), M, parent=D['chest'], smooth=True, ink=0.009)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'shy_ribs.png'), sc=(0.167, 0.232, 0.102), R0=0.24, zmin=0.0)
    _o(name + '_ribd', bm, m, parent=D['chest'], ink=0, shadow=False)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.13, 0.09, 0.09)), M, parent=G, smooth=True, ink=0.009)
    # head: tall bald skull with face decal; jaw on a pivot that stretches down when screaming
    D['head'] = grp(name + '_head', parent=G)
    _o(name + '_skull', _ell(1.0, (0.105, 0.17, 0.12)), H, parent=D['head'], smooth=True, ink=0.009)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'shy_skull.png'), sc=(0.107, 0.172, 0.122), R0=0.19, zmin=0.0)
    _o(name + '_skd', bm, m, parent=D['head'], ink=0, shadow=False)
    for sx in (-1, 1): _o(name + '_ear', _ell(1.0, (0.018, 0.04, 0.025)), H, loc=(sx * 0.105, 0.0, -0.01), parent=D['head'], smooth=True, ink=0.004)
    D['jawp'] = grp(name + '_jawp', loc=(0, -0.09, 0.015), parent=D['head'])
    _o(name + '_jaw', _ell(1.0, (0.08, 0.085, 0.095)), H, loc=(0, -0.05, 0), parent=D['jawp'], smooth=True, ink=0.009)
    D['jawd'] = {}
    for k, fn in (('c', 'shy_jaw.png'), ('o', 'shy_jaw_open.png')):
        bm, m = _decal_shell(1.0, os.path.join(C3_TEX, fn), sc=(0.082, 0.087, 0.097), R0=0.09, zmin=0.0)
        D['jawd'][k] = _o(f'{name}_jd{k}', bm, m, loc=(0, -0.05, 0), parent=D['jawp'], ink=0, shadow=False)
    # hands: palm + four long fingers + thumb (on a wrist group)
    D['hand'] = {}; D['fing'] = {'L': [], 'R': []}; D['thumb'] = {}
    for sd in ('L', 'R'):
        w = grp(f'{name}_wr{sd}', parent=G); D['hand'][sd] = w; sx = -1 if sd == 'L' else 1
        _o(f'{name}_palm{sd}', _ell(1.0, (0.055, 0.075, 0.022)), HAND, loc=(0, -0.07, 0), parent=w, smooth=True, ink=0.004)
        for i in range(4):
            xo = (i - 1.5) * 0.026; ln = 0.17 - abs(i - 1.5) * 0.02
            f_ = _o(f'{name}_fg{sd}{i}', g_cyl(0.009, 0.012, ln, 8), HAND, parent=w, smooth=True, ink=0.003)
            f_.location = (xo * 1.2, -0.14 - ln / 2, 0.0); f_.rotation_euler = (0, 0, xo * 1.6); D['fing'][sd].append(f_)
        t_ = _o(f'{name}_th{sd}', g_cyl(0.009, 0.012, 0.1, 8), HAND, parent=w, smooth=True, ink=0.003)
        t_.location = (-sx * 0.06, -0.08, 0.02); t_.rotation_euler = (0.3, 0, sx * 0.9); D['thumb'][sd] = t_
    D['foot'] = {sd: _o(f'{name}_ft{sd}', _ell(1.0, (0.05, 0.03, 0.12)), M, parent=G, smooth=True, ink=0.004) for sd in ('L', 'R')}
    return D
def pose_shy(D, pos, yaw, t, arms='hang', walk=0.0, run=0.0, hunch=0.25, scream=0.0, show=True, hands=None, head_turn=0.0, crouch=0.15, hand_axes=None, curl=(0.0, 0.0), elbows=1.0):
    G = D['G']; G.location = pos; G.rotation_euler = (0, math.radians(yaw), 0)
    for o_ in G.children_recursive: o_.hide_render = not show
    if not show: return
    gait = max(walk, run); ph = t * (7.0 if run > walk else 4.0)
    P = Vector((0, 1.12 - 0.12 * crouch + 0.03 * gait * abs(math.sin(ph)), 0.04 * run))
    hu = hunch + 0.25 * run; sp = Vector((0, math.cos(hu), math.sin(hu)))
    C = P + sp * 0.42; N = C + sp * 0.3; Hd = N + Vector((0, 0.16, 0.09 + 0.1 * hu))
    D['pelvis'].location = P; _place(D['segs']['waist'], P, C + sp * -0.1)
    D['chest'].location = C + sp * 0.05; D['chest'].rotation_mode = 'XYZ'; D['chest'].rotation_euler = (-hu, 0, 0)
    _place(D['segs']['neck'], C + sp * 0.18, Hd + Vector((0, -0.1, -0.03)))
    D['head'].location = Hd; D['head'].rotation_mode = 'XYZ'; D['head'].rotation_euler = (-0.15 * scream, math.radians(head_turn), 0.05 * math.sin(t * 1.3))
    D['jawp'].scale = (1 + 0.15 * scream, 1 + 3.4 * scream, 1)
    for k, o_ in D['jawd'].items(): o_.hide_render = (k == 'o') != (scream > 0.15)
    # legs: gait
    for i, sd in enumerate('LR'):
        sx = -1 if sd == 'L' else 1; ph2 = ph + (0 if sd == 'L' else math.pi)
        hip = P + Vector((sx * 0.1, -0.04, 0))
        fz = (0.34 if run > walk else 0.22) * gait * math.sin(ph2); fy = 0.12 * gait * max(0, math.cos(ph2))
        foot = Vector((sx * 0.19, 0.05 + fy, fz + 0.06))
        K, F = _ik2(hip, foot, 0.55, 0.55, (0, 0, 1)); K = K + Vector((sx * 0.04, 0, 0))
        _place(D['segs']['th' + sd], hip, K); _place(D['segs']['sh' + sd], K, F); D['knobs']['kn' + sd].location = K
        D['foot'][sd].location = F + Vector((0, -0.03, 0.06)); D['foot'][sd].rotation_euler = (0, 0, 0)
    # arms
    for i, sd in enumerate('LR'):
        sx = -1 if sd == 'L' else 1; S_ = C + sp * 0.2 + Vector((sx * 0.19, 0, 0))
        sw = 0.2 * gait * math.sin(ph + (math.pi if sd == 'L' else 0))
        tg = {'hang': (sx * 0.62, 0.34, 0.18 + sw), 'up': (sx * 0.45, 2.85, 0.15), 'reach': (sx * 0.2, 1.75, 1.05),
              'cover': (sx * 0.06, Hd.y + 0.02, Hd.z + 0.16), 'wide': (sx * 0.95, 1.5, 0.45)}.get(arms, (sx * 0.62, 0.34, 0.18))
        if arms == 'hands' and hands: tg = hands[i]
        ax = hand_axes[i] if hand_axes else None
        if ax:   # palm centre sits ON the contact point (just outside the surface), fingers wrap along fd
            fd = Vector(ax[0]).normalized(); nn = Vector(ax[1]).normalized()
            T = Vector(tg) - fd * 0.091 + nn * 0.035
        else: T = Vector(tg) + Vector((0, 0.03 * math.sin(t * 2 + i), 0))
        pole = (sx * 0.6 * elbows, -0.3, -0.6) if arms in ('hang', 'wide') else (sx * 0.8 * elbows, -0.6 - 0.8 * (1 - elbows), -0.2 * elbows)
        E, W_ = _ik2(S_, T, 0.8, 0.78, pole)
        _place(D['segs']['ua' + sd], S_, E); _place(D['segs']['fa' + sd], E, W_); D['knobs']['el' + sd].location = E
        h = D['hand'][sd]; h.location = W_; h.rotation_mode = 'QUATERNION'
        h.rotation_quaternion = Vector((0, -1, 0)).rotation_difference((W_ - E).normalized()); h.scale = (1.3, 1.3, 1.3)
        c_ = curl[i]
        for j in range(4):
            fg = D['fing'][sd][j]
            xo = (j - 1.5) * 0.026; ln = 0.17 - abs(j - 1.5) * 0.02; a_ = 2.6 * c_
            b_ = Vector((xo * 1.2 * (1 - 0.4 * c_), -0.14, 0.0)); dv = Vector((0, -math.cos(a_ * 0.5), -math.sin(a_ * 0.5)))
            # two-phase bend approximated: tip curls under the palm
            fg.location = b_ + dv * ln / 2 * (1 - 0.35 * c_); fg.rotation_mode = 'XYZ'; fg.rotation_euler = (a_ * 0.5, 0, xo * 1.6 * (1 - c_))
            fg.scale = (1, 1 - 0.35 * c_, 1)
        th = D['thumb'][sd]; th.rotation_mode = 'XYZ'; th.rotation_euler = (0.3 + 1.0 * c_, 0, sx * 0.9 * (1 - 0.6 * c_))
        if ax:
            Y = -fd; Z = (nn - Y * nn.dot(Y)).normalized(); X = Y.cross(Z)
            from mathutils import Matrix
            h.rotation_quaternion = Matrix((X, Y, Z)).transposed().to_quaternion()


# Jason: big slasher built on the shy.py IK skeleton (Y-up under ROOT, faces +z at yaw 0, feet on y = 0, ~2.05 m tall).
# Needs shy.py (_seg/_place/_ik2) and dog.py (_ell/_decal_shell/_o) helpers.
# make_jason(name) -> dict
# pose_jason(D, pos, yaw, t, arms='hang', walk=0, hunch=0.12, head_turn=0, head_tilt=0, mask=1, swing=0, hands=None, lean=0, crouch=0)
#   arms: 'hang' | 'raise' (machete up behind the head) | 'swing' (swing=0 wound up -> 1 follow-through) | 'hands' (hands=((l),(r)) local targets)
#         | 'grab' (both fists forward at chest height)
JSKIN = '#b79a8c'
def make_jason(name='jason'):
    D = {'name': name}; G = grp(name); D['G'] = G
    SH = mat_toon('#4f6b4a', 0.95, 0.03); SHd = mat_toon('#3f573b', 0.95, 0.03); PA = mat_toon('#8a8780', 0.95, 0.03)
    SK = mat_toon(JSKIN, 0.95, 0.02, emit=JSKIN, emit_s=0.15); BO = mat_toon('#1d1b20', 0.7, 0.15)
    HEADM = mat_toon('#6f665a', 0.95, 0.02)
    seg = lambda k, r0, r1, M: _seg(f'{name}_{k}', r0, r1, M, G)
    D['segs'] = {'uaL': seg('uaL', 0.085, 0.075, SH), 'uaR': seg('uaR', 0.085, 0.075, SH),
                 'faL': seg('faL', 0.07, 0.058, SK), 'faR': seg('faR', 0.07, 0.058, SK),
                 'thL': seg('thL', 0.11, 0.09, PA), 'thR': seg('thR', 0.11, 0.09, PA),
                 'shL': seg('shL', 0.09, 0.075, PA), 'shR': seg('shR', 0.09, 0.075, PA),
                 'neck': seg('neck', 0.075, 0.07, HEADM)}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(r, 12, 8), M, parent=G, smooth=True, ink=0.009)
                  for k, r, M in (('elL', 0.078, SH), ('elR', 0.078, SH), ('knL', 0.095, PA), ('knR', 0.095, PA))}
    for sd in 'LR':   # rolled-up sleeve cuff at the elbow
        D['knobs']['cf' + sd] = _o(f'{name}_cf{sd}', g_cyl(0.085, 0.085, 0.06, 14), SHd, parent=G, smooth=True, ink=0.007)
    # torso: broad barrel chest + shirt front decal + belt + hips
    D['chest'] = grp(name + '_chest', parent=G)
    _o(name + '_torso', _ell(1.0, (0.27, 0.34, 0.18)), SH, parent=D['chest'], smooth=True, ink=0.01)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_shirt.png'), sc=(0.272, 0.342, 0.182), R0=0.36, zmin=0.05)
    _o(name + '_shirtd', bm, m, parent=D['chest'], ink=0, shadow=False)
    for sx in (-1, 1): _o(name + '_shoulder', _ell(1.0, (0.11, 0.1, 0.12)), SH, loc=(sx * 0.25, 0.2, 0), parent=D['chest'], smooth=True, ink=0.009)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.24, 0.15, 0.16)), PA, parent=G, smooth=True, ink=0.01)
    D['belt'] = _o(name + '_belt', g_cyl(0.215, 0.215, 0.06, 24), BO, parent=G, smooth=True, ink=0.006)
    # head: bald rotten scalp + hockey mask (front decal, cracked variant), mask can be torn off (mask=0)
    D['head'] = grp(name + '_head', parent=G); D['head'].scale = (1.22, 1.22, 1.22)
    _o(name + '_skull', _ell(1.0, (0.135, 0.165, 0.145)), HEADM, parent=D['head'], smooth=True, ink=0.01)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_face.png'), sc=(0.137, 0.167, 0.147), R0=0.17, zmin=0.0)
    D['face'] = _o(name + '_faced', bm, m, parent=D['head'], ink=0, shadow=False)
    for i in range(7):   # lumpy scalp
        a = i * 0.9; _o(name + '_lump', _ell(1.0, (0.04, 0.03, 0.04)), HEADM, loc=(0.1 * math.sin(a), 0.1 + 0.04 * math.cos(a * 1.7), -0.05 + 0.06 * math.cos(a)), parent=D['head'], smooth=True, ink=0.004)
    D['mask'] = grp(name + '_maskg', parent=D['head'])
    _o(name + '_maskb', _ell(1.0, (0.128, 0.162, 0.06)), mat_toon('#ece6d6', 0.6, 0.1, emit='#ece6d6', emit_s=0.3), loc=(0, -0.005, 0.12), parent=D['mask'], smooth=True, ink=0.008)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_mask.png'), sc=(0.131, 0.165, 0.063), R0=0.165, zmin=0.0)
    D['maskd'] = _o(name + '_maskd', bm, m, loc=(0, -0.005, 0.122), parent=D['mask'], ink=0, shadow=False)
    D['strap'] = _o(name + '_strap', g_cyl(0.14, 0.14, 0.025, 24), BO, loc=(0, 0.06, 0.0), rot=(0.15, 0, 0), parent=D['mask'], smooth=True, ink=0.004)
    D['faceF'] = grp(name + '_faceF', loc=(0, 0.0, 0.2), parent=D['head'])   # just in front of the mask (contact point for grabs)
    D['shp'] = {sd: grp(f'{name}_shp{sd}', parent=G) for sd in 'LR'}          # top of each shoulder (bite point)
    # fists: knuckle ball + thumb; boots
    D['hand'] = {}
    for sd in ('L', 'R'):
        w = grp(f'{name}_wr{sd}', parent=G); D['hand'][sd] = w; sx = -1 if sd == 'L' else 1
        _o(f'{name}_fist{sd}', _ell(1.0, (0.075, 0.085, 0.07)), SK, loc=(0, -0.07, 0), parent=w, smooth=True, ink=0.006)
        _o(f'{name}_thumb{sd}', _ell(1.0, (0.025, 0.045, 0.025)), SK, loc=(-sx * 0.06, -0.06, 0.03), parent=w, smooth=True, ink=0.004)
    D['foot'] = {sd: _o(f'{name}_bt{sd}', _ell(1.0, (0.085, 0.06, 0.16)), BO, parent=G, smooth=True, ink=0.006) for sd in ('L', 'R')}
    # machete in the right fist: black grip + long blade (blade runs along local +z of the grip group)
    D['mach'] = grp(name + '_mach', loc=(0, -0.07, 0), parent=D['hand']['R'])
    STEEL = mat_toon('#c3c7cc', 0.25, 0.6, emit='#c3c7cc', emit_s=0.25)
    _o(name + '_grip', g_cyl(0.022, 0.022, 0.2, 10), BO, rot=(math.pi / 2, 0, 0), parent=D['mach'], ink=0.004)
    bl = bmesh.new()   # flat blade: wide near the tip, slight curve
    P_ = [(0, -0.03, 0.1), (0, 0.045, 0.1), (0, 0.065, 0.55), (0, 0.1, 0.74), (0, 0.0, 0.84), (0, -0.04, 0.72)]
    vs = [bl.verts.new((x - 0.006, y, z)) for x, y, z in P_] + [bl.verts.new((x + 0.006, y, z)) for x, y, z in P_]
    n_ = len(P_); bl.faces.new(vs[:n_]); bl.faces.new(vs[n_:][::-1])
    for i in range(n_): j = (i + 1) % n_; bl.faces.new((vs[i], vs[j], vs[n_ + j], vs[n_ + i]))
    D['blade'] = _o(name + '_blade', bl, STEEL, parent=D['mach'], ink=0.006)
    D['blood'] = _o(name + '_bld', _ell(1.0, (0.008, 0.03, 0.12)), mat_toon('#8a1820', 0.6, 0.1), loc=(0, 0.035, 0.6), parent=D['mach'], smooth=True, ink=0)
    D['blood'].hide_render = True
    return D
def pose_jason(D, pos, yaw, t, arms='hang', walk=0.0, hunch=0.12, head_turn=0.0, head_tilt=0.0, mask=1.0, swing=0.0, hands=None,
               lean=0.0, crouch=0.0, show=True, breathe=1.0, run=0.0, mach_roll=1.57, kick=0.0):
    G = D['G']; G.location = pos; G.rotation_euler = (0, math.radians(yaw), 0)
    for o_ in G.children_recursive: o_.hide_render = not show
    D['blood'].hide_render = True
    if not show: return
    gait = max(walk, run); ph = t * (6.5 if run > walk else 4.2)
    P = Vector((0, 1.02 - 0.18 * crouch + 0.025 * gait * abs(math.sin(ph)), 0.0))
    hu = hunch + 0.15 * run + lean; sp = Vector((0, math.cos(hu), math.sin(hu)))
    tw = 0.0
    if arms == 'swing': tw = (-0.6 + 1.4 * swing)   # torso twist through the swing
    C = P + sp * 0.36; Hd = C + sp * 0.5 + Vector((0, 0.05, 0.04))
    br = 0.012 * breathe * math.sin(t * 2.1)
    D['pelvis'].location = P + Vector((0, 0.02, 0)); D['belt'].location = P + sp * 0.12
    D['belt'].rotation_mode = 'XYZ'; D['belt'].rotation_euler = (hu, 0, 0)
    D['chest'].location = C + sp * 0.06; D['chest'].rotation_mode = 'XYZ'; D['chest'].rotation_euler = (hu, tw * 0.5, 0)
    D['chest'].scale = (1 + br, 1 + br, 1 + br)
    _place(D['segs']['neck'], C + sp * 0.33, Hd + Vector((0, -0.12, -0.02)))
    D['head'].location = Hd; D['head'].rotation_mode = 'XYZ'
    D['head'].rotation_euler = (math.radians(head_tilt) + 0.6 * hu, math.radians(head_turn) + tw * 0.3, 0.03 * math.sin(t * 0.9))
    D['mask'].hide_render = mask < 0.5
    for o_ in D['mask'].children: o_.hide_render = mask < 0.5
    for i, sd in enumerate('LR'):
        sx = -1 if sd == 'L' else 1; ph2 = ph + (0 if sd == 'L' else math.pi)
        hip = P + Vector((sx * 0.13, -0.06, 0))
        fz = (0.36 if run > walk else 0.26) * gait * math.sin(ph2); fy = 0.12 * gait * max(0, math.cos(ph2))
        foot = Vector((sx * 0.17, 0.07 + fy, fz + 0.02))
        if sd == 'R' and kick > 0: foot = foot.lerp(Vector((0.12, 0.62, 0.78)) if kick <= 1 else Vector((0.12, 0.5, 0.95)), min(1.0, kick))
        K, F = _ik2(hip, foot, 0.5, 0.5, (0, 0, 1))
        _place(D['segs']['th' + sd], hip, K); _place(D['segs']['sh' + sd], K, F); D['knobs']['kn' + sd].location = K
        D['foot'][sd].location = F + Vector((0, -0.01, 0.06)); D['foot'][sd].rotation_euler = (0, 0, 0)
    cz, sz = math.cos(tw * 0.5), math.sin(tw * 0.5)
    rot = lambda v: Vector((v.x * cz + v.z * sz, v.y, -v.x * sz + v.z * cz))
    mach = None
    for i, sd in enumerate('LR'):
        sx = -1 if sd == 'L' else 1; S_ = C + sp * 0.24 + rot(Vector((sx * D.get('shw', 0.3), 0, 0)))
        D['shp'][sd].location = S_ + Vector((0, 0.1, 0))
        sw = 0.25 * gait * math.sin(ph + (math.pi if sd == 'L' else 0))
        if arms == 'raise':
            tg = (0.38, 2.2, -0.08)
            if sd == 'L': tg = (-0.42, 1.05, 0.28)
            mach = (0.0, 0.5, -0.9)
        elif arms == 'swing':
            a = math.radians(-120 + 230 * swing)   # right fist sweeps from back-right, across the front, to the left
            tg = (0.62 * math.cos(a) * -1 if sd == 'R' else -0.42, 1.35 if sd == 'R' else 1.0, 0.55 * math.sin(-a) if sd == 'R' else 0.3)
            b = math.radians(-30 + 180 * min(swing, 1.1))   # fist rides an arc OUTSIDE the torso: right side -> front -> left side
            if sd == 'R': tg = (0.6 * math.cos(b), 1.45 - 0.2 * swing, 0.25 + 0.45 * math.sin(b))
            mach = (math.cos(b), 0.05, math.sin(b) + 0.2)
        elif arms == 'chop':      # overhead diagonal chop: fist rides a vertical arc from up-behind to low-front-left, blade radial
            th = math.radians(125 - 165 * swing)
            tg = (0.38 - 0.55 * min(1.0, max(0.0, swing)), 1.58 + 0.7 * math.sin(th), 0.7 * math.cos(th)) if sd == 'R' else (-0.42, 1.0 + 0.1 * swing, 0.3)
            mach = (-0.35 * swing, math.sin(th), math.cos(th))
        elif arms == 'grab': tg = (sx * 0.22, 1.42, 0.62)
        elif arms == 'hands' and hands: tg = hands[i]
        else: tg = (sx * (D.get('shw', 0.3) + 0.1), 0.62, 0.1 + sw)
        T = Vector(tg) + Vector((0, 0.01 * math.sin(t * 2 + i), 0))
        pole = (sx * D.get('pole_x', 0.5), -0.4, -0.6) if arms == 'hang' else (sx * 0.8, -0.5, -0.3)
        E, W_ = _ik2(S_, T, 0.42, 0.42, pole)
        _place(D['segs']['ua' + sd], S_, E); _place(D['segs']['fa' + sd], E, W_); D['knobs']['el' + sd].location = E
        cf = D['knobs']['cf' + sd]; cf.location = E + (W_ - E).normalized() * 0.05; cf.rotation_mode = 'QUATERNION'
        cf.rotation_quaternion = Vector((0, 1, 0)).rotation_difference((W_ - E).normalized())
        h = D['hand'][sd]; h.location = W_; h.rotation_mode = 'QUATERNION'
        h.rotation_quaternion = Vector((0, -1, 0)).rotation_difference((W_ - E).normalized())
        h.scale = (1.0, 1.0, 1.0)
    # machete: blade direction in G space (default: hanging down-forward from the fist)
    fa = (D['hand']['R'].location - D['knobs']['elR'].location).normalized()
    bd = Vector(mach).normalized() if mach else (fa * 0.55 + Vector((0, 0, 1))).normalized()
    M_ = D['mach']; M_.rotation_mode = 'QUATERNION'
    q_world = Vector((0, 0, 1)).rotation_difference(bd)
    from mathutils import Quaternion as _Q
    q_roll = _Q(bd, mach_roll)
    M_.rotation_quaternion = D['hand']['R'].rotation_quaternion.inverted() @ (q_roll @ q_world)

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
    return D
def set_jeff_face(D, dead=False):
    D['faces']['live'].hide_render = dead; D['faces']['dead'].hide_render = not dead
def blood_jeff(D, name):
    add_blood(D, name, [
        ('chest', (0.222, 0.332, 0.152), (0, 0, 0), [(0.4, 0.3, 1, 0.045, 0.25), (-0.4, -0.4, 1, 0.05, 0.5), (0.1, 0.0, 1, 0.06, 0.8), (0.8, 0.2, 0.5, 0.04, 0.6)]),
        ('head', (0.132, 0.162, 0.142), (0, 0, 0), [(0.7, 0.5, 0.6, 0.025, 0.55), (-0.6, -0.3, 0.7, 0.022, 0.75)]),
        (('hand', 'R'), (0.058, 0.066, 0.055), (0, -0.06, 0), [(1, 0, 0.3, 0.03, 0.0), (-0.5, -0.5, 1, 0.025, 0.0), (0, -1, -0.4, 0.025, 0.2)]),
        (('hand', 'L'), (0.058, 0.066, 0.055), (0, -0.06, 0), [(-1, 0, 0.3, 0.03, 0.0), (0.4, -0.6, 1, 0.025, 0.1)]),
    ], seed=17)

# Cartoon blood splats on the rigs. add_blood(D, name, spec) builds hidden splats; set_blood(D, level 0..1) reveals them
# progressively (each splat has a threshold). spec: [(group, (rx, ry, rz), (cx, cy, cz), [(dx, dy, dz, size, thr), ...]), ...]
import random as _brnd
from mathutils import Vector as _V
BLOOD_M = {}
def _blood_mat():
    if 'm' not in BLOOD_M: BLOOD_M['m'] = mat_toon('#a3121d', 0.35, 0.2, emit='#7a0c14', emit_s=0.25)
    return BLOOD_M['m']
def _surf(rad, cen, d):
    d = _V(d).normalized(); a, b, c = rad
    s = 1.0 / math.sqrt((d.x / a) ** 2 + (d.y / b) ** 2 + (d.z / c) ** 2)
    p = d * s; n = _V((p.x / a ** 2, p.y / b ** 2, p.z / c ** 2)).normalized()
    return _V(cen) + p, n
def add_blood(D, name, spec, seed=7):
    R = _brnd.Random(seed); M = _blood_mat(); out = D.setdefault('bsplat', [])
    for gk, rad, cen, dots in spec:
        par = D[gk] if not isinstance(gk, tuple) else D[gk[0]][gk[1]]
        for k, (dx, dy, dz, sz, thr) in enumerate(dots):
            p, n = _surf(rad, cen, (dx, dy, dz)); q = n.to_track_quat('Z', 'Y')
            from mathutils import Quaternion as _Q
            base = n.to_track_quat('Z', 'Y'); dn = _V((0, -1, 0)) - n * (-n.y)
            # main puddle (irregular: 2 overlapping flat ovals), radial spikes, 1-2 drips running down
            parts = [((0, 0), (sz, sz * R.uniform(0.75, 0.95)), R.uniform(0, 3.1)), ((sz * 0.35, sz * 0.2), (sz * 0.7, sz * 0.55), R.uniform(0, 3.1))]
            for k2 in range(R.randint(5, 7)):
                ang = k2 * 6.283 / 6 + R.uniform(-0.4, 0.4); r = sz * R.uniform(1.15, 1.6)
                parts.append(((math.cos(ang) * r, math.sin(ang) * r), (sz * R.uniform(0.32, 0.5), sz * R.uniform(0.07, 0.11)), ang))
                if R.random() < 0.5: parts.append(((math.cos(ang) * r * 1.45, math.sin(ang) * r * 1.45), (sz * 0.09, sz * 0.09), 0))
            for k2 in range(R.choice((1, 2))):
                ox = R.uniform(-0.5, 0.5) * sz; ln = sz * R.uniform(0.9, 1.6)
                parts.append(('drip', (ox, ln), None))
            for j, (off, rr, ang) in enumerate(parts):
                if off == 'drip':
                    ox, ln = rr; q = base; ty = q @ _V((0, 1, 0))
                    # orient the drip along the surface's downhill direction
                    dd = dn.normalized() if dn.length > 1e-3 else -(q @ _V((0, 1, 0)))
                    tx = dd.cross(n).normalized(); qd = _V(tx).to_track_quat('X', 'Z') if False else None
                    o = _o(f'{name}_bl{len(out)}', _ell(1.0, (sz * 0.16, ln * 0.5, 0.004)), M, parent=par, smooth=True, ink=0)
                    m3 = __import__('mathutils').Matrix((tx, -dd, n)).transposed()
                    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = m3.to_quaternion()
                    o.location = p + n * 0.003 + tx * ox + dd * (sz * 0.6 + ln * 0.5)
                    out.append((o, thr)); t2 = _o(f'{name}_bl{len(out)}', _ell(1.0, (sz * 0.2, sz * 0.22, 0.005)), M, parent=par, smooth=True, ink=0)
                    t2.location = p + n * 0.003 + tx * ox + dd * (sz * 0.6 + ln); t2.rotation_mode = 'QUATERNION'; t2.rotation_quaternion = m3.to_quaternion()
                    t2.hide_render = True; o.hide_render = True; out.append((t2, thr)); continue
                q = base @ _Q((0, 0, 1), ang)
                o = _o(f'{name}_bl{len(out)}', _ell(1.0, (rr[0], rr[1], 0.0035)), M, parent=par, smooth=True, ink=0)
                o.location = p + n * 0.003 + (base @ _V((off[0], off[1], 0)))
                o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
                o.hide_render = True; out.append((o, thr))
def set_blood(D, level):
    for o, thr in D.get('bsplat', []): o.hide_render = level < thr
    if 'blood' in D: D['blood'].hide_render = level < 0.15
def blood_jason(D, name):
    add_blood(D, name, [
        ('chest', (0.272, 0.342, 0.182), (0, 0, 0), [(0.3, 0.2, 1, 0.055, 0.2), (-0.5, -0.3, 1, 0.05, 0.45), (0.1, -0.6, 1, 0.05, 0.7), (0.9, 0.3, 0.4, 0.05, 0.55),
                                                     (-0.8, 0.5, 0.3, 0.045, 0.85), (0.2, 0.4, -1, 0.07, 0.35), (-0.3, -0.2, -1, 0.06, 0.6)]),
        ('mask', (0.131, 0.165, 0.066), (0, -0.005, 0.12), [(0.55, 0.75, 1, 0.022, 0.3), (-0.6, -0.55, 1, 0.02, 0.6), (0.5, -0.7, 1, 0.016, 0.8)]),
        ('head', (0.137, 0.167, 0.147), (0, 0, 0), [(0.9, 0.4, -0.3, 0.04, 0.5), (-0.7, 0.6, -0.4, 0.035, 0.75)]),
    ], seed=11)
def blood_shy(D, name):
    add_blood(D, name, [
        ('chest', (0.167, 0.232, 0.102), (0, 0, 0), [(0.3, 0.3, 1, 0.05, 0.25), (-0.4, -0.2, 1, 0.045, 0.5), (0.2, -0.6, 1, 0.04, 0.75),
                                                     (0.1, 0.2, -1, 0.06, 0.15), (-0.3, -0.3, -1, 0.05, 0.4)]),   # back: machete wound first
        ('head', (0.107, 0.172, 0.122), (0, 0, 0), [(0.5, 0.3, 0.9, 0.035, 0.45), (-0.6, 0.6, 0.6, 0.03, 0.65), (0.8, -0.1, 0.4, 0.03, 0.8)]),
        ('jawp', (0.082, 0.087, 0.097), (0, -0.05, 0), [(0.4, -0.5, 1, 0.03, 0.4), (-0.3, -0.7, 1, 0.025, 0.7)]),
    ], seed=23)
def add_mask(D, name):
    """Jason's hockey mask strapped on 096's face (hidden until set_mask(D, True))."""
    g = grp(name + '_wmask', parent=D['head']); g.scale = (0.98, 1.0, 1.0)
    _o(name + '_wmaskb', _ell(1.0, (0.128, 0.162, 0.06)), mat_toon('#ece6d6', 0.6, 0.1, emit='#ece6d6', emit_s=0.3), loc=(0, 0.0, 0.1), parent=g, smooth=True, ink=0.008)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_mask.png'), sc=(0.131, 0.165, 0.063), R0=0.165, zmin=0.0)
    _o(name + '_wmaskd', bm, m, loc=(0, 0.0, 0.102), parent=g, ink=0, shadow=False)
    _o(name + '_wstrap', g_cyl(0.125, 0.125, 0.022, 24), mat_toon('#2a2622', 0.8, 0.0), loc=(0, 0.04, 0.0), rot=(0.15, 0, 0), parent=g, smooth=True, ink=0.004)
    D['wmask'] = g; set_mask(D, False)
def set_mask(D, on):
    if 'wmask' not in D: return
    D['wmask'].hide_render = not on
    for o in D['wmask'].children: o.hide_render = not on
    for k in ('_skd',):
        for o in D['head'].children:
            if o.name.endswith(k): o.hide_render = on   # face decal hidden under the mask
# ---- open wounds on 096: the machete gash in the back of the left shoulder, and the final chop through the top of the head ----
def _gash(D, par, p, n, along, L, name, thr):
    from mathutils import Matrix as _M
    n = _V(n).normalized(); t = (_V(along) - n * _V(along).dot(n)).normalized(); b = n.cross(t)
    q = _M((t, b, n)).transposed().to_quaternion()
    dn = _V((0, -1, 0)) - n * (-n.y)
    dn = dn.normalized() if dn.length > 1e-3 else -b
    out = D.setdefault('bsplat', []); M = _blood_mat()
    DK = mat_toon('#1c0204', 1.0, 0.0); RM = mat_toon('#7a0a12', 0.5, 0.2)
    parts = [(RM, _V(p) + n * 0.004, (L * 0.62, L * 0.2, 0.012), q),        # torn red rim
             (DK, _V(p) + n * 0.008, (L * 0.5, L * 0.06, 0.01), q)]         # dark open cut
    for k, (s_, ln) in enumerate(((-0.25, 0.16), (0.1, 0.24), (0.32, 0.12))):   # blood running down from the cut
        c = _V(p) + t * (s_ * L) + dn * (ln * 0.5 + 0.02) + n * 0.006
        qd = _M((n.cross(dn).normalized(), dn, n)).transposed().to_quaternion()
        parts.append((M, c, (0.009 + 0.004 * k, ln * 0.5, 0.006), qd))
    for k, (m_, c, sc, qq) in enumerate(parts):
        o = _o('%s_%d' % (name, k), _ell(1.0, sc), m_, loc=tuple(c), parent=par, smooth=True, ink=0, shadow=False)
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = qq
        out.append((o, thr))
def wound_shy(D, name):
    a, b_, c = 0.167, 0.232, 0.102                       # chest ellipsoid radii; back = local -z, up = +y
    x, y = -0.1, 0.15; z = -c * math.sqrt(max(0.0, 1 - (x / a) ** 2 - (y / b_) ** 2))
    n = _V((x / a ** 2, y / b_ ** 2, z / c ** 2)).normalized()
    D['wound_sh'] = (_V((x, y, z)), n)
    _gash(D, D['chest'], (x, y, z), n, (0.3, 0.2, 0.9), 0.17, name + '_wsh', 0.12)
    _gash(D, D['head'], (0, 0.166, 0.03), (0, 0.97, 0.25), (0, -0.25, 0.97), 0.16, name + '_whd', 0.99)


# "You" cut in half at the waist: two rigs that match the Char3D camper exactly (same body mesh split at the waist, same
# materials, head, cap + hair) so the swap from the whole camper to the halves is seamless. Y-up under ROOT.
# make_halves(cfg) -> dict ; pose_halves(D, k, top=dict|None, bot=dict|None, t)
#   top: pos (ROOT-space cut point), yaw/pitch/roll (deg), expr, hands=((x,y,z),(x,y,z)) top-local, guts 0..1, show
#   bot: pos, yaw/pitch/roll, run 0..1 (running legs), ph (stride phase), splay 0..1 (legs collapsed), show
HALF_YC = 0.24          # cut height in body-local units (waistline)
def _split_body(keep_top):
    import bmesh as _bm
    bm = _body_bm(); geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    r = _bm.ops.bisect_plane(bm, geom=geom, plane_co=(0, HALF_YC, 0), plane_no=(0, 1, 0), clear_inner=keep_top, clear_outer=not keep_top)
    edges = [e for e in r['geom_cut'] if isinstance(e, _bm.types.BMEdge)]
    if edges: _bm.ops.holes_fill(bm, edges=edges, sides=0)
    return bm
def _cap_disc(top):
    ax, az = _body_half(HALF_YC); bm = g_sphere(1.0, 24, 10)
    for v in bm.verts: v.co = Vector((v.co.x * ax * 0.97, v.co.y * 0.018, v.co.z * az * 0.97))
    return bm
def make_halves(cfg, name='halves'):
    D = {'name': name}
    P = C3; MF = mat_toon('#a3121d', 0.35, 0.25, emit='#6a0a12', emit_s=0.35); MI = mat_toon('#5a060c', 0.5, 0.1)
    MG = mat_toon('#e8899a', 0.35, 0.3, emit='#c0607a', emit_s=0.25); MB = mat_toon('#f2ead8', 0.5, 0.1)
    BODY = mat_body('camper', cfg.get('top', '#888888'), cfg.get('pants', '#333344'))
    # ---- top half ----
    T = grp(name + '_top'); D['T'] = T
    tb = grp(name + '_tbody', (0, -HALF_YC, 0), parent=T); D['tbody'] = tb
    _o(name + '_tmesh', _split_body(True), BODY, parent=tb, smooth=True, ink=INKW['body'])
    _o(name + '_tcap', _cap_disc(True), MF, loc=(0, HALF_YC - 0.004, 0), parent=tb, smooth=True, ink=0.004)
    _o(name + '_tcap2', _ell(1.0, (0.09, 0.012, 0.06)), MI, loc=(0, HALF_YC - 0.016, 0.01), parent=tb, smooth=True, ink=0)
    _o(name + '_tspine', g_sphere(0.026, 10, 8), MB, loc=(0, HALF_YC - 0.02, -0.11), parent=tb, smooth=True, ink=0.003)
    hd = _o(name + '_head', _head_bm(), mat_head('camper', 'shock'), loc=(0, P['BH'] + P['RH'] * 0.62, 0), parent=tb, smooth=True, ink=INKW['head'])
    D['head'] = hd
    hat = cfg.get('hat')
    if hat: build_hat(hd, hat, cfg.get('hatCol')); build_hair(hd, 'under', cfg.get('hair', '#3b2418'))
    else: build_hair(hd, cfg.get('hairStyle', 'short'), cfg.get('hair', '#3b2418'))
    D['thands'] = [_o(f'{name}_th{s}', g_sphere(P['HAND'], 12, 8), limb_mat(), parent=T, smooth=True, ink=0) for s in (0, 1)]
    D['tlimbs'] = None; D['guts'] = None; D['expr'] = 'shock'
    # ---- bottom half ----
    B = grp(name + '_bot'); D['B'] = B
    bb = grp(name + '_bbody', (0, -HALF_YC, 0), parent=B); D['bbody'] = bb
    _o(name + '_bmesh', _split_body(False), BODY, parent=bb, smooth=True, ink=INKW['body'])
    _o(name + '_bcap', _cap_disc(False), MF, loc=(0, HALF_YC + 0.004, 0), parent=bb, smooth=True, ink=0.004)
    _o(name + '_bcap2', _ell(1.0, (0.08, 0.012, 0.055)), MI, loc=(0, HALF_YC + 0.016, 0.01), parent=bb, smooth=True, ink=0)
    _o(name + '_bspine', g_sphere(0.026, 10, 8), MB, loc=(0, HALF_YC + 0.02, -0.11), parent=bb, smooth=True, ink=0.003)
    shoe = g_sphere(1.0, 14, 8)
    for v in shoe.verts: v.co = Vector((v.co.x * 0.036, v.co.y * 0.03 + 0.024, v.co.z * 0.06 + 0.022))
    D['shoes'] = [_o(f'{name}_sh{s}', shoe.copy(), mat_soft(cfg.get('shoes', P['LINE']), 0.1), parent=B, smooth=True, ink=0) for s in (0, 1)]
    shoe.free(); D['blimbs'] = None
    D['MG'] = MG
    return D
def _tube_obj(D, key, parent, segs, r, M):
    if D.get(key): bpy.data.objects.remove(D[key], do_unlink=True); D[key] = None
    if not segs: return
    bm = bmesh.new()
    for pts, rr in segs:
        t_ = g_tube(pts, rr, 8); me = bpy.data.meshes.new('tmp'); t_.to_mesh(me); t_.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    D[key] = _o(D['name'] + '_' + key, bm, M, parent=parent, smooth=True, ink=0.003 if key == 'guts' else 0)
def _place_g(G, o, k):
    G.location = tuple(o['pos']); G.rotation_mode = 'YXZ'
    G.rotation_euler = (math.radians(o.get('pitch', 0)), math.radians(o.get('yaw', 0)), math.radians(o.get('roll', 0))); G.scale = (k, k, k)
def _vis(G, v):
    for o_ in [G] + list(G.children_recursive): o_.hide_render = not v
def pose_halves(D, k, top=None, bot=None, t=0.0):
    P = C3
    _vis(D['T'], bool(top)); _vis(D['B'], bool(bot))
    if top:
        _place_g(D['T'], top, k)
        ex = top.get('expr', 'shock')
        if ex != D['expr']: D['head'].data.materials[0] = mat_head('camper', ex); D['expr'] = ex
        D['head'].rotation_mode = 'YXZ'; D['head'].rotation_euler = tuple(math.radians(v) for v in top.get('head', (0, 0, 0)))
        segs = []
        hs = top.get('hands') or ((-0.32, 0.25, 0.12), (0.32, 0.25, 0.12))
        for i, s in enumerate((-1, 1)):
            ys = P['BH'] - 0.12; ax, _ = _body_half(ys); S_ = Vector((s * (ax - 0.006), ys - HALF_YC, -0.01)); T_ = Vector(hs[i])
            K_ = _ik(S_, T_, P['ARM'] * 2.1, Vector((s * 1.0, -0.3, -0.5)))
            segs.append((_noodle(S_, K_, T_), P['ARM'])); D['thands'][i].location = tuple(T_)
        _tube_obj(D, 'tlimbs', D['T'], segs, P['ARM'], limb_mat())
        g = top.get('guts', 0.0)
        if g > 0.01:
            gs = []
            for j in range(3):   # loops of intestine spilling out of the cut and along the floor (top-local -y, then out along +/-x/z)
                L = 0.12 + 0.75 * g * (1.0 - 0.22 * j); n = 22; pts = []
                for i in range(n):
                    u = i / (n - 1); d = u * L
                    x = 0.05 * (j - 1) + 0.04 * math.sin(u * 9 + j * 2) + d * 0.18 * (j - 1)
                    z = 0.03 * math.cos(u * 7 + j) + d * (0.15 if j == 1 else -0.1)
                    pts.append((x, -d - 0.005, z))
                gs.append((pts, 0.022 - 0.003 * j))
            _tube_obj(D, 'guts', D['T'], gs, 0.02, D['MG'])
        elif D.get('guts'): bpy.data.objects.remove(D['guts'], do_unlink=True); D['guts'] = None
    if bot:
        _place_g(D['B'], bot, k)
        run = bot.get('run', 0.0); ph = bot.get('ph', 0.0); sp = bot.get('splay', 0.0); segs = []
        for i, s in enumerate((-1, 1)):
            H_ = Vector((s * 0.07, 0.05 - HALF_YC, 0)); ph2 = ph + (0 if i == 0 else math.pi)
            fz = 0.26 * run * math.sin(ph2); fy = 0.09 * run * max(0.0, math.cos(ph2))
            F_ = Vector((s * 0.09, -P['LEG'] - HALF_YC + 0.035 + fy, fz))
            if sp > 0: F_ = F_.lerp(Vector((s * (0.25 + 0.1 * i), -0.55 - HALF_YC, 0.35 + 0.1 * i)), sp)
            if bot.get('feet'): F_ = Vector(bot['feet'][i])
            K_ = _ik(H_, F_, P['LEG'] * 1.03, Vector((0, 0, 1)))
            segs.append((_noodle(H_, K_, F_), P['LIMB'])); D['shoes'][i].location = tuple(F_ - Vector((0, 0.035, 0)))
        _tube_obj(D, 'blimbs', D['B'], segs, P['LIMB'], limb_mat())

# Cast design sheet: full lineup + one close-up per character (bedroom/office backdrop, soft 3-point light).
def B(p): return Vector((p[0], -p[2], p[1]))
obj('floor', g_plane(30, 30), mat_toon('#3a3550', 0.8, 0.1), rot=(-P2, 0, 0), ink=0)
obj('wall', g_plane(30, 8), mat_toon('#2a3558', 0.9, 0.05), loc=(0, 4, -3), ink=0)
for x in (-3, -1, 1, 3): obj('star', g_sphere(0.06, 8, 6), mat_emit('#ffffff', 1.5), loc=(x, 3.2 + 0.3 * (x % 2), -2.95), ink=0)
W.node_tree.nodes['Background'].inputs[0].default_value = hexc('#1a2440'); W.node_tree.nodes['Background'].inputs[1].default_value = 0.5
def light(kind, loc, rot, e, col, size=1.0):
    d = bpy.data.lights.new(kind, kind); d.energy = e; d.color = hexc(col)[:3]
    if kind == 'SUN': d.angle = 0.2
    else: d.shape = 'DISK'; d.size = size
    o = bpy.data.objects.new(kind, d); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
light('SUN', (0, 0, 10), (math.radians(50), 0, math.radians(-35)), 1.6, '#c8d4ff')
light('AREA', (-4, 3, 3), (math.radians(60), 0, math.radians(-125)), 400, '#6fa8ff', 4)
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.angle = math.radians(40)
tgt = bpy.data.objects.new('tgt', None); S.collection.objects.link(tgt)
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
import json
CAST = json.load(open(os.path.join(C3_TEX, '..', 'cast.json')))['chars']
ch = {k: Char3D(dict(v, name=k), k) for k, v in CAST.items()}

c = ch['camper']; k = 0.81; c.root.scale = (k, k, k); c.place(-0.9, 0, 0, 20)
c.pose(card_pose(dict(expr='shock', L='hang', R='hang'), 0.5, 3))
HV = make_halves(CAST['camper'])
pose_halves(HV, k, top=dict(pos=(0.35, 0.05 + 0.0, 0.3), yaw=10, pitch=-80, expr='shock', guts=0.8, hands=((-0.3, 0.4, 0.2), (0.35, 0.3, 0.1)), head=(20, 0, 0)),
            bot=dict(pos=(0.9, k * (C3['LEG'] + HALF_YC), -0.2), yaw=-30, run=1.0, ph=0.8))
for i, (cp, tp) in enumerate((((0.0, 1.0, 3.2), (0.0, 0.5, 0)), ((0.6, 0.9, 1.6), (0.5, 0.3, 0.1)))):
    S.render.resolution_x, S.render.resolution_y = 960, 960; cam.location = B(cp); tgt.location = B(tp)
    S.render.filepath = os.path.join(OUT, f'h{i}.jpg'); bpy.ops.render.render(write_still=True)
print('SHEETDONE')
