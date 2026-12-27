#!/bin/sh
cd "$(dirname "$0")"
N=$(python3 -c "import json;print(int(json.load(open('meta.json'))[-1]['b']*30))"); H=$((N/2))
python3 render.py range 0 $H A > A.log 2>&1 &
PA=$!
python3 render.py range $H $N B > B.log 2>&1
wait $PA
touch done.flag
