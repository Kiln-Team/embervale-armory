"""python aurora_n/coat.py : the Aurora's chest: a wrapped silk robe under a plain frost mantle, a star of real ice crystals on the breast over two bands of northern light, a silver silk sash (no Blender; the head of aurora_m stays)"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "viper_n"))
from robe import *  # noqa
R = places.CHEST; SLATE, FROST, FROSTD, NIGHT = lin(.33, .44, .57), lin(.76, .82, .87), lin(.36, .44, .54), lin(.09, .13, .25); TONES = (lin(.30, .34, .42), lin(.70, .75, .81), lin(.93, .96, .99)); THREAD = lin(.78, .85, .92); CYAN = np.array([.10, .62, .72])


def snow(x, y, R_):
    """a small six armed star"""
    m = np.zeros(x.shape)
    for k in np.arange(3) * np.pi / 3: s, t = np.abs(x * np.cos(k) + y * np.sin(k)), np.abs(-x * np.sin(k) + y * np.cos(k)); m = np.maximum(m, soft(.00055 - t, .0004) * (s < R_)); m = np.maximum(m, soft(.00045 - np.abs(t - (s - R_ * .55) * .9) * .74, .0004) * (s > R_ * .55) * (s < R_ * .85))
    return m
def bord(a, b, w): p_ = .052; u = (a / p_ - np.floor(a / p_) - .5) * p_; c = b - w / 2; m = np.maximum(snow(u, c, w * .30), soft(.0010 - np.hypot(np.abs(u) - p_ / 2, c), .0005)); return np.maximum(m, np.maximum(soft(.0008 - np.abs(b - w * .10)), soft(.0008 - np.abs(b - w * .90))))


def light(x, t, seed=0.):
    """northern light on silk: green low, blue, a breath of violet high; slow curtains. x metres across, t 0 (bottom) .. 1"""
    k = fbm(np.stack([x, t * .05, 0 * x + seed], -1), .020, 0, 2); f = fbm(np.stack([x, t * .02, 0 * x + seed + 5], -1), .005, 1, 2); u = np.clip(t + .55 * (k - .5), 0, 1); c = mixc(lin(.10, .20, .42), lin(.10, .62, .62), bell(u - .30, .20)); c = mixc(c, lin(.42, .30, .72), .8 * bell(u - .72, .17)); return c * (.60 + .55 * f + .25 * k)[..., None], np.clip(bell(u - .32, .13) * sm(k, .42, .7), 0, 1)


def fsilver(q, n, old): c, r = metal(q, TONES, 2.); return dict(col=c, rough=r, metal=.93 + 0 * r, emit=np.zeros(q.shape), height=.0002 * fbm(q, .003, 0, 3))


def chest():
    p = Piece(ME, "chest"); torso = p.region(R["TORSO"]); ids = lambda *a: np.isin(p.part, a); n = np.bincount(p.part); m = p.mid; B = Body(p, ids(111) | (torso & (m[:, 2] > 1.05) & (np.abs(m[:, 0]) < .24))); rad = sash_radii(p, ids(111), 1.07, 1.17, -.004)
    brooch = np.isin(p.part, np.unique(p.part[(np.abs(m[:, 0]) < .07) & (m[:, 1] < -.12) & (m[:, 2] > 1.33) & (m[:, 2] < 1.50) & (n[p.part] < 500)])) & ~ids(107, 108, 153, 166, 137, 177); print("N old brooch", brooch.sum(), [(int(i), int(n[i])) for i in np.unique(p.part[brooch])]); p.gone |= brooch | ids(111, 112, 114, 109) | ids(138, 167, 153, 166, 137, 177); hidden_torso(p, torso, B); p.weights_of(torso); arms_free(p)
    look = dict(col=SLATE, band=NIGHT, lap=.040, bord=bord, thread=THREAD, line=THREAD, silk=.45, edge=[-30, -23, -16, -9, -1, 9, 20, 30, 38]); p.D["left"] = Half(B, 1, .0085, 22, **look).design(); p.D["right"] = Half(B, -1, .0035, 25, **look).design(); [one(p, k) for k in ("right", "left")]
    s = Silk(B, 1.046, 1.182, FROST, FROSTD * .6, .6); s.deg, s.rad = rad; s.rad = s.rad + .006 * bell(s.deg, 38); lay_sash(p, s, B)
    # the star
    C, X = seat(p, ids(100, 138, 167), 1.372, .015, .30); W = p.w(np.array([0, -.12, 1.37])); p.D["ice"] = flat_design(.045, .11, crystal_paint(.045, .11, lin(.10, .22, .46), lin(.30, .66, .80), lin(.82, .92, .98), CYAN * .55)); p.D["bar"] = flat_design(.012, .20, bar_paint(TONES)); p.D["stone"] = Stone(.0165, lin(.08, .34, .48), lin(.55, .93, .92), CYAN * 1.5).design()
    r = np.random.default_rng(4); at = lambda a, rho, z: C + np.array([np.sin(a) * rho, np.cos(a) * rho, z]) @ X
    for i, (deg, L, w_) in enumerate([(0, .058, .0078), (45, .046, .0066), (90, .058, .0072), (135, .056, .0070), (180, .112, .0098), (225, .056, .0070), (270, .058, .0072), (315, .046, .0066)]): a = np.radians(deg); d = at(a, 1, .10) - at(a, 0, 0); crystal(p, "ice", at(a, .015, .002), d, L, w_, W, r.uniform(0, 1))
    for deg, L, w_ in [(22, .034, .0046), (67, .036, .0046), (112, .040, .0048), (158, .076, .0066), (202, .076, .0066), (248, .040, .0048), (293, .036, .0046), (338, .034, .0046)]: a = np.radians(deg); d = at(a, 1, .02) - at(a, 0, 0); crystal(p, "ice", at(a, .015, -.002), d, L, w_, W, r.uniform(0, 1))
    ringbar(p, "bar", .0205, .0036, C, X, W, .0085, .010); ringbar(p, "bar", .040, .0021, C, X, W, .0010, .003, 41); p.put("stone", X, C + X[2] * .0055, 1.0, W)
    for sx in (-1, 1): u = np.linspace(0, 1, 9); q = np.stack([sx * (.040 + .062 * u), .006 + .050 * u - .016 * np.sin(np.pi * u)], 1); V, N, T, U = LAP.strip(q, .0030 * (1 - u) ** .7 + .0006, 0 * u - .020 * u ** 1.5, .003); p.raw("bar", V @ X + C, N @ X, T, U[:, ::-1], [W] * len(V))   # two thin wings of silver
    def pstole(q, P_, n_): x, t = q[..., 0] - .036, 1 - q[..., 1] / .27; c, g = light(x, t); pl = .5 + .5 * np.sin(x * TAU / .012 + 1.2 * np.sin(t * 5)); e = bell(np.abs(x) - .0335, .0011); c = mixc(c * (.70 + .40 * pl)[..., None], THREAD, e); return dict(col=c, rough=.34 + 0 * t, metal=.75 * e, emit=(g * (1 - e))[..., None] * np.array([.04, .50, .42]) * .9, bump=.0014 * pl + .0008 * e)
    p.D["stole"] = flat_design(.072, .27, pstole)
    for sx in (-1, 1): u = np.linspace(0, 1, 12); z = 1.392 - .222 * u; x = sx * (.030 + .026 * u ** .8); c_ = Caster(p.C[ids(100, 103)]); H, _, k = c_(np.stack([x, 0 * u - .5, z], -1), Y_, False); yb = B.at(np.arcsin(np.clip(x / .19, -1, 1)), z, .0165)[:, 1]; y = np.where(k, np.minimum(H[:, 1] - .004, yb), yb); y = np.minimum(nd.minimum_filter1d(y, 3), nd.gaussian_filter1d(y, 1.2)); M_ = np.stack([x, y, z], 1); ribbon(p, "stole", M_, np.repeat(-Y_[None], 12, 0) + X_ * sx * .25, .036 * (.50 + .50 * sm(u, .05, .45)), p.w, cup=.10, thick=.002, wave=.02, seed=3)
    silver = p.region(R["S1"]) & ~p.gone; stole = ids(138, 167); mantle = ids(100, 103); plates = p.region(R["M1"]) & ~mantle; rest = (p.region(R["S4"]) | p.region(R["M2"])) & ~p.gone & ~stole & ~mantle; body = (torso | p.region(R["SLEEVE_L"]) | p.region(R["SLEEVE_R"])) & ~p.gone; hem = cKDTree(edge_points(p, ids(107, 108, 163, 153, 166, 162)[:] & (m[:, 2] > 1.25) & ~ids(153, 166))); prim = cKDTree(edge_points(p, silver & (np.abs(m[:, 0]) > .2))); p.im["occ"] = np.load(os.path.join(ME, "src", "work", "chest_bake.npz"))["occ"].astype(np.float32)
    fb = body_cloth(SLATE, silk=.4)
    def fmantle(q, nn, old):
        a = np.arctan2(q[:, 0], -(q[:, 1] - .03)); d = hem.query(q)[0]; fold = noise(np.stack([a * .30, 0 * a, .25 * q[:, 2]], -1), .034, 0); fold = fold * sm(q[:, 2], 1.52, 1.40); c, r, h = cloth(A3(a * .22, q[:, 2]), FROST, .35); c = c * (.60 + .62 * fold)[:, None]; b = sm(d, .0300, .0295); c = mixc(c, cloth(A3(a * .2, q[:, 2]) + 3, NIGHT, .6)[0], b); c, r, h, mt = stitch(c, r, h, bord(a * .22, d - .002, .027) * b, a * .22, d, col=THREAD); k = bell(d - .0300, .0013); c = mixc(c, THREAD, k); return dict(col=c, rough=r, metal=np.maximum(mt, .7 * k), emit=np.zeros(q.shape), height=h + .0050 * fold * (1 - b) + .001 * k)
    def fplate(q, nn, old): d = prim.query(q)[0]; c, r, h = cloth(A3(q[:, 1], q[:, 2]), FROST, .35); f = fbm(q, .04, 0, 3); c = c * (.62 + .60 * f)[:, None]; k = bell(d - .012, .0011) + .6 * bell(d - .015, .0006); c = mixc(c, THREAD, np.clip(k, 0, 1)); return dict(col=c, rough=r, metal=np.clip(.7 * k, 0, 1), emit=np.zeros(q.shape), height=h + .0025 * f + .0006 * k)
    def fstole(q, nn, old): t = np.clip((q[:, 2] - 1.11) / .27, 0, 1); c, g = light(q[:, 0], t); pl = .5 + .5 * np.sin(np.abs(q[:, 0]) * TAU / .013); return dict(col=c * (.70 + .40 * pl)[:, None], rough=.34 + 0 * t, metal=0 * t, emit=g[:, None] * np.array([.04, .50, .42]) * .9, height=.0014 * pl)
    def pre(im): p.repaint(im, body | rest, fb); p.repaint(im, mantle, fmantle); p.repaint(im, plates, fplate); p.repaint(im, silver, fsilver); darken(im, p, im.pop("occ"), body | rest | plates | silver, .45)
    p.build(1500., pre=pre)
    def skirt(i, X, Y, hem, side, size):
        g = np.stack([X, Y, 0 * X + i], -1); pl = noise(g * [1, .10, 1], 24, 3)
        if size[0] < 75: c, gl = light(X / 1000, 1 - Y / size[1], i); pl = .5 + .5 * np.sin(X * TAU / 13); k = bell(side - 3, 1.); return mixc(c * (.7 + .4 * pl)[:, None], THREAD, k), np.full(len(X), .36), .7 * k, 1.4 * pl, gl[:, None] * np.array([.04, .50, .42]) * .9
        c, r, h, th = weave(X, Y, SLATE, i, .4); c = c * (.58 + .72 * pl)[:, None]; h = h + 3. * pl; b = sm(hem, 30, 29); c = mixc(c, weave(X, Y, NIGHT, i + 9, .6)[0], b); k = np.maximum(bell(hem - 30, 1.2), bell(hem - 4, 1.)); k = np.maximum(k, sm(bord((X + 500) / 1000, hem / 1000 - .002, .028), .3, .7) * (hem < 29) * (hem > 4)); c = mixc(c, THREAD * .85, k); c = c * (.55 + .45 * sm(Y, 0, 70))[:, None]; return c, r * (1 - .4 * k), .7 * k, h + .5 * k, np.zeros((len(X), 3))
    panels(ME, skirt)


if __name__ == "__main__": chest()
