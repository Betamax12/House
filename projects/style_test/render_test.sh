#!/bin/bash
cd "$(dirname "$0")"
r(){ xvfb-run -a -s "-screen 0 1920x1080x24" blender -b -P blender3d/test_run.py -- --demo --chars data3d/chars --out clip --scale 0.5 --samples 8 --frames $1 > clip_$2.log 2>&1; }
r 0-89 a & r 90-179 b & wait
ffmpeg -v error -y -framerate 30 -i clip/f%04d.jpg -c:v libx264 -crf 18 -pix_fmt yuv420p style_test.mp4 && echo DONE
