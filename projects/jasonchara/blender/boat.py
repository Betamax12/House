# ================================================================== THE BOATHOUSE ON CRYSTAL LAKE ('boat' / 'boatdawn': x 840) ==================================================================
# The boathouse stands on stilts over the water. Interior x -3.6 .. 3.6, z -3 .. 3, floor y 0, ceiling y 3.0 (beams at z -2 / 0 / 2).
# Door in the z = +3 wall (x -0.6 .. 0.6, hinged at x -0.6, opens inward). The dock runs from the door to the shore (z 3 .. 15, x -1 .. 1).
# Land z > 15 (pines). Water y -0.6 everywhere else. West wall boards (x -3.6, z -0.1 .. 1.3) snap outward when the Skinwalker hits them.
# Floor hole planks at x -1.0 .. 0.2, z -1.4 .. -0.2 break when Jason slams it through. 'boatdawn' = the same set at sunrise.
SET_X['boat'] = 840; BG_ = grp('set_boat', (840, 0, 0)); SETS['boat'] = BG_; SETS['boatdawn'] = BG_; SET_X['boatdawn'] = 840
SET_LOOK['boat'] = ('#0e1832', 0.4, 0.45, (0.6, 0.7, 1.0))
SET_LOOK['boatdawn'] = ('#e8b48c', 0.9, 2.6, (1.0, 0.78, 0.55))
import random as _br
BR = _br.Random(444)
PLKB = mat_tex('planks', rep=(1, 4)); BOARD = mat_tex('boards', rep=(2, 1)); BOARDi = mat_toon('#4a3626', 0.9, 0.03)
POSTB = mat_toon('#3a281a', 0.9, 0.03); DARKB = mat_toon('#05070c', 0.9, 0.0); ROOFB = mat_toon('#2a2220', 0.9, 0.05)
BWAT = mat_toon('#1a3466', 0.06, 0.85, emit='#14295a', emit_s=0.7)
BWATER = obj('bwater', g_plane(160, 160), BWAT, (0, -0.6, -20), (-P2, 0, 0), BG_, ink=0)
obj('bunder', g_plane(7.2, 6.0), mat_toon('#060a14', 0.9, 0.0), (0, -0.45, 0), (-P2, 0, 0), BG_, ink=0)   # dark water under the floor
# ---- floor (with the breakable hole) ----
FLOOR = []
def _floorpiece(x0, x1, z0, z1):
    FLOOR.append(obj('bfloor', g_box(x1 - x0, 0.14, z1 - z0), PLKB, ((x0 + x1) / 2, -0.07, (z0 + z1) / 2), parent=BG_, ink=0.004))
_floorpiece(-3.6, -1.0, -3.0, 3.0); _floorpiece(0.2, 3.6, -3.0, 3.0); _floorpiece(-1.0, 0.2, -3.0, -1.4); _floorpiece(-1.0, 0.2, -0.2, 3.0)
for k in range(24): obj('bseam', g_box(0.012, 0.004, 6.0), mat_toon('#2a1c12'), (-3.6 + k * 0.3, 0.002, 0), parent=BG_, ink=0)
HOLEP = []
for k in range(4):
    p_ = obj('bhole', g_box(0.29, 0.14, 1.2), PLKB, (-1.0 + 0.15 + k * 0.3, -0.07, -0.8), parent=BG_, ink=0.004); HOLEP.append((p_, p_.location.copy()))
HOLE_RIM = [obj('bhrim', g_box(0.05, 0.05, 1.3), mat_toon('#d8c29a', 0.9, 0.0), (x_, 0.0, -0.8), (0, 0, 0.3 * s_), BG_, ink=0.002) for x_, s_ in ((-1.0, 1), (0.2, -1))]
for o_ in HOLE_RIM: o_.hide_render = True
# ---- walls ----
WH = 3.0
def _wall(name, w, h, loc, ry):
    return obj(name, g_box(w, h, 0.1), BOARD, loc, (0, ry, 0), BG_, ink=0.005)
