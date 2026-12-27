#!/bin/bash
# re-render the contact-fix stretch (1128-2440) into the proxy dirs, then rebuild proxy.mp4
cd "$(dirname "$0")/.."
run() { xvfb-run -a -s "-screen 0 1920x1080x24" blender -b -P scene3d.py -- --data data --chars data3d/chars --out "$1" --aspect 9:16 --scale 0.25 --engine EEVEE --samples 4 --frames "$2" --resume > "logs/re_$3.log" 2>&1; }
run proxy_b 1128-1453 b & run proxy_c 1454-1780 c1 & run proxy_c 1781-2180 c2 & run proxy_d 2181-2440 d & wait
rm -rf proxy_all && mkdir proxy_all
for d in proxy_a proxy_b proxy_c proxy_d; do for f in "$d"/f*.jpg; do ln -sf "../$f" "proxy_all/$(basename "$f")"; done; done
ffmpeg -v error -y -framerate 30 -i proxy_all/f%04d.jpg -i work/voice_tight.wav -vf "scale=360:640" -c:v libx264 -crf 24 -c:a aac -shortest Claude/proxy.mp4 && echo PROXYDONE
