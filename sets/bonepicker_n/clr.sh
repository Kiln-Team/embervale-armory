#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# clr.sh <set> <head>: head clearance, first version and now
S=$GEAR_ROOT/sets; O=$GEAR_WORK/scratch/round_n/fur/out; B=$S/$1${SFX-_f}; [ -d $B/work/n_before/glb ] && B=$B/work/n_before
C=$S/$1/cloak/cloth.json; [ -f $C ] || C=-
PYTHONIOENCODING=utf8 PYTHONPATH=$GEAR_WORK/py python $S/fine/clearance.py --pair old $B/glb/$2_rigged.glb $B/glb/chest_rigged.glb $C --pair new $O/$1/glb/$2_rigged.glb $O/$1/glb/chest_rigged.glb $C --pair newchest $B/glb/$2_rigged.glb $O/$1/glb/chest_rigged.glb $C --pair newhead $O/$1/glb/$2_rigged.glb $B/glb/chest_rigged.glb $C --json out/cl_$1.json
python -c "
import json;d=json.load(open('out/cl_$1.json'))['new']
print({p:(r['at'],r['spike_at']) for p,r in d['poses'].items()} if 'poses' in d else {p:(r['at'],r['spike_at']) for p,r in d.items()})"
