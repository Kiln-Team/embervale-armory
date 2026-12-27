#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# fine/cloak_try.sh <set ...>: cloak_designs.py, then the cloak on the set's back in Blender, one at a time -> helpers/cloaks/look, try.png
cd "$(dirname "$0")/.."; H=$GEAR_WORK/helpers/cloaks; export PYTHONPATH=$GEAR_WORK/py
python fine/cloak_designs.py "$@" || exit 1
$GEAR_BLENDER -b --factory-startup --python fine/cloak_look.py -- $H/look "$@" 2>&1 | grep -E "Error|error"
python fine/cloak_sheet.py $H/try.png ${HIGH:-900} $(for s in "$@"; do echo $H/look/${s}_cx.png; done)
