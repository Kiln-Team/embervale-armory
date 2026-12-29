"""view2.py with the head bowed as in the game's idle pose (15 degrees; BOW=0 for upright) and places for looking at a face: f0 f35 f90 near, d0 d35 from 4 m. HELM_<name>=<folder>: this set's helm out of another folder (glb/, tex_src/)."""
import os
ME = os.path.dirname(os.path.abspath(__file__)); T = open(os.path.join(ME, "view2.py"), encoding="utf8").read(); B = float(os.environ.get("BOW", 15))
for old, new in (('POSE = [("j040"', 'POSE = [("j016", [(X, %g)]), ("j017", [(X, %g)])] + [("j040"' % (B / 3, B * 2 / 3)), ('    for k in ("helm", "chest", "hands", "legs", "feet"):\n', '    for k in ("helm", "chest", "hands", "legs", "feet"):\n        D = os.environ.get("HELM_" + nm, d) if k == "helm" else d\n'),
    ("V = dict(", "V = dict(f0=(0, 1.35, 1.72, 1.70, 20, 700, 700), f35=(-35, 1.35, 1.75, 1.70, 20, 700, 700), f90=(-90, 1.35, 1.72, 1.70, 20, 700, 700), d0=(0, 4., 1.6, 1.42, 17, 480, 560), d35=(35, 4., 1.6, 1.42, 17, 480, 560), ")):
    assert T.count(old) == 1, old; T = T.replace(old, new)
exec(compile(T, os.path.join(ME, "view2.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(ME, "view2.py")})
