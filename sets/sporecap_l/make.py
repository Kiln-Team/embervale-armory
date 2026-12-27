"""Blender: the Sporecap Seer's leggings: damp linen, shins wrapped in strips, and at the knee three folds of teal gills, as under a mushroom's cap. make.py -> glb/legs_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from legs3 import *  # noqa
p = begin(ME, "legs")
drape(.56, long=((.52, 0), (.58, .10), (.66, .20), (.76, .10), (.90, .03)), wide=((.54, 0), (.62, .14), (.70, .16), (.78, .10), (.88, 0)),
      room=((.50, .002), (.56, .004), (.60, .014), (.66, .024), (.74, .022), (.80, .014), (.88, .007), (.96, .002), (1.05, .0006)), bands=((.592, .008, .0022),), seed=6)


def gills(z, down, out, place, a0, a1, seed, rows=6, per=15.0, cols=None):
    """a fold of gills: from the cloth at z outwards and down, pleated finer and finer to its edge; its ends run out"""
    q = np.random.default_rng(seed); n = int((a1 - a0) / TAU * per * 5) | 1 if cols is None else cols; a = np.linspace(a0, a1, n); k = np.linspace(0, 1, rows)[:, None]; e = np.clip(np.minimum(np.linspace(0, 1, n), np.linspace(1, 0, n)) * 5, 0, 1) ** .6 if abs(a1 - a0 - TAU) > .01 else np.ones(n)
    wob = 1 + .16 * np.sin(a * 3 + q.uniform(0, 6)) + .08 * np.sin(a * 7 + q.uniform(0, 6)); Z = z - down * k ** 1.15 * (wob * e)[None] - .004 * (1 - e)[None] * k; R = reachz(np.broadcast_to(a, Z.shape), Z); R = np.maximum.accumulate(ease(R, 3), 0); pl = np.sin(a * per * 1.0 + .7 * np.sin(a * 2 + seed)); r = R + .0012 + out * np.sin(k * 1.9) * (wob * e)[None] + .0030 * k ** .8 * pl[None] * e[None]
    P = legx(Z) + ways(np.broadcast_to(a, Z.shape)) * r[..., None]; nn = unit(ways(np.broadcast_to(a, Z.shape)) + Z_ * .5); x = np.linspace(0, (a1 - a0) / TAU * 3, n) % 2; x = np.where(x < 1, x, 2 - x); slab(P, .0016, place, "gill", np.stack(np.broadcast_arrays(.02 + .96 * x[None], .98 - .96 * k), -1), nn); tube(P[-1] + nn[-1] * .0002, .0012, p.S1, "rim", 5, 8)


def parts(s):
    seamline(OUT + .1, .985, .60, p.S4); seamline(IN + .15, .80, .60, p.S4)
    for i in range(10):                                             # strips wound up the shin, each half over the one below
        z = .400 + .0195 * i; around(z, .0190, .0030 + .0006 * float(sm(z, .44, .50)) + .0016 * float(sm(z, .530, .575)), p.S4 if i % 3 else p.M2, tilt=.0035 * math.sin(i * 1.3 + s), wave=.0012, phase=i * .8 + s, cover=.35, thick=.0010, cols=37, rows=4, puff=.0002, soft_=4, shingle=.0022, vs=.62)
    t = np.linspace(0, 1, 40); cord(OUT - 1.2 + t * 3.9, .600 - .012 * t, .0022, .0026, p.S3, 6, "cord"); cord(OUT + 2.6 + t * 3.9, .590 + .008 * t, .0022, .0026, p.S3, 6, "cord")       # a root cord holds the linen above the wraps
    for i, (z, a, w, o) in enumerate(((.690, -1.95, .50, .013), (.676, -1.02, .62, .017), (.668, -.05, .46, .013), (.655, -1.62, .66, .018), (.643, -.55, .72, .017), (.632, .32, .40, .011), (.624, -1.25, .58, .013))): a += .10 * s * (-1) ** i; gills(z, .021, o, p.M1, a - w, a + w, 3 * i + s, per=22.0)          # shelves, as bracket fungus grows on a stem
    q = np.random.default_rng(30 + s)
    for i in range(5):                                              # small caps that came up at the seam
        c, n = dot(OUT - .28 + .10 * i + .05 * q.normal(), .700 + .017 * i + .004 * q.normal(), 0); r = q.uniform(.0045, .0085) * (1 - .06 * i); d = unit(n + Z_ * q.uniform(.4, .9)); turned([(r * .22, -.002), (r * .20, r * .55), (r * .95, r * .52), (r, r * .70), (r * .72, r * 1.02), (r * .35, r * 1.18), (0, r * 1.22)], "cap", p.S1 if i % 2 else p.M1, at(c, d), 12)


end_legs(dress(parts), 17000)
