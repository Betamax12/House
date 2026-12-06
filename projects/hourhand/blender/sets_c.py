
# ---------- shared builders ----------
def sign(parent, name, tex, w, h, loc, rot=(0, 0, 0), frame='#2b2a33'):
    G = grp(name, loc, rot, parent)
    obj(name + 'f', g_box(w + 0.05, h + 0.05, 0.03), mat_toon(frame), (0, 0, -0.02), parent=G, ink=0.004)
    obj(name + 'p', g_plane(w, h), mat_tex(tex, unlit=True), (0, 0, 0.0), parent=G, ink=0)
    return G
def clock3d(parent, loc, r, tex, ring='#2b2a33', hand='#2b2a33', mhand='#d23a32', sec=False):
    G = grp('clk', loc, parent=parent)
    obj('clkr', g_torus(r, 0.03 + r * 0.03, 40, 8), mat_toon(ring, 0.3, 0.6), (0, 0, 0.0), parent=G, ink=0.004)
    obj('clkf', g_circle(r, 40), mat_tex(tex, unlit=True), (0, 0, 0.005), parent=G, ink=0)
    HR = grp('hr', (0, 0, 0.02), parent=G); obj('hrh', g_box(r * 0.1, r * 0.55, 0.012), mat_toon(hand), (0, r * 0.24, 0), parent=HR, ink=0.002)
    MN = grp('mn', (0, 0, 0.034), parent=G); obj('mnh', g_box(r * 0.065, r * 0.82, 0.012), mat_toon(mhand), (0, r * 0.37, 0), parent=MN, ink=0.002)
    obj('clkc', g_cyl(r * 0.07, r * 0.07, 0.05, 16), mat_toon(ring), (0, 0, 0.04), (P2, 0, 0), G, ink=0.002)
    SC = None
    if sec: SC = grp('sc', (0, 0, 0.045), parent=G); obj('sch', g_box(r * 0.025, r * 0.9, 0.008), mat_toon('#d23a32'), (0, r * 0.35, 0), parent=SC, ink=0)
    return {'g': G, 'hr': HR, 'mn': MN, 'sc': SC}
def set_clock(C_, mins, secs=None):
    C_['mn'].rotation_euler = (0, 0, -mins / 60.0 * 2 * math.pi); C_['hr'].rotation_euler = (0, 0, -mins / 720.0 * 2 * math.pi)
    if C_['sc'] is not None and secs is not None: C_['sc'].rotation_euler = (0, 0, -secs / 60.0 * 2 * math.pi)
def puff_pool(parent, n=6, col='#f6f3ee'):
    out = []
    for k in range(n):
        m = mat_fade(col); o = obj('stm', g_sphere(1.0, 12, 8), m, parent=parent, ink=0, smooth=True, shadow=False); o.hide_render = True; out.append({'o': o, 'm': m})
    return out
def run_steam(pool, c, f, on=True, drift=(0.0, 0.0), size=0.09, rise=0.7, a=0.55, sp=0.02):
    for k, p in enumerate(pool):
        o = p['o']
        if not on: o.hide_render = True; continue
        ph = ((f * sp) + k / len(pool)) % 1.0; o.hide_render = False
        o.location = (c[0] + drift[0] * ph + 0.05 * math.sin(f * 0.1 + k), c[1] + rise * ph, c[2] + drift[1] * ph)
        s_ = size * (0.5 + 1.5 * ph); o.scale = (s_, s_, s_); set_alpha(p['m'], a * (1 - ph))
def spark_pool(parent, n=10, col='#fff6c8', s=4):
    return [obj('spk', g_octa(1.0), mat_emit(col, s), parent=parent, ink=0, share='spk' + col, shadow=False) for _ in range(n)]
def run_sparks(pool, c, f, on, rad=0.35, size=0.02, sp=0.05):
    for k, o in enumerate(pool):
        if not on: o.hide_render = True; continue
        o.hide_render = False; ph = ((f * sp) + k / len(pool)) % 1.0; a_ = k * 2.39 + f * 0.04
        o.location = (c[0] + math.cos(a_) * rad * (0.4 + ph), c[1] + 0.3 * ph + 0.1 * math.sin(k), c[2] + math.sin(a_) * rad * 0.5)
        s_ = size * math.sin(math.pi * ph) + 0.001; o.scale = (s_, s_, s_); o.rotation_euler = (f * 0.2, k, f * 0.1)
def heart3d(parent, col='#e8506a', s=1.0, name='hrt'):
    G = grp(name, parent=parent); m = mat_toon(col, 0.35, 0.3, col, 0.2)
    for sx in (-1, 1): obj('hl', g_sphere(0.05 * s, 12, 10), m, (sx * 0.035 * s, 0.02 * s, 0), parent=G, ink=0.003, smooth=True, share='hl' + col)
    obj('ht', g_cone(0.07 * s, 0.09 * s, 12), m, (0, -0.045 * s, 0), (math.pi, 0, 0), G, ink=0.003, share='ht' + col)
    return G
