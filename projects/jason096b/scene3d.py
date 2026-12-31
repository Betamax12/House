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


# Blender stage, part 2: reusable props (rooms, lamps, desks, shelves, books, rounded boxes, a cartoon car).
DARKW = mat_toon('#2a1d16')
def sign_mat(name, lines, bg, fg, w=1024, h=320, border='#f0c75a'):
    # signs are generated by the exporter (tex/<name>.png); fall back to a solid colour
    p = os.path.join(DATA, 'tex', name + '.png')
    return mat_tex(name, unlit=True) if os.path.exists(p) else mat_toon(bg)
def room(parent, w, d, h, wallmat, floormat, ceilcol='#3a2a2a', ink_trim='#e0b04a'):
    obj('fl', g_plane(w, d), floormat, (0, 0, 0), (-P2, 0, 0), parent, ink=0)
    obj('wb', g_plane(w, h), wallmat, (0, h / 2, -d / 2), (0, 0, 0), parent, ink=0)
    obj('wl', g_plane(d, h), wallmat, (-w / 2, h / 2, 0), (0, P2, 0), parent, ink=0)
    obj('wr', g_plane(d, h), wallmat, (w / 2, h / 2, 0), (0, -P2, 0), parent, ink=0)
    obj('NOCEIL', g_plane(w, d), mat_toon(ceilcol), (0, h, 0), (P2, 0, 0), parent, ink=0)
    obj('bb', g_box(w, 0.18, 0.06), mat_toon(ink_trim), (0, 0.09, -d / 2 + 0.03), parent=parent, ink=0.006)
def lamp(parent, x, y, z, energy=80, col=(1.0, 0.88, 0.7), r=0.3):
    L = bpy.data.lights.new('pl', 'POINT'); L.energy = energy; L.color = col; L.shadow_soft_size = r
    lo = bpy.data.objects.new('pl', L); S.collection.objects.link(lo); lo.parent = parent; lo.location = (x, y, z); return lo
def desk(parent, x, z, col='#8a5a34', w=1.0, d=0.6, h=0.72):
    g = grp('desk', (x, 0, z), parent=parent); obj('top', g_box(w, 0.05, d), mat_toon(col), (0, h, 0), parent=g, ink=0.008)
    for sx in (-1, 1):
        for sz in (-1, 1): obj('leg', g_box(0.05, h, 0.05), mat_toon('#4a3020'), (sx * (w / 2 - 0.05), h / 2, sz * (d / 2 - 0.05)), parent=g, ink=0.004)
    return g
def books(parent, x, y, z, n=8, w=0.9):
    cols = ['#b8282b', '#2a4f9c', '#2fa35a', '#e0b04a', '#8a3fd1', '#c98a3a', '#1f6f73']
    for i in range(n): hgt = 0.22 + (i * 37 % 9) / 60; obj('bk', g_box(w / n * 0.9, hgt, 0.18), mat_toon(cols[i % len(cols)]), (x - w / 2 + (i + 0.5) * w / n, y + hgt / 2, z), parent=parent, ink=0.004)
def shelf(parent, x, z, ry=0.0, rows=4, w=1.4):
    g = grp('shelf', (x, 0, z), (0, ry, 0), parent); obj('frame', g_box(w, 2.2, 0.32), mat_toon('#5a3420'), (0, 1.1, -0.04), parent=g, ink=0.01)
    for r in range(rows): obj('board', g_box(w - 0.08, 0.04, 0.3), mat_toon('#8a5a34'), (0, 0.3 + r * 0.5, 0.0), parent=g, ink=0); books(g, 0, 0.32 + r * 0.5, 0.02, 7 + r, w - 0.2)
    return g

# ---- rounded / tapered boxes for the car and props ----
def g_rbox(w, h, d, r=0.05, seg=3, top_x=1.0, top_z=1.0, top_dz=0.0):
    bm = g_box(w, h, d)
    for v in bm.verts:
        if v.co.y > 0: v.co.x *= top_x; v.co.z = v.co.z * top_z + top_dz
    if r > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
    return bm
def tire(parent, loc, R_=0.34, white=True):
    w = grp('wheel', loc, parent=parent)
    obj('tyre', g_torus(R_ - 0.1, 0.11, 28, 10), mat_toon('#1a1418', 0.8), (0, 0, 0), (0, P2, 0), w, ink=0.008, smooth=True)
    if white: obj('ww', g_torus(R_ - 0.13, 0.035, 28, 6), mat_toon('#f6f3ee'), (0.075, 0, 0), (0, P2, 0), w, ink=0)
    obj('hub', g_cyl(R_ - 0.17, R_ - 0.17, 0.16, 20), mat_toon('#e8edf2', 0.15, 0.95), (0, 0, 0), (0, 0, P2), w, ink=0.004)
    obj('hubs', g_box(0.18, 0.04, 0.03), mat_toon('#d8282f'), (0.085, 0, 0), parent=w, ink=0)   # makes the spin visible
    return w
def make_car(parent, body='#3fc1c9', roof='#f6efe0', loc=(0, 0, 0), ry=0.0):
    car = grp('car', loc, (0, ry, 0), parent)
    B_ = mat_toon(body, 0.28, 0.55); RF = mat_toon(roof, 0.3, 0.4); CH = mat_toon('#eef3f8', 0.12, 0.95); GL = mat_toon('#9fd6f5', 0.08, 0.6, '#9fd6f5', 0.25)
    obj('body', g_rbox(1.9, 0.55, 4.7, 0.16, 4), B_, (0, 0.6, 0), parent=car, ink=0.016)
    obj('belt', g_rbox(1.94, 0.06, 4.5, 0.02, 2), CH, (0, 0.74, 0), parent=car, ink=0)
    obj('cabin', g_rbox(1.66, 0.5, 2.2, 0.08, 3, 0.9, 0.72), GL, (0, 1.1, -0.25), parent=car, ink=0.012)
    obj('roof', g_rbox(1.56, 0.08, 1.72, 0.04, 2), RF, (0, 1.37, -0.25), parent=car, ink=0.01)
    for sx in (-1, 1):
        obj('pillar', g_box(0.06, 0.48, 0.1), RF, (sx * 0.74, 1.1, -0.27), (0.0, 0, 0), car, ink=0.004)
        obj('fin', g_rbox(0.16, 0.34, 1.2, 0.05, 2, 0.6, 0.6, -0.25), B_, (sx * 0.84, 0.92, -1.75), parent=car, ink=0.008)
        obj('tail', g_sphere(0.07, 10, 8), mat_emit('#ff3a3a', 4), (sx * 0.84, 0.95, -2.37), parent=car, ink=0.003)
        obj('hlr', g_torus(0.11, 0.025, 20, 6), CH, (sx * 0.66, 0.7, 2.36), parent=car, ink=0)
        obj('hl', g_sphere(0.1, 12, 10), mat_emit('#fff6c8', 3), (sx * 0.66, 0.7, 2.33), parent=car, ink=0.003)
        obj('stripe', g_box(0.02, 0.1, 2.6), CH, (sx * 0.96, 0.55, 0.2), parent=car, ink=0)
    for z in (2.42, -2.42): obj('bump', g_rbox(2.0, 0.16, 0.16, 0.06, 3), CH, (0, 0.4, z), parent=car, ink=0.006)
    obj('grille', g_box(1.1, 0.22, 0.04), mat_toon('#2a2a30'), (0, 0.58, 2.36), parent=car, ink=0.004)
    for i in range(5): obj('gbar', g_box(1.08, 0.025, 0.03), CH, (0, 0.5 + i * 0.04, 2.38), parent=car, ink=0)
    obj('orn', g_cone(0.04, 0.16, 8), CH, (0, 0.92, 2.15), (P2 * 0.9, 0, 0), car, ink=0.002)
    obj('ant', g_cyl(0.006, 0.006, 0.8, 4), CH, (0.8, 1.2, 1.2), (0.25, 0, 0), car, ink=0)
    wheels = [tire(car, (sx * 0.86, 0.34, z)) for sx in (-1, 1) for z in (1.45, -1.45)]
    return car, wheels


# Blender stage, part 3: 3D FX pool (coins, bills, smoke puffs, sweat drops, shock rings, sparks, a fly). Hidden until a shot uses them.
FXG = grp('FXG')
COINM = [mat_toon('#d9a32e', 0.3, 0.6), mat_tex('coin', rough=0.3)]
COINS = []
for i in range(64):
    o = obj('coin', g_cyl(0.065, 0.065, 0.014, 22), COINM, parent=FXG, ink=0.004, share='coin')
    COINS.append({'o': o, 'r': [R() for _ in range(5)]})
# put the $ texture on the coin caps only (faces whose normal points along the axis)
me = MESHES['coin']
for p in me.polygons: p.material_index = 1 if abs(p.normal.y) > 0.9 else 0
BILLS = [{'o': obj('bill', g_plane(0.2, 0.094), mat_tex('bill'), parent=FXG, ink=0, share='bill'), 'r': [R() for _ in range(4)]} for i in range(12)]
PUFFS = []
for i in range(26):
    m = mat_fade('#f1eadf'); o = obj('puff', g_sphere(1.0, 14, 10), m, parent=FXG, ink=0.0, smooth=True, shadow=False); PUFFS.append({'o': o, 'm': m, 'r': [R(), R(), R()]})
SMOKE, SLAMP, CRASHP = PUFFS[:6], PUFFS[6:14], PUFFS[14:26]
SW = mat_toon('#8fd4ff', 0.15, 0.7)
SWEAT = []
for i in range(2):
    g = grp('drop', parent=FXG); obj('dr', g_sphere(0.03, 12, 10), SW, parent=g, ink=0.004, smooth=True); obj('dc', g_cone(0.029, 0.06, 12), SW, (0, 0.04, 0), parent=g, ink=0.004); SWEAT.append(g)
RINGS = []
for i in range(4):
    m = mat_fade('#7af0ff', emit=True); RINGS.append({'o': obj('ring', g_torus(1.0, 0.06, 40, 8, math.pi * 0.9), m, parent=FXG, ink=0, shadow=False), 'm': m})
TAG = grp('TAG', parent=FXG)
obj('tagp', g_plane(0.3, 0.13), mat_tex('tag', alpha=True, unlit=True), (-0.15, 0, 0), parent=TAG, ink=0)
obj('tags', g_cyl(0.003, 0.003, 0.12, 4), DARKW, (0.02, 0.05, 0), (0, 0, 1.0), TAG, ink=0)
BANG = grp('BANG', parent=FXG); BM = mat_toon('#ffd84a', 0.4)
obj('bang1', g_cyl(0.07, 0.035, 0.32, 14), BM, (0, 0.2, 0), parent=BANG, ink=0.01); obj('bang2', g_sphere(0.05, 12, 10), BM, (0, -0.04, 0), parent=BANG, ink=0.01, smooth=True)
AMB = [{'o': obj('spark', g_octa(1.0), mat_emit('#fff6c8', 5), parent=FXG, ink=0, share='spark', shadow=False), 'p': ((R() - 0.5) * 5, 1.6 + R() * 3, -4 + R() * 5), 'k': R() * 6} for i in range(14)]
FLY = grp('FLY', parent=FXG); obj('flyb', g_sphere(0.018, 10, 8), mat_toon('#1a1418'), parent=FLY, ink=0.003)
WM = mat_fade('#e8f4ff'); set_alpha(WM, 0.8)
WINGS = [obj('wing', g_plane(0.03, 0.018), WM, (s * 0.016, 0.01, 0), parent=FLY, ink=0, shadow=False) for s in (-1, 1)]

# ---------------- key light ----------------
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(sun)
sun.data.energy = 2.2; sun.data.color = (1.0, 0.95, 0.88); sun.data.angle = math.radians(12); sun.rotation_euler = (math.radians(38), 0, math.radians(-35))
fill = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'AREA')); S.collection.objects.link(fill)
fill.data.energy = 350; fill.data.size = 6; fill.data.color = (0.85, 0.9, 1.0); fill.location = (0, -9, 4); fill.rotation_euler = (math.radians(70), 0, 0)

# Jason vs Siren Head sets (passed to blender/build.py with --sets).
# Set X offsets: reel -120, stage 0, shower block ('house') 120, lake 360, camp 600.

SETS = {}; SET_X = {}; SET_LOOK = {}; ANIM = {}; SPOT = []
RNG = random.Random(1942)


# ---------- helpers ----------
def lathe(prof, seg=32, caps=True):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); rings = []
    for r, y in prof: rings.append([bm.verts.new((math.cos(j / seg * 2 * math.pi) * r, y, -math.sin(j / seg * 2 * math.pi) * r)) for j in range(seg)])
    n = len(prof)
    for i in range(n - 1):
        for j in range(seg):
            f = bm.faces.new([rings[i][j], rings[i][(j + 1) % seg], rings[i + 1][(j + 1) % seg], rings[i + 1][j]])
            for l, (a, b) in zip(f.loops, [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]): l[uv].uv = (a / seg, b / (n - 1))
    for ring, rev in ((rings[0], True), (rings[-1], False)) if caps else ():
        if ring[0].co.xz.length > 1e-4: bm.faces.new(list(reversed(ring)) if rev else ring)
    return bm
def beams(segs, r=0.08, seg=4):
    bm = bmesh.new()
    for p0, p1 in segs:
        a, b = Vector(p0), Vector(p1); d = (b - a).normalized()
        up = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0)); n1 = d.cross(up).normalized(); n2 = d.cross(n1)
        R_ = [[bm.verts.new(p + (n1 * math.cos(j / seg * 6.283 + 0.785) + n2 * math.sin(j / seg * 6.283 + 0.785)) * r) for j in range(seg)] for p in (a, b)]
        for j in range(seg): bm.faces.new([R_[0][j], R_[1][j], R_[1][(j + 1) % seg], R_[0][(j + 1) % seg]])
        bm.faces.new(list(reversed(R_[0]))); bm.faces.new(R_[1])
    return bm
def g_star(r=0.12, ri=0.05, t=0.03):
    bm = bmesh.new(); pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else ri; pts.append((math.cos(a) * rr, math.sin(a) * rr))
    F = [bm.verts.new((x, y, t / 2)) for x, y in pts]; Bk = [bm.verts.new((x, y, -t / 2)) for x, y in pts]
    cf = bm.verts.new((0, 0, t / 2)); cb = bm.verts.new((0, 0, -t / 2))
    for k in range(10):
        j = (k + 1) % 10; bm.faces.new([cf, F[k], F[j]]); bm.faces.new([cb, Bk[j], Bk[k]]); bm.faces.new([F[k], Bk[k], Bk[j], F[j]])
    return bm
def flat(name, w, h, loc, tex, parent, ry=0.0, ink=0.003, alpha=False):
    return obj(name, g_plane(w, h), mat_tex(tex, alpha=alpha, unlit=True), loc, (-P2, 0, ry), parent, ink=ink, shadow=False)
def M_smooth(x): x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10)
def M_back(t, s=1.7): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def lerp(a, b, t): return a + (b - a) * t
def pop(o, u, base=1.0):
    s_ = max(0.001, base * u); o.scale = (s_, s_, s_)
def puff_burst(pool, c, u, size=0.25, spread=0.6):
    for k, p in enumerate(pool):
        o = p['o']
        if u < 0 or u >= 1: o.hide_render = True; continue
        o.hide_render = False; a_ = k * 2.39; r0 = p['r']
        o.location = (c[0] + math.cos(a_) * spread * u * (0.6 + r0[0] * 0.6), c[1] + 0.2 * u + (r0[1] - 0.5) * spread * u, c[2] + math.sin(a_) * spread * 0.5 * u)
        s_ = size * (0.4 + 1.2 * u) * (0.7 + 0.6 * r0[2]); o.scale = (s_, s_, s_); set_alpha(p['m'], 0.85 * (1 - u))
def spot(parent, loc, rot, energy=400, col=(1, 1, 1), size=0.6, blend=0.3):
    L = bpy.data.lights.new('sp', 'SPOT'); L.energy = energy; L.color = col; L.spot_size = size; L.spot_blend = blend; L.shadow_soft_size = 0.05
    lo = bpy.data.objects.new('sp', L); S.collection.objects.link(lo); lo.parent = parent; lo.location = loc; lo.rotation_euler = rot; SPOT.append(lo); return lo

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def show(o, v):
    o.hide_render = not v
    for c in o.children_recursive: c.hide_render = not v

# ---------- shared builders ----------
def sign(parent, name, tex, w, h, loc, rot=(0, 0, 0), frame='#2b2a33'):
    G = grp(name, loc, rot, parent)
    obj(name + 'f', g_box(w + 0.05, h + 0.05, 0.03), mat_toon(frame), (0, 0, -0.02), parent=G, ink=0.004)
    obj(name + 'p', g_plane(w, h), mat_tex(tex, unlit=True), (0, 0, 0.0), parent=G, ink=0)
    return G
def clock3d(parent, loc, r, tex, ring='#2b2a33', hand='#2b2a33', mhand='#d23a32', sec=False):
    G = grp('clk', loc, parent=parent)
    obj('clkr', g_torus(r, 0.03 + r * 0.03, 40, 8), mat_toon(ring, 0.3, 0.6), (0, 0, 0.0), parent=G, ink=0.004)
    obj('clkf', g_circle(r, 40), mat_tex(tex, unlit=True), (0, 0, 0.005), parent=G, ink=0)
    HR = grp('hr', (0, 0, 0.02), parent=G); obj('hrh', g_box(r * 0.1, r * 0.55, 0.012), mat_toon(hand), (0, r * 0.24, 0), parent=HR, ink=0.002)
    MN = grp('mn', (0, 0, 0.034), parent=G); obj('mnh', g_box(r * 0.065, r * 0.82, 0.012), mat_toon(mhand), (0, r * 0.37, 0), parent=MN, ink=0.002)
    obj('clkc', g_cyl(r * 0.07, r * 0.07, 0.05, 16), mat_toon(ring), (0, 0, 0.04), (P2, 0, 0), G, ink=0.002)
    SC = None
    if sec: SC = grp('sc', (0, 0, 0.045), parent=G); obj('sch', g_box(r * 0.025, r * 0.9, 0.008), mat_toon('#d23a32'), (0, r * 0.35, 0), parent=SC, ink=0)
    return {'g': G, 'hr': HR, 'mn': MN, 'sc': SC}
def set_clock(C_, mins, secs=None):
    C_['mn'].rotation_euler = (0, 0, -mins / 60.0 * 2 * math.pi); C_['hr'].rotation_euler = (0, 0, -mins / 720.0 * 2 * math.pi)
    if C_['sc'] is not None and secs is not None: C_['sc'].rotation_euler = (0, 0, -secs / 60.0 * 2 * math.pi)
def puff_pool(parent, n=6, col='#f6f3ee'):
    out = []
    for k in range(n):
        m = mat_fade(col); o = obj('stm', g_sphere(1.0, 12, 8), m, parent=parent, ink=0, smooth=True, shadow=False); o.hide_render = True; out.append({'o': o, 'm': m})
    return out
def run_steam(pool, c, f, on=True, drift=(0.0, 0.0), size=0.09, rise=0.7, a=0.55, sp=0.02):
    for k, p in enumerate(pool):
        o = p['o']
        if not on: o.hide_render = True; continue
        ph = ((f * sp) + k / len(pool)) % 1.0; o.hide_render = False
        o.location = (c[0] + drift[0] * ph + 0.05 * math.sin(f * 0.1 + k), c[1] + rise * ph, c[2] + drift[1] * ph)
        s_ = size * (0.5 + 1.5 * ph); o.scale = (s_, s_, s_); set_alpha(p['m'], a * (1 - ph))
def spark_pool(parent, n=10, col='#fff6c8', s=4):
    return [obj('spk', g_octa(1.0), mat_emit(col, s), parent=parent, ink=0, share='spk' + col, shadow=False) for _ in range(n)]
def run_sparks(pool, c, f, on, rad=0.35, size=0.02, sp=0.05):
    for k, o in enumerate(pool):
        if not on: o.hide_render = True; continue
        o.hide_render = False; ph = ((f * sp) + k / len(pool)) % 1.0; a_ = k * 2.39 + f * 0.04
        o.location = (c[0] + math.cos(a_) * rad * (0.4 + ph), c[1] + 0.3 * ph + 0.1 * math.sin(k), c[2] + math.sin(a_) * rad * 0.5)
        s_ = size * math.sin(math.pi * ph) + 0.001; o.scale = (s_, s_, s_); o.rotation_euler = (f * 0.2, k, f * 0.1)
def heart3d(parent, col='#e8506a', s=1.0, name='hrt'):
    G = grp(name, parent=parent); m = mat_toon(col, 0.35, 0.3, col, 0.2)
    for sx in (-1, 1): obj('hl', g_sphere(0.05 * s, 12, 10), m, (sx * 0.035 * s, 0.02 * s, 0), parent=G, ink=0.003, smooth=True, share='hl' + col)
    obj('ht', g_cone(0.07 * s, 0.09 * s, 12), m, (0, -0.045 * s, 0), (math.pi, 0, 0), G, ink=0.003, share='ht' + col)
    return G
def piggy3d(parent, loc, s=1.0, name='pig'):
    G = grp(name, loc, parent=parent); m = mat_toon('#f2a7b8', 0.4, 0.3)
    o = obj('pb', g_sphere(1.0, 18, 12), m, (0, 0.16 * s, 0), parent=G, ink=0.006, smooth=True); o.scale = (0.2 * s, 0.15 * s, 0.14 * s)
    obj('pn', g_cyl(0.05 * s, 0.05 * s, 0.05 * s, 14), mat_toon('#e88aa0'), (0.2 * s, 0.17 * s, 0), (0, 0, P2), G, ink=0.003)
    for sx in (-1, 1):
        for sz in (-1, 1): obj('pl', g_cyl(0.03 * s, 0.03 * s, 0.07 * s, 10), m, (sx * 0.1 * s, 0.035 * s, sz * 0.07 * s), parent=G, ink=0.003, share='pl%d' % int(s * 10))
    for sz in (-1, 1): obj('pe', g_cone(0.04 * s, 0.06 * s, 8), mat_toon('#e88aa0'), (0.12 * s, 0.3 * s, sz * 0.06 * s), parent=G, ink=0.003, share='pe%d' % int(s * 10))
    for sz in (-1, 1): obj('pey', g_sphere(0.014 * s, 8, 6), mat_toon('#2b1f1c'), (0.17 * s, 0.22 * s, sz * 0.05 * s), parent=G, ink=0, share='pey%d' % int(s * 10))
    obj('pslot', g_box(0.1 * s, 0.01 * s, 0.02 * s), mat_toon('#2b1f1c'), (0, 0.31 * s, 0), parent=G, ink=0)
    return G
def bus3d(parent, name='bus'):
    G = grp(name, parent=parent)
    obj('bb', g_rbox(2.2, 1.15, 0.85, 0.08, 2), mat_toon('#e8b83a'), (0, 0.72, 0), parent=G, ink=0.008)
    obj('bside', g_plane(2.12, 1.0), mat_tex('busside', unlit=False), (0, 0.72, 0.43), parent=G, ink=0)
    obj('broof', g_rbox(2.0, 0.08, 0.75, 0.03, 2), mat_toon('#f6f1e6'), (0, 1.33, 0), parent=G, ink=0.004)
    obj('bwind', g_box(0.02, 0.5, 0.7), mat_toon('#9fd0e8', 0.1, 0.6), (-1.1, 0.95, 0), parent=G, ink=0.003)
    for sx in (-1, 1): obj('blite', g_sphere(0.05, 10, 8), mat_emit('#fff3a0', 3), (-1.1, 0.4, sx * 0.3), parent=G, ink=0, share='blite')
    W_ = []
    for x_ in (-0.7, 0.7):
        w = grp('bwh', (x_, 0.2, 0.43), parent=G); W_.append(w)
        obj('bt', g_cyl(0.19, 0.19, 0.12, 18), mat_toon('#1a1418', 0.8), (0, 0, 0), (P2, 0, 0), w, ink=0.004, share='btire')
        obj('bh', g_box(0.22, 0.04, 0.13), mat_toon('#c3cad3'), (0, 0, 0.0), parent=w, ink=0, share='bhub')
    return {'g': G, 'w': W_}
def run_bus(B_, x, f):
    B_['g'].location = (x, 0.0 + 0.008 * math.sin(f * 0.9), -3.0)
    for w in B_['w']: w.rotation_euler = (0, 0, x / 0.19)

# Slender Man's tentacles: chains of tapered black segments, posed every frame (Y-up, under ROOT).
# make_tents(name, n=4, segs=12) -> list ; pose_tents(T, base, yaw, spread, t, reach=None, rw=0.0)
#   base: (x,y,z) shoulder-blade point; yaw: character yaw (deg, 0 = facing +z); spread 0 hidden .. 1 fully out;
#   reach: optional (x,y,z) world target that the first two tips curl to (grab), rw = 0..1 blend toward it.
def make_tents(name='tent', n=4, segs=18):
    M = mat_toon('#141418', 0.8, 0.04); T = []
    for i in range(n):
        chain = []
        for k in range(segs):
            r0 = 0.05 * (1 - k / segs) + 0.012; r1 = 0.05 * (1 - (k + 1) / segs) + 0.012
            o = obj(f'{name}{i}_{k}', g_cyl(r1, r0, 1.0, 10), M, ink=0, smooth=True); o.hide_render = True; chain.append(o)
        T.append(chain)
    return T

def pose_tents(T, base, yaw, spread, t, reach=None, rw=0.0):
    vis = spread > 0.02
    for i, chain in enumerate(T):
        for o in chain: o.hide_render = not vis
        if not vis: continue
        n = len(T); a = math.radians(-70 + 140 * i / max(1, n - 1))           # fan out behind the back
        ya = math.radians(yaw); L = 1.5 * spread
        side = Vector((math.cos(ya), 0, -math.sin(ya))); back = Vector((-math.sin(ya), 0, -math.cos(ya)))
        d0 = (back * 0.55 + side * math.sin(a) * 0.9 + Vector((0, 0.75 - 0.25 * abs(math.sin(a)), 0))).normalized()
        perp = side.cross(d0).normalized() if abs(side.dot(d0)) < 0.99 else Vector((0, 1, 0))
        B = Vector(base); pts = []
        segs = len(chain)
        for k in range(segs + 1):
            s = k / segs
            w = 0.16 * s * math.sin(t * 2.6 + s * 5.0 + i * 1.7)
            w2 = 0.12 * s * math.cos(t * 2.1 + s * 4.0 + i * 2.3)
            p = B + d0 * (L * s) + side * w + perp * w2 + Vector((0, 0.35 * L * s * s, 0))
            if reach is not None and i in (1, 2) and rw > 0:
                q = B.lerp(Vector(reach), s) + Vector((0, 0.25 * math.sin(math.pi * s), 0)) + side * (0.05 * (i - 1.5))
                p = p.lerp(q, rw * (0.3 + 0.7 * s))
            pts.append(p)
        for k, o in enumerate(chain):
            p0, p1 = pts[k], pts[k + 1]; v = p1 - p0; ln = max(v.length, 1e-4)
            o.location = (p0 + p1) / 2; o.rotation_mode = 'QUATERNION'
            o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(v.normalized()); o.scale = (1, ln * 1.25, 1)
# ================================================================== THE WHEEL STAGE ('stage': two card wheels + the VS split) ==================================================================
SET_X['stage'] = 0; SG = grp('set_stage', (0, 0, 0)); SETS['stage'] = SG
SET_LOOK['stage'] = ('#0a0a18', 0.35, 0.25, (0.7, 0.7, 1.0))
obj('gfloor', g_plane(14, 10), mat_toon('#14142a', 0.35, 0.5), (0, 0.001, 0), (-P2, 0, 0), SG, ink=0)
obj('gfloorR', g_plane(7, 10), mat_toon('#3a0d18', 0.35, 0.5), (-3.5, 0.003, 0), (-P2, 0, 0), SG, ink=0)
obj('gfloorB', g_plane(7, 10), mat_toon('#0d1f3e', 0.35, 0.5), (3.5, 0.003, 0), (-P2, 0, 0), SG, ink=0)
obj('gwall', g_box(14, 7, 0.2), mat_toon('#0c0c1c', 0.6, 0.1), (0, 3.5, -4.2), parent=SG, ink=0)
obj('gsplit', g_box(0.05, 7, 0.05), mat_emit('#ffffff', 2.0), (0, 3.5, -4.08), (0, 0, -0.18), SG, ink=0)
WHEELS = {}
obj('gvsbg', g_plane(14, 7.2), mat_tex('vsbg', unlit=True), (0, 3.5, -4.06), parent=SG, ink=0, shadow=False)
VSC = {}
for key, x_, k_, gl in (('R', -1.05, 'jason', 'glowR'), ('B', 1.05, 'scp096', 'glowB')):
    G = grp('gvsc' + key, (x_, 3.0, -3.85), parent=SG)
    obj('gvsg', g_plane(2.0, 2.6), mat_tex(gl, alpha=True, unlit=True), (0, 0, -0.04), parent=G, ink=0, shadow=False)
    obj('gvsc', g_plane(1.2, 1.68), mat_tex('card_' + k_, unlit=True), (0, 0, 0), parent=G, ink=0.006, shadow=False)
    VSC[key] = G
obj('glblR', g_plane(1.3, 0.38), mat_tex('lbl_hunt', alpha=True, unlit=True), (-1.05, 4.15, -3.8), parent=SG, ink=0, shadow=False)
obj('glblB', g_plane(1.3, 0.38), mat_tex('lbl_save', alpha=True, unlit=True), (1.05, 4.15, -3.8), parent=SG, ink=0, shadow=False)
VSM = grp('gvsm', (0, 2.2, -3.7), parent=SG)
obj('gvsmp', g_plane(0.9, 0.9), mat_tex('vs', alpha=True, unlit=True), (0, 0, 0), parent=VSM, ink=0, shadow=False)
VSB = grp('gvs', (0, 1.25, 0.2), parent=SG)
obj('gvsp', g_plane(0.9, 0.9), mat_tex('vs', alpha=True, unlit=True), (0, 0, 0), parent=VSB, ink=0, shadow=False)
PLATF = []
for x_, col in ((-1.6, '#ff3b3b'), (1.6, '#3fa8ff')):
    obj('gplat', g_cyl(0.85, 0.9, 0.12, 40), mat_toon('#1a1a26', 0.3, 0.5), (x_, 0.06, -0.6), parent=SG, ink=0.006)
    PLATF.append(obj('gplring', g_torus(0.87, 0.03, 48, 6), mat_emit(col, 2.5), (x_, 0.12, -0.6), (P2, 0, 0), SG, ink=0))
