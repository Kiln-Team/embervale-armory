#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# bash kit3/graft_weapon.sh <name> <piece>: a finished weapon with swinging charms, from the textures to the game model and its texture levels
set -e; cd "$(dirname "$0")/.."; B=$GEAR_BLENDER; T=$GEAR_EMF/blender; W="$(cygpath -m "$PWD")"
python kit3/graft_weapon.py tex $1 | cut -c1-200
"$B" -b --factory-startup --python kit3/graft_weapon.py -- $1 2>&1 | grep -E "GRAFT|KIT|Error|, line" | cut -c1-300
"$B" -b --factory-startup --python $T/rebind_to_rig.py -- $W/../fit/game_wpn_staff_01.glb $W/$1_soft/glb/$2.glb $W/$1_soft/glb/$2_rigged.glb --in-place 2>&1 | grep -iE "distance|unweighted|Error|wrote|REBIND" | cut -c1-300
python kit3/swingweapon.py $1_soft $2 ../export_2026-12-22_t1/models/wpn_staff_01
SET=../$1_soft bash noon_lion/build_textures.sh $2
