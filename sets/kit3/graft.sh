#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# bash kit3/graft.sh <set> ...: graft.py and softchest.py for finished chests (graft_tex.py first), and one picture of them all: argument PIC=<file>
cd "$(dirname "$0")/.." && B=$GEAR_BLENDER
for s in "$@"; do t="$("$B" -b --factory-startup --python kit3/graft.py -- $s 2>&1)"; grep -E "GRAFT|Error|, line" <<< "$t" | cut -c1-330; grep -q "KIT done" <<< "$t" || { echo "$s FAILED"; exit 1; }; python kit3/softchest.py ${s}_soft 2>&1 | grep -E "rigid|free cloth|Error" | cut -c1-260; done
[ -n "$PIC" ] && python - "$PIC" "$@" <<'P'
import sys
from PIL import Image
L = sys.argv[2:]; s = Image.new("RGB", (1920, 480 * len(L)))
for j, k in enumerate(L):
    for i, v in enumerate(("front", "tq", "side", "back")): s.paste(Image.open("%s_soft/work/chest_%s.png" % (k, v)).convert("RGB").crop((150, 170, 750, 900)).resize((395, 480)), (i * 480 + 42, j * 480))
s.save(sys.argv[1])
P
