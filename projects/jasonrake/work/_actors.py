# ---- Jason ----
def jason(f):
    o = {'mask': 1, 'arms': 'hang', 'hunch': 0.14, 'blood': 0.6, 'mach_drip': 1}
    if f >= 1072: o['back'] = 1; o['blood'] = 0.8
    if f >= 1380: o['maskt'] = 'crack'
    if f >= 2240: o['maskt'] = 'split'
    if f < 213: return None
    if f < 851:      # standing in the dark, facing the window; never sleeps; the whisper turns his head
        o.update(yaw=snapy(f, [(213, 0), (811, 0), (830, -40)], 6), head_tilt=snapv(f, [(213, 6), (262, 0), (378, -4), (429, 2), (533, 0)], 6),
                 head_turn=snapv(f, [(213, 0), (300, 8), (378, -6), (470, 0), (811, 0), (822, -45)], 6), hunch=0.18, breathe=0.6)
        return JC, o
    if f < 1002:     # whirls round and slashes at the bed: nothing there; looks at the wall, the ceiling
        y = snapy(f, [(851, -40), (858, YJB)], 4)
        o.update(yaw=y, arms='swing' if f < 900 else 'raise', swing=V(f, [(851, -0.1), (860, -0.1), (868, 1.15), (900, 1.15)]),
                 head_turn=snapv(f, [(851, 0), (924, -40), (950, -55), (970, 0)], 5), head_tilt=snapv(f, [(851, 4), (924, -6), (970, -50), (990, -45)], 5), crouch=0.12)
        return JC, o
    if f < 1119:     # it's behind him; four claws down his back; he arches
        o.update(yaw=YJB, arms='raise', head_tilt=snapv(f, [(1002, -40), (1020, 0), (1069, -10), (1075, -32), (1095, 10)], 4),
                 hunch=snapv(f, [(1002, 0.14), (1069, -0.15), (1095, 0.3)], 4), head_turn=snapv(f, [(1002, 0), (1095, 25)], 5), lean=snapv(f, [(1069, 0.0), (1072, -0.12), (1095, 0.0)], 4))
        return JC, o
    if f < 1228:     # turns, steps under the beam, chops up at it hanging there; the blade bites into the beam; he tugs
        p = path(f, [(1119, JC), (1150, JB)]); hd = heading(f, [(1119, JC), (1150, JB)])
        y = snapy(f, [(1119, YJB), (1126, hd if hd is not None else 180), (1150, 180)], 5)
        o.update(yaw=y, walk=1 if 1121 < f < 1149 else 0, arms='raise' if f < 1172 else 'hands', head_tilt=snapv(f, [(1119, 0), (1150, -40), (1181, -30)], 4))
        if f >= 1172:
            tug = 0.05 * math.sin((f - 1200) * 0.9) if f >= 1200 else 0.0
            o['hands'] = ((-0.42, 1.05, 0.3), to_local(JB, 180, (GRIP[0], GRIP[1] - tug, GRIP[2]))); o['nomach'] = 1 if f >= 1180 else 0
            o['hunch'] = 0.2 + (0.08 * math.sin((f - 1200) * 0.9) if f >= 1200 else 0)
        return p, o
    if f < 1450:     # it lands on his chest, stabs at the eye holes; he staggers back; the mask cracks; blind
        p = path(f, [(1253, JB), (1300, (-0.35, 0.0, 1.0)), (1363, (-0.4, 0.0, 1.15)), (1420, JL)])
        y = snapy(f, [(1228, 180), (1253, 175), (1300, 185), (1363, 180), (1450, 0)], 5)
        stag = 1 if (1265 < f < 1299 or 1330 < f < 1362 or 1409 < f < 1419) else 0
        o.update(yaw=y, walk=stag, nomach=1, arms='hands', head_tilt=snapv(f, [(1228, -20), (1253, -6), (1281, -18), (1309, -10), (1338, -22), (1364, -8), (1380, -30), (1408, 14)], 3),
                 head_turn=snapv(f, [(1228, 0), (1281, 14), (1294, -14), (1309, 16), (1323, -12), (1338, 10), (1364, 0), (1420, 18), (1435, -18)], 3),
                 hands=(((-0.32, 1.35, 0.42), (0.32, 1.3, 0.4)) if f < 1366 else ((-0.12, 1.85, 0.32), (0.45, 0.75, 0.15))), hunch=snapv(f, [(1228, 0.14), (1253, -0.05), (1366, 0.3), (1420, 0.2)], 4))
        return p, o
    if f < 1690:     # listens: head snaps left at the whisper, right at the whisper, then still
        o.update(yaw=0, nomach=1, arms='hands', hands=((-0.42, 1.0, 0.25), (0.42, 1.0, 0.25)), head_tilt=snapv(f, [(1450, 10), (1488, 4), (1604, -2), (1648, 6)], 5),
                 head_turn=snapv(f, [(1450, 0), (1460, 12), (1519, -55), (1560, -20), (1575, 55), (1611, 0)], 3), hunch=0.22, crouch=snapv(f, [(1450, 0.05), (1604, 0.15)], 6))
        return JL, o
    if f < 1855:     # grabs the hand; snaps every finger back, one by one
        rk = rake(f)
        hw = rake_hand_w(rk[0], rk[1]['yaw'], rk[1]['hands'][1])
        o.update(yaw=0, nomach=1, arms='hands', hands=(to_local(JL, 0, hw), (0.42, 1.05, 0.3)), head_tilt=snapv(f, [(1690, 4), (1725, 12), (1766, 20)], 4),
                 head_turn=snapv(f, [(1690, 0), (1725, -10)], 5), hunch=snapv(f, [(1690, 0.22), (1700, 0.32)], 4), sqz=1)
        return JL, o
    if f < 1974:     # rips the machete out of the beam; stabs down and pins it to the floor
        if f < 1889:
            p = path(f, [(1855, JL), (1872, JB)]); hd = heading(f, [(1855, JL), (1872, JB)])
            o.update(yaw=snapy(f, [(1855, 0), (1858, hd if hd is not None else 180), (1872, 180)], 4), walk=1 if 1856 < f < 1871 else 0, nomach=1, arms='hands',
                     hands=((-0.42, 1.0, 0.28), to_local(JB, 180, (GRIP[0], GRIP[1] - (0.12 * smooth(ramp(f, 1874, 1886))), GRIP[2])) if f >= 1866 else (0.42, 1.2, 0.3)),
                     head_tilt=snapv(f, [(1855, 0), (1872, -25)], 4), hunch=snapv(f, [(1855, 0.2), (1880, 0.4)], 4))
            return p, o
        jp = add(add(RPIN, fwd(YPIN), 0.9), fwd(YPIN + 90), -0.6); jp = (jp[0], 0.0, jp[2])
        p = path(f, [(1889, JB), (1912, jp)]); hd = heading(f, [(1889, JB), (1912, jp)])
        y = snapy(f, [(1889, 180), (1892, hd if hd is not None else 0), (1912, yaw_to(jp, add(RPIN, fwd(YPIN), 1.4)))], 4)
        o.update(yaw=y, walk=1 if 1891 < f < 1911 else 0, arms='chop' if f < 1934 else 'hands', swing=chopv(f, [1930], 14, 6),
                 hands=((-0.35, 0.95, 0.45),) if f < 1934 else ((-0.35, 0.95, 0.45), to_local(jp, y, pin_pts()[0])), nomach=1 if f >= 1930 else 0,
                 hunch=snapv(f, [(1889, 0.2), (1917, 0.4), (1930, 0.9)], 4), crouch=snapv(f, [(1889, 0.0), (1930, 0.3)], 4), head_tilt=snapv(f, [(1889, 0), (1917, 30)], 4))
        if f >= 1950: o.update(arms='hang', hunch=snapv(f, [(1950, 0.9), (1962, 0.3)], 4), crouch=snapv(f, [(1950, 0.3), (1962, 0.0)], 4))
        return p, o
    if f < 2083:     # stands over it; walks to the table; kicks the lantern over
        jp = add(add(RPIN, fwd(YPIN), 0.9), fwd(YPIN + 90), -0.6); jp = (jp[0], 0.0, jp[2])
        if f < 2022: o.update(yaw=yaw_to(jp, RPIN) + 40, nomach=1, head_tilt=22, hunch=0.3); return jp, o
        p = path(f, [(2022, jp), (2040, JT)]); hd = heading(f, [(2022, jp), (2040, JT)])
        ty = yaw_to(JT, (2.6, 0, -1.6))
        o.update(yaw=hd if (hd is not None and f < 2040) else ty, walk=1 if 2023 < f < 2039 else 0, nomach=1, kick=V(f, [(2040, 0.0), (2046, 1.0), (2054, 0.0)]) if 2040 <= f <= 2054 else 0.0,
                 head_tilt=snapv(f, [(2022, 10), (2040, 16), (2062, 26)], 4))
        return p, o
    if f < 2431:     # walks out of the burning shack, down the path; the mask splits; a flashlight in the woods; he turns to it
        pts = [(2083, JT), (2108, DOORP), (2132, OUTP), (2214, (0.95, 0.0, 7.2)), (2300, (0.9, 0.0, 9.2)), (2330, (0.88, 0.0, 9.6))]
        p = path(f, pts, lin); hd = heading(f, pts)
        y = hd if (hd is not None and f < 2330) else 0
        if f >= 2370: y = snapy(f, [(2370, 0), (2385, yaw_to((0.88, 0, 9.6), TORCH) * 0.6)], 8)
        o.update(yaw=y, walk=1 if f < 2328 else 0, nomach=1, head_tilt=snapv(f, [(2083, 6), (2215, 10), (2280, 2), (2385, -4)], 6),
                 head_turn=snapv(f, [(2083, 0), (2385, 0), (2400, yaw_to((0.88, 0, 9.6), TORCH) * 0.4)], 6), blood=0.9)
        return p, o
    if f >= 2570: o.update(yaw=yaw_to((0.88, 0, 9.6), TORCH) * 0.6, nomach=1, blood=0.9); return (0.88, 0.0, 9.6), o
    return None
