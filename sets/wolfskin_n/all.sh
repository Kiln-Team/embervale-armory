. "$(dirname "${BASH_SOURCE[0]}")/../../settings.sh"
cd $GEAR_WORK/scratch/round_n/fur
r(){ [ -n "$ONLY" ] && [[ ! "$1 $2" =~ $ONLY ]] && return; echo "== $1 $2"; bash full.sh "$@" 2>&1 | grep -v "islands\|square\|nothing"; }
r tuskreaver chest tuskreaver_f/work/n_before tuskreaver_fur_chest tuskreaver_fur tuskreaver
r tuskreaver hands tuskreaver_g_f tuskreaver_fur_hands tuskreaver_g tuskreaver_g
r tuskreaver feet tuskreaver_t_f tuskreaver_t_feet tuskreaver_t tuskreaver_t
VIEW=hood r tuskreaver helm tuskreaver_f/work/n_before tuskreaver_v2_helm tuskreaver_v2 tuskreaver
r mothoracle hood mothoracle_f/work/n_before mothoracle_v2_hood mothoracle_v2 mothoracle
r mothoracle hands mothoracle_g_f mothoracle_fur_hands mothoracle_g mothoracle_g
r mothoracle feet mothoracle_t_f mothoracle_t_feet mothoracle_t mothoracle_t
r mothoracle chest mothoracle_f/work/n_before mothoracle_fur_chest mothoracle_fur mothoracle
r silverhart hood silverhart_h3_f silverhart_h3_hood silverhart_h3 silverhart_h3
r silverhart hands silverhart_g_f silverhart_fur_hands silverhart_g silverhart_g
r silverhart feet silverhart_t_f silverhart_t_feet silverhart_t silverhart_t
r silverhart chest silverhart_f/work/n_before silverhart_fur_chest silverhart_fur silverhart
r snowdrift chest snowdrift_f snowdrift_fur_chest snowdrift_fur snowdrift
r snowdrift hands snowdrift_b_f snowdrift_b_hands snowdrift_b snowdrift_b
r snowdrift feet snowdrift_b_f snowdrift_b_feet snowdrift_b snowdrift_b
W=$GEAR_WORK/scratch/round_n/fur; S=$GEAR_ROOT/sets
o(){ [ -n "$ONLY" ] && [[ ! "$1 $2" =~ $ONLY ]] && return; echo "== $1 $2"; for t in 1 .92 .84 .77 .7 .6 .5; do THIN=$t python fur2.py $1 $2 $W/fine/$1 $3 $W/out/$1 "$(cat $1_$2.json)"; e=$?; [ $e = 7 ] || break; done | grep -v "islands\|square\|nothing"; [ -n "$NOLOOK" ] || bash look2.sh $W/out/$1_$2 $2 $4 $S/$1_f $W/out/$1; }
o snowdrift hat snowdrift_fur_hat.npz hood
o wolfskin pelt none hood
o wolfskin chest none chest
o wolfskin feet none feet
o wolfskin hands wolfskin_hands.npz hands
