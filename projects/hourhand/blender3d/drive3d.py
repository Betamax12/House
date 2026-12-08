# Hour Hand v2/v3: the story's character cards become 3D Ricks-style characters (blender/char3d.py).
# Each card's rick.js opts (pose, expr, arms, props, talk, blink, look, headTilt) map to a 3D pose; walking is read
# from the card's motion between frames. One Char3D per (who, n-th appearance in the frame).
# Collision: bodies never pass through set objects. A pre-pass (--collide-pass) solves a horizontal push per character per
# frame, smooths it over time (no jitter) and saves data/collide3d.json; the render applies it. Hands and feet are pushed
# out of furniture live, every frame.
import json as _json
from mathutils.bvhtree import BVHTree
CAST3D = _json.load(open(os.path.abspath(arg('--cast3d', os.path.join(C3_TEX, '..', 'cast.json')))))['chars']
INST3D = {}
COLL_PASS = arg('--collide-pass', '')
COLL_PATH = os.path.join(DATA, 'collide3d.json')
COLL = {} if COLL_PASS or not os.path.exists(COLL_PATH) else _json.load(open(COLL_PATH))
RAW_PUSH = {}          # pre-pass output: "f|sid|who|n" -> [dx, dz] (three.js units)
def _seed(who, n): return (sum(map(ord, who)) * 0.37 + n * 1.9) % 6.28
def _actor_at(g, sid, who, n):
    fr = BYF.get(g)
    if not fr: return None
    for st_ in (fr, fr.get('blend')):
        if st_ and st_['sid'] == sid:
            l = [a for a in st_['actors'] if a['who'] == who]
            return l[n] if n < len(l) else None
    return None

# ---------------- collision against the visible set ----------------
OBJ_BVH = {}; SET_OBJS = {}
def _set_objs(setname):
    if setname not in SET_OBJS:
        SET_OBJS[setname] = [o for o in SETS[setname].children_recursive if o.type == 'MESH' and len(o.data.polygons) and not o.name.startswith('NOCEIL')]
    return [o for o in SET_OBJS[setname] if not o.hide_render]
def _bvh(o):
    me = o.data; k = me.name
    if k not in OBJ_BVH:
        vs = [v.co.copy() for v in me.vertices]; c = sum(vs, Vector()) / len(vs)
        OBJ_BVH[k] = (BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in me.polygons]), c, max((v - c).length for v in vs))
    return OBJ_BVH[k]
CUR_OBJS = []
def _inside(bt, p):
    """Ray parity in two directions (normal orientation independent): odd hit counts both ways = inside."""
    for dv in (Vector((1, 0.13, 0.07)).normalized(), Vector((-0.11, 0.08, 1)).normalized()):
        o, c = Vector(p), 0
        for _ in range(16):
            hit, _, _, _ = bt.ray_cast(o, dv)
            if hit is None: break
            c += 1; o = hit + dv * 1e-4
        if c % 2 == 0: return False
    return True
def _push(pw, r, horiz=True):
    """World point pw with radius r: the push (world vector) that moves it out of the nearest set surfaces."""
    best = Vector((0, 0, 0))
    for o in CUR_OBJS:
        bt, c, rad = _bvh(o); M = o.matrix_world; sc = max(M.to_scale())
        if (M @ c - pw).length > rad * sc + r: continue
        Mi = M.inverted(); loc, nrm, _, _ = bt.find_nearest(Mi @ pw, (r * 2.5) / max(min(M.to_scale()), 1e-4))
        if loc is None: continue
        hw = M @ loc; nw = (Mi.to_3x3().transposed() @ nrm).normalized(); d = pw - hw; dist = d.length
        if dist < r * 2.5 and _inside(bt, Mi @ pw): v = -d.normalized() * (dist + r) if dist > 1e-6 else nw * r   # inside a closed object
        elif dist < r: v = (d.normalized() if dist > 1e-6 else nw) * (r - dist)
        else: continue
        if horiz: v.z = 0.0
        if v.length > best.length: best = v
    return best