def piggy3d(parent, loc, s=1.0, name='pig'):
    G = grp(name, loc, parent=parent); m = mat_toon('#f2a7b8', 0.4, 0.3)
    o = obj('pb', g_sphere(1.0, 18, 12), m, (0, 0.16 * s, 0), parent=G, ink=0.006, smooth=True); o.scale = (0.2 * s, 0.15 * s, 0.14 * s)
    obj('pn', g_cyl(0.05 * s, 0.05 * s, 0.05 * s, 14), mat_toon('#e88aa0'), (0.2 * s, 0.17 * s, 0), (0, 0, P2), G, ink=0.003)
    for sx in (-1, 1):
        for sz in (-1, 1): obj('pl', g_cyl(0.03 * s, 0.03 * s, 0.07 * s, 10), m, (sx * 0.1 * s, 0.035 * s, sz * 0.07 * s), parent=G, ink=0.003, share='pl%d' % int(s * 10))
    for sz in (-1, 1): obj('pe', g_cone(0.04 * s, 0.06 * s, 8), mat_toon('#e88aa0'), (0.12 * s, 0.3 * s, sz * 0.06 * s), parent=G, ink=0.003, share='pe%d' % int(s * 10))
    for sz in (-1, 1): obj('pey', g_sphere(0.014 * s, 8, 6), mat_toon('#2b1f1c'), (0.17 * s, 0.22 * s, sz * 0.05 * s), parent=G, ink=0, share='pey%d' % int(s * 10))
    obj('pslot', g_box(0.1 * s, 0.01 * s, 0.02 * s), mat_toon('#2b1f1c'), (0, 0.31 * s, 0), parent=G, ink=0)
    return G
def bus3d(parent, name='bus'):
    G = grp(name, parent=parent)
    obj('bb', g_rbox(2.2, 1.15, 0.85, 0.08, 2), mat_toon('#e8b83a'), (0, 0.72, 0), parent=G, ink=0.008)
    obj('bside', g_plane(2.12, 1.0), mat_tex('busside', unlit=False), (0, 0.72, 0.43), parent=G, ink=0)
    obj('broof', g_rbox(2.0, 0.08, 0.75, 0.03, 2), mat_toon('#f6f1e6'), (0, 1.33, 0), parent=G, ink=0.004)
    obj('bwind', g_box(0.02, 0.5, 0.7), mat_toon('#9fd0e8', 0.1, 0.6), (-1.1, 0.95, 0), parent=G, ink=0.003)
    for sx in (-1, 1): obj('blite', g_sphere(0.05, 10, 8), mat_emit('#fff3a0', 3), (-1.1, 0.4, sx * 0.3), parent=G, ink=0, share='blite')
    W_ = []
    for x_ in (-0.7, 0.7):
        w = grp('bwh', (x_, 0.2, 0.43), parent=G); W_.append(w)
        obj('bt', g_cyl(0.19, 0.19, 0.12, 18), mat_toon('#1a1418', 0.8), (0, 0, 0), (P2, 0, 0), w, ink=0.004, share='btire')
        obj('bh', g_box(0.22, 0.04, 0.13), mat_toon('#c3cad3'), (0, 0, 0.0), parent=w, ink=0, share='bhub')
    return {'g': G, 'w': W_}
def run_bus(B_, x, f):
    B_['g'].location = (x, 0.0 + 0.008 * math.sin(f * 0.9), -3.0)
    for w in B_['w']: w.rotation_euler = (0, 0, x / 0.19)

