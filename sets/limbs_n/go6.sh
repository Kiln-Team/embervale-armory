#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# limbs_n/go6.sh <set> <legs|feet> [tex] [make] [fine] [paint] [build]: the steps of one piece of <set>_n, finished into <set>_n_f
cd "$(dirname "$0")/.."; s=$1; p=$2; shift 2; d=${s}_n_f; export PYTHONDONTWRITEBYTECODE=1; P=$GEAR_WORK/py; f() { grep -E "KIT|PARTS|BOOT|LEGS|HEAL|WAIT|FINE|PAINT|TEX|Error|line [0-9]+, in|made of|border|smeared" | cut -c1-260; }
mkdir -p ${s}_n $GEAR_WORK/fine/$d; [ -e $d ] || python -c "import _winapi,sys; _winapi.CreateJunction('$GEAR_WORK/fine/'.replace('/',chr(92))+sys.argv[1], sys.argv[1])" $d; mkdir -p $d/work
one() { until ! tasklist | grep -q "^blender.exe"; do sleep 2; done; PYTHONPATH=$P bash limbs_n/bl.sh "$@"; }
for k in "$@"; do case $k in
  tex) PYTHONPATH=$P python limbs_n/tex6.py $s $p 2>&1 | f;;
  make) one --python limbs_n/${p}6.py -- $s 2>&1 | f;;
  fine) rm -f $d/work/${p}_kinds.json; one --python fine/mesh.py -- ${s}_n $p $d 2048 2>&1 | f; [ $p = legs ] && PYTHONPATH=$P python - $s <<'P'
import sys; t = open("legs_l/heal.py", encoding="utf8").read().replace("%s_l_f/work", "%s_n_f/work"); exec(compile(t, "heal", "exec"))
P
    ;;
  paint) PYTHONPATH=$P nice -n 19 python fine/paint.py ${s}_n $p $d 2>&1 | f;;
  build) NOICONS=1 PARTS=$p nice -n 19 bash fine/build.sh ${s}_n;;
esac; done
