#!/bin/bash
# Final EEVEE render (scale 0.75 -> upscaled to 1080x1920) in four resumable workers.
cd "$(dirname "$0")"; mkdir -p logs
run() { xvfb-run -a -s "-screen 0 1920x1080x24" blender -b -P scene3d.py -- --data data --chars data3d/chars --out "$1" --aspect 9:16 --scale 0.75 --engine EEVEE --samples 12 --frames "$2" --resume > "logs/$1.log" 2>&1; }
run frames_a 0-559 & run frames_b 560-1119 & run frames_c 1120-1679 & run frames_d 1680-2239 & wait
echo ALLDONE >> logs/status.txt
