#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# The seed's albedo and normal levels (the other models use the finished levels of ../axe_trial and ../weapons_trial).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
B="$GEAR_BLENDER"
T="$GEAR_EMF/blender"
S="$HERE/../meshy_text/R4_strangler_seed/tex1/01a2a4ba-dd01-74ca-a612-b7e8a69ed7ff_tex0"
mkdir -p "$HERE/tex/seed"
"$B" --background --factory-startup --python "$T/texture_mips.py" -- "$(cygpath -w "${S}_base_color.png")" "$(cygpath -w "$HERE/tex/seed")" --size 1024 | tail -3
"$B" --background --factory-startup --python "$T/material_maps.py" -- "$(cygpath -w "$HERE/tex/seed")" --normal "$(cygpath -w "${S}_normal.png")" --size 1024 | tail -3
