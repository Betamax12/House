#!/bin/bash
# Rebuild sets_jj.py (helpers + tentacles + stage/reel + shower block ('house') + lakeshore ('lake') + world + haze tail), scene.py and scene3d.py.
cd "$(dirname "$0")"
{ echo "# Jason vs Jeff the Killer sets (passed to blender/build.py with --sets)."; echo "# Set X offsets: reel -120, stage 0, shower block ('house') 120, lake 360."; tail -n +3 blender/helpers.py; cat blender/tents.py; cat blender/_pre.py blender/shower.py blender/lake.py blender/_post.py; cat blender/haze_tail.py; } > blender/sets_jj.py
cd ../.. && python3 blender/build.py projects/jasonjeff/scene.py --sets projects/jasonjeff/blender/sets_jj.py && bash projects/jasonjeff/blender3d/build.sh
