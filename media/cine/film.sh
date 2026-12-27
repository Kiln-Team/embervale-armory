#!/bin/bash
# film.sh <folder> <last frame> [key=value ...]: the film in pieces of 18 frames (each under a minute), with a pause between them so a game running beside it keeps the graphics card
D=$1; N=$2; shift 2; for ((a=0; a<=N; a+=18)); do bash "$(dirname "$0")/run.sh" "$D" film=$a-$((a+17)) "$@" | grep -i "error\|FRAME" | tail -1; sleep 25; done
