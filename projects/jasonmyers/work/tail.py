def _segd(p1, q1, p2, q2):
    d1 = [q1[i] - p1[i] for i in range(3)]; d2 = [q2[i] - p2[i] for i in range(3)]; r = [p1[i] - p2[i] for i in range(3)]
    a = sum(x * x for x in d1); e = sum(x * x for x in d2); f_ = sum(d2[i] * r[i] for i in range(3)); c = sum(d1[i] * r[i] for i in range(3)); b = sum(d1[i] * d2[i] for i in range(3))
    den = a * e - b * b; s_ = clamp((b * f_ - c * e) / den) if den > 1e-9 else 0.0; t_ = (b * s_ + f_) / e if e > 1e-9 else 0.0
    if t_ < 0: t_ = 0.0; s_ = clamp(-c / a) if a > 1e-9 else 0.0
    elif t_ > 1: t_ = 1.0; s_ = clamp((b - c) / a) if a > 1e-9 else 0.0
    return math.dist([p1[i] + d1[i] * s_ for i in range(3)], [p2[i] + d2[i] * t_ for i in range(3)])
NO_SOLVE = {'s21', 's24', 's25', 's01', 's02', 's03', 's05', 's06', 's07', 's12', 's13', 's14', 's18', 's29', 's32', 's41', 's43', 's46', 's47', 's51', 's55', 's56', 's57'}
RIG_W = ('jason', 'ch')
def _blocked(p, T, tpts, acts):
    for a in acts:
        hp = head(a)
        if any(math.hypot(hp[0] - q[0], hp[2] - q[2]) < 0.3 for q in tpts + [T]): continue
        base = (a['x'], a['y'] + 0.2, a['z'])
        if abs(a['opts'].get('pitch', 0)) > 40: base = (a['x'], a['y'], a['z']); hp = (hp[0], a['y'] + 0.3, hp[2])
        if math.dist(p, hp) < 0.6 or _segd(p, T, base, hp) < 0.36: return True
    return False
def fix_cam_keys():
    for sid, ks in CAM.items():
        if sid in NO_SOLVE: continue
        ox = SX[SID[sid][3]]; new = []
        for k in ks:
            acts = actors(k[0], sid); fx_points(k[0]); pts = []
            T = target(k[1], acts, ox, pts)
            who = k[1][0] if isinstance(k[1], tuple) and isinstance(k[1][0], str) and k[1][0] in RIG_W else None
            ta = next((a for a in acts if a['who'] == who), None) if who else None
            dist = k[4]; fov = k[5]
            if ta is not None:
                need = 0.95 if k[1][1] > 1.3 else 1.9
                dist = max(dist, need / (2 * math.tan(math.radians(fov) / 2)))
            el = clamp(k[3], -24, 28) if ta is not None else k[3]
            best = None
            for off in (0, 15, -15, 30, -30, 45, -45, 60, -60, 80, -80, 100, -100, 130, -130, 160, -160, 180):
                p = campos((0, 0, k[2] + off, el, dist), T)
                if ta is not None and abs(ta['opts'].get('pitch', 0)) < 40:
                    yw = ta['opts'].get('yaw', 0); dd = (k[2] + off - yw + 180) % 360 - 180
                    if abs(dd) > 80: continue
                if not _blocked(p, T, pts, acts): best = k[2] + off; break
            if best is None and ta is not None: best = ta['opts'].get('yaw', 0) + 25
            az = best if best is not None else k[2]
            new.append((k[0], k[1], az, el, dist) + tuple(k[5:]))
        CAM[sid] = new
def state(f, sid):
    s = SID[sid]; Cm = cam_at(f, sid); d = math.dist(Cm['pos'], Cm['look'])
    return {'sid': sid, 'set': s[3], 'cam': Cm, 'dof': {'focus': d, 'cinf': 0}, 'actors': actors(f, sid), 'fx': fx(f, sid, Cm)}
if __name__ == '__main__':
    import sys
    fix_cam_keys()
    for sid in CAM: print(sid, [(k[0], round(k[2])) for k in CAM[sid]]) if '-v' in sys.argv else None
    frames = []
    for f in range(TOTAL):
        S_ = shot_at(f); r = {'f': f, **state(f, S_[0])}; i = SHOTS.index(S_); XF = S_[4]
        if XF and i < len(SHOTS) - 1 and f > S_[2] - XF: w = (f - (S_[2] - XF)) / (XF + 1.0); r['blend'] = {'w': w, **state(f, SHOTS[i + 1][0])}
        frames.append(r)
    os.makedirs(os.path.join(H, 'data'), exist_ok=True)
    json.dump(frames, open(os.path.join(H, 'data', 'frames.json'), 'w'))
    print('frames', len(frames))
