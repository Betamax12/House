# ================================================================== THE CABIN ('house': cabin x -3..3, z -3..3, ceiling 3.4) ==================================================================
# Back wall z=-3: window x -1.0..0.4 (y 1.0..2.2) onto the lake; stone fireplace at x 1.75.
# Left wall: the bed (kid). Right wall x=3: door z -0.5..0.5; breakable log panel z 1.0..2.2 (Jason goes through it); outside x 3..10.
SET_X['house'] = 120; HS = grp('set_house', (120, 0, 0)); SETS['house'] = HS
SET_LOOK['house'] = ('#060a16', 0.25, 0.16, (0.5, 0.6, 1.0))
CH = 3.4
BOARDS = mat_tex('boards', rep=(4, 4))
obj('hfloor', g_plane(6.2, 7), BOARDS, (0, 0.001, 0.5), (-P2, 0, 0), HS, ink=0)
LOGS = mat_tex('logs', rep=(3, 2))
for (x0, x1, y0, y1) in ((-3.1, -1.0, 0, CH), (0.4, 3.1, 0, CH), (-1.0, 0.4, 0, 1.0), (-1.0, 0.4, 2.2, CH)):
    obj('hwB', g_box(x1 - x0, y1 - y0, 0.2), LOGS, ((x0 + x1) / 2, (y0 + y1) / 2, -3.1), parent=HS, ink=0.004)
obj('hwL', g_box(0.2, CH, 7), LOGS, (-3.1, CH / 2, 0.5), parent=HS, ink=0.004)
obj('hwF', g_box(6.4, CH, 0.2), LOGS, (0, CH / 2, 3.1), parent=HS, ink=0.004)   # front wall (camera side): closes the room for reverse angles
for (z0, z1, y0, y1) in ((-3.1, -0.5, 0, CH), (0.5, 1.0, 0, CH), (2.2, 4.0, 0, CH), (-0.5, 0.5, 2.2, CH), (1.0, 2.2, 2.4, CH)):
    obj('hwR', g_box(0.2, y1 - y0, z1 - z0), LOGS, (3.1, (y0 + y1) / 2, (z0 + z1) / 2), parent=HS, ink=0.004)
# breakable panel: 5 stacked logs filling z 1.0..2.2, y 0..2.4; after the break they fly outward (+x)
PANEL = []
for k in range(6):
    PANEL.append(obj('hpanel', g_cyl(0.2, 0.2, 1.2, 12), mat_toon('#6a4428', 0.9, 0.03), (3.08, 0.2 + k * 0.4, 1.6), (P2, 0, 0), HS, ink=0.005, smooth=True))
HOLE = obj('hhole', beams([((3.0, 0, 1.0), (3.0, 2.4, 1.0)), ((3.0, 0, 2.2), (3.0, 2.4, 2.2)), ((3.0, 2.4, 1.0), (3.0, 2.4, 2.2))], 0.07), mat_toon('#d8b48a', 0.9, 0.0), parent=HS, ink=0.004)
HOLE.hide_render = True
SPLINT = []
for k in range(14):
    SPLINT.append(obj('fx_splint', g_box(0.05, 0.05, 0.28 + 0.1 * (k % 3)), mat_toon('#7a5030', 0.9, 0.03), parent=HS, ink=0.003, shadow=False))
obj('NOCEILh', g_plane(6.4, 7.2), mat_toon('#1a120c', 0.9, 0.0), (0, CH, 0.5), (P2, 0, 0), HS, ink=0, shadow=False)
for z_ in (-1.8, -0.2, 1.4):
    obj('hbeam', g_box(6.2, 0.22, 0.24), mat_toon('#3a2616', 0.9, 0.03), (0, CH - 0.15, z_), parent=HS, ink=0.006, share='hbeam')
