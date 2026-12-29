"""fine/paint.py with this set's own settings, kept here and not in fine/settings.json: python duskswallow/paint.py <src> <piece> <dst>. Black lacquer, almost whole; copper borders that shine on their ridges."""
import os, sys
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fine", "paint.py"); T = open(F, encoding="utf8").read()
SET = {"all": dict(inlay=None, engrave=0, etch=None, lift=1.0, stitch=0, thread=.003, folds=.9, wear=.45, dents=.05, scratches=.12, dirt=.14, tool=None, edge=[.50, .36, .29], old_metal=1.0, even=.5),
       "rapier": dict(dents=.05, scratches=.16, wear=.45, dirt=.10)}


def put(old, new):
    global T
    assert T.count(old) == 1, (T.count(old), old); T = T.replace(old, new)


put("m * st(small, .66, .76) * .30", "0")                         # no pale specks in the middle of a plate
put("J = J.get(BASE, {});", "J = %r;" % SET)
sys.argv[0] = F; exec(compile(T, F, "exec"), {"__name__": "__main__", "__file__": F})
