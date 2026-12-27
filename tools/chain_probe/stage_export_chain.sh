#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# Stages a read-only copy of the game's data (vanilla .bak files when there, hard links to the .dat files) outside the
# game folder, runs an EML export mod there and removes the stage. Usage: stage_export.sh <mod folder> <export dir>
set -euo pipefail
GAME="$GEAR_GAME"
EMM="$GEAR_EMM"
MOD="$1"; OUT="$2"
STAGE="${GEAR_STAGE}_chain"
mkdir "$STAGE" || { echo "the stage folder exists: another run may be using it" >&2; exit 1; }; mkdir -p "$STAGE/mods" "$OUT"
kfc="$GAME/enshrouded.kfc"; res="$GAME/enshrouded.kfc_resources"
[ -f "$kfc.bak" ] && kfc="$kfc.bak"
[ -f "$res.bak" ] && res="$res.bak"
cp "$kfc" "$STAGE/enshrouded.kfc"
cp "$res" "$STAGE/enshrouded.kfc_resources"
cp "$GAME/enshrouded.exe" "$STAGE/enshrouded.exe"
source $GEAR_ROOT/tools/link_dats.sh; link_dats "$GAME" "$STAGE" || exit 1; trap 'check_dats "$GAME"; rm -rf "$STAGE"' EXIT
cp -r "$MOD" "$STAGE/mods/"
"$EMM" run -g "$(cygpath -w "$STAGE")" --export --export-directory "$(cygpath -w "$OUT")" 2>&1 | tail -40
echo "emm exit ${PIPESTATUS[0]}"
cp "$STAGE/.cache/lua/types.lua" "$OUT/types.lua" 2>/dev/null || find "$STAGE" -name "types.lua" -exec cp {} "$OUT/" \;
rm -rf "$STAGE"
echo "stage removed"
