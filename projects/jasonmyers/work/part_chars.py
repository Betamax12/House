
# ---- Jason ----
DRAG_H = (-0.24, 1.0, -0.3)      # left fist gripping Michael's ankles behind him while dragging (inside arm reach)
import functools
HANGH = ((-0.42, 0.95, 0.28), (0.42, 0.95, 0.28))
def where(f):
    if f < CAMP0: return 'street'
    if UND0 <= f < MASK1: return 'under'
    return 'camp'
def chop(f, c, cock=(0.35, 2.2, 0.0), hit=(0.15, 1.55, 0.72), rest=None):
    rest = rest or HANG[1]
    if c - 10 <= f < c - 4: return snap3(f, [(c - 10, rest), (c - 7, cock)], 3), (0.3, 1.0, -0.2)
    if c - 4 <= f < c: u = easein(ramp(f, c - 4, c)); return LV(cock, hit, u), unit(LV((0.3, 1.0, -0.2), (-0.2, -0.2, 1.0), u))
    if c <= f < c + 6: return hit, (-0.2, -0.2, 1.0)
    if c + 6 <= f < c + 13: return snap3(f, [(c + 6, hit), (c + 9, rest)], 3), None
    return None, None
@functools.lru_cache(maxsize=None)
def jason(f):
    o = {'arms': 'hands', 'hunch': 0.16, 'blood': 0.9, 'hat': 1, 'hat2': 1, 'hands': HANG, 'mkw': 1 if f >= KN else 0}
    if f < 255:            # climbs out of the storm drain; stands in the road; the kids crowd round
        if f < 52:
            u = smooth(ramp(f, 6, 50)); p = (MH[0], lerp(-1.95, 0.0, u), MH[2] + 0.35 * smooth(ramp(f, 34, 52)))
            hl = snap3(f, [(0, (-0.45, 1.9, 0.4)), (14, (-0.5, 1.5, 0.45)), (30, (-0.55, 0.9 + 1.95 * (1 - u), 0.5))], 5)
            hr = snap3(f, [(0, (0.45, 1.95, 0.4)), (20, (0.5, 1.55, 0.45)), (36, (0.55, 0.95, 0.5))], 5)
            o.update(yaw=0, hands=(hl, hr), hunch=0.35 - 0.2 * u, head_tilt=snapv(f, [(0, -10), (20, 6), (40, 0)], 5), crouch=0.3 * (1 - u), tp=1 if f == 0 else 0)
            return p, o
        o.update(yaw=snapy(f, [(52, 0), (112, 20), (160, -15), (206, 25), (240, 0)], 6),
                 head_tilt=snapv(f, [(52, 0), (66, -6), (112, 18), (160, 22), (206, 26), (240, 8)], 5),
                 head_turn=snapv(f, [(52, 0), (66, 28), (90, -24), (112, 0), (160, -14), (206, 20), (240, 0)], 5))
        return J1, o
    if f < 846:            # watches Michael step out; stands his ground; "so does Jason" (rolls his neck)
        yt = yaw_to(J1, M1) if f < 494 else yaw_to(J1, M2)
        o.update(yaw=snapy(f, [(255, 0), (375, 0), (392, yt), (560, yaw_to(J1, M2)), (802, 90)], 6),
                 head_tilt=snapv(f, [(255, 6), (802, 14), (815, -12), (826, 18), (836, 4)], 4),
                 head_turn=snapv(f, [(255, 0), (802, -22), (815, 22), (830, 0)], 4))
        return J1, o
    if f < 1128:           # the slowest walk at Michael
        p = path(f, [(901, J1), (1098, JM)], lin)
        o.update(yaw=90, walk=1 if 901 <= f < 1097 else 0, head_tilt=snapv(f, [(846, 6), (1031, 12), (1065, 22), (1090, 8)], 5),
                 head_turn=snapv(f, [(846, 0), (1040, 30), (1065, 60), (1085, 0)], 5))
        return p, o
    if f < KNOCK - 12:     # knife in his chest; hatchet into Michael's shoulder; neither falls; an hour of it
        hr, md, hl, md2 = HANG[1], None, HANG[0], None
        mh_ = to_local(JM, 90, ml(MM_, -90, (-0.2, 1.62, 0.1)))     # Michael's left shoulder in Jason's space
        hitR = add(mh_, (0.05, 0.08, -0.32))
        h_, m_ = chop(f, HATCH, cock=(0.45, 2.15, -0.05), hit=hitR)
        if h_: hr, md = h_, m_
        if HATCH + 6 <= f < PULLJ: hr, md = hitR, (-0.2, -0.2, 1.0)                      # lets go of it: it stays in
        if PULLJ <= f < PULLJ + 10: hr = snap3(f, [(PULLJ, hitR), (PULLJ + 6, (0.45, 1.3, 0.4))], 3); md = None
        if PULLJ + 10 <= f: hr = snap3(f, [(PULLJ + 10, (0.45, 1.3, 0.4)), (PULLJ + 16, HANG[1])], 3)
        for c in XS_J:
            h_, m_ = chop(f, c, cock=(0.45, 2.15, -0.05), hit=hitR)
            if h_: hr, md = h_, m_
        kn = sum(spike(f, c, 1.0, 10) for c in [KN] + XS_M)
        o.update(yaw=90, hands=(hl, hr), mdirR=md, hat=0 if (HATCH + 6 <= f < PULLJ) else 1, hunch=0.16 + 0.1 * kn - 0.05 * strike(f, HATCH, 8, 6, 10),
                 lean=-0.04 * kn, head_tilt=snapv(f, [(1128, 8), (KN, 24), (KN + 14, 10), (1259, 4), (1310, 8), (1341, 14)], 4),
                 head_turn=snapv(f, [(1128, 0), (KN + 14, -10), (1259, 0)], 4), breathe=0.6)
        return JM, o
    if f < 1613:           # one huge backhand: Michael goes flat
        cock = (-0.2, 1.65, -0.2); thru = (0.55, 1.55, 0.6)
        if f < KNOCK - 5: hr = snap3(f, [(KNOCK - 12, HANG[1]), (KNOCK - 9, cock)], 3)
        elif f < KNOCK: hr = arcl(cock, thru, easein(ramp(f, KNOCK - 5, KNOCK)), 0.05, 0.4)
        elif f < KNOCK + 8: hr = thru
        else: hr = snap3(f, [(KNOCK + 8, thru), (KNOCK + 14, HANG[1])], 3)
        o.update(yaw=90, hands=(HANG[0], hr), hunch=0.16 + 0.15 * strike(f, KNOCK, 8, 6, 10), lean=0.08 * spike(f, KNOCK, 1.0, 12),
                 head_tilt=snapv(f, [(KNOCK - 12, 8), (KNOCK + 10, 26)], 4))
        return JM, o
    if f < 1743:           # turns away... (Michael sits up behind him)
        p = path(f, [(1618, JM), (1648, JT)], lin)
        o.update(yaw=snapy(f, [(1613, 90), (1620, -90)], 5), walk=1 if 1618 <= f < 1647 else 0,
                 head_tilt=snapv(f, [(1613, 18), (1650, 6), (1712, 2)], 5), head_turn=snapv(f, [(1613, 0), (1700, 0), (1718, 16)], 4))
        return p, o
    if f < GRAB - 14:      # "wait..." turns back; walks back; flattens him again; circles to his feet
        hr = HANG[1]
        cock = (0.4, 2.15, 0.1); dn_ = (0.15, 1.1, 0.75)
        if KNOCK2 - 9 <= f < KNOCK2 - 3: hr = snap3(f, [(KNOCK2 - 9, HANG[1]), (KNOCK2 - 6, cock)], 3)
        elif KNOCK2 - 3 <= f < KNOCK2: hr = LV(cock, dn_, easein(ramp(f, KNOCK2 - 3, KNOCK2)))
        elif KNOCK2 <= f < KNOCK2 + 8: hr = dn_
        elif KNOCK2 + 8 <= f < KNOCK2 + 16: hr = snap3(f, [(KNOCK2 + 8, dn_), (KNOCK2 + 12, HANG[1])], 3)
        pts = [(1790, JT), (1826, JM), (1870, JM), (1925, JF)]
        p = path(f, pts, lin); hd = heading(f, pts)
        yb = snapy(f, [(1743, -90), (1752, 90)], 5) if f < 1790 else (hd if (hd is not None and (1790 <= f < 1825 or 1870 <= f < 1924)) else 90)
        if f >= 1924: yb = -90
        o.update(yaw=yb, walk=1 if (1790 <= f < 1825 or 1870 <= f < 1924) else 0, hands=(HANG[0], hr), hunch=0.16 + 0.25 * strike(f, KNOCK2, 8, 6, 10),
                 head_tilt=snapv(f, [(1743, 4), (1790, 10), (KNOCK2, 30), (KNOCK2 + 14, 22), (1900, 26), (1925, 14)], 5),
                 head_turn=snapv(f, [(1743, 0), (1861, -20), (1900, 0)], 5))
        return p, o
    if f < CAMP0:          # grabs his ankle; drags him away down the street
        dn = smooth(ramp(f, GRAB - 10, GRAB))
        p = path(f, [(DRAG0, JF), (DRAG1, JD)], lin)
        hl = LV(HANG[0], DRAG_H, dn)
        o.update(yaw=-90, walk=1 if DRAG0 <= f < DRAG1 else 0, hands=(hl, HANG[1]), hat2=0, crouch=0.35 * dn * (1 - smooth(ramp(f, GRAB + 6, GRAB + 20))),
                 hunch=0.16 + 0.35 * dn * (1 - smooth(ramp(f, GRAB + 6, GRAB + 20))) + 0.08, head_tilt=snapv(f, [(GRAB - 14, 20), (GRAB + 20, 6), (2060, 2)], 5),
                 head_turn=snapv(f, [(GRAB - 14, 0), (2030, -25), (2050, 0)], 5))
        return p, o
    if f < UND0:           # Crystal Lake: drags him to the shore; walks straight into the water
        pts = [(CAMP0, C0), (SHORE, CSH), (SUB, CW)]
        p = path(f, pts, lin); yw = yaw_to(C0, CSH) if f < SHORE else yaw_to(CSH, CW)
        o.update(yaw=yw, walk=1, hands=(DRAG_H, HANG[1]), hat2=0, hunch=0.24, head_tilt=snapv(f, [(CAMP0, 4), (SHORE, 12)], 5))
        return p, o
    if f < MASK1:          # the lake bed: drags him to the rock; chains him; walks away
        if f < UROCK:
            z_ = lerp(U0[2], U1[2], (f - UND0) / float(UROCK - UND0)); p = (U0[0], ugy(z_), z_)
            o.update(yaw=180, walk=1, hands=(DRAG_H, HANG[1]), hat2=0, hunch=0.24, head_tilt=snapv(f, [(UND0, 6), (2362, 0), (2400, 10)], 5),
                     head_turn=snapv(f, [(UND0, 0), (2340, 26), (2370, 0)], 5))
            return p, o
        mp = add(path(UROCK - 1, [(UND0, U0), (UROCK, U1)], lin), fwd(180), -0.62); ank = (mp[0], 0.2, mp[2])   # where Michael's feet end up (no michael() call: avoids recursion)
        if f < ULEAVE:
            pts = [(UROCK + 6, U1), (CHAIN0, (0.55, 0.0, 0.5)), (CHAIN1 - 6, (0.6, 0.0, 1.25))]
            p = path(f, pts, lin); hd = heading(f, pts)
            hl = snap3(f, [(UROCK, DRAG_H), (UROCK + 6, HANG[0]), (CHAIN0 - 6, (-0.3, 1.05, 0.45)), (CHAIN1 - 4, (-0.25, 0.55, 0.5)), (CHAIN1 + 4, HANG[0])], 4)
            yw = snapy(f, [(UROCK, 180), (UROCK + 8, yaw_to(U1, RING)), (CHAIN0 + 2, yaw_to((0.55, 0, 0.5), ank)), (CHAIN1 - 4, yaw_to((0.6, 0, 1.25), ank))], 4)
            o.update(yaw=yw, walk=1 if (UROCK + 6 <= f < CHAIN0 or CHAIN0 + 4 <= f < CHAIN1 - 6) else 0, hands=(hl, HANG[1]), hat2=1 if f >= UROCK + 6 else 0,
                     hunch=0.16 + 0.3 * smooth(ramp(f, CHAIN1 - 14, CHAIN1 - 6)) * (1 - smooth(ramp(f, CHAIN1 + 2, CHAIN1 + 10))),
                     crouch=0.3 * smooth(ramp(f, CHAIN1 - 14, CHAIN1 - 6)) * (1 - smooth(ramp(f, CHAIN1 + 2, CHAIN1 + 10))), head_tilt=snapv(f, [(UROCK, 10), (CHAIN0, 24), (CHAIN1 + 6, 6)], 4))
            return p, o
        pts = [(ULEAVE, (0.6, 0.0, 1.25)), (MASK1 - 1, UEND)]
        p = path(f, pts, lin); hd = heading(f, pts)
        o.update(yaw=hd or -60, walk=1, head_turn=snapv(f, [(ULEAVE, 0), (2515, 40), (2530, 0)], 5), head_tilt=6)
        return (p[0], ugy(p[2]), p[2]), o
    if f < WIN0:
        return (CX0[0], -2.6, CX0[2]), dict(o, yaw=0, show=0)
    if f < LOOK:           # walks up out of the lake; WINNER
        p = path(f, [(WIN0, CX0), (2672, CX1)], lin)
        o.update(yaw=snapy(f, [(WIN0, 0)], 4), walk=1 if f < 2671 else 0, head_tilt=snapv(f, [(WIN0, 10), (2672, 0)], 5), head_turn=snapv(f, [(2672, 0), (2690, 18)], 5))
        return p, o
    if f < LEAVE:          # turns: looks back at the lake (the mask floating out there)
        o.update(yaw=snapy(f, [(LOOK, 0), (LOOK + 10, yaw_to(CX1, MSK))], 6), head_tilt=snapv(f, [(LOOK, 4), (LOOK + 14, 10), (2760, 6)], 5))
        return CX1, o
    pts = [(LEAVE + 8, CX1), (TOTAL - 1, (0.9, 0.0, 0.4))]
    p = path(f, pts, lin)
    o.update(yaw=snapy(f, [(LEAVE, yaw_to(CX1, MSK)), (LEAVE + 8, 3)], 5), walk=1 if f >= LEAVE + 8 else 0, head_turn=snapv(f, [(LEAVE, 0), (2840, -30), (2870, 0)], 6))
    return p, o

