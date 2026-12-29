#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# ivoryrook/chestall.sh [nochest]: both chests again after a change of the skirt: the common one, the female one, their cloth
cd "$(dirname "$0")/.."; export PYTHONPATH=$GEAR_WORK/py PYTHONDONTWRITEBYTECODE=1
timeout 90 bash ivoryrook/go.sh chest make fine | grep -E "Error|line|done"; timeout 60 bash ivoryrook/go.sh chest_fem make | grep -E "Error|line|done"; python ivoryrook/twin.py | tail -1; for x in "" fem; do python ivoryrook/softchest.py $x | grep "free cloth\|particles\|Error"; done