STAGEL = [lamp(SG, -2.2, 2.6, 0.8, 260, (1.0, 0.25, 0.25), 0.6), lamp(SG, 2.2, 2.6, 0.8, 260, (0.25, 0.55, 1.0), 0.6), lamp(SG, 0, 4.5, 2.5, 60, (0.8, 0.8, 1.0), 2.0)]
def anim_stage(f):
    fill.data.energy = 350
    vi = FXS.get('vsin', 1.0)
    for key, G in VSC.items():
        sg_ = -1 if key == 'R' else 1; G.location.x = sg_ * (1.05 + 5.0 * (1 - vi)); G.rotation_euler = (0, 0, math.radians(sg_ * -4 + 1.5 * math.sin(f * 0.05 + sg_)))
        p_ = 1.0 + 0.03 * math.sin(f * 0.11 + sg_); G.scale = (p_, p_, p_)
    VSM.rotation_euler = (0, 0, math.radians(6 * math.sin(f * 0.13))); m_ = max(0.001, vi) * (1 + 0.06 * math.sin(f * 0.25)); VSM.scale = (m_, m_, m_)
    v = FXS.get('vs', 0.0); show(VSB, v > 0.01); show(VSM, v <= 0.01); VSB.scale = (max(0.001, v),) * 3; VSB.rotation_euler = (0, 0, math.radians(8 * math.sin(f * 0.2)))
ANIM['stage'] = anim_stage

# ================================================================== THE REEL PICKER ('reel': two giant card wheels seen edge-on, top hunts / bottom saves) ==================================================================
SET_X['reel'] = -120; RG = grp('set_reel', (-120, 3.2, 0)); SETS['reel'] = RG
SET_LOOK['reel'] = ('#05060c', 0.2, 0.0, (0.7, 0.7, 1.0))
obj('rbg', g_plane(7.6, 13.5), mat_tex('reelbg', unlit=True), (0, 0, -2.2), parent=RG, ink=0, shadow=False)
RR, RN = 6.0, 36; RDA = 360.0 / RN
REELS = {}
def reel(key, cy, sgn, col, kinds):
    W = grp('rwh' + key, (0, cy, 0), parent=RG); D_ = grp('rwd' + key, (0, 0, 0), parent=W)
    obj('rband', g_torus(RR, 0.72, 160, 10), mat_toon('#0b0b14', 0.5, 0.2), (0, 0, -0.12), (0, 0, 0), W, ink=0, shadow=False).scale = (1, 1, 0.08)
    for rr_ in (RR - 0.74, RR + 0.74): obj('rrim', g_torus(rr_, 0.035, 200, 6), mat_emit(col, 3.0), (0, 0, -0.02), parent=W, ink=0, shadow=False)
    for i in range(RN * 2):   # rim studs, turn with the wheel
        a = math.radians(i * RDA / 2); r_ = RR + 0.74 * sgn
        obj('rstud', g_sphere(0.04, 8, 6), mat_emit('#fff1c4', 4.0), (r_ * math.cos(a), r_ * math.sin(a), 0.02), parent=D_, ink=0, share='rstud' + key, shadow=False)
    cards = []
    for i in range(RN):
        a = math.radians(-sgn * 90 + i * RDA); k = kinds[i % len(kinds)]
        c = grp('rc' + key, (RR * math.cos(a), RR * math.sin(a), 0.0), (0, 0, a + sgn * math.pi / 2), D_)
        pl = [obj('rcp', g_plane(0.86, 1.2), mat_tex('card_' + k + sfx, unlit=True), (0, 0, 0), parent=c, ink=0.004 if not sfx else 0, shadow=False) for sfx in ('', '_b1', '_b2')]
        cards.append((c, pl, i))
    G = grp('rglow' + key, (0, cy - sgn * RR, 0.01), parent=RG)
    obj('rglw', g_plane(1.45, 1.8), mat_tex('glowR' if key == 'T' else 'glowB', alpha=True, unlit=True), (0, 0, -0.03), parent=G, ink=0, shadow=False)
    REELS[key] = {'d': D_, 'cards': cards, 'glow': G}
reel('T', 1.32 + RR, 1, '#ff3b3b', ['jason', 'rake', 'slender', 'scp173', 'momo', 'hatman'])
reel('B', -1.32 - RR, -1, '#3fa8ff', ['scp096', 'jeff', 'eyeless', 'ljack', 'toby', 'smiledog'])
obj('rlblT', g_plane(2.2, 0.65), mat_tex('lbl_hunt', alpha=True, unlit=True), (0, 2.62, 0.05), parent=RG, ink=0, shadow=False)
obj('rlblB', g_plane(2.2, 0.65), mat_tex('lbl_save', alpha=True, unlit=True), (0, -2.62, 0.05), parent=RG, ink=0, shadow=False)
RPT = []
for y_, rx, col in ((0.6, 0, '#ff3b3b'), (-0.6, math.pi, '#3fa8ff')):   # pointer triangles in the gap
    P_ = grp('rptr', (0, y_, 0.1), parent=RG)
    obj('rptrc', g_cone(0.13, 0.22, 3), mat_emit(col, 3.5), (0, 0, 0), (rx, 0, 0), P_, ink=0.003, shadow=False); RPT.append(P_)
REELL = [lamp(RG, 0, 0, 3.0, 120, (0.9, 0.9, 1.0), 2.0)]
def anim_reel(f):
    fill.data.energy = 0
    for key, R_ in REELS.items():
        ang = FXS.get('reel' + key, 0.0); spd = abs(FXS.get('reel' + key + 'v', 0.0))
        R_['d'].rotation_euler = (0, 0, math.radians(ang))
        lv = 2 if spd > 4.0 else 1 if spd > 1.0 else 0
        win = FXS.get('rwin' + key, 0.0); idx = int(round(-ang / RDA)) % RN
        for c, pl, i in R_['cards']:
            for j, o_ in enumerate(pl): o_.hide_render = j != lv
            on = win > 0 and i == idx; s_ = 1.0 + 0.32 * win * on; c.scale = (s_, s_, s_); c.location.z = 0.25 * win * on
        g = R_['glow']; show(g, win > 0.01); sw = max(0.001, win * (1 + 0.05 * math.sin(f * 0.3))); g.scale = (sw, sw, sw)
    for k_, P_ in enumerate(RPT): tk = FXS.get('reel' + 'TB'[k_] + 'v', 0.0); P_.rotation_euler = (0, 0, math.radians(min(25, abs(tk) * 6) * math.sin(f * 1.7)))
ANIM['reel'] = anim_reel

# ================================================================== THE SHOWER BLOCK ('house': x 120; room x -3..3, z -3..3, ceiling 3.0) ==================================================================
# Back wall z=-3: three shower stalls x -2.9..0.7 (you hide in stall 1, x -2.2) + sinks/mirror and the water PIPE (x 1.0..2.9, y 2.05).
# Left wall x=-3: a row of blue lockers (z -1.6..2.4). Right wall x=3: entry door z -0.5..0.5 (kicked in);
# breakable block panel z 1.0..2.2 (096 bursts through). Outside x > 3: night grass + pines.
SET_X['house'] = 120; HS = grp('set_house', (120, 0, 0)); SETS['house'] = HS
SET_LOOK['house'] = ('#05080e', 0.22, 0.10, (0.55, 0.7, 0.9))
CH = 3.0
TILE = mat_tex('tiles', rep=(3, 1.5)); FT = mat_tex('floortiles', rep=(4, 4))
obj('sfloor', g_plane(6.2, 6.4), FT, (0, 0.001, 0), (-P2, 0, 0), HS, ink=0)
obj('sdrain', g_cyl(0.12, 0.12, 0.01, 16), mat_toon('#1a1e20', 0.3, 0.6), (0.2, 0.004, 0.3), parent=HS, ink=0.003)
obj('swB', g_box(6.4, CH, 0.2), TILE, (0, CH / 2, -3.1), parent=HS, ink=0.004)
obj('swL', g_box(0.2, CH, 6.4), TILE, (-3.1, CH / 2, 0), parent=HS, ink=0.004)
obj('swF', g_box(6.4, CH, 0.2), TILE, (0, CH / 2, 3.1), parent=HS, ink=0.004)
for (z0, z1, y0, y1) in ((-3.2, -0.5, 0, CH), (0.5, 0.6, 0, CH), (2.8, 3.2, 0, CH), (-0.5, 0.5, 2.2, CH), (0.6, 2.8, 2.8, CH)):
    obj('swR', g_box(0.2, y1 - y0, z1 - z0), TILE, (3.1, (y0 + y1) / 2, (z0 + z1) / 2), parent=HS, ink=0.004)
obj('hceil', g_plane(6.4, 6.4), mat_toon('#3a423f', 0.9, 0.0), (0, CH, 0), (P2, 0, 0), HS, ink=0)
# breakable wall section z 0.6..2.8, y 0..2.8: 0.2 m bricks behind the tiles. 096 punches a RAGGED hole: bricks inside a noisy outline blow
# inward (centre first), bricks on the rim crack, tilt and sag, the rest stay put -> a torn, jagged opening, never a clean doorway.
BW_ = mat_tex('tiles', rep=(0.09, 0.1)); BRK_ = mat_toon('#8f8a80', 0.95, 0.0); RB_ = mat_toon('#4a3a30', 0.6, 0.3)
def _hole_r(yy, zz):   # <1 inside the ragged hole
    dy, dz = (yy - 1.25) / 1.3, (zz - 1.6) / 0.82; a_ = math.atan2(dy, dz)
    return math.hypot(dy, dz) / (1.0 + 0.16 * math.sin(3 * a_ + 0.7) + 0.1 * math.sin(7 * a_ + 2.1) + 0.06 * math.sin(13 * a_))
PANEL = []
for r_ in range(14):
    for c_ in range(11):
        yy, zz = 0.1 + r_ * 0.2, 0.7 + c_ * 0.2; hr = _hole_r(yy, zz)
        inside = hr < 1.0 or (yy < 0.25 and abs(zz - 1.6) < 0.75); rim = (not inside) and hr < 1.3
        m_ = BRK_ if (inside or rim) and (r_ * 7 + c_ * 3) % 4 == 0 else BW_
        PANEL.append((obj('hpanel', g_box(0.2, 0.2, 0.2), m_, (3.1, yy, zz), parent=HS, ink=0.003, share='hpanel' if m_ is BW_ else 'hpanelb'), (3.1, yy, zz), inside, rim, hr))
