#!/bin/bash
# usage: render.sh <out.mp4> '<extra json props>' [--frames=a-b]   (silent 10 s 1080p30 render of black-hole-proof)
cd "$(dirname "$0")/../../../../three"
NODE="$USERPROFILE/tools/node-v24.23.0-win-x64"; export PATH="$NODE:$PATH" NODE_OPTIONS=--use-system-ca
PF=$(mktemp --suffix=.json); echo "{\"dur\":10,\"fps\":30,\"width\":1920,\"height\":1080,\"palette\":{},\"words\":[],\"sections\":{}${2:+,$2}}" > "$PF"
"$NODE/npx.cmd" remotion render src/index.ts black-hole-proof "$1" --props="$PF" --gl=angle --muted --crf=14 --x264-preset=slow --concurrency=1 --timeout=300000 --log=error $3
rm -f "$PF"
