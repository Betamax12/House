
# ---------- FX / cards ----------
def mask_at(f):
    """Michael's mask on its own: rises out of the dark on the lake bed, then bobs on the surface of Crystal Lake."""
    if MASK0 <= f < MASK1:
        u = (f - MASK0) / float(MASK1 - MASK0)
        return 'under', {'pos': [SX['under'] + 0.5 + 0.15 * math.sin(u * 5), 0.9 + 4.2 * easein(u) + 0.6 * u, 0.6], 'rot': [-70 + 40 * math.sin(u * 4), 20 * u, 15 * math.sin(u * 6)]}
    if f >= MASK1:
        b = 0.02 * math.sin(f * 0.15) + (0.18 * (1 - smooth(ramp(f, MASK1, MASK1 + 14))) if f < MASK1 + 14 else 0.0)
        return 'camp', {'pos': [SX['camp'] + MSK[0], MSK[1] + b, MSK[2]], 'rot': [-84 + 3 * math.sin(f * 0.11), 30, 4 * math.sin(f * 0.13)]}
    return None, None
def fx_points(f):
    PROPT.clear(); st = where(f)
    PROPT['mh'] = (MH[0], 0.4, MH[2])
    jp, jo = jason(f); mp, mo = michael(f)
    PROPT['jchest'] = jl(JM, 90, (0.12, 1.4, 0.22)); PROPT['mshoulder'] = ml(MM_, -90, (-0.2, 1.6, 0.05))
    PROPT['knife'] = ml(mp, mo.get('yaw', 0), add(mo['hands'][1], (0.0, 0.12, 0.08)))
    PROPT['water'] = (CSH[0] - 0.2, 0.4, CSH[2] - 2.2)
    PROPT['rock'] = (HD_ROCK[0], 0.9, HD_ROCK[2] + 0.4)
    w_, m_ = mask_at(f)
    PROPT['mask'] = (m_['pos'][0] - SX[w_], m_['pos'][1], m_['pos'][2]) if m_ else (MSK[0], 0.2, MSK[2])
