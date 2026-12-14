#!/bin/bash
# Rebuild sets_sg.py (helpers + tentacles + set bodies + haze tail), scene.py and scene3d.py.
cd "$(dirname "$0")"
{ echo "# SCP-096 vs Smile Dog sets (passed to blender/build.py with --sets)."; echo "# Set X offsets: stage 0, house 120."; tail -n +3 blender/helpers.py; cat blender/tents.py; cat blender/sets_body.py; cat blender/haze_tail.py; } > blender/sets_sg.py
cd ../.. && python3 blender/build.py projects/shyguydog/scene.py --sets projects/shyguydog/blender/sets_sg.py && bash projects/shyguydog/blender3d/build.sh
