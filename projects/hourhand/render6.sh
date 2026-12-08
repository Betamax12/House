#!/bin/bash
# Final 1080x1920 EEVEE render in two resumable workers (separate out dirs: dissolves use temp files per dir).
cd "$(dirname "$0")"
run() { xvfb-run -a -s "-screen 0 1920x1080x24" blender -b -P scene3d.py -- --data data --chars data3d/chars --out "$1" --aspect 9:16 --scale 0.75 --engine EEVEE --samples 12 --frames "$2" --resume > "logs/$1.log" 2>&1; }
run frames6a 0-1247 & run frames6b 1248-2495 & wait
echo ALLDONE >> logs/status.txt
