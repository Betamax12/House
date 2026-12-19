#!/bin/bash
# Render every shot (all frames incl. dissolve handles) into $1 at scale $2, samples $3, 3 in parallel. Resumable.
cd "$(dirname "$0")"; OUT=${1:-work/proxy}; SC=${2:-0.25}; SA=${3:-4}; mkdir -p "$OUT" logs
ids=$(python3 -c "import sys; sys.path.insert(0,'blender'); import timeline; print(' '.join(s[0] for s in timeline.SHOTS))")
export OUT SC SA RESUME=1
printf "%s\n" $ids | xargs -P ${PAR:-3} -I{} sh -c 'xvfb-run -a -s "-screen 0 1920x1080x24" blender -b -P blender/render_shot.py -- {} $OUT $SC $SA all > logs/$(basename $OUT)_{}.log 2>&1 || echo FAIL {}'
echo DONE > "$OUT/DONE"
