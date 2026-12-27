#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# full.sh <set> <piece> <fine: folder with work/<piece>_fine.npz> <roots | none> <paint's source> <paint's name>: takes the old fur's shadows out of the picture, then sets the new fur. Into $OUT (out/<set>)
cd "$(dirname "$0")"; export PYTHONPATH=$GEAR_WORK/py; S=$GEAR_ROOT/sets; O=${OUT:-$GEAR_WORK/scratch/round_n/fur/out}/$1; R=$GEAR_WORK/scratch/round_n/repaint/$1_$2/$6_f; F=$S/$3; J="$(cat $1_$2.json)"
B=$S/$1_f; [ -f $B/work/n_before/glb/$2_rigged.glb ] && B=$B/work/n_before
if [ ! -f $R/done ]; then
  ONLYKEEP=1 python fur2.py $1 $2 $3 $4.npz $O "$J" || exit 1
  mkdir -p $R/work $R/tex_src/$2 $R/glb; cp $F/work/$2_{fine.npz,kinds.json,bake.npz} $R/work/; cp $B/glb/$2_rigged.glb $R/glb/; cp $F/work/$2_{soft.npz,chains.json} $R/work/ 2>/dev/null
  python $S/fine/paint.py $S/$5 $2 $R >/dev/null 2>$R/err || { tail -3 $R/err; exit 1; }; python ../cmp.py $B $R $2 | grep "base\|rough"
  s=none; [ -f $B/work/$2_soft.npz ] && s=$B/work/$2_soft.npz
  $GEAR_BLENDER -b --factory-startup --python occ.py -- $B/glb/$2_rigged.glb $O/work/$2_keep.npy $s $F/work/$2_bake.npz $R/work/$2_bake.npz 2>&1 | grep -E "OCC|Error|line [0-9]+"
  python $S/fine/paint.py $S/$5 $2 $R >/dev/null 2>$R/err || { tail -3 $R/err; exit 1; }; touch $R/done
fi
for t in 1 .9 .8 .7 .6 .5 .4; do THIN=$t PAINTED=$R/tex_src/$2 python fur2.py $1 $2 $3 $4.npz $O "$J"; e=$?; [ $e = 7 ] || break; done; [ $e = 0 ] || exit 1
[ -n "$NOLOOK" ] || bash look2.sh $O/../$1_$2 $2 ${VIEW:-$2} $B $O
