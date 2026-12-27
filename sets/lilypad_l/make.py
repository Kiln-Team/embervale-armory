"""Blender: the Lilypad's trousers: waxed blue cloth, dipped in tar up to the knee against the water, its creases sharp, tied with reed cord and wooden beads. make.py -> glb/legs_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "legs_l")]
from legs3 import *  # noqa
from tarline import tar
p = begin(ME, "legs"); G = .482
drape(.44, long=((.40, 0), (.455, .10), (.50, .24), (.56, .16), (.64, .18), (.76, .09), (.90, .03)), wide=((.43, 0), (.50, .16), (.60, .24), (.75, .16), (.86, 0)), smooth_=0,
      room=((.44, .004), (.47, .014), (.50, .025), (.62, .030), (.74, .021), (.80, .014), (.88, .008), (.96, .002), (1.05, .0006)), bands=((G, .009, .0022),), seed=52, bend=.005, fold=.055, relief=lambda a, z, r, side: .0011 * sm_(tar(a) - z, -.0010, .0040))


def parts(s):
    seamline(OUT, .985, .622, p.S4, hw=.0060, off=.0014); seamline(IN + .15, .80, .625, p.S4); q = np.random.default_rng(60 + s)
    for i in range(16):                                             # splashes above the line
        a = q.uniform(-2.3, 1.2); z = float(tar(np.array(a))) + .008 + .050 * q.random() ** 2; r = q.uniform(.0018, .0048); c, n = dot(a, z, 0); turned([(r * 1.1, -.0008), (r, .0005), (r * .6, .0013), (0, .0016)], "tar", p.M1, at(c, n), 9)
    patch(.655, -.45, .034, .038, p.M2, off=.0016, stitch=p.S3, step=.0090, seed=11, turn=.10, rag=.06, rows=13, cols=13) if s == 0 else patch(.710, -.75, .030, .032, p.M2, off=.0016, stitch=p.S3, step=.0090, seed=12, turn=-.15, rag=.07, rows=13, cols=13)
    k = .560; fit = lambda u, v: (u * (1 - .20 * np.abs(v) ** 2.2), v * (1 - .10 * np.abs(u) ** 2)); patch(k, -.04, .054, .054, p.S2, off=.0026, puff=.0028, stitch=p.S3, step=.0088, big=.0036, seed=21 + s, turn=.04 - .08 * s, rag=.02, thick=.0034, rows=17, cols=17, fit=fit, cover=.55, soft_=3)          # greased hide over the knee
    for i, (dz, t) in enumerate(((.0052, .0035), (-.0004, -.0035), (-.0062, .0025))): a = np.linspace(-np.pi, np.pi, 57); cord(a, G + dz + t * np.sin(a + 1.3 * i), .0018, .0029, p.S5, 6, "reed", vs=16)
    for i in range(5):                                              # beads on the cord, as on the boots
        c, n = dot(OUT - .55 + .32 * i, G - .001, .0075); r = .0066 if i % 2 == 0 else .0052; sd = np.cross(n, Z_); turned([(r * .35, -r * .95), (r * .8, -r * .65), (r, 0), (r * .8, r * .65), (r * .35, r * .95), (r * .3, r * .6)], "bead", p.S1 if i % 2 else p.M1 if i == 4 else p.S1, at(c, sd), 12)
    c, n = dot(OUT + .85, G, .0060); sd = np.cross(n, Z_)
    for g, ln in ((-.40, .040), (.30, .054)): t = np.linspace(0, 1, 8)[:, None]; b = c + (sd * g - Z_) * ln * t + n * (.004 * np.sin(3 * t)); tube(b, .0022, p.S5, "reed", 6, 16); turned([(.0016, -.0050), (.0044, -.0034), (.0052, 0), (.0044, .0034), (.0016, .0050)], "bead", p.S1, at(b[-1], Z_), 10)


end_legs(dress(parts), 19000)
