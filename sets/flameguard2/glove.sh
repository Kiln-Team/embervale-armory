#!/bin/bash
. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# flameguard2/glove.sh: the hands: after run.sh hands (the bracer): the glove, its painting, the names of its materials for the finishing pass
cd "$(dirname "$0")/.."; export PYTHONPATH=$GEAR_WORK/py; python fine/kinds.py flameguard2 hands > flameguard2/glove/cuff/work/hands_kinds.json; mkdir -p flameguard2/glove_f/work
bash lapis_g/bl.sh -b --factory-startup --python flameguard2/glove/make.py 2>&1 | grep -E "^G |Error|line [0-9]+, in" | cut -c1-600; python flameguard2/glove/tex.py 2>&1 | grep -E "^GPAINT|Error|line [0-9]+, in"; mkdir -p flameguard2_f/work; cp flameguard2/glove_f/work/hands_kinds.json flameguard2_f/work/
