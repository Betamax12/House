# ================================================================== WRONG TURN: the brothers' cabin + the trap line (added to the 'shack' set) ==================================================================
# The shack is the brothers' cabin now (no fire, lantern lit). Props (set-local, Y-up): the tripwire + bell across the trail at z 13.2,
# Three Finger's tree stand on the pine at FSLAM, the bear trap at WT_BT, a cook pot over a fire pit, skulls over the door, the front-wall
# section left of the door (swf4) rebuilt as planks that a hatchet pokes through and Jason smashes, a bar that locks the door,
# flying arrows, the hatchet Jason drops on the floor. FX: 'wire' (s since snapped, -1 intact), 'bell' (s since rung), 'arrows' [[pos, dir]],
# 'trap' 0..1 closed, 'bar' 0..1, 'poke' 0..1, 'wbreak' (s since smashed, -1), 'droph' {'pos','rot'}.
import random as _wr
WR_ = _wr.Random(77)
WT_BT = (-0.2, 0.0, 7.4)
WT_WZ = 13.2
ROPE = mat_toon('#b8a77a', 0.9, 0.02); RUST = mat_toon('#5a4030', 0.6, 0.35); STEELW = mat_toon('#8a9096', 0.35, 0.55, emit='#8a9096', emit_s=0.15)
BONEW = mat_toon('#e8e0c8', 0.8, 0.05, emit='#e8e0c8', emit_s=0.15); WOODW = mat_toon('#6a4a2a', 0.9, 0.03)
for o_ in list(SG_.children):
    if o_.name.startswith('swf4'): o_.hide_render = True; o_.name = 'NOCEIL_swf4old'
# ---- tripwire + bell ----
WSTK = obj('wtstake', g_cyl(0.025, 0.03, 0.4, 8), WOODW, (-0.25, 0.2, WT_WZ), parent=SG_, ink=0.003)
WPOST = obj('wtpost', g_cyl(0.05, 0.06, 1.9, 8), WOODW, (2.15, 0.95, WT_WZ), parent=SG_, ink=0.004)
obj('wtarm', g_box(0.06, 0.06, 0.5), WOODW, (2.15, 1.85, WT_WZ - 0.22), parent=SG_, ink=0.003)
WIRE = obj('wtwire', g_cyl(0.009, 0.009, 2.4, 6), ROPE, (0.95, 0.14, WT_WZ), (0, 0, P2), SG_, ink=0.002, shadow=False)
WIRE_A = grp('wtwa', (-0.25, 0.14, WT_WZ), parent=SG_); obj('wtwa_', g_cyl(0.009, 0.009, 0.6, 6), ROPE, (0.3, 0, 0), (0, 0, P2), WIRE_A, ink=0.002, shadow=False)
WIRE_B = grp('wtwb', (2.15, 0.14, WT_WZ), parent=SG_); obj('wtwb_', g_cyl(0.009, 0.009, 0.6, 6), ROPE, (-0.3, 0, 0), (0, 0, P2), WIRE_B, ink=0.002, shadow=False)
obj('wtup', g_cyl(0.004, 0.004, 1.7, 6), ROPE, (2.2, 1.0, WT_WZ + 0.04), parent=SG_, ink=0.002, shadow=False)
BELL = grp('wtbell', (2.15, 1.82, WT_WZ - 0.42), parent=SG_)
obj('wtbcord', g_cyl(0.004, 0.004, 0.12, 6), ROPE, (0, -0.06, 0), parent=BELL, ink=0)
obj('wtbody', g_cone(0.09, 0.16, 14, open_end=True), mat_toon('#c8a040', 0.35, 0.6, emit='#c8a040', emit_s=0.25), (0, -0.2, 0), parent=BELL, ink=0.004)
obj('wtclap', g_sphere(0.022, 8, 6), RUST, (0, -0.27, 0), parent=BELL, ink=0.002)
for k in range(3): obj('wtcan', g_cyl(0.035, 0.035, 0.09, 10), STEELW, (2.15 + 0.07 * (k - 1), 1.62 - 0.05 * k, WT_WZ - 0.12), (0.2 * k, 0, 0.3), SG_, ink=0.002)
# ---- Three Finger's tree stand ----
SPX, SPZ = FSLAM[0] + 0.5, FSLAM[1] + 0.35; STY = 2.6
WST = grp('wstand', parent=SG_)
obj('wstplat', g_box(1.0, 0.07, 0.9), WOODW, (SPX, STY - 0.035, SPZ), parent=WST, ink=0.005)
for dx, dz in ((-0.45, -0.4), (0.45, -0.4), (-0.45, 0.4), (0.45, 0.4)):
    obj('wstrail', g_cyl(0.02, 0.02, 0.75, 6), WOODW, (SPX + dx, STY + 0.37, SPZ + dz), parent=WST, ink=0.002)
