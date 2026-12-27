#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# lapis_g/bl.sh <blender arguments>: looks for the game before every start. While enshrouded.exe runs: two threads, below normal priority, and only when no other background Blender works
B=$GEAR_BLENDER; game(){ tasklist //FI "IMAGENAME eq enshrouded.exe" | grep -qi enshrouded.exe; }
others(){ powershell -NoProfile -c "@(Get-CimInstance Win32_Process -Filter \"name='blender.exe'\" | ? { \$_.CommandLine -match 'factory-startup' }).Count" | tr -d '\r'; }
while game && [ "$(others)" != 0 ]; do sleep 6; done
if game; then export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1; exec nice -n 6 "$B" -t 2 "$@"; fi
exec "$B" "$@"
