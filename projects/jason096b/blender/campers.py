# Campers for Jason vs SCP-096: The Rematch. Teen camp counsellors built on the Chara rig (same rubber-hose limbs, flat white head),
# recoloured into tailored costumes with hats (railroad-reference look): 'ranger' (mustard shirt, red neckerchief, campaign hat, whistle),
# 'beanie' (teal hoodie, red pom-pom beanie, flashlight), 'cap' (navy windbreaker, red cap, round glasses).
CAMPER_SC = (0.86, 0.84, 0.86)
def make_camper(name, style='ranger'):
    D = make_chara(name); G = D['G']; G.scale = CAMPER_SC
    D['run_rate'] = 12.5; D['run_stride'] = 0.42; D['hip_y'] = 1.07
    EYE = mat_toon('#141418', 0.5, 0.1)
    for e_ in D['eyes']: e_.data.materials.clear(); e_.data.materials.append(EYE)
    set_chara_knife(D, 0)
    PAL = {'ranger': ('#d6a22a', '#b07e16', '#5e5a3a', '#6a4426'), 'beanie': ('#1f8a8a', '#156a6a', '#2a3050', '#2a1e16'),
           'cap': ('#26386a', '#1a284e', '#6a4a2e', '#c0742a')}[style]
    TOP = mat_toon(PAL[0], 0.95, 0.03); TOPd = mat_toon(PAL[1], 0.95, 0.03); LEG = mat_toon(PAL[2], 0.95, 0.03); HAIR = mat_toon(PAL[3], 0.85, 0.05)
    def recolor(o_, M):
        if o_.type == 'MESH': o_.data.materials.clear(); o_.data.materials.append(M)
    for k in ('uaL', 'uaR', 'faL', 'faR'): recolor(D['segs'][k], TOP)
    for k in ('thL', 'thR', 'shL', 'shR'): recolor(D['segs'][k], LEG)
    for k in ('elL', 'elR', 'soL', 'soR'): recolor(D['knobs'][k], TOP)
    for k in ('knL', 'knR', 'hpL', 'hpR'): recolor(D['knobs'][k], LEG)
    for k in ('wrL', 'wrR'): recolor(D['knobs'][k], TOPd)
    for o_ in D['chest'].children:
        recolor(o_, TOPd if o_.name.startswith((name + '_hem', name + '_collar')) else TOP)
        if o_.name.startswith(name + '_stripe'): o_.hide_render = True
    recolor(D['pelvis'], LEG); recolor(D['belt'], mat_toon('#2a1c12', 0.9, 0.03))
    for o_ in D['face'].children:
        if o_.name.startswith((name + '_bob', name + '_fringe', name + '_tip')): recolor(o_, HAIR)
    D['costume'] = style; D['extra'] = []
    X = lambda o_: D['extra'].append(o_) or o_
    BTN = mat_toon('#f0e8d0', 0.8, 0.05)
    if style == 'ranger':
        for o_ in D['face'].children:
            if o_.name.startswith((name + '_bob', name + '_tip')): o_.hide_render = True; D.setdefault('nohair', []).append(o_)
    if style == 'ranger':   # campaign hat (wide flat brim, pinched crown, leather band), red neckerchief, breast pockets, whistle on a cord
        HAT = mat_toon('#9a7a48', 0.9, 0.03); BAND = mat_toon('#4a2e1a', 0.85, 0.05)
        X(_o(name + '_brim', g_cyl(0.27, 0.27, 0.014, 28), HAT, loc=(0, 0.1, 0), rot=(-0.08, 0, 0), parent=D['head'], smooth=True, ink=0.005))
        X(_o(name + '_crown', g_cyl(0.085, 0.13, 0.15, 4), HAT, loc=(0, 0.18, -0.006), rot=(-0.08, math.pi / 4, 0), parent=D['head'], smooth=False, ink=0.006))
        X(_o(name + '_band', g_cyl(0.132, 0.132, 0.025, 24), BAND, loc=(0, 0.118, -0.004), rot=(-0.08, 0, 0), parent=D['head'], smooth=True, ink=0.003))
        NK = mat_toon('#c8282c', 0.9, 0.03)
        for sx in (-1, 1): X(_o(f'{name}_nkt{sx}', g_box(0.035, 0.11, 0.012), NK, loc=(sx * 0.025, 0.2, 0.135), rot=(-0.2, 0, sx * 0.35), parent=D['chest'], ink=0.003))
        X(_o(name + '_nkr', g_torus(0.075, 0.02, 18, 6), NK, loc=(0, 0.27, 0.0), rot=(0.15, 0, 0), parent=D['chest'], ink=0.003))
        for sx in (-1, 1):
            X(_o(f'{name}_pk{sx}', g_box(0.075, 0.06, 0.025), TOPd, loc=(sx * 0.085, 0.06, 0.138), rot=(-0.1, 0, 0), parent=D['chest'], ink=0.003))
            X(_o(f'{name}_pkb{sx}', g_sphere(0.008, 6, 5), BTN, loc=(sx * 0.08, 0.085, 0.15), parent=D['chest'], ink=0))
        X(_o(name + '_wh', g_cyl(0.012, 0.012, 0.04, 8), mat_toon('#c8ccd4', 0.3, 0.6), loc=(0.03, -0.02, 0.15), rot=(0, 0, 1.2), parent=D['chest'], ink=0.002))
        for k in range(4): X(_o(f'{name}_btn{k}', g_sphere(0.008, 6, 5), BTN, loc=(0, 0.12 - 0.08 * k, 0.15), parent=D['chest'], ink=0))
    if style == 'beanie':   # hoodie with hood bunched at the neck, kangaroo pocket, drawstrings; red beanie with a fold and pom-pom; flashlight
        BE = mat_toon('#c8302c', 0.9, 0.03); BEd = mat_toon('#a0201e', 0.9, 0.03)
        X(_o(name + '_bea', _ell(1.0, (0.135, 0.1, 0.135)), BE, loc=(0, 0.08, -0.005), parent=D['head'], smooth=True, ink=0.005))
        X(_o(name + '_fold', g_cyl(0.138, 0.138, 0.04, 24), BEd, loc=(0, 0.075, -0.004), parent=D['head'], smooth=True, ink=0.004))
        X(_o(name + '_pom', g_sphere(0.04, 10, 8), mat_toon('#f4f0e6', 0.9, 0.03), loc=(0, 0.19, -0.01), parent=D['head'], smooth=True, ink=0.004))
        X(_o(name + '_hood', g_torus(0.1, 0.045, 18, 8), TOPd, loc=(0, 0.27, -0.03), rot=(0.4, 0, 0), parent=D['chest'], smooth=True, ink=0.005))
        X(_o(name + '_kang', g_box(0.2, 0.08, 0.012), TOPd, loc=(0, -0.13, 0.142), parent=D['chest'], ink=0.003))
        for sx in (-1, 1): X(_o(f'{name}_ds{sx}', g_cyl(0.006, 0.006, 0.12, 6), mat_toon('#f4f0e6', 0.9, 0.03), loc=(sx * 0.035, 0.16, 0.148), parent=D['chest'], ink=0))
        FL = grp(name + '_flash', loc=(0, -0.08, 0), parent=D['hand']['R']); D['flash'] = FL
        X(_o(name + '_flb', g_cyl(0.028, 0.03, 0.18, 12), mat_toon('#d8b028', 0.6, 0.2), loc=(0, -0.02, 0.06), rot=(math.pi / 2, 0, 0), parent=FL, smooth=True, ink=0.003))
        X(_o(name + '_flh', g_cyl(0.042, 0.03, 0.05, 12), mat_toon('#3a3a40', 0.5, 0.3), loc=(0, -0.02, 0.16), rot=(math.pi / 2, 0, 0), parent=FL, smooth=True, ink=0.003))
        X(_o(name + '_fll', g_cyl(0.036, 0.036, 0.005, 12), mat_emit('#fff4c8', 6.0), loc=(0, -0.02, 0.186), rot=(math.pi / 2, 0, 0), parent=FL, ink=0))
    if style == 'cap':   # windbreaker with a white chest stripe and zip, red baseball cap with a visor, round glasses
        CAP = mat_toon('#c8282c', 0.9, 0.03); WH = mat_toon('#f0ece2', 0.9, 0.03, emit='#f0ece2', emit_s=0.2)
        X(_o(name + '_cap', _ell(1.0, (0.138, 0.085, 0.138)), CAP, loc=(0, 0.09, -0.005), parent=D['head'], smooth=True, ink=0.005))
        X(_o(name + '_visor', _ell(1.0, (0.11, 0.012, 0.1)), CAP, loc=(0, 0.08, 0.14), rot=(-0.1, 0, 0), parent=D['head'], smooth=True, ink=0.004))
        X(_o(name + '_capb', g_sphere(0.014, 8, 6), CAP, loc=(0, 0.175, -0.005), parent=D['head'], ink=0.002))
        X(_o(name + '_wstripe', g_cyl(1.0, 1.0, 0.035, 28), WH, loc=(0, 0.1, 0), parent=D['chest'], smooth=True, ink=0.003)).scale = (0.205, 1, 0.155)
        X(_o(name + '_zip', g_box(0.012, 0.5, 0.008), mat_toon('#c8ccd4', 0.4, 0.5), loc=(0, -0.02, 0.15), parent=D['chest'], ink=0))
        GL = mat_toon('#1a1a20', 0.5, 0.2)
        for sx in (-1, 1): X(_o(f'{name}_gl{sx}', g_torus(0.026, 0.005, 16, 5), GL, loc=(sx * 0.046, 0.022, 0.127), rot=(0, 0, 0), parent=D['face'], ink=0))
        X(_o(name + '_glb', g_box(0.04, 0.005, 0.005), GL, loc=(0, 0.024, 0.13), parent=D['face'], ink=0))
    return D
