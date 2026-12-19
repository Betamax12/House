#!/bin/bash
# Build + render the Jason vs Skinwalker design sheet
cd /home/user/House/projects/jasonskin && python3 - <<'P'
s=open('scene.py').read(); i=s.index('# Blender stage, part 6')
parts=[s[:i], open('../../blender/char3d.py').read()]+[open('blender/'+f).read() for f in ('dog.py','shy.py','jason.py','jeff.py','blood.py','skin.py')]+[open('blender3d/sheet_drv_skin.py').read()]
open('work/sheet_run.py','w').write('\n'.join(parts))
P
rm -f work/sheet/*; xvfb-run -a -s "-screen 0 1920x1080x24" blender -b -P work/sheet_run.py -- --data data --chars data3d/chars --out work/sheet --engine EEVEE --samples 16 > work/sheet.log 2>&1; grep -A12 Traceback work/sheet.log | head -24
