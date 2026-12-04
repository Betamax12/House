#!/bin/bash
cd "$(dirname "$0")"
python3 ../../tools/build_toon.py . >/dev/null && node ../../blender/export.mjs data > logs/export.log 2>&1 && echo EXPORTED >> logs/status.txt && ./render_final.sh
