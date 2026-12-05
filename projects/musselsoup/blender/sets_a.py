
# ---------- shared builders ----------
def pot3d(parent, loc, r=0.2, h=0.24, name='pot'):
    G = grp(name, loc, parent=parent)
    obj('potb', lathe([(0.0, 0.0), (r * 0.92, 0.0), (r, 0.03), (r, h), (r * 1.06, h + 0.01), (r * 0.96, h + 0.02)], 24, caps=False), mat_toon('#b6bec7', 0.25, 0.7), parent=G, ink=0.006, smooth=True, share=name + 'b')
    obj('potbot', g_circle(r * 0.95, 24), mat_toon('#8a929b'), (0, 0.005, 0), (-P2, 0, 0), G, ink=0, share=name + 'bot')
    SOUP = obj('potsoup', g_circle(r * 0.96, 24), mat_toon('#e08a3a', 0.4, 0.3, '#e08a3a', 0.15), (0, h * 0.8, 0), (-P2, 0, 0), G, ink=0, share=name + 'soup')
    for s_ in (-1, 1): obj('poth', g_torus(0.045, 0.012, 12, 6, math.pi), mat_toon('#2b2a33'), (s_ * (r + 0.02), h * 0.8, 0), (P2, 0, -s_ * P2), G, ink=0.003, share=name + 'h')
    SH = []
    for k in range(6):
        a_ = k * 1.05; SH.append(obj('psh', g_sphere(1.0, 10, 8), mat_toon('#23264a', 0.3, 0.5), (math.cos(a_) * r * 0.55, h * 0.84, math.sin(a_) * r * 0.55), (0, a_, 0.3), G, ink=0.003, smooth=True, share='musselshell'))
        SH[-1].scale = (0.055, 0.025, 0.03)
    return {'g': G, 'soup': SOUP, 'shells': SH, 'r': r, 'h': h}
MUS_M = mat_toon('#23264a', 0.3, 0.5); SOUP_M = mat_toon('#e8963e', 0.35, 0.35, '#e8963e', 0.2)
def stream_pool(parent, n=12):
    P_ = []
    for k in range(n):
        if k % 3 == 2: o = obj('sm', g_sphere(1.0, 10, 8), MUS_M, parent=parent, ink=0.003, smooth=True, share='musselshell'); o['sc'] = (0.06, 0.025, 0.035)
        else: o = obj('sb', g_sphere(1.0, 10, 8), SOUP_M, parent=parent, ink=0.002, smooth=True, share='soupblob'); s_ = 0.035 + 0.02 * (k % 2); o['sc'] = (s_, s_ * 1.3, s_)
        o.hide_render = True; P_.append(o)
    return P_
def run_stream(pool, lip, land, u, f, spread=0.15):
    """liquid + mussels arcing from the pot lip down to the sea; u in [0,1) = pour phase"""
    if u <= 0 or u >= 1:
        for o in pool: o.hide_render = True
        return
    n = len(pool)
    for k, o in enumerate(pool):
        t = ((f * 0.045 + k / n) % 1.0)
        if u < 0.08 and t > u / 0.08: o.hide_render = True; continue
        o.hide_render = False
        x = lerp(lip[0], land[0], t) + math.sin(k * 2.1) * spread * t; z = lerp(lip[2], land[2], t) + math.cos(k * 1.7) * spread * t
        y = lerp(lip[1], land[1], t) + 0.35 * math.sin(math.pi * t) * (1 - t)
        o.location = (x, y, z); sc = o['sc']; o.scale = sc; o.rotation_euler = (f * 0.3 + k, k, f * 0.2)
def splash_pool(parent, n=8):
    m = mat_fade('#f6f1e6'); set_alpha(m, 0.85)
    R_ = obj('splr', g_torus(1.0, 0.05, 32, 6), m, parent=parent, ink=0, shadow=False); R_.rotation_euler = (P2, 0, 0); R_.hide_render = True
    D_ = [obj('spld', g_sphere(0.03, 8, 6), mat_toon('#f6f1e6'), parent=parent, ink=0.002, share='spld') for _ in range(n)]
    for d in D_: d.hide_render = True
    return {'r': R_, 'd': D_}
def run_splash(S_, c, f, on=True, sp=0.05):
    if not on:
        S_['r'].hide_render = True
        for d in S_['d']: d.hide_render = True
        return
    ph = (f * sp) % 1.0; S_['r'].hide_render = False; S_['r'].location = (c[0], c[1] + 0.01, c[2]); s_ = 0.1 + 0.45 * ph; S_['r'].scale = (s_, s_, s_ * 0.6)
    for k, d in enumerate(S_['d']):
        a_ = k * 0.785; d.hide_render = False
        d.location = (c[0] + math.cos(a_) * 0.25 * ph, c[1] + 0.5 * math.sin(math.pi * ph) * (0.6 + 0.4 * (k % 2)), c[2] + math.sin(a_) * 0.25 * ph)