# ================================================================== THE APARTMENT (day 'apt' / night 'aptn') ==================================================================
SET_X['apt'] = 0; SET_X['aptn'] = 0; AP = grp('set_apt', (0, 0, 0)); SETS['apt'] = AP; SETS['aptn'] = AP
SET_LOOK['apt'] = ('#f6ecd8', 0.75, 1.6, (1.0, 0.95, 0.86))
SET_LOOK['aptn'] = ('#2a2a5a', 0.35, 0.25, (0.7, 0.75, 1.0))
AR = grp('aroom', (0, 0, -0.5), parent=AP)
room(AR, 9.0, 7.0, 2.9, mat_tex('awall', rep=(4, 1)), mat_tex('afloor', rep=(9, 7)), '#f2e8d8', '#8a5a34')
obj('rug', g_plane(2.6, 1.7), mat_tex('rug'), (0.75, 0.004, -2.5), (-P2, 0, 0), AP, ink=0)
# desk corner
obj('dtop', g_box(1.4, 0.05, 0.62), mat_toon('#a8703a'), (-2.4, 0.74, -2.75), parent=AP, ink=0.006)
obj('ddraw', g_box(0.45, 0.5, 0.58), mat_toon('#8a5a34'), (-1.9, 0.46, -2.75), parent=AP, ink=0.005)
for sx in (-1, 1): obj('dleg', g_box(0.05, 0.72, 0.05), mat_toon('#5a3420'), (-2.4 - 0.65, 0.36, -2.75 + sx * 0.27), parent=AP, ink=0.003, share='dleg')
obj('chback', g_rbox(0.5, 0.6, 0.06, 0.03, 2), mat_toon('#d9433a'), (-2.4, 0.78, -3.7), parent=AP, ink=0.005)
DIARY = grp('diary', (-2.4, 0.765, -2.6), parent=AP)
obj('dcov', g_box(0.7, 0.02, 0.44), mat_toon('#2f6b8a'), (0, 0, 0), parent=DIARY, ink=0.003)
PAGE_M = [mat_tex(n_, unlit=True) for n_ in ('page0', 'page1', 'page2', 'page3', 'pagelie', 'pagex1', 'pagex2', 'pagex3')]
PAGE = obj('dpage', g_plane(0.66, 0.4125), PAGE_M[3], (0, 0.012, 0), (-P2, 0, 0), DIARY, ink=0)
PGLOW_M = mat_fade('#fff3a0', emit=True); PGLOW = obj('pglow', g_plane(0.86, 0.6), PGLOW_M, (0, 0.006, 0), (-P2, 0, 0), DIARY, ink=0, shadow=False)
STRIKE = grp('strike', (-2.355 + 2.4, 0.016, -2.671 + 2.62), parent=DIARY)
obj('strk', g_box(0.105, 0.004, 0.012), mat_emit('#e0302a', 1.6), (0.0525, 0, 0), parent=STRIKE, ink=0)
PEN = grp('pen3', parent=AP)
obj('penb', g_cyl(0.008, 0.008, 0.16, 8), mat_toon('#2f7dc0'), (0, 0.08, 0), parent=PEN, ink=0.002)
obj('pent', g_cone(0.008, 0.02, 8), mat_toon('#2b1f1c'), (0, -0.01, 0), (math.pi, 0, 0), PEN, ink=0)
for k in range(3): obj('olddia', g_box(0.3, 0.045, 0.4), mat_toon(['#8a3f6a', '#3f8a5a', '#c9883a'][k]), (-1.85 + 0.01 * k, 0.79 + k * 0.047, -2.8), (0, 0.1 * k - 0.1, 0), AP, ink=0.003)
# desk lamp
obj('lbase', g_cyl(0.08, 0.09, 0.03, 16), mat_toon('#2b2a33'), (-3.0, 0.78, -2.85), parent=AP, ink=0.003)
obj('larm', g_tube([(-3.0, 0.78, -2.85), (-3.0, 1.15, -2.9), (-2.85, 1.25, -2.8)], 0.012, 6), mat_toon('#2b2a33'), parent=AP, ink=0.002)
obj('lshade', g_cone(0.11, 0.14, 16, True), mat_toon('#e8b83a', 0.4, 0.3), (-2.8, 1.2, -2.78), (0.4, 0, -0.5), AP, ink=0.004)
LBULB = obj('lbulb', g_sphere(0.035, 10, 8), mat_emit('#fff0b0', 3), (-2.78, 1.16, -2.76), parent=AP, ink=0, shadow=False)
DLAMP = lamp(AP, -2.75, 1.1, -2.7, energy=0, col=(1.0, 0.82, 0.5), r=0.15)
obj('mug', g_cyl(0.045, 0.045, 0.11, 14), mat_toon('#4fa3a0'), (-2.95, 0.82, -2.58), parent=AP, ink=0.003)
for k in range(3): obj('pcl', g_cyl(0.006, 0.006, 0.16, 6), mat_toon(['#f2c230', '#d9433a', '#2f7dc0'][k]), (-2.95 + 0.012 * (k - 1), 0.92, -2.58), (0.15 * (k - 1), 0, 0.12 * (k - 1)), AP, ink=0)
# tally poster + clock on the back wall
obj('tfr', g_box(1.7, 1.04, 0.03), mat_toon('#5a3420'), (-2.6, 1.95, -3.98), parent=AP, ink=0.004)
TALLY_M = [mat_tex(n_, unlit=True) for n_ in ('tally1', 'tally2', 'tally3', 'icons1', 'icons2', 'icons3')]
TPOST = obj('tpost', g_plane(1.6, 0.94), TALLY_M[2], (-2.6, 1.95, -3.96), parent=AP, ink=0)
TSPK = spark_pool(AP, 12, '#ffe68a', 5)
ACLK = clock3d(AP, (-1.55, 2.15, -3.95), 0.26, 'aclock', ring='#2b2a33', sec=True)
RINGM = mat_fade('#ffd84a', emit=True); RING = obj('cring', g_torus(1.0, 0.03, 40, 6), RINGM, (-1.55, 2.15, -3.9), parent=AP, ink=0, shadow=False)
# window, curtains
WIN_M = [mat_tex('winday', unlit=True), mat_tex('winnight', unlit=True)]
AWIN = obj('awin', g_plane(1.3, 1.05), WIN_M[0], (0.7, 1.75, -3.985), parent=AP, ink=0)
obj('awf', beams([((0.05, 1.22, -3.95), (1.35, 1.22, -3.95)), ((0.05, 2.28, -3.95), (1.35, 2.28, -3.95)), ((0.05, 1.22, -3.95), (0.05, 2.28, -3.95)),
                  ((1.35, 1.22, -3.95), (1.35, 2.28, -3.95)), ((0.7, 1.22, -3.95), (0.7, 2.28, -3.95))], 0.035), mat_toon('#f6f1e6'), parent=AP, ink=0.003)
