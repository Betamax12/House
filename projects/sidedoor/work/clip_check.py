"""Clipping check over data/frames.json: bodies through bodies, through the facade glass, the revolving-door wings
and drum walls, the side-door leaf and the turnstiles. Prints runs of bad frames per shot.
python3 work/clip_check.py [--all]"""
import json, math, sys
fr = json.load(open('data/frames.json'))
BODY = 0.21          # torso half-width (m) at s = 0.65
def head(a):
    """Head centre (x, z) including the forward lean (24 deg per unit, pivot at the ankles, head ~1.3 m up)."""
    ln = a['opts'].get('lean', 0) or 0; yaw = a['opts'].get('yaw')
    if not ln or yaw is None: return (a['x'], a['z'])
    d = 1.3 * math.sin(math.radians(24 * ln)); y = math.radians(yaw)
    return (a['x'] + d * math.sin(y), a['z'] + d * math.cos(y))
def seg_d(p, a, b):
    ax, az = a; bx, bz = b; px, pz = p; vx, vz = bx - ax, bz - az
    t = max(0, min(1, ((px - ax) * vx + (pz - az) * vz) / (vx * vx + vz * vz)))
    return math.hypot(px - ax - t * vx, pz - az - t * vz)
def wings(fx):
    spin = fx.get('spin', 0); fold = fx.get('fold', 0); out = []; F2 = fx.get('fold2', 0)
    if F2:
        for k in range(4):
            a0 = spin + 90 * k; a = math.radians(a0 + ((-180, 180, 180, 180)[k] - a0) * F2)
            out.append(((0.0, 0.0), (0.98 * math.cos(a), -0.98 * math.sin(a))))
        return out
    for k in range(4):
        base = k * 90; tgt = 90 if k < 2 else 270
        a = math.radians(spin * (1 - fold) + base + (tgt - base) * fold)
        out.append(((0.0, 0.0), (0.98 * math.cos(a), -0.98 * math.sin(a))))
    return out
def issues(r):
    acts = [a for a in r['actors'] if a['opts'].get('pose') != 'lie' and a['y'] < 0.2]
    out = []
    for i, a in enumerate(acts):
        R = BODY * a['s'] / 0.65; p = (a['x'], a['z'])
        for b in acts[i + 1:]:
            d = math.hypot(a['x'] - b['x'], a['z'] - b['z']); hd = math.dist(head(a), head(b))
            if d < 2 * R * 0.95: out.append('body %s/%s %.2f' % (a['who'], b['who'], d))
            elif hd < 0.42: out.append('head %s/%s %.2f' % (a['who'], b['who'], hd))
        if r['set'] != 'lobby': continue
        fx = r['fx']; x, z = p
        if abs(z) < R + 0.08:                                   # crossing the facade line
            ok = abs(x) < 0.95 or (1.43 + R * 0.6 < x < 2.45 - R * 0.6 and fx.get('sdoor', 0) > 0.55)
            if not ok: out.append('facade %s x%.2f z%.2f sd%.2f' % (a['who'], x, z, fx.get('sdoor', 0)))
        rr = math.hypot(x, z)
        if rr < 1.0 + R:
            ang = math.degrees(math.atan2(z, x))               # drum side walls sit at |angle from the x axis| <= 48
            side = min(abs(ang), abs(180 - abs(ang)))
            if side < 48 and rr > 1.0 - R: out.append('drumwall %s r%.2f' % (a['who'], rr))
            if rr < 1.0:
                for w in wings(fx):
                    if seg_d(p, *w) < R * 0.85: out.append('wing %s %.2f' % (a['who'], seg_d(p, *w))); break
        th = math.radians(100 * fx.get('sdoor', 0))
        leaf = ((2.45, 0.05), (2.45 - 0.98 * math.cos(th), 0.05 + 0.98 * math.sin(th)))
        if seg_d(p, *leaf) < R * 0.9: out.append('sideleaf %s %.2f' % (a['who'], seg_d(p, *leaf)))
        for tx in (-2.6, -1.7, 3.6, 4.5):
            if abs(x - tx) < 0.12 + R * 0.8 and abs(z + 3.6) < 0.45 + R * 0.8: out.append('turnstile %s' % a['who'])
    return out
cur = None; run = []
def flush():
    if run: print('  %d-%d  %s' % (run[0][0], run[-1][0], '; '.join(sorted(set(run[0][1] + run[-1][1])))[:220]))
for r in fr:
    b = issues(r)
    if r['sid'] != cur: flush(); run = []; cur = r['sid']; print('---', cur)
    if b:
        if run and r['f'] == run[-1][0] + 1: run.append((r['f'], [s.split(' ')[0] + ' ' + s.split(' ')[1] for s in b]))
        else: flush(); run = [(r['f'], [s.split(' ')[0] + ' ' + s.split(' ')[1] for s in b])]
    elif run: flush(); run = []
flush()
