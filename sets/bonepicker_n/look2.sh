#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# look2.sh <stem> <piece> <views name> <folder...>
cd $GEAR_WORK/scratch/round_n/fur
declare -A V
V[chest]='[["shoulder",[-1,-0.8,0.2],[-0.3,0.02,1.36],0.5],["collar",[0.1,-1,0.25],[0,-0.05,1.48],0.5],["hip",[0.8,-1,0.1],[0.12,-0.05,1.02],0.45],["shback",[-0.8,1,0.2],[-0.2,0.05,1.42],0.6]]'
V[hood]='[["front",[0,-1,0.05],[0,0,1.74],0.5],["tq",[0.8,-1,0.15],[0,0,1.74],0.5],["side",[1,0,0.05],[0,0,1.74],0.5],["back",[0.3,1,0.15],[0,0,1.72],0.5]]'
V[skirt]='[["front",[0,-1,0.05],[0,0,0.85],0.6],["side",[1,-0.3,0.05],[0,0,0.85],0.6],["back",[0.2,1,0.05],[0,0,0.85],0.6]]'
V[back]='[["back",[0,1,0.1],[0,0.1,1.4],0.7],["tq",[0.7,1,0.1],[0,0.1,1.4],0.7],["low",[-0.2,1,-0.3],[0,0.1,1.38],0.4]]'
V[legs]='[["front",[0,-1,0.05],[0,0.03,0.62],0.9],["side",[-0.9,-0.4,0.1],[-0.12,0.03,0.62],0.6],["back",[0.4,1,0.1],[0,0.03,0.62],0.9]]'
V[hands]='[["front",[-0.3,-1,0.15],[-0.45,0.06,1.12],0.4],["tq",[-1,-0.6,0.35],[-0.45,0.06,1.12],0.4],["back",[-0.2,1,0.3],[-0.45,0.06,1.12],0.4]]'
V[feet]='[["front",[0,-1,0.15],[0,0.03,0.33],0.55],["tq",[-0.9,-1,0.35],[-0.12,0.03,0.36],0.4],["back",[0.4,1,0.3],[0,0.03,0.33],0.55]]'
export VIEWS="${V[$3]}"
$GEAR_BLENDER -b --factory-startup --python look2.py -- "$1" $2 "${@:4}" 2>&1 | grep -E "Error|line [0-9]+"
python - "$1" "$3" $(( $# - 3 )) "$VIEWS" <<'Q'
import sys,json
from PIL import Image
st,_,n,v=sys.argv[1:]; v=json.loads(v); n=int(n); W=700; s=Image.new('RGB',(W*len(v),W*n))
for i in range(n):
    for j,x in enumerate(v): s.paste(Image.open('%s_%d_%s.png'%(st,i,x[0])).convert('RGB').resize((W,W),3),(j*W,i*W))
s.save(st+'.jpg',quality=90)
Q
