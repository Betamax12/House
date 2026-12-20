def target(t, acts, ox, want_pts=None):
    if isinstance(t, str): t = [t]
    if isinstance(t, list):
        ps = []
        for w in t:
            if not isinstance(w, str): ps.append((w[0] + ox, w[1], w[2])); continue
            hy = None
            if '@' in w: w, hy = w.split('@'); hy = float(hy)
            if w == 'you': w = 'camper'
            a = next((a for a in acts if a['who'] == w), None)
            if a is not None:
                hp = head(a); ps.append((hp[0], hy if hy is not None else hp[1], hp[2]))
        if not ps: ps = [(ox, 1.2, 0)]
        if want_pts is not None: want_pts.extend(ps)
        return [sum(p[i] for p in ps) / len(ps) for i in range(3)]
    return [t[0] + ox, t[1], t[2]]
def campos(k, T):
    az, el = math.radians(k[2]), math.radians(k[3])
    return [T[0] + k[4] * math.sin(az) * math.cos(el), T[1] + k[4] * math.sin(el), T[2] + k[4] * math.cos(az) * math.cos(el)]