_wall('bwback', 7.3, WH, (0, WH / 2, -3.05), 0)                                     # back wall (lake side)
_wall('bwfl', 3.0, WH, (-2.1, WH / 2, 3.05), 0); _wall('bwfr', 3.0, WH, (2.1, WH / 2, 3.05), 0); _wall('bwft', 1.2, WH - 2.15, (0, 2.15 + (WH - 2.15) / 2, 3.05), 0)
_wall('bweast', 6.2, WH, (3.65, WH / 2, 0), P2)
_wall('bwwa', 2.95, WH, (-3.65, WH / 2, -1.575), P2); _wall('bwwb', 1.75, WH, (-3.65, WH / 2, 2.175), P2)
_wall('bwwl', 1.4, 0.6, (-3.65, 0.3, 0.6), P2); _wall('bwwu', 1.4, 0.8, (-3.65, 2.6, 0.6), P2)
SNAPB = []
for k in range(4):
    z_ = -0.1 + 0.175 + k * 0.35; b_ = obj('bsnap', g_box(0.1, 1.6, 0.34), BOARD, (-3.65, 1.4, z_), parent=BG_, ink=0.004); SNAPB.append((b_, b_.location.copy(), k))
obj('bwwout', g_plane(3.0, 3.0), DARKB, (-4.4, 1.4, 0.6), (0, P2, 0), BG_, ink=0)   # dark night behind the broken boards
# door, hinged at x -0.6
DOOR = grp('bdoor', (-0.6, 0, 3.05), parent=BG_)
obj('bdoorp', g_box(1.2, 2.12, 0.07), mat_toon('#5a3a24', 0.8, 0.05), (0.6, 1.06, 0), parent=DOOR, ink=0.005)
for y_ in (0.4, 1.7): obj('bdoorz', g_box(1.1, 0.12, 0.03), mat_toon('#3e2a1a'), (0.6, y_, -0.05), parent=DOOR, ink=0.003)
obj('bdoorh', g_sphere(0.04, 10, 8), mat_toon('#b8a060', 0.3, 0.6), (1.05, 1.0, -0.07), parent=DOOR, ink=0.002)
# ceiling + beams + roof
obj('bceil', g_box(7.3, 0.06, 6.2), mat_toon('#2e241c', 0.9, 0.02), (0, WH + 0.03, 0), parent=BG_, ink=0)
for z_ in (-2.0, 0.0, 2.0): obj('bbeam', g_box(7.2, 0.16, 0.16), POSTB, (0, WH - 0.08, z_), parent=BG_, ink=0.004)
for x_ in (-2.4, 0.0, 2.4): obj('bbeamx', g_box(0.12, 0.12, 6.0), POSTB, (x_, WH - 0.06, 0), parent=BG_, ink=0.003)
for s_ in (-1, 1): obj('broof', g_box(4.3, 0.12, 6.8), ROOFB, (s_ * 1.85, WH + 1.1, 0), (0, 0, -s_ * 0.55), BG_, ink=0.006)
def _tri(w, h, d):
    bm = bmesh.new(); P_ = [(-w / 2, 0), (w / 2, 0), (0, h)]
    vs = [bm.verts.new((x, y, -d / 2)) for x, y in P_] + [bm.verts.new((x, y, d / 2)) for x, y in P_]
    bm.faces.new(vs[:3][::-1]); bm.faces.new(vs[3:])
    for i in range(3): j = (i + 1) % 3; bm.faces.new((vs[i], vs[j], vs[3 + j], vs[3 + i]))
    return bm
for z_ in (-3.05, 3.05): obj('bgable', _tri(7.3, 2.25, 0.1), BOARD, (0, WH, z_), parent=BG_, ink=0.004)
for x_ in (-3.6, -1.2, 1.2, 3.6):     # stilts
    for z_ in (-3.0, -1.0, 1.0, 3.0): obj('bstilt', g_cyl(0.11, 0.12, 2.6, 8), POSTB, (x_, -1.35, z_), parent=BG_, ink=0.004, share='bstilt')
