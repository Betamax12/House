#!/bin/bash
cd "$(dirname "$0")"; mkdir -p frames logs
run(){ xvfb-run -a -s "-screen 0 1920x1080x24" blender -b steve_demo.blend -o //frames/f#### -F PNG -s $1 -e $2 -a > logs/r$1.log 2>&1; }
run 0 239 & run 240 479 & wait; echo DONE
