#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# legs_l/go.sh <set> [make] [tex] [fine] [paint] [look] [view]: the steps of one pair of trousers: <set>_l made and painted, finished into <set>_l_f, pictures in $GEAR_WORK/legs_view
cd "$(dirname "$0")/.."; s=$1; shift; V=$GEAR_WORK/legs_view; export PYTHONPATH=$GEAR_WORK/py; d=${s}_l_f; say() { grep -E "LEGS|FINE|VIEW|WAIT|TEX|Error|line [0-9]+, in" | cut -c1-260; }
for k in "$@"; do case $k in
  tex) python ${s}_l/tex.py legs | say;;
  make) bash legs_l/bl.sh --python ${s}_l/make.py 2>&1 | say;;
  fine) [ -e $d ] || { mkdir -p $GEAR_WORK/fine/$d; cmd //c "mklink /J $d $GEAR_WORK_W\\fine\\$d" >/dev/null; }; mkdir -p $d/work; rm -f $d/work/legs_kinds.json; bash legs_l/bl.sh --python fine/mesh.py -- ${s}_l legs $d 2048 2>&1 | say; python legs_l/heal.py $s;;
  paint) python legs_l/settings_add.py; python fine/paint.py ${s}_l legs $d | grep -E "made of|border|smeared|done|Error";;
  look) bash legs_l/bl.sh --python fine/look.py -- $d/work/legs_look legs $d 2>&1 | say; python legs_l/sheet.py $V/${s}_look.jpg 700 $d/work/legs_look;;
  view) bash legs_l/bl.sh --python legs_l/view.py -- $s $d $V/${s}_new ${POSES:-stand run crouch} 2>&1 | say; python legs_l/sheet.py $V/${s}_view.jpg 600 $(for p in ${POSES:-stand run crouch}; do echo $V/${s}_new_$p; done);;
esac; done
