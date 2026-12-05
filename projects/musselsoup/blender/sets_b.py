
# ================================================================== THE MICRO STAGE (inside the red bay) ==================================================================
SET_X['micro'] = 240; MC = grp('set_micro', (240, 0, 0)); SETS['micro'] = MC
SET_LOOK['micro'] = ('#6ab0d0', 0.9, 1.6, (0.9, 0.97, 1.0))
obj('mbg', g_plane(40, 14), mat_tex('deepsea', unlit=True), (8, 5.5, -6.5), parent=MC, ink=0, shadow=False)
obj('msand', g_plane(44, 14), mat_tex('sand', rep=(16, 6)), (8, 0, -0.5), (-P2, 0, 0), MC, ink=0)
for k in range(10):
    o = obj('mrock', g_sphere(1.0, 12, 8), mat_toon(['#7a7f86', '#5a6470'][k % 2]), (-2 + k * 2.2, 0.05, -4.2 + (k % 3) * 0.4), (k, 0, 0), MC, ink=0.005, smooth=True, share='mrock%d' % (k % 2)); o.scale = (0.6, 0.35 + 0.1 * (k % 3), 0.45)
WEEDS = []
for k in range(14):
    x_ = -2.5 + k * 1.55 + 0.3 * math.sin(k * 3); z_ = -3.6 + 0.5 * math.sin(k * 1.7); h_ = 1.2 + 0.6 * ((k * 7) % 3)
    wg = grp('weed', (x_, 0, z_), parent=MC)
    obj('wd', g_tube([(0, 0, 0), (0.08, h_ * 0.35, 0), (-0.06, h_ * 0.7, 0), (0.05, h_, 0)], 0.035, 6), mat_toon(['#3f8a3e', '#5fae52', '#2f7a5a'][k % 3]), parent=wg, ink=0.003, share='wd%d' % (k % 3))
    WEEDS.append(wg)
BUBS = [obj('mbub', g_sphere(1.0, 10, 8), mat_toon('#d8f4ff', 0.1, 0.8), parent=MC, ink=0.002, smooth=True, share='mbub') for _ in range(22)]
# station A: the algae making saxitoxin
SPIKE = mat_toon('#c0392b', 0.4, 0.3, '#ff5a3a', 0.25)
ALGAE = []
for k in range(14):
    ag = grp('alga', parent=MC)
    obj('ab', g_sphere(0.1, 14, 10), SPIKE, parent=ag, ink=0.004, smooth=True, share='ab')
    for j in range(8):
        th = j * 0.785; obj('as', g_cone(0.025, 0.07, 6), SPIKE, (math.cos(th) * 0.1, math.sin(th) * 0.1, 0), (0, 0, th - P2), ag, ink=0.002, share='as')
    obj('ae', g_sphere(0.022, 8, 6), mat_toon('#ffffff'), (0.03, 0.03, 0.09), parent=ag, ink=0.002, share='ae'); obj('ap', g_sphere(0.011, 6, 4), mat_toon('#1a1418'), (0.035, 0.03, 0.11), parent=ag, ink=0, share='ap')
    ALGAE.append(ag)
TOXM = mat_toon('#ff2a1a', 0.3, 0.3, '#ff2a1a', 0.8)
TOX = [obj('tox', g_sphere(0.022, 8, 6), TOXM, parent=MC, ink=0.002, smooth=True, share='tox') for _ in range(34)]
SAXI = sign(MC, 'saxi', 'saxi', 1.4, 0.35, (0.2, 2.45, -2.9))
# station B: one red drop vs a wall of cyanide bottles
obj('pedB', g_cyl(0.2, 0.24, 0.9, 20), mat_toon('#f6f1e6'), (3.0, 0.45, -1.9), parent=MC, ink=0.005)
DROP = grp('drop', (3.0, 1.0, -1.9), parent=MC)
obj('dps', g_sphere(0.07, 16, 12), mat_toon('#e8231a', 0.15, 0.8, '#ff3a2a', 0.4), (0, 0.07, 0), parent=DROP, ink=0.004, smooth=True)
obj('dpc', g_cone(0.066, 0.1, 16), mat_toon('#e8231a', 0.15, 0.8, '#ff3a2a', 0.4), (0, 0.17, 0), parent=DROP, ink=0.004)
for r_ in range(4):
    obj('bshelf', g_box(3.2, 0.05, 0.35), mat_toon('#b07a45'), (3.6, 0.35 + r_ * 0.48, -3.15), parent=MC, ink=0.004, share='bshelf')
    for c_ in range(11):
        obj('cyb', lathe([(0.0, 0.0), (0.07, 0.0), (0.07, 0.2), (0.03, 0.26), (0.03, 0.32), (0.0, 0.32)], 12), mat_toon('#6a3a8a', 0.2, 0.6), (2.15 + c_ * 0.29, 0.38 + r_ * 0.48, -3.12), parent=MC, ink=0.003, smooth=True, share='cyb')
        obj('cyl_', g_plane(0.11, 0.11), mat_tex('cyan', unlit=True), (2.15 + c_ * 0.29, 0.48 + r_ * 0.48, -3.045), parent=MC, ink=0, share='cyl_')
