#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# duskswallow/go.sh <piece> <step ...>: tex make fine paint.. chest_fem has only the step make: twin.py then puts its places on the finished chest
cd "$(dirname "$0")/.."; export PYTHONPATH=$GEAR_WORK/py PYTHONDONTWRITEBYTECODE=1; s=duskswallow; d=duskswallow_f; BL="$GEAR_BLENDER -t 3 -b --factory-startup"; say() { grep -E "KIT|FINE|TEX|SOFT|PAINT (made|settings)|border|Error|line [0-9]+, in" | cut -c1-260; }
[ -e $d ] || { mkdir -p $GEAR_WORK/fine/$d; cmd //c "mklink /J $d $GEAR_WORK_W\\fine\\$d" >/dev/null; }; mkdir -p $d/work
if [ -n "$1" ]; then p=$1; shift; for k in "$@"; do case $k in
  tex) python $s/tex.py $p 2>&1 | say;;
  make) $BL --python $s/make.py -- $p 2>&1 | say;;
  fine) $BL --python fine/mesh.py -- $s $p $d ${SIZE:-2048} 2>&1 | tee $d/work/$p.log | say;;
  paint) python $s/layout.py $d $p; python $s/paint.py $s $p $d 2>&1 | tee $d/work/${p}_paint.log | say;;
esac; done; fi
[ -n "$TAILS" ] && python $s/tails.py 2>&1 | tail -2
[ -n "$VIEW" ] && $BL --python $s/view.py -- $GEAR_WORK/duskswallow/view${FINE:+_f} $VIEW 2>&1 | grep -E "VIEW|Error|line [0-9]+, in"
exit 0
