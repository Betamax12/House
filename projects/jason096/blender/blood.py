# Cartoon blood splats on the rigs. add_blood(D, name, spec) builds hidden splats; set_blood(D, level 0..1) reveals them
# progressively (each splat has a threshold). spec: [(group, (rx, ry, rz), (cx, cy, cz), [(dx, dy, dz, size, thr), ...]), ...]
import random as _brnd
from mathutils import Vector as _V
BLOOD_M = {}
def _blood_mat():
    if 'm' not in BLOOD_M: BLOOD_M['m'] = mat_toon('#a3121d', 0.35, 0.2, emit='#7a0c14', emit_s=0.25)
    return BLOOD_M['m']
def _surf(rad, cen, d):
    d = _V(d).normalized(); a, b, c = rad
    s = 1.0 / math.sqrt((d.x / a) ** 2 + (d.y / b) ** 2 + (d.z / c) ** 2)
    p = d * s; n = _V((p.x / a ** 2, p.y / b ** 2, p.z / c ** 2)).normalized()
    return _V(cen) + p, n
def add_blood(D, name, spec, seed=7):
    R = _brnd.Random(seed); M = _blood_mat(); out = D.setdefault('bsplat', [])
    for gk, rad, cen, dots in spec:
        par = D[gk] if not isinstance(gk, tuple) else D[gk[0]][gk[1]]
        for k, (dx, dy, dz, sz, thr) in enumerate(dots):
            p, n = _surf(rad, cen, (dx, dy, dz)); q = n.to_track_quat('Z', 'Y')
            from mathutils import Quaternion as _Q
            base = n.to_track_quat('Z', 'Y'); dn = _V((0, -1, 0)) - n * (-n.y)
            # main puddle (irregular: 2 overlapping flat ovals), radial spikes, 1-2 drips running down
            parts = [((0, 0), (sz, sz * R.uniform(0.75, 0.95)), R.uniform(0, 3.1)), ((sz * 0.35, sz * 0.2), (sz * 0.7, sz * 0.55), R.uniform(0, 3.1))]
            for k2 in range(R.randint(5, 7)):
                ang = k2 * 6.283 / 6 + R.uniform(-0.4, 0.4); r = sz * R.uniform(1.15, 1.6)
                parts.append(((math.cos(ang) * r, math.sin(ang) * r), (sz * R.uniform(0.32, 0.5), sz * R.uniform(0.07, 0.11)), ang))
                if R.random() < 0.5: parts.append(((math.cos(ang) * r * 1.45, math.sin(ang) * r * 1.45), (sz * 0.09, sz * 0.09), 0))
            for k2 in range(R.choice((1, 2))):
                ox = R.uniform(-0.5, 0.5) * sz; ln = sz * R.uniform(0.9, 1.6)
                parts.append(('drip', (ox, ln), None))
            for j, (off, rr, ang) in enumerate(parts):
                if off == 'drip':
                    ox, ln = rr; q = base; ty = q @ _V((0, 1, 0))
                    # orient the drip along the surface's downhill direction
                    dd = dn.normalized() if dn.length > 1e-3 else -(q @ _V((0, 1, 0)))
                    tx = dd.cross(n).normalized(); qd = _V(tx).to_track_quat('X', 'Z') if False else None
                    o = _o(f'{name}_bl{len(out)}', _ell(1.0, (sz * 0.16, ln * 0.5, 0.004)), M, parent=par, smooth=True, ink=0)
                    m3 = __import__('mathutils').Matrix((tx, -dd, n)).transposed()
                    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = m3.to_quaternion()
                    o.location = p + n * 0.003 + tx * ox + dd * (sz * 0.6 + ln * 0.5)
                    out.append((o, thr)); t2 = _o(f'{name}_bl{len(out)}', _ell(1.0, (sz * 0.2, sz * 0.22, 0.005)), M, parent=par, smooth=True, ink=0)
                    t2.location = p + n * 0.003 + tx * ox + dd * (sz * 0.6 + ln); t2.rotation_mode = 'QUATERNION'; t2.rotation_quaternion = m3.to_quaternion()
                    t2.hide_render = True; o.hide_render = True; out.append((t2, thr)); continue
                q = base @ _Q((0, 0, 1), ang)
                o = _o(f'{name}_bl{len(out)}', _ell(1.0, (rr[0], rr[1], 0.0035)), M, parent=par, smooth=True, ink=0)
                o.location = p + n * 0.003 + (base @ _V((off[0], off[1], 0)))
                o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
                o.hide_render = True; out.append((o, thr))
def set_blood(D, level):
    for o, thr in D.get('bsplat', []): o.hide_render = level < thr
    if 'blood' in D: D['blood'].hide_render = level < 0.15
def blood_jason(D, name):
    add_blood(D, name, [
        ('chest', (0.272, 0.342, 0.182), (0, 0, 0), [(0.3, 0.2, 1, 0.055, 0.2), (-0.5, -0.3, 1, 0.05, 0.45), (0.1, -0.6, 1, 0.05, 0.7), (0.9, 0.3, 0.4, 0.05, 0.55),
                                                     (-0.8, 0.5, 0.3, 0.045, 0.85), (0.2, 0.4, -1, 0.07, 0.35), (-0.3, -0.2, -1, 0.06, 0.6)]),
        ('mask', (0.131, 0.165, 0.066), (0, -0.005, 0.12), [(0.55, 0.75, 1, 0.022, 0.3), (-0.6, -0.55, 1, 0.02, 0.6), (0.5, -0.7, 1, 0.016, 0.8)]),
        ('head', (0.137, 0.167, 0.147), (0, 0, 0), [(0.9, 0.4, -0.3, 0.04, 0.5), (-0.7, 0.6, -0.4, 0.035, 0.75)]),
    ], seed=11)
