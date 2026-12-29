#!/bin/bash
cd /home/user/claude_video_edits/videos/kabel-eltavolitas-2
for f in src/*.mov; do n=$(basename $f .mov); python3 remove_objects.py mask.npy $f work/patch-$n.mkv > work/$n.log 2>&1 & done
(cd ../kabel-eltavolitas && python3 remove_objects.py mask.npy src/source.mov work/patch.mkv > work/p.log 2>&1) &
wait
(cd ../kabel-eltavolitas && ffmpeg -v error -y -i src/source.mov -i work/patch.mkv -filter_complex "[0:v][1:v]overlay=1560:940:format=auto,format=yuv420p[v]" -map "[v]" -map 0:a -c:v libx264 -preset slow -crf 21 -c:a copy -movflags +faststart output.mp4 && ffmpeg -v error -y -i output.mp4 -vf scale=1280:720 -c:v libx264 -preset medium -crf 26 -c:a copy -movflags +faststart output-share.mp4 && echo "first video done") > work/encode.log 2>&1
./encode.sh >> work/encode.log 2>&1
echo ALLDONE >> work/encode.log
