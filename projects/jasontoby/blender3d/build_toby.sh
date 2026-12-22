#!/bin/bash
# scene3d.py = scene.py (sets/camera, up to part 6) + boat.py + char3d + rigs (jason, rake, toby) + shack.py + forest.py + drive_toby_* + the part-6 driver with the 3D apply().
cd "$(dirname "$0")/.." && python3 - <<'PY'
s=open('scene.py').read(); i=s.index('# Blender stage, part 6'); drv=s[i:]
old=drv[drv.index("    used = set()\n    for i, a in enumerate(st['actors']):"):drv.index("    for j in range(len(st['actors']), len(CARDS)): show(CARDS[j], False)\n")]
drv=drv.replace(old,"    used = set(); place_chars3d(f, st, C)\n").replace("    for j in range(len(st['actors']), len(CARDS)): show(CARDS[j], False)\n","    for o_ in CARDS: show(o_, False)\n")
drv=drv.replace("    for k_, g_ in SETS.items(): show(g_, g_ == SETS[setname])","    for k_, g_ in SETS.items():\n        on_ = g_ == SETS[setname]\n        if on_ or SHOWN_.get(g_.name, True): show(g_, on_); SHOWN_[g_.name] = on_").replace("IMG_CACHE = {}\n","IMG_CACHE = {}\nSHOWN_ = {}\n",1)
drv=drv.replace('t0 = time.time(); n = 0\n','t0 = time.time(); n = 0\nif COLL_PASS: collide_pass(); FR = []\n')
parts=[s[:i], open('blender/boat.py').read(), open('../../blender/char3d.py').read()]+[open('blender/'+f).read() for f in ('dog.py','shy.py','jason.py','blood.py','rake.py','toby.py','shack.py','forest.py')]
parts+=[open('blender3d/drive_toby_head.py').read(), open('blender3d/drive_toby_rigs.py').read(), drv]
open('scene3d.py','w').write('\n'.join(parts))
PY
