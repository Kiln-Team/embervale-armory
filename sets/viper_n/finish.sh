#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# viper_n/finish.sh <set> <piece ...>: <set>_n (its make.py has painted it already, fine.sh would cut its borders and dirt a second time) as the finished folder <set>_n_f, in the working folder like the others; then fine/build.sh
cd "$(dirname "$0")/.."; s=$1; shift; d=${s}_n_f; [ -e $d ] || { mkdir -p $GEAR_WORK/fine/$d; cmd //c "mklink /J $d $GEAR_WORK_W\\fine\\$d" >/dev/null; }
for p in "$@"; do mkdir -p $d/glb $d/work $d/tex_src/$p; cp ${s}_n/glb/${p}_rigged.glb $d/glb/; cp ${s}_n/tex_src/$p/* $d/tex_src/$p/; [ $p = chest ] && for f in chest_soft.npz chest_chains.json; do cp ${s}_f/work/$f $d/work/; cp ${s}_f/work/$f ${s}_n/work/; done; done
NOICONS=1 PARTS=$(IFS="|"; echo "$*") bash fine/build.sh ${s}_n
