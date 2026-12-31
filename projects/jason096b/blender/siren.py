# Siren Head: a ~40 ft emaciated forest giant. Builds a dict with the SAME keys as make_jason so pose_jason() drives it
# (shared IK skeleton; G is scaled non-uniformly: very tall and skinny). Dried leathery skin with rib ridges, a fleshy neck that turns
# into a rusty utility pole, a crossbar with two siren horns facing forward (dark mouths; a ring of teeth inside each, hidden until
# set_siren_mouth(D, open_) shows them), long thin three-fingered hands, long bare feet.
# make_siren(name) -> dict ; pose with pose_jason(D, ...) ; set_siren_mouth(D, 0..1) opens the horns (teeth + red glow).
SIREN_SC = (3.4, 5.4, 3.4)
def make_siren(name='siren'):
    D = {'name': name, 'shw': 0.15, 'pole_x': 0.2, 'arm': 0.6, 'hang_y': 0.42}; G = grp(name); D['G'] = G; G.scale = SIREN_SC
    SKN = mat_toon('#a08b72', 0.95, 0.02, emit='#a08b72', emit_s=0.12); SKd = mat_toon('#5e5143', 0.95, 0.02)
    BONE = mat_toon('#b9a88e', 0.9, 0.02); MET = mat_toon('#a3a8ab', 0.5, 0.45, emit='#a3a8ab', emit_s=0.12); RUST = mat_toon('#8a4a2a', 0.9, 0.1)
    DARK = mat_toon('#0d0b0c', 0.9, 0.0); TEETH = mat_toon('#e9e2cf', 0.6, 0.05, emit='#e9e2cf', emit_s=0.2)
    CLAW = mat_toon('#2a2420', 0.6, 0.2)
    seg = lambda k, r0, r1, M: _seg(f'{name}_{k}', r0, r1, M, G)
    D['segs'] = {'uaL': seg('uaL', 0.034, 0.028, SKN), 'uaR': seg('uaR', 0.034, 0.028, SKN),
                 'faL': seg('faL', 0.028, 0.022, SKN), 'faR': seg('faR', 0.028, 0.022, SKN),
                 'thL': seg('thL', 0.045, 0.034, SKN), 'thR': seg('thR', 0.045, 0.034, SKN),
                 'shL': seg('shL', 0.034, 0.026, SKN), 'shR': seg('shR', 0.034, 0.026, SKN),
                 'neck': seg('neck', 0.05, 0.04, SKN)}
    D['knobs'] = {k: _o(f'{name}_{k}', g_sphere(r, 12, 8), M, parent=G, smooth=True, ink=0.004)
                  for k, r, M in (('elL', 0.036, SKd), ('elR', 0.036, SKd), ('knL', 0.048, SKd), ('knR', 0.048, SKd))}
    for sd in 'LR': D['knobs']['cf' + sd] = _o(f'{name}_cf{sd}', g_cyl(0.001, 0.001, 0.001, 6), SKd, parent=G, ink=0)
    # torso: narrow sunken ribcage with rib ridges, hollow belly, small hips
    D['chest'] = grp(name + '_chest', parent=G)
    _o(name + '_torso', _ell(1.0, (0.13, 0.33, 0.085)), SKN, parent=D['chest'], smooth=True, ink=0.005)
    _o(name + '_belly', _ell(1.0, (0.1, 0.1, 0.07)), SKd, loc=(0, -0.24, 0.0), parent=D['chest'], smooth=True, ink=0.004)
    for i in range(6):   # ribs: flattened rings wrapping the front of the chest
        y = 0.2 - i * 0.065; r = 0.152 - abs(i - 1.5) * 0.008
        _o(f'{name}_rib{i}', _ell(1.0, (r, 0.012, 0.102)), BONE, loc=(0, y, 0.004), parent=D['chest'], smooth=True, ink=0.003)
    _o(name + '_sternum', _ell(1.0, (0.018, 0.16, 0.012)), BONE, loc=(0, 0.08, 0.1), parent=D['chest'], smooth=True, ink=0.003)
    for sx in (-1, 1): _o(name + '_shoulder', _ell(1.0, (0.05, 0.04, 0.05)), SKd, loc=(sx * 0.15, 0.24, 0), parent=D['chest'], smooth=True, ink=0.004)
    D['pelvis'] = _o(name + '_pel', _ell(1.0, (0.12, 0.09, 0.08)), SKd, parent=G, smooth=True, ink=0.005)
    D['belt'] = _o(name + '_belt', g_cyl(0.09, 0.11, 0.08, 16), SKN, parent=G, smooth=True, ink=0.004)
    # head: the fleshy neck rises into a rusty pole; crossbar; two siren horns facing forward
    D['head'] = grp(name + '_head', parent=G)
    _o(name + '_neckflesh', g_cyl(0.035, 0.05, 0.5, 14), SKN, loc=(0, 0.03, 0), parent=D['head'], smooth=True, ink=0.004)
    _o(name + '_pole', g_cyl(0.028, 0.032, 0.46, 14), MET, loc=(0, 0.49, 0), parent=D['head'], smooth=True, ink=0.004)
    for y, h in ((0.33, 0.05), (0.52, 0.03)): _o(name + '_rustband', g_cyl(0.034, 0.034, h, 14), RUST, loc=(0, y, 0), parent=D['head'], smooth=True, ink=0.002)
    HR = grp(name + '_hornroot', parent=D['head']); HR.scale = (1.0, SIREN_SC[0] / SIREN_SC[1], 1.0); K_ = SIREN_SC[1] / SIREN_SC[0]
    _o(name + '_bar', g_cyl(0.018, 0.018, 0.5, 10), MET, loc=(0, 0.66 * K_, 0), rot=(0, 0, math.pi / 2), parent=HR, smooth=True, ink=0.004)
    _o(name + '_cap', g_sphere(0.04, 10, 8), MET, loc=(0, 0.69 * K_, 0), parent=HR, smooth=True, ink=0.003)
    D['horns'] = []; D['teeth'] = []; D['glow'] = []
    for sx in (-1, 1):
        h_ = grp(f'{name}_horn{sx}', (sx * 0.17, 0.66 * K_, 0.02), parent=HR); h_.rotation_euler = (0, sx * 0.12, 0)
        _o(f'{name}_hbody{sx}', g_cone(0.1, 0.3, 18, open_end=True), MET, loc=(0, 0, 0.0), rot=(-math.pi / 2, 0, 0), parent=h_, smooth=True, ink=0.005)
        for k in range(10): _o(f'{name}_hriv{sx}_{k}', g_sphere(0.014, 6, 5), RUST, loc=(0.1 * math.cos(k * 0.628), 0.1 * math.sin(k * 0.628), 0.145), parent=h_, ink=0)
        _o(f'{name}_hmouth{sx}', g_cyl(0.075, 0.075, 0.005, 18), DARK, loc=(0, 0, 0.075), rot=(math.pi / 2, 0, 0), parent=h_, ink=0)
        _o(f'{name}_hback{sx}', g_cyl(0.035, 0.035, 0.09, 12), MET, loc=(0, 0, -0.17), rot=(math.pi / 2, 0, 0), parent=h_, smooth=True, ink=0.003)
        _o(f'{name}_hclamp{sx}', g_cyl(0.022, 0.022, 0.06, 8), RUST, loc=(0, 0, -0.06), parent=h_, smooth=True, ink=0.002)
        D['horns'].append(h_)
        tg = grp(f'{name}_teeth{sx}', (0, 0, 0.13), parent=h_)
        for i in range(12):   # ring of teeth pointing to the centre of the mouth
            a = 2 * math.pi * i / 12
            o = _o(f'{name}_tooth{sx}_{i}', g_cone(0.016, 0.05, 6), TEETH, parent=tg, smooth=True, ink=0.002)
            o.rotation_euler = (0, 0, a + math.pi / 2); o.location = (0.078 * math.cos(a), 0.078 * math.sin(a), 0)
        D['teeth'].append(tg)
        gl = _o(f'{name}_glow{sx}', g_cyl(0.05, 0.05, 0.004, 14), mat_emit('#ff2a1a', 3.0), loc=(0, 0, 0.082), rot=(math.pi / 2, 0, 0), parent=h_, ink=0)
        D['glow'].append(gl)
    # the signal cable: runs from the crossbar down the front of the pole into the neck (Jason chops it)
    CAB = mat_toon('#151515', 0.6, 0.2)
    D['wire_up'] = _o(name + '_wireu', g_cyl(0.007, 0.007, 0.2, 6), CAB, loc=(0.0, 0.56, 0.04), parent=D['head'], ink=0.002)
    WL = grp(name + '_wirelg', (0.0, 0.46, 0.04), parent=D['head']); D['wire_lo'] = WL
    _o(name + '_wirel', g_cyl(0.007, 0.007, 0.22, 6), CAB, loc=(0, -0.11, 0), parent=WL, ink=0.002)
    for y in (0.6, 0.5, 0.36, 0.26): _o(name + '_clip', g_cyl(0.01, 0.01, 0.012, 6), CAB, loc=(0, y, 0.035), parent=D['head'], ink=0)
    D['face'] = grp(name + '_facenone', parent=D['head'])
    D['mask'] = grp(name + '_maskg', parent=D['head']); D['strap'] = D['mask']; D['maskd'] = D['mask']
    D['faceF'] = grp(name + '_faceF', loc=(0, 0.66, 0.2), parent=D['head'])
    D['shp'] = {sd: grp(f'{name}_shp{sd}', parent=G) for sd in 'LR'}
    D['hand'] = {}
    for sd in ('L', 'R'):   # long thin three-fingered hands with dark claws
        w = grp(f'{name}_wr{sd}', parent=G); D['hand'][sd] = w; sx = -1 if sd == 'L' else 1
        _o(f'{name}_palm{sd}', _ell(1.0, (0.03, 0.045, 0.022)), SKN, loc=(0, -0.04, 0), parent=w, smooth=True, ink=0.003)
        for j, (dx, L) in enumerate(((-0.018, 0.13), (0.0, 0.15), (0.018, 0.12))):
            _o(f'{name}_fng{sd}{j}', g_cyl(0.006, 0.009, L, 8), SKN, loc=(dx, -0.08 - L / 2, 0.004 * j), parent=w, smooth=True, ink=0.002)
            _o(f'{name}_clw{sd}{j}', g_cone(0.007, 0.03, 6), CLAW, loc=(dx, -0.08 - L - 0.012, 0.004 * j), rot=(math.pi, 0, 0), parent=w, smooth=True, ink=0)
        _o(f'{name}_thb{sd}', g_cyl(0.006, 0.008, 0.07, 8), SKN, loc=(-sx * 0.03, -0.06, 0.02), rot=(0.3, 0, sx * 0.6), parent=w, smooth=True, ink=0.002)
    D['foot'] = {}
    for sd in ('L', 'R'):   # long bare bony feet
        D['foot'][sd] = _o(f'{name}_ft{sd}', _ell(1.0, (0.04, 0.025, 0.11)), SKd, parent=G, smooth=True, ink=0.004)
    D['mach'] = grp(name + '_nomach', parent=D['hand']['R'])
    D['blade'] = _o(name + '_noblade', g_sphere(0.001, 4, 3), DARK, parent=D['mach'], ink=0)
    D['blood'] = _o(name + '_nobld', g_sphere(0.001, 4, 3), DARK, parent=D['mach'], ink=0)
    D['blade'].hide_render = True; D['blood'].hide_render = True
    set_siren_mouth(D, 0.0)
    # machete cuts on the right wrist (hidden until Jason chops): dark slanted gashes with a wet red core and a white bone nick
    GSH = mat_toon('#4a0606', 0.9, 0.05, emit='#5a0808', emit_s=0.25); GSC = mat_toon('#c01818', 0.4, 0.2, emit='#d01a1a', emit_s=0.6)
    D['cuts'] = []
    for k, (y_, rx, rz) in enumerate(((0.035, 0.45, 0.1), (0.062, -0.35, -0.15), (0.09, 0.3, 0.2))):
        cg = grp(f'{name}_cut{k}', (0, y_, 0), parent=D['hand']['R']); cg.rotation_euler = (rx, 0, rz)
        _o(f'{name}_cutd{k}', _ell(1.0, (0.031, 0.008, 0.031)), GSH, parent=cg, smooth=True, ink=0.002)
        _o(f'{name}_cutr{k}', _ell(1.0, (0.033, 0.004, 0.026)), GSC, loc=(0, 0, 0.006), parent=cg, smooth=True, ink=0)
        _o(f'{name}_cutb{k}', _ell(1.0, (0.008, 0.003, 0.012)), BONE, loc=(0.0, 0.0, 0.03), parent=cg, smooth=True, ink=0)
        D['cuts'].append(cg)
    return D
def set_siren_cuts(D, n=0):
    for k, cg in enumerate(D.get('cuts', [])):
        for o_ in cg.children: o_.hide_render = k >= n
def set_siren_wire(D, cut=0.0, t=0.0):
    D['wire_up'].scale = (1, 1.0 if cut <= 0 else 0.55, 1); D['wire_up'].location.y = 0.56 if cut <= 0 else 0.6
    D['wire_lo'].rotation_euler = (0.0, 0.0, 0.0) if cut <= 0 else (min(1.0, cut) * 0.9 + 0.15 * math.sin(t * 7) * min(1.0, cut), 0, 0.3 * min(1.0, cut))
def set_siren_mouth(D, open_=0.0, t=0.0):
    for tg in D['teeth']:
        on = open_ > 0.05
        for o_ in tg.children: o_.hide_render = not on
        k = max(0.001, open_); tg.scale = (k, k, k); tg.rotation_euler = (0, 0, 0.6 * math.sin(t * 9) * open_)
    for gl in D['glow']: gl.hide_render = open_ < 0.05
