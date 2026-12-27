#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# flameguard_w2/run.sh <name> [shape|paint|look]: one weapon from its shape to its pictures, one Blender after the other, on the processor. A second word: only from that step on ("draft": the bare shape's pictures and stop)
H="$(cd "$(dirname "$0")" && pwd)"; cd "$H/.."; w=$1; from=${2:-shape}; X=fine/weapons_x; d=flameguard_w2; export PYTHONPATH=${GEAR_PY:-$GEAR_WORK/py}
BL="${BLENDER:-$GEAR_BLENDER} -t 5 -b --factory-startup --python"
if [ $from = shape ]; then
  bash $X/room.sh 16 || exit 1; rm -f $d/shape/glb/$w.glb; $BL $d/weapons.py -- $w 2>&1 | grep -E "FORGE|Error|line [0-9]+" | cut -c1-300; [ -f $d/shape/glb/$w.glb ] || { echo "NO SHAPE $w"; exit 1; }
  [ $w = bow ] && { rm -f $d/shape/glb/bow_rigged.glb; $BL $GEAR_EMF/blender/rebind_to_rig.py -- $PWD/../fit/game_wpn_bow_01.glb $PWD/$d/shape/glb/bow.glb $PWD/$d/shape/glb/bow_rigged.glb --in-place 2>&1 | grep -iE "distance|unweighted|Error|wrote|REBIND" | cut -c1-300; }
  $BL $X/cpu.py -- fine/mesh.py $d/shape $w $d ${SIZE:-2048} 2>&1 | tee $d/work/$w.log | grep -E "^FINE|^ROUND|Error|line [0-9]+, in" | cut -c1-200
fi
if [ $from != look ]; then python $d/smith.py $w 2>&1 | tail -4 | cut -c1-300; fi
bash $X/room.sh 16 || exit 1; $BL $X/cpu.py -- fine/look.py $d/look/$w $w $d 2>&1 | grep -E "Error|line [0-9]+, in"
python $X/sheet.py $d/look/${w}_sheet.png $d/look/$w; case $w in falchion) c="-.2 .14";; sickle) c="-.18 .62";; morning_star) c="-.2 .1";; scythe) c="1.35 1.75";; war_pick) c="1.0 1.42";; shield) c="-.25 .15";; bow) c="-.15 .15";; flail) c="-.2 .1";; esac
$BL $X/cpu.py -- $X/close.py $d/look/${w}_hilt.png $w $d $c 2>&1 | grep -E "Error|line [0-9]+, in"; echo "RAN $w"
