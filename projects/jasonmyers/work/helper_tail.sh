#!/bin/bash
# extra worker on the idle core: renders the tail of each unfinished range (the main workers skip frames that exist)
cd "$(dirname "$0")/.."
r() { xvfb-run -a -s "-screen 0 1920x1080x24" blender -b -P scene3d.py -- --data data --chars data3d/chars --out "$1" --aspect 9:16 --scale 0.75 --engine EEVEE --samples 12 --frames "$2" --resume > "logs/helper_$1.log" 2>&1; }
r frames_c 2120-2180; r frames_b 1394-1453; r frames_a 667-726
echo HELPERDONE >> logs/helper.txt
