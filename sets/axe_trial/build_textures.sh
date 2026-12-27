#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# The game's texture levels from make_axe.py's pictures: tex/albedo_mipNN.png, normal_mipNN.png (1024) and the
# emissive levels as BC6H float blocks (emissive_mipNN.bc6h, with 8-bit emissive_mipNN.png beside them for viewing).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
B="$GEAR_BLENDER"
T="$GEAR_EMF/blender"
SRC="$HERE/../meshy_text/A3_howler_axe/tex1/01a2a3c8-3993-7588-9527-f00598469226"
rm -rf "$HERE/tex" "$HERE/work/emis_tmp"; mkdir -p "$HERE/tex"
"$B" --background --factory-startup --python "$T/texture_mips.py" -- "$(cygpath -w "$HERE/tex_src/base_color.png")" "$(cygpath -w "$HERE/tex")" --size 1024 | grep MIPS
"$B" --background --factory-startup --python "$T/material_maps.py" -- "$(cygpath -w "$HERE/tex")" --normal "$(cygpath -w "${SRC}_tex0_normal.png")" --size 1024 | tail -3
python "$HERE/emissive_bc6h.py" "$(cygpath -w "$HERE/tex_src/emissive_linear.npy")" "$(cygpath -w "$HERE/tex")" --size 1024
ls "$HERE/tex" | wc -l
