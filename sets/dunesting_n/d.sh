#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# d.sh <folder> <piece> <out.png> <view ...>: the shape and its plain pictures
cd "$(dirname "$0")/.."; BL="$GEAR_BLENDER -b --factory-startup --python"; bash fine/weapons_x/room.sh 12 || exit 1
$BL $1/$2.py 2>&1 | grep -E "FORGE|Error|line [0-9]+" | cut -c1-300; $BL dunesting_n/draft.py -- $1/shape/glb/$2.glb "${@:3}" 2>&1 | grep -E "Error|line [0-9]+"; exit 0
