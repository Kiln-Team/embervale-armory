"""Blender: the Copper Warden's trousers: blue work cloth, leather on the knees held with copper rivets, a strap with a copper buckle under each knee. make.py -> glb/legs_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from legs3 import *  # noqa
p = begin(ME, "legs"); BAND = .480
drape(.44, long=((.40, 0), (.455, .10), (.50, .20), (.56, .11), (.64, .15), (.76, .08), (.90, .03)), wide=((.43, 0), (.50, .10), (.60, .15), (.75, .11), (.86, 0)),
      room=((.44, .004), (.47, .013), (.50, .020), (.62, .025), (.74, .022), (.80, .014), (.88, .007), (.96, .002), (1.05, .0006)), bands=((BAND, .011, .0022),), seed=4)


def rivet(a, z, off=.0030, r=.0056): c, n = dot(a, z, off); turned([(r * 1.35, -.0008), (r * 1.35, .0006), (r, .0010), (r * .92, r * .42), (r * .5, r * .66), (0, r * .72)], "rivet", p.S1, at(c, n), 12)


def parts(s):
    for d in (-.055, .055): seamline(lambda z, d=d: OUT + d, .985, .43, p.S3, hw=.0009, off=.0012, thick=.0008, rows=60)          # twin rows of pale thread beside the outer seam
    seamline(OUT, .985, .43, p.S4, hw=.0062, off=.0012); seamline(IN + .15, .80, .43, p.S4)
    k = .560; w, h = .060, .072; fit = lambda u, v: (u * (1 - .16 * np.clip(-v, 0, 1) ** 2 - .10 * np.clip(v, 0, 1) ** 3), v * (1 + .10 * (1 - u ** 2) * (v > 0)))
    patch(k, -.04, h, w, p.M1, off=.0024, puff=.0022, seed=11 + s, turn=.02 - .05 * s, rag=.015, thick=.0034, rows=21, cols=21, fit=fit, cover=.55, soft_=3)
    P, n = patch(k - .002, -.04, h * .52, w * .62, p.M2, off=.0062, puff=.0026, seed=13 + s, turn=-.03 + .06 * s, rag=.02, thick=.0030, rows=13, cols=15, cover=.6, soft_=3, stitch=p.S3, step=.0075, big=.0026, thr=.0008)        # a second, newer piece where the first wore through
    r = float(np.median(reachz(np.full(3, -.04), np.array([k - .04, k, k + .04]))))
    for u, v in ((-.86, .90), (0, .98), (.86, .90), (-.90, .30), (.90, .30), (-.88, -.32), (.88, -.32), (-.74, -.88), (0, -.92), (.74, -.88)): rivet(-.04 + u * w * .98 / r, k + v * h * .96, .0052)
    if s: patch(.700, -.70, .034, .032, p.S4, stitch=p.S3, step=.0095, seed=21, turn=.12, rag=.05, rows=13, cols=13)
    else:                                                            # a loop for the hammer on the outer thigh
        around(.735, .0085, .0040, p.S2, a0=OUT - .42, a1=OUT + .42, cols=17, cover=1, puff=.0045, thick=.0032); [rivet(OUT + x, .735, .0060, .0050) for x in (-.36, .36)]
    around(BAND, .0098, .0022, p.S2, cover=1, thick=.0034, tilt=.002); c, n = dot(OUT + .55, BAND, .0068); K_ = np.cross(n, Z_); q = np.linspace(0, TAU, 25); sq = lambda x: np.sign(x) * np.abs(x) ** .55
    tube(c + K_ * (.0135 * sq(np.cos(q)))[:, None] + Z_ * (.0150 * sq(np.sin(q)))[:, None], .0022, p.S1, "buckle", 7, 9); tube(np.stack([c + K_ * .013, c + n * .0024, c - K_ * .013]), .0016, p.S1, "buckle", 6, 9)
    around(BAND, .0112, .0052, p.S2, a0=OUT + .83, a1=OUT + .98, cols=5, cover=1, thick=.003)
    e = np.linspace(0, 1, 8)[:, None]; b = c - K_ * .010 + n * .001; tip = b - K_ * .020 * e - Z_ * (.052 * e ** 1.3) + n * (.006 * np.sin(e * 2.6)); band(tip, n, .0082, p.S2, "strap", 0, .0028, 1)


end_legs(dress(parts), 19000)
