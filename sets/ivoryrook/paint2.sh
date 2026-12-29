#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# paint2.sh <step ...>: the second paint (paint2.py) beside the finished set, nothing of ivoryrook_f is touched: levels icons pack lay
#   lay: BASE=<finished pack> OUT=<new folder>: a copy of the pack (hard links, changed files new) with the new textures and bag pictures; the list of files goes to paint2/replace.txt
set -eo pipefail; cd "$(dirname "$0")/.."; N=$GEAR_WORK/ivoryrook/${ROUND:-paint3}; D=$N/set_f; TOOLS=$GEAR_EMF; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$GEAR_WORK/py FINEDIR=$D ICON_OUT=$N/icons
b() { MSYS_NO_PATHCONV=1 $GEAR_BLENDER -t 6 -b --factory-startup "$@" > $N/make.log 2>&1; if grep -q Traceback $N/make.log; then grep -A12 Traceback $N/make.log | head -30; exit 1; fi; }
for s in "$@"; do echo "== $s"; case $s in
  levels) J=(); for p in helm chest hands legs feet sword shield; do z=1024; [ $p = chest ] && z=2048; T=$D/tex_src/$p; mkdir -p $D/tex/$p
      J+=("$TOOLS/blender/texture_mips.py $T/base_color.png $D/tex/$p --size $z" "$TOOLS/blender/material_maps.py $D/tex/$p --normal $T/normal.png --size $z --roughness $T/roughness.png --metallic $T/metallic.png --material-size 1024"); done
      b --python pose/batch.py -- "${J[@]}"; for p in $D/tex/*; do echo "$(basename $p): $(ls $p | wc -l) levels"; done ;;
  icons) mkdir -p $N/icons; b --python ivoryrook/icons.py; python ivoryrook/icons.py --mips; ls $N/icons ;;
  pack) python - $N <<'P'
import json, os, sys
N = sys.argv[1]; V = "$GEAR_WORK/ivoryrook/try/gear/sets/sets_v1"; s = open(V + "/ivoryrook.json", encoding="utf-8").read()
for k in "helm chest hands legs feet sword shield".split(): s = s.replace('../ivoryrook_f/tex/%s"' % k, '%s/set_f/tex/%s"' % (N, k)).replace("../ivoryrook_f/tex_src/%s/" % k, "%s/set_f/tex_src/%s/" % (N, k))
s = s.replace("../ivoryrook/icons/", N + "/icons/"); j = json.loads(s); j["out"] = N + "/mod"; t = {q["name"]: q for q in j["props"]}; t["ivoryrook_chest"]["texture"].update(emissive_float=N + "/set_f/tex_src/chest/emissive_linear.npy", emissive_size=1024, emissive_donor=t["ivoryrook_helm"]["texture"]["emissive_donor"]); json.dump(j, open(V + "/ivoryrook_paint2.json", "w", encoding="utf-8"), indent=1)
P
      export EMF_TEXTURE_CACHE=$GEAR_WORK/ivoryrook/texcache; (cd $GEAR_WORK/ivoryrook/try/gear/sets/sets_v1; python $TOOLS/make_mod.py ivoryrook_paint2.json | tail -3)
      mkdir -p $N/compact/src $N/compact/bin; rm -f $N/compact/src/*.lua $N/compact/bin/*.bin; ls $N/mod/src > $N/mod/files.txt; (cd ../release; luajit compact.lua $N/mod $N/compact) ;;
  lay) python ivoryrook/lay_paint.py $N/compact ${BASE:?} ${OUT:?} $N/replace.txt ;;
esac; done
