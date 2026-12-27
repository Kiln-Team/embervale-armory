"""Blender: the Silverhart's gloves: grey deerskin, laced shut down the back over a dark green tongue, plates of antler sewn on the knuckles, otherwise plain, a strap under the bracer."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from gloveparts import *  # noqa
HORN, LACE, SILVER, TIP, STRAP, CORD_, LEAF_ = B[:7]
begin(ME, os.path.join(ME, "..", "silverhart_fur", "glb", "hands_rigged.glb"), top=.12, less=.70)
MID = lambda t: -.0040 + (t + .012) / -.090 * -.0150                 # the slit runs from the wrist to between the two middle fingers
def skin(c): d = np.abs(c.x - MID(c.t)); on = (c.f < 0) * st(c.n[:, 2], .3, .8) * st(c.t, -.098, -.088) * (1 - st(c.t, -.016, -.008)); return rolls(c) + gathers(c, .010, .0016) + on * (.0016 * np.exp(-((d - .0095) / .0035) ** 2) - .0010 * (d < .0045))
shape(skin); sewn(CORD_, 1.22)
Z = np.linspace(-.0125, -.0900, 14)
for sg in (-1, 1):                                                   # the rolled edges of the slit, eyelets beside them
    C, N = many(lambda t: bk(MID(t) + sg * (.0062 * math.sin(math.pi * np.interp(t, [-.0900, -.0125], [.0, .72])) ** .6 + .0004), t, .0008), Z); tube("slit", C, .0017, CORD_, 5, ends=False)
E_ = {}
for j, t in enumerate(np.linspace(-.0200, -.0780, 6)):
    for sg in (-1, 1): p, n = bk(MID(t) + sg * .0122, t, .0); E_[j, sg] = (p, n); lathe("eyelet", [(.0030, -.0006), (.0029, .0012), (.0021, .0016), (.0013, .0009), (0, .0002)], p, n, SILVER, 9)
def lace(a, b, h): (p, n), (q, m) = a, b; k = np.linspace(0, 1, 7)[:, None]; tube("lace", p + (q - p) * k + n * (.0010 + h * np.sin(np.pi * k)), .0013, LACE, 5, vs=60, ends=False)
for j in range(5): lace(E_[j, -1], E_[j + 1, 1], .0030); lace(E_[j, 1], E_[j + 1, -1], .0046)
lace(E_[5, -1], E_[5, 1], .0030); p, n = E_[0, 1][0] * .5 + E_[0, -1][0] * .5, E_[0, 1][1]
for sg in (-1, 1):                                                   # the bow's two ends and loops
    q = np.linspace(0, 1, 9); s = unit(np.cross(T_, n)) * sg; tube("lace", p + n * .0036 + s * (.0170 * np.sin(q * np.pi * .98))[:, None] + T_ * (-.0075 * np.sin(q * np.pi * 2) * .8 + .001)[:, None] + n * (.0022 * np.sin(q * np.pi))[:, None], .0013, LACE, 5, "whole", vs=60, ends=False); e = many(lambda y: bk(p[0] + sg * (.002 + .010 * y), p[1] - .003 - .024 * y, .0030 - .0012 * y), np.linspace(0, 1, 6))[0]; tube("lace", e, .0012, LACE, 5, vs=60)
disc("knot", p + n * .0030, n, .0030, .0032, LACE, 8, .7)
for i in range(4):                                                   # antler over each knuckle: a broad shield drawn to a point over the finger, its middle high, a rivet at its top
    kx, kt = KX[i], KT[i]; dx = (kx + .012) * .22; w = (.0112, .0122, .0126, .0120)[i]; f = lambda u, v: bk(kx + dx * (v - .3) + (2 * u - 1) * w * (1 - .16 * (1 - v) ** 3) * max(1 - v ** 2.6, .0) ** .62 + (2 * u - 1) * .0010, kt + .0150 - .0045 * (1 - (2 * u - 1) ** 2) * (1 - v) * -.6 - .0290 * v, .0003 + .0016 * v); p, n = f(.5, .45); sheet("antler", f, lambda u, v: .0020 + .0022 * (1 - np.abs(2 * u - 1)) ** .8 * (.5 + .5 * np.sin(np.pi * np.minimum(v + .1, 1))), HORN, 9, 9, .0020, .0014, "skin", crown=.0022); q, m = f(.5, .13); disc("rivet", q + m * .0042, m, .0021, .0016, SILVER, 8, .8)
strap(.010, .0078, STRAP, .0024, nu=26, nv=2)
for t in (.0030, .0170): P, _ = many(lambda a: rnd(t, a, .0022), np.linspace(-np.pi, np.pi, 25)); tube("strap edge", loop(P), .0009, CORD_, 4, ends=False)
end()
