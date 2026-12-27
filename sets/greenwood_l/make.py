"""Blender: the Greenwood's leggings: soft brown-green leather, leaves of thicker hide stitched over the thigh in overlapping rows, the outer seam laced with a thong, a few real leaves caught in it. make.py -> glb/legs_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from legs3 import *  # noqa
p = begin(ME, "legs")
drape(.555, long=((.53, 0), (.58, .10), (.66, .13), (.76, .08), (.90, .02)), wide=((.54, 0), (.62, .10), (.72, .10), (.80, .06), (.88, 0)),
      room=((.50, .002), (.56, .004), (.60, .012), (.66, .018), (.74, .017), (.80, .012), (.88, .006), (.96, .002), (1.05, .0006)), seed=9, bend=.025, fold=.06)


def leaf(a, z, h, w, turn, place, seed, off=.0022, curl=.0045):
    """a leaf cut from hide: its point down, lobes along its edge, a rib, its lower half lifting off the leg"""
    q = np.random.default_rng(seed); rows, cols = 11, 8; k = np.linspace(0, 1, rows)[:, None]; s = np.linspace(-1, 1, cols)[None]; lobes = 1 + .13 * np.abs(np.sin(k * 11.5)) ** .7 - .08; W = w * np.sin(np.pi * np.clip(.10 + .90 * k, 0, 1) ** .85) ** .75 * lobes + .0012
    x, y = s * W, -h * 2 * k - .10 * np.abs(s) ** 1.5 * W * 0; X, Y = x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn); r = float(np.median(reachz(np.full(3, a), np.array([z, z - h, z - 2 * h])))); A, Z = a + X / r, z + Y
    o = off + curl * k ** 2 + .0016 * (1 - s ** 2) - .0014 * np.exp(-(s / .10) ** 2) + .0012 * np.sin(k * 23 - np.abs(s) * 5) * np.abs(s) * .5 + .0015 * q.normal() * s * k; uv = np.stack(np.broadcast_arrays(.5 + .47 * s, .97 - .94 * k), -1); P, n = lay(A, Z, o, place, "leaf", uv, 2, .0022, cover=.7)
    tube((P[1:-2, 3] + P[1:-2, 4]) / 2 + n[1:-2, 3] * .0006, np.linspace(.0013, .0006, rows - 3), p.S3, "rib", 3, 12)
    E = P[:3]; e = np.concatenate([E[::-1, 0], E[0, 1:-1], E[:, -1]]); en = np.concatenate([n[:3][::-1, 0], n[0, 1:-1], n[:3][:, -1]]); sew(e, en, P[5].mean(0), p.S3, .0100, .0034, .0008, seed)


def parts(s):
    q = np.random.default_rng(70 + s); seamline(IN + .15, .80, .55, p.S2)
    for j, (z, n_) in enumerate(((.655, 6), (.700, 6), (.745, 5), (.790, 5))):     # the lowest row first, each higher one over it
        for i in range(n_):
            a = -.72 + (i - (n_ - 1) / 2 + .5 * (j % 2)) * .43 + .05 * q.normal(); a = float(np.clip(a, -1.42, .45))
            leaf(a, z + .006 * q.normal(), .034 * q.uniform(.9, 1.12), .0225 * q.uniform(.9, 1.1), .12 * q.normal() - .10 * (a + .7), p.M2 if (i + j + s) % 3 else p.M1, int(q.integers(1e6)), .0022 + .0009 * j)
    a0 = OUT - .30; g = .115; zs = np.arange(.965, .575, -.024)      # the outer seam: an open edge laced across a tongue of darker hide
    seamline(a0, .985, .56, p.S2, hw=.0105, off=.0006); [seamline(a0 + d * g * 1.35, .985, .56, p.S4, hw=.0050, off=.0020, thick=.002) for d in (-1, 1)]
    for i, z in enumerate(zs[:-1]):
        for d in (-1, 1): t = np.linspace(0, 1, 6); x = d * (1 - 2 * t) * 1.32; cord(a0 + g * x, z - .024 * t, .0030 + .0012 * np.sin(np.pi * t) + (.0014 if d > 0 else 0) * np.sin(np.pi * t), .0017, p.S3, 4, "thong")
        for d in (-1, 1): c, n = dot(a0 + d * g * 1.42, z, .0030); turned([(.0030, -.001), (.0030, .0008), (.0016, .0011), (.0013, 0)], "eye", p.S1, at(c, n), 6)
    c, n = dot(a0, zs[-1], .0055); K_ = np.cross(n, Z_)
    for d, ln in ((-1, .036), (1, .044)): t = np.linspace(0, 1, 9)[:, None]; tube(c + (K_ * d * .32 - Z_) * ln * t + n * (.004 * np.sin(3 * t)), .0016, p.S3, "thong", 5, 16)
    for d in (-1, 1): t = np.linspace(0, TAU, 15); tube(c + K_ * (d * .013 * np.sin(t / 2))[:, None] - Z_ * (.009 * np.sin(t))[:, None] + n * (.003 * np.sin(t / 2))[:, None], .0016, p.S3, "thong", 5, 16)
    for i in range(7):                                              # leaves the wood left in the lacing
        z = q.uniform(.60, .93); c, n = dot(a0 + q.uniform(-.2, .2), z, .0045); a = q.uniform(0, TAU); d = unit(np.cross(n, Z_) * math.cos(a) - Z_ * (.5 + abs(math.sin(a)))); k = np.linspace(0, 1, 9); C = c + d * (.026 * k)[:, None] + n * (.004 * np.sin(k * 2.4))[:, None]; leafy(C, unit(np.cross(d, n)) * (.0085 * np.sin(np.pi * np.clip(.06 + .93 * k, 0, 1)) ** .8 + .0003)[:, None], n, p.S5, "wild", cup=.2, wave=.001, thick=.0009, cols=5)


end_legs(dress(parts), 16000)
