"""Blender: the Glasswing gauntlets: four slim wings fold back from the knuckles to a lacquer clasp at the wrist, the glove open between them; each finger carries leaf-thin plates of lacquer and wing."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
HAND = open_(ME, "glasswing"); under(SEAM, thick=.0009); wrists(M1, S1, .0013, .0018, .0014, bow=.004, n=1)
A = [(-.0265, -.016), (-.0150, -.0135), (-.0030, -.0135), (.0085, -.016)]; Z = [(-.0585, -.0935), (-.0345, -.1105), (-.0085, -.1165), (.0170, -.1150)]
for i in (0, 3, 1, 2):
    f = blade(A[i], Z[i], (.0120, .0128, .0128, .0118)[i], (.42, .74, .95, 1, .92, .68, .12), .0022 + .0010 * (i in (1, 2)), .0030 + .0010 * (i in (1, 2)), bend=(-.0030, -.0010, .0010, .0030)[i], hug=.10); slab("wing", f, .0011, M2, 9, 12, .0012, .0008, .0014, seed=4 + i, weight=HAND, amount=.24, vs=np.linspace(0, 1, 12)); rim(f, "all", .0010, S1, .0008, 17, HAND)
    for u0, u1 in ((.50, .50), (.50, .16), (.50, .84)): v = np.linspace(.03 if u0 == u1 else .30, .93 if u0 == u1 else .74, 9 if u0 == u1 else 6); P, N = many(f, np.linspace(u0, u1, len(v)) if u0 != u1 else .5, v); tube("vein", P + N * .0021, .00085 * np.linspace(1, .5, len(v)), S1, 5, HAND, n=N)
g = lame_h(.006, -.0230, .0066, .0016, front=POINT(.0110, 1.4), x0=.0065, x1=-.0065, droop=.0018); slab("clasp", g, .0020, M1, 13, 8, .0022, seed=9, weight=HAND, amount=.20); rim(g, "all", .0014, S1, .0014, 17, HAND); p, n = g(.5, .62); gem(p + n * .0036, n, .0052, S5, S1, HAND, 1., 12)
fingers([M1, M2, M1], S1, .0009, half=(1.02, 1.0, .98, .82, 1.0), thick=.0012, crown=.0010, keel=.0010, front=[POINT(.0055, 1.3), POINT(.0050, 1.3), POINT(.0045, 1.2)], back=BOW(-.0020), rise=.0012, narrow=(.10, .16, .40), where="front")
end()
