"""python sunlily_n/make.py chest|hood : the Sunlily's wrapped linen robe with silk facings, a wide sash, one great lily of beaten gold on the breast, mantles and halo of real petals (no Blender)"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "viper_n"))
from robe import *  # noqa
R = places.CHEST; LINEN, SHADE = lin(.79, .715, .585), lin(.50, .43, .33); AMBER, AMBD = lin(.70, .36, .10), lin(.25, .10, .03); TONES = (lin(.46, .27, .08), lin(.83, .61, .24), lin(.96, .82, .47)); THREAD = lin(.90, .70, .34); GLOW = np.array([1., .62, .20])


def bord(a, b, w):
    """two thin lines and a small open lily every 6 cm"""
    p = .060; u = (a / p - np.floor(a / p) - .5) * p; c = b - w / 2; m = np.zeros(a.shape)
    for k in np.radians([-58, -29, 0, 29, 58]): x, y = u + .006, c; s, t = x * np.cos(k) + y * np.sin(k), -x * np.sin(k) + y * np.cos(k); m = np.maximum(m, soft(.0019 * np.sqrt(np.clip(np.sin(np.pi * np.clip(s / .0135, 0, 1)), 0, 1)) - np.abs(t), .0005) * (s > .001) * (s < .0135))
    m = np.maximum(m, soft(.0006 - np.abs(c)) * (np.abs(u) > .013)); return np.maximum(m, np.maximum(soft(.0008 - np.abs(b - w * .10)), soft(.0008 - np.abs(b - w * .90))))


def fgold(q, n, old): c, r = metal(q, TONES, 2.); return dict(col=c, rough=r, metal=.95 + 0 * r, emit=np.zeros(q.shape), height=.0002 * fbm(q, .003, 0, 3))


def chest():
    p = Piece(ME, "chest"); torso = p.region(R["TORSO"]); ids = lambda *a: np.isin(p.part, a); B = Body(p, ids(33) | (torso & (p.mid[:, 2] > 1.05) & (np.abs(p.mid[:, 0]) < .24))); rad = sash_radii(p, ids(33, 35, 36, 47, 54), 1.048, 1.18, -.004)
    flower_old = np.isin(p.part, np.unique(p.part[(np.abs(p.mid[:, 0]) < .065) & (p.mid[:, 1] < -.165) & (p.mid[:, 2] > 1.045) & (p.mid[:, 2] < 1.21) & (np.bincount(p.part)[p.part] < 130)])); p.gone |= ids(38, 40, 39, 37, 49, 51, 33, 31, 34) | flower_old; print("N old flower", flower_old.sum()); hidden_torso(p, torso, B); p.weights_of(torso); arms_free(p)
    look = dict(col=LINEN, band=AMBER, lap=.040, bord=bord, thread=THREAD, line=THREAD, edge=[-30, -23, -16, -9, -1, 9, 20, 30, 38])
    p.D["left"] = Half(B, 1, .0105, 12, **look).design(); p.D["right"] = Half(B, -1, .0045, 15, **look).design(); p.D["shirt"] = LAP.Shirt(B).design(); [one(p, k) for k in ("shirt", "right", "left")]
    s = Silk(B, 1.046, 1.186, AMBER * 1.05, AMBD); s.deg, s.rad = rad; s.rad = s.rad + .009 * bell(s.deg, 38); lay_sash(p, s, B)
    # the mantles: every old petal's line, a new petal; and a short upper row between them
    p.D["petal"] = flat_design(.060, .20, petal_paint(.060, .20, TONES, root=lin(.42, .17, .04))); n = np.bincount(p.part); old = [i for i in np.unique(p.part[p.region(R["S2"])]) if 400 < n[i] < 600 and np.abs(p.mid[p.part == i][:, 0]).mean() > .15]; rims = [i for i in np.unique(p.part[p.region(R["S1"])]) if n[i] == 130]; print("N mantle petals", len(old), "rims", len(rims)); W0 = p.wt, p.wi
    for i in old:
        t = p.part == i; P = p.C[t].reshape(-1, 3); sd = np.sign(P[:, 0].mean()); root = np.array([sd * .20, .06, 1.50]); M, N, half = middle(P, root); o = M.mean(0) - np.array([sd * .20, .06, 1.33]); N = N * np.sign(N @ o); p.weights_of(t); u = np.linspace(0, 1, 8); L = np.linalg.norm(M[-1] - M[0]); w = p.w(M[2]); hw = max(half.max() * 1.04, .028); shape = lambda u: np.sin(np.pi * np.clip(u * .78 + .16, 0, 1)) ** .8 * (1 - u ** 8) + .01
        ribbon(p, "petal", M + N * (.004 + .012 * u[:, None] ** 3), np.repeat(N[None], 8, 0), hw * shape(u), w, cup=.42, wave=.06, seed=int(i))
        q = M[0] + (M - M[0]) * .62; ribbon(p, "petal", q + N * (.011 + .016 * u[:, None] ** 2) + np.cross(N, unit(M[-1] - M[0])) * .024, np.repeat(N[None], 8, 0), hw * .72 * shape(u), w, cup=.42, wave=.06, seed=int(i) + 500)
    p.gone |= ids(*old, *rims); p.wt, p.wi = W0
    # the lily on the breast
    zc = 1.332; C = B.at(np.zeros(1), np.array([zc]), .020)[0]; nn = B.nor(np.zeros(1), np.array([zc]))[0]; nn = unit(nn if nn[1] < 0 else -nn); y = unit(Z_ - nn * nn[2]); X = np.stack([np.cross(y, nn), y, nn]); W = p.w(C); p.D["boss"] = Boss(.021, TONES, (.75, GLOW * 1.1)).design(); flower(p, "petal", "boss", C, X, [(12, .012, .083, .0165, -.003, .010, 0), (10, .010, .062, .0150, .003, .022, .5), (8, .008, .040, .0120, .008, .029, 0)], W)
    gold = p.region(R["S1"]) & ~p.gone; body = (torso | p.region(R["SLEEVE_L"]) | p.region(R["SLEEVE_R"])) & ~p.gone; m2 = p.region(R["M2"]) & ~p.gone; occ = np.load(os.path.join(ME, "src", "work", "chest_bake.npz"))["occ"].astype(np.float32); p.im["occ"] = occ
    def fbody(q, n, old):
        x = np.abs(q[:, 0]); t = (np.stack([x, q[:, 1], q[:, 2]], 1) - LAP.A0) @ LAP.D1; sl = sm(x, .20, .26); rib = np.abs(np.mod(t + .010 * noise(q, .06, 0), .019) / .019 - .5) * 2; vert = fbm(q * [1, 1, .25], .03, 1, 2); f = sl * (1 - rib ** 2) * (.6 + .8 * noise(q, .05, 2)) + (1 - sl) * vert; c, r, _ = cloth(np.stack([q[:, 0] + q[:, 1], q[:, 2], 0 * x], 1), LINEN); return dict(col=c * (.60 + .55 * f)[:, None], rough=r, metal=0 * r, emit=np.zeros(q.shape), height=.0034 * f)
    def pre(im): p.repaint(im, body | m2, fbody); p.repaint(im, gold, fgold); darken(im, p, im.pop("occ"), gold | body | m2)
    p.build(1500., pre=pre)
    def skirt(i, X, Y, hem, side, size):
        c, r, h, th = weave(X, Y, LINEN if size[0] > 90 else AMBER, i, 0 if size[0] > 90 else .6); g = np.stack([X, Y, 0 * X + i], -1); pl = noise(g * [1, .12, 1], 26, 3); c = c * (.58 + .72 * pl)[:, None]; h = h + 3.0 * pl; b = sm(hem, 27, 26); c2 = weave(X, Y, AMBER, i + 9, .7)[0]; c = mixc(c, c2, b); k = np.maximum(bell(hem - 27, 1.4), bell(hem - 4, 1.2)); k = np.maximum(k, sm(bord((X + 500) / 1000, hem / 1000 - .002, .026), .3, .7) * (hem < 26) * (hem > 4)); c = mixc(c, THREAD * .85, k); c = c * (.55 + .45 * sm(Y, 0, 70))[:, None]; return c, r * (1 - .4 * k), .7 * k, h + .5 * k, np.zeros((len(X), 3))
    panels(ME, skirt)


def hood():
    p = Piece(ME, "hood"); H = places.HEAD; n = np.bincount(p.part); ids = lambda *a: np.isin(p.part, a); pet = np.unique(p.part[p.region(H["M2"])]); rims = [i for i in np.unique(p.part[p.region(H["S1"])]) if n[i] <= 150 and p.mid[p.part == i][:, 1].mean() > -.02 and p.mid[p.part == i][:, 2].mean() > 1.70]; p.gone |= ids(*pet, *rims); W = p.w(np.array([0, .10, 1.85])); p.D["petal"] = flat_design(.060, .20, petal_paint(.060, .20, TONES, root=lin(.42, .17, .04)))
    # the halo: two rows of petals behind the hood, open like the flower; the boss closes it behind
    c0 = np.array([0, .118, 1.852]); u = np.linspace(0, 1, 9); shape = np.sin(np.pi * np.clip(u * .74 + .20, 0, 1)) ** .8 * (1 - u ** 8) + .01
    for count, span, r0, L, hw, yb, yt, sd in ((11, 118, .055, .205, .036, .022, .046, 0), (10, 106, .060, .150, .030, .004, .006, 40)):
        for i, a in enumerate(np.radians(np.linspace(-span, span, count))): l = L * (1 - .16 * np.abs(a) / 2.06) * (1 + .03 * np.sin(i * 2.4)); d = np.array([np.sin(a), 0, np.cos(a)]); M = c0 + d * (r0 + l * u)[:, None] + Y_ * (yb + (yt - yb) * u - .020 * np.sin(np.pi * u))[:, None]; M = M + Y_ * (.030 * sm(-np.cos(a), -.2, .4)); ribbon(p, "petal", M, np.repeat(-Y_[None], 9, 0), hw * shape, W, cup=-.35 * -1, wave=.05, seed=sd + i)
    p.D["boss"] = Boss(.046, TONES).design(25); p.put("boss", np.stack([X_ * -1, Z_, Y_]), c0 + Y_ * .044, 1.0, W); back_ = [(12, .036, .070, .0165, .0, .010, 0)]; flower(p, "petal", None, c0 + Y_ * .046, np.stack([X_ * -1, Z_, Y_]), back_, W, 5)
    cloth_ = p.region(H["M1"]) & ~p.gone; gold = p.region(H["S1"]) & ~p.gone; mask = p.region(H["S4"]) & ~p.gone; hem = p.region(H["S1"]) & (p.mid[:, 2] < 1.53); K = cKDTree((p.C[hem][:, None] * np.random.default_rng(1).dirichlet([1, 1, 1], (1, 12))[..., None]).sum(2).reshape(-1, 3)); p.im["occ"] = np.load(os.path.join(ME, "src", "work", "hood_bake.npz"))["occ"].astype(np.float32) if os.path.exists(os.path.join(ME, "src", "work", "hood_bake.npz")) else np.ones((SIZE, SIZE, 1), np.float32)
    def fc(q, n_, old):
        d = K.query(q)[0]; a = (np.arctan2(q[:, 0], -(q[:, 1] - .03)) + np.pi) * .20; g = A3(a, q[:, 2]); c, r, h = cloth(g, LINEN); f = fbm(q * [1, 1, .45], .045, 0, 3); c = c * (.62 + .62 * f)[:, None]; low = q[:, 2] < 1.56; b = sm(d, .0365, .0360) * low; c2 = cloth(g + 3, AMBER, .7)[0]; c = mixc(c, c2, b); c, r, h, m = stitch(c, r, h, bord(a, d - .004, .031) * b, a, d, col=THREAD); k = bell(d - .0368, .0015) * low; c = mixc(c, THREAD, k); return dict(col=c, rough=r, metal=np.maximum(m, .7 * k), emit=np.zeros(q.shape), height=h + .0032 * f * (1 - b) + .001 * k)
    def pre(im): p.repaint(im, cloth_, fc); p.repaint(im, gold | mask, fgold); darken(im, p, im.pop("occ"), cloth_ | gold | mask)
    p.build(1500., pre=pre)


if __name__ == "__main__": globals()[sys.argv[1]]()
