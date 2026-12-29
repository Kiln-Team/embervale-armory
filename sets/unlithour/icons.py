"""The bag pictures, in the style of the other finished sets: blender -b --factory-startup --python unlithour/icons.py [-- armour|staff ...], then python unlithour/icons.py --mips.
Armour: noon_lion/icons.py with our views; weapons: fine/weapon_icon.py. -> icons/unlithour_<piece>, icons/set_fivetotwelve"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); SETS = os.path.dirname(ME); OUT = os.path.join(ME, "icons"); MIPS = "--mips" in sys.argv; WANT = [a for a in sys.argv if a in ("armour", "staff")] or ["armour", "staff"]


def read(f, *changes):
    s = open(os.path.join(SETS, f), encoding="utf-8").read()
    for a, b in changes: assert s.count(a) == 1, (f, a, s.count(a)); s = s.replace(a, b)
    return s


def run(s, f, **more): exec(compile(s, f, "exec"), {"__name__": "icons", "__file__": os.path.join(SETS, f), **more})
if "armour" in WANT:
    os.environ["ICON_NEW"] = "_f"; keep = sys.argv; sys.argv = ["icons.py", "unlithour"] + (["--mips"] if MIPS else [])
    s = read("noon_lion/icons.py", ('("stormcrown", {"helm": (', '("unlithour", {"helm": ((.62, -1, .08), (0, .10, 1.88), .86)}), ("stormcrown", {"helm": ('),
             ('        if s == "stormcrown":', '        if s == "unlithour": VIEW.update(chest=((.45, -1, .12), (0, .04, .98), 1.96), cloak=((-.35, 1, .10), (0, .22, .92), 1.40))\n        if s == "stormcrown":'),
             ('DST += NEW if NEW in ("_m", "_f") else "_v2"', 'DST = %r' % OUT))
    try: run(s, "noon_lion/icons.py")
    except SystemExit: pass
    sys.argv = keep
if "staff" in WANT and not MIPS:
    keep = sys.argv; sys.argv = ["x", "--", "fivetotwelve"]
    run(read("fine/weapon_icon.py", ('J = json.load(open(os.path.join(HERE, "icons.json")))', 'J = {"fivetotwelve": ["unlithour_f", "staff", "--turn 90 --fill 1.12"]}'), ('os.path.join(SETS, "sets_v1", "icons_f", "w_" + k)', 'os.path.join(%r, "set_" + k)' % OUT)), "fine/weapon_icon.py"); sys.argv = keep
