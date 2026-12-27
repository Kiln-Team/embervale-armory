#!/usr/bin/env bash
. "$(dirname "${BASH_SOURCE[0]}")/../settings.sh"
# film_zones.sh <folder> <zone>...: films the zones one after the other and makes a sheet of each, four pictures a set
export STUDIO_GAME=2; cd "$(dirname "$0")"; F=$1; shift
for z in "$@"; do
  "$GEAR_STUDIO/.venv/Scripts/python" -u ring.py film "$F" --zones "$z" --takes 2 2>&1 | grep "repeated\|rror"
  a=(); for f in "$F"/z"$z"_*.mp4; do nice -n 19 ffmpeg -y -loglevel error -i "$f" -vf "fps=0.9,scale=480:-1,tile=4x1" -frames:v 1 "${f%.mp4}.jpg"; a+=(-i "${f%.mp4}.jpg"); done
  nice -n 19 ffmpeg -y -loglevel error "${a[@]}" -filter_complex "vstack=inputs=$((${#a[@]}/2))" "$F/zone$z.jpg"
done
