#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# Stages a copy of the game's data outside the game folder (its own stage, _gear_stage_npc), applies a patch mod to the
# copy, then makes the patched copy the stage's base and runs an export mod on it, to read back what the patch wrote.
# Nothing in the game folder is written. Usage: stage_patch_readback_npc.sh <patch mod folder> <export mod folder> <export dir>
set -uo pipefail
GAME="$GEAR_GAME"
EMM="$GEAR_EMM"
MOD="$1"; PROBE="$2"; OUT="$3"
STAGE="${GEAR_STAGE}_npc"
mkdir "$STAGE" || { echo "the stage folder exists: another run may be using it" >&2; exit 1; }; mkdir -p "$STAGE/mods" "$OUT"
kfc="$GAME/enshrouded.kfc"; res="$GAME/enshrouded.kfc_resources"
[ -f "$kfc.bak" ] && kfc="$kfc.bak"
[ -f "$res.bak" ] && res="$res.bak"
cp "$kfc" "$STAGE/enshrouded.kfc"
cp "$res" "$STAGE/enshrouded.kfc_resources"
cp "$GAME/enshrouded.exe" "$STAGE/enshrouded.exe"
source $GEAR_ROOT/tools/link_dats.sh; link_dats "$GAME" "$STAGE" || exit 1; trap 'check_dats "$GAME"; rm -rf "$STAGE"' EXIT
cp -r "$MOD" "$STAGE/mods/"
"$EMM" run -g "$(cygpath -w "$STAGE")" --patch > "$OUT/patch_log.txt" 2>&1
echo "emm patch exit $?"
grep -E "TRY|ids |  |ERROR|WARN|error" "$OUT/patch_log.txt" | sed 's/\x1b\[[0-9;]*m//g' | cut -c1-600
ls -la "$STAGE" | grep -E "kfc"
# the patched files become the base of the second run
rm -f "$STAGE"/*.bak; rm -rf "$STAGE/.cache" "$STAGE/mods"; mkdir -p "$STAGE/mods"
cp -r "$PROBE" "$STAGE/mods/"
"$EMM" run -g "$(cygpath -w "$STAGE")" --export --export-directory "$(cygpath -w "$OUT")" 2>&1 | tail -3
echo "emm export exit ${PIPESTATUS[0]}"
rm -rf "$STAGE"
echo "stage removed"
