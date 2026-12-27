#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# (. ../release/sw.env; bash kit3/weapon_icons.sh <key ...>): new pictures of weapons with swinging parts, from <folder>/glb/<piece>_icon.glb, into sets_v1/icons_v2/<key>
cd "$(dirname "$0")/.."; B=$GEAR_BLENDER; T=$GEAR_EMF/blender; W="$(cygpath -m "$PWD")"
for k in "$@"; do
  at=$(tr ',' '\n' <<<"$GEAR_SWING" | sed -n "s/^set_$k://p"); [ -n "$at" ] || { echo "$k is not in GEAR_SWING"; exit 1; }
  opts=$(cd sets_v1 && python -c "import gen_pack as g, sys; print([w['icon'] for w in g.WEAPONS if w['key'] == sys.argv[1]][0])" $k | tr -d '\r')
  python - ${at%/*} ${at#*/} <<'PY'
import sys, numpy as np
from PIL import Image
d, k = sys.argv[1:]; b = np.asarray(Image.open("%s/tex_src/%s/base_color.png" % (d, k)).convert("RGB").resize((1024, 1024), Image.LANCZOS)) / 255.; e = np.load("%s/tex_src/%s/emissive_linear.npy" % (d, k))[::-1]
m = np.clip(e.max(-1, keepdims=True) * 1.6, 0, 1); g = np.clip(e / np.maximum(e.max(-1, keepdims=True), 1e-4), 0, 1) ** .45          # the glow as a colour, over the paint
Image.fromarray((np.clip(b * (1 - m) + g * m, 0, 1) * 255 + .5).astype(np.uint8)).save("%s/work/icon_base.png" % d)
PY
  "$B" -b --factory-startup --python $T/render_icon.py -- $W/${at%/*}/glb/${at#*/}_icon.glb $W/sets_v1/icons_v2/$k $opts --texture $W/${at%/*}/work/icon_base.png < /dev/null 2>&1 | grep "render_icon:\|Error"
done
