#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# silverhart: the pieces in ../silverhart_n_f. The work ran in $GEAR_WORK/scratch/round_n/fur (paths in the scripts): ONLY=silverhart bash all.sh -> out/silverhart, copied to ../silverhart_n_f; then NOICONS=1 bash fine/build.sh silverhart_n.
# Locks are cut in the mesh, no alpha. fine/back.py, paint.py and fine/mesh.py do not fit these pieces any more
cd $GEAR_WORK/scratch/round_n/fur && ONLY=silverhart bash all.sh
