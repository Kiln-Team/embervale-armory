#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# paint2_pack.sh <set> <step ...>: levels icons mod files      from a second paint in $GEAR_WORK/<set>/paint2/<set>_f to the finished pack files in .../paint2/files/{src,bin} (textures and bag pictures only)
set -eo pipefail; cd "$(dirname "$0")/.."; s=$1; shift; W=$GEAR_WORK/$s/${V:-paint2}; D=$W/${s}_f; TOOLS=$GEAR_EMF; export MSYS_NO_PATHCONV=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$GEAR_WORK/py; H=$(cygpath -m "$PWD"); T=$GEAR_WORK/$s/try/gear/sets/sets_v1
b() { $GEAR_BLENDER -t 4 -b --factory-startup "$@" > $W/bl.log 2>&1 || true; if grep -q "Traceback\|Error:" $W/bl.log; then tail -6 $W/bl.log; exit 1; fi; }
for k in "$@"; do echo "== $k"; case $k in
  levels) for p in ${PIECES:?}; do z=1024; [ $p = chest ] && z=2048; t=$D/tex_src/$p; mkdir -p $D/tex/$p; b --python $TOOLS/blender/texture_mips.py -- $t/base_color.png $D/tex/$p --size $z; b --python $TOOLS/blender/material_maps.py -- $D/tex/$p --normal $t/normal.png --size $z --roughness $t/roughness.png --metallic $t/metallic.png --material-size 1024; echo "$p: $(ls $D/tex/$p | wc -l) levels"; done ;;
  icons) b --python duskswallow/paint2_icons.py -- $s $D; python duskswallow/paint2_icons.py --mips $s $D; ls $W/icons ;;
  mod) python - $s $W $T "$PIECES" <<'P'
import json, os, sys
s, W, T, pieces = sys.argv[1:]; pieces = pieces.split(); J = json.load(open(T + "/%s.json" % s, encoding="utf-8")); wp = {"duskswallow": ("rapier", "set_smalltalk"), "unlithour": ("staff", "set_fivetotwelve")}[s]; names = {s + "_" + p if p != wp[0] else wp[1] for p in pieces}
J["props"] = [p for p in J["props"] if p["name"] in names]; assert len(J["props"]) == len(names), names
def turn(x): return {k: turn(v) for k, v in x.items()} if isinstance(x, dict) else x.replace("../%s_f/tex" % s, "%s/%s_f/tex" % (W, s)) if isinstance(x, str) else [turn(v) for v in x] if isinstance(x, list) else x
J["props"] = turn(J["props"]); J["icons"] = {k: v for k, v in J["icons"].items() if k in names}
def icon(v, k): return {a: icon(b, k) for a, b in v.items()} if isinstance(v, dict) else W + "/icons/" + k if isinstance(v, str) and v.replace("\\", "/").rstrip("/").endswith(k) else v
J["icons"] = {k: icon(v, k) for k, v in J["icons"].items()}; J["out"] = W + "/mod"; print(json.dumps(J["icons"])[:400]); json.dump(J, open(T + "/%s_paint2.json" % s, "w", encoding="utf-8"), indent=1); print(sorted(names))
P
    export EMF_TEXTURE_CACHE=$W/texcache; mkdir -p $EMF_TEXTURE_CACHE; (cd $T; python $TOOLS/make_mod.py ${s}_paint2.json) | tail -4 ;;
  files) rm -rf $W/small $W/files; mkdir -p $W/small/src $W/small/bin $W/files/src $W/files/bin; ls $W/mod/src > $W/mod/files.txt; (cd ../release; luajit compact.lua $W/mod $W/small)
    (cd $W/small/src; ls | grep -E '_(albedo|normal|material|emissive)\.lua$|^icon_') | while read f; do cp $W/small/src/$f $W/files/src/; grep -oE 'bin/[A-Za-z0-9_.-]+\.bin' $W/small/src/$f | sort -u | while read n; do cp $W/small/$n $W/files/$n; done; done; ls $W/files/src | wc -l; ls $W/files/bin | wc -l ;;
esac; done
