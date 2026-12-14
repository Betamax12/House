#!/bin/bash
# Glow (screen 0.4) + one-word captions + final mix -> Rendered/slenderjeff[_vN].mp4 (never overwrites).
# Usage: ./finish_final.sh [framesdir...]   default: frames_a frames_b
cd "$(dirname "$0")"
DIRS=("${@:-frames_a frames_b}"); [ $# -eq 0 ] && DIRS=(frames_a frames_b)
rm -rf frames_all && mkdir frames_all
for d in "${DIRS[@]}"; do for f in "$d"/f*.jpg; do ln -sf "../$f" "frames_all/$(basename "$f")"; done; done
N=$(ls frames_all | wc -l); echo "frames: $N"
mkdir -p Rendered; OUT=Rendered/slenderjeff.mp4; i=1
while [ -e "$OUT" ]; do i=$((i+1)); OUT=Rendered/slenderjeff_v$i.mp4; done
ffmpeg -v error -y -framerate 30 -i frames_all/f%04d.jpg -i audio/mix.wav -filter_complex \
 "[0:v]scale=1080:1920,format=gbrp,split[a][b];[b]curves=all='0/0 0.5/0 1/1',gblur=sigma=20[g];[a][g]blend=all_mode=screen:all_opacity=0.4,format=yuv420p,ass=captions.ass:fontsdir=../../tools/fonts[v]" \
 -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 18 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT" && echo "DONE $OUT"
