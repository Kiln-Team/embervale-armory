"""python flameguard2/cloak_tex.py [folder]: the Flameguard's cloak on fine/cloak_loom.py: heavy ember-red wool, the altar's sign in bronze thread, one patch, a hem the fire has eaten, two burnt holes. -> flameguard2_f/tex_src/cloak"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "fine")]
from cloak_loom import *  # noqa
import flame
out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ME + "_f"); c = Loom("flameguard2", 23); g = np.random.default_rng(4); X, Y, L = c.X, c.Y, c.L
c.ground((.200, .050, .031), (.470, .130, .070), (.150, .040, .028), (.380, .108, .062), p=.0032, lumps=1.35, folds=.9); nap = c.fbm(.010, 8, 3, sy=.022); c.sh *= .93 + .16 * nap; c.h += .0005 * nap
for s in (1, -1): x0 = .155 + .060 * Y / L; seam = np.abs(X - s * x0) * PX; c.sh *= 1 - .42 * st(seam, 4.2, .6); c.h -= .0011 * st(seam, 5, 0); c.put(st(np.abs(X - s * (x0 + .0062)) * PX, 1.8, .7) * st(np.abs(np.mod(Y / .0105, 1) - .5), .34, .27), (.44, .30, .19), 1, c.h + .0008)      # three widths sewn together
# the hem: torn, then charred by its distance from the edge
c.ragged(L - .058, .040, 3, .034); holes = [(-.225, L - .205, .0150, .0205, .5), (.118, L - .150, .0085, .0110, -.3), (-.262, L - .160, .0060, .0075, 0)]; wob = .0035 * c.fbm(.014, 40, 3); gone = np.zeros(X.shape, bool); hd = np.full(X.shape, 9, F)
for x, y, a, b, t in holes: ca, sa = np.cos(t), np.sin(t); u, v = (X - x) * ca + (Y - y) * sa, -(X - x) * sa + (Y - y) * ca; q = (np.hypot(u / a, v / b) - 1) * min(a, b) + wob; gone |= q < 0; hd = np.minimum(hd, q)
c.mask &= ~gone; c.edge_(); low = nd.gaussian_filter1d(np.where(c.mask, Y, 0).max(0), 14)[None]; up = low - Y
n1, n2 = c.fbm(.055, 41), c.fbm(.013, 42, 3); d = np.minimum(up - .030 * n1 - .010 * n2, 2.2 * hd - .010 * n2 + .004); d = np.minimum(d, np.where(Y > L - .30, 9, 9)); brown, black = st(d, .150, .030), st(d, .050, .012)
# a patch: honest work, a leftover of the lining
P = [(.105, .640), (.232, .622), (.246, .760), (.118, .772)]; pm = c.shape(P); c.patch(pm, (.265, .150, .092), .0036, 1, .0020, None, shade=.75, lumps=.55); E_ = np.array(P + P[:1])
for a, b in zip(E_, E_[1:]):
    k = int(np.hypot(*(b - a)) / .0105); t = (b - a) / np.hypot(*(b - a)); m = np.array([-t[1], t[0]])
    c.cord(c.stroke(*[(np.array([p + m * -.0058, p + m * .0070 + t * .0015 * g.normal()]), .0021) for p in (a + (b - a) * ((i + .5) / k) for i in range(k))]), (.62, .47, .30), .0, .0008, shade=.4)
# the sign, each tongue its own satin, a dark cord round it
SC, y0 = 1.50, .520; T = flame.tongues(); shapes = []
for C, w in T:
    q = np.gradient(C, axis=0); q /= np.linalg.norm(q, axis=1, keepdims=True); s = np.stack([q[:, 1], -q[:, 0]], 1); R = np.concatenate([C + s * w[:, None], (C - s * w[:, None])[::-1]]) * SC; shapes.append(np.stack([R[:, 0], y0 - R[:, 1]], 1))
whole = c.shape(*shapes); far = (nd.distance_transform_edt(whole < .5) / PX).astype(F); c.dye(st(far, .012, .004), (.075, .026, .020), .75); c.cord(st(np.abs(far - .0050) * PX, 3.4, 2.0) * (far > 0), (.45, .28, .13), .35, .0012)
for i in (3, 4, 1, 2, 0, 5):
    C = T[i][0] * SC; tree = cKDTree(np.stack([C[:, 0], y0 - C[:, 1]], 1)); m = c.shape(shapes[i]); dd, ix = tree.query(np.stack([X[m > .01], Y[m > .01]], 1)); tq = np.gradient(C, axis=0); ang = np.zeros(X.shape, F); ang[m > .01] = np.arctan2(-tq[ix, 1], tq[ix, 0]) + np.pi / 2 + .55; k = np.zeros(X.shape, F); k[m > .01] = ix / 39.
    if i < 5: k = np.clip(k * .85 + .10 * c.fbm(.03, 50), 0, 1); col = ramp([(.42, .23, .095), (.64, .37, .155), (.80, .52, .24), (.88, .64, .34)], k)
    else: col = np.array((.60, .36, .16), F)
    c.satin(m, col, ang, .0027, .0026, gold=.48, wear=.26); ins = c.inside(m); c.dye(st(ins, .0030, .0014) * m, (.24, .115, .045), .55)
# fire
c.col = mix(c.col, c.col * .42 + rgb((.075, .040, .022)), (brown * (1 - black) * .85)[..., None]); c.col = mix(c.col, rgb((.030, .025, .024)) * (1 + .5 * n2)[..., None], (.95 * black)[..., None]); c.met *= 1 - black; c.rough = np.clip(c.rough + .1 * black, 0, 1); c.h -= .0006 * black * (n2 > 0)
line = np.exp(-((d - .020) / .0065) ** 2) * st(c.fbm(.040, 43), .10, .50) * st(c.noise(.0045, 44), -.25, .55); c.put(np.clip(line * .95, 0, 1), ramp([(.62, .11, .02), (1.0, .36, .06), (1.0, .66, .24)], np.clip(line * 1.1, 0, 1)), 1.12, c.h, 0, .8)
sp = c.shape(*[np.array([x, y]) + r * np.array([[0, -1], [.8, 0], [0, 1], [-.8, 0]]) for x, y, r in ((g.uniform(-.40, .40), L - .055 - .11 * g.random() ** 1.7, g.uniform(.0013, .0030)) for _ in range(70))]) * black * st(c.noise(.05, 45), -.1, .4); c.put(sp, (1.0, .46, .10), 1.15)
# folded sides and collar, plainly sewn
e = np.minimum(c.side, 9); c.sh *= 1 - .20 * st(e, .0172, .0160); c.sh *= 1 - .35 * st(np.abs(e - .0170), .0014, .0003); live = (1 - black); tt = np.where(Y > .03, Y, X); c.put(st(np.abs(e - .0135), .0015, .0007) * st(np.abs(np.mod(tt / .0115, 1) - .5), .35, .28) * live * c.mask, (.50, .34, .21), 1.0, c.h + .0009)
col_ = st(Y, .0390, .0380) * c.body; c.patch(col_, (.150, .088, .052), .0024, 1, .0018, (.56, .42, .27), .006, hide=True, shade=.7, lumps=.5); c.wear(.42, .12); c.finish(os.path.join(out, "tex_src", "cloak"), os.path.join(out, "work")); print("CLOAK flameguard2 -> %s, length %.2f" % (out, L))
