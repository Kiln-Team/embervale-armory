#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../../settings.sh"
# fine/weapons_x/run.sh <weapon> <folder_x> <piece> <folder with the old picture> <its set>: <weapon>.py makes the shape in <folder_x>/shape, then steel.py, the finishing pass and four pictures
# in <folder_x>/look; one Blender after the other, on the processor. ONLY=paint: the colours alone; ONLY=mesh+: from the finishing pass on; ONLY=draft: the shape in the working copy of the old picture, pictures of that, and stop.
# RIG=wand|bow|staff: bind it to that game weapon's joints (a weapon with charms takes staff by itself). BIG=<folder on another drive>: a new <folder_x> is made there and linked in sets. Do not change this file while it runs.
X="$(cd "$(dirname "$0")" && pwd)"; cd "$X/../.."; w=$1; d=$2; p=$3; o=$4; b=$5; s=$d/shape; TOOLS=${TOOLS:-$PWD/$GEAR_EMF/blender}
BL="${BLENDER:-$GEAR_BLENDER} -b --factory-startup --python"; export PYTHONPATH=${GEAR_PY:-$GEAR_WORK/py}
if [ ! -e $d ] && [ -n "$BIG" ]; then mkdir -p "$BIG/$d"; cmd //c "mklink /J $d $(cygpath -w "$BIG/$d")" > /dev/null; fi
mkdir -p $s/work $s/tex_src $d/work $d/glb $d/look
[ -d $s/tex_src/$p ] || cp -r $o/tex_src/$p $s/tex_src/; [ -f $o/work/${p}_chains.json ] && { cp $o/work/${p}_chains.json $s/work/; mkdir -p $s/work/strip; }
[ -f $s/tex_src/$p/base_painted.png ] || cp $s/tex_src/$p/base_color.png $s/tex_src/$p/base_painted.png
python $X/steel.py $s $p $w
[ -s $d/work/${p}_kinds.json ] || python fine/kinds.py $b $p | tail -1 > $d/work/${p}_kinds.json
if [ "$ONLY" != paint ]; then
  bash $X/room.sh || exit 1
  if [ "$ONLY" != mesh+ ]; then rm -f $s/glb/$p.glb; $BL $X/$w.py -- $s 2>&1 | grep -E "FORGE|Error|line [0-9]+" | cut -c1-300; [ -f $s/glb/$p.glb ] || { echo "NO SHAPE $w"; exit 1; }; fi
  [ -f $s/work/${p}_chains.json ] && RIG=staff; if [ -n "$RIG" ]; then rm -f $s/glb/${p}_rigged.glb; $BL $TOOLS/rebind_to_rig.py -- $PWD/../fit/game_wpn_${RIG}_01.glb $s/glb/$p.glb $s/glb/${p}_rigged.glb --in-place 2>&1 | grep -iE "distance|unweighted|Error|wrote|REBIND" | cut -c1-300; fi
  [ "$ONLY" = draft ] && { $BL $X/cpu.py -- fine/look.py $d/look/${p}_draft $p $s 2>&1 | grep -E "Error|line [0-9]+, in"; echo "DRAFT $w"; exit; }
  bash $X/room.sh || exit 1; $BL $X/cpu.py -- fine/mesh.py $s $p $d ${SIZE:-2048} 2>&1 | tee $d/work/$p.log | grep -E "^FINE|^ROUND|Error|line [0-9]+, in" | cut -c1-200
fi
python fine/paint.py $s $p $d 2>&1 | tee $d/work/${p}_paint.log | grep -E "Error|plates|done|made" | cut -c1-200
bash $X/room.sh || exit 1; $BL $X/cpu.py -- fine/look.py $d/look/$p $p $d 2>&1 | grep -E "Error|line [0-9]+, in"; echo "RAN $w"
