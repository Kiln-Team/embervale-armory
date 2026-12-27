"""blender -b --factory-startup --python flameguard_w2/icons.py -- <name ...> (none: all eight): the bag pictures icons/<name>/albedo_mip00.png .. 08, made as fine/weapon_icon.py makes the finished weapons'"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(HERE, "..", "fine", "weapon_icon.py"); s = open(F, encoding="utf8").read()
MINE = {"falchion": "--fill 1.06", "sickle": "--fill .97", "morning_star": "--fill 1.10", "scythe": "--fill 1.0", "war_pick": "--fill 1.10", "shield": "--tilt 0 --turn 20 --fill 0.94", "bow": "--fill 1.0", "flail": "--fill 1.10"}
K_ = [k for k in sys.argv[sys.argv.index("--") + 1:] if k in MINE] or list(MINE)
def once(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
once('J = json.load(open(os.path.join(HERE, "icons.json")))', 'J = {k: ["flameguard_w2", k, o] for k, o in MINE.items()}'); once('K = sys.argv[sys.argv.index("--") + 1:] or [k for k in J if J[k][0]]', 'K = K_'); once('out = os.path.join(SETS, "sets_v1", "icons_f", "w_" + k)', 'out = os.path.join(SETS, "flameguard_w2", "icons", k)')
s = s.replace('"OPTIX"', '"NONE"').replace('device = "GPU"', 'device = "CPU"'); exec(compile(s, F, "exec"), {"__name__": "__main__", "__file__": F, "MINE": MINE, "K_": K_})
