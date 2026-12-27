#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# The offline check: applies mod/ with EML to a copy of the game's data in the one stage folder, then reads the patched
# copy back (readback/) and compares it with gen_pack.py's table (check_readback.py). The stage is removed afterwards.
# stage_check.sh     Waits while another check uses the stage folder. Logs: work/stage/
set -euo pipefail
cd "$(dirname "$0")"
GAME="$GEAR_GAME"
EMM="$GEAR_EMM"
OUT="$PWD/work/stage"; mkdir -p "$OUT"
until mkdir $GEAR_STAGE 2>/dev/null; do echo "the stage folder is in use, waiting"; sleep 20; done
trap 'rm -rf $GEAR_STAGE; echo "stage removed"' EXIT
STAGE="$GEAR_STAGE"
mkdir "$STAGE/mods"
kfc="$GAME/enshrouded.kfc"; res="$GAME/enshrouded.kfc_resources"
[ -f "$kfc.bak" ] && kfc="$kfc.bak"
[ -f "$res.bak" ] && res="$res.bak"
cp "$kfc" "$STAGE/enshrouded.kfc"
cp "$res" "$STAGE/enshrouded.kfc_resources"
cp "$GAME/enshrouded.exe" "$STAGE/enshrouded.exe"
source $GEAR_ROOT/tools/link_dats.sh; link_dats "$GAME" "$STAGE" || exit 1; trap 'check_dats "$GAME"; rm -rf "$STAGE"' EXIT
M=mod; [ -d mod ] || M=../../release/mod                                   # the text form, or the compact one when that is deleted
cp -rl $M "$STAGE/mods/sets_v1"                                      # hard links: the pack is only read
"$EMM" run -g "$(cygpath -w "$STAGE")" --patch > "$OUT/patch_log.txt" 2>&1 || echo "emm patch FAILED: exit $?"
sed -i 's/\x1b\[[0-9;]*m//g' "$OUT/patch_log.txt"
tail -1 "$OUT/patch_log.txt"
echo "errors and warnings:"; grep -E "ERROR|WARN|panick" "$OUT/patch_log.txt" | grep -v "Failed to canonicalize export" || echo "none"
# the patched files become the base of the second, reading run
rm -f "${STAGE:?}"/*.bak*
rm -rf $GEAR_STAGE/.cache $GEAR_STAGE/mods
mkdir "$STAGE/mods"
cp -r readback "$STAGE/mods/"
python items_lua.py > "$OUT/items.lua"
cp "$OUT/items.lua" "$STAGE/mods/readback/src/items.lua"
"$EMM" run -g "$(cygpath -w "$STAGE")" --export --export-directory "$(cygpath -w "$OUT")" > "$OUT/readback_log.txt" 2>&1 || echo "emm export FAILED: exit $?"
sed -i 's/\x1b\[[0-9;]*m//g' "$OUT/readback_log.txt"
grep -E "ERROR|readback: done" "$OUT/readback_log.txt" || true
python check_readback.py "$(cygpath -w "$OUT")"
