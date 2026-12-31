# ================================================================== THE WOODS ALONG THE TRAIL (added to the 'shack' set) ==================================================================
# The fight happens on the trail ~9.5 m from the burning shack's door: Jason at (0.95, 0, 9.5). Pines close in on both sides of the trail,
# with a clearing around the fight; the pine Toby hides behind (2.35, 15.0) and the pine he is slammed into (beside the trail, west of Jason).
import random as _fr
FR_ = _fr.Random(66)
FJF = (0.95, 9.5)
FSLAM = (-1.9, 7.4)            # Wrong Turn: the pine with Three Finger's tree stand
FHIDE = (2.75, 8.5)            # the pine Saw-Tooth hides behind
FKEEP = [(FJF, 3.4), (FSLAM, 1.6), (FHIDE, 1.2), ((0.9, 13.2), 2.2), ((-1.3, 11.2), 1.3), ((-0.9, 5.6), 1.7), ((0.9, 17.0), 1.8), ((0.9, 21.0), 1.8), ((-0.8, 4.6), 1.2)]
FPIN = [mat_toon('#16301f', 0.9, 0.02), mat_toon('#11281a', 0.9, 0.02), mat_toon('#1b3824', 0.9, 0.02)]
FBARK = mat_toon('#2e1f14', 0.9, 0.03); FBARKl = mat_toon('#3d2a1b', 0.9, 0.03)
def _fpine(x_, z_, h_, m, low=0.38, name='fpine'):
    T_ = grp(name, (x_, 0, z_), parent=SG_); r0 = 0.3 * h_
    obj(name + 'tr', g_cyl(0.08 + 0.018 * h_, 0.12 + 0.022 * h_, low * h_ + 0.4, 8), FBARK, (0, (low * h_ + 0.4) / 2, 0), parent=T_, ink=0.004)
    for j in range(4): obj(name + 'cn', g_cone(r0 * (1 - j * 0.2), h_ * 0.34, 9), m, (0, low * h_ + j * h_ * 0.16 + h_ * 0.17, 0), parent=T_, ink=0.006)
    return T_
def _ok(x_, z_, r_):
    if abs(x_ - 0.9) < 1.5 + r_ and z_ > 2.0: return False          # the trail
    if z_ < 4.5 and abs(x_) < 5.5: return False                       # the shack clearing
    return all(math.hypot(x_ - p[0], z_ - p[1]) > d + r_ for p, d in FKEEP)
n_ = 0
for k in range(900):
    if n_ >= 95: break
    x_ = FR_.uniform(-11, 13); z_ = FR_.uniform(4.0, 30.0); h_ = FR_.uniform(6.5, 10.5)
    if not _ok(x_, z_, 0.4): continue
    _fpine(x_, z_, h_, FPIN[k % 3]); n_ += 1
# the two story pines: tall bare trunks so the action reads (canopy starts high)
for nm_, (x_, z_), r_ in (('ftslam', FSLAM, 0.2), ('fthide', FHIDE, 0.25)):
    T_ = grp(nm_, (x_, 0, z_), parent=SG_)
    obj(nm_ + 'tr', g_cyl(r_ * 0.8, r_, 4.6, 12), FBARK, (0, 2.3, 0), parent=T_, ink=0.006, smooth=True)
    for j in range(5): obj(nm_ + 'bk', g_box(0.03, 0.5, 0.012), FBARKl, (r_ * 0.95 * math.cos(j * 1.3), 0.6 + j * 0.62, r_ * 0.95 * math.sin(j * 1.3)), (0, -j * 1.3, 0), T_, ink=0)
    c0_ = 6.4 if nm_ == 'ftslam' else 4.4
    if nm_ == 'ftslam': obj(nm_ + 'tr2', g_cyl(r_ * 0.6, r_ * 0.8, 2.4, 12), FBARK, (0, 5.6, 0), parent=T_, ink=0.006, smooth=True)
    for j in range(3): obj(nm_ + 'cn', g_cone(2.2 - 0.45 * j, 2.6, 10), FPIN[j % 3], (0, c0_ + j * 1.3, 0), parent=T_, ink=0.006)
    for j in range(3): obj(nm_ + 'rt', _ell(1.0, (0.08, 0.05, 0.38)), FBARK, (0.3 * math.cos(j * 2.1), 0.03, 0.3 * math.sin(j * 2.1)), (0, -j * 2.1 + P2, 0), T_, ink=0.003, smooth=True)
