"""Phossy Jaw shot builders. Each shot(L) builds its set, cast, animation and camera for frames 0..L+handle."""
import bpy, math, random
from mathutils import Vector, Quaternion, Euler
from lib import *
from rig import Char
from sets import *
import cast as C

D = math.radians
def cam(L, keys, H=6, noise=0.003, name='cam'):
    """keys: (u, pos, target, lens, roll_deg); u in 0..1 is mapped to frames -10..L+H+10 so the move never eases to a stop on screen."""
    cd = bpy.data.cameras.new(name); co = bpy.data.objects.new(name, cd); sc().collection.objects.link(co); sc().camera = co
    cd.clip_start = 0.01; cd.clip_end = 200; co.rotation_mode = 'QUATERNION'
    for u, pos, tgt, lens, roll in keys:
        f = -10 + u * (L + H + 20)
        co.location = pos; d = Vector(tgt) - Vector(pos)
        q = d.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), D(roll)); co.rotation_quaternion = q
        cd.lens = lens
        co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_quaternion', frame=f); cd.keyframe_insert('lens', frame=f)
    if noise:
        for fc in co.animation_data.action.fcurves:
            if fc.data_path == 'location':
                m = fc.modifiers.new('NOISE'); m.strength = noise; m.scale = 18; m.phase = fc.array_index * 7.3
    return co

def facing(c):
    y = c.root.rotation_euler.z; return Vector((math.sin(y), -math.cos(y), 0))

def lying(c, loc, head_dir=-1):
    """Lay a character on her side facing -Y, head toward head_dir*X."""
    c.root.location = loc; c.root.rotation_euler = (0, D(90 * head_dir), 0)

def glow_light(loc, f_es, col=(0.45, 1.0, 0.55)):
    lt = light('glowL', 'POINT', loc, e=0, col=col, size=0.05)
    for f, e in f_es: lt.data.energy = e; lt.data.keyframe_insert('energy', frame=f)
    return lt

def cover(name, center, scale, m=None):
    return ob(name, 'sph', center, scale, m=m or noise_mat('#6a5a6a', '#4a3e4a', 6), sub=2)

def prop_hand(name, side, loc, rot, skin='#eecbb4', sleeve='#6d5a4e', s=1.0, fist=False, arm_len=0.35):
    e = empty(name, loc, rot=rot); hand(name + 'h', side, mat(skin, 0.6, 0.2), e, s, fist)
    limb(name + 'sl', (0, 0, 0), (0, 0, arm_len), 0.032 * s, 0.04 * s, mat(sleeve), e)
    return e

def girls_at_table(y, xs, f0, f1, seed=0, skip=()):
    out = []; rnd = random.Random(seed)
    for i, x in enumerate(xs):
        if i in skip: continue
        P = C.GIRLS[(i + seed) % len(C.GIRLS)]
        g = Char(f'G{seed}_{i}', P, (x, y + 0.62, 0)); dip_cycle(g, f0, f1, phase=rnd.randint(0, 20), tray_y=-0.5)
        out.append(g)
    return out

def held_frame(name):
    """Match frame (wooden frame + 12x6 sticks with red heads) held flat between the hands."""
    e = empty(name)
    box(name + 'w', (0, 0, 0), (0.3, 0.2, 0.025), wood_mat('#8a6a3a', '#6a4a24', 8, False), parent=e)
    st = ob(name + 's', 'cyl', (-0.12, -0.075, 0.03), (0.003, 0.003, 0.06), m=mat('#e8d8a8'), sub=0, seg=6, parent=e)
    hd = ob(name + 'h', 'sph', (-0.12, -0.075, 0.062), (0.005, 0.005, 0.008), m=mat('#b02a20', 0.5), sub=0, seg=8, parent=e)
    for o in (st, hd):
        a1 = o.modifiers.new('a', 'ARRAY'); a1.count = 12; a1.use_relative_offset = False; a1.use_constant_offset = True; a1.constant_offset_displace = (0.022 / o.scale[0], 0, 0)
        a2 = o.modifiers.new('b', 'ARRAY'); a2.count = 7; a2.use_relative_offset = False; a2.use_constant_offset = True; a2.constant_offset_displace = (0, 0.025 / o.scale[1], 0)
    return e

def dip_cycle(c, f0, f1, phase=0, tray_y=-0.5, period=26, frame=False):
    """Seated at a bench, dipping frames: down / up snaps on the beat (frame held between the hands, heads down)."""
    c.pose(0, T=1, sit=1, dz=-0.22, lean=22, head=(18, 0, 0), L=dict(t=(0.15, tray_y, 0.86), palm=(0, 0, -1)), R=dict(t=(-0.15, tray_y, 0.86), palm=(0, 0, -1)))
    fr = None
    if frame:
        fr = held_frame(c.name + '_frame'); fr.parent = c.root; fr.rotation_euler = (math.pi, 0, 0); fr.location = (0, tray_y, 0.84); key(fr, 'location', 0, None, 'CONSTANT')
    f = f0 + phase; up = True; prev = 0.84
    while f < f1 + 10:
        z = 0.81 if up else 0.92
        c.pose(f, T=5, L=dict(t=(0.15, tray_y, z), palm=(0, 0, -1)), R=dict(t=(-0.15, tray_y, z), palm=(0, 0, -1)), head=(22 if up else 14, (f % 7) - 3, 0))
        if fr is not None:
            fr.location = (0, tray_y, prev - 0.03); key(fr, 'location', f, None, 'BACK', easing='EASE_OUT'); fr.location = (0, tray_y, z - 0.03); key(fr, 'location', f + 5, None, 'CONSTANT')
            if up:   # drips when lifting out
                for k in range(3):
                    dp = ob(f'{c.name}_drip{f}_{k}', 'sph', (0, 0, 0), (0.006, 0.006, 0.009), m=mat('#c8a840', 0.2, emit='#806010', es=0.3), sub=0, seg=8)
                    dp.parent = c.root; p0 = Vector((-0.08 + 0.08 * k, tray_y, 0.86)); dp.location = p0; key(dp, 'location', f + 13 + 3 * k, None, 'LINEAR')
                    dp.location = p0 + Vector((0, 0, -0.05)); key(dp, 'location', f + 18 + 3 * k, None, 'LINEAR')
                    dp.hide_render = True; dp.keyframe_insert('hide_render', frame=f + 12 + 3 * k); dp.keyframe_insert('hide_render', frame=f + 19 + 3 * k)
                    dp.hide_render = False; dp.keyframe_insert('hide_render', frame=f + 13 + 3 * k)
            prev = z
        up = not up; f += period // 2
    return fr

# =====================================================================================
def s01a(L):
    S = attic(0, L, night=True, candle_on=False); bpy.data.objects['blanket'].hide_render = True
    a = Char('Ada', C.ADA, state='adaglow'); lying(a, (0.0, 0.6, 0.52))
    cover('cov', (-0.3, 0.6, 0.48), (0.6, 0.42, 0.14))
    sc().view_settings.exposure = 0.2
    a.pose(0, T=1, face='blink', glow=0.8, head=(0, 0, 0)); a.pose(18, T=6, face='happy', glow=1.9); a.pose(40, T=4, glow=2.3, head=(0, -6, 0))
    a.bake()
    gl = glow_light((-1.33, 0.25, 0.5), [(0, 0.3), (18, 0.6), (L + 6, 1.0)])
    light('rimf', 'AREA', (-1.0, -0.6, 1.2), (D(50), 0, D(-10)), 6, (0.55, 0.65, 1.0), 1)
    f = Vector((-1.33, 0.5, 0.5))
    light('facek', 'AREA', (-1.15, -0.5, 1.05), (D(55), 0, D(-8)), 14, (0.6, 0.75, 1.0), 0.6)
    f = Vector((-1.36, 0.52, 0.56))
    cam(L, [(0, f + Vector((0.22, -1.05, 0.3)), f, 44, 28), (1, f + Vector((0.08, -0.82, 0.16)), f, 48, 20)])

