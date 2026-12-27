#!/bin/bash
# limbs_n/all.sh "<sets>" "<pieces>" <steps ...>
cd "$(dirname "$0")/.."; A=$1; B=$2; shift 2; for s in $A; do for p in $B; do echo "== $s $p"; bash limbs_n/go6.sh $s $p "$@"; done; done; echo ALL DONE