# ---- Michael ----
MREST = ((-0.32, 0.9, 0.14), (0.36, 0.98, 0.24))
MKN = (0.36, 1.12, 0.36)          # knife held ready (blade up)
@functools.lru_cache(maxsize=None)
def michael(f):
    o = {'hunch': 0.06, 'knife': 1, 'hands': MREST, 'mdirR': (0.0, 1.0, 0.25)}
    o['shots'] = sum(1 for c in SHOTS6 if f >= c)
    o['soot'] = 1 if f >= FIRE0 + 30 else 0
    if f < 375: return (M0[0], -30, M0[2]), dict(o, yaw=0)
    if f < 494:            # steps out from behind the tree; stands on the sidewalk; raises the knife
        p = path(f, [(375, M0), (410, M1)], lin)
        hr = snap3(f, [(375, MREST[1]), (462, (0.34, 1.35, 0.3))], 5)
        o.update(yaw=snapy(f, [(375, yaw_to(M0, M1)), (412, yaw_to(M1, J1))], 6), walk=1 if 375 <= f < 409 else 0, hands=(MREST[0], hr), mdirR=(0.0, 1.0, 0.15),
                 head_tilt=snapv(f, [(375, 0), (426, -4), (440, 8)], 5))
        return p, o
    if f < 624:            # never runs (walks into the road), never talks (the head tilt), never dies
        p = path(f, [(494, M1), (568, M2)], lin)
        o.update(yaw=snapy(f, [(494, yaw_to(M1, M2)), (570, yaw_to(M2, J1))], 6), walk=1 if 494 <= f < 567 else 0, hands=(MREST[0], MKN),
                 head_tilt=snapv(f, [(494, 0), (540, 22), (571, 4)], 5), head_roll=snapv(f, [(494, 0), (540, 24), (571, 0)], 5))
        return p, o
    yj = yaw_to(M2, J1)
    if f < 846:            # shot six times (jolts); set on fire; goes down; sits up; stands
        jolt = sum(spike(f, c, 1.0, 6) for c in SHOTS6)
        if f < FALL1:
            o.update(yaw=yj, hands=(MREST[0], MKN), hunch=0.06 - 0.12 * jolt, lean=-0.06 * jolt, head_tilt=-10 * jolt, fire=smooth(ramp(f, FIRE0, FIRE0 + 6)))
            return M2, o
        fl = smooth(ramp(f, FALL1, FALL1 + 12)); su = smooth(ramp(f, SIT1, SIT1 + 10)); stn = smooth(ramp(f, STAND1, STAND1 + 16))
        o.update(yaw=yj, pitch=-86 * fl * (1 - stn), hunch=0.06 + 1.45 * su * (1 - stn), fire=1 - smooth(ramp(f, 740, 760)),
                 hands=(LV((-0.32, 0.9, 0.14), (-0.3, 0.6, 0.62), su * (1 - stn)), LV(MKN, (0.3, 0.65, 0.65), su * (1 - stn))), head_tilt=-6 * (1 - su) + 6 * su)
        return (M2[0], 0.1 * fl * (1 - stn), M2[2]), o
    if f < 1128:           # the slowest walk at Jason (a tricycle overtakes him)
        p = path(f, [(847, M2), (1098, MM_)], lin)
        o.update(yaw=-90, walk=1 if 847 <= f < 1097 else 0, hands=(MREST[0], MKN), head_tilt=snapv(f, [(846, 4), (1040, 10), (1060, 18), (1085, 4)], 5),
                 head_turn=snapv(f, [(846, 0), (1045, -50), (1080, 0)], 5))
        return p, o
    if f < KNOCK:          # the knife into Jason's chest; takes a hatchet in the shoulder; neither falls; stab, stab, stab
        tgt = to_local(MM_, -90, jl(JM, 90, (0.12, 1.4, 0.22)), BSC['mm'])
        back_ = (0.34, 1.05, -0.1); hit_ = add(tgt, (0.0, 0.0, -0.1)); hr, md = MKN, (0.0, 1.0, 0.25)
        for c in [KN] + XS_M:
            if c - 9 <= f < c - 3: hr = snap3(f, [(c - 9, MKN), (c - 6, back_)], 3); md = (0.0, 0.2, 1.0)
            elif c - 3 <= f < c: hr = LV(back_, hit_, easein(ramp(f, c - 3, c))); md = (0.0, 0.1, 1.0)
            elif c <= f < c + (14 if c == KN else 7): hr = hit_; md = (0.0, 0.1, 1.0)
            elif c + (14 if c == KN else 7) <= f < c + (22 if c == KN else 14): hr = snap3(f, [(c + (14 if c == KN else 7), hit_), (c + (18 if c == KN else 10), MKN)], 3)
        hk = sum(spike(f, c, 1.0, 10) for c in [HATCH] + XS_J)
        o.update(yaw=-90, hands=(MREST[0], hr), mdirR=md, kblood=1 if f >= KN else 0, hstuck=1 if HATCH <= f < PULLJ else 0, hwound=1 if f >= PULLJ else 0,
                 hunch=0.06 + 0.12 * hk + 0.1 * max(0.0, strike(f, KN, 8, 10, 8)), lean=-0.05 * hk + 0.08 * max(0.0, strike(f, KN, 8, 10, 8)),
                 head_tilt=snapv(f, [(1128, 4), (HATCH, -8), (HATCH + 12, 16), (1259, 10), (1310, 22), (1341, 6), (1374, 12)], 4),
                 head_roll=snapv(f, [(1128, 0), (1259, 18), (1300, 0)], 4))
        return MM_, o
    if f < MSTAND + 20:    # knocked flat; lies there; SITS STRAIGHT UP; gets to his feet
        fl = smooth(ramp(f, KNOCK, KNOCK + 14)); su = easeout(ramp(f, SITUP, SITUP + 6)); stn = smooth(ramp(f, MSTAND, MSTAND + 20))
        o.update(yaw=-90, pitch=-87 * fl * (1 - stn), hunch=0.06 + 1.5 * su * (1 - stn), kblood=1, hwound=1,
                 hands=(LV((-0.45, 0.95, 0.1), (-0.3, 0.62, 0.66), su * (1 - stn)), LV(MKN, (0.3, 0.66, 0.68), su * (1 - stn))),
                 head_tilt=snapv(f, [(KNOCK, -20), (KNOCK + 14, 0), (SITUP + 8, 0), (SITUP + 26, 16)], 4), head_roll=snapv(f, [(SITUP + 8, 0), (SITUP + 30, 20), (MSTAND, 0)], 5))
        return (MM_[0], 0.11 * fl * (1 - stn), MM_[2]), o
    if f < GRAB - 14:      # stands... flattened again; tries to sit up
        fl = smooth(ramp(f, KNOCK2, KNOCK2 + 12)); su = smooth(ramp(f, 1880, 1892)) * (1 - smooth(ramp(f, 1904, 1914)))
        o.update(yaw=-90, pitch=-87 * fl, hunch=0.06 + 0.6 * su, kblood=1, hwound=1, hands=(MREST[0], MKN),
                 head_tilt=snapv(f, [(1802, 8), (1820, 14), (KNOCK2, -16), (KNOCK2 + 14, 0)], 4))
        return (MM_[0], 0.11 * fl, MM_[2]), o
    lie = dict(o, pitch=-87, hunch=0.06, kblood=1, hwound=1, hands=((-0.48, 1.05, 0.05), (0.48, 1.05, 0.05)), knife=1, mdirR=(0.0, 1.0, 0.0))
    def held(g):           # feet pinned in Jason's left fist; body slopes back so the head trails on the ground
        jp, jo = jason(g); hp = jl(jp, jo['yaw'], DRAG_H)
        return (hp[0], hp[1] - 0.06, hp[2]), jo['yaw']
    if f < CAMP0:          # dragged by the ankles behind Jason
        k_ = smooth(ramp(f, GRAB - 6, GRAB + 1))
        hp, yw = held(max(f, GRAB))
        p = LV((MM_[0], 0.13, MM_[2]), hp, k_)
        return p, dict(lie, yaw=-90, pitch=lerp(-87, -108, k_), head_turn=snapv(f, [(GRAB, 0), (2040, 30), (2080, -20)], 6))
    if f < UND0:
        hp, yw = held(f)
        return hp, dict(lie, yaw=yw, pitch=-108)
    if f < MASK1:
        if f < UROCK + 6:
            hp, yw = held(min(f, UROCK))
            return hp, dict(lie, yaw=180, pitch=-108, head_turn=snapv(f, [(UND0, 0), (2300, 20), (2360, -10)], 6))
        fp = add(path(UROCK - 1, [(UND0, U0), (UROCK, U1)], lin), fwd(180), -0.62)
        hp, yw = held(UROCK); dr = smooth(ramp(f, UROCK + 6, UROCK + 12))           # he lets go: the legs drop to the lake bed
        lp = (fp[0], ugy(fp[2]) + 0.1, fp[2]); p = LV(hp, lp, dr)
        st = 0.0
        if f >= ULEAVE: st = 0.35 * max(0.0, math.sin((f - ULEAVE) * 0.25))       # tries to sit up; the chain holds
        return p, dict(lie, yaw=180, pitch=lerp(-108, -87, dr), hunch=0.06 + st, head_tilt=snapv(f, [(UROCK, 0), (ULEAVE, 10)], 6))
    return (0, -40, 0), dict(o, show=0)

