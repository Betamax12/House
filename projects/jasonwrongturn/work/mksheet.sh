#!/bin/bash
# Build + render the Jason vs Ticci Toby design sheet
cd /home/user/House/projects/jasonwrongturn && python3 - <<'P'
s=open('scene.py').read(); i=s.index('# Blender stage, part 6')
parts=[s[:i], open('../../blender/char3d.py').read()]+[open('blender/'+f).read() for f in ('dog.py','shy.py','jason.py','blood.py','toby.py','brothers.py')]
parts+=[open('blender3d/drive_rake_rigs.py').read(), open('blender3d/sheet_drv_wt.py').read()]
open('work/sheet_run.py','w').write('\n'.join(parts))
P
mkdir -p work/sheet; rm -f work/sheet/*; xvfb-run -a -s "-screen 0 1920x1080x24" blender -b -P work/sheet_run.py -- --data data --chars data3d/chars --out work/sheet --engine EEVEE --samples 16 > work/sheet.log 2>&1; grep -A12 Traceback work/sheet.log | head -24; ls work/sheet
