#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# The game's texture levels from make_weapons.py's pictures, per weapon: tex/<key>/albedo_mipNN.png, normal_mipNN.png
# (1024) and the emissive levels as BC6H float blocks (emissive_mipNN.bc6h, with 8-bit emissive_mipNN.png for viewing).
# build_textures.sh [key ...]   (no key: all)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
B="$GEAR_BLENDER"
T="$GEAR_EMF/blender"
KEYS="${*:-shield pick greataxe falchion flail staff wand knife bow sickle hatchet}"
one() {
  local k="$1"
  local src; src="$(python -c "import sys; sys.path.insert(0, sys.argv[1]); import weapon_config as c; w = c.WEAPONS[sys.argv[2]]; print('%s/%s/%s' % (w['folder'], w['sub'], w['id']))" "$(cygpath -w "$HERE")" "$k")"
  rm -rf "$HERE/tex/$k"; mkdir -p "$HERE/tex/$k"
  "$B" --background --factory-startup --python "$T/texture_mips.py" -- "$(cygpath -w "$HERE/tex_src/$k/base_color.png")" "$(cygpath -w "$HERE/tex/$k")" --size 1024 | grep MIPS
  "$B" --background --factory-startup --python "$T/material_maps.py" -- "$(cygpath -w "$HERE/tex/$k")" --normal "$(cygpath -w "$HERE/../meshy_text/${src}_tex0_normal.png")" --size 1024 | tail -1
  python "$HERE/emissive_bc6h.py" "$(cygpath -w "$HERE/tex_src/$k/emissive_linear.npy")" "$(cygpath -w "$HERE/tex/$k")" --size 1024 | tail -2
  echo "$k: $(ls "$HERE/tex/$k" | wc -l) files"
}
for k in $KEYS; do one "$k" > "$HERE/work/tex_$k.log" 2>&1 & done
wait
for k in $KEYS; do tail -4 "$HERE/work/tex_$k.log"; done
