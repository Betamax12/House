# Hour Hand v2: the story's character cards become 3D Ricks-style characters (blender/char3d.py).
# Each card's rick.js opts (pose, expr, arms, props, talk, blink, look, headTilt) map to a 3D pose; walking is read
# from the card's motion between frames. One Char3D per (who, n-th appearance in the frame).
import json as _json
CAST3D = _json.load(open(os.path.abspath(arg('--cast3d', os.path.join(C3_TEX, '..', 'cast.json')))))['chars']
INST3D = {}
def _seed(who, n): return (sum(map(ord, who)) * 0.37 + n * 1.9) % 6.28
def _actor_at(g, sid, who, n):
    fr = BYF.get(g)
    if not fr: return None
    for st_ in (fr, fr.get('blend')):
        if st_ and st_['sid'] == sid:
            l = [a for a in st_['actors'] if a['who'] == who]
            return l[n] if n < len(l) else None
    return None
def place_chars3d(f, st, C):
    seen = {}; live = set(); cx, cz = C['pos'][0], C['pos'][2]; t = f / 30.0
    for a in st['actors']:
        who = a['who']; n = seen.get(who, 0); seen[who] = n + 1; key = (who, n)
        if who not in CAST3D: continue
        ch = INST3D.get(key)
        if ch is None: ch = INST3D[key] = Char3D(dict(CAST3D[who], name=who), label=f'{who}{n}')
        live.add(key); ch.show(True)
        o = a.get('opts') or {}; k = 0.88 * a['s'] / 0.65
        # speed from neighbouring frames of the same shot
        pa, pb = _actor_at(f - 3, st['sid'], who, n), _actor_at(f + 3, st['sid'], who, n)
        dx = dz = 0.0; sp = 0.0
        if pa and pb: dx, dz = pb['x'] - pa['x'], pb['z'] - pa['z']; sp = math.hypot(dx, dz) * 30 / 6 / k
        if sp > 2.6: sp = 0.0          # faster than any walk = a swipe/slide (feed posts, wipes): not walking
        cam_yaw = math.degrees(math.atan2(cx - a['x'], cz - a['z']))
        if sp > 0.18 and o.get('pose') != 'sit':     # walk toward the motion, but never turn the back to the camera
            d_ = (math.degrees(math.atan2(dx, dz)) - cam_yaw + 180) % 360 - 180; yaw = cam_yaw + max(-75, min(75, d_))
        else: yaw = cam_yaw + (-20 if a.get('flip') else 20)
        ch.root.scale = (k, k, k); ch.place(a['x'], a['y'], a['z'], yaw)
        ch.pose(card_pose(o, t, _seed(who, n), sp, k))
        ch.set_props([o.get('propL'), o.get('propR')], cam_yaw, yaw)
    for key, ch in INST3D.items():
        if key not in live: ch.show(False)
