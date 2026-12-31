#!/bin/bash
# scene3d.py = scene.py (sets/camera, up to part 6) + char3d + rigs (jason, toby hatchet, chara base, myers cast) + the Haddonfield street / underwater sets + drive_toby_head (place_chars3d) + drive_ch_rigs + the part-6 driver.
cd "$(dirname "$0")/.." && python3 - <<'PY'
s=open('scene.py').read(); i=s.index('# Blender stage, part 6'); drv=s[i:]
old=drv[drv.index("    used = set()\n    for i, a in enumerate(st['actors']):"):drv.index("    for j in range(len(st['actors']), len(CARDS)): show(CARDS[j], False)\n")]
drv=drv.replace(old,"    used = set(); place_chars3d(f, st, C)\n").replace("    for j in range(len(st['actors']), len(CARDS)): show(CARDS[j], False)\n","    for o_ in CARDS: show(o_, False)\n")
drv=drv.replace("    for k_, g_ in SETS.items(): show(g_, g_ == SETS[setname])","    for k_, g_ in SETS.items():\n        on_ = g_ == SETS[setname]\n        if on_ or SHOWN_.get(g_.name, True): show(g_, on_); SHOWN_[g_.name] = on_").replace("IMG_CACHE = {}\n","IMG_CACHE = {}\nSHOWN_ = {}\n",1)
drv=drv.replace('t0 = time.time(); n = 0\n','t0 = time.time(); n = 0\nif COLL_PASS: collide_pass(); FR = []\n')
head=open('blender3d/drive_toby_head.py').read().replace('if who in ("jason", "tf", "st", "oe"): RIGQ.append(a); continue','if who in ("jason", "mm", "kg", "kp", "kw", "ks", "kh"): RIGQ.append(a); continue')
assert '"kh")' in head
parts=[s[:i], open('../../blender/char3d.py').read()]+[open('blender/'+f).read() for f in ('dog.py','shy.py','jason.py','blood.py','toby.py','chara.py','myers.py','haddon.py')]
parts+=[head, open('blender3d/drive_my_rigs.py').read(), drv]
open('scene3d.py','w').write('\n'.join(parts))
PY