obj('wstrr', g_box(1.0, 0.04, 0.04), WOODW, (SPX, STY + 0.72, SPZ + 0.4), parent=WST, ink=0.002)
obj('wstrr', g_box(0.04, 0.04, 0.9), WOODW, (SPX + 0.45, STY + 0.72, SPZ), parent=WST, ink=0.002)
obj('wstbr', g_cyl(0.03, 0.03, 1.5, 6), WOODW, (SPX + 0.2, STY - 0.6, SPZ - 0.1), (0.0, 0, -0.75), WST, ink=0.002)
for sx in (-1, 1): obj('wstlad', g_cyl(0.022, 0.022, STY, 6), WOODW, (FSLAM[0] + 0.25 + sx * 0.18, STY / 2, FSLAM[1] + 0.12), parent=WST, ink=0.002)
for k in range(7): obj('wstrung', g_cyl(0.016, 0.016, 0.36, 6), WOODW, (FSLAM[0] + 0.25, 0.3 + k * 0.33, FSLAM[1] + 0.12), (0, 0, P2), WST, ink=0)
# ---- the bear trap ----
WBT = grp('wbtrap', WT_BT, parent=SG_)
obj('wbtbase', g_box(0.12, 0.03, 1.0), RUST, (0, 0.015, 0), parent=WBT, ink=0.003)
obj('wbtpan', g_cyl(0.07, 0.07, 0.02, 14), RUST, (0, 0.035, 0), parent=WBT, ink=0.002)
obj('wbtchain', g_torus(0.05, 0.008, 10, 4), RUST, (0.0, 0.01, 0.6), (P2, 0, 0), WBT, ink=0)
JAWS = []
for sgn in (1, -1):
    j_ = grp('wbtjaw', (0, 0.03, 0), parent=WBT); JAWS.append((j_, sgn))
    obj('wbtarc', g_tube([(0.46 * math.cos(math.pi * i / 20), 0, sgn * 0.46 * math.sin(math.pi * i / 20)) for i in range(21)], 0.014, 6), STEELW, (0, 0, 0), parent=j_, ink=0.003)
    for k in range(9):
        a_ = math.pi * (k + 0.5) / 9; obj('wbttooth', g_cone(0.025, 0.07, 4), STEELW, (0.46 * math.cos(a_), 0.03, sgn * 0.46 * math.sin(a_)), parent=j_, ink=0)
for sx in (-1, 1): obj('wbtspring', g_box(0.36, 0.03, 0.06), RUST, (sx * 0.66, 0.02, 0), parent=WBT, ink=0.002)
# ---- the bush One-Eye hides behind ----
for k in range(7):
    obj('wbush', g_sphere(1.0, 10, 7), [mat_toon('#1f3a1e', 0.9, 0.02), mat_toon('#2a4a26', 0.9, 0.02)][k % 2], (-1.2 + 0.3 * math.cos(k * 0.9), 0.35 + 0.12 * (k % 3), 11.85 + 0.15 * math.sin(k * 1.7)), parent=SG_, ink=0.005, smooth=True).scale = (0.45, 0.38, 0.32)
# ---- fire pit + cook pot, skulls ----
PIT = (-0.85, 0.0, 4.7)
for k in range(9): a_ = k * math.tau / 9; obj('wpstone', g_sphere(0.09, 8, 6), mat_toon('#5c5a56', 0.9, 0.05), (PIT[0] + 0.42 * math.cos(a_), 0.05, PIT[2] + 0.42 * math.sin(a_)), parent=SG_, ink=0.003, smooth=True)
for k in range(3): obj('wplog', g_cyl(0.05, 0.05, 0.6, 8), WOODW, (PIT[0], 0.06, PIT[2]), (P2, k * 1.05, 0), SG_, ink=0.003)
for k in range(3): a_ = k * math.tau / 3; obj('wptri', g_cyl(0.015, 0.015, 1.3, 6), IRONM, (PIT[0] + 0.25 * math.cos(a_), 0.6, PIT[2] + 0.25 * math.sin(a_)), (0.2 * math.sin(a_), 0, -0.2 * math.cos(a_)), SG_, ink=0.002)
obj('wpot', g_cyl(0.24, 0.2, 0.3, 16), IRONM, (PIT[0], 0.62, PIT[2]), parent=SG_, ink=0.005)
obj('wpstew', g_cyl(0.22, 0.22, 0.01, 16), mat_toon('#6a2a14', 0.6, 0.1), (PIT[0], 0.76, PIT[2]), parent=SG_, ink=0)
for k in range(3): obj('wpbone', g_cyl(0.018, 0.018, 0.34, 6), BONEW, (PIT[0] + 0.07 * (k - 1), 0.86, PIT[2] + 0.04 * k), (0.4 * (k - 1), 0, 0.3), SG_, ink=0.002)
PITF = []
for k in range(4):
    g_ = grp('fx_pflame', (PIT[0] + 0.1 * math.cos(k * 1.6), 0.08, PIT[2] + 0.1 * math.sin(k * 1.6)), parent=SG_); PITF.append(g_)
    obj('fx_pflc', g_cone(0.09, 0.32, 8), FLM[k % 2], (0, 0.16, 0), parent=g_, ink=0, shadow=False)
