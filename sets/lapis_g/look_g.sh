#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# lapis_g/look_g.sh <folder> <out.png> [px]: eight near pictures of a glove on one sheet (a scratch folder holds the parts)
cd "$(dirname "$0")/.."; T=$GEAR_WORK/helpers/gloves/tmp_$$; mkdir -p "$T"; BL="bash lapis_g/bl.sh"
$BL -b --factory-startup --python lapis_g/look_g.py -- $T/a $1 ${3:-700} 2>&1 | grep -E "Error|line [0-9]+, in|LOOK"
python - $T $2 <<'P'
import sys
from PIL import Image
t, o = sys.argv[1:3]; I = [Image.open('%s/a_%s.png' % (t, k)).convert('RGB') for k in ("back", "outer", "palm", "thumb", "fist", "fist2", "fist3", "whole")]; w = I[0].size[0]; s = Image.new('RGB', (w * 4, w * 2)); [s.paste(m, (i % 4 * w, i // 4 * w)) for i, m in enumerate(I)]; s.save(o)
P
rm -rf "$T"
