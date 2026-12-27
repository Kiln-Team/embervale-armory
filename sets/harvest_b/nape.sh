#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# harvest_b/nape.sh <set ...>: the cloth under the farmers' hats (nape.py), one after the other -> <set>_b/work/hat_sheet.png
cd "$(dirname "$0")/.."
for s in "$@"; do
  python harvest_b/nape.py $s && $GEAR_BLENDER -b --factory-startup --python harvest_b/nape.py -- $s 2>&1 | grep -E "^KIT|^PARTS|Error|line [0-9]+, in" | cut -c1-300
  python - $s <<'PY'
import sys
from PIL import Image
s=Image.new('RGB',(1600,1600))
for i,x in enumerate(('front','tq','side','back')): s.paste(Image.open('%s_b/work/hat_%s.png'%(sys.argv[1],x)).convert('RGB').resize((800,800)),(i%2*800,i//2*800))
s.save('%s_b/work/hat_sheet.png'%sys.argv[1])
PY
done
