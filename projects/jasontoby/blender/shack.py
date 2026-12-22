# ================================================================== JASON'S SHACK IN THE WOODS ('shack': x 1080) ==================================================================
# One-room shack in a forest clearing. Interior x -3.4 .. 3.4, z -2.9 .. 2.9, floor y 0, ceiling y 3.0 (gable roof above, ridge along x).
# Front wall z +2.95: door opening x 0.6 .. 1.6 (hinged at x 0.6, opens inward), window x -2.2 .. -1.4. Back wall z -2.95: window x 0.2 .. 1.0.
# The cross beam (bottom y 2.55) runs along x at z 0.0: the machete sticks in it. The bed is in the back-west corner (foot at z -0.85),
# the table + lantern east (2.6, z -1.6). The drag trail runs from the treeline (z 14) to the door. FX: 'door', 'lantern' (seconds since kicked),
# 'fire' 0..1, 'mprop' {'pos','dir'} (the loose machete), 'torch' (the flashlight in the woods), 'pelt' (the Skinwalker's skin on the bed),
# 'moonin' (moonlight strength), 'lampdim' (lantern level), 'blood', 'pool'.
SET_X['shack'] = 1080; SG_ = grp('set_shack', (1080, 0, 0)); SETS['shack'] = SG_
SET_LOOK['shack'] = ('#0b1328', 0.35, 0.35, (0.6, 0.7, 1.0))
import random as _sr
SR_ = _sr.Random(222)
PLK = mat_tex('planks', rep=(1, 3)); BRD = mat_tex('boards', rep=(2, 1)); BRDo = mat_tex('boards', rep=(3, 1))
POST = mat_toon('#3a281a', 0.9, 0.03); DARK = mat_toon('#05070c', 0.9, 0.0); ROOFM = mat_toon('#2a2522', 0.9, 0.05); IRONM = mat_toon('#2a2624', 0.5, 0.4)
SWH = 3.0
# ---- floor + walls ----
obj('sfloorp', g_box(6.9, 0.12, 5.9), PLK, (0, -0.06, 0), parent=SG_, ink=0.004)
for k in range(22): obj('sseam', g_box(0.012, 0.004, 5.9), mat_toon('#2a1c12'), (-3.4 + k * 0.32, 0.002, 0), parent=SG_, ink=0)
obj('sfound', g_box(7.1, 0.3, 6.1), mat_toon('#3c3833', 0.9, 0.02), (0, -0.2, 0), parent=SG_, ink=0.004)
def _w(name, w, h, loc, ry=0.0, m=None): return obj(name, g_box(w, h, 0.1), m or BRD, loc, (0, ry, 0), SG_, ink=0.005)
# front wall (z +2.35) with window (-1.8..-1.0, y 1.1..1.8) and door (0.6..1.6, y 0..2.0)
_w('swf1', 1.25, SWH, (-2.825, SWH / 2, 2.95)); _w('swf2', 0.8, 1.1, (-1.8, 0.55, 2.95)); _w('swf3', 0.8, SWH - 1.8, (-1.8, 1.8 + (SWH - 1.8) / 2, 2.95))
_w('swf4', 2.0, SWH, (-0.4, SWH / 2, 2.95)); _w('swf5', 1.0, SWH - 2.0, (1.1, 2.0 + (SWH - 2.0) / 2, 2.95)); _w('swf6', 1.85, SWH, (2.525, SWH / 2, 2.95))
# back wall (z -2.35) with window (0.2..1.0)
_w('swb1', 3.65, SWH, (-1.625, SWH / 2, -2.95)); _w('swb2', 0.8, 1.1, (0.6, 0.55, -2.95)); _w('swb3', 0.8, SWH - 1.8, (0.6, 1.8 + (SWH - 1.8) / 2, -2.95)); _w('swb4', 2.45, SWH, (2.225, SWH / 2, -2.95))
_w('swe', 6.0, SWH, (3.45, SWH / 2, 0), P2); _w('sww', 6.0, SWH, (-3.45, SWH / 2, 0), P2)
for x_, z_ in ((-1.8, 2.95), (0.6, -2.95)):   # window frames + glass
    obj('swfr', g_box(0.9, 0.08, 0.14), POST, (x_, 1.1, z_), parent=SG_, ink=0.003); obj('swfr', g_box(0.9, 0.08, 0.14), POST, (x_, 1.8, z_), parent=SG_, ink=0.003)
    for dx in (-0.42, 0.42): obj('swfr', g_box(0.08, 0.78, 0.14), POST, (x_ + dx, 1.45, z_), parent=SG_, ink=0.003)
    obj('swfx', g_box(0.04, 0.7, 0.05), POST, (x_, 1.45, z_), parent=SG_, ink=0)