# back window (moonlight)
obj('bwinf', g_box(1.3, 1.1, 0.12), mat_toon('#d9d2c0', 0.7, 0.05), (1.6, 1.75, -2.98), parent=BG_, ink=0.004)
BWING = obj('bwing', g_box(1.1, 0.9, 0.02), mat_toon('#3a5a8a', 0.05, 0.9, emit='#7f9cff', emit_s=1.2), (1.6, 1.75, -2.92), parent=BG_, ink=0, shadow=False)
obj('bwinx', g_box(0.05, 0.9, 0.03), mat_toon('#d9d2c0'), (1.6, 1.75, -2.9), parent=BG_, ink=0); obj('bwiny', g_box(1.1, 0.05, 0.03), mat_toon('#d9d2c0'), (1.6, 1.75, -2.9), parent=BG_, ink=0)
# props: canoe rack (east wall), life ring, oars, crates, workbench, rope, net, hanging lantern
for y_ in (1.0, 1.9):
    for z_ in (-1.6, 1.4): obj('brack', g_box(0.5, 0.06, 0.06), POSTB, (3.35, y_, z_), parent=BG_, ink=0.003)
obj('bcanoe', g_rbox(0.6, 0.28, 4.4, 0.14, 3), mat_toon('#2f6fb8', 0.6, 0.1), (3.25, 1.18, -0.1), parent=BG_, ink=0.005)
obj('bcanoe2', g_rbox(0.6, 0.28, 4.2, 0.14, 3), mat_toon('#c84a30', 0.6, 0.1), (3.25, 2.08, -0.1), parent=BG_, ink=0.005)
obj('bring', g_torus(0.24, 0.065, 20, 8), mat_toon('#e8e4dc', 0.6, 0.1), (2.6, 1.7, 2.95), parent=BG_, ink=0.004)
for k in range(4): obj('bringr', g_torus(0.24, 0.067, 6, 8, 0.45), mat_toon('#d8342c', 0.6, 0.1), (2.6, 1.7, 2.95), (0, 0, k * P2), BG_, ink=0)
for k in range(3): obj('boar', g_box(0.09, 2.0, 0.03), mat_toon('#9a6a3a'), (-3.5, 1.2, -2.6 + k * 0.22), (0.12 * (k - 1), 0, 0.08), BG_, ink=0.003)
for (x_, z_, s_, r_) in ((2.7, -2.4, 0.55, 0.3), (2.85, -1.75, 0.45, -0.2), (-2.9, 2.4, 0.5, 0.5)):
    obj('bcrate', g_box(s_, s_, s_), mat_tex('boards', rep=(0.5, 0.5)), (x_, s_ / 2, z_), (0, r_, 0), BG_, ink=0.005)
