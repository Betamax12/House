# ================================================================== CAMP CRYSTAL LAKE AT NIGHT ('camp': x 240) ==================================================================
# Gravel path runs along z from +6 (near) to the shower block at z -11. Cabins: A (-4.6, z 1.5, door faces +x), B (-4.6, z -4), C (4.8, z -1.5, door faces -x).
# Sign at (2.4, z 4.6). Lake shore behind the shower block (z -18..), where 096 screams at (9, 0, -17).
SET_X['camp'] = 240; CG = grp('set_camp', (240, 0, 0)); SETS['camp'] = CG
SET_LOOK['camp'] = ('#0a1226', 0.35, 0.22, (0.55, 0.68, 1.0))
obj('cground', g_plane(60, 60), mat_tex('grass', rep=(14, 14)), (0, 0, -8), (-P2, 0, 0), CG, ink=0)
obj('cpath', g_plane(2.2, 20), mat_tex('gravel', rep=(1.5, 12)), (0, 0.006, -3.5), (-P2, 0, 0), CG, ink=0)
obj('cshore', g_plane(60, 4), mat_toon('#3a3428', 0.95, 0.0), (0, 0.004, -19.5), (-P2, 0, 0), CG, ink=0)
obj('cwater', g_plane(80, 40), mat_toon('#16284a', 0.08, 0.8, emit='#0e1c3a', emit_s=0.6), (0, -0.02, -41), (-P2, 0, 0), CG, ink=0)
obj('csky', g_plane(120, 40), mat_tex('nightsky', unlit=True), (0, 14, -60), parent=CG, ink=0)
obj('cmoon', g_sphere(2.6, 24, 16), mat_emit('#f2f4ff', 4.0), (-14, 22, -58), parent=CG, ink=0, shadow=False, smooth=True)
obj('cmoonr', g_plane(3.0, 18), mat_toon('#c9d6ff', 0.1, 0.5, emit='#a8b8ff', emit_s=1.4), (-14, 0.0, -32), (-P2, 0, 0), CG, ink=0, shadow=False)
LOGM = mat_tex('logs', rep=(1, 3)); ROOFM = mat_toon('#3a2a1e', 0.9, 0.05); WINM = mat_toon('#ffcf7a', 0.4, 0.1, emit='#ff9a3a', emit_s=1.2)
CDOORS = []
def _cabin(name, x, z, face):                         # face: +1 door on the +x side, -1 on the -x side
    C_ = grp(name, (x, 0, z), parent=CG)
    obj(name + 'w', g_box(3.0, 2.3, 3.6), LOGM, (0, 1.15, 0), parent=C_, ink=0.006)
    for s_ in (-1, 1):
        obj(name + 'r', g_box(2.0, 0.12, 4.0), ROOFM, (s_ * 0.8, 2.75, 0), (0, 0, -s_ * 0.62), C_, ink=0.006)
    obj(name + 'gab', g_box(0.12, 0.9, 3.4), LOGM, (0, 2.65, 0), parent=C_, ink=0.004)
    obj(name + 'chim', g_box(0.4, 1.2, 0.4), mat_tex('stone', rep=(0.5, 1)), (-face * 0.7, 3.0, -1.1), parent=C_, ink=0.005)
    obj(name + 'step', g_box(0.6, 0.18, 1.2), mat_toon('#5a3e26'), (face * 1.75, 0.09, 0.6), parent=C_, ink=0.004)
    obj(name + 'win', g_box(0.06, 0.6, 0.7), WINM if name != 'cabB' else mat_toon('#1a1e2a', 0.2, 0.5), (face * 1.51, 1.4, -0.9), parent=C_, ink=0.004)
    D_ = grp(name + 'door', (face * 1.52, 0, 0.15), parent=C_)
    obj(name + 'dp', g_box(0.07, 1.95, 0.9), mat_toon('#6a4426', 0.8, 0.05), (0, 0.98, face * 0.45), parent=D_, ink=0.005)
    obj(name + 'dk', g_sphere(0.04, 8, 6), mat_toon('#c9b070', 0.3, 0.6), (face * 0.06, 1.0, face * 0.8), parent=D_, ink=0.002)
    obj(name + 'dark', g_box(0.012, 1.93, 0.88), mat_emit('#0b0d12', 1.0), (face * 1.514, 0.98, 0.6), parent=C_, ink=0, shadow=False)
    lamp(C_, face * 1.9, 2.2, 0.6, 18 if name != 'cabB' else 0, (1.0, 0.75, 0.45), 0.2)
    CDOORS.append((D_, face))
    return C_
