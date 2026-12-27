"""python flameguard2/cloak_mesh.py: the cloak's grid and cloth: noon_lion/make_cloak.py with the Flameguard's measures (a soldier's: to the calves, narrow enough at the shoulders for the grate of coals)"""
import os, sys
f = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "noon_lion", "make_cloak.py")); s = open(f, encoding="utf8").read()
for a, b in (('TANK = os.path.join(', 'LENGTH, TOP, BOTTOM = 1.08, .36, .84\nTANK = os.path.join('), ('SET in ("bonepicker"', 'SET in ("flameguard2", "bonepicker"')): assert s.count(a) == 1, a; s = s.replace(a, b)
os.chdir(os.path.dirname(f)); sys.path.insert(0, os.path.dirname(f)); sys.argv = [f, "flameguard2"]; exec(compile(s, f, "exec"), {"__name__": "__main__", "__file__": f})