HD_ROCK = (0.0, 0.0, -1.2)
def fx(f, sid, Cm):
    st = SID[sid][3]; ox = SX[st]; o = {}; cards = []
    acts = actors(f, sid); fx_points(f)
    W = lambda p: [p[0] + ox, p[1], p[2]]
    def at(who, h=None):
        a = next((a for a in acts if a['who'] == who), None)
        if not a: return None
        hp = head(a); return [hp[0], hp[1] if h is None else h, hp[2]]
    def burst(c, tx, p, sz, tw, ln=12):
        k = pop(f, c, ln)
        if k > 0.01 and p:
            vw = 2 * math.dist(Cm['pos'], p) * math.tan(math.radians(Cm['fov']) / 2) * 9 / 16; sz_ = min(sz, 0.42 * vw)
            cards.append(bill('fx_burst', p, Cm, sz_ * 1.35 * k, roll=(c * 37) % 40 - 20, toward=tw + 0.02))
            cards.append(bill(tx, p, Cm, sz_ * k, roll=(c * 13) % 24 - 12, toward=tw + 0.08))
    def tag(tex, c0, c1, u, v, frac, w, roll=-4):
        if c0 <= f < c1:
            k = back(ramp(f, c0, c0 + 8)) * (1 - smooth(ramp(f, c1 - 6, c1)))
            if k > 0.01: cards.append(hud(tex, Cm, u, v, frac * k, w, roll=roll + 1.5 * math.sin(f * 0.15)))
    o['manhole'] = smooth(ramp(f, 2, 14))
    w_, m_ = mask_at(f)
    if m_ and w_ == st: o['maskp'] = m_
    if st == 'under':
        mp, mo = michael(f); jp, jo = jason(f)
        bb = [[ox + jp[0], jp[1] + 1.9, jp[2], 0.6]]
        if f < MASK0: bb.append([ox + mp[0], mp[1] + 0.3, mp[2] + 1.5 * (1 if mo.get('yaw', 180) == 180 else 0), 1.4 if f >= ULEAVE else 0.8])
        o['bubbles'] = bb
        if f >= CHAIN0:
            ank = (mp[0], 0.18, mp[2])
            if f < CHAIN1:
                hand = jl(jp, jo['yaw'], add(jo['hands'][0], (0, -0.05, 0)))
                n = int(40 * smooth(ramp(f, CHAIN0, CHAIN1)))
                o['chain'] = {'a': W(RING), 'b': W(hand), 'n': max(2, n)}
            elif f < MASK1: o['chain'] = {'a': W(RING), 'b': W(ank), 'n': 40}
    if st == 'camp':
        if SPLASH <= f < SPLASH + 75: o['splash'] = {'pos': W((CSH[0] - 0.15, -0.05, CSH[2] - 1.6)), 't': (f - SPLASH) / 30.0, 'w': 0.45}
        if f >= MASK1: o['ripw'] = W((MSK[0], -0.06, MSK[2]))
        if WIN0 <= f < 2672: o['ripw'] = W((lerp(CX0[0], CX1[0], (f - WIN0) / 54.0), -0.06, lerp(CX0[2], CX1[2], (f - WIN0) / 54.0)))
        if SPLASH <= f < UND0: o['ripw'] = W((2.3, -0.06, -7.6))
    # blood
    ev = None
    jc = jl(JM, 90, (0.12, 1.4, 0.22)); msh = ml(MM_, -90, (-0.2, 1.62, 0.05))
    evs = [(KN, jc, (-0.8, 0.4, 0.0), 2.0, 16), (HATCH, msh, (0.8, 0.6, -0.2), 2.4, 18)] + [(c, jc, (-0.8, 0.4, 0.0), 1.6, 12) for c in XS_M] + [(c, msh, (0.8, 0.5, 0.0), 1.8, 12) for c in XS_J]
    evs += [(c, ml(M2, yaw_to(M2, J1), (0.0, 1.35 - 0.05 * i, 0.15)), (0.0, 0.3, -0.6), 1.2, 10) for i, c in enumerate(SHOTS6)]
    for c, pos, out, spd, ln in evs:
        if st == 'street' and c <= f < c + ln: ev = {'pos': W(pos), 't': (f - c) / 30.0, 'seed': c % 7, 'spd': spd, 'out': out}
    if ev: o['blood'] = ev
    pools = []
    if st == 'street' and KN + 20 <= f < CAMP0: pools.append([ox + JM[0] + 0.25, 0.0, JM[2], 0.08 + 0.3 * smooth(ramp(f, KN + 20, 1500))])
    if st == 'street' and HATCH + 20 <= f < CAMP0: pools.append([ox + MM_[0] - 0.1, 0.0, MM_[2] + 0.2, 0.08 + 0.3 * smooth(ramp(f, HATCH + 20, 1500))])
    o['pool'] = pools[:3]
    ja = at('jason'); ma = at('mm')
    # cards
    tag('tag_hween', 70, 110, 0, 0.32, 0.92, 1.6, roll=-3)
    tag('tag_cool', 208, 252, 0, 0.3, 0.9, 1.6, roll=3)
    tag('tag_haddon', 258, 305, 0, 0.32, 0.92, 1.6, roll=-3)
    tag('name_jason', 308, 350, 0, -0.3, 0.86, 1.6, roll=3)
    tag('tag_vs', 351, 374, 0.0, 0.3, 0.42, 1.0, roll=-6)
    tag('name_michael', 377, 425, 0, -0.3, 0.9, 1.6, roll=-3)
    tag('tag_norun', 496, 530, 0, 0.32, 0.8, 1.6, roll=3)
    tag('tag_notalk', 532, 570, 0, 0.32, 0.8, 1.6, roll=-3)
    tag('tag_nodie', 573, 623, 0, -0.3, 0.8, 1.6, roll=3)
    tag('tag_shot6', 662, 711, 0, 0.32, 0.86, 1.6, roll=-3)
    tag('tag_fire', 714, 749, 0, 0.32, 0.8, 1.6, roll=3)
    tag('tag_slow', 962, 1030, 0, 0.32, 0.92, 1.6, roll=-3)
    tag('tag_nofall', 1262, 1309, 0, 0.32, 0.86, 1.6, roll=3)
    tag('tag_10min', 1311, 1340, 0, 0.32, 0.7, 1.6, roll=-4)
    tag('tag_1hr', 1342, 1373, 0, 0.32, 0.5, 1.0, roll=4)
    tag('tag_cantdie2', 1765, 1829, 0, 0.32, 0.7, 1.6, roll=-3)
    tag('tag_800', 2046, 2106, 0, 0.32, 0.78, 1.6, roll=3)
    tag('tag_crystal', 2078, 2138, 0, -0.3, 0.86, 1.6, roll=-3)
    tag('tag_walks', 2112, 2160, 0, 0.32, 0.7, 1.6, roll=3)
    tag('tag_noair', 2250, 2291, 0, 0.32, 0.86, 1.6, roll=-3)
    tag('tag_40yr', 2366, 2434, 0, 0.32, 0.92, 1.6, roll=3)
    tag('winner', 2622, 2676, 0, 0.3, 0.7, 1.0)
    tag('tag_lake', 2728, 2789, 0, 0.32, 0.86, 1.6, roll=-3)
    tag('tag_beat', 2808, 2870, 0, 0.32, 0.9, 1.6, roll=3)
    tag('tag_comment', 2871, 2907, 0, 0.3, 0.85, 1.6, roll=-3)
    for i, c in enumerate(SHOTS6): burst(c, 'fx_bang', W(ml(M2, yaw_to(M2, J1), (0.25 * math.sin(i * 2.3), 1.45 - 0.08 * i, 0.3))), 0.4, 0.3, 8)
    burst(FIRE0 + 2, 'fx_fwoosh', W(ml(M2, yaw_to(M2, J1), (0.0, 1.5, 0.3))), 0.6, 0.3, 14)
    burst(1048, 'fx_ding', W((lerp(-6.5, 6.5, (1048 - TRK[0]) / float(TRK[1] - TRK[0])), 1.1, 0.35)), 0.45, 0.3, 14)
    burst(KN, 'fx_stab', W(add(jc, (0.0, 0.1, 0.1))), 0.5, 0.3, 12)
    burst(HATCH, 'fx_thunk', W(add(msh, (0.0, 0.15, 0.1))), 0.55, 0.3, 12)
    for c in XS_M: burst(c, 'fx_shnk', W(add(jc, (0.0, 0.15, 0.1))), 0.42, 0.3, 9)
    for c in XS_J: burst(c, 'fx_hack', W(add(msh, (0.0, 0.15, 0.1))), 0.42, 0.3, 9)
    burst(KNOCK, 'fx_punch', W(ml(MM_, -90, (0.0, 1.75, 0.15))), 0.65, 0.3, 14)
    burst(SITUP + 2, 'fx_creak', ma and [ma[0], ma[1] + 0.3, ma[2]], 0.45, 0.3, 14)
    burst(KNOCK2, 'fx_wham', W(ml(MM_, -90, (0.0, 1.6, 0.15))), 0.6, 0.3, 14)
    burst(GRAB, 'fx_grab', W(add(MM_, (0.0, 0.5, 0.0))), 0.45, 0.3, 12)
    burst(SPLASH, 'fx_splash', W((CSH[0], 0.8, CSH[2] - 1.6)), 0.7, 0.3, 16)
    burst(CLANK, 'fx_clank', W(RING), 0.5, 0.3, 12)
    burst(2513, 'fx_bloop', ma and [ma[0], ma[1] + 0.6, ma[2]], 0.4, 0.3, 16)
    if cards: o['cards'] = cards
    return o
