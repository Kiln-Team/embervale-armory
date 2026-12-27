#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# build.sh [--no-icons] [icons only for these keys ...]
# Icons (render_icon.py, as the Flameguard's), sheet, pack files, mod/.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
B="$GEAR_BLENDER"
T="$GEAR_EMF"
if [ "${1:-}" != "--no-icons" ]; then
  python -c "
import gen_pack as g
import sys
for w in g.WEAPONS:
  if len(sys.argv) == 1 or w['key'] in sys.argv[1:]: print(w['key'], (w['model'].get('glb') or w['model']['chain_glb']).replace('_rigged', ''), w['icon'])" "$@" | tr -d '\r' | while read -r key glb opts; do
    rm -rf "icons/${key:?}"
    "$B" -b --factory-startup --python "$T/blender/render_icon.py" -- "$glb" "$(cygpath -m "$HERE")/icons/$key" $opts < /dev/null 2>&1 | grep "render_icon:\|Error" || true
  done
  python icon_sheet.py
fi
python gen_pack.py
luajit -bl sets_v1_content.lua > /dev/null                            # a syntax error stops the build here
# a name the script never defined stops the whole pack in the game: only Lua's and EML's own globals may be read
UNKNOWN=$(luajit -bl sets_v1_content.lua | grep -oE 'G(GET|SET) .*; "[A-Za-z_0-9]+"' | grep -oE '"[A-Za-z_0-9]+"' | tr -d '"' | sort -u | grep -vxE 'assert|error|game|ipairs|pairs|loader|math|print|require|string|table|tonumber|tostring|type|pcall|select' || true)
[ -z "$UNKNOWN" ] || { echo "unknown globals in the script: $UNKNOWN"; exit 1; }
export EMF_TEXTURE_CACHE="$(cygpath -m "$HERE")/work/texcache"; mkdir -p "$EMF_TEXTURE_CACHE"   # encoded textures are kept; those not used for a week go
python "$T/make_mod.py" sets_v1.json
find "$EMF_TEXTURE_CACHE" -name "*.z" -mtime +7 -delete
du -sh mod
