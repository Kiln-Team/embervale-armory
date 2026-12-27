#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# legs_l/bl.sh <blender arguments>: waits until 15 GB of commit memory and 8 GB on C are free, then runs one headless Blender
while :; do r=$(powershell -NoProfile -c '$o=Get-CimInstance Win32_OperatingSystem; [int]($o.FreeVirtualMemory/1MB); [int]((Get-PSDrive C).Free/1GB)' | tr -d '\r' | tr '\n' ' '); set -- "$@"; m=${r%% *}; c=$(echo $r | cut -d' ' -f2); [ "$m" -ge 15 ] && [ "$c" -ge 8 ] && break; echo "WAIT commit $m GB, C $c GB"; sleep 20; done
exec $GEAR_BLENDER -b --factory-startup "$@"
