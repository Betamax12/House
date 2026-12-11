#!/bin/bash
cd "$(dirname "$0")"
F=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
ffmpeg -v error -y -framerate 24 -i frames/f%04d.png -i demo_audio.wav \
 -vf "drawtext=fontfile=$F:text='STEVE':fontsize=120:fontcolor=white:borderw=8:bordercolor=black@0.85:x=(w-tw)/2:y=h*0.70:alpha='if(lt(t,0.3),0,if(lt(t,0.8),(t-0.3)/0.5,if(lt(t,2.4),1,if(lt(t,2.9),(2.9-t)/0.5,0))))',drawtext=fontfile=$F:text='RIG DEMO':fontsize=56:fontcolor=#ffd34d:borderw=6:bordercolor=black@0.85:x=(w-tw)/2:y=h*0.70+140:alpha='if(lt(t,0.5),0,if(lt(t,1.0),(t-0.5)/0.5,if(lt(t,2.4),1,if(lt(t,2.9),(2.9-t)/0.5,0))))',format=yuv420p" \
 -c:v libx264 -crf 18 -preset slow -c:a aac -b:a 192k -shortest -movflags +faststart steve_demo.mp4 && echo OK