PITL = lamp(SG_, PIT[0], 1.3, PIT[2], 140, (1.0, 0.55, 0.22), 0.4)
for k in range(5): obj('wskull', g_sphere(0.085, 10, 8), BONEW, (0.15 + k * 0.4, 2.35, 3.04), parent=SG_, ink=0.003, smooth=True).scale = (1.0, 0.95, 0.9)
for k in range(5):
    for sx in (-1, 1): obj('wsklE', g_sphere(0.02, 6, 4), DARK, (0.15 + k * 0.4 + sx * 0.03, 2.36, 3.12), parent=SG_, ink=0)
obj('wsign', g_box(0.9, 0.3, 0.03), mat_toon('#4a3420', 0.9, 0.03), (1.0, 3.0 + 0.0, 0.0), parent=SG_, ink=0)
# ---- the breakable front wall left of the door (x -1.4 .. 0.6): 8 planks; the middle five split at y 2.2 ----
PLANKS = []
for i in range(8):
    x_ = -1.275 + 0.25 * i
    if -0.95 < x_ < 0.3:
        lo = obj('swfpl', g_box(0.245, 2.2, 0.1), BRD, (x_, 1.1, 2.95), parent=SG_, ink=0.004)
        obj('swfpu', g_box(0.245, SWH - 2.2, 0.1), BRD, (x_, 2.2 + (SWH - 2.2) / 2, 2.95), parent=SG_, ink=0.004)
        PLANKS.append((lo, (x_, 1.1, 2.95), i))
    else: obj('swfpf', g_box(0.245, SWH, 0.1), BRD, (x_, SWH / 2, 2.95), parent=SG_, ink=0.004)
WPOKE = grp('wpoke', (-0.3, 1.5, 2.95), parent=SG_)
_pk_g, _ = _hatchet('wpokeh', WPOKE, mat_toon('#8a5a32', 0.85, 0.05), mat_toon('#9aa2aa', 0.3, 0.6, emit='#9aa2aa', emit_s=0.2), mat_toon('#2a1c12', 0.9, 0.02), mat_toon('#8a1018', 0.5, 0.15))
SPLN = [obj('fx_wspl', g_box(0.025, 0.12, 0.02), mat_toon('#c8a070', 0.9, 0.02), (0, 0, 0), parent=SG_, ink=0, shadow=False) for _ in range(10)]
# the bar that locks the door (inside), the dropped hatchet
WBAR = obj('wdbar', g_box(1.25, 0.08, 0.06), WOODW, (1.1, 1.0, 2.82), parent=SG_, ink=0.003)
for x_ in (0.45, 1.75): obj('wdbrk', g_box(0.06, 0.12, 0.08), IRONM, (x_, 1.0, 2.86), parent=SG_, ink=0.002)
WDROP = grp('wdroph', parent=SG_)
_hatchet('wdh', WDROP, mat_toon('#8a5a32', 0.85, 0.05), mat_toon('#9aa2aa', 0.3, 0.6, emit='#9aa2aa', emit_s=0.2), mat_toon('#2a1c12', 0.9, 0.02), mat_toon('#8a1018', 0.5, 0.15))
# flying arrows (up to 3 at once)
def _arrow(name, par):
    g = grp(name, parent=par)
    obj(name + 's', g_cyl(0.007, 0.007, 0.7, 6), mat_toon('#9a7a4a', 0.9, 0.02), (0, 0, -0.35), (P2, 0, 0), g, ink=0.002)
    obj(name + 'h', g_cone(0.018, 0.06, 6), STEELW, (0, 0, 0.02), (P2, 0, 0), g, ink=0.002)
    for k in range(3): obj(name + 'f', g_box(0.002, 0.03, 0.1), mat_toon('#d8d0c0', 0.9, 0.02), (0.012 * math.cos(k * 2.1), 0.012 * math.sin(k * 2.1), -0.64), (0, 0, k * 2.1), g, ink=0)
    return g