WF = mat_toon('#8a6038', 0.6, 0.1)
obj('hdframe', beams([((3.0, 0, -0.52), (3.0, 2.22, -0.52)), ((3.0, 0, 0.52), (3.0, 2.22, 0.52)), ((3.0, 2.22, -0.52), (3.0, 2.22, 0.52))], 0.06), WF, parent=HS, ink=0.004)
DOOR = grp('hdoor', (2.98, 0, -0.5), parent=HS)
obj('hdoorp', g_rbox(0.07, 2.15, 0.98, 0.02, 2), mat_toon('#5a3a22', 0.8, 0.05), (0, 1.08, 0.49), parent=DOOR, ink=0.005)
for y_ in (0.5, 1.1, 1.7): obj('hdoorz', g_box(0.08, 0.1, 0.9), mat_toon('#3a2616'), (-0.01, y_, 0.49), parent=DOOR, ink=0.003, share='hdoorz')
obj('hknob', g_sphere(0.04, 10, 8), mat_toon('#2a2a2a', 0.3, 0.6), (-0.07, 1.0, 0.85), parent=DOOR, ink=0.002, smooth=True)
obj('hwinframe', beams([((-1.0, 1.0, -2.98), (0.4, 1.0, -2.98)), ((-1.0, 2.2, -2.98), (0.4, 2.2, -2.98)), ((-1.0, 1.0, -2.98), (-1.0, 2.2, -2.98)), ((0.4, 1.0, -2.98), (0.4, 2.2, -2.98))], 0.05), WF, parent=HS, ink=0.004)
obj('hsky', g_plane(9, 4.5), mat_tex('lake', unlit=True), (-0.3, 1.5, -6.0), parent=HS, ink=0)
CURT = []
for s_, x_ in ((-1, -1.15), (1, 0.55)): CURT.append(obj('hcurt', g_rbox(0.34, 1.5, 0.06, 0.02, 1), mat_toon('#6a2a1e', 0.8, 0.05), (x_, 1.75, -2.9), parent=HS, ink=0.004))
# the bed (left wall): log frame, plaid quilt; the kid lies in it
BED = grp('hbed', (-2.3, 0, -1.4), parent=HS)
BW = mat_toon('#6a4428', 0.85, 0.05)
for sx in (-0.52, 0.52):
    for sz in (-0.98, 0.98): obj('hbleg', g_cyl(0.06, 0.06, 0.55, 10), BW, (sx, 0.27, sz), parent=BED, ink=0.003, share='hbleg')