def bucket3d(parent, loc, name='bkt'):
    G = grp(name, loc, parent=parent)
    obj('bkb', lathe([(0.0, 0.0), (0.13, 0.0), (0.16, 0.3), (0.165, 0.31)], 20, caps=False), mat_toon('#8a97a6', 0.3, 0.6), parent=G, ink=0.004, smooth=True, share='bkb')
    obj('bkbot', g_circle(0.13, 20), mat_toon('#6a7480'), (0, 0.004, 0), (-P2, 0, 0), G, ink=0, share='bkbot')
    obj('bkh', g_torus(0.16, 0.008, 20, 5, math.pi), mat_toon('#2b2a33'), (0, 0.3, 0), (0, 0, 0), G, ink=0.002, share='bkh')
    HEAP = grp('heap', (0, 0.05, 0), parent=G)
    for k in range(9):
        a_ = k * 0.7; r_ = 0.04 + 0.06 * (k % 3) / 2
        o = obj('hm', g_sphere(1.0, 10, 8), MUS_M, (math.cos(a_) * r_, 0.02 * (k % 3), math.sin(a_) * r_), (0, a_, 0.4), HEAP, ink=0.002, smooth=True, share='musselshell'); o.scale = (0.05, 0.022, 0.03)
    return {'g': G, 'heap': HEAP}
def clock3d(parent, loc, r=0.22):
    G = grp('clk', loc, parent=parent)
    obj('clkr', g_torus(r, 0.025, 32, 8), mat_toon('#2b2a33'), (0, 0, 0.0), parent=G, ink=0.003)
    obj('clkf', g_circle(r, 32), mat_tex('clockface', unlit=True), (0, 0, 0.005), parent=G, ink=0)
    HR = grp('hr', (0, 0, 0.02), parent=G); obj('hrh', g_box(0.022, r * 0.55, 0.01), mat_toon('#2b2a33'), (0, r * 0.25, 0), parent=HR, ink=0)
    MN = grp('mn', (0, 0, 0.03), parent=G); obj('mnh', g_box(0.014, r * 0.82, 0.01), mat_toon('#d23a32'), (0, r * 0.38, 0), parent=MN, ink=0)
    return HR, MN
def set_clock(HR, MN, minutes):
    MN.rotation_euler = (0, 0, -minutes / 60.0 * 2 * math.pi); HR.rotation_euler = (0, 0, -(3 + minutes / 60.0) / 12.0 * 2 * math.pi)
def puff_pool(parent, n=6, col='#f6f3ee'):
    out = []
    for k in range(n):
        m = mat_fade(col); o = obj('stm', g_sphere(1.0, 12, 8), m, parent=parent, ink=0, smooth=True, shadow=False); o.hide_render = True; out.append({'o': o, 'm': m})
    return out
def run_steam(pool, c, f, on=True, drift=(0.0, 0.0), size=0.09, rise=0.7):
    for k, p in enumerate(pool):
        o = p['o']
        if not on: o.hide_render = True; continue
        ph = ((f * 0.02) + k / len(pool)) % 1.0; o.hide_render = False
        o.location = (c[0] + drift[0] * ph + 0.05 * math.sin(f * 0.1 + k), c[1] + rise * ph, c[2] + drift[1] * ph)
        s_ = size * (0.5 + 1.5 * ph); o.scale = (s_, s_, s_); set_alpha(p['m'], 0.55 * (1 - ph))
def sign(parent, name, tex, w, h, loc, rot=(0, 0, 0), frame='#2b2a33'):
    G = grp(name, loc, rot, parent)
    obj(name + 'f', g_box(w + 0.05, h + 0.05, 0.03), mat_toon(frame), (0, 0, -0.02), parent=G, ink=0.004)
    obj(name + 'p', g_plane(w, h), mat_tex(tex, unlit=True), (0, 0, 0.0), parent=G, ink=0)
    return G
def bird(parent):
    G = grp('gull', parent=parent)
    obj('gb', g_sphere(1.0, 10, 8), mat_toon('#f6f3ee'), parent=G, ink=0.003, smooth=True, share='gb').scale = (0.09, 0.06, 0.05)
    obj('gk', g_cone(0.015, 0.05, 6), mat_toon('#f2b733'), (0.1, 0.0, 0), (0, 0, -P2), G, ink=0.002, share='gk')
    W_ = [obj('gw', g_box(0.04, 0.008, 0.22), mat_toon('#d8dce2'), (0, 0.02, s * 0.12), parent=G, ink=0.002, share='gw') for s in (-1, 1)]
    return G, W_

