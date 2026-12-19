import os
# Side Door (from the Ten Alarms template): story cards -> 3D Ricks-style characters (blender/char3d.py).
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
FX_NAMES = ('NOCEIL', 'fx_', 'gfloor', 'gsplit', 'gvs', 'gplring', 'glbl', 'hfloor', 'hhfloor', 'hhrun', 'hrug', 'hsky', 'hunder', 'hhwin', 'hhnl', 'hhpic', 'hclk', 'hposter', 'card', 'wsk', 'hsock', 'hbq', 'hquilt', 'sblood', 'sfloor', 'scurt', 'cground', 'cpath', 'cshore', 'cwater', 'csky', 'cmoon', 'lpipe', 'lmach', 'lphone', 'lground', 'lpath', 'lshore', 'lwater', 'lsky', 'lmoon', 'lrain', 'lrip', 'lpud', 'lbld', 'lmoth', 'lember', 'lflm', 'lfstone', 'lflog', 'lbush', 'lmush', 'lrock')
def _set_objs(setname):
    if setname not in SET_OBJS:
        SET_OBJS[setname] = [o for o in SETS[setname].children_recursive if o.type == 'MESH' and len(o.data.polygons) and not o.name.startswith(FX_NAMES)]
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

BALLS = {}; SHADOWS = {}
def _ball(ch):
    if ch.label not in BALLS:
        b = obj('tball_' + ch.label, g_sphere(0.075, 16, 12), mat_soft('#d4e84a', 0.2), parent=ch.body, ink=0.004, smooth=True)
        obj('tseam', g_torus(0.074, 0.006, 24, 6), mat_soft('#f6f6ee', 0.2), rot=(0.6, 0, 0.3), parent=b, ink=0)
        BALLS[ch.label] = b
    return BALLS[ch.label]
