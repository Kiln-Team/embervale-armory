#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../../settings.sh"
# greenwoodx/build.sh : chest, hood and cloak of the Greenwood set again -> greenwoodx_f (one Blender at a time)
cd "$(dirname "$0")/.."; export PYTHONPATH=$GEAR_WORK/py
bash fine/batch.sh "chest hood" greenwoodx && for p in chest hood cloak; do python greenwoodx/finish.py $p; done
for p in chest hood; do $GEAR_BLENDER -b --factory-startup --python fine/look.py -- greenwoodx_f/work/${p}_look $p greenwoodx_f >/dev/null 2>&1; done
