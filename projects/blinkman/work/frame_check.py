"""Framing check: project every actor's head into the 9:16 camera; report empty / over-zoomed / cropped frames per shot."""
import json, math, sys
fr = json.load(open('data/frames.json'))
ASP = 9 / 16
def proj(cam, p):
    P, L = cam['pos'], cam['look']
    fwd = [L[i] - P[i] for i in range(3)]; n = math.sqrt(sum(c * c for c in fwd)); fwd = [c / n for c in fwd]
    up0 = (0, 1, 0)
    rt = [fwd[1] * up0[2] - fwd[2] * up0[1], fwd[2] * up0[0] - fwd[0] * up0[2], fwd[0] * up0[1] - fwd[1] * up0[0]]
    n = math.sqrt(sum(c * c for c in rt)); rt = [c / n for c in rt]
    up = [rt[1] * fwd[2] - rt[2] * fwd[1], rt[2] * fwd[0] - rt[0] * fwd[2], rt[0] * fwd[1] - rt[1] * fwd[0]]
    d = [p[i] - P[i] for i in range(3)]
    z = sum(d[i] * fwd[i] for i in range(3))
    if z <= 0.05: return None
    t = math.tan(math.radians(cam['fov']) / 2)
    return (sum(d[i] * rt[i] for i in range(3)) / z / (t * ASP), sum(d[i] * up[i] for i in range(3)) / z / t, z, t)
step = int(sys.argv[1]) if len(sys.argv) > 1 else 6
cur = None
for r in fr[::step]:
    cam = r['cam']; k = 0.88 * 1.0
    if r['set'] == 'club': pass
    out = []
    for a in r['actors']:
        s = 0.88 * a['s'] / 0.65; lie = a['opts'].get('pose') == 'lie'
        hy = a['y'] + (0.25 if lie else 1.35 * s / 0.88 * 0.88)
        q = proj(cam, (a['x'], hy, a['z']))
        if not q: continue
        u, v, z, t = q; rad = 0.22 * s / z / t      # head radius as fraction of half-height
        if abs(u) < 1 + rad * 1.78 and abs(v) < 1 + rad:
            full = abs(u) + rad * 1.78 < 1 and abs(v) + rad < 1
            out.append('%s%s(%.2f%s)' % (a['who'], '' if full else '~', rad, '!' if rad > 0.42 else ''))
    flag = 'EMPTY' if not any('~' not in o for o in out) else ''
    if r['sid'] != cur: cur = r['sid']; print('---', cur)
    print('%5d %-6s %s' % (r['f'], flag, ' '.join(out)))
