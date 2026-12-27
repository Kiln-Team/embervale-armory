"""blender -b --factory-startup --python roots.py -- <make.py> <piece> <out.npz>: every fur() call of a set's script, recorded; nothing is written into the set"""
import sys, os
a = sys.argv[sys.argv.index("--") + 1:]; mk, piece, out = a[0], a[1], a[2]; sets = os.path.dirname(os.path.dirname(os.path.abspath(mk)))
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.join(sets, "kit3"), os.path.join(sets, "harvest")]
import numpy as np, kit3
R = []
def fur(P, n, d, ln, wd, r, seed=0, lift=.35, bend=.10, rows=5):
    P = np.array(P, float); R.append((P, np.array(np.broadcast_to(n, P.shape), float), np.array(np.broadcast_to(d, P.shape), float), ln, wd, seed, lift, bend))
try:
    import sculpt
    def coat(P, n, d, ln, wd, r, seed=0, lift=.35, bend=.10, strands=5, two=False, at=None, wild=1.0): fur(P, n, d, ln, wd, r, seed, lift, bend)
    sculpt.coat = coat
except ImportError: pass
class Stop(Exception): pass
def end(*a, **k): raise Stop
kit3.fur = fur; kit3.end = end; sys.argv = [mk, piece]
try: exec(compile(open(mk, encoding="utf-8").read(), mk, "exec"), {"__file__": mk, "__name__": "__main__"})
except Stop: pass
o = {}
for i, (P, n, d, *q) in enumerate(R): o["P%d" % i], o["n%d" % i], o["d%d" % i], o["q%d" % i] = P, n, d, np.array(q, float)
np.savez(out, count=len(R), **o); print("ROOTS", piece, len(R), "rows", [(len(r[0]), r[3], r[5]) for r in R])
