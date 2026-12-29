#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# q.sh <piece> <size> <views>: near pictures -> $GEAR_WORK/ivoryrook/q_<piece>.jpg
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; p=$1; n=$2; shift 2; g=glb/${p}_rigged.glb; case $p in sword|shield) g=glb/$p.glb;; esac
$GEAR_BLENDER -t 3 -b --factory-startup --python quick.py -- $g tex_src/$p $GEAR_WORK/ivoryrook/q_$p.jpg $n "$@" 2>&1 | grep -E "Error|line [0-9]+, in"
exit 0
