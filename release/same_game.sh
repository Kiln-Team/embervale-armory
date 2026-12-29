#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../settings.sh"
# bash same_game.sh <out dir> <pack a> <pack b> : both packs through the real loader on a staged copy of the game's data, side by side (two stages; needs about 12 GB on C and 30 GB of free memory); the checksums of everything the loader wrote stand in <out dir>/<a|b>.txt and are compared.
# For a change that must not change the game's data (a faster content library). Not beside a game:  About 5 minutes a pack.
set -euo pipefail
GAME="$GEAR_GAME"; EMM="$GEAR_EMM"; HERE="$(cd "$(dirname "$0")" && pwd)"; OUT="$1"; mkdir -p "$OUT"; source "$HERE/../tools/link_dats.sh"
kfc="$GAME/enshrouded.kfc"; res="$GAME/enshrouded.kfc_resources"; [ -f "$kfc.bak" ] && kfc="$kfc.bak"; [ -f "$res.bak" ] && res="$res.bak"
one() {
	local STAGE="${GEAR_STAGE}_$1"
	mkdir "$STAGE" || { echo "the stage folder exists: another run may be using it" >&2; exit 1; }; trap "check_dats '$GAME'; rm -rf '$STAGE'" EXIT; mkdir "$STAGE/mods"
	cp "$kfc" "$STAGE/enshrouded.kfc"; cp "$res" "$STAGE/enshrouded.kfc_resources"; cp "$GAME/enshrouded.exe" "$STAGE/"; link_dats "$GAME" "$STAGE" || exit 1; ls "$STAGE" | sort > "$OUT/given_$1.txt"
	cp -r "$2" "$STAGE/mods/emf_embervale_armory"; local t=$SECONDS; "$EMM" run -g "$(cygpath -w "$STAGE")" --patch > "$OUT/$1.log" 2>&1 || { tail -20 "$OUT/$1.log"; exit 1; }; echo "$1: $2, $((SECONDS - t)) s"; tail -3 "$OUT/$1.log"
	(cd "$STAGE"; { echo enshrouded.kfc; echo enshrouded.kfc_resources; ls | sort | comm -13 "$OUT/given_$1.txt" - | grep -v '\.bak$'; } | while read -r f; do [ -f "$f" ] && sha256sum "$f"; done) > "$OUT/$1.txt"; cp "$STAGE/enshrouded.kfc" "$OUT/$1.kfc"; cp "$STAGE/enshrouded.kfc_resources" "$OUT/$1.kfc_resources"
	check_dats "$GAME"; rm -rf "$STAGE"; trap - EXIT
}
(one a "$2") & A=$!; (one b "$3") & B=$!; wait $A; wait $B; # the loader writes some lists in a random order, so the index files never have the same checksum: samegame reads both record by record
(cd "$HERE/samegame"; CARGO_TARGET_DIR=$GEAR_WORK/samegame/target CARGO_BUILD_JOBS=4 cargo run -q --release -- "$(cygpath -m "$OUT")" a b 2>/dev/null) | tee "$OUT/same.txt"; grep "enshrouded_0" "$OUT/a.txt" | diff - <(grep "enshrouded_0" "$OUT/b.txt")
grep -q "contents the same: true" "$OUT/same.txt" && grep -q "different: 0, only in b: 0" "$OUT/same.txt" && echo "THE SAME: every record and every content"