def s01b(L):
    S = attic(0, L, night=True, candle_on=False); bpy.data.objects['blanket'].hide_render = True
    a = Char('Ada', C.ADA, state='adaglow'); lying(a, (0.0, 0.6, 0.52))
    cover('cov', (-0.3, 0.6, 0.48), (0.6, 0.42, 0.14))
    sc().view_settings.exposure = 0.2
    a.pose(0, T=1, face='happy', glow=2.3); a.pose(12, T=4, face='scared', glow=2.8, head=(-8, 10, 0)); a.pose(36, T=5, glow=3.2, head=(-12, 4, 0))
    a.bake()
    glow_light((-1.33, 0.25, 0.5), [(0, 1.0), (12, 2.0), (L + 6, 3.0)])
    light('rimf', 'AREA', (-1.0, -0.6, 1.2), (D(50), 0, D(-10)), 6, (0.55, 0.65, 1.0), 1)
    f = Vector((-1.2, 0.5, 0.48))
    light('facek', 'AREA', (-1.15, -0.5, 1.05), (D(55), 0, D(-8)), 10, (0.6, 0.75, 1.0), 0.6)
    f = Vector((-1.36, 0.52, 0.56))
    cam(L, [(0, f + Vector((0.05, -0.8, 0.12)), f, 48, 22), (0.5, f + Vector((0.25, -1.3, 0.35)), f + Vector((0.15, 0, 0)), 38, 12), (1, f + Vector((0.45, -1.9, 0.65)), f + Vector((0.35, 0, -0.05)), 30, -8)])

TITLE_GOLD = None
def title(co, f_drop=4, f_sub=16):
    gold = mat('#d8a840', 0.25, metal=1.0, emit='#a07020', es=0.6)
    t = text('title', 'PHOSSY JAW', (0, 0.25, -2.0), 0.26, gold, extrude=0.03, bevel=0.006, rot=(0, 0, 0), parent=co)
    t.location = (0, 0.9, -2.0); key(t, 'location', f_drop, None, 'BACK', easing='EASE_OUT'); t.location = (0, 0.28, -2.0); key(t, 'location', f_drop + 7, None, 'CONSTANT')
    s = text('sub', 'THE GLOWING SMILE', (0, 0.02, -2.0), 0.09, mat('#f0e0b0', 0.4, metal=0.6, emit='#806030', es=0.5), extrude=0.008, bevel=0.002, rot=(0, 0, 0), parent=co)
    s.scale = (0.001,) * 3; key(s, 'scale', f_sub, None, 'BACK', easing='EASE_OUT'); s.scale = (1, 1, 1); key(s, 'scale', f_sub + 6, None, 'CONSTANT')

def s02a(L):
    S = factory(0, L, rows=3)
    a = Char('Ada', C.ADA, (0, 0.62, 0)); dip_cycle(a, 0, L + 6, 4, frame=True); a.bake()
    for y, seed in ((0.0, 1), (2.2, 2), (4.4, 3)):
        for g in girls_at_table(y, [-2.2, -1.1, 1.1, 2.2] if y == 0 else [-2.0, -0.7, 0.7, 2.0], 0, L + 6, seed): g.bake()
    co = cam(L, [(0, (0.6, -4.2, 3.6), (0, 2.0, 0.6), 24, 4), (1, (-0.3, -3.0, 2.3), (0, 1.5, 0.9), 26, -2)])
    title(co)

def s02b(L):
    S = factory(0, L, rows=2)
    a = Char('Ada', C.ADA, (0, 0.62, 0)); dip_cycle(a, 0, L + 6, 2, period=30, frame=True); a.bake()
    for g in girls_at_table(0.0, [-1.2, 1.2], 0, L + 6, 5): g.bake()
    fr = bpy.data.objects['mframe-1.0']
    f = Vector((0, 0.12, 0.86))
    cam(L, [(0, f + Vector((-0.45, -0.62, 0.08)), f + Vector((0, 0.08, 0.06)), 40, 6), (1, f + Vector((0.3, -0.58, 0.16)), f + Vector((0, 0.18, 0.12)), 36, -4)])

def s03a(L):
    S = attic(0, L, night=True, candle_on=True); bpy.data.objects['tomblanket'].hide_render = True
    t = Char('Tom', C.TOMBED); lying(t, (0.49, -0.1, 0.22), head_dir=1); t.root.rotation_euler = (0, D(90), 0)
    cover('tcov', (0.8, -0.1, 0.2), (0.6, 0.38, 0.13), noise_mat('#5a6a7a', '#3a4a5a', 6))
    t.pose(0, T=1, face='happy'); t.pose(26, T=5, face='neutral', head=(0, -10, 0)); t.pose(40, T=4, face='happy'); t.bake(); t.blinks(0, L)
    a = Char('Ada', C.ADA, (-0.35, 0.25, 0), yaw=40)
    a.pose(0, T=1, sit=1, dz=-0.3, lean=8, face='happy', L=dict(t=(0.3, -0.25, 0.85), palm=(0, -1, 0.4)), R=dict(t=(-0.15, -0.25, 0.48)))
    a.pose(14, T=5, L=dict(t=(0.35, -0.35, 1.05), palm=(0.3, -1, 0)), head=(-4, 8, 6), lean=14)
    a.pose(36, T=5, L=dict(t=(0.25, -0.3, 0.75), palm=(0, -1, 0.5)), head=(6, -6, -4), face='neutral'); a.bake(); a.blinks(0, L, phase=9)
    light('fillw', 'AREA', (0, -1.5, 1.4), (D(70), 0, 0), 8, (1, 0.75, 0.5), 2)
    cam(L, [(0, (0.95, -2.35, 0.95), (0.72, 0.1, 0.6), 24, 3), (1, (0.55, -2.0, 0.78), (0.62, 0.15, 0.62), 25, -3)])

def s03b(L):
    S = attic(0, L, night=True, candle_on=True, candle_pos=(-0.22, 0.98, 0.62)); bpy.data.objects['tomblanket'].hide_render = True
    cl = bpy.data.objects['candL']; cl.data.shadow_soft_size = 0.004; cl.data.energy = 140; bpy.data.objects['moon'].data.energy = 8
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name not in ('candL',): o.data.use_shadow = False
    box('plaster', (-0.6, 1.5, 0.95), (3.0, 0.04, 1.9), mat('#b8a888', 0.95))
    t = Char('Tom', C.TOMBED); lying(t, (0.49, -0.1, 0.22), head_dir=1)
    cover('tcov', (0.8, -0.1, 0.2), (0.6, 0.38, 0.13), noise_mat('#5a6a7a', '#3a4a5a', 6))
    t.pose(0, T=1, face='happy'); t.pose(20, T=4, face='happy', head=(-6, 8, 0)); t.pose(38, T=4, head=(4, -4, 0)); t.bake(); t.blinks(0, L, phase=20)
    a = Char('Ada', C.ADA, (-0.45, 0.72, 0), yaw=180)
    hz = 0.92
    a.pose(0, T=1, sit=1, dz=-0.3, face='happy', head=(-14, 0, 0), L=dict(t=(0.03, -0.45, hz), palm=(1, 0, 0)), R=dict(t=(-0.03, -0.45, hz - 0.02), palm=(-1, 0, 0)))
    for i, f in enumerate(range(8, L + 6, 9)):   # bunny ears twitch
        a.pose(f, T=3, L=dict(t=(0.03, -0.45, hz + 0.02 * (i % 2)), palm=(1, 0, 0), wr=(25 * (i % 2), 0, 0)), R=dict(t=(-0.03, -0.45, hz - 0.02), palm=(-1, 0, 0), wr=(-20 * ((i + 1) % 2), 0, 0)))
    a.bake()
    cl.data.use_shadow = False
    sm = mat('#120a06', 1.0, 0.0, alpha=0.82); bun = empty('bunny', (-1.85, 1.472, 1.22)); bun.scale = (1.35, 1, 1.35)
    ob('bhead', 'sph', (0, 0, 0), (0.16, 0.005, 0.12), m=sm, parent=bun, sub=1)
    ob('bsnout', 'sph', (-0.15, 0, -0.03), (0.08, 0.005, 0.06), m=sm, parent=bun, sub=1)
    ob('barm', 'sph', (0.2, 0, -0.14), (0.22, 0.005, 0.07), (0, D(25), 0), m=sm, parent=bun, sub=1)
    ears = []
    for k, x in enumerate((-0.02, 0.07)):
        e = empty(f'ear{k}', (x, 0, 0.08), bun); ob(f'earm{k}', 'sph', (0, 0, 0.13), (0.035, 0.005, 0.14), m=sm, parent=e, sub=1); ears.append(e)
    for i, f in enumerate(range(8, L + 6, 9)):
        for k, e in enumerate(ears):
            e.rotation_euler = (0, D((-10 if k == 0 else 12) + (25 if (i + k) % 2 else 0) * (1 if k else -1)), 0); key(e, 'rotation_euler', f, None, 'BACK', easing='EASE_OUT')
        bun.location = (-1.85, 1.472, 1.22 + 0.02 * (i % 2)); key(bun, 'location', f, None, 'BACK', easing='EASE_OUT')
    cam(L, [(0, (0.9, -1.2, 0.5), (-0.75, 1.5, 0.95), 22, 4), (1, (0.65, -1.3, 0.6), (-0.85, 1.6, 1.0), 23, -2)])

