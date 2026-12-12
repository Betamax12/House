"""Per-shot framing summary: share of frames where each subject's head is fully in frame; dogs and cards count as subjects."""
import json, math, sys
sys.argv = sys.argv[:1]
exec(open('work/frame_check.py').read().split('step =')[0])
DOGH = {'harvey': (0.62, 0.16), 'snowy': (0.4, 0.1)}
from collections import defaultdict
res = defaultdict(lambda: defaultdict(int)); n = defaultdict(int); empt = defaultdict(list); zoom = defaultdict(int)
for r in fr:
    cam = r['cam']; sid = r['sid']; n[sid] += 1; seen = False
    subs = [(a['who'], (a['x'], a['y'] + (0.25 if a['opts'].get('pose') == 'lie' else (0.95 if a['opts'].get('pose') == 'sit' else 1.35) * a['s'] / 0.65), a['z']), 0.22 * a['s'] / 0.65) for a in r['actors']]
    subs += [(k, (d['x'], DOGH[k][0], d['z']), DOGH[k][1]) for k, d in (r['fx'].get('dogs') or {}).items()]
    subs += [('card:' + c['tex'], tuple(c['pos']), 0.05) for c in (r['fx'].get('cards') or [])]
    for who, p, R in subs:
        q = proj(cam, p)
        if not q: continue
        u, v, z, t = q; rad = R / z / t
        if abs(u) + rad * 1.78 < 1 and abs(v) + rad < 1:
            res[sid][who] += 1; seen = True
            if rad > 0.42: zoom[sid] += 1
    if not seen: empt[sid].append(r['f'])
for sid in n:
    e = empt[sid]
    print(sid, ' '.join('%s %d%%' % (w, 100 * c // n[sid]) for w, c in res[sid].items()), '| EMPTY %d' % len(e) + (' (%d-%d)' % (e[0], e[-1]) if e else ''), '| zoom!%d' % zoom[sid] if zoom[sid] else '')
