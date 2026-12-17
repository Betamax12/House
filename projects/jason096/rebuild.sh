#!/bin/bash
# Rebuild sets_j96.py (helpers + tentacles + stage/reel + shower block ('house') + camp + world + haze tail), scene.py and scene3d.py.
cd "$(dirname "$0")"
{ echo "# Jason vs SCP-096 sets (passed to blender/build.py with --sets)."; echo "# Set X offsets: reel -120, stage 0, shower block ('house') 120, camp 240."; tail -n +3 blender/helpers.py; cat blender/tents.py; cat blender/_pre.py blender/shower.py blender/camp.py blender/_post.py; cat blender/haze_tail.py; } > blender/sets_j96.py
cd ../.. && python3 blender/build.py projects/jason096/scene.py --sets projects/jason096/blender/sets_j96.py && bash projects/jason096/blender3d/build.sh