# ================================================================== THE HARBOR (the red bay) ==================================================================
SET_X['harbor'] = 0; HB = grp('set_harbor', (0, 0, 0)); SETS['harbor'] = HB
SET_LOOK['harbor'] = ('#d6ecfa', 0.85, 2.2, (1.0, 0.95, 0.86))
obj('hsky', g_plane(130, 44), mat_tex('sky', unlit=True), (0, 9, -46), parent=HB, ink=0, shadow=False)
obj('hsky2', g_plane(130, 44), mat_toon('#cbe8f8', 0.9, 0.1, '#cbe8f8', 0.8), (0, 9, 30), (0, math.pi, 0), HB, ink=0, shadow=False)
obj('seab', g_plane(130, 90), mat_tex('seablue', rep=(26, 18)), (0, -0.46, -2), (-P2, 0, 0), HB, ink=0)
REDG = grp('redtide', (0, -0.445, 0), parent=HB)
REDP = obj('sear', g_plane(130, 50), mat_tex('seared', rep=(26, 10)), (0, 0, -25), (-P2, 0, 0), REDG, ink=0)
# pier deck, pilings, bollards
obj('deck', g_box(10, 0.15, 2.4), mat_tex('deck', rep=(5, 1)), (0, -0.075, -0.6), parent=HB, ink=0.006)
obj('deckedge', g_box(10.1, 0.08, 0.1), mat_toon('#7a5030'), (0, -0.02, -1.82), parent=HB, ink=0.004)
for k in range(8):
    x_ = -4.6 + k * 1.3
    obj('pile', g_cyl(0.09, 0.11, 1.2, 12), mat_toon('#6a4a2e'), (x_, -0.5, -1.75), parent=HB, ink=0.004, share='pile')
    if k % 2 == 0: obj('boll', g_cyl(0.07, 0.08, 0.28, 12), mat_toon('#2b2a33', 0.4, 0.4), (x_, 0.14, -1.6), parent=HB, ink=0.004, share='boll')
obj('rope', g_tube([(-4.6, 0.2, -1.6), (-4.0, 0.05, -1.9), (-3.4, -0.3, -2.2), (-3.0, -0.44, -2.6)], 0.018, 6), mat_toon('#d8c08a'), parent=HB, ink=0.002)
# quay + village
obj('quay', g_box(40, 0.6, 12), mat_tex('quay', rep=(16, 5)), (0, -0.3, 6.6), parent=HB, ink=0.004)
obj('quaywall', g_box(40, 0.9, 0.3), mat_toon('#a89c86'), (0, -0.5, 0.6), parent=HB, ink=0.004)
FACS = ['fac1', 'fac2', 'fac3', 'fac4']
for k in range(7):
    x_ = -10.8 + k * 3.6; hgt = 4.4 + 0.8 * (k % 3); fz = 7.2
    obj('hbody', g_box(3.5, hgt, 3.0), mat_toon(['#f2d27a', '#e89a7a', '#9fd0c8', '#f4efe2'][k % 4]), (x_, hgt / 2, fz + 1.5), parent=HB, ink=0.006)
    obj('hfac', g_plane(3.5, hgt), mat_tex(FACS[k % 4]), (x_, hgt / 2, fz - 0.01), (0, math.pi, 0), HB, ink=0)
    for s_ in (-1, 1): obj('hroof', g_box(3.7, 0.12, 1.9), mat_tex('roof', rep=(3, 2)), (x_, hgt + 0.45, fz + 1.5 + s_ * 0.75), (s_ * 0.5, 0, 0), HB, ink=0.005, share='hroof')
    obj('chim', g_box(0.3, 0.8, 0.3), mat_toon('#c4532e'), (x_ + 0.9, hgt + 0.7, fz + 1.2), parent=HB, ink=0.004, share='chim')
sign(HB, 'fishsign', 'fishsign', 2.0, 0.6, (3.6, 2.6, 7.15), (0, math.pi, 0))
AWN2 = grp('awn2', (3.6, 2.1, 7.0), (0, math.pi, 0), HB)
for k in range(6): obj('awst', g_box(0.4, 0.03, 0.9), mat_toon('#d23a32' if k % 2 else '#f6f1e6'), (-1.0 + k * 0.4, 0, 0.4), (0.4, 0, 0), AWN2, ink=0.003, share='awst%d' % (k % 2))
# warning sign on the quay (nobody reads it)
WS = grp('warnsign', (4.3, 0, 0.1), (0, 0.35, 0), HB)
obj('wsp', g_cyl(0.04, 0.04, 1.4, 8), mat_toon('#6a7480'), (0, 0.7, 0), parent=WS, ink=0.003)
sign(WS, 'warn', 'warn', 0.75, 0.52, (0, 1.45, 0.03), frame='#d23a32')
# crates, barrels, nets, lamp, buoys
for (x_, z_, r_) in ((-4.6, 0.0, 0.2), (-4.1, -0.2, -0.3), (4.9, -0.5, 0.1)):
    obj('crate', g_rbox(0.5, 0.42, 0.5, 0.02, 2), mat_toon('#b07a45'), (x_, 0.21, z_), (0, r_, 0), HB, ink=0.005, share='crate')