def _shadow(f, a, n, cam_yaw, t, live):
    key = ('shadow', n); sh = SHADOWS.get(key)
    if sh is None: sh = SHADOWS[key] = Shadow3D(f'sh{n}')
    o = a.get('opts') or {}; live.add(key)
    g = o.get('grow', 1.0); vis = g > 0.02
    if o.get('flicker') and (f // 2) % 3 == 0: vis = False
    sh.show(vis)
    if not vis: return
    s = a['s'] * max(0.02, g) * (1 + (0.06 * math.sin(f * 1.7) if o.get('flicker') else 0))
    x = a['x'] + (0.015 * math.sin(f * 2.9) if o.get('nervous') else 0)
    sh.place(x, a['y'], a['z'], cam_yaw); sh.root.scale = (s, s, s)
    reach = o.get('reach', 0.4)
    if o.get('wave'): reach = 0.4 + 0.4 * abs(math.sin(t * 5))
    sh.pose(t, reach, o.get('lean', 0))
    hr = 0.0
    if o.get('confused'): hr = 0.35 * math.sin(t * 2.5) + 0.25
    if o.get('dazed'): hr = 0.25 * math.sin(t * 6)
    sh.head.rotation_euler = (0, 0.3 * math.sin(t * 1.1), hr)
    tb = o.get('tumble', 0)
    if tb: sh.root.rotation_euler = (0, math.radians(cam_yaw), tb * 2 * math.pi)
    if o.get('dazed'): sh.root.rotation_euler = (0, math.radians(cam_yaw), 1.35)    # flat on the floor, seeing stars

def place_chars3d(f, st, C):
    global CUR_OBJS
    bpy.context.view_layer.update()
    sn = st.get('set') or st['sid']
    CUR_OBJS = _set_objs(sn)
    seen = {}; live = set(); cx, cz = C['pos'][0], C['pos'][2]; t = f / 30.0; RIGQ.clear()
    for a in st['actors']:
        who = a['who']; n = seen.get(who, 0); seen[who] = n + 1; key = (who, n)
        cam_yaw = math.degrees(math.atan2(cx - a['x'], cz - a['z']))
        if who == 'shadow': _shadow(f, a, n, cam_yaw, t, live); continue
        if who in ('jason', 'shy', 'jeff', 'halves', 'siren'): RIGQ.append(a); continue
        if who not in CAST3D: continue
        ch = INST3D.get(key)
        if ch is None: ch = INST3D[key] = Char3D(dict(CAST3D[who], name=who), label=f'{who}{n}')
        live.add(key); ch.show(True)
        o = a.get('opts') or {}; k = 0.88 * a['s'] / 0.65; pose = o.get('pose'); sit = pose == 'sit'; lie = pose in ('lie', 'side')
        ch.collide = None if lie else _collide_limb
        pa, pb = _actor_at(f - 3, st['sid'], who, n), _actor_at(f + 3, st['sid'], who, n)
        dx = dz = 0.0; sp = 0.0
        if pa and pb: dx, dz = pb['x'] - pa['x'], pb['z'] - pa['z']; sp = math.hypot(dx, dz) * 30 / 6 / k
        if sp > 2.6: sp = 0.0
        if o.get('walk'): sp = 1.0
        if lie: sp = 0.0
        if o.get('yaw') is not None: yaw = o['yaw']
        elif sp > 0.18 and not sit:
            d_ = (math.degrees(math.atan2(dx, dz)) - cam_yaw + 180) % 360 - 180; yaw = cam_yaw + max(-75, min(75, d_))
        else: yaw = cam_yaw + (-20 if a.get('flip') else 20)
        yaw += o.get('spin', 0) or 0
        x, z = a['x'], a['z']; ck = f"{f}|{st['sid']}|{who}|{n}"
        ch.root.scale = (k, k * o.get('stretch', 1.0), k); ch.place(x, a['y'], z, yaw)
        if lie: ch.root.rotation_euler = (-math.pi / 2, math.pi / 2 if pose == 'side' else 0, 0)
        elif COLL_PASS and not sit:
            bpy.context.view_layer.update(); px, pz = _w2t(_solve_body(ch)); RAW_PUSH[ck] = [px, pz]
        elif ck in COLL and not sit: px, pz = COLL[ck]; ch.place(x + px, a['y'], z + pz, yaw)
        oo = dict(o); oo.pop('pose', None) if lie else None
        ex0 = o.get('expr', 'neutral'); age = 0                 # seconds since this expression started (drives the one-off 'hit')
        while age < 30:
            pa_ = _actor_at(f - age - 1, st['sid'], who, n)
            if not pa_ or (pa_.get('opts') or {}).get('expr', 'neutral') != ex0: break
            age += 1
        oo['_age'] = age / 30.0 if age < 30 else 9.0
        pz_ = card_pose(oo, t, _seed(who, n), sp, k)
        h_ = list(pz_.get('head', (0, 0, 0)))
        if lie:     # flat in bed: no weight shift / toe taps, legs straight, arms by the sides
            pz_['hipx'] = 0; pz_['roll'] = 0; pz_['hip'] = C3['LEG']; pz_['pitch'] = 1.0 * math.sin(t * 2.6)
            pz_['feet'] = [(-0.1, 0, 0.02), (0.1, 0, 0.02)]
            if pose == 'side': pz_['feet'] = [(-0.08, 0.02, 0.12), (0.08, 0, -0.02)]; pz_['knees'] = [(0, 0, 1), (0, 0, 1)]
        if o.get('frozen'):    # paralysed: eyes only; the head and body stay still apart from a held tremor
            h_ = [0.0, 28 * o.get('look', 0), 0.0]; pz_['pitch'] = 0.6 * math.sin(t * 2.6); pz_['hipx'] = 0
        if o.get('tremble'): pz_['roll'] = pz_.get('roll', 0) + 1.8 * math.sin(t * 47); h_[2] += 1.5 * math.sin(t * 41)
        if o.get('snore'): pz_['sq'] = pz_.get('sq', 0) + 0.03 * math.sin(t * 1.8); h_[0] += 8 + 4 * math.sin(t * 1.8)
        if o.get('wobble'): pz_['roll'] = pz_.get('roll', 0) + 9 * math.sin(t * 15); pz_['hipx'] = 0.04 * math.sin(t * 15)
        if o.get('tilt'): h_[2] += o['tilt']
        if o.get('toe'): pz_['feet_yaw'] = (25 * math.sin(t * 22), -25 * math.sin(t * 22 + 1))
        if not lie:
            rel = (yaw - cam_yaw + 180) % 360 - 180 + h_[1]
            if abs(rel) > 40 and not o.get('spin'): h_[1] -= rel - math.copysign(40, rel)
        pz_['head'] = h_
        ch.pose(pz_)
        b = BALLS.get(ch.label)
        if o.get('ball') or (lie and pose == 'side' and FXS.get('ball')):
            b = _ball(ch); b.hide_render = False; b.location = (0, 0.45, -0.21)
            for c_ in b.children: c_.hide_render = False
        elif b:
            b.hide_render = True
            for c_ in b.children: c_.hide_render = True
        ch.set_props([o.get('propL'), o.get('propR')], cam_yaw, yaw)
    place_rigs(f, t)
    for key, ch in INST3D.items():
        if key not in live: ch.show(False)
    for key, sh in SHADOWS.items():
        if key not in live: sh.show(False)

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

def attach_lamp():
    """The desk lamp sits in Jeff's right hand (gripped by the stem) whenever the story says he holds it."""
    lp = FXS.get('lamp')
    if not lp or not lp.get('hold'): return
    ch = INST3D.get(('jeff', 0))
    if ch is None or ch.root.hide_render: return
    bpy.context.view_layer.update()
    hw = ch.hands[1].matrix_world.translation
    hl = ROOT.matrix_world.inverted() @ hw
    R_ = WLAMP.rotation_euler.to_matrix()
    WLAMP.location = hl - R_ @ Vector((0, 0.17, 0))

# ---------------- custom rigs: Jason (blender/jason.py) and SCP-096 (blender/shy.py), with blood (blender/blood.py) ----------------
RIGQ = []; RIGS = {}
# Stab wounds on Jason's torso ellipsoid (radii 0.27, 0.34, 0.18 in chest space): a dark puncture, a wet red rim and a drip,
# revealed one by one with opts 'wounds' (front, Jeff's chest stabs) and 'bwounds' (back, while Jeff rides him).
_WF = [(0.02, 0.02), (-0.05, 0.06), (0.07, 0.09), (-0.02, -0.03), (0.05, -0.05), (-0.08, 0.0), (0.01, 0.12)]
_WB = [(0.1, 0.2), (-0.06, 0.24), (0.14, 0.12), (-0.12, 0.15), (0.03, 0.27), (0.08, 0.05)]
def wound_jason(D, name):
    hole = mat_toon('#2a0306', 0.9, 0.0); rim = mat_toon('#a3101c', 0.35, 0.3); D['wf'] = []; D['wb'] = []
    for lst, side, key in ((_WF, 1, 'wf'), (_WB, -1, 'wb')):
        for i, (x, y) in enumerate(lst):
            zz = 0.18 * math.sqrt(max(0.0, 1 - (x / 0.27) ** 2 - (y / 0.34) ** 2)) * side
            n = Vector((x / 0.27 ** 2, y / 0.34 ** 2, zz / 0.18 ** 2)).normalized()
            g = grp(f'{name}_w{key}{i}', parent=D['chest']); g.location = Vector((x, y, zz)) + n * 0.003
            g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(n)
            _o(f'{name}_w{key}{i}r', _ell(1.0, (0.034, 0.026, 0.006)), rim, parent=g, smooth=True, ink=0)
            _o(f'{name}_w{key}{i}h', _ell(1.0, (0.02, 0.008, 0.005)), hole, loc=(0, 0, 0.003), rot=(0, 0, 0.3 * (i % 3 - 1)), parent=g, smooth=True, ink=0)
            _o(f'{name}_w{key}{i}d', _ell(1.0, (0.008, 0.045, 0.004)), rim, loc=(0.004, -0.045, 0.001), parent=g, smooth=True, ink=0)
            D[key].append(g)
def set_wounds(D, nf, nb):
    for key, n in (('wf', nf), ('wb', nb)):
        for i, g in enumerate(D.get(key, [])):
            v = i < n
            for c_ in [g] + list(g.children_recursive): c_.hide_render = not v
# Jeff cut in two at the waist by the final chop: rig 'jeff' keeps the top (head, arms, hoodie), a second rig 'jeffb' keeps the legs.
def cut_jeff(D, name, top=True):
    red = mat_toon('#b0121e', 0.35, 0.3); dark = mat_toon('#3a0408', 0.9, 0.0); gut = mat_toon('#d9737a', 0.5, 0.2); bone = mat_toon('#efe6d2', 0.6, 0.1)
    if top:   # wet cap under the hoodie + spine stub + guts spilling out
        g = grp(name + '_cutT', loc=(0, -0.29, 0), parent=D['chest'])
        _o(name + '_capT', _ell(1.0, (0.2, 0.03, 0.135)), red, parent=g, smooth=True, ink=0.004)
        _o(name + '_capTd', _ell(1.0, (0.13, 0.02, 0.08)), dark, loc=(0, -0.012, 0.01), parent=g, smooth=True, ink=0)
        _o(name + '_spT', g_cyl(0.022, 0.022, 0.06, 8), bone, loc=(0, -0.03, -0.09), parent=g, smooth=True, ink=0.003)
        for i, (x, z, r, L) in enumerate(((0.06, 0.03, 0.03, 0.22), (-0.05, 0.05, 0.028, 0.3), (0.0, -0.02, 0.026, 0.18), (0.09, -0.04, 0.024, 0.26))):
            for j in range(4):
                _o(f'{name}_gut{i}_{j}', _ell(1.0, (r, L / 4 * 0.8, r)), gut, loc=(x + 0.02 * math.sin(j * 2 + i), -0.04 - L / 4 * (j + 0.5), z + 0.03 * math.cos(j * 1.7 + i)),
                   rot=(0.3 * math.sin(j + i), 0, 0.4 * math.cos(j * 2 + i)), parent=g, smooth=True, ink=0.003)
        D['cut'] = g
    else:     # cap on the waistband + spine stub
        g = grp(name + '_cutB', loc=(0, 0.045, 0), parent=D['belt'])
        _o(name + '_capB', _ell(1.0, (0.2, 0.025, 0.2)), red, parent=g, smooth=True, ink=0.004)
        _o(name + '_capBd', _ell(1.0, (0.12, 0.02, 0.1)), dark, loc=(0, 0.01, 0.0), parent=g, smooth=True, ink=0)
        _o(name + '_spB', g_cyl(0.022, 0.022, 0.07, 8), bone, loc=(0, 0.03, -0.09), parent=g, smooth=True, ink=0.003)
        D['cut'] = g
    _hide_g(g)
def _jeff_lower(D): return [D['pelvis'], D['belt'], D['segs']['thL'], D['segs']['thR'], D['segs']['shL'], D['segs']['shR'], D['knobs']['knL'], D['knobs']['knR'], D['foot']['L'], D['foot']['R']]
def _jeff_upper(D):
    return [D['chest'], D['head'], D['segs']['neck'], D['segs']['uaL'], D['segs']['uaR'], D['segs']['faL'], D['segs']['faR'], D['knobs']['elL'], D['knobs']['elR'],
            D['knobs']['cfL'], D['knobs']['cfR'], D['shp']['L'], D['shp']['R'], D['hand']['L'], D['hand']['R']] + list(D.get('smoke', []))
def _rig(k):
    if k not in RIGS:
        if k == 'jason': D = make_jason('jasR'); blood_jason(D, 'jasR'); wound_jason(D, 'jasR')
        elif k == 'jeff': D = make_jeff('jefR'); blood_jeff(D, 'jefR'); cut_jeff(D, 'jefR', top=True)
        elif k == 'jeffb': D = make_jeff('jefB'); blood_jeff(D, 'jefB'); cut_jeff(D, 'jefB', top=False)
        elif k == 'halves': D = make_halves(CAST3D['camper'], 'halvR')
        elif k == 'siren': D = make_siren('sirR')
        else: D = make_shy('shyR'); blood_shy(D, 'shyR'); wound_shy(D, 'shyR'); add_mask(D, 'shyR')
        RIGS[k] = D
    return RIGS[k]
# Jason's hockey mask as a loose prop (in his hand between his face and 096's)
LMASK = grp('lmask', parent=ROOT)
_o('lmaskb', _ell(1.0, (0.128, 0.162, 0.06)), mat_toon('#ece6d6', 0.6, 0.1, emit='#ece6d6', emit_s=0.3), loc=(0, 0, 0), parent=LMASK, smooth=True, ink=0.008)
_bm, _m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_mask.png'), sc=(0.131, 0.165, 0.063), R0=0.165, zmin=0.0)
_o('lmaskd', _bm, _m, loc=(0, 0, 0.002), parent=LMASK, ink=0, shadow=False)
def _w(o): bpy.context.view_layer.update(); return ROOT.matrix_world.inverted() @ o.matrix_world.translation
def _to_local(p, a):   # ROOT-space point -> rig local (undo position + yaw)
    ya = math.radians((a.get('opts') or {}).get('yaw', 0)); dx, dy, dz = p[0] - a['x'], p[1] - a['y'], p[2] - a['z']
    return (dx * math.cos(-ya) + dz * math.sin(-ya), dy, -dx * math.sin(-ya) + dz * math.cos(-ya))
def _snap(D, pt, target):
    w = _w(pt); D['G'].location = D['G'].location + (Vector(target) - w)
def _fwd(a):
    ya = math.radians((a.get('opts') or {}).get('yaw', 0)); return Vector((math.sin(ya), 0, math.cos(ya)))
def _loc_in(D, p):   # ROOT-space point -> the rig group's own local space (after any snap)
    bpy.context.view_layer.update(); M = ROOT.matrix_world.inverted() @ D['G'].matrix_world
    return tuple(M.inverted() @ Vector(p))
def _rot(D, o):
    G = D['G']; G.rotation_mode = 'XYZ'
    G.rotation_euler = (math.radians(o.get('pitch', 0)), math.radians(o.get('yaw', 0)), math.radians(o.get('roll', 0)))
def _pose_j(a, t, hands=None):
    o = a.get('opts') or {}; D = _rig('jason')
    arms = o.get('arms', 'hang')
    if hands and arms not in ('chop', 'raise'): arms = 'hands'
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms=arms, walk=o.get('walk', 0), run=o.get('run', 0),
               hunch=o.get('hunch', 0.12), head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), mask=o.get('mask', 1), swing=o.get('swing', 0),
               hands=hands or o.get('hands'), lean=o.get('lean', 0), crouch=o.get('crouch', 0), mach_roll=o.get('mach_roll', 1.57), kick=o.get('kick', 0), kneel=o.get('kneel', 0))
    _rot(D, o)
    set_wounds(D, o.get('wounds', 0), o.get('bwounds', 0))
    return D
