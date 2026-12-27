#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# glacierheart_n/finish.sh <set> [hands]: <set>_n (its own make.py has painted it already: fine.sh would cut its borders and dirt a second time) as the finished folder <set>_n_f, in the working folder like the others; then fine/build.sh
cd "$(dirname "$0")/.."; s=$1; d=${s}_n_f; [ -e $d ] || { mkdir -p $GEAR_WORK/fine/$d; cmd //c "mklink /J $d $GEAR_WORK_W\\fine\\$d" >/dev/null; }
mkdir -p $d/glb $d/work $d/tex_src/chest; cp ${s}_n/glb/chest_rigged.glb $d/glb/; cp ${s}_n/tex_src/chest/* $d/tex_src/chest/; for f in chest_soft.npz chest_chains.json; do [ -f ${s}_f/work/$f ] && cp ${s}_f/work/$f $d/work/ && cp ${s}_f/work/$f ${s}_n/work/; done
if [ "$2" = hands ]; then mkdir -p $d/tex_src/hands; cp ${s}_n/glb/hands_rigged.glb $d/glb/; cp ${s}_n/tex_src/hands/* $d/tex_src/hands/; NOICONS=1 PARTS=hands bash fine/build.sh ${s}_n; exit; fi
NOICONS=1 PARTS=chest bash fine/build.sh ${s}_n
