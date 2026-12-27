#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# lapis_g/batch_g.sh "<steps>" <set ...>: go.sh for several sets, one after the other; log in helpers/gloves/<set>.log
cd "$(dirname "$0")/.."; k=$1; shift; for s in "$@"; do bash lapis_g/go.sh $s $k > $GEAR_WORK/helpers/gloves/$s.log 2>&1; echo "BATCH $s: $(grep -E 'Error|G done' $GEAR_WORK/helpers/gloves/$s.log | tail -2 | cut -c1-200)"; done