WB = grp('bbench', (-1.6, 0, -2.65), parent=BG_)
obj('bbtop', g_box(1.6, 0.08, 0.6), mat_toon('#6a4a30', 0.8, 0.05), (0, 0.85, 0), parent=WB, ink=0.004)
for px, pz in ((-0.72, -0.24), (0.72, -0.24), (-0.72, 0.24), (0.72, 0.24)): obj('bbleg', g_box(0.07, 0.85, 0.07), POSTB, (px, 0.42, pz), parent=WB, ink=0.003)
for k in range(5): obj('bbtool', g_box(0.05, 0.3, 0.02), mat_toon(['#8a8a8a', '#6a4a30', '#c4372d'][k % 3]), (-0.6 + k * 0.3, 1.6, -0.27), (0, 0, 0.2 * (k % 2)), WB, ink=0.002)
obj('bbcan', g_cyl(0.12, 0.12, 0.3, 14), mat_toon('#c4372d', 0.5, 0.2), (0.5, 1.04, 0.05), parent=WB, ink=0.003)
for k in range(5): obj('brope', g_torus(0.2 - k * 0.02, 0.03, 18, 6), mat_toon('#b8a070', 0.9, 0.0), (-2.9, 0.04 + k * 0.05, -0.6), (P2, 0, 0), BG_, ink=0.002)
NET = obj('bnet', g_plane(2.0, 1.4), mat_toon('#6a6a58', 0.9, 0.0), (-3.55, 1.9, 2.0), (0, P2, 0), BG_, ink=0.002)
LANTB = grp('blant', (0.5, 2.55, 0.4), parent=BG_)
obj('blantw', g_cyl(0.006, 0.006, 0.35, 5), mat_toon('#101010'), (0, 0.2, 0), parent=LANTB, ink=0)
obj('blantb', g_box(0.16, 0.22, 0.16), mat_toon('#2a2a2a', 0.6, 0.3), (0, 0, 0), parent=LANTB, ink=0.003)
obj('blantg', g_box(0.12, 0.16, 0.12), mat_emit('#ffcf7a', 5.0), (0, 0, 0), parent=LANTB, ink=0, shadow=False)
LANTL1 = lamp(LANTB, 0, -0.15, 0, 120, (1.0, 0.72, 0.42), 0.12)
BFILL = [lamp(BG_, -2.2, 2.4, 1.6, 45, (0.6, 0.7, 1.0), 1.0), lamp(BG_, 2.0, 2.4, -1.6, 40, (0.6, 0.7, 1.0), 1.0), lamp(BG_, 0.0, 2.2, -2.2, 30, (1.0, 0.75, 0.5), 0.6)]
MOONIN = lamp(BG_, 1.6, 1.8, -2.4, 60, (0.6, 0.72, 1.0), 0.8)
# ---- the dock to the shore ----
obj('bdock', g_box(2.0, 0.12, 12.0), PLKB, (0, -0.06, 9.0), parent=BG_, ink=0.005)
for z_ in (4.0, 6.5, 9.0, 11.5, 14.0):
    for x_ in (-0.95, 0.95): obj('bdpost', g_cyl(0.07, 0.08, 1.9, 8), POSTB, (x_, -0.25, z_), parent=BG_, ink=0.004, share='bdpost')
for x_ in (-0.95, 0.95): obj('bdrail', g_box(0.06, 0.06, 10.0), POSTB, (x_, 0.62, 9.0), parent=BG_, ink=0.004)
obj('bdlampp', g_cyl(0.05, 0.06, 2.2, 8), POSTB, (0.95, 1.1, 6.5), parent=BG_, ink=0.004)
DKLANT = grp('bdlant', (0.95, 2.1, 6.5), parent=BG_)
obj('bdlb', g_box(0.16, 0.22, 0.16), mat_toon('#2a2a2a', 0.6, 0.3), (0, 0, 0), parent=DKLANT, ink=0.003)
obj('bdlg', g_box(0.12, 0.16, 0.12), mat_emit('#ffcf7a', 5.0), (0, 0, 0), parent=DKLANT, ink=0, shadow=False)
DKL = lamp(DKLANT, 0, -0.1, 0.1, 90, (1.0, 0.75, 0.45), 0.15)
sign(BG_, 'bsign', 'sign_dock', 1.0, 0.5, (1.25, 1.3, 3.4), rot=(0, 0, 0))
# the camp radio on a crate on the dock
RADB = grp('bradio', (-0.55, 0, 5.2), (0, 0.35, 0), BG_)
obj('brcrate', g_box(0.5, 0.5, 0.5), mat_tex('boards', rep=(0.5, 0.5)), (0, 0.25, 0), parent=RADB, ink=0.004)
obj('brbox', g_rbox(0.5, 0.3, 0.2, 0.04, 3), mat_toon('#7a3a2a', 0.5, 0.2), (0, 0.65, 0), parent=RADB, ink=0.004)
obj('brgrill', g_circle(0.09, 20), mat_toon('#1a1414', 0.8, 0.1), (-0.12, 0.65, -0.105), (P2, 0, 0), RADB, ink=0.002)
BRDIAL = obj('brdial', g_box(0.16, 0.08, 0.01), mat_emit('#ffb84a', 3.0), (0.12, 0.67, -0.105), parent=RADB, ink=0, shadow=False)
obj('brant', g_cyl(0.006, 0.006, 0.5, 6), mat_toon('#c8c8c8', 0.3, 0.6), (0.18, 1.03, 0), (0, 0, -0.4), RADB, ink=0.002)
BRADL = lamp(RADB, 0, 0.75, -0.4, 0, (1.0, 0.7, 0.35), 0.15)
# ---- shore, pines, sky ----
obj('bland', g_box(120, 1.0, 60), mat_tex('grass2', rep=(30, 15)), (0, -0.5, 45.0), parent=BG_, ink=0)
obj('bbank', g_plane(120, 3.0), mat_tex('mud', rep=(40, 1)), (0, 0.004, 16.0), (-P2, 0, 0), BG_, ink=0)
PINB = [mat_toon('#13281e', 0.9, 0.02), mat_toon('#0f2018', 0.9, 0.02), mat_toon('#18321f', 0.9, 0.02)]; TRKB = mat_toon('#2a1a10')
def _bpine(x_, z_, h_, m):
    T_ = grp('bpine', (x_, 0, z_), parent=BG_); r0 = 0.32 * h_
    obj('bptr', g_cyl(0.1 + 0.02 * h_, 0.14 + 0.025 * h_, 0.22 * h_, 8), TRKB, (0, 0.11 * h_, 0), parent=T_, ink=0.004)
    for j in range(4): obj('bpcone', g_cone(r0 * (1 - j * 0.2), h_ * 0.36, 9), m, (0, 0.2 * h_ + j * h_ * 0.18 + h_ * 0.18, 0), parent=T_, ink=0.006)
