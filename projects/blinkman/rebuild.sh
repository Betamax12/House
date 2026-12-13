#!/bin/bash
# Rebuild sets_blink.py (helpers + Bob + set bodies + haze tail), scene.py and scene3d.py.
cd "$(dirname "$0")"
{ echo "# Blink Man sets (passed to blender/build.py with --sets)."; echo "# Set X offsets: stage 0, house 120."; tail -n +3 blender/helpers.py; cat blender/bob.py; cat blender/sets_body.py; cat blender/haze_tail.py; } > blender/sets_blink.py
cd ../.. && python3 blender/build.py projects/blinkman/scene.py --sets projects/blinkman/blender/sets_blink.py && bash projects/blinkman/blender3d/build.sh
