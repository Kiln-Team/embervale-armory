#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# kit3/meshy_sheet.sh preview|refine <out.png> <set ...>: Meshy's helms side by side, front and three-quarter; Blender is started again when it dies (it does now and then while a game has the graphics card)
cd "$(dirname "$0")/.."; k=$1; out=$2; shift 2; T=$(cygpath -m "$(mktemp -d)")
for s in "$@"; do for t in 1 2 3; do [ -f $T/${s}_3.png ] || $GEAR_BLENDER -b --factory-startup --python kintsugi/meshy/look.py -- $(ls ${s}_m/meshy_$k/*.glb | head -1) $T/$s 2>&1 | grep "Error" || true; done; [ -f $T/${s}_3.png ] || echo "NO PICTURE of $s after 3 tries"; done
python - $T "$out" "$@" <<'P'
import os, sys
from PIL import Image
t, out, N = sys.argv[1], sys.argv[2], sys.argv[3:]; c = min(3, len(N)); s = Image.new('RGB', (c * 800, -(-len(N) // c) * 400), (60, 0, 0))
for i, n in enumerate(N):
    for j in (0, 1):
        f = '%s/%s_%d.png' % (t, n, j)
        if os.path.exists(f): s.paste(Image.open(f).convert('RGB').resize((400, 400)), (i % c * 800 + j * 400, i // c * 400))
s.save(out)
P
rm -rf "$T"
