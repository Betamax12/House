# ================================================================== THE WHEEL STAGE ('stage': two card wheels + the VS split) ==================================================================
SET_X['stage'] = 0; SG = grp('set_stage', (0, 0, 0)); SETS['stage'] = SG
SET_LOOK['stage'] = ('#0a0a18', 0.35, 0.25, (0.7, 0.7, 1.0))
obj('gfloor', g_plane(14, 10), mat_toon('#14142a', 0.35, 0.5), (0, 0.001, 0), (-P2, 0, 0), SG, ink=0)
obj('gfloorR', g_plane(7, 10), mat_toon('#3a0d18', 0.35, 0.5), (-3.5, 0.003, 0), (-P2, 0, 0), SG, ink=0)
obj('gfloorB', g_plane(7, 10), mat_toon('#0d1f3e', 0.35, 0.5), (3.5, 0.003, 0), (-P2, 0, 0), SG, ink=0)
obj('gwall', g_box(14, 7, 0.2), mat_toon('#0c0c1c', 0.6, 0.1), (0, 3.5, -4.2), parent=SG, ink=0)
obj('gsplit', g_box(0.05, 7, 0.05), mat_emit('#ffffff', 2.0), (0, 3.5, -4.08), (0, 0, -0.18), SG, ink=0)
WHEELS = {}
obj('gvsbg', g_plane(14, 7.2), mat_tex('vsbg', unlit=True), (0, 3.5, -4.06), parent=SG, ink=0, shadow=False)
VSC = {}
for key, x_, k_, gl in (('R', -1.05, 'jason', 'glowR'), ('B', 1.05, 'scp096', 'glowB')):
    G = grp('gvsc' + key, (x_, 3.0, -3.85), parent=SG)
    obj('gvsg', g_plane(2.0, 2.6), mat_tex(gl, alpha=True, unlit=True), (0, 0, -0.04), parent=G, ink=0, shadow=False)
    obj('gvsc', g_plane(1.2, 1.68), mat_tex('card_' + k_, unlit=True), (0, 0, 0), parent=G, ink=0.006, shadow=False)
    VSC[key] = G
obj('glblR', g_plane(1.3, 0.38), mat_tex('lbl_hunt', alpha=True, unlit=True), (-1.05, 4.15, -3.8), parent=SG, ink=0, shadow=False)
obj('glblB', g_plane(1.3, 0.38), mat_tex('lbl_save', alpha=True, unlit=True), (1.05, 4.15, -3.8), parent=SG, ink=0, shadow=False)
VSM = grp('gvsm', (0, 2.2, -3.7), parent=SG)
obj('gvsmp', g_plane(0.9, 0.9), mat_tex('vs', alpha=True, unlit=True), (0, 0, 0), parent=VSM, ink=0, shadow=False)
VSB = grp('gvs', (0, 1.25, 0.2), parent=SG)
obj('gvsp', g_plane(0.9, 0.9), mat_tex('vs', alpha=True, unlit=True), (0, 0, 0), parent=VSB, ink=0, shadow=False)
PLATF = []
for x_, col in ((-1.6, '#ff3b3b'), (1.6, '#3fa8ff')):
    obj('gplat', g_cyl(0.85, 0.9, 0.12, 40), mat_toon('#1a1a26', 0.3, 0.5), (x_, 0.06, -0.6), parent=SG, ink=0.006)
    PLATF.append(obj('gplring', g_torus(0.87, 0.03, 48, 6), mat_emit(col, 2.5), (x_, 0.12, -0.6), (P2, 0, 0), SG, ink=0))
STAGEL = [lamp(SG, -2.2, 2.6, 0.8, 260, (1.0, 0.25, 0.25), 0.6), lamp(SG, 2.2, 2.6, 0.8, 260, (0.25, 0.55, 1.0), 0.6), lamp(SG, 0, 4.5, 2.5, 60, (0.8, 0.8, 1.0), 2.0)]
def anim_stage(f):
    fill.data.energy = 350
    vi = FXS.get('vsin', 1.0)
    for key, G in VSC.items():
        sg_ = -1 if key == 'R' else 1; G.location.x = sg_ * (1.05 + 5.0 * (1 - vi)); G.rotation_euler = (0, 0, math.radians(sg_ * -4 + 1.5 * math.sin(f * 0.05 + sg_)))
        p_ = 1.0 + 0.03 * math.sin(f * 0.11 + sg_); G.scale = (p_, p_, p_)
    VSM.rotation_euler = (0, 0, math.radians(6 * math.sin(f * 0.13))); m_ = max(0.001, vi) * (1 + 0.06 * math.sin(f * 0.25)); VSM.scale = (m_, m_, m_)
    v = FXS.get('vs', 0.0); show(VSB, v > 0.01); show(VSM, v <= 0.01); VSB.scale = (max(0.001, v),) * 3; VSB.rotation_euler = (0, 0, math.radians(8 * math.sin(f * 0.2)))
ANIM['stage'] = anim_stage