_cabin('cabA', -4.6, 1.5, 1); _cabin('cabB', -4.6, -4.0, 1); _cabin('cabC', 4.8, -1.5, -1)
# the shower block at the end of the path
SB = grp('cshowerb', (0, 0, -11.5), parent=CG)
obj('sbw', g_box(7.0, 3.2, 5.0), mat_tex('blocks', rep=(3, 1.5)), (0, 1.6, 0), parent=SB, ink=0.006)
obj('sbroof', g_box(7.4, 0.25, 5.4), mat_toon('#2a2c2e', 0.9, 0.05), (0, 3.3, 0), parent=SB, ink=0.006)
obj('sbdoor', g_box(1.0, 2.1, 0.06), mat_toon('#8a3a30', 0.7, 0.1), (0, 1.05, 2.52), parent=SB, ink=0.005)
obj('sbsign', g_box(1.6, 0.35, 0.05), mat_toon('#e8e4d0'), (0, 2.55, 2.53), parent=SB, ink=0.004)
for x_ in (-2.4, 2.4): obj('sbwin', g_box(0.9, 0.35, 0.05), mat_toon('#cfe8ff', 0.2, 0.3, emit='#9fd0ff', emit_s=1.3), (x_, 2.6, 2.53), parent=SB, ink=0.004, share='sbwin')
obj('sbbulb', g_sphere(0.09, 10, 8), mat_emit('#fff2c0', 6), (0, 2.95, 2.65), parent=SB, ink=0, shadow=False)
SBL = lamp(SB, 0, 2.7, 3.2, 90, (1.0, 0.85, 0.6), 0.3)
# camp sign on two posts
SIGN = grp('csign', (2.6, 0, 4.4), parent=CG); SIGN.rotation_euler = (0, math.radians(-25), 0)
for x_ in (-1.0, 1.0): obj('csp', g_cyl(0.08, 0.09, 2.2, 8), mat_toon('#4a3220'), (x_, 1.1, 0), parent=SIGN, ink=0.004, share='csp')
obj('csb', g_box(2.4, 0.8, 0.08), mat_toon('#5e3c22', 0.8, 0.05), (0, 1.75, 0.03), parent=SIGN, ink=0.005)
obj('csbt', g_plane(2.3, 0.72), mat_tex('campsign'), (0, 1.75, 0.075), parent=SIGN, ink=0)
# lamp posts along the path
for z_ in (2.5, -5.5):
    obj('clp', g_cyl(0.05, 0.06, 3.0, 8), mat_toon('#2a2a2a'), (-1.6, 1.5, z_), parent=CG, ink=0.004, share='clp')
    obj('clh', g_cone(0.22, 0.2, 10), mat_toon('#2a2a2a'), (-1.45, 3.0, z_), parent=CG, ink=0.003, share='clh')
    obj('clb', g_sphere(0.07, 8, 6), mat_emit('#fff0c0', 5), (-1.45, 2.9, z_), parent=CG, ink=0, shadow=False, share='clb')
    lamp(CG, -1.3, 2.7, z_, 60, (1.0, 0.82, 0.55), 0.25)
# canoe + fire pit ring
obj('ccanoe', g_rbox(0.7, 0.3, 3.4, 0.15, 3), mat_toon('#b8402e', 0.6, 0.1), (3.0, 0.15, -16.5), (0, 0.4, 0.15), CG, ink=0.005)
for k in range(8):
    a_ = k * math.tau / 8; obj('cfpit', g_sphere(0.16, 8, 6), mat_toon('#6a6a66'), (2.4 + 0.6 * math.cos(a_), 0.08, 2.0 + 0.6 * math.sin(a_)), parent=CG, ink=0.003, share='cfpit')
# pines (many, dark), framing the camp and the shore
PINEM = mat_toon('#0b1913', 0.9, 0.02); TRKM = mat_toon('#1c120c')
for k in range(46):
    h_ = 4.0 + ((k * 37) % 23) / 6.0
    a_ = k * 2.39996; r_ = 9.0 + (k % 9) * 1.6
    x_ = r_ * math.cos(a_); z_ = -6 + r_ * 0.8 * math.sin(a_)
    if abs(x_) < 2.0 and z_ > -14: x_ += 4.0 if x_ >= 0 else -4.0
    if z_ < -18.5: z_ = -18.5 + ((k * 13) % 5) * 0.3 - 1.0 if x_ < 6 or x_ > 12 else -16.0
    if math.hypot(x_ - 9.0, z_ + 17.0) < 5.5 or (x_ > 3 and z_ < -9 and z_ > -16): continue
    T_ = grp('cpine', (x_, 0, z_), parent=CG)
    obj('cptr', g_cyl(0.12, 0.16, 1.2, 8), TRKM, (0, 0.6, 0), parent=T_, ink=0.004, share='cptr')
    for j in range(4): obj('cpcone', g_cone(1.3 - j * 0.25, h_ * 0.35, 9), PINEM, (0, 1.0 + j * h_ * 0.18, 0), parent=T_, ink=0.005, share='cpc%d_%d' % (j, int(h_ * 2)))
MOONL = bpy.data.lights.new('cmoonl', 'SPOT'); MOONL.energy = 14000; MOONL.color = (0.55, 0.68, 1.0); MOONL.spot_size = math.radians(60); MOONL.spot_blend = 0.6; MOONL.shadow_soft_size = 0.3
_cm = bpy.data.objects.new('cmoonl', MOONL); S.collection.objects.link(_cm); _cm.parent = CG; _cm.location = (-8, 18, -8)
_cmt = bpy.data.objects.new('cmoont', None); S.collection.objects.link(_cmt); _cmt.parent = CG; _cmt.location = (0, 0, -4)
_c = _cm.constraints.new('TRACK_TO'); _c.target = _cmt; _c.track_axis = 'TRACK_NEGATIVE_Z'; _c.up_axis = 'UP_Y'
def anim_camp(f):
    od = FXS.get('cdoor', {})
    for k, (D_, face) in enumerate(CDOORS):
        D_.rotation_euler = (0, math.radians(face * 95 * od.get(str(k), 0.0)), 0)
    SBL.data.energy = 90 * (0.75 + 0.25 * math.sin(f * 0.9)) * (0.2 if (f * 11) % 83 < 3 else 1.0)
ANIM['camp'] = anim_camp
lamp(CG, 9.0, 3.0, -14.0, 120, (0.6, 0.7, 1.0), 1.5)