for (x_, z_) in ((-4.8, -0.9), (5.3, 0.2)):
    obj('barrel', lathe([(0.0, 0.0), (0.2, 0.0), (0.24, 0.3), (0.2, 0.6), (0.0, 0.6)], 16), mat_toon('#7a4a2a'), (x_, 0, z_), parent=HB, ink=0.005, smooth=True, share='barrel')
    for y_ in (0.12, 0.48): obj('bhoop', g_torus(0.215, 0.012, 20, 4), mat_toon('#3a3a42'), (x_, y_, z_), (P2, 0, 0), HB, ink=0, share='bhoop')
obj('netp', g_plane(1.6, 1.0), mat_tex('net', alpha=True), (-3.6, 0.02, 0.2), (-P2 + 0.05, 0, 0.3), HB, ink=0, shadow=False)
for (x_, z_) in ((-5.6, 0.3), (5.8, -0.3)):
    lp = grp('lpost', (x_, 0, z_), parent=HB)
    obj('lpp', g_cyl(0.05, 0.07, 3.4, 10), mat_toon('#2b3a4a', 0.3, 0.6), (0, 1.7, 0), parent=lp, ink=0.003, share='lpp')
    obj('lph', g_rbox(0.3, 0.24, 0.3, 0.05, 2), mat_toon('#2b3a4a', 0.3, 0.6), (0, 3.45, 0), parent=lp, ink=0.003, share='lph')
BUOYS = []
for k, (x_, z_) in enumerate(((-2.2, -3.4), (1.8, -4.2), (4.0, -2.9), (-5.0, -5.5))):
    b_ = grp('buoy', (x_, -0.45, z_), parent=HB)
    obj('by', g_sphere(0.16, 14, 10), mat_toon('#e2453c' if k % 2 else '#f6f1e6'), (0, 0.06, 0), parent=b_, ink=0.004, smooth=True, share='by%d' % (k % 2))
    obj('byp', g_cyl(0.02, 0.02, 0.35, 6), mat_toon('#2b2a33'), (0, 0.3, 0), parent=b_, ink=0.002, share='byp'); BUOYS.append(b_)
# boats
BOATS = []
for k, (x_, z_, col) in enumerate(((-3.4, -5.2, '#2f5aa0'), (3.8, -6.6, '#d23a32'), (-7.5, -9.0, '#2f8f6a'))):
    bt = grp('boat', (x_, -0.42, z_), (0, 0.3 * (k - 1), 0), HB)
    obj('hull', g_rbox(2.6, 0.45, 1.0, 0.18, 3, 0.9, 1.0), mat_toon(col), (0, 0.15, 0), parent=bt, ink=0.008)
    obj('rim', g_rbox(2.62, 0.06, 1.02, 0.03, 2), mat_toon('#f6f1e6'), (0, 0.38, 0), parent=bt, ink=0.004)
    obj('cab', g_rbox(0.8, 0.5, 0.7, 0.05, 2), mat_toon('#f6f1e6'), (-0.4, 0.65, 0), parent=bt, ink=0.005)
    obj('cabw', g_box(0.5, 0.2, 0.72), mat_toon('#3a4a6a', 0.2, 0.5), (-0.4, 0.75, 0), parent=bt, ink=0)
    obj('mast', g_cyl(0.03, 0.035, 1.8, 8), mat_toon('#7a5030'), (0.4, 1.2, 0), parent=bt, ink=0.003)
    obj('flag', g_plane(0.3, 0.18), mat_toon('#f2c230'), (0.56, 2.0, 0), parent=bt, ink=0.002)
    BOATS.append(bt)
# mussel rocks at the pier's left end
ROCK = grp('rocks', (-4.6, -0.45, -2.5), parent=HB)
for k in range(7):
    o = obj('rk', g_sphere(1.0, 12, 8), mat_toon('#7a7f86'), (math.cos(k * 0.9) * 0.5, 0.1, math.sin(k * 0.9) * 0.35), (k, 0, 0), ROCK, ink=0.005, smooth=True, share='rk'); o.scale = (0.4, 0.28, 0.32)
for k in range(16):
    a_ = k * 0.4; o = obj('rm', g_sphere(1.0, 10, 8), MUS_M, (math.cos(a_) * 0.6, 0.3 + 0.05 * (k % 3), math.sin(a_) * 0.42), (0, a_, 0.6), ROCK, ink=0.002, smooth=True, share='musselshell'); o.scale = (0.06, 0.025, 0.035)
# props of the story
HPOT = pot3d(HB, (0.45, 0.0, -1.0), 0.2, 0.24, 'hpot')
HSTREAM = stream_pool(HB, 14); HSPL = splash_pool(HB)
HSTEAM = puff_pool(HB, 6)
BK1 = bucket3d(HB, (-3.05, 0, -1.1), 'bk1'); BK2 = bucket3d(HB, (-2.75, 0, -1.25), 'bk2')
ENDPOTS = [pot3d(HB, (-3 + k, 0, -1.62), 0.17, 0.22, 'epot%d' % k) for k in range(7)]
ENDSTREAMS = [stream_pool(HB, 8) for k in range(7)]; ENDSPL = [splash_pool(HB, 4) for k in range(7)]
BLUSH = []
for k in range(4):
    m = mat_fade('#ff8fb0', emit=True); o = obj('blush', g_torus(1.0, 0.04, 40, 6), m, parent=HB, ink=0, shadow=False); o.rotation_euler = (P2, 0, 0); o.hide_render = True; BLUSH.append({'o': o, 'm': m})
