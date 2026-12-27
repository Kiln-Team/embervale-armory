#!/bin/bash
# film_all.sh <folder> <every> "<shots>" key=value ...: the shots' frames, one shot after the other; frames that exist are left alone; opening.py rests the graphics card itself
o=$1; e=$2; l=$3; shift 3; mkdir -p "$o"; for n in $l; do bash "$(dirname "$0")/opening.sh" "$o" shot=$n film=0-999-$e "$@" | grep -v "PICTURE" ; echo "shot $n done $(date +%T)"; done; echo ALLDONE
