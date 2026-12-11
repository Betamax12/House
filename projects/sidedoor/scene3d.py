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

# Side Door sets (passed to blender/build.py with --sets).
# Set X offsets: lobby 0, club 120.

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

# ================================================================== OAKMONT TOWER ENTRANCE ('lobby': sidewalk outside z>0, lobby inside z<0) ==================================================================
SET_X['lobby'] = 0; LB = grp('set_lobby', (0, 0, 0)); SETS['lobby'] = LB
SET_LOOK['lobby'] = ('#bfe0f5', 0.95, 2.6, (1.0, 0.95, 0.86))
BRONZE = mat_toon('#7a5a34', 0.35, 0.5); GLASS = mat_fade('#cfe8f5'); set_alpha(GLASS, 0.16)
GLASS2 = mat_fade('#bfe0f0'); set_alpha(GLASS2, 0.22)
# ---- outside: sidewalk, curb, street, skyline across the road
obj('walk', g_plane(24, 5.2), mat_tex('walk', rep=(10, 2)), (0, 0, 2.6), (-P2, 0, 0), LB, ink=0)
obj('curb', g_box(24, 0.14, 0.25), mat_toon('#b9b2a6'), (0, 0.07, 5.2), parent=LB, ink=0.004)
obj('road', g_plane(30, 12), mat_toon('#5d5a5e', 0.9), (0, -0.01, 11.2), (-P2, 0, 0), LB, ink=0)
for k in range(10): obj('dash', g_box(1.1, 0.012, 0.14), mat_toon('#f2d14a'), (-13 + k * 3, 0.0, 9.2), parent=LB, ink=0, share='dash')
obj('skyline', g_plane(46, 16), mat_tex('skyline', unlit=True), (0, 7.2, 19), (0, math.pi, 0), LB, ink=0)
obj('farwalk', g_box(30, 0.14, 2.0), mat_toon('#c9c1b4'), (0, 0.07, 17.6), parent=LB, ink=0.004)
# ---- facade (z = 0): stone band on top, glass storefront below, bronze mullions
FAC = mat_tex('facade', rep=(6, 1))
obj('facadeT', g_box(16, 1.8, 0.35), FAC, (0, 3.9, 0), parent=LB, ink=0.008)
obj('facadeL', g_box(0.6, 4.8, 0.4), FAC, (-7.7, 2.4, 0), parent=LB, ink=0.008)
obj('facadeR', g_box(0.6, 4.8, 0.4), FAC, (7.7, 2.4, 0), parent=LB, ink=0.008)
obj('pierL', g_box(0.3, 3.0, 0.36), FAC, (-1.25, 1.5, 0), parent=LB, ink=0.006)
obj('pierM', g_box(0.22, 3.0, 0.36), FAC, (1.32, 1.5, 0), parent=LB, ink=0.006)
obj('pierR', g_box(0.3, 3.0, 0.36), FAC, (2.6, 1.5, 0), parent=LB, ink=0.006)
for x0, x1 in ((-7.4, -1.4), (2.75, 7.4)):     # storefront glass + mullions
    w = x1 - x0; obj('sglass', g_plane(w, 2.9), GLASS2, ((x0 + x1) / 2, 1.5, 0.0), parent=LB, ink=0)
    n = int(w / 1.5)
    for k in range(n + 1): obj('mull', g_box(0.07, 3.0, 0.12), BRONZE, (x0 + k * w / n, 1.5, 0), parent=LB, ink=0.003, share='mull')
    obj('mullT', g_box(w, 0.1, 0.14), BRONZE, ((x0 + x1) / 2, 2.98, 0), parent=LB, ink=0.003)
    obj('mullB', g_box(w, 0.16, 0.14), BRONZE, ((x0 + x1) / 2, 0.08, 0), parent=LB, ink=0.003)
sign(LB, 'bsign', 'bsign', 3.6, 0.9, (0.6, 3.95, 0.2))
obj('canopy', g_rbox(4.4, 0.16, 1.5, 0.05, 2), BRONZE, (0.6, 3.05, 0.75), parent=LB, ink=0.008)
for x_ in (-1.0, 0.0, 1.0, 2.0): obj('canlamp', g_sphere(0.07, 10, 8), mat_emit('#fff1c4', 3), (x_ + 0.3, 2.95, 1.1), parent=LB, ink=0, share='canl')
# ---- the revolving door (drum at the origin, wings spin around y). Objects named rv* never collide.
RD = 1.0; RH = 2.45
RVG = grp('rvdrum', (0, 0, 0), parent=LB)
for s in (-1, 1):   # curved glass side walls (open to the street and to the lobby)
    for k in range(9):
        a = math.radians(-48 + k * 12); x_ = s * RD * math.cos(a); z_ = RD * math.sin(a)
        obj('rvwall', g_plane(0.22, RH), GLASS, (x_, RH / 2, z_), (0, s * P2 - a * s if s > 0 else -P2 + a, 0), RVG, ink=0)
    obj('rvpostA', g_cyl(0.045, 0.045, RH, 10), BRONZE, (s * RD * math.cos(math.radians(48)), RH / 2, RD * math.sin(math.radians(48))), parent=RVG, ink=0.003)
    obj('rvpostB', g_cyl(0.045, 0.045, RH, 10), BRONZE, (s * RD * math.cos(math.radians(48)), RH / 2, -RD * math.sin(math.radians(48))), parent=RVG, ink=0.003)
