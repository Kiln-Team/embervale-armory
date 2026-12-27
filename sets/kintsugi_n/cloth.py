"""python kintsugi_n/cloth.py skirt|cape : the Kintsugi Saint's cloth as quiet as its plates (pictures only: grids, places in the picture, cut and pins stay): plain cobalt silk, one flowering branch in ivory silk and gold thread,
one mended tear of gold, and along the hem the white band with the blue line that the plates have. skirt: on kintsugi_n/tex_src/chest; cape: kintsugi_f/tex_src/cloak -> kintsugi_n/tex_src/cloak"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME); what = sys.argv[1]; sys.argv = sys.argv[:1]
from make import *  # noqa
COB = [lin(.075, .115, .30), lin(.125, .19, .44), lin(.22, .31, .58)]; IVO = [lin(.62, .66, .74), lin(.88, .885, .86)]
Canvas.K = 2.5


def silk(X, Y, ink, deep, hem, side, tear, seed, shade):
    """millimetres across and down, the branch 0..1, distances to the hem, the sides, the tear (mm) -> colour, roughness, metal, height in mm"""
    g = np.stack([X, Y, 0 * X + 40 * seed], -1); big, mid, fine = fbm(g, 260., 0, 3), fbm(g, 45., 1, 3), noise(g * [1, .25, 1], 2.2, 2); th = .5 + .5 * np.sin((X + Y * .5) * TAU / 2.6) * np.cos((Y - X * .15) * TAU / 2.6)
    c = mixc(COB[0], COB[1], np.clip(.55 + .9 * (big - .5) + .35 * (mid - .5), 0, 1)); c = mixc(c, COB[2], .16 * th * fine); c = c * shade[..., None]; r = .56 + .14 * (fine - .5) - .06 * th; m = 0 * X; h = .10 * th + .5 * (mid - .5)
    # the branch: ivory satin stitch, lines of gold thread
    st = .5 + .5 * np.sin((X * .8 + Y) * TAU / 2.4 + 3 * mid); iv = sm(ink, .10, .26); go = sm(ink, .46, .62); c = mixc(c, mixc(IVO[0], IVO[1], np.clip(.55 + .45 * st + .8 * (mid - .5), 0, 1)) * (.80 + .20 * st)[..., None] * (1 - np.array([.62, .50, .25]) * np.clip(deep, 0, 1)[..., None]), iv * (1 - go)); c = mixc(c, GOLD * (.62 + .45 * st)[..., None], go); r = r * (1 - go) + .36 * go; m = m + .85 * go; h = h * (1 - iv) + iv * (1.1 + .25 * st) + go * .7
    # the tear, mended with gold
    n = noise(g, 30., 3); w = 1.3 + 2.6 * sm(n, .35, .85) + 1.2 * noise(g, 7., 1); k = sm(tear - w, .6, -.6); c = c * (1 - .45 * bell(np.maximum(tear - w, 0), 3.5))[..., None]; c = mixc(c, mixc(GOLD_D, GOLD, np.clip(.45 + .9 * noise(g, 9., 2), 0, 1)), k); r = r * (1 - k) + (.24 + .2 * fine) * k; m = m * (1 - k) + .95 * k; h = h * (1 - k) + k * (1.0 + 2.0 * np.sqrt(np.clip(1 - (tear / np.maximum(w, .1)) ** 2, 0, 1)))
    # the hem: a cord, the white band with its blue line and waves, a thin gold line; the sides: a cord
    b = sm(hem, 6, 7) * sm(hem, 45, 44); wave = bell(hem - 27 - 5.0 * np.sin(X * TAU / 26.), 1.3); line_ = np.maximum.reduce([bell(hem - 14, 1.3), bell(hem - 39, .9), wave * .85]); wh = mixc(IVO[0], IVO[1], np.clip(.62 + .25 * th + .8 * (mid - .5), 0, 1)); wh = mixc(wh, INK[2], .92 * np.clip(line_, 0, 1)); c = mixc(c, wh * (.82 + .18 * shade)[..., None], b); r = r * (1 - b) + .60 * b; m = m * (1 - b); h = h * (1 - b) + b * (.9 + .2 * th)
    cord = np.maximum.reduce([sm(np.minimum(hem, side), 6.4, 5.8), bell(hem - 47.5, 1.6), bell(side - 12, 1.0) * (hem > 47) * .8]); tw = .5 + .5 * np.sin((X + Y + np.minimum(hem, side)) * TAU / 6.5); c = mixc(c, mixc(GOLD_D, GOLD, .30 + .70 * tw), cord); r = r * (1 - cord) + .34 * cord; m = m * (1 - cord) + .85 * cord; h = h * (1 - cord) + cord * (1.6 + .7 * tw); return c, r, m, h


def deep_of(cv, X, Y, W, H, mm=4.0): D = nd.gaussian_filter(sm(cv.done(), .5, .7), mm * cv.K) * 3.2; return nd.map_coordinates(D, [np.clip(Y, 0, H - 2) * cv.K, np.clip(X + W / 2, 0, W - 2) * cv.K], order=1)
def tear_of(lines, X, Y, seed, jag=9.):
    """ragged lines in mm -> the distance to them"""
    q = np.random.default_rng(seed); P = []
    for l in lines:
        l = np.asarray(l, float)
        for a, b in zip(l, l[1:]): L = np.linalg.norm(b - a); n = max(int(L / 34), 2); t = np.linspace(0, 1, n + 1); d = unit(b - a); o = q.normal(size=n + 1) * jag; o[[0, -1]] = 0; K_ = a + (b - a) * t[:, None] + o[:, None] * np.array([-d[1], d[0]]); s = np.linspace(0, n, int(L * 1.5)); P.append(np.stack([np.interp(s, np.arange(n + 1), K_[:, i]) for i in (0, 1)], 1))
    return cKDTree(np.concatenate(P)).query(np.stack([X, Y], -1))[0]


def put(im, y, x, c, r, m, h, mm, alpha=None):
    """into the pictures (from the bottom up); h in mm, mm: size of a pixel across and up"""
    G = np.zeros(im["base_color"].shape[:2]); G[y, x] = h; G = nd.gaussian_filter(G, .5); gx, gy = np.gradient(G, axis=1)[y, x] / mm[0], np.gradient(G, axis=0)[y, x] / mm[1]; N = unit(np.stack([-np.clip(gx, -.9, .9), -np.clip(gy, -.9, .9), np.ones(len(y))], -1)); im["normal"][y, x, :3] = N * .5 + .5; im["base_color"][y, x, :3] = np.clip(c, 0, 1) ** (1 / 2.2); im["roughness"][y, x] = np.clip(r, .1, .95)[:, None] if im["roughness"].ndim == 3 else np.clip(r, .1, .95); im["metallic"][y, x] = np.clip(m, 0, 1)[:, None] if im["metallic"].ndim == 3 else np.clip(m, 0, 1)
    if "emissive" in im: im["emissive"][y, x] = 0


def cape():
    src, dst = os.path.join(ME, "..", "kintsugi_f", "tex_src", "cloak"), os.path.join(ME, "tex_src", "cloak"); z = np.load(os.path.join(ME, "..", "kintsugi", "work", "cloak_mesh.npz")); im = {n: np.asarray(Image.open(os.path.join(src, n + ".png")), np.float32)[::-1] / 255 for n in ("base_color", "normal", "metallic", "roughness")}; im = {k: v.copy() for k, v in im.items()}; H, W = im["base_color"].shape[:2]
    P, uv = z["pos"], z["uv"]; vs = np.unique(uv[:, 1]); row = [np.abs(uv[:, 1] - v) < 1e-6 for v in vs]; wid = np.array([np.ptp(P[r, 0]) for r in row]) * 1000 / np.ptp(uv[row[0], 0]); mid = np.array([P[r][np.abs(uv[r, 0] - .5).argmin()] for r in row]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))] * 1000; print("cape", wid[[0, 13, -1]].round(), L[-1].round())
    y, x = np.mgrid[:H, :W]; u, v = (x + .5) / W, 1 - (y + .5) / H; X = (u - .5) * np.interp(v, vs, wid); Y = np.interp(v, vs, L) + (v - np.clip(v, vs[0], vs[-1])) * L[-1]
    a = im["base_color"][..., 3] > .5; mm = (float(wid.mean() / W), float(L[-1] / H)); dt = lambda m: nd.distance_transform_edt(m, sampling=(mm[1], mm[0])); hem = dt(np.concatenate([np.zeros((1, W), bool), a | (v < .80)]))[1:]; side = np.minimum(dt(np.pad(a | (v > .20), ((0, 1), (0, 0)), constant_values=False))[:-1], np.minimum(u, 1 - u) * np.interp(v, vs, wid))
    CW, CH = 1000, 1250; cv = Canvas(CW / 1000, CH / 1000, 4); o = np.array([CW / 2, 0]); q = lambda *p: [np.array(k, float) + o for k in p]
    cv.branch(q((-330, 960), (-215, 800), (-60, 690), (40, 520), (70, 360), (150, 215)), 17, 4.5, twigs=((.30, .15, 150), (.52, 3.5, 150), (.68, -.35, 110), (.80, 3.9, 90)), leaves=((.12, 0, -.3, 78), (.22, 0, 3.0, 70), (.36, 0, -.1, 74), (.46, 0, 2.9, 66), (.60, 0, -.2, 62), (.74, 0, 3.4, 60), (.90, 0, -.5, 52), (.97, 0, -2.0, 50)), flowers=((.60, np.array([-34, -6]), 74, .4, .94), (.31, np.array([140, 22]), 56, 1.1, .9), (.50, np.array([-140, -42]), 60, .1, .92), (.90, np.array([12, 10]), 58, .8, .9), (.17, np.array([18, -8]), 48, .6, .9)), buds=((.68, np.array([112, -42]), 17, -.4), (.80, np.array([-68, -66]), 15, -2.3), (1., np.array([14, -28]), 14, -1.1), (.31, np.array([176, 60]), 14, .6)))
    ink = nd.map_coordinates(cv.done(), [np.clip(Y, 0, CH - 2) * cv.K, np.clip(X + CW / 2, 0, CW - 2) * cv.K], order=1); far = 700.; T = tear_of([[(-far, 330), (-150, 420), (-30, 560), (150, 640), (far, 760)], [(150, 640), (215, 800), (190, 980), (260, 1300)], [(-150, 420), (-175, 250), (-120, -20)]], X, Y, 3, 12.); T = T + 60 * (ink > .05); T = np.where(ink > .05, 60, T); shade = .80 + .32 * sm(Y, 0, 900) * 1.0 - .22 * sm(Y, 950, 1200) * 0; pieces = sm(X * .55 - Y + 540, -4, 4); shade = shade * (1 + .16 * (pieces - .5))
    k = np.ones(a.shape, bool); c, r, m, h = silk(X, Y, ink, deep_of(cv, X, Y, CW, CH, 6.), hem, side, T, 1, shade); yy, xx = np.nonzero(k); put(im, yy, xx, c.reshape(-1, 3), r.ravel(), m.ravel(), h.ravel(), mm); os.makedirs(dst, exist_ok=True)
    for n in ("base_color", "normal", "metallic", "roughness"): Image.fromarray((np.clip(im[n], 0, 1) * 255 + .5).astype(np.uint8)[::-1]).save(os.path.join(dst, n + ".png"))
    b = np.asarray(Image.open(os.path.join(src, "base_color.png")))[..., 3]; assert (np.asarray(Image.open(os.path.join(dst, "base_color.png")))[..., 3] == b).all(); print("CAPE ok")


def skirt():
    d = os.path.join(ME, "tex_src", "chest"); im = load_tex(d); z = np.load(os.path.join(ME, "src", "work", "chest_soft.npz")); S_ = SIZE; tot = np.zeros((S_, S_), bool)
    for i in range(int(z["count"])):
        P, U = z["P%d" % i], z["U%d" % i].astype(float); R, C = P.shape[:2]; T = sheet(R, C); uv = U.reshape(-1, 2); who, bc = raster(uv[T], S_); on = who >= 0; near = nd.distance_transform_edt(~on, return_distances=False, return_indices=True); y, x = np.nonzero(nd.binary_dilation(on, iterations=4)); y0, x0 = near[0][y, x], near[1][y, x]; w, b = who[y0, x0], bc[y0, x0][..., None]; rc = np.stack(np.meshgrid(np.arange(R), np.arange(C), indexing="ij"), -1).reshape(-1, 2).astype(float); q = (rc[T[w]] * b).sum(1)
        wid = np.linalg.norm(np.diff(P, axis=1), axis=-1).sum(1) * 1000; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, C // 2], axis=0), axis=1))] * 1000; r_, c_ = q[:, 0], q[:, 1]; X = (c_ / (C - 1) - .5) * np.interp(r_, np.arange(R), wid); Y = np.interp(r_, np.arange(R), L); a = np.zeros((S_, S_), bool); a[y, x] = im["base_color"][y, x, 3] > .5; du = np.ptp(uv, axis=0) * S_; along = 0 if abs(U[-1, C // 2, 0] - U[0, C // 2, 0]) > abs(U[-1, C // 2, 1] - U[0, C // 2, 1]) else 1; mm = [0, 0]; mm[along] = L[-1] / du[along]; mm[1 - along] = wid.mean() / du[1 - along]
        half = np.interp(r_, np.arange(R), wid) / 2; side = half - np.abs(X); n_ = int(L[-1]) + 1; G = np.ones((n_, 240), bool); gx = np.clip(((X / half + 1) / 2 * 239).round().astype(int), 0, 239); gy = np.clip(Y.round().astype(int), 0, n_ - 1); G[gy[~a[y, x]], gx[~a[y, x]]] = False; G[:int(.7 * n_)] = True; D_ = nd.distance_transform_edt(np.concatenate([np.pad(G, ((0, 0), (60, 60)), mode="edge"), np.zeros((1, 360), bool)]), sampling=(1, wid[-1] / 240))[:-1, 60:-60]; hem = nd.map_coordinates(D_, [np.clip(Y, 0, n_ - 1), (X / half + 1) / 2 * 239], order=1, mode="nearest")
        CW, CH = 420, 760; cv = Canvas(CW / 1000, CH / 1000, 20 + i); o = np.array([CW / 2, 0]); q_ = lambda *p: [np.array(k, float) + o for k in p]
        if i == 0: cv.branch(q_((-85, 590), (-20, 500), (22, 400), (4, 290), (40, 190)), 9, 3, twigs=((.35, .1, 70), (.55, 3.6, 62), (.75, -.5, 50)), leaves=((.15, 0, -.2, 42), (.28, 0, 3.0, 40), (.45, 0, -.1, 40), (.66, 0, 3.2, 36), (.88, 0, -.4, 34)), flowers=((.58, np.array([-8, 0]), 38, .4, .95), (.36, np.array([64, 8]), 28, 1.1, .9), (.20, np.array([-8, -4]), 26, .2, .9)), buds=((.55, np.array([-56, -28]), 10, -2.6), (1., np.array([6, -16]), 9, -1.1), (.75, np.array([44, -24]), 9, -.5)))
        ink = nd.map_coordinates(cv.done(), [np.clip(Y, 0, CH - 2) * cv.K, np.clip(X + CW / 2, 0, CW - 2) * cv.K], order=1); e = 260; q = np.random.default_rng(30 + i); s = 1 if i in (1, 4) else -1; tears = [[(-e * s, 300 + 40 * i % 90), (-30 * s, 390), (40 * s, 470), (e * s, 560)], [(40 * s, 470), (70 * s, 600), (55 * s, 760)]] if i else [[(-e, 640), (-60, 560), (30, 610), (e, 520)]]; T_ = tear_of(tears, X, Y, 9 + i, 7.); T_ = np.where(ink > .05, 60, T_); shade = (.62 + .38 * sm(Y, 20, 330)) * (.90 + .16 * sm(Y, 250, 700)); c, r, m, h = silk(X, Y, ink, deep_of(cv, X, Y, CW, CH, 3.), hem, side, T_, 3 + i, shade); n = noise(np.stack([X, Y, 0 * X + i], -1), 60., 0); put(im, y, x, c, r, m, h, mm); tot[y, x] = True; print("skirt", i, "size", wid.round()[[0, -1]], L[-1].round(), "mm a pixel", np.round(mm, 2))
    save_tex(d, im); print("SKIRT ok", tot.sum())


if __name__ == "__main__": globals()[what]()
