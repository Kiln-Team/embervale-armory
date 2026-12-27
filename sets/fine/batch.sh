#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# fine/batch.sh "<piece ...>" <set ...>: the finishing pass for many sets, one Blender at a time, the painting beside it; then the look of each piece -> <set>_f/work/<piece>_look_{front,tq,near,back}.png. ONLY=paint as in fine.sh
cd "$(dirname "$0")/.."; P=$1; shift; BL=$GEAR_BLENDER; export PYTHONPATH=$GEAR_WORK/py
from() { for x in _fur _v2 _soft ""; do [ -f $1$x/glb/$2_rigged.glb -o -f $1$x/glb/$2.glb ] && [ -d $1$x/tex_src/$2 ] && { echo $1$x; return; }; done; }
for s in "$@"; do
  d=${s}_f; [ -e $d ] || { mkdir -p $GEAR_WORK/fine/$d; cmd //c "mklink /J $d $GEAR_WORK_W\\fine\\$d" >/dev/null; }
  mkdir -p $d/work
  for p in $P; do
    a=$(from $s $p); [ -n "$a" ] || { echo "NO $s $p"; continue; }
    if [ "$ONLY" != paint ]; then for t in 1 2 3; do $BL -b --factory-startup --python fine/mesh.py -- $a $p $d ${SIZE:-2048} > $d/work/$p.log 2>&1; grep -q "^FINE baked" $d/work/$p.log && break; sleep 20; done; grep -q "^FINE baked" $d/work/$p.log || { echo "FAIL mesh $s $p"; tail -3 $d/work/$p.log; continue; }; fi
    python fine/paint.py $a $p $d > $d/work/${p}_paint.log 2>&1 || { echo "FAIL paint $s $p"; tail -3 $d/work/${p}_paint.log; continue; }
    for t in 1 2 3; do rm -f $d/work/${p}_look_0_back.png; $BL -b --factory-startup --python fine/look.py -- $d/work/${p}_look $p $d >/dev/null 2>&1; [ -f $d/work/${p}_look_0_back.png ] && break; done
    echo "OK $s $p from $a: $(grep -h "one pixel\|border\|left out" $d/work/$p.log $d/work/${p}_paint.log 2>/dev/null | cut -c1-60 | tr '\n' ' ')"
  done
done
