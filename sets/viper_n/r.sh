#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# viper_n/r.sh <set> <old|new> <view,view,...> [size]: pictures of the figure into $GEAR_WORK/scratch/round_n/<set>/<old|new>_<view>.png; waits for memory
cd "$(dirname "$0")/.."; s=$1; H=hood; HF=${s}_f; CF=${s}_f; [ $s = kintsugi ] && { H=helm; HF=kintsugi_m; }; O=$GEAR_WORK/scratch/round_n/$s; mkdir -p $O
[ $2 = new ] && { [ -f ${s}_n/glb/${H}_rigged.glb ] && HF=${s}_n; [ -f ${s}_n/glb/chest_rigged.glb ] && { CF=${s}_n; cp -u ${s}_n/src/work/chest_soft.npz ${s}_n/work/; }; export LIMBS_NEW=1; } || export OLD=1
for i in $(seq 40); do m=$(powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory/1MB)" | tr -d '\r'); [ "$m" -ge 12 ] && break; echo "waits, $m GB free"; sleep 30; done; [ "$m" -ge 12 ] || exit 1
bash lapis_g/bl.sh -t 3 -b --factory-startup --python viper_n/view.py -- $s $HF $H $CF $O/$2${POSE:+_$POSE} $3 ${4:-900} 2>&1 | grep -E "^VIEW|Error|line [0-9]+, in"
