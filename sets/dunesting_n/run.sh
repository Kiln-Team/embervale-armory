#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# dunesting_n/run.sh <folder> <piece> [shape|paint|look]: a weapon of round N from its shape to its pictures (look/), as flameguard_w2/run.sh. RIG=staff|wand: that game weapon's joints; MOST: triangles at most
H="$(cd "$(dirname "$0")" && pwd)"; cd "$H/.."; d=$1; w=$2; from=${3:-shape}; X=fine/weapons_x; export PYTHONPATH=$GEAR_WORK/py; BL="$GEAR_BLENDER -b --factory-startup --python"
if [ $from = shape ]; then
  bash $X/room.sh 12 || exit 1; rm -f $d/shape/glb/$w*.glb; $BL $d/$w.py 2>&1 | grep -E "FORGE|Error|line [0-9]+" | cut -c1-300; [ -f $d/shape/glb/$w.glb ] || { echo "NO SHAPE $w"; exit 1; }
  $BL $GEAR_EMF/blender/rebind_to_rig.py -- $PWD/../fit/game_wpn_${RIG}_01.glb $PWD/$d/shape/glb/$w.glb $PWD/$d/shape/glb/${w}_rigged.glb --in-place 2>&1 | grep -E "^REBIND|Error" | cut -c1-300
  $BL $H/fast.py -- fine/mesh.py $d/shape $w $d ${SIZE:-2048} 2>&1 | tee $d/work/$w.log | grep -E "^FINE|^ROUND|Error|line [0-9]+, in" | cut -c1-200
fi
[ $from != look ] && { python dunesting_n/paint_n.py $d $w 2>&1 | tail -4 | cut -c1-300; }
bash $X/room.sh 12 || exit 1; $BL $H/fast.py -- fine/look.py $d/look/$w $w $d 2>&1 | grep -E "Error|line [0-9]+, in"; python $X/sheet.py $d/look/${w}_sheet.png $d/look/$w
$BL $X/close.py -- $d/look/${w}_hilt.png $w $d $CLOSE 2>&1 | grep -E "Error|line [0-9]+, in"; echo "RAN $w"