def _pose_s(a, t, hands=None, axes=None):
    o = a.get('opts') or {}; D = _rig('shy')
    pose_shy(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands' if hands else o.get('arms', 'hang'), walk=o.get('walk', 0), run=o.get('run', 0),
             hunch=o.get('hunch', 0.25), scream=o.get('scream', 0), hands=hands or o.get('hands'), head_turn=o.get('head_turn', 0), crouch=o.get('crouch', 0.15), hand_axes=axes, elbows=o.get('elbows', 1.0),
             curl=tuple(o.get('curl', (0, 0))) if not o.get('legheld') else ((1.0, o.get('curl', (0, 0))[1]) if o.get('leghand', 'R') == 'L' else (o.get('curl', (0, 0))[0], 1.0)))
    _rot(D, o)
    if o.get('head_tilt'): D['head'].rotation_euler.z += math.radians(o['head_tilt'])
    return D
def _finish(D, o, jason):
    """After posing (pose_* unhides every child): blood level, mask, machete visibility."""
    set_blood(D, o.get('blood', 0.0))
    if jason:
        if o.get('nomach'):
            D['mach'].hide_render = True
            for c_ in D['mach'].children_recursive: c_.hide_render = True
    else: set_mask(D, bool(o.get('smask')))
def _sep(A, B, mind, ka, kb):   # push rig B away from rig A until their key points are mind apart (horizontal)
    for _k in range(3):
        d = _w(B[kb]) - _w(A[ka]); d.y = 0; n = d.length
        if n >= mind: break
        dv = d.normalized() if n > 1e-3 else Vector((1, 0, 0))
        B['G'].location = B['G'].location + dv * (mind - n + 0.01)