FLYA = [_arrow(f'fx_arw{k}', SG_) for k in range(3)]
from mathutils import Matrix as _WM
_WPQ = _WM(((0, 0, 1), (-1, 0, 0), (0, -1, 0))).to_quaternion()
def _shw(g, on):
    for c_ in [g] + list(g.children_recursive): c_.hide_render = not on
def _qdir(d):
    return Vector((0, 0, 1)).rotation_difference(Vector(d).normalized())
_anim_wt0 = ANIM['shack']
def anim_wt(f):
    _anim_wt0(f); t = f / 30.0
    for k, g_ in enumerate(PITF):
        g_.scale = (1 + 0.15 * math.sin(t * 13 + k), 1 + 0.25 * math.sin(t * 17 + k * 2), 1 + 0.15 * math.sin(t * 11 + k)); g_.rotation_euler = (0.1 * math.sin(t * 7 + k), k, 0.1 * math.sin(t * 9 + k))
    PITL.data.energy = 140 * (0.85 + 0.15 * math.sin(t * 11) * math.sin(t * 4.3))
    w_ = FXS.get('wire', -1.0)
    WIRE.hide_render = w_ >= 0
    for g_, s_ in ((WIRE_A, 1), (WIRE_B, -1)):
        _shw(g_, w_ >= 0)
        if w_ >= 0: g_.rotation_euler = (0, 0, -s_ * (1.35 * min(1.0, w_ / 0.4) + 0.08 * math.sin(w_ * 9) * math.exp(-w_ * 2)))
    b_ = FXS.get('bell', -1.0)
    BELL.rotation_euler = (0.7 * math.sin(b_ * 14) * math.exp(-b_ * 0.9) if b_ >= 0 else 0.0, 0, 0.25 * math.sin(b_ * 11) * math.exp(-b_ * 0.9) if b_ >= 0 else 0.0)
    c_ = FXS.get('trap', 0.0)
    for j_, sgn in JAWS: j_.rotation_euler = (-sgn * P2 * c_, 0, 0)
    WBAR.location = (1.1 + 0.9 * (1 - FXS.get('bar', 0.0)), 1.0, 2.82)
    pk = FXS.get('poke', 0.0); _shw(WPOKE, pk > 0.01)
    for c_ in WPOKE.children_recursive:
        if c_.name.endswith(('_hdl', '_wrap', '_bld')): c_.hide_render = True
    WPOKE.location = (-0.68, 1.5, 3.25 - 0.37 * pk); WPOKE.rotation_mode = 'QUATERNION'; WPOKE.rotation_quaternion = _WPQ
    wb = FXS.get('wbreak', -1.0)
    for lo, p0, i in PLANKS:
        if wb < 0: lo.location = p0; lo.rotation_euler = (0, 0, 0); continue
        rr = _wr.Random(40 + i); tt = min(wb, 0.55); vx = (p0[0] + 0.35) * 2.2 + rr.uniform(-0.4, 0.4); vz = -rr.uniform(2.2, 3.4); vy = rr.uniform(0.6, 1.6)
        y_ = max(0.06, p0[1] + vy * tt - 4.9 * tt * tt)
        lo.location = (p0[0] + vx * tt, y_ if wb < 0.55 else 0.06, p0[2] + vz * tt)
        u_ = min(1.0, wb / 0.55); lo.rotation_euler = (lerp_(0, -P2, u_) * (1 if i % 2 else 0.9), rr.uniform(-0.5, 0.5) * u_, rr.uniform(-1.2, 1.2) * u_)
    sp_ = FXS.get('splint')
    for k, o_ in enumerate(SPLN):
        if not sp_: o_.hide_render = True; continue
        rr = _wr.Random(90 + k); tt = sp_['t']; o_.hide_render = tt > 0.8
        o_.location = (sp_['pos'][0] + rr.uniform(-1, 1) * 1.6 * tt, max(0.02, sp_['pos'][1] + rr.uniform(0.2, 1.6) * tt - 4.9 * tt * tt), sp_['pos'][2] - rr.uniform(0.8, 2.4) * tt)
        o_.rotation_euler = (tt * rr.uniform(-12, 12), tt * rr.uniform(-12, 12), 0)
    dh = FXS.get('droph'); _shw(WDROP, bool(dh))
    if dh: WDROP.location = tuple(dh['pos']); WDROP.rotation_euler = tuple(math.radians(x) for x in dh['rot'])
    ars = FXS.get('arrows') or []
    for k, g_ in enumerate(FLYA):
        on = k < len(ars); _shw(g_, on)
        if on: g_.location = tuple(ars[k][0]); g_.rotation_mode = 'QUATERNION'; g_.rotation_quaternion = _qdir(ars[k][1])
ANIM['shack'] = anim_wt
