#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# flameguard_w2/finish.sh [names]: texture levels, bag pictures and the checks against the present weapons, after run.sh
H="$(cd "$(dirname "$0")" && pwd)"; cd "$H/.."; export PYTHONPATH=${GEAR_PY:-$GEAR_WORK/py}; F=../flameguard; D=flameguard_w2; N=${*:-falchion sickle morning_star scythe war_pick shield bow flail}
bash fine/weapons_x/room.sh 16 || exit 1
SET=../flameguard_w2 SIZE=1024 bash noon_lion/build_textures.sh $N
$GEAR_BLENDER -t 5 -b --factory-startup --python $D/icons.py -- $N 2>&1 | grep -E "Error|line [0-9]+, in|ICON"
for w in $N; do case $w in falchion) o=$F/meshy/falchion_fit.glb; g="-.15 0";; sickle|morning_star|flail) o=$F/$w.glb; g="-.12 0";; scythe|war_pick) o=$F/$w.glb; g="-.1 .1";; shield) o=$F/meshy/shield_fit.glb; g="-.05 .05";; bow) o=$F/bow_rigged.glb; g="-.05 .05";; esac
  n=$D/glb/$w.glb; [ $w = bow ] && n=$D/glb/bow_rigged.glb; python fine/weapons_x/check.py $o $n $g; done
python $D/chain_check.py
echo FINISHED
