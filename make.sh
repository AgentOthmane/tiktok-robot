#!/bin/sh
# script.json + scene.js  ->  out/video.mp4
set -e
cd "$(dirname "$0")"
python3 voice.py
[ -f day.jpg ] || python3 tex.py
python3 cues.py 1 >/dev/null
python3 mix.py
rm -f part*.mp4 p_*.jpg done.flag
sh render_all.sh
mkdir -p out
printf "file ../partA.mp4\nfile ../partB.mp4\n" > out/list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i out/list.txt -i audio.wav -vf hqdn3d=3:2:5:4 -c:v libx264 -preset veryfast -crf 23 -maxrate 6M -bufsize 12M -pix_fmt yuv420p \
  -af loudnorm=I=-14:TP=-1.5 -ar 44100 -c:a aac -b:a 192k -shortest -movflags +faststart out/video.mp4
echo OK out/video.mp4