obj('hbframe', g_rbox(1.16, 0.14, 2.06, 0.03, 2), BW, (0, 0.55, 0), parent=BED, ink=0.006)
BMAT = grp('hbmatg', (0, 0, 0), parent=BED)
obj('hbmat', g_rbox(1.08, 0.18, 1.98, 0.06, 2), mat_toon('#e8e0cc'), (0, 0.71, 0), parent=BMAT, ink=0.005)
obj('hbpil', g_rbox(0.7, 0.16, 0.36, 0.07, 2), mat_toon('#f4efe6'), (0, 0.86, -0.76), parent=BMAT, ink=0.004)
QUILT = grp('hquilt', (0, 0, 0), parent=BMAT)
PL = mat_tex('plaid', rep=(2, 2))
obj('hbq', g_rbox(1.18, 0.1, 1.45, 0.04, 2), PL, (0, 0.84, 0.27), parent=QUILT, ink=0.005)
for x_ in (-0.6, 0.6): obj('hbqside', g_box(0.03, 0.3, 1.45), PL, (x_, 0.71, 0.27), parent=QUILT, ink=0.003, share='hbqside')
obj('hbqfoot', g_box(1.23, 0.3, 0.03), PL, (0, 0.71, 1.0), parent=QUILT, ink=0.003)
BHEAD = grp('hbheadg', (0, 0.0, -1.06), parent=BED); obj('hbhead', g_rbox(1.16, 1.15, 0.12, 0.05, 2), BW, (0, 0.58, 0), parent=BHEAD, ink=0.006)
BFOOT = grp('hbfootg', (0, 0.0, 1.06), parent=BED); obj('hbfoot', g_rbox(1.16, 0.75, 0.12, 0.05, 2), BW, (0, 0.38, 0), parent=BFOOT, ink=0.006)
obj('hunder', g_plane(1.0, 1.9), mat_toon('#05050a', 0.9, 0.0), (0, 0.004, 0), (-P2, 0, 0), BED, ink=0, shadow=False)
# nightstand + 2:13 clock + oil lantern
NS = grp('hstand', (-1.35, 0, -2.7), parent=HS)
obj('hnst', g_rbox(0.5, 0.6, 0.42, 0.03, 2), mat_toon('#7a5030'), (0, 0.3, 0), parent=NS, ink=0.005)
CLOCK = grp('hclock', (0.0, 0.68, 0.05), (-0.15, 0.25, 0), NS)
obj('hclkb', g_rbox(0.3, 0.16, 0.12, 0.03, 2), mat_toon('#222230'), (0, 0, 0), parent=CLOCK, ink=0.004)
obj('hclkf', g_plane(0.26, 0.13), mat_tex('clock307', unlit=True), (0, 0, 0.062), parent=CLOCK, ink=0, shadow=False)
CLKL = bpy.data.lights.new('clkl', 'POINT'); CLKL.energy = 4.0; CLKL.color = (1.0, 0.15, 0.1); CLKL.shadow_soft_size = 0.05
_cl = bpy.data.objects.new('clkl', CLKL); S.collection.objects.link(_cl); _cl.parent = CLOCK; _cl.location = (0, 0.05, 0.25)
# fireplace: fieldstone box + chimney, a firebox opening, flames + embers, a mantle with a lantern
ST = mat_tex('stone', rep=(1.5, 1.5))
FP = grp('hfire', (1.75, 0, -2.72), parent=HS)
for (x0, x1, y0, y1) in ((-0.75, -0.4, 0, 1.2), (0.4, 0.75, 0, 1.2), (-0.4, 0.4, 0.8, 1.2)):
    obj('hfst', g_box(x1 - x0, y1 - y0, 0.6), ST, ((x0 + x1) / 2, (y0 + y1) / 2, 0), parent=FP, ink=0.006)
obj('hfback', g_box(0.8, 0.8, 0.1), mat_toon('#0e0a08', 0.9, 0.0), (0, 0.4, -0.22), parent=FP, ink=0)
obj('hfhearth', g_box(1.7, 0.1, 0.9), ST, (0, 0.05, 0.15), parent=FP, ink=0.005)
obj('hfchim', g_box(1.0, CH - 1.2, 0.5), ST, (0, 1.2 + (CH - 1.2) / 2, -0.05), parent=FP, ink=0.006)
obj('hfmantle', g_box(1.8, 0.1, 0.4), mat_toon('#3a2616'), (0, 1.25, 0.12), parent=FP, ink=0.005)
FLAMES = []
for k in range(5):
    FLAMES.append(obj('hflame', g_cone(0.09 + 0.02 * (k % 2), 0.38, 8), mat_emit(['#ffb21f', '#ff6a1f', '#ffd84a'][k % 3], 4.5), ((k - 2) * 0.11, 0.3, -0.05), parent=FP, ink=0, shadow=False))
