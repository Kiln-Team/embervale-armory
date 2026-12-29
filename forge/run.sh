#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../settings.sh"
# run.sh <args of blender>: three threads
$GEAR_BLENDER -t 3 -b "$@" < /dev/null
