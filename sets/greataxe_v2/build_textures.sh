#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# tex/greataxe2: albedo and normal levels at 1024 (the emissive map goes to make_mod.py as tex_src/greataxe2/emissive_linear.npy)
set -euo pipefail
cd "$(dirname "$0")"; k=greataxe2
B="$GEAR_BLENDER"; T="$GEAR_EMF/blender"
H="$(cygpath -m "$PWD")"; S="$H/../meshy_text/G3_twin_howler_greataxe/mesh2_tex2/01a2a540-b39e-73f9-9d25-f9a085fd9664"
rm -rf tex/$k; mkdir -p tex/$k
"$B" --background --factory-startup --python "$T/texture_mips.py" -- "$H/tex_src/$k/base_color.png" "$H/tex/$k" --size 1024 | grep MIPS
"$B" --background --factory-startup --python "$T/material_maps.py" -- "$H/tex/$k" --normal "${S}_tex0_normal.png" --size 1024 | tail -1
ls tex/$k | wc -l
