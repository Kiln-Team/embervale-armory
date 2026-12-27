#!/bin/bash
# lapis_g/makes.sh <set ...>: only the models, to find mistakes quickly
cd "$(dirname "$0")/.."; for s in "$@"; do echo "== $s"; bash lapis_g/go.sh $s make | grep -v "drops\|cuff keeps\|G body"; done
