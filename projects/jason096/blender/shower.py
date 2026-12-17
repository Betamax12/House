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
