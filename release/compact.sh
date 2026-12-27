#!/bin/bash
# compact.sh: sets/sets_v1/mod -> release/mod (binary textures and meshes, compact.lua)
set -euo pipefail; cd "$(dirname "$0")"; M=../sets/sets_v1/mod
rm -rf ./mod; mkdir -p mod/src mod/bin; ls $M/src > $M/files.txt; trap 'rm -f ../sets/sets_v1/mod/files.txt' EXIT
luajit compact.lua $M mod; cp $M/mod.json mod/; du -sh $M mod
