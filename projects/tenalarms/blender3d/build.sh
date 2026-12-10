#!/bin/bash
# Rebuild scene3d.py = scene.py (sets/camera) + blender/char3d.py + blender3d/drive3d.py + the driver with the 3D apply().
cd "$(dirname "$0")/.." && python3 - <<'PY'
s=open('scene.py').read(); i=s.index('# Blender stage, part 6'); drv=s[i:]
old=drv[drv.index("    used = set()\n    for i, a in enumerate(st['actors']):"):drv.index("    for j in range(len(st['actors']), len(CARDS)): show(CARDS[j], False)\n")]
drv=drv.replace(old,"    used = set(); place_chars3d(f, st, C)\n").replace("    for j in range(len(st['actors']), len(CARDS)): show(CARDS[j], False)\n","    for o_ in CARDS: show(o_, False)\n")
drv=drv.replace('t0 = time.time(); n = 0\n','t0 = time.time(); n = 0\nif COLL_PASS: collide_pass(); FR = []\n')
open('scene3d.py','w').write(s[:i]+open('../../blender/char3d.py').read()+'\n'+open('blender3d/drive3d.py').read()+'\n'+drv)
PY
