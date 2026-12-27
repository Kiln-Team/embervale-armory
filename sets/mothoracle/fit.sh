#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# fit.sh [hat|chest|...]: paints and builds the Lantern-Moth Oracle's pieces, one Blender at a time, a sheet of each in work/<piece>_sheet.png
cd "$(dirname "$0")"
for k in ${@:-chest}; do T=${k}_tex.py; M=make_$k.py; [ -f $M ] || { T="limb_tex.py $k"; M=make_limbs.py; }
  case $k in staff|wand) T="weapon_tex.py $k"; M=make_weapons.py;; esac

  python $T && $GEAR_BLENDER -b --factory-startup --python $M -- $k 2>&1 | grep -E "^HAT|^CHEST|^KIT|^LIMB|^CAPE|Error|File \"C|line [0-9]+, in" | cut -c1-300
  python - $k <<'PY'
import sys,glob
from PIL import Image
k=sys.argv[1]; n=[x for x in ('front','tq','tq2','side','back') if glob.glob('work/%s_%s.png'%(k,x))][:4]
s=Image.new('RGB',(2000,2000))
for i,x in enumerate(n): s.paste(Image.open('work/%s_%s.png'%(k,x)).convert('RGB').resize((1000,1000)),(i%2*1000,i//2*1000))
s.save('work/%s_sheet.png'%k)
PY
done
