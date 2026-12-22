def toss(f, f0, p0, v, spin, rest=(0.0, None, 0.0), g=9.8, floor=0.05):
    """A cut-off part thrown from p0 with velocity v (m/s): flies, lands, slides a little, settles into its rest rotation (deg)."""
    t = (f - f0) / 30.0; vy = v[1]
    tl = (vy + math.sqrt(vy * vy + 2 * g * max(0.0, p0[1] - floor))) / g; tt = min(t, tl)
    sl = 0.18 * (1 - math.exp(-max(0.0, t - tl) * 5))
    hv = math.hypot(v[0], v[2]) or 1.0
    x = p0[0] + v[0] * tt + v[0] / hv * sl; z = p0[2] + v[2] * tt + v[2] / hv * sl
    y = p0[1] + vy * tt - 0.5 * g * tt * tt if t < tl else floor + 0.05 * abs(math.sin(min(1.0, (t - tl) / 0.25) * math.pi)) * (1 - min(1.0, (t - tl) / 0.25))
    rf = tuple(s * tt for s in spin); u = smooth(ramp(t, tl, tl + 0.2))
    rot = tuple(lerp(r, (r if rv is None else rv), u) for r, rv in zip(rf, rest))
    return (x, max(floor, y), z), rot, t >= tl
def _tpose(f):
    r = toby(f); return (r[0], r[1]['yaw']) if r else (TA3, 0.0)
def parts(f):
    """Where the cut-off parts are (shack-local) this frame."""
    out = {}
    if f >= SW1:
        q, y = _tpose(SW1); p0 = to_world(q, y, (-0.2, 1.72, 0.0), TSC)
        v = add(add((0, 2.2, 0), side(YT), -2.0), fwd(YT), -0.6)
        p, r, landed = toss(f, SW1, p0, v, (-420.0, 260.0, 90.0), rest=(-90.0, None, 90.0))
        out['armL'] = {'pos': p, 'rot': r, 'landed': landed}
    if f >= SW2:
        q, y = _tpose(SW2); p0 = to_world(q, y, (0.2, 1.6, 0.0), TSC)
        v = add(add((0, 1.9, 0), side(YT), 1.9), fwd(YT), -0.5)
        p, r, landed = toss(f, SW2, p0, v, (380.0, -300.0, -60.0), rest=(-90.0, None, -90.0))
        out['armR'] = {'pos': p, 'rot': r, 'landed': landed}
    if f >= SW3:
        q, y = _tpose(SW3 - 1); a = A('toby', toby(SW3 - 1)[1], q); hp = head(a)
        v = add(add((0, 2.7, 0), side(YT), -1.6), fwd(YT), -0.9)
        p, r, landed = toss(f, SW3, (hp[0], hp[1], hp[2]), v, (520.0, 140.0, -200.0), rest=(-60.0, None, 0.0), floor=0.13)
        out['thead'] = {'pos': p, 'rot': r, 'landed': landed}
    if TR <= f < CATCHF:   # the thrown hatchet, end over end, in slow motion
        p0 = to_world(TT, yaw_to(TT, JF), (0.12, 1.5, 0.62), TSC); u = ramp(f, TR, CATCHF)
        p = tuple(lerp(a, b, u) for a, b in zip(p0, CP)); p = (p[0], p[1] + 0.22 * math.sin(math.pi * u), p[2])
        out['flyhat'] = {'pos': p, 'dir': unit(sub(CP, p0)), 'spin': 360.0 * 3.25 * u}
    return out
def fx_points(f):
    PROPT.clear()
    pr = parts(f)
    if 'flyhat' in pr: PROPT['hatchet'] = pr['flyhat']['pos']
    for k, nm in (('armL', 'armL'), ('armR', 'armR'), ('thead', 'head')):
        if k in pr: PROPT[nm] = pr[k]['pos']
    return pr