for k in range(40):
    x_ = -30 + k * 1.6 + BR.uniform(-0.6, 0.6); z_ = 18.5 + (k % 3) * 2.6 + BR.uniform(0, 1.5)
    if -2.0 < x_ < 2.0 and z_ < 21: continue
    _bpine(x_, z_, 7 + BR.uniform(0, 3.5), PINB[k % 3])
for k in range(50): _bpine(-70 + k * 2.9 + BR.uniform(-1, 1), -55 - BR.uniform(0, 5), 7 + BR.uniform(0, 4), PINB[1])
for k in range(16): _bpine(-40 - BR.uniform(0, 6), -50 + k * 4.2, 7 + BR.uniform(0, 3), PINB[k % 3]); _bpine(40 + BR.uniform(0, 6), -50 + k * 4.2, 7 + BR.uniform(0, 3), PINB[(k + 1) % 3])
for k in range(20):
    x_ = -16 + k * 1.7 + BR.uniform(-0.4, 0.4)
    if -1.6 < x_ < 1.6: continue
    r_ = BR.uniform(0.15, 0.35); obj('brock', g_sphere(1.0, 10, 7), mat_toon(['#5c5a56', '#6c6862', '#4c4a48'][k % 3], 0.9, 0.05), (x_, r_ * 0.3 - 0.05, 15.0 + BR.uniform(-0.3, 0.3)), parent=BG_, ink=0.004, smooth=True).scale = (r_ * 1.3, r_ * 0.7, r_)
BSKYN = [obj('bsky', g_plane(700, 260), mat_tex('nightsky', unlit=True), (0, 80, -100), parent=BG_, ink=0)]
for nm_, lc_, rt_ in (('bskyw', (-120, 80, 0), (0, P2, 0)), ('bskye', (120, 80, 0), (0, -P2, 0)), ('bskys', (0, 80, 120), (0, math.pi, 0))):
    BSKYN.append(obj(nm_, g_plane(700, 260), mat_tex('skyfill', unlit=True), lc_, rt_, BG_, ink=0))
