#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# wolfskin: the pieces in ../wolfskin_n_f. The work ran in $GEAR_WORK/scratch/round_n/fur (paths in the scripts): ONLY=wolfskin bash all.sh -> out/wolfskin, copied to ../wolfskin_n_f; then NOICONS=1 bash fine/build.sh wolfskin_n.
# Locks are cut in the mesh, no alpha. fine/back.py, paint.py and fine/mesh.py do not fit these pieces any more
cd $GEAR_WORK/scratch/round_n/fur && ONLY=wolfskin bash all.sh
