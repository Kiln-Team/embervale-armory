#!/bin/bash
cd "$(dirname "$0")/.."; export THREADS=${THREADS:-2}; bash lapis_g/batch_g.sh "make tex raw" sporecap nightglass mothoracle fenstalker sunlily; bash lapis_g/batch_g.sh "make tex fine look" silverhart lapis moonjelly aurora greenwood