for k in range(3): obj('hflog', g_cyl(0.06, 0.06, 0.6, 10), mat_toon('#2a1a10'), (0, 0.14 + 0.07 * (k % 2), -0.05 + (k - 1) * 0.08), (0, 0, P2), FP, ink=0.004)
FIREL = lamp(FP, 0, 0.5, 0.6, 140, (1.0, 0.55, 0.2), 0.3)
LANT = grp('hlant', (0.45, 1.3, 0.12), parent=FP)
obj('hlantb', g_cyl(0.07, 0.08, 0.2, 12), mat_toon('#e8c070', 0.3, 0.2, emit='#ffd27a', emit_s=1.5), (0, 0.12, 0), parent=LANT, ink=0.004)
obj('hlantt', g_cone(0.08, 0.08, 12), mat_toon('#2a2a2a'), (0, 0.26, 0), parent=LANT, ink=0.003)
SPK = spark_pool(None, 24, '#ffcf5a', 6)
for _o in SPK: _o.hide_render = True
# table + chair + axe on the wall + antlers trophy over the window (irony)
TB = grp('htable', (-1.0, 0, 1.9), parent=HS)
obj('htt', g_rbox(1.1, 0.07, 0.7, 0.02, 1), mat_toon('#7a5030'), (0, 0.75, 0), parent=TB, ink=0.005)
for sx in (-0.48, 0.48):
    for sz in (-0.28, 0.28): obj('htl', g_box(0.07, 0.74, 0.07), mat_toon('#5a3a22'), (sx, 0.37, sz), parent=TB, ink=0.003, share='htl')
obj('htmug', g_cyl(0.05, 0.05, 0.1, 12), mat_toon('#c9d4dc'), (0.2, 0.84, 0.05), parent=TB, ink=0.003)
obj('htcan', g_cyl(0.03, 0.03, 0.14, 10), mat_toon('#f2ead2', emit='#f2ead2', emit_s=0.2), (-0.25, 0.86, -0.1), parent=TB, ink=0.003)
obj('htcanf', g_cone(0.02, 0.05, 8), mat_emit('#ffd27a', 5), (-0.25, 0.96, -0.1), parent=TB, ink=0, shadow=False)
CANL = lamp(TB, -0.25, 1.05, -0.1, 18, (1.0, 0.75, 0.4), 0.1)
CHR = grp('hchair', (-1.75, 0, 1.75), (0, 1.2, 0), HS)
obj('hchs', g_box(0.45, 0.05, 0.45), mat_toon('#6a4428'), (0, 0.45, 0), parent=CHR, ink=0.004)
obj('hchb', g_box(0.45, 0.5, 0.05), mat_toon('#6a4428'), (0, 0.72, -0.2), parent=CHR, ink=0.004)
for sx in (-0.2, 0.2):
    for sz in (-0.2, 0.2): obj('hchl', g_box(0.04, 0.45, 0.04), mat_toon('#5a3a22'), (sx, 0.22, sz), parent=CHR, ink=0.002, share='hchl')
AX = grp('haxe', (-2.99, 1.7, 1.4), (0, P2, 0.5), HS)
obj('haxeh', g_box(0.04, 0.8, 0.04), mat_toon('#8a6038'), (0, 0, 0), parent=AX, ink=0.003)
obj('haxeb', g_box(0.02, 0.18, 0.22), mat_toon('#a8acb0', 0.3, 0.6), (0, 0.35, 0.1), parent=AX, ink=0.003)
obj('hrug', g_cyl(1.0, 1.0, 0.012, 40), mat_tex('rug'), (0.3, 0.006, -0.3), parent=HS, ink=0)
obj('hclaw1', g_plane(0.6, 0.6), mat_tex('claws', alpha=True), (-0.5, CH - 0.01, -1.2), (P2, 0, 0.6), HS, ink=0, shadow=False)
obj('hclaw2', g_plane(0.5, 0.5), mat_tex('claws', alpha=True), (0.6, CH - 0.01, -0.4), (P2, 0, -0.4), HS, ink=0, shadow=False)
for x_, sc_ in ((-2.7, 1), (2.7, -1)):
    cw = obj('hweb', g_plane(0.62, 0.62), mat_tex('cobweb', alpha=True, unlit=True), (x_, CH - 0.32, -2.98), parent=HS, ink=0, shadow=False); cw.scale = (sc_, 1, 1)
