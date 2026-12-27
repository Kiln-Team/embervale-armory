#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# body.sh <set>: whole set old and new -> $GEAR_WORK/round_n/<set>.jpg
cd $GEAR_WORK/scratch/round_n/fur; S=$GEAR_ROOT/sets; O=${NEWD:-$GEAR_WORK/scratch/round_n/fur/out/$1}; mkdir -p $GEAR_WORK/round_n body
for w in old new; do [ $w = old ] && { export NEW=$S/$1${SFX-_f}/work/n_before; [ -d $NEW/glb ] || export NEW=$S/$1${SFX-_f}; } || export NEW=$O
$GEAR_BLENDER -b --factory-startup --python body.py -- $1 x $GEAR_WORK/scratch/round_n/fur/body/$1_$w stand 2>&1 | grep -E "Error|line [0-9]+|VIEW"; done
python - $1 <<'Q'
import sys
from PIL import Image
s=sys.argv[1]; W=900; I=Image.new('RGB',(4*W,2*W))
for r,w in enumerate(('old','new')):
    for c,v in enumerate(('front','nfront','nback','back')): I.paste(Image.open('body/%s_%s_stand_%s.png'%(s,w,v)).convert('RGB').resize((W,W)),(c*W,r*W))
I.save('$GEAR_WORK/round_n/%s.jpg'%(s+("_2" if s in ("silverhart","mothoracle","tuskreaver") else "")),quality=90)
Q
