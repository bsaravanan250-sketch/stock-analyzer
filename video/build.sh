#!/usr/bin/env bash
# Prototype: turn data/latest.json into a 9:16 Shorts clip (silent, 4 s per frame).
# Usage: video/build.sh [brief.json] [outdir]
set -euo pipefail
BRIEF="${1:-data/latest.json}"; OUT="${2:-video/out}"
python3 video/render_frames.py "$BRIEF" "$OUT"
node video/screenshot.js "$OUT"
cd "$OUT"; : > list.txt
for f in $(ls *.png | sort); do echo "file '$PWD/$f'" >> list.txt; echo "duration 4" >> list.txt; done
echo "file '$PWD/$(ls *.png | sort | tail -1)'" >> list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -vf "format=yuv420p,scale=1080:1920" -r 30 -c:v libx264 -preset fast brief.mp4
echo "wrote $OUT/brief.mp4"