# ---- the kids ----
KHANG = ((-0.24, 0.62, 0.14), (0.24, 0.7, 0.12))
KCROWD = {'kg': (-4.5, 0.0, 2.5), 'kp': (-2.75, 0.0, 2.45), 'kw': (-4.75, 0.0, 0.55), 'ks': (-2.55, 0.0, 0.65)}
KFROM = {'kg': (-5.5, 0.0, -2.2), 'kp': (-1.6, 0.0, -2.2), 'kw': (-6.2, 0.0, -2.2), 'ks': (-1.2, 0.0, -2.4)}
KAWAY = {'kg': (-11.0, 0.0, -2.2), 'kp': (-9.5, 0.0, 6.8), 'kw': (-12.0, 0.0, 6.6), 'ks': (-10.5, 0.0, -2.4)}
KPASS = {'kg': [(1450, (5.0, 0.0, 3.4)), (1528, (-5.0, 0.0, 3.2))], 'kp': [(1452, (5.6, 0.0, 2.9)), (1528, (-4.2, 0.0, 2.8))],
         'kw': [(1450, (-5.0, 0.0, -0.2)), (1528, (5.0, 0.0, -0.1))], 'ks': [(1455, (-5.6, 0.0, 0.3)), (1528, (4.4, 0.0, 0.25))]}
