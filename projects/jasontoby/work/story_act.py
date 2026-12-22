# ---- shared helpers for the fight ----
def dir_local(yaw, v): return to_local((0, 0, 0), yaw, v, 1.0)
def spike(f, c, amp, ln=8):
    """A twitch: snaps to amp in 2 frames, holds, settles back over ln frames."""
    if c <= f < c + 2: return amp * ramp(f, c, c + 2)
    if c + 2 <= f < c + ln: return amp * (1 - smooth(ramp(f, c + 4, c + ln)))
    return 0.0
def strike(f, c, wind=8, hold=5, back_=9):
    """0 guard -> -0.15 anticipation -> 1 at contact (c) -> hold -> back to 0."""
    if c - wind <= f < c - 3: return -0.15 * math.sin(math.pi * ramp(f, c - wind, c - 3))
    if c - 3 <= f < c: return easein(ramp(f, c - 3, c))
    if c <= f < c + hold: return 1.0
    if c + hold <= f < c + hold + back_: return 1 - smooth(ramp(f, c + hold, c + hold + back_))
    return 0.0
TH_HAND = (1.05, 1.32, 9.95)                       # Toby's fist on the hatchet when the neck swing is caught
NDIR = unit(sub((0.95, 1.28, 9.6), TH_HAND))       # that hatchet points at Jason's neck
def grip_world(f):
    """Toby's hand on the caught hatchet (he pulls, Jason holds)."""
    tug = 0.0
    if fs(23) <= f < fs(24) + 10: tug = 0.05 * max(0.0, math.sin((f - fs(23)) * 0.55))
    return add(TH_HAND, NDIR, -tug)
def jgrip_world(f): return add(grip_world(f), NDIR, 0.13)
LIFT0 = jgrip_world(UP); LIFT1 = (1.0, 2.2, 10.0)
def lift_world(f):
    u = smooth(ramp(f, UP, UP + 26)); return tuple(lerp(a, b, u) for a, b in zip(LIFT0, LIFT1))
THANG = (0.12, 1.98, 0.05)          # Toby's right fist when he hangs from the hatchet (rig-local, unscaled)
def hang_pos(handw, yaw):
    off = to_world((0, 0, 0), yaw, THANG, TSC); return (handw[0] - off[0], handw[1] - off[1], handw[2] - off[2])
def swing_state(f):
    """Jason swings Toby round into the pine: angle around Jason, radius and height of Toby's root."""
    u = smooth(ramp(f, fs(31), SLAM)); ang = lerp(yaw_to(JF, hang_pos(LIFT1, 180)), YSL, u)
    return ang, u
CP = to_world(JF, YT, (0.3, 1.82, 0.48))        # where Jason catches the thrown hatchet
def toby_hand_w(f, sd='R'):
    r = toby(f)
    if not r: return None
    return to_world(r[0], r[1]['yaw'], r[1]['hands'][1 if sd == 'R' else 0], TSC)