def s04a(L):
    S = factory(0, L, rows=2, extra_fumes=False)
    fumes((0, 0.12, 0.84), 50, -20, L + 6, '#e0d080', 0.16, 0.9, seed=51, size=0.008, alpha=0.1)
    a = Char('Ada', C.ADA, (0, 0.62, 0)); a.pose(0, T=1, sit=1, dz=-0.22, lean=22, head=(18, 0, 0), L=dict(t=(0.13, -0.5, 0.84), palm=(0, 0, -1)), R=dict(t=(-0.13, -0.5, 0.84), palm=(0, 0, -1)))
    a.pose(30, T=6, head=(10, 0, 0), face='neutral', lean=18); a.bake(); a.blinks(0, L)
    f = Vector((0, 0.1, 0.85))
    cam(L, [(0, f + Vector((0.4, -0.8, 0.12)), f + Vector((0, 0.15, 0.12)), 34, 4), (1, f + Vector((0.15, -0.85, 0.5)), f + Vector((0, 0.3, 0.3)), 32, -3)])

def s04b(L):
    S = factory(0, L, rows=2)
    a = Char('Ada', C.ADA, (0, 0.62, 0))
    base = dict(sit=1, dz=-0.22)
    a.pose(0, T=1, **base, lean=22, head=(18, 0, 0), L=dict(t=(0.13, -0.5, 0.84), palm=(0, 0, -1)), R=dict(t=(-0.13, -0.5, 0.84), palm=(0, 0, -1)))
    a.pose(6, T=4, lean=34, head=(30, 10, 8), face='pain', R=dict(t=(-0.04, -0.28, 0.98), palm=(0, 1, 0)))           # cough
    a.pose(14, T=3, lean=28, head=(22, 6, 4))
    a.pose(22, T=4, lean=36, head=(32, 12, 8))
    a.pose(32, T=5, lean=20, head=(10, -8, 0), face='sad', R=dict(t=(-0.18, -0.3, 0.95), palm=(0, 1, 0)))              # wipes mouth
    a.pose(44, T=5, lean=22, head=(18, 0, 0), face='neutral', R=dict(t=(-0.13, -0.5, 0.84), palm=(0, 0, -1)))       # back to work
    a.bake()
    for g in girls_at_table(0.0, [-1.2, 1.2], 0, L + 6, 6): g.bake()
    cam(L, [(0, (-1.45, -0.15, 1.15), (0, 0.35, 0.92), 34, 5), (1, (-1.2, -0.55, 1.25), (0, 0.35, 0.95), 36, -2)])

def s05a(L):
    S = tooth_lab(0, L)
    particles_path([(0.5, -0.5, 2.0), (0.3, -0.2, 1.3), S['cavity']], 40, -10, L + 6, jitter=0.12, seed=61)
    c = S['cavity']
    cam(L, [(0, (0.2, -3.4, 1.4), (0, 0, 0.6), 35, 4), (1, (0.5, -1.4, 1.2), c + Vector((0, 0, -0.05)), 40, -4)])

def s05b(L):
    S = tooth_lab(0, L)
    particles_path([S['cavity'], (0.15, 0.02, 0.5), (0.18, 0.02, -0.1), S['canal_bot']], 40, -10, L, jitter=0.03, seed=62, r=0.02)
    rot = ob('rot', 'sph', S['canal_bot'], (0.01, 0.01, 0.01), m=mat('#5a5a50', 0.9), sub=2)
    key(rot, 'scale', 14, None); rot.scale = (0.28, 0.12, 0.22); key(rot, 'scale', L + 6, None)
    cam(L, [(0, (0.4, -1.6, 0.9), (0.15, 0, 0.6), 40, 3), (1, (0.5, -1.7, -0.3), (0.15, 0, -0.4), 40, -3)])

def s06a(L):
    S = jaw_lab(0, L)
    for c in S['cells']:
        x = c.location.x; f = 6 + int((x + 1.5) / 3.0 * (L - 14)) + random.Random(int(x * 100 + c.location.z * 10)).randint(-3, 3)
        c.color = (0.98, 0.9, 0.78, 1); c.keyframe_insert('color', frame=f)
        c.color = (0.32, 0.32, 0.3, 1); c.keyframe_insert('color', frame=f + 4)
        c.scale = (0.1, 0.06, 0.1); c.keyframe_insert('scale', frame=f); c.scale = (0.085, 0.05, 0.085); c.keyframe_insert('scale', frame=f + 4)
    cam(L, [(0, (-1.5, -2.2, 0.4), (-0.9, 0, 0), 38, 4), (1, (1.2, -2.0, 0.2), (0.8, 0, 0), 38, -4)])

def s06b(L):
    S = jaw_lab(0, L)
    for c in S['cells']: c.color = (0.32, 0.32, 0.3, 1); c.scale = (0.085, 0.05, 0.085)
    for i, v in enumerate(S['vessels']):
        f = 4 + i * 5
        v.data.bevel_depth = 0.035; v.data.keyframe_insert('bevel_depth', frame=f); v.data.bevel_depth = 0.006; v.data.keyframe_insert('bevel_depth', frame=f + 14)
        v.color = (0.85, 0.08, 0.1, 1); v.keyframe_insert('color', frame=f); v.color = (0.18, 0.05, 0.06, 1); v.keyframe_insert('color', frame=f + 14)
    no_sign('nosign', (0, -0.6, 0), 0.55, 22)
    cam(L, [(0, (0.2, -3.6, 0.5), (0, 0, 0), 34, 6), (1, (0.05, -2.6, 0.2), (0, 0, 0), 38, -6)])

def kitchen_cast(L, ada_state=None, bite=True):
    a = Char('Ada', C.ADA, (0, 1.1, 0), state=ada_state); m = Char('Mother', C.MOTHER, (-1.25, 0.4, 0), yaw=-90); t = Char('Tom', C.TOMBED, (1.25, 0.4, 0), yaw=90)
    m.pose(0, T=1, sit=1, dz=-0.26, lean=10, L=dict(t=(0.1, -0.35, 0.82), palm=(0, 0, -1)), R=dict(t=(-0.12, -0.3, 0.82), palm=(0, 0, -1)), head=(8, 0, 0))
    t.pose(0, T=1, lgL=(85, 4), lgR=(85, 4), knL=85, knR=85, dz=-0.3, lean=12, L=dict(t=(0.1, -0.3, 0.6), palm=(0, 0, -1)), R=dict(t=(-0.1, -0.3, 0.62), palm=(0, 0, -1)), face='happy')
    return a, m, t

def s07a(L):
    S = kitchen(0, L)
    a, m, t = kitchen_cast(L)
    bread = ob('bite', 'sph', (0, 0, 0), (0.05, 0.035, 0.03), m=mat('#b07a3a', 0.7), sub=1)
    a.pose(0, T=1, sit=1, dz=-0.24, lean=10, face='neutral', L=dict(t=(0.15, -0.4, 0.82), palm=(0, 0, -1)), R=dict(t=(-0.1, -0.42, 0.85), palm=(0, 0, -1)))
    a.pose(6, T=5, R=dict(t=(-0.04, -0.2, 1.13), palm=(0, 1, 0)), head=(-4, 0, 0), face='happy')    # bite
    a.pose(22, T=3, face='pain', head=(12, 14, 10), lean=18, R=dict(t=(-0.06, -0.3, 1.05), palm=(0, 1, 0)), L=dict(t=(0.1, -0.12, 1.1), palm=(-1, 0.3, 0)))   # wince, hand to cheek
    a.pose(40, T=5, head=(6, 4, 4), lean=12)
    a.bake()
    for f, p in ((0, (-0.1, 0.68, 0.86)), (6, (-0.1, 0.68, 0.86)), (11, (-0.04, 0.9, 1.15)), (22, (-0.04, 0.9, 1.15)), (25, (-0.06, 0.82, 1.06))):
        bread.location = p; key(bread, 'location', f, None)
    m.pose(26, T=5, head=(0, 22, 0), face='sad'); m.bake(); t.pose(14, T=4, R=dict(t=(-0.05, -0.25, 0.95), palm=(0, 1, 0))); t.pose(30, T=4, R=dict(t=(-0.1, -0.3, 0.62), palm=(0, 0, -1))); t.bake()
    for c in (a, m, t): c.blinks(0, L, phase=hash(c.name) % 20)
    cam(L, [(0, (-0.75, -0.75, 1.5), (-0.25, 0.85, 0.95), 30, 4), (1, (-0.35, -0.55, 1.42), (-0.1, 0.9, 0.98), 32, -2)])

