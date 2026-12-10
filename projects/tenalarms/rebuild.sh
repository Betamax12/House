#!/bin/bash
# Rebuild sets_alarm.py (helpers + set bodies + haze tail), scene.py and scene3d.py.
cd "$(dirname "$0")"
{ echo "# Ten Alarms sets (passed to blender/build.py with --sets)."; echo "# Set X offsets: bedroom 0, bathroom 120."; tail -n +3 blender/helpers.py; cat blender/sets_body.py; cat blender/haze_tail.py; } > blender/sets_alarm.py
cd ../.. && python3 blender/build.py projects/tenalarms/scene.py --sets projects/tenalarms/blender/sets_alarm.py && bash projects/tenalarms/blender3d/build.sh
