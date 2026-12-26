# ================================================================== TENTACLES, THE DESK LAMP, FLOATING CARDS (world space) ==================================================================
TENTS = make_tents('tent', 4)
WLAMP = grp('wlamp', (0, 0, 0))
obj('wlb', g_cyl(0.09, 0.1, 0.03, 16), mat_toon('#2a2a30'), (0, 0.015, 0), parent=WLAMP, ink=0.003)
obj('wls', g_cyl(0.012, 0.012, 0.38, 8), mat_toon('#2a2a30'), (0, 0.2, 0), parent=WLAMP, ink=0.003)
obj('wlh', g_cone(0.11, 0.14, 16, True), mat_toon('#e8443c', 0.5, 0.2), (0, 0.4, 0.04), (0.5, 0, 0), WLAMP, ink=0.004)
obj('wlbulb', g_sphere(0.035, 10, 8), mat_emit('#fff2c0', 5), (0, 0.37, 0.07), parent=WLAMP, ink=0)
LMPD = bpy.data.lights.new('lmpl', 'POINT'); LMPD.energy = 25; LMPD.color = (1.0, 0.85, 0.55); LMPD.shadow_soft_size = 0.08
_ll = bpy.data.objects.new('lmpl', LMPD); S.collection.objects.link(_ll); _ll.parent = WLAMP; _ll.location = (0, 0.33, 0.12)
HCARDS = {}
for tx, w, h in tuple((n_, 1.0, 1.0) for n_ in ('fx_burst', 'fx_smash', 'fx_crash', 'fx_slam', 'fx_crunch', 'fx_rip', 'fx_scream', 'fx_slash', 'fx_bam', 'fx_thud', 'fx_crack', 'fx_whack',
                 'fx_kaboom', 'fx_squelch', 'fx_kick', 'fx_qmark', 'fx_smear', 'fx_stab', 'fx_shnk', 'fx_giggle', 'fx_fwoosh', 'fx_grab', 'fx_shlick', 'fx_whump', 'fx_slice', 'fx_catch', 'fx_chop', 'fx_squish', 'fx_wham', 'fx_snap', 'fx_static', 'fx_hack', 'fx_eee', 'fx_splash', 'fx_zap', 'fx_stomp', 'fx_wail', 'fx_land')) + (('name_jason', 1.6, 0.4), ('name_shy', 1.6, 0.4), ('name_jeff', 1.6, 0.4), ('name_siren', 1.6, 0.4), ('tag_help', 1.6, 0.4), ('tag_40ft', 1.0, 0.5), ('tag_vs', 1.0, 0.5), ('tag_x6', 1.0, 0.5), ('tag_sleep', 1.6, 0.4), ('tag_cantdie', 1.5, 0.5), ('tag_dontlook', 1.5, 0.5),
                 ('tag_time', 1.5, 0.5), ('winner', 1.0, 0.5), ('clock307', 1.0, 0.5), ('phone_load', 0.5625, 1.0), ('phone_face', 0.5625, 1.0), ('fx_bloodscreen', 0.5625, 1.0), ('black', 1.0, 1.0), ('black2', 1.0, 1.0)):
    G = grp('card_' + tx, (0, 0, 0)); obj('cardp_' + tx, g_plane(w, h), mat_tex(tx, alpha=tx not in ('black', 'black2', 'clock307', 'phone_load', 'phone_face'), unlit=True), (0, 0, 0), parent=G, ink=0, shadow=False); HCARDS[tx] = G
DUST = puff_pool(None, 10, '#cdbfa8')
def anim_world(f):
    t = f / 30.0; tn = FXS.get('tent')
    du = FXS.get('dust'); run_steam(DUST, du['pos'] if du else (0, -9, 0), f, du is not None, (0.0, 0.0), du.get('s', 0.16) if du else 0.16, 0.45, 0.6, 0.08)
    pose_tents(TENTS, (0, -9, 0), 0, 0, t)
    lp = FXS.get('lamp')
    if lp: WLAMP.location = tuple(lp['pos']); WLAMP.rotation_mode = 'ZXY'; WLAMP.rotation_euler = tuple(math.radians(v) for v in lp.get('rot', (0, 0, 0)))
    show(WLAMP, lp is not None); LMPD.energy = (25 if FXS.get('lampon', 1) else 0) if lp else 0
    for o_ in WLAMP.children:
        if o_.name.startswith('wlbulb'): o_.hide_render = not FXS.get('lampon', 1)
    on = {c['tex']: c for c in FXS.get('cards', [])}
    for tx, G in HCARDS.items():
        c = on.get(tx); show(G, c is not None)
        if c is None: continue
        G.location = tuple(c['pos']); s_ = max(0.001, c.get('s', 1.0)); G.scale = (s_, s_, s_)
        G.rotation_mode = 'ZXY'; G.rotation_euler = (math.radians(c.get('pitch', 0)), math.radians(c.get('yaw', 0)), math.radians(c.get('roll', 0)))