def s07b(L):
    S = kitchen(0, L)
    a, m, t = kitchen_cast(L, ada_state='adasick')
    a.pose(0, T=1, sit=1, dz=-0.24, lean=14, face='pain', head=(10, 10, 8), L=dict(t=(0.1, -0.12, 1.1), palm=(-1, 0.3, 0)), R=dict(t=(-0.1, -0.42, 0.85), palm=(0, 0, -1)))
    a.pose(24, T=5, face='sad', head=(4, -14, 2), L=dict(t=(0.15, -0.4, 0.84), palm=(0, 0, -1)))
    a.bake()
    m.pose(10, T=5, head=(-6, 28, 0), lean=24, face='scared', L=dict(t=(0.15, -0.55, 1.05), palm=(0, -1, 0)))
    m.pose(34, T=5, face='sad', head=(4, 22, 6)); m.bake(); t.bake()
    for c in (a, m): c.blinks(0, L, phase=7)
    hd = Vector((0, 1.0, 1.04))
    cam(L, [(0, hd + Vector((-0.75, -1.05, 0.08)), hd + Vector((-0.2, 0, -0.08)), 36, 5), (1, hd + Vector((-0.5, -0.9, 0.04)), hd + Vector((-0.15, 0, -0.06)), 38, -3)])

def night_attic_two(L, tom_sit=True):
    S = attic(0, L, night=True, candle_on=False); bpy.data.objects['blanket'].hide_render = True; bpy.data.objects['tomblanket'].hide_render = False
    a = Char('Ada', C.ADA, state='adaglow'); lying(a, (0.0, 0.6, 0.52))
    cover('cov', (-0.3, 0.6, 0.48), (0.6, 0.42, 0.14))
    return S, a

def s08a(L):
    S, a = night_attic_two(L)
    a.pose(0, T=1, face='blink', glow=1.6); a.bake()
    glow_light((-1.33, 0.25, 0.5), [(0, 1.5), (L + 6, 2.2)])
    t = Char('Tom', C.TOMBED, (0.95, -0.15, 0.12), yaw=-40)
    t.pose(0, T=1, lgL=(88, 6), lgR=(88, 6), knL=20, knR=20, dz=-0.42, lean=-6, face='blink', head=(10, 0, 0), L=dict(t=(0.18, -0.15, 0.35)), R=dict(t=(-0.18, -0.15, 0.35)))
    t.pose(10, T=5, face='neutral', head=(0, 0, 0), R=dict(t=(-0.04, -0.12, 0.78), palm=(0, 1, 0)))      # rubs eye
    t.pose(26, T=4, face='scared', head=(-4, -50, 6), lean=4, R=dict(t=(-0.18, -0.15, 0.35)))                    # sees the glow
    t.bake()
    glow_light((0.2, 0.0, 0.7), [(0, 0), (24, 0), (28, 6), (L + 6, 8)])
    cam(L, [(0, (0.6, -1.25, 0.55), (0.8, 0.0, 0.6), 30, 3), (1, (0.35, -1.2, 0.6), (0.6, 0.1, 0.6), 30, -2)])

def s08b(L):
    S, a = night_attic_two(L)
    a.pose(0, T=1, face='blink', glow=1.8); a.bake()
    glow_light((0.45, 0.05, 0.75), [(0, 8), (L + 6, 12)])
    t = Char('Tom', C.TOMBED, (0.95, -0.15, 0.12), yaw=-110)
    t.pose(0, T=1, lgL=(88, 6), lgR=(88, 6), knL=20, knR=20, dz=-0.42, lean=4, face='scared', head=(-4, 0, 0), L=dict(t=(0.18, -0.15, 0.35)), R=dict(t=(-0.18, -0.15, 0.35)))
    t.pose(24, T=4, head=(-8, 6, 8)); t.pose(40, T=4, head=(-2, -4, 0), face='neutral'); t.bake()
    hd = t.wpos((0, 0, 0.56)); fw = facing(t)
    cam(L, [(0, hd + fw * 1.0 + Vector((0.12, -0.15, 0.06)), hd + Vector((0, 0, -0.06)), 38, 4), (1, hd + fw * 0.85 + Vector((0.08, -0.12, 0.04)), hd + Vector((0, 0, -0.06)), 40, -4)])

def s09a(L):
    S, a = night_attic_two(L)
    a.pose(0, T=1, face='blink', glow=1.8); a.bake()
    glow_light((-1.33, 0.25, 0.5), [(0, 4), (L + 6, 6)])
    light('nf9', 'AREA', (-0.6, -1.4, 1.6), (D(50), 0, D(-15)), 30, (0.6, 0.7, 1.0), 1.5)
    t = Char('Tom', C.TOMBED, (-1.1, 0.0, 0.0), yaw=-15)
    t.pose(0, T=1, lgL=(85, 4), lgR=(85, 4), knL=95, knR=95, dz=-0.38, lean=20, face='happy', L=dict(t=(0.2, -0.2, 0.45)), R=dict(t=(-0.2, -0.2, 0.45)), head=(10, 0, 0))
    t.pose(14, T=5, lean=30, L=dict(t=(-0.08, 0.35, 0.52), palm=(-1, 0, 0)), R=dict(t=(-0.3, 0.35, 0.52), palm=(1, 0, 0)), head=(20, -10, 0))   # cup the glow
    t.pose(38, T=4, face='happy', head=(4, 15, 6)); t.bake()
    cam(L, [(0, (-0.2, -1.2, 0.5), (-1.2, 0.45, 0.48), 32, 4), (1, (-0.6, -1.05, 0.62), (-1.25, 0.5, 0.48), 34, -3)])

def s09b(L):
    S, a = night_attic_two(L)
    sc().view_settings.exposure = 0.3
    a.pose(0, T=1, face='blink', glow=1.2); a.pose(8, T=4, face='happy', head=(0, -6, 0)); a.pose(34, T=4, face='pain', head=(0, 4, 0)); a.pose(44, T=4, face='sad'); a.bake()
    glow_light((-1.33, 0.25, 0.5), [(0, 1.5), (L + 6, 1.8)])
    light('facek', 'AREA', (-1.15, -0.5, 1.05), (D(55), 0, D(-8)), 12, (0.6, 0.75, 1.0), 0.6)
    f = Vector((-1.36, 0.52, 0.56))
    cam(L, [(0, f + Vector((0.22, -1.05, 0.3)), f, 44, 28), (1, f + Vector((0.08, -0.82, 0.16)), f, 48, 20)])

def foreman_scene(L, slam=True):
    S = factory(0, L, rows=2)
    paper = box('docket', (0.35, -0.05, 0.775), (0.16, 0.22, 0.003), mat('#e8e0c8', 0.9), rot=(0, 0, D(10)))
    fm = Char('Foreman', C.FOREMAN, (0.55, -0.55, 0), yaw=-160)
    return S, paper, fm

