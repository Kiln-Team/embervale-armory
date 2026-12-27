#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../settings.sh"
# run_export.sh <export mod folder> <output folder>: runs a read-only EML export mod on a copy of the unpatched game data (the one stage folder)
set -euo pipefail
MOD="$(cd "$1" && pwd)"; mkdir -p "$2"; OUT="$(cd "$2" && pwd)"
GAME="$GEAR_GAME"; STAGE="$GEAR_STAGE"; EMM="$GEAR_EMM"
until mkdir "$STAGE" 2>/dev/null; do echo "the stage folder is in use, waiting"; sleep 20; done
trap 'rm -rf "$STAGE"' EXIT
mkdir "$STAGE/mods"
for f in enshrouded.kfc enshrouded.kfc_resources; do s="$GAME/$f"; [ -f "$s.bak" ] && s="$s.bak"; cp "$s" "$STAGE/$f"; done
cp "$GAME/enshrouded.exe" "$STAGE/"
source "$(dirname "${BASH_SOURCE[0]}")/link_dats.sh"; link_dats "$GAME" "$STAGE" || exit 1; trap 'check_dats "$GAME"; rm -rf "$STAGE"' EXIT
cp -r "$MOD" "$STAGE/mods/"
"$EMM" run -g "$(cygpath -w "$STAGE")" --export --export-directory "$(cygpath -w "$OUT")" > "$OUT/log.txt" 2>&1 || echo "emm export FAILED: $?"
sed -i 's/\x1b\[[0-9;]*m//g' "$OUT/log.txt"; tail -3 "$OUT/log.txt" | cut -c1-400
