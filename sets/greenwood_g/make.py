"""Blender: the Greenwood's gloves: bark-tanned leather, leaves laid over the back of the hand like shingles, vine laced round the wrist and up between them, the outer edge and the fingers sewn over and over with vine."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from gloveparts import *  # noqa
LEAF1, LEAF2, VINE, TIP, BAND, CORD_, FALLEN, BUD = B
begin(ME, os.path.join(ME, "..", "greenwood_b", "glb", "hands_rigged.glb"), top=.145, less=.48, drop=lambda c: c.t1 < .16)
shape(lambda c: rolls(c, .0012) + gathers(c, .010, .0016)); sewn(CORD_, 1.22)

q = np.random.default_rng(4); lay_ = ((3, -.0660, .0310, .0128, .0008), (4, -.0480, .0340, .0124, .0014), (3, -.0300, .0330, .0120, .0020), (2, -.0150, .0290, .0112, .0026))
for r, (m, t, ln, wd, off) in enumerate(lay_):                       # from the knuckles up, each row over the roots of the one below
    k = (t + .070) / .060; hw = .0310 - .0150 * k; cx = -.0215 + .0175 * k
    for j in range(m): x = cx + (j - (m - 1) / 2) * 2 * hw / max(m - 1, 1) * (.92 if m > 1 else 0); sp = (x - cx) * .42 + q.uniform(-.002, .002); L = ln * q.uniform(.94, 1.06); petal("leaf", (x, t), (x + sp, t - L * (1.02 if r else 1.25)), wd * q.uniform(.94, 1.06), FALLEN if (r, j) in ((1, 2), (3, 0)) else (LEAF1, LEAF2)[(r + j) % 2], .0013, off, .0016, 5, 9, lift=.0030, bow=q.uniform(-.002, .002), widest=.42, power=.8, rib=VINE, ribr=.0008)
def vine(name, P, r, w=None, sides=6): tube(name, P, r, VINE, sides, *(() if w is None else (w,)), vs=50)
A = np.linspace(-np.pi, np.pi, 41)
for ph, t0 in ((0, .0045), (1.4, .0115), (2.9, .0175)): P, N = many(lambda a: rnd(t0 + .0028 * math.sin(2 * a + ph), a, .0022 + .0009 * math.cos(3 * a + ph)), A); tube("vine", loop(P), .0021 - .0002 * ph, VINE, 6, vs=50, ends=False)
for sg in (-1, 1):                                                   # two tendrils run from the wrist down beside the leaves to the outer knuckles
    k = np.linspace(0, 1, 15); x0, x1 = (-.024, KX[0] - .006) if sg < 0 else (.018, KX[3] + .008); C, N = many(lambda y: bk(x0 + (x1 - x0) * y + .0030 * math.sin(y * 11), .004 - .092 * y, .0014), k); tube("tendril", C, np.linspace(.0020, .0009, 15), VINE, 5, vs=50)
    for y, s_ in ((.30, 1), (.52, -1), (.74, 1)): x, t = x0 + (x1 - x0) * y + .0030 * math.sin(y * 11), .004 - .092 * y; petal("small leaf", (x, t), (x + sg * .0085 * (1 if s_ > 0 else -.2), t - .0135), .0046, LEAF2 if s_ > 0 else LEAF1, .0010, .0014, .0010, 4, 5, lift=.0020, widest=.42, power=.8)
def whip(R, N, S, step=.0068, half=.0044, r=.0011):                  # vine sewn over and over along a seam: slanting turns, each goes into the leather at both ends
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]; al = unit(np.gradient(R, axis=0))
    for j, x in enumerate(np.arange(step * .6, d[-1] - step * .3, step)): g = lambda A: np.array([np.interp(x, d, A[:, k]) for k in range(3)]); p, n, a = g(R), unit(g(N)), unit(g(al)); s = np.cross(a, n); w = np.linspace(-1, 1, 5)[:, None]; h = half * (1 + .12 * math.sin(j * 2.3)); tube("lacing", p + (s + a * .45) * h * w + n * (.0026 * (1 - w ** 2) - .0004), r, VINE, 5, vs=50, ends=False)
R, N = many(edge_, np.linspace(-.098, -.010, 24)); whip(R, N, None, .0085, .0052, .0013)
for i in range(4):                                                   # and across each finger's back seam, on the first bone
    s = np.linspace(.0225, G.F[i].L[1] - .0120, 6); R, N = many(lambda x: fin(i, x, 0, .0004), s); whip(R, N, None, .0072, .0062, .0014)
for a in (-.25, .10): p, m = rnd(.009, a, .0050); disc("bud", p, m, .0036, .0038, BUD, 9, .8, ("at", p))
end()
