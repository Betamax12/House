#!/bin/bash
# Re-run render_final.sh (resumable) until all 2872 frames exist, then finish.
cd "$(dirname "$0")/.."
for k in $(seq 1 20); do
  n=$(ls frames_a frames_b frames_c frames_d 2>/dev/null | grep -c '^f[0-9]*\.jpg$')
  echo "$(date -u +%H:%M) pass $k: $n frames" >> logs/supervise.txt
  [ "$n" -ge 2872 ] && break
  ./render_final.sh
  find frames_? -name '*_[ab].jpg' -delete 2>/dev/null
done
./finish_final.sh >> logs/supervise.txt 2>&1
echo FINALDONE >> logs/supervise.txt
