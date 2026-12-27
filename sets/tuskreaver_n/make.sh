#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# tuskreaver: the pieces in ../tuskreaver_n_f. The work ran in $GEAR_WORK/scratch/round_n/fur (paths in the scripts): ONLY=tuskreaver bash all.sh -> out/tuskreaver, copied to ../tuskreaver_n_f; then NOICONS=1 bash fine/build.sh tuskreaver_n.
# Locks are cut in the mesh, no alpha. fine/back.py, paint.py and fine/mesh.py do not fit these pieces any more
cd $GEAR_WORK/scratch/round_n/fur && ONLY=tuskreaver bash all.sh