obj('asill', g_box(1.5, 0.06, 0.2), mat_toon('#f6f1e6'), (0.7, 1.18, -3.9), parent=AP, ink=0.003)
CURT = [obj('acurt', g_rbox(0.32, 1.3, 0.06, 0.02, 2), mat_toon('#4fa3a0'), (0.7 + s_ * 0.82, 1.68, -3.9), parent=AP, ink=0.004, share='acurt') for s_ in (-1, 1)]
for k in range(3): obj('splant', g_sphere(0.08, 10, 8), mat_toon('#4f9a4a'), (0.35 + k * 0.35, 1.28, -3.88), parent=AP, ink=0.003, smooth=True, share='splant')
obj('fr1', g_plane(0.32, 0.4), mat_tex('frame1'), (-0.6, 1.75, -3.985), parent=AP, ink=0.004)
# couch, coffee table
obj('cseat', g_rbox(1.9, 0.42, 0.75, 0.06, 2), mat_toon('#2f8f8a'), (0.75, 0.21, -3.55), parent=AP, ink=0.006)
obj('cback', g_rbox(1.9, 0.55, 0.22, 0.06, 2), mat_toon('#2a7a76'), (0.75, 0.66, -3.86), parent=AP, ink=0.006)
for s_ in (-1, 1): obj('carm', g_rbox(0.2, 0.62, 0.75, 0.06, 2), mat_toon('#2a7a76'), (0.75 + s_ * 1.0, 0.31, -3.55), parent=AP, ink=0.005, share='carm')
for k in range(2): obj('cpil', g_rbox(0.4, 0.34, 0.12, 0.08, 2), mat_toon(['#f2c230', '#e8506a'][k]), (0.0 + k * 1.5, 0.62, -3.7), (0.2, 0.3 * (k - 0.5), 0), AP, ink=0.004)
obj('ctab', g_rbox(1.1, 0.05, 0.55, 0.02, 2), mat_toon('#a8703a'), (0.75, 0.38, -2.35), parent=AP, ink=0.005)
for sx in (-1, 1):
    for sz in (-1, 1): obj('ctleg', g_box(0.04, 0.36, 0.04), mat_toon('#5a3420'), (0.75 + sx * 0.48, 0.18, -2.35 + sz * 0.22), parent=AP, ink=0.003, share='ctleg')
CAKE = grp('cake', (0.75, 0.405, -2.35), parent=AP)
obj('cup', g_cyl(0.07, 0.055, 0.07, 16), mat_toon('#f2a7b8'), (0, 0.035, 0), parent=CAKE, ink=0.003)
o_ = obj('icing', g_sphere(1.0, 14, 10), mat_toon('#fbf6e6'), (0, 0.08, 0), parent=CAKE, ink=0.003, smooth=True); o_.scale = (0.075, 0.045, 0.075)
FLAMES = []
for k, x_ in enumerate((-0.022, 0.022)):
    obj('cdl', g_cyl(0.007, 0.007, 0.07, 8), mat_toon(['#e8506a', '#2f7dc0'][k]), (x_, 0.15, 0), parent=CAKE, ink=0.001)
    FLAMES.append(obj('cfl', g_cone(0.01, 0.03, 8), mat_emit('#ffcf6a', 5), (x_, 0.2, 0), parent=CAKE, ink=0, shadow=False, share='cfl'))
CSMOKE = puff_pool(AP, 5, '#d8d4cc')
BALL = []
for k, (tx, loc) in enumerate((('b2', (1.5, 1.7, -3.05)), ('b7', (1.85, 1.85, -3.15)))):
    G = grp('ball', loc, parent=AP); BALL.append(G)
    o_ = obj('bs', g_sphere(1.0, 16, 12), mat_toon('#e8506a', 0.3, 0.5), (0, 0, -0.02), parent=G, ink=0.004, smooth=True, share='bsph'); o_.scale = (0.2, 0.24, 0.12)
    obj('bd', g_plane(0.22, 0.22), mat_tex(tx, unlit=True), (0, 0, 0.105), parent=G, ink=0)
    obj('bstr', g_tube([(0, -0.24, 0), (0.03, -0.6, 0.02), (-0.02, -1.0, 0)], 0.004, 4), mat_toon('#f6f1e6'), parent=G, ink=0, share='bstr')
SHELF = shelf(AP, 1.95, -3.8, 0.0, 4, 0.95)
# door + hallway
obj('dframe', beams([((2.8, 0.0, -3.96), (2.8, 2.15, -3.96)), ((3.8, 0.0, -3.96), (3.8, 2.15, -3.96)), ((2.8, 2.15, -3.96), (3.8, 2.15, -3.96))], 0.05), mat_toon('#f6f1e6'), parent=AP, ink=0.004)
HALL = obj('hall', g_plane(0.96, 2.12), mat_toon('#6a5a4a', 0.8, 0.1, '#6a5a4a', 0.15), (3.3, 1.06, -3.975), parent=AP, ink=0)
DOOR = grp('door', (2.83, 0, -3.94), parent=AP)
obj('dp', g_box(0.94, 2.1, 0.05), mat_toon('#b0503a'), (0.47, 1.05, 0), parent=DOOR, ink=0.005)
for y_ in (0.55, 1.45): obj('dpan', g_box(0.7, 0.6, 0.02), mat_toon('#a0452f'), (0.47, y_, 0.03), parent=DOOR, ink=0.002, share='dpan')
obj('dknob', g_sphere(0.035, 10, 8), mat_toon('#e8b83a', 0.2, 0.8), (0.85, 1.0, 0.05), parent=DOOR, ink=0.002)
HALLL = lamp(AP, 3.3, 1.8, -4.3, energy=0, col=(1.0, 0.9, 0.7), r=0.3)
obj('mat', g_plane(0.9, 0.5), mat_toon('#8a5a34'), (3.3, 0.005, -3.6), (-P2, 0, 0), AP, ink=0)
BAG = grp('bag', parent=AP)
obj('bagb', g_rbox(0.42, 0.32, 0.18, 0.03, 2), mat_toon('#c0392b'), (0, 0.16, 0), parent=BAG, ink=0.005)
obj('bagh', g_torus(0.06, 0.012, 12, 5, math.pi), mat_toon('#2b1f1c'), (0, 0.32, 0), parent=BAG, ink=0)
obj('bagst', g_circle(0.05, 16), mat_toon('#f2c230'), (-0.08, 0.18, 0.092), parent=BAG, ink=0)
BAGDUST = puff_pool(AP, 6, '#e8dcc4')
# old-stuff box
BOX = grp('obox', (-0.6, 0, -2.55), parent=AP)
obj('boxb', g_box(0.62, 0.42, 0.46), mat_toon('#c8a06a'), (0, 0.21, 0), parent=BOX, ink=0.005)
for s_ in (-1, 1): obj('flap', g_box(0.62, 0.02, 0.22), mat_toon('#b8905a'), (0, 0.45, s_ * 0.3), (s_ * 0.9, 0, 0), BOX, ink=0.003, share='flap')
obj('boxl', g_plane(0.42, 0.17), mat_tex('oldstuff', unlit=True), (0, 0.24, 0.232), parent=BOX, ink=0)
BDUST = puff_pool(AP, 8, '#d8ccb0')
lamp(AP, 0.6, 2.4, -1.2, energy=110, col=(1.0, 0.95, 0.85), r=1.5)
ROOML = lamp(AP, -1.0, 2.4, -2.2, energy=60, col=(1.0, 0.92, 0.8), r=1.0)