def s10a(L):
    S, paper, fm = foreman_scene(L)
    a = Char('Ada', C.ADA, (0, 0.62, 0))
    a.pose(0, T=1, sit=1, dz=-0.22, lean=22, head=(18, 0, 0), L=dict(t=(0.13, -0.5, 0.84), palm=(0, 0, -1)), R=dict(t=(-0.13, -0.5, 0.84), palm=(0, 0, -1)))
    a.pose(16, T=3, lean=4, head=(-14, 18, 0), face='scared', L=dict(t=(0.15, -0.3, 0.95), palm=(0, -1, 0)))   # flinch
    a.pose(36, T=5, head=(-6, 20, 0), face='sad'); a.bake()
    fm.pose(0, T=1, face='pain', R=dict(t=(-0.25, -0.1, 1.0)), L=dict(t=(0.22, -0.05, 0.95)))
    fm.pose(4, T=5, R=dict(t=(-0.15, -0.25, 1.75), palm=(0, 0, -1)), lean=-6, head=(-6, 0, 0))     # raise
    fm.pose(13, T=3, R=dict(t=(-0.08, -0.55, 0.83), palm=(0, 0, -1)), lean=28, head=(18, 0, 0))     # SLAM
    fm.pose(34, T=6, lean=18, head=(10, -10, 0))
    fm.bake()
    paper.hide_render = True; paper.keyframe_insert('hide_render', frame=15); paper.hide_render = False; paper.keyframe_insert('hide_render', frame=16)
    for i in range(10):
        p = ob(f'dpuff{i}', 'sph', (0.35, -0.05, 0.8), (0.01,) * 3, m=mat('#c8b890', 1.0, alpha=0.3), sub=0, seg=8)
        key(p, 'location', 16, None); key(p, 'scale', 16, None)
        p.location = (0.35 + math.cos(i) * 0.25, -0.05 + math.sin(i) * 0.15, 0.85 + 0.05 * (i % 3)); p.scale = (0.04,) * 3; key(p, 'location', 30, None); key(p, 'scale', 30, None)
    cam(L, [(0, (-1.55, -1.25, 1.35), (0.25, -0.1, 1.1), 26, 6), (1, (-1.3, -0.95, 1.22), (0.25, -0.05, 1.12), 28, -4)])

def s10b(L):
    S, paper, fm = foreman_scene(L)
    a = Char('Ada', C.ADA, (0, 0.62, 0))
    a.pose(0, T=1, sit=1, dz=-0.22, lean=10, head=(-6, 18, 0), face='sad', L=dict(t=(0.15, -0.3, 0.95), palm=(0, -1, 0)), R=dict(t=(-0.13, -0.5, 0.84), palm=(0, 0, -1)))
    a.pose(10, T=5, head=(26, 0, 0), lean=18)
    a.pose(24, T=5, lean=22, head=(22, 0, 0), L=dict(t=(0.13, -0.5, 0.84), palm=(0, 0, -1)), R=dict(t=(-0.13, -0.5, 0.84), palm=(0, 0, -1)))
    a.pose(38, T=5, L=dict(t=(0.13, -0.5, 0.9), palm=(0, 0, -1)), R=dict(t=(-0.13, -0.5, 0.9), palm=(0, 0, -1)))
    a.bake()
    fm.pose(0, T=1, face='neutral', lean=10, R=dict(t=(-0.08, -0.55, 0.83), palm=(0, 0, -1)))
    fm.pose(8, T=5, lean=0, R=dict(t=(-0.25, -0.05, 0.95)), head=(0, 0, 0))
    fm.move(12, L + 6, loc=(2.2, -0.2, 0), yaw=-90, interp='LINEAR'); fm.bake()
    for g in girls_at_table(0.0, [-1.2, -2.2], 0, L + 6, 8): g.bake()
    cam(L, [(0, (0.3, -0.2, 2.3), (0, 0.45, 0.9), 34, 4), (1, (-0.2, -0.05, 2.1), (0, 0.5, 0.85), 36, -6)])

# ---------------- montage ----------------
def m1(L):   # bloody handkerchief
    S = factory(0, L, rows=1, extra_fumes=False)
    h = prop_hand('mh', 1, (0.05, -0.3, 0.95), (D(-60), 0, D(10)))
    cl = ob('hank', 'cube', (0, -0.36, 0.9), (0.16, 0.14, 0.01), (D(-75), D(8), 0), m=mat('#f2eee6', 0.95), sub=2)
    cl.scale = (0.2, 0.18, 0.006)
    for i, (x, y, r) in enumerate(((0.18, 0.05, 0.034), (0.05, 0.14, 0.02), (-0.08, 0.22, 0.01), (0.28, -0.12, 0.012))):
        sp = ob(f'blood{i}', 'sph', (x, y, -0.6), (1, 1, 1), m=mat('#8a0a0a', 0.3), sub=1, parent=cl)
        sp.scale = (0.001,) * 3; key(sp, 'scale', 0); sp.scale = (r / 0.2 * 1.3, r / 0.18 * 0.7, 0.9); sp.rotation_euler = (0, 0, D(35 * i)); key(sp, 'scale', 4 + i * 2)
    f = Vector((0, -0.36, 0.9))
    cam(L, [(0, f + Vector((0.12, -0.62, 0.14)), f + Vector((0, 0, 0.03)), 38, 8), (1, f + Vector((0.04, -0.5, 0.1)), f + Vector((0, 0, 0.03)), 40, -4)], H=4)

def m2(L):   # tooth falls on the table
    S = factory(0, L, rows=1, extra_fumes=False)
    tooth = ob('tooth', 'cube', (0.0, -0.1, 1.2), (0.022, 0.018, 0.03), m=mat('#f0e8d8', 0.3), sub=2)
    key(tooth, 'location', 0, None, 'LINEAR'); tooth.location = (0.0, -0.1, 0.785); key(tooth, 'location', 6, None, 'BEZIER')
    tooth.location = (0.02, -0.12, 0.81); key(tooth, 'location', 9, None); tooth.location = (0.03, -0.13, 0.785); key(tooth, 'location', 12, None)
    key(tooth, 'rotation_euler', 0, None); tooth.rotation_euler = (2, 1, 3); key(tooth, 'rotation_euler', 14, None)
    f = Vector((0.02, -0.12, 0.79))
    cam(L, [(0, f + Vector((0.12, -0.22, 0.3)), f + Vector((0, 0.06, 0)), 40, 6), (1, f + Vector((0.05, -0.18, 0.26)), f + Vector((0, 0.06, 0)), 42, -3)], H=4)

def m3(L):   # Tom's eyes
    S, a = night_attic_two(L); a.bake()
    t = Char('Tom', C.TOMBED, (0.95, -0.15, 0.12), yaw=-110)
    t.pose(0, T=1, lgL=(88, 6), lgR=(88, 6), knL=20, knR=20, dz=-0.42, face='scared'); t.bake()
    glow_light((0.45, 0.05, 0.75), [(0, 12)])
    hd = t.wpos((0, -0.06, 0.6)); fw = facing(t)
    cam(L, [(0, hd + fw * 0.85 + Vector((0, 0, 0.04)), hd, 44, 6), (1, hd + fw * 0.7 + Vector((0, 0, 0.03)), hd, 46, -4)], H=4)

def m4(L):   # mother praying
    S = kitchen(0, L)
    m = Char('Mother', C.MOTHER, (-1.25, 0.4, 0), yaw=-60)
    m.pose(0, T=1, sit=1, dz=-0.26, lean=16, face='sad', head=(14, 0, 0), L=dict(t=(0.015, -0.25, 1.0), palm=(-1, 0, 0)), R=dict(t=(-0.015, -0.25, 1.0), palm=(1, 0, 0))); m.bake()
    hd = m.wpos((0, -0.15, 1.08)); fw = facing(m)
    cam(L, [(0, hd + fw * 0.95 + Vector((0, 0, 0.08)), hd + Vector((0, 0, -0.08)), 40, 5), (1, hd + fw * 0.8 + Vector((0, 0, 0.05)), hd + Vector((0, 0, -0.08)), 42, -4)], H=4)

def m5(L):   # clock
    world('#100c08', 0.3); box('cw', (0, 0.3, 1.5), (4, 0.1, 3), wood_mat('#4e3a2a', '#35261a', 3))
    ob('clockf', 'cyl', (0, 0.2, 1.6), (0.32, 0.32, 0.04), (D(90), 0, 0), m=mat('#efe6d2', 0.6), sub=1)
    ob('clockr', 'tor', (0, 0.18, 1.6), (0.33, 0.33, 0.33), (D(90), 0, 0), m=mat('#8a6a30', 0.3, metal=0.9), sub=0, seg=40, r1=0.08)
    for i in range(12):
        a = D(i * 30); box(f'tick{i}', (0.27 * math.sin(a), 0.17, 1.6 + 0.27 * math.cos(a)), (0.012, 0.005, 0.045), mat('#2a1a14'), rot=(0, a, 0))
    hh = empty('hh', (0, 0.16, 1.6)); box('hhm', (0, 0, 0.08), (0.02, 0.005, 0.16), mat('#1a1410'), parent=hh)
    mh = empty('mh', (0, 0.155, 1.6)); box('mhm', (0, 0, 0.12), (0.012, 0.005, 0.24), mat('#1a1410'), parent=mh)
    key(hh, 'rotation_euler', -5, None, 'LINEAR'); hh.rotation_euler = (0, D(220), 0); key(hh, 'rotation_euler', L + 5, None, 'LINEAR')
    key(mh, 'rotation_euler', -5, None, 'LINEAR'); mh.rotation_euler = (0, D(1600), 0); key(mh, 'rotation_euler', L + 5, None, 'LINEAR')
    pe = empty('pend', (0, 0.22, 1.25)); box('pr', (0, 0, -0.25), (0.012, 0.005, 0.5), mat('#8a6a30', 0.3, metal=0.9), parent=pe); ob('pb', 'cyl', (0, 0, -0.52), (0.07, 0.07, 0.01), (D(90), 0, 0), m=mat('#c8a050', 0.2, metal=1.0), parent=pe, sub=0)
    for i, f in enumerate(range(-6, L + 8, 6)): pe.rotation_euler = (0, D(18 if i % 2 else -18), 0); key(pe, 'rotation_euler', f, None)
    light('ck', 'AREA', (-0.8, -1.5, 2.2), (D(55), 0, D(-25)), 120, (1, 0.85, 0.65), 1.5)
    cam(L, [(0, (0.1, -1.1, 1.45), (0, 0.2, 1.5), 40, 10), (1, (-0.05, -0.85, 1.5), (0, 0.2, 1.52), 44, -6)], H=4)

