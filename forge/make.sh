#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../settings.sh"
# make.sh <step ...>: the forge from nothing to a trial pack; steps in order: all (= mesh uv bake) pictures glb levels icon pack lods
# (mesh and uv run on the processor, bakes on the graphics card, each step under five minutes)
set -eo pipefail; cd "$(dirname "$0")"; S=$GEAR_WORK/forge; W=$S/work; GEAR=$GEAR_EMF
b() { bash run.sh "$@" 2>&1 | tee "$W/last.log" | grep -E "^(FORGE|AREA|ISLANDS|UV|BAKED|ICON|material_maps|texture_mips)|Error|Traceback|error:" || true; if grep -q Traceback "$W/last.log"; then tail -20 "$W/last.log"; exit 1; fi; }
for s in "$@"; do case $s in
  all) b --factory-startup --python build_forge.py --python bake_forge.py -- $W uv,ao,normal,colour,mrc,glow ;;      # mesh, uv and bake in one go
  mesh) b --factory-startup --python build_forge.py -- $W ;;
  uv) b $W/forge_mesh.blend --python bake_forge.py -- $W uv,ao,normal ;;
  bake) b $W/forge_bake.blend --python bake_forge.py -- $W colour,mrc,glow ;;
  bake=*) b $W/forge_bake.blend --python bake_forge.py -- $W ${s#bake=} ;;
  pictures) python bake_forge.py $W $S/tex_src ;;
  glb) b $W/forge_bake.blend --python finish_forge.py -- $W $S/tex_src ;;
  see) SHOT="$W/game forge ${VIEWS:-tq,front,anvil,mouth} ${TIME_OF_DAY:-day}" b $W/forge_bake.blend --python finish_forge.py --python shot.py -- $W $S/tex_src ;;     # glb, then pictures of it
  levels) mkdir -p $S/tex/forge; T=$S/tex_src; b --factory-startup --python $GEAR/blender/texture_mips.py -- $T/base_color.png $S/tex/forge --size 2048
          b --factory-startup --python $GEAR/blender/material_maps.py -- $S/tex/forge --normal $T/normal.png --size 2048 --roughness $T/roughness.png --metallic $T/metallic.png --ao $T/ao.png --material-size 1024 ;;
  icon) b $W/forge_game.blend --python icon.py -- icon ;;
  pack) python turn.py $W/forge.glb $W/forge_turned.glb; sed "s#\$GEAR_WORK#$GEAR_WORK#g" forge.json > forge.local.json; PYTHONDONTWRITEBYTECODE=1 python $GEAR/make_mod.py forge.local.json; MOCK_EMISSIVE=1 lua forge_mock.lua $GEAR/mock_eml.lua $S/mod/src | grep -v "arsenal\|sequence\|other-model" ;;
  lods) mkdir -p $S/compact/src $S/compact/bin; ls $S/mod/src > $S/mod/files.txt; (cd ../release; luajit compact.lua $S/mod $S/compact); cp $S/mod/mod.json $S/compact/; (cd ../release; LOCKS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$GEAR_WORK/py python lods.py $S/compact $S/compact flameguard_forge) ;;
esac; done
