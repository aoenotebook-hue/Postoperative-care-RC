#!/bin/bash
# Checks one batch of generated files on the Mac before hand-over.
# Usage: bash media-brief/check.sh <batch 1-4> [folder, default ~/Desktop/rc-media]
batch="$1"; dir="${2:-$HOME/Desktop/rc-media}"
case "$batch" in
  1) ids="p1_1 sling_wear anat_repair" ;;
  2) ids="pre_3 p1_2 p1_3 p1_4 p2_1 p2_2 p2_3 p2_4 p3_3 p4_3 p4_4" ;;
  3) ids="dressing pain_swelling activity_precautions sleep_position side_sleeping" ;;
  4) ids="anat_tear anat_healing anat_sling anat_no_lift res-rotator-cuff-anatomy" ;;
  *) echo "Usage: bash media-brief/check.sh <batch 1-4> [folder]"; exit 2 ;;
esac
bad=0
say(){ echo "  $1"; bad=$((bad+1)); }
command -v ffprobe >/dev/null || echo "Note: ffprobe is not installed, so only missing files are checked."
wide(){ # width,height -> is it 16:9, within 3%?
  awk -F, -v s="$1" 'BEGIN{split(s,a,","); r=a[1]/a[2]; exit !(r>1.72 && r<1.84)}'
}
size(){ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$1" | head -1; }
for id in $ids; do
  still="$dir/stills/$id.png"; clip="$dir/clips/$id.mp4"
  if [ ! -s "$still" ]; then say "$id: picture missing"
  elif command -v ffprobe >/dev/null && ! wide "$(size "$still")"; then say "$id: picture is not 16:9 ($(size "$still"))"; fi
  [ "$id" = "res-rotator-cuff-anatomy" ] && continue
  if [ ! -s "$clip" ]; then say "$id: video missing"; continue; fi
  if command -v ffprobe >/dev/null; then
    wide "$(size "$clip")" || say "$id: video is not 16:9 ($(size "$clip"))"
    d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$clip")
    awk -v d="$d" 'BEGIN{exit !(d>=7.5)}' || say "$id: video is only ${d}s; at least 7.5s is needed"
  fi
done
if [ "$bad" -eq 0 ]; then echo "Batch $batch is complete."; else echo "$bad problem(s) in batch $batch."; exit 1; fi