def m6(L):   # Ada tearful
    S = kitchen(0, L)
    a = Char('Ada', C.ADA, (0, 1.1, 0), state='adasick')
    a.pose(0, T=1, sit=1, dz=-0.24, face='sad', head=(6, -8, 4)); a.pose(6, T=3, face='happy', head=(4, -4, 0)); a.bake()
    hd = Vector((0, 1.02, 1.06))
    cam(L, [(0, hd + Vector((0.12, -0.95, 0.04)), hd + Vector((0, 0, -0.05)), 40, 4), (1, hd + Vector((0.06, -0.82, 0.03)), hd + Vector((0, 0, -0.05)), 42, -4)], H=4)

def m7(L):   # candle snuffed
    S = attic(0, L, night=True, candle_on=True)
    fl = bpy.data.objects['candflame']; lt = bpy.data.objects['candL']; fl.animation_data_clear(); lt.data.animation_data_clear()
    fl.scale = (0.012, 0.012, 0.028); key(fl, 'scale', 4, None); fl.scale = (0.001, 0.001, 0.001); key(fl, 'scale', 8, None)
    lt.data.energy = 60; lt.data.keyframe_insert('energy', frame=4); lt.data.energy = 0; lt.data.keyframe_insert('energy', frame=8)
    fumes((0.25, 0.75, 0.6), 14, 6, L + 6, '#b0b0b0', 0.015, 0.35, seed=71, size=0.004, alpha=0.3)
    light('m7f', 'AREA', (0.9, -0.6, 1.4), (D(55), 0, D(40)), 2.5, (0.6, 0.7, 1.0), 1.0)
    c = Vector((0.25, 0.75, 0.6))
    cam(L, [(0, c + Vector((0.1, -0.45, 0.02)), c, 55, 5), (1, c + Vector((0.05, -0.35, 0.05)), c, 55, -3)], H=4)

def m8(L):   # coughing, doubled over
    S = factory(0, L, rows=2)
    a = Char('Ada', C.ADA, (0, 0.62, 0), state='adasick')
    a.pose(0, T=1, sit=1, dz=-0.22, lean=40, head=(30, 0, 10), face='pain', R=dict(t=(-0.04, -0.32, 0.92), palm=(0, 1, 0)), L=dict(t=(0.2, -0.45, 0.8), palm=(0, 0, -1)))
    a.pose(6, T=3, lean=46, head=(34, 6, 12)); a.bake()
    gs = girls_at_table(0.0, [-1.0, 1.0], 0, L + 6, 9)
    for g in gs: g.poses = g.poses[:1]; g.pose(3, T=4, head=(0, 35 if g.root.location.x < 0 else -35, 0), face='scared'); g.bake()
    cam(L, [(0, (0.4, -0.55, 1.28), (0, 0.4, 0.92), 32, 5), (1, (0.3, -0.45, 1.24), (0, 0.4, 0.92), 34, -3)], H=4)

# ---------------- second half ----------------
def tram_cast(L, ada_state='adasick'):
    S = tram(0, L)
    a = Char('Ada', C.ADA, (0, 0.6, 0), state=ada_state)
    ps = [Char('P1', C.MEN[0], (-0.75, 0.6, 0)), Char('P2', C.LADY, (0.7, 0.6, 0)), Char('P3', C.MEN[1], (1.4, 0.6, 0)), Char('P4', C.GIRLS[1], (-1.45, 0.6, 0))]
    for p in ps:
        if p.legs: p.pose(0, T=1, lgL=(85, 4), lgR=(85, 4), knL=85, knR=85, dz=-0.3, L=dict(t=(0.12, -0.3, 0.55), palm=(0, 0, -1)), R=dict(t=(-0.12, -0.3, 0.55), palm=(0, 0, -1)))
        else: p.pose(0, T=1, sit=1, dz=-0.28, L=dict(t=(0.1, -0.3, 0.55), palm=(0, 0, -1)), R=dict(t=(-0.1, -0.3, 0.55), palm=(0, 0, -1)))
    return S, a, ps

def s12a(L):
    S, a, ps = tram_cast(L)
    a.pose(0, T=1, sit=1, dz=-0.28, face='neutral', head=(6, 0, 0), L=dict(t=(0.1, -0.3, 0.55), palm=(0, 0, -1)), R=dict(t=(-0.1, -0.3, 0.55), palm=(0, 0, -1)))
    a.pose(28, T=4, face='sad', head=(14, -14, 0)); a.bake(); a.blinks(0, L)
    for i, p in enumerate(ps):
        sx = 1 if p.root.location.x > 0 else -1; f = 6 + i * 5
        p.move(f, f + 5, loc=(p.root.location.x + sx * 0.3, 0.6, 0))
        kw = dict(R=dict(t=(-0.04, -0.22, 1.0), palm=(0, 1, 0))) if i == 1 else {}
        p.pose(f, T=4, tilt=sx * -12, head=(0, -sx * 30, sx * 8), face='pain', **kw)
        p.bake()
    cam(L, [(0, (-1.6, -0.55, 1.15), (0, 0.6, 0.9), 26, 4), (1, (0.4, -0.6, 1.1), (0.2, 0.6, 0.9), 28, -3)])

def s12b(L):
    S, a, ps = tram_cast(L)
    for i, p in enumerate(ps): p.root.location.x += (0.3 if p.root.location.x > 0 else -0.3); p.pose(0, T=1, tilt=12 if p.root.location.x < 0 else -12, head=(0, 30 if p.root.location.x < 0 else -30, 0), face='pain'); p.bake()
    a.pose(0, T=1, sit=1, dz=-0.28, face='sad', head=(14, -14, 0), L=dict(t=(0.1, -0.3, 0.55), palm=(0, 0, -1)), R=dict(t=(-0.1, -0.3, 0.55), palm=(0, 0, -1)))
    a.pose(10, T=5, L=dict(t=(0.12, -0.16, 1.12), palm=(-1, 0.2, 0)), R=dict(t=(-0.12, -0.16, 1.12), palm=(1, 0.2, 0)), head=(22, 0, 0), lean=10)
    a.pose(34, T=5, head=(30, 6, 4), lean=16)
    a.bake()
    shawl = bpy.data.objects['Ada_shawl']
    hd = Vector((0, 0.5, 0.98))
    cam(L, [(0, hd + Vector((0.6, -1.32, 0.2)), hd + Vector((0.1, 0, -0.14)), 20, 4), (1, hd + Vector((0.3, -1.25, 0.12)), hd + Vector((0.05, 0, -0.14)), 22, -4)])

def s13a(L):
    S = doctor_room(0, L)
    t = S['tray']
    h = prop_hand('dh', -1, (0.8, 0.2, 1.15), (D(-110), D(10), D(60)), skin='#dcb8a0', sleeve='#22222a')
    key(h, 'location', 0, None); h.location = (0.5, 0.42, 0.92); key(h, 'location', 22, None, 'BACK', easing='EASE_OUT'); key(h, 'location', 34, None); h.location = (0.62, 0.3, 1.05); key(h, 'location', L + 6, None)
    cam(L, [(0, (-0.25, -0.45, 1.3), t + Vector((0.05, 0, 0)), 36, 6), (1, (0.25, -0.38, 1.18), t + Vector((0.12, 0.02, 0)), 42, -4)])