WGLASS_F = obj('swgf', g_box(0.8, 0.7, 0.02), mat_toon('#3a2a1a', 0.05, 0.9, emit='#ffb050', emit_s=1.0), (-1.8, 1.45, 2.96), parent=SG_, ink=0, shadow=False)
WGLASS_B = obj('swgb', g_box(0.8, 0.7, 0.02), mat_toon('#2a3a5a', 0.05, 0.9, emit='#6f8cff', emit_s=0.5), (0.6, 1.45, -2.96), parent=SG_, ink=0, shadow=False)
WGF_EM = WGLASS_F.active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
# door
SDOOR = grp('sdoor', (0.6, 0, 2.95), parent=SG_)
obj('sdoorp', g_box(1.0, 2.0, 0.07), mat_toon('#4e3420', 0.8, 0.05), (0.5, 1.0, 0), parent=SDOOR, ink=0.005)
for y_ in (0.35, 1.0, 1.65): obj('sdoorz', g_box(0.92, 0.1, 0.03), mat_toon('#33221a'), (0.5, y_, 0.05), parent=SDOOR, ink=0.003)
obj('sdoorh', g_sphere(0.035, 10, 8), mat_toon('#8a7a50', 0.3, 0.6), (0.88, 1.0, 0.07), parent=SDOOR, ink=0.002)
# ceiling, the low cross beam, rafters, roof
obj('sceil', g_box(6.9, 0.05, 5.9), mat_toon('#2a2018', 0.9, 0.02), (0, SWH + 0.03, 0), parent=SG_, ink=0)
BEAM = obj('sbeam', g_box(6.8, 0.2, 0.2), POST, (0, 2.65, 0.0), parent=SG_, ink=0.005)
for x_ in (-3.35, 3.35): obj('sbpost', g_box(0.14, 2.65, 0.14), POST, (x_, 1.325, 0.0), parent=SG_, ink=0.004)
for z_ in (-1.8, 1.8): obj('sraft', g_box(6.8, 0.12, 0.12), POST, (0, SWH - 0.06, z_), parent=SG_, ink=0.003)
for s_ in (-1, 1): obj('sroof', g_box(7.3, 0.12, 3.6), ROOFM, (0, SWH + 0.85, s_ * 1.55), (s_ * 0.5, 0, 0), SG_, ink=0.006)
def _tri(w, h, d):
    bm = bmesh.new(); P_ = [(-w / 2, 0), (w / 2, 0), (0, h)]
    vs = [bm.verts.new((x, y, -d / 2)) for x, y in P_] + [bm.verts.new((x, y, d / 2)) for x, y in P_]
    bm.faces.new(vs[:3][::-1]); bm.faces.new(vs[3:])
    for i in range(3): j = (i + 1) % 3; bm.faces.new((vs[i], vs[j], vs[3 + j], vs[3 + i]))
    return bm
for x_ in (-3.45, 3.45): obj('sgable', _tri(6.0, 1.6, 0.1), BRD, (x_, SWH, 0), (0, P2, 0), SG_, ink=0.004)
obj('schim', g_box(0.4, 1.4, 0.4), mat_toon('#5a4a42', 0.9, 0.02), (2.6, SWH + 1.1, -1.6), parent=SG_, ink=0.005)
obj('sporch', g_box(2.0, 0.1, 1.0), PLK, (0.9, 0.0, 3.5), parent=SG_, ink=0.004)
# ---- the bed (back-west corner), the table + lantern (east), chair, shelves, axe, firewood, rug, sack ----
BEDX, BEDZ0, BEDZ1 = -2.65, -2.85, -0.85
obj('smatt', g_box(0.95, 0.16, 2.0), mat_toon('#8f846a', 0.95, 0.02), (BEDX, 0.47, (BEDZ0 + BEDZ1) / 2), parent=SG_, ink=0.008)
obj('sstain', g_box(0.45, 0.005, 0.55), mat_toon('#5a3a22', 0.95, 0.02), (BEDX + 0.1, 0.553, -1.6), parent=SG_, ink=0)
obj('spillow', g_rbox(0.6, 0.12, 0.35, 0.05, 3), mat_toon('#b8ae94', 0.95, 0.02), (BEDX, 0.6, -2.6), parent=SG_, ink=0.004)
obj('sblank', g_box(0.97, 0.03, 0.9), mat_tex('plaid', rep=(1, 1)), (BEDX, 0.565, -1.6), parent=SG_, ink=0.003)
for sx in (-1, 1):
    obj('sbedp', g_cyl(0.025, 0.025, 1.0, 8), IRONM, (BEDX + sx * 0.47, 0.5, BEDZ0 + 0.02), parent=SG_, ink=0.003)
    obj('sbedp', g_cyl(0.025, 0.025, 0.75, 8), IRONM, (BEDX + sx * 0.47, 0.375, BEDZ1), parent=SG_, ink=0.003)