# ================================================================== THE REEL PICKER ('reel': two giant card wheels seen edge-on, top hunts / bottom saves) ==================================================================
SET_X['reel'] = -120; RG = grp('set_reel', (-120, 3.2, 0)); SETS['reel'] = RG
SET_LOOK['reel'] = ('#05060c', 0.2, 0.0, (0.7, 0.7, 1.0))
obj('rbg', g_plane(7.6, 13.5), mat_tex('reelbg', unlit=True), (0, 0, -2.2), parent=RG, ink=0, shadow=False)
RR, RN = 6.0, 36; RDA = 360.0 / RN
REELS = {}
def reel(key, cy, sgn, col, kinds):
    W = grp('rwh' + key, (0, cy, 0), parent=RG); D_ = grp('rwd' + key, (0, 0, 0), parent=W)
    obj('rband', g_torus(RR, 0.72, 160, 10), mat_toon('#0b0b14', 0.5, 0.2), (0, 0, -0.12), (0, 0, 0), W, ink=0, shadow=False).scale = (1, 1, 0.08)
    for rr_ in (RR - 0.74, RR + 0.74): obj('rrim', g_torus(rr_, 0.035, 200, 6), mat_emit(col, 3.0), (0, 0, -0.02), parent=W, ink=0, shadow=False)
    for i in range(RN * 2):   # rim studs, turn with the wheel
        a = math.radians(i * RDA / 2); r_ = RR + 0.74 * sgn
        obj('rstud', g_sphere(0.04, 8, 6), mat_emit('#fff1c4', 4.0), (r_ * math.cos(a), r_ * math.sin(a), 0.02), parent=D_, ink=0, share='rstud' + key, shadow=False)
    cards = []
    for i in range(RN):
        a = math.radians(-sgn * 90 + i * RDA); k = kinds[i % len(kinds)]
        c = grp('rc' + key, (RR * math.cos(a), RR * math.sin(a), 0.0), (0, 0, a + sgn * math.pi / 2), D_)
        pl = [obj('rcp', g_plane(0.86, 1.2), mat_tex('card_' + k + sfx, unlit=True), (0, 0, 0), parent=c, ink=0.004 if not sfx else 0, shadow=False) for sfx in ('', '_b1', '_b2')]
        cards.append((c, pl, i))
    G = grp('rglow' + key, (0, cy - sgn * RR, 0.01), parent=RG)
    obj('rglw', g_plane(1.45, 1.8), mat_tex('glowR' if key == 'T' else 'glowB', alpha=True, unlit=True), (0, 0, -0.03), parent=G, ink=0, shadow=False)
    REELS[key] = {'d': D_, 'cards': cards, 'glow': G}
reel('T', 1.32 + RR, 1, '#ff3b3b', ['jason', 'rake', 'slender', 'scp173', 'momo', 'hatman'])
reel('B', -1.32 - RR, -1, '#3fa8ff', ['scp096', 'jeff', 'eyeless', 'ljack', 'toby', 'smiledog'])
obj('rlblT', g_plane(2.2, 0.65), mat_tex('lbl_hunt', alpha=True, unlit=True), (0, 2.62, 0.05), parent=RG, ink=0, shadow=False)
obj('rlblB', g_plane(2.2, 0.65), mat_tex('lbl_save', alpha=True, unlit=True), (0, -2.62, 0.05), parent=RG, ink=0, shadow=False)
RPT = []
for y_, rx, col in ((0.6, 0, '#ff3b3b'), (-0.6, math.pi, '#3fa8ff')):   # pointer triangles in the gap
    P_ = grp('rptr', (0, y_, 0.1), parent=RG)
    obj('rptrc', g_cone(0.13, 0.22, 3), mat_emit(col, 3.5), (0, 0, 0), (rx, 0, 0), P_, ink=0.003, shadow=False); RPT.append(P_)
REELL = [lamp(RG, 0, 0, 3.0, 120, (0.9, 0.9, 1.0), 2.0)]
def anim_reel(f):
    fill.data.energy = 0
    for key, R_ in REELS.items():
        ang = FXS.get('reel' + key, 0.0); spd = abs(FXS.get('reel' + key + 'v', 0.0))
        R_['d'].rotation_euler = (0, 0, math.radians(ang))
        lv = 2 if spd > 4.0 else 1 if spd > 1.0 else 0
        win = FXS.get('rwin' + key, 0.0); idx = int(round(-ang / RDA)) % RN
        for c, pl, i in R_['cards']:
            for j, o_ in enumerate(pl): o_.hide_render = j != lv
            on = win > 0 and i == idx; s_ = 1.0 + 0.32 * win * on; c.scale = (s_, s_, s_); c.location.z = 0.25 * win * on
        g = R_['glow']; show(g, win > 0.01); sw = max(0.001, win * (1 + 0.05 * math.sin(f * 0.3))); g.scale = (sw, sw, sw)
    for k_, P_ in enumerate(RPT): tk = FXS.get('reel' + 'TB'[k_] + 'v', 0.0); P_.rotation_euler = (0, 0, math.radians(min(25, abs(tk) * 6) * math.sin(f * 1.7)))
ANIM['reel'] = anim_reel

