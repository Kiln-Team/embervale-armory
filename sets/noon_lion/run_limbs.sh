#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# run_limbs.sh hands|feet <sub> <id>: fit, pictures, work/<piece>_sheet.png
cd "$(dirname "$0")"
$GEAR_BLENDER -b --factory-startup --python make_limbs.py -- "$@" 2>&1 | grep -E "^LIMB|^MAPS|Error|File \"C" | cut -c1-260
python - $1 <<'PY'
import sys
from PIL import Image
s=Image.new('RGB',(2400,600))
for i,n in enumerate(('front','tq','side','back')): s.paste(Image.open('work/%s_%s.png'%(sys.argv[1],n)).convert('RGB').resize((600,600)),(i*600,0))
s.save('work/%s_sheet.png'%sys.argv[1])
PY
