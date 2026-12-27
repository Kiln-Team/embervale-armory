#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# The game's texture levels from make_mace.py's pictures: tex/albedo_mipNN.png, normal_mipNN.png (1024) and the
# emissive levels as BC6H float blocks (emissive_mipNN.bc6h, with 8-bit emissive_mipNN.png beside them for viewing).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
B="$GEAR_BLENDER"
T="$GEAR_EMF/blender"
SRC="$HERE/../meshy_text/M4_armillary_sun/tex2/01a2a438-e2d0-7654-9c2c-410ebd6b8611"
rm -rf "$HERE/tex"; mkdir -p "$HERE/tex"
"$B" --background --factory-startup --python "$T/texture_mips.py" -- "$(cygpath -w "$HERE/tex_src/base_color.png")" "$(cygpath -w "$HERE/tex")" --size 1024 | grep MIPS
"$B" --background --factory-startup --python "$T/material_maps.py" -- "$(cygpath -w "$HERE/tex")" --normal "$(cygpath -w "${SRC}_tex0_normal.png")" --size 1024 | tail -3
python "$HERE/emissive_bc6h.py" "$(cygpath -w "$HERE/tex_src/emissive_linear.npy")" "$(cygpath -w "$HERE/tex")" --size 1024
ls "$HERE/tex" | wc -l