WINT = obj('swR', g_box(0.2, 2.8, 2.2), TILE, (3.1, 1.4, 1.7), parent=HS, ink=0.004)   # the wall; a ragged boolean hole is punched in it at the burst
def _cutter():
    bm = bmesh.new(); ring = []
    for k in range(72):
        a_ = 2 * math.pi * k / 72; rr = 1.0 + 0.16 * math.sin(3 * a_ + 0.7) + 0.1 * math.sin(7 * a_ + 2.1) + 0.06 * math.sin(13 * a_)
        ring.append((max(-0.3, 1.25 + 1.3 * rr * math.sin(a_)), 1.6 + 0.82 * rr * math.cos(a_)))
    A_ = [bm.verts.new((2.85, y, z)) for y, z in ring]; B_ = [bm.verts.new((3.35, y, z)) for y, z in ring]
    bm.faces.new(A_[::-1]); bm.faces.new(B_)
    for k in range(72): j = (k + 1) % 72; bm.faces.new((A_[k], A_[j], B_[j], B_[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
WCUT = obj('hcut', _cutter(), mat_toon('#000000'), parent=HS, ink=0); WCUT.hide_render = True; WCUT.hide_viewport = True
WMOD = WINT.modifiers.new('hole', 'BOOLEAN'); WMOD.operation = 'DIFFERENCE'; WMOD.object = WCUT; WMOD.solver = 'EXACT'
try: WINT.modifiers.move(len(WINT.modifiers) - 1, 0)
except Exception: pass
# bent rebar poking out of the torn rim
HOLE = grp('hhole', parent=HS)
for k_, (yy, zz, ln, ang) in enumerate(((2.45, 1.2, 0.45, 0.5), (2.5, 1.9, 0.4, -0.4), (1.3, 0.62, 0.38, 1.4), (1.0, 2.55, 0.42, -1.3), (2.1, 2.35, 0.35, -0.8), (0.5, 0.9, 0.3, 1.0))):
    obj('hrebar', g_cyl(0.012, 0.012, ln, 6), RB_, (3.02, yy, zz), (ang, 0, 0.4 * ((k_ % 3) - 1)), HOLE, ink=0.002)
HOLE.hide_render = True
CHUNK = [obj('fx_chunk', g_box(0.12, 0.09, 0.1), mat_toon(['#c9d6cc', '#8a8f88', '#bfccc2'][k % 3], 0.9, 0.0), parent=HS, ink=0.003, shadow=False) for k in range(20)]
for o_ in CHUNK: o_.hide_render = True
# door (right wall) — kicked off its hinges, slams flat
WF = mat_toon('#6a6e70', 0.6, 0.2)
obj('hdframe', beams([((3.0, 0, -0.52), (3.0, 2.22, -0.52)), ((3.0, 0, 0.52), (3.0, 2.22, 0.52)), ((3.0, 2.22, -0.52), (3.0, 2.22, 0.52))], 0.06), WF, parent=HS, ink=0.004)
DOOR = grp('hdoor', (2.98, 0, -0.5), parent=HS)
obj('hdoorp', g_rbox(0.07, 2.15, 0.98, 0.02, 2), mat_toon('#8a3a30', 0.7, 0.1), (0, 1.08, 0.49), parent=DOOR, ink=0.005)
obj('hdoorw', g_box(0.08, 0.5, 0.5), mat_toon('#9fb8c8', 0.2, 0.5, emit='#3a4a60', emit_s=0.4), (-0.01, 1.6, 0.49), parent=DOOR, ink=0.003)
obj('hdoorsign', g_box(0.08, 0.16, 0.5), mat_toon('#e8e4d0'), (-0.02, 1.15, 0.49), parent=DOOR, ink=0.002)
obj('hknob', g_sphere(0.04, 10, 8), mat_toon('#c9ccd0', 0.3, 0.6), (-0.07, 1.0, 0.85), parent=DOOR, ink=0.002, smooth=True)
# shower stalls: partitions, shower heads, curtain rods + curtains (stall 1 curtain half open: you hide behind it)
PART = mat_toon('#9fb4b0', 0.6, 0.1)
for x_ in (-2.9, -1.7, -0.5, 0.7):
    obj('spart', g_box(0.06, 2.0, 1.1), PART, (x_, 1.05, -2.45), parent=HS, ink=0.004, share='spart')
for k, x_ in enumerate((-2.3, -1.1, 0.1)):
    obj('shead', g_cyl(0.07, 0.04, 0.08, 12), mat_toon('#b8bcc0', 0.3, 0.6), (x_, 2.25, -2.92), (P2, 0, 0), HS, ink=0.003, share='shead')
    obj('sheadp', g_cyl(0.015, 0.015, 0.3, 6), mat_toon('#b8bcc0', 0.3, 0.6), (x_, 2.38, -2.98), parent=HS, ink=0.002, share='sheadp')
    obj('sknob', g_cyl(0.05, 0.05, 0.04, 10), mat_toon('#c9ccd0', 0.3, 0.6), (x_ + 0.25, 1.2, -2.98), (P2, 0, 0), HS, ink=0.002, share='sknob')
obj('srod', g_cyl(0.015, 0.015, 3.6, 8), mat_toon('#b8bcc0', 0.3, 0.6), (-1.1, 2.1, -1.9), (0, 0, P2), HS, ink=0.002)
CURM = mat_tex('curtain')
CURT = []
for k, (x_, w_) in enumerate(((-2.65, 0.45), (-1.1, 1.1), (0.1, 1.1))):   # stall 1: bunched to the left (you peek out)
    c_ = obj('scurt', g_box(w_, 1.75, 0.03), CURM, (x_, 1.22, -1.9), parent=HS, ink=0.004); CURT.append(c_)
# sinks + mirror + the pipe on the back wall (right part)
for x_ in (1.5, 2.4):
    obj('ssink', g_rbox(0.6, 0.18, 0.42, 0.06, 2), mat_toon('#e8ece8', 0.3, 0.3), (x_, 0.85, -2.78), parent=HS, ink=0.004, share='ssink')
    obj('ssinkp', g_cyl(0.05, 0.05, 0.85, 8), mat_toon('#d8dcd8'), (x_, 0.42, -2.85), parent=HS, ink=0.003, share='ssinkp')
    obj('stap', g_cyl(0.02, 0.02, 0.16, 6), mat_toon('#b8bcc0', 0.3, 0.6), (x_, 1.02, -2.92), parent=HS, ink=0.002, share='stap')
obj('smirror', g_box(1.6, 0.8, 0.03), mat_toon('#8aa0b4', 0.1, 0.8, emit='#2a3a4a', emit_s=0.5), (1.95, 1.55, -2.98), parent=HS, ink=0.005)
obj('smcrack', beams([((1.5, 1.8, -2.96), (1.75, 1.5, -2.96)), ((1.75, 1.5, -2.96), (1.65, 1.25, -2.96)), ((1.75, 1.5, -2.96), (2.05, 1.4, -2.96))], 0.008), mat_toon('#1a2028'), parent=HS, ink=0)
PIPEM = mat_toon('#9a7a52', 0.4, 0.5)
obj('spipeL', g_cyl(0.045, 0.045, 0.55, 10), PIPEM, (1.15, 2.05, -2.9), (0, 0, P2), HS, ink=0.004)
obj('spipeR', g_cyl(0.045, 0.045, 0.6, 10), PIPEM, (2.6, 2.05, -2.9), (0, 0, P2), HS, ink=0.004)
PIPEW = obj('spipeM', g_cyl(0.045, 0.045, 0.9, 10), PIPEM, (1.88, 2.05, -2.9), (0, 0, P2), HS, ink=0.004)   # the piece Jason rips off
for x_ in (0.88, 2.9): obj('spipeV', g_cyl(0.045, 0.045, CH - 2.05, 10), PIPEM, (x_, 2.05 + (CH - 2.05) / 2, -2.9), parent=HS, ink=0.004, share='spipeV')
for x_ in (1.3, 2.45): obj('sbrk', g_box(0.06, 0.12, 0.1), mat_toon('#3a3a3a'), (x_, 2.05, -2.95), parent=HS, ink=0.002, share='sbrk')
# lockers along the left wall (doors dent when Jason is slammed into them)
LOCKM = mat_tex('locker'); LOCKB = mat_toon('#2a4a62', 0.6, 0.2)
LOCK = []
for k in range(8):
    z_ = -1.55 + k * 0.52
    obj('slockb', g_box(0.45, 1.95, 0.5), LOCKB, (-2.78, 0.975, z_), parent=HS, ink=0.004, share='slockb')
    D_ = grp('slockd', (-2.55, 0.0, z_ - 0.24), parent=HS)
    obj('slockdp', g_box(0.03, 1.85, 0.47), LOCKM, (0, 0.975, 0.24), (0, P2, 0), D_, ink=0.003, share='slockdp')
    LOCK.append(D_)
obj('sbench', g_box(2.6, 0.06, 0.45), mat_toon('#8a6038'), (0.0, 0.48, 2.62), parent=HS, ink=0.004)
for x_ in (-1.0, 1.0): obj('sbleg', g_box(0.06, 0.46, 0.35), mat_toon('#3a3a3a'), (x_, 0.23, 2.62), parent=HS, ink=0.003, share='sbleg')
obj('stowel', g_box(0.3, 0.05, 0.4), mat_toon('#e8443c'), (0.6, 0.53, 2.6), (0, 0.4, 0), HS, ink=0.003)
# ceiling: three fluorescent tubes (flicker) + bare pipes
TUBES = []; TUBEL = []
for k, (x_, z_) in enumerate(((-1.2, -1.2), (1.4, -0.6), (0.0, 1.6))):
    obj('stubeh', g_box(1.3, 0.06, 0.22), mat_toon('#c9ccd0', 0.4, 0.3), (x_, CH - 0.05, z_), parent=HS, ink=0.004, share='stubeh')
    TUBES.append(obj('stube', g_cyl(0.035, 0.035, 1.2, 8), mat_emit('#e8fff4', 3.5), (x_, CH - 0.1, z_), (0, 0, P2), HS, ink=0, shadow=False))
    TUBEL.append(lamp(HS, x_, CH - 0.25, z_, 70, (0.82, 1.0, 0.92), 0.6))
obj('sventpipe', g_cyl(0.06, 0.06, 6.2, 10), mat_toon('#6a6e70', 0.5, 0.3), (2.6, CH - 0.15, 0), (P2, 0, 0), HS, ink=0.003)
# blood decals on walls/floor: revealed as the fight goes on (FXS 'bset' 0..1)
BLOODD = []
for k, (loc, rot, s_, thr) in enumerate((((-0.6, 0.004, -1.4), (-P2, 0, 0), 1.1, 0.1), ((-0.2, 1.4, -2.98), (0, 0, 0), 0.9, 0.18), ((-2.53, 1.2, 0.4), (0, P2, 0), 0.9, 0.35),
                                          ((-2.53, 0.9, 1.0), (0, P2, 0), 1.1, 0.5), ((-2.53, 1.5, -0.6), (0, P2, 0), 0.8, 0.65), ((-1.5, 0.004, 0.4), (-P2, 0, 0), 1.3, 0.4),
                                          ((1.0, 0.004, -0.3), (-P2, 0, 0), 1.0, 0.75), ((2.98, 1.3, -1.6), (0, -P2, 0), 0.9, 0.85), ((0.4, 1.7, 3.0), (0, math.pi, 0), 1.0, 0.9),
                                          ((-0.9, 0.004, 1.8), (-P2, 0, 0), 1.2, 0.95))):
    o_ = obj('sblood', g_plane(s_, s_), mat_tex('bloodsplat%d' % (k % 3), alpha=True), loc, rot, HS, ink=0, shadow=False); o_.hide_render = True; BLOODD.append((o_, thr))
# outside the door: grass + pines + moon glow
obj('hhfloor', g_plane(9, 10), mat_tex('grass', rep=(3, 3)), (7.6, 0.0, 0.5), (-P2, 0, 0), HS, ink=0)
for k, (x_, z_, h_) in enumerate(((5.5, -2.5, 4.0), (6.8, 1.0, 5.0), (5.0, 3.6, 3.6), (8.5, -1.0, 5.4), (8.0, 3.0, 4.4), (10.0, 1.5, 5.0))):
    T_ = grp('hpine', (x_, 0, z_), parent=HS)
    obj('hptr', g_cyl(0.1, 0.14, 1.0, 8), mat_toon('#1c120c'), (0, 0.5, 0), parent=T_, ink=0.004)
    for j in range(4): obj('hpcone', g_cone(1.1 - j * 0.22, h_ * 0.35, 9), mat_toon('#0c1a14', 0.9, 0.02), (0, 0.8 + j * h_ * 0.18, 0), parent=T_, ink=0.005)
obj('hhwin', g_plane(14, 6), mat_tex('lake', unlit=True), (12.5, 2.5, 0.5), (0, -P2, 0), HS, ink=0)
HOUSEL = TUBEL + [lamp(HS, 6.0, 3.0, 1.5, 60, (0.5, 0.6, 1.0), 2.0), lamp(HS, -2.2, 1.0, -2.2, 6, (0.5, 0.8, 1.0), 0.3)]
# loose props: the ripped pipe, the dropped machete, your phone
PIPE = grp('lpipe', parent=ROOT); obj('lpipec', g_cyl(0.045, 0.045, 0.9, 10), PIPEM, (0, 0, 0.0), (P2, 0, 0), PIPE, ink=0.004)
for z_ in (-0.45, 0.45): obj('lpipee', g_cyl(0.055, 0.055, 0.05, 10), mat_toon('#6a5a3a'), (0, 0, z_), (P2, 0, 0), PIPE, ink=0.003)
LMACH = grp('lmach', parent=ROOT)
obj('lmgrip', g_cyl(0.022, 0.022, 0.2, 10), mat_toon('#1d1b20'), (0, 0, -0.08), (P2, 0, 0), LMACH, ink=0.004)
_bl = bmesh.new(); _P = [(0, -0.03, 0.02), (0, 0.045, 0.02), (0, 0.065, 0.47), (0, 0.1, 0.66), (0, 0.0, 0.76), (0, -0.04, 0.64)]
_vs = [_bl.verts.new((x - 0.006, y, z)) for x, y, z in _P] + [_bl.verts.new((x + 0.006, y, z)) for x, y, z in _P]; _n = len(_P); _bl.faces.new(_vs[:_n]); _bl.faces.new(_vs[_n:][::-1])
for i in range(_n): j = (i + 1) % _n; _bl.faces.new((_vs[i], _vs[j], _vs[_n + j], _vs[_n + i]))
obj('lmblade', _bl, mat_toon('#c3c7cc', 0.25, 0.6, emit='#c3c7cc', emit_s=0.25), parent=LMACH, ink=0.006)
obj('lmblood', g_box(0.014, 0.09, 0.4), mat_toon('#a3121d', 0.35, 0.2), (0, 0.03, 0.45), parent=LMACH, ink=0)
PHONE = grp('lphone', parent=ROOT)
obj('lphb', g_rbox(0.075, 0.14, 0.012, 0.01, 2), mat_toon('#1a1a22', 0.4, 0.4), (0, 0, 0), parent=PHONE, ink=0.003)
PHS = obj('lphs', g_plane(0.064, 0.125), mat_tex('phone_face', unlit=True), (0, 0, 0.0065), parent=PHONE, ink=0, shadow=False)
PHL = bpy.data.lights.new('phl', 'POINT'); PHL.energy = 0; PHL.color = (0.7, 0.85, 1.0); PHL.shadow_soft_size = 0.05
_phl = bpy.data.objects.new('phl', PHL); S.collection.objects.link(_phl); _phl.parent = PHONE; _phl.location = (0, 0, 0.12)
for g_ in (PIPE, LMACH, PHONE):
    g_.hide_render = True
    for c_ in g_.children_recursive: c_.hide_render = True
# blood droplets + water spray pools
BDROP = [obj('fx_bdrop', g_sphere(0.018, 10, 8), mat_toon('#a3121d', 0.3, 0.3, emit='#5a0008', emit_s=0.4), parent=ROOT, ink=0, shadow=False) for k in range(40)]
WDROP = [obj('fx_wdrop', g_sphere(0.022, 10, 8), mat_toon('#bfe4ff', 0.1, 0.7, emit='#8fc4ff', emit_s=0.8), parent=ROOT, ink=0, shadow=False) for k in range(36)]
for o_ in BDROP + WDROP: o_.hide_render = True
def _flyers(pool, c, t, seed, spd=2.2, g=4.5, out=(0, 0, 1), life=1.6):
    for k, o_ in enumerate(pool):
        if t < 0 or t > life: o_.hide_render = True; continue
        o_.hide_render = False; h = (k * 97 + seed) % 360; e = ((k * 53 + seed) % 70) - 20
        v = (spd * math.cos(math.radians(h)) * 0.6 + out[0] * spd, spd * math.sin(math.radians(e)) * 0.8 + 0.6 + out[1] * spd, spd * math.sin(math.radians(h)) * 0.6 + out[2] * spd)
        tk = t * (0.7 + 0.3 * ((k * 31) % 10) / 10.0)
        y = c[1] + v[1] * tk - 0.5 * g * tk * tk
        if y < 0.02: y = 0.02
        o_.location = (c[0] + v[0] * tk, y, c[2] + v[2] * tk); sc_ = 0.6 + 0.9 * ((k * 0.37) % 1.0); o_.scale = (sc_, sc_ * (1.6 if y > 0.03 else 0.3), sc_)
def _hide_all(g_):
    g_.hide_render = True
    for c_ in g_.children_recursive: c_.hide_render = True
def _place_prop(g_, spec):
    if not spec: _hide_all(g_); return
    g_.hide_render = False
    for c_ in g_.children_recursive: c_.hide_render = False
    g_.location = tuple(spec[:3]); g_.rotation_mode = 'XYZ'; g_.rotation_euler = tuple(math.radians(v) for v in (spec[3] if len(spec) > 3 else (0, 0, 0)))
HBASE = {}
def anim_house(f):
    t = f / 30.0
    d_ = FXS.get('door', 0.0); DOOR.rotation_euler = (0, math.radians(-88 * min(1.06, d_)), 0)
    wb2 = FXS.get('wallbreak', -1.0); HOLE.hide_render = wb2 < 0
    for c_ in HOLE.children: c_.hide_render = wb2 < 0
    WMOD.show_render = WMOD.show_viewport = wb2 >= 0
    WCUT.hide_render = True
    for k, (o_, p0, ins, rim, hr) in enumerate(PANEL):
        o_.hide_render = wb2 < 0 or not (ins or (rim and hr < 1.12)); o_.scale = (1, 1, 1)
        if wb2 < 0 or not (ins or rim): o_.location = p0; o_.rotation_euler = (0, 0, 0); continue
        rnd = ((k * 37) % 11) / 10.0
        if rim:   # cracked rim: jolts on impact, tilts/sags, a few drop out
            j_ = min(1.0, wb2 * 12); sag = (1.3 - hr) / 0.3
            o_.location = (p0[0] - 0.05 * j_ * sag - 0.03 * rnd, p0[1] - 0.04 * j_ * sag * (p0[1] > 1.25), p0[2]); o_.rotation_euler = (0.35 * sag * j_ * (rnd - 0.5), 0.3 * sag * j_ * (0.5 - rnd), 0.25 * sag * j_)
            continue
        tt = max(0.0, min(wb2 - 0.03 * hr, 1.6)); spd = 6.5 - 1.8 * hr; o_.scale = (0.55 + 0.35 * rnd,) * 3
        vx = -spd * (0.8 + 0.4 * rnd); vy = (p0[1] - 1.25) * 1.2 + 0.6 + 0.6 * rnd; vz = (p0[2] - 1.6) * 2.4 + 0.4 * (rnd - 0.5)
        tl = (vy + math.sqrt(vy * vy + 2 * 4.9 * max(0.0, p0[1] - 0.1))) / 4.9   # time it hits the floor
        if tt < tl:
            y = p0[1] + vy * tt - 4.9 * tt * tt; ta = tt; o_.rotation_euler = (tt * (4 + 6 * rnd), tt * (5 - 3 * rnd), tt * (3 + 5 * rnd))
        else:      # landed: short skid, then rest
            y = 0.1; ta = tl + 0.3 * min(tt - tl, 0.35); o_.rotation_euler = (0.0, tl * (5 - 3 * rnd), 0.0)
        o_.location = (max(0.6, p0[0] + vx * ta), y, max(-2.8, min(2.8, p0[2] + vz * ta)))
    if wb2 >= 0: _flyers(CHUNK, (3.0, 1.2, 1.6), wb2, 7, 2.6, 6.0, (-1.0, 0, 0))
    else:
        for o_ in CHUNK: o_.hide_render = True
    # flickering tubes (+ a hard flicker on hits), the dark beat
    dk = FXS.get('dark', 0.0); fl = FXS.get('flicker', 0.0)
    if not HBASE: HBASE.update({id(L_): L_.data.energy for L_ in HOUSEL})
    for k, L_ in enumerate(HOUSEL):
        fk = 1.0
        if k < 3:
            fk = 0.85 + 0.15 * math.sin(f * 0.7 + k * 2)
            if (f * 7 + k * 13) % 97 < 3: fk = 0.6
            if fl > 0 and ((f + k * 3) % 5) < 2: fk *= 1 - 0.9 * fl
        L_.data.energy = HBASE[id(L_)] * fk * (1 - 0.85 * dk)
    for k, o_ in enumerate(TUBES): o_.hide_render = (HOUSEL[k].data.energy < 15)
    bg.inputs[1].default_value = 0.22 * (1 - 0.9 * dk); sun.data.energy = 0.10 * (1 - 0.92 * dk); fill.data.energy = 150 * (1 - 0.95 * dk)
    # blood on the walls / floor
    bs = FXS.get('bset', 0.0)
    for o_, thr in BLOODD: o_.hide_render = bs < thr
    # locker dents: per-locker inward push + tilt
    dn = FXS.get('dent', {})
    for k, D_ in enumerate(LOCK):
        a_ = dn.get(str(k), 0.0); D_.location.x = -2.55 - 0.05 * a_; D_.rotation_euler = (0, math.radians(-14 * a_), math.radians(4 * a_))
    # the pipe piece on the wall disappears once ripped off
    PIPEW.hide_render = FXS.get('piperip', 0) > 0
    # curtain sway
    for k, c_ in enumerate(CURT): c_.rotation_euler = (math.radians(3 * math.sin(f * 0.07 + k) + FXS.get('cwhip', 0) * 25 * (k == 0)), 0, 0)
    # loose props (positions from story fx, unless the rig driver attaches them)
    _place_prop(PIPE, FXS.get('pipeat')); _place_prop(LMACH, FXS.get('machat')); _place_prop(PHONE, FXS.get('phoneat'))
    ph = FXS.get('phoneat'); PHL.energy = 6 if ph else 0
    sc = FXS.get('phonetex')
    if sc and PHS.active_material: pass
    # sprays
    bl = FXS.get('blood')
    if bl: _flyers(BDROP, bl['pos'], bl['t'], 11 + int(bl.get('seed', 0)), bl.get('spd', 2.4), 6.0, tuple(bl.get('out', (0, 0, 0))))
    else:
        for o_ in BDROP: o_.hide_render = True
    wt = FXS.get('water')
    if wt:
        for k, o_ in enumerate(WDROP):
            ph_ = ((f * 0.06 + k * 0.6180339) % 1.0); o_.hide_render = False
            c = wt['pos']; v = wt.get('dir', (0, -0.2, 1.0))
            o_.location = (c[0] + v[0] * ph_ * 1.6 + 0.08 * math.sin(k), max(0.02, c[1] + 0.4 * ph_ - 3.2 * ph_ * ph_), c[2] + v[2] * ph_ * 1.6 + 0.08 * math.cos(k * 1.3))
    else:
        for o_ in WDROP: o_.hide_render = True
ANIM['house'] = anim_house
# ================================================================== THE LAKESHORE IN THE RAIN ('lake': x 360) ==================================================================
# Back of the shower block at z +8.5 (door on its -z face at z 6.0, x 0). Mud path from the door to the fire pit (-1.6, -0.4).
# Dock 2 runs out into the lake from the shore (x 1.3..2.7, z -2.4 .. -12, deck y 0.16). Pines crowd the west side (Jeff's trees, x -7..-3.4).
# Lake water z < -3.2. Rain everywhere; ripples on the lake and the puddles.
SET_X['lake'] = 360; LG = grp('set_lake', (360, 0, 0)); SETS['lake'] = LG
SET_LOOK['lake'] = ('#13234a', 0.5, 0.45, (0.6, 0.72, 1.0))
import random as _lr
LR = _lr.Random(2026)
obj('lground', g_plane(70, 70), mat_tex('grass2', rep=(18, 18)), (0, 0, 0), (-P2, 0, 0), LG, ink=0)
for i, (a, b) in enumerate((((0, 6.0), (-0.6, 2.4)), ((-0.6, 2.4), (-1.2, 0.4)), ((-0.4, 1.6), (1.6, -2.4)))):   # mud paths
    ln = math.dist(a, b); cx, cz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; ang = math.atan2(b[0] - a[0], b[1] - a[1])
    obj('lpath', g_plane(1.6, ln + 0.6), mat_tex('mud', rep=(1, ln / 1.5)), (cx, 0.004 + 0.001 * i, cz), (-P2, 0, ang), LG, ink=0)
obj('lshore', g_plane(70, 2.4), mat_tex('mud', rep=(30, 1)), (0, 0.003, -3.0), (-P2, 0, 0), LG, ink=0)
WATM = mat_toon('#1a3466', 0.06, 0.85, emit='#14295a', emit_s=0.7)
obj('lwater', g_plane(90, 50), WATM, (0, -0.12, -28.2), (-P2, 0, 0), LG, ink=0)
obj('lsky', g_plane(140, 46), mat_tex('nightsky', unlit=True), (0, 15, -62), parent=LG, ink=0)
obj('lmoon', g_sphere(2.8, 24, 16), mat_emit('#f2f4ff', 4.0), (12, 21, -58), parent=LG, ink=0, shadow=False, smooth=True)
obj('lmoonr', g_plane(3.2, 22), mat_toon('#c9d6ff', 0.1, 0.5, emit='#a8b8ff', emit_s=1.6), (12, -0.1, -36), (-P2, 0, 0), LG, ink=0, shadow=False)
# rocks along the waterline
for k in range(26):
    x_ = -14 + k * 1.1 + LR.uniform(-0.3, 0.3)
    if 0.9 < x_ < 3.1: continue
    r_ = LR.uniform(0.12, 0.3); obj('lrock', g_sphere(1.0, 10, 7), mat_toon(['#5c5a56', '#6c6862', '#4c4a48'][k % 3], 0.9, 0.05), (x_, r_ * 0.4, -3.3 + LR.uniform(-0.3, 0.3)), parent=LG, ink=0.004, smooth=True).scale = (r_ * 1.3, r_ * 0.7, r_)
# ---- Dock 2 ----
DK = grp('ldock', (2.0, 0, 0), parent=LG)
PLK = mat_tex('planks', rep=(1, 5)); POST = mat_toon('#3e2a1a', 0.9, 0.05)
obj('ldeck', g_box(1.4, 0.08, 9.8), PLK, (0, 0.16, -7.3), parent=DK, ink=0.006)
for z_ in (-2.5, -4.0, -5.5, -7.0, -8.5, -10.0, -11.5):
    for x_ in (-0.66, 0.66):
        obj('ldpost', g_cyl(0.07, 0.08, 1.4 if z_ != -2.5 else 1.5, 8), POST, (x_, -0.4 + (0.35 if z_ == -2.5 else 0.0), z_), parent=DK, ink=0.004, share='ldpost')
for x_ in (-0.66, 0.66): obj('ldrail', g_box(0.06, 0.06, 9.0), POST, (x_, 0.62, -7.0), parent=DK, ink=0.004)
obj('ldarch', g_box(1.6, 0.12, 0.12), POST, (0, 1.6, -2.5), parent=DK, ink=0.004)
for x_ in (-0.66, 0.66): obj('ldap', g_cyl(0.07, 0.08, 1.6, 8), POST, (x_, 0.8, -2.5), parent=DK, ink=0.004, share='ldap')
sign(DK, 'ldsign', 'sign_dock', 1.1, 0.55, (0, 1.95, -2.48))
sign(DK, 'lswim', 'sign_swim', 0.9, 0.45, (0.95, 0.75, -2.35), rot=(0, -0.35, 0))
obj('lring', g_torus(0.22, 0.06, 20, 8), mat_toon('#e8e4dc', 0.6, 0.1), (-0.7, 0.85, -4.0), (0, P2, 0), DK, ink=0.004)
for k in range(4): obj('lrstripe', g_torus(0.22, 0.062, 6, 8, 0.45), mat_toon('#d8342c', 0.6, 0.1), (-0.7, 0.85, -4.0), (k * P2, P2, 0), DK, ink=0)
LANT = grp('llant', (0.66, 1.25, -4.0), parent=DK)
obj('llantb', g_box(0.16, 0.22, 0.16), mat_toon('#2a2a2a', 0.6, 0.3), (0, 0, 0), parent=LANT, ink=0.004)
obj('llantg', g_box(0.12, 0.16, 0.12), mat_emit('#ffcf7a', 5.0), (0, 0, 0), parent=LANT, ink=0, shadow=False)
LANTL = lamp(LANT, 0, -0.1, 0.1, 60, (1.0, 0.78, 0.45), 0.15)
obj('lcanoe', g_rbox(0.7, 0.3, 3.4, 0.15, 3), mat_toon('#c84a30', 0.6, 0.1), (1.4, -0.02, -6.5), (0, 0.12, 0.05), DK, ink=0.005)
obj('loar', g_box(0.08, 0.03, 1.6), mat_toon('#9a6a3a'), (1.3, 0.16, -6.0), (0, 0.4, 0), DK, ink=0.003)
obj('lcrate', g_box(0.45, 0.4, 0.45), mat_tex('boards', rep=(0.5, 0.5)), (0.35, 0.4, -5.2), (0, 0.3, 0), DK, ink=0.005)
DOCKB = []   # blood on the planks (revealed by the spray)
for k in range(14):
    z_ = -2.6 - k * 0.32 - LR.uniform(0, 0.2); x_ = LR.uniform(-0.55, 0.5); r_ = LR.uniform(0.05, 0.16) * (1.3 if k < 4 else 1.0)
    o_ = obj('lbld', g_sphere(1.0, 12, 6), mat_toon('#9a101c', 0.3, 0.3, emit='#6a0a12', emit_s=0.3), (x_, 0.205, z_), parent=DK, ink=0, smooth=True, shadow=False)
    o_.scale = (r_, 0.004, r_ * LR.uniform(0.6, 1.6)); o_.rotation_euler = (0, LR.uniform(0, 3), 0); o_.hide_render = True; DOCKB.append((o_, k / 14.0))
# ---- fire pit ----
FIRE = (-1.6, 0.0, -0.4)
FP = grp('lfire', FIRE, parent=LG)
for k in range(10):
    a_ = k * math.tau / 10; obj('lfstone', g_sphere(0.15, 9, 6), mat_toon(['#6a6a66', '#5a5854', '#7a7670'][k % 3]), (0.62 * math.cos(a_), 0.07, 0.62 * math.sin(a_)), parent=FP, ink=0.003, share='lfst%d' % (k % 3)).scale = (1.2, 0.8, 1.0)
for k in range(4):
    a_ = k * math.pi / 4; obj('lflog', g_cyl(0.07, 0.08, 0.9, 9), mat_tex('logs', rep=(1, 1)), (0, 0.18, 0), (0.55, a_, 0), FP, ink=0.004)
obj('lember', g_circle(0.4, 24), mat_emit('#ff5a1a', 2.5), (0, 0.03, 0), (-P2, 0, 0), FP, ink=0, shadow=False)
FLAMES = []
for i, (x_, z_, r_, h_, c_) in enumerate(((0, 0, 0.3, 0.95, '#ff7a1a'), (0.12, 0.08, 0.2, 0.7, '#ffb52a'), (-0.13, -0.05, 0.2, 0.75, '#ff9a22'),
                                          (0.05, -0.12, 0.17, 0.6, '#ffd84a'), (-0.08, 0.12, 0.16, 0.55, '#ffe46a'), (0, 0, 0.14, 0.5, '#fff2a8'))):
    g_ = grp('lflm', (x_, 0.15, z_), parent=FP)
    obj('lflmc', g_cone(r_, h_, 10), mat_emit(c_, 4.0), (0, h_ * 0.5, 0), parent=g_, ink=0.004 if i < 3 else 0, smooth=True, shadow=False)
    FLAMES.append((g_, h_))
FIREL = lamp(FP, 0, 0.8, 0, 420, (1.0, 0.55, 0.22), 0.35)
FSPK = spark_pool(FP, 16, '#ffd27a', 5); FSMK = puff_pool(FP, 6, '#6a6670')
sign(LG, 'lsfire', 'sign_fire', 0.8, 0.4, (-1.2, 0.85, 0.62), rot=(0, 0.5, 0))
obj('lsfp', g_cyl(0.04, 0.05, 1.0, 8), POST, (-1.2, 0.5, 0.59), parent=LG, ink=0.003)
for (x_, z_, ry) in ((-2.9, 0.5, 0.9), (-2.6, -1.9, -0.6)):    # log benches
    obj('lbench', g_cyl(0.16, 0.17, 1.6, 10), mat_tex('logs', rep=(1, 1)), (x_, 0.17, z_), (0, ry, P2), LG, ink=0.005)
obj('lpot', g_cyl(0.14, 0.12, 0.2, 12), mat_toon('#2a2a2e', 0.4, 0.5), (-2.3, 0.1, 1.2), parent=LG, ink=0.003)
obj('lmug', g_cyl(0.05, 0.045, 0.1, 10), mat_toon('#2f6fb8', 0.4, 0.2), (-2.1, 0.05, 1.45), parent=LG, ink=0.003)
# ---- back of the shower block + its door ----
SBK = grp('lsb', (0, 0, 8.5), parent=LG)
obj('lsbw', g_box(7.0, 3.2, 5.0), mat_tex('blocks', rep=(3, 1.5)), (0, 1.6, 0), parent=SBK, ink=0.006)
obj('lsbroof', g_box(7.4, 0.25, 5.4), mat_toon('#2a2c2e', 0.9, 0.05), (0, 3.3, 0), parent=SBK, ink=0.006)
obj('lsbdark', g_box(1.0, 2.1, 0.05), mat_emit('#0b0d12', 1.0), (0, 1.05, -2.51), parent=SBK, ink=0, shadow=False)
SBD = grp('lsbdoor', (-0.5, 0, -2.53), parent=SBK)
obj('lsbdp', g_box(1.0, 2.1, 0.06), mat_toon('#8a3a30', 0.7, 0.1), (0.5, 1.05, 0), parent=SBD, ink=0.005)
obj('lsbbulb', g_sphere(0.09, 10, 8), mat_emit('#fff2c0', 6), (0, 2.6, -2.65), parent=SBK, ink=0, shadow=False)
SBKL = lamp(SBK, 0, 2.4, -3.1, 110, (1.0, 0.85, 0.6), 0.3)
sign(SBK, 'lsbdead', 'sign_dead', 1.2, 0.6, (2.0, 1.9, -2.53))
sign(SBK, 'lsblost', 'sign_lost', 0.9, 0.45, (-2.1, 1.7, -2.53))
for x_ in (-3.6, 3.6): obj('lsbbin', g_cyl(0.3, 0.27, 0.8, 12), mat_toon('#3a5a3a', 0.6, 0.2), (x_ * 0.8, 0.4, 5.5), parent=LG, ink=0.004)
# ---- pines: Jeff's thicket (west), the ring around the clearing, the far shore ----
PINEM = mat_toon('#12261c', 0.9, 0.02); PINEM2 = mat_toon('#0e1f17', 0.9, 0.02); TRKM = mat_toon('#2a1a10')
TREES = []
def _pine(x_, z_, h_, m=PINEM):
    T_ = grp('lpine', (x_, 0, z_), parent=LG)
    obj('lptr', g_cyl(0.13, 0.18, 1.3, 8), TRKM, (0, 0.65, 0), parent=T_, ink=0.004, share='lptr')
    for j in range(4): obj('lpcone', g_cone(1.25 - j * 0.24, h_ * 0.34, 9), m, (0, 1.0 + j * h_ * 0.18, 0), parent=T_, ink=0.005, share='lpc%d_%d' % (j, int(h_ * 2)))
    TREES.append(T_); return T_
for (x_, z_) in ((-4.0, -2.0), (-4.6, -4.4), (-5.6, -1.0), (-3.5, 0.6), (-6.4, -3.2), (-5.0, 1.8), (-7.2, 0.2), (-6.0, -5.6), (-4.2, 3.6), (-7.6, -2.4)):
    _pine(x_, z_, 4.2 + LR.uniform(0, 2.2))
for k in range(40):
    a_ = k * 2.39996; r_ = 10.0 + (k % 7) * 1.4; x_ = r_ * math.cos(a_); z_ = 1.5 + r_ * 0.8 * math.sin(a_)
    if z_ < -3.5 or (abs(x_) < 4.5 and z_ > 4.5 and z_ < 12): continue
    _pine(x_, z_, 4.5 + (k % 5) * 0.6, PINEM2)
for k in range(34):
    x_ = -34 + k * 2.1 + LR.uniform(-0.6, 0.6); _pine(x_, -27 - LR.uniform(0, 3), 5 + LR.uniform(0, 3), PINEM2)
# bushes + ferns + mushrooms (ground clutter)
for k in range(30):
    x_, z_ = LR.uniform(-9, 9), LR.uniform(-2.6, 7)
    if abs(x_ + 1.6) < 1.4 and abs(z_ + 0.4) < 1.4: continue
    if -0.8 < x_ < 2.8 and -2.6 < z_ < 2.0: continue
    obj('lbush', g_sphere(1.0, 10, 7), mat_toon(['#1e3a24', '#244a2c', '#1a3020'][k % 3], 0.9, 0.0), (x_, 0.12, z_), parent=LG, ink=0.004, smooth=True).scale = (LR.uniform(0.3, 0.6), LR.uniform(0.2, 0.35), LR.uniform(0.3, 0.6))
for k in range(8):
    x_, z_ = LR.uniform(-4, -2.2), LR.uniform(-3, 2)
    obj('lmush', g_sphere(0.05, 8, 5), mat_toon('#d8402e', 0.5, 0.1), (x_, 0.06, z_), parent=LG, ink=0.003, share='lmush').scale = (1.2, 0.6, 1.2)
# puddles (reflective) with ripple rings
PUDS = [(0.2, 3.4, 0.6), (-0.9, 1.4, 0.45), (0.9, -0.9, 0.5), (-2.6, -2.4, 0.5), (3.6, 0.8, 0.55)]
for x_, z_, r_ in PUDS: obj('lpud', g_circle(r_, 24), mat_toon('#2a3c66', 0.05, 0.9, emit='#1a2a50', emit_s=0.35), (x_, 0.008, z_), (-P2, 0, 0), LG, ink=0, shadow=False).scale = (1.0, 0.7, 1.0)
RIPM = mat_toon('#a8c0ff', 0.2, 0.3, emit='#8aa8ff', emit_s=1.0)
RIPS = []
for k in range(36):
    if k < 14: x_, z_, r_ = PUDS[k % len(PUDS)]; p = (x_ + LR.uniform(-r_, r_) * 0.6, 0.012, z_ + LR.uniform(-r_, r_) * 0.4)
    else: p = (LR.uniform(-8, 9), -0.1, LR.uniform(-12, -3.6))
    o_ = obj('lrip', g_ring(0.9, 1.0, 20), RIPM, p, (-P2, 0, 0), LG, ink=0, shadow=False, share='lrip'); RIPS.append((o_, LR.uniform(0, 1)))
# rain: thin bright streaks falling through a box around the clearing
RAINM = mat_toon('#c8d8ff', 0.2, 0.3, emit='#b8ccff', emit_s=1.2)
RAIN = []
for k in range(520):
    x_, z_ = LR.uniform(-8, 9), LR.uniform(-10, 8)
    o_ = obj('lrain', g_box(0.008, 0.24, 0.008), RAINM, (x_, 3, z_), (0.12, 0, 0.06), LG, ink=0, shadow=False, share='lrain'); RAIN.append((o_, LR.uniform(0, 6.5), LR.uniform(0.85, 1.15)))
# moths around the dock lantern
MOTHS = [obj('lmoth', g_sphere(0.02, 6, 4), mat_emit('#f0e8c8', 2.0), (0, 0, 0), parent=DK, ink=0, shadow=False, share='lmoth') for _ in range(5)]
# lights: moon spot + cool fill so the night stays readable blue
MOONL2 = bpy.data.lights.new('lmoonl', 'SPOT'); MOONL2.energy = 16000; MOONL2.color = (0.55, 0.68, 1.0); MOONL2.spot_size = math.radians(70); MOONL2.spot_blend = 0.6; MOONL2.shadow_soft_size = 0.4
_lm = bpy.data.objects.new('lmoonl', MOONL2); S.collection.objects.link(_lm); _lm.parent = LG; _lm.location = (6, 16, -10)
_lmt = bpy.data.objects.new('lmoont', None); S.collection.objects.link(_lmt); _lmt.parent = LG; _lmt.location = (0, 0, -1)
_c = _lm.constraints.new('TRACK_TO'); _c.target = _lmt; _c.track_axis = 'TRACK_NEGATIVE_Z'; _c.up_axis = 'UP_Y'
lamp(LG, -3, 4.0, 3.0, 220, (0.55, 0.65, 1.0), 2.5); lamp(LG, 3, 4.0, -6.0, 200, (0.6, 0.7, 1.0), 2.5)
def anim_lake(f):
    t = f / 30.0
    for o_, y0, sp in RAIN:
        o_.location.y = 6.4 - ((y0 + 9.0 * sp * t) % 6.6)
    for o_, ph in RIPS:
        u = (t * 1.3 + ph) % 1.0; s_ = 0.04 + 0.22 * u; o_.scale = (s_, s_, 1); o_.hide_render = u > 0.92
    fl = FXS.get('fireflare', 0.0)
    for i, (g_, h_) in enumerate(FLAMES):
        k_ = (1 + 0.6 * fl) * (0.85 + 0.18 * math.sin(t * 17 + i * 1.9) + 0.1 * math.sin(t * 29 + i))
        g_.scale = (1 + 0.3 * fl, k_, 1 + 0.3 * fl); g_.rotation_euler = (0.12 * math.sin(t * 11 + i), 0, 0.12 * math.sin(t * 13 + i * 0.6))
    FIREL.data.energy = 420 * (1 + 1.2 * fl) * (0.82 + 0.14 * math.sin(t * 19) + 0.08 * math.sin(t * 41))
    run_sparks(FSPK, (0, 0.6, 0), f, True, 0.35 + 0.5 * fl, 0.025 + 0.02 * fl, 0.05 + 0.04 * fl)
    run_steam(FSMK, (0, 0.9, 0), f, True, (0.2, -0.3), 0.18, 1.8, 0.45, 0.015)
    LANT.rotation_euler = (0.08 * math.sin(t * 1.7), 0, 0.06 * math.sin(t * 1.3)); LANTL.data.energy = 60 * (0.9 + 0.1 * math.sin(t * 9))
    for i, m_ in enumerate(MOTHS):
        a_ = t * (3 + i * 0.7) + i * 1.3; m_.location = (0.66 + 0.25 * math.cos(a_), 1.3 + 0.12 * math.sin(a_ * 1.7), -4.0 + 0.25 * math.sin(a_))
    db = FXS.get('dockblood', 0.0)
    for o_, th in DOCKB: o_.hide_render = db <= th
    SBD.rotation_euler = (0, math.radians(-100 * FXS.get('sbdoor', 1.0)), 0)
    SBKL.data.energy = 110 * (0.75 + 0.25 * math.sin(f * 0.9)) * (0.25 if (f * 7) % 71 < 3 else 1.0)
    bl = FXS.get('blood')
    if bl: _flyers(BDROP, bl['pos'], bl['t'], 11 + int(bl.get('seed', 0)), bl.get('spd', 2.4), 6.0, tuple(bl.get('out', (0, 0, 0))))
    else:
        for o_ in BDROP: o_.hide_render = True
    anim_pool(f)
ANIM['lake'] = anim_lake
# blood pools (world space, any set): FXS['pool'] = [[x, y, z, r], ...]
POOLM = mat_toon('#8a0c18', 0.15, 0.6, emit='#5a0610', emit_s=0.35)
POOLS = []
for i in range(3):
    g_ = grp('fx_poolg%d' % i, parent=ROOT); RR_ = _lr.Random(70 + i)
    for k in range(7):
        a_ = k * 0.9; r_ = 0.35 + 0.25 * RR_.random(); o_ = obj('fx_pool', g_sphere(1.0, 16, 6), POOLM, (0.45 * math.cos(a_) * (k > 0), 0, 0.45 * math.sin(a_) * (k > 0)), parent=g_, ink=0, smooth=True, shadow=False)
        o_.scale = (r_ * (1.6 if k == 0 else 1.0), 0.006, r_ * (1.2 if k == 0 else 0.8))
    POOLS.append(g_)
def anim_pool(f):
    pl = FXS.get('pool') or []
    for i, g_ in enumerate(POOLS):
        on = i < len(pl)
        for o_ in [g_] + list(g_.children): o_.hide_render = not on
        if on: x_, y_, z_, r_ = pl[i]; g_.location = (x_, y_ + 0.006 + 0.001 * i, z_); g_.scale = (max(0.001, r_), 1, max(0.001, r_)); g_.rotation_euler = (0, i * 1.3, 0)
_ah = ANIM['house']
def _anim_house2(f): _ah(f); anim_pool(f)
ANIM['house'] = _anim_house2
# ================================================================== CAMP BY THE LAKE AT 3:13 AM ('camp': x 600) ==================================================================
# Lake water z < -6.5 (shore -6.5 .. -5). The arena is the open grass between the shore and the cabins. Tall pines (7-10 m) ring it: the west
# forest (x < -6) is where Siren Head comes from. Three young pines (T1..T3) along z ~1 east of the arena snap when Jason is thrown through them.
# Cabins C1 (4.5, 7.5), C2 (10, 4.5), C3 (-2.5, 10) with glass windows (they burst on the scream). The camp siren pole at (-4, 5) and a dead
# lamp post at (2, 3.5); power lines run from the pole to the cabins. The camp radio sits on C1's porch table.
SET_X['camp'] = 600; CG = grp('set_camp', (600, 0, 0)); SETS['camp'] = CG
SET_LOOK['camp'] = ('#0f1c3c', 0.45, 0.5, (0.62, 0.72, 1.0))
import random as _cr
CR = _cr.Random(313)
obj('cground', g_plane(90, 90), mat_tex('grass2', rep=(24, 24)), (0, 0, 0), (-P2, 0, 0), CG, ink=0)
for i, (a, b) in enumerate((((7.5, -3.2), (1.0, 0.8)), ((1.0, 0.8), (4.3, 5.6)), ((1.0, 0.8), (-2.2, 8.0)), ((4.3, 5.6), (9.0, 3.6)))):   # trodden paths
    ln = math.dist(a, b); cx, cz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; ang = math.atan2(b[0] - a[0], b[1] - a[1])
    obj('cpath', g_plane(1.5, ln + 0.8), mat_tex('mud', rep=(1, ln / 1.5)), (cx, 0.004 + 0.001 * i, cz), (-P2, 0, ang), CG, ink=0)
obj('cshore', g_plane(90, 2.6), mat_tex('mud', rep=(36, 1)), (0, 0.003, -5.9), (-P2, 0, 0), CG, ink=0)
CWAT = mat_toon('#1a3466', 0.06, 0.85, emit='#14295a', emit_s=0.7)
obj('cwater', g_plane(120, 70), CWAT, (0, -0.12, -42.0), (-P2, 0, 0), CG, ink=0)
obj('csky', g_plane(700, 260), mat_tex('nightsky', unlit=True), (0, 80, -80), parent=CG, ink=0)
for nm_, lc_, rt_ in (('cskyw', (-110, 80, 0), (0, P2, 0)), ('cskye', (110, 80, 0), (0, -P2, 0)), ('cskyn', (0, 80, 110), (0, math.pi, 0))): obj(nm_, g_plane(700, 260), mat_tex('skyfill', unlit=True), lc_, rt_, CG, ink=0)
obj('cmoon', g_sphere(4.2, 24, 16), mat_emit('#f2f4ff', 4.0), (-7, 24, -74), parent=CG, ink=0, shadow=False, smooth=True)
obj('cmoonr', g_plane(4.4, 34), mat_toon('#c9d6ff', 0.1, 0.5, emit='#a8b8ff', emit_s=1.6), (-6, -0.1, -40), (-P2, 0, 0), CG, ink=0, shadow=False)
for k in range(40):   # rocks along the waterline
    x_ = -22 + k * 1.15 + CR.uniform(-0.3, 0.3); r_ = CR.uniform(0.14, 0.36)
    obj('crock', g_sphere(1.0, 10, 7), mat_toon(['#5c5a56', '#6c6862', '#4c4a48'][k % 3], 0.9, 0.05), (x_, r_ * 0.4, -6.6 + CR.uniform(-0.3, 0.3)), parent=CG, ink=0.004, smooth=True).scale = (r_ * 1.3, r_ * 0.7, r_)
PINEC = mat_toon('#13281e', 0.9, 0.02); PINEC2 = mat_toon('#0f2018', 0.9, 0.02); PINEC3 = mat_toon('#18321f', 0.9, 0.02); TRKC = mat_toon('#2a1a10')
def _cpine(x_, z_, h_, m=PINEC, parent=None):
    T_ = grp('cpine', (x_, 0, z_), parent=parent or CG); r0 = 0.32 * h_
    obj('cptr', g_cyl(0.1 + 0.02 * h_, 0.14 + 0.025 * h_, 0.22 * h_, 8), TRKC, (0, 0.11 * h_, 0), parent=T_, ink=0.004)
    for j in range(4): obj('cpcone', g_cone(r0 * (1 - j * 0.2), h_ * 0.36, 9), m, (0, 0.2 * h_ + j * h_ * 0.18 + h_ * 0.18, 0), parent=T_, ink=0.006)
    return T_
for k in range(26):   # the west forest (Siren Head's woods) - leave a lane at z -4 .. 0 for him to step out of
    x_ = -6.5 - (k % 6) * 2.3 - CR.uniform(0, 1.2); z_ = -5 + (k // 6) * 3.6 + CR.uniform(-1, 1)
    if x_ > -10 and -4.5 < z_ < 0.5: continue
    _cpine(x_, z_, 7.5 + CR.uniform(0, 3.0), [PINEC, PINEC2, PINEC3][k % 3])
for k in range(34):   # the ring behind the cabins + east side
    a_ = math.radians(-20 + k * 6.2); r_ = 15.5 + (k % 4) * 1.7
    x_, z_ = r_ * math.cos(a_) + 1.5, r_ * math.sin(a_) + 2.0
    if z_ < -4.5: continue
    _cpine(x_, z_, 7.0 + (k % 5) * 0.8, [PINEC2, PINEC, PINEC3][k % 3])
for k in range(40):   # the far shore
    x_ = -50 + k * 2.6 + CR.uniform(-0.8, 0.8); _cpine(x_, -48 - CR.uniform(0, 4), 7 + CR.uniform(0, 4), PINEC2)
_cpine(-5.4, -3.2, 9.6, PINEC3); _cpine(-5.9, 1.6, 9.0, PINEC)   # the two pines Siren Head steps out between ("a neck as tall as a pine")
# three young pines that snap (hinge at y 0.9)
TBRK = []
for (x_, z_, h_) in ():   # (the rematch: no snap pines on the flight line)
    T_ = grp('ctb', (x_, 0, z_), parent=CG)
    obj('ctbs', g_cyl(0.13, 0.16, 0.9, 8), TRKC, (0, 0.45, 0), parent=T_, ink=0.004)
    obj('ctbj', g_cone(0.16, 0.18, 8), mat_toon('#d8c29a', 0.9, 0.0), (0, 0.92, 0), parent=T_, ink=0.003)    # splintered stump top
    TP = grp('ctbt', (0, 0.9, 0), parent=T_)
    obj('ctbtr', g_cyl(0.1, 0.13, 1.2, 8), TRKC, (0, 0.6, 0), parent=TP, ink=0.004)
    for j in range(3): obj('ctbc', g_cone(1.2 - j * 0.28, h_ * 0.34, 9), PINEC3, (0, 0.6 + j * h_ * 0.2 + h_ * 0.15, 0), parent=TP, ink=0.005)
    TBRK.append(TP)
# cabins
WOODC = mat_tex('boards', rep=(2, 1)); ROOFC = mat_toon('#2c2420', 0.9, 0.05); TRIM = mat_toon('#d9d2c0', 0.7, 0.05)
GLASS = mat_toon('#3a5a8a', 0.05, 0.9, emit='#1c2c4a', emit_s=0.5); DARKW = mat_toon('#05070c', 0.9, 0.0)
PANES = []; CABS = []
def cabin(name, x_, z_, ry, porch=False):
    C_ = grp(name, (x_, 0, z_), (0, ry, 0), CG); CABS.append(C_)
    obj(name + 'b', g_box(4.2, 2.6, 3.4), WOODC, (0, 1.3, 0), parent=C_, ink=0.006)
    for s in (-1, 1): obj(name + 'r', g_box(2.5, 0.12, 3.8), ROOFC, (s * 1.08, 3.15, 0), (0, 0, s * -0.62), C_, ink=0.006)
    obj(name + 'gable', g_box(4.0, 0.9, 3.2), WOODC, (0, 2.85, 0), parent=C_, ink=0.004).scale = (0.62, 1, 1)
    obj(name + 'door', g_box(0.9, 1.9, 0.06), mat_toon('#5a3020', 0.7, 0.1), (0.9, 0.95, -1.73), parent=C_, ink=0.004)
    obj(name + 'step', g_box(1.2, 0.2, 0.6), mat_toon('#4a3a2a'), (0.9, 0.1, -2.0), parent=C_, ink=0.004)
    for wx in (-1.0,):
        obj(name + 'wf', g_box(1.1, 0.95, 0.08), TRIM, (wx, 1.55, -1.72), parent=C_, ink=0.004)
        obj(name + 'wd', g_box(0.95, 0.8, 0.05), DARKW, (wx, 1.55, -1.735), parent=C_, ink=0)
        for px in (-0.24, 0.24):
            for py in (-0.2, 0.2): PANES.append(obj(name + 'pane', g_box(0.44, 0.37, 0.02), GLASS, (wx + px, 1.55 + py, -1.77), parent=C_, ink=0.002, shadow=False))
    for wz in (-0.6, 0.8):   # side windows
        obj(name + 'sf', g_box(0.08, 0.9, 1.0), TRIM, (-2.12, 1.55, wz), parent=C_, ink=0.004)
        PANES.append(obj(name + 'spane', g_box(0.02, 0.76, 0.86), GLASS, (-2.15, 1.55, wz), parent=C_, ink=0.002, shadow=False))
    if porch:
        obj(name + 'porch', g_box(4.2, 0.18, 1.6), mat_tex('planks', rep=(2, 1)), (0, 0.18, -2.5), parent=C_, ink=0.005)
        for px in (-1.9, 1.9): obj(name + 'pp', g_cyl(0.06, 0.06, 2.4, 8), mat_toon('#3e2a1a'), (px, 1.4, -3.2), parent=C_, ink=0.004)
        obj(name + 'pr', g_box(4.2, 0.1, 1.8), ROOFC, (0, 2.62, -2.55), (-0.12, 0, 0), C_, ink=0.005)
    return C_
C1 = cabin('cab1', 4.5, 7.5, math.radians(-8), porch=True); C2 = cabin('cab2', 10.0, 4.5, math.radians(-50)); C3 = cabin('cab3', -2.5, 10.5, math.radians(12))
# the camp radio on C1's porch table
RAD = grp('cradio', (0.9, 0, -2.6), parent=C1)
obj('crtab', g_box(0.9, 0.08, 0.6), mat_toon('#4a3020', 0.8, 0.05), (0, 0.85, 0), parent=RAD, ink=0.004)
for px, pz in ((-0.38, -0.24), (0.38, -0.24), (-0.38, 0.24), (0.38, 0.24)): obj('crleg', g_cyl(0.025, 0.025, 0.66, 6), mat_toon('#3a2618'), (px, 0.5, pz), parent=RAD, ink=0.002)
obj('crbox', g_rbox(0.5, 0.3, 0.2, 0.04, 3), mat_toon('#7a3a2a', 0.5, 0.2), (0, 1.04, 0), parent=RAD, ink=0.004)
obj('crgrill', g_circle(0.09, 20), mat_toon('#1a1414', 0.8, 0.1), (-0.12, 1.04, -0.105), (P2, 0, 0), RAD, ink=0.002)
RDIAL = obj('crdial', g_box(0.16, 0.08, 0.01), mat_emit('#ffb84a', 3.0), (0.12, 1.06, -0.105), parent=RAD, ink=0, shadow=False)
obj('crant', g_cyl(0.006, 0.006, 0.5, 6), mat_toon('#c8c8c8', 0.3, 0.6), (0.18, 1.42, 0), (0, 0, -0.4), RAD, ink=0.002)
RADL = lamp(RAD, 0, 1.15, -0.4, 0, (1.0, 0.7, 0.35), 0.15)
# the camp siren pole + the dead lamp post + power lines
CSP = grp('csiren', (-4.0, 0, 5.0), parent=CG)
POLEM = mat_toon('#4a3626', 0.9, 0.03); HORNM = mat_toon('#9a9fa3', 0.5, 0.4, emit='#9a9fa3', emit_s=0.1)
obj('cspole', g_cyl(0.13, 0.17, 7.5, 10), POLEM, (0, 3.75, 0), parent=CSP, ink=0.005)
obj('csarm', g_box(1.8, 0.12, 0.12), POLEM, (0, 6.9, 0), parent=CSP, ink=0.004)
CSH = grp('cshorn', (0, 7.35, 0.1), parent=CSP)
obj('csbox', g_cyl(0.22, 0.22, 0.4, 14), HORNM, (0, 0, 0), parent=CSH, ink=0.004)
for k in range(4):
    a_ = k * P2; h_ = grp('csh', (0, 0, 0), (0, a_, 0), CSH)
    obj('cshc', g_cone(0.22, 0.6, 14, True), HORNM, (0, 0, 0.45), (-P2, 0, 0), h_, ink=0.004)
    obj('cshm', g_circle(0.2, 16), DARKW, (0, 0, 0.74), parent=h_, ink=0)
obj('csbox2', g_box(0.4, 0.5, 0.25), mat_toon('#5a6a5a', 0.6, 0.2), (0, 1.6, 0.2), parent=CSP, ink=0.004)
obj('cssign', g_box(0.36, 0.2, 0.02), mat_emit('#ffd23a', 0.0), (0, 1.75, 0.33), parent=CSP, ink=0)
LP = grp('clamp', (1.8, 0, 3.4), parent=CG)
obj('clpp', g_cyl(0.06, 0.08, 3.6, 8), mat_toon('#2a2a2e', 0.5, 0.4), (0, 1.8, 0), parent=LP, ink=0.004)
obj('clph', g_cone(0.28, 0.25, 14, True), mat_toon('#2a2a2e', 0.5, 0.4), (0, 3.6, 0), parent=LP, ink=0.004)
obj('clpb', g_sphere(0.1, 10, 8), mat_toon('#d8d8d0', 0.2, 0.5), (0, 3.52, 0), parent=LP, ink=0)   # dead bulb
def _wire(a, b, sag=0.4, n=10):
    pts = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n - sag * math.sin(math.pi * i / n), a[2] + (b[2] - a[2]) * i / n) for i in range(n + 1)]
    for p, q in zip(pts, pts[1:]):
        ln = math.dist(p, q); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2)
        o_ = obj('cwire', g_cyl(0.012, 0.012, ln, 5), mat_toon('#101010'), m, parent=CG, ink=0, shadow=False)
        d = Vector((q[0] - p[0], q[1] - p[1], q[2] - p[2])).normalized(); o_.rotation_mode = 'QUATERNION'; o_.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d)
