#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# The game's texture levels of the named pieces (default: helm) from tex_src/<piece>/: tex/<piece>/. SET=../greenwood: that set's
set -euo pipefail
HERE="$(cd "$(dirname "$0")/../${SET}" && pwd)"; W="$(cygpath -m "$HERE")"
B="$GEAR_BLENDER"; T="$GEAR_EMF/blender"
for k in ${*:-helm}; do
  mkdir -p "$HERE/tex/$k" "$HERE/work"
  nice -n 19 "$B" -t 3 -b --factory-startup --python "$T/texture_mips.py" -- "$W/tex_src/$k/base_color.png" "$W/tex/$k" --size ${SIZE:-1024} 2>&1 | grep "MIPS\|Error"
  nice -n 19 "$B" -t 3 -b --factory-startup --python "$T/material_maps.py" -- "$W/tex/$k" --normal "$W/tex_src/$k/normal.png" --size ${SIZE:-1024} --roughness "$W/tex_src/$k/roughness.png" --metallic "$W/tex_src/$k/metallic.png" --material-size 1024 2>&1 | grep "MAPS\|Error"
done
wait
