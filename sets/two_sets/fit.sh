#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# fit.sh wolfskin|sporecap [head] [chest] [hands] [feet]: one Blender after another, sheets in ../<set>/work/
cd "$(dirname "$0")"; B=$GEAR_BLENDER; S=$1; shift
case $S in wolfskin) H=WB_H_wolfskin_hood C=WB_C_wolfskin_vest G=WB_G_wolfskin_bracer F=WB_S_wolfskin_greave K=pelt;;
 *) H=SS_H_sporecap_hat C=SS_C_sporecap_robe G=SS_G_sporecap_bracer F=SS_S_sporecap_greave K=cap;; esac
id() { basename "$(ls ../meshy_text/$1/tex1/*.glb | head -1)" .glb; }
mkdir -p ../$S/work ../$S/glb
for k in ${@:-head chest hands feet}; do n=$k; [ $k = head ] && n=$K
  case $k in
    head) $B -b --factory-startup --python fit_head.py -- $S tex1 $(id $H) ;;
    chest) $B -b --factory-startup --python fit_chest.py -- $S tex1 $(id $C) ;;
    hands) $B -b --factory-startup --python fit_limbs.py -- $S hands tex1 $(id $G) ;;
    feet) $B -b --factory-startup --python fit_limbs.py -- $S feet tex1 $(id $F) ;;
  esac 2>&1 | grep -E "^HEAD|^CHEST|^LIMB|^MAPS|Error|File \"C" | cut -c1-240
  python - ../$S/work/$n $k <<'PY'
import sys
from PIL import Image
p,k=sys.argv[1:]; n=['front','tq','side','back']+(['bent_front','bent_back'] if k=='chest' else [])
s=Image.new('RGB',(600*len(n),600))
for i,x in enumerate(n): s.paste(Image.open('%s_%s.png'%(p,x)).convert('RGB').resize((600,600)),(i*600,0))
s.save(p+'_sheet.png')
PY
done
