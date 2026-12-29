#!/bin/bash
# duskswallow/all.sh [pieces]: everything of the chest (both bodies), or the named pieces
cd "$(dirname "$0")"
for q in ${@:-chest}; do bash go.sh $q tex; [ $q = chest ] && { bash go.sh chest make; bash go.sh chest_fem make; }; bash go.sh $q ${MAKE:+make} fine paint | grep -v settings; done; [ "${1:-chest}" = chest ] && python twin.py
exit 0
