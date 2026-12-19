#!/bin/bash
# Rebuild sets_js.py (helpers + tentacles + stage/reel + shower block ('house') + lakeshore ('lake') + world + haze tail), scene.py and scene3d.py.
cd "$(dirname "$0")"
{ echo "# Jason vs Siren Head sets (passed to blender/build.py with --sets)."; echo "# Set X offsets: reel -120, stage 0, shower block ('house') 120, lake 360, camp 600."; tail -n +3 blender/helpers.py; cat blender/tents.py; cat blender/_pre.py blender/shower.py blender/lake.py blender/camp.py blender/_post.py; cat blender/haze_tail.py; } > blender/sets_js.py
cd ../.. && python3 blender/build.py projects/jasonsiren/scene.py --sets projects/jasonsiren/blender/sets_js.py && bash projects/jasonsiren/blender3d/build.sh
