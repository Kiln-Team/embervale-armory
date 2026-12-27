#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# gen.sh preview|refine <folder name> <sub> "<prompt>" [preview id]   -> one Meshy task, download, turnaround sheet
mode=$1; name=$2; sub=$3; prompt=$4; pid=$5
B=$GEAR_ROOT/sets/meshy_text
W=$GEAR_ROOT/sets
M=$GEAR_EMF/meshy.py
mkdir -p $B/$name/$sub; cd $B/$name
if [ $mode = preview ]; then out=$(python -I $M preview "$prompt" --polycount 30000 2>&1 | tail -1); else out=$(python -I $M refine $pid "$prompt" 2>&1 | tail -1); fi
id=$(echo "$out" | grep -o '[0-9a-f]\{8\}-[0-9a-f-]\{27\}'); [ -z "$id" ] && { echo "$name FAILED: $out"; exit 1; }
echo "$mode $id: $prompt" >> $B/$name/prompts.txt
for i in $(seq 1 40); do sleep 20; st=$(python -I $M status $id 2>&1 | tail -1); echo "$st" | grep -q "SUCCEEDED\|FAILED" && break; done
echo "$st" | grep -q SUCCEEDED || { echo "$name $id not done: $(echo $st | cut -c1-200)"; exit 1; }
python -I $M download $id "$B/$name/$sub" >/dev/null 2>&1
"$GEAR_BLENDER" --background --factory-startup --python "$W/meshy/views/render_turnaround.py" -- "$W/meshy_text/$name/$sub/$id.glb" "$W/meshy_text/$name/${sub}_r" --size 900 >/dev/null 2>&1
python - "$sub" <<'PY'
import sys
from PIL import Image
s=sys.argv[1]
ims=[Image.open('%s_r/%s.png'%(s,n)).convert('RGBA') for n in ('front','side','back','tq')]
h=max(i.height for i in ims); sh=Image.new('RGB',(sum(i.width for i in ims),h),(222,222,222)); x=0
for i in ims:
    bg=Image.new('RGBA',i.size,(222,222,222,255)); bg.alpha_composite(i); sh.paste(bg.convert('RGB'),(x,0)); x+=i.width
sh.thumbnail((2400,900)); sh.save('%s_views.png'%s)
PY
echo "$name $mode $id done"