SPOONRING = []
for k in range(2):
    m = mat_fade('#ff3a2a', emit=True); o = obj('sring', g_torus(1.0, 0.05, 32, 6), m, parent=HB, ink=0, shadow=False); o.hide_render = True; SPOONRING.append({'o': o, 'm': m})
GULLS = [bird(HB) for _ in range(4)]
lamp(HB, 0.0, 3.0, 1.5, energy=140, col=(1.0, 0.95, 0.85), r=2.0)

def anim_harbor(f):
    red = FXS.get('red', 0.15)
    REDP.location = (0, 0, (-44 + 46 * red) - 25)
    for k, bt in enumerate(BOATS):
        bt.location.y = -0.42 + 0.04 * math.sin(f * 0.08 + k * 2); bt.rotation_euler = (0.04 * math.sin(f * 0.07 + k), 0.3 * (k - 1), 0.05 * math.sin(f * 0.06 + k * 1.3))
    for k, b_ in enumerate(BUOYS): b_.location.y = -0.45 + 0.05 * math.sin(f * 0.1 + k * 1.7); b_.rotation_euler = (0.15 * math.sin(f * 0.09 + k), 0, 0.15 * math.cos(f * 0.08 + k))
    for k, (G, W_) in enumerate(GULLS):
        a_ = f * 0.012 + k * 1.57; G.location = (math.cos(a_) * (4 + k), 3.4 + 0.6 * math.sin(f * 0.03 + k), -4 + math.sin(a_) * 2.5); G.rotation_euler = (0, -a_ + P2, 0.2)
        for s_, w in zip((-1, 1), W_): w.rotation_euler = (s_ * 0.6 * math.sin(f * 0.5 + k), 0, 0)
    mode = FXS.get('pot', 'deck'); pu = FXS.get('pour', -1)
    show(HPOT['g'], mode != 'none')
    if mode == 'hand':
        tilt = 1.9 * M_smooth(clamp((pu + 0.1) * 3)) if pu >= 0 else 0
        HPOT['g'].location = (0.42, 0.92, -1.48); HPOT['g'].rotation_euler = (-tilt, 0, 0.15)
        HPOT['soup'].hide_render = pu > 0.85
        lip = (0.42, 0.98, -1.75); run_stream(HSTREAM, lip, (0.7, -0.44, -2.9), pu if pu < 0.92 else 0, f); run_splash(HSPL, (0.7, -0.44, -2.9), f, 0 < pu < 0.95)
    else:
        HPOT['g'].location = (0.48, 0.0, -0.95); HPOT['g'].rotation_euler = (0, 0, 0); HPOT['soup'].hide_render = False
        run_stream(HSTREAM, (0, 0, 0), (0, 0, 0), -1, f); run_splash(HSPL, (0, 0, 0), f, False)
    run_steam(HSTEAM, (0.45, 1.05, -1.5) if mode == 'hand' else (0.48, 0.3, -0.95), f, FXS.get('steam', 0) > 0, drift=(-1.6, 1.0), size=0.08, rise=0.9)
    sp = FXS.get('spoon', -1)
    for k, p in enumerate(SPOONRING):
        o = p['o']
        if sp < 0: o.hide_render = True; continue
        ph = ((f * 0.04) + k * 0.5) % 1.0; o.hide_render = False; o.location = (0.3, 1.3, -1.25); s_ = 0.05 + 0.25 * ph; o.scale = (s_, s_, s_); set_alpha(p['m'], 0.9 * (1 - ph) * min(1, sp * 2))
    b1, b2 = FXS.get('buckets', [0, 0])
    for BK, u in ((BK1, b1), (BK2, b2)): BK['heap'].scale = (max(0.01, u), max(0.01, u), max(0.01, u)); BK['heap'].location = (0, 0.05 + 0.2 * u, 0)
    bl = FXS.get('blush', -1)
    for k, p in enumerate(BLUSH):
        o = p['o']
        if bl < 0: o.hide_render = True; continue
        ph = ((f * 0.03) + k * 0.25) % 1.0; o.hide_render = False; o.location = (1.4 + 0.8 * (k % 2), -0.43, -3.2 - 0.6 * k); s_ = 0.2 + 1.4 * ph; o.scale = (s_, s_, s_); set_alpha(p['m'], 0.8 * (1 - ph) * bl)
    end = FXS.get('end', 0); pours = FXS.get('pours', [0] * 7)
    for k in range(7):
        P_ = ENDPOTS[k]; show(P_['g'], end > 0); u = pours[k] if end else 0
        if not end: run_stream(ENDSTREAMS[k], (0, 0, 0), (0, 0, 0), -1, f); run_splash(ENDSPL[k], (0, 0, 0), f, False); continue
        tilt = 1.9 * M_smooth(clamp(u * 3)); P_['g'].location = (-3 + k + 0.15, 0.9, -1.5); P_['g'].rotation_euler = (-tilt, 0, 0.1 * math.sin(k))
        P_['soup'].hide_render = u > 0.85
        run_stream(ENDSTREAMS[k], (-3 + k + 0.15, 0.95, -1.75), (-3 + k + 0.35, -0.44, -2.9), u if 0.05 < u < 0.92 else 0, f + k * 7, 0.1)
        run_splash(ENDSPL[k], (-3 + k + 0.35, -0.44, -2.9), f + k * 5, 0.1 < u < 0.97)
