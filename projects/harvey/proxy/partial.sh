#!/bin/bash
cd "$(dirname "$0")/.."
xvfb-run -a -s "-screen 0 1920x1080x24" blender -b -P scene3d.py -- --data data --chars data3d/chars --out proxy/coll --aspect 9:16 --scale 0.25 --engine WORKBENCH --frames 0-2389 --collide-pass 1 > logs/collide.log 2>&1
for r in 155-345 406-557 620-725 820-1203 1908-2262; do a=${r%-*}; b=${r#*-}; for f in $(seq $a $b); do p=$(printf "f%04d.jpg" $f); rm -f proxy/pa/$p proxy/pb/$p; done; done
run() { xvfb-run -a -s "-screen 0 1920x1080x24" blender -b -P scene3d.py -- --data data --chars data3d/chars --out "proxy/$1" --aspect 9:16 --scale 0.25 --engine EEVEE --samples 4 --frames "$2" --resume > "proxy/$1.log" 2>&1; }
run pa 0-1195 & run pb 1196-2389 & wait
rm -rf proxy/all; mkdir -p proxy/all; for d in proxy/pa proxy/pb; do for f in $d/f*.jpg; do ln -sf "../../$f" proxy/all/$(basename $f); done; done
ffmpeg -v error -y -framerate 30 -i proxy/all/f%04d.jpg -i audio/mix.wav -vf "scale=270:480" -c:v libx264 -crf 23 -c:a aac -shortest proxy/preview.mp4
echo FINISHED
