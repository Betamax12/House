"""Sets for Phossy Jaw. Each builder returns a dict of useful anchor points. Z-up, metres."""
import bpy, math, random
from mathutils import Vector
from lib import *

def wood_mat(c1='#5a3a24', c2='#3e2616', scale=6.0, planks=True, rough=0.8):
    k = ('wood', c1, c2, scale, planks)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new('wood'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale * 0.12, scale); L.new(tc.outputs['Object'], mp.inputs[0])
    w = N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 2.0; w.inputs['Distortion'].default_value = 6.0; w.inputs['Detail'].default_value = 3; L.new(mp.outputs[0], w.inputs[0])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = hexc(c2); r.color_ramp.elements[1].color = hexc(c1); L.new(w.outputs['Fac'], r.inputs[0])
    out = r.outputs[0]
    if planks:
        bt = N.new('ShaderNodeTexBrick'); bt.inputs['Scale'].default_value = 1.0; bt.inputs['Mortar Size'].default_value = 0.008; bt.offset = 0.37
        bt.inputs['Brick Width'].default_value = 1.6; bt.inputs['Row Height'].default_value = 0.16
        bt.inputs['Color1'].default_value = (1, 1, 1, 1); bt.inputs['Color2'].default_value = (0.8, 0.8, 0.8, 1); bt.inputs['Mortar'].default_value = (0.15, 0.15, 0.15, 1)
        mp2 = N.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (1, 1, 1); L.new(tc.outputs['Object'], mp2.inputs[0]); L.new(mp2.outputs[0], bt.inputs[0])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        L.new(out, mx.inputs['A']); L.new(bt.outputs['Color'], mx.inputs['B']); out = mx.outputs['Result']
    L.new(out, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    MATS[k] = m; return m
def brick_mat(c1='#6a3a2c', c2='#5a3024', mortar='#3a2e28', scale=4.0):
    k = ('brick', c1, c2, scale)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new('brick'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); bt = N.new('ShaderNodeTexBrick'); bt.inputs['Scale'].default_value = scale
    bt.inputs['Color1'].default_value = hexc(c1); bt.inputs['Color2'].default_value = hexc(c2); bt.inputs['Mortar'].default_value = hexc(mortar)
    bt.inputs['Mortar Size'].default_value = 0.018; bt.inputs['Brick Width'].default_value = 0.5; bt.inputs['Row Height'].default_value = 0.2
    mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0)
    L.new(mp.outputs[0], bt.inputs[0]); L.new(bt.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.95
    MATS[k] = m; return m
def noise_mat(c1, c2, scale=8.0, rough=0.9):
    k = ('noise', c1, c2, scale)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new('nz'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; L.new(tc.outputs['Object'], nz.inputs[0])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = hexc(c2); r.color_ramp.elements[1].color = hexc(c1); L.new(nz.outputs['Fac'], r.inputs[0])
    L.new(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    MATS[k] = m; return m
def box(name, c, s, m, rot=(0, 0, 0), parent=None): return ob(name, 'cube', c, s, rot, m=m, sub=0, parent=parent)
def world(col, strength=1.0, expo=0.0):
    s = sc(); s.view_settings.exposure = expo; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = hexc(col); bg.inputs[1].default_value = strength
def room(w=6, d=6, h=3.2, floor=None, wall=None, back=True, left=True, right=True, ceiling=False, y0=-3.0):
    floor = floor or wood_mat(); wall = wall or brick_mat()
    box('floor', (0, y0 + d / 2, -0.05), (w, d, 0.1), floor)
    if back: box('wallB', (0, y0 + d, h / 2), (w, 0.2, h), wall)
    if left: box('wallL', (-w / 2, y0 + d / 2, h / 2), (0.2, d, h), wall)
    if right: box('wallR', (w / 2, y0 + d / 2, h / 2), (0.2, d, h), wall)
    if ceiling: box('ceil', (0, y0 + d / 2, h), (w, d, 0.1), wall)

# ---------------- life (keeps every frame moving) ----------------
def dust(center, size, n=40, f0=0, f1=70, col='#ffe8c0', strength=4.0, r=0.006, seed=1, drift=(0.05, 0.02, 0.12)):
    rnd = random.Random(seed); m = emat(col, strength)
    for i in range(n):
        p = Vector(center) + Vector([rnd.uniform(-s / 2, s / 2) for s in size])
        o = ob(f'dust{seed}_{i}', 'sph', p, (r,) * 3, m=m, sub=0, seg=6)
        q = p + Vector([rnd.uniform(-1, 1) * drift[0], rnd.uniform(-1, 1) * drift[1], rnd.uniform(0.2, 1) * drift[2]]) * ((f1 - f0) / 30)
        key(o, 'location', f0 - 10, None, 'LINEAR'); o.location = q; key(o, 'location', f1 + 10, None, 'LINEAR')
def fumes(origin, n=16, f0=0, f1=70, col='#d8d090', spread=0.25, rise=0.6, seed=3, size=0.035, alpha=0.09):
    rnd = random.Random(seed); m = mat(col, 1.0, 0.0, emit=col, es=0.4, alpha=alpha)
    for i in range(n):
        st = f0 - 30 + rnd.uniform(0, (f1 - f0) + 30); life = rnd.uniform(40, 70)
        p = Vector(origin) + Vector((rnd.uniform(-spread, spread), rnd.uniform(-spread * 0.6, spread * 0.6), 0))
        o = ob(f'fume{seed}_{i}', 'sph', p, (size * 0.5,) * 3, m=m, sub=1, seg=12)
        key(o, 'location', st, None, 'LINEAR'); key(o, 'scale', st, None, 'LINEAR')
        o.location = p + Vector((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.1, 0.1), rise * rnd.uniform(0.7, 1.2))); o.scale = (size * 1.5,) * 3
        key(o, 'location', st + life, None, 'LINEAR'); key(o, 'scale', st + life, None, 'LINEAR')
        o.hide_render = True; o.keyframe_insert('hide_render', frame=st - 1); o.keyframe_insert('hide_render', frame=st + life + 1)
        o.hide_render = False; o.keyframe_insert('hide_render', frame=st)
def flicker(lt, f0, f1, base, amp=0.18, step=2, seed=5):
    rnd = random.Random(seed)
    for f in range(f0 - 10, f1 + 12, step):
        lt.data.energy = base * (1 + rnd.uniform(-amp, amp)); lt.data.keyframe_insert('energy', frame=f)
def candle(name, p, f0=0, f1=70, e=60, seed=5):
    box(name + 'holder', (p[0], p[1], p[2] + 0.01), (0.12, 0.12, 0.02), mat('#8a7a5a', 0.4, metal=0.6))
    ob(name + 'wax', 'cyl', (p[0], p[1], p[2] + 0.08), (0.025, 0.025, 0.14), m=mat('#f0e8d0', 0.5), sub=0)
    fl = ob(name + 'flame', 'sph', (p[0], p[1], p[2] + 0.175), (0.012, 0.012, 0.028), m=emat('#ffc060', 12.0), sub=1, seg=10)
    rnd = random.Random(seed)
    for f in range(f0 - 10, f1 + 12, 3):
        fl.scale = (0.012, 0.012, 0.028 * rnd.uniform(0.8, 1.2)); fl.rotation_euler = (rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), 0)
        fl.keyframe_insert('scale', frame=f); fl.keyframe_insert('rotation_euler', frame=f)
    lt = light(name + 'L', 'POINT', (p[0], p[1], p[2] + 0.2), e=e, col=(1.0, 0.7, 0.4), size=0.05)
    flicker(lt, f0, f1, e, seed=seed); return lt

# ---------------- sets ----------------
def attic(f0=0, f1=70, night=True, candle_on=True, candle_pos=(0.25, 0.75, 0.4)):
    world('#05060a', 0.4, 1.3)
    room(5, 4, 2.6, floor=wood_mat('#4a3020', '#2e1c10', 5), wall=wood_mat('#4e3a2a', '#35261a', 3, rough=0.9), y0=-2.0)
    roof = box('roof', (0, 0.3, 2.3), (5, 3.6, 0.08), wood_mat('#3e2c1e', '#2a1c12', 3), (math.radians(-28), 0, 0))
    for x in (-2, -1, 0, 1, 2): box(f'rafter{x}', (x, 0.3, 2.22), (0.12, 3.6, 0.14), wood_mat('#3a2616', '#24160c', 4, False), (math.radians(-28), 0, 0))
    # window (moonlight)
    box('winframe', (1.3, 1.9, 1.5), (0.7, 0.08, 0.6), wood_mat('#2a1a10', '#1a100a', 4, False))
    box('winglass', (1.3, 1.86, 1.5), (0.6, 0.02, 0.5), emat('#5a78b0', 1.6 if night else 6.0))
    box('winbar', (1.3, 1.84, 1.5), (0.03, 0.02, 0.5), wood_mat('#2a1a10', '#1a100a', 4, False)); box('winbar2', (1.3, 1.84, 1.5), (0.6, 0.02, 0.03), wood_mat('#2a1a10', '#1a100a', 4, False))
    ml = light('moon', 'AREA', (1.3, 1.6, 1.6), (math.radians(-60), 0, math.radians(180)), 40 if night else 200, (0.55, 0.65, 1.0), 0.6)
    light('nfill', 'AREA', (0.5, -1.8, 1.6), (math.radians(65), 0, math.radians(10)), 14 if night else 60, (0.5, 0.6, 1.0), 3)
    # Ada's bed (along x) and Tom's mattress
    bw = wood_mat('#5a3a22', '#3a2412', 6, False)
    box('bedframe', (-0.7, 0.6, 0.18), (1.9, 0.9, 0.12), bw)
    for x in (-1.6, 0.2):
        box(f'bedpost{x}', (x, 0.6, 0.3), (0.08, 0.9, 0.6 if x < 0 else 0.4), bw)
    box('mattress', (-0.7, 0.6, 0.3), (1.8, 0.85, 0.14), mat('#b8ac94', 0.95))
    ob('pillow', 'sph', (-1.35, 0.6, 0.42), (0.22, 0.32, 0.07), m=mat('#e0d8c8', 0.95), sub=2)
    blanket = box('blanket', (-0.55, 0.6, 0.39), (1.45, 0.88, 0.05), noise_mat('#6a5a6a', '#4a3e4a', 6))
    box('tommat', (1.0, -0.1, 0.06), (1.2, 0.7, 0.12), mat('#a89c84', 0.95))
    ob('tompillow', 'sph', (1.45, -0.1, 0.16), (0.16, 0.24, 0.06), m=mat('#d8d0c0', 0.95), sub=2)
    tblank = box('tomblanket', (0.85, -0.1, 0.14), (0.95, 0.72, 0.05), noise_mat('#5a6a7a', '#3a4a5a', 6))
    cp = candle_pos; box('crate', (cp[0], cp[1], cp[2] / 2), (0.4, 0.35, cp[2]), wood_mat('#6a4a2a', '#4a3018', 6, False))
    cl = candle('cand', cp, f0, f1, e=110) if candle_on else None
    if not candle_on:
        ob('candwax', 'cyl', (0.25, 0.75, 0.48), (0.025, 0.025, 0.14), m=mat('#f0e8d0', 0.5), sub=0)
    dust((0, 0.3, 1.2), (3, 2, 1.6), 50, f0, f1, '#c8d4ff' if not candle_on else '#ffe0b0', 3.0, seed=11)
    return dict(bed=Vector((-0.7, 0.6, 0.37)), tom=Vector((1.0, -0.1, 0.12)), candle=Vector((0.25, 0.75, 0.6)), wall=1.9, moon=ml, candle_light=cl, blanket=blanket, tblank=tblank)

def factory(f0=0, f1=70, rows=4, crowd=None, extra_fumes=True):
    world('#1a1612', 0.5, 0.7)
    room(9, 12, 4.2, floor=wood_mat('#4a3424', '#2e2016', 3), wall=brick_mat(), y0=-3.0)
    # tall windows on the left wall + light shafts
    for i, y in enumerate((-1.0, 1.5, 4.0, 6.5)):
        box(f'win{i}', (-4.38, y, 2.6), (0.05, 1.1, 1.8), emat('#d8d0b0', 3.0))
        box(f'winb{i}', (-4.35, y, 2.6), (0.04, 0.05, 1.8), mat('#1a1410')); box(f'winb2{i}', (-4.35, y, 2.6), (0.04, 1.1, 0.05), mat('#1a1410'))
        sh = box(f'shaft{i}', (-2.9, y + 0.3, 1.6), (3.4, 1.0, 0.02), emat('#fff0c8', 0.35, alpha=0.08), (0, math.radians(-38), 0))
    light('sun', 'SUN', (0, 0, 5), (math.radians(55), math.radians(-40), math.radians(-70)), 3.5, (1.0, 0.9, 0.72))
    light('ffill', 'AREA', (0, -4, 2.5), (math.radians(75), 0, 0), 400, (1.0, 0.85, 0.65), 6)
    benches = []
    tb = wood_mat('#6a4a2c', '#4a3018', 5, False)
    for r in range(rows):
        y = r * 2.2
        box(f'table{r}', (0, y, 0.74), (6.0, 0.8, 0.06), tb)
        for x in (-2.8, 2.8):
            for yy in (y - 0.32, y + 0.32): box(f'tleg{r}{x}{yy}', (x, yy, 0.37), (0.07, 0.07, 0.74), tb)
        box(f'bench{r}', (0, y + 0.75, 0.42), (6.0, 0.3, 0.05), tb)
        for x in (-2.5, 0, 2.5):
            tray = box(f'tray{r}{x}', (x, y + 0.12, 0.79), (0.6, 0.35, 0.05), mat('#3a3a38', 0.4, metal=0.5))
            box(f'paste{r}{x}', (x, y + 0.12, 0.814), (0.54, 0.29, 0.01), mat('#b89a40', 0.2, emit='#9a8a30', es=0.25))
            if extra_fumes and r < 2: fumes((x, y + 0.12, 0.85), 14, f0, f1, seed=20 + r * 3 + int(x), spread=0.2, size=0.018)
        lamp = ob(f'gas{r}', 'sph', (0, y, 2.6), (0.12, 0.12, 0.16), m=emat('#ffd890', 8.0), sub=1)
        box(f'gaspipe{r}', (0, y, 3.4), (0.02, 0.02, 1.5), mat('#222222'))
        lt = light(f'gasL{r}', 'POINT', (0, y, 2.5), e=120, col=(1.0, 0.78, 0.5), size=0.2); flicker(lt, f0, f1, 120, 0.06, 4, seed=r)
        benches.append(y)
    # match frames on the first table (sticks with red heads)
    frames_ = []
    for x in (-1.0, 1.0):
        fr = box(f'mframe{x}', (x * 0.55, 0.12, 0.83), (0.4, 0.26, 0.03), wood_mat('#8a6a3a', '#6a4a24', 8, False))
        st = ob(f'stick{x}', 'cyl', (x * 0.55 - 0.18, 0.02, 0.88), (0.004, 0.004, 0.08), m=mat('#e8d8a8'), sub=0, seg=6)
        hd = ob(f'shead{x}', 'sph', (x * 0.55 - 0.18, 0.02, 0.925), (0.007, 0.007, 0.01), m=mat('#b02a20', 0.5), sub=0, seg=8)
        for o in (st, hd):
            a = o.modifiers.new('a', 'ARRAY'); a.count = 13; a.relative_offset_displace = (0, 0, 0); a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = (0.03 / o.scale[0], 0, 0)
            a2 = o.modifiers.new('b', 'ARRAY'); a2.count = 7; a2.use_relative_offset = False; a2.use_constant_offset = True; a2.constant_offset_displace = (0, 0.03 / o.scale[1], 0)
        frames_.append((fr, st, hd))
    dust((0, 2, 2), (6, 6, 3), 70, f0, f1, '#ffe8b0', 2.5, seed=13)
    return dict(benches=benches, frames=frames_)

def tooth_lab(f0=0, f1=70):
    """Infographic cutaway: tooth in gum and jawbone, dark teal backdrop."""
    world('#06141a', 1.0)
    box('bg', (0, 3, 0), (12, 0.1, 10), emat('#0c2a33', 0.6))
    for i in range(12): box(f'grid{i}', (-5.5 + i, 2.9, 0), (0.01, 0.02, 10), emat('#1e4a56', 0.8))
    for i in range(10): box(f'gridh{i}', (0, 2.9, -4.5 + i), (12, 0.02, 0.01), emat('#1e4a56', 0.8))
    enamel = mat('#f4f0e6', 0.3, 0.1); dentin = mat('#e8d8b0', 0.6); pulp = mat('#c83a4a', 0.4, emit='#801020', es=0.4)
    crown = ob('crown', 'cube', (0, 0, 0.58), (0.95, 0.75, 0.75), m=enamel, sub=3)
    for x in (-0.18, 0.18):
        rt = ob(f'root{x}', 'cone', (x, 0, -0.1), m=dentin, sub=0, seg=24, r1=0.05, r2=0.17, depth=1.0); rt.scale = (1, 1, 0.9)
    cutter = box('cut', (0, -1.0, 0), (3, 2.0, 4), mat('#000000'))
    for o in [crown] + [bpy.data.objects[f'root{x}'] for x in (-0.18, 0.18)]:
        md = o.modifiers.new('cut', 'BOOLEAN'); md.object = cutter; md.operation = 'DIFFERENCE'
    cutter.hide_render = True; cutter.hide_viewport = True
    ob('pulpc', 'sph', (0, 0.02, 0.5), (0.2, 0.12, 0.16), m=pulp, sub=2)
    for x in (-0.18, 0.18): limb(f'canal{x}', (x * 0.6, 0.02, 0.42), (x, 0.02, -0.5), 0.05, 0.02, pulp, joints=False)
    cav = ob('cavity', 'sph', (0.18, -0.02, 0.88), (0.1, 0.08, 0.08), m=mat('#3a2418', 0.8), sub=2)
    gum = ob('gum', 'cube', (0, 0.15, 0.05), (1.3, 0.7, 0.36), m=mat('#e07a8a', 0.5, 0.3), sub=3)
    md = gum.modifiers.new('cut', 'BOOLEAN'); md.object = cutter; md.operation = 'DIFFERENCE'
    bone = ob('bone', 'cube', (0, 0.15, -0.55), (1.6, 0.8, 0.8), m=noise_mat('#e8dcc0', '#c8b890', 14), sub=2)
    md = bone.modifiers.new('cut', 'BOOLEAN'); md.object = cutter; md.operation = 'DIFFERENCE'
    rnd = random.Random(4)
    for i in range(40): ob(f'pore{i}', 'sph', (rnd.uniform(-0.7, 0.7), 0.0, rnd.uniform(-0.9, -0.25)), (rnd.uniform(0.02, 0.05),) * 3, m=mat('#a89070', 0.9), sub=0, seg=8)
    light('key', 'AREA', (-1.5, -3, 2.5), (math.radians(55), 0, math.radians(-25)), 500, (1, 0.96, 0.9), 3)
    light('rim', 'AREA', (2, 1, 2), (math.radians(60), 0, math.radians(120)), 300, (0.5, 0.9, 1.0), 2)
    return dict(cavity=Vector((0.18, -0.02, 0.9)), canal_bot=Vector((0.18, 0.02, -0.5)), bone=Vector((0, 0, -0.6)))

def particles_path(pts, n, f0, f1, col='#e8ff60', r=0.025, seed=7, jitter=0.05, stagger=None, strength=6.0):
    rnd = random.Random(seed); m = emat(col, strength); obs = []
    pts = [Vector(p) for p in pts]; stagger = stagger or (f1 - f0) * 0.6
    for i in range(n):
        st = f0 - 15 + rnd.uniform(0, stagger); dur = (f1 - f0) * rnd.uniform(0.45, 0.8)
        o = ob(f'pp{seed}_{i}', 'sph', pts[0], (r,) * 3, m=m, sub=0, seg=8); jit = Vector([rnd.uniform(-jitter, jitter) for _ in range(3)])
        for j, p in enumerate(pts):
            o.location = p + jit * (1.0 if 0 < j < len(pts) - 1 else 0.5); key(o, 'location', st + dur * j / (len(pts) - 1), None, 'LINEAR')
        obs.append(o)
    return obs

def jaw_lab(f0=0, f1=70):
    world('#06141a', 1.0)
    box('bg', (0, 3, 0), (12, 0.1, 10), emat('#0c2a33', 0.6))
    for i in range(12): box(f'grid{i}', (-5.5 + i, 2.9, 0), (0.01, 0.02, 10), emat('#1e4a56', 0.8))
    for i in range(10): box(f'gridh{i}', (0, 2.9, -4.5 + i), (12, 0.02, 0.01), emat('#1e4a56', 0.8))
    slab = ob('slab', 'cube', (0, 0.2, 0), (3.2, 0.3, 1.5), m=mat('#d8c8a4', 0.8), sub=3)
    cm = objcol_mat('cellm', 0.15); cells = []
    rnd = random.Random(9)
    for iy in range(6):
        for ix in range(13):
            x = -1.45 + ix * 0.24 + (0.12 if iy % 2 else 0); z = -0.6 + iy * 0.24
            c = ob(f'cell{ix}_{iy}', 'sph', (x, 0.02, z), (0.1, 0.06, 0.1), m=cm, sub=1, seg=12); c.color = (0.98, 0.9, 0.78, 1)
            ob(f'nuc{ix}_{iy}', 'sph', (x, -0.04, z), (0.035, 0.02, 0.035), m=mat('#a86a7a', 0.5), sub=0, seg=8)
            cells.append(c)
    vm = objcol_mat('vesm', 0.6); vessels = []
    for i, z in enumerate((-0.48, 0.0, 0.48)):
        cu = bpy.data.curves.new(f'ves{i}', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(3)
        for j, bp in enumerate(sp.bezier_points):
            bp.co = (-1.6 + j * 1.07, -0.08, z + 0.08 * math.sin(j * 2 + i)); bp.handle_left_type = bp.handle_right_type = 'AUTO'
        cu.bevel_depth = 0.035; cu.bevel_resolution = 3
        o = bpy.data.objects.new(f'ves{i}', cu); sc().collection.objects.link(o); o.data.materials.append(vm); o.color = (0.85, 0.08, 0.1, 1); vessels.append(o)
    light('key', 'AREA', (-1.5, -3, 2.5), (math.radians(55), 0, math.radians(-25)), 500, (1, 0.96, 0.9), 3)
    light('rim', 'AREA', (2, 1, 2), (math.radians(60), 0, math.radians(120)), 300, (0.5, 0.9, 1.0), 2)
    return dict(cells=cells, vessels=vessels)

def no_sign(name, loc, size=0.6, f=0, pop=6):
    """Red circled X that pops in at frame f."""
    m = emat('#ff2a2a', 4.0); e = empty(name, loc)
    ob(name + 'ring', 'tor', (0, 0, 0), (size, size, size), (math.pi / 2, 0, 0), m=m, parent=e, sub=0, seg=40, r1=0.12)
    for a in (45, -45): ob(name + f'x{a}', 'cube', (0, 0, 0), (size * 1.6, 0.05, size * 0.22), (0, math.radians(a), 0), m=m, parent=e, sub=0)
    e.scale = (0.001,) * 3; key(e, 'scale', f, None, 'BACK', easing='EASE_OUT'); e.scale = (1, 1, 1); key(e, 'scale', f + pop, None, 'CONSTANT')
    return e

def kitchen(f0=0, f1=70):
    world('#0a0806', 0.4, 1.0)
    room(5, 4, 2.6, floor=wood_mat('#4a3020', '#2e1c10', 5), wall=noise_mat('#6a5a48', '#4e4234', 3), y0=-2.0)
    tb = wood_mat('#6a4a2c', '#4a3018', 5, False)
    box('ktable', (0, 0.4, 0.74), (1.8, 0.9, 0.05), tb)
    for x in (-0.8, 0.8):
        for y in (0.05, 0.75): box(f'kleg{x}{y}', (x, y, 0.37), (0.06, 0.06, 0.74), tb)
    box('kbench', (0, 1.15, 0.44), (1.8, 0.32, 0.05), tb)
    for x in (-1.25, 1.25): box(f'kstool{x}', (x, 0.4, 0.44), (0.36, 0.36, 0.05), tb)
    ob('bread', 'sph', (0.0, 0.3, 0.82), (0.16, 0.09, 0.06), m=mat('#b07a3a', 0.7), sub=2)
    for x in (-0.55, 0.55, 0.0): ob(f'bowl{x}', 'sph', (x, 0.55 if x == 0 else 0.4, 0.8), (0.1, 0.1, 0.04), m=mat('#d8d0c0', 0.4), sub=2)
    cl = candle('kc', (0.35, 0.6, 0.765), f0, f1, e=90)
    box('stove', (-1.8, 1.7, 0.5), (0.8, 0.5, 1.0), mat('#1e1c1c', 0.6, metal=0.4))
    box('stovefire', (-1.8, 1.44, 0.35), (0.4, 0.02, 0.2), emat('#ff7a2a', 5.0))
    sl = light('stoveL', 'POINT', (-1.8, 1.2, 0.4), e=80, col=(1, 0.5, 0.2)); flicker(sl, f0, f1, 80, 0.2, 3, seed=8)
    box('shelf', (1.2, 1.88, 1.6), (1.4, 0.25, 0.04), tb)
    for i in range(5): ob(f'jar{i}', 'cyl', (0.65 + i * 0.27, 1.88, 1.72), (0.06, 0.06, 0.2), m=mat(['#6a8a7a', '#8a6a4a', '#d8d0b8', '#4a5a7a', '#9a5a4a'][i], 0.3), sub=0)
    light('fill', 'AREA', (0, -2, 2), (math.radians(60), 0, 0), 140, (0.8, 0.8, 1.0), 3)
    light('kkey', 'AREA', (1.2, -1.2, 1.8), (math.radians(55), 0, math.radians(40)), 90, (1.0, 0.8, 0.6), 1.5)
    dust((0, 0.5, 1.4), (3, 2, 1.4), 40, f0, f1, '#ffe0b0', 2.5, seed=17)
    return dict(table=Vector((0, 0.4, 0.77)))

def tram(f0=0, f1=70):
    world('#0e1218', 0.5, 0.4)
    box('tfloor', (0, 0, -0.05), (6, 2.0, 0.1), wood_mat('#5a4030', '#3a2818', 6))
    box('troof', (0, 0, 2.3), (6, 2.2, 0.08), mat('#c8b890', 0.8))
    tb = wood_mat('#7a5a34', '#5a3a1e', 6, False)
    for y, s in ((0.75, 1), (-0.75, -1)):
        box(f'tseat{y}', (0, y, 0.45), (6, 0.42, 0.06), tb); box(f'tback{y}', (0, y + s * 0.2, 0.75), (6, 0.05, 0.6), tb)
        box(f'twall{y}', (0, y + s * 0.26, 0.55), (6, 0.04, 1.1), mat('#6a2a24', 0.6))
        for i in range(6): box(f'tpil{y}{i}', (-2.7 + i * 1.08, y + s * 0.26, 1.65), (0.06, 0.05, 1.2), mat('#c8a868', 0.3, metal=0.7))
    for i in range(6): box(f'trail{i}', (0, 0, 2.15), (6, 0.03, 0.03), mat('#c8a868', 0.3, metal=0.7))
    for i in range(8):
        x = -2.6 + i * 0.75; box(f'strap{i}', (x, 0, 1.95), (0.015, 0.015, 0.36), mat('#3a2a1a'))
        ob(f'ring{i}', 'tor', (x, 0, 1.75), (0.05, 0.05, 0.05), (math.pi / 2, 0, 0), m=mat('#d8c890', 0.3, metal=0.8), sub=0, seg=16, r1=0.18)
    # street lights sliding past the far windows
    for i in range(10):
        p = box(f'stl{i}', (-6 + i * 1.4, 1.6, 1.6), (0.25, 0.05, 0.25), emat('#ffd890', 6.0))
        key(p, 'location', f0 - 10, None, 'LINEAR'); p.location = (-6 + i * 1.4 + 4.0 * (f1 - f0 + 20) / 60, 1.6, 1.6); key(p, 'location', f1 + 10, None, 'LINEAR')
    box('dusk', (0, 2.4, 1.5), (14, 0.05, 2.5), emat('#24304a', 1.2))
    light('tlamp', 'AREA', (0, 0, 2.2), (0, 0, 0), 160, (1.0, 0.86, 0.64), 3.5)
    lt = light('tl2', 'POINT', (1.5, 0.3, 2.0), e=40, col=(1.0, 0.8, 0.55)); flicker(lt, f0, f1, 40, 0.1, 5, seed=3)
    light('tfill', 'AREA', (0, -3, 1.4), (math.radians(80), 0, 0), 60, (0.7, 0.8, 1.0), 4)
    dust((0, 0, 1.2), (5, 1.6, 1.6), 30, f0, f1, '#ffe8c0', 2.0, seed=19)
    return dict(seat=0.47)

def doctor_room(f0=0, f1=70):
    world('#0a0a0c', 0.3, 1.2)
    room(5, 4, 2.8, floor=wood_mat('#3a2a1e', '#22160e', 5), wall=noise_mat('#3e4a3a', '#2e382c', 2.0), y0=-2.0)
    for x in (-2.0, -1.0, 0.0, 1.0, 2.0): box(f'pan{x}', (x, 1.88, 0.5), (0.9, 0.04, 1.0), wood_mat('#5a3a22', '#3a2412', 4, False))
    tb = wood_mat('#5a3a20', '#3a2410', 5, False)
    box('desk', (0, 0.6, 0.76), (1.6, 0.8, 0.06), tb); box('deskb', (0, 0.9, 0.38), (1.6, 0.1, 0.76), tb)
    for x in (-0.75, 0.75): box(f'dped{x}', (x, 0.6, 0.38), (0.1, 0.75, 0.76), tb)
    ob('lampbase', 'cyl', (-0.55, 0.75, 0.81), (0.08, 0.08, 0.04), m=mat('#c8a050', 0.3, metal=0.8), sub=0)
    box('lampstem', (-0.55, 0.75, 0.98), (0.02, 0.02, 0.32), mat('#c8a050', 0.3, metal=0.8))
    ob('lampshade', 'cyl', (-0.55, 0.65, 1.13), (0.07, 0.2, 0.06), (0, math.pi / 2, 0), m=mat('#1a6a3a', 0.2, emit='#0a5a2a', es=1.5), sub=1)
    ll = light('lampL', 'SPOT', (-0.55, 0.6, 1.08), (0, 0, 0), 260, (1.0, 0.88, 0.6), 0.1, spot=math.radians(110)); flicker(ll, f0, f1, 120, 0.03, 6)
    # instrument tray
    box('cloth', (0.25, 0.45, 0.795), (0.6, 0.35, 0.005), mat('#f0f0ea', 0.9))
    box('trayd', (0.25, 0.45, 0.805), (0.56, 0.3, 0.015), mat('#c8ccd0', 0.15, metal=1.0))
    steel = mat('#dfe4e8', 0.12, metal=1.0); tools = []
    for i in range(3):
        t = box(f'tool{i}', (0.0 + i * 0.07, 0.45, 0.822), (0.012, 0.16, 0.008), steel, (0, 0, math.radians(6 * (i - 1)))); tools.append(t)
        box(f'blade{i}', (0.0 + i * 0.07, 0.35, 0.822), (0.018, 0.05, 0.003), steel, (0, 0, math.radians(6 * (i - 1))))
    box('sawb', (0.38, 0.47, 0.824), (0.07, 0.24, 0.003), steel)
    for k in range(12): ob(f'sawt{k}', 'cone', (0.415, 0.37 + k * 0.018, 0.824), (0.01, 0.01, 0.012), (0, math.radians(90), 0), m=steel, sub=0, seg=3, r1=1, r2=0, depth=1)
    box('sawh', (0.38, 0.62, 0.83), (0.06, 0.08, 0.025), wood_mat('#6a3a1a', '#4a2410', 8, False))
    ob('forceps', 'tor', (0.4, 0.38, 0.822), (0.03, 0.03, 0.03), m=steel, sub=0, seg=16, r1=0.2)
    box('cab', (1.9, 1.5, 1.0), (0.8, 0.5, 2.0), tb)
    for i in range(6): ob(f'bot{i}', 'cyl', (1.65 + (i % 3) * 0.25, 1.28, 0.7 + (i // 3) * 0.6), (0.05, 0.05, 0.14), m=mat(['#2a5a3a', '#6a3a1a', '#3a3a6a'][i % 3], 0.1), sub=0)
    for x in (-0.3, 0.3): box(f'chair{x}', (x, -0.35, 0.44), (0.42, 0.4, 0.05), tb)
    light('win', 'AREA', (-2.2, -0.5, 2.0), (math.radians(60), 0, math.radians(-90)), 220, (0.7, 0.8, 1.0), 2)
    light('dfill', 'AREA', (0.8, -2.0, 1.8), (math.radians(65), 0, math.radians(20)), 120, (1.0, 0.85, 0.7), 3)
    dust((0, 0.3, 1.3), (3, 2, 1.4), 30, f0, f1, '#e8f0d8', 2.0, seed=23)
    return dict(tray=Vector((0.25, 0.45, 0.82)), tools=tools)

def gates(f0=0, f1=70):
    world('#7a8090', 0.9)
    box('street', (0, 4, -0.05), (16, 16, 0.1), noise_mat('#5a5652', '#3e3a38', 30))
    w = brick_mat('#6a3a2a', '#5a2e22', '#3a2e28', 3.0)
    box('gwallL', (-4.2, 6, 2.2), (6, 0.5, 4.4), w); box('gwallR', (4.2, 6, 2.2), (6, 0.5, 4.4), w)
    box('gpierL', (-1.3, 6, 2.6), (0.5, 0.6, 5.2), w); box('gpierR', (1.3, 6, 2.6), (0.5, 0.6, 5.2), w)
    box('sign', (0, 5.9, 4.6), (2.8, 0.1, 0.6), mat('#1e2a22', 0.6))
    text('signt', 'MATCH WORKS', (0, 5.82, 4.6), 0.36, mat('#e8d8a0', 0.4, metal=0.6), extrude=0.01)
    iron = mat('#1a1a1c', 0.5, metal=0.7)
    for side in (-1, 1):
        g = empty(f'gate{side}', (side * 1.05, 6.0, 0)); g.rotation_euler = (0, 0, math.radians(side * -75))
        for i in range(8): box(f'gbar{side}{i}', (-side * (0.08 + i * 0.12), 0, 1.4), (0.025, 0.025, 2.8), iron, parent=g)
        box(f'grail{side}', (-side * 0.5, 0, 2.7), (1.0, 0.03, 0.05), iron, parent=g); box(f'grail2{side}', (-side * 0.5, 0, 0.3), (1.0, 0.03, 0.05), iron, parent=g)
    box('yard', (0, 10, 1.5), (3, 0.1, 3), brick_mat('#5a3228', '#4a2a20', '#30261e', 3.0))
    for x in (-5, 5): box(f'chim{x}', (x, 9, 5), (0.8, 0.8, 6), w)
    fumes((-5, 9, 8.0), 14, f0, f1, '#7a7470', 1.2, 2.5, seed=31, size=0.6, alpha=0.35)
    fumes((5, 9, 8.0), 14, f0, f1, '#7a7470', 1.2, 2.5, seed=32, size=0.6, alpha=0.35)
    light('sky', 'SUN', (0, 0, 8), (math.radians(50), 0, math.radians(30)), 3.0, (0.9, 0.92, 1.0))
    light('gfill', 'AREA', (0, -4, 3), (math.radians(70), 0, 0), 300, (1, 0.95, 0.9), 6)
    dust((0, 3, 2), (8, 6, 3), 40, f0, f1, '#e0e0e0', 1.5, seed=29)
    return dict(gate=Vector((0, 6, 0)))

def calendar(f0=0, f1=70, years=(1888, 1910)):
    world('#140e0a', 0.4, 0.5)
    box('cwall', (0, 0.3, 1.5), (6, 0.1, 4), brick_mat())
    box('cback', (0, 0.22, 1.45), (0.9, 0.04, 1.1), wood_mat('#5a3a22', '#3a2412', 5, False))
    page_m = mat('#efe6d2', 0.9); ink = mat('#2a1a14', 0.6); red = mat('#a82020', 0.6)
    ys = list(range(years[0], years[1] + 1)); n = len(ys); pages = []
    span = f1 - f0 - 20
    for i, yr in enumerate(ys):
        e = empty(f'pg{yr}', (0, 0.19 - i * 0.0006, 1.95)); e.rotation_euler = (0, 0, 0)
        box(f'pgp{yr}', (0, 0, -0.45), (0.8, 0.004, 0.9), page_m, parent=e)
        box(f'pgh{yr}', (0, -0.004, -0.12), (0.8, 0.002, 0.18), red if yr in (years[0], years[1]) else mat('#2a3a5a', 0.6), parent=e)
        text(f'pgt{yr}', str(yr), (0, -0.006, -0.5), 0.3, ink, extrude=0.002, bevel=0.0, parent=e)
        if i < n - 1:
            ft = f0 + 6 + span * (i / (n - 1)) ** 0.8
            key(e, 'rotation_euler', ft, None, 'LINEAR'); key(e, 'location', ft, None, 'LINEAR')
            e.rotation_euler = (math.radians(-120), math.radians(40 - 80 * (i % 2)), 0); e.location = (1.3 * (1 if i % 2 else -1), -0.5, 0.7)
            key(e, 'rotation_euler', ft + 10, None, 'LINEAR'); key(e, 'location', ft + 10, None, 'LINEAR')
            e.hide_render = False; e.keyframe_insert('hide_render', frame=ft + 9); e.hide_render = True; e.keyframe_insert('hide_render', frame=ft + 10)
        pages.append(e)
    light('ck', 'AREA', (-1, -2.5, 2.5), (math.radians(55), 0, math.radians(-20)), 220, (1, 0.9, 0.75), 2)
    light('cf', 'AREA', (1.5, -2, 1), (math.radians(80), 0, math.radians(30)), 80, (0.7, 0.8, 1), 2)
    dust((0, -0.5, 1.6), (2, 1, 1.6), 25, f0, f1, '#ffe8c0', 2.5, seed=37)
    return dict(center=Vector((0, 0.2, 1.5)))

def crate_set(f0=0, f1=70, f_stamp=20):
    world('#0e0a08', 0.4, 0.5)
    box('cfloor', (0, 0, -0.05), (6, 6, 0.1), wood_mat('#4a3424', '#2e2016', 4))
    box('cbwall', (0, 1.6, 1.5), (6, 0.1, 3), brick_mat())
    cw = wood_mat('#9a7a4a', '#7a5a30', 6, False)
    box('crate', (0, 0, 0.35), (1.0, 0.7, 0.7), cw)
    for z in (0.12, 0.58): box(f'cslat{z}', (0, -0.36, z), (1.02, 0.03, 0.08), wood_mat('#7a5a34', '#5a3a1e', 6, False))
    for i in range(12): box(f'mbox{i}', (-0.4 + (i % 6) * 0.16, -0.2 + (i // 6) * 0.3, 0.74), (0.14, 0.24, 0.07), mat(['#c83a2a', '#e8d8a0'][i % 2], 0.6))
    text('stencil', 'WHITE PHOSPHORUS', (0, -0.36, 0.42), 0.075, mat('#2a1a10', 0.8), extrude=0.001, bevel=0)
    st = text('banned', 'BANNED', (0, -0.37, 0.27), 0.17, mat('#c81818', 0.5, emit='#a01010', es=0.6), extrude=0.002, bevel=0, rot=(math.pi / 2, 0, math.radians(-6)))
    st.scale = (0.001,) * 3; key(st, 'scale', f_stamp, None, 'BACK', easing='EASE_OUT'); st.scale = (1, 1, 1); key(st, 'scale', f_stamp + 4, None, 'CONSTANT')
    stamp = empty('stamp', (0.0, -1.2, 0.3))
    box('stamph', (0, -0.04, 0), (0.42, 0.08, 0.16), mat('#3a2418', 0.5), parent=stamp, rot=(0, 0, 0)); box('stampr', (0, 0.0, 0), (0.4, 0.01, 0.14), mat('#a01010', 0.4), parent=stamp)
    ob('stampk', 'cyl', (0, -0.16, 0), (0.03, 0.03, 0.16), (math.pi / 2, 0, 0), m=wood_mat('#8a5a2a', '#5a3a18', 8, False), parent=stamp, sub=0)
    key(stamp, 'location', f_stamp - 8, None, 'BEZIER'); stamp.location = (0, -0.44, 0.27); key(stamp, 'location', f_stamp, None, 'BEZIER')
    key(stamp, 'location', f_stamp + 3, None, 'BEZIER'); stamp.location = (0.3, -0.9, 1.2); key(stamp, 'location', f_stamp + 14, None, 'BEZIER')
    light('ck', 'AREA', (-1, -2.5, 2.2), (math.radians(60), 0, math.radians(-20)), 260, (1, 0.9, 0.75), 2)
    light('cr', 'AREA', (1.5, 1, 1.5), (math.radians(60), 0, math.radians(130)), 120, (0.6, 0.8, 1), 2)
    dust((0, -0.6, 1.0), (2, 1, 1.4), 25, f0, f1, '#ffe8c0', 2.5, seed=41)
    return dict(center=Vector((0, -0.35, 0.35)))

def today(f0=0, f1=70, sign=True):
    world('#e8f2f2', 1.2)
    box('mfloor', (0, 1, -0.05), (10, 8, 0.1), mat('#d8dcdc', 0.35))
    box('mwall', (0, 3.0, 2), (10, 0.1, 4), mat('#f2f4f4', 0.6))
    box('stripe', (0, 2.94, 0.9), (10, 0.02, 0.12), mat('#20a8a0', 0.4))
    for x in (-3, 3): box(f'hz{x}', (x, 1.0, 0.001), (0.2, 6, 0.004), mat('#f0c020', 0.5))
    if sign:
        t = text('today', 'TODAY', (0, 2.9, 2.5), 0.8, emat('#20d0c0', 2.5), extrude=0.06, bevel=0.01, font='/usr/share/fonts/opentype/inter/Inter-Bold.otf')
        t.scale = (0.001,) * 3; key(t, 'scale', f0 + 2, None, 'BACK', easing='EASE_OUT'); t.scale = (1, 1, 1); key(t, 'scale', f0 + 9, None, 'CONSTANT')
    box('mtable', (0, 0, 0.74), (1.6, 0.8, 0.04), mat('#f8f8f8', 0.3))
    for x in (-0.75, 0.75): box(f'mleg{x}', (x, 0, 0.37), (0.04, 0.7, 0.74), mat('#9aa0a4', 0.3, metal=0.8))
    light('mk', 'AREA', (-2, -3, 3), (math.radians(50), 0, math.radians(-30)), 600, (1, 1, 1), 4)
    light('mf', 'AREA', (2, -2, 2), (math.radians(60), 0, math.radians(40)), 300, (0.9, 1, 1), 4)
    dust((0, 0, 1.5), (4, 3, 2), 30, f0, f1, '#ffffff', 1.2, seed=43, r=0.004)
    return dict(table=Vector((0, 0, 0.76)))

def matchbox(name, loc, rot=(0, 0, 0), safety=True, parent=None, s=1.0):
    e = empty(name, loc, parent, rot)
    box(name + 'b', (0, 0, 0), (0.1 * s, 0.06 * s, 0.025 * s), mat('#e8d8a0' if not safety else '#2a6ab0', 0.6), parent=e)
    box(name + 'lab', (0, 0, 0.0128 * s), (0.08 * s, 0.045 * s, 0.001), mat('#c83a2a' if safety else '#2a2a2a', 0.6), parent=e)
    if safety:
        for sy in (-1, 1): box(name + f'str{sy}', (0, sy * 0.0302 * s, 0), (0.09 * s, 0.001, 0.02 * s), noise_mat('#8a2a1a', '#4a140c', 200), parent=e)
    return e
def match(name, loc, rot=(0, 0, 0), parent=None, head='#c02a1a'):
    e = empty(name, loc, parent, rot)
    ob(name + 's', 'cyl', (0, 0, -0.025), (0.0025, 0.0025, 0.05), m=mat('#e8d8a8'), parent=e, sub=0, seg=8)
    ob(name + 'h', 'sph', (0, 0, 0.0), (0.0045, 0.0045, 0.007), m=mat(head, 0.5), parent=e, sub=0, seg=10)
    return e