# moonlight through the window
MOON = bpy.data.lights.new('moonspot', 'SPOT'); MOON.energy = 1300; MOON.color = (0.55, 0.68, 1.0); MOON.spot_size = math.radians(38); MOON.spot_blend = 0.25; MOON.shadow_soft_size = 0.05
_mo = bpy.data.objects.new('moonspot', MOON); S.collection.objects.link(_mo); _mo.parent = HS; _mo.location = (-0.15, 2.9, -4.4)
_mo.rotation_mode = 'QUATERNION'; _mo.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(Vector((-0.45, -2.9, 4.2)).normalized())
# outside (beyond the right wall): dark grass, pines, the lake glow
obj('hhfloor', g_plane(9, 10), mat_tex('grass', rep=(3, 3)), (7.6, 0.0, 0.5), (-P2, 0, 0), HS, ink=0)
for k, (x_, z_, h_) in enumerate(((5.5, -2.5, 4.0), (6.8, 1.0, 5.0), (5.0, 3.6, 3.6), (8.5, -1.0, 5.4), (8.0, 3.0, 4.4), (10.0, 1.5, 5.0))):
    T_ = grp('hpine', (x_, 0, z_), parent=HS)
    obj('hptr', g_cyl(0.1, 0.14, 1.0, 8), mat_toon('#1c120c'), (0, 0.5, 0), parent=T_, ink=0.004)
    for j in range(4): obj('hpcone', g_cone(1.1 - j * 0.22, h_ * 0.35, 9), mat_toon('#0c1a14', 0.9, 0.02), (0, 0.8 + j * h_ * 0.18, 0), parent=T_, ink=0.005)
obj('hhwin', g_plane(14, 6), mat_tex('lake', unlit=True), (12.5, 2.5, 0.5), (0, -P2, 0), HS, ink=0)
HOUSEL = [lamp(HS, -0.3, 1.8, -2.4, 55, (0.5, 0.6, 1.0), 1.0), lamp(HS, 0.5, 3.0, 1.5, 22, (0.55, 0.62, 1.0), 1.5), _mo,
          lamp(HS, 6.0, 3.0, 1.5, 60, (0.5, 0.6, 1.0), 2.0)]
# window glass: two hinged sashes that blow inward when the Wendigo crashes through
SASH = []; SGL = []
_gm = mat_fade('#33465e')
try: set_alpha(_gm, 0.07)
except Exception: pass
for hx, sg_ in ((-1.0, 1), (0.4, -1)):
    G = grp('hsash', (hx, 1.6, -2.99), parent=HS)
    obj('hsashf', beams([((0, -0.58, 0), (sg_ * 0.68, -0.58, 0)), ((0, 0.58, 0), (sg_ * 0.68, 0.58, 0)), ((sg_ * 0.68, -0.58, 0), (sg_ * 0.68, 0.58, 0)), ((sg_ * 0.34, -0.58, 0), (sg_ * 0.34, 0.58, 0))], 0.025), WF, parent=G, ink=0.003)
    SGL.append(obj('hsashg', g_plane(0.68, 1.16), _gm, (sg_ * 0.34, 0, 0), parent=G, ink=0, shadow=False)); SASH.append((G, sg_))
SHARDS = []
for k in range(18):
    bm = bmesh.new(); r_ = 0.05 + 0.05 * ((k * 37) % 5) / 5
    vs = [bm.verts.new((r_ * math.cos(a_), r_ * math.sin(a_), 0)) for a_ in (0.3 + k, 2.4 + k * 0.7, 4.4 + k * 0.3)]; bm.faces.new(vs)
    SHARDS.append(obj('fx_shard', bm, mat_toon('#bcd8f2', 0.1, 0.9, emit='#9fc4e8', emit_s=0.6), parent=HS, ink=0.002, shadow=False))