obj('sbedr', g_cyl(0.02, 0.02, 0.95, 8), IRONM, (BEDX, 0.98, BEDZ0 + 0.02), (0, 0, P2), SG_, ink=0.002)
obj('sbedr', g_cyl(0.02, 0.02, 0.95, 8), IRONM, (BEDX, 0.74, BEDZ1), (0, 0, P2), SG_, ink=0.002)
obj('sbedf', g_box(0.95, 0.06, 2.0), IRONM, (BEDX, 0.36, (BEDZ0 + BEDZ1) / 2), parent=SG_, ink=0.003)
TBX, TBZ = 2.6, -1.6
obj('stable', g_box(0.9, 0.06, 0.6), mat_toon('#5a3e28', 0.8, 0.05), (TBX, 0.78, TBZ), parent=SG_, ink=0.006)
for sx in (-1, 1):
    for sz in (-1, 1): obj('stleg', g_box(0.06, 0.78, 0.06), POST, (TBX + sx * 0.38, 0.39, TBZ + sz * 0.24), parent=SG_, ink=0.003)
obj('sjar', g_cyl(0.06, 0.06, 0.16, 10), mat_toon('#7a8a6a', 0.2, 0.4), (TBX - 0.3, 0.89, TBZ + 0.1), parent=SG_, ink=0.002)
obj('splate', g_cyl(0.13, 0.11, 0.02, 14), mat_toon('#a8a8a0', 0.4, 0.3), (TBX + 0.15, 0.82, TBZ + 0.1), parent=SG_, ink=0.002)
CHAIR = grp('schair', (TBX - 0.7, 0, TBZ + 0.2), (0, 0.4, 0), SG_)
obj('schs', g_box(0.42, 0.05, 0.42), mat_toon('#5a3e28'), (0, 0.46, 0), parent=CHAIR, ink=0.004)
obj('schb', g_box(0.42, 0.5, 0.05), mat_toon('#5a3e28'), (0, 0.72, -0.19), parent=CHAIR, ink=0.004)
for sx in (-1, 1):
    for sz in (-1, 1): obj('schl', g_box(0.04, 0.46, 0.04), POST, (sx * 0.18, 0.23, sz * 0.18), parent=CHAIR, ink=0.002)
# the lantern (table, gets kicked over)
SLANT = grp('slant', (TBX, 0.81, TBZ), parent=SG_)
obj('slbase', g_cyl(0.08, 0.09, 0.04, 12), IRONM, (0, 0.02, 0), parent=SLANT, ink=0.003)
SLGLASS = obj('slglass', g_cyl(0.065, 0.065, 0.16, 12), mat_emit('#ffcf7a', 5.0), (0, 0.12, 0), parent=SLANT, ink=0.002, shadow=False)
obj('sltop', g_cone(0.08, 0.07, 12), IRONM, (0, 0.24, 0), parent=SLANT, ink=0.003)
obj('slhand', g_torus(0.06, 0.006, 16, 6, math.pi), IRONM, (0, 0.3, 0), (P2, 0, 0), SLANT, ink=0)
SLL = lamp(SLANT, 0, 0.18, 0, 260, (1.0, 0.66, 0.36), 0.06)
# shelves (east wall) with jars, an axe on the west wall, firewood by the door, a rug, a burlap sack on a hook, traps
for y_ in (1.3, 1.75):
    obj('sshelf', g_box(0.25, 0.04, 1.4), POST, (3.3, y_, 0.9), parent=SG_, ink=0.003)
    for k in range(5): obj('sjars', g_cyl(0.05, 0.05, 0.13 + 0.03 * (k % 2), 10), mat_toon(['#6a7a5a', '#8a5a3a', '#5a6a7a'][k % 3], 0.3, 0.3), (3.3, y_ + 0.09, 0.4 + k * 0.25), parent=SG_, ink=0.002)
