#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# fine/fine.sh <set source> <new folder> <sheet.png> <piece ...>: the whole finishing pass; ONLY=paint skips the shape's half. Sheet: above before, below after
cd "$(dirname "$0")/.."; src=$1; dst=$2; out=$3; shift 3; BL=$GEAR_BLENDER; T=$(cygpath -m "$(mktemp -d)")
[ -e $dst ] || { mkdir -p $GEAR_WORK/fine/$dst; cmd //c "mklink /J $dst $GEAR_WORK_W\\fine\\$dst" >/dev/null; }        # the finished sets lie in the working folder
for p in "$@"; do
  [ "$ONLY" = paint ] || for t in 1 2 3; do rm -f $dst/work/${p}_bake.npz.tmp; $BL -b --factory-startup --python fine/mesh.py -- $src $p $dst ${SIZE:-2048} 2>&1 | grep -E "^FINE|Error|line [0-9]+, in" | cut -c1-300 | tee $T/l; grep -q "^FINE baked" $T/l && break; done
  PYTHONPATH=$GEAR_WORK/py python fine/paint.py $src $p $dst || exit 1
  for t in 1 2 3; do [ -f $T/${p}_1_back.png ] || $BL -b --factory-startup --python fine/look.py -- $T/$p $p $src $dst 2>&1 | grep -E "Error|line [0-9]+, in"; done
done
python - "$T" "$out" "$@" <<'P'
import sys
from PIL import Image
t, out, N = sys.argv[1], sys.argv[2], sys.argv[3:]; s = Image.new('RGB', (2400, 1200 * len(N)))
for i, p in enumerate(N):
    for j in (0, 1):
        for k, v in enumerate(('front', 'tq', 'near', 'back')): s.paste(Image.open('%s/%s_%d_%s.png' % (t, p, j, v)).convert('RGB').resize((600, 600), Image.LANCZOS), (k * 600, (2 * i + j) * 600))
s.save(out)
P
rm -rf "$T"