ANIM['harbor'] = anim_harbor

# ================================================================== DARIO'S KITCHEN ==================================================================
SET_X['kitchen'] = 120; KT = grp('set_kitchen', (120, 0, 0)); SETS['kitchen'] = KT
SET_LOOK['kitchen'] = ('#fff0d8', 0.7, 1.4, (1.0, 0.92, 0.8))
KR = grp('kroom', (0, 0, -1.0), parent=KT)
room(KR, 7.0, 6.0, 2.8, mat_tex('kwall', rep=(3, 1)), mat_tex('kfloor', rep=(10, 8)), '#f2e2c4', '#7a5030')
for k in range(5): obj('beam', g_box(7.0, 0.16, 0.18), mat_toon('#7a5030'), (0, 2.7, -3.6 + k * 1.2), parent=KT, ink=0.004, share='kbeam')
# stove + big pot + hood
obj('stove', g_rbox(1.1, 0.86, 0.65, 0.03, 2), mat_toon('#2f5aa0'), (-2.2, 0.43, -3.55), parent=KT, ink=0.006)
obj('ovdoor', g_box(0.8, 0.45, 0.02), mat_toon('#1c3a6a'), (-2.2, 0.35, -3.22), parent=KT, ink=0.003)
obj('ovh', g_cyl(0.015, 0.015, 0.6, 6), mat_toon('#c3cad3'), (-2.2, 0.62, -3.2), (0, 0, P2), KT, ink=0.002)
for s_ in (-1, 1): obj('burn', g_torus(0.12, 0.015, 20, 4), mat_toon('#2b2a33'), (-2.2 + s_ * 0.28, 0.87, -3.55), (P2, 0, 0), KT, ink=0, share='burn')
FLAMES = [obj('flame', g_cone(0.03, 0.08, 8), mat_emit('#5aa0ff', 3), (-2.2 + math.cos(k * 0.9) * 0.14, 0.9, -3.55 + math.sin(k * 0.9) * 0.14), parent=KT, ink=0, share='flame', shadow=False) for k in range(7)]
obj('hood', g_cyl(0.18, 0.45, 0.45, 4), mat_toon('#c3cad3', 0.3, 0.6), (-2.2, 2.25, -3.6), (0, 0.785, 0), KT, ink=0.005)
KPOT = pot3d(KT, (-2.2, 0.88, -3.55), 0.27, 0.34, 'kpot')
KLID = obj('klid', g_cyl(0.02, 0.28, 0.06, 24), mat_toon('#c3cad3', 0.25, 0.7), (-2.2, 1.26, -3.55), (0.35, 0, 0.2), KT, ink=0.004)
KBUB = [obj('kbub', g_sphere(1.0, 10, 8), mat_toon('#f2a85a', 0.3, 0.3), parent=KT, ink=0.002, smooth=True, share='kbub') for _ in range(8)]
KSTEAM = puff_pool(KT, 7)
# clock, window, poster, shelves
KHR, KMN = clock3d(KT, (-0.8, 2.15, -3.97), 0.22)
obj('kwin', g_plane(1.2, 0.9), mat_tex('redbay', unlit=True), (1.8, 1.6, -3.985), parent=KT, ink=0)
obj('kwinf', beams([((1.2, 1.15, -3.95), (2.4, 1.15, -3.95)), ((1.2, 2.05, -3.95), (2.4, 2.05, -3.95)), ((1.2, 1.15, -3.95), (1.2, 2.05, -3.95)), ((2.4, 1.15, -3.95), (2.4, 2.05, -3.95)), ((1.8, 1.15, -3.95), (1.8, 2.05, -3.95))], 0.035), mat_toon('#f6f1e6'), parent=KT, ink=0.003)
obj('ksill', g_box(1.4, 0.06, 0.2), mat_toon('#f6f1e6'), (1.8, 1.1, -3.9), parent=KT, ink=0.003)
for s_ in (-1, 1): obj('curt', g_rbox(0.3, 1.1, 0.06, 0.02, 2), mat_tex('cloth', rep=(1, 3)), (1.8 + s_ * 0.75, 1.6, -3.9), parent=KT, ink=0.004, share='curt')
for k in range(3): obj('plant', g_sphere(0.09, 10, 8), mat_toon('#4f9a4a'), (1.4 + k * 0.4, 1.22, -3.88), parent=KT, ink=0.003, smooth=True, share='kplant')
sign(KT, 'fest', 'festival', 0.5, 0.7, (0.15, 1.5, -3.96), frame='#7a5030')
obj('kshelf', g_box(1.2, 0.05, 0.25), mat_toon('#7a5030'), (-0.8, 1.55, -3.85), parent=KT, ink=0.004)
for k in range(5): obj('jar', g_cyl(0.06, 0.06, 0.18 + 0.04 * (k % 2), 12), mat_toon(['#f2c230', '#d23a32', '#4f9a4a'][k % 3], 0.3, 0.4), (-1.3 + k * 0.24, 1.67, -3.85), parent=KT, ink=0.003, share='jar%d' % (k % 2))
for k in range(3): obj('pan', g_cyl(0.13, 0.13, 0.03, 16), mat_toon('#2b2a33', 0.3, 0.5), (-3.3, 1.9 - k * 0.35, -2.6 + k * 0.4), (0, 0, P2), KT, ink=0.003, share='pan')
obj('netw', g_plane(1.4, 1.0), mat_tex('net', alpha=True), (3.47, 1.9, -2.2), (0, -P2, 0.1), KT, ink=0, shadow=False)
obj('fridge', g_rbox(0.7, 1.8, 0.65, 0.06, 3), mat_toon('#f6f1e6'), (3.0, 0.9, -3.55), parent=KT, ink=0.006)
# the table, cloth, chairs, bowls, bread, wine, candle
obj('ktop', g_box(2.6, 0.05, 0.9), mat_tex('cloth', rep=(3, 1)), (0.6, 0.74, -2.3), parent=KT, ink=0.006)
obj('kdrape', g_box(2.62, 0.18, 0.92), mat_tex('cloth', rep=(3, 1)), (0.6, 0.64, -2.3), parent=KT, ink=0.004)
for sx in (-1, 1):
    for sz in (-1, 1): obj('kleg', g_box(0.07, 0.6, 0.07), mat_toon('#7a5030'), (0.6 + sx * 1.2, 0.28, -2.3 + sz * 0.38), parent=KT, ink=0.003, share='kleg')
