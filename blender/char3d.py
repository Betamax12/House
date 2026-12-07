# 3D Ricks-style characters (replaces the flat 2D cards). Appended after parts/a_lib.py.
# Look (matched to the user's 2026-12 reference clip): pear-shaped soft-shaded body with the outfit painted on the front,
# round white head with a thick ink outline and the rick.js face as a decal, 3D bowl hair / hats, thin black noodle limbs
# with small dark hands and shoes. Characters can be seen from any angle, walk with bent knees, lean, kneel, bend over
# laughing, stand hands-on-hips, point, scratch their head.
# Coordinates: three.js Y-up under ROOT (x right, y up, +z = the character's front at yaw 0). Units: metres.
# Textures: tools/faces3d.js renders face_<char>_<expr>.png and body_<char>_<front|back>.png from the project's toon.js.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Euler

C3 = dict(LEG=0.7, BH=0.68, BWB=0.25, BWT=0.17, BD=0.2, RH=0.255, LIMB=0.0165, ARM=0.013, HAND=0.034, LINE='#2b1f1c')
C3_TEX = os.path.join(DATA, 'chars') if not DEMO else os.path.abspath(arg('--chars', 'chars'))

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
    if not fr: b.inputs['Base Color'].default_value = hexc(top); return m
    # texture: 220 x 330 rick units; the body box (132 x 225) sits centred; body mesh y 0..BH, half-width BWB at the bottom
    k = (132 / 220) / (2 * C3['BWB'])
    uv, tc = _proj_uv(nt, k, 0.5, (225 / 330) / C3['BH'], 0.5 - 112.5 / 330)
    tf = nt.nodes.new('ShaderNodeTexImage'); tf.image = fr; tf.extension = 'EXTEND'; nt.links.new(uv, tf.inputs[0])
    tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bk or fr; tb.extension = 'EXTEND'; nt.links.new(uv, tb.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(_front_mask(nt, tc, -0.25, 0.05), mx.inputs['Factor'])
    nt.links.new(tb.outputs['Color'], mx.inputs['A']); nt.links.new(tf.outputs['Color'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    return m

def mat_head(name, expr):
    """White head; the rick.js face projected onto the front (canvas spans head units -150..150, head radius = 100)."""
    key = f'head_{name}_{expr}'
    if key in bpy.data.materials: return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.75
    try: b.inputs['Specular IOR Level'].default_value = 0.12
    except Exception: pass
    f = _img(os.path.join(C3_TEX, f'face_{name}_{expr}.png')) or _img(os.path.join(C3_TEX, f'face_{name}_neutral.png'))
    if not f: b.inputs['Base Color'].default_value = hexc('#f8f6f2'); return m
    R = C3['RH']; uv, tc = _proj_uv(nt, 1 / (2.55 * R), 0.5, 1 / (2.55 * R), 0.47)
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = f; t.extension = 'CLIP'; nt.links.new(uv, t.inputs[0])
    am = nt.nodes.new('ShaderNodeMath'); am.operation = 'MULTIPLY'; nt.links.new(t.outputs['Alpha'], am.inputs[0]); nt.links.new(_front_mask(nt, tc, 0.0, 0.3), am.inputs[1])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(am.outputs[0], mx.inputs['Factor'])
    mx.inputs['A'].default_value = hexc('#f8f6f2'); nt.links.new(t.outputs['Color'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    return m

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
def _cut3(front, side, back, w=36):   # front fringe (above the brows) -> sides -> back of the head
    return lambda th: _lerp(front, side, (abs(th) - w) / 34) if abs(th) < 110 else _lerp(side, back, (abs(th) - 110) / 50)
HAIRCUTS = {
    'bob': _cut3(0.5, -0.32, -0.75),
    'short': _cut3(0.52, 0.0, -0.7),
    'bowl': _cut3(0.48, -0.05, -0.7),
    'under': _cut3(0.62, 0.3, 0.0, 30),     # what shows under a hat
}

def build_hair(parent, style, col):
    if style in (None, 'bald'): return []
    cut = HAIRCUTS.get(style, HAIRCUTS['short'])
    o = obj('hair', _cap_bm(C3['RH'] * 1.09, cut), mat_toon(col, 0.8, 0.12), parent=parent, ink=0.006, smooth=True)
    sd = o.modifiers.new('thick', 'SOLIDIFY'); sd.thickness = 0.03; sd.offset = -1
    o.modifiers.move(len(o.modifiers) - 1, 0)
    return [o]

def build_hat(parent, hat, col):
    if not hat: return []
    R = C3['RH']; out = []
    if hat == 'cap':   # police / flat cap: dome + front visor
        d = obj('capdome', _cap_bm(R * 1.12, lambda th: _lerp(0.5, 0.3, (abs(th) - 40) / 60)), mat_toon(col, 0.7, 0.15), parent=parent, ink=0.006, smooth=True)
        sd = d.modifiers.new('thick', 'SOLIDIFY'); sd.thickness = 0.02; sd.offset = -1; d.modifiers.move(len(d.modifiers) - 1, 0); out.append(d)
        bm = g_cyl(R * 0.82, R * 0.82, 0.018, 28); bmesh.ops.scale(bm, vec=(1, 1, 0.62), verts=bm.verts)
        kill = [v for v in bm.verts if v.co.z < 0.0]; bmesh.ops.delete(bm, geom=kill, context='VERTS')
        out.append(obj('visor', bm, mat_toon('#1d2a4a', 0.6, 0.2), loc=(0, R * 0.5, R * 0.7), rot=(0.28, 0, 0), parent=parent, ink=0.005, smooth=True))
    return out

def _ik(H, F, L, bend):
    """Two-bone joint between H and F (each bone L/2) bending toward `bend`."""
    d = F - H; n = d.length; half = L / 2
    if n >= L * 0.999: return H + d * 0.5
    h = math.sqrt(max(0.0, half * half - (n / 2) ** 2)); u = d.normalized()
    b = bend - u * bend.dot(u)
    if b.length < 1e-6: b = Vector((0, 0, 1)) - u * u.z
    return H + d * 0.5 + b.normalized() * h

def _noodle(H, K, F, n=14):
    c = 2 * K - (H + F) * 0.5
    return [tuple((1 - t) ** 2 * H + 2 * (1 - t) * t * c + t * t * F) for t in [i / (n - 1) for i in range(n)]]

LIMB_MAT = None
def limb_mat():
    global LIMB_MAT
    if LIMB_MAT is None: LIMB_MAT = mat_toon(C3['LINE'], 0.55, 0.25)
    return LIMB_MAT

class Char3D:
    """One character. cfg: name, top, pants, hair, hairStyle, hat, hatCol, shoes. Pose with .pose(...) each frame."""
    def __init__(self, cfg, label='c'):
        P = C3; self.cfg = cfg; self.name = cfg['name']
        self.root = grp('chr_' + label)
        self.body = obj('body_' + label, _body_bm(), mat_body(self.name, cfg.get('top', '#888888'), cfg.get('pants', '#333344')), parent=self.root, ink=0.0065, smooth=True)
        self.head = obj('head_' + label, _head_bm(), mat_head(self.name, 'neutral'), parent=self.body, ink=0.0075, smooth=True)
        self.extra = build_hair(self.head, cfg.get('hairStyle', 'short'), cfg.get('hair', '#6b4226')) if not cfg.get('hat') else []
        self.extra += build_hat(self.head, cfg.get('hat'), cfg.get('hatCol', '#2f4f9a'))
        if cfg.get('hat') and cfg.get('hairStyle') not in (None, 'bald'):   # hair peeking out under the hat
            self.extra += build_hair(self.head, 'under', cfg.get('hair', '#6b4226'))
        self.hands = [obj(f'hand{s}_' + label, g_sphere(P['HAND'], 12, 8), limb_mat(), parent=self.root, ink=0, smooth=True) for s in (0, 1)]
        shoe = g_sphere(1.0, 14, 8)
        for v in shoe.verts: v.co = Vector((v.co.x * 0.042, v.co.y * 0.028 + 0.022, v.co.z * 0.066 + 0.02))
        self.shoes = [obj(f'shoe{s}_' + label, shoe.copy(), mat_toon(cfg.get('shoes', P['LINE']), 0.5, 0.3), parent=self.root, ink=0, smooth=True) for s in (0, 1)]
        shoe.free()
        self.limbs = None; self.label = label; self.expr = 'neutral'

    def place(self, x, y, z, yaw_deg):
        self.root.location = (x, y, z); self.root.rotation_euler = (0, math.radians(yaw_deg), 0)

    def pose(self, p):
        """p: dict with hip (height), pitch/roll (body, deg), head (pitch,yaw,roll deg), feet [L,R], hands [L,R] (char-local),
        hands_body (True: hand targets in body space), knees/elbows bend dirs, expr."""
        P = C3; hipy = p.get('hip', P['LEG']); pit, rol = math.radians(p.get('pitch', 0)), math.radians(p.get('roll', 0))
        self.body.location = (0, hipy, p.get('hipz', 0)); self.body.rotation_mode = 'XYZ'; self.body.rotation_euler = (pit, 0, rol)
        hp, hyw, hr = p.get('head', (0, 0, 0)); R = P['RH']
        self.head.location = (0, P['BH'] + R * 0.62, 0); self.head.rotation_mode = 'YXZ'; self.head.rotation_euler = (math.radians(hp), math.radians(hyw), math.radians(hr))
        ex = p.get('expr', 'neutral')
        if ex != self.expr: self.head.data.materials[0] = mat_head(self.name, ex); self.expr = ex
        Mb = Matrix.Translation(Vector(self.body.location)) @ Euler(self.body.rotation_euler, 'XYZ').to_matrix().to_4x4()
        segs = []
        # legs
        for i, s in enumerate((-1, 1)):
            H = Mb @ Vector((s * 0.085, 0.05, 0)); F = Vector(p['feet'][i]); F.y += 0.035
            K = _ik(H, F, P['LEG'] * 1.03, Vector(p.get('knees', [(0, 0, 1), (0, 0, 1)])[i]))
            segs.append(_noodle(H, K, F)); sh = self.shoes[i]; sh.location = tuple(F - Vector((0, 0.035, 0)))
            sh.rotation_euler = (0, math.radians(p.get('feet_yaw', (0, 0))[i]), 0)
        # arms
        for i, s in enumerate((-1, 1)):
            S = Mb @ Vector((s * (P['BWT'] * 0.95), P['BH'] - 0.2, 0.0)); T = Vector(p['hands'][i])
            if p.get('hands_body', (True, True))[i]: T = Mb @ T
            E = _ik(S, T, 0.56, Vector(p.get('elbows', [(-1, -0.2, -0.4), (1, -0.2, -0.4)])[i]))
            segs.append(_noodle(S, E, T)); self.hands[i].location = tuple(T)
        if self.limbs: bpy.data.objects.remove(self.limbs, do_unlink=True)
        bm = bmesh.new()
        for k, pts in enumerate(segs):
            t = g_tube(pts, P['LIMB'] if k < 2 else P['ARM'], 8); me = bpy.data.meshes.new('tmp'); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
        self.limbs = obj('limbs_' + self.label, bm, limb_mat(), parent=self.root, ink=0, smooth=True)

# ---------------- pose library (character-local; body-space hands are relative to the hip pivot) ----------------
def _bh(x, y, z): return (x, y, z)
def P_stand(expr='neutral', head=(0, 0, 0)):
    return dict(feet=[(-0.1, 0, 0.02), (0.1, 0, 0.02)], hands=[(-0.27, 0.12, 0.03), (0.27, 0.12, 0.03)], expr=expr, head=head)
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
POSES = dict(stand=P_stand, hips=P_hips, walk=P_walk, kneel=P_kneel, laugh=P_laugh, point=P_point, scratch=P_scratch, backstep=P_backstep)

def blend_pose(a, b, t):
    """Smoothly mix two pose dicts (numbers / vectors lerp, expression switches at the midpoint)."""
    t = max(0.0, min(1.0, t)); s = t * t * (3 - 2 * t); out = {}
    def mix(x, y):
        if isinstance(x, (int, float)) and isinstance(y, (int, float)): return x + (y - x) * s
        if isinstance(x, (list, tuple)) and isinstance(y, (list, tuple)) and len(x) == len(y): return [mix(p, q) for p, q in zip(x, y)]
        return y if s >= 0.5 else x
    DEF = dict(hip=C3['LEG'], pitch=0, roll=0, hipz=0, head=(0, 0, 0), knees=[(0, 0, 1), (0, 0, 1)], elbows=[(-1, -0.2, -0.4), (1, -0.2, -0.4)],
               hands_body=(True, True), feet_yaw=(0, 0))
    for k in set(a) | set(b):
        x, y = a.get(k, DEF.get(k)), b.get(k, DEF.get(k))
        if k == 'hands_body' and x != y:   # convert by snapping at the midpoint (rare)
            out[k] = y if s >= 0.5 else x; continue
        out[k] = mix(x, y)
    if 'expr' in a or 'expr' in b: out['expr'] = (b if s >= 0.5 else a).get('expr', 'neutral')
    return out
