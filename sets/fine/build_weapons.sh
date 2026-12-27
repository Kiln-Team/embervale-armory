#!/bin/bash
# fine/build_weapons.sh: every finished weapon as game files: texture levels (1024), and for one with swinging parts the game model with its chains (kit3/swingweapon.py)
cd "$(dirname "$0")/.."
for d in *_f; do for p in $(ls $d/tex_src | grep -vE "^(chest|hands|feet|legs|helm|hood|hat|cloak)$"); do
  [ -f $d/tex_src/$p/base_color.png ] || continue
  n=0; until [ -f $d/tex/$p/albedo_mip00.png ] && [ $d/tex/$p/albedo_mip00.png -nt $d/tex_src/$p/base_color.png ]; do n=$((n+1)); [ $n -gt 3 ] && { echo "FAIL textures $d $p"; break; }; SET=../$d SIZE=1024 bash noon_lion/build_textures.sh $p >/dev/null 2>&1 || sleep 10; done
  [ -f $d/work/${p}_chains.json ] && { python kit3/swingweapon.py $d $p ../export_2026-12-22_t1/models/wpn_staff_01 > $d/work/swing.log 2>&1 && grep -h SWING $d/work/swing.log | cut -c1-120 || { echo "FAIL swing $d $p"; tail -2 $d/work/swing.log; }; }
  echo "BUILT $d $p"
done; done
