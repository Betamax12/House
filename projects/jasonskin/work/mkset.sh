#!/bin/bash
cd /home/user/House/projects/jasonskin && python3 - <<'P'
s=open('scene.py').read(); i=s.index('# Blender stage, part 6')
parts=[s[:i], open('blender/boat.py').read(), open('../../blender/char3d.py').read()]+[open('blender/'+f).read() for f in ('dog.py','shy.py','jason.py','jeff.py','blood.py','skin.py')]+[open('work/settest_drv.py').read()]
open('work/set_run.py','w').write('\n'.join(parts))
P
rm -f work/settest/*; xvfb-run -a -s "-screen 0 1920x1080x24" blender -b -P work/set_run.py -- --data data --chars data3d/chars --out work/settest --engine EEVEE --samples 16 > work/settest.log 2>&1; grep -A12 Traceback work/settest.log | head -24; tail -2 work/settest.log
