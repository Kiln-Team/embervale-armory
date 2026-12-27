#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../settings.sh"
# same_data.sh: applies sets_v1/mod and release/mod with EML to two fresh stage copies, one after the other, and compares the game data files they give.
set -uo pipefail; cd "$(dirname "$0")"; mkdir -p work
G=$GEAR_GAME; ST=$GEAR_STAGE; EMM=$GEAR_EMM
source ../tools/link_dats.sh
for v in ${@:-text binary}; do
  mkdir "$ST" || { echo "the stage folder is in use"; exit 1; }; mkdir "$ST/mods"
  for f in enshrouded.kfc enshrouded.kfc_resources; do s="$G/$f"; [ -f "$s.bak" ] && s="$s.bak"; cp "$s" "$ST/$f"; done; cp "$G/enshrouded.exe" "$ST/"
  link_dats "$G" "$ST" || exit 1
  M=mod; [ $v = text ] && M=../sets/sets_v1/mod
  cp -rl $M "$ST/mods/sets_v1"; t=$SECONDS
  "$EMM" run -g "$(cygpath -w $ST)" --patch > work/$v.log 2>&1; echo "$v: exit $?, $((SECONDS-t)) s, $(grep -aoE 'Applied [0-9]+ patches' work/$v.log), errors $(grep -acE 'ERROR|panick' work/$v.log), not added $(grep -ac 'not added' work/$v.log)"
  (cd "$ST" && for f in enshrouded.kfc enshrouded.kfc_resources $(ls | grep -E '_0(5[6-9]|[6-9][0-9])\.dat$'); do [ -s $f ] && sha256sum $f; done) > work/$v.sum; du -shc $ST/enshrouded_05[6-9].dat $ST/enshrouded_06*.dat 2>/dev/null | tail -1
  cp $ST/enshrouded.kfc work/$v.kfc; cp $ST/enshrouded.kfc_resources work/$v.res
  check_dats "$G"; rm -rf $GEAR_STAGE
done
diff work/text.sum work/binary.sum && echo "THE SAME game data"; cat work/binary.sum
