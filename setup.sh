#!/bin/sh
# Installs everything the robot needs on a fresh Ubuntu machine (GitHub Actions).
set -e
cd "$(dirname "$0")"
sudo apt-get update -q && sudo apt-get install -y -q ffmpeg sox
pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install -q numpy pillow opencv-python-headless piper-tts sherpa-onnx playwright
pip install -q qwen-tts soundfile || echo "Qwen non installé : voix de secours Tom A"
python3 -m playwright install --with-deps chromium
npm install --silent three@0.170 world-atlas topojson-client @fastmotion/sfx
mkdir -p models dl
R=https://github.com/k2-fsa/sherpa-onnx/releases/download
curl -fsSL $R/tts-models/vits-piper-fr_FR-tom-medium.tar.bz2 | tar xj -C models
curl -fsSL $R/asr-models/sherpa-onnx-streaming-zipformer-fr-2023-04-14.tar.bz2 | tar xj -C models
pip download --no-deps -q basemap-data -d dl
unzip -o -j -q dl/basemap_data*.whl mpl_toolkits/basemap_data/shadedrelief.jpg mpl_toolkits/basemap_data/etopo1.jpg
