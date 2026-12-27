#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# fine/fingers.sh [set ...]: fingers.py with each set's leather, then the look again
cd "$(dirname "$0")/.."; BL=$GEAR_BLENDER
declare -A C=([kintsugi]=".11 .145 .27" [amberback]=".17 .10 .07" [dunesting]=".20 .12 .06" [dunewalker]=".25 .18 .12" [eclipse]=".10 .09 .09" [emberforged]=".13 .09 .08" [glacierheart]=".13 .18 .25" [glasswing]=".07 .19 .14" [lanternjaw]=".09 .17 .22" [regent]=".08 .20 .20" [silverhart]=".15 .20 .17" [springjaw]=".15 .10 .08" [stonecoil]=".12 .20 .16" [stormcrown]=".11 .15 .29" [tuskreaver]=".22 .13 .09" [viper]=".13 .19 .08" [nightglass]=".12 .10 .17" [fenstalker]=".11 .19 .22" [noon_lion]=".27 .08 .06")
for s in ${@:-${!C[@]}}; do $BL -b --factory-startup --python fine/fingers.py -- $s ${C[$s]} 2>&1 | grep -E "FING (plates|[a-z_]+:)|Error"; $BL -b --factory-startup --python fine/look.py -- $PWD/${s}_f/work/hands_look hands ${s}_f >/dev/null 2>&1; done