def fx(f, sid, Cm):
    S_ = SID[sid]; ox = SX['shack']; o = {}; cards = []
    acts = actors(f, sid); pr = fx_points(f)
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
    # the shack keeps burning behind everything; the machete is still in the Rake; the door hangs open
    o['door'] = 70.0; o['fire'] = 1.0; o['lantern'] = 9.0; o['lampdim'] = 0.25; o['moonin'] = 0.7; o['trail'] = 0
    pp, pd = pin_pts(); o['mprop'] = {'pos': W(pp), 'dir': pd, 'roll': 0.3, 'bloody': 1}
    for k in ('flyhat', 'armL', 'armR', 'thead'):
        if k in pr: o[k] = dict(pr[k], pos=W(pr[k]['pos']))
    # blood: one spray emitter at a time (the latest wound), pools on the ground
    ev = None
    for c, pos, out, spd, ln in ((C1, (1.2, 1.62, 9.62), (0.2, 0.5, 0.6), 2.2, 16), (C2, (1.12, 0.55, 9.62), (0.1, 0.2, 0.6), 1.6, 14),
                                 (BK[0], (1.0, 1.15, 9.3), (0.3, 0.5, -0.5), 2.0, 14), (BK[1], (1.0, 1.12, 9.3), (0.3, 0.5, -0.5), 2.0, 14), (BK[2], (1.0, 1.1, 9.3), (0.3, 0.5, -0.5), 2.0, 14),
                                 (566, to_world(TO, 180, (-0.06, 1.1, 0.42), TSC), (0.0, -0.2, 0.2), 0.5, 26)):
        if c <= f < c + ln: ev = {'pos': W(pos), 't': (f - c) / 30.0, 'seed': c % 7, 'spd': spd, 'out': out}
    for c, k, dx, spd, ln in ((SW1, 'L', -0.2, 2.6, 22), (SW2, 'R', 0.2, 2.6, 22), (SW3, 'N', 0.0, 3.2, 40)):
        if c <= f < c + ln:
            q, y = _tpose(c); p = to_world(q, y, (dx, 1.58 if k != 'N' else 1.72, 0.0), TSC)
            ev = {'pos': W(p), 't': (f - c) / 30.0, 'seed': c % 9, 'spd': spd, 'out': (0.0, 1.0, 0.0) if k == 'N' else add(side(YT), (0, 0.6, 0), -1 if k == 'L' else 1)}
    if ev: o['blood'] = ev
    pools = []
    if f >= C2: pools.append([ox + 1.1, 0.0, 9.7, 0.06 + 0.12 * smooth(ramp(f, C2, C2 + 90))])
    if f >= BK[0]: pools.append([ox + 0.9, 0.0, 9.25, 0.08 + 0.16 * smooth(ramp(f, BK[0], BK[0] + 120))])
    if f >= SW1:
        tq = add(JF, fwd(YT), 0.78); pools.append([ox + tq[0], 0.0, tq[2], 0.1 + 0.4 * smooth(ramp(f, SW1, SW3 + 90))])
    o['pool'] = pools[:3]
    ja = at('jason'); ta = at('toby')
    # cards
    tag('tag_nomach', 248, 279, 0, -0.32, 0.8, 1.6, roll=3)
    tag('name_jason', 350, 391, 0, -0.3, 0.86, 1.6, roll=3)
    tag('tag_vs', 393, 418, 0.0, 0.3, 0.42, 1.0, roll=-6)
    tag('name_toby', 421, 455, 0, -0.32, 0.86, 1.6, roll=-3)
    tag('tag_nopain', 552, 596, 0, 0.3, 0.75, 1.6, roll=4)
    tag('tag_blind', 1662, 1714, 0, -0.3, 0.8, 1.6, roll=-3)
    tag('tag_weapon', 1830, 1878, 0, 0.32, 0.8, 1.6, roll=3)
    tag('winner', 2386, 2431, 0, 0.3, 0.7, 1.0)
    tag('tag_weapon', 2462, 2524, 0, -0.3, 0.8, 1.6, roll=-3)
    tag('tag_fair', 2550, 2609, 0, 0.32, 0.8, 1.6, roll=-4)
    tag('tag_comment', 2673, 2708, 0, 0.3, 0.85, 1.6, roll=3)
    for c in TICKS: burst(c, 'fx_tick', ta and [ta[0], ta[1] + 0.25, ta[2]], 0.45, 0.35, 9)
    burst(C1, 'fx_chop', W((1.2, 1.7, 9.6)), 0.7, 0.4, 12)
    burst(C2, 'fx_hack', W((1.12, 0.7, 9.6)), 0.6, 0.4, 12)
    burst(902, 'fx_haha', ta and [ta[0], ta[1] + 0.3, ta[2]], 0.6, 0.3, 14)
    burst(NK, 'fx_catch', W((0.98, 1.4, 9.9)), 0.55, 0.3, 12)
    for c in BK: burst(c, 'fx_chunk', W((1.0, 1.35, 9.3)), 0.55, 0.4, 10)
    burst(SLAM, 'fx_slam', W(add(TI, (0, 1.2, 0))), 0.9, 0.4, 14)
    burst(1490, 'fx_crunch', W(add(TK, (0, 0.8, 0))), 0.6, 0.3, 12)
    burst(1724, 'fx_whirr', PROPT.get('hatchet') and W(PROPT['hatchet']), 0.4, 0.2, 14)
    burst(CATCHF, 'fx_catch', W(CP), 0.5, 0.3, 12)
    burst(SW1, 'fx_slice', W(to_world(TA3, YT + 180, (-0.25, 1.5, 0.0), TSC)), 0.75, 0.4, 12)
    if 'armL' in pr: burst(SW1 + 22, 'fx_thud', W(add(pr['armL']['pos'], (0, 0.35, 0))), 0.5, 0.2, 12)
    burst(SW2, 'fx_slash', W(to_world(TA3, YT + 180, (0.25, 1.5, 0.0), TSC)), 0.75, 0.4, 12)
    burst(SW3, 'fx_shlick', ta and [ta[0], ta[1], ta[2]], 0.8, 0.4, 14)
    if cards: o['cards'] = cards
    return o
