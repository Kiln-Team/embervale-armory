#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# Bonepicker: real feathers in place of the flat ones, made from ../bonepicker; run in $GEAR_WORK/scratch/round_n/fur (paths in the scripts) -> out/bonepicker, copied to ../bonepicker_n_f; then NOICONS=1 bash fine/build.sh bonepicker_n
cd $GEAR_WORK/scratch/round_n/fur && bash bp.sh chest helm hands feet legs
