#!/bin/bash
# Rebuild sets_side.py (helpers + set bodies + haze tail), scene.py and scene3d.py.
cd "$(dirname "$0")"
{ echo "# Side Door sets (passed to blender/build.py with --sets)."; echo "# Set X offsets: lobby 0, club 120."; tail -n +3 blender/helpers.py; cat blender/sets_body.py; cat blender/haze_tail.py; } > blender/sets_side.py
cd ../.. && python3 blender/build.py projects/sidedoor/scene.py --sets projects/sidedoor/blender/sets_side.py && bash projects/sidedoor/blender3d/build.sh
