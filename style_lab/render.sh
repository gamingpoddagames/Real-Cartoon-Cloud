#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out="${2:-frames}"
mkdir -p "$out"
case "${1:-}" in
  illustrated)
    rate=24
    /usr/bin/python3 illustrated.py "$out" 120 "$rate" 1280
    effect='null';;
  movie|natural)
    rate=18
    blender -b -t 6 --python-exit-code 1 -P forest3d.py -- "$1" "$out" 90 "$rate" 704
    effect='hqdn3d=12:8:8:6,gblur=sigma=0.59,bilateral=sigmaS=2:sigmaR=0.125,unsharp=5:5:0.55:3:3:0';;
  *) echo "Choose illustrated, movie or natural";exit 2;;
esac
ffmpeg -v error -y -framerate "$rate" -i "$out/%04d.png" -t 5 -vf "$effect,scale=1280:720:flags=lanczos,format=yuv420p" -c:v libx264 -threads 4 -crf 16 -movflags +faststart "$1.mp4"
