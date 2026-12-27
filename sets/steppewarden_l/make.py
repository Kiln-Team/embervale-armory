"""Blender: the Steppe Warden's trousers: heavy grey wool, a red woven band down the outer seam and two round the thigh, saddle leather sewn on the knees, a red garter with a tassel. make.py -> glb/legs_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from legs3 import *  # noqa
p = begin(ME, "legs"); G = .480
drape(.44, long=((.40, 0), (.455, .10), (.50, .24), (.56, .13), (.64, .18), (.76, .10), (.90, .03)), wide=((.43, 0), (.50, .16), (.60, .22), (.75, .16), (.86, 0)),
      room=((.44, .004), (.47, .015), (.50, .026), (.62, .030), (.74, .020), (.80, .014), (.88, .008), (.96, .002), (1.05, .0006)), bands=((G, .011, .0024),), seed=21, bend=.022, fold=.06)


def parts(s):
    seamline(IN + .15, .80, .44, p.S4)
    seamline(OUT, .985, .495, p.M1, hw=.0155, off=.0016, thick=.0016, rows=60, soft_=2)          # the woven band
    for d in (-1, 1): seamline(OUT + d * .185, .985, .495, p.S5, hw=.0014, off=.0028, thick=.0012, rows=60, soft_=2)
    for z, h in ((.700, .0125), (.662, .0065)): around(z, h, .0020, p.M1, cover=.55, thick=.0016, tilt=.004, cols=61, rows=4, a0=OUT + .20, a1=OUT + TAU - .20, soft_=3)
    k = .562; w, h = .064, .070; fit = lambda u, v: (u * (1 - .30 * np.clip(-v, 0, 1) ** 2.2 - .10 * np.clip(v, 0, 1) ** 3), v * (1 + .14 * (1 - np.abs(u)) * (v > 0) + .10 * (1 - np.abs(u)) * (v < 0)))
    patch(k, -.05, h, w, p.M2, off=.0026, puff=.0030, stitch=p.S3, step=.0085, big=.0034, seed=11 + s, turn=.03 - .06 * s, rag=.015, thick=.0034, rows=19, cols=19, fit=fit, cover=.6, soft_=3)
    P, n = patch(k + .004, -.05, h * .56, w * .54, p.S2, off=.0068, puff=.0022, seed=13 + s, turn=-.02, rag=.01, thick=.0026, rows=11, cols=11, cover=.65, soft_=3, fit=lambda u, v: (u * (1 - .55 * np.abs(v) ** 1.6), v))           # a second layer, cut like a leaf
    e = hoop(P); sew(e, hoop(n), P.reshape(-1, 3).mean(0), p.S3, .0070, .0022, .0007, 5 + s)
    if s == 0: patch(.752, -.62, .030, .034, p.S4, off=.0016, stitch=p.S3, step=.0095, seed=31, turn=-.14, rag=.07, rows=11, cols=11)
    around(G, .0110, .0024, p.M1, cover=.9, thick=.0024, tilt=.002, cols=57, rows=4)
    for d in (-1, 1): a = np.linspace(-np.pi, np.pi, 53); cord(a, G + d * .0112 - .002 * np.sin(a) * 0 + .002 * np.sin(a), .0030, .0017, p.S5, 5, "cord", vs=16)
    c, n = dot(OUT + .62, G, .0068); sd = np.cross(n, Z_); turned([(.0085, -.002), (.0088, .0012), (.0066, .0024), (.0050, .0018), (.0030, .0036), (0, .0042)], "stud", p.S1, at(c, n), 16)
    for q, ln in ((-.30, .030), (.32, .040)): t = np.linspace(0, 1, 7)[:, None]; b = c + (sd * q - Z_) * ln * t + n * (.004 * np.sin(3 * t) - .001); tube(b, .0016, p.S5, "cord", 5, 16); tassel(b[-1], n, .022, p.S5, p.S1, seed=3 + s)


end_legs(dress(parts), 18000)