for x_ in (-0.5, 0.2, 0.9, 1.6):
    obj('cback', g_rbox(0.42, 0.55, 0.05, 0.02, 2), mat_toon('#a06a3a'), (x_, 0.75, -3.15), parent=KT, ink=0.004, share='cback')
obj('cbackp', g_rbox(0.05, 0.55, 0.42, 0.02, 2), mat_toon('#a06a3a'), (2.5, 0.75, -2.3), parent=KT, ink=0.004)
BOWLS = []
for k, (x_, z_) in enumerate(((-0.5, -2.5), (0.2, -2.5), (0.9, -2.5), (1.6, -2.5), (1.75, -2.25))):
    obj('bowl', lathe([(0.0, 0.0), (0.06, 0.0), (0.11, 0.06), (0.12, 0.07)], 18, caps=False), mat_toon('#f6f1e6'), (x_, 0.765, z_), parent=KT, ink=0.003, smooth=True, share='bowl')
    BOWLS.append(obj('broth', g_circle(0.1, 18), mat_toon('#e8963e', 0.4, 0.3, '#e8963e', 0.15), (x_, 0.82, z_), (-P2, 0, 0), KT, ink=0, share='broth'))
obj('bread', g_sphere(1.0, 14, 10), mat_toon('#d8a05a'), (0.55, 0.82, -2.1), parent=KT, ink=0.004, smooth=True).scale = (0.2, 0.07, 0.09)
obj('wine', lathe([(0.0, 0.0), (0.05, 0.0), (0.05, 0.2), (0.018, 0.27), (0.018, 0.34), (0.0, 0.34)], 14), mat_toon('#2f6a3a', 0.2, 0.6), (1.25, 0.765, -2.15), parent=KT, ink=0.003, smooth=True)
obj('candle', g_cyl(0.025, 0.025, 0.18, 10), mat_toon('#f6f1e6'), (0.0, 0.85, -2.15), parent=KT, ink=0.002)
KFLAME = obj('kfl', g_cone(0.018, 0.05, 8), mat_emit('#ffcf6a', 4), (0.0, 0.97, -2.15), parent=KT, ink=0, shadow=False)
obj('pend', g_cone(0.25, 0.2, 16, True), mat_toon('#d23a32'), (0.6, 2.2, -2.3), parent=KT, ink=0.004)
obj('pendc', g_cyl(0.008, 0.008, 0.5, 4), mat_toon('#2b2a33'), (0.6, 2.55, -2.3), parent=KT, ink=0)
lamp(KT, 0.6, 2.0, -2.3, energy=60, col=(1.0, 0.85, 0.6), r=0.4); lamp(KT, 0.5, 2.3, -0.5, energy=120, col=(1.0, 0.95, 0.85), r=1.5)
# Dario's spoon (falls), alarm marks
KSPOON = grp('kspoon', parent=KT)
obj('ksh', g_cyl(0.008, 0.008, 0.16, 6), mat_toon('#c3cad3', 0.2, 0.8), (0, 0.08, 0), parent=KSPOON, ink=0.002)
obj('ksb', g_sphere(1.0, 10, 8), mat_toon('#c3cad3', 0.2, 0.8), (0, 0.17, 0), parent=KSPOON, ink=0.002, smooth=True).scale = (0.03, 0.012, 0.024)
KSPL = splash_pool(KT, 6)
BANGS = []
for k in range(4):
    bg_ = grp('kbang', parent=KT); m_ = mat_toon('#ffd84a', 0.4)
    obj('kb1', g_cyl(0.05, 0.025, 0.22, 12), m_, (0, 0.14, 0), parent=bg_, ink=0.006, share='kb1'); obj('kb2', g_sphere(0.035, 10, 8), m_, (0, -0.03, 0), parent=bg_, ink=0.006, smooth=True, share='kb2')
    show(bg_, False); BANGS.append(bg_)

