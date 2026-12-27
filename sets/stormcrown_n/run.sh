#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# stormcrown_n/run.sh <helm|chest> [shape|fine|paint|look]: from the shape to the finished pictures in stormcrown_n_f/look, old above new
H="$(cd "$(dirname "$0")" && pwd)"; cd "$H/.."; p=$1; from=${2:-shape}; export PYTHONPATH=$GEAR_WORK/py; BL="$GEAR_BLENDER -b --factory-startup --python"; mkdir -p $H/look
[ $from = shape ] && { bash fine/weapons_x/room.sh 12 || exit 1; python stormcrown_n/tex.py $p | tail -1; $BL stormcrown_n/make.py -- $p 2>&1 | grep -E "Error|line [0-9]+|KIT" | cut -c1-300; }
case $from in shape|fine) bash fine/weapons_x/room.sh 12 || exit 1; bash fine/fine.sh stormcrown_n stormcrown_n_f $H/look/${p}_fine.png $p 2>&1 | grep -E "^FINE|^ROUND|Error|line [0-9]+" | cut -c1-160;; esac
[ $p = chest ] && case $from in shape|fine) python stormcrown_n/back_n.py || exit 1;; esac
[ $from != look ] && { python stormcrown_n/repaint.py $p || exit 1; }
bash fine/weapons_x/room.sh 12 || exit 1; $BL dunesting_n/fast.py -- fine/look.py $H/look/$p $p stormcrown_f stormcrown_n_f 2>&1 | grep -E "Error|line [0-9]+, in"; echo RAN $p
