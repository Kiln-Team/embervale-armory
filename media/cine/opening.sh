#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# opening.sh <out> shot=<n> key=value ...: opening.py in Blender, low priority, three threads
nice -n 19 $GEAR_BLENDER -t 3 -b --factory-startup --python-exit-code 1 --python "$(cygpath -m "$(dirname "$0")")/opening.py" -- "$@" 2>&1 | grep -v "INFO\|Deprec\|use_nodes\|^$\|VUKAH\|Saved\|quit\|^Blender"