for b in ((4.5, 3.0, 5.6), (9.0, 2.9, 3.2), (-2.5, 3.0, 8.6), (1.8, 3.5, 3.4)): _wire((-4.0 + 0.85, 6.9, 5.0), b)
# ground clutter: bushes, ferns, a canoe rack, a firewood pile, fireflies
for k in range(36):
    x_, z_ = CR.uniform(-12, 13), CR.uniform(-5, 12)
    if -3 < x_ < 8 and -5 < z_ < 3.5: continue
    obj('cbush', g_sphere(1.0, 10, 7), mat_toon(['#1e3a24', '#244a2c', '#1a3020'][k % 3], 0.9, 0.0), (x_, 0.14, z_), parent=CG, ink=0.004, smooth=True).scale = (CR.uniform(0.35, 0.7), CR.uniform(0.22, 0.4), CR.uniform(0.35, 0.7))
obj('ccanoe', g_rbox(0.7, 0.3, 3.6, 0.15, 3), mat_toon('#2f6fb8', 0.6, 0.1), (9.5, 0.16, -5.3), (0, 0.3, 0), CG, ink=0.005)
obj('ccanoe2', g_rbox(0.7, 0.3, 3.4, 0.15, 3), mat_toon('#c84a30', 0.6, 0.1), (11.0, 0.16, -4.6), (0, 0.5, 0), CG, ink=0.005)
for k in range(0): obj('clog', g_cyl(0.11, 0.11, 1.0, 9), mat_tex('logs', rep=(1, 1)), (12.2 + (k % 3) * 0.23, 0.12 + (k // 3) * 0.2, 1.5), (P2, 0, 0), CG, ink=0.003)
FFLY = [obj('cffly', g_sphere(0.03, 6, 4), mat_emit('#d8ff7a', 4.0), (0, 0, 0), parent=CG, ink=0, shadow=False, share='cffly') for _ in range(14)]
FFP = [(CR.uniform(-6, 12), CR.uniform(0.5, 2.2), CR.uniform(-4, 9), CR.uniform(0, 6)) for _ in range(14)]
# FX pools: glass shards, splash, lake ripples, sparks (wire), static rings
SHARDM = mat_toon('#bcd8ff', 0.05, 0.9, emit='#8ab4ff', emit_s=1.2)
SHARDS = [obj('cshard', g_box(0.08, 0.06, 0.005), SHARDM, (0, 0, 0), parent=ROOT, ink=0, shadow=False, share='cshard') for _ in range(60)]
SPLM = mat_toon('#e8f2ff', 0.2, 0.4, emit='#c8dcff', emit_s=1.4)
SPL = [obj('csplash', g_sphere(1.0, 10, 7), SPLM, (0, 0, 0), parent=ROOT, ink=0.003, smooth=True, shadow=False, share='csplash') for _ in range(36)]
SPLR = [obj('csplr', g_ring(0.92, 1.0, 40), SPLM, (0, 0, 0), (-P2, 0, 0), ROOT, ink=0, shadow=False, share='csplr') for _ in range(3)]
RIPC = [obj('crip', g_ring(0.9, 1.0, 20), mat_toon('#a8c0ff', 0.2, 0.3, emit='#8aa8ff', emit_s=1.0), (CR.uniform(-14, 14), -0.1, CR.uniform(-20, -7)), (-P2, 0, 0), CG, ink=0, shadow=False, share='crip') for _ in range(18)]
RIPPH = [CR.uniform(0, 1) for _ in RIPC]
ZAP = spark_pool(None, 18, '#bfe8ff', 6)
SRING = [obj('csring', g_torus(1.0, 0.03, 40, 6), mat_emit('#ff5a3a', 2.5), (0, 0, 0), parent=ROOT, ink=0, shadow=False, share='csring') for _ in range(4)]
MOONC = bpy.data.lights.new('cmoonl', 'SPOT'); MOONC.energy = 30000; MOONC.color = (0.55, 0.68, 1.0); MOONC.spot_size = math.radians(80); MOONC.spot_blend = 0.6; MOONC.shadow_soft_size = 0.5
_cm = bpy.data.objects.new('cmoonl', MOONC); S.collection.objects.link(_cm); _cm.parent = CG; _cm.location = (-8, 26, -18)
_cmt = bpy.data.objects.new('cmoont', None); S.collection.objects.link(_cmt); _cmt.parent = CG; _cmt.location = (1, 0, 0)
_c = _cm.constraints.new('TRACK_TO'); _c.target = _cmt; _c.track_axis = 'TRACK_NEGATIVE_Z'; _c.up_axis = 'UP_Y'
CAMPL = [lamp(CG, -2, 9.0, 6.0, 900, (0.55, 0.65, 1.0), 4.0), lamp(CG, 6, 7.0, -3.0, 700, (0.6, 0.7, 1.0), 4.0), lamp(CG, -6, 10.0, -6.0, 900, (0.5, 0.6, 1.0), 5.0),
         lamp(CG, 2, 3.0, 2.0, 160, (0.6, 0.7, 1.0), 3.0)]
GLOWL = lamp(ROOT, 0, -50, 0, 0, (1.0, 0.25, 0.15), 1.5)   # red light from Siren Head's horns (placed per frame)
def anim_camp(f):
    t = f / 30.0
    tb = FXS.get('tbreak') or [0, 0, 0]
    for i, TP in enumerate(TBRK):
        a_ = tb[i] if i < len(tb) else 0; TP.rotation_euler = (0, 0, math.radians(-a_))
    for o_, ph in zip(RIPC, RIPPH):
        u = (t * 0.6 + ph) % 1.0; s_ = 0.2 + 1.4 * u; o_.scale = (s_, s_, 1); o_.hide_render = u > 0.9
    for o_, (x_, y_, z_, ph) in zip(FFLY, FFP):
        o_.location = (x_ + 0.4 * math.sin(t * 0.7 + ph), y_ + 0.25 * math.sin(t * 1.3 + ph * 2), z_ + 0.4 * math.cos(t * 0.6 + ph)); o_.hide_render = (math.sin(t * 2.1 + ph * 3) < -0.3)
    cs = FXS.get('csiren', 0.0); CSH.rotation_euler = (0, t * 3.0 * (cs > 0), 0.03 * cs * math.sin(t * 60))
    rd = FXS.get('radio', 0.0); RDIAL.hide_render = rd < 0.05; RADL.data.energy = 40 * rd * (0.7 + 0.3 * math.sin(t * 23))
    gl = FXS.get('glass')
    for o_ in PANES: o_.hide_render = gl is not None
    if gl is not None:
        g_t = gl['t']
        for k, o_ in enumerate(SHARDS):
            src = gl['src'][k % len(gl['src'])]; rr = _cr.Random(900 + k)
            v = (rr.uniform(-1.2, 1.2), rr.uniform(1.0, 3.2), rr.uniform(-1.2, 1.2)); tt = g_t * (0.8 + 0.4 * rr.random())
            y_ = src[1] + v[1] * tt - 4.9 * tt * tt
            o_.hide_render = y_ < 0.01 or g_t > 2.5
            o_.location = (src[0] + v[0] * tt * 2.2, max(0.01, y_), src[2] + v[2] * tt * 2.2); o_.rotation_euler = (tt * 9 + k, tt * 7, k)
    else:
        for o_ in SHARDS: o_.hide_render = True
    sp = FXS.get('splash')
    if sp:
        s_t = sp['t']; p = sp['pos']
        for k, o_ in enumerate(SPL):
            rr = _cr.Random(700 + k); a_ = rr.uniform(0, math.tau); r0 = rr.uniform(0.5, 4.5) * sp.get('w', 1.0)
            vy = rr.uniform(5, 11) * sp.get('v', 1.0); y_ = vy * s_t - 4.9 * s_t * s_t; o_.hide_render = y_ < -0.1 or s_t > 3.0
            sz = rr.uniform(0.25, 0.6) * (1 + s_t) * sp.get('sz', 1.0)
            o_.location = (p[0] + math.cos(a_) * r0 * (1 + s_t * 0.6) * (1 if k % 2 else 0.6), max(-0.1, y_), p[2] + math.sin(a_) * r0 * 0.6 * (1 + s_t * 0.6)); o_.scale = (sz, sz * 1.3, sz)
        for k, o_ in enumerate(SPLR):
            u = s_t * 0.8 - k * 0.3; o_.hide_render = not (0 < u < 2.5); s2 = 1 + 7 * max(0, u); o_.location = (p[0], -0.08, p[2]); o_.scale = (s2 * 1.4, s2, 1)
    else:
        for o_ in SPL + SPLR: o_.hide_render = True
    zp = FXS.get('zap'); run_sparks(ZAP, tuple(zp) if zp else (0, -50, 0), f, zp is not None, 0.5, 0.04, 0.08)
    sr = FXS.get('srings')
    for k, o_ in enumerate(SRING):
        if not sr: o_.hide_render = True; continue
        u = ((t * 1.6 + k / len(SRING)) % 1.0); o_.hide_render = False; c_ = sr['pos']; d_ = sr['dir']
        o_.location = (c_[0] + d_[0] * u * 6, c_[1] + d_[1] * u * 6, c_[2] + d_[2] * u * 6); s2 = 0.5 + 3.5 * u; o_.scale = (s2, s2, s2)
        o_.rotation_mode = 'QUATERNION'; o_.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(d_))
    gp = FXS.get('glow')
    if gp: GLOWL.location = tuple(gp['pos']); GLOWL.data.energy = gp['e']
    else: GLOWL.data.energy = 0
    bl = FXS.get('blood')
    if bl: _flyers(BDROP, bl['pos'], bl['t'], 11 + int(bl.get('seed', 0)), bl.get('spd', 2.4), 6.0, tuple(bl.get('out', (0, 0, 0))))
    else:
        for o_ in BDROP: o_.hide_render = True
    anim_pool(f)
ANIM['camp'] = anim_camp

# ================================================================== THE REMATCH (camp set additions) ==================================================================
# Jason's flight line runs along +x at z -2.5: three sheds (S1..S3 at x 0.6 / 3.6 / 6.6, walls at x +-0.9 break open) and a canoe at x 9.2.
# The dock runs into the lake from (12.6, -4.6) to z -13. The leg pine stands at (15.0, -0.6). The woodshed corner (log walls) at x 12.2..14.2,
# z 1.0..3.0 (inside corner at (14.0, 2.8)). A third canoe on the shore at (7.8, -5.0) for the campers to hide behind.
SHX = (0.6, 3.6, 6.6); SHZ = -2.5
XWALL = []      # [(intact, [broken pieces]) ...] 6 walls in order of impact: S1 west, S1 east, S2 west, ...
XDEB = []       # plank debris per wall
PLANKM = mat_toon('#8a6440', 0.85, 0.03); PLANKD = mat_toon('#5e4028', 0.85, 0.03); SPLIN = mat_toon('#d8c29a', 0.9, 0.0)
for i, cx in enumerate(SHX):
    g = grp(f'xshed{i}', (cx, 0, SHZ), parent=CG)
    for sz in (-1, 1): obj(f'xshs{i}' if sz < 0 else f'yshs{i}', g_box(1.8, 2.1, 0.1), WOODC, (0, 1.05, sz * 1.25), parent=g, ink=0.006)   # the +z side wall + roofs may hide for a cutaway
    for sz in (-1, 1): obj(f'yshr{i}', g_box(2.1, 0.1, 1.55), ROOFC, (0, 2.42, sz * 0.66), (sz * 0.55, 0, 0), g, ink=0.006)
    for sx in (-1, 1):
        obj(f'xshg{i}', g_box(0.1, 0.62, 1.9), WOODC, (sx * 0.9, 2.36, 0), parent=g, ink=0.004).scale = (1, 1, 1)
        W0 = obj(f'xshw{i}', g_box(0.1, 2.1, 2.5), WOODC, (sx * 0.9, 1.05, 0), parent=g, ink=0.006)
        BR = grp(f'xshb{i}', (sx * 0.9, 0, 0), parent=g)
        obj(f'xshb{i}a', g_box(0.1, 0.35, 2.5), WOODC, (0, 0.175, 0), parent=BR, ink=0.006)
        obj(f'xshb{i}b', g_box(0.1, 0.36, 2.5), WOODC, (0, 1.92, 0), parent=BR, ink=0.006)
        for sz in (-1, 1): obj(f'xshb{i}c', g_box(0.1, 1.4, 0.62), WOODC, (0, 1.05, sz * 0.94), parent=BR, ink=0.006)
        rr = _cr.Random(40 + i * 2 + (sx > 0))
        for k in range(14):   # jagged splinters round the hole
            side = k % 4; u = rr.uniform(-0.9, 0.9)
            if side == 0: loc = (0, 0.35, u * 0.62); rot = (rr.uniform(-0.4, 0.4), 0, 0); dim = (0.08, rr.uniform(0.12, 0.3), 0.05)
            elif side == 1: loc = (0, 1.74, u * 0.62); rot = (rr.uniform(-0.4, 0.4), 0, 0); dim = (0.08, rr.uniform(0.12, 0.3), 0.05)
            else: loc = (0, 1.05 + u * 0.7, (-0.63 if side == 2 else 0.63)); rot = (rr.uniform(-0.5, 0.5) + P2, 0, 0); dim = (0.08, rr.uniform(0.12, 0.28), 0.05)
            obj(f'xshb{i}s', g_box(*dim), SPLIN, loc, rot, BR, ink=0.003)
        for c_ in [BR] + list(BR.children_recursive): c_.hide_render = True
        XWALL.append((W0, BR))
        XDEB.append([obj('xdeb', g_box(0.07, 0.55, 0.025), PLANKM if k % 2 else PLANKD, (0, -9, 0), parent=CG, ink=0.003, share='xdeb%d' % (k % 2)) for k in range(12)])
    obj(f'xshf{i}', g_box(1.8, 0.04, 2.5), mat_tex('planks', rep=(1, 1)), (0, 0.02, 0), parent=g, ink=0)
# the canoe on the flight line (lengthwise along z) and its two halves
XCAN = grp('xcanoe', (9.2, 0.16, SHZ), parent=CG)
XCANW = obj('xcanw', g_rbox(0.7, 0.3, 3.4, 0.15, 3), mat_toon('#2a8a6a', 0.6, 0.1), (0, 0, 0), parent=XCAN, ink=0.005)
XCH = []
for sz in (-1, 1):
    h_ = grp('xcanh', (0, 0, sz * 0.85), parent=XCAN)
    obj('xcanhm', g_rbox(0.7, 0.3, 1.6, 0.12, 3), mat_toon('#2a8a6a', 0.6, 0.1), (0, 0, 0), parent=h_, ink=0.005)
    obj('xcanhs', g_box(0.62, 0.22, 0.05), SPLIN, (0, 0, -sz * 0.8), parent=h_, ink=0.003)
    XCH.append(h_)
    for c_ in [h_] + list(h_.children_recursive): c_.hide_render = True
obj('ccanoe3', g_rbox(0.7, 0.3, 3.4, 0.15, 3), mat_toon('#d8a02a', 0.6, 0.1), (7.8, 0.16, -5.0), (0, -0.25, 0), CG, ink=0.005)
# the dock
XDK = grp('xdock', (12.6, 0, 0), parent=CG)
for k in range(34): obj('xdkp', g_box(1.6, 0.06, 0.24), mat_tex('planks', rep=(1, 0.2)), (0, 0.36, -4.6 - k * 0.25), parent=XDK, ink=0.003)
for z_ in (-4.8, -6.8, -8.8, -10.8, -12.6):
    for sx in (-1, 1): obj('xdkpost', g_cyl(0.08, 0.08, 1.3, 8), mat_toon('#3e2a1a'), (sx * 0.72, -0.2, z_), parent=XDK, ink=0.004)
for sx in (-1, 1): obj('xdkrail', g_box(0.08, 0.08, 8.4), mat_toon('#5a4028'), (sx * 0.76, 0.42, -8.8), parent=XDK, ink=0.003)
# the leg pine
XPINE = _cpine(15.0, -0.6, 8.2, PINEC3)
# the woodshed corner: two stacked-log walls + a slanted plank roof (096 sits in the inside corner at (14.0, 2.8))
XWS = grp('xwshed', (0, 0, 0), parent=CG)
for k in range(7):
    obj('xwlog', g_cyl(0.12, 0.12, 2.2, 9), mat_tex('logs', rep=(1, 1)), (13.2, 0.12 + k * 0.23, 3.05), (0, 0, P2), XWS, ink=0.003)
    obj('xwlog', g_cyl(0.12, 0.12, 2.2, 9), mat_tex('logs', rep=(1, 1)), (14.25, 0.12 + k * 0.23, 2.0), (P2, 0, 0), XWS, ink=0.003)
obj('ywroof', g_box(2.4, 0.08, 2.4), mat_tex('planks', rep=(1, 1)), (13.2, 1.95, 2.0), (-0.18, 0, 0.12), XWS, ink=0.004)
for x_, z_ in ((12.1, 0.9), (12.1, 3.0), (14.3, 0.9)): obj('ywpost', g_cyl(0.06, 0.06, 1.9, 8), mat_toon('#3e2a1a'), (x_, 0.95, z_), parent=XWS, ink=0.003)
def anim_rematch(f):
    t = f / 30.0; xh = FXS.get('xhit') or []
    for w_, (W0, BR) in enumerate(XWALL):
        ht = xh[w_] if w_ < len(xh) else None; on = ht is not None and ht >= 0
        W0.hide_render = on
        for c_ in [BR] + list(BR.children_recursive): c_.hide_render = not on
        bpy.context.view_layer.update()
        c0 = ROOT.matrix_world.inverted() @ W0.matrix_world.translation
        for k, o_ in enumerate(XDEB[w_]):
            if not on or ht > 6.0: o_.hide_render = True; continue
            rr = _cr.Random(1000 + w_ * 31 + k)
            v = (rr.uniform(2.5, 6.5), rr.uniform(0.8, 4.0), rr.uniform(-2.2, 2.2)); p0 = (c0.x, 0.5 + rr.uniform(0.0, 1.3), c0.z + rr.uniform(-0.6, 0.6))
            tl = (v[1] + math.sqrt(v[1] * v[1] + 19.6 * p0[1])) / 9.8; tt = min(ht, tl)
            o_.hide_render = False
            o_.location = (p0[0] + v[0] * tt, max(0.02, p0[1] + v[1] * tt - 4.9 * tt * tt), p0[2] + v[2] * tt)
            sp = tt * rr.uniform(6, 14); o_.rotation_euler = (sp + k, sp * 0.7, (P2 if ht >= tl else sp * 0.5))
    ct = FXS.get('xcanoe'); split = ct is not None and ct >= 0
    XCANW.hide_render = split
    for i_, h_ in enumerate(XCH):
        for c_ in [h_] + list(h_.children_recursive): c_.hide_render = not split
        if split:
            sz = -1 if i_ == 0 else 1; tt = min(ct, 0.7); y_ = max(0.0, 2.6 * tt - 4.9 * tt * tt)
            h_.location = (1.8 * tt, y_, sz * (0.85 + 1.6 * tt)); h_.rotation_euler = (sz * 2.4 * tt, 1.2 * tt * sz, 0.6 * tt)
_acamp3 = ANIM['camp']
def _anim_camp3(f): _acamp3(f); anim_rematch(f)
ANIM['camp'] = _anim_camp3
# ================================================================== TENTACLES, THE DESK LAMP, FLOATING CARDS (world space) ==================================================================
TENTS = make_tents('tent', 4)
WLAMP = grp('wlamp', (0, 0, 0))
obj('wlb', g_cyl(0.09, 0.1, 0.03, 16), mat_toon('#2a2a30'), (0, 0.015, 0), parent=WLAMP, ink=0.003)
obj('wls', g_cyl(0.012, 0.012, 0.38, 8), mat_toon('#2a2a30'), (0, 0.2, 0), parent=WLAMP, ink=0.003)
obj('wlh', g_cone(0.11, 0.14, 16, True), mat_toon('#e8443c', 0.5, 0.2), (0, 0.4, 0.04), (0.5, 0, 0), WLAMP, ink=0.004)
obj('wlbulb', g_sphere(0.035, 10, 8), mat_emit('#fff2c0', 5), (0, 0.37, 0.07), parent=WLAMP, ink=0)
LMPD = bpy.data.lights.new('lmpl', 'POINT'); LMPD.energy = 25; LMPD.color = (1.0, 0.85, 0.55); LMPD.shadow_soft_size = 0.08
_ll = bpy.data.objects.new('lmpl', LMPD); S.collection.objects.link(_ll); _ll.parent = WLAMP; _ll.location = (0, 0.33, 0.12)
HCARDS = {}
for tx, w, h in tuple((n_, 1.0, 1.0) for n_ in ('fx_burst', 'fx_smash', 'fx_crash', 'fx_slam', 'fx_crunch', 'fx_rip', 'fx_scream', 'fx_slash', 'fx_bam', 'fx_thud', 'fx_crack', 'fx_whack',
                 'fx_kaboom', 'fx_squelch', 'fx_kick', 'fx_qmark', 'fx_smear', 'fx_stab', 'fx_shnk', 'fx_giggle', 'fx_fwoosh', 'fx_grab', 'fx_shlick', 'fx_whump', 'fx_slice', 'fx_catch', 'fx_chop', 'fx_squish', 'fx_wham', 'fx_snap', 'fx_static', 'fx_hack', 'fx_eee', 'fx_splash', 'fx_zap', 'fx_stomp', 'fx_wail', 'fx_land')) + (('name_jason', 1.6, 0.4), ('name_shy', 1.6, 0.4), ('name_jeff', 1.6, 0.4), ('name_siren', 1.6, 0.4), ('tag_help', 1.6, 0.4), ('tag_40ft', 1.0, 0.5), ('tag_vs', 1.0, 0.5), ('tag_x6', 1.0, 0.5), ('tag_sleep', 1.6, 0.4), ('tag_cantdie', 1.5, 0.5), ('tag_dontlook', 1.5, 0.5),
                 ('tag_time', 1.5, 0.5), ('winner', 1.0, 0.5), ('winner_096', 1.0, 0.5), ('clock307', 1.0, 0.5), ('phone_load', 0.5625, 1.0), ('phone_face', 0.5625, 1.0), ('fx_bloodscreen', 0.5625, 1.0), ('black', 1.0, 1.0), ('black2', 1.0, 1.0)):
    G = grp('card_' + tx, (0, 0, 0)); obj('cardp_' + tx, g_plane(w, h), mat_tex(tx, alpha=tx not in ('black', 'black2', 'clock307', 'phone_load', 'phone_face'), unlit=True), (0, 0, 0), parent=G, ink=0, shadow=False); HCARDS[tx] = G
DUST = puff_pool(None, 10, '#cdbfa8')
def anim_world(f):
    t = f / 30.0; tn = FXS.get('tent')
    du = FXS.get('dust'); run_steam(DUST, du['pos'] if du else (0, -9, 0), f, du is not None, (0.0, 0.0), du.get('s', 0.16) if du else 0.16, 0.45, 0.6, 0.08)
    pose_tents(TENTS, (0, -9, 0), 0, 0, t)
    lp = FXS.get('lamp')
    if lp: WLAMP.location = tuple(lp['pos']); WLAMP.rotation_mode = 'ZXY'; WLAMP.rotation_euler = tuple(math.radians(v) for v in lp.get('rot', (0, 0, 0)))
    show(WLAMP, lp is not None); LMPD.energy = (25 if FXS.get('lampon', 1) else 0) if lp else 0
    for o_ in WLAMP.children:
        if o_.name.startswith('wlbulb'): o_.hide_render = not FXS.get('lampon', 1)
    on = {c['tex']: c for c in FXS.get('cards', [])}
    for tx, G in HCARDS.items():
        c = on.get(tx); show(G, c is not None)
        if c is None: continue
        G.location = tuple(c['pos']); s_ = max(0.001, c.get('s', 1.0)); G.scale = (s_, s_, s_)
        G.rotation_mode = 'ZXY'; G.rotation_euler = (math.radians(c.get('pitch', 0)), math.radians(c.get('yaw', 0)), math.radians(c.get('roll', 0)))
# ---- atmospheric haze (non-scattering, set-coloured)
_W = bpy.context.scene.world; _wnt = _W.node_tree
_wout = [n_ for n_ in _wnt.nodes if n_.type == 'OUTPUT_WORLD'][0]
HAZE = _wnt.nodes.new('ShaderNodeVolumePrincipled'); _wnt.links.new(HAZE.outputs[0], _wout.inputs['Volume'])
HAZE.inputs['Color'].default_value = (0, 0, 0, 1); HAZE.inputs['Density'].default_value = 0.0
try:
    S.eevee.volumetric_start = 1.0; S.eevee.volumetric_end = 80.0; S.eevee.volumetric_tile_size = '16'; S.eevee.volumetric_samples = 16
except Exception: pass
SET_HAZE = {'stage': (0.012, '#3a2a6a'), 'house': (0.006, '#7f9cff'), 'lake': (0.012, '#6f8cff')}
def set_haze(setname):
    d_, col_ = SET_HAZE.get(setname, (0.0, '#ffffff')); c_ = hexc(col_)
    HAZE.inputs['Density'].default_value = d_
    HAZE.inputs['Emission Color'].default_value = c_; HAZE.inputs['Emission Strength'].default_value = d_ * 0.85
def animate_sets(f, setname):
    sun.rotation_euler = (math.radians(50), 0, math.radians(-25))
    for o_ in FXG.children_recursive: o_.hide_render = True
    set_haze(setname)
    if setname in ANIM: ANIM[setname](f)
    anim_world(f)

# Blender stage, part 5: key/fill light, 2D character cards (emission + alpha, billboarded to camera), camera.
# ---------------- character cards ----------------
CM = 2.25
CARD_BM = None
CARDS = []
def card_mat(i):
    m = bpy.data.materials.new(f'card{i}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeTexImage'); t.name = 'IMG'; t.interpolation = 'Linear'
    e = nt.nodes.new('ShaderNodeEmission'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(t.outputs['Color'], e.inputs[0]); e.inputs[1].default_value = 2 ** -0.45
    nt.links.new(t.outputs['Alpha'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    set_render_method(m, 'DITHERED')
    return m
def get_card(i):
    while len(CARDS) <= i:
        k = len(CARDS); bm = g_plane(CM * 0.6, CM); bmesh.ops.translate(bm, vec=(0, CM / 2 - CM * 0.025, 0), verts=bm.verts)
        o = obj(f'card{k}', bm, card_mat(k), parent=ROOT, ink=0); CARDS.append(o)
    return CARDS[i]

# ---------------- camera ----------------
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.clip_start = 0.05; camd.clip_end = 400; camd.dof.use_dof = True
def B(p): return Vector((p[0], -p[2], p[1]))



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
def pose_shy(D, pos, yaw, t, arms='hang', walk=0.0, run=0.0, hunch=0.25, scream=0.0, show=True, hands=None, head_turn=0.0, crouch=0.15, hand_axes=None, curl=(0.0, 0.0), elbows=1.0, sit=0.0):
    G = D['G']; G.location = pos; G.rotation_euler = (0, math.radians(yaw), 0)
    for o_ in G.children_recursive: o_.hide_render = not show
    if not show: return
    gait = max(walk, run); ph = t * (7.0 if run > walk else 4.0)
    P = Vector((0, 1.12 - 0.12 * crouch + 0.03 * gait * abs(math.sin(ph)), 0.04 * run)); P.y = P.y + (0.24 - P.y) * sit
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
        foot = foot.lerp(Vector((sx * 0.26, 0.05, 0.62)), sit)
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
MACH_PREV = [None]
def pose_jason(D, pos, yaw, t, arms='hang', walk=0.0, hunch=0.12, head_turn=0.0, head_tilt=0.0, mask=1.0, swing=0.0, hands=None,
               lean=0.0, crouch=0.0, show=True, breathe=1.0, run=0.0, mach_roll=1.57, kick=0.0, kneel=0.0, arms_prev=None, arms_u=1.0, hands_prev=None, sit=0.0):
    G = D['G']; G.location = pos; G.rotation_euler = (0, math.radians(yaw), 0)
    for o_ in G.children_recursive: o_.hide_render = not show
    D['blood'].hide_render = True
    if not show: return
    gait = max(walk, run); ph = t * (D.get('run_rate', 6.5) if run > walk else 4.2)
    P = Vector((0, D.get('hip_y', 1.02) - 0.18 * crouch - 0.44 * kneel + 0.025 * gait * abs(math.sin(ph)), 0.0))
    if sit > 0: P = P.lerp(Vector((0, 0.56, -0.12)), min(1.0, sit))   # sitting: pelvis down and back onto the seat
    hu = hunch + 0.15 * run + lean; sp = Vector((0, math.cos(hu), math.sin(hu)))
    tw = 0.0
    if arms == 'swing': tw = (0.55 - 1.25 * max(-0.1, min(1.15, swing)))   # shoulders wind back for the wind-up, drive through on the slash
    C = P + sp * 0.36; Hd = C + sp * 0.5 + Vector((0, 0.05, 0.04))
    br = 0.012 * breathe * math.sin(t * 2.1)
    D['pelvis'].location = P + Vector((0, 0.02, 0)); D['belt'].location = P + sp * 0.12
    D['belt'].rotation_mode = 'XYZ'; D['belt'].rotation_euler = (hu, 0, 0)
    D['chest'].location = C + sp * 0.06; D['chest'].rotation_mode = 'XYZ'; D['chest'].rotation_euler = (hu, tw * 0.5, 0)
    D['chest'].scale = (1 + br, 1 + br, 1 + br)
    D['head'].location = Hd; D['head'].rotation_mode = 'XYZ'
    D['head'].rotation_euler = (math.radians(head_tilt) + 0.6 * hu, math.radians(head_turn) + tw * 0.3, 0.03 * math.sin(t * 0.9))
    from mathutils import Euler as _E
    ne = Vector(D.get('neck_end', (0, -0.12, -0.02)))   # the neck always ends inside the (rotated) head, so the head stays attached
    _place(D['segs']['neck'], C + sp * 0.33, Hd + _E(D['head'].rotation_euler, 'XYZ').to_matrix() @ ne)
    D['mask'].hide_render = mask < 0.5
    for o_ in D['mask'].children: o_.hide_render = mask < 0.5
    for i, sd in enumerate('LR'):
        sx = -1 if sd == 'L' else 1; ph2 = ph + (0 if sd == 'L' else math.pi)
        hip = P + Vector((sx * D.get('hipw', 0.13), -0.06, 0))
        if 'hp' + sd in D['knobs']: D['knobs']['hp' + sd].location = hip
        fz = (D.get('run_stride', 0.36) if run > walk else 0.26) * gait * math.sin(ph2); fy = 0.12 * gait * max(0, math.cos(ph2))
        foot = Vector((sx * 0.17, 0.07 + fy, fz + 0.02))
        if sit > 0: foot = foot.lerp(Vector((sx * 0.15, 0.07, 0.34)), min(1.0, sit))
        if sd == 'R' and kick > 0: foot = foot.lerp(Vector((0.12, 0.62, 0.78)) if kick <= 1 else Vector((0.12, 0.5, 0.95)), min(1.0, kick))
        pole_ = D.get('kpole', (0, 0, 1))
        if kneel > 0:
            fk = Vector((0.17, 0.06, -0.44)) if sd == 'R' else Vector((-0.17, 0.07, 0.36))
            foot = foot.lerp(fk, min(1.0, kneel)); pole_ = (0, -0.6, 1) if sd == 'R' else (0, 0.3, 1)
        K, F = _ik2(hip, foot, 0.5, 0.5, pole_)
        _place(D['segs']['th' + sd], hip, K); _place(D['segs']['sh' + sd], K, F); D['knobs']['kn' + sd].location = K
        D['foot'][sd].location = F + Vector((0, -0.01, 0.06)); D['foot'][sd].rotation_euler = (0, 0, 0)
    cz, sz = math.cos(tw * 0.5), math.sin(tw * 0.5)
    rot = lambda v: Vector((v.x * cz + v.z * sz, v.y, -v.x * sz + v.z * cz))
    mach = None
    for i, sd in enumerate('LR'):
        sx = -1 if sd == 'L' else 1; S_ = C + sp * 0.24 + rot(Vector((sx * D.get('shw', 0.3), 0, 0)))
        D['shp'][sd].location = S_ + Vector((0, 0.1, 0))
        sw = 0.25 * gait * math.sin(ph + (math.pi if sd == 'L' else 0))
        def _tg(arms, hands, mach=None):
            if arms == 'raise':
                tg = (0.38, 2.2, -0.08)
                if sd == 'L': tg = hands[0] if hands else (-0.42, 1.05, 0.28)
                mach = (0.0, 0.5, -0.9)
            elif arms == 'swing':   # wide flat slash with the arm at full length, measured from the (twisting) right shoulder
                u_ = max(-0.1, min(1.15, swing)); q_ = max(0.0, u_) / 1.15
                KD = [(0.0, (0.25, 0.75, -0.6)), (0.3, (0.85, 0.2, 0.2)), (0.55, (0.45, -0.05, 0.9)), (0.8, (-0.45, -0.15, 0.88)), (1.0, (-0.85, -0.3, 0.45))]
                for (q0, a0), (q1, a1) in zip(KD, KD[1:]):
                    if q0 <= q_ <= q1:
                        w_ = (q_ - q0) / (q1 - q0); w_ = w_ * w_ * (3 - 2 * w_); dv = Vector(a0).normalized().lerp(Vector(a1).normalized(), w_).normalized(); break
                if sd == 'R':
                    tg = tuple(S_ + dv * 0.8)
                    mach = tuple((dv + Vector((0, 0.15, 0))).normalized())
                else: tg = (-0.4, 1.0 + 0.1 * q_, 0.32 - 0.1 * q_)
            elif arms == 'chop':      # overhead diagonal chop: fist rides a vertical arc from up-behind to low-front-left, blade radial
                th = math.radians(125 - 165 * swing)
                tg = (0.38 - 0.55 * min(1.0, max(0.0, swing)), 1.58 + 0.7 * math.sin(th), 0.7 * math.cos(th)) if sd == 'R' else (-0.42, 1.0 + 0.1 * swing, 0.3)
                mach = (-0.35 * swing, math.sin(th), math.cos(th))
                if sd == 'L' and hands: tg = hands[0]
            elif arms == 'grab': tg = (sx * 0.22, 1.42, 0.62)
            elif arms == 'hands' and hands: tg = hands[i]
            else: tg = (sx * (D.get('shw', 0.3) + 0.1), D.get('hang_y', 0.62), 0.1 + sw)
            return tg, mach
        tg, mach = _tg(arms, hands)
        if arms_prev is not None and arms_u < 1.0:   # in-between: ease from the old arm pose to the new one along an outward arc
            tg0, m0 = _tg(arms_prev, hands_prev if hands_prev else hands)
            u_ = arms_u; arc = math.sin(math.pi * u_)
            tg = tuple(a0 + (a1 - a0) * u_ for a0, a1 in zip(tg0, tg)); tg = (tg[0] + sx * 0.12 * arc, tg[1] + 0.08 * arc, tg[2] + 0.18 * arc)
            if sd == 'R': MACH_PREV[0] = m0
        T = Vector(tg) + Vector((0, 0.01 * math.sin(t * 2 + i), 0))
        pole = (sx * D.get('pole_x', 0.5), -0.4, -0.6) if arms == 'hang' else (sx * 0.8, -0.5, -0.3)
        if arms == 'swing' and sd == 'R':   # elbow points down and away from the body all through the slash
            q2 = max(0.0, min(1.0, swing / 1.15)); pole = (0.7 - 0.9 * q2, -1.0, -0.35 + 0.2 * q2)
        if arms == 'hands' and sd == 'L' and hands and hands[0][1] > 1.2: pole = (-0.9, -0.6, 0.1)   # raised hand (catch): elbow out to the side, not back
        E, W_ = _ik2(S_, T, D.get('arm', 0.42), D.get('arm', 0.42), pole)
        if 'so' + sd in D['knobs']: D['knobs']['so' + sd].location = S_
        if 'wr' + sd in D['knobs']: D['knobs']['wr' + sd].location = W_
        _place(D['segs']['ua' + sd], S_, E); _place(D['segs']['fa' + sd], E, W_); D['knobs']['el' + sd].location = E
        cf = D['knobs']['cf' + sd]; cf.location = E + (W_ - E).normalized() * 0.05; cf.rotation_mode = 'QUATERNION'
        cf.rotation_quaternion = Vector((0, 1, 0)).rotation_difference((W_ - E).normalized())
        h = D['hand'][sd]; h.location = W_; h.rotation_mode = 'QUATERNION'
        h.rotation_quaternion = Vector((0, -1, 0)).rotation_difference((W_ - E).normalized())
        h.scale = (1.0, 1.0, 1.0)
    # machete: blade direction in G space (default: hanging down-forward from the fist)
    fa = (D['hand']['R'].location - D['knobs']['elR'].location).normalized()
    bd = Vector(mach).normalized() if mach else (fa * 0.55 + Vector((0, 0, 1))).normalized()
    if arms_prev is not None and arms_u < 1.0:
        m0 = MACH_PREV[0]; b0 = Vector(m0).normalized() if m0 else (fa * 0.55 + Vector((0, 0, 1))).normalized()
        bd = b0.lerp(bd, arms_u).normalized()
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

# Ticci Toby: wiry teen proxy (~1.8 m) in the locked house look: flat white head, dot eyes + thick angled brows (seen through
# round orange goggles), a dark mouth guard with a vent grille, messy brown hair under a mustard hoodie (hood up), dark jeans,
# sneakers, small white hands, and a hatchet in each hand. Same dict keys as make_jason, so pose_jason() drives it.
# make_toby(name) -> dict ; set_toby_hatchets(D, l, r) shows/hides each hatchet ; set_toby_cut(D, armL, armR, head) hides lost parts
# and shows bloody stumps ; set_toby_brows(D, angry) tilts the brows.
TOBY_SC = (0.92, 0.92, 0.92)
def _hatchet(name, parent, WOOD, STEEL, GRIP, BLOODM):
    """Hatchet in a grip group: handle runs along local +z from the fist, the axe head at the far end, edge facing local +y."""
    g = grp(name, parent=parent)
    _o(name + '_hdl', g_cyl(0.017, 0.02, 0.46, 10), WOOD, loc=(0, 0, 0.16), rot=(math.pi / 2, 0, 0), parent=g, smooth=True, ink=0.004)
    _o(name + '_wrap', g_cyl(0.022, 0.022, 0.1, 10), GRIP, loc=(0, 0, -0.02), rot=(math.pi / 2, 0, 0), parent=g, smooth=True, ink=0.003)
    bm_ = bmesh.new()   # flat axe head: a poll behind the handle, a flared bit with a curved edge in front (+y)
    P_ = [(0, -0.035, 0.32), (0, -0.035, 0.4), (0, 0.04, 0.405), (0, 0.11, 0.44), (0, 0.135, 0.38), (0, 0.12, 0.3), (0, 0.04, 0.33)]
    vs = [bm_.verts.new((x - 0.011, y, z)) for x, y, z in P_] + [bm_.verts.new((x + 0.011, y, z)) for x, y, z in P_]
    n_ = len(P_); bm_.faces.new(vs[:n_]); bm_.faces.new(vs[n_:][::-1])
    for i in range(n_): j = (i + 1) % n_; bm_.faces.new((vs[i], vs[j], vs[n_ + j], vs[n_ + i]))
    _o(name + '_head', bm_, STEEL, parent=g, ink=0.005)
    _o(name + '_edge', g_box(0.024, 0.006, 0.1), mat_toon('#eef2f5', 0.2, 0.7, emit='#eef2f5', emit_s=0.4), loc=(0, 0.13, 0.37), rot=(0.25, 0, 0), parent=g, ink=0)
    b = _o(name + '_bld', _ell(1.0, (0.014, 0.03, 0.04)), BLOODM, loc=(0, 0.11, 0.37), parent=g, smooth=True, ink=0)
    b.hide_render = True
    return g, b
def make_toby(name='toby'):
    D = {'name': name, 'shw': 0.2, 'arm': 0.36, 'hang_y': 0.6, 'hipw': 0.1, 'pole_x': 0.4, 'neck_end': (0, -0.1, -0.02)}
    G = grp(name); D['G'] = G; G.scale = TOBY_SC
    HO = mat_toon('#b5832e', 0.95, 0.03); HOd = mat_toon('#8a5f1c', 0.95, 0.03); HOi = mat_toon('#3a2610', 0.95, 0.02)
    JE = mat_toon('#2f3a52', 0.95, 0.03); JEd = mat_toon('#232c40', 0.95, 0.03)
    SK = mat_toon('#f4f1ea', 0.9, 0.03, emit='#f4f1ea', emit_s=0.35); SKd = mat_toon('#d8d2c6', 0.9, 0.03)
    HAIR = mat_toon('#5a3a22', 0.9, 0.04); SHOE = mat_toon('#2a2a2e', 0.8, 0.1); SOLE = mat_toon('#d9d6cf', 0.8, 0.05)
    INK = mat_toon('#101012', 0.6, 0.1); GUARD = mat_toon('#3a3d42', 0.55, 0.3); GUARDd = mat_toon('#1c1e22', 0.6, 0.2)
    LENS = mat_toon('#ff8a1c', 0.25, 0.5, emit='#ff7a10', emit_s=0.55); RIM = mat_toon('#22201e', 0.5, 0.4)
    WOOD = mat_toon('#8a5a32', 0.85, 0.05); STEEL = mat_toon('#9aa2aa', 0.3, 0.6, emit='#9aa2aa', emit_s=0.2); GRIP = mat_toon('#2a1c12', 0.9, 0.02)
    BLOODM = mat_toon('#8a1018', 0.5, 0.15, emit='#7a0a10', emit_s=0.2)
    seg = lambda k, r0, r1, M: _seg(f'{name}_{k}', r0, r1, M, G)
    D['segs'] = {'uaL': seg('uaL', 0.06, 0.052, HO), 'uaR': seg('uaR', 0.06, 0.052, HO),
                 'faL': seg('faL', 0.052, 0.045, HO), 'faR': seg('faR', 0.052, 0.045, HO),
                 'thL': seg('thL', 0.075, 0.062, JE), 'thR': seg('thR', 0.075, 0.062, JE),
                 'shL': seg('shL', 0.06, 0.05, JE), 'shR': seg('shR', 0.06, 0.05, JE),
                 'neck': seg('neck', 0.045, 0.042, SK)}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(r, 12, 8), M, parent=G, smooth=True, ink=0.006)
                  for k, r, M in (('elL', 0.055, HO), ('elR', 0.055, HO), ('knL', 0.066, JE), ('knR', 0.066, JE))}
    for sd in 'LR':   # sleeve cuffs at the wrist side of the elbow, shoulder + hip balls so the limbs always meet the body
        D['knobs']['cf' + sd] = _o(f'{name}_cf{sd}', g_cyl(0.001, 0.001, 0.001, 6), HOd, parent=G, ink=0)
        D['knobs']['so' + sd] = _o(f'{name}_so{sd}', g_sphere(0.064, 12, 8), HO, parent=G, smooth=True, ink=0.006)
        D['knobs']['hp' + sd] = _o(f'{name}_hp{sd}', g_sphere(0.076, 12, 8), JE, parent=G, smooth=True, ink=0.006)
        D['knobs']['wr' + sd] = _o(f'{name}_wj{sd}', g_cyl(0.05, 0.05, 0.05, 12), HOd, parent=G, smooth=True, ink=0.005)
    # torso: slim hoodie with a kangaroo pocket, drawstrings and a zip line
    D['chest'] = grp(name + '_chest', parent=G)
    _o(name + '_torso', _ell(1.0, (0.2, 0.31, 0.135)), HO, parent=D['chest'], smooth=True, ink=0.008)
    _o(name + '_pocket', _ell(1.0, (0.13, 0.065, 0.02)), HOd, loc=(0, -0.17, 0.122), parent=D['chest'], smooth=True, ink=0.004)
    _o(name + '_hem', g_cyl(0.19, 0.19, 0.05, 20), HOd, loc=(0, -0.28, 0), parent=D['chest'], smooth=True, ink=0.005)
    for sx in (-1, 1):
        _o(f'{name}_str{sx}', g_cyl(0.005, 0.005, 0.14, 6), SKd, loc=(sx * 0.035, 0.13, 0.13), parent=D['chest'], ink=0)
        _o(f'{name}_tip{sx}', g_sphere(0.009, 6, 5), INK, loc=(sx * 0.035, 0.06, 0.132), parent=D['chest'], ink=0)
        _o(f'{name}_shoulder{sx}', _ell(1.0, (0.08, 0.07, 0.08)), HO, loc=(sx * 0.17, 0.22, 0), parent=D['chest'], smooth=True, ink=0.007)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.17, 0.11, 0.12)), JE, parent=G, smooth=True, ink=0.007)
    D['belt'] = _o(name + '_belt', g_cyl(0.16, 0.16, 0.04, 20), JEd, parent=G, smooth=True, ink=0.004)
    # head: flat white egg, hood up around it, messy fringe, goggles (dot eyes behind the orange lenses), thick angled brows, mouth guard
    D['head'] = grp(name + '_head', parent=G); D['head'].scale = (1.12, 1.12, 1.12)
    D['face'] = grp(name + '_faceg', parent=D['head'])
    _o(name + '_skull', _ell(1.0, (0.12, 0.145, 0.125)), SK, parent=D['face'], smooth=True, ink=0.008)
    for sx in (-1, 1): _o(f'{name}_ear{sx}', _ell(1.0, (0.015, 0.035, 0.025)), SK, loc=(sx * 0.118, -0.005, 0), parent=D['face'], smooth=True, ink=0.003)
    for k, (x, y, z, rx, rz) in enumerate(((-0.07, 0.1, 0.085, -0.6, 0.5), (-0.02, 0.115, 0.1, -0.7, 0.15), (0.035, 0.112, 0.098, -0.65, -0.25),
                                            (0.08, 0.095, 0.08, -0.55, -0.6), (0.0, 0.135, 0.04, -0.2, 0.0))):
        _o(f'{name}_hair{k}', g_cone(0.04, 0.11, 7), HAIR, loc=(x, y, z), rot=(rx + math.pi, 0, rz), parent=D['face'], smooth=True, ink=0.004)
    _o(name + '_scalp', _ell(1.0, (0.123, 0.08, 0.125)), HAIR, loc=(0, 0.075, -0.004), parent=D['face'], smooth=True, ink=0.005)
    # goggles: strap all round + two round rims with orange lenses; the eyes are black dots drawn just behind each lens
    _o(name + '_gstrap', g_cyl(0.127, 0.127, 0.03, 28), RIM, loc=(0, 0.035, 0), parent=D['face'], smooth=True, ink=0.003)
    D['eyes'] = []
    for sx in (-1, 1):
        ex = sx * 0.047
        _o(f'{name}_rim{sx}', g_cyl(0.04, 0.04, 0.028, 20), RIM, loc=(ex, 0.035, 0.118), rot=(math.pi / 2, 0, 0), parent=D['face'], smooth=True, ink=0.004)
        _o(f'{name}_lens{sx}', g_cyl(0.033, 0.033, 0.006, 20), LENS, loc=(ex, 0.035, 0.133), rot=(math.pi / 2, 0, 0), parent=D['face'], smooth=True, ink=0)
        D['eyes'].append(_o(f'{name}_eye{sx}', g_cyl(0.011, 0.011, 0.003, 12), INK, loc=(ex - sx * 0.004, 0.033, 0.1372), rot=(math.pi / 2, 0, 0), parent=D['face'], ink=0))
        _o(f'{name}_glint{sx}', g_sphere(0.006, 6, 5), mat_emit('#fff4e0', 2.0), loc=(ex - 0.015, 0.05, 0.137), parent=D['face'], ink=0)
    D['brows'] = [_o(f'{name}_brow{sx}', g_box(0.066, 0.02, 0.016), INK, loc=(sx * 0.05, 0.084, 0.15), rot=(0, 0, sx * 0.35), parent=D['face'], ink=0) for sx in (-1, 1)]
    # mouth guard: rounded dark plate over mouth + jaw, with a raised vent and grille slots, strapped behind the ears
    _o(name + '_guard', _ell(1.0, (0.1, 0.06, 0.05)), GUARD, loc=(0, -0.075, 0.09), parent=D['face'], smooth=True, ink=0.006)
    _o(name + '_vent', _ell(1.0, (0.045, 0.035, 0.02)), GUARDd, loc=(0, -0.08, 0.135), parent=D['face'], smooth=True, ink=0.004)
    for k in range(5): _o(f'{name}_slot{k}', g_box(0.005, 0.042, 0.006), INK, loc=((k - 2) * 0.014, -0.08, 0.153), parent=D['face'], ink=0)
    for sx in (-1, 1): _o(f'{name}_gs{sx}', g_box(0.008, 0.016, 0.1), RIM, loc=(sx * 0.105, -0.06, 0.03), rot=(0, sx * 0.35, 0), parent=D['face'], ink=0)
    # the hood: a shell around the back + top of the head, open at the face, with a thick rim
    hood = _ell(1.0, (0.152, 0.178, 0.158))
    kill = [v_ for v_ in hood.verts if v_.co.z > 0.05 + 0.25 * max(0.0, -v_.co.y)]
    bmesh.ops.delete(hood, geom=kill, context='VERTS')
    D['hood'] = _o(name + '_hood', hood, HO, loc=(0, 0.01, -0.02), parent=D['head'], smooth=True, ink=0.007)
    _o(name + '_hoodin', _ell(1.0, (0.14, 0.165, 0.03)), HOi, loc=(0, 0.01, 0.02), parent=D['head'], smooth=True, ink=0)
    D['mask'] = grp(name + '_maskg', parent=D['head']); D['strap'] = D['mask']; D['maskd'] = D['mask']
    D['faceF'] = grp(name + '_faceF', loc=(0, 0, 0.17), parent=D['head'])
    D['shp'] = {sd: grp(f'{name}_shp{sd}', parent=G) for sd in 'LR'}
    # small white hands (mitten + thumb)
    D['hand'] = {}
    for sd in ('L', 'R'):
        w = grp(f'{name}_wr{sd}', parent=G); D['hand'][sd] = w; sx = -1 if sd == 'L' else 1
        _o(f'{name}_fist{sd}', _ell(1.0, (0.042, 0.05, 0.036)), SK, loc=(0, -0.055, 0), parent=w, smooth=True, ink=0.004)
        _o(f'{name}_thumb{sd}', _ell(1.0, (0.014, 0.026, 0.014)), SK, loc=(-sx * 0.034, -0.045, 0.02), parent=w, smooth=True, ink=0.003)
    D['foot'] = {}
    for sd in ('L', 'R'):
        f_ = _o(f'{name}_sh{sd}', _ell(1.0, (0.058, 0.042, 0.12)), SHOE, parent=G, smooth=True, ink=0.005); D['foot'][sd] = f_
        _o(f'{name}_sole{sd}', _ell(1.0, (0.06, 0.014, 0.122)), SOLE, loc=(0, -0.032, 0), parent=f_, smooth=True, ink=0.003)
    # hatchets: right one is D['mach'] (pose_jason aims it), left one hangs from the left fist (D['hatL'])
    D['mach'] = grp(name + '_mach', loc=(0, -0.055, 0), parent=D['hand']['R'])
    hR, bR = _hatchet(name + '_hatR', D['mach'], WOOD, STEEL, GRIP, BLOODM); D['blade'] = hR; D['blood'] = bR
    D['hatLg'] = grp(name + '_hatLg', loc=(0, -0.055, 0), parent=D['hand']['L'])
    D['hatL'], D['bloodL'] = _hatchet(name + '_hatL', D['hatLg'], WOOD, STEEL, GRIP, BLOODM)
    D['hatLg'].rotation_euler = (math.pi, 0, 0)   # hangs down from the left fist, edge forward
    # stumps for the dismemberment (hidden until set_toby_cut): bloody discs + bone at the shoulder joints and the neck
    RED = mat_toon('#a0141c', 0.5, 0.2, emit='#b01018', emit_s=0.4); BONE = mat_toon('#efe6cf', 0.6, 0.1)
    D['stump'] = {}
    for k in ('L', 'R', 'N'):
        g_ = grp(f'{name}_stump{k}', parent=G)
        _o(f'{name}_stm{k}', g_cyl(0.05 if k != 'N' else 0.043, 0.05 if k != 'N' else 0.043, 0.012, 14), RED, parent=g_, smooth=True, ink=0.003)
        _o(f'{name}_bone{k}', g_sphere(0.016, 8, 6), BONE, loc=(0, 0.008, 0), parent=g_, smooth=True, ink=0)
        D['stump'][k] = g_
    D['cut'] = {'L': 0, 'R': 0, 'N': 0}
    set_toby_hatchets(D, 1, 1); set_toby_cut(D, 0, 0, 0)
    return D