def s13b(L):
    S = doctor_room(0, L)
    d = Char('Doctor', C.DOCTOR, (0.1, 1.2, 0), yaw=0)
    d.pose(0, T=1, face='neutral', lean=8, R=dict(t=(-0.08, -0.15, 1.42), palm=(0, 1, 0)), L=dict(t=(0.25, -0.35, 0.8), palm=(0, 0, -1)))
    d.pose(8, T=6, face='sad', lean=14, head=(14, 0, 0), R=dict(t=(-0.2, -0.45, 0.81), palm=(0, 0, -1)))
    d.bake()
    m = Char('Mother', C.MOTHER, (-0.3, -0.45, 0), yaw=180); a = Char('Ada', C.ADA, (0.3, -0.45, 0), yaw=180, state='adasick')
    m.pose(0, T=1, sit=1, dz=-0.26, face='sad', L=dict(t=(0.1, -0.3, 0.58), palm=(0, 0, -1)), R=dict(t=(-0.1, -0.3, 0.58), palm=(0, 0, -1)))
    m.pose(18, T=4, R=dict(t=(-0.42, -0.25, 0.6), palm=(0, 0, -1)), head=(6, -25, 0), face='sad'); m.bake()
    a.pose(0, T=1, sit=1, dz=-0.24, face='scared', L=dict(t=(0.17, -0.25, 0.57), palm=(0, 0, 1)), R=dict(t=(-0.1, -0.3, 0.58), palm=(0, 0, -1)))
    a.pose(26, T=5, face='sad', head=(10, 18, 0)); a.bake()
    light('pk', 'AREA', (-0.2, 0.3, 2.1), (D(-25), 0, 0), 35, (1.0, 0.9, 0.8), 1.2)
    cam(L, [(0, (0.6, 1.95, 1.6), (0.0, -0.45, 0.95), 28, -4), (1, (0.35, 1.75, 1.5), (0.0, -0.45, 0.95), 31, 3)])

def crowd_walk(c, f0, f1, start, end, cheer=False, phase=0):
    c.root.location = start; c.move(f0, f1, loc=end, interp='LINEAR')
    f = f0 + phase; i = 0
    while f < f1 + 8:
        s = 1 if i % 2 else -1
        if cheer and i % 4 == 1: c.pose(f, T=4, L=dict(t=(0.15, -0.05, 1.75), palm=(0, -1, 0)), head=(-8, 0, 0), face='happy')
        else: c.pose(f, T=4, L=dict(t=(c.shw + 0.05, 0.12 * s, c.sz - 0.5 * c.k)), R=dict(t=(-c.shw - 0.05, -0.12 * s, c.sz - 0.5 * c.k)), dz=-0.015 * (i % 2), face='happy' if cheer else 'neutral')
        f += 9; i += 1

def s14a(L):
    S = gates(0, L); rnd = random.Random(5)
    n = 0
    for row in range(4):
        for col in range(4):
            x = -1.4 + col * 0.9 + rnd.uniform(-0.15, 0.15); y = 5.6 + row * 0.9
            P = C.GIRLS[(row + col) % 4] if (row + col) % 5 else C.MOTHER
            g = Char(f'W{n}', P, (x, y, 0)); crowd_walk(g, 0, L + 6, (x, y, 0), (x, y - 2.0, 0), cheer=(n % 3 == 0), phase=rnd.randint(0, 8)); g.bake(); n += 1
    cam(L, [(0, (0.6, -2.0, 0.9), (0, 5, 1.4), 30, 4), (1, (-0.3, -1.4, 1.5), (0, 4.5, 1.3), 32, -3)])

def s14b(L):
    S = gates(0, L)
    a = Char('Ada', C.ADA, (0, 4.5, 0), state='adasick'); g = Char('Friend', C.GIRLS[0], (0.45, 4.5, 0))
    for c, arm in ((a, 'L'), (g, 'R')):
        c.root.location = (c.root.location.x, 4.5, 0); c.move(0, L + 6, loc=(c.root.location.x, 3.0, 0), interp='LINEAR')
        c.pose(0, T=1, face='happy', head=(-10, 0, 0), **{arm: dict(t=((0.24 if arm == 'L' else -0.24), -0.05, 0.85), palm=(0, 0, -1))})
        c.pose(20, T=4, head=(-14, 8 if arm == 'L' else -8, 0)); c.bake()
    rnd = random.Random(3)
    for i in range(6):
        x = rnd.choice([-1.4, -0.9, 1.1, 1.5]) + rnd.uniform(-0.2, 0.2); y = 5.2 + i * 0.5
        w = Char(f'W{i}', C.GIRLS[i % 4], (x, y, 0)); crowd_walk(w, 0, L + 6, (x, y, 0), (x, y - 1.5, 0), cheer=(i % 2 == 0), phase=i * 3); w.bake()
    cam(L, [(0, (0.3, 2.4, 1.25), (0.2, 4.5, 1.25), 34, 4), (1, (0.25, 1.1, 1.3), (0.2, 3.1, 1.25), 36, -3)])

def s15a(L):
    S = calendar(0, L)
    cam(L, [(0, (0.35, -2.7, 1.5), (0, 0.2, 1.5), 40, 6), (1, (-0.1, -2.0, 1.5), (0, 0.2, 1.5), 44, -6)])

def s15b(L):
    S = crate_set(0, L, f_stamp=18)
    for i in range(14):
        p = ob(f'dburst{i}', 'sph', (0, -0.4, 0.27), (0.004,) * 3, m=mat('#c8b890', 1.0, alpha=0.4), sub=0, seg=8)
        key(p, 'location', 18, None); key(p, 'scale', 18, None); a = i * 2 * math.pi / 14
        p.location = (0.4 * math.cos(a), -0.45, 0.27 + 0.25 * math.sin(a)); p.scale = (0.03,) * 3; key(p, 'location', 34, None); key(p, 'scale', 34, None)
    cam(L, [(0, (0.4, -2.0, 0.7), (0, -0.36, 0.33), 34, 5), (1, (0.0, -1.35, 0.4), (-0.03, -0.36, 0.29), 38, -3)])

def flame_on(m, f, size=1.0, e=8):
    fl = ob('flame', 'sph', (0, 0, 0.012), (0.006 * size, 0.006 * size, 0.016 * size), m=emat('#ffb040', 14.0), sub=1, seg=10, parent=m)
    fl.scale = (0.0001,) * 3; key(fl, 'scale', f, None, 'BACK', easing='EASE_OUT'); fl.scale = (0.006 * size, 0.006 * size, 0.016 * size); key(fl, 'scale', f + 4, None)
    rnd = random.Random(2)
    for ff in range(f + 6, f + 80, 3): fl.scale = (0.006 * size, 0.006 * size, 0.016 * size * rnd.uniform(0.85, 1.15)); key(fl, 'scale', ff, None)
    lt = light('mflameL', 'POINT', (0, 0, 0.03), e=0, col=(1, 0.7, 0.4), size=0.01); lt.parent = m
    lt.data.keyframe_insert('energy', frame=f); lt.data.energy = e; lt.data.keyframe_insert('energy', frame=f + 3)
    return fl

def s16a(L):
    S = today(0, L)
    o = Char('Officer', dict(C.OFFICER, fist=None), (0, 0.6, 0))
    o.pose(0, T=1, face='neutral', L=dict(t=(0.12, -0.35, 1.0), palm=(0, 0, 1)), R=dict(t=(-0.15, -0.3, 1.02), palm=(1, 0, 0)), head=(18, 0, 0), lean=6)
    o.pose(16, T=3, R=dict(t=(0.02, -0.36, 1.02), palm=(1, 0, 0)))    # strike
    o.pose(24, T=5, R=dict(t=(-0.12, -0.42, 1.12), palm=(1, 0, 0)), face='happy', head=(4, 0, 0))
    o.bake()
    mb = matchbox('mbox', (0, 0, -0.1), (0, D(90), 0)); mb.parent = o.arms['L'][2]
    mt = match('mtch', (0.0, 0.0, -0.1), (D(90), 0, 0)); mt.parent = o.arms['R'][2]
    flame_on(mt, 17, 1.0, 10)
    cam(L, [(0, (0.4, -1.6, 1.35), (0, 0.4, 1.3), 34, 4), (1, (0.1, -1.1, 1.25), (0, 0.3, 1.15), 40, -3)])

