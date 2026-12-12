#!/bin/bash
# Rebuild sets_harvey.py (helpers + dog + set bodies + haze tail), scene.py and scene3d.py.
cd "$(dirname "$0")"
{ echo "# Harvey sets (passed to blender/build.py with --sets)."; echo "# Set X offsets: room 0, street 120, office 240, yard 360."; tail -n +3 blender/helpers.py; cat blender/dog.py; cat blender/sets_body.py; cat blender/haze_tail.py; } > blender/sets_harvey.py
cd ../.. && python3 blender/build.py projects/harvey/scene.py --sets projects/harvey/blender/sets_harvey.py && bash projects/harvey/blender3d/build.sh