def blood_shy(D, name):
    add_blood(D, name, [
        ('chest', (0.167, 0.232, 0.102), (0, 0, 0), [(0.3, 0.3, 1, 0.05, 0.25), (-0.4, -0.2, 1, 0.045, 0.5), (0.2, -0.6, 1, 0.04, 0.75),
                                                     (0.1, 0.2, -1, 0.06, 0.15), (-0.3, -0.3, -1, 0.05, 0.4)]),   # back: machete wound first
        ('head', (0.107, 0.172, 0.122), (0, 0, 0), [(0.5, 0.3, 0.9, 0.035, 0.45), (-0.6, 0.6, 0.6, 0.03, 0.65), (0.8, -0.1, 0.4, 0.03, 0.8)]),
        ('jawp', (0.082, 0.087, 0.097), (0, -0.05, 0), [(0.4, -0.5, 1, 0.03, 0.4), (-0.3, -0.7, 1, 0.025, 0.7)]),
    ], seed=23)
def add_mask(D, name):
    """Jason's hockey mask strapped on 096's face (hidden until set_mask(D, True))."""
    g = grp(name + '_wmask', parent=D['head']); g.scale = (0.98, 1.0, 1.0)
    _o(name + '_wmaskb', _ell(1.0, (0.128, 0.162, 0.06)), mat_toon('#ece6d6', 0.6, 0.1, emit='#ece6d6', emit_s=0.3), loc=(0, 0.0, 0.1), parent=g, smooth=True, ink=0.008)
    bm, m = _decal_shell(1.0, os.path.join(C3_TEX, 'jason_mask.png'), sc=(0.131, 0.165, 0.063), R0=0.165, zmin=0.0)
    _o(name + '_wmaskd', bm, m, loc=(0, 0.0, 0.102), parent=g, ink=0, shadow=False)
    _o(name + '_wstrap', g_cyl(0.125, 0.125, 0.022, 24), mat_toon('#2a2622', 0.8, 0.0), loc=(0, 0.04, 0.0), rot=(0.15, 0, 0), parent=g, smooth=True, ink=0.004)
    D['wmask'] = g; set_mask(D, False)
def set_mask(D, on):
    if 'wmask' not in D: return
    D['wmask'].hide_render = not on
    for o in D['wmask'].children: o.hide_render = not on
    for k in ('_skd',):
        for o in D['head'].children:
            if o.name.endswith(k): o.hide_render = on   # face decal hidden under the mask
# ---- open wounds on 096: the machete gash in the back of the left shoulder, and the final chop through the top of the head ----
def _gash(D, par, p, n, along, L, name, thr):
    from mathutils import Matrix as _M
    n = _V(n).normalized(); t = (_V(along) - n * _V(along).dot(n)).normalized(); b = n.cross(t)
    q = _M((t, b, n)).transposed().to_quaternion()
    dn = _V((0, -1, 0)) - n * (-n.y)
    dn = dn.normalized() if dn.length > 1e-3 else -b
    out = D.setdefault('bsplat', []); M = _blood_mat()
    DK = mat_toon('#1c0204', 1.0, 0.0); RM = mat_toon('#7a0a12', 0.5, 0.2)
    parts = [(RM, _V(p) + n * 0.004, (L * 0.62, L * 0.2, 0.012), q),        # torn red rim
             (DK, _V(p) + n * 0.008, (L * 0.5, L * 0.06, 0.01), q)]         # dark open cut
    for k, (s_, ln) in enumerate(((-0.25, 0.16), (0.1, 0.24), (0.32, 0.12))):   # blood running down from the cut
        c = _V(p) + t * (s_ * L) + dn * (ln * 0.5 + 0.02) + n * 0.006
        qd = _M((n.cross(dn).normalized(), dn, n)).transposed().to_quaternion()
        parts.append((M, c, (0.009 + 0.004 * k, ln * 0.5, 0.006), qd))
    for k, (m_, c, sc, qq) in enumerate(parts):
        o = _o('%s_%d' % (name, k), _ell(1.0, sc), m_, loc=tuple(c), parent=par, smooth=True, ink=0, shadow=False)
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = qq
        out.append((o, thr))
def wound_shy(D, name):
    a, b_, c = 0.167, 0.232, 0.102                       # chest ellipsoid radii; back = local -z, up = +y
    x, y = -0.1, 0.15; z = -c * math.sqrt(max(0.0, 1 - (x / a) ** 2 - (y / b_) ** 2))
    n = _V((x / a ** 2, y / b_ ** 2, z / c ** 2)).normalized()
    D['wound_sh'] = (_V((x, y, z)), n)
    _gash(D, D['chest'], (x, y, z), n, (0.3, 0.2, 0.9), 0.17, name + '_wsh', 0.12)
    _gash(D, D['head'], (0, 0.166, 0.03), (0, 0.97, 0.25), (0, -0.25, 0.97), 0.16, name + '_whd', 0.99)
