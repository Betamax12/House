#!/bin/bash
# Final 1080x1920 EEVEE render in two resumable workers (run on the user's PC via RENDER.bat; the cloud is for stills/previews).
cd "$(dirname "$0")"; mkdir -p logs
xvfb-run -a -s "-screen 0 1920x1080x24" blender -b -P scene3d.py -- --data data --chars data3d/chars --out proxy/coll --aspect 9:16 --scale 0.25 --engine WORKBENCH --frames 0-1916 --collide-pass 1 > logs/collide.log 2>&1
run() { xvfb-run -a -s "-screen 0 1920x1080x24" blender -b -P scene3d.py -- --data data --chars data3d/chars --out "$1" --aspect 9:16 --scale 0.75 --engine EEVEE --samples 12 --frames "$2" --resume > "logs/$1.log" 2>&1; }
run frames_a 0-958 & run frames_b 959-1916 & wait
echo ALLDONE >> logs/status.txt
