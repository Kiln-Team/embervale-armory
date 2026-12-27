#!/bin/bash
# flameguard2/run.sh <piece ...>: paint and build; the pictures are work/<piece>_{front,tq,side,back}.png
cd "$(dirname "$0")/.."; for q in "$@"; do python flameguard2/tex.py $q 2>&1 | grep -E "TEX|Error|line [0-9]+, in"; bash lapis_g/bl.sh -b --factory-startup --python flameguard2/make.py -- $q 2>&1 | grep -E "^KIT|^PARTS|Error|line [0-9]+, in" | cut -c1-500; done
