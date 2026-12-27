"""python ribs/anchors.py: do the swinging chains of every <set>_r_f hang on the same joints as in <set>_f?"""
import glob, json, os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
for g in sorted(glob.glob(S + "/*_r_f/soft/chest.json")):
    p = g.replace("_r_f", "_f")
    if not os.path.exists(p): print(os.path.basename(g[:-16]), "has no soft/ now"); continue
    q = lambda f: (lambda c: c and (c["anchorHierarchyJoints"], [len(k["spheres"]) for k in c["chainColliders"]]))(json.load(open(f)).get("chain")); a, b = q(p), q(g); a == b or print(os.path.basename(os.path.dirname(os.path.dirname(g))), a, "->", b)
print("ANCHORS done")
