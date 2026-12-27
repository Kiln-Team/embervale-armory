#!/bin/bash
# kit3/textures.sh <set ...>: the game's texture levels of every painted piece of these sets; helm and chest at 2048, the rest at 1024
cd "$(dirname "$0")/../noon_lion" || exit 1
for s in "$@"; do
  big=(); small=(); for d in ../$s/tex_src/*/; do k=$(basename $d); case $k in helm|hood|hat|chest) big+=($k);; *) small+=($k);; esac; done
  SET=../$s SIZE=2048 bash build_textures.sh ${big[@]}; SET=../$s bash build_textures.sh ${small[@]}; echo "TEXTURES $s"
done
