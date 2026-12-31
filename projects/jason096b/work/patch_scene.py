import re
p = '/home/user/House/projects/jason096b/scene3d.py'; s = open(p).read()
def R(a, b, cnt=1):
    global s
    assert s.count(a) >= 1, ('MISSING', a[:80]); s = s.replace(a, b, cnt)

# 1) camp: drop the camp sign (it stands on Jason's flight line)
R("sign(CG, 'ccamp', 'campsign', 2.2, 1.0, (8.2, 1.6, -1.8), rot=(0, -0.5, 0))\nobj('ccampp1', g_cyl(0.06, 0.07, 2.2, 8), mat_toon('#3e2a1a'), (7.25, 1.1, -1.25), parent=CG, ink=0.004)\nobj('ccampp2', g_cyl(0.06, 0.07, 2.2, 8), mat_toon('#3e2a1a'), (9.15, 1.1, -2.35), parent=CG, ink=0.004)\n", "")

# 2) rematch set additions, right after the camp set's animation is registered
ADD = r'''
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
    for sz in (-1, 1): obj(f'xshs{i}', g_box(1.8, 2.1, 0.1), WOODC, (0, 1.05, sz * 1.25), parent=g, ink=0.006)
    for sz in (-1, 1): obj(f'xshr{i}', g_box(2.1, 0.1, 1.55), ROOFC, (0, 2.42, sz * 0.66), (sz * 0.55, 0, 0), g, ink=0.006)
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
obj('xwroof', g_box(2.4, 0.08, 2.4), mat_tex('planks', rep=(1, 1)), (13.2, 1.95, 2.0), (-0.18, 0, 0.12), XWS, ink=0.004)
for x_, z_ in ((12.1, 0.9), (12.1, 3.0), (14.3, 0.9)): obj('xwpost', g_cyl(0.06, 0.06, 1.9, 8), mat_toon('#3e2a1a'), (x_, 0.95, z_), parent=XWS, ink=0.003)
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
'''
R("ANIM['camp'] = anim_camp\n", "ANIM['camp'] = anim_camp\n" + ADD)

# 3) world props: Jason's hockey mask (loose), Jason's parts
PROPS = r'''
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
            W_ = RIGS['shy']; bpy.context.view_layer.update(); hw = _w(W_['hand'][p_['held']])
            up = Vector((0.08 * math.sin(f * 0.21 + len(k)), 1.0, 0.08 * math.cos(f * 0.17))).normalized()
            d0 = Vector(p_.get('d0') or (0, 1, 0)).normalized(); u = clamp(p_.get('u', 1.0))
            d = d0.lerp(up, u).normalized()
            g.location = hw - d * 0.8 + Vector((0, -0.02, 0)); g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(d)
        else:
            g.location = tuple(p_['pos']); g.rotation_mode = 'XYZ'; g.rotation_euler = tuple(math.radians(v) for v in p_.get('rot', (0, 0, 0)))
'''
R("FADEM = mat_fade('#000000');", PROPS + "FADEM = mat_fade('#000000');")
R("""    bk = FXS.get('black', 0.0); set_alpha(FADEM, bk); FADE.hide_render = bk < 0.005""",
  """    hm = FXS.get('hmask')
    for c_ in [HMASK] + list(HMASK.children_recursive): c_.hide_render = hm is None
    if hm: HMASK.location = tuple(hm['pos']); HMASK.rotation_mode = 'XYZ'; HMASK.rotation_euler = tuple(math.radians(v) for v in hm['rot'])
    bk = FXS.get('black', 0.0); set_alpha(FADEM, bk); FADE.hide_render = bk < 0.005""")
R("OCC_KEEP = ('hroad',", "OCC_KEEP = ('xsh', 'xcan', 'xdk', 'xw', 'hroad',")
open(p, 'w').write(s); print('patched A')
