#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# ivoryrook/go.sh <piece> <step ...>: plain tex make fine paint (chest_fem: only make, then twin.py). CAPE=1 the cloak's cloth, CLOAK=1 its picture, VIEW="..." pictures (FINE=1 the painted set).
cd "$(dirname "$0")/.."; export PYTHONPATH=$GEAR_WORK/py PYTHONDONTWRITEBYTECODE=1; s=ivoryrook; d=ivoryrook_f; BL="$GEAR_BLENDER -t 3 -b --factory-startup"; say() { grep -E "KIT|FINE|TEX|SOFT|PAINT|Error|line [0-9]+, in" | grep -v "tally\|settings" | cut -c1-260; }
[ -e $d ] || { mkdir -p $GEAR_WORK/fine/$d; cmd //c "mklink /J $d $GEAR_WORK_W\\fine\\$d" >/dev/null; }; mkdir -p $d/work
if [ -n "$1" ]; then p=$1; shift; for k in "$@"; do case $k in
  plain) if [ $p = chest_fem ]; then python $s/plain_tex.py $s/fem chest; else python $s/plain_tex.py $s $p; fi 2>&1 | say;;
  tex) python $s/tex.py $p 2>&1 | say;;
  make) $BL --python $s/make.py -- $p 2>&1 | say;;
  fine) $BL --python $s/mesh.py -- $s $p $d ${SIZE:-2048} 2>&1 | tee $d/work/$p.log | say;;
  paint) python $s/layout.py $d $p; python $s/paint.py $s $p $d 2>&1 | tee $d/work/${p}_paint.log | say;;
esac; done; fi
[ -n "$CAPE" ] && python $s/cape.py 2>&1 | tail -3
[ -n "$CLOAK" ] && python $s/cloak_tex.py 2>&1 | tail -3
[ -n "$VIEW" ] && $BL --python $s/view.py -- $GEAR_WORK/ivoryrook/view${FINE:+_f}$SUFFIX $VIEW 2>&1 | grep -E "VIEW|Error|line [0-9]+, in"
exit 0