def _hide_g(g):
    g.hide_render = True
    for c_ in g.children_recursive: c_.hide_render = True
def _show_g(g, p, q=None, rot=None):
    g.hide_render = False
    for c_ in g.children_recursive: c_.hide_render = False
    g.location = p
    if q is not None: g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = q
    elif rot is not None: g.rotation_mode = 'XYZ'; g.rotation_euler = tuple(math.radians(v) for v in rot)
def _grip_dir(D, sd):   # ROOT-space forearm direction (elbow -> wrist)
    return (_w(D['hand'][sd]) - _w(D['knobs']['el' + sd])).normalized()
def _shy_wound(W):   # ROOT-space point of 096's shoulder wound + the blade direction into it
    Mc = ROOT.matrix_world.inverted() @ W['chest'].matrix_world; wp, wn = W['wound_sh']
    nW = (Mc.to_3x3() @ wn).normalized(); return Mc @ wp, (-nW + Vector((0, -0.45, 0))).normalized()
def _blade_q(bd):    # rotate +z onto bd, blade width (+y) kept in the vertical plane
    from mathutils import Matrix as _M
    up = Vector((0, 1, 0)); yv = up - bd * up.dot(bd)
    yv = yv.normalized() if yv.length > 1e-4 else Vector((1, 0, 0)); xv = yv.cross(bd)
    return _M((xv, yv, bd)).transposed().to_quaternion()
