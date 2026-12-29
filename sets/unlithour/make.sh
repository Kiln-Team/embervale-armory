#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# make.sh <step ...>: from the finished pieces (all.sh, cloak_tex.py, veil.py) to a trial pack, in order: levels soft icons pack mock lods check
set -eo pipefail; cd "$(dirname "$0")/.."; S=$GEAR_WORK/unlithour; TOOLS=$GEAR_EMF; D=unlithour_f; mkdir -p $S; export MSYS_NO_PATHCONV=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$GEAR_WORK/py; H=$(cygpath -m "$PWD")
b() { $GEAR_BLENDER -t 4 -b --factory-startup "$@" 2>&1 | tee $D/work/make.log | grep -E "^(REBIND|MIPS|MAPS|ICON|DRAW|texture_mips|material_maps)|Error|line [0-9]+, in" | cut -c1-200 || true; if grep -q Traceback $D/work/make.log; then tail -5 $D/work/make.log; exit 1; fi; }
for s in "$@"; do echo "== $s"; case $s in
  levels) for p in ${PIECES:-helm chest hands legs feet cloak staff}; do z=1024; [ $p = chest ] && z=2048; T=$D/tex_src/$p; [ $D/tex/$p/material_mip00.png -nt $T/base_color.png ] && [ $D/tex/$p/material_mip00.png -nt $T/roughness.png ] && continue; mkdir -p $D/tex/$p
      b --python $TOOLS/blender/texture_mips.py -- $H/$T/base_color.png $H/$D/tex/$p --size $z; b --python $TOOLS/blender/material_maps.py -- $H/$D/tex/$p --normal $H/$T/normal.png --size $z --roughness $H/$T/roughness.png --metallic $H/$T/metallic.png --material-size 1024; echo "$p: $(ls $D/tex/$p | wc -l) levels"; done ;;
  soft) python unlithour/softchest.py | grep SOFT; python unlithour/softchest.py fem | grep SOFT; b --python $TOOLS/blender/rebind_to_rig.py -- $H/../fit/game_wpn_staff_01.glb $H/$D/glb/staff.glb $H/$D/glb/staff_rigged.glb --in-place ;;
  icons) b --python unlithour/icons.py; python unlithour/icons.py --mips; python unlithour/icon_sheet.py ;;
  pack) env -u MSYS_NO_PATHCONV bash unlithour/try.sh; python unlithour/trial.py; EMF_TEXTURE_CACHE=$S/texcache; mkdir -p $EMF_TEXTURE_CACHE; export EMF_TEXTURE_CACHE; (cd $GEAR_WORK/unlithour/try/gear/sets/sets_v1; python $TOOLS/make_mod.py unlithour.json) ;;
  mock) MOCK_EMISSIVE=1 lua ../forge/forge_mock.lua $TOOLS/mock_eml.lua $S/mod/src | tail -20 ;;
  lods) C=$GEAR_WORK/unlithour/compact; mkdir -p $C/src $C/bin; rm -f $C/src/*.lua $C/bin/*.bin; ls $S/mod/src > $S/mod/files.txt; (cd ../release; luajit compact.lua $S/mod $S/compact); cp $S/mod/mod.json $C/; mkdir -p $S/one/src $S/one/bin; rm -f $S/one/src/*.lua $S/one/bin/*.bin; cp $C/mod.json $S/one/; cp $C/src/* $S/one/src/; cp $C/bin/* $S/one/bin/
      (cd ../release; LOCKS=1 python lods.py $S/one $S/compact $(cd $C/src; ls *_blob.lua | sed 's/_blob.lua//')) ;;
  check) (cd ../release; python lods_check.py $S/one $S/compact || true; python textures_check.py $S/compact || true); lua unlithour/pack_test.lua; python unlithour/clothsim.py stand sprint sprint2 "unlithour/cloak/cloth.json|unlithour/cloak/shapes.json" $D/soft/cloth.json $D/soft/clothfem.json ;;
esac; done