obj('rvtop', g_cyl(RD + 0.08, RD + 0.08, 0.3, 40), BRONZE, (0, RH + 0.15, 0), parent=RVG, ink=0.008)
obj('rvtopband', g_cyl(RD + 0.1, RD + 0.1, 0.08, 40), mat_toon('#e5c158', 0.3, 0.6), (0, RH + 0.22, 0), parent=RVG, ink=0.003)
obj('rvfloor', g_cyl(RD, RD, 0.02, 40), mat_toon('#3a3236', 0.6), (0, 0.01, 0), parent=RVG, ink=0)
RVW = grp('rvwings', (0, 0, 0), parent=RVG)
obj('rvhub', g_cyl(0.07, 0.07, RH, 14), BRONZE, (0, RH / 2, 0), parent=RVW, ink=0.003)
WINGS = []
for k in range(4):
    Wg = grp(f'rvwing{k}', (0, 0, 0), (0, k * P2, 0), RVW); WINGS.append(Wg)
    obj('rvwglass', g_plane(0.86, RH - 0.2), GLASS, (0.52, RH / 2, 0), parent=Wg, ink=0)
    obj('rvwframe', beams([((0.08, 0.06, 0), (0.96, 0.06, 0)), ((0.08, RH - 0.06, 0), (0.96, RH - 0.06, 0)), ((0.96, 0.06, 0), (0.96, RH - 0.06, 0))], 0.035), BRONZE, parent=Wg, ink=0.003)
    obj('rvwbar', g_box(0.6, 0.06, 0.06), mat_toon('#e5c158', 0.3, 0.6), (0.52, 1.05, 0.05), parent=Wg, ink=0.002)
    obj('rvwbar2', g_box(0.6, 0.06, 0.06), mat_toon('#e5c158', 0.3, 0.6), (0.52, 1.05, -0.05), parent=Wg, ink=0.002)
# ---- the side door (x 1.43..2.45), hinged on its right edge, swings out to the street. Objects named sd* never collide.
SDH = grp('sdhinge', (2.45, 0, 0.05), parent=LB)
obj('sdframe', beams([((1.43, 0.0, 0.06), (1.43, 2.4, 0.06)), ((2.47, 0.0, 0.06), (2.47, 2.4, 0.06)), ((1.43, 2.4, 0.06), (2.47, 2.4, 0.06))], 0.05), BRONZE, parent=LB, ink=0.004)
obj('sdtransom', g_box(1.1, 0.5, 0.3), FAC, (1.95, 2.72, 0), parent=LB, ink=0.006)
obj('sdleaf', g_plane(0.94, 2.28), GLASS2, (-0.5, 1.18, 0), parent=SDH, ink=0)
obj('sdrail', beams([((-0.98, 0.04, 0), (-0.02, 0.04, 0)), ((-0.98, 2.32, 0), (-0.02, 2.32, 0)), ((-0.98, 0.04, 0), (-0.98, 2.32, 0)), ((-0.02, 0.04, 0), (-0.02, 2.32, 0))], 0.04), BRONZE, parent=SDH, ink=0.003)
obj('sdbar', g_box(0.8, 0.07, 0.07), mat_toon('#d8342c'), (-0.5, 1.05, -0.08), parent=SDH, ink=0.003)   # push bar inside (door swings out)
obj('sdpull', g_box(0.05, 0.4, 0.05), mat_toon('#e5c158', 0.3, 0.6), (-0.88, 1.1, 0.08), parent=SDH, ink=0.002)   # pull handle on the street side
obj('sdpush', g_plane(0.3, 0.11), mat_tex('push', unlit=True), (-0.5, 1.3, -0.035), (0, math.pi, 0), parent=SDH, ink=0)
sign(LB, 'exitsgn', 'exit', 0.5, 0.19, (1.95, 2.62, -0.17), (0, math.pi, 0))
# ---- street life outside
for x_ in (-3.2, 4.2):
    pg = grp('planter', (x_, 0, 0.9), parent=LB)
    obj('pbox', g_rbox(0.9, 0.55, 0.6, 0.05, 2), mat_toon('#3a3a42'), (0, 0.28, 0), parent=pg, ink=0.006)
    for k in range(5): obj('shrub', g_sphere(0.28, 12, 8), mat_toon(['#4f9a45', '#5fae52', '#3f8a3c'][k % 3]), (-0.28 + k * 0.14, 0.7 + 0.08 * (k % 2), 0.05 * (k % 3 - 1)), parent=pg, ink=0.006, smooth=True)
