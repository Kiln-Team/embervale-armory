#!/bin/bash
# waits for the pid file of the queue before it, then goes on
cd "$(dirname "$0")/.."; export THREADS=${THREADS:-2}; while [ "$(grep -c '^BATCH' "$1")" -lt "$2" ]; do sleep 3; done; bash lapis_g/batch_g.sh "make tex raw" sporecap; bash lapis_g/batch_g.sh "make tex fine look" nightglass mothoracle sunlily fenstalker
