#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# arms_n/run.sh <folder> <piece> <script> [shape|fine|paint|look]: as dunesting_n/run.sh. RIG=staff: a weapon with swinging parts; MOST: triangles at most; CLOSE="z0 z1"
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 MKL_NUM_THREADS=3; [ -n "$NICED" ] || { export NICED=1; exec nice -n 19 bash "$0" "$@"; }   # always in the background, at most three threads
H="$(cd "$(dirname "$0")" && pwd)"; cd "$H/.."; d=$1; w=$2; s=$3; from=${4:-shape}; X=fine/weapons_x; export PYTHONPATH=$GEAR_WORK/py; BL="$GEAR_BLENDER -t 3 -b --factory-startup --python"; mkdir -p $d/look $d/work $d/shape/glb
if [ $from = shape ]; then
  bash $X/room.sh 12 || exit 1; rm -f $d/shape/glb/$w*.glb; $BL arms_n/$s.py 2>&1 | grep -E "FORGE|Error|line [0-9]+" | cut -c1-300; [ -f $d/shape/glb/$w.glb ] || { echo "NO SHAPE $w"; exit 1; }
  [ -n "$RIG" ] && $BL $GEAR_EMF/blender/rebind_to_rig.py -- $PWD/../fit/game_wpn_${RIG}_01.glb $PWD/$d/shape/glb/$w.glb $PWD/$d/shape/glb/${w}_rigged.glb --in-place 2>&1 | grep -E "^REBIND|Error" | cut -c1-300
fi
[ $from = shape ] || [ $from = fine ] && { bash $X/room.sh 12 || exit 1; $BL dunesting_n/fast.py -- fine/mesh.py $d/shape $w $d 2048 2>&1 | tee $d/work/$w.log | grep -E "^FINE|^ROUND|Error|line [0-9]+, in" | cut -c1-200; }
[ $from != look ] && { python arms_n/paint_a.py $d $w > $d/work/${w}_paint.log 2>&1 || { tail -5 $d/work/${w}_paint.log | cut -c1-600; exit 1; }; tail -1 $d/work/${w}_paint.log | cut -c1-300; }
bash $X/room.sh 12 || exit 1; $BL dunesting_n/fast.py -- fine/look.py $d/look/$w $w $d 2>&1 | grep -E "Error|line [0-9]+, in"; mkdir -p $GEAR_WORK/scratch/round_n/w5; python arms_n/sheet.py $GEAR_WORK/scratch/round_n/w5/new_$w$d.png 800 $d/look/${w}_0_{front,tq,near,back}.png; echo "RAN $w"
