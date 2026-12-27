#!/bin/bash
# fine/limbs.sh "<pieces>" <set ...>: builds pieces of many sets again with the kit as it is now (into <set>_fur) and puts them through the finishing pass
cd "$(dirname "$0")/.."; P=$1; shift
for s in "$@"; do f=4; case $s in tuskreaver|silverhart) f=3;; esac
  for p in $P; do for x in _v2 _soft ""; do [ -f $s$x/make.py -a -d $s$x/tex_src/$p ] && { FUR=$f bash fine/fur.sh $s$x $s $p 2>&1 | grep -E "Error|KIT"; break; }; done; done
  bash fine/batch.sh "$P" $s | cut -c1-150
done
