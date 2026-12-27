#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# fine/fur.sh <set>_v2 <set> <piece ...>: builds the pieces of a set again with the finer fur, into <set>_fur (in the working folder); FUR=3: strands a tuft (5); the pictures are the old ones
cd "$(dirname "$0")/.."; src=$1; dst=$2_fur; shift 2; BL=$GEAR_BLENDER; E_=$GEAR_WORK/fine/$dst
[ -e $dst ] || { mkdir -p $E_; cmd //c "mklink /J $dst $GEAR_WORK_W\\fine\\$dst" >/dev/null; }
mkdir -p $dst/glb $dst/work $dst/tex_src; cp $src/*.py $src/guids.json $dst/
for p in "$@"; do cp -r $src/tex_src/$p $dst/tex_src/; for t in 1 2 3; do rm -f $dst/glb/${p}_rigged.glb; FUR=${FUR:-1} $BL -b --factory-startup --python $dst/make.py -- $p 2>&1 | grep -E "Error|line [0-9]+, in|triangles|tris" | cut -c1-200; [ -f $dst/glb/${p}_rigged.glb ] && break; done; ls -la $dst/glb/${p}_rigged.glb $src/glb/${p}_rigged.glb | awk '{print $5,$9}'; done
