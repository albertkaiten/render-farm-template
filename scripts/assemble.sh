#!/usr/bin/env bash
# Gabung PNG sequence hasil unduhan artifact jadi MP4.
# Pakai: ./scripts/assemble.sh <folder-png> [output.mp4]
set -euo pipefail

SRC="${1:?folder PNG wajib diisi}"
OUT="${2:-tes-3detik.mp4}"

COUNT=$(find "$SRC" -name 'frame_*.png' | wc -l)
echo "total_png=$COUNT"
test "$COUNT" -gt 0

ffmpeg -y -framerate 30 -i "$SRC/frame_%04d.png" \
  -c:v libx264 -pix_fmt yuv420p -r 30 -movflags +faststart "$OUT"

ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=width,height,nb_read_frames,r_frame_rate \
  -show_entries format=duration \
  -of default=noprint_wrappers=1 "$OUT"
echo "Selesai: $OUT"
