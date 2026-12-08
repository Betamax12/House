#!/bin/bash
# Rebuild sets_sleep.py (helpers + set bodies + haze tail), scene.py and scene3d.py.
cd "$(dirname "$0")"
{ echo "# Sleep Twice sets (passed to blender/build.py with --sets)."; echo "# Set X offsets: dorm 0 (day/night), home 120, plane 240, library 360, brain 480, gym 600."; tail -n +3 blender/helpers.py; cat blender/sets_body.py; cat blender/haze_tail.py; } > blender/sets_sleep.py
cd ../.. && python3 blender/build.py projects/sleeptwice/scene.py --sets projects/sleeptwice/blender/sets_sleep.py && bash projects/sleeptwice/blender3d/build.sh
