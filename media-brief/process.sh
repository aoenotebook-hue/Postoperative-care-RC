#!/bin/bash
# Turns generated files into app files: 10.0 s silent 720p MP4 and 1280x720 JPG.
# Usage: bash media-brief/process.sh <inbox folder with stills/ and clips/> <id> [id...]
# Writes videos/<id>.mp4 and images/<id>.jpg in the repository.
set -euo pipefail
inbox="$1"; shift
root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
fit="scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,setsar=1"
for id in "$@"; do
  ffmpeg -v error -y -i "$inbox/stills/$id.png" -vf "$fit" -frames:v 1 -q:v 4 "$root/images/$id.jpg"
  clip="$inbox/clips/$id.mp4"
  if [ ! -f "$clip" ]; then echo "$id: picture only"; continue; fi
  dur=$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of csv=p=0 "$clip")
  fps=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$clip")
  awk -v d="$dur" 'BEGIN{exit !(d>=7.5 && d<=12.5)}' || { echo "$id: ${dur}s is too far from 10s to retime"; exit 1; }
  # Stretch to 10 s by playing the same frames more slowly: no invented or repeated frames.
  rate=$(awk -v d="$dur" -v f="$fps" 'BEGIN{split(f,a,"/"); printf "%.4f", a[1]/(a[2]?a[2]:1)*d/10}')
  vf="setpts=(PTS-STARTPTS)*10/$dur,fps=$rate,$fit,format=yuv420p"
  # Two passes to land under 700 KB for 10 s.
  ffmpeg -v error -y -i "$clip" -an -vf "$vf" -t 10 -c:v libx264 -preset slow -b:v 500k -pass 1 -passlogfile "$tmp/p" -f null /dev/null
  ffmpeg -v error -y -i "$clip" -an -vf "$vf" -t 10 -c:v libx264 -preset slow -b:v 500k -pass 2 -passlogfile "$tmp/p" -map_metadata -1 -movflags +faststart "$root/videos/$id.mp4"
  out=$(ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$root/videos/$id.mp4")
  echo "$id: ${dur}s -> $out (seconds,bytes)"
done