def _pose_f(a, t, hands=None):
    o = a.get('opts') or {}; D = _rig('jeff')
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms='hands' if hands else o.get('arms', 'hang'), walk=o.get('walk', 0), run=o.get('run', 0),
               hunch=o.get('hunch', 0.18), head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), swing=o.get('swing', 0),
               hands=hands or o.get('hands'), lean=o.get('lean', 0), crouch=o.get('crouch', 0.2), mach_roll=o.get('mach_roll', 1.57), kick=o.get('kick', 0), kneel=o.get('kneel', 0))
    _rot(D, o)
    if o.get('head_roll'): D['head'].rotation_euler.z += math.radians(o['head_roll'])
    return D
def _jg(D):   # ROOT-space rig group matrix
    bpy.context.view_layer.update(); return ROOT.matrix_world.inverted() @ D['G'].matrix_world
def _hood(F):   # ROOT-space point of Jeff's hood (behind the neck)
    M = ROOT.matrix_world.inverted() @ F['chest'].matrix_world; bpy.context.view_layer.update()
    M = ROOT.matrix_world.inverted() @ F['chest'].matrix_world; return M @ Vector((0, 0.3, -0.16))
def _chest_front(J, d=0.0, h=0.0):
    M = ROOT.matrix_world.inverted() @ J['chest'].matrix_world; return M @ Vector((0, h, 0.2 + d))
