#!/bin/bash
# Rebuild sets_sj.py (helpers + tentacles + set bodies + haze tail), scene.py and scene3d.py.
cd "$(dirname "$0")"
{ echo "# Slender vs Jeff sets (passed to blender/build.py with --sets)."; echo "# Set X offsets: stage 0, house 120."; tail -n +3 blender/helpers.py; cat blender/tents.py; cat blender/sets_body.py; cat blender/haze_tail.py; } > blender/sets_sj.py
cd ../.. && python3 blender/build.py projects/slenderjeff/scene.py --sets projects/slenderjeff/blender/sets_sj.py && bash projects/slenderjeff/blender3d/build.sh
