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
    for i, ((k0, a), (k1, b)) in enumerate(zip(keys, keys[1:])):
        d = _ndur(keys, i + 1, n)
        if k1 <= f < k1 + d: return lerp(a, b, pose_c((f - k1) / float(d)))
    return pick(f, keys)
def snapy(f, keys, n=4):
    for i, ((k0, a), (k1, b)) in enumerate(zip(keys, keys[1:])):
        d = _ndur(keys, i + 1, n)
        if k1 <= f < k1 + d: return ylerp(a, b, pose_c((f - k1) / float(d)))
    return pick(f, keys)
def snap3(f, keys, n=4):
    """Pose-to-pose for a 3-vector (a hand)."""
    for i, ((k0, a), (k1, b)) in enumerate(zip(keys, keys[1:])):
        d = _ndur(keys, i + 1, n)
        if k1 <= f < k1 + d: return LV(a, b, pose_c((f - k1) / float(d)))
    return pick(f, keys)
def heading(f, pts, d=3):
    p = path(f, pts, lin); q = path(f + d, pts, lin)
    return yaw_to(p, q) if math.hypot(q[0] - p[0], q[2] - p[2]) > 1e-3 else None
def spike(f, c, amp, ln=8):
    if c <= f < c + 2: return amp * ramp(f, c, c + 2)
    if c + 2 <= f < c + ln: return amp * (1 - smooth(ramp(f, c + 4, c + ln)))
    return 0.0
def strike(f, c, wind=8, hold=5, back_=9):
    if c - wind <= f < c - 5: return -0.15 * math.sin(math.pi * ramp(f, c - wind, c - 5))
    if c - 5 <= f < c: return easein(ramp(f, c - 5, c))
    if c <= f < c + hold: return 1.0
    if c + hold <= f < c + hold + back_: return 1 - smooth(ramp(f, c + hold, c + hold + back_))
    return 0.0
def arcl(a, b, u, up=0.22, fw=0.12):
    k = math.sin(math.pi * u); return tuple(lerp(x, y, u) + d * k for x, y, d in zip(a, b, (0.0, up, fw)))
def run_hands(f, amp=0.2):
    s_ = math.sin(f * 0.62)
    return (-0.3, 1.05 - 0.05 * s_, 0.2 + amp * s_), (0.3, 1.05 + 0.05 * s_, 0.2 - amp * s_)
HANG = ((-0.42, 0.95, 0.28), (0.42, 0.95, 0.28))
def fade_v(f, q, peak=1.0):
    a, b, c, d = q
    if a <= f < b: return peak * smooth(ramp(f, a, b))
    if b <= f < c: return peak
    if c <= f < d: return peak * (1 - smooth(ramp(f, c, d)))
    return 0.0
