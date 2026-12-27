"""Blender: the Wolfskin's trousers: hide with the fur outside on thigh and seat, the bare skin in front scarred and sewn, the outer flap closed with bone toggles. make.py -> glb/legs_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l")); os.environ.setdefault("FUR", "2")
from legs3 import *  # noqa
p = begin(ME, "legs"); FLAP = -.62
drape(.555, long=((.53, 0), (.58, .10), (.66, .13), (.76, .07), (.90, .02)), wide=((.54, 0), (.62, .09), (.72, .09), (.80, .05), (.88, 0)),
      room=((.50, .002), (.56, .004), (.60, .012), (.66, .016), (.72, .012), (.80, .008), (.88, .004), (.96, .002), (1.05, .0006)), seed=12, bend=.03, fold=.06)


def parts(s):
    q = np.random.default_rng(90 + s); seamline(IN + .15, .80, .55, p.S4); Pt, Nn, Dd, Ln = [], [], [], []
    edge = lambda z: FLAP + .10 * math.sin(z * 31 + s) + .04 * math.sin(z * 77)
    for j, z in enumerate(np.arange(.598, .860, .0195)):            # rows of tufts, the lowest first, from the flap round the outer side to the back
        for a in np.arange(edge(z) - .06, -np.pi - .75, -.185):
            a_ = a + .045 * q.normal() - .09 * (j % 2); z_ = z + .004 * q.normal(); c, n = dot(a_, z_, .0004); thin = 1 - .45 * float(sm(z, .78, .85)); d = unit(-Z_ + np.cross(n, Z_) * .22 * q.normal()); Pt.append(c); Nn.append(n); Dd.append(d); Ln.append(.038 * thin * q.uniform(.85, 1.2))
    for k in range(3): i = np.arange(k, len(Pt), 3); fur(np.array(Pt)[i], np.array(Nn)[i], np.array(Dd)[i], float(np.mean(Ln)) * (1, .85, 1.15)[k], .0100, (p.M2, p.M2, p.S5)[k], 20 + k + 7 * s, .22)
    seamline(lambda z: edge(z), .940, .565, p.S4, hw=.0085, off=.0026, thick=.0034, rows=60)
    for i, z in enumerate((.900, .835, .770, .705, .640)):          # bone toggles in loops of gut
        a = edge(z); c, n = dot(a, z, .0085); t = unit(np.cross(n, Z_) + Z_ * .22 * q.normal()); x = np.linspace(-1, 1, 11); tube(c + t * (.0165 * x)[:, None] - n * (.0022 * x ** 2)[:, None], .0036 * (1 - .45 * x ** 2) + .0009 * np.abs(x) ** 6, p.S2, "toggle", 8, 25)
        for d in (-.0030, .0030): tube(c + n * (.0040 * np.cos(np.linspace(-1.9, 1.9, 9)))[:, None] + Z_ * (.0045 * np.sin(np.linspace(-1.9, 1.9, 9)))[:, None] + t * d, .0011, p.S3, "gut", 5, 20)
        for d in (-.0016, .0016): e = np.linspace(0, .24, 9); cord(a + e, z + d + .002 * np.sin(e * 14), .0018, .0012, p.S3, 5, "gut")
        c, n = dot(a + .25, z, .0014); turned([(.0042, -.001), (.0040, .0012), (.0018, .0018), (0, .0018)], "knot", p.S3, at(c, n), 9)
    for z, a, h, l in (((.735, .10, .020, 5), (.655, -.25, .017, 4)) if s else ((.705, -.05, .024, 6),)):      # a wound in the hide, sewn shut
        t = np.linspace(-1, 1, 11); tilt = .55 if s else -.45; cord(a + t * h / .08, z + tilt * t * h, .0004, .0016 * (1 - .6 * t ** 2) + .0004, p.S4, 6, "scar")
        for i in range(l): t = -.8 + 1.6 * i / (l - 1); e = np.linspace(-1, 1, 6); cord(a + t * h / .08 - tilt * e * .075, z + tilt * t * h + e * .0065, .0010, .0009, p.S3, 4, "gut")
    patch(.602, .02, .032, .044, p.M1, off=.0022, puff=.0018, seed=31 + s, turn=.10 - .2 * s, rag=.10, stitch=p.S3, step=.0100, rows=13, cols=17)


end_legs(dress(parts), 15000)
