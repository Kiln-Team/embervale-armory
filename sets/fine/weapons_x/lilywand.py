"""Blender (headless): the Sunlily's wand, second look: the lily has opened. Six long petals curl back at their tips round a tall burning bud, six narrow ones stand between them, gold stamens lean out
of the throat; a gold calyx with leaves, a twisted vine up the staff, a wound grip and a seed pod at its foot. lilywand.py -- <folder for the shape>"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
from forge import *  # noqa
OUT = sys.argv[-1]; p = begin(OUT, "wand")


def sepal(b, d, o, L, w, place, back, cup, rib=.0016, rows=22, cols=9, thick=.0022, wave=0.0):
    """a petal from b: rises along d, then bends out over o; back: how far its tip curls down again; hollow inside, a keel outside"""
    k = np.linspace(0, 1, rows); th = ip(k, [0, .30, .62, .82, 1], [.42, .30, .20, .95, back]); st = L / (rows - 1); C = b + np.cumsum(np.r_[0, np.sin(th[:-1])])[:, None] * st * o + np.cumsum(np.r_[0, np.cos(th[:-1])])[:, None] * st * d; s = np.cross(d, o); T = unit(np.gradient(C, axis=0)); N_ = np.cross(T, s); N_ *= np.sign((N_ * (d - o)).sum(1))[:, None]
    W = w * np.sin(np.pi * np.clip(.10 + .90 * k, 0, 1)) ** .62 * ip(k, [0, .25, .62, 1], [.42, .55, 1, .95]) + .0004; v = np.linspace(-1, 1, cols); P = C[:, None] + s * (v[None] * W[:, None])[..., None] + N_[:, None] * ((W[:, None] * (cup * np.abs(v[None]) ** 1.6 + wave * np.sin(k[:, None] * 19 + v[None] * 2) * np.abs(v[None]) ** 2)))[..., None]
    slab(P, thick, place, "petal", None, np.broadcast_to(-N_[:, None], P.shape)); tube(C - N_ * thick * .6, rib * ip(k, [0, .8, 1], [1.2, .8, .25]), p.S1, "keel", 6, 8); tube(np.concatenate([P[:, 0], P[::-1, -1][1:]]), .0010, p.S1, "hem", 5, 9)


shaft(-.125, .300, .0104, p.S2, 0, .0008, 2.4); wound(-.072, .072, .0142, 1.0, p.S3, p.S1, .0120, .0015, 0)
for z_ in (-.072, .072): collar_([(.0135, z_ - .0060), (.0172, z_ - .0045), (.0182, z_ - .0012), (.0182, z_ + .0012), (.0172, z_ + .0045), (.0135, z_ + .0060)], p.S1)
collar_([(.0120, -.112), (.0165, -.115), (.0165, -.120), (.0140, -.124)], p.S1); q = np.linspace(0, 1, 15); lathe([(max(.0165 * math.sin(math.pi * min(.16 + .84 * x, 1)) ** .8, 0), -.122 - .054 * x) for x in q], p.S1, seg=18, part="pod")
for i in range(6): a = TAU * i / 6; g = np.linspace(0, 1, 12); r = .0172 * np.sin(np.pi * np.clip(.16 + .84 * g, 0, 1)) ** .8; tube(np.stack([r * np.cos(a + g * .8), r * np.sin(a + g * .8), -.122 - .052 * g], -1), .0011 * (1.1 - g), p.S4, "pod rib", 5, 6)
q = np.linspace(0, 1, 60)
for ph in (0, np.pi): tube(np.stack([.0125 * np.cos(q * 14 + ph), .0125 * np.sin(q * 14 + ph), .084 + .196 * q], -1), .0026 * ip(q, [0, 1], [1, .75]) * (1 if ph == 0 else .7), p.S4, "vine", 7, 8)
for i in range(5): z = .112 + .034 * i; a = i * 2.3; d = np.array([math.cos(a), math.sin(a), 0]); petal(np.array([0, 0, z]) + d * .012, Z_ * .75 + d * .75, -d * .4 + Z_, .060 - .005 * (i % 2), .0125, p.S4, curl=.35, cup=.30, thick=.0018, rib=p.S4, ribr=.0011, rows=11, cols=7)
c = np.array([0, 0, .310]); collar_([(.0110, -.036), (.0165, -.032), (.0165, -.027), (.0135, -.022), (.0135, -.014), (.0190, -.006), (.0225, .004), (.0225, .009), (.0150, .015)], p.S1, 1.0, c)
for i in range(6): a = TAU * (i + .5) / 6; d = np.array([math.cos(a), math.sin(a), 0]); petal(c + d * .017 + Z_ * .002, Z_ * .45 + d, Z_, .052, .0125, p.S4, curl=.55, cup=.25, thick=.0020, rib=p.S4, ribr=.0011, rows=11, cols=7)
for i in range(6): a = TAU * i / 6; d = np.array([math.cos(a), math.sin(a), 0]); sepal(c + d * .0125 + Z_ * .008, Z_, d, .196, .0215, p.M1, 2.35, .42, wave=.10)
for i in range(6): a = TAU * (i + .5) / 6; d = np.array([math.cos(a), math.sin(a), 0]); sepal(c + d * .0085 + Z_ * .010, unit(Z_ - d * .06), d, .142, .0085, p.M2, 1.15, .45, .0012, 18, 7)
q = np.linspace(0, 1, 26); lathe([(max(.0215 * math.sin(math.pi * x) ** .75 * (1.12 - .42 * x), 0), .012 + .1685 * x) for x in q], p.S5, c, seg=20, part="bud")
for i in range(6): a = TAU * i / 6; g = np.linspace(.03, .97, 18); r = np.array([.0215 * math.sin(math.pi * x) ** .75 * (1.12 - .42 * x) for x in g]); tube(c + np.stack([(r + .0002) * np.cos(a + g * 2.2), (r + .0002) * np.sin(a + g * 2.2), .012 + .1685 * g], -1), .0012, p.S1, "wire", 6, 8)
for i in range(6): a = TAU * (i + .5) / 6; d = np.array([math.cos(a), math.sin(a), 0]); g = np.linspace(0, 1, 13); C = c + Z_ * (.020 + .148 * g)[:, None] + d * (.021 + .012 * g ** 2.2)[:, None]; tube(C, .0012, p.S1, "stamen", 5, 7); lathe([(0, -.008), (.0030, -.005), (.0036, 0), (.0030, .005), (0, .008)], p.S5, C[-1], unit(d + Z_ * .3), 8, "anther")
save(OUT, "wand")
