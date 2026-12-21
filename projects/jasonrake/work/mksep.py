# probe.json (penetration per frame) -> data/sep.json : eased push of the Rake root away from Jason, accumulated over passes
import json, sys, math, os
pr = {int(k): v for k, v in json.load(open(sys.argv[1])).items()}
old = {int(k): v for k, v in json.load(open('data/sep.json')).items()} if os.path.exists('data/sep.json') else {}
need = {f: (v['d'] * 1.3 + 0.06, v['push']) for f, v in pr.items() if v['d'] > 0.02}
out = dict(old)
W = 10
for f in range(0, 2606):
    best = None
    for g, (m, dv) in need.items():
        if abs(g - f) <= W:
            w = 1 - abs(g - f) / (W + 1); w = w * w * (3 - 2 * w); m_ = m * w
            if best is None or m_ > best[0]: best = (m_, dv)
    if best and best[0] > 0.005:
        o = out.get(f, [0, 0]); out[f] = [round(o[0] + best[1][0] * best[0], 4), round(o[1] + best[1][1] * best[0], 4)]
json.dump(out, open('data/sep.json', 'w'))
print(len(need), 'hit frames ->', len(out), 'pushed; max', max((math.hypot(*v) for v in out.values()), default=0))
