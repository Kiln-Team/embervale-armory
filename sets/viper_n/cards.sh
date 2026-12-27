#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# viper_n/cards.sh <set ...>: head + chest of each set from the front in the same light -> $GEAR_WORK/scratch/round_n/cards/<set>_card.png
cd "$(dirname "$0")/.."; O=$GEAR_WORK/scratch/round_n/cards; mkdir -p $O
for s in "$@"; do d=$s; [ $s = noonlion ] && d=noon_lion; HF=; for x in _m _f; do for p in helm hood hat cap pelt; do [ -z "$HF" ] && [ -f $d$x/glb/${p}_rigged.glb ] && { HF=$d$x; H=$p; }; done; done
for i in $(seq 40); do m=$(powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory/1MB)" | tr -d '\r'); [ "$m" -ge 12 ] && break; sleep 20; done
NOLIMBS=1 bash lapis_g/bl.sh -t 3 -b --factory-startup --python viper_n/view.py -- $d $HF $H ${d}_f $O/$s card 600 2>&1 | grep -E "^VIEW|Error|line [0-9]+, in" | sed "s/^/$s /"; done