KFACE = {'kg': 'calm', 'kp': 'grin', 'kw': 'calm', 'ks': 'grin'}
@functools.lru_cache(maxsize=None)
def kid(f, who):
    o = {'hands': KHANG, 'face': KFACE.get(who, 'calm'), 'hunch': 0.05}
    if who == 'kh':        # the tricycle: rides past them both
        if not (TRK[0] <= f < TRK[1]): return None
        u = (f - TRK[0]) / float(TRK[1] - TRK[0]); x = lerp(-6.5, 6.5, u); tp = (x, 0.0, 0.35)
        sp = (x - 0.02, 0.1, 0.35)
        o.update(yaw=90, sit=1.0, hands=((-0.3, 0.9, 0.42), (0.3, 0.9, 0.42)), face='grin', head_turn=snapv(f, [(TRK[0], 0), (1052, -40), (1070, 30), (1085, 0)], 4),
                 trike={'pos': [SX['street'] + tp[0], tp[1], tp[2]], 'yaw': 90, 'dist': 13.0 * u}, tp=1 if f == TRK[0] else 0)
        return sp, o
    if f < 112: return None
    if f < 300:            # gather round "the costume"; the pumpkin kid's thumbs-up; drift away
        if f < 255:
            p = path(f, [(112, KFROM[who]), (158, KCROWD[who])], lin)
            yw = yaw_to(KCROWD[who], J1) if f >= 158 else yaw_to(KFROM[who], KCROWD[who])
            hands = KHANG
            if who == 'kp' and 206 <= f < 250: hands = (KHANG[0], snap3(f, [(206, KHANG[1]), (210, (0.22, 1.18, 0.3))], 3))
            if who == 'kw' and 160 <= f < 205: hands = (KHANG[0], snap3(f, [(160, KHANG[1]), (165, (0.2, 1.0, 0.35)), (195, KHANG[1])], 3))
            o.update(yaw=yw, walk=1 if 112 <= f < 157 else 0, hands=hands, head_tilt=snapv(f, [(112, 0), (158, -24), (206, -28)], 5),
                     head_turn=snapv(f, [(158, 0), (180 + 7 * KIDS.index(who), 14 if who in ('kp', 'ks') else -14), (230, 0)], 5))
            if who == 'kp' and f >= 206: o['face'] = 'grin'
            return p, o
        p = path(f, [(255, KCROWD[who]), (300, KAWAY[who])], lin)
        o.update(yaw=yaw_to(KCROWD[who], KAWAY[who]), walk=1, head_turn=-30 if who in ('kp', 'kw') else 30)
        return p, o
    if 1450 <= f < 1529:   # trick-or-treaters stroll right around the fight
        pts = KPASS[who]; p = path(f, pts, lin); yw = yaw_to(pts[0][1], pts[1][1])
        o.update(yaw=yw, walk=1 if f >= pts[0][0] else 0, head_turn=snapv(f, [(1450, 0), (1470 + 5 * KIDS.index(who), 50 if pts[0][1][2] > 2 else -50), (1500, 0)], 5))
        return p, o
    return None

_RAW = {}
def raw_actors(f):
    if f not in _RAW:
        out = []; st = where(f); ox = SX[st]
        r = jason(f)
        if r and not r[1].get('show', 1) == 0: out.append(A('jason', r[1], r[0], 0.65, ox))
        r = michael(f)
        if r and r[1].get('show', 1) and r[0][1] > -20: out.append(A('mm', r[1], r[0], 0.65, ox))
        if st == 'street':
            for w in KIDS:
                r = kid(f, w)
                if r: out.append(A(w, r[1], r[0], 0.65, ox))
        _RAW[f] = out
    return _RAW[f]
