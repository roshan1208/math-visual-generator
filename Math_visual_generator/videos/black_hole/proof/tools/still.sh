#!/bin/bash
# usage: still.sh <frame> <out.png> '<extra json props>'   (renders one frame of black-hole-proof; logs BH* lines)
cd "$(dirname "$0")/../../../../three"
NODE="$USERPROFILE/tools/node-v24.23.0-win-x64"; export PATH="$NODE:$PATH" NODE_OPTIONS=--use-system-ca
PF=$(mktemp --suffix=.json); echo "{\"dur\":10,\"fps\":30,\"width\":1920,\"height\":1080,\"palette\":{},\"words\":[],\"sections\":{}${3:+,$3}}" > "$PF"
"$NODE/npx.cmd" remotion still src/index.ts black-hole-proof "$2" --frame=$1 --props="$PF" --gl=angle --log=verbose --timeout=300000 2>&1 | grep -o "BH[A-Z]* .*\|[Ee]rror.*" | sed 's/", source.*//'
rm -f "$PF"
