#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# steppewarden_n/go.sh [tex] [make] [fine] [look]: the rider's hat: painted, built, finished into steppewarden_n_f, pictures
cd "$(dirname "$0")/.."; export PYTHONPATH=$GEAR_WORK/py; O=$GEAR_WORK/scratch/round_n/steppewarden; d=steppewarden_n_f; f() { grep -E "KIT|PARTS|KEPT|WAIT|FINE|ROUND|PAINT made|Error|line [0-9]+, in" | cut -c1-300; }
for k in "$@"; do case $k in
  tex) python steppewarden_n/hat_tex.py;;
  make) bash legs_l/bl.sh --python steppewarden_n/hat.py 2>&1 | f;;
  fine) bash legs_l/bl.sh --python fine/mesh.py -- steppewarden_n hat $d 2048 2>&1 | f;;
  paint) python fine/paint.py steppewarden_n hat $d 2>&1 | f;;
  look) bash legs_l/bl.sh --python fine/look.py -- $O/look/h hat steppewarden_f ${L:-steppewarden_n} 2>&1 | f; true;;
esac; done
