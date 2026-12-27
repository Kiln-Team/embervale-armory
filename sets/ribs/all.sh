#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# ribs/all.sh <set ...>: ribs.py for each set, a line of measures each -> $GEAR_WORK/scratch/round_n/ribs/all.log
cd "$(dirname "$0")/.."; export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3; for s in "$@"; do nice -n 19 python ribs/ribs.py $s 2>&1 | tail -3; done | tee -a $GEAR_WORK/scratch/round_n/ribs/all.log