def camper_after_pose(D, face='afraid'):
    """pose_jason() un-hides every part: hide the knife + stripe again and set the face."""
    nm = D['name']
    for o_ in [D['blade']] + list(D['blade'].children_recursive): o_.hide_render = True
    for o_ in D['chest'].children:
        if o_.name.startswith(nm + '_stripe'): o_.hide_render = True
    set_chara_face(D, face)
    for o_ in D.get('nohair', []): o_.hide_render = True
    for sx, b in zip((-1, 1), D['brows']): b.rotation_euler = (0, 0, sx * (0.15 if face == 'calm' else -0.45))
def shy_mask(D, name):
    """Jason's hockey mask strapped onto 096's long skull (cracked decal). Hidden with mask_on(D, 0)."""
    D['smask'] = grp(name + '_smask', parent=D['head'])
    _o(name + '_smb', _ell(1.0, (0.104, 0.138, 0.05)), mat_toon('#ece6d6', 0.6, 0.1, emit='#ece6d6', emit_s=0.3), loc=(0, 0.01, 0.098), parent=D['smask'], smooth=True, ink=0.007)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_mask_crack.png'), sc=(0.107, 0.141, 0.053), R0=0.141, zmin=0.0)
    D['smaskd'] = _o(name + '_smd', bm, m, loc=(0, 0.01, 0.1), parent=D['smask'], ink=0, shadow=False)
    _o(name + '_sms', g_cyl(0.115, 0.115, 0.02, 24), mat_toon('#3a2a20', 0.9, 0.03), loc=(0, 0.05, 0.0), rot=(0.12, 0, 0), parent=D['smask'], smooth=True, ink=0.003)
