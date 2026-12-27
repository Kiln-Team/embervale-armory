#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# flameguard2/fine.sh <piece ...>: the finishing pass into flameguard2_f and its look, waiting for other Blenders (lapis_g/bl.sh). ONLY=paint: the painting alone
cd "$(dirname "$0")/.."; export PYTHONPATH=$GEAR_WORK/py; d=flameguard2_f; [ -e $d ] || { mkdir -p $GEAR_WORK/fine/$d; cmd //c "mklink /J $d $GEAR_WORK_W\\fine\\$d" >/dev/null; }; mkdir -p $d/work
for p in "$@"; do a=flameguard2; [ $p = hands ] && a=flameguard2/glove
  [ "$ONLY" = paint ] || { bash lapis_g/bl.sh -b --factory-startup --python fine/mesh.py -- $a $p $d 2048 > $d/work/$p.log 2>&1; grep -q "^FINE baked" $d/work/$p.log || { echo "FAIL mesh $p"; tail -5 $d/work/$p.log; continue; }; }
  python fine/paint.py $a $p $d > $d/work/${p}_paint.log 2>&1 || { echo "FAIL paint $p"; tail -5 $d/work/${p}_paint.log; continue; }
  bash lapis_g/bl.sh -b --factory-startup --python fine/look.py -- $d/work/${p}_look $p $d >/dev/null 2>&1; python flameguard2/fsheet.py $p; echo "OK $p"
done
