#!/bin/bash
cd "$(dirname "$0")/.."; export THREADS=${THREADS:-2}; while [ "$(grep -c '^BATCH' "$1")" -lt "$2" ]; do sleep 3; done; bash lapis_g/batch_g.sh "make tex raw" sporecap aurora; bash lapis_g/batch_g.sh "make tex fine look" greenwood sporecap aurora
