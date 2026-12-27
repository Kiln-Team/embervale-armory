"""Blender: the Oasis Warden's trousers: wide striped cotton that falls full over a saffron cuff, gathered in small pleats and tied with a tasselled cord. make.py -> glb/legs_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from legs3 import *  # noqa
p = begin(ME, "legs"); G = .484
drape(.44, long=((.40, 0), (.455, .05), (.50, .34), (.56, .24), (.64, .20), (.76, .10), (.90, .03)), wide=((.43, 0), (.47, .10), (.52, .50), (.62, .52), (.70, .36), (.78, .20), (.88, 0)),
      room=((.44, .004), (.47, .008), (.492, .016), (.52, .036), (.60, .040), (.66, .034), (.70, .026), (.74, .019), (.80, .014), (.88, .008), (.96, .002), (1.05, .0006)), bands=((G, .012, .0024),), seed=31, bend=.010, fold=.045)


def parts(s):
    seamline(OUT, .985, .50, p.S4, hw=.0050); seamline(IN + .15, .80, .50, p.S4)
    around(G - .001, .0125, .0030, p.S2, cover=.9, thick=.0026, tilt=.002, cols=61, rows=5, gather=.0005)
    for d in (-1, 1): a = np.linspace(-np.pi, np.pi, 57); cord(a, G + d * .0050 + .002 * np.sin(a + d), .0078, .0021, p.S5, 5, "cord", vs=16)
    c, n = dot(OUT + .50, G, .0095); sd = np.cross(n, Z_); turned([(0, -.006), (.0052, -.0042), (.0064, 0), (.0052, .0042), (0, .006)], "knot", p.S5, at(c, sd), 9)
    for q, ln in ((-.42, .034), (.30, .048)): t = np.linspace(0, 1, 8)[:, None]; b = c + (sd * q - Z_) * ln * t + n * (.005 * np.sin(3 * t)); tube(b, .0019, p.S5, "cord", 5, 16); tassel(b[-1], n, .026, p.S5, p.S1, seed=3 + s, wide=.0052, threads=8)
    if s == 0: patch(.655, -.55, .036, .038, p.M2, stitch=p.S3, step=.0095, seed=5, turn=.12, rag=.06, rows=15, cols=15)
    else: patch(.600, .02, .042, .044, p.M2, stitch=p.S3, step=.0095, seed=6, turn=-.10, rag=.06, rows=17, cols=17); patch(.720, -.75, .024, .028, p.S2, stitch=p.S3, step=.0085, seed=7, turn=.22, rag=.08, rows=11, cols=11)


end_legs(dress(parts), 21000)