# frost + dead leaves pool (pours out of the Wendigo halves) and a cold light
POUR = []
LEAFM = [mat_toon(c, 0.9, 0.02) for c in ('#8a4a1a', '#a8661e', '#5a3a1a', '#b8862a')]
FRM = mat_toon('#e4f6ff', 0.3, 0.4, emit='#bfeaff', emit_s=1.6)
for k in range(60):
    if k % 2: o_ = obj('fx_leaf', g_plane(0.07, 0.045), LEAFM[k % 4], parent=ROOT, ink=0.002, shadow=False)
    else: o_ = obj('fx_frost', g_octa(0.025), FRM, parent=ROOT, ink=0, shadow=False)
    o_.hide_render = True; POUR.append(o_)
PRL = bpy.data.lights.new('prl', 'POINT'); PRL.color = (0.7, 0.9, 1.0); PRL.shadow_soft_size = 0.3; PRL.energy = 0
PRLO = bpy.data.objects.new('prl', PRL); S.collection.objects.link(PRLO); PRLO.parent = ROOT
# the hockey mask as a loose prop (in the Wendigo's claw / on the floor / in Jason's hand)
WMASK = grp('wmask', parent=ROOT)
obj('wmaskb', g_sphere(1.0, 20, 14), mat_toon('#ece6d6', 0.6, 0.1, emit='#ece6d6', emit_s=0.3), (0, 0, 0), parent=WMASK, ink=0.006, smooth=True).scale = (0.155, 0.195, 0.07)
for sx in (-1, 1): obj('wmaske', g_sphere(0.028, 10, 8), mat_toon('#0c080c'), (sx * 0.06, 0.03, 0.06), parent=WMASK, ink=0)
obj('wmaskr', g_cone(0.03, 0.04, 3), mat_toon('#c42228'), (0, 0.12, 0.065), (P2, 0, math.pi), WMASK, ink=0)
WMASK.hide_render = True
for c_ in WMASK.children: c_.hide_render = True
def _flyers(pool, c, t, seed, spd=2.2, g=4.5, out=(0, 0, 1)):
    for k, o_ in enumerate(pool):
        if t < 0 or t > 1.6: o_.hide_render = True; continue
        o_.hide_render = False; h = (k * 97 + seed) % 360; e = ((k * 53 + seed) % 70) - 20
        v = (spd * math.cos(math.radians(h)) * 0.6 + out[0] * spd, spd * math.sin(math.radians(e)) * 0.8 + 0.6, spd * math.sin(math.radians(h)) * 0.6 + out[2] * spd)
        y = c[1] + v[1] * t - 0.5 * g * t * t
        if y < 0.03: y = 0.03
        o_.location = (c[0] + v[0] * t, y, c[2] + v[2] * t); o_.rotation_euler = (t * (3 + k), t * (2 + k % 3), t * 5)
