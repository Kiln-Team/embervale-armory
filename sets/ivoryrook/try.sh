#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# try.sh: gen_pack.py with our lines, on copies: $GEAR_WORK/ivoryrook/try/gear (sets_v1 and effects's tables are copies, all else are links to the real folders). Nothing of the pack is changed
set -e; cd "$(dirname "$0")"; GEAR=$(cd ../..; pwd); T=$GEAR_WORK/ivoryrook/try/gear; mkdir -p $T/sets/sets_v1 $T/effects/content $T/effects/data
link() { [ -e "$2" ] || cmd //c "mklink /J $(cygpath -w "$2") $(cygpath -w "$1")" > /dev/null; }
for d in "$GEAR"/*/; do n=$(basename "$d"); case $n in sets|effects) ;; *) link "$GEAR/$n" "$T/$n";; esac; done
for d in "$GEAR"/sets/*/; do n=$(basename "$d"); [ $n = sets_v1 ] || link "$GEAR/sets/$n" "$T/sets/$n"; done
for d in "$GEAR"/sets/sets_v1/*/; do n=$(basename "$d"); case $n in __pycache__|work|readback) ;; *) link "$GEAR/sets/sets_v1/$n" "$T/sets/sets_v1/$n";; esac; done
cp "$GEAR"/sets/sets_v1/*.{py,json,lua} $T/sets/sets_v1/; S0=$GEAR_WORK/unlithour/try/gear/effects; cp $S0/content/*.json $T/effects/content/; cp $S0/data/*.json $T/effects/data/      # the bonus and power of the two sets before ours are in these
export PYTHONDONTWRITEBYTECODE=1; source "$GEAR/release/sw.env"; cd $T/sets/sets_v1
GEAR_VERSION=${BASE:-0.26.0} python gen_pack.py; cp sets_v1.json ../../before.json; cp sets_v1_content.lua ../../before.lua
python "$GEAR/sets/duskswallow/into_pack.py" .; python "$GEAR/sets/unlithour/into_pack.py" .; GEAR_VERSION=0.26.0 python gen_pack.py; cp sets_v1_content.lua ../../two_sets.lua      # what the base pack was made from
python "$GEAR/sets/ivoryrook/into_pack.py" .; python "$GEAR/sets/ivoryrook/into_pack.py" . -n
GEAR_VERSION=0.26.0 python gen_pack.py; cp sets_v1.json ../../old_version.json; cp sets_v1_content.lua ../../old_version.lua
cp kindled.json ../../k0.json; cp menu_guids.json ../../m0.json; export GEAR_VERSION=0.26.0
python gen_pack.py; cmp kindled.json ../../k0.json; cmp menu_guids.json ../../m0.json; python bonus.py | grep -E "sets,|ivoryrook"; python check_balance.py | grep -vE "^ *$" | tail -${LINES_:-12}
luajit -bl sets_v1_content.lua | grep -oE 'G(GET|SET) .*; "[A-Za-z_0-9]+"' | grep -oE '"[A-Za-z_0-9]+"' | tr -d '"' | sort -u | grep -vxE 'assert|error|game|ipairs|pairs|loader|math|print|require|string|table|tonumber|tostring|type|pcall|select' && echo "UNKNOWN names" || echo "script compiles, no unknown names"
cmp ../../before.lua ../../old_version.lua && cmp ../../before.json ../../old_version.json && echo "0.26 comes out exactly as before"
