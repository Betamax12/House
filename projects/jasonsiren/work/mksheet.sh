cd /home/user/House/projects/jasonjeff && python3 - <<'P'
s=open('scene.py').read(); i=s.index('# Blender stage, part 6')
P='/home/user/House/projects/'
parts=[s[:i], open('../../blender/char3d.py').read()]+[open(P+'jasonjeff/blender/'+f).read() for f in ('dog.py','shy.py','jason.py','jeff.py','blood.py')]+[open(P+'jasonsiren/blender/siren.py').read(), open(P+'jasonsiren/blender3d/sheet_drv_siren.py').read()]
open(P+'jasonsiren/work/sheet_run.py','w').write('\n'.join(parts))
P
cd ../jasonsiren; rm -f work/sheet/*; xvfb-run -a -s "-screen 0 1920x1080x24" blender -b -P work/sheet_run.py -- --data ../jasonjeff/data --chars ../jasonjeff/data3d/chars --out work/sheet --engine EEVEE --samples 16 > work/sheet.log 2>&1; grep -A10 Traceback work/sheet.log | head -20
python3 - <<'P'
from PIL import Image
a=Image.open('work/sheet/f0000.jpg').resize((540,960)); ims=[Image.open(f'work/sheet/f000{i}.jpg').resize((270,480)) for i in (1,2,3,4)]
S=Image.new('RGB',(1080,960)); S.paste(a,(0,0))
for k,im in enumerate(ims): S.paste(im,(540+(k%2)*270,(k//2)*480))
S.save('work/sheet_check.jpg',quality=88)
P
