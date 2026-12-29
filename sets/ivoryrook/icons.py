"""The bag pictures, in the style of the other finished sets: blender -b --factory-startup --python ivoryrook/icons.py [-- armour|weapons ...], then python ivoryrook/icons.py --mips.
Armour: noon_lion/icons.py with our views; weapons: fine/weapon_icon.py. FINEDIR and ICON_OUT: another paint of the set, into another folder. -> icons/ivoryrook_<piece>, icons/set_checkplease, icons/set_lightinthewindow"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); SETS = os.path.dirname(ME); OUT = os.environ.get("ICON_OUT") or os.path.join(ME, "icons"); FINE = os.environ.get("FINEDIR") or os.path.join(SETS, "ivoryrook_f"); MIPS = "--mips" in sys.argv; WANT = [a for a in sys.argv if a in ("armour", "weapons")] or ["armour", "weapons"]


def read(f, *changes):
    s = open(os.path.join(SETS, f), encoding="utf-8").read()
    for a, b in changes: assert s.count(a) == 1, (f, a, s.count(a)); s = s.replace(a, b)
    return s


def run(s, f, **more): exec(compile(s, f, "exec"), {"__name__": "icons", "__file__": os.path.join(SETS, f), **more})
if "armour" in WANT:
    os.environ["ICON_NEW"] = "_f"; keep = sys.argv; sys.argv = ["icons.py", "ivoryrook"] + (["--mips"] if MIPS else [])
    s = read("noon_lion/icons.py", ('("stormcrown", {"helm": (', '("ivoryrook", {"helm": ((.62, -1, .10), (0, .02, 1.755), .50)}), ("stormcrown", {"helm": ('),
             ('        if s == "stormcrown":', '        if s == "ivoryrook": VIEW.update(chest=((.45, -1, .12), (0, .04, .98), 1.66), cloak=((-.35, 1, .10), (-.13, .22, 1.02), 1.30))\n        if s == "stormcrown":'),
             ('DST += NEW if NEW in ("_m", "_f") else "_v2"', 'DST = %r' % OUT), ('BASE, HERE = HERE, HERE + NEW;', 'BASE, HERE = HERE, %r;' % FINE))
    try: run(s, "noon_lion/icons.py")
    except SystemExit: pass
    sys.argv = keep
if "weapons" in WANT and not MIPS:
    keep = sys.argv; sys.argv = ["x", "--", "checkplease", "lightinthewindow"]
    run(read("fine/weapon_icon.py", ('J = json.load(open(os.path.join(HERE, "icons.json")))', 'J = {"checkplease": [%r, "sword", "--fill 1.0"], "lightinthewindow": [%r, "shield", "--tilt 0 --turn 20 --fill 0.94"]}' % (FINE, FINE)), ('os.path.join(SETS, "sets_v1", "icons_f", "w_" + k)', 'os.path.join(%r, "set_" + k)' % OUT)), "fine/weapon_icon.py"); sys.argv = keep