def anim_apt(f):
    night = FXS.get('night', 0)
    AWIN.active_material = WIN_M[1] if night else WIN_M[0]
    DLAMP.data.energy = 60 if night else 0; LBULB.hide_render = not night
    ROOML.data.energy = 12 if night else 70
    for k, c_ in enumerate(CURT): c_.rotation_euler = (0, 0, 0.03 * math.sin(f * 0.05 + k * 2))
    PAGE.active_material = PAGE_M[4] if FXS.get('lie', 0) > 0.5 and (f // 6) % 2 == 0 else PAGE_M[FXS.get('page', 3)]
    gl = FXS.get('glow', 0); PGLOW.hide_render = gl <= 0.01; set_alpha(PGLOW_M, 0.6 * gl)
    st = FXS.get('strike', 0); show(STRIKE, False)
    if st > 0: PAGE.active_material = PAGE_M[5 + min(2, int(st * 3 - 1e-6))]
    show(PEN, FXS.get('pen', 0) > 0)
    if FXS.get('writing', 0):
        if st > 0: px = -2.38 + 0.24 * st; pz = -2.71
        else: ln = min(2, int((f % 90) / 30)); px = -2.38 + 0.2 * ((f % 30) / 30) + 0.01 * math.sin(f * 1.3); pz = -2.71 + 0.077 * ln
        PEN.location = (px, 0.79 + 0.01 * abs(math.sin(f * 1.7)), pz); PEN.rotation_euler = (0.5, 0, -0.5 + 0.1 * math.sin(f * 1.1))
    else: PEN.location = (-2.05, 0.78, -2.5); PEN.rotation_euler = (P2, 0.4, 0)
    t = FXS.get('tally', 3); ic = FXS.get('icons', 0)
    TPOST.active_material = TALLY_M[3 + ic - 1] if ic > 0 else TALLY_M[t - 1 if t > 0 else 0]
    run_sparks(TSPK, (-2.6, 1.85, -3.85), f, ic > 0, rad=0.7, size=0.03)
    mins = 22 * 60 + 41 + f / 1800.0
    if FXS.get('tick', 0) > 0: mins += 60 * FXS['tick']
    set_clock(ACLK, mins, (f / 30.0) % 60 // 1)
    rg = FXS.get('ring', -1); RING.hide_render = rg < 0
    if rg >= 0: s_ = 0.3 + 0.35 * rg; RING.scale = (s_, s_, s_); set_alpha(RINGM, 0.9 * (1 - rg))
    ck = FXS.get('cake', 0); show(CAKE, ck > 0)
    for G in BALL: show(G, ck > 0)
    for k, G in enumerate(BALL): G.rotation_euler = (0, 0, 0.1 * math.sin(f * 0.07 + k)); G.location.y = (1.7, 1.85)[k] + 0.05 * math.sin(f * 0.09 + k)
    for fl in FLAMES: fl.hide_render = not (ck and FXS.get('candles', 0) > 0.5); fl.scale = (1, 0.8 + 0.4 * abs(math.sin(f * 0.8)), 1)
    run_steam(CSMOKE, (0.75, 0.62, -2.35), f, FXS.get('smoke', -1) >= 0, drift=(0.1, -0.1), size=0.03, rise=0.5, a=0.5, sp=0.04)
    dr = FXS.get('door', 0); DOOR.rotation_euler = (0, -1.45 * dr, 0); HALLL.data.energy = 40 * dr
    bg = FXS.get('bag', -1); show(BAG, bg >= 0)
    if bg >= 0: BAG.location = (3.0, lerp(0.75, 0.0, bg), -3.2); BAG.rotation_euler = (0, 0.3, 0.6 * (1 - bg))
    run_steam(BAGDUST, (3.0, 0.02, -3.2), f, 0.98 <= bg and f < 1150, drift=(0.3, 0.2), size=0.06, rise=0.15, a=0.5, sp=0.05)
    show(BOX, FXS.get('box', 0) > 0)
    du = FXS.get('dust', -1)
    run_steam(BDUST, (-0.6, 0.5, -2.55), f, du >= 0, drift=(0.4, 0.3), size=0.08, rise=0.6, a=0.6 * (1 - max(0, du)), sp=0.04)
ANIM['apt'] = anim_apt; ANIM['aptn'] = anim_apt

# ================================================================== THE SAME-DAY TURNTABLE ==================================================================
SET_X['loop'] = 120; LP = grp('set_loop', (120, 0, 0)); SETS['loop'] = LP
SET_LOOK['loop'] = ('#5a6a8a', 0.6, 1.4, (0.95, 0.95, 1.0))
obj('lfloor', g_plane(16, 14), mat_toon('#3a4258'), (0, 0, -2), (-P2, 0, 0), LP, ink=0)
obj('lback', g_plane(16, 7), mat_tex('lwall', rep=(4, 2)), (0, 3.5, -6.0), parent=LP, ink=0)
obj('calb', g_box(1.3, 1.6, 0.05), mat_toon('#2b2a33'), (-1.7, 2.6, -5.95), parent=LP, ink=0.004)
obj('calp', g_plane(1.2, 1.5), mat_tex('calpage', unlit=True), (-1.7, 2.6, -5.92), parent=LP, ink=0)
PAGES = [obj('calfly', g_plane(1.2, 1.5), mat_tex('calpage', unlit=True), parent=LP, ink=0, share='calfly', shadow=False) for _ in range(6)]
LCLK = clock3d(LP, (1.9, 2.7, -5.93), 0.75, 'aclock', ring='#f2c230')
TT = grp('tt', (0, 0, -2.8), parent=LP)
obj('ttdisk', g_cyl(2.05, 2.05, 0.12, 48), mat_toon('#6a7aa0'), (0, 0.06, 0), parent=TT, ink=0.008)
obj('tttop', g_circle(2.0, 48), mat_toon('#8a9ac0'), (0, 0.125, 0), (-P2, 0, 0), TT, ink=0)
for k in range(24): obj('ttrim', g_box(0.24, 0.13, 0.05), mat_toon('#f2c230' if k % 2 else '#2b2a33'), (2.05 * math.sin(k * math.pi / 12), 0.06, 2.05 * math.cos(k * math.pi / 12)), (0, k * math.pi / 12, 0), TT, ink=0, share='ttrim%d' % (k % 2))
def station(k):
    G = grp('st%d' % k, (0, 0.12, 0), (0, math.radians(120 * k), 0), TT)
    if k == 0:   # office desk + laptop + seat
        obj('sdesk', g_box(0.9, 0.05, 0.45), mat_toon('#d8dce2'), (0, 0.62, 1.35), parent=G, ink=0.005)
        for sx in (-1, 1): obj('sdl', g_box(0.04, 0.62, 0.4), mat_toon('#8a8f96'), (sx * 0.42, 0.31, 1.35), parent=G, ink=0.003, share='sdl')
        obj('lapb', g_box(0.3, 0.015, 0.2), mat_toon('#8a8f96'), (0.1, 0.65, 1.3), parent=G, ink=0.002)
        obj('lapl', g_box(0.3, 0.2, 0.01), mat_toon('#5a5f66'), (0.1, 0.75, 1.21), (-0.2, 0, 0), G, ink=0.002)
        obj('lapsc', g_plane(0.27, 0.17), mat_tex('sheet', unlit=True), (0.1, 0.75, 1.2), (-0.2, math.pi, 0), G, ink=0)
        obj('scup', g_cyl(0.035, 0.035, 0.09, 12), mat_toon('#f6f1e6'), (-0.3, 0.69, 1.4), parent=G, ink=0.002)
        obj('schair', g_rbox(0.45, 0.5, 0.08, 0.03, 2), mat_toon('#2b2a33'), (0, 0.55, 0.62), parent=G, ink=0.004)
    elif k == 1:   # bus seat, pole, window
        obj('bseat', g_rbox(0.6, 0.12, 0.45, 0.03, 2), mat_toon('#2f5aa0'), (0, 0.3, 0.95), parent=G, ink=0.004)
        obj('bseatb', g_rbox(0.6, 0.6, 0.08, 0.03, 2), mat_toon('#2f5aa0'), (0, 0.6, 0.7), parent=G, ink=0.004)
        obj('bpole', g_cyl(0.02, 0.02, 2.0, 10), mat_toon('#f2c230', 0.3, 0.6), (0.45, 1.0, 1.35), parent=G, ink=0.002)
        obj('bwin', g_plane(1.1, 0.55), mat_tex('city', unlit=True), (0, 1.55, 0.45), parent=G, ink=0.004)
        obj('bwf', g_box(1.2, 0.65, 0.04), mat_toon('#d8dce2'), (0, 1.55, 0.43), parent=G, ink=0.004)
        obj('bstop', g_cyl(0.04, 0.04, 0.03, 12), mat_emit('#ff3a2a', 2), (0.45, 1.3, 1.37), (P2, 0, 0), G, ink=0)
    else:   # noodle table + 7 PM clock
        obj('ntab', g_cyl(0.32, 0.32, 0.04, 24), mat_toon('#f6f1e6'), (0, 0.6, 1.35), parent=G, ink=0.004)
        obj('ntleg', g_cyl(0.03, 0.05, 0.6, 10), mat_toon('#2b2a33'), (0, 0.3, 1.35), parent=G, ink=0.002)
        obj('ncup', g_cyl(0.07, 0.055, 0.12, 16), mat_toon('#f6f1e6'), (-0.08, 0.68, 1.42), parent=G, ink=0.003)
        obj('nband', g_cyl(0.071, 0.064, 0.035, 16), mat_toon('#d23a32'), (-0.08, 0.69, 1.42), parent=G, ink=0)
        obj('nfork', g_cyl(0.005, 0.005, 0.18, 6), mat_toon('#c3cad3'), (-0.06, 0.78, 1.42), (0.3, 0, -0.3), G, ink=0)
        obj('pmbox', g_box(0.26, 0.12, 0.08), mat_toon('#1a1e2a'), (0.15, 0.68, 1.45), parent=G, ink=0.003)
        obj('pm', g_plane(0.24, 0.1), mat_tex('pm7', unlit=True), (0.15, 0.68, 1.491), parent=G, ink=0)
        obj('nstool', g_cyl(0.18, 0.18, 0.05, 16), mat_toon('#d9433a'), (0, 0.42, 0.95), parent=G, ink=0.003)
    return G
STATIONS = [station(k) for k in range(3)]
NSTEAM = puff_pool(LP, 5)
lamp(LP, 0, 3.2, -0.5, energy=160, col=(1.0, 0.95, 0.9), r=1.5)
LSPOT = spot(LP, (0, 4.5, -1.0), (math.radians(-60), 0, 0), energy=500, col=(1.0, 0.95, 0.85), size=1.0, blend=0.5)

def anim_loop(f):
    th = math.radians(FXS.get('theta', 0)); TT.rotation_euler = (0, th, 0)
    a2 = th + math.radians(240); r2 = 1.42
    run_steam(NSTEAM, (math.sin(a2) * r2 - 0.08 * math.cos(a2), 0.95, -2.8 + math.cos(a2) * r2 + 0.08 * math.sin(a2)), f, True, size=0.04, rise=0.4, a=0.5)
    cal = FXS.get('cal', 0)
    for k, o in enumerate(PAGES):
        ph = ((f * 0.035) + k / len(PAGES)) % 1.0
        o.location = (-1.7 + 3.4 * ph + 0.3 * math.sin(k), 2.6 + 0.9 * math.sin(math.pi * ph) - 1.2 * ph * ph, -5.85 + 0.25 * ph); o.scale = (0.7, 0.7, 0.7)
        o.rotation_euler = (0.8 * ph, 2.5 * ph * (1 if k % 2 else -1), 1.5 * ph); o.hide_render = False
    mins = (f - 403) * (6 + 30 * FXS.get('spin', 0)); set_clock(LCLK, mins)
ANIM['loop'] = anim_loop

# ================================================================== THE PHONE FEED ==================================================================
SET_X['phone'] = 240; PH = grp('set_phone', (240, 0, 0)); SETS['phone'] = PH
SET_LOOK['phone'] = ('#3a2a5a', 0.6, 1.3, (1.0, 0.92, 0.95))
obj('pfloor', g_plane(14, 10), mat_toon('#4a3a6a'), (0, 0, -1), (-P2, 0, 0), PH, ink=0)
HX0, HX1, HY0, HY1, WZ = 0.15, 1.65, 0.25, 2.95, -2.75
PW = mat_tex('pwall', rep=(2, 2))
for (x0, x1, y0, y1) in ((-6, HX0, 0, 6), (HX1, 7, 0, 6), (HX0, HX1, 0, HY0), (HX0, HX1, HY1, 6)):
    obj('pwall', g_box(x1 - x0, y1 - y0, 0.1), PW, ((x0 + x1) / 2, (y0 + y1) / 2, WZ - 0.05), parent=PH, ink=0)
BZ = mat_toon('#15151a', 0.25, 0.6)
obj('bez', beams([((HX0 - 0.07, HY0 - 0.07, WZ + 0.02), (HX1 + 0.07, HY0 - 0.07, WZ + 0.02)), ((HX0 - 0.07, HY1 + 0.07, WZ + 0.02), (HX1 + 0.07, HY1 + 0.07, WZ + 0.02)),
                  ((HX0 - 0.07, HY0 - 0.07, WZ + 0.02), (HX0 - 0.07, HY1 + 0.07, WZ + 0.02)), ((HX1 + 0.07, HY0 - 0.07, WZ + 0.02), (HX1 + 0.07, HY1 + 0.07, WZ + 0.02))], 0.1), BZ, parent=PH, ink=0.006)
obj('notch', g_rbox(0.4, 0.08, 0.06, 0.03, 2), BZ, (0.9, HY1 - 0.03, WZ + 0.03), parent=PH, ink=0)
for y_ in (2.2, 1.8): obj('pbtn', g_box(0.05, 0.25, 0.06), BZ, (HX1 + 0.2, y_, WZ + 0.02), parent=PH, ink=0.003, share='pbtn')
obj('sbar', g_plane(1.5, 0.16), mat_tex('statusbar', unlit=True), (0.9, HY1 - 0.09, WZ + 0.06), parent=PH, ink=0)
obj('lbar', g_plane(1.5, 0.26), mat_tex('likebar', unlit=True), (0.9, HY0 + 0.14, WZ + 0.06), parent=PH, ink=0)
STRIP = grp('strip', (0, 0, 0), parent=PH)
for k, tx in enumerate(('wedding', 'paris', 'puproom')):
    cx = 0.9 + 1.8 * k
    obj('vbd', g_plane(1.75, 2.9), mat_tex(tx, unlit=True), (cx, 1.6, -3.6), parent=STRIP, ink=0)
    obj('vfl', g_plane(1.75, 0.9), mat_toon(['#e8f0d8', '#c8b890', '#b88a5a'][k]), (cx, 0.3, -3.15), (-P2, 0, 0), STRIP, ink=0)
CONF = [obj('conf', g_plane(0.04, 0.025), mat_toon(['#e8506a', '#f6f1e6', '#f2c230', '#9fd0e8'][k % 4]), parent=STRIP, ink=0, shadow=False, share='conf%d' % (k % 4)) for k in range(18)]
# the sofa-sized puppy next to the actual sofa
PX = 0.9 + 3.6
SOFA = grp('sofa', (PX + 0.45, 0.3, -3.3), parent=STRIP)
obj('sfs', g_rbox(0.58, 0.18, 0.32, 0.04, 2), mat_toon('#c0392b'), (0, 0.12, 0), parent=SOFA, ink=0.004)
obj('sfb', g_rbox(0.58, 0.24, 0.1, 0.04, 2), mat_toon('#a8302a'), (0, 0.3, -0.14), parent=SOFA, ink=0.004)
for s_ in (-1, 1): obj('sfa', g_rbox(0.08, 0.26, 0.32, 0.03, 2), mat_toon('#a8302a'), (s_ * 0.3, 0.16, 0), parent=SOFA, ink=0.004, share='sfa')
PUP = grp('pup', (PX - 0.1, 0.3, -3.2), parent=STRIP); PM_ = mat_toon('#e2b06a', 0.5, 0.2)
o_ = obj('pbody', g_sphere(1.0, 16, 12), PM_, (0, 0.24, 0), parent=PUP, ink=0.006, smooth=True); o_.scale = (0.3, 0.17, 0.16)
PHEAD = grp('phead', (0.3, 0.4, 0.02), parent=PUP)
o_ = obj('phd', g_sphere(1.0, 14, 10), PM_, parent=PHEAD, ink=0.005, smooth=True); o_.scale = (0.14, 0.13, 0.13)
for s_ in (-1, 1): o_ = obj('pear', g_sphere(1.0, 10, 8), mat_toon('#a8743a'), (0.0, 0.05, s_ * 0.12), (s_ * 0.5, 0, 0), PHEAD, ink=0.003, smooth=True, share='pear'); o_.scale = (0.05, 0.1, 0.03)
for s_ in (-1, 1): obj('peye', g_sphere(0.018, 8, 6), mat_toon('#2b1f1c'), (0.1, 0.03, s_ * 0.05), parent=PHEAD, ink=0, share='peye')
obj('pnose', g_sphere(0.025, 8, 6), mat_toon('#2b1f1c'), (0.14, -0.01, 0), parent=PHEAD, ink=0)
for sx in (-1, 1):
    for sz in (-1, 1): obj('pleg', g_cyl(0.035, 0.035, 0.14, 10), PM_, (sx * 0.17, 0.07, sz * 0.09), parent=PUP, ink=0.003, share='pleg')
PTAIL = grp('ptail', (-0.29, 0.3, 0), parent=PUP); obj('ptl', g_cyl(0.02, 0.012, 0.16, 8), PM_, (0, 0.08, 0), parent=PTAIL, ink=0.003)
HEARTS = [heart3d(PH, ['#e8506a', '#ff8fb0', '#f2c230'][k % 3], 0.8 + 0.3 * (k % 2), 'phrt%d' % k) for k in range(8)]
obj('bean', g_sphere(1.0, 16, 12), mat_toon('#f2c230'), (-1.7, 0.3, -1.9), parent=PH, ink=0.006, smooth=True).scale = (0.4, 0.3, 0.38)
obj('flamp', g_cyl(0.015, 0.015, 1.6, 8), mat_toon('#2b2a33'), (-2.1, 0.8, -2.3), parent=PH, ink=0.002)
obj('flsh', g_cone(0.18, 0.22, 16, True), mat_toon('#f6f1e6', 0.4, 0.2, '#fff0c0', 0.6), (-2.1, 1.65, -2.3), parent=PH, ink=0.004)
lamp(PH, -2.1, 1.55, -2.1, energy=40, col=(1.0, 0.85, 0.6), r=0.3)
SCRL = lamp(PH, 0.9, 1.6, -2.3, energy=120, col=(0.95, 0.97, 1.0), r=1.0)
lamp(PH, -0.5, 2.6, 0.5, energy=120, col=(1.0, 0.92, 0.9), r=1.5)

def anim_phone(f):
    sw = FXS.get('swipe', 0); STRIP.location = (sw, 0, 0)
    for k, o in enumerate(STRIP.children):
        pass
    cf = FXS.get('conf', -1)
    for k, o in enumerate(CONF):
        if cf < 0: o.hide_render = True; continue
        o.hide_render = False; ph = (cf * 1.6 + k / len(CONF)) % 1.0
        o.location = (0.9 - 0.65 + (k * 0.37) % 1.3, 2.9 - 2.5 * ph, -3.2 + 0.1 * math.sin(k)); o.rotation_euler = (f * 0.2 + k, f * 0.15, k)
    PTAIL.rotation_euler = (0, 0, 0.6 * math.sin(f * 0.9)); PHEAD.rotation_euler = (0, 0.15 * math.sin(f * 0.13), 0.08 * math.sin(f * 0.3))
    lk = FXS.get('likes', 0)
    for k, H in enumerate(HEARTS):
        ph = ((f * 0.02) + k / len(HEARTS)) % 1.0; on = lk > 0 and f > 560
        show(H, on)
        if on: H.location = (0.9 + 0.95 * math.sin(k * 2.1) + 0.08 * math.sin(f * 0.1 + k), 0.5 + 2.6 * ph, -2.55); s_ = 0.6 + 0.8 * math.sin(math.pi * ph); H.scale = (s_, s_, s_); H.rotation_euler = (0, 0, 0.3 * math.sin(f * 0.1 + k))
    SCRL.data.energy = 110 + 25 * math.sin(f * 0.3)
ANIM['phone'] = anim_phone
