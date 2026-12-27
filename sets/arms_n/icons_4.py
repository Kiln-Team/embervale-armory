"""blender -b --factory-startup --python arms_n/icons_3.py: the bag pictures of the fourth round, <folder>/icons/<piece>, as fine/weapon_icon.py makes them"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(HERE, "..", "fine", "weapon_icon.py"); s = open(F, encoding="utf8").read(); J0 = json.load(open(os.path.join(HERE, "..", "fine", "icons.json"))); MINE = {k: [d] + J0[k][1:] for k, d in dict(mendshield="mendshield_n", chimestaff="chime_n", lilystaff="lilystaff_n", orrery="orrery_n", mothstaff="moth_n", mothwand="moth_n", glaive="glaive_n", khopesh="khopesh_n", clamshield="clamshield_n").items()}
def once(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
once('J = json.load(open(os.path.join(HERE, "icons.json")))', 'J = MINE'); once('K = sys.argv[sys.argv.index("--") + 1:] or [k for k in J if J[k][0]]', 'K = list(MINE)'); once('out = os.path.join(SETS, "sets_v1", "icons_f", "w_" + k)', 'out = os.path.join(SETS, J[k][0], "icons", J[k][1])')
exec(compile(s, F, "exec"), {"__name__": "__main__", "__file__": F, "MINE": MINE})
