#!/bin/sh
set -eu
base=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
out="${2:-$base/renders}"
name="${1:-camera}"
mkdir -p "$out"
blender -b -t 3 -P "$base/camera.py" -- "$name" "$out"
ffmpeg -nostdin -y -loglevel error -framerate 18 -i "$out/${name}_frames/%04d.jpg" -vf 'hqdn3d=3.4:2.6:4.0:3.2,format=yuv420p' -an -c:v libx264 -threads 2 -preset fast -crf 25 -maxrate 600k -bufsize 600k -movflags +faststart "$out/$name.mp4"
ffmpeg -nostdin -y -loglevel error -ss 0.42 -i "$out/$name.mp4" -frames:v 1 -q:v 3 "$out/$name.jpg"