# the trail continues into the woods; leaves, roots, ferns, rocks, a fallen log
obj('fpath2', g_plane(1.5, 16.0), mat_tex('mud', rep=(1, 7)), (0.95, 0.004, 23.0), (-P2, 0, -0.03), SG_, ink=0)
LEAF = [mat_toon(c, 0.9, 0.02) for c in ('#6a4a22', '#7a3a1a', '#4a3a1c', '#8a5a26')]
for k in range(260):
    x_ = FR_.uniform(-6, 8); z_ = FR_.uniform(3.5, 22)
    obj('fleaf', _ell(1.0, (0.045, 0.004, 0.028)), LEAF[k % 4], (x_, 0.006, z_), (0, FR_.uniform(0, 6.28), 0), SG_, ink=0, shadow=False)
FERN = mat_toon('#2a4a26', 0.9, 0.02); FERNd = mat_toon('#1f3a1e', 0.9, 0.02)
for k in range(70):
    x_ = FR_.uniform(-8, 10); z_ = FR_.uniform(4.5, 24)
    if not _ok(x_, z_, 0.1) and abs(x_ - 0.9) < 1.8: continue
    if any(math.hypot(x_ - p[0], z_ - p[1]) < d for p, d in FKEEP[:2]): continue
    g_ = grp('ffern', (x_, 0, z_), parent=SG_)
    for j in range(6): obj('ffl', _ell(1.0, (0.05, 0.012, 0.32)), FERN if j % 2 else FERNd, (0.14 * math.sin(j * 1.05), 0.12, 0.14 * math.cos(j * 1.05)), (0.5, j * 1.05, 0), g_, ink=0.002, smooth=True)
for k in range(22):
    x_ = FR_.uniform(-7, 9); z_ = FR_.uniform(4.5, 24)
    if abs(x_ - 0.9) < 1.2 or any(math.hypot(x_ - p[0], z_ - p[1]) < d * 0.8 for p, d in FKEEP[:2]): continue
    r_ = FR_.uniform(0.12, 0.35); obj('frock', g_sphere(1.0, 10, 7), mat_toon(['#5c5a56', '#6c6862', '#4c4a48'][k % 3], 0.9, 0.05), (x_, r_ * 0.3 - 0.04, z_), parent=SG_, ink=0.004, smooth=True).scale = (r_ * 1.3, r_ * 0.7, r_)
obj('flog', g_cyl(0.18, 0.2, 3.2, 12), FBARK, (4.2, 0.17, 12.5), (0, 0.6, P2), SG_, ink=0.006, smooth=True)
for k in range(8): obj('fmush', g_cone(0.05, 0.04, 8), mat_toon('#c8b89a', 0.8, 0.05), (4.2 + 0.25 * k * math.cos(0.6) - 0.9, 0.38, 12.5 - 0.25 * k * math.sin(0.6) + 0.5), parent=SG_, ink=0.002)
# light in the woods: cold moon fill from above the trail + the orange glow of the burning shack reaching down it
FMOON = [lamp(SG_, 3.0, 6.5, 11.0, 900, (0.55, 0.66, 1.0), 4.0), lamp(SG_, -2.5, 5.5, 13.0, 600, (0.55, 0.66, 1.0), 4.0), lamp(SG_, 1.0, 4.5, 16.0, 500, (0.6, 0.7, 1.0), 3.0)]
FGLOW = [lamp(SG_, 0.9, 2.2, 5.0, 900, (1.0, 0.5, 0.2), 2.0), lamp(SG_, 0.6, 1.8, 7.5, 380, (1.0, 0.55, 0.22), 1.5)]
_anim_shack0 = ANIM['shack']
def anim_shack_woods(f):
    _anim_shack0(f); t = f / 30.0; fire = FXS.get('fire', 0.0)
    for k, l_ in enumerate(FGLOW): l_.data.energy = (900, 380)[k] * fire * (0.8 + 0.2 * math.sin(t * (9 + 4 * k)) * math.sin(t * 3.3 + k))
ANIM['shack'] = anim_shack_woods