# ---- the Rake ----
def rake(f):
    o = {'hunch': 0.75, 'crouch': 0.55, 'hands': ((-0.1, 1.3, 0.4), (0.12, 1.25, 0.42)), 'head_tilt': 18, 'yaw': YB, 'mouth': 0, 'curl': 0.4}
    if f < 104: return None
    if f < 213:      # the opening: something hunched drags the pelt up the trail to the shack door
        u = smooth(ramp(f, 104, 212)); p = (lerp(0.95, 1.05, u), 0.0, lerp(11.5, 3.6, u))
        o.update(yaw=180 + 6 * math.sin(f * 0.21), walk=1, hunch=0.85, crouch=0.35, head_tilt=8, head_turn=snapv(f, [(104, 0), (150, -25), (175, 15), (200, 0)], 5),
                 hands=((-0.35, 0.75, 0.25), (0.3, 0.45, -0.35)), pelt=1, curl=0.6)
        return p, o
    if f < 262: return None
    if f < 866:      # crouched on the foot of the bed, chewing the pelt; the hand; whispers
        chew = 693 <= f < 790
        o.update(head_tilt=snapv(f, [(262, 22), (533, 10), (559, -6), (589, -2), (628, 14), (693, 26), (790, 4), (800, -4)], 5),
                 head_turn=snapv(f, [(262, -20), (533, 0), (790, -10), (800, 12), (811, 22)], 6),
                 mouth=(1 if (chew and (f // 9) % 2 == 0) or (811 <= f < 840) else 0), pelt=1 if f < 790 else 0)
        if 628 <= f < 693:   # holds the hand up to the light, fingers flexing
            o['hands'] = ((-0.1, 1.3, 0.4), (0.32, 1.55, 0.5)); o['curl'] = 0.3 + 0.5 * abs(math.sin((f - 628) * 0.12)); o['pelt'] = 0
        if chew: o['head_tilt'] += 6 * math.sin(f * 0.7)
        if f >= 790: o['hands'] = ((-0.35, 0.95, 0.45), (0.38, 0.92, 0.48))
        return RB, o
    if 924 <= f < 970:     # on the west wall, head twisted back over its shoulder
        o.update(yaw=-90, hunch=0.25, crouch=0.45, hands=((-0.35, 1.95, 0.3), (0.38, 2.05, 0.28)), head_turn=snapv(f, [(924, 120), (940, 160)], 4), head_tilt=-10, mouth=1 if f >= 948 else 0)
        return RWALL, o
    if 970 <= f < 1002:    # upside down on the ceiling
        o.update(yaw=YB, pitch=180, hunch=1.1, crouch=0.75, hands=((-0.35, 0.05, 0.62), (0.38, 0.05, 0.66)), head_tilt=snapv(f, [(970, -80), (985, -100)], 4), head_turn=170)
        return CEILR, o
    if 1002 <= f < 1119:   # rises up behind him; claws down his back
        rise = snapv(f, [(1002, 0.7), (1015, 0.15)], 5)
        hr = path(f, [(1050, (0.35, 1.1, 0.4)), (1062, (0.35, 2.0, 0.3)), (1069, (0.3, 2.05, 0.45)), (1080, (0.05, 0.95, 0.55)), (1095, (0.25, 0.9, 0.4))], lambda u: smooth(u) if u > 0 else 0)
        o.update(yaw=YJB, hunch=snapv(f, [(1002, 0.9), (1015, 0.35)], 5), crouch=rise, hands=((-0.35, 1.05, 0.45), hr), head_tilt=snapv(f, [(1002, 10), (1015, -10), (1069, 6)], 4),
                 head_turn=10, mouth=1 if 1062 <= f < 1100 else 0, curl=0.8)
        return RBEH, o
    if 1150 <= f < 1181:   # hangs from the beam, swinging slightly
        o.update(yaw=0, pitch=180, hunch=0.6, crouch=0.6, hands=((-0.3, 0.02, 0.1), (0.3, 0.02, 0.12)), head_tilt=-60, head_turn=180, mouth=1)
        return (RHANG[0] + 0.05 * math.sin(f * 0.3), RHANG[1], RHANG[2]), o
    if 1181 <= f < 1253:   # drops away to the floor, then leaps
        if f < 1190:
            u = ramp(f, 1181, 1190); o.update(yaw=0, pitch=180 * (1 - smooth(u)), hunch=0.8, crouch=0.6, hands=((-0.4, 1.4, 0.5), (0.4, 1.4, 0.5)))
            return (lerp(RHANG[0], RDROP[0], u), lerp(1.4, 0.0, easein(u)), lerp(RHANG[2], RDROP[2], u)), o
        if f < 1241:
            o.update(yaw=yaw_to(RDROP, JB), hunch=1.1, crouch=0.7, hands=((-0.32, 0.06, 0.6), (0.34, 0.06, 0.62)), head_tilt=-40, mouth=1 if f > 1228 else 0)
            return RDROP, o
        u = ramp(f, 1241, 1253); tp = add(JB, fwd(180), 0.42); tp = (tp[0], 0.55, tp[2])
        o.update(yaw=yaw_to(RDROP, JB), hunch=0.6, crouch=0.6, hands=((-0.5, 1.6, 0.5), (0.5, 1.6, 0.5)), mouth=1)
        return (lerp(RDROP[0], tp[0], u), lerp(0.0, tp[1], u) + 0.6 * math.sin(math.pi * u), lerp(RDROP[2], tp[2], u)), o
    if 1253 <= f < 1366:   # on his chest, stabbing at the eye holes
        jp = jason(f)[0]; jy = jason(f)[1]['yaw']; me = add(jp, fwd(jy), 0.42); me = (me[0], 0.55, me[2])
        my = jy + 180; eye = add((jp[0], 1.86, jp[2]), fwd(jy), 0.2)
        def eyel(dx): return to_local(me, my, add(eye, (math.cos(math.radians(jy)) * dx, 0, -math.sin(math.radians(jy)) * dx)), RKS)
        hs = []
        for side, sgn in ((0, -1), (1, 1)):
            tgt = eyel(sgn * 0.055); back_ = (tgt[0] + sgn * 0.15, tgt[1] + 0.18, tgt[2] - 0.3)
            u = 0.0
            for c in STABS[side::2] + [x + 7 for x in STABS[1 - side::2]]:
                if c - 7 <= f < c: u = max(u, smooth(ramp(f, c - 7, c - 1)))
                elif c <= f < c + 5: u = max(u, 1 - smooth(ramp(f, c, c + 5)))
            hs.append(tuple(lerp(b_, t_, u) for b_, t_ in zip(back_, tgt)))
        o.update(yaw=my, hunch=0.35, crouch=0.6, hands=tuple(hs), head_tilt=-15, mouth=1, curl=0.2)
        return me, o
    if 1366 <= f < 1488:   # drops off and slinks into the dark
        if f < 1380:
            u = ramp(f, 1366, 1380); jp = jason(f)[0]; o.update(yaw=200, hunch=1.0, crouch=0.6, hands=((-0.32, 0.06, 0.6), (0.34, 0.06, 0.62)), mouth=1)
            return (jp[0] - 0.2 - 0.7 * u, 0.55 * (1 - easein(u)), jp[2] - 0.45 - 0.5 * u), o
        return None
    if 1488 <= f < 1604:   # whispering at his left ear, then his right
        p = RL if f < 1546 else RR; o.update(yaw=yaw_to(p, JL), hunch=0.55, crouch=0.15, hands=((-0.35, 1.25, 0.45), (0.38, 1.3, 0.48)), head_tilt=-8,
                                               mouth=1 if (1491 <= f < 1515 or 1549 <= f < 1572) else 0, head_turn=snapv(f, [(1488, 20), (1546, -20)], 4))
        return p, o
    if 1604 <= f < 1855:   # silence: right in front of him; claws up slowly; grabbed; the fingers snap
        rise = snapv(f, [(1604, 0.55), (1648, 0.25)], 8)
        hr = path(f, [(1648, (0.38, 1.3, 0.48)), (1668, (0.3, 1.75, 0.55))], smooth)
        o.update(yaw=180, hunch=snapv(f, [(1604, 0.9), (1648, 0.45)], 8), crouch=rise, hands=((-0.35, 1.2, 0.45), hr), head_tilt=snapv(f, [(1604, -20), (1648, -5)], 6), curl=0.6,
                 mouth=1 if f >= 1766 else 0, broken=0.0)
        if f >= 1690:
            br = snapv(f, [(1690, 0.0)] + [(c, (k + 1) / 3.0) for k, c in enumerate(SNAPS)], 2)
            o.update(broken=br, hands=((-0.45, 1.0, 0.4), (0.3, 1.75, 0.55)), head_tilt=snapv(f, [(1690, -5), (1766, -30), (1791, -20), (1822, -35)], 3),
                     hunch=snapv(f, [(1690, 0.45), (1766, 0.7)], 4), head_turn=snapv(f, [(1766, 0), (1791, 20), (1822, -20)], 3))
        if f >= 1830: u = ramp(f, 1830, 1855); o['hunch'] = 0.9; o['crouch'] = 0.5
        return RF, o
    if 1855 <= f < 1930:   # flees on all fours toward the door
        pts = [(1855, RF), (1880, RF), (1917, RPIN[:1] + (0.0,) + RPIN[2:])]
        p = path(f, pts, lin); ph = f * 0.75; gal = 1880 <= f < 1917
        hl = (-0.3, 0.05 + (0.12 * max(0, math.sin(ph)) if gal else 0), 0.72 + (0.18 * math.sin(ph) if gal else 0))
        hr_ = (0.32, 0.05 + (0.12 * max(0, math.sin(ph + 1.2)) if gal else 0), 0.75 + (0.18 * math.sin(ph + 1.2) if gal else 0))
        o.update(yaw=YPIN, hunch=1.3, crouch=0.6, hands=(hl, hr_), run=1 if gal else 0, head_tilt=-50, broken=1.0, mouth=1)
        if f >= 1917: u = ramp(f, 1917, 1930); o.update(pitch=90 * smooth(u), hunch=1.3 - 1.0 * u); p = (p[0], 0.15 * u, p[2])
        return p, o
    if 1930 <= f < 2083 or f >= 2499:   # pinned: still crawling, claws scraping the boards
        sc = 1 if (1974 <= f < 2022 or f >= 2499) else 0.4
        a1 = math.sin(f * 0.35) * sc; a2 = math.sin(f * 0.35 + 2.0) * sc
        o.update(yaw=YPIN, pitch=90, hunch=-0.55, crouch=0.0, hands=((-0.5, 1.75 + 0.2 * a1, 0.12), (0.5, 1.75 + 0.2 * a2, 0.12)), head_tilt=snapv(f, [(1930, -65), (1974, -75)], 4),
                 head_turn=8 * math.sin(f * 0.2), broken=1.0, mouth=1 if (f // 12) % 3 else 0, cuts=1)
        if f >= 2499: o['mouth'] = 0; o['hands'] = ((-0.5, 1.8, 0.12), (0.5, 1.8 + 0.08 * math.sin(f * 0.9), 0.12)); o['twitch'] = 1
        return RPIN, o
    return None
_RAW = {}
def raw_actors(f):
    if f not in _RAW:
        out = []; S_ = shot_at(f); ox = SX[S_[3]]
        if S_[3] == 'shack':
            for fn, who in ((jason, 'jason'), (rake, 'rake')):
                r = fn(f)
                if r: out.append(A(who, r[1], r[0], 0.65, ox))
        _RAW[f] = out
    return _RAW[f]
INB = 10
def _jump(o0, o1):
    if o0.get('arms', 'hands') != o1.get('arms', 'hands'): return True
    h0, h1 = o0.get('hands'), o1.get('hands')
    if bool(h0) != bool(h1): return bool(h1)
    if not h0: return False
    return any(math.dist(p, q) > 0.12 for p, q in zip(h0, h1))
def actors(f, sid):
    out = []
    for a in raw_actors(f):
        for j in range(f, f - INB, -1):
            pa = next((b for b in raw_actors(j - 1) if b['who'] == a['who']), None) if j >= 1 else None
            ca = next((b for b in raw_actors(j) if b['who'] == a['who']), None)
            if not pa or not ca: break
            if _jump(pa['opts'], ca['opts']):
                a = dict(a); o = dict(a['opts']); po = pa['opts']
                o['arms_prev'] = po.get('arms', 'hands' if a['who'] == 'rake' else 'hang'); o['hands_prev'] = po.get('hands')
                o['arms_u'] = pose_c((f - j + 1) / float(INB + 1)); a['opts'] = o
                break
        out.append(a)
    return out
