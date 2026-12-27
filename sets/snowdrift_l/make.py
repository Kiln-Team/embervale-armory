"""Blender: the Snowdrift's trousers: thick patterned knitting in soft folds, a ribbed cuff turned over below the knee and tied with a pom-pom cord, suede on the knees held with blanket stitch. make.py -> glb/legs_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from legs3 import *  # noqa
p = begin(ME, "legs"); G = .487
drape(.44, long=((.40, 0), (.455, .08), (.50, .24), (.56, .16), (.64, .18), (.76, .10), (.90, .03)), wide=((.43, 0), (.50, .16), (.60, .22), (.75, .15), (.86, 0)), off=.0040,
      room=((.44, .004), (.47, .014), (.50, .026), (.62, .030), (.74, .020), (.80, .014), (.88, .008), (.96, .002), (1.05, .0006)), bands=((G, .012, .0040),), seed=41, bend=.040, fold=.075, smooth_=2)


def ball(c, r, place, seed):
    """a pom-pom: a lump of yarn ends"""
    q = np.random.default_rng(seed); turned([(0, -r * .8), (r * .6, -r * .55), (r * .8, 0), (r * .6, r * .55), (0, r * .8)], "pom", place, at(c, Z_), 9)
    for i in range(46): d = unit(q.normal(size=3)); tube(np.array(c) + d * np.array([[r * .5], [r * q.uniform(.95, 1.15)]]), np.array([.0016, .0011]), place, "yarn", 3, 20)


def parts(s):
    seamline(IN + .15, .80, .50, p.S4)
    a = np.linspace(-np.pi, np.pi, 85); rib = np.sin(a * 21); s_ = np.linspace(1, -1, 6)[:, None]; Zc = G + .002 * np.sin(a)[None] + .0185 * s_; o = .0036 + .0024 * np.sqrt(np.clip(1 - s_ ** 2, 0, 1)) + .0011 * rib[None]; x = np.linspace(0, 6, 85) % 2; x = np.where(x < 1, x, 2 - x)
    lay(np.broadcast_to(a[None], Zc.shape), Zc, o, p.S2, "cuff", np.stack(np.broadcast_arrays(.02 + .96 * x[None], .5 + .47 * s_), -1), 2, .0040, cover=.9, wrap=True)          # the cuff, knitted in ribs
    k = .568; w, h = .058, .056; fit = lambda u, v: (np.sign(u) * np.abs(u) * (1 - .22 * np.abs(v) ** 2.5), v * (1 - .16 * np.abs(u) ** 2.5)); P, n = patch(k, -.03, h, w, p.M2, off=.0030, puff=.0034, seed=11 + s, turn=.03 - .06 * s, rag=.015, thick=.0034, rows=17, cols=17, fit=fit, cover=.6, soft_=3)
    sew(hoop(P), hoop(n), P.reshape(-1, 3).mean(0), p.S3, .0088, .0044, .0012, 5 + s, slant=.02); tube(hoop(P) + hoop(n) * .0004, .0012, p.S3, "thread", 4, 20)          # blanket stitch: a thread round the edge, others over it
    if s: patch(.712, -.55, .032, .034, p.M1, off=.0022, stitch=p.S3, step=.0100, thr=.0011, seed=21, turn=.14, rag=.05, rows=13, cols=13)
    for d in (-.0035, .0030): b = np.linspace(-np.pi, np.pi, 57); cord(b, G + .0205 + d * .6 + .0025 * np.sin(b + d * 300), .0026, .0021, p.S5, 5, "cord", vs=16)
    c, n = dot(OUT + .45, G + .020, .0065); sd = np.cross(n, Z_)
    for q, ln in ((-.45, .030), (.35, .044)): t = np.linspace(0, 1, 7)[:, None]; b = c + (sd * q - Z_) * ln * t + n * (.004 + .007 * np.sin(2.6 * t)); tube(b, .0018, p.S5, "cord", 5, 16); ball(b[-1], .0085, p.S5, 5 + s)


end_legs(dress(parts), 17000)