BSKYD = [obj('bskyd', g_plane(700, 260), mat_tex('dawnsky', unlit=True), (0, 80, -100), parent=BG_, ink=0)]
for nm_, lc_, rt_ in (('bskydw', (-120, 80, 0), (0, P2, 0)), ('bskyde', (120, 80, 0), (0, -P2, 0)), ('bskyds', (0, 80, 120), (0, math.pi, 0))):
    BSKYD.append(obj(nm_, g_plane(700, 260), mat_toon('#a8b8d8', 0.9, 0.0, emit='#a8b8d8', emit_s=1.0), lc_, rt_, BG_, ink=0))
BMOON = [obj('bmoon', g_sphere(4.2, 24, 16), mat_emit('#f2f4ff', 4.0), (8, 26, -90), parent=BG_, ink=0, shadow=False, smooth=True),
         obj('bmoonr', g_plane(4.4, 40), mat_toon('#c9d6ff', 0.1, 0.5, emit='#a8b8ff', emit_s=1.6), (7, -0.58, -45), (-P2, 0, 0), BG_, ink=0, shadow=False)]
BSUN = [obj('bsun', g_sphere(6.0, 24, 16), mat_emit('#ffd9a0', 5.0), (-14, 7, -95), parent=BG_, ink=0, shadow=False, smooth=True),
        obj('bsunr', g_plane(6.0, 50), mat_toon('#ffc890', 0.1, 0.5, emit='#ffb070', emit_s=1.8), (-12, -0.58, -48), (-P2, 0, 0), BG_, ink=0, shadow=False)]
MOONB = bpy.data.lights.new('bmoonl', 'SPOT'); MOONB.energy = 26000; MOONB.color = (0.55, 0.68, 1.0); MOONB.spot_size = math.radians(80); MOONB.spot_blend = 0.6; MOONB.shadow_soft_size = 0.5
_bm_ = bpy.data.objects.new('bmoonl', MOONB); S.collection.objects.link(_bm_); _bm_.parent = BG_; _bm_.location = (8, 26, -22)
_bmt = bpy.data.objects.new('bmoont', None); S.collection.objects.link(_bmt); _bmt.parent = BG_; _bmt.location = (0, 0, 4)
_c = _bm_.constraints.new('TRACK_TO'); _c.target = _bmt; _c.track_axis = 'TRACK_NEGATIVE_Z'; _c.up_axis = 'UP_Y'
BOUTL = [lamp(BG_, -4, 7.0, 9.0, 700, (0.55, 0.65, 1.0), 4.0), lamp(BG_, 5, 6.0, 4.0, 500, (0.6, 0.7, 1.0), 4.0)]
# ---- FX: ripples, splinters, splash, wet paw prints, the sinking horn, bubbles ----
BRIP = [obj('brip', g_ring(0.96, 1.0, 32), mat_toon('#6a84c8', 0.2, 0.3, emit='#4a64a8', emit_s=0.6), (BR.uniform(-12, 12), -0.59, BR.uniform(-20, 12)), (-P2, 0, 0), BG_, ink=0, shadow=False, share='brip') for _ in range(16)]
BRIPPH = [BR.uniform(0, 1) for _ in BRIP]
SPLM_ = mat_toon('#d8c29a', 0.9, 0.0)
SPLINT = [obj('bsplint', g_box(0.04, 0.03, 0.25), SPLM_, (0, 0, 0), parent=ROOT, ink=0.002, shadow=False, share='bsplint') for _ in range(24)]
BSPLM = mat_toon('#e8f2ff', 0.2, 0.4, emit='#c8dcff', emit_s=1.4)
BSPL = [obj('bsplash', g_sphere(1.0, 10, 7), BSPLM, (0, 0, 0), parent=ROOT, ink=0.003, smooth=True, shadow=False, share='bsplash') for _ in range(24)]
BSPLR = [obj('bsplr', g_ring(0.92, 1.0, 40), BSPLM, (0, 0, 0), (-P2, 0, 0), ROOT, ink=0, shadow=False, share='bsplr') for _ in range(3)]
BHORN = obj('bhorn', g_cone(0.35, 2.4, 12), mat_toon('#9a9fa3', 0.5, 0.4), (4.0, -0.6, 7.0), (0.3, 0, -0.25), BG_, ink=0.004)
BUBB = [obj('bbub', g_sphere(0.06, 8, 6), BSPLM, (0, 0, 0), parent=BG_, ink=0, shadow=False, share='bbub') for _ in range(14)]
PAWM = mat_toon('#1c1410', 0.6, 0.3)
PAWS = []
for k in range(14):   # wet prints walking up the dock from the water to the shore
    g_ = grp('bpaw', (0.35 * (1 if k % 2 else -1) * 0.6, 0.003, 4.2 + k * 0.8), (0, 0, 0), BG_)
    obj('bpawp', g_sphere(1.0, 10, 5), PAWM, (0, 0, 0), parent=g_, ink=0, smooth=True, shadow=False).scale = (0.09, 0.004, 0.11)
    for j in range(4): obj('bpawt', g_sphere(1.0, 8, 4), PAWM, (-0.075 + j * 0.05, 0, -0.14 - 0.02 * (j in (1, 2))), parent=g_, ink=0, smooth=True, shadow=False).scale = (0.025, 0.004, 0.035)
    PAWS.append(g_)
