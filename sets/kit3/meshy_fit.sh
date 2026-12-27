#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# kit3/meshy_fit.sh <out.png> <set ...>: fits Meshy's helms after their helm.json, a sheet of front, three-quarter, side and back
cd "$(dirname "$0")/.."; out=$1; shift
for s in "$@"; do mkdir -p $s"_m"/{glb,work}; rm -f ${s}_m/work/helm_*.png; for t in 1 2 3; do [ -f ${s}_m/work/helm_back.png ] || $GEAR_BLENDER -b --factory-startup --python kit3/meshy_helm.py -- ${s}_m 2>&1 | grep -E "^HELM|^ZONE|Error|line [0-9]+, in" | cut -c1-330; done; done
python - "$out" "$@" <<'P'
import sys
from PIL import Image
N = sys.argv[2:]; s = Image.new('RGB', (1920, 480 * len(N)))
for i, n in enumerate(N):
    for j, k in enumerate(('front', 'tq', 'side', 'back')): s.paste(Image.open('%s_m/work/helm_%s.png' % (n, k)).convert('RGB').resize((480, 480)), (j * 480, i * 480))
s.save(sys.argv[1])
P
