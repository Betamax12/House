#!/bin/bash
# Proxy render (scale 0.25, 4 samples) in four workers -> Claude/proxy.mp4 (with voice) for qa_motion.
cd "$(dirname "$0")"; mkdir -p logs
run() { xvfb-run -a -s "-screen 0 1920x1080x24" blender -b -P scene3d.py -- --data data --chars data3d/chars --out "$1" --aspect 9:16 --scale 0.25 --engine EEVEE --samples 4 --frames "$2" > "logs/$1.log" 2>&1; }
rm -rf proxy_a proxy_b proxy_c proxy_d
run proxy_a 0-577 & run proxy_b 578-1155 & run proxy_c 1156-1733 & run proxy_d 1734-2309 & wait
rm -rf proxy_all && mkdir proxy_all
for d in proxy_a proxy_b proxy_c proxy_d; do for f in "$d"/f*.jpg; do ln -sf "../$f" "proxy_all/$(basename "$f")"; done; done
ffmpeg -v error -y -framerate 30 -i proxy_all/f%04d.jpg -i work/voice_tight.wav -vf "scale=360:640" -c:v libx264 -crf 24 -c:a aac -shortest Claude/proxy.mp4 && echo PROXYDONE
