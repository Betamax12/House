#!/bin/bash
# Proxy frames (later dirs override earlier) -> glow + vignette + captions + mix -> Claude/preview.mp4 (540x960)
cd "$(dirname "$0")"
rm -rf proxy_all && mkdir proxy_all
for d in "$@"; do for f in "$d"/f*.jpg; do ln -sf "../$f" "proxy_all/$(basename "$f")"; done; done
echo "frames: $(ls proxy_all | wc -l)"
ffmpeg -v error -y -framerate 30 -i proxy_all/f%04d.jpg -i audio/voice_tight.wav -vf "scale=360:640" -c:v libx264 -crf 24 -c:a aac -shortest Claude/proxy.mp4
ffmpeg -v error -y -framerate 30 -i proxy_all/f%04d.jpg -i audio/mix.wav -filter_complex \
 "[0:v]scale=540:960,format=gbrp,split[a][b];[b]curves=all='0/0 0.5/0 1/1',gblur=sigma=10[g];[a][g]blend=all_mode=screen:all_opacity=0.4,format=yuv420p,vignette=angle=PI/5,scale=1080:1920,ass=captions.ass:fontsdir=../../tools/fonts,scale=540:960[v]" \
 -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 22 -c:a aac -b:a 160k -shortest -movflags +faststart Claude/preview.mp4 && echo PREVDONE