# ---- Jason ----
def jason(f):
    o = {'mask': 1, 'maskt': 'half', 'arms': 'hang', 'hunch': 0.16, 'blood': 0.9, 'back': 1, 'nomach': 1}
    if f >= C1: o['wsh'] = 1
    if f >= C2: o['wlg'] = 1
    o['wbk'] = sum(1 for c in BK if f >= c)
    if f >= CATCHF: o['hat'] = 1; o['nomach'] = 0
    if f < 280:      # out of the burning shack, down the trail, then stops: his hands are empty
        pts = [(0, JIN), (238, JW1)]
        if f < 238:
            p = path(f, pts, lin); o.update(yaw=snapy(f, [(0, 0)], 4), walk=1, head_turn=snapv(f, [(0, 0), (60, -20), (135, 0), (190, 14)], 6), head_tilt=snapv(f, [(0, 4), (135, 8), (201, 2)], 6))
            return p, o
        o.update(yaw=0, arms='hands', hands=((-0.24, 1.32, 0.42), (0.24, 1.3, 0.44)), head_tilt=snapv(f, [(238, 4), (246, 34)], 5), head_turn=snapv(f, [(238, 0), (258, -8), (270, 8)], 4), hunch=0.3)
        return JW1, o
    if f < 404:
        p = path(f, [(280, JW1), (404, JF)], lin); o.update(yaw=0, walk=1 if f < 402 else 0, head_tilt=snapv(f, [(280, 6), (346, -4)], 6), head_turn=snapv(f, [(280, 0), (300, 16), (330, 0)], 6))
        return p, o
    if f < C1:       # stands; watches him come out of the trees; braces as he runs in
        o.update(yaw=0, head_tilt=snapv(f, [(404, -2), (520, 2), (682, -4)], 6), head_turn=snapv(f, [(404, 6), (460, 0)], 6), crouch=snapv(f, [(404, 0.0), (690, 0.12)], 6),
                 arms='hands', hands=((-0.42, 0.95, 0.3), (0.42, 0.95, 0.3)) if f >= 690 else None)
        if f < 690: o['arms'] = 'hang'
        return JF, o
    if f < KN:       # hatchet in the right shoulder; hatchet in the leg
        s1 = strike(f, C1, 6, 6, 10); s2 = strike(f, C2, 6, 6, 10)
        o.update(yaw=0, arms='hands', hands=((-0.42, 0.98, 0.32), (0.45 + 0.1 * max(0, s1), 1.0 - 0.1 * max(0, s1), 0.2)), hunch=0.16 - 0.18 * max(0, s1) + 0.25 * max(0, s2),
                 head_turn=snapv(f, [(726, 0), (C1, 28), (C1 + 20, 4), (C2, -12)], 3), head_tilt=snapv(f, [(726, -4), (C1, -14), (C1 + 18, 0), (C2, 18)], 3),
                 crouch=0.12 + 0.15 * max(0, s2), lean=-0.08 * max(0, s1))
        return JF, o
    if f < UP:       # on one knee; catches the swing at his neck; holds on while the hatchet goes into his back
        kn = snapv(f, [(KN, 0.0), (KN + 1, 1.0)], 4)
        o.update(yaw=0, kneel=kn, hunch=0.22, arms='hands', head_tilt=snapv(f, [(KN, 10), (KN + 16, 6), (900, -12), (NK, -4)], 4), head_turn=snapv(f, [(KN, 0), (NK, 12)], 4),
                 hands=((-0.36, 0.72, 0.38), (0.42, 0.8, 0.32)))
        if f >= NK - 5:
            hj = jgrip_world(f) if f >= NK else tuple(lerp(a, b, easein(ramp(f, NK - 5, NK))) for a, b in zip(to_world(JF, 0, (0.42, 0.8, 0.32)), jgrip_world(NK)))
            o['hands'] = ((-0.36, 0.72, 0.38), to_local(JF, 0, hj))
        for c in BK:   # each chop jolts him forward a little; he does not react beyond that
            o['hunch'] += 0.18 * spike(f, c, 1.0, 10); o['head_tilt'] += 10 * spike(f, c, 1.0, 10)
        if f >= fs(24): o['head_turn'] = snapv(f, [(fs(24), 12), (fs(24) + 10, 30), (fs(28), 40)], 4)
        if f >= fs(28): o['head_tilt'] = snapv(f, [(fs(28), 0), (fs(28) + 8, -10)], 4)
        return JF, o
    if f < fs(31):   # stands up, the hatchet (and Toby on it) up over his head
        o.update(yaw=0, kneel=1 - smooth(ramp(f, UP, UP + 20)), hunch=0.2, arms='hands', head_tilt=snapv(f, [(UP, -4), (UP + 22, -30)], 4), head_turn=snapv(f, [(UP, 40), (UP + 16, 8)], 4),
                 hands=((-0.42, 0.95, 0.3), to_local(JF, 0, lift_world(f))))
        return JF, o
    if f < 1628:     # swings him round into the pine, lets go; turns to watch him get up
        if f < SLAM + 6:
            ang, u = swing_state(f); tp = toby(f)[0]; hw = to_world(tp, toby(f)[1]['yaw'], THANG, TSC)
            o.update(yaw=ang, arms='hands', hands=((-0.42, 0.95, 0.3), to_local(JF, ang, hw)), hunch=0.2 + 0.2 * u, head_tilt=-20 + 12 * u, lean=0.1 * u)
            return JF, o
        o.update(yaw=YSL, arms='hands', hands=((-0.42, 0.95, 0.3), (0.42, 0.98, 0.32)), hunch=snapv(f, [(SLAM + 6, 0.4), (SLAM + 20, 0.2)], 4), head_tilt=snapv(f, [(SLAM, 4), (1480, 14), (GETUP, -2)], 4))
        return JF, o
    if f < CATCHF:   # blind side: he can't see Toby circle round; hears the hatchet spinning; turns; catches it (slow motion)
        hd = snapv(f, [(1628, 0), (1722, -28), (1740, -48)], 6)
        y = snapy(f, [(1628, YSL), (1766, YT)], 8) if f < 1786 else YT
        o.update(yaw=y, arms='hands', hands=((-0.42, 0.95, 0.3), (0.42, 0.98, 0.32)), head_turn=hd if f < 1766 else lerp(hd, 0, smooth(ramp(f, 1766, 1782))), head_tilt=snapv(f, [(1628, 2), (1722, -6)], 6))
        if f >= 1784: o['hands'] = ((-0.42, 0.95, 0.3), tuple(lerp(a, b, smooth(ramp(f, 1784, CATCHF))) for a, b in zip((0.42, 0.98, 0.32), to_local(JF, YT, CP))))
        return JF, o
    y = YT
    if f < 1824:     # the catch: holds it up in front of his face
        o.update(yaw=y, arms='hands', hands=((-0.42, 0.95, 0.3), to_local(JF, y, CP)), head_tilt=snapv(f, [(CATCHF, -4), (1810, 6)], 4), mach_roll=1.57, hunch=0.18)
        return JF, o
    if f < SW1 - 8:  # now he has a weapon: up behind his head
        o.update(yaw=y, arms='raise', hands=((-0.42, 1.05, 0.3),), head_tilt=snapv(f, [(1824, 0), (1880, -6)], 6), hunch=0.18, crouch=snapv(f, [(1824, 0.0), (1890, 0.12)], 6))
        return JF, o
    if f < fs(50):   # two swings: forehand (left arm), backhand (right arm); then hatchet down, watching him twitch
        if f < SW2 - 8:
            sv = lerp(-0.1, 1.15, smooth(ramp(f, SW1 - 8, SW1 + 6)))
        elif f < SW2 + 10: sv = lerp(1.15, -0.1, smooth(ramp(f, SW2 - 8, SW2 + 6)))
        else: sv = None
        if sv is not None: o.update(yaw=y, arms='swing', swing=sv, hunch=0.2, crouch=0.12, head_tilt=snapv(f, [(SW1 - 8, -4), (SW1 + 6, 8), (fs(44), 0)], 4))
        else: o.update(yaw=y, arms='hands', hands=((-0.42, 0.95, 0.3), (0.42, 0.85, 0.3)), head_tilt=snapv(f, [(SW2 + 10, 4), (2170, 10)], 6), hunch=0.2)
        return JF, o
    if f < fs(52):   # raises it; the last swing takes the head
        if f < SW3 - 8: o.update(yaw=y, arms='raise', hands=((-0.42, 1.05, 0.3),), head_tilt=-6, hunch=0.2, crouch=0.1)
        else: o.update(yaw=y, arms='swing', swing=lerp(-0.1, 1.15, smooth(ramp(f, SW3 - 8, SW3 + 6))), hunch=0.22, crouch=0.12, head_tilt=snapv(f, [(SW3 - 8, -6), (SW3 + 8, 10)], 4))
        return JF, o
    if f < fs(54):   # winner: hatchet hanging at his side, looks down at what's left
        o.update(yaw=y, arms='hands', hands=((-0.42, 0.95, 0.3), (0.42, 0.85, 0.28)), head_tilt=snapv(f, [(fs(52), 10), (fs(52) + 10, 26)], 4), hunch=0.2)
        return JF, o
    if f < 2526:     # his new favourite weapon: brings it up in front of his face and turns it in the moonlight
        o.update(yaw=y, arms='hands', hands=((-0.42, 0.95, 0.3), (0.14, 1.72, 0.44)), mach_roll=lerp(1.0, 2.6, smooth(ramp(f, 2440, 2515))),
                 head_tilt=snapv(f, [(2433, 0), (2450, 8)], 4), head_turn=snapv(f, [(2433, 0), (2470, 10), (2500, -6)], 6), hunch=0.18)
        return JF, o
    J2 = (1.0, 0.0, 12.0)
    if f < 2611:     # turns and walks off into the woods, hatchet in hand
        p = path(f, [(2534, JF), (2604, J2)], lin); y2 = snapy(f, [(2526, YT), (2530, 0)], 6)
        o.update(yaw=y2, walk=1 if 2534 <= f < 2603 else 0, arms='hands', hands=((-0.42, 0.95, 0.3), (0.42, 0.85, 0.28)), head_tilt=6)
        return p, o
    if f < 2671:     # stops; looks back over his shoulder at the burning shack (the machete is still in there)
        o.update(yaw=0, arms='hands', hands=((-0.42, 0.95, 0.3), (0.42, 0.85, 0.28)), head_turn=snapv(f, [(2611, 0), (2618, 78)], 4), head_tilt=snapv(f, [(2611, 6), (2618, 0)], 4))
        return J2, o
    p = path(f, [(2680, J2), (2707, (1.0, 0.0, 13.3))], lin)
    o.update(yaw=0, walk=1 if f >= 2680 else 0, arms='hands', hands=((-0.42, 0.95, 0.3), (0.42, 0.85, 0.28)), head_turn=snapv(f, [(2671, 78), (2676, 0)], 4))
    return p, o
