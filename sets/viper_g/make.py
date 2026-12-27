"""Blender: the Viper gauntlets: the pale belly scutes of the snake run down the middle of the hand and on along every finger, between scaled sides; three fangs between the knuckles."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
HAND = open_(ME, "viper"); under(M1, rimplace=None); wrists(M1, S1, .0014, .0020, .0014, bow=.003)
g = lame_h(-.003, -.1080, .0026, .0010, front=scallop(.0050, 1.6), skew=1.0, droop=.0026, waist=.0040); slab("skin", g, .0022, M1, 0, 11, .0020, seed=3, weight=HAND, us=ku(4), amount=.30); rim(g, "all", .0014, S1, .0017, 25, HAND)
def bow(h, seed, w):
    u = np.linspace(0, 1, 7); v = np.array([0, .10, .55, .90, 1.]); lift = np.array([.0004, .0022, .0027, .0031, .0006]); Q = np.array([[h(a, b)[0] + h(a, b)[1] * (z - .0010 * abs(2 * a - 1) ** 6) for a in u] for b, z in zip(v, lift)]); N = np.array([[h(a, b)[1] for a in u] for b in v]); a_, b_, x, y = .02, .02, .96, .96; add("scute", Q, outw(Q, gridfaces(5, 7), N), np.stack(np.broadcast_arrays((a_ + x * u)[None], (b_ + y * (1 - v))[:, None]), -1), B[2], w)
# the snake's belly runs down the middle of the hand: broad pale scutes, each over the next, between two gold cords; the scaled sides stay bare
b_ = lame_h(-.003, -.1080, .0026, .0010, skew=1.0, droop=.0026, waist=.0040); HB, NB = (lambda v: .245 + .045 * v), 10
for j in reversed(range(NB)):
    v0, v1 = .015 + .90 * j / NB, .015 + .90 * (j + 1.22) / NB; bow(lambda u, v, v0=v0, v1=v1: (lambda r: (r[0] + r[1] * (.0036 + .0012 * v), r[1]))(b_(.5 + (2 * u - 1) * HB(v0 + (v1 - v0) * v), min(v0 + (v1 - v0) * v + .030 * (1 - (2 * u - 1) ** 2), .975))), 70 + j, HAND)
for s in (-1, 1): P, N = zip(*[(lambda r, z=z: (r[0] + r[1] * z, r[1]))(g(.5 + s * (HB(v) + .022), v)) for v, z in zip(np.linspace(.004, .955, 22), np.r_[.0022, np.full(20, .0056), .0022])]); tube("cord", np.array(P), .0019, S1, 7, HAND, n=np.array(N))
for u in KU[1:4]: p, n = g(u, .97); d = unit(p - g(u, .85)[0]); tooth(p + n * .0030 - d * .004, d + n * .10, .0165, .0023, S2, HAND, bend=-.26, n=n, sides=7, rows=7, name="fang")
def belly(i, kx, f, w):                                              # scutes: broad pale bands over the middle of each finger plate
    n_ = (4, 3, 3)[kx]
    for j in range(n_): v0, v1 = (j + .06) / n_, (j + 1.12) / n_; h = lambda u, v, v0=v0, v1=v1: (lambda r: (r[0] + r[1] * (.0019 + .0008 * v), r[1]))(f(.5 + (u - .5) * (.52 - .06 * (kx == 2)), min(v0 + (v1 - v0) * v + .05 * (1 - (2 * u - 1) ** 2), .985))); bow(h, i * 9 + kx * 3 + j, w)
fingers(M1, S1, .0010, thick=.0016, crown=.0012, front=BOW(.0026), back=BOW(-.0010), rise=.0012, fn=belly, nu=7)
end()
