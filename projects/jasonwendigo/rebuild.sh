#!/bin/bash
# Rebuild sets_jw.py (helpers + tentacles + stage/reel + cabin + world + haze tail), scene.py and scene3d.py.
cd "$(dirname "$0")"
{ echo "# Jason vs the Wendigo sets (passed to blender/build.py with --sets)."; echo "# Set X offsets: reel -120, stage 0, cabin ('house') 120."; tail -n +3 blender/helpers.py; cat blender/tents.py; cat blender/_pre.py blender/cabin.py blender/_post.py; cat blender/haze_tail.py; } > blender/sets_jw.py
cd ../.. && python3 blender/build.py projects/jasonwendigo/scene.py --sets projects/jasonwendigo/blender/sets_jw.py && bash projects/jasonwendigo/blender3d/build.sh