def _back_pt(J, d=0.3, h=-0.1):
    bpy.context.view_layer.update(); M = ROOT.matrix_world.inverted() @ J['chest'].matrix_world; return M @ Vector((0, h, -d))
def _blade_pt(F, u=0.7):
    bpy.context.view_layer.update(); M = ROOT.matrix_world.inverted() @ F['mach'].matrix_world; return M @ Vector((0, 0.01, 0.07 + 0.27 * u))
def _pose_sr(a, t):
    o = a.get('opts') or {}; D = _rig('siren'); tv = t; t = t * o.get('tsc', 1.0)
    pose_jason(D, (a['x'], a['y'], a['z']), o.get('yaw', 0), t, arms=o.get('arms', 'hang'), walk=o.get('walk', 0), run=0,
               hunch=o.get('hunch', 0.35), head_turn=o.get('head_turn', 0), head_tilt=o.get('head_tilt', 0), swing=o.get('swing', 0),
               hands=o.get('hands'), lean=o.get('lean', 0), crouch=o.get('crouch', 0.0), kick=o.get('kick', 0), kneel=o.get('kneel', 0))
    _rot(D, o)
    v = o.get('vib', 0.0)
    if v: D['head'].rotation_euler.z += 0.04 * v * math.sin(tv * 71); D['head'].rotation_euler.x += 0.03 * v * math.sin(tv * 53)
    if o.get('head_roll'): D['head'].rotation_euler.z += math.radians(o['head_roll'])
    set_siren_mouth(D, o.get('mouth', 0.0), tv); set_siren_wire(D, o.get('wirecut', 0.0), tv); set_siren_cuts(D, o.get('cuts', 0))
    D['blade'].hide_render = True; D['blood'].hide_render = True
    return D