TRAIL = [obj('btrail', g_box(0.5, 0.004, 0.8), mat_toon('#7a0d16', 0.3, 0.4, emit='#4a0610', emit_s=0.3), (0.1 * math.sin(k), 0.004, 3.5 + k * 0.8), (0, 0.2 * math.sin(k * 1.7), 0), BG_, ink=0, shadow=False) for k in range(4)]
INTRAIL = [obj('btrail', g_box(0.45, 0.004, 0.8), mat_toon('#7a0d16', 0.3, 0.4, emit='#4a0610', emit_s=0.3), (-0.3 + 0.08 * math.sin(k), 0.004, -0.3 + k * 0.8), (0, 0.2 * math.sin(k * 1.3), 0), BG_, ink=0, shadow=False) for k in range(4)]
GLINT = lamp(ROOT, 0, -50, 0, 0, (1.0, 0.35, 0.2), 0.3)
def anim_boat(f, dawn=False):
    t = f / 30.0
    for o_ in BSKYN + BMOON: o_.hide_render = dawn
    for o_ in BSKYD + BSUN: o_.hide_render = not dawn
    MOONB.energy = 0 if dawn else 26000
    for l_ in BOUTL: l_.data.energy = (0 if dawn else 1) * (700 if l_ is BOUTL[0] else 500)
    LANTL1.data.energy = 120 * (0.9 + 0.1 * math.sin(t * 9) * math.sin(t * 3.1)); LANTB.rotation_euler = (0.06 * math.sin(t * 1.3), 0, 0.05 * math.sin(t * 1.1))
    for o_, ph in zip(BRIP, BRIPPH):
        u = (t * 0.5 + ph) % 1.0; s_ = 0.2 + 1.4 * u; o_.scale = (s_, s_, 1); o_.hide_render = u > 0.9
    DOOR.rotation_euler = (0, math.radians(-FXS.get('door', 0.0)), 0)
    sb = FXS.get('snap')
    for b_, l0, k in SNAPB:
        if sb is None: b_.location = l0; b_.rotation_euler = (0, 0, 0); continue
        u = min(1.0, sb * 2.5); rr = _br.Random(50 + k)
        b_.location = (l0[0] - 0.9 * u * (0.6 + 0.4 * rr.random()), l0[1] + (rr.uniform(-0.4, 0.4) - 1.2 * u * u) * u, l0[2] + rr.uniform(-0.3, 0.3) * u)
        b_.rotation_euler = (rr.uniform(-1, 1) * u, 0, -1.2 * u * (0.5 + rr.random()))
    hb = FXS.get('hole')
    for p_, l0 in HOLEP: p_.hide_render = hb is not None
    for o_ in HOLE_RIM: o_.hide_render = hb is None
    spl = FXS.get('splinters')
    for k, o_ in enumerate(SPLINT):
        if not spl: o_.hide_render = True; continue
        rr = _br.Random(300 + k); c_ = spl['pos']; tt = spl['t']; v = (rr.uniform(-1.6, 1.6), rr.uniform(1.5, 3.5), rr.uniform(-1.6, 1.6))
        y_ = c_[1] + v[1] * tt - 4.9 * tt * tt; o_.hide_render = tt > 1.4 or y_ < -0.6
        o_.location = (c_[0] + v[0] * tt, max(0.01, y_), c_[2] + v[2] * tt); o_.rotation_euler = (tt * 11 + k, tt * 7, k * 0.7)
    sp = FXS.get('splash')
    if sp:
        s_t = sp['t']; p = sp['pos']; w_ = sp.get('w', 1.0)
        for k, o_ in enumerate(BSPL):
            rr = _br.Random(700 + k); a_ = rr.uniform(0, math.tau); r0 = rr.uniform(0.1, 0.8) * w_
            vy = rr.uniform(3, 6.5) * w_ ** 0.5; y_ = p[1] + vy * s_t - 4.9 * s_t * s_t; o_.hide_render = y_ < p[1] - 0.2 or s_t > 2.2
            sz = rr.uniform(0.06, 0.16) * w_ * (1 + s_t)
            o_.location = (p[0] + math.cos(a_) * r0 * (1 + s_t), y_, p[2] + math.sin(a_) * r0 * (1 + s_t)); o_.scale = (sz, sz * 1.3, sz)
        for k, o_ in enumerate(BSPLR):
            u = s_t * 0.8 - k * 0.3; o_.hide_render = not (0 < u < 2.5) or not sp.get('rings', True); s2 = (0.3 + 3 * max(0, u)) * w_; o_.location = (p[0], -0.58, p[2]); o_.scale = (s2, s2, 1)
    else:
        for o_ in BSPL + BSPLR: o_.hide_render = True
    hs = FXS.get('horn')
    BHORN.hide_render = hs is None
    if hs is not None: BHORN.location = (4.0, -0.6 + 1.2 * (1 - hs) - 0.6, 7.0)
    bb = FXS.get('bubbles')
    for k, o_ in enumerate(BUBB):
        if not bb: o_.hide_render = True; continue
        rr = _br.Random(80 + k); u = (t * 0.8 + rr.random()) % 1.0; o_.hide_render = False
        o_.location = (bb[0] + rr.uniform(-0.8, 0.8), -0.6 + 0.05 * math.sin(u * math.pi), bb[2] + rr.uniform(-0.8, 0.8)); s_ = 0.4 + u; o_.scale = (s_, s_ * 0.6, s_)
    pw = FXS.get('paws', 0)
    for k, g_ in enumerate(PAWS):
        v = k < pw
        for c_ in [g_] + list(g_.children): c_.hide_render = not v
    tr = FXS.get('trail', 0)
    for o_ in TRAIL: o_.hide_render = not tr
    it = FXS.get('intrail', 0)
    for o_ in INTRAIL: o_.hide_render = not it
    rd = FXS.get('radio', 0.0); BRDIAL.hide_render = rd < 0.05; BRADL.data.energy = 40 * rd * (0.7 + 0.3 * math.sin(t * 23))
    gl = FXS.get('glint')
    if gl: GLINT.location = tuple(gl['pos']); GLINT.data.energy = gl['e']
    else: GLINT.data.energy = 0
    bl = FXS.get('blood')
    if bl: _flyers(BDROP, bl['pos'], bl['t'], 11 + int(bl.get('seed', 0)), bl.get('spd', 2.4), 6.0, tuple(bl.get('out', (0, 0, 0))))
    else:
        for o_ in BDROP: o_.hide_render = True
    anim_pool(f)
ANIM['boat'] = lambda f: anim_boat(f, False)
ANIM['boatdawn'] = lambda f: anim_boat(f, True)
SET_HAZE['boat'] = (0.01, '#6f8cff'); SET_HAZE['boatdawn'] = (0.006, '#ffc8a0')
