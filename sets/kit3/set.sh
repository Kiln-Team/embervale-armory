#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# kit3/set.sh <set> <head piece>: the cloak's cloth and mesh, and the whole figure in <set>/work/c.png
cd "$(dirname "$0")/.." || exit 1
python $1/cloak_tex.py; (cd noon_lion && python make_cloak.py $1 2>&1 | tail -2); $GEAR_BLENDER -b --factory-startup --python kit3/whole.py -- $1 $2 2>&1 | grep -E "Error|Traceback|line [0-9]+, in"
python - $1 <<'PY'
import sys
from PIL import Image
g = sys.argv[1] + "/work/"; s = Image.new("RGB", (2100, 900)); [s.paste(Image.open(g + "whole_%s.png" % k).convert("RGB").resize((700, 900)), (i * 700, 0)) for i, k in enumerate(("front", "back", "side"))]; s.save(g + "c.png")
PY
