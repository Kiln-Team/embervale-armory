#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# carrion_x/run.sh <folder_x> <piece> <first folder, for the picture> <its set>: shape -> finishing pass -> look; one Blender after the other. ONLY=paint: the colours alone; ONLY=mesh+: from the finishing pass on
cd "$(dirname "$0")/.."; d=$1; p=$2; o=$3; b=$4; W=$GEAR_WORK/helpers/weapons; s=$W/shape/$d; BL="$GEAR_BLENDER -b --factory-startup --python"; export PYTHONPATH=$GEAR_WORK/py
mkdir -p $s/work $s/tex_src $d/work $d/glb
[ -d $s/tex_src/$p ] || cp -r $o/tex_src/$p $s/tex_src/; [ -f $o/work/${p}_chains.json ] && { cp $o/work/${p}_chains.json $s/work/; mkdir -p $s/work/strip; }
[ -f $s/tex_src/$p/base_painted.png ] || cp $s/tex_src/$p/base_color.png $s/tex_src/$p/base_painted.png
[ $b = bonepicker ] && python carrion_x/steel.py $s $p
[ -f $d/work/${p}_kinds.json ] || python fine/kinds.py $b $p | tail -1 > $d/work/${p}_kinds.json
if [ "$ONLY" != paint ]; then
  bash $W/room.sh || exit 1; [ "$ONLY" = mesh+ ] || $BL $d/make.py -- $s 2>&1 | grep -E "FORGE|Error|line [0-9]+" | cut -c1-300
  if [ -f $s/work/${p}_chains.json ]; then rm -f $s/glb/${p}_rigged.glb; $BL $GEAR_EMF/blender/rebind_to_rig.py -- $PWD/../fit/game_wpn_staff_01.glb $s/glb/$p.glb $s/glb/${p}_rigged.glb --in-place 2>&1 | grep -iE "distance|unweighted|Error|wrote|REBIND" | cut -c1-300; fi
  bash $W/room.sh || exit 1; $BL $W/cpu.py -- fine/mesh.py $s $p $d ${SIZE:-2048} 2>&1 | tee $d/work/$p.log | grep -E "^FINE|^ROUND|Error|line [0-9]+, in" | cut -c1-200
fi
python fine/paint.py $s $p $d 2>&1 | tee $d/work/${p}_paint.log | grep -E "Error|plates|done|made" | cut -c1-200
bash $W/room.sh || exit 1; $BL $W/cpu.py -- fine/look.py $W/look/${d} $p $d 2>&1 | grep -E "Error|line [0-9]+, in"; echo "RAN $d"