lp_ = grp('lamppost', (-5.6, 0, 4.6), parent=LB)
obj('lpp', g_cyl(0.06, 0.08, 3.6, 10), mat_toon('#2c2a33'), (0, 1.8, 0), parent=lp_, ink=0.005)
obj('lpb', g_sphere(0.2, 12, 10), mat_emit('#fff1c4', 2.0), (0, 3.7, 0), parent=lp_, ink=0.004)
bench = grp('bench', (-4.8, 0, 2.6), parent=LB)
obj('bseat', g_rbox(1.6, 0.08, 0.45, 0.03, 2), mat_toon('#9a6a3c'), (0, 0.45, 0), parent=bench, ink=0.005)
obj('bback', g_rbox(1.6, 0.4, 0.06, 0.03, 2), mat_toon('#9a6a3c'), (0, 0.75, -0.2), parent=bench, ink=0.005)
for sx in (-0.7, 0.7): obj('bleg', g_box(0.06, 0.45, 0.4), mat_toon('#2c2a33'), (sx, 0.22, 0), parent=bench, ink=0.003)
hyd = grp('hydrant', (5.6, 0, 4.5), parent=LB)
obj('hy', g_cyl(0.13, 0.15, 0.6, 14), mat_toon('#d8342c'), (0, 0.3, 0), parent=hyd, ink=0.005)
obj('hyt', g_sphere(0.14, 12, 8), mat_toon('#d8342c'), (0, 0.6, 0), parent=hyd, ink=0.004, smooth=True)
obj('hyn', g_cyl(0.05, 0.05, 0.36, 8), mat_toon('#d8342c'), (0, 0.38, 0), (0, 0, P2), hyd, ink=0.003)
PIGEONS = []
for k in range(4):
    pgn = grp('pigeon', (-2.2 + k * 0.5, 0, 3.4 + 0.3 * (k % 2)), parent=LB); PIGEONS.append(pgn)
    obj('pgb', g_sphere(0.09, 10, 8), mat_toon('#8a8f9c'), (0, 0.09, 0), parent=pgn, ink=0.003, smooth=True)
    obj('pgh', g_sphere(0.05, 8, 6), mat_toon('#6a7080'), (0.08, 0.17, 0), parent=pgn, ink=0.002, smooth=True)
    obj('pgk', g_cyl(0.0, 0.015, 0.04, 6), mat_toon('#e5a23a'), (0.13, 0.17, 0), (0, 0, -P2), pgn, ink=0)
CARS = []
for k, (col, z_) in enumerate((('#e8443c', 8.2), ('#3f86c9', 10.6), ('#f2c94c', 8.2))):
    cg = grp('car', (0, 0, z_), parent=LB); CARS.append((cg, k))
    obj('cbody', g_rbox(2.4, 0.6, 1.1, 0.12, 3), mat_toon(col, 0.35, 0.4), (0, 0.5, 0), parent=cg, ink=0.008)
    obj('ccab', g_rbox(1.3, 0.5, 1.0, 0.12, 3), mat_toon(col, 0.35, 0.4), (-0.1, 1.0, 0), parent=cg, ink=0.008)
    obj('cwin', g_box(1.2, 0.34, 1.02), mat_toon('#bfe0f0', 0.2, 0.6), (-0.1, 1.02, 0), parent=cg, ink=0)
    for sx in (-0.75, 0.75):
        for sz in (-0.5, 0.5): obj('cwh', g_cyl(0.22, 0.22, 0.16, 14), mat_toon('#1e1e24'), (sx, 0.22, sz), (P2, 0, 0), cg, ink=0.004, share='cwh')
# ---- inside: the lobby
obj('lfloor', g_plane(15, 9.5), mat_tex('lfloor', rep=(6, 4)), (0, 0.001, -4.75), (-P2, 0, 0), LB, ink=0)
obj('lwallB', g_plane(15, 4.4), mat_tex('lwall', rep=(5, 1)), (0, 2.2, -9.5), parent=LB, ink=0)
obj('lwallL', g_plane(9.5, 4.4), mat_tex('lwall', rep=(3, 1)), (-7.4, 2.2, -4.75), (0, P2, 0), LB, ink=0)
obj('lwallR', g_plane(9.5, 4.4), mat_tex('lwall', rep=(3, 1)), (7.4, 2.2, -4.75), (0, -P2, 0), LB, ink=0)
obj('NOCEILl', g_plane(15, 9.5), mat_toon('#f4efe6'), (0, 4.4, -4.75), (P2, 0, 0), LB, ink=0)
obj('lrug', g_rbox(3.0, 0.01, 2.2, 0.02, 1), mat_toon('#8a2a34'), (0.3, 0.005, -1.9), parent=LB, ink=0)
for k in range(3):     # elevators on the back wall
    ex = 1.0 + k * 1.9; obj('elevf', g_box(1.4, 2.6, 0.1), BRONZE, (ex, 1.3, -9.44), parent=LB, ink=0.006)
    for s in (-1, 1): obj('elevd', g_box(0.6, 2.4, 0.06), mat_toon('#c9ccd2', 0.25, 0.6), (ex + s * 0.31, 1.22, -9.38), parent=LB, ink=0.003)
    obj('elevl', g_sphere(0.05, 8, 6), mat_emit('#ffcf5a', 2), (ex, 2.75, -9.38), parent=LB, ink=0)
