#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# ref_check.sh [filler sizes]   How many of EML's 1,000,000 Lua references the pack holds: a filler mod (work/fill) takes references until EML stops,
# once alone and once after mod/, on a stage copy; the difference is the pack's.   Logs: work/ref_*.txt
set -uo pipefail
cd "$(dirname "$0")"
GAME="$GEAR_GAME"
EMM="$GEAR_EMM"
until mkdir $GEAR_STAGE 2>/dev/null; do echo "the stage folder is in use, waiting"; sleep 20; done
trap 'rm -rf $GEAR_STAGE; echo "stage removed"' EXIT
STAGE="$GEAR_STAGE"
mkdir "$STAGE/mods"
cp "$GAME/enshrouded.kfc.bak" "$STAGE/enshrouded.kfc"
cp "$GAME/enshrouded.kfc_resources.bak" "$STAGE/enshrouded.kfc_resources"
cp "$GAME/enshrouded.exe" "$STAGE/enshrouded.exe"
source $GEAR_ROOT/tools/link_dats.sh; link_dats "$GAME" "$STAGE" || exit 1; trap 'check_dats "$GAME"; rm -rf "$STAGE"' EXIT
# The filler runs first, so its size is fixed and the question is whether the pack still fits behind it.
for n in ${*:-700000 660000 620000}; do
  rm -rf "$STAGE/mods"; mkdir "$STAGE/mods"; cp -r work/fill "$STAGE/mods/aa_ref_fill"; cp -rl mod "$STAGE/mods/sets_v1"
  sed -i "s/for i = 1, [0-9]* do/for i = 1, $n do/" "$STAGE/mods/aa_ref_fill/src/mod.lua"
  "$EMM" run -g "$(cygpath -w "$STAGE")" --patch > "work/ref_$n.txt" 2>&1; r=$?
  echo "filler $n: exit $r, pack fits: $(grep -q 'Applied' "work/ref_$n.txt" && echo "yes, it needs less than $((1000000 - n))" || echo no) (filler first: $(grep -a -n 'FILL start' "work/ref_$n.txt" | cut -d: -f1))"
  for f in enshrouded.kfc enshrouded.kfc_resources; do cp "$GAME/$f.bak" "$STAGE/$f"; done; rm -f "${STAGE:?}"/*.bak; rm -rf "$STAGE/.cache"
done
