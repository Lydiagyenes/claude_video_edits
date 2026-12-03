#!/bin/bash
# Overlay the patch on each source, encode, and split into parts under GitHub's 100 MB limit.
set -e
split() {  # $1 = full file, $2 = output prefix
  local size=$(stat -c%s "$1") dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1")
  local n=$(( (size + 90000000 - 1) / 90000000 ))
  if [ $n -le 1 ]; then mv "$1" "$2.mp4"; return; fi
  local seg=$(python3 -c "print($dur/$n)")
  ffmpeg -v error -y -i "$1" -map 0 -c copy -f segment -segment_time $seg -reset_timestamps 1 -segment_start_number 1 \
    -segment_format_options movflags=+faststart "$2-resz%d.mp4"
  rm "$1"
}
mkdir -p out
for f in src/*.mov; do
  n=$(basename $f .mov)
  ffmpeg -v error -y -i $f -i work/patch-$n.mkv -filter_complex "[0:v][1:v]overlay=1560:940:format=auto,format=yuv420p[v]" \
    -map "[v]" -map 0:a -c:v libx264 -preset medium -crf 21 -c:a copy work/full-$n.mp4
  ffmpeg -v error -y -i work/full-$n.mp4 -vf scale=1280:720,fps=30 -c:v libx264 -preset medium -crf 28 -c:a copy work/share-$n.mp4
  split work/full-$n.mp4 out/$n-output
  split work/share-$n.mp4 out/$n-output-share
  echo "done $n"; ls -la out | grep $n
done
