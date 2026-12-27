"""Blender: the Harvest Warden's trousers: worn canvas, patched at both knees, tied with twine under the knee as field hands do. make.py -> glb/legs_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from legs3 import *  # noqa
p = begin(ME, "legs")
drape(.44, long=((.40, 0), (.455, .10), (.50, .22), (.56, .13), (.64, .17), (.76, .08), (.90, .03)), wide=((.43, 0), (.50, .12), (.60, .17), (.75, .12), (.86, 0)),
      room=((.44, .004), (.47, .014), (.50, .022), (.62, .026), (.74, .022), (.80, .014), (.88, .007), (.96, .002), (1.05, .0006)), bands=((.478, .008, .0022),))


def parts(s):
    seamline(OUT, .985, .43, p.S4); seamline(IN + .15, .80, .43, p.S4); K_ = .555 + .006 * s
    if s == 0:
        patch(K_, -.05, .060, .056, p.M1, stitch=p.S3, seed=3, turn=.05, rag=.05, rows=19, cols=21); patch(K_ + .052, -.62, .030, .030, p.M2, off=.0034, stitch=p.S3, step=.009, seed=4, turn=-.25, rag=.10, rows=11, cols=11)
    else:
        patch(K_, .02, .066, .052, p.M2, stitch=p.S3, seed=5, turn=-.06, rag=.07, rows=19, cols=21); patch(.690, -.35, .036, .040, p.M1, stitch=p.S3, step=.010, seed=6, turn=.18, rag=.08, rows=13, cols=13)
        for i in range(5):                                          # a tear drawn together
            z = .625 - .0085 * i; a = np.linspace(.50, .78, 6) + .02 * math.sin(i * 3); cord(a, z + .004 * np.sin(np.linspace(0, 3, 6)), .0008, .0010, p.S3, 4, "thread")
    for i, (dz, t) in enumerate(((.0045, .0045), (-.0010, -.0040), (-.0065, .0025))): a = np.linspace(-np.pi, np.pi, 57); cord(a, .478 + dz + t * np.sin(a + 1.2 * i), .0016, .0029, p.S5, 6, "twine", vs=16)      # yorks: twine round the leg, tied outside
    c, n = dot(OUT + .45, .478, .0050); sd, dn = np.cross(n, Z_), -Z_
    lathe([(0, -.006), (.0052, -.004), (.0066, 0), (.0052, .004), (0, .006)], p.S5, c, sd, 9)
    for q, ln in ((-.55, .046), (.35, .058)): t = np.linspace(0, 1, 9)[:, None]; b = c + (dn + sd * q) * ln * t + n * (.004 * np.sin(t * 3) + .002 * t); tube(b, .0024, p.S5, "twine", 6, 16); tube(b[-1] + (dn * np.linspace(0, .008, 4)[:, None]), np.linspace(.0030, .0040, 4), p.S5, "twine", 6, 16)
    t = np.linspace(0, TAU, 17); e = np.sin(t / 2)[:, None]
    for q in (-1, 1): tube(c + (sd * q * .017 * np.sin(t / 2)[:, None] ** 1.0 + dn * .012 * np.sin(t)[:, None]) + n * .003 * e, .0022, p.S5, "twine", 6, 16)


end_legs(dress(parts), 19000)