X1000 = sign(MC, 'x1000', 'x1000', 0.9, 0.45, (3.0, 1.75, -2.2), frame='#d23a32')
# station C: the deadly dose vs one grain of rice
obj('tblC', g_box(1.1, 0.05, 0.7), mat_toon('#a06a3a'), (6.0, 0.8, -2.0), parent=MC, ink=0.005)
for sx in (-1, 1):
    for sz in (-1, 1): obj('tlC', g_box(0.05, 0.8, 0.05), mat_toon('#7a5030'), (6.0 + sx * 0.48, 0.4, -2.0 + sz * 0.3), parent=MC, ink=0.003, share='tlC')
obj('scale', g_rbox(0.5, 0.12, 0.4, 0.03, 2), mat_toon('#f6f1e6'), (6.0, 0.89, -2.0), parent=MC, ink=0.004)
obj('sdial', g_circle(0.08, 24), mat_tex('dial', unlit=True), (6.0, 0.89, -1.79), parent=MC, ink=0)
obj('splate', g_cyl(0.18, 0.18, 0.015, 24), mat_toon('#c3cad3', 0.2, 0.8), (6.0, 0.96, -2.0), parent=MC, ink=0.003)
RICE = obj('rice', g_sphere(1.0, 12, 8), mat_toon('#fbf8ef'), (5.95, 0.985, -1.98), (0, 0.4, 0), MC, ink=0.003, smooth=True); RICE.scale = (0.05, 0.018, 0.02)
DOSE = obj('dose', g_sphere(0.008, 8, 6), TOXM, (6.06, 0.975, -1.96), parent=MC, ink=0.001)
LENS = grp('lens', (6.0, 1.2, -1.9), (0.5, 0, 0), MC)
obj('lr', g_torus(0.13, 0.015, 28, 6), mat_toon('#2b2a33'), parent=LENS, ink=0.003)
gm = mat_fade('#cfefff'); set_alpha(gm, 0.25); obj('lg', g_circle(0.125, 28), gm, parent=LENS, ink=0, shadow=False)
RICES = sign(MC, 'ricesign', 'ricesign', 1.1, 0.4, (6.0, 1.8, -2.6), frame='#1c2a55')
# station D: the giant mussel that filters 50 L a day and feels nothing
MUS = grp('bigmussel', (9.5, 0.3, -2.6), parent=MC)
SHM = mat_toon('#23264a', 0.25, 0.6)
obj('shb', g_sphere(1.0, 24, 14), SHM, (0, 0, 0), parent=MUS, ink=0.012, smooth=True).scale = (0.8, 0.22, 0.45)
SHT = grp('shtop', (-0.7, 0.05, 0), parent=MUS)
obj('sht', g_sphere(1.0, 24, 14), SHM, (0.7, 0.0, 0), parent=SHT, ink=0.012, smooth=True).scale = (0.8, 0.22, 0.45)
obj('flesh', g_sphere(1.0, 20, 12), mat_toon('#f2a05a'), (0.05, 0.08, 0), parent=MUS, ink=0.006, smooth=True).scale = (0.62, 0.12, 0.34)
EYES = []
for s_ in (-1, 1):
    e = grp('meye', (0.75 + 0.05, 0.18, s_ * 0.12), parent=SHT)
    obj('mew', g_sphere(0.075, 14, 10), mat_toon('#ffffff'), parent=e, ink=0.005, smooth=True, share='mew')
    obj('mep', g_sphere(0.035, 10, 8), mat_toon('#1a1418'), (0.05, 0.0, 0.0), parent=e, ink=0, share='mep')
    lid = obj('mel', g_sphere(0.078, 14, 10), mat_toon('#23264a'), (0, 0.04, 0), parent=e, ink=0.003, smooth=True, share='mel'); lid.scale = (1, 0.1, 1)
    EYES.append((e, lid))
