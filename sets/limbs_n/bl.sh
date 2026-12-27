#!/bin/bash
# limbs_n/bl.sh <blender arguments>: legs_l/bl.sh at the lowest priority with three threads
exec nice -n 19 bash legs_l/bl.sh -t 3 "$@"