def set_toby_hatchets(D, l=1, r=1):
    for o_ in [D['blade']] + list(D['blade'].children_recursive): o_.hide_render = not r
    for o_ in [D['hatL']] + list(D['hatL'].children_recursive): o_.hide_render = not l
    D['blood'].hide_render = True; D['bloodL'].hide_render = True
    D['hat_on'] = (l, r)
def set_toby_cut(D, armL=0, armR=0, head=0):
    D['cut'] = {'L': armL, 'R': armR, 'N': head}
    for k in ('L', 'R', 'N'):
        for o_ in D['stump'][k].children_recursive: o_.hide_render = not D['cut'][k]
def toby_after_pose(D):
    """Run after pose_jason(): hide cut-off limbs/head and seat each stump at its joint (shoulder ball / neck base)."""
    for sd in 'LR':
        if D['cut'][sd]:
            for o_ in (D['segs']['ua' + sd], D['segs']['fa' + sd], D['knobs']['el' + sd], D['knobs']['wr' + sd]): o_.hide_render = True
            for o_ in D['hand'][sd].children_recursive: o_.hide_render = True
            st = D['stump'][sd]; so = D['knobs']['so' + sd].location; st.location = so + Vector(((-1 if sd == 'L' else 1) * 0.05, 0, 0))
            st.rotation_euler = (0, 0, -(-1 if sd == 'L' else 1) * math.pi / 2)
    if D['cut']['N']:
        for o_ in [D['segs']['neck']] + list(D['head'].children_recursive): o_.hide_render = True
        st = D['stump']['N']; st.location = D['chest'].location + Vector((0, 0.33 * math.cos(D['chest'].rotation_euler.x), 0.33 * math.sin(D['chest'].rotation_euler.x)))
        st.rotation_euler = (D['chest'].rotation_euler.x, 0, 0)
