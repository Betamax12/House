# ---------- actors ----------
def A(who, opts, pos, s=0.65, ox=0): return {'id': 0, 'who': who, 'opts': opts, 'flip': False, 'x': pos[0] + ox, 'y': pos[1], 'z': pos[2], 's': s}
def path(f, pts, ease=None):
    ease = ease or smooth
    if f <= pts[0][0]: return pts[0][1]
    for (f0, p0), (f1, p1) in zip(pts, pts[1:]):
        if f0 <= f <= f1: u = ease((f - f0) / float(f1 - f0)); return tuple(lerp(a, b, u) for a, b in zip(p0, p1))
    return pts[-1][1]
def lin(t): return t
def pick(f, keys):
    v = keys[0][1]
    for k, x in keys:
        if f >= k: v = x
    return v
def pose_c(u):
    """In-between curve: a small anticipation dip, an eased move, a slight overshoot, a settle."""
    u = clamp(u); return smooth(u) - 0.1 * math.sin(2 * math.pi * u)
def _ndur(keys, i, n): k1 = keys[i][0]; gap = (keys[i + 1][0] - k1) if i + 1 < len(keys) else 99; return int(max(2, min(max(n * 2.5, 10), gap)))
def snapv(f, keys, n=4):
    """Pose-to-pose with real in-betweens: hold each value, then move to the next over ~10-15 frames (anticipate, ease, overshoot, settle)."""
    for i, ((k0, a), (k1, b)) in enumerate(zip(keys, keys[1:])):
        d = _ndur(keys, i + 1, n)
        if k1 <= f < k1 + d: return lerp(a, b, pose_c((f - k1) / float(d)))
    return pick(f, keys)
def snapy(f, keys, n=4):
    for i, ((k0, a), (k1, b)) in enumerate(zip(keys, keys[1:])):
        d = _ndur(keys, i + 1, n)
        if k1 <= f < k1 + d: return ylerp(a, b, pose_c((f - k1) / float(d)))
    return pick(f, keys)
def heading(f, pts, d=3):
    p = path(f, pts, lin); q = path(f + d, pts, lin)
    return yaw_to(p, q) if math.hypot(q[0] - p[0], q[2] - p[2]) > 1e-3 else None
def L3s(keys, f): return path(f, keys, smooth)
def V(f, keys): return L3s([(k, (v, 0, 0)) for k, v in keys], f)[0]
def chopv(f, hits, wind=8, back_=8):
    """Swing value for arms='chop': 0.35 cocked, 1.05 through, eased between."""
    v = 0.35
    for c in hits:
        if c - wind <= f < c: v = lerp(0.35, -0.2, smooth(ramp(f, c - wind, c - 3))) if f < c - 3 else lerp(-0.2, 1.05, easein(ramp(f, c - 3, c)))
        elif c <= f < c + back_: v = lerp(1.05, 0.35, smooth(ramp(f, c, c + back_)))
    return v