desk_ = grp('rdesk', (-3.6, 0, -5.6), parent=LB)
obj('rdk', g_rbox(2.8, 1.1, 0.8, 0.08, 3), mat_toon('#2f3d5c'), (0, 0.55, 0), parent=desk_, ink=0.008)
obj('rdtop', g_rbox(3.0, 0.08, 0.95, 0.04, 2), mat_toon('#e9e1d2'), (0, 1.12, 0), parent=desk_, ink=0.006)
obj('rdmon', g_rbox(0.55, 0.36, 0.05, 0.02, 2), mat_toon('#1e1e28'), (0.5, 1.45, -0.1), parent=desk_, ink=0.004)
obj('rdlogo', g_plane(1.4, 0.35), mat_tex('bsign', unlit=True), (0, 0.65, 0.41), parent=desk_, ink=0)
for x_, z_ in ((-6.6, -8.7), (6.6, -8.7), (-6.6, -0.8), (6.6, -0.8)):
    pl = grp('lplant', (x_, 0, z_), parent=LB)
    obj('lpot', g_cyl(0.32, 0.24, 0.6, 16), mat_toon('#e9e1d2'), (0, 0.3, 0), parent=pl, ink=0.005)
    for k in range(6): obj('lleaf', g_sphere(0.3, 10, 8), mat_toon(['#4f9a45', '#3f8a3c'][k % 2]), (0.18 * math.cos(k), 0.9 + 0.22 * (k % 3), 0.18 * math.sin(k)), parent=pl, ink=0.006, smooth=True)
TSTILE = []
for x_ in (-2.6, -1.7, 3.6, 4.5):     # security turnstiles (tripod arms), set back from the doors
    tg = grp('tstile', (x_, 0, -3.6), parent=LB)
    obj('tsbox', g_rbox(0.24, 1.0, 0.9, 0.04, 2), mat_toon('#c9ccd2', 0.3, 0.5), (0, 0.5, 0), parent=tg, ink=0.005)
    obj('tslight', g_box(0.1, 0.03, 0.2), mat_emit('#5aff7a', 2), (0, 1.02, 0.2), parent=tg, ink=0)
    arm = grp('tsarm', (0.14, 0.95, 0), (0, 0, -0.6), tg)
    for k in range(3):
        a3 = grp('tsa', (0, 0, 0), (k * 2.094, 0, 0), arm)
        obj('tsrod', g_cyl(0.02, 0.02, 0.42, 8), mat_toon('#e9ecf0', 0.2, 0.7), (0.21, 0, 0), (0, 0, P2), a3, ink=0.002)
    TSTILE.append((tg, arm))
