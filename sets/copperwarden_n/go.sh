#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# copperwarden_n/go.sh [tex] [make] [fine] [look]: the hat: painted, built, finished into copperwarden_n_f, pictures
cd "$(dirname "$0")/.."; export PYTHONPATH=$GEAR_WORK/py; O=$GEAR_WORK/scratch/round_n/copperwarden; d=copperwarden_n_f; f() { grep -E "KIT|PARTS|KEPT|WAIT|FINE|ROUND|PAINT made|Error|line [0-9]+, in" | cut -c1-300; }
for k in "$@"; do case $k in
  tex) python copperwarden_n/hat_tex.py;;
  make) bash legs_l/bl.sh --python copperwarden_n/hat.py 2>&1 | f;;
  fine) bash legs_l/bl.sh --python fine/mesh.py -- copperwarden_n hat $d 2048 2>&1 | f;;
  paint) python fine/paint.py copperwarden_n hat $d 2>&1 | f;;
  look) bash legs_l/bl.sh --python fine/look.py -- $O/look/h hat copperwarden_f ${L:-copperwarden_n} 2>&1 | f; bash $O/hs.sh;;
esac; done
