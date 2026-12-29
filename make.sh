#!/bin/sh
# script.json + pixel_scene.py  ->  out/video.mp4   (format pixel, demandé le 29/12)
set -e
cd "$(dirname "$0")"
python3 voice.py
python3 pixel_scene.py render muet.mp4
python3 mix.py
mkdir -p out
ffmpeg -y -loglevel error -i muet.mp4 -i audio.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.5 -ar 44100 -c:a aac -b:a 192k -shortest -movflags +faststart out/video.mp4
echo OK out/video.mp4
