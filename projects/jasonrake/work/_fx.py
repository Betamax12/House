def fx(f, sid, Cm):
    S_ = SID[sid]; st = S_[3]; ox = SX[st]; o = {}; cards = []
    acts = actors(f, sid)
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
    W = lambda p: [p[0] + ox, p[1], p[2]]
    if st == 'boat':
        o['trail'] = 1; o['paws'] = 14; o['door'] = 100.0; o['radio'] = 0.0
        if f < 60: o['bubbles'] = W(LAKE)
        if cards: o['cards'] = cards
        return o
    # ---- the shack ----
    o['door'] = 18.0 if f < 2083 else 18.0 + 70.0 * back(ramp(f, 2100, 2110), 1.2)
    fire = 0.0
    if f >= 2058: fire = 0.3 * smooth(ramp(f, 2058, 2083)) + 0.45 * smooth(ramp(f, 2083, 2152)) + 0.25 * smooth(ramp(f, 2152, 2280))
    o['fire'] = fire
    if f >= 2045: o['lantern'] = (f - 2047) / 30.0 if f >= 2047 else None
    if o.get('lantern') is None: o.pop('lantern', None)
    o['lampdim'] = 1.0 if f < 1380 else (0.25 if f < 2058 else 0.25)
    o['moonin'] = 1.0 if f < 1380 else 0.7
    if 1180 <= f < 1889: o['mprop'] = {'pos': W(GRIP), 'dir': GDIR, 'roll': 1.57}
    if f >= 1930:
        pp, pd = pin_pts(); o['mprop'] = {'pos': W(pp), 'dir': pd, 'roll': 0.3, 'bloody': 1}
    if 104 <= f < 213 or 262 <= f < 866:
        rk = rake(f)
        if rk and rk[1].get('pelt'):
            hw = rake_hand_w(rk[0], rk[1]['yaw'], rk[1]['hands'][1]); o['pelt'] = {'pos': [hw[0] - 0.05, hw[1] - 0.12, hw[2]], 'rot': (0.6, math.radians(rk[1]['yaw']), 0.3)}
        else: o['pelt'] = {'pos': [RB[0] + 0.1, 0.6, RB[2] - 0.2], 'rot': (0, 0.4, 0)}
    elif f >= 866: o['pelt'] = {'pos': [RB[0] + 0.1, 0.6, RB[2] - 0.2], 'rot': (0, 0.4, 0)}
    if f >= 2300: o['torch'] = smooth(ramp(f, 2300, 2320))
    o['trail'] = 1
    # blood
    pools = []
    if f >= 1072: pools.append([ox + JC[0] - 0.2, 0.0, JC[2] + 0.3, 0.12 + 0.18 * smooth(ramp(f, 1072, 1200))])
    if f >= 1930: pp, _ = pin_pts(); pools.append([pp[0], 0.0, pp[2], 0.2 + 0.4 * smooth(ramp(f, 1930, 2050))])
    if 1766 <= f < 2100: pools.append([ox + RF[0], 0.0, RF[2] + 0.1, 0.06 + 0.08 * smooth(ramp(f, 1766, 1830))])
    o['pool'] = pools[:3]
    ja = at('jason'); ra = at('rake')
    if 1069 <= f < 1110 and ja: o['blood'] = {'pos': [ja[0] - 0.25 * math.sin(math.radians(YJB)), ja[1] - 0.5, ja[2] - 0.25 * math.cos(math.radians(YJB))], 't': (f - 1069) / 30.0, 'seed': 3, 'spd': 2.4, 'out': (0.3, 0.3, 0.6)}
    for c in STABS:
        if c <= f < c + 14 and ja: o['blood'] = {'pos': [ja[0], ja[1], ja[2] + 0.15], 't': (f - c) / 30.0, 'seed': c % 7, 'spd': 1.2, 'out': (0, 0.2, 0.5)}
    if 1930 <= f < 1965: pp, _ = pin_pts(); o['blood'] = {'pos': [pp[0], 0.4, pp[2]], 't': (f - 1930) / 30.0, 'seed': 5, 'spd': 2.0, 'out': (0.2, 0.5, 0.2)}
    # cards
    tag('name_jason', 222, 261, 0, -0.3, 0.86, 1.6, roll=3)
    tag('tag_vs', 264, 292, 0.0, 0.3, 0.42, 1.0, roll=-6)
    tag('name_rake', 294, 321, 0, -0.32, 0.8, 1.6, roll=-3)
    tag('tag_time', 330, 377, 0, 0.3, 0.7, 1.5)
    tag('tag_never', 395, 428, 0, -0.3, 0.86, 1.6, roll=3)
    tag('tag_whisper', 811, 850, 0, 0.32, 0.8, 1.6, roll=-3)
    tag('tag_blind', 1419, 1449, 0, -0.3, 0.8, 1.6, roll=4)
    tag('winner', 2160, 2214, 0, 0.3, 0.7, 1.0)
    tag('tag_40', 2317, 2360, 0, -0.3, 0.8, 1.6, roll=3)
    tag('tag_fair', 2462, 2498, 0, 0.3, 0.75, 1.6, roll=-4)
    tag('tag_comment', 2572, 2606, 0, 0.3, 0.85, 1.6, roll=3)
    burst(892, 'fx_whiff', W((RB[0] + 0.3, 1.0, RB[2] + 0.3)), 0.9, 0.3, 12)
    burst(1069, 'fx_rake', ja and [ja[0], ja[1] - 0.4, ja[2]], 0.9, 0.5, 14)
    burst(1181, 'fx_thunk', W((GRIP[0], 2.6, GRIP[2])), 0.8, 0.3, 14)
    for c in STABS[::2]: burst(c, 'fx_stab', ja and [ja[0], ja[1] + 0.1, ja[2]], 0.6, 0.5, 10)
    burst(1380, 'fx_crack', ja and [ja[0], ja[1] + 0.25, ja[2]], 0.6, 0.4, 14)
    for c in SNAPS: burst(c, 'fx_snap', ra and [ra[0] + 0.3, ra[1] + 0.3, ra[2]], 0.6, 0.5, 12)
    burst(1930, 'fx_pin', W((pin_pts()[0][0], 0.8, pin_pts()[0][2])), 0.9, 0.4, 14)
    burst(2045, 'fx_kick', W((1.7, 0.9, -1.0)), 0.7, 0.3, 10)
    burst(2062, 'fx_fwoosh', W((2.2, 0.7, -1.1)), 1.0, 0.3, 16)
    burst(2240, 'fx_crack', ja and [ja[0], ja[1] + 0.25, ja[2]], 0.5, 0.4, 14)
    if cards: o['cards'] = cards
    return o
def state(f, sid):
    s = SID[sid]; Cm = cam_at(f, sid); d = math.dist(Cm['pos'], Cm['look'])
    return {'sid': sid, 'set': s[3], 'cam': Cm, 'dof': {'focus': d, 'cinf': 0}, 'actors': actors(f, sid), 'fx': fx(f, sid, Cm)}
if __name__ == '__main__':
    frames = []
    for f in range(TOTAL):
        S_ = shot_at(f); r = {'f': f, **state(f, S_[0])}; i = SHOTS.index(S_); XF = S_[4]
        if XF and i < len(SHOTS) - 1 and f > S_[2] - XF: w = (f - (S_[2] - XF)) / (XF + 1.0); r['blend'] = {'w': w, **state(f, SHOTS[i + 1][0])}
        frames.append(r)
    os.makedirs(os.path.join(H, 'data'), exist_ok=True)
    json.dump(frames, open(os.path.join(H, 'data', 'frames.json'), 'w'))
    print('frames', len(frames))