AXE = grp('saxe', (-3.38, 1.5, 1.2), (0, P2, 0.3), SG_)
obj('saxh', g_cyl(0.02, 0.025, 0.8, 8), mat_toon('#8a6a3a'), (0, 0, 0), parent=AXE, ink=0.003)
obj('saxb', g_box(0.03, 0.12, 0.16), mat_toon('#9aa0a6', 0.3, 0.6), (0, 0.34, 0.07), parent=AXE, ink=0.003)
for k in range(9): obj('swood', g_cyl(0.06, 0.06, 0.45, 8), mat_toon('#7a5a3a'), (2.65 + (k % 3) * 0.13, 0.06 + (k // 3) * 0.11, 2.5), (P2, 0, 0), SG_, ink=0.003)
obj('srug', g_box(1.6, 0.01, 1.1), mat_tex('rug', rep=(1, 1)), (0.2, 0.006, 0.7), parent=SG_, ink=0)
obj('ssack', _ell(1.0, (0.18, 0.28, 0.12)) if '_ell' in dir() else g_sphere(0.2, 10, 8), mat_toon('#9a8058', 0.95, 0.02), (-3.25, 1.6, 0.4), parent=SG_, ink=0.004, smooth=True)
obj('shook', g_cyl(0.01, 0.01, 0.12, 6), IRONM, (-3.36, 1.92, 0.4), (0, 0, P2), SG_, ink=0)
for k in range(3): obj('strap', g_torus(0.14, 0.012, 16, 6), IRONM, (3.38, 2.0, 0.0 - k * 0.4), (0, P2, 0), SG_, ink=0.002)
# the Skinwalker's skin (pelt) on the bed / in the Rake's hands
SPELT = grp('spelt', (BEDX, 0.58, -1.2), parent=SG_)
FURm = mat_toon('#4e3826', 0.98, 0.02); FURd_ = mat_toon('#2c1f15', 0.98, 0.02)
obj('spfur', _ell(1.0, (0.3, 0.05, 0.42)) if '_ell' in dir() else g_box(0.6, 0.1, 0.8), FURm, (0, 0, 0), parent=SPELT, ink=0.004, smooth=True)
obj('spsn', _ell(1.0, (0.06, 0.05, 0.12)) if '_ell' in dir() else g_box(0.1, 0.1, 0.2), FURm, (0, 0.03, 0.45), parent=SPELT, ink=0.003, smooth=True)
for sx in (-1, 1): obj('spear', g_cone(0.04, 0.1, 6), FURd_, (sx * 0.06, 0.08, 0.38), (-0.4, 0, 0), SPELT, ink=0.002)
for k in range(6): obj('sptuft', g_cone(0.04, 0.14, 6), FURd_, (0.3 * math.sin(k), 0.0, -0.3 + 0.12 * k), (P2, k * 0.7, 0), SPELT, ink=0.002)
# interior light: moonlight through the back window, low cold fill
SMOON = lamp(SG_, 0.6, 1.7, -2.4, 160, (0.6, 0.72, 1.0), 0.8)
SFILL = [lamp(SG_, -2.0, 2.6, 1.4, 70, (0.6, 0.7, 1.0), 1.2), lamp(SG_, 1.6, 2.6, 1.2, 55, (0.6, 0.7, 1.0), 1.2), lamp(SG_, -2.2, 2.4, -1.6, 45, (1.0, 0.75, 0.5), 0.8)]
# ---- the clearing, the trail, pines, sky ----
obj('sground', g_box(140, 1.0, 140), mat_tex('grass2', rep=(35, 35)), (0, -0.5, 0), parent=SG_, ink=0)
obj('spath', g_plane(1.6, 13.0), mat_tex('mud', rep=(1, 6)), (0.9, 0.004, 9.0), (-P2, 0, 0.05), SG_, ink=0)
STRAIL = []
for k in range(14):   # dark drag smears + claw scratches from the treeline to the door
    z_ = 3.8 + k * 0.85; x_ = 0.9 + 0.15 * math.sin(k * 0.9)
    STRAIL.append(obj('strail', g_box(0.22, 0.004, 0.6), mat_toon('#2a0c06', 0.6, 0.2), (x_, 0.008, z_), (0, 0.25 * math.sin(k * 1.3), 0), SG_, ink=0, shadow=False))
    for j in range(3): STRAIL.append(obj('sscr', g_box(0.02, 0.004, 0.4), DARK, (x_ - 0.3 + j * 0.05, 0.009, z_ + 0.1), (0, 0.1, 0), SG_, ink=0, shadow=False))
PINS = [mat_toon('#13281e', 0.9, 0.02), mat_toon('#0f2018', 0.9, 0.02), mat_toon('#18321f', 0.9, 0.02)]; TRKS = mat_toon('#2a1a10')
def _spine(x_, z_, h_, m):
    T_ = grp('spine', (x_, 0, z_), parent=SG_); r0 = 0.32 * h_
    obj('sptr', g_cyl(0.1 + 0.02 * h_, 0.14 + 0.025 * h_, 0.22 * h_, 8), TRKS, (0, 0.11 * h_, 0), parent=T_, ink=0.004)
    for j in range(4): obj('spcone', g_cone(r0 * (1 - j * 0.2), h_ * 0.36, 9), m, (0, 0.2 * h_ + j * h_ * 0.18 + h_ * 0.18, 0), parent=T_, ink=0.006)
for k in range(110):
    a_ = SR_.uniform(0, math.tau); r_ = SR_.uniform(7.5, 30)
    x_, z_ = r_ * math.cos(a_), r_ * math.sin(a_)
    if z_ > 1.5 and abs(x_) < 0.55 * z_ + 6 and r_ < 24: continue
    if r_ < 9.0: continue
    _spine(x_, z_, 6 + SR_.uniform(0, 4), PINS[k % 3])
for k in range(12):
    r_ = SR_.uniform(0.15, 0.35); obj('srock', g_sphere(1.0, 10, 7), mat_toon(['#5c5a56', '#6c6862', '#4c4a48'][k % 3], 0.9, 0.05), (SR_.uniform(-6, 6), r_ * 0.3 - 0.05, SR_.uniform(-6, 7)), parent=SG_, ink=0.004, smooth=True).scale = (r_ * 1.3, r_ * 0.7, r_)
obj('sstump', g_cyl(0.3, 0.34, 0.45, 12), mat_toon('#5a4028'), (-2.0, 0.22, 4.0), parent=SG_, ink=0.004)
obj('sstumpt', g_cyl(0.3, 0.3, 0.01, 12), mat_toon('#b89a6a'), (-2.0, 0.455, 4.0), parent=SG_, ink=0)
SKYN = [obj('ssky', g_plane(700, 260), mat_tex('nightsky', unlit=True), (0, 80, -100), parent=SG_, ink=0)]
for nm_, lc_, rt_ in (('sskyw', (-120, 80, 0), (0, P2, 0)), ('sskye', (120, 80, 0), (0, -P2, 0)), ('sskys', (0, 80, 120), (0, math.pi, 0))):
    SKYN.append(obj(nm_, g_plane(700, 260), mat_tex('skyfill', unlit=True), lc_, rt_, SG_, ink=0))
obj('smoon', g_sphere(4.2, 24, 16), mat_emit('#f2f4ff', 4.0), (-12, 30, -90), parent=SG_, ink=0, shadow=False, smooth=True)
SMOONL = bpy.data.lights.new('smoonl', 'SPOT'); SMOONL.energy = 22000; SMOONL.color = (0.55, 0.68, 1.0); SMOONL.spot_size = math.radians(80); SMOONL.spot_blend = 0.6; SMOONL.shadow_soft_size = 0.5
_sm_ = bpy.data.objects.new('smoonl', SMOONL); S.collection.objects.link(_sm_); _sm_.parent = SG_; _sm_.location = (-10, 26, -20)
_smt = bpy.data.objects.new('smoont', None); S.collection.objects.link(_smt); _smt.parent = SG_; _smt.location = (0, 0, 3)
_c = _sm_.constraints.new('TRACK_TO'); _c.target = _smt; _c.track_axis = 'TRACK_NEGATIVE_Z'; _c.up_axis = 'UP_Y'
SOUTL = [lamp(SG_, -5, 6.0, 8.0, 500, (0.55, 0.65, 1.0), 4.0), lamp(SG_, 6, 5.0, 6.0, 380, (0.6, 0.7, 1.0), 4.0)]
SWINL = lamp(SG_, -1.8, 1.45, 3.6, 0, (1.0, 0.6, 0.3), 0.4)        # lantern / fire glow spilling out the front window
# ---- the loose machete prop (stuck in the beam / pinning the Rake) ----
SMACH = grp('smach', parent=ROOT)
obj('smgrip', g_cyl(0.022, 0.022, 0.2, 10), mat_toon('#1d1b20', 0.7, 0.15), (0, 0, 0), (math.pi / 2, 0, 0), SMACH, ink=0.004)
_bl = bmesh.new(); _P = [(0, -0.03, 0.1), (0, 0.045, 0.1), (0, 0.065, 0.55), (0, 0.1, 0.74), (0, 0.0, 0.84), (0, -0.04, 0.72)]
_vs = [_bl.verts.new((x - 0.006, y, z)) for x, y, z in _P] + [_bl.verts.new((x + 0.006, y, z)) for x, y, z in _P]
_n = len(_P); _bl.faces.new(_vs[:_n]); _bl.faces.new(_vs[_n:][::-1])
for i in range(_n): j = (i + 1) % _n; _bl.faces.new((_vs[i], _vs[j], _vs[_n + j], _vs[_n + i]))
obj('smblade', _bl, mat_toon('#c3c7cc', 0.25, 0.6, emit='#c3c7cc', emit_s=0.25), (0, 0, 0), parent=SMACH, ink=0.006)
obj('smblood', g_box(0.014, 0.05, 0.5), mat_toon('#8a1820', 0.6, 0.1), (0, 0.035, 0.5), parent=SMACH, ink=0)
# ---- fire: flames (cones), embers, smoke ----
FLM = [mat_toon('#ff7a1a', 0.5, 0.0, emit='#ff6a10', emit_s=6.0), mat_toon('#ffd24a', 0.5, 0.0, emit='#ffc840', emit_s=8.0)]
SMK = mat_toon('#2a2622', 0.95, 0.0)
FIRE_PTS = [((2.2, 0.0, -1.1), 0.0), ((2.6, 0.0, -0.7), 0.05), ((1.8, 0.0, -1.6), 0.1), ((3.2, 0.3, -1.3), 0.16), ((3.3, 1.0, 0.8), 0.24), ((1.3, 0.0, -0.4), 0.3),
            ((2.6, 1.8, -2.8), 0.34), ((-0.2, 0.0, 0.5), 0.42), ((-2.65, 0.55, -1.6), 0.48), ((-2.65, 0.55, -2.4), 0.55), ((-3.3, 1.2, -1.8), 0.6), ((0.4, 2.65, 0.0), 0.62),
            ((-1.2, 2.65, 0.0), 0.68), ((3.3, 1.6, 2.0), 0.72), ((-3.3, 1.0, 1.2), 0.78), ((-0.8, 0.0, 2.0), 0.82), ((1.5, 2.9, -1.8), 0.86), ((-2.0, 2.9, 1.8), 0.9)]
FLAMES = []
for k, (p_, th) in enumerate(FIRE_PTS):
    g_ = grp('fx_flame', p_, parent=SG_); FLAMES.append((g_, th, k))
    for j in range(3):
        obj('fx_flc', g_cone(0.13 - 0.03 * j, 0.5 - 0.1 * j, 8), FLM[j % 2], (0.07 * (j - 1), 0.22 - 0.03 * j, 0.05 * ((j * 7) % 3 - 1)), parent=g_, ink=0, shadow=False)
EXT_FIRE = []
for k, (p_, th) in enumerate([((-1.8, 1.5, 3.1), 0.45), ((2.1, 2.2, 3.1), 0.5), ((0.6, 1.5, -3.1), 0.55), ((-1.8, 3.6, 1.4), 0.7), ((1.7, 3.7, -1.2), 0.75), ((0.0, 4.1, 0.0), 0.8),
                              ((-2.9, 3.4, -0.9), 0.85), ((2.8, 3.4, 1.0), 0.9), ((-0.9, 3.9, -0.6), 0.92)]):
    g_ = grp('fx_xflame', p_, parent=SG_); EXT_FIRE.append((g_, th, k + 30))
    for j in range(3):
        obj('fx_xflc', g_cone(0.35 - 0.08 * j, 1.2 - 0.2 * j, 8), FLM[j % 2], (0.15 * (j - 1), 0.5 - 0.05 * j, 0.1 * ((j * 7) % 3 - 1)), parent=g_, ink=0, shadow=False)
SMOKE = [obj('fx_smoke', g_sphere(1.0, 12, 8), SMK, (0, 0, 0), parent=SG_, ink=0, smooth=True, shadow=False) for _ in range(16)]
EMB = [obj('fx_ember', g_sphere(0.02, 6, 4), FLM[1], (0, 0, 0), parent=SG_, ink=0, shadow=False) for _ in range(30)]
FIREL = [lamp(SG_, 2.2, 0.8, -1.1, 0, (1.0, 0.5, 0.18), 0.5), lamp(SG_, -1.2, 1.2, -0.8, 0, (1.0, 0.45, 0.15), 0.6), lamp(SG_, 0.4, 2.0, 1.2, 0, (1.0, 0.55, 0.2), 0.7)]
FIREX = lamp(SG_, 0.0, 3.0, 4.2, 0, (1.0, 0.5, 0.18), 1.5)
OILP = obj('fx_oil', g_sphere(1.0, 16, 6), mat_toon('#ff8a2a', 0.5, 0.0, emit='#ff7a1a', emit_s=4.0), (2.2, 0.01, -1.1), parent=SG_, ink=0, smooth=True, shadow=False)
# the flashlight in the woods (someone is out there)
STORCHG = grp('storch', (-5.5, 1.4, 15.0), parent=SG_)
obj('stdisc', g_circle(0.06, 16), mat_emit('#fffbe8', 12.0), (0, 0, 0), (0, math.radians(200), 0), STORCHG, ink=0, shadow=False)
STL = bpy.data.lights.new('storchl', 'SPOT'); STL.energy = 0; STL.color = (1.0, 0.96, 0.85); STL.spot_size = math.radians(14); STL.spot_blend = 0.3; STL.shadow_soft_size = 0.05
_st_ = bpy.data.objects.new('storchl', STL); S.collection.objects.link(_st_); _st_.parent = SG_; _st_.location = (-5.5, 1.4, 15.0)
STT = bpy.data.objects.new('storcht', None); S.collection.objects.link(STT); STT.parent = SG_; STT.location = (0.9, 1.5, 9.6)
_c2 = _st_.constraints.new('TRACK_TO'); _c2.target = STT; _c2.track_axis = 'TRACK_NEGATIVE_Z'; _c2.up_axis = 'UP_Y'
def _qto(d):
    return Vector((0, 0, 1)).rotation_difference(Vector(d).normalized())
def anim_shack(f):
    t = f / 30.0; fire = FXS.get('fire', 0.0); dim = FXS.get('lampdim', 1.0)
    SDOOR.rotation_euler = (0, math.radians(FXS.get('door', 0.0)), 0)
    # lantern: on the table, or kicked off and smashed on the floor
    lk = FXS.get('lantern')
    if lk is None:
        SLANT.location = (TBX, 0.81, TBZ); SLANT.rotation_euler = (0.04 * math.sin(t * 0.7), 0, 0)
        SLL.data.energy = 260 * dim * (0.85 + 0.15 * math.sin(t * 9) * math.sin(t * 3.7))
        SLGLASS.hide_render = dim < 0.05; OILP.hide_render = True
    else:
        u = min(1.0, lk / 0.5); SLANT.location = (lerp_(TBX, 2.2, u), 0.81 * (1 - u * u) + 0.4 * math.sin(math.pi * u) + 0.05, lerp_(TBZ, -1.1, u))
        SLANT.rotation_euler = (2.2 * u, 0, 1.4 * u); SLGLASS.hide_render = u >= 1.0
        SLL.data.energy = 260 * (1 - u) + 60 * u * (0.8 + 0.2 * math.sin(t * 13))
        OILP.hide_render = u < 1.0; r_ = 0.05 + 0.5 * min(1.0, (lk - 0.5) / 1.5) if lk > 0.5 else 0.05; OILP.scale = (r_, 0.004, r_ * 0.8)
    WGF_EM.default_value = 0.3 + 1.2 * dim + 8 * fire
    SWINL.data.energy = 20 * dim + 600 * fire
    SMOON.data.energy = 160 * FXS.get('moonin', 1.0)
    for k_, l_ in enumerate(SFILL): l_.data.energy = (70, 55, 45)[k_] * (0.5 + 0.5 * dim)
    for g_, th, k in FLAMES + EXT_FIRE:
        on = fire > th; s_ = min(1.0, (fire - th) / 0.15) if on else 0.0
        for c_ in g_.children: c_.hide_render = not on
        if on:
            w_ = 1 + 0.18 * math.sin(t * 17 + k * 1.3) + 0.1 * math.sin(t * 29 + k)
            g_.scale = (s_ * (1 + 0.08 * math.sin(t * 11 + k)), s_ * w_, s_); g_.rotation_euler = (0.08 * math.sin(t * 7 + k), k * 0.9, 0.08 * math.sin(t * 9 + k))
    for k, l_ in enumerate(FIREL): l_.data.energy = 900 * fire * (0.75 + 0.25 * math.sin(t * (13 + 3 * k)) * math.sin(t * 5.1 + k))
    FIREX.data.energy = 3500 * max(0.0, fire - 0.4) * (0.8 + 0.2 * math.sin(t * 11))
    cp = FXS.get('_cam')
    for k, o_ in enumerate(SMOKE):
        rr = _sr.Random(500 + k); u = (t * 0.25 + rr.random()) % 1.0
        on = fire > 0.35; o_.hide_render = not on
        if on:
            p = Vector((rr.uniform(-1.5, 1.5) + 0.6 * u, 3.4 + 7 * u, rr.uniform(-1.2, 1.2) - 1.5 * u)); s_ = (0.5 + 1.6 * u) * min(1.0, (fire - 0.35) * 3)
            o_.location = p; o_.scale = (s_, s_ * 0.8, s_)
    for k, o_ in enumerate(EMB):
        rr = _sr.Random(800 + k); u = (t * 0.6 + rr.random()) % 1.0
        on = fire > 0.2; o_.hide_render = not on
        if on: o_.location = (rr.uniform(-2.2, 2.2) + 0.3 * math.sin(t * 3 + k), 0.2 + 3.5 * u, rr.uniform(-1.8, 1.8))
    mp = FXS.get('mprop')
    for c_ in [SMACH] + list(SMACH.children): c_.hide_render = mp is None
    if mp:
        SMACH.location = tuple(mp['pos']); SMACH.rotation_mode = 'QUATERNION'
        SMACH.rotation_quaternion = Quaternion(Vector(mp['dir']).normalized(), mp.get('roll', 0.0)) @ _qto(mp['dir'])
        SMACH.children[2].hide_render = not mp.get('bloody')
    pv = FXS.get('pelt')
    for c_ in [SPELT] + list(SPELT.children_recursive): c_.hide_render = pv is None
    if pv:
        SPELT.location = tuple(pv['pos']); SPELT.rotation_euler = tuple(pv.get('rot', (0, 0, 0)))
    for o_ in STRAIL: o_.hide_render = not FXS.get('trail', 1)
    tr = FXS.get('torch', 0.0)
    STL.energy = 2500 * tr * (0.9 + 0.1 * math.sin(t * 3));
    for c_ in STORCHG.children: c_.hide_render = tr < 0.05
    if tr > 0: STORCHG.location = (-5.5 + 0.3 * math.sin(t * 0.8), 1.4 + 0.05 * math.sin(t * 1.9), 15.0)
    bl = FXS.get('blood')
    if bl: _flyers(BDROP, bl['pos'], bl['t'], 11 + int(bl.get('seed', 0)), bl.get('spd', 2.4), 6.0, tuple(bl.get('out', (0, 0, 0))))
    else:
        for o_ in BDROP: o_.hide_render = True
    anim_pool(f)
def lerp_(a, b, u): return a + (b - a) * u
ANIM['shack'] = anim_shack
SET_HAZE['shack'] = (0.012, '#6f8cff')
