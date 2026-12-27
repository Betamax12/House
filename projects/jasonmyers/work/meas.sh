#!/bin/bash
# usage: work/meas.sh <probe.py> <grep> frames...
P=$1; G=$2; shift 2
printf "%s\n" "$@" | xargs -P 4 -I{} bash -c "xvfb-run -a -s '-screen 0 640x480x24' blender -b -P scene3d.py -P $P -- --data data --chars data3d/chars --out work/dbg --aspect 9:16 --scale 0.05 --engine EEVEE --samples 1 --frames {} 2>&1 | grep $G" | sort -k2n
