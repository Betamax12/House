#!/bin/bash
# preview.sh FRAMEDIR -> Claude/proxy.mp4 (QA input) and Claude/preview.mp4 (glow 0.4, vignette, captions, mix)
cd "$(dirname "$0")"; D=${1:-work/proxy1}
python3 compose.py "$D" Claude/proxy.mp4 20
ffmpeg -v error -y -i Claude/proxy.mp4 -i audio/mix.wav -filter_complex \
 "[0:v]scale=540:960,format=gbrp,split[a][b];[b]curves=all='0/0 0.5/0 1/1',gblur=sigma=10[g];[a][g]blend=all_mode=screen:all_opacity=0.4,format=yuv420p,vignette=angle=PI/5,scale=1080:1920,ass=captions.ass:fontsdir=../../tools/fonts,scale=540:960[v]" \
 -map "[v]" -map 1:a -c:v libx264 -crf 21 -preset medium -c:a aac -b:a 160k -shortest -movflags +faststart Claude/preview.mp4
echo preview done
