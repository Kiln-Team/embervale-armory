#!/bin/bash
# story.sh <folder> "<shots>" key=value ...: each shot's still, one after the other
o=$1; l=$2; shift 2; mkdir -p "$o"; for n in $l; do timeout 170 bash "$(dirname "$0")/opening.sh" "$o/s$n.png" shot=$n "$@"; done