def set_toby_brows(D, angry=1.0):
    for sx, b in zip((-1, 1), D['brows']): b.rotation_euler = (0, 0, sx * 0.35 * angry)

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

# ================================================================== HADDONFIELD ON HALLOWEEN NIGHT ('street': x 1080) + THE BOTTOM OF CRYSTAL LAKE ('under': x 1500) ==================================================================
# Set-local Y-up metres. Crystal Lake's shore itself is the existing 'camp' set (x 600, water z < -6.5).
#  STREET: the road runs along x (z -1.35 .. 5.95, centre line z 2.3), north sidewalk z -1.4 .. -3.0, picket fences z -3.2, lawns, house fronts z -6.6
#   (houses at x -11.5, 0.5, 12.5). South sidewalk z 6 .. 7.6, south houses' fronts at z 10.6 (x -6, 6.5). Storm drain manhole at HD_MH.
#   Street lamps, bare trees, jack-o'-lanterns, fallen leaves.
#  UNDER: muddy lake bed y 0 (x -12 .. 12, z -12 .. 12), rising toward +z (the shore side), the surface seen from below at y 6, the big
#   anchor rock at HD_ROCK, weeds, a sunken rowboat, an old tyre, light rays, drifting specks.
# World props: MASKP (Michael's floating mask), CHAIN links, BUBS bubbles, the black screen fade.
# FX: 'manhole' 0..1 (cover slid off), 'maskp' {'pos','rot'}, 'chain' {'a','b','n'}, 'bubbles' [[x,y,z,rate],...], 'black', 'pool', 'blood', 'splash' (camp).
import random as _hr
HR_ = _hr.Random(1978)
SET_X['street'] = 1080; HG_ = grp('set_street', (1080, 0, 0)); SETS['street'] = HG_
SET_LOOK['street'] = ('#141a30', 0.5, 0.4, (0.7, 0.78, 1.0))
HD_MH = (-3.6, 0.0, 1.15); HD_ROCK = (0.0, 0.0, -1.2)
ROAD = mat_toon('#2e2c36', 0.95, 0.02); WALK = mat_toon('#6a6670', 0.95, 0.02); CURB = mat_toon('#8a8690', 0.95, 0.02); GRASS = mat_toon('#2e4a2c', 0.95, 0.02)
obj('hroad', g_box(64, 0.1, 7.3), ROAD, (0, -0.05, 2.3), parent=HG_, ink=0)
for k in range(26): obj('hdash', g_box(1.1, 0.004, 0.1), mat_toon('#d8c040', 0.9, 0.02), (-30 + k * 2.4, 0.003, 2.3), parent=HG_, ink=0)
for zc, zw in ((-2.2, 1.6), (6.8, 1.6)):
    obj('hwalk', g_box(64, 0.08, zw), WALK, (0, 0.04, zc), parent=HG_, ink=0.004)
    for i in range(-30, 31): obj('hjt', g_box(0.02, 0.004, zw), mat_toon('#4e4a54', 0.95, 0.02), (i * 1.0, 0.083, zc), parent=HG_, ink=0)
for zc in (-1.35, 5.95): obj('hcurb', g_box(64, 0.14, 0.15), CURB, (0, 0.07, zc), parent=HG_, ink=0.004)
obj('hlawnN', g_box(64, 0.1, 7.0), GRASS, (0, 0.05, -6.5), parent=HG_, ink=0)
obj('hlawnS', g_box(64, 0.1, 6.0), GRASS, (0, 0.05, 10.6), parent=HG_, ink=0)
# manhole: dark hole + iron cover (slides aside)
obj('hmanh', g_cyl(0.42, 0.42, 0.012, 24), mat_toon('#030306', 0.9, 0.0), (HD_MH[0], 0.006, HD_MH[2]), parent=HG_, ink=0)
MHC = grp('hmanc', (HD_MH[0], 0.012, HD_MH[2]), parent=HG_)
obj('hmancp', g_cyl(0.45, 0.45, 0.04, 24), mat_toon('#3a3a40', 0.5, 0.4), (0, 0.02, 0), parent=MHC, ink=0.004)
for k in range(4): obj('hmang', g_box(0.7, 0.012, 0.03), mat_toon('#2a2a2e', 0.6, 0.3), (0, 0.045, -0.25 + k * 0.17), parent=MHC, ink=0)
HS_COL = ('#5a6a7e', '#7a5a52', '#5e6e5a', '#6a5a7a', '#7a6a4e')
TRIM = mat_toon('#e8e2d4', 0.9, 0.02); ROOF = mat_toon('#2a2230', 0.9, 0.02)
WIN = mat_toon('#ffb04a', 0.8, 0.02, emit='#ffa040', emit_s=2.2); WINd = mat_toon('#2a2a3a', 0.6, 0.2, emit='#141428', emit_s=0.4)
PKM = mat_toon('#f08a1e', 0.9, 0.03, emit='#f08a1e', emit_s=0.3); PKF = mat_emit('#ffcc40', 5.0)
PKLS = []
def _pumpkin(x, y, z, s, ry=0.0):
    g = grp('hpk', (x, y, z), (0, ry, 0), parent=HG_)
    obj('hpkb', _ell(1.0, (s, s * 0.8, s)), PKM, (0, s * 0.8, 0), parent=g, ink=0.005)
    obj('hpks', g_cyl(s * 0.12, s * 0.15, s * 0.3, 6), mat_toon('#4e7a2a', 0.9, 0.03), (0, s * 1.65, 0), parent=g, ink=0.002)
    for sx in (-1, 1): obj('hpke', g_cyl(s * 0.2, s * 0.2, 0.01, 3), PKF, (sx * s * 0.35, s * 1.0, s * 0.98), (P2, 0, 0), g, ink=0)
    obj('hpkm', _ell(1.0, (s * 0.5, s * 0.12, 0.01)), PKF, (0, s * 0.6, s * 0.99), parent=g, ink=0)
    return g
def _house(x, zf, face, col, w=8.0, lit=(1, 0, 1)):
    """A clapboard house, front face at z = zf, facing +z (face=1) or -z (face=-1)."""
    d = 5.0; zc = zf - face * d / 2; H = grp('hhouseg', (x, 0, zc), (0, 0 if face > 0 else math.pi, 0), parent=HG_)
    obj('hhouse', g_box(w, 4.4, d), mat_toon(col, 0.95, 0.02), (0, 2.2, 0), parent=H, ink=0.01)
    for k in range(14): obj('hsid', g_box(w + 0.02, 0.025, 0.02), mat_toon('#3e4656', 0.95, 0.02), (0, 0.3 + k * 0.3, d / 2 + 0.01), parent=H, ink=0)
    r_ = obj('hroof', g_cone(w * 0.74, 2.4, 4), ROOF, (0, 5.6, 0), (0, math.pi / 4, 0), H, ink=0.01); r_.scale = (1, 1, d / w * 1.1)
    for i, xw in enumerate((-w * 0.32, w * 0.32)):
        obj('hwin', g_box(1.3, 1.2, 0.05), WIN if lit[i] else WINd, (xw, 2.0, d / 2 + 0.02), parent=H, ink=0.004)
        obj('hwinf', g_box(1.45, 0.08, 0.08), TRIM, (xw, 1.37, d / 2 + 0.05), parent=H, ink=0.003)
        obj('hwinm', g_box(0.05, 1.2, 0.07), TRIM, (xw, 2.0, d / 2 + 0.05), parent=H, ink=0)
        obj('hwinm', g_box(1.3, 0.05, 0.07), TRIM, (xw, 2.0, d / 2 + 0.05), parent=H, ink=0)
        obj('hwin', g_box(1.0, 0.9, 0.05), WIN if lit[2] else WINd, (xw * 0.9, 4.0 + 0.0, d / 2 - 0.4), parent=H, ink=0.003) if False else None
    obj('hdoor', g_box(1.1, 2.2, 0.08), mat_toon('#7a2a24', 0.9, 0.02), (0, 1.1, d / 2 + 0.02), parent=H, ink=0.005)
    obj('hporch', g_box(3.4, 0.3, 1.6), TRIM, (0, 0.15, d / 2 + 0.8), parent=H, ink=0.006)
    obj('hporchl', g_sphere(0.1, 10, 8), mat_emit('#ffd28a', 6.0), (0.8, 2.4, d / 2 + 0.1), parent=H, ink=0)
    for (px, s) in ((-1.2, 0.24), (1.25, 0.3), (1.6, 0.18)): _pumpkin(x + face * px * 1.0, 0.3, zf + face * 0.75, s, 0 if face > 0 else math.pi)
    return H
for x_, c_, lit in ((-11.5, HS_COL[1], (1, 0, 0)), (0.5, HS_COL[0], (1, 1, 0)), (12.5, HS_COL[2], (0, 1, 0)), (-23, HS_COL[3], (1, 1, 0)), (24, HS_COL[4], (1, 0, 0))):
    _house(x_, -6.6, 1, c_, lit=lit)
for x_, c_, lit in ((-6.0, HS_COL[3], (0, 1, 0)), (6.5, HS_COL[4], (1, 1, 0)), (-18, HS_COL[2], (1, 0, 0)), (18.5, HS_COL[0], (0, 1, 0))):
    _house(x_, 10.6, -1, c_, lit=lit)
FEN = mat_toon('#efe9dc', 0.9, 0.02)
for xc in (-11.5, 0.5, 12.5):
    for k in range(-12, 13):
        if abs(k) <= 1: continue
        obj('hpick', g_box(0.09, 0.85, 0.04), FEN, (xc + k * 0.3, 0.52, -3.2), parent=HG_, ink=0.003, share='hpick')
    obj('hrail', g_box(7.6, 0.06, 0.04), FEN, (xc, 0.7, -3.18), parent=HG_, ink=0.002)
    obj('hfront', g_box(1.0, 0.08, 3.4), WALK, (xc, 0.06, -4.9), parent=HG_, ink=0.003)    # front path
for x_, z_ in ((-6.5, -2.8), (7.0, -2.8), (0.0, 7.9), (-15, -2.8), (16, 7.9)):   # street lamps (pole + head over the road)
    L_ = grp('hlamp', (x_, 0, z_), parent=HG_); fz = 1 if z_ < 0 else -1
    obj('hlpole', g_cyl(0.06, 0.08, 4.2, 10), mat_toon('#2a2a30', 0.7, 0.2), (0, 2.1, 0), parent=L_, ink=0.004)
    obj('hlarm', g_box(0.06, 0.06, 0.8), mat_toon('#2a2a30', 0.7, 0.2), (0, 4.15, fz * 0.4), parent=L_, ink=0.003)
    obj('hlhead', g_box(0.3, 0.15, 0.5), mat_toon('#2a2a30', 0.7, 0.2), (0, 4.1, fz * 0.8), parent=L_, ink=0.004)
    obj('hlbulb', g_box(0.22, 0.04, 0.38), mat_emit('#ffe6b0', 8.0), (0, 4.02, fz * 0.8), parent=L_, ink=0)
BARK = mat_toon('#2a1e18', 0.95, 0.02)
for x_, z_, h_ in ((5.2, -4.4, 3.4), (-6.0, 8.8, 3.8), (14.0, 8.8, 3.2), (-16.5, -4.6, 3.6)):   # bare trees
    T_ = grp('htree', (x_, 0, z_), parent=HG_)
    obj('htrunk', g_cyl(0.14, 0.24, h_, 10), BARK, (0, h_ / 2, 0), parent=T_, ink=0.006)
    for k in range(7):
        a = k * 0.9; obj('htbr', g_cyl(0.02, 0.07, 1.6, 6), BARK, (0.5 * math.cos(a), h_ - 0.2 + 0.25 * (k % 3), 0.5 * math.sin(a)), (0.6 * math.sin(a), 0, 0.7 * math.cos(a)), T_, ink=0.003)
for k in range(6):   # hedges along the fences (Michael steps out from behind the tree/hedge at x ~5)
    obj('hhedge', g_sphere(1.0, 10, 7), mat_toon('#22402a', 0.9, 0.02), (4.4 + 0.7 * k, 0.45, -3.6), parent=HG_, ink=0.005, smooth=True).scale = (0.5, 0.5, 0.4)
LEAFM = [mat_toon(c, 0.9, 0.03) for c in ('#d86a1e', '#b83a1a', '#e8a02a')]
for k in range(260):
    z_ = HR_.uniform(-3.0, 7.6); y_ = 0.086 if (z_ < -1.4 or z_ > 6.0) else 0.006
    obj('hleaf', _ell(1.0, (0.05, 0.006, 0.035)), LEAFM[k % 3], (HR_.uniform(-14, 14), y_, z_), (0, HR_.uniform(0, 6), 0), HG_, ink=0, share='hleaf%d' % (k % 3))
for x_, z_ in ((-2.0, -3.0), (2.8, -3.0), (9.4, 6.3), (-8.0, 6.3), (-13.0, -3.0)): _pumpkin(x_, 0.08, z_, 0.2 + 0.05 * (k := HR_.random()), HR_.uniform(-0.4, 0.4) + (math.pi if z_ > 0 else 0))
obj('hsky', g_plane(400, 160), mat_tex('nightsky', unlit=True), (0, 40, -60), parent=HG_, ink=0)
obj('hskyS', g_plane(400, 160), mat_tex('nightsky', unlit=True), (0, 40, 70), (0, math.pi, 0), HG_, ink=0)
obj('hmoon', g_sphere(2.4, 20, 14), mat_emit('#fff4d8', 3.0), (-18, 26, -55), parent=HG_, ink=0, shadow=False)
def _hl(kind, loc, e, col, size=1.0, rot=(0, 0, 0)):
    d = bpy.data.lights.new('hl', kind); d.energy = e; d.color = hexc(col)[:3]
    if kind == 'AREA': d.shape = 'DISK'; d.size = size
    elif kind == 'SUN': d.angle = 0.2
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new('hl', d); S.collection.objects.link(o); o.parent = HG_; o.location = loc; o.rotation_euler = rot; return o
HLIGHTS = [_hl('SUN', (0, 30, 0), 0.9, '#a8b8ff', rot=(math.radians(-50), math.radians(-30), 0))]
for x_, z_ in ((-6.5, -2.0), (7.0, -2.0), (0.0, 7.1), (-15, -2.0), (16, 7.1)): HLIGHTS.append(_hl('POINT', (x_, 3.9, z_), 650, '#ffd8a0', 0.5))
for x_ in (-11.5, 0.5, 12.5): HLIGHTS.append(_hl('POINT', (x_ + 0.8, 2.3, -5.9), 140, '#ffc070', 0.3))
HLIGHTS += [_hl('POINT', (x_, 3.0, 2.3), 420, '#9ab0ff', 4.0) for x_ in (-8, 0, 8)]
# ================================================================== THE LAKE BED ('under': x 1500) ==================================================================
SET_X['under'] = 1500; UG_ = grp('set_under', (1500, 0, 0)); SETS['under'] = UG_
SET_LOOK['under'] = ('#05212c', 0.55, 0.5, (0.45, 0.85, 0.9))
MUD = mat_toon('#2e3a30', 0.95, 0.02); MUDd = mat_toon('#222c24', 0.95, 0.02)
bm_ = bmesh.new(); N_ = 24
vs = [[bm_.verts.new((-12 + 24 * i / N_, (0.0 if z < 3 else 0.35 * (z - 3)) + 0.06 * math.sin(i * 1.7 + j), z)) for i in range(N_ + 1) for z in [(-12 + 24 * j / N_)]] for j in range(N_ + 1)]
for j in range(N_):
    for i in range(N_): bm_.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
obj('ubed', bm_, MUD, (0, 0, 0), parent=UG_, ink=0, smooth=True)
obj('usurf', g_plane(60, 60), mat_toon('#5ad0e0', 0.2, 0.3, emit='#2a9ab0', emit_s=0.9), (0, 6.5, 0), (P2, 0, 0), UG_, ink=0, shadow=False)
obj('usky', g_box(80, 30, 2), mat_emit('#04161e', 0.6), (0, 6, -20), parent=UG_, ink=0, shadow=False)
for nm_, lc_, rt_ in (('uwall', (-22, 6, 0), (0, P2, 0)), ('uwall', (22, 6, 0), (0, -P2, 0)), ('uwall', (0, 6, 22), (0, math.pi, 0))): obj(nm_, g_box(80, 30, 2), mat_emit('#04161e', 0.6), lc_, rt_, UG_, ink=0, shadow=False)
RK = [mat_toon(c, 0.9, 0.03) for c in ('#4a5652', '#3e4a46', '#56625c')]
obj('urockA', g_sphere(1.0, 16, 11), RK[0], (HD_ROCK[0], 0.55, HD_ROCK[2]), parent=UG_, ink=0.008, smooth=True).scale = (1.1, 0.85, 0.9)
obj('urockA2', g_sphere(1.0, 12, 9), RK[1], (HD_ROCK[0] - 0.9, 0.35, HD_ROCK[2] - 0.5), parent=UG_, ink=0.006, smooth=True).scale = (0.6, 0.5, 0.6)
obj('uring', g_torus(0.12, 0.03, 16, 6), mat_toon('#6a6a70', 0.35, 0.6), (HD_ROCK[0] + 0.2, 1.0, HD_ROCK[2] + 0.75), (P2 * 0.6, 0, 0), UG_, ink=0.002)
for k in range(28):
    x_, z_ = HR_.uniform(-10, 10), HR_.uniform(-10, 8)
    if math.hypot(x_ - HD_ROCK[0], z_ - HD_ROCK[2]) < 2.4 or (abs(x_) < 1.8 and z_ > 0): continue
    s_ = HR_.uniform(0.2, 0.7); obj('urock', g_sphere(s_, 8, 6), RK[k % 3], (x_, s_ * 0.3 + (0.35 * max(0, z_ - 3)), z_), (HR_.uniform(0, 1), HR_.uniform(0, 6), 0), UG_, ink=0.005).scale = (1.3, 0.7, 1.0)
WEEDM = [mat_toon(c, 0.9, 0.03) for c in ('#2f6a3a', '#3e7a3a', '#245a30')]
WEEDS = []
for k in range(60):
    x_, z_ = HR_.uniform(-9, 9), HR_.uniform(-9, 7)
    if abs(x_) < 1.4 and z_ > -0.4: continue
    if math.hypot(x_ - HD_ROCK[0], z_ - HD_ROCK[2]) < 1.5: continue
    h_ = HR_.uniform(0.6, 2.2); W_ = grp('uweed', (x_, 0.35 * max(0, z_ - 3), z_), parent=UG_)
    obj('uweedb', g_cyl(0.015, 0.035, h_, 6), WEEDM[k % 3], (0, h_ / 2, 0), parent=W_, ink=0.002)
    for j in range(3): obj('uweedl', _ell(1.0, (0.05, 0.12, 0.01)), WEEDM[(k + j) % 3], (0.03, h_ * (0.3 + 0.25 * j), 0), (0, j * 2.1, 0.5), W_, ink=0)
    WEEDS.append((W_, HR_.uniform(0, 6)))
UB = grp('uboat', (3.4, 0.25, -3.6), (0.25, 0.7, 0.3), parent=UG_)   # the sunken rowboat
BW = mat_toon('#4a3a2a', 0.9, 0.03)
obj('uboatb', g_box(1.1, 0.12, 3.0), BW, (0, 0, 0), parent=UB, ink=0.005)
for sx in (-1, 1): obj('uboats', g_box(0.08, 0.5, 3.0), BW, (sx * 0.55, 0.25, 0), (0, 0, sx * -0.25), UB, ink=0.004)
for z_ in (-0.6, 0.6): obj('uboatt', g_box(1.1, 0.06, 0.3), BW, (0, 0.38, z_), parent=UB, ink=0.003)
obj('utyre', g_torus(0.32, 0.12, 18, 8), mat_toon('#1a1a1e', 0.8, 0.1), (-3.8, 0.12, -2.4), (P2 - 0.2, 0, 0), UG_, ink=0.004)
obj('ucan', g_cyl(0.1, 0.1, 0.24, 10), mat_toon('#8a3a2a', 0.6, 0.3), (-2.2, 0.1, 1.8), (P2, 0, 0.4), UG_, ink=0.003)
RAYM = mat_toon('#a0f0ff', 0.3, 0.1, emit='#6ad8e8', emit_s=0.35)
URAYS = []
for k in range(9):
    x_, z_ = -8 + 2 * k + HR_.uniform(-0.6, 0.6), HR_.uniform(-6, 4)
    o_ = obj('uray', g_box(0.35, 9, 0.02), RAYM, (x_, 3.0, z_), (0.0, HR_.uniform(0, 3), 0.25), UG_, ink=0, shadow=False); URAYS.append((o_, HR_.uniform(0, 6)))
    try: set_alpha(RAYM, 0.12); RAYM.blend_method = 'BLEND'
    except Exception: pass
SPECKM = mat_emit('#c8f4ff', 1.6)
SPECKS = [(obj('fx_speck', g_sphere(0.012, 5, 4), SPECKM, (0, 0, 0), parent=UG_, ink=0, shadow=False, share='fx_speck'), (HR_.uniform(-6, 6), HR_.uniform(0.2, 5), HR_.uniform(-6, 5), HR_.uniform(0, 6))) for _ in range(70)]
ULIGHTS = [_hl('SUN', (0, 30, 0), 1.2, '#9ae8ff', rot=(math.radians(-20), math.radians(15), 0))]
for L_ in ULIGHTS: L_.parent = UG_
for x_, z_ in ((-3, 2), (3, 2), (0, -4)):
    l_ = _hl('POINT', (x_, 4.0, z_), 600, '#7ad8e8', 5.0); l_.parent = UG_; ULIGHTS.append(l_)
# ================================================================== world props ==================================================================
# Michael's mask on its own (floats up out of the dark, then lies on the water): white face shell, black eye holes, the brown hair attached
MASKP = grp('fx_maskp', parent=ROOT)
_mk = _ell(1.0, (0.122, 0.158, 0.13)); bmesh.ops.delete(_mk, geom=[v_ for v_ in _mk.verts if v_.co.z < 0.02], context='VERTS')
obj('fx_mpface', _mk, mat_toon('#f6f4f0', 0.9, 0.03, emit='#f6f4f0', emit_s=0.5), parent=MASKP, ink=0.006, smooth=True)
for sx in (-1, 1): obj('fx_mpeye', _ell(1.0, (0.03, 0.016, 0.01)), mat_toon('#0c0c10', 0.6, 0.1), (sx * 0.046, 0.03, 0.124), parent=MASKP, ink=0)
obj('fx_mpmouth', g_box(0.06, 0.006, 0.01), mat_toon('#0c0c10', 0.6, 0.1), (0, -0.075, 0.122), parent=MASKP, ink=0)
_hc = _ell(1.0, (0.134, 0.15, 0.142)); bmesh.ops.delete(_hc, geom=[v_ for v_ in _hc.verts if (v_.co.z > 0.03 and v_.co.y < 0.09) or v_.co.y < -0.06 or v_.co.z < -0.04], context='VERTS')
obj('fx_mphair', _hc, mat_toon('#5b4630', 0.85, 0.05), (0, 0.035, -0.012), parent=MASKP, ink=0.005, smooth=True)
MASKP.scale = (1.15, 1.15, 1.15)
CHAINM = mat_toon('#8a9098', 0.35, 0.6, emit='#6a7078', emit_s=0.2)
CHAIN = [obj('fx_chain', g_torus(0.045, 0.012, 10, 5), CHAINM, (0, 0, 0), parent=ROOT, ink=0.002, share='fx_chain') for _ in range(40)]
BUBM = mat_toon('#d8f8ff', 0.1, 0.5, emit='#a8e8ff', emit_s=0.8)
BUBS = [obj('fx_bub', g_sphere(1.0, 8, 6), BUBM, (0, 0, 0), parent=ROOT, ink=0.002, smooth=True, shadow=False, share='fx_bub') for _ in range(36)]
RIPW = [obj('fx_ripw', g_ring(0.92, 1.0, 32), mat_toon('#c8dcff', 0.2, 0.3, emit='#a8c0ff', emit_s=1.2), (0, 0, 0), (-P2, 0, 0), ROOT, ink=0, shadow=False, share='fx_ripw') for _ in range(4)]

# ---- Jason's hockey mask as a loose prop (falls off 096's face into the mud; floats on the lake at the end)
HMASK = grp('fx_hmask', parent=ROOT)
obj('fx_hmb', _ell(1.0, (0.128, 0.162, 0.06)), mat_toon('#ece6d6', 0.6, 0.1, emit='#ece6d6', emit_s=0.3), (0, 0, 0), parent=HMASK, ink=0.008, smooth=True)
_bm, _m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_mask_crack.png'), sc=(0.131, 0.165, 0.063), R0=0.165, zmin=0.0)
obj('fx_hmd', _bm, _m, (0, 0, 0.002), parent=HMASK, ink=0, shadow=False)
HMASK.scale = (1.22, 1.22, 1.22)
# ---- Jason in pieces: arms, legs, head (origin = the torn end; limb runs down local -y)
JSH = mat_toon('#4f6b4a', 0.95, 0.03); JSHd = mat_toon('#3f573b', 0.95, 0.03); JPA = mat_toon('#8a8780', 0.95, 0.03)
JSK = mat_toon('#b79a8c', 0.95, 0.02, emit='#b79a8c', emit_s=0.15); JBO = mat_toon('#1d1b20', 0.7, 0.15); JHM = mat_toon('#6f665a', 0.95, 0.02)
GORE = mat_toon('#a3101c', 0.35, 0.3, emit='#6a0810', emit_s=0.35); BONE = mat_toon('#efe6d2', 0.8, 0.05, emit='#efe6d2', emit_s=0.2)
def _cap(nm, par, r, y=0.0):
    obj(nm + 'c', _ell(1.0, (r, r * 0.35, r)), GORE, (0, y, 0), parent=par, ink=0.004, smooth=True)
    obj(nm + 'b', g_sphere(r * 0.38, 8, 6), BONE, (0, y + r * 0.18, 0), parent=par, ink=0.002, smooth=True)
    for k in range(3): obj(nm + 'd', _ell(1.0, (0.012, 0.03 + 0.012 * k, 0.012)), GORE, (r * 0.7 * math.cos(k * 2.1), y - 0.04 - 0.01 * k, r * 0.7 * math.sin(k * 2.1)), parent=par, ink=0, smooth=True)
