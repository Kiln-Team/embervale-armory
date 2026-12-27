#!/usr/bin/env bash
# link_dats <game folder> <stage folder>   (source this file)
# Hard-links ONLY the vanilla containers into a stage. A hard link IS the game's file: a container that a loader wrote
# (enshrouded_056.dat and up while mods are applied) must never be linked, or EML's --patch in the stage overwrites the
# live one. Refuses when the vanilla index is not the known build's, because then the
# number of vanilla containers is unknown. check_dats <game folder> afterwards fails if any linked file changed.
VANILLA_KFC_BYTES=9469952   # enshrouded.kfc of build 1326332
VANILLA_DATS=56             # enshrouded_000.dat .. enshrouded_055.dat
_dat_state(){ local i; for ((i=0;i<VANILLA_DATS;i++)); do stat -c '%n %s %Y' "$1/$(printf 'enshrouded_%03d.dat' $i)" || return 1; done; }
link_dats(){
  local size i f
  size=$(stat -c %s "$2/enshrouded.kfc") || return 1
  [ "$size" = "$VANILLA_KFC_BYTES" ] || { echo "link_dats: the staged enshrouded.kfc is $size bytes, not the known vanilla $VANILLA_KFC_BYTES: refusing" >&2; return 1; }
  for ((i=0;i<VANILLA_DATS;i++)); do f=$(printf 'enshrouded_%03d.dat' $i); ln "$1/$f" "$2/$f" || return 1; done
  DAT_STATE=$(_dat_state "$1")
}
check_dats(){ [ "$(_dat_state "$1")" = "$DAT_STATE" ] || { echo "check_dats: A GAME CONTAINER CHANGED DURING THE STAGE RUN" >&2; return 1; }; }
