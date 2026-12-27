#!/bin/bash
# [NAMES=<regular expression>] swap_fine.sh <mod folder>: every part the finishing pass or Meshy made (paths with _f/ or _m/) into an unpacked pack, twelve to a group, four groups at once; then the bag pictures; then the plain recipe again
cd "$(dirname "$0")"; to=$1; . ./sw.env
(cd ../sets/sets_v1 && python gen_pack.py | tail -1)
L=$(python -c "
import json, os, re; P=json.load(open('../sets/sets_v1/sets_v1.json',encoding='utf-8'))['props']; print(' '.join(p['name'] for p in P if re.search(r'_([fmy]|w2)(/|\.glb)', json.dumps(p)) and re.search(os.environ.get('NAMES', ''), p['name'])))")
echo "$L" | wc -w; [ -n "$NAMES" ] && python -c "
import json, os, re; P=json.load(open('../sets/sets_v1/sets_v1.json',encoding='utf-8'))['props']; m=[p['name'] for p in P if re.search(os.environ['NAMES'], p['name']) and p['name'] not in '''$L'''.split()]
if m: print('NOT SWAPPED, no finished folder:', *m)"
one() { t=$1; shift; SWAP_TAG=_$t SWAP_NOGEN=1 python swap.py $to "$@" < /dev/null > ../sets/sets_v1/work/swap_$t.log 2>&1 && echo "group $t: $# models" || { echo "FAIL swap $t"; tail -5 ../sets/sets_v1/work/swap_$t.log; }; }; export -f one; export to
echo $L | xargs -n 12 | awk '{print NR, $0}' | xargs -P 4 -L 1 bash -c 'one "$@"' _          # four groups at once
python swap_icons.py $to 2>&1 | tail -2
(unset GEAR_LEGS GEAR_V2 GEAR_SOFT GEAR_SWING GEAR_HELM GEAR_FINE GEAR_VERSION; cd ../sets/sets_v1 && python gen_pack.py | tail -1; git status --short sets_v1.json sets_v1_content.lua)
du -smL $to; df -m /c /e | awk '{print $4}'