def anim_kitchen(f):
    set_clock(KHR, KMN, FXS.get('clock', 0))
    boil = FXS.get('boil', 0.5)
    for k, fl in enumerate(FLAMES): s_ = 0.8 + 0.4 * abs(math.sin(f * 0.6 + k)); fl.scale = (1, s_, 1)
    for k, b in enumerate(KBUB):
        ph = ((f * 0.06 * (1 + boil)) + k / 8) % 1.0; a_ = k * 0.8
        b.location = (-2.2 + math.cos(a_) * 0.15, 0.88 + 0.34 * 0.8 + 0.02 * ph, -3.55 + math.sin(a_) * 0.15); s_ = 0.02 + 0.025 * math.sin(math.pi * ph) * boil; b.scale = (s_, s_ * 0.6, s_)
    KLID.location = (-2.2 + 0.18, 1.26 + 0.02 * abs(math.sin(f * 0.9)) * boil, -3.55); KLID.rotation_euler = (0.35, 0, 0.2 + 0.05 * math.sin(f * 0.9))
    dv = FXS.get('dive', 0)
    run_steam(KSTEAM, (-2.2, 1.25, -3.55), f, FXS.get('steam', 0) > 0 and dv < 0.7, drift=(0.3, 0.3), size=0.09 + 0.05 * boil, rise=0.9)
    sv = FXS.get('served', 0)
    for k, b in enumerate(BOWLS): b.hide_render = k >= sv
    KFLAME.scale = (1, 0.8 + 0.3 * abs(math.sin(f * 0.7)), 1)
    # tingle: little sparks around Dario's mouth; numb: frost round his spoon hand
    hd = (0.2, 1.26, -2.8)
    if FXS.get('tingle', 0):
        for k, a in enumerate(AMB[:6]):
            o = a['o']; o.hide_render = False; ang = k * 1.05 + f * 0.3; r_ = 0.12 + 0.03 * math.sin(f * 0.8 + k)
            o.location = (hd[0] + math.cos(ang) * r_, hd[1] - 0.08 + math.sin(ang) * r_ * 0.6, hd[2] + 0.06); s_ = 0.012 + 0.008 * abs(math.sin(f * 0.9 + k)); o.scale = (s_, s_, s_)
    if FXS.get('numb', 0):
        for k, a in enumerate(AMB[6:12]):
            o = a['o']; o.hide_render = False; ang = k * 1.05 + f * 0.2
            o.location = (0.5 + math.cos(ang) * 0.1, 1.0 + math.sin(ang) * 0.1, -2.72); s_ = 0.015; o.scale = (s_, s_, s_)
    dr = FXS.get('drop', -1)
    show(KSPOON, dr >= 0 or FXS.get('numb', 0) > 0)
    if dr < 0: KSPOON.location = (0.52, 0.95, -2.72); KSPOON.rotation_euler = (0, 0, 0.3 + 0.15 * math.sin(f * 2.1))
    else:
        u = M_smooth(dr); KSPOON.location = (lerp(0.52, 0.22, u), lerp(0.95, 0.78, u * u), lerp(-2.72, -2.5, u)); KSPOON.rotation_euler = (1.2 * u, 0, 0.3 + 1.0 * u)
    run_splash(KSPL, (0.2, 0.82, -2.5), f, 0.85 < dr < 1, 0.08)
    bg = FXS.get('bang', -1)
    for k, B_ in enumerate(BANGS):
        show(B_, bg >= 0)
        if bg >= 0:
            x_ = (-0.5, 0.9, 1.6, 2.25)[k]; u = M_back(clamp(bg * 1.5 - k * 0.15)); B_.location = (x_, 1.95 + 0.04 * math.sin(f * 0.5 + k), -2.85 if k < 3 else -2.3); s_ = max(0.01, u); B_.scale = (s_, s_, s_)
            B_.rotation_euler = (0, 0, 0.2 * math.sin(f * 0.4 + k))
ANIM['kitchen'] = anim_kitchen
