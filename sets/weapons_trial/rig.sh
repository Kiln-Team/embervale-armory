#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# The bow, staff and wand on the game weapons' joints (weights from the nearest point of the game's own mesh; the
# mesh stays where make_weapons.py put it): glb/<key>.glb -> glb/<key>_rigged.glb
set -euo pipefail
HERE="$(cd "$(dirname "$0")/${SET:-.}" && pwd)"
B="$GEAR_BLENDER"
T="$GEAR_EMF/blender"
for k in ${*:-bow staff wand}; do
  "$B" --background --factory-startup --python "$T/rebind_to_rig.py" -- "$(cygpath -w "$HERE/../../fit/game_wpn_${k}_01.glb")" "$(cygpath -w "$HERE/glb/$k.glb")" "$(cygpath -w "$HERE/glb/${k}_rigged.glb")" --in-place 2>&1 | grep "REBIND\|Error\|Traceback" || echo "$k: no REBIND line"
done