def _siren_path(SR, u):   # ROOT-space point on the front of Siren Head's left leg / torso / neck: u 0 = shin .. 1 = top of the neck
    bpy.context.view_layer.update(); M = ROOT.matrix_world.inverted() @ SR['G'].matrix_world
    pts = [_w(SR['foot']['L']), _w(SR['knobs']['knL']), _w(SR['pelvis']), _w(SR['chest']), M @ Vector((0, 2.05, 0.0))]
    pts[0] = pts[0] * 0.6 + pts[1] * 0.4
    n = len(pts) - 1; x = max(0.0, min(0.9999, u)) * n; i = int(x); w = x - i
    return pts[i].lerp(pts[i + 1], w)
def place_rigs(f, t):
    ja = next((a for a in RIGQ if a['who'] == 'jason'), None); sa = next((a for a in RIGQ if a['who'] == 'shy'), None)
    fa = next((a for a in RIGQ if a['who'] == 'jeff'), None); ha = next((a for a in RIGQ if a['who'] == 'halves'), None)
    sra = next((a for a in RIGQ if a['who'] == 'siren'), None); SR = None
    if sra is None and 'siren' in RIGS: pose_jason(RIGS['siren'], (0, -40, 0), 0, t, show=False)
    if sra is not None: SR = _pose_sr(sra, t)
    for k, a in (('jason', ja), ('shy', sa), ('jeff', fa)):
        if a is None and k in RIGS:
            if k == 'shy': pose_shy(RIGS[k], (0, -20, 0), 0, t, show=False)
            else:
                pose_jason(RIGS[k], (0, -20, 0), 0, t, show=False)
                if k == 'jeff': set_jeff_fire(RIGS[k], 0, 0, t)
    if ha is None and 'halves' in RIGS: pose_halves(RIGS['halves'], 1.0, None, None, t)
    if 'jeffb' in RIGS and not (fa and (fa.get('opts') or {}).get('split')): pose_jason(RIGS['jeffb'], (0, -20, 0), 0, t, show=False)
    if 'jeff' in RIGS and RIGS['jeff'].get('cut') is not None: _hide_g(RIGS['jeff']['cut'])
    jo = (ja.get('opts') or {}) if ja else {}; so = (sa.get('opts') or {}) if sa else {}; fo = (fa.get('opts') or {}) if fa else {}
    _hide_g(LMASK); J = W = F = None
    if sa: W = _pose_s(sa, t); _finish(W, so, False)
    jeff_first = fa and (jo.get('grabhood') or jo.get('catch'))
    if jeff_first: F = _pose_f(fa, t)
    if ja:
        hands = None
        if F and jo.get('grabhood'):
            hp = _hood(F); hl = jo.get('handL', (-0.42, 1.0, 0.3)); hr = jo.get('handR', (0.42, 0.9, 0.2))
            hands = (_to_local(hp, ja), hr) if jo['grabhood'] == 'L' else (hl, _to_local(hp, ja))
        if F and jo.get('catch'):
            bp = _blade_pt(F, 0.65); hands = (_to_local(bp, ja), jo.get('handR', (0.42, 1.2, 0.2)))
        J = _pose_j(ja, t, hands=hands)
        _finish(J, jo, True)
        if SR is not None and jo.get('held'):     # dangling upside down: his right ankle in Siren Head's fist
            hw = _w(SR['hand'][jo['held']]) + Vector((0, -0.18, 0)); _snap(J, J['foot']['R'], hw)
        if SR is not None and jo.get('climb') is not None:   # clinging to the front of Siren Head's leg / body
            cp = _siren_path(SR, jo['climb']); fw = Vector((math.sin(math.radians(sra['opts'].get('yaw', 0))), 0, math.cos(math.radians(sra['opts'].get('yaw', 0)))))
            _snap(J, J['chest'], cp + fw * jo.get('climb_out', 0.32) + Vector((0, jo.get('climb_dy', 0.0), 0)))
    if fa and not jeff_first:
        F = _pose_f(fa, t)
        if J and fo.get('onback'):        # riding Jason's back: Jeff's pelvis just behind Jason's shoulders
            _snap(F, F['pelvis'], _back_pt(J, fo.get('back_d', 0.34), fo.get('back_h', -0.32)))
        if J and fo.get('hooded'):        # held up by the hood in Jason's fist
            hd = jo.get('hoodhand', 'R'); _snap(F, F['chest'], _w(J['hand'][hd]) + (_w(F['chest']) - _hood(F)))
        if J and fo.get('stabto') is not None:   # knife hand driven into Jason's chest (stabto = distance back from the surface)
            tp = _chest_front(J, fo['stabto'], fo.get('stab_h', 0.05))
            hl = fo.get('handL', (-0.38, 1.1, 0.3))
            F = _pose_f(fa, t, hands=(hl, tuple(v / JEFF_SC for v in _to_local(tp + Vector((0, 0.02, 0)), fa))))
            if fo.get('onback'): _snap(F, F['pelvis'], _back_pt(J, fo.get('back_d', 0.34), fo.get('back_h', -0.32)))
    if F:
        set_blood(F, fo.get('blood', 0.0)); set_jeff_face(F, bool(fo.get('dead')))
        set_jeff_fire(F, fo.get('burn', 0.0), fo.get('smoke', 0.0), t)
        if fo.get('noknife'): _hide_g(F['mach'])
        if fo.get('knife_drip'): F['blood'].hide_render = False
        sp_ = fo.get('split')
        if sp_:   # top half: legs gone, cut cap + guts; legs: a second rig with everything above the waist gone
            for o_ in _jeff_lower(F): _hide_g(o_)
            _show_g(F['cut'], F['cut'].location)
            B = _rig('jeffb')
            pose_jason(B, tuple(sp_['pos']), sp_.get('yaw', 0), t, arms='hang', hunch=0.1, crouch=sp_.get('crouch', 0.2), kneel=sp_.get('kneel', 0), kick=sp_.get('kick', 0))
            _rot(B, {'pitch': sp_.get('pitch', 0), 'yaw': sp_.get('yaw', 0), 'roll': sp_.get('roll', 0)})
            set_blood(B, 1.0); set_jeff_fire(B, 0, 0, t)
            for o_ in _jeff_upper(B): _hide_g(o_)
            _hide_g(B['mach']); B['blood'].hide_render = True
            _show_g(B['cut'], B['cut'].location)
    if J and F and not fo.get('nosep') and not jo.get('nosep') and not fo.get('onback') and not fo.get('hooded') and fo.get('pitch', 0) == 0 and jo.get('pitch', 0) == 0:
        _sep(J, F, 0.62, 'head', 'head'); _sep(J, F, 0.45, 'chest', 'chest')
    if J and jo.get('mach_drip'): J['blood'].hide_render = False
    if J and jo.get('holdphone'):
        h = _w(J['hand']['R']); _show_g(PHONE, h + _fwd(ja) * 0.06 + Vector((0, 0.04, 0)), rot=(-120, jo.get('yaw', 0), 0)); PHL.energy = 6
    # the two halves of you
    if ha:
        o = ha.get('opts') or {}; D = _rig('halves'); k = 0.88 * ha['s'] / 0.65
        top = dict(o['top']) if o.get('top') else None; bot = dict(o['bot']) if o.get('bot') else None
        pose_halves(D, k, top, bot, t)
        if J and top and o.get('dragtop'):     # collar in Jason's left fist
            bpy.context.view_layer.update(); hw = _w(J['hand']['L'])
            Mt = ROOT.matrix_world.inverted() @ D['T'].matrix_world; cp = Mt @ Vector((0, C3['BH'] - HALF_YC - 0.02, -0.12))
            D['T'].location = Vector(D['T'].location) + (hw - cp)
        if J and bot and o.get('dragbot'):     # an ankle in Jason's right fist
            bpy.context.view_layer.update(); hw = _w(J['hand']['R'])
            sp = _w(D['shoes'][0]); D['B'].location = Vector(D['B'].location) + (hw - sp) + Vector((0, -0.04, 0))
