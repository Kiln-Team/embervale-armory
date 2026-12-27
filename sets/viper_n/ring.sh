#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# viper_n/ring.sh <set> <head piece> <views> [size]: the _n chest and head (the rest from _f); POSE=bend|fore|out
cd "$(dirname "$0")/.."; s=$1; H=$2; for x in _n _n/src _m _f; do [ -f $s$x/glb/${H}_rigged.glb ] && { HF=$s$x; break; }; done; for x in _n _n/src _f; do [ -f $s$x/glb/chest_rigged.glb ] && { CF=$s$x; break; }; done; [ $CF = ${s}_n ] && [ -d ${s}_n/src/work ] && cp -u ${s}_n/src/work/chest_soft.npz ${s}_n/work/; export LIMBS_NEW=1
for i in $(seq 40); do m=$(powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory/1MB)" | tr -d '\r'); [ "$m" -ge 12 ] && break; sleep 20; done; [ "$m" -ge 12 ] || exit 1
bash lapis_g/bl.sh -t 3 -b --factory-startup --python viper_n/view.py -- $s $HF $H $CF $GEAR_WORK/scratch/round_n/$s/new${POSE:+_$POSE} $3 ${4:-900} 2>&1 | grep -E "^VIEW|Error|line [0-9]+, in"