INSIDE = [obj('mtox', g_sphere(0.022, 8, 6), TOXM, (9.5 + 0.4 * math.cos(k * 0.7) * (0.3 + 0.7 * ((k * 3) % 5) / 5), 0.45, -2.6 + 0.22 * math.sin(k * 0.7)), parent=MC, ink=0.002, share='tox') for k in range(20)]
FLOW = [obj('flow', g_sphere(1.0, 10, 8), mat_toon('#a8e0ff', 0.1, 0.7), parent=MC, ink=0.002, smooth=True, share='mbub') for _ in range(24)]
JUGS = []
for k in range(10):
    jg = grp('jug', (10.7 + (k % 5) * 0.24, 0, -1.95 - (k // 5) * 0.3), parent=MC)
    obj('jb', g_rbox(0.18, 0.32, 0.18, 0.04, 2), mat_toon('#7cc8ee', 0.15, 0.6), (0, 0.16, 0), parent=jg, ink=0.004, share='jb')
    obj('jc', g_cyl(0.035, 0.035, 0.05, 10), mat_toon('#2f5aa0'), (0, 0.35, 0), parent=jg, ink=0.002, share='jc')
    obj('jl', g_plane(0.15, 0.15), mat_tex('jug', unlit=True), (0, 0.17, 0.092), parent=jg, ink=0, share='jl')
    JUGS.append(jg)
FILT = sign(MC, 'filter', 'filter', 1.3, 0.36, (9.7, 2.15, -3.2))
FINE = sign(MC, 'noeffect', 'noeffect', 0.8, 0.35, (10.4, 1.45, -2.9), frame='#2f9a4a')
NOTES = [obj('note', g_torus(0.03, 0.01, 12, 4), mat_toon('#f6f1e6'), parent=MC, ink=0.002, share='note') for _ in range(3)]
# station E: the glass pot: boiling only moves half the poison into the broth
obj('stand', g_rbox(0.8, 0.5, 0.6, 0.03, 2), mat_toon('#2b2a33', 0.4, 0.4), (13.0, 0.25, -2.2), parent=MC, ink=0.005)
GFL = [obj('gfl', g_cone(0.04, 0.12, 8), mat_emit('#ff9a3a', 4), (13.0 + math.cos(k * 1.05) * 0.16, 0.56, -2.2 + math.sin(k * 1.05) * 0.16), parent=MC, ink=0, share='gfl', shadow=False) for k in range(6)]
glm = mat_fade('#d8f4ff'); set_alpha(glm, 0.3)
obj('glass', lathe([(0.3, 0.0), (0.3, 0.45), (0.31, 0.46)], 28, caps=False), glm, (13.0, 0.55, -2.2), parent=MC, ink=0.004, smooth=True, shadow=False)
obj('gbot', g_circle(0.3, 28), glm, (13.0, 0.552, -2.2), (-P2, 0, 0), MC, ink=0, shadow=False)
obj('gbroth', g_cyl(0.285, 0.285, 0.26, 28), mat_toon('#e8963e', 0.3, 0.3, '#e8963e', 0.15), (13.0, 0.69, -2.2), parent=MC, ink=0.002)
GMUS = []
for k in range(6):
    a_ = k * 1.05; o = obj('gm', g_sphere(1.0, 10, 8), SHM, (13.0 + math.cos(a_) * 0.15, 0.62, -2.2 + math.sin(a_) * 0.15), (0, a_, 0.5), MC, ink=0.003, smooth=True, share='gm'); o.scale = (0.08, 0.035, 0.045); GMUS.append(o)
GTOX = [obj('gtox', g_sphere(0.018, 8, 6), TOXM, parent=MC, ink=0.002, share='gtox') for _ in range(24)]
HALF = sign(MC, 'half', 'half', 1.1, 0.38, (13.0, 1.7, -2.6), frame='#d23a32')
# station F: the analogy: wring a dirty sponge, then drink the bucket
FBK = bucket3d(MC, (16.75, 0, -1.55), 'fbk')
obj('fwater', g_circle(0.15, 20), mat_toon('#7a5a3a', 0.3, 0.4), (0, 0.24, 0), (-P2, 0, 0), FBK['g'], ink=0)
show(FBK['heap'], False)
SPONGE = obj('sponge', g_rbox(0.2, 0.1, 0.13, 0.03, 2), mat_toon('#e8c040'), (16.6, 1.05, -1.6), parent=MC, ink=0.004)
DRIPS = [obj('drip', g_sphere(0.02, 8, 6), mat_toon('#7a5a3a'), parent=MC, ink=0.002, share='drip') for _ in range(6)]
lamp(MC, 8, 4.0, 0.5, energy=300, col=(0.85, 0.95, 1.0), r=3.0)

def anim_micro(f):
    for k, w in enumerate(WEEDS): w.rotation_euler = (0.08 * math.sin(f * 0.05 + k), 0, 0.1 * math.sin(f * 0.04 + k * 1.3))
    for k, b in enumerate(BUBS):
        ph = ((f * 0.008) + k / 22) % 1.0; b.location = (-2 + (k * 1.37) % 20, 0.1 + 4.5 * ph, -3.0 + 0.4 * math.sin(k)); s_ = 0.02 + 0.02 * (k % 3); b.scale = (s_, s_, s_)
    al = FXS.get('algae', 1)
    for k, ag in enumerate(ALGAE):
        a_ = f * 0.02 + k * 0.449; r_ = 0.5 + 0.9 * ((k * 5) % 7) / 7
        ag.location = (math.cos(a_) * r_ * 1.2 + 0.1, 1.45 + math.sin(a_ * 1.3) * 0.5, -2.6 + math.sin(a_) * r_ * 0.5); s_ = max(0.01, M_back(clamp(al * 1.3 - k * 0.02))); ag.scale = (s_, s_, s_)
        ag.rotation_euler = (f * 0.03 + k, f * 0.02, 0)
    tx = FXS.get('tox', 1)
    for k, t in enumerate(TOX):
        ph = ((f * 0.012) + k / 34) % 1.0; a_ = k * 0.6; t.hide_render = k / 34 > tx
        t.location = (math.cos(a_) * (0.3 + 1.3 * ph) + 0.1, 1.5 - 0.9 * ph + 0.2 * math.sin(k), -2.6 + math.sin(a_) * 0.6 * ph)
    pop(SAXI, M_back(clamp(tx * 1.2)))
    pop(X1000, FXS.get('x1000', 0)); DROP.rotation_euler = (0, f * 0.03, 0); DROP.location = (3.0, 1.0 + 0.03 * math.sin(f * 0.1), -1.9)
    pop(RICES, FXS.get('rice', 0)); LENS.location = (6.0 + 0.04 * math.sin(f * 0.05), 1.2 + 0.02 * math.sin(f * 0.07), -1.9)
    chill = FXS.get('chill', 0)
    SHT.rotation_euler = (0, 0, 0.45 + 0.06 * math.sin(f * 0.08) - 0.1 * chill)
    for e, lid in EYES: lid.scale = (1, 0.1 + 0.55 * chill, 1); e.rotation_euler = (0, 0.3 * math.sin(f * 0.05), 0)
    fl = FXS.get('flow', 0)
    for k, o in enumerate(FLOW):
        if not fl: o.hide_render = True; continue
        ph = ((f * 0.025) + k / 24) % 1.0; o.hide_render = False
        o.location = (lerp(7.6, 9.2, ph), 1.0 - 0.5 * ph + 0.1 * math.sin(k * 2.1 + f * 0.1), -2.3 + 0.2 * math.sin(k * 1.3)); s_ = 0.025 + 0.01 * (k % 3); o.scale = (s_, s_, s_)
    ins = FXS.get('inside', 0)
    for k, o in enumerate(INSIDE): o.hide_render = k / 20 >= ins; o.location.y = 0.45 + 0.02 * math.sin(f * 0.2 + k)
    nj = FXS.get('jugs', 0)
    for k, j in enumerate(JUGS): s_ = 1.0 if k < nj else 0.001; j.scale = (s_, s_, s_)
    pop(FILT, M_back(clamp(nj / 3))); pop(FINE, M_back(clamp(chill * 2)) if chill else 0)
    for k, nt in enumerate(NOTES):
        if not chill: nt.hide_render = True; continue
        ph = ((f * 0.03) + k / 3) % 1.0; nt.hide_render = False; nt.location = (10.3 + 0.3 * ph, 0.7 + 0.6 * ph, -2.5 + 0.1 * math.sin(f * 0.2 + k)); s_ = 1 - ph; nt.scale = (s_, s_, s_)
    for k, g_ in enumerate(GFL): s_ = 0.8 + 0.4 * abs(math.sin(f * 0.5 + k)); g_.scale = (1, s_, 1)
    le = FXS.get('leach', 0)
    for k, t in enumerate(GTOX):
        a_ = k * 0.9; m0 = GMUS[k % 6].location; moving = k % 2 == 0
        u = le if moving else 0; tgt = (13.0 + math.cos(a_ * 1.7) * 0.22, 0.76 + 0.05 * math.sin(k), -2.2 + math.sin(a_ * 1.7) * 0.22)
        t.location = (lerp(m0.x + 0.02 * math.cos(a_), tgt[0], u), lerp(m0.y + 0.02, tgt[1], u) + 0.01 * math.sin(f * 0.3 + k), lerp(m0.z + 0.02 * math.sin(a_), tgt[2], u))
    pop(HALF, M_back(clamp(le * 2 - 0.6)))
    sq = FXS.get('squeeze', 0); dr = FXS.get('drink', 0)
    squash = 1 - 0.55 * abs(math.sin(sq * math.pi * 3)) if 0 < sq < 1 else 1
    SPONGE.hide_render = dr > 0; SPONGE.location = (16.6, 1.05, -1.6); SPONGE.scale = (1.0 + 0.3 * (1 - squash), squash, 1.0)
    for k, d in enumerate(DRIPS):
        if not (0 < sq < 1) or dr > 0: d.hide_render = True; continue
        ph = ((f * 0.07) + k / 6) % 1.0; d.hide_render = False; d.location = (16.65 + 0.04 * math.sin(k * 2), 1.0 - 0.75 * ph, -1.57)
    FBK['g'].location = (lerp(16.75, 16.45, dr), lerp(0, 1.12, dr), lerp(-1.55, -1.55, dr)); FBK['g'].rotation_euler = (0, 0, lerp(0, 1.1, dr))
ANIM['micro'] = anim_micro

# ================================================================== THE HANGAR (1960, a spy plane) ==================================================================
SET_X['hangar'] = 360; HG = grp('set_hangar', (360, 0, 0)); SETS['hangar'] = HG
SET_LOOK['hangar'] = ('#1a2050', 0.45, 0.6, (0.75, 0.82, 1.0))
obj('tarm', g_plane(40, 24), mat_tex('tarmac', rep=(8, 5)), (0, 0, -4), (-P2, 0, 0), HG, ink=0)
obj('hgsky', g_plane(80, 30), mat_tex('starsky', unlit=True), (0, 10, -24), parent=HG, ink=0, shadow=False)
obj('hgwall', g_plane(18, 6), mat_tex('hwallm', rep=(10, 1)), (0, 3.0, -9.0), parent=HG, ink=0)
obj('hgroof', g_box(18.5, 0.4, 1.0), mat_toon('#3a4450'), (0, 6.1, -8.8), parent=HG, ink=0.006)
sign(HG, 'topsecret', 'topsecret', 3.0, 0.98, (-2.5, 4.2, -8.95), frame='#d23a32')
sign(HG, 'y1960', 'y1960', 1.2, 0.48, (2.6, 4.4, -8.95), frame='#e5c158')
PL = grp('plane', (0.8, 0, -4.6), parent=HG); PB = mat_toon('#1d1f26', 0.25, 0.55)
obj('fus', lathe([(0.0, 0.0), (0.18, 0.35), (0.32, 1.2), (0.34, 3.2), (0.28, 4.4), (0.12, 5.2), (0.0, 5.4)], 20), PB, (-2.6, 1.15, 0), (0, 0, -P2), PL, ink=0.01, smooth=True)
obj('cockpit', g_sphere(1.0, 16, 10), mat_toon('#9fd6f5', 0.08, 0.7, '#9fd6f5', 0.25), (-1.4, 1.45, 0), parent=PL, ink=0.005, smooth=True).scale = (0.6, 0.22, 0.24)
for s_ in (-1, 1): obj('wing', g_rbox(1.0, 0.08, 6.0, 0.03, 2, 0.6, 1.0), PB, (0.2, 1.1, s_ * 3.0), (0, s_ * 0.06, 0), PL, ink=0.008, share='wing')
obj('fin', g_rbox(0.8, 1.0, 0.06, 0.03, 2, 0.5, 1.0), PB, (2.4, 1.75, 0), parent=PL, ink=0.006)
for s_ in (-1, 1): obj('tail', g_rbox(0.6, 0.05, 1.4, 0.02, 2), PB, (2.5, 1.2, s_ * 0.7), parent=PL, ink=0.005, share='tail')
for x_ in (-1.6, 0.6): obj('gear', g_cyl(0.16, 0.16, 0.12, 14), mat_toon('#2b2a33'), (x_, 0.16, 0), (P2, 0, 0), PL, ink=0.004, share='gear')
for x_ in (-1.6, 0.6): obj('strut', g_cyl(0.03, 0.03, 0.8, 6), mat_toon('#6a7480'), (x_, 0.6, 0), parent=PL, ink=0.002, share='strut')
for (x_, z_) in ((-4.2, -2.0), (-3.6, -2.6), (4.6, -1.8)):
    obj('drum', g_cyl(0.28, 0.28, 0.85, 16), mat_toon('#2f5a3a'), (x_, 0.42, z_), parent=HG, ink=0.005, share='drum')
obj('hcrate', g_rbox(0.9, 0.7, 0.9, 0.02, 2), mat_toon('#6a7a4a'), (3.6, 0.35, -2.8), (0, 0.4, 0), HG, ink=0.005)
obj('ladder', beams([((2.0, 0, -3.6), (2.0, 2.0, -4.2)), ((2.4, 0, -3.6), (2.4, 2.0, -4.2))] + [((2.0, 0.3 + k * 0.33, -3.7 - k * 0.1), (2.4, 0.3 + k * 0.33, -3.7 - k * 0.1)) for k in range(5)], 0.025), mat_toon('#c3cad3'), parent=HG, ink=0.003)
make_car(HG, '#4a5a3a', '#4a5a3a', (-5.5, 0, -4.5), 0.5)
BEAMS_ = []
for k, x_ in enumerate((-5.0, 5.5)):
    bg_ = grp('search', (x_, 0.4, -6.5), parent=HG)
    obj('slb', g_cyl(0.3, 0.35, 0.5, 16), mat_toon('#3a4450'), (0, 0.25, 0), parent=bg_, ink=0.004, share='slb')
    m_ = mat_fade('#fff6c8', emit=True); set_alpha(m_, 0.12)
    cone = obj('beam', g_cone(1.4, 14.0, 20, True), m_, (0, 7.0, 0), (math.pi, 0, 0), bg_, ink=0, shadow=False)
    BEAMS_.append(bg_)
COIN = grp('bigcoin', parent=HG)
cm = [mat_toon('#d4d9df', 0.2, 0.8), mat_tex('coin', rough=0.2)]
co = obj('cface', g_cyl(0.09, 0.09, 0.012, 28), cm, (0, 0, 0), (P2, 0, 0), COIN, ink=0.004)
for p_ in co.data.polygons: p_.material_index = 1 if abs(p_.normal.y) > 0.9 else 0
PIN = obj('pin', g_cyl(0.004, 0.004, 0.16, 6), mat_toon('#eef3f8', 0.1, 0.95), (0, 0.09, 0), parent=COIN, ink=0.001)
GLINT = obj('glint', g_octa(1.0), mat_emit('#fff6c8', 6), (0, 0.17, 0), parent=COIN, ink=0, shadow=False)
lamp(HG, -0.5, 2.6, 0.6, energy=160, col=(0.8, 0.85, 1.0), r=1.5); lamp(HG, 1.0, 3.0, -3.0, energy=220, col=(1.0, 0.9, 0.7), r=2.0)

def anim_hangar(f):
    for k, b in enumerate(BEAMS_): b.rotation_euler = (0.5 * math.sin(f * 0.02 + k * 2) - 0.2, 0, 0.4 * math.sin(f * 0.015 + k))
    u = FXS.get('coin', 0); pin = FXS.get('pin', 0)
    hand = (-0.12, 1.38, -1.15)
    if u <= 0: COIN.location = hand; COIN.rotation_euler = (0, 0, 0.3)
    else:
        COIN.location = (hand[0], hand[1] + 0.75 * math.sin(math.pi * min(u, 1.0)), hand[2] + 0.05); COIN.rotation_euler = (u * 18.0 if u < 1 else 0, 0.2, 0.3)
    PIN.scale = (1, max(0.01, pin), 1); PIN.location = (0, 0.09 * max(0.01, pin), 0)
    GLINT.hide_render = pin < 0.5; s_ = 0.02 + 0.015 * abs(math.sin(f * 0.6)); GLINT.scale = (s_, s_, s_); GLINT.rotation_euler = (0, f * 0.1, f * 0.07)
ANIM['hangar'] = anim_hangar

# ================================================================== THE HOSPITAL (a machine breathes for him) ==================================================================
SET_X['hospital'] = 480; HS = grp('set_hospital', (480, 0, 0)); SETS['hospital'] = HS
SET_LOOK['hospital'] = ('#eaf6f2', 0.75, 1.3, (0.95, 1.0, 1.0))
HR_ = grp('hroom', (0, 0, -1.0), parent=HS)
room(HR_, 7.0, 6.0, 2.8, mat_tex('hwall', rep=(3, 1)), mat_tex('hfloor', rep=(8, 6)), '#f2f6f4', '#7ac0a8')
obj('hpanel', g_box(1.4, 0.04, 0.5), mat_emit('#f6fbff', 2.0), (0.2, 2.78, -2.6), parent=HS, ink=0, shadow=False)
# bed (raised back), blanket, pillow, chart
obj('bframe', g_rbox(2.1, 0.2, 1.0, 0.03, 2), mat_toon('#c3cad3', 0.3, 0.6), (0.2, 0.35, -3.0), parent=HS, ink=0.006)
for sx in (-1, 1):
    for sz in (-1, 1): obj('bleg', g_cyl(0.03, 0.03, 0.3, 8), mat_toon('#8a929b'), (0.2 + sx * 0.95, 0.15, -3.0 + sz * 0.42), parent=HS, ink=0.002, share='bleg')
obj('mattr', g_rbox(2.0, 0.16, 0.95, 0.05, 3), mat_toon('#f6f8f8'), (0.2, 0.53, -3.0), parent=HS, ink=0.005)
obj('backr', g_rbox(0.12, 0.75, 0.9, 0.05, 2), mat_toon('#f6f8f8'), (-0.55, 0.95, -3.05), (0, 0, 0.35), HS, ink=0.005)
obj('hpill', g_rbox(0.14, 0.32, 0.6, 0.06, 3), mat_toon('#ffffff'), (-0.45, 1.05, -3.05), (0, 0, 0.35), HS, ink=0.004)
obj('blank', g_rbox(1.5, 0.2, 1.0, 0.06, 3), mat_toon('#5a8ad0'), (0.5, 0.66, -2.98), parent=HS, ink=0.006)
obj('headb', g_rbox(0.08, 0.9, 1.0, 0.03, 2), mat_toon('#c3cad3', 0.3, 0.6), (-0.86, 0.75, -3.0), parent=HS, ink=0.005)
obj('chart', g_plane(0.25, 0.33), mat_tex('chart', unlit=True), (1.3, 0.62, -2.49), (-0.2, 0, 0), HS, ink=0.002)
obj('footb', g_rbox(0.06, 0.55, 1.0, 0.03, 2), mat_toon('#c3cad3', 0.3, 0.6), (1.27, 0.62, -3.0), parent=HS, ink=0.004)
# ventilator: cabinet, bellows, tube; heart monitor
obj('vcab', g_rbox(0.55, 1.0, 0.45, 0.04, 2), mat_toon('#dfe6ea'), (-1.35, 0.5, -3.25), parent=HS, ink=0.006)
obj('vscr', g_plane(0.35, 0.2), mat_tex('ecg', unlit=True), (-1.35, 0.82, -3.02), parent=HS, ink=0.002)
for k in range(3): obj('vkn', g_cyl(0.03, 0.03, 0.02, 10), mat_toon(['#d23a32', '#2f9a4a', '#f2c230'][k]), (-1.47 + k * 0.12, 0.55, -3.02), (P2, 0, 0), HS, ink=0.002, share='vkn%d' % k)
BEL = grp('bellows', (-1.35, 1.0, -3.25), parent=HS)
BELR = [obj('belr', g_torus(0.13, 0.025, 20, 6), mat_toon('#7ac0d8', 0.3, 0.4), (0, 0.05 + k * 0.07, 0), (P2, 0, 0), BEL, ink=0.003, share='belr') for k in range(6)]
BELC = obj('belc', g_cyl(0.12, 0.12, 1.0, 20), mat_toon('#a8dcf0', 0.3, 0.4), (0, 0.22, 0), parent=BEL, ink=0.003)
BELT = obj('belt', g_cyl(0.15, 0.15, 0.04, 20), mat_toon('#5a6470'), (0, 0.44, 0), parent=BEL, ink=0.003)
obj('vtube', g_tube([(-1.2, 1.05, -3.1), (-0.95, 1.4, -3.0), (-0.6, 1.45, -3.05), (-0.42, 1.22, -3.12)], 0.025, 8), mat_toon('#d8eef8', 0.3, 0.4), parent=HS, ink=0.003)
obj('marm', g_cyl(0.02, 0.02, 1.0, 6), mat_toon('#8a929b'), (-1.75, 1.5, -3.7), parent=HS, ink=0.002)
obj('mbox', g_rbox(0.6, 0.42, 0.12, 0.03, 2), mat_toon('#3a4450'), (-1.45, 1.95, -3.68), parent=HS, ink=0.005)
obj('mscr', g_plane(0.52, 0.34), mat_tex('ecg', unlit=True), (-1.45, 1.95, -3.615), parent=HS, ink=0)
BLIP = obj('blip', g_sphere(0.018, 8, 6), mat_emit('#8affb0', 6), parent=HS, ink=0, shadow=False)
# IV pole, side table, flowers, clock, window, the ANTIDOTE cabinet
obj('ivp', g_cyl(0.015, 0.015, 1.9, 6), mat_toon('#c3cad3'), (0.95, 0.95, -3.55), parent=HS, ink=0.002)
obj('ivb', g_rbox(0.16, 0.24, 0.05, 0.03, 2), mat_toon('#d8f0ff', 0.2, 0.5), (0.95, 1.75, -3.52), parent=HS, ink=0.003)
obj('stab', g_rbox(0.45, 0.6, 0.4, 0.02, 2), mat_toon('#f2e2c4'), (-0.2, 0.3, -1.95), parent=HS, ink=0.004)
obj('vase', lathe([(0.0, 0.0), (0.06, 0.0), (0.07, 0.12), (0.04, 0.2), (0.0, 0.2)], 12), mat_toon('#2f8f8a'), (-0.2, 0.6, -1.95), parent=HS, ink=0.003, smooth=True)
for k in range(5): obj('flw', g_sphere(0.04, 8, 6), mat_toon(['#e8506a', '#f2c230', '#f6f1e6'][k % 3]), (-0.2 + 0.06 * math.cos(k * 1.26), 0.88 + 0.04 * (k % 2), -1.95 + 0.06 * math.sin(k * 1.26)), parent=HS, ink=0.002, share='flw%d' % (k % 3))
HHR, HMN = clock3d(HS, (0.6, 2.25, -3.97), 0.2)
WIN_M = [mat_tex('hday', unlit=True), mat_tex('hdusk', unlit=True), mat_tex('hnight', unlit=True)]
HWIN = obj('hwin', g_plane(1.2, 1.0), WIN_M[0], (1.95, 1.55, -3.985), parent=HS, ink=0)
obj('hwinf', beams([((1.35, 1.05, -3.95), (2.55, 1.05, -3.95)), ((1.35, 2.05, -3.95), (2.55, 2.05, -3.95)), ((1.35, 1.05, -3.95), (1.35, 2.05, -3.95)), ((2.55, 1.05, -3.95), (2.55, 2.05, -3.95))], 0.035), mat_toon('#f6f1e6'), parent=HS, ink=0.003)
for k in range(6): obj('blind', g_box(1.2, 0.02, 0.04), mat_toon('#f6f1e6'), (1.95, 2.02 - k * 0.04, -3.93), parent=HS, ink=0.001, share='blind')
obj('cabb', g_rbox(0.7, 1.7, 0.45, 0.03, 2), mat_toon('#f6f8f8'), (2.75, 0.85, -3.15), parent=HS, ink=0.006)
for k in range(3): obj('cshelf', g_box(0.6, 0.03, 0.38), mat_toon('#dfe6ea'), (2.75, 0.4 + k * 0.45, -3.12), parent=HS, ink=0.002, share='cshelf')
obj('cempty', g_plane(0.4, 0.14), mat_tex('empty', unlit=True), (2.75, 0.95, -3.33), parent=HS, ink=0)
DOOR = grp('cdoor', (2.4, 0.85, -2.92), parent=HS)
obj('cdp', g_box(0.7, 1.68, 0.03), mat_toon('#f6f8f8'), (0.35, 0, 0), parent=DOOR, ink=0.004)
obj('cdl', g_plane(0.5, 0.16), mat_tex('antidote', unlit=True), (0.35, 0.4, 0.017), parent=DOOR, ink=0.001)
obj('cdh', g_cyl(0.012, 0.012, 0.15, 6), mat_toon('#8a929b'), (0.62, 0.0, 0.04), parent=DOOR, ink=0.001)
lamp(HS, 0.2, 2.3, -1.2, energy=140, col=(0.95, 1.0, 1.0), r=1.5)

def anim_hospital(f):
    breath = 0.5 + 0.5 * math.sin(f * 2 * math.pi / 120.0)
    hgt = 0.55 + 0.45 * breath
    for k, r_ in enumerate(BELR): r_.location = (0, 0.05 + k * 0.07 * hgt, 0)
    BELC.scale = (1, 0.42 * hgt, 1); BELC.location = (0, 0.21 * hgt, 0); BELT.location = (0, 0.06 + 0.4 * hgt, 0)
    BLIP.location = (-1.71 + ((f * 0.012) % 1.0) * 0.5, 1.95 + (0.08 if (f % 30) < 3 else 0), -3.61)
    tod = FXS.get('tod', 0); mins = 9 * 60 + tod * 24 * 60
    set_clock(HHR, HMN, mins - 180)
    HWIN.active_material = WIN_M[0] if tod < 0.4 or tod > 0.9 else WIN_M[1] if tod < 0.52 or tod > 0.82 else WIN_M[2]
    DOOR.rotation_euler = (0, -1.9 * FXS.get('cab', 1), 0)
    if FXS.get('cab', 1) > 0.5:
        FLY.hide_render = False
        for o_ in FLY.children: o_.hide_render = False
        FLY.location = (2.75 + 0.12 * math.sin(f * 0.31), 1.0 + 0.1 * math.sin(f * 0.47), -3.05 + 0.08 * math.cos(f * 0.29))
        for s_, w in zip((-1, 1), WINGS): w.rotation_euler = (0, 0, s_ * 0.8 * math.sin(f * 3.1))
ANIM['hospital'] = anim_hospital

# ---- atmospheric haze (non-scattering, set-coloured)
_W = bpy.context.scene.world; _wnt = _W.node_tree
_wout = [n_ for n_ in _wnt.nodes if n_.type == 'OUTPUT_WORLD'][0]
HAZE = _wnt.nodes.new('ShaderNodeVolumePrincipled'); _wnt.links.new(HAZE.outputs[0], _wout.inputs['Volume'])
HAZE.inputs['Color'].default_value = (0, 0, 0, 1); HAZE.inputs['Density'].default_value = 0.0
try:
    S.eevee.volumetric_start = 1.0; S.eevee.volumetric_end = 80.0; S.eevee.volumetric_tile_size = '16'; S.eevee.volumetric_samples = 16
except Exception: pass
SET_HAZE = {'harbor': (0.004, '#e8f2fa'), 'kitchen': (0.004, '#fff0d8'), 'micro': (0.012, '#5aa8c8'), 'hangar': (0.008, '#3a4a9a'), 'hospital': (0.003, '#f2faf8')}
def set_haze(setname):
    d_, col_ = SET_HAZE.get(setname, (0.0, '#ffffff')); c_ = hexc(col_)
    HAZE.inputs['Density'].default_value = d_
    HAZE.inputs['Emission Color'].default_value = c_; HAZE.inputs['Emission Strength'].default_value = d_ * 0.85
def animate_sets(f, setname):
    sun.rotation_euler = (math.radians(50), 0, math.radians(-25))
    for o_ in FXG.children_recursive: o_.hide_render = True
    set_haze(setname)
    if setname in ANIM: ANIM[setname](f)