HBASE = {}
def anim_house(f):
    t = f / 30.0
    d_ = FXS.get('door', 0.0); DOOR.rotation_euler = (0, 0, math.radians(88 * min(1.0, d_)))   # kicked off its hinges: slams flat onto the floor
    HALLD_e = 0
    # wall break: the panel logs fly out into the yard (+x) and tumble; the hole frame appears
    wb2 = FXS.get('wallbreak', -1.0)
    HOLE.hide_render = wb2 < 0
    for k, o_ in enumerate(PANEL):
        if wb2 < 0: o_.location = (3.08, 0.2 + k * 0.4, 1.6); o_.rotation_euler = (P2, 0, 0); o_.hide_render = False; continue
        tt = min(wb2, 1.2); vx = 3.0 + 0.6 * k; vy = 1.2 + 0.4 * ((k * 3) % 4)
        y = 0.2 + k * 0.4 + vy * tt - 4.9 * tt * tt
        if y < 0.2: y = 0.2
        o_.location = (3.08 + vx * tt, y, 1.6 + (k - 2.5) * 0.35 * tt); o_.rotation_euler = (P2 + tt * (2 + k), tt * 3, tt * (1 + k % 2))
    _flyers(SPLINT, (3.05, 1.2, 1.6), wb2, 7, 2.4, 6.0, (1.0, 0, 0)) if wb2 >= 0 else [setattr(o_, 'hide_render', True) for o_ in SPLINT]
    # dark (silence beat)
    dk = FXS.get('dark', 0.0)
    if not HBASE: HBASE.update({id(L_): L_.data.energy for L_ in HOUSEL}); HBASE['clk'] = CLKL.energy
    for L_ in HOUSEL: L_.data.energy = HBASE[id(L_)] * (1 - 0.85 * dk)
    CLKL.energy = HBASE['clk'] * (1 - dk)
    bg.inputs[1].default_value = 0.25 * (1 - 0.9 * dk); sun.data.energy = 0.16 * (1 - 0.92 * dk); fill.data.energy = 170 * (1 - 0.95 * dk)
    # fire: flicker; a flare when the skull hits it
    fl = FXS.get('flare', 0.0)
    FIREL.data.energy = (140 + 40 * math.sin(f * 0.9) * math.sin(f * 0.37) + 900 * fl) * (1 - 0.6 * dk)
    for k, o_ in enumerate(FLAMES):
        s_ = 1.0 + 0.25 * math.sin(f * (0.7 + 0.13 * k) + k) + 1.6 * fl; o_.scale = (1 + 0.4 * fl, s_, 1 + 0.4 * fl)
    sp = FXS.get('sparks'); run_sparks(SPK, (120 + 1.75, 0.6, -2.4) if sp else (0, -9, 0), f, sp is not None, rad=0.9 * (sp or 0.5), size=0.035, sp=0.07)
    CANL.data.energy = 18 * (1 - 0.7 * dk)
    # window blast
    wb = FXS.get('wbreak', -1.0)
    for g_ in SGL: g_.hide_render = wb >= 0
    for k_, (G, sg_) in enumerate(SASH):
        th = 0.0
        if wb >= 0: th = math.radians(-82) * (1 - math.exp(-wb * 5.5) * math.cos(wb * (11 + 2 * k_)))
        G.rotation_euler = (0, sg_ * th, 0)
    for k_, c_ in enumerate(CURT):
        c_.rotation_euler = (math.radians(35 * math.exp(-wb * 1.2) * abs(math.sin(wb * 6 + k_)) if wb >= 0 else 0), 0, 0)
    if wb >= 0: _flyers(SHARDS, (-0.3, 1.6, -2.95), wb, 29, 2.4, 5.0, (0, 0, 0.9))
    else:
        for o_ in SHARDS: o_.hide_render = True
    _nc = bpy.data.objects.get('NOCEILh')
    if _nc: _nc.hide_render = False
    # frost + leaves pouring from the cut
    pr = FXS.get('pour')
    if pr:
        srcs = pr['pos']; amt = pr.get('amt', 1.0); n_ = int(len(POUR) * amt)
        for k, o_ in enumerate(POUR):
            if k >= n_: o_.hide_render = True; continue
            o_.hide_render = False; ph = ((f * 0.04 + k * 0.6180339) % 1.0); src = srcs[k % len(srcs)]
            sd = (k * 0.7548776) % 1.0
            o_.location = (src[0] + 0.35 * (sd - 0.5) * (0.3 + ph) + 0.06 * math.sin(f * 0.2 + k), max(0.02, src[1] - 1.3 * ph * ph + 0.1 * ph), src[2] + 0.35 * (((k * 0.5698) % 1.0) - 0.5) * (0.3 + ph))
            o_.rotation_euler = (f * 0.15 + k, k * 0.7, f * 0.11 + k); sc_ = 0.7 + 0.8 * ((k * 0.39) % 1.0); o_.scale = (sc_, sc_, sc_)
        PRLO.location = tuple(srcs[0]); PRL.energy = 70 * amt * (0.85 + 0.15 * math.sin(f * 1.3))
    else:
        PRL.energy = 0
        for o_ in POUR: o_.hide_render = True
ANIM['house'] = anim_house

