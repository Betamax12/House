#!/bin/bash
# Rebuild scene3d.py = scene.py (sets/camera) + blender/char3d.py + blender3d/drive3d.py + the driver with the 3D apply().
cd "$(dirname "$0")/.." && python3 - <<'PY'
s=open('scene.py').read(); i=s.index('# Blender stage, part 6'); drv=s[i:]
old=drv[drv.index("    used = set()\n    for i, a in enumerate(st['actors']):"):drv.index("    for j in range(len(st['actors']), len(CARDS)): show(CARDS[j], False)\n")]
drv=drv.replace(old,"    used = set(); place_chars3d(f, st, C)\n").replace("    for j in range(len(st['actors']), len(CARDS)): show(CARDS[j], False)\n","    for o_ in CARDS: show(o_, False)\n")
drv=drv.replace('t0 = time.time(); n = 0\n','t0 = time.time(); n = 0\nif COLL_PASS: collide_pass(); FR = []\n')
drv=drv.replace("def render_to(p): S.render.filepath = p; bpy.ops.render.render(write_still=True)", """GRADE = {'g': None}
def _sepia(p, amt):
    import numpy as np
    I = bpy.data.images.load(p); n = I.size[0] * I.size[1] * 4; a = np.empty(n, np.float32); I.pixels.foreach_get(a); a = a.reshape(-1, 4)
    r, g, b = a[:, 0].copy(), a[:, 1].copy(), a[:, 2].copy(); y = 0.3 * r + 0.59 * g + 0.11 * b
    sr, sg, sb = np.clip(y * 1.12 + 0.04, 0, 1), np.clip(y * 0.93 + 0.02, 0, 1), np.clip(y * 0.68, 0, 1)
    W_, H_ = I.size; yy, xx = np.mgrid[0:H_, 0:W_]; v = 1 - 0.45 * (((xx / W_ - 0.5) ** 2 + (yy / H_ - 0.5) ** 2) * 2.2).ravel()
    a[:, 0] = (r * (1 - amt) + sr * amt) * (1 - amt + amt * v); a[:, 1] = (g * (1 - amt) + sg * amt) * (1 - amt + amt * v); a[:, 2] = (b * (1 - amt) + sb * amt) * (1 - amt + amt * v)
    I.pixels.foreach_set(a.ravel()); I.save_render(p, scene=S); bpy.data.images.remove(I)
def render_to(p):
    S.render.filepath = p; bpy.ops.render.render(write_still=True)
    if GRADE['g']: _sepia(p, GRADE['g'])""")
drv=drv.replace("    used = set(); place_chars3d(f, st, C)\n", "    used = set(); GRADE['g'] = st.get('grade'); place_chars3d(f, st, C)\n")
drv=drv.replace("GRADE['g'] = st.get('grade'); place_chars3d(f, st, C)\n", "GRADE['g'] = st.get('grade'); place_chars3d(f, st, C)\n")
open('scene3d.py','w').write(s[:i]+open('../../blender/char3d.py').read()+'\n'+open('blender/dog.py').read()+'\n'+open('blender/shy.py').read()+'\n'+open('blender/jason.py').read()+'\n'+open('blender/jeff.py').read()+'\n'+open('blender/halves.py').read()+'\n'+open('blender/siren.py').read()+'\n'+open('blender/blood.py').read()+'\n'+open('blender3d/drive3d.py').read()+'\n'+drv)
PY
