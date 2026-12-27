#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# fine/build.sh <set ...>: finished sets as game files: texture levels (chest and joined pieces (join.py) 2048, the rest 1024), the cloth chest, bag pictures (sets_v1/icons_f). Then: GEAR_FINE in release/sw.env, release/swap.py, swap_icons.py. NOICONS=1: no bag pictures
cd "$(dirname "$0")/.."; BL=$GEAR_BLENDER
for s in "$@"; do
  d=${s}_f; P=$(ls $d/tex_src | grep -E "^(${PARTS:-cloak|helm|hood|hat|cap|pelt|chest|hands|feet|legs})$")
  for p in $P; do z=1024; { [ $p = chest ] || [ -d $d/work/${p}_alone ]; } && z=2048; n=0; until [ -f $d/tex/$p/albedo_mip00.png ] && [ $d/tex/$p/albedo_mip00.png -nt $d/tex_src/$p/base_color.png ]; do n=$((n+1)); [ $n -gt 3 ] && { echo "FAIL textures $s $p"; break; }; SET=../$d SIZE=$z bash noon_lion/build_textures.sh $p >/dev/null 2>&1 || sleep 10; done; done
  [[ "$P" == *chest* ]] && [ -f $d/work/chest_soft.npz ] && { python kit3/softchest.py $d > $d/work/softchest.log 2>&1 && grep -h "rigid vertices" $d/work/softchest.log | cut -c1-110 || { echo "FAIL softchest $s"; tail -2 $d/work/softchest.log; }; }
  [ -n "$NOICONS" ] && { echo "BUILT $s without pictures: $P"; continue; }
  for t in 1 2 3; do rm -f $d/work/icons.png; (cd noon_lion; ICON_NEW=_f $BL -b --factory-startup --python icons.py -- $s) > $d/work/icons.log 2>&1; grep -q "^DRAW" $d/work/icons.log && ! grep -q "Traceback" $d/work/icons.log && break; sleep 10; done
  (cd noon_lion; ICON_NEW=_f python icons.py --mips $s) > /dev/null 2>&1 || echo "FAIL icons $s"; echo "BUILT $s: $P"
done