def s16b(L):
    S = today(0, L, sign=False)
    mb = matchbox('mbox', (0, 0, 0.9), (0, 0, D(10)), s=2.0)
    hL = prop_hand('hl', 1, (0.15, 0.02, 0.92), (0, D(90), D(-10)), skin='#e0b49a', sleeve='#f0f0f0')
    hR = prop_hand('hr', -1, (-0.25, -0.12, 1.05), (D(-20), D(-70), 0), skin='#e0b49a', sleeve='#f0f0f0')
    mt = match('mtch', (-0.1, -0.066, 0.91), (0, D(80), 0))
    for o in (mt, hR):
        key(o, 'location', 0, None); o.location.x += 0.16; key(o, 'location', 14, None)
        o.location.x += 0.05; o.location.z += 0.06; key(o, 'location', 22, None)
    rnd = random.Random(4)
    for i in range(16):
        sp = ob(f'spark{i}', 'sph', (0.03, -0.066, 0.91), (0.002,) * 3, m=emat('#ffd060', 20.0), sub=0, seg=6)
        sp.hide_render = True; sp.keyframe_insert('hide_render', frame=12); sp.hide_render = False; sp.keyframe_insert('hide_render', frame=13)
        key(sp, 'location', 13, None); sp.location = (0.03 + rnd.uniform(-0.1, 0.12), -0.12 - rnd.uniform(0, 0.1), 0.91 + rnd.uniform(-0.05, 0.12)); key(sp, 'location', 22, None)
        sp.hide_render = True; sp.keyframe_insert('hide_render', frame=22)
    flame_on(mt, 13, 1.0, 6)
    f = Vector((0.02, -0.066, 0.92))
    cam(L, [(0, f + Vector((-0.08, -0.32, 0.06)), f, 60, 5), (1, f + Vector((0.04, -0.22, 0.1)), f + Vector((0.05, 0, 0.03)), 60, -4)])

def s17a(L):
    S = today(0, L, sign=False)
    for i, x in enumerate((-2.2, 2.2)): box(f'mach{i}', (x, 1.6, 0.8), (1.2, 1.0, 1.6), mat('#3a7a8a', 0.4, metal=0.3)); box(f'machp{i}', (x, 1.08, 1.1), (0.5, 0.02, 0.3), emat('#8af0e0', 2.0))
    fumes((-2.2, 1.0, 1.7), 14, -20, L + 6, '#c8d0c8', 0.3, 0.9, seed=81, size=0.08, alpha=0.2)
    w = Char('Worker', C.WORKER, (0, 0.6, 0)); mask = w.mask
    w.pose(0, T=1, face='neutral', L=dict(t=(0.12, -0.3, 1.0), palm=(0, 1, 0)), R=dict(t=(-0.12, -0.3, 1.0), palm=(0, 1, 0)))
    w.pose(6, T=5, L=dict(t=(0.1, -0.2, 1.48), palm=(-1, 0.5, 0)), R=dict(t=(-0.1, -0.2, 1.48), palm=(1, 0.5, 0)), head=(-4, 0, 0))
    w.pose(24, T=5, L=dict(t=(0.24, -0.06, 0.8)), R=dict(t=(-0.24, -0.06, 0.8)), head=(-8, 0, 0), face='happy')
    w.bake()
    for o in [mask] + [c for c in w.head.children if c.name.startswith('Worker_filt')]:
        s0 = tuple(o.scale); o.scale = (0.0001,) * 3; key(o, 'scale', 12, None, 'BACK', easing='EASE_OUT'); o.scale = s0; key(o, 'scale', 17, None)
    hd = Vector((0, 0.6, 1.55))
    cam(L, [(0, hd + Vector((0.6, -1.5, -0.1)), hd + Vector((0, 0, -0.15)), 40, 5), (1, hd + Vector((0.2, -1.05, 0.0)), hd + Vector((0, 0, -0.08)), 46, -3)])

def s17b(L):
    S = today(0, L, sign=True)
    o = Char('Officer', C.OFFICER, (0.2, 0.7, 0), yaw=-10)
    o.pose(0, T=1, face='neutral', L=dict(t=(0.24, -0.06, 0.8)), head=(0, 0, 0))
    o.pose(8, T=5, face='happy', L=dict(t=(0.2, -0.4, 1.25), palm=(-1, 0, 0)), head=(-4, -6, 6), lean=-4)
    o.pose(36, T=4, head=(-2, 6, -4)); o.bake(); o.blinks(0, L, phase=25)
    w = Char('Worker', C.WORKER, (-0.9, 1.3, 0), yaw=30)
    w.pose(0, T=1, lean=20, head=(20, 0, 0), L=dict(t=(0.12, -0.45, 0.85), palm=(0, 0, -1)), R=dict(t=(-0.12, -0.45, 0.85), palm=(0, 0, -1)))
    w.pose(20, T=4, R=dict(t=(-0.16, -0.45, 0.92), palm=(0, 0, -1))); w.pose(38, T=4, R=dict(t=(-0.12, -0.45, 0.85), palm=(0, 0, -1))); w.bake()
    hd = Vector((0.2, 0.7, 1.4))
    cam(L, [(0, hd + Vector((-0.7, -1.3, 0.0)), hd + Vector((0, 0, -0.1)), 40, -5), (1, hd + Vector((0.4, -1.2, -0.05)), hd + Vector((0, 0, -0.08)), 42, 4)])

def s18a(L):
    S = attic(0, L, night=False, candle_on=True)
    bpy.data.objects['moon'].data.energy = 60
    t = Char('Tom', C.TOMBED, (-0.7, 0.28, 0), yaw=0)
    t.pose(0, T=1, lgL=(88, 6), lgR=(88, 6), knL=88, knR=88, dz=-0.3, lean=16, face='sad', head=(22, 0, 0), L=dict(t=(0.06, -0.3, 0.52), palm=(0, 0, 1)), R=dict(t=(-0.06, -0.3, 0.52), palm=(0, 0, 1)))
    t.pose(30, T=5, face='sad', head=(-6, 10, 0), lean=4, L=dict(t=(0.05, -0.32, 0.88), palm=(1, 0, 0)), R=dict(t=(-0.04, -0.32, 0.86), palm=(-1, 0, 0)))   # tries the bunny himself
    for i, f in enumerate(range(40, L + 6, 9)): t.pose(f, T=3, L=dict(t=(0.05, -0.32, 0.88 + 0.02 * (i % 2)), palm=(1, 0, 0), wr=(0, 25 * (i % 2), 0)))
    t.bake(); t.blinks(0, L)
    mb = matchbox('mbox', (0, 0, -0.1), (0, D(90), 0), safety=False); mb.parent = t.arms['L'][2]
    cam(L, [(0, (0.4, -1.6, 0.8), (-0.7, 0.4, 0.75), 30, 4), (1, (-0.1, -1.35, 0.85), (-0.7, 0.5, 0.82), 32, -3)])

def s18b(L):
    S = attic(0, L, night=True, candle_on=False); bpy.data.objects['blanket'].hide_render = True
    a = Char('Ada', C.ADA, state='adaglow'); lying(a, (0.0, 0.6, 0.52))
    cover('cov', (-0.3, 0.6, 0.48), (0.6, 0.42, 0.14))
    sc().view_settings.exposure = 0.2
    a.pose(0, T=1, face='happy', glow=2.2); a.pose(22, T=8, face='blink', glow=1.7); a.pose(40, T=30, glow=0.5); a.pose(75, T=20, glow=0.0); a.bake()
    glow_light((-1.33, 0.25, 0.5), [(0, 1.0), (22, 0.7), (70, 0.2), (95, 0)])
    light('facek', 'AREA', (-1.15, -0.5, 1.05), (D(55), 0, D(-8)), 10, (0.6, 0.75, 1.0), 0.6)
    m = bpy.data.objects['moon']; m.data.energy = 40; m.data.keyframe_insert('energy', frame=30); m.data.energy = 0; m.data.keyframe_insert('energy', frame=90)
    f = Vector((-1.36, 0.52, 0.56))
    cam(L, [(0, f + Vector((0.08, -0.82, 0.16)), f, 48, 20), (0.5, f + Vector((0.25, -1.2, 0.35)), f + Vector((0.1, 0, 0)), 42, 14), (1, f + Vector((0.5, -1.7, 0.6)), f + Vector((0.3, 0, -0.05)), 34, 8)], H=0)

SHOT_FUNCS = {k: v for k, v in globals().items() if callable(v) and (k.startswith('s') and k[1:3].isdigit() or (k[0] == 'm' and k[1:].isdigit()))}