def _root_mw(ch):
    return ch.root.parent.matrix_world @ Matrix.LocRotScale(Vector(ch.root.location), Euler(ch.root.rotation_euler), Vector(ch.root.scale))
def _collide_limb(ch, T, r, horiz):
    """Char3D hook: push a hand/foot target (root-local) out of furniture."""
    if not CUR_OBJS: return T
    Mw = _root_mw(ch); k = ch.root.scale[0]; pw = Mw @ T
    for _ in range(2):
        v = _push(pw, r * k, horiz)
        if v.length < 1e-4: break
        pw = pw + v * 1.05
    return Mw.inverted() @ pw
# body sample spheres (character-local, unscaled): legs, belly, chest, head
BODY_PTS = [((0, 0.78, 0), 0.24), ((0, 1.0, 0), 0.22), ((0, 1.2, 0), 0.18), ((0, 1.52, 0), 0.25),
            ((-0.09, 0.2, 0), 0.05), ((0.09, 0.2, 0), 0.05), ((-0.09, 0.45, 0), 0.05), ((0.09, 0.45, 0), 0.05)]
def _solve_body(ch):
    """Horizontal push (world) that clears the whole body out of the set."""
    tot = Vector((0, 0, 0)); k = ch.root.scale[0]
    for _ in range(5):
        Mw = Matrix.Translation(tot) @ _root_mw(ch); worst = Vector((0, 0, 0))
        for p, r in BODY_PTS:
            v = _push(Mw @ Vector(p), r * k, True)
            if v.length > worst.length: worst = v
        if worst.length < 0.004: break
        tot += worst * 1.1
    if tot.length > 0.6: tot *= 0.6 / tot.length          # never shove a character far from its mark
    return tot
def _w2t(v):   # world delta -> three.js delta (x, z)
    q = ROOT.matrix_world.inverted().to_3x3() @ v; return q.x, q.z