# ---- Ticci Toby ----
GUARD = ((-0.3, 1.05, 0.34), (0.32, 1.12, 0.36))
def _t(o, yaw, hl, hr):
    o['hands'] = (hl, hr); o['yaw'] = yaw; return o
def toby(f):
    o = {'hunch': 0.25, 'crouch': 0.15, 'hatL': 1, 'hatR': 1, 'head_roll': 0.0}
    if f >= TR: o['hatR'] = 0
    if f >= SW1: o['cutL'] = 1; o['hatL'] = 0
    if f >= SW2: o['cutR'] = 1
    if f >= SW3: o['cutN'] = 1
    for c in TICKS: o['head_roll'] += spike(f, c, (24 if TICKS.index(c) % 2 == 0 else -26), 9); o['head_turn'] = o.get('head_turn', 0) + spike(f, c, 14, 9)
    if f < 280: return None
    if f < 404:      # crouched behind a pine, peeking at Jason on the trail
        jp = jason(f)[0]; y = yaw_to(TH, jp)
        _t(o, y, (-0.22, 0.95, 0.32), (0.26, 1.25, 0.34)); o.update(crouch=0.35, hunch=0.4, head_tilt=snapv(f, [(280, -6), (312, 4)], 6), head_turn=o['head_turn'] + snapv(f, [(280, -20), (300, -34)], 5))
        o['head_roll'] += spike(f, 322, 18, 10)
        return TH, o
    if f < 440:      # steps out onto the trail
        p = path(f, [(404, TH), (436, TO)]); hd = heading(f, [(404, TH), (436, TO)])
        _t(o, snapy(f, [(404, yaw_to(TH, JF)), (408, hd if hd is not None else 200), (436, 180)], 5), (-0.3, 0.75, 0.15), (0.32, 0.78, 0.15)); o.update(walk=1 if f < 434 else 0, hunch=0.22)
        return p, o
    if f < 682:
        _t(o, 180, (-0.3, 0.75, 0.15), (0.32, 0.78, 0.15)); o.update(hunch=0.22, head_tilt=snapv(f, [(440, -4), (481, 6), (501, -2)], 4))
        if 511 <= f < 546:   # two hatchets: both up and out
            u = snapv(f, [(511, 0.0), (514, 1.0)], 4); o['hands'] = ((lerp(-0.3, -0.55, u), lerp(0.75, 1.6, u), lerp(0.15, 0.25, u)), (lerp(0.32, 0.58, u), lerp(0.78, 1.65, u), lerp(0.15, 0.25, u)))
            o['mdirL'] = (-0.4, 0.9, 0.2); o['mdirR'] = (0.4, 0.9, 0.2); o['crouch'] = 0.3 * u; o['head_tilt'] = -8
        if 546 <= f < 598:   # drags the edge across his own forearm; nothing
            ux = smooth(ramp(f, 556, 580))
            o['hands'] = ((-0.06, 1.12, 0.42), (lerp(0.26, -0.2, ux), 1.24, lerp(0.42, 0.5, ux))); o['mdirR'] = (-0.95, -0.1, 0.25); o['mdirL'] = (0.2, -0.3, 0.9)
            o['head_tilt'] = snapv(f, [(546, 18), (586, -4)], 4)
        if 598 <= f < 682:   # head twitches: tick, tick (shoulders jerk with it)
            o['hunch'] += sum(0.12 * spike(f, c, 1.0, 8) for c in TICKS[:3])
        if f >= 660: o['crouch'] = snapv(f, [(660, 0.15), (664, 0.4)], 4); o['hunch'] = 0.4
        return TO, o
    if f < 742:      # runs at him, hatchets up
        p = path(f, [(682, TO), (740, TA)], lin)
        ph = f * 0.65
        _t(o, 180, (-0.3, 1.25 + 0.12 * math.sin(ph), 0.3), (0.32, 1.45 + 0.12 * math.sin(ph + math.pi), 0.25)); o.update(run=1, hunch=0.42, crouch=0.15)
        return p, o
    if f < 843:      # chop: right hatchet into his shoulder; low chop: left hatchet into his leg
        s1 = strike(f, C1, 9, 6, 10); s2 = strike(f, C2, 9, 6, 10)
        hitS = to_local(TA, 180, (1.12, 1.62, 9.92), TSC); cockS = (0.34, 2.05, -0.12)
        hitL = to_local(TA, 180, (1.12, 0.78, 9.95), TSC); cockL = (-0.5, 1.4, -0.05)
        hr = tuple(lerp(g, (h if s1 >= 0 else c), abs(s1)) for g, h, c in zip(GUARD[1], hitS, cockS)) if f < C1 + 18 else GUARD[1]
        if C1 - 9 <= f < C1 - 3: hr = tuple(lerp(g, c, smooth(ramp(f, C1 - 9, C1 - 3))) for g, c in zip(GUARD[1], cockS))
        elif C1 - 3 <= f < C1: hr = tuple(lerp(c, h, easein(ramp(f, C1 - 3, C1))) for c, h in zip(cockS, hitS))
        hl = GUARD[0]
        if C2 - 9 <= f < C2 - 3: hl = tuple(lerp(g, c, smooth(ramp(f, C2 - 9, C2 - 3))) for g, c in zip(GUARD[0], cockL))
        elif C2 - 3 <= f < C2: hl = tuple(lerp(c, h, easein(ramp(f, C2 - 3, C2))) for c, h in zip(cockL, hitL))
        elif C2 <= f < C2 + 6: hl = hitL
        elif C2 + 6 <= f < C2 + 16: hl = tuple(lerp(h, g, smooth(ramp(f, C2 + 6, C2 + 16))) for h, g in zip(hitL, GUARD[0]))
        _t(o, 180, hl, hr)
        if C1 - 3 <= f < C1 + 16: o['mdirR'] = dir_local(180, unit(sub((1.25, 1.6, 9.55), to_world(TA, 180, hr, TSC))))
        if C2 - 3 <= f < C2 + 16: o['mdirL'] = dir_local(180, unit(sub((1.15, 0.55, 9.6), to_world(TA, 180, hl, TSC))))
        o.update(hunch=0.3 + 0.25 * max(0, s1) + 0.45 * max(0, s2), crouch=0.15 + 0.35 * max(0, s2), lean=0.1 * max(0, s1))
        return TA, o
    p = add(TA, (0, 0, 0.12))
    if f < 934:      # Jason drops to his knee; Toby laughs, head thrown back in snaps
        _t(o, 180, (-0.42, 1.5, 0.2), (0.45, 1.55, 0.2)); o['mdirL'] = (-0.3, 0.9, 0.1); o['mdirR'] = (0.3, 0.9, 0.1)
        if f >= 898: o['head_tilt'] = -26 + 10 * (1 if (f // 5) % 2 else 0); o['hunch'] = 0.05 + 0.08 * (1 if (f // 5) % 2 else 0); o['smile'] = 1
        return p, o
    if f < 1114:     # swings for his neck; caught; pulls; can't get it back
        hn = to_local(p, 180, grip_world(max(f, NK)), TSC); cock = (0.62, 1.55, -0.3)
        if f < 952: hr = tuple(lerp(g, c, smooth(ramp(f, 934, 952))) for g, c in zip((0.45, 1.55, 0.2), cock)); md = (0.6, 0.6, -0.5)
        elif f < NK: hr = tuple(lerp(c, h, easein(ramp(f, 952, NK))) for c, h in zip(cock, hn)); md = (0.7 * (1 - ramp(f, 952, NK)), 0.0, 1.0)
        else: hr = hn; md = None
        _t(o, 180, (-0.42, 1.3, 0.25), hr)
        o['mdirR'] = md if md else dir_local(180, NDIR)
        o.update(hunch=snapv(f, [(934, 0.25), (952, 0.1), (NK, 0.4), (fs(23), -0.15), (fs(24) + 10, 0.2)], 4), lean=0.0, head_tilt=snapv(f, [(934, -4), (NK, 8), (fs(23), -14), (fs(24), 4)], 4))
        if f >= fs(24): o['hands'] = ((-0.35, 1.75, 0.2), hr); o['mdirL'] = (-0.2, 0.95, 0.1)
        return p, o
    if f < UP:       # steps round to his side and buries the other hatchet in his back: again, and again
        q = path(f, [(1118, p), (1142, TS)]); y = snapy(f, [(1114, 180), (1118, 240), (1142, 270)], 5)
        hr = to_local(q, y, grip_world(f), TSC)
        bp = to_local(q, y, (1.0, 1.15, 9.32), TSC); cock = (-0.25, 2.15, 0.15)
        u = max([strike(f, c, 10, 5, 9) for c in BK] + [0.0]); un = min([strike(f, c, 10, 5, 9) for c in BK] + [0.0])
        hl = tuple(lerp(c, b, u) for c, b in zip(cock, bp)) if u > 0 else tuple(lerp(c, e, -un / 0.15) for c, e in zip(cock, (-0.3, 2.3, 0.0)))
        if f < 1150: hl = tuple(lerp(a, b, smooth(ramp(f, 1118, 1150))) for a, b in zip((-0.35, 1.75, 0.2), cock))
        _t(o, y, hl, hr); o['mdirR'] = dir_local(y, NDIR)
        o['mdirL'] = dir_local(y, unit(sub((1.0, 1.0, 9.38), to_world(q, y, hl, TSC)))) if u > 0.3 else (0.0, 0.8, 0.6)
        o.update(walk=1 if 1119 <= f < 1141 else 0, hunch=0.3 + 0.35 * max(0, u), crouch=0.1 + 0.1 * max(0, u), head_tilt=8 + 10 * max(0, u))
        if f >= fs(28): o['head_tilt'] = snapv(f, [(fs(28), 8), (fs(28) + 10, -6)], 4); o['head_turn'] = o.get('head_turn', 0) + snapv(f, [(fs(28), 0), (fs(28) + 10, 30)], 4)
        return q, o
    if f < fs(31):   # lifted off his feet, hanging from the hatchet
        hw = lift_world(f); hp_ = hang_pos(hw, 180); u = smooth(ramp(f, UP, UP + 26))
        q = tuple(lerp(a, b, u) for a, b in zip(TS, hp_)); y = ylerp(270, 180, u)
        if u >= 1: q = hp_
        sw = math.sin((f - UP) * 0.22) * (1 if f > UP + 20 else 0)
        _t(o, y, (-0.42 + 0.08 * sw, 1.05 + 0.15 * sw, 0.35), to_local(q, y, hw, TSC)); o['mdirR'] = (0.0, 1.0, -0.15); o['mdirL'] = (-0.3, -0.6, 0.6)
        o.update(hunch=0.05, crouch=0.0, head_tilt=-28, kick=0.25 * max(0, sw) if u >= 1 else 0, smile=1 if f > fs(30) + 20 else 0)
        o['head_turn'] = o.get('head_turn', 0) + 10 * sw
        return q, o
    if f < SLAM:     # swung round through the air into the pine
        ang, u = swing_state(f); r_ = lerp(math.dist((JF[0], JF[2]), (hang_pos(LIFT1, 180)[0], hang_pos(LIFT1, 180)[2])), 0.62, u)
        q = add(JF, fwd(ang), r_); q = (q[0], lerp(hang_pos(LIFT1, 180)[1], 0.5, u) + 0.12 * math.sin(math.pi * u), q[2]); y = ang + 180
        _t(o, y, (-0.55, 1.4, 0.0), THANG); o['mdirR'] = (0.0, 1.0, -0.15); o['mdirL'] = (-0.8, 0.4, -0.3)
        o.update(hunch=-0.1, head_tilt=-20, kick=0.3, lean=-0.1)
        return q, o
    if f < 1480:     # smashed into the trunk, slides down it
        u = smooth(ramp(f, SLAM + 4, 1472)); q = (TI[0], lerp(0.5, 0.0, u), TI[2]); y = YSL + 180
        _t(o, y, (-0.62, 1.55 - 0.4 * u, -0.05), (0.6, 1.6 - 0.45 * u, -0.05)); o['mdirR'] = (0.6, 0.6, -0.3); o['mdirL'] = (-0.6, 0.6, -0.3)
        o.update(hunch=snapv(f, [(SLAM, -0.25), (SLAM + 6, -0.05)], 3), head_tilt=snapv(f, [(SLAM, -32), (SLAM + 8, 10)], 3), crouch=0.7 * u, head_turn=o.get('head_turn', 0) + spike(f, SLAM + 2, -30, 12))
        return q, o
    yk = YSL + 90
    if f < GETUP:    # kneeling at the foot of the tree, folds over backwards, way too far
        bend = snapv(f, [(1480, 0.1), (1490, -1.15)], 6)
        _t(o, yk, (-0.45, 0.5, -0.35), (0.45, 0.48, -0.35)); o['mdirR'] = (0.2, -0.9, -0.3); o['mdirL'] = (-0.2, -0.9, -0.3)
        o.update(kneel=1.0, crouch=0.0, hunch=bend, head_tilt=snapv(f, [(1480, 0), (1490, -45)], 6))
        return TK, o
    yf = yaw_to(TK, JF)
    if f < 1628:     # snaps upright in one move; faces Jason; twitching; smiling under the guard
        up = snapv(f, [(GETUP, 0.0), (GETUP + 1, 1.0)], 3)
        _t(o, ylerp(yk, yf, up), GUARD[0], GUARD[1]); o.update(kneel=1 - up, hunch=lerp(-1.15, 0.25, up), head_tilt=lerp(-45, -2, up))
        if 1571 <= f < 1592:
            for c in (1572, 1577, 1583, 1588): o['head_roll'] += spike(f, c, 20 if c % 2 else -22, 5); o['head_turn'] = o.get('head_turn', 0) + spike(f, c, -16, 5)
        if f >= 1595: o['smile'] = 1; o['head_roll'] += snapv(f, [(1595, 0.0), (1600, 18.0)], 4); o['head_tilt'] = 6
        return TK, o
    if f < CATCHF + 24:   # circles round to his blind side and throws the right hatchet; holds the follow-through through the slow motion
        WPT = add(add(JF, BLIND, 1.6), fwd(YSL + 180), 1.1)
        pts = [(1636, TK), (1660, WPT), (1680, TT)]
        q = path(f, pts, lin); hd = heading(f, pts)
        yt = yaw_to(TT, JF)
        y = hd if (hd is not None and 1636 <= f < 1680) else (yf if f < 1636 else yt)
        if f < 1680: _t(o, y, (-0.3, 1.25, 0.3), (0.32, 1.45, 0.25)); o.update(run=1 if 1636 <= f < 1680 else 0, hunch=0.42)
        else:
            cock = (0.34, 1.95, -0.38); rel = (0.12, 1.5, 0.62)
            hr = tuple(lerp(g, c, smooth(ramp(f, 1680, 1690))) for g, c in zip((0.32, 1.45, 0.25), cock)) if f < 1690 else tuple(lerp(c, r, easein(ramp(f, 1690, TR))) for c, r in zip(cock, rel))
            _t(o, yt, (-0.4, 1.1, 0.25), hr); o['mdirR'] = (0.0, 0.7, -0.7) if f < TR else (0.0, 0.0, 1.0)
            o.update(hunch=0.15 if f < TR else 0.45, lean=0.0, head_tilt=-4 if f < TR else 8)
            if f >= CATCHF: o['hands'] = ((-0.4, 1.1, 0.25), (0.32, 1.0, 0.3)); o['hunch'] = 0.25
        return q, o
    yt = yaw_to(TT, JF)
    if f < 1880:
        _t(o, yt, (-0.32, 1.95, 0.12), (0.32, 1.0, 0.3)); o['mdirL'] = (0.0, 0.8, -0.6); o.update(hunch=0.25, head_tilt=-2)
        return TT, o
    if f < 1914:     # charges, the left hatchet up over his head
        q = path(f, [(1880, TT), (1912, TA3)], lin); ph = f * 0.65
        _t(o, yt, (-0.28, 2.0, 0.1), (0.32, 1.25 + 0.12 * math.sin(ph), 0.3)); o['mdirL'] = (0.0, 0.8, -0.6); o.update(run=1, hunch=0.42)
        return q, o
    if f < fs(46):   # mid-chop the left arm comes off; looks at it; keeps coming; the right arm comes off
        q = TA3
        if f >= 2011: q = path(f, [(2014, TA3), (2034, add(JF, fwd(YT), 0.78))], smooth)
        hl = tuple(lerp(a, b, smooth(ramp(f, 1914, SW1))) for a, b in zip((-0.28, 2.0, 0.1), (-0.32, 2.15, -0.15)))
        hr = (0.32, 1.1, 0.3)
        if f >= 2011: hr = tuple(lerp(a, b, smooth(ramp(f, 2014, 2034))) for a, b in zip((0.32, 1.1, 0.3), (0.18, 1.45, 0.6)))
        _t(o, yt, hl, hr); o['mdirL'] = (0.0, 0.7, -0.7)
        o.update(walk=1 if 2014 <= f < 2033 else 0, hunch=snapv(f, [(1914, 0.25), (SW1, 0.05), (SW1 + 6, 0.35), (2011, 0.2)], 3),
                 head_tilt=snapv(f, [(1914, -6), (SW1 + 8, 30), (1990, 34), (2011, 0)], 4), head_turn=o.get('head_turn', 0) + snapv(f, [(1914, 0), (SW1 + 8, -40), (2011, 0)], 4))
        if f >= SW2: o['hunch'] = snapv(f, [(SW2, 0.05), (SW2 + 6, 0.3)], 3); o['head_turn'] = o.get('head_turn', 0) + snapv(f, [(SW2, 0), (SW2 + 8, 35), (2100, 0)], 4)
        return q, o
    q = add(JF, fwd(YT), 0.78)
    if f < SW3:      # no arms; just stands there twitching: tick, tick
        _t(o, yt, (-0.3, 0.8, 0.2), (0.3, 0.8, 0.2)); o.update(hunch=0.22, head_tilt=snapv(f, [(2107, 2), (2170, -4)], 6))
        o['hunch'] += sum(0.14 * spike(f, c, 1.0, 8) for c in TICKS[3:])
        return q, o
    # the head comes off; the body stands a beat, drops to its knees, falls flat
    _t(o, yt, (-0.3, 0.8, 0.2), (0.3, 0.8, 0.2))
    kn = smooth(ramp(f, SW3 + 12, SW3 + 22)); fall = smooth(ramp(f, SW3 + 32, SW3 + 46))
    o.update(hunch=0.2, kneel=kn * (1 - fall), pitch=88 * fall, head_tilt=0)
    q = add(q, fwd(yt), 0.05 * fall); q = (q[0], 0.14 * fall, q[2])
    return q, o
# ---- the Rake, still pinned to the floor of the burning shack (opening) ----
def rake(f):
    if not (89 <= f < 135): return None
    a1 = math.sin(f * 0.35); a2 = math.sin(f * 0.35 + 2.0)
    o = {'yaw': YPIN, 'pitch': 90, 'hunch': -0.55, 'crouch': 0.0, 'hands': ((-0.5, 1.75 + 0.2 * a1, 0.12), (0.5, 1.75 + 0.2 * a2, 0.12)), 'head_tilt': -70,
         'head_turn': 8 * math.sin(f * 0.2), 'broken': 1.0, 'mouth': 1 if (f // 12) % 3 else 0, 'cuts': 1, 'twitch': 1}
    return RPIN, o
_RAW = {}
def raw_actors(f):
    if f not in _RAW:
        out = []; ox = SX['shack']
        for fn, who in ((jason, 'jason'), (toby, 'toby'), (rake, 'rake')):
            r = fn(f)
            if r: out.append(A(who, r[1], r[0], 0.65, ox))
        _RAW[f] = out
    return _RAW[f]
