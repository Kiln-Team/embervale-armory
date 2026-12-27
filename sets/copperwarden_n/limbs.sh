#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# copperwarden_n/limbs.sh "<feet hands>" [tex] [make] [fine] [paint] [look]: the boots and gloves
cd "$(dirname "$0")/.."; export PYTHONPATH=$GEAR_WORK/py; O=$GEAR_WORK/scratch/round_n/cw2; d=copperwarden_n_f; P=$1; shift; f() { grep -E "KIT|PARTS|BOOT|WAIT|FINE|ROUND|PAINT|Error|line [0-9]+, in" | cut -c1-300; }
for p in $P; do for k in "$@"; do case $k in
  tex) python copperwarden_n/tex.py $p;;
  make) bash legs_l/bl.sh --python copperwarden_n/make.py -- $p 2>&1 | f;;
  fine) bash legs_l/bl.sh --python fine/mesh.py -- copperwarden_n $p $d 2048 2>&1 | f;;
  paint) python fine/paint.py copperwarden_n $p $d 2>&1 | f;;
  look) bash legs_l/bl.sh --python fine/look.py -- $O/look/$p $p copperwarden_f ${L:-copperwarden_n} 2>&1 | f;;
esac; done; done
