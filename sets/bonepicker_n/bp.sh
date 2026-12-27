. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
# bp.sh <piece...>: Bonepicker
export SFX= PLACES=1 PYTHONPATH=$GEAR_WORK/py; F=$GEAR_WORK/scratch/round_n/fur; S=$GEAR_ROOT/sets
for p in "$@"; do python ownfine.py bonepicker $p "where:np.isin(n,[48,64])&(sat<95)" | grep -v "^$"; python fur2.py bonepicker $p $F/fine/bonepicker none $F/out/bonepicker "$(cat bonepicker_$p.json)" || continue; v=$p; [ $p = helm ] && v=hood; bash look2.sh $F/out/bp_$p $p $v $S/bonepicker $F/out/bonepicker; done
