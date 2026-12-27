#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# run_chest.sh <cuirass sub> <id> <pauldron sub> <id> [--plain]: fit, pictures, work/chest_sheet.png
cd "$(dirname "$0")"
$GEAR_BLENDER -b --factory-startup --python make_chest.py -- "$@" 2>&1 | grep -E "^CHEST|^MAPS|Error|File \"C" | cut -c1-260
python - <<'PY'
from PIL import Image
s=Image.new('RGB',(2400,600))
for i,n in enumerate(('front','tq','side','back')): s.paste(Image.open('work/chest_%s.png'%n).convert('RGB').resize((600,600)),(i*600,0))
s.save('work/chest_sheet.png')
s=Image.new('RGB',(2100,700))
for i,n in enumerate(('eyes','bent_front','bent_back')): s.paste(Image.open('work/chest_%s.png'%n).convert('RGB').resize((700,700)),(i*700,0))
s.save('work/chest_bent.png')
PY