# breakroom corner: microwave on a cart (the popcorn), fire alarm bell + strobe on the back wall
mw = grp('mwcart', (6.0, 0, -6.2), (0, -0.6, 0), LB)
obj('mwc', g_rbox(1.0, 0.9, 0.6, 0.04, 2), mat_toon('#9aa3ad'), (0, 0.45, 0), parent=mw, ink=0.006)
MWB = obj('mwb', g_rbox(0.7, 0.42, 0.45, 0.04, 2), mat_toon('#f4f1ea'), (0, 1.12, 0), parent=mw, ink=0.006)
obj('mwdoor', g_plane(0.42, 0.3), mat_toon('#2b2a33', 0.3, 0.4), (-0.1, 1.12, 0.226), parent=mw, ink=0)
obj('mwdisp', g_plane(0.15, 0.06), mat_tex('mwave', unlit=True), (0.24, 1.22, 0.226), parent=mw, ink=0)
MWL = lamp(mw, -0.1, 1.12, 0.3, energy=0, col=(1.0, 0.8, 0.4), r=0.1)
SMOKE = [{'o': p['o'], 'm': p['m']} for p in puff_pool(LB, 12, '#5a5658')]
KERNELS = spark_pool(LB, 12, '#fff3c8', 1.5)
BELL = grp('fbell', (-1.6, 2.6, -9.45), parent=LB)
obj('fbb', g_cyl(0.2, 0.2, 0.08, 20), mat_toon('#d8342c', 0.3, 0.5), (0, 0, 0.04), (P2, 0, 0), BELL, ink=0.004)
obj('fbd', g_sphere(0.17, 16, 10), mat_toon('#d8342c', 0.3, 0.5), (0, 0, 0.1), parent=BELL, ink=0.004, smooth=True)
STROBE = obj('fstrobe', g_rbox(0.18, 0.12, 0.06, 0.02, 2), mat_emit('#ffffff', 0.2), (-1.6, 2.2, -9.44), parent=LB, ink=0.003)
STROBEM = STROBE.active_material
ALARML = lamp(LB, -1.0, 2.6, -6.0, energy=0, col=(1.0, 0.15, 0.1), r=2.0)
LOBL = [lamp(LB, -3, 3.9, -3, 160), lamp(LB, 3, 3.9, -3, 160), lamp(LB, 0, 3.9, -7, 160), lamp(LB, 0.5, 3.2, 2.0, 60)]
def anim_lobby(f):
    spin = FXS.get('spin', 0.0); fold = FXS.get('fold', 0.0); jam = FXS.get('rvjam', 0.0)
    # book-fold: the wings swing parallel to the walking direction (all along the z axis), opening two wide lanes
    RVW.rotation_euler = (0, math.radians(spin) * (1 - fold) + jam * 0.02 * math.sin(f * 2.3), 0)
    F2 = FXS.get('fold2', 0.0)
    for k, Wg in enumerate(WINGS):
        tgt = math.radians(90 if k < 2 else 270); base = k * P2
        Wg.rotation_euler = (0, base + (tgt - base) * fold, 0)
        if F2:   # fold all four wings flat onto the -x radius, each swinging the long way round so none sweeps the jammed lobby-side wedge
            a0 = math.radians(spin) + base; a1 = math.radians((-180, 180, 180, 180)[k])
            Wg.rotation_euler = (0, a0 + (a1 - a0) * F2 - math.radians(spin), 0)
    if F2: RVW.rotation_euler = (0, math.radians(spin) + jam * 0.02 * math.sin(f * 2.3), 0)
    SDH.rotation_euler = (0, math.radians(100) * FXS.get('sdoor', 0.0), 0)
    for i, (cg, k) in enumerate(CARS):
        d = 1 if k != 1 else -1; x = ((f * 0.09 * (1 + 0.3 * k) + k * 13) % 34) - 17
        cg.location = (x * d, 0, cg.location[2]); cg.rotation_euler = (0, 0 if d > 0 else math.pi, 0)
    for k, p in enumerate(PIGEONS):
        hop = abs(math.sin(f * 0.18 + k * 1.3)) * 0.04
        p.location = (p.location[0], hop, p.location[2]); p.rotation_euler = (0, 0.6 * math.sin(f * 0.05 + k), 0.4 * max(0, math.sin(f * 0.21 + k * 2)))
    ts = FXS.get('tstrain', 0.0)
    for k, (tg, arm) in enumerate(TSTILE): arm.rotation_euler = (f * 0.0 + ts * 0.06 * math.sin(f * 2.1 + k) + FXS.get('tsrot', 0.0) * (k == 1), 0, -0.6)
    mwon = FXS.get('mw', 0.0) > 0; MWL.data.energy = 8 * mwon
    MWB.location = (0, 1.12 + (0.006 * math.sin(f * 2.7) if mwon else 0), 0)
    sm = FXS.get('smoke', 0.0)
    run_steam(SMOKE, (6.0 - 0.1, 1.4, -6.1), f, on=sm > 0.01, drift=(-1.2 * sm, 0.6 * sm), size=0.2 + 0.25 * sm, rise=1.4 + 1.6 * sm, a=0.25 + 0.4 * sm, sp=0.03)
    run_sparks(KERNELS, (5.9, 1.4, -6.0), f, FXS.get('pop', 0) > 0, rad=0.45, size=0.04, sp=0.06)
    al = FXS.get('alarm', 0.0) > 0; blinkon = al and (f // 4) % 2 == 0
    STROBEM.node_tree.nodes['Emission'].inputs[1].default_value = 18 if blinkon else 0.2
    ALARML.data.energy = 900 if blinkon else (250 if al else 0)
    BELL.rotation_euler = (0, 0, 0.12 * math.sin(f * 3.1) if al else 0)
    mor = FXS.get('morning', 0.0)
    for L_ in LOBL: L_.data.energy = 160 if L_ is not LOBL[3] else 60
ANIM['lobby'] = anim_lobby

# ================================================================== THE 1942 NIGHTCLUB ('club', sepia by post-grade) ==================================================================
SET_X['club'] = 120; CB = grp('set_club', (120, 0, 0)); SETS['club'] = CB
SET_LOOK['club'] = ('#ffd9a0', 0.55, 0.6, (1.0, 0.85, 0.65))
obj('cfl', g_plane(14, 12), mat_tex('cfloor', rep=(5, 5)), (0, 0.001, 0), (-P2, 0, 0), CB, ink=0)
CWAL = mat_tex('cwall', rep=(4, 1))
obj('cwB', g_plane(14, 3.8), CWAL, (0, 1.9, -6), parent=CB, ink=0)
obj('cwL', g_plane(12, 3.8), CWAL, (-7, 1.9, 0), (0, P2, 0), CB, ink=0)
obj('cwR', g_plane(12, 3.8), CWAL, (7, 1.9, 0), (0, -P2, 0), CB, ink=0)
obj('NOCEILc', g_plane(14, 12), mat_toon('#3a1c1c'), (0, 3.8, 0), (P2, 0, 0), CB, ink=0)
for x0, x1 in ((-7, -1.1), (1.1, 7)): obj('cwF', g_box(x1 - x0, 3.8, 0.2), CWAL, ((x0 + x1) / 2, 1.9, 5.0), parent=CB, ink=0.006)
obj('cwFt', g_box(2.2, 1.2, 0.2), CWAL, (0, 3.2, 5.0), parent=CB, ink=0.006)
sign(CB, 'csign', 'csign', 2.6, 0.65, (0, 3.2, 4.85), (0, math.pi, 0))
# the club's front revolving door (same build as the modern one, darker wood + brass)
CRV = grp('rvclub', (0, 0, 5.0), parent=CB); CWOOD = mat_toon('#5a3420', 0.5, 0.2); CGL = mat_fade('#f0dcb0'); set_alpha(CGL, 0.2)
for s in (-1, 1):
    for k in range(9):
        a = math.radians(-48 + k * 12); obj('rvcw', g_plane(0.22, 2.4), CGL, (s * math.cos(a), 1.2, math.sin(a)), (0, s * P2 - a * s if s > 0 else -P2 + a, 0), CRV, ink=0)
obj('rvctop', g_cyl(1.08, 1.08, 0.3, 40), CWOOD, (0, 2.55, 0), parent=CRV, ink=0.008)
CRVW = grp('rvcwings', (0, 0, 0), parent=CRV); CWINGS = []
obj('rvchub', g_cyl(0.07, 0.07, 2.4, 14), mat_toon('#c9a24a', 0.3, 0.6), (0, 1.2, 0), parent=CRVW, ink=0.003)
for k in range(4):
    Wg = grp(f'rvcwing{k}', (0, 0, 0), (0, k * P2 + 0.785, 0), CRVW); CWINGS.append(Wg)
    obj('rvcwp', g_box(0.88, 2.2, 0.06), CWOOD, (0.52, 1.2, 0), parent=Wg, ink=0.004)
    obj('rvcwg', g_box(0.6, 1.2, 0.07), CGL, (0.52, 1.5, 0), parent=Wg, ink=0)
# fake palm-tree columns, tables, bandstand, string lights
PALMS = []
for x_, z_ in ((-4.5, -3.5), (4.5, -3.5), (-4.5, 1.5), (4.5, 1.5), (-2.0, -5.2), (2.0, -5.2)):
    pg = grp('palm', (x_, 0, z_), parent=CB); PALMS.append(pg)
    for k in range(7): obj('ptr', g_cyl(0.16, 0.2, 0.42, 12), mat_toon('#a8794a' if k % 2 else '#8f633a'), (0, 0.21 + k * 0.42, 0), parent=pg, ink=0.004, share='ptr%d' % (k % 2))
    for k in range(7):
        a = k * 0.9; obj('pfr', g_rbox(1.3, 0.05, 0.3, 0.02, 1, 0.3, 0.6), mat_toon('#5f8a3a' if k % 2 else '#4f7a30'), (0.55 * math.cos(a), 3.05, 0.55 * math.sin(a)), (0.35 * math.sin(a), -a, 0.35), pg, ink=0.004)
for x_, z_ in ((-2.5, -1.5), (2.5, -1.5), (-2.8, 1.8), (2.8, 1.8)):
    tg = grp('ctable', (x_, 0, z_), parent=CB)
    obj('ctop', g_cyl(0.5, 0.5, 0.05, 20), mat_toon('#f6efe0'), (0, 0.75, 0), parent=tg, ink=0.004)
    obj('ccloth', g_cyl(0.52, 0.56, 0.3, 20, caps=False), mat_toon('#f6efe0'), (0, 0.6, 0), parent=tg, ink=0.004)
    obj('cleg', g_cyl(0.05, 0.05, 0.75, 8), mat_toon('#3a2a1a'), (0, 0.37, 0), parent=tg, ink=0.003)
    obj('ccandle', g_cyl(0.03, 0.03, 0.14, 8), mat_toon('#f6efe0'), (0, 0.84, 0), parent=tg, ink=0.002)
    obj('cflame', g_sphere(0.03, 8, 6), mat_emit('#ffcf6a', 4), (0, 0.94, 0), parent=tg, ink=0, share='cflm')
obj('stage', g_rbox(6.0, 0.5, 2.0, 0.05, 2), mat_toon('#6e1f24'), (0, 0.25, -5.0), parent=CB, ink=0.008)
drum_ = grp('bdrum', (1.4, 0.5, -5.0), parent=CB)
obj('bdr', g_cyl(0.42, 0.42, 0.32, 24), mat_toon('#f6efe0'), (0, 0.42, 0), (P2, 0, 0), drum_, ink=0.006)
obj('bdrr', g_torus(0.42, 0.03, 24, 6), mat_toon('#c9a24a'), (0, 0.42, 0.17), parent=drum_, ink=0)
pno = grp('piano', (-1.6, 0.5, -5.2), parent=CB)
obj('pnb', g_rbox(1.4, 1.1, 0.6, 0.04, 2), mat_toon('#1e1a1a'), (0, 0.55, 0), parent=pno, ink=0.008)
obj('pnk', g_box(1.3, 0.05, 0.25), mat_toon('#f6efe0'), (0, 0.75, 0.4), parent=pno, ink=0.003)
for k in range(3): obj('mstand', g_cyl(0.02, 0.02, 1.0, 6), mat_toon('#c9a24a'), (-0.4 + k * 0.6, 1.0, -4.5), parent=CB, ink=0.002)
BULBS = []
for k in range(26):
    x_ = -6.5 + k * 0.52; y_ = 3.4 - 0.25 * math.sin(math.pi * ((k % 13) / 12.0))
    BULBS.append(obj('bulb', g_sphere(0.05, 8, 6), mat_emit('#ffd98a', 3), (x_, y_, -0.5), parent=CB, ink=0, share='bulb'))
CLUBL = [lamp(CB, -3, 3.2, 0, 110, (1.0, 0.8, 0.55)), lamp(CB, 3, 3.2, 0, 110, (1.0, 0.8, 0.55)), lamp(CB, 0, 3.0, -4.5, 140, (1.0, 0.7, 0.45)), lamp(CB, 0, 2.8, 4.0, 90, (1.0, 0.8, 0.55))]
# the fire: flames climb the back-left palm and roll along the ceiling; smoke banks down
FIREG = grp('fire', (-2.0, 0, -5.2), parent=CB); FLAMES = []
for k in range(14):
    a = k * 2.39; r_ = 0.12 + 0.05 * (k % 3); y_ = 0.6 + (k % 7) * 0.4
    FLAMES.append(obj('flame', g_cyl(0.0, 0.16, 0.5, 8), mat_emit(['#ffb43a', '#ff7a2a', '#ffd25a'][k % 3], 6), (r_ * math.cos(a), y_, r_ * math.sin(a)), parent=FIREG, ink=0, shadow=False))
CEILF = [obj('cflamesheet', g_rbox(1.4, 0.06, 0.9, 0.03, 1), mat_emit('#ff8a2a', 4), (-2.0 + k * 1.2, 3.72, -4.6 + k * 0.6), parent=CB, ink=0, shadow=False) for k in range(6)]
FIREL = [lamp(CB, -2.0, 2.0, -4.6, 0, (1.0, 0.5, 0.15), 0.8), lamp(CB, 0.5, 3.0, -2.0, 0, (1.0, 0.45, 0.12), 1.2)]
CSMOKE = [{'o': p['o'], 'm': p['m']} for p in puff_pool(CB, 16, '#3a3032')]
HAT = grp('lonehat', (0.4, 0, 3.6), (0, 0.5, 0), CB)
obj('lhd', g_sphere(0.13, 14, 10), mat_toon('#2b2a33'), (0, 0.06, 0), parent=HAT, ink=0.004, smooth=True)
obj('lhb', g_cyl(0.22, 0.22, 0.02, 24), mat_toon('#2b2a33'), (0, 0.02, 0), parent=HAT, ink=0.004)
Y42 = grp('y42', (0, 0, 0), parent=CB)
obj('y42c', g_plane(1.2, 0.6), mat_tex('y1942', unlit=True), (0, 0, 0), parent=Y42, ink=0.006)
def anim_club(f):
    fire = FXS.get('fire', 0.0); t = f / 30.0
    CRVW.rotation_euler = (0, math.radians(FXS.get('cspin', 0.0)) + FXS.get('jam', 0.0) * 0.025 * math.sin(f * 2.9), 0)
    for k, o in enumerate(FLAMES):
        on = fire > (k / 14.0) * 0.8; o.hide_render = not on
        if on: s_ = (0.7 + 0.5 * abs(math.sin(f * 0.7 + k * 1.3))) * min(1.0, fire * 1.6); o.scale = (s_, s_ * (1.2 + 0.4 * math.sin(f * 1.1 + k)), s_)
    for k, o in enumerate(CEILF):
        on = fire > 0.55 + k * 0.07; o.hide_render = not on
        if on: o.scale = (1.0 + 0.15 * math.sin(f * 0.6 + k), 1, 1.0 + 0.1 * math.sin(f * 0.8 + k))
    for k, L_ in enumerate(FIREL): L_.data.energy = (220 if k == 0 else 320) * fire * (0.75 + 0.25 * math.sin(f * 1.3 + k * 2))
    dark = FXS.get('cdark', 0.0)
    for L_ in CLUBL: L_.data.energy = 110 * (1 - 0.7 * dark)
    for k, b in enumerate(BULBS): b.hide_render = dark > 0.5 and (k * 7 + f // 6) % 5 == 0
    sm = FXS.get('csmoke', 0.0)
    run_steam(CSMOKE, (-1.5, 2.2, -4.2), f, on=sm > 0.01, drift=(2.5 * sm, 5.0 * sm), size=0.35 + 0.5 * sm, rise=1.2, a=0.2 + 0.45 * sm, sp=0.02)
    for k, p in enumerate(PALMS): p.rotation_euler = (0, 0, 0.01 * math.sin(f * 0.05 + k))
    HAT.hide_render = not FXS.get('hat', 0)
    for c_ in HAT.children: c_.hide_render = not FXS.get('hat', 0)
    y = FXS.get('y42', 0.0); vis = y > 0.01
    for c_ in Y42.children: c_.hide_render = not vis
    if vis:
        cp = FXS['_cam']; Y42.location = tuple(FXS.get('y42p', (0, 2.4, 2.0)))
        s_ = max(0.001, M_back(y)); Y42.scale = (s_, s_, s_)
        Y42.rotation_euler = (0, math.atan2(cp[0] - (Y42.location[0] + 120), cp[2] - Y42.location[2]), 0.05 * math.sin(f * 0.2))
ANIM['club'] = anim_club
# ---- atmospheric haze (non-scattering, set-coloured)
_W = bpy.context.scene.world; _wnt = _W.node_tree
_wout = [n_ for n_ in _wnt.nodes if n_.type == 'OUTPUT_WORLD'][0]
HAZE = _wnt.nodes.new('ShaderNodeVolumePrincipled'); _wnt.links.new(HAZE.outputs[0], _wout.inputs['Volume'])
HAZE.inputs['Color'].default_value = (0, 0, 0, 1); HAZE.inputs['Density'].default_value = 0.0
try:
    S.eevee.volumetric_start = 1.0; S.eevee.volumetric_end = 80.0; S.eevee.volumetric_tile_size = '16'; S.eevee.volumetric_samples = 16
except Exception: pass
SET_HAZE = {'lobby': (0.003, '#fff4e4'), 'club': (0.012, '#ffd9a0')}
def set_haze(setname):
    d_, col_ = SET_HAZE.get(setname, (0.0, '#ffffff')); c_ = hexc(col_)
    HAZE.inputs['Density'].default_value = d_
    HAZE.inputs['Emission Color'].default_value = c_; HAZE.inputs['Emission Strength'].default_value = d_ * 0.85
def animate_sets(f, setname):
    sun.rotation_euler = (math.radians(50), 0, math.radians(-25))
    for o_ in FXG.children_recursive: o_.hide_render = True
    set_haze(setname)
    if setname in ANIM: ANIM[setname](f)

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
FX_NAMES = ('NOCEIL', 'drop', 'stm', 'note', 'zs', 'rstar', 'bonk', 'fog', 'glass', 'fx_', 'rv', 'sd', 'spk', 'flame', 'cflame', 'pg', 'car', 'cw', 'dash', 'y42', 'lh', 'walk', 'road', 'lfloor', 'cfl', 'lrug', 'sglass', 'mull')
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
    seen = {}; live = set(); cx, cz = C['pos'][0], C['pos'][2]; t = f / 30.0
    for a in st['actors']:
        who = a['who']; n = seen.get(who, 0); seen[who] = n + 1; key = (who, n)
        cam_yaw = math.degrees(math.atan2(cx - a['x'], cz - a['z']))
        if who == 'shadow': _shadow(f, a, n, cam_yaw, t, live); continue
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
        ch.root.scale = (k, k, k); ch.place(x, a['y'], z, yaw)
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
        pz_['head'] = h_
        ch.pose(pz_)
        b = BALLS.get(ch.label)
        if o.get('ball') or (lie and pose == 'side' and FXS.get('ball')):
            b = _ball(ch); b.hide_render = False; b.location = (0, 0.45, -0.21)
            for c_ in b.children: c_.hide_render = False
        elif b:
            b.hide_render = True
            for c_ in b.children: c_.hide_render = True
        ch.set_props([o.get('propL'), o.get('propR')], cam_yaw, yaw)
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
FXS = {}          # per-frame story events for the sets (frames.json 'fx'), read by animate_sets
def apply(f, st):
    FXS.clear(); FXS.update(st.get('fx') or {}); FXS['_cam'] = st['cam']['pos']   # sets can keep smoke/glows off the lens
    setname = st.get('set') or st['sid']
    for k_, g_ in SETS.items(): show(g_, g_ == SETS[setname])      # several set names may share one group (e.g. a day and a night look)
    for o_ in NOCEIL: o_.hide_render = True
    c_, s_, e_, col_ = SET_LOOK[setname]; bg.inputs[0].default_value = hexc(c_); bg.inputs[1].default_value = s_; sun.data.energy = e_; sun.data.color = col_
    sx = SET_X[setname]; fill.location = (sx, -9, 4); FXG.location = (sx, 0, 0)
    animate_sets(f, setname)
    C = st['cam']; cam.location = B(C['pos']); d = B(C['look']) - B(C['pos'])
    q = d.to_track_quat('-Z', 'Y'); q = q @ Quaternion((0, 0, 1), math.radians(C.get('roll', 0))); cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q
    camd.angle_y = math.radians(C['fov'])
    D = st.get('dof', {'focus': 6, 'cinf': 0}); camd.dof.focus_distance = D['focus']; camd.dof.aperture_fstop = 2.2 if D.get('cinf', 0) > 5 else 4.5
    used = set(); GRADE['g'] = st.get('grade'); place_chars3d(f, st, C)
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
GRADE = {'g': None}
def _sepia(p, amt):
    import numpy as np
    I = bpy.data.images.load(p); n = I.size[0] * I.size[1] * 4; a = np.empty(n, np.float32); I.pixels.foreach_get(a); a = a.reshape(-1, 4)
    r, g, b = a[:, 0].copy(), a[:, 1].copy(), a[:, 2].copy(); y = 0.3 * r + 0.59 * g + 0.11 * b
    sr, sg, sb = np.clip(y * 1.12 + 0.04, 0, 1), np.clip(y * 0.93 + 0.02, 0, 1), np.clip(y * 0.68, 0, 1)
    W_, H_ = I.size; yy, xx = np.mgrid[0:H_, 0:W_]; v = 1 - 0.45 * (((xx / W_ - 0.5) ** 2 + (yy / H_ - 0.5) ** 2) * 2.2).ravel()
    a[:, 0] = (r * (1 - amt) + sr * amt) * (1 - amt + amt * v); a[:, 1] = (g * (1 - amt) + sg * amt) * (1 - amt + amt * v); a[:, 2] = (b * (1 - amt) + sb * amt) * (1 - amt + amt * v)
    I.pixels.foreach_set(a.ravel()); I.save_render(p, scene=S); bpy.data.images.remove(I)
def render_to(p):
    S.render.filepath = p; bpy.ops.render.render(write_still=True)
    if GRADE['g']: _sepia(p, GRADE['g'])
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
        ta, tb = os.path.join(OUT, '_a.jpg'), os.path.join(OUT, '_b.jpg')
        render_to(ta); used |= apply(f, fr['blend']); render_to(tb); mix(ta, tb, fr['blend']['w'], outp)
    else: render_to(outp)
    for pth in list(IMG_CACHE):
        if pth not in used: bpy.data.images.remove(IMG_CACHE.pop(pth))
    n += 1
    if n % 25 == 0: print(f'frame {f}  avg {(time.time() - t0) / n:.2f} s/frame', flush=True)
print(f'done {n} frames, {(time.time() - t0) / max(n, 1):.2f} s/frame')
