#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# fit.sh [chest|hands|feet ...]: fits the Greenwood pieces one after another (one Blender at a time), sheets in work/
cd "$(dirname "$0")"; B=$GEAR_BLENDER
for k in ${@:-hood chest hands feet}; do
  case $k in
    hood) $B -b --factory-startup --python make_hood.py -- tex1 01a2a5bd-98da-7497-8b0c-cf5db29c63f0 ;;
    chest) $B -b --factory-startup --python make_coat.py -- tex1 01a2a5d2-4a9e-752f-b172-28123b5fb54b ;;
    hands) $B -b --factory-startup --python ../noon_lion/make_limbs.py -- hands tex1 01a2a5d3-16ba-7423-b35e-1d532b95c875 greenwood ;;
    feet) $B -b --factory-startup --python ../noon_lion/make_limbs.py -- feet tex1 01a2a5d4-66a9-773b-ab66-ec500183e0eb greenwood ;;
  esac 2>&1 | grep -E "^HOOD|^CHEST|^LIMB|^MAPS|Error|File \"C" | cut -c1-240
  python - $k <<'PY'
import sys
from PIL import Image
k=sys.argv[1]; n=['front','tq','side','back']+(['bent_front','bent_back'] if k=='chest' else [])
s=Image.new('RGB',(600*len(n),600))
for i,x in enumerate(n): s.paste(Image.open('work/%s_%s.png'%(k,x)).convert('RGB').resize((600,600)),(i*600,0))
s.save('work/%s_sheet.png'%k)
PY
done
