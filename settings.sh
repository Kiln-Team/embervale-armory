# the outside folders for the shell scripts (Git Bash): the same variables and defaults as gear_paths.py, which explains them
_gear_mixed() { if command -v cygpath > /dev/null; then cygpath -m "$1"; else echo "$1"; fi; }
GEAR_ROOT="$(_gear_mixed "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)")"
export GEAR_ROOT
export GEAR_WORK="${GEAR_WORK:-$GEAR_ROOT/work}"
export GEAR_EMF="${GEAR_EMF:-$(dirname "$GEAR_ROOT")/emf-enshrouded/tools/models}"
export GEAR_BLENDER="${GEAR_BLENDER:-blender}"
export GEAR_GAME="${GEAR_GAME:-$GEAR_WORK/game}"
export GEAR_GAME2="${GEAR_GAME2:-$GEAR_GAME}"
export GEAR_EMM="${GEAR_EMM:-emm}"
export GEAR_STAGE="${GEAR_STAGE:-$GEAR_WORK/_gear_stage}"
export GEAR_STUDIO="${GEAR_STUDIO:-$GEAR_WORK/studio}"
export GEAR_KILN_TESTS="${GEAR_KILN_TESTS:-$GEAR_WORK/kiln-tests}"
export GEAR_DUMPS="${GEAR_DUMPS:-$GEAR_WORK/dumps}"
if command -v cygpath > /dev/null; then GEAR_WORK_W="$(cygpath -w "$GEAR_WORK")"; else GEAR_WORK_W="$GEAR_WORK"; fi      # with backslashes, for mklink
export GEAR_WORK_W
