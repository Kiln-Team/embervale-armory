#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# fine/cloaks.sh <set ...>: emblem.py (the set's helm, Meshy's if it has one) + cloak.py -> <set>_f/tex_src/cloak. ONLY=paint: the emblem's pictures stay
cd "$(dirname "$0")/.."; BL=$GEAR_BLENDER
for s in "$@"; do
  case $s in mothoracle|tuskreaver|steppewarden|copperwarden|bonepicker|silverhart|harvest|oasis|lilypad|glacierheart|springjaw|flameguard2|kintsugi) echo "$s: a cloak painted by hand, left as it is"; continue;; esac
  src=$s; for x in _v2 _soft; do [ -f $s$x/cloak_tex.py ] && { src=$s$x; break; }; done
  h=; for x in _m _f; do for p in helm hood hat; do [ -z "$h" ] && [ -f $s$x/tex_src/$p/base_color.png ] && h="$s$x $p"; done; done
  if [ "$ONLY" != paint ] && [ -n "$h" ]; then export $(python -c "import json; c=json.load(open('fine/settings.json',encoding='utf8')).get('$s',{}).get('cloak',{}); print('TILT=%s LOW=%s' % (c.get('tilt',''), c.get('low',1.56)))"); for t in 1 2 3; do $BL -b --factory-startup --python fine/emblem.py -- $h ${s}_f/work > ${s}_f/work/emblem.log 2>&1; grep -q "^EMBLEM" ${s}_f/work/emblem.log && break; sleep 5; done; grep -q "^EMBLEM" ${s}_f/work/emblem.log || echo "FAIL emblem $s"; fi
  python fine/cloak.py $src $s > ${s}_f/work/cloak.log 2>&1 && echo "$(tail -1 ${s}_f/work/cloak.log) from $src, helm $h" || { echo "FAIL cloak $s"; tail -2 ${s}_f/work/cloak.log; }
done
