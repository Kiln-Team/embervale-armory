#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# mesh2_pack.sh <step ...>: levels icons mod files lists small      the second mesh with its paint, from $GEAR_WORK/duskswallow/mesh2/duskswallow_f to .../mesh2/files/{src,bin} (models with all eight distance levels, textures, bag pictures) with replace.txt and models.txt for release/lay_lists.py
# lists: against the pack BASE (default v027h); small: the small two-set pack for the game job (slim_paint2/old with the lists laid over it) -> mesh2/pack
set -eo pipefail; cd "$(dirname "$0")/.."; ROOT=$GEAR_WORK; V=${V:-mesh2}; W=$ROOT/duskswallow/$V; BASE=${BASE:-$ROOT/release/v027h}; TOOLS=$GEAR_EMF; T=$ROOT/duskswallow/try/gear/sets/sets_v1; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$ROOT/py V PIECES="${PIECES:-helm chest hands legs feet cloak}"
for k in "$@"; do case $k in
  levels|icons) bash duskswallow/paint2_pack.sh duskswallow $k ;;
  mod) echo "== mod"; python - $W $T <<'P'
import json, sys
W, T = sys.argv[1:]; J = json.load(open(T + "/duskswallow.json", encoding="utf-8")); s = json.dumps(J)
for a in ("../duskswallow_f/", "../duskswallow/icons/"): assert a in s; s = s.replace(a, W + ("/duskswallow_f/" if a.endswith("_f/") else "/icons/"))
J = json.loads(s); J["out"] = W + "/mod"; json.dump(J, open(T + "/duskswallow_mesh2.json", "w", encoding="utf-8"), indent=1)
P
    export EMF_TEXTURE_CACHE=$W/texcache; mkdir -p $EMF_TEXTURE_CACHE; (cd $T; python $ROOT/quiet.py $TOOLS/make_mod.py duskswallow_mesh2.json) | tail -4 ;;
  files) echo "== files"; rm -rf $W/compact $W/files; mkdir -p $W/compact/{src,bin} $W/files/{src,bin}; ls $W/mod/src > $W/mod/files.txt; (cd ../release; luajit compact.lua $W/mod $W/compact); cp $W/mod/mod.json $W/compact/; cp $W/compact/mod.json $W/files/; cp $W/compact/src/* $W/files/src/; cp $W/compact/bin/* $W/files/bin/
    (cd ../release; LOCKS=1 python $ROOT/quiet.py lods.py $W/compact $W/files $(cd $W/compact/src; ls *_blob.lua | sed 's/_blob.lua//') | tail -12; python lods_check.py $W/compact $W/files | tail -5; python textures_check.py $W/files | tail -4) ;;
  lists) echo "== lists"; python duskswallow/mesh2_lists.py $W $BASE ;;
  small) echo "== small"; rm -rf $W/pack; cp -r $ROOT/slim_paint2/old $W/pack; python ../release/lay_lists.py $W/pack $W/replace.txt $ROOT/unlithour/paint3/replace.txt; (cd ../release; python textures_check.py $W/pack | tail -3) ;;
esac; done
