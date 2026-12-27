#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# lapis_g/go.sh <set> [make|tex|fine|look ...]: a "_g" glove from its scripts to its sheets (all four steps by default). One Blender at a time.
# sheets in $GEAR_WORK/helpers/gloves: <set>_raw.png (straight from tex.py), <set>_after.png, <set>.png (before above, after below)
cd "$(dirname "$0")/.."; s=$1; shift; g=${s}_g; H=$GEAR_WORK/helpers/gloves; export PYTHONPATH=$GEAR_WORK/py
[ -e ${g}_f ] || { mkdir -p $GEAR_WORK/fine/${g}_f; cmd //c "mklink /J ${g}_f $GEAR_WORK_W\\fine\\${g}_f" >/dev/null; }; mkdir -p ${g}_f/work
B0=$GEAR_BLENDER
for k in ${@:-make tex fine look}; do
  if tasklist //FI "IMAGENAME eq enshrouded.exe" | grep -qi enshrouded.exe; then N="nice -n 6"; export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1; else N=; unset NUMBA_NUM_THREADS OMP_NUM_THREADS OPENBLAS_NUM_THREADS MKL_NUM_THREADS; fi; unset THREADS        # the game runs: bl.sh holds back Blender, this the painters
  BL="bash lapis_g/bl.sh"; case $k in
  make) $BL -b --factory-startup --python $g/make.py 2>&1 | grep -E "^G |Error|line [0-9]+, in" | cut -c1-900;;
  tex) $N python $g/tex.py 2>&1 | grep -E "^GPAINT|Error|line [0-9]+, in" || exit 1;;
  raw) bash lapis_g/look_g.sh $g $H/${s}_raw.png ${PX:-500};;
  fine) python lapis_g/settings_g.py $s && $N bash lapis_g/fine_g.sh $g ${g}_f $H/${s}_fine.png hands || exit 1; [ -d ${s}_b ] && { $BL -b --factory-startup --python lapis_g/join_g.py -- $s hands 2>&1 | grep -E "^JOIN|Error|line [0-9]+, in"; };;
  look) [ -f $H/${s}_before.png ] || TS=1024 bash lapis_g/look_g.sh ${s}_f $H/${s}_before.png ${PX:-500}; TS=1024 bash lapis_g/look_g.sh ${g}_f $H/${s}_after.png ${PX:-500}
    python - $H/${s} <<'P'
import sys
from PIL import Image
a, b = (Image.open(sys.argv[1] + x).convert("RGB") for x in ("_before.png", "_after.png")); b = b if a.size == b.size else b.resize(a.size); s = Image.new("RGB", (a.size[0], a.size[1] * 2)); s.paste(a, (0, 0)); s.paste(b, (0, a.size[1])); s.save(sys.argv[1] + ".png")
P
  ;; esac; done
