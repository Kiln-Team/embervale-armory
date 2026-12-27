"""python harvest_n/sleeves.py : Harvest's chest from harvest_f (harvest_n/src): the linen sleeves lie flat instead of bulging like muscles, thin creases gather at elbow and armpit, a felled seam runs down the arm and round the shoulder;
the plain cream everywhere gets weave, slubs, washed and soiled places. Points move a few millimetres, their number, weights, uv and the cloth's grids stay"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "viper_n"))
from robe import *  # noqa
LINEN = lin(.72, .655, .53); DIRT = lin(.40, .32, .21); SEAM = lin(.47, .39, .28); E0, E1, E2 = LAP.A0, np.array([.351, .116, 1.235]), np.array([.521, .077, 1.044]); L0 = np.linalg.norm(E1 - E0)


def arm(P):
    """-> along the arm (0 shoulder joint, L0 elbow, metres), angle round it (0 = up and out), radius, the axis point; both arms alike"""
    Q = P * np.where(P[:, :1] < 0, np.array([-1., 1, 1]), 1.); up, lo = unit(E1 - E0), unit(E2 - E1); d = Q - E1; s1, s2 = d @ up, d @ lo; k = sm((d @ unit(up + lo)), -.03, .03); ax = unit(up * (1 - k)[:, None] + lo * k[:, None]); s = s1 * (1 - k) + s2 * k; c = E1 + up * np.minimum(s1, 0)[:, None] * (1 - k)[:, None] + lo * np.maximum(s2, 0)[:, None] * k[:, None]; r = Q - c; r = r - (r * ax).sum(1)[:, None] * ax; e1 = unit(X_ + Z_ - ax * ((X_ + Z_) @ ax.T)[:, None]); e2 = np.cross(ax, e1); return s + L0, np.arctan2((r * e2).sum(1), (r * e1).sum(1)), np.linalg.norm(r, axis=1), r


def creases():
    r = np.random.default_rng(6); F = []
    for c, n, sp in ((L0, 9, .030), (.055, 6, .030), (L0 + .13, 7, .028)):              # they start at the inside of the elbow, at the armpit, over the cuff
        for i in range(n): F.append((c + r.normal() * sp, np.pi * (.80 + .5 * r.uniform(-1, 1)), r.uniform(-.030, .030), r.uniform(.9, 1.9), r.uniform(.0026, .0050), r.uniform(.5, 1.)))
    return F
CR = creases()
def crease(s, a):
    """thin sharp folds that run half round the arm and die out"""
    out = np.zeros(s.shape)
    for c, a0, lean, half, w, st in CR:
        d = np.mod(a - a0 + np.pi, TAU) - np.pi; line = c + lean * d + .006 * np.sin(d * 3 + c * 90); x = (s - line) / (w * (1 + .8 * np.abs(d) / half)); x = np.where(x > 0, x * 2.6, x); out = np.maximum(out, st * np.exp(-np.abs(x) ** 1.3) * sm(np.abs(d), half, half * .25))
    return out


def linen(u, v, g, seed=0.):
    """u, v metres along the threads -> colour, rough, height"""
    th = .5 + .25 * np.sin(u * TAU / .0021) + .25 * np.sin(v * TAU / .0021); slub = sm(noise(np.stack([u * 9, v * .7, 0 * u + seed], -1), .010, 2), .66, .85) + sm(noise(np.stack([u * .7, v * 9, 0 * u + seed + 4], -1), .010, 3), .68, .86); big, mid, spot = fbm(g + seed, .13, 0, 3), fbm(g + seed, .030, 1, 3), fbm(g + seed + 9, .055, 2, 3); c = LINEN * (.72 + .34 * big + .22 * (mid - .5) + .16 * (th - .5) + .13 * np.clip(slub, 0, 1))[..., None]; c = mixc(c, DIRT, .34 * sm(spot, .56, .80)); c = mixc(c, lin(.80, .76, .66), .30 * sm(fbm(g + seed + 21, .05, 3, 3), .58, .78)); return c, np.clip(.84 + .10 * (mid - .5), .5, .95), .00022 * th + .0003 * np.clip(slub, 0, 1)


def main():
    p = Piece.__new__(Piece); src = os.path.join(ME, "src"); p.M, p.J, p.B = read(os.path.join(src, "glb", "chest_rigged.glb")); M = p.M; T = M["T"]; p.part = parts(M["P"], T); p.V = back(M["P"]); im = load_tex(os.path.join(src, "tex_src", "chest")); V0 = p.V.copy(); m = p.V[T].mean(1); robe_ = p.part == np.bincount(p.part).argmax(); p.uv_kept = np.stack([M["U_raw"][..., 0], 1 - M["U_raw"][..., 1]], -1); v = np.unique(T[robe_]); v = v[(np.abs(p.V[v][:, 0]) > .17)]; v = v[(p.V[v][:, 2] > .98)]
    # the bulges: what stands out from the arm's own soft outline goes, points at one place stay together
    q = p.V[v]; key, first, inv = np.unique((q * 1e5).round().astype(np.int64), axis=0, return_index=True, return_inverse=True); q = q[first]; s, a, r, rv = arm(q); sd = np.sign(q[:, 0]); feat = np.stack([s / .050, 1.7 * np.cos(a), 1.7 * np.sin(a), sd * 9], 1); t = cKDTree(feat); near = t.query_ball_point(feat, 1.6); mean = np.array([np.average(r[n], weights=np.exp(-((feat[n] - feat[i]) ** 2).sum(1) * 1.6)) for i, n in enumerate(near)]); k = sm(np.abs(q[:, 0]), .185, .235) * sm(s, L0 + .245, L0 + .205) * sm(r, .115, .095); f = 1 + k * np.clip(.78 * (mean - r), -.010, .010) / np.maximum(r, .03); q2 = q + rv * np.where(q[:, :1] < 0, np.array([-1., 1, 1]), 1.) * (f - 1)[:, None]; p.V[v] = q2[inv.ravel()]; print("SLEEVES moved %d points, mean %.1f mm, most %.1f mm" % ((np.abs(p.V - V0).max(1) > 1e-5).sum(), 1000 * np.linalg.norm(q2 - q, axis=1)[k > .5].mean(), 1000 * np.linalg.norm(q2 - q, axis=1).max()))
    w = np.zeros(len(p.V), int); w[v] = inv.ravel(); tr = robe_ & np.isin(T, v).all(1); C = p.V[T[tr]]; fn = np.cross(C[:, 1] - C[:, 0], C[:, 2] - C[:, 0]); N = np.zeros((len(q), 3)); [np.add.at(N, w[T[tr][:, i]], fn) for i in range(3)]; n0 = back(M["N"])[v]; N = unit(N)[inv.ravel()]; N *= np.sign((N * n0).sum(1))[:, None]; kk = k[inv.ravel()][:, None]; nn = unit(n0 * (1 - kk) + N * kk); M["P"] = np.asarray(M["P"]).copy(); M["N"] = np.asarray(M["N"]).copy(); M["P"][v] = game(p.V[v]); M["N"][v] = game(nn)
    # the cloth
    old = im["base_color"][..., :3].copy()
    def f(P, n, o):
        s, a, r, _ = arm(P); sl = sm(np.abs(P[:, 0]), .175, .215) * sm(r, .112, .096); u = np.where(sl > .5, a * .072, np.arctan2(P[:, 0], -(P[:, 1] - .03)) * .19); g = P * 1.; c, ro, h = linen(u, np.where(sl > .5, s, P[:, 2]), g); cr = crease(s, a) * sl; c = c * (1 + .16 * cr)[:, None]; under = np.clip(crease(s + .0045, a) - cr, 0, 1) * sl; c = mixc(c, DIRT * .8, .55 * under); el = bell(s - L0 - .01, .045) * sm(np.cos(a - .3), .1, .9) * sl; c = mixc(c, DIRT, .30 * el * fbm(g, .02, 1, 3))
        x = (np.mod(a - 1.75 + np.pi, TAU) - np.pi) * .074; seam = np.where(sl > .5, x, 9.); y = np.where((P[:, 2] > 1.37) & (P[:, 2] < 1.56), np.abs(P[:, 0]) - .188 - .10 * (P[:, 2] - 1.36), 9.); e = np.where(np.abs(seam) < np.abs(y), seam, y); along = np.where(np.abs(seam) < np.abs(y), s, P[:, 2]); fell = sm(np.abs(e), .0062, .0052); groove = bell(np.abs(e) - .0064, .0010); st = soft(.0006 - np.abs(np.abs(e) - .0040), .0004) * (np.mod(along, .0060) < .0040); c = c * (1 + .07 * fell - .50 * groove)[:, None]; c = mixc(c, SEAM, .85 * st); pk = bell(np.abs(e) - .010, .006) * np.sin(along * TAU / .011)
        ao = .82 + .18 * sm(P[:, 2], 1.03, 1.14); return dict(col=np.clip(c * ao[:, None], 0, 1), rough=ro, metal=0 * ro, emit=np.zeros(P.shape), height=h + .0034 * cr + .0009 * fell - .0006 * groove + .0003 * st + .0006 * pk)
    def cream(P, n, im_, y, x): b = old[y, x] ** 2.2; return (np.abs(P[:, 0]) > .165) | ((b[:, 0] > .12) & (b[:, 2] / np.maximum(b[:, 0], 1e-3) > .42))
    p.repaint(im, robe_, f, cream)
    # the other cream cloth keeps its picture and gets the same thread, washed and soiled places
    oth = ~robe_; uv = p.uv_kept[T[oth]].astype(np.float64); who, bc = raster(uv, SIZE); y, x = np.nonzero(who >= 0); To = T[oth][who[y, x]]; P = (p.V[To] * bc[y, x][..., None]).sum(1); b = im["base_color"][y, x, :3] ** 2.2; k = sm(b[:, 0], .16, .26) * sm(b[:, 2] / np.maximum(b[:, 0], 1e-3), .40, .52); an = np.arctan2(P[:, 0], -(P[:, 1] - .03)) * .2; c, _, _ = linen(an, P[:, 2], P, 3.); rel = c / LINEN; im["base_color"][y, x, :3] = np.clip(b * (1 - k[:, None] + k[:, None] * np.clip(rel, .45, 1.35)), 0, 1) ** (1 / 2.2)
    write(os.path.join(ME, "glb", "chest_rigged.glb"), M, p.J, p.B); save_tex(os.path.join(ME, "tex_src", "chest"), im)
    def skirt_over():
        z = np.load(os.path.join(src, "work", "chest_soft.npz")); d = os.path.join(ME, "tex_src", "chest"); im = load_tex(d); tot = 0
        for i in range(int(z["count"])):
            P_, U = z["P%d" % i], z["U%d" % i].astype(float); R_, C_ = P_.shape[:2]; T_ = sheet(R_, C_); who, bc = raster(U.reshape(-1, 2)[T_], SIZE); y, x = np.nonzero(who >= 0); rc = np.stack(np.meshgrid(np.arange(R_), np.arange(C_), indexing="ij"), -1).reshape(-1, 2).astype(float); Q = (P_.reshape(-1, 3)[T_[who[y, x]]] * bc[y, x][..., None]).sum(1); b = im["base_color"][y, x, :3] ** 2.2; k = sm(b[:, 0], .16, .26) * sm(b[:, 2] / np.maximum(b[:, 0], 1e-3), .40, .52); an = np.arctan2(Q[:, 0], -(Q[:, 1] - .03)) * .24; c, _, h = linen(an, Q[:, 2], Q, 5. + i); c = c * (1 - .20 * sm(Q[:, 2], Q[:, 2].min() + .10, Q[:, 2].min()))[:, None]; rel = np.clip(c / LINEN, .4, 1.35); im["base_color"][y, x, :3] = np.clip(b * (1 - k[:, None] + k[:, None] * rel), 0, 1) ** (1 / 2.2); tot += (k > .5).sum()
        save_tex(d, im); print("SKIRT cream pixels", tot)
    skirt_over()
main()