JPARTS = {}
for sd in 'LR':
    g = grp('fx_jarm' + sd, parent=ROOT); sx = -1 if sd == 'L' else 1
    obj('fx_jaua', g_cyl(0.075, 0.085, 0.36, 12), JSH, (0, -0.18, 0), parent=g, ink=0.008, smooth=True)
    obj('fx_jacf', g_cyl(0.088, 0.088, 0.06, 14), JSHd, (0, -0.37, 0), parent=g, ink=0.006, smooth=True)
    obj('fx_jafa', g_cyl(0.058, 0.07, 0.32, 12), JSK, (0, -0.54, 0), parent=g, ink=0.007, smooth=True)
    obj('fx_jafi', _ell(1.0, (0.075, 0.085, 0.07)), JSK, (0, -0.76, 0), parent=g, ink=0.006, smooth=True)
    obj('fx_jath', _ell(1.0, (0.025, 0.045, 0.025)), JSK, (-sx * 0.06, -0.74, 0.03), parent=g, ink=0.004, smooth=True)
    _cap('fx_jac', g, 0.088); JPARTS['arm' + sd] = g
    g = grp('fx_jleg' + sd, parent=ROOT)
    obj('fx_jlth', g_cyl(0.09, 0.11, 0.46, 12), JPA, (0, -0.23, 0), parent=g, ink=0.009, smooth=True)
    obj('fx_jlkn', g_sphere(0.095, 12, 8), JPA, (0, -0.47, 0), parent=g, ink=0.008, smooth=True)
    obj('fx_jlsh', g_cyl(0.075, 0.09, 0.44, 12), JPA, (0, -0.7, 0), parent=g, ink=0.008, smooth=True)
    obj('fx_jlbt', _ell(1.0, (0.085, 0.06, 0.16)), JBO, (0, -0.95, 0.06), parent=g, ink=0.006, smooth=True)
    _cap('fx_jlc', g, 0.11); JPARTS['leg' + sd] = g
g = grp('fx_jhead', parent=ROOT); _hh = grp('fx_jheads', parent=g); _hh.scale = (1.22, 1.22, 1.22)
obj('fx_jhsk', _ell(1.0, (0.135, 0.165, 0.145)), JHM, (0, 0, 0), parent=_hh, ink=0.01, smooth=True)
_bm, _m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_face.png'), sc=(0.137, 0.167, 0.147), R0=0.17, zmin=0.0)
obj('fx_jhfd', _bm, _m, (0, 0, 0), parent=_hh, ink=0, shadow=False)
for i in range(7):
    a = i * 0.9; obj('fx_jhl', _ell(1.0, (0.04, 0.03, 0.04)), JHM, (0.1 * math.sin(a), 0.1 + 0.04 * math.cos(a * 1.7), -0.05 + 0.06 * math.cos(a)), parent=_hh, ink=0.004, smooth=True)
obj('fx_jhn', g_cyl(0.075, 0.075, 0.1, 12), JHM, (0, -0.22, -0.02), parent=g, ink=0.006, smooth=True)
_cap('fx_jhc', g, 0.075, -0.27); JPARTS['head'] = g
for g in JPARTS.values():
    for c_ in [g] + list(g.children_recursive): c_.hide_render = True
def place_parts(f):
    """FX 'jparts': [{'k': 'armL', 'pos': [...], 'rot': [deg x, y, z]} | {'k': 'armL', 'held': 'L'|'R', 'u': 0..1}] (held = in 096's fist)."""
    on = {}
    for p_ in FXS.get('jparts') or []: on[p_['k']] = p_
    for k, g in JPARTS.items():
        p_ = on.get(k)
        for c_ in [g] + list(g.children_recursive): c_.hide_render = p_ is None
        if p_ is None: continue
        if p_.get('held') and 'shy' in RIGS and not RIGS['shy']['G'].hide_render:
            W_ = RIGS['shy']; bpy.context.view_layer.update(); hw = _w(W_['hand'][p_['held']]) + _w(W_['hand'][p_['held']]) * 0 
            if k == 'head':
                g.location = hw + Vector((0, -0.2, 0)); g.rotation_mode = 'XYZ'; g.rotation_euler = (0.2, math.radians(p_.get('yaw', 0)), 0.15 * math.sin(f * 0.2)); continue
            up = Vector((0.08 * math.sin(f * 0.21 + len(k)), 1.0, 0.08 * math.cos(f * 0.17))).normalized()
            d0 = Vector(p_.get('d0') or (0, 1, 0)).normalized(); u = clamp(p_.get('u', 1.0))
            d = d0.lerp(up, u).normalized(); L_ = 0.97 if k.startswith('leg') else 0.8
            g.location = hw - d * L_ + Vector((0, -0.02, 0)); g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(d)
        else:
            g.location = tuple(p_['pos']); g.rotation_mode = 'XYZ'; g.rotation_euler = tuple(math.radians(v) for v in p_.get('rot', (0, 0, 0)))
FADEM = mat_fade('#000000'); FADE = obj('fx_fade', g_plane(4, 4), FADEM, (0, 0, -0.12), (0, 0, 0), cam, ink=0, shadow=False)
def anim_props(f):
    t = f / 30.0
    mp = FXS.get('maskp')
    for c_ in [MASKP] + list(MASKP.children_recursive): c_.hide_render = mp is None
    if mp: MASKP.location = tuple(mp['pos']); MASKP.rotation_mode = 'XYZ'; MASKP.rotation_euler = tuple(math.radians(v) for v in mp['rot'])
    ch = FXS.get('chain')
    for k, o_ in enumerate(CHAIN):
        if not ch or k >= ch['n']: o_.hide_render = True; continue
        a, b = Vector(ch['a']), Vector(ch['b']); u = k / 39.0; p = a.lerp(b, u); p.y -= 0.12 * math.sin(math.pi * u) * (b - a).length * 0.3
        o_.hide_render = False; o_.location = p; d_ = (b - a).normalized()
        o_.rotation_mode = 'QUATERNION'; o_.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d_) @ Quaternion((0, 0, 1), (k % 2) * P2)
    bb = FXS.get('bubbles') or []
    for k, o_ in enumerate(BUBS):
        if not bb: o_.hide_render = True; continue
        src = bb[k % len(bb)]; rr = _hr.Random(500 + k); ph = rr.uniform(0, 1); sp = 0.7 + 0.6 * rr.random()
        u = (t * src[3] * sp * 0.25 + ph) % 1.0; o_.hide_render = False
        o_.location = (src[0] + 0.12 * math.sin(t * 3 + k) + rr.uniform(-0.08, 0.08), src[1] + u * 3.5, src[2] + 0.12 * math.cos(t * 2.6 + k))
        s_ = 0.015 + 0.03 * rr.random() * (0.6 + u); o_.scale = (s_, s_, s_)
    rw = FXS.get('ripw')
    for k, o_ in enumerate(RIPW):
        if not rw: o_.hide_render = True; continue
        u = (t * 0.7 + k / 4.0) % 1.0; o_.hide_render = u > 0.92; s_ = 0.15 + 1.2 * u; o_.location = tuple(rw); o_.scale = (s_, s_, 1)
    hm = FXS.get('hmask')
    for c_ in [HMASK] + list(HMASK.children_recursive): c_.hide_render = hm is None
    if hm: HMASK.location = tuple(hm['pos']); HMASK.rotation_mode = 'XYZ'; HMASK.rotation_euler = tuple(math.radians(v) for v in hm['rot'])
    bk = FXS.get('black', 0.0); set_alpha(FADEM, bk); FADE.hide_render = bk < 0.005
    bl = FXS.get('blood')
    if bl: _flyers(BDROP, bl['pos'], bl['t'], 11 + int(bl.get('seed', 0)), bl.get('spd', 2.4), 6.0, tuple(bl.get('out', (0, 0, 0))))
    else:
        for o_ in BDROP: o_.hide_render = True
    anim_pool(f)
def anim_street(f):
    t = f / 30.0; mh = FXS.get('manhole', 1.0)
    MHC.location = (HD_MH[0] + 0.85 * mh, 0.012 + 0.04 * math.sin(math.pi * min(1.0, mh)), HD_MH[2] - 0.25 * mh); MHC.rotation_euler = (0, 0.6 * mh, 0)
    anim_props(f)
def anim_under(f):
    t = f / 30.0
    for W_, ph in WEEDS: W_.rotation_euler = (0.12 * math.sin(t * 0.9 + ph), 0, 0.1 * math.sin(t * 0.7 + ph * 1.3))
    for o_, ph in URAYS: o_.scale = (1.0 + 0.3 * math.sin(t * 0.6 + ph), 1, 1)
    for o_, (x_, y_, z_, ph) in SPECKS: o_.location = (x_ + 0.3 * math.sin(t * 0.3 + ph), (y_ + 0.08 * t) % 5.5 + 0.2, z_ + 0.3 * math.cos(t * 0.25 + ph))
    anim_props(f)
_acamp = ANIM['camp']
def _anim_camp2(f): _acamp(f); anim_props(f)
ANIM['street'] = anim_street; ANIM['under'] = anim_under; ANIM['camp'] = _anim_camp2
SET_HAZE['street'] = (0.006, '#7f8cff'); SET_HAZE['under'] = (0.06, '#2a8a9a'); SET_HAZE.setdefault('camp', (0.008, '#6f8cff'))
for tx, w, h in (('name_michael', 1.6, 0.27), ('tag_hween', 1.6, 0.26), ('tag_cool', 1.6, 0.27), ('tag_haddon', 1.6, 0.26), ('tag_norun', 1.6, 0.31), ('tag_notalk', 1.6, 0.31),
                 ('tag_nodie', 1.6, 0.31), ('tag_shot6', 1.6, 0.29), ('tag_fire', 1.6, 0.31), ('tag_slow', 1.6, 0.24), ('tag_10min', 1.6, 0.34), ('tag_1hr', 1.0, 0.26),
                 ('tag_nofall', 1.6, 0.27), ('tag_cantdie2', 1.6, 0.37), ('tag_800', 1.6, 0.34), ('tag_walks', 1.6, 0.34), ('tag_crystal', 1.6, 0.27), ('tag_noair', 1.6, 0.29),
                 ('tag_40yr', 1.6, 0.24), ('tag_lake', 1.6, 0.27), ('tag_beat', 1.6, 0.26), ('tag_comment', 1.6, 0.27), ('fx_bang', 1.0, 1.0), ('fx_ding', 1.0, 1.0),
                 ('fx_punch', 1.0, 1.0), ('fx_clank', 1.0, 1.0), ('fx_bloop', 1.0, 1.0), ('fx_creak', 1.0, 1.0), ('fx_thunk', 1.0, 1.0), ('fx_whoosh', 1.0, 1.0)):
    if tx in HCARDS: continue
    G = grp('card_' + tx, (0, 0, 0)); obj('cardp_' + tx, g_plane(w, h), mat_tex(tx, alpha=True, unlit=True), (0, 0, 0), parent=G, ink=0, shadow=False); HCARDS[tx] = G

for tx, w, h in (('name_096', 1.6, 0.372), ('tag_lasttime', 1.6, 0.315), ('tag_ownmask', 1.6, 0.293), ('tag_isback', 1.6, 0.315), ('tag_rematch', 1.6, 0.293), ('tag_213', 1.6, 0.410), ('tag_saw', 1.6, 0.293), ('tag_earth', 1.6, 0.241), ('tag_3cab', 1.6, 0.241), ('tag_drowned', 1.6, 0.372), ('tag_burned', 1.6, 0.410), ('tag_space', 1.6, 0.293), ('tag_teeth', 1.6, 0.273), ('tag_onearm', 1.6, 0.410), ('tag_other', 1.6, 0.372), ('tag_walking', 1.6, 0.293), ('tag_comesback', 1.6, 0.241), ('tag_no', 1.6, 0.585), ('tag_cantdie3', 1.6, 0.341), ('tag_apart', 1.6, 0.273), ('tag_empty', 1.6, 0.410), ('tag_comment2', 1.6, 0.228), ('fx_rip2', 1.0, 1.0), ('fx_pop', 1.0, 1.0), ('fx_plunk', 1.0, 1.0), ('fx_thump', 1.0, 1.0), ('fx_chomp', 1.0, 1.0), ('fx_roll', 1.0, 1.0), ('fx_splat', 1.0, 1.0), ('fx_yank', 1.0, 1.0), ('fx_tug', 1.0, 1.0), ('fx_whoosh', 1.0, 1.0), ('fx_thunk', 1.0, 1.0), ('fx_crack', 1.0, 1.0), ('fx_thud', 1.0, 1.0)):
    if tx in HCARDS: continue
    G = grp('card_' + tx, (0, 0, 0)); obj('cardp_' + tx, g_plane(w, h), mat_tex(tx, alpha=True, unlit=True), (0, 0, 0), parent=G, ink=0, shadow=False); HCARDS[tx] = G

import os
# Side Door (from the Ten Alarms template): story cards -> 3D Ricks-style characters (blender/char3d.py).
# Each card's rick.js opts (pose, expr, arms, props, talk, blink, look, headTilt) map to a 3D pose; walking is read
# from the card's motion between frames. One Char3D per (who, n-th appearance in the frame).
# Collision: bodies never pass through set objects. A pre-pass (--collide-pass) solves a horizontal push per character per
# frame, smooths it over time (no jitter) and saves data/collide3d.json; the render applies it. Hands and feet are pushed
# out of furniture live, every frame.
import json as _json
from mathutils.bvhtree import BVHTree
CAST3D = _json.load(open(os.path.abspath(arg('--cast3d', os.path.join(C3_TEX, '..', 'cast.json')))))['chars']
INST3D = {}
COLL_PASS = arg('--collide-pass', '')
COLL_PATH = os.path.join(DATA, 'collide3d.json')
COLL = {} if COLL_PASS or not os.path.exists(COLL_PATH) else _json.load(open(COLL_PATH))
RAW_PUSH = {}          # pre-pass output: "f|sid|who|n" -> [dx, dz] (three.js units)
def _seed(who, n): return (sum(map(ord, who)) * 0.37 + n * 1.9) % 6.28
def _actor_at(g, sid, who, n):
    fr = BYF.get(g)
    if not fr: return None
    for st_ in (fr, fr.get('blend')):
        if st_ and st_['sid'] == sid:
            l = [a for a in st_['actors'] if a['who'] == who]
            return l[n] if n < len(l) else None
    return None

# ---------------- collision against the visible set ----------------
OBJ_BVH = {}; SET_OBJS = {}
FX_NAMES = ('NOCEIL', 'fx_', 'gfloor', 'gsplit', 'gvs', 'gplring', 'glbl', 'hfloor', 'hhfloor', 'hhrun', 'hrug', 'hsky', 'hunder', 'hhwin', 'hhnl', 'hhpic', 'hclk', 'hposter', 'card', 'wsk', 'hsock', 'hbq', 'hquilt', 'sblood', 'sfloor', 'scurt', 'cground', 'cpath', 'cshore', 'cwater', 'csky', 'cmoon', 'lpipe', 'lmach', 'lphone', 'lground', 'lpath', 'lshore', 'lwater', 'lsky', 'lmoon', 'lrain', 'lrip', 'lpud', 'lbld', 'lmoth', 'lember', 'lflm', 'lfstone', 'lflog', 'lbush', 'lmush', 'lrock')
def _set_objs(setname):
    if setname not in SET_OBJS:
        SET_OBJS[setname] = [o for o in SETS[setname].children_recursive if o.type == 'MESH' and len(o.data.polygons) and not o.name.startswith(FX_NAMES)]
    return [o for o in SET_OBJS[setname] if not o.hide_render]
def _bvh(o):
    me = o.data; k = me.name
    if k not in OBJ_BVH:
        vs = [v.co.copy() for v in me.vertices]; c = sum(vs, Vector()) / len(vs)
        OBJ_BVH[k] = (BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in me.polygons]), c, max((v - c).length for v in vs))
    return OBJ_BVH[k]
CUR_OBJS = []
def _inside(bt, p):
    """Ray parity in two directions (normal orientation independent): odd hit counts both ways = inside."""
    for dv in (Vector((1, 0.13, 0.07)).normalized(), Vector((-0.11, 0.08, 1)).normalized()):
        o, c = Vector(p), 0
        for _ in range(16):
            hit, _, _, _ = bt.ray_cast(o, dv)
            if hit is None: break
            c += 1; o = hit + dv * 1e-4
        if c % 2 == 0: return False
    return True
def _push(pw, r, horiz=True):
    """World point pw with radius r: the push (world vector) that moves it out of the nearest set surfaces."""
    best = Vector((0, 0, 0))
    for o in CUR_OBJS:
        bt, c, rad = _bvh(o); M = o.matrix_world; sc = max(M.to_scale())
        if (M @ c - pw).length > rad * sc + r: continue
        Mi = M.inverted(); loc, nrm, _, _ = bt.find_nearest(Mi @ pw, (r * 2.5) / max(min(M.to_scale()), 1e-4))
        if loc is None: continue
        hw = M @ loc; nw = (Mi.to_3x3().transposed() @ nrm).normalized(); d = pw - hw; dist = d.length
        if dist < r * 2.5 and _inside(bt, Mi @ pw): v = -d.normalized() * (dist + r) if dist > 1e-6 else nw * r   # inside a closed object
        elif dist < r: v = (d.normalized() if dist > 1e-6 else nw) * (r - dist)
        else: continue
        if horiz: v.z = 0.0
        if v.length > best.length: best = v
    return best
def _root_mw(ch):
    return ch.root.parent.matrix_world @ Matrix.LocRotScale(Vector(ch.root.location), Euler(ch.root.rotation_euler), Vector(ch.root.scale))
def _collide_limb(ch, T, r, horiz):
    """Char3D hook: push a hand/foot target (root-local) out of furniture."""
    if not CUR_OBJS: return T
    Mw = _root_mw(ch); k = ch.root.scale[0]; pw = Mw @ T
    for _ in range(2):
        v = _push(pw, r * k, horiz)
        if v.length < 1e-4: break
        pw = pw + v * 1.05
    return Mw.inverted() @ pw
# body sample spheres (character-local, unscaled): legs, belly, chest, head
BODY_PTS = [((0, 0.78, 0), 0.24), ((0, 1.0, 0), 0.22), ((0, 1.2, 0), 0.18), ((0, 1.52, 0), 0.25),
            ((-0.09, 0.2, 0), 0.05), ((0.09, 0.2, 0), 0.05), ((-0.09, 0.45, 0), 0.05), ((0.09, 0.45, 0), 0.05)]
def _solve_body(ch):
    """Horizontal push (world) that clears the whole body out of the set."""
    tot = Vector((0, 0, 0)); k = ch.root.scale[0]
    for _ in range(5):
        Mw = Matrix.Translation(tot) @ _root_mw(ch); worst = Vector((0, 0, 0))
        for p, r in BODY_PTS:
            v = _push(Mw @ Vector(p), r * k, True)
            if v.length > worst.length: worst = v
        if worst.length < 0.004: break
        tot += worst * 1.1
    if tot.length > 0.6: tot *= 0.6 / tot.length          # never shove a character far from its mark
    return tot
def _w2t(v):   # world delta -> three.js delta (x, z)
    q = ROOT.matrix_world.inverted().to_3x3() @ v; return q.x, q.z

BALLS = {}; SHADOWS = {}
def _ball(ch):
    if ch.label not in BALLS:
        b = obj('tball_' + ch.label, g_sphere(0.075, 16, 12), mat_soft('#d4e84a', 0.2), parent=ch.body, ink=0.004, smooth=True)
        obj('tseam', g_torus(0.074, 0.006, 24, 6), mat_soft('#f6f6ee', 0.2), rot=(0.6, 0, 0.3), parent=b, ink=0)
        BALLS[ch.label] = b
    return BALLS[ch.label]