def place_chars3d(f, st, C):
    global CUR_OBJS
    bpy.context.view_layer.update()
    sn = st.get('set') or st['sid']
    CUR_OBJS = [] if sn == 'phone' else _set_objs(sn)      # feed posts are pictures: characters stand inside them
    seen = {}; live = set(); cx, cz = C['pos'][0], C['pos'][2]; t = f / 30.0
    for a in st['actors']:
        who = a['who']; n = seen.get(who, 0); seen[who] = n + 1; key = (who, n)
        if who not in CAST3D: continue
        ch = INST3D.get(key)
        if ch is None: ch = INST3D[key] = Char3D(dict(CAST3D[who], name=who), label=f'{who}{n}'); ch.collide = _collide_limb
        live.add(key); ch.show(True)
        o = a.get('opts') or {}; k = 0.88 * a['s'] / 0.65; sit = o.get('pose') == 'sit'
        pa, pb = _actor_at(f - 3, st['sid'], who, n), _actor_at(f + 3, st['sid'], who, n)
        dx = dz = 0.0; sp = 0.0
        if pa and pb: dx, dz = pb['x'] - pa['x'], pb['z'] - pa['z']; sp = math.hypot(dx, dz) * 30 / 6 / k
        if sp > 2.6: sp = 0.0          # faster than any walk = a swipe/slide (feed posts, wipes): not walking
        cam_yaw = math.degrees(math.atan2(cx - a['x'], cz - a['z']))
        if sp > 0.18 and not sit:     # walk toward the motion, but never turn the back to the camera
            d_ = (math.degrees(math.atan2(dx, dz)) - cam_yaw + 180) % 360 - 180; yaw = cam_yaw + max(-75, min(75, d_))
        else: yaw = cam_yaw + (-20 if a.get('flip') else 20)
        x, z = a['x'], a['z']; ck = f"{f}|{st['sid']}|{who}|{n}"
        ch.root.scale = (k, k, k); ch.place(x, a['y'], z, yaw)
        if COLL_PASS and not sit:      # seated characters sit in their chair by design: only hands/feet are pushed
            bpy.context.view_layer.update(); px, pz = _w2t(_solve_body(ch)); RAW_PUSH[ck] = [px, pz]
        elif ck in COLL: px, pz = COLL[ck]; ch.place(x + px, a['y'], z + pz, yaw)
        pz_ = card_pose(o, t, _seed(who, n), sp, k)
        h_ = list(pz_.get('head', (0, 0, 0))); rel = (yaw - cam_yaw + 180) % 360 - 180 + h_[1]
        if abs(rel) > 40: h_[1] -= rel - math.copysign(40, rel)    # the face always reads: body turn + head turn <= 40 deg off camera
        pz_['head'] = h_
        pen = sn in ('apt', 'aptn') and who == 'nora' and sit and FXS.get('pen', 0) > 0 and 'PEN' in globals()
        if pen and FXS.get('writing', 0):     # writing: the right hand goes to the pen's grip as it moves over the page
            bpy.context.view_layer.update(); g = PEN.matrix_world @ Vector((0, 0.06, 0))
            pz_['hands'][1] = tuple(_root_mw(ch).inverted() @ g); pz_['hands_body'] = (True, False)
        elif pen:                            # not writing: the pen stays in the hand resting on the desk
            pz_['hands'][1] = (0.12, 0.3, 0.4)
        ch.pose(pz_)
        if pen:                              # the pen sits in the hand (grip point = hand centre), tip toward the page
            bpy.context.view_layer.update(); hw = ch.hands[1].matrix_world.translation
            if not FXS.get('writing', 0): PEN.rotation_euler = (0.6, 0, -0.45)
            bpy.context.view_layer.update(); d = hw - PEN.matrix_world @ Vector((0, 0.06, 0))
            PEN.location = tuple(Vector(PEN.location) + PEN.parent.matrix_world.inverted().to_3x3() @ d)
        ch.set_props([o.get('propL'), o.get('propR')], cam_yaw, yaw)
    for key, ch in INST3D.items():
        if key not in live: ch.show(False)

def collide_pass():
    """Solve every frame, then smooth each character's push over time within its shot (window +-6 frames, eased)."""
    t0 = time.time()
    for i, fr in enumerate(FRAMES):
        S.frame_set(fr["f"]); apply(fr["f"], fr)
        if fr.get('blend'): apply(fr['f'], fr['blend'])
        if i % 200 == 0: print('collide', fr['f'], round(time.time() - t0), 's', flush=True)
    tracks = {}
    for ck, v in RAW_PUSH.items():
        f_, rest = ck.split('|', 1); tracks.setdefault(rest, {})[int(f_)] = v
    out = {}
    for rest, tr in tracks.items():
        for f_ in tr:
            ws = [(tr[g], 1.0 - abs(g - f_) / 7.0) for g in range(f_ - 6, f_ + 7) if g in tr]
            # keep the clearance: smooth, but never less than 85% of this frame's own push
            sx = sum(v[0] * w for v, w in ws) / sum(w for _, w in ws); sz = sum(v[1] * w for v, w in ws) / sum(w for _, w in ws)
            ox, oz = tr[f_]
            if math.hypot(sx, sz) < 0.85 * math.hypot(ox, oz): sx, sz = ox, oz
            if abs(sx) + abs(sz) > 1e-4: out[f'{f_}|{rest}'] = [round(sx, 4), round(sz, 4)]
    _json.dump(out, open(COLL_PATH, 'w'))
    big = sorted(((math.hypot(*v), k) for k, v in out.items()), reverse=True)[:15]
    print('COLLIDE_DONE', len(out), 'pushed of', len(RAW_PUSH), 'max', big[:15], flush=True)
