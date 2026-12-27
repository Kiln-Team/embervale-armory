#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# kit3/fit.sh <set> <piece ...>: paints and builds pieces, one Blender at a time, a sheet of each in <set>/work/<piece>_sheet.png
cd "$(dirname "$0")/../$1" || exit 1; shift
for k in "$@"; do
  rm -f work/${k}_{front,tq,side,back}.png
  python tex.py $k && $GEAR_BLENDER -b --factory-startup --python make.py -- $k 2>&1 | grep -E "^KIT|^PARTS|Error|File \"C|line [0-9]+, in" | cut -c1-300
  python - $k <<'PY'
import sys
from PIL import Image
k=sys.argv[1]; s=Image.new('RGB',(1600,1600))
for i,x in enumerate(('front','tq','side','back')): s.paste(Image.open('work/%s_%s.png'%(k,x)).convert('RGB').resize((800,800)),(i%2*800,i//2*800))
s.save('work/%s_sheet.png'%k)
PY
done
