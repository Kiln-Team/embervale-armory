#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../../settings.sh"
# fine/weapons_x/finish.sh <folder_x> <piece> <old glb> <grip from> <grip to>: the game's textures (1024), the swinging model if the weapon has charms, and the check against the old weapon
X="$(cd "$(dirname "$0")" && pwd)"; cd "$X/../.."; export PYTHONPATH=${GEAR_PY:-$GEAR_WORK/py}; d=$1; p=$2; g=$d/glb/$p.glb; [ -f $d/glb/${p}_rigged.glb ] && g=$d/glb/${p}_rigged.glb
bash $X/room.sh 6 || exit 1; SET=../$d SIZE=${SIZE:-1024} bash noon_lion/build_textures.sh $p 2>&1 | grep -iE "error|fail|cannot"; echo "TEXTURES $d $p: $(find $d/tex/$p -type f | wc -l) files"
[ -f $d/work/${p}_chains.json ] && python kit3/swingweapon.py $d $p ../export_2026-12-22_t1/models/wpn_staff_01 2>&1 | tail -n 2 | cut -c1-200
python $X/check.py $3 $g $4 $5