def _shadow(f, a, n, cam_yaw, t, live):
    key = ('shadow', n); sh = SHADOWS.get(key)
    if sh is None: sh = SHADOWS[key] = Shadow3D(f'sh{n}')
    o = a.get('opts') or {}; live.add(key)
    g = o.get('grow', 1.0); vis = g > 0.02
    if o.get('flicker') and (f // 2) % 3 == 0: vis = False
    sh.show(vis)
    if not vis: return
    s = a['s'] * max(0.02, g) * (1 + (0.06 * math.sin(f * 1.7) if o.get('flicker') else 0))
    x = a['x'] + (0.015 * math.sin(f * 2.9) if o.get('nervous') else 0)
    sh.place(x, a['y'], a['z'], cam_yaw); sh.root.scale = (s, s, s)
    reach = o.get('reach', 0.4)
    if o.get('wave'): reach = 0.4 + 0.4 * abs(math.sin(t * 5))
    sh.pose(t, reach, o.get('lean', 0))
    hr = 0.0
    if o.get('confused'): hr = 0.35 * math.sin(t * 2.5) + 0.25
    if o.get('dazed'): hr = 0.25 * math.sin(t * 6)
    sh.head.rotation_euler = (0, 0.3 * math.sin(t * 1.1), hr)
    tb = o.get('tumble', 0)
    if tb: sh.root.rotation_euler = (0, math.radians(cam_yaw), tb * 2 * math.pi)
    if o.get('dazed'): sh.root.rotation_euler = (0, math.radians(cam_yaw), 1.35)    # flat on the floor, seeing stars

def place_chars3d(f, st, C):
    global CUR_OBJS
    bpy.context.view_layer.update()
    sn = st.get('set') or st['sid']
    CUR_OBJS = _set_objs(sn)
    seen = {}; live = set(); cx, cz = C['pos'][0], C['pos'][2]; t = f / 30.0; RIGQ.clear()
    for a in st['actors']:
        who = a['who']; n = seen.get(who, 0); seen[who] = n + 1; key = (who, n)
        cam_yaw = math.degrees(math.atan2(cx - a['x'], cz - a['z']))
        if who == 'shadow': _shadow(f, a, n, cam_yaw, t, live); continue
        if who in ("jason", "shy", "cr", "cb", "cc"): RIGQ.append(a); continue
        if who not in CAST3D: continue
        ch = INST3D.get(key)
        if ch is None: ch = INST3D[key] = Char3D(dict(CAST3D[who], name=who), label=f'{who}{n}')
        live.add(key); ch.show(True)
        o = a.get('opts') or {}; k = 0.88 * a['s'] / 0.65; pose = o.get('pose'); sit = pose == 'sit'; lie = pose in ('lie', 'side')
        ch.collide = None if lie else _collide_limb
        pa, pb = _actor_at(f - 3, st['sid'], who, n), _actor_at(f + 3, st['sid'], who, n)
        dx = dz = 0.0; sp = 0.0
        if pa and pb: dx, dz = pb['x'] - pa['x'], pb['z'] - pa['z']; sp = math.hypot(dx, dz) * 30 / 6 / k
        if sp > 2.6: sp = 0.0
        if o.get('walk'): sp = 1.0
        if lie: sp = 0.0
        if o.get('yaw') is not None: yaw = o['yaw']
        elif sp > 0.18 and not sit:
            d_ = (math.degrees(math.atan2(dx, dz)) - cam_yaw + 180) % 360 - 180; yaw = cam_yaw + max(-75, min(75, d_))
        else: yaw = cam_yaw + (-20 if a.get('flip') else 20)
        yaw += o.get('spin', 0) or 0
        x, z = a['x'], a['z']; ck = f"{f}|{st['sid']}|{who}|{n}"
        ch.root.scale = (k, k * o.get('stretch', 1.0), k); ch.place(x, a['y'], z, yaw)
        if lie: ch.root.rotation_euler = (-math.pi / 2, math.pi / 2 if pose == 'side' else 0, 0)
        elif COLL_PASS and not sit:
            bpy.context.view_layer.update(); px, pz = _w2t(_solve_body(ch)); RAW_PUSH[ck] = [px, pz]
        elif ck in COLL and not sit: px, pz = COLL[ck]; ch.place(x + px, a['y'], z + pz, yaw)
        oo = dict(o); oo.pop('pose', None) if lie else None
        ex0 = o.get('expr', 'neutral'); age = 0                 # seconds since this expression started (drives the one-off 'hit')
        while age < 30:
            pa_ = _actor_at(f - age - 1, st['sid'], who, n)
            if not pa_ or (pa_.get('opts') or {}).get('expr', 'neutral') != ex0: break
            age += 1
        oo['_age'] = age / 30.0 if age < 30 else 9.0
        pz_ = card_pose(oo, t, _seed(who, n), sp, k)
        for i_, k_ in enumerate(('L', 'R')):      # in-betweens: ease an arm from its old card pose into the new one
            m0 = o.get(k_, 'hang'); ag_ = 0; pa_ = None
            while ag_ < 10:
                pa_ = _actor_at(f - ag_ - 1, st['sid'], who, n)
                if not pa_ or (pa_.get('opts') or {}).get(k_, 'hang') != m0: break
                ag_ += 1
            if ag_ < 10 and pa_ and not lie:
                o2 = dict(oo); o2[k_] = (pa_.get('opts') or {}).get(k_, 'hang'); pz0 = card_pose(o2, t, _seed(who, n), sp, k)
                u_ = (ag_ + 1) / 11.0; u_ = u_ * u_ * (3 - 2 * u_); hs = list(pz_['hands'])
                hs[i_] = tuple(a0 + (a1 - a0) * u_ for a0, a1 in zip(pz0['hands'][i_], pz_['hands'][i_])); pz_['hands'] = hs
        if o.get('handR'): hs = list(pz_['hands']); hs[1] = tuple(o['handR']); pz_['hands'] = hs
        h_ = list(pz_.get('head', (0, 0, 0)))
        if lie:     # flat in bed: no weight shift / toe taps, legs straight, arms by the sides
            pz_['hipx'] = 0; pz_['roll'] = 0; pz_['hip'] = C3['LEG']; pz_['pitch'] = 1.0 * math.sin(t * 2.6)
            pz_['feet'] = [(-0.1, 0, 0.02), (0.1, 0, 0.02)]
            if pose == 'side': pz_['feet'] = [(-0.08, 0.02, 0.12), (0.08, 0, -0.02)]; pz_['knees'] = [(0, 0, 1), (0, 0, 1)]
        if o.get('frozen'):    # paralysed: eyes only; the head and body stay still apart from a held tremor
            h_ = [0.0, 28 * o.get('look', 0), 0.0]; pz_['pitch'] = 0.6 * math.sin(t * 2.6); pz_['hipx'] = 0
        if o.get('tremble'): pz_['roll'] = pz_.get('roll', 0) + 1.8 * math.sin(t * 47); h_[2] += 1.5 * math.sin(t * 41)
        if o.get('snore'): pz_['sq'] = pz_.get('sq', 0) + 0.03 * math.sin(t * 1.8); h_[0] += 8 + 4 * math.sin(t * 1.8)
        if o.get('wobble'): pz_['roll'] = pz_.get('roll', 0) + 9 * math.sin(t * 15); pz_['hipx'] = 0.04 * math.sin(t * 15)
        if o.get('tilt'): h_[2] += o['tilt']
        if o.get('toe'): pz_['feet_yaw'] = (25 * math.sin(t * 22), -25 * math.sin(t * 22 + 1))
        if not lie:
            rel = (yaw - cam_yaw + 180) % 360 - 180 + h_[1]
            if abs(rel) > 40 and not o.get('spin'): h_[1] -= rel - math.copysign(40, rel)
        if o.get('bknees'):   # the stolen body: knees snap backwards
            kb = o['bknees']; pz_['knees'] = [(0, 0, 1 - 2 * kb), (0, 0, 1 - 2 * kb)]; pz_['hip'] = pz_.get('hip', C3['LEG']) - 0.1 * kb
        if o.get('headroll'): h_[2] += o['headroll']
        if o.get('headpitch'): h_[0] += o['headpitch']
        pz_['head'] = h_
        ch.pose(pz_)
        char_extras(ch, o)
        b = BALLS.get(ch.label)
        if o.get('ball') or (lie and pose == 'side' and FXS.get('ball')):
            b = _ball(ch); b.hide_render = False; b.location = (0, 0.45, -0.21)
            for c_ in b.children: c_.hide_render = False
        elif b:
            b.hide_render = True
            for c_ in b.children: c_.hide_render = True
        ch.set_props([o.get('propL'), o.get('propR')], cam_yaw, yaw)
    place_rigs(f, t)
    for key, ch in INST3D.items():
        if key not in live: ch.show(False)
    for key, sh in SHADOWS.items():
        if key not in live: sh.show(False)

def collide_pass():
    """Solve every frame, then smooth each character's push over time within its shot (window +-6 frames, eased)."""
    t0 = time.time()
    for i, fr in enumerate(FRAMES):
        S.frame_set(fr["f"]); apply(fr["f"], fr)
        if fr.get('blend'): apply(fr['f'], fr['blend'])
        if i % 200 == 0: print('collide', fr['f'], round(time.time() - t0), 's', flush=True)
    tracks = {}
    for ck, v in RAW_PUSH.items():
        f_, rest = ck.split('|', 1); tracks.setdefault(rest, {})[int(f_)] = v
    out = {}
    for rest, tr in tracks.items():
        for f_ in tr:
            ws = [(tr[g], 1.0 - abs(g - f_) / 7.0) for g in range(f_ - 6, f_ + 7) if g in tr]
            # keep the clearance: smooth, but never less than 85% of this frame's own push
            sx = sum(v[0] * w for v, w in ws) / sum(w for _, w in ws); sz = sum(v[1] * w for v, w in ws) / sum(w for _, w in ws)
            ox, oz = tr[f_]
            if math.hypot(sx, sz) < 0.85 * math.hypot(ox, oz): sx, sz = ox, oz
            if abs(sx) + abs(sz) > 1e-4: out[f'{f_}|{rest}'] = [round(sx, 4), round(sz, 4)]
    _json.dump(out, open(COLL_PATH, 'w'))
    big = sorted(((math.hypot(*v), k) for k, v in out.items()), reverse=True)[:15]
    print('COLLIDE_DONE', len(out), 'pushed of', len(RAW_PUSH), 'max', big[:15], flush=True)

def attach_lamp():
    """The desk lamp sits in Jeff's right hand (gripped by the stem) whenever the story says he holds it."""
    lp = FXS.get('lamp')
    if not lp or not lp.get('hold'): return
    ch = INST3D.get(('jeff', 0))
    if ch is None or ch.root.hide_render: return
    bpy.context.view_layer.update()
    hw = ch.hands[1].matrix_world.translation
    hl = ROOT.matrix_world.inverted() @ hw
    R_ = WLAMP.rotation_euler.to_matrix()
    WLAMP.location = hl - R_ @ Vector((0, 0.17, 0))

# Campers for Jason vs SCP-096: The Rematch. Teen camp counsellors built on the Chara rig (same rubber-hose limbs, flat white head),
# recoloured into tailored costumes with hats (railroad-reference look): 'ranger' (mustard shirt, red neckerchief, campaign hat, whistle),
# 'beanie' (teal hoodie, red pom-pom beanie, flashlight), 'cap' (navy windbreaker, red cap, round glasses).
CAMPER_SC = (0.86, 0.84, 0.86)
def make_camper(name, style='ranger'):
    D = make_chara(name); G = D['G']; G.scale = CAMPER_SC
    D['run_rate'] = 12.5; D['run_stride'] = 0.42; D['hip_y'] = 1.07
    EYE = mat_toon('#141418', 0.5, 0.1)
    for e_ in D['eyes']: e_.data.materials.clear(); e_.data.materials.append(EYE)
    set_chara_knife(D, 0)
    PAL = {'ranger': ('#d6a22a', '#b07e16', '#5e5a3a', '#6a4426'), 'beanie': ('#1f8a8a', '#156a6a', '#2a3050', '#2a1e16'),
           'cap': ('#26386a', '#1a284e', '#6a4a2e', '#c0742a')}[style]
    TOP = mat_toon(PAL[0], 0.95, 0.03); TOPd = mat_toon(PAL[1], 0.95, 0.03); LEG = mat_toon(PAL[2], 0.95, 0.03); HAIR = mat_toon(PAL[3], 0.85, 0.05)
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
    recolor(D['pelvis'], LEG); recolor(D['belt'], mat_toon('#2a1c12', 0.9, 0.03))
    for o_ in D['face'].children:
        if o_.name.startswith((name + '_bob', name + '_fringe', name + '_tip')): recolor(o_, HAIR)
    D['costume'] = style; D['extra'] = []
    X = lambda o_: D['extra'].append(o_) or o_
    BTN = mat_toon('#f0e8d0', 0.8, 0.05)
    if style == 'ranger':
        for o_ in D['face'].children:
            if o_.name.startswith((name + '_bob', name + '_tip')): o_.hide_render = True; D.setdefault('nohair', []).append(o_)
    if style == 'ranger':   # campaign hat (wide flat brim, pinched crown, leather band), red neckerchief, breast pockets, whistle on a cord
        HAT = mat_toon('#9a7a48', 0.9, 0.03); BAND = mat_toon('#4a2e1a', 0.85, 0.05)
        X(_o(name + '_brim', g_cyl(0.27, 0.27, 0.014, 28), HAT, loc=(0, 0.1, 0), rot=(-0.08, 0, 0), parent=D['head'], smooth=True, ink=0.005))
        X(_o(name + '_crown', g_cyl(0.085, 0.13, 0.15, 4), HAT, loc=(0, 0.18, -0.006), rot=(-0.08, math.pi / 4, 0), parent=D['head'], smooth=False, ink=0.006))
        X(_o(name + '_band', g_cyl(0.132, 0.132, 0.025, 24), BAND, loc=(0, 0.118, -0.004), rot=(-0.08, 0, 0), parent=D['head'], smooth=True, ink=0.003))
        NK = mat_toon('#c8282c', 0.9, 0.03)
        for sx in (-1, 1): X(_o(f'{name}_nkt{sx}', g_box(0.035, 0.11, 0.012), NK, loc=(sx * 0.025, 0.2, 0.135), rot=(-0.2, 0, sx * 0.35), parent=D['chest'], ink=0.003))
        X(_o(name + '_nkr', g_torus(0.075, 0.02, 18, 6), NK, loc=(0, 0.27, 0.0), rot=(0.15, 0, 0), parent=D['chest'], ink=0.003))
        for sx in (-1, 1):
            X(_o(f'{name}_pk{sx}', g_box(0.075, 0.06, 0.025), TOPd, loc=(sx * 0.085, 0.06, 0.138), rot=(-0.1, 0, 0), parent=D['chest'], ink=0.003))
            X(_o(f'{name}_pkb{sx}', g_sphere(0.008, 6, 5), BTN, loc=(sx * 0.08, 0.085, 0.15), parent=D['chest'], ink=0))
        X(_o(name + '_wh', g_cyl(0.012, 0.012, 0.04, 8), mat_toon('#c8ccd4', 0.3, 0.6), loc=(0.03, -0.02, 0.15), rot=(0, 0, 1.2), parent=D['chest'], ink=0.002))
        for k in range(4): X(_o(f'{name}_btn{k}', g_sphere(0.008, 6, 5), BTN, loc=(0, 0.12 - 0.08 * k, 0.15), parent=D['chest'], ink=0))
    if style == 'beanie':   # hoodie with hood bunched at the neck, kangaroo pocket, drawstrings; red beanie with a fold and pom-pom; flashlight
        BE = mat_toon('#c8302c', 0.9, 0.03); BEd = mat_toon('#a0201e', 0.9, 0.03)
        X(_o(name + '_bea', _ell(1.0, (0.135, 0.1, 0.135)), BE, loc=(0, 0.08, -0.005), parent=D['head'], smooth=True, ink=0.005))
        X(_o(name + '_fold', g_cyl(0.138, 0.138, 0.04, 24), BEd, loc=(0, 0.075, -0.004), parent=D['head'], smooth=True, ink=0.004))
        X(_o(name + '_pom', g_sphere(0.04, 10, 8), mat_toon('#f4f0e6', 0.9, 0.03), loc=(0, 0.19, -0.01), parent=D['head'], smooth=True, ink=0.004))
        X(_o(name + '_hood', g_torus(0.1, 0.045, 18, 8), TOPd, loc=(0, 0.27, -0.03), rot=(0.4, 0, 0), parent=D['chest'], smooth=True, ink=0.005))
        X(_o(name + '_kang', g_box(0.2, 0.08, 0.012), TOPd, loc=(0, -0.13, 0.142), parent=D['chest'], ink=0.003))
        for sx in (-1, 1): X(_o(f'{name}_ds{sx}', g_cyl(0.006, 0.006, 0.12, 6), mat_toon('#f4f0e6', 0.9, 0.03), loc=(sx * 0.035, 0.16, 0.148), parent=D['chest'], ink=0))
        FL = grp(name + '_flash', loc=(0, -0.08, 0), parent=D['hand']['R']); D['flash'] = FL
        X(_o(name + '_flb', g_cyl(0.028, 0.03, 0.18, 12), mat_toon('#d8b028', 0.6, 0.2), loc=(0, -0.02, 0.06), rot=(math.pi / 2, 0, 0), parent=FL, smooth=True, ink=0.003))
        X(_o(name + '_flh', g_cyl(0.042, 0.03, 0.05, 12), mat_toon('#3a3a40', 0.5, 0.3), loc=(0, -0.02, 0.16), rot=(math.pi / 2, 0, 0), parent=FL, smooth=True, ink=0.003))
        X(_o(name + '_fll', g_cyl(0.036, 0.036, 0.005, 12), mat_emit('#fff4c8', 6.0), loc=(0, -0.02, 0.186), rot=(math.pi / 2, 0, 0), parent=FL, ink=0))
    if style == 'cap':   # windbreaker with a white chest stripe and zip, red baseball cap with a visor, round glasses
        CAP = mat_toon('#c8282c', 0.9, 0.03); WH = mat_toon('#f0ece2', 0.9, 0.03, emit='#f0ece2', emit_s=0.2)
        X(_o(name + '_cap', _ell(1.0, (0.138, 0.085, 0.138)), CAP, loc=(0, 0.09, -0.005), parent=D['head'], smooth=True, ink=0.005))
        X(_o(name + '_visor', _ell(1.0, (0.11, 0.012, 0.1)), CAP, loc=(0, 0.08, 0.14), rot=(-0.1, 0, 0), parent=D['head'], smooth=True, ink=0.004))
        X(_o(name + '_capb', g_sphere(0.014, 8, 6), CAP, loc=(0, 0.175, -0.005), parent=D['head'], ink=0.002))
        X(_o(name + '_wstripe', g_cyl(1.0, 1.0, 0.035, 28), WH, loc=(0, 0.1, 0), parent=D['chest'], smooth=True, ink=0.003)).scale = (0.205, 1, 0.155)
        X(_o(name + '_zip', g_box(0.012, 0.5, 0.008), mat_toon('#c8ccd4', 0.4, 0.5), loc=(0, -0.02, 0.15), parent=D['chest'], ink=0))
        GL = mat_toon('#1a1a20', 0.5, 0.2)
        for sx in (-1, 1): X(_o(f'{name}_gl{sx}', g_torus(0.026, 0.005, 16, 5), GL, loc=(sx * 0.046, 0.022, 0.127), rot=(0, 0, 0), parent=D['face'], ink=0))
        X(_o(name + '_glb', g_box(0.04, 0.005, 0.005), GL, loc=(0, 0.024, 0.13), parent=D['face'], ink=0))
    return D
def camper_after_pose(D, face='afraid'):
    """pose_jason() un-hides every part: hide the knife + stripe again and set the face."""
    nm = D['name']
    for o_ in [D['blade']] + list(D['blade'].children_recursive): o_.hide_render = True
    for o_ in D['chest'].children:
        if o_.name.startswith(nm + '_stripe'): o_.hide_render = True
    set_chara_face(D, face)
    for o_ in D.get('nohair', []): o_.hide_render = True
    for sx, b in zip((-1, 1), D['brows']): b.rotation_euler = (0, 0, sx * (0.15 if face == 'calm' else -0.45))
def shy_mask(D, name):
    """Jason's hockey mask strapped onto 096's long skull (cracked decal). Hidden with mask_on(D, 0)."""
    D['smask'] = grp(name + '_smask', parent=D['head'])
    _o(name + '_smb', _ell(1.0, (0.104, 0.138, 0.05)), mat_toon('#ece6d6', 0.6, 0.1, emit='#ece6d6', emit_s=0.3), loc=(0, 0.01, 0.098), parent=D['smask'], smooth=True, ink=0.007)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_mask_crack.png'), sc=(0.107, 0.141, 0.053), R0=0.141, zmin=0.0)
    D['smaskd'] = _o(name + '_smd', bm, m, loc=(0, 0.01, 0.1), parent=D['smask'], ink=0, shadow=False)
    _o(name + '_sms', g_cyl(0.115, 0.115, 0.02, 24), mat_toon('#3a2a20', 0.9, 0.03), loc=(0, 0.05, 0.0), rot=(0.12, 0, 0), parent=D['smask'], smooth=True, ink=0.003)

# ---------------- Jason vs SCP-096: The Rematch: the rigs (Jason unmasked + coming apart, 096 wearing Jason's mask, three campers) ----------------
EXTRAS = {}
def char_extras(ch, o): pass
RIGQ = []; RIGS = {}
def _w(o): bpy.context.view_layer.update(); return ROOT.matrix_world.inverted() @ o.matrix_world.translation
def _rot(D, o):
    G = D['G']; G.rotation_mode = 'XYZ'
    G.rotation_euler = (math.radians(o.get('pitch', 0)), math.radians(o.get('yaw', 0)), math.radians(o.get('roll', 0)))
def _hide_g(g):
    g.hide_render = True
    for c_ in g.children_recursive: c_.hide_render = True
def _show_g(g):
    g.hide_render = False
    for c_ in g.children_recursive: c_.hide_render = False
def _to_local(p, a):   # ROOT-space point -> rig local (undo position + yaw)
    ya = math.radians((a.get('opts') or {}).get('yaw', 0)); dx, dy, dz = p[0] - a['x'], p[1] - a['y'], p[2] - a['z']
    return (dx * math.cos(-ya) + dz * math.sin(-ya), dy, -dx * math.sin(-ya) + dz * math.cos(-ya))
def _loc_g(D, p):      # ROOT-space point -> the rig group's own local space (honours pitch/roll)
    bpy.context.view_layer.update(); M = ROOT.matrix_world.inverted() @ D['G'].matrix_world
    return tuple(M.inverted() @ Vector(p))
def _dir_g(D, d):
    bpy.context.view_layer.update(); R_ = (ROOT.matrix_world.inverted() @ D['G'].matrix_world).to_3x3().normalized()
    return tuple((R_.inverted() @ Vector(d)).normalized())
def _aim(D, grpo, hand, d_local):
    """Point a held weapon: handle (local +z) along d_local, edge (local +y) leading (rig G space)."""
    from mathutils import Matrix as _M
    bd = Vector(d_local).normalized()
    hint = Vector((0, 0, 1)) if bd.y < -0.35 else Vector((0.0, -bd.z, bd.y))
    if hint.length < 1e-4: hint = Vector((0, 0, 1))
    e = hint - bd * hint.dot(bd)
    if e.length < 1e-4: e = Vector((0, -1, 0)) - bd * bd.y
    e.normalize(); xa = e.cross(bd).normalized()
    q = _M((xa, e, bd)).transposed().to_quaternion()
    grpo.rotation_mode = 'QUATERNION'; grpo.rotation_quaternion = hand.rotation_quaternion.inverted() @ q
CAPM = mat_toon('#a3101c', 0.35, 0.3, emit='#6a0810', emit_s=0.35)
def _rcap(nm, par, loc, rot, r):
    g = grp(nm, loc, rot, parent=par)
    _o(nm + 'c', _ell(1.0, (r, r * 0.35, r)), CAPM, parent=g, smooth=True, ink=0.004)
    _o(nm + 'b', g_sphere(r * 0.38, 8, 6), mat_toon('#efe6d2', 0.8, 0.05, emit='#efe6d2', emit_s=0.2), loc=(0, r * 0.18, 0), parent=g, smooth=True, ink=0.002)
    for k in range(3): _o(nm + 'd', _ell(1.0, (0.012, 0.035 + 0.012 * k, 0.012)), CAPM, loc=(r * 0.7 * math.cos(k * 2.1), -0.04 - 0.01 * k, r * 0.7 * math.sin(k * 2.1)), parent=g, smooth=True, ink=0)
    _hide_g(g); return g
CAMP_ = {'cr': 'ranger', 'cb': 'beanie', 'cc': 'cap'}
def _rig(k):
    if k not in RIGS:
        if k == 'jason':
            D = make_jason('jasR'); blood_jason(D, 'jasR')
            D['caps'] = {'aL': _rcap('jasR_caL', D['chest'], (-0.34, 0.2, 0), (0, 0, P2), 0.085), 'aR': _rcap('jasR_caR', D['chest'], (0.34, 0.2, 0), (0, 0, -P2), 0.085),
                         'lL': _rcap('jasR_clL', D['pelvis'], (-0.12, -0.13, 0), (math.pi, 0, 0), 0.1), 'lR': _rcap('jasR_clR', D['pelvis'], (0.12, -0.13, 0), (math.pi, 0, 0), 0.1),
                         'h': _rcap('jasR_ch', D['chest'], (0, 0.37, 0.02), (0, 0, 0), 0.075)}
        elif k == 'shy':
            D = make_shy('shyR'); blood_shy(D, 'shyR'); shy_mask(D, 'shyR')
        else:
            D = make_camper(k + 'R', CAMP_[k])
        RIGS[k] = D
    return RIGS[k]
CUTS = {'aL': (('uaL', 'faL'), ('elL', 'cfL'), 'L', None), 'aR': (('uaR', 'faR'), ('elR', 'cfR'), 'R', None),
        'lL': (('thL', 'shL'), ('knL',), None, 'L'), 'lR': (('thR', 'shR'), ('knR',), None, 'R')}
def _pose_j(a, t, hands=None):
    o = a.get('opts') or {}; D = _rig('jason')
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands' if hands else o.get('arms', 'hands'), walk=o.get('walk', 0), run=o.get('run', 0),
               hunch=o.get('hunch', 0.12), head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), mask=0, swing=o.get('swing', 0),
               hands=hands or o.get('hands'), lean=o.get('lean', 0), crouch=o.get('crouch', 0), mach_roll=o.get('mach_roll', 1.57), kick=o.get('kick', 0), kneel=o.get('kneel', 0),
               breathe=o.get('breathe', 1.0), arms_prev=None if hands else o.get('arms_prev'), arms_u=o.get('arms_u', 1.0), hands_prev=None if hands else o.get('hands_prev'), sit=o.get('sit', 0))
    _rot(D, o)
    return D
def _finish_j(D, o):
    set_blood(D, o.get('blood', 0.0))
    if not o.get('mach', 1): _hide_g(D['mach'])
    else:
        if o.get('mdirR'): _aim(D, D['mach'], D['hand']['R'], o['mdirR'])
    cut = o.get('cut') or {}
    for k, (segs, knobs, hand, foot) in CUTS.items():
        on = bool(cut.get(k))
        for s_ in segs: D['segs'][s_].hide_render = on or D['segs'][s_].hide_render
        for n_ in knobs: D['knobs'][n_].hide_render = on or D['knobs'][n_].hide_render
        if on and hand: _hide_g(D['hand'][hand])
        if on and foot: D['foot'][foot].hide_render = True
        (_show_g if on else _hide_g)(D['caps'][k])
    if cut.get('aR'): _hide_g(D['mach'])
    if cut.get('h'):
        _hide_g(D['head']); D['segs']['neck'].hide_render = True
    (_show_g if cut.get('h') else _hide_g)(D['caps']['h'])
def _pose_s(a, t, hands=None, axes=None):
    o = a.get('opts') or {}; D = _rig('shy')
    pose_shy(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands' if hands else o.get('arms', 'hang'), walk=o.get('walk', 0), run=o.get('run', 0),
             hunch=o.get('hunch', 0.25), scream=o.get('scream', 0), hands=hands or o.get('hands'), head_turn=o.get('head_turn', 0), crouch=o.get('crouch', 0.15),
             hand_axes=axes, elbows=o.get('elbows', 1.0), curl=tuple(o.get('curl', (0, 0))), sit=o.get('sit', 0))
    _rot(D, o)
    if o.get('head_tilt'): D['head'].rotation_euler.x += math.radians(o['head_tilt'])
    set_blood(D, o.get('blood', 0.0))
    sm = o.get('smask', 0)
    (_show_g if sm else _hide_g)(D['smask'])
    if sm:
        want = 'crack' if sm >= 2 else 'whole'
        if D.get('_smt') != want:
            fn = 'jason_mask_crack.png' if want == 'crack' else 'jason_mask.png'
            for n_ in D['smaskd'].active_material.node_tree.nodes:
                if n_.type == 'TEX_IMAGE': n_.image = bpy.data.images.load(os.path.join(C3_TEX, fn), check_existing=True)
            D['_smt'] = want
        if sm < 2 and 'jawd' in D:
            for o_ in D['jawd'].values(): o_.hide_render = True
    return D
def _pose_c(a, t):
    o = a.get('opts') or {}; D = _rig(a['who'])
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands', walk=o.get('walk', 0), run=o.get('run', 0), hunch=o.get('hunch', 0.05),
               head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), hands=o.get('hands'), lean=o.get('lean', 0), crouch=o.get('crouch', 0), sit=o.get('sit', 0),
               breathe=0.8, arms_prev=o.get('arms_prev'), arms_u=o.get('arms_u', 1.0), hands_prev=o.get('hands_prev'), mach_roll=1.57)
    _rot(D, o); camper_after_pose(D, o.get('face', 'afraid'))
    if 'flash' in D: (_show_g if o.get('flash', 1) else _hide_g)(D['flash'])
    return D
RIG_WHO = ('jason', 'shy', 'cr', 'cb', 'cc')
def place_rigs(f, t):
    q = {w: next((a for a in RIGQ if a['who'] == w), None) for w in RIG_WHO}
    for k, a in q.items():
        if a is None and k in RIGS:
            (pose_shy if k == 'shy' else pose_jason)(RIGS[k], (0, -40, 0), 0, t, show=False)
    ja, sa = q['jason'], q['shy']; jo = (ja.get('opts') or {}) if ja else {}; so = (sa.get('opts') or {}) if sa else {}
    J = W = None
    if ja and sa and so.get('grab'):            # 096's fists closed round Jason's wrists (his left on Jason's right)
        J = _pose_j(ja, t); _finish_j(J, jo); cut = jo.get('cut') or {}
        hs = []
        for sd, jd in (('L', 'R'), ('R', 'L')):
            if cut.get('a' + jd): hs.append(so['hands'][0 if sd == 'L' else 1] if so.get('hands') else (0.0, 1.2, 0.6))
            else: hs.append(_to_local(tuple(_w(J['hand'][jd]) + Vector((0, -0.05, 0))), sa))
        W = _pose_s(sa, t, hands=tuple(hs))
    elif ja and sa and so.get('legs'):          # 096 bent over, fists on Jason's boots
        J = _pose_j(ja, t); _finish_j(J, jo)
        hs = (_to_local(tuple(_w(J['foot']['R'])), sa), _to_local(tuple(_w(J['foot']['L'])), sa))
        W = _pose_s(sa, t, hands=hs)
    elif ja and sa and so.get('headgrab'):      # 096's right fist on top of Jason's head
        J = _pose_j(ja, t); _finish_j(J, jo)
        hp = tuple(_w(J['head']) + Vector((0, 0.18, 0)))
        W = _pose_s(sa, t, hands=(so['hands'][0] if so.get('hands') else (-0.5, 0.5, 0.3), _to_local(hp, sa)))
    elif ja and sa and jo.get('bite'):          # the machete blade clamped in 096's teeth
        W = _pose_s(sa, t); bpy.context.view_layer.update()
        mouth = _w(W['jawp']) + Vector((0, -0.12, 0))
        J0 = _pose_j(ja, t); sh = _w(J0['shp']['R']) if 'shp' in J0 else _w(J0['chest'])
        d = (mouth - sh); d.y *= 0.4; d.normalize()
        hand = mouth - d * 0.74
        J = _pose_j(ja, t, hands=(jo['hands'][0], _loc_g(J0, tuple(hand))))
        _finish_j(J, dict(jo, mdirR=None)); _aim(J, J['mach'], J['hand']['R'], _dir_g(J, tuple(d)))
    elif ja and sa and jo.get('maskput'):       # Jason presses the mask onto 096's face with both hands
        W = _pose_s(sa, t); bpy.context.view_layer.update()
        fw = Vector((math.sin(math.radians(so.get('yaw', 0))), 0, math.cos(math.radians(so.get('yaw', 0)))))
        fc = _w(W['head']) + fw * 0.2
        J = _pose_j(ja, t, hands=(_loc_g(_rig('jason'), tuple(fc + Vector((0, 0.0, 0)) - fw.cross(Vector((0, 1, 0))) * 0.12)),
                                  _loc_g(_rig('jason'), tuple(fc + fw.cross(Vector((0, 1, 0))) * 0.12))))
        _finish_j(J, jo)
    else:
        if ja: J = _pose_j(ja, t); _finish_j(J, jo)
        if sa: W = _pose_s(sa, t)
    for k in ('cr', 'cb', 'cc'):
        if q[k]: _pose_c(q[k], t)
    place_parts(f)
    hide_occluders()

OCC = []
OCC_KEEP = ('xsh', 'xcan', 'xdk', 'xw', 'hroad', 'hwalk', 'hcurb', 'hlawn', 'hdash', 'hdrive', 'hhouse', 'hroof', 'hsid', 'hporch', 'hwin', 'hdoor', 'hsky', 'hmoon', 'hman', 'hleaf', 'hjt',
            'cground', 'cpath', 'cshore', 'cwater', 'csky', 'cmoon', 'ubed', 'usurf', 'uwall', 'usky', 'uray', 'fx_', 'hfront')
def hide_occluders():
    """Set pieces between the camera and a character's head/chest are hidden for this frame (never the ground, road, house fronts or water)."""
    for o_ in OCC: o_.hide_render = False
    OCC.clear()
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); co = cam.matrix_world.translation.copy()
    import mathutils
    setobjs = set()
    for g_ in set(SETS.values()):
        if not g_.hide_render: setobjs |= set(g_.children_recursive)
    tg = []
    for k, D in RIGS.items():
        if k == 'trike': continue
        if D['G'].hide_render or D['G'].location.z < -20 or all(c_.hide_render for c_ in D['G'].children): continue
        for part in ('head', 'chest'): tg.append(D[part].matrix_world.translation.copy())
        _rt = cam.matrix_world.to_quaternion() @ mathutils.Vector((1, 0, 0)); _up = mathutils.Vector((0, 0, 1))
        _h = D['head'].matrix_world.translation; _c = D['chest'].matrix_world.translation
        tg += [_h + _up * 0.2, _h + _rt * 0.18, _h - _rt * 0.18, _c + _rt * 0.25, _c - _rt * 0.25]
    for p_ in tg:
        d_ = p_ - co; L_ = d_.length
        if L_ < 1e-3: continue
        d_.normalize(); org = co.copy(); left = L_ - 0.15
        for _ in range(8):
            hit, loc, nrm, idx, ob, mw = bpy.context.scene.ray_cast(dg, org, d_, distance=max(0.0, left))
            if not hit: break
            src = ob.original if hasattr(ob, 'original') else ob
            if src in setobjs and not src.name.startswith(OCC_KEEP) and not src.hide_render:
                top = src
                while top.parent is not None and not top.parent.name.startswith('set_'): top = top.parent
                if top.name.startswith(('cpine', 'htree', 'hlamp', 'upl', 'urock', 'uboat', 'uweed')): src = top
                src.hide_render = True; OCC.append(src)
                for c_ in src.children_recursive:
                    if not c_.hide_render: c_.hide_render = True; OCC.append(c_)
            step = (loc - org).length + 1e-3; org = loc + d_ * 1e-3; left -= step
            if left <= 0: break

# Blender stage, part 6: the per-frame driver. Reads data/frames.json (exported from your story.js in the browser),
# shows the right set, moves the camera, places the character cards, renders, and mixes dissolves. Resumable.
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def show(o, v):
    o.hide_render = not v
    for c in o.children_recursive: c.hide_render = not v
for o_ in FXG.children_recursive: o_.hide_render = True          # FX start hidden; reveal them in animate_sets
NOCEIL = [o for o in S.objects if o.name.startswith('NOCEIL')]   # ceilings stay open so the camera can look in
CS = 1.3
IMG_CACHE = {}
SHOWN_ = {}
FXS = {}          # per-frame story events for the sets (frames.json 'fx'), read by animate_sets
def apply(f, st):
    FXS.clear(); FXS.update(st.get('fx') or {}); FXS['_cam'] = st['cam']['pos']   # sets can keep smoke/glows off the lens
    setname = st.get('set') or st['sid']
    for k_, g_ in SETS.items():
        on_ = g_ == SETS[setname]
        if on_ or SHOWN_.get(g_.name, True): show(g_, on_); SHOWN_[g_.name] = on_      # several set names may share one group (e.g. a day and a night look)
    for o_ in NOCEIL: o_.hide_render = True
    c_, s_, e_, col_ = SET_LOOK[setname]; bg.inputs[0].default_value = hexc(c_); bg.inputs[1].default_value = s_; sun.data.energy = e_; sun.data.color = col_
    sx = SET_X[setname]; fill.location = (sx, -9, 4); FXG.location = (sx, 0, 0)
    animate_sets(f, setname)
    C = st['cam']; cam.location = B(C['pos']); d = B(C['look']) - B(C['pos'])
    q = d.to_track_quat('-Z', 'Y'); q = q @ Quaternion((0, 0, 1), math.radians(C.get('roll', 0))); cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q
    camd.angle_y = math.radians(C['fov'])
    D = st.get('dof', {'focus': 6, 'cinf': 0}); camd.dof.focus_distance = D['focus']; camd.dof.aperture_fstop = 2.2 if D.get('cinf', 0) > 5 else 4.5
    used = set(); place_chars3d(f, st, C)
    for o_ in CARDS: show(o_, False)
    return used
if DEMO:   # no browser export: a slow orbit over each example set, --demo-n frames each (default 3 stills)
    FRAMES = []; DN = max(1, int(arg('--demo-n', '3')))
    for k, (name, x0) in enumerate(SET_X.items()):
        for j in range(DN):
            u = j / max(DN - 1, 1); a = math.radians(-25 + 50 * u)
            FRAMES.append({'f': k * DN + j, 'sid': name, 'set': name, 'actors': [], 'dof': {'focus': 7, 'cinf': 0},
                           'cam': {'pos': [x0 + 7 * math.sin(a), 2.0, 7 * math.cos(a) - 1], 'look': [x0, 1.4, -3], 'fov': 50, 'roll': 0}})
    FR = [fr['f'] for fr in FRAMES]
import time
BYF = {fr['f']: fr for fr in FRAMES}
def render_to(p): S.render.filepath = p; bpy.ops.render.render(write_still=True)
def mix(pa, pb, w, outp):
    import numpy as np
    A = bpy.data.images.load(pa); Bi = bpy.data.images.load(pb); n = A.size[0] * A.size[1] * 4
    a = np.empty(n, np.float32); b = np.empty(n, np.float32); A.pixels.foreach_get(a); Bi.pixels.foreach_get(b)
    A.pixels.foreach_set(a * (1 - w) + b * w); A.save_render(outp, scene=S)
    bpy.data.images.remove(A); bpy.data.images.remove(Bi)
t0 = time.time(); n = 0
if COLL_PASS: collide_pass(); FR = []
for f in FR:
    outp = os.path.join(OUT, f'f{f:04d}.jpg')
    if RESUME and os.path.exists(outp): continue
    fr = BYF[f]; S.frame_set(f)
    used = apply(f, fr)
    if 'blend' in fr:     # moving dissolve between shots: render both states and mix
        ta, tb = os.path.join(OUT, f'_a{os.getpid()}.jpg'), os.path.join(OUT, f'_b{os.getpid()}.jpg')
        render_to(ta); used |= apply(f, fr['blend']); render_to(tb); mix(ta, tb, fr['blend']['w'], outp)
    else: render_to(outp)
    for pth in list(IMG_CACHE):
        if pth not in used: bpy.data.images.remove(IMG_CACHE.pop(pth))
    n += 1
    if n % 25 == 0: print(f'frame {f}  avg {(time.time() - t0) / n:.2f} s/frame', flush=True)
print(f'done {n} frames, {(time.time() - t0) / max(n, 1):.2f} s/frame')
