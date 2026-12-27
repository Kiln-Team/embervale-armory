"""python lapis_n/make.py chest: Stargazer's chest: a wrap-over robe with real folds and embroidered borders, a pleated sash, an engraved brass astrolabe with its open star net on a brass collar"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(ME, "..", x)) for x in ("viper_n",)]
from kit import *  # noqa
BLUE, NIGHT, DEEP = lin(.135, .205, .46), lin(.075, .10, .235), lin(.035, .045, .11); IVORY, IVD = lin(.80, .775, .72), lin(.50, .47, .43); GOLD, GOLDL, GOLDD = lin(.80, .60, .29), lin(.95, .80, .50), lin(.34, .22, .09); THREAD = lin(.83, .66, .36); GLOW = np.array([.10, .34, .85])
A3 = lambda x, y: np.stack([x, y, 0 * x], -1)


# ---------------------------------------------------------------- needlework: every motif is a height 0..1 over the plane (metres)
def astroid(x, y, R, e=.55): return R - (np.abs(x) ** e + np.abs(y) ** e) ** (1 / e)
def star8(x, y, R):
    """distance-like: above 0 inside an eight pointed star"""
    c = np.sqrt(.5); return np.maximum(astroid(x, y, R), astroid((x + y) * c, (x - y) * c, R * .62))
def crescent(x, y, R): return np.minimum(R - np.hypot(x, y), np.hypot(x - R * .42, y - R * .10) - R * .78)
def soft(d, w=.0006): return sm(d, 0, w)


def border(a, b, w):
    """embroidered band: a along it, b across (0 = outer edge .. w): (height 0..1 of gold thread, stitch direction)"""
    p = .044; i = np.floor(a / p); u = (a / p - i - .5) * p; c = b - w / 2; odd = np.mod(i, 2) > .5; R = w * .30; m = np.where(odd, soft(crescent(u, c, R * .85)), soft(star8(u, c, R * 1.12)))
    wave = np.abs(c - np.where(odd, 1, -1) * 0 - w * .30 * np.cos(np.pi * (a / p - .5) * 1.0) * np.sign(np.cos(np.pi * i))) ; v = np.abs(c) ; v2 = np.abs(np.abs(u) - p / 2); leafs = soft(.0030 - np.hypot(v2 * .7, (v - w * .20) * 1.0)); dots = soft(.0013 - np.hypot(v2, v)); m = np.maximum.reduce([m, leafs, dots])
    lines = np.maximum(soft(.0011 - np.abs(b - w * .10)), soft(.0011 - np.abs(b - w * .90))); fine = soft(.0004 - np.abs(b - w * .17), .0004) + soft(.0004 - np.abs(b - w * .83), .0004); return np.clip(np.maximum(np.maximum(m, lines), .7 * fine), 0, 1)


class Chart:
    """a constellation chart as fine inlay: stars and thin lines between near ones"""
    def __init__(s, w, h, n, seed, gap=.022, keep=None):
        r = np.random.default_rng(seed); S = []
        for _ in range(4000):
            q = r.uniform([0, 0], [w, h])
            if (keep is None or keep(*q)) and all(np.hypot(*(q - k)) > gap for k in S): S.append(q)
            if len(S) == n: break
        s.S = np.array(S); s.m = r.choice([.0013, .0017, .0024, .0040], len(S), p=[.4, .3, .2, .1]); s.L = []; done = set()
        for i in range(len(S)):
            d = np.linalg.norm(s.S - s.S[i], axis=1); j = np.argsort(d)[1:3]
            for k in j[:1 + (r.random() < .45)]:
                if d[k] < gap * 2.4 and (min(i, k), max(i, k)) not in done and r.random() < .85: done.add((min(i, k), max(i, k))); s.L.append((i, k))
    def __call__(s, x, y):
        """-> (line 0..1, star 0..1, great star 0..1)"""
        L, S, G = np.zeros(x.shape), np.zeros(x.shape), np.zeros(x.shape)
        for i, j in s.L:
            a, b = s.S[i], s.S[j]; d = b - a; l = np.hypot(*d); d = d / l; t = (x - a[0]) * d[0] + (y - a[1]) * d[1]; e = np.abs((x - a[0]) * d[1] - (y - a[1]) * d[0]); L = np.maximum(L, soft(.00042 - e, .0004) * (t > s.m[i] * 1.8) * (t < l - s.m[j] * 1.8) * (np.mod(t, .0032) < .0024))
        for (a, b), m in zip(s.S, s.m):
            n = (np.abs(x - a) < .02) & (np.abs(y - b) < .02)
            if not n.any(): continue
            v = soft(star8(x[n] - a, y[n] - b, m * 2.3), .0004); S[n] = np.maximum(S[n], v)
            if m > .0035: G[n] = np.maximum(G[n], soft(m * .42 - np.hypot(x[n] - a, y[n] - b), .0005))
        return L, S, G


def cloth(g, col, silk=.0):
    """woven cloth: g = place on it (metres) -> colour, roughness, height"""
    w = np.sin(g[..., 0] * TAU / .0011) * np.sin(g[..., 1] * TAU / .0011); big, f = fbm(g, .05, 0, 3), fbm(g, .006, 1, 3); c = col * (.80 + .34 * big + .16 * (f - .5) + .05 * w)[..., None]; return c, np.clip(.74 - .30 * silk + .10 * (f - .5), .2, .95), .00006 * w


def stitch(c, r, h, gold, a, b, lift=.0007, col=THREAD):
    """gold thread laid over the cloth: satin stitches, raised, with a dark line round it"""
    st = .5 + .5 * np.sin((a + b * .6) * TAU / .0013); k = gold; c = c * (1 - .55 * sm(k, 0, .25) * (1 - sm(k, .3, .6)))[..., None]; c = mixc(c, col * (.62 + .50 * st)[..., None], sm(k, .35, .75)); return c, r * (1 - sm(k, .3, .7)) + .40 * sm(k, .3, .7), h + lift * k * (.8 + .2 * st), .70 * sm(k, .35, .75)


# ---------------------------------------------------------------- the body the robe hangs on
class Body:
    """(angle from the front, height) -> a place on the smooth outside of the chest"""
    def __init__(s, p, tri):
        s.th, s.z = np.radians(np.arange(-180, 181, 3.)), np.arange(1.03, 1.521, .010); cast = Caster(p.C[tri]); TH, Z = np.meshgrid(s.th, s.z); o = np.stack([0 * Z, 0 * Z + .03, Z], -1); d = np.stack([np.sin(TH), -np.cos(TH), 0 * Z], -1); P, _, k = cast(o, d, True, .285); R = np.where(k, np.linalg.norm(P - o, axis=-1), np.nan); near = nd.distance_transform_edt(np.isnan(R), return_distances=False, return_indices=True); R = R[near[0], near[1]]
        side = sm(np.abs(np.sin(TH)), .80, .97) * sm(Z, 1.27, 1.33); R = R * (1 - side) + np.minimum(R, .205) * side; C = nd.grey_closing(np.pad(R, ((0, 0), (20, 20)), "wrap"), (17, 1))[:, 20:-20]; R = R + (C - R) * .75; R = nd.maximum_filter(R, (2, 2), mode=("nearest", "wrap")); R = nd.gaussian_filter(np.pad(R, ((0, 0), (20, 20)), "wrap"), (1.6, 1.8))[:, 20:-20]; s.R = nd.spline_filter(np.pad(R, ((0, 0), (12, 12)), "wrap"), order=3)
    def r(s, th, z): return nd.map_coordinates(s.R, [np.clip((np.asarray(z) - 1.03) / .010, 0, len(s.z) - 1).ravel(), ((np.degrees(np.asarray(th)) + 180) / 3 + 12).ravel()], order=3, prefilter=False, mode="nearest").reshape(np.shape(th))
    def at(s, th, z, off=0.): r = s.r(th, z) + off; return np.stack([np.sin(th) * r, .03 - np.cos(th) * r, z + 0 * r], -1)
    def nor(s, th, z): e = 1e-3; return unit(np.cross(s.at(th + e, z) - s.at(th - e, z), s.at(th, z + e) - s.at(th, z - e)))


BOT, TOP = 1.166, 1.466
def ztop(th): a = np.abs(np.degrees(th)); return TOP - .175 * sm(a, 63, 90) + .200 * sm(a, 100, 132)


class Folds:
    """single folds, each with its own line, width, strength and end: held at the top or at the bottom, it widens and dies out on its way. c0, c1: where it runs at t = 0 and at t = 1"""
    def __init__(s, rows): s.F = rows                               # (c0, c1, bow, width, strength, held at 0 / 1 / 2 = both, reach)
    def __call__(s, d, t, g):
        out = np.zeros(d.shape); wob = .010 * (noise(g, .06, 0) - .5)
        for c0, c1, bow, w, a, held, reach in s.F:
            c = c0 + (c1 - c0) * t + bow * 4 * t * (1 - t) + wob; away = t if held == 0 else 1 - t if held == 1 else 0 * t; e = 1 - sm(away, reach * .45, reach) if held < 2 else .55 + .45 * np.abs(2 * t - 1); ww = w * (1 + .9 * away); x = (d - c) / ww; x = np.where(x > 0, x * 1.7, x); out = np.maximum(out, a * e * np.exp(-np.abs(x) ** 1.55 * 1.2))
        return out


def robe_folds(seed):
    r = np.random.default_rng(seed); F = []
    for c in np.arange(.052, .30, .0215): F.append((c + r.uniform(-.004, .004), c * .9 + r.uniform(.01, .07), r.uniform(-.012, .004), r.uniform(.0075, .0115), r.uniform(.65, 1.1), 0, r.uniform(.38, .95)))
    for c in np.arange(.060, .26, .034): F.append((c * .75 + r.uniform(.03, .06), c + r.uniform(-.006, .006), r.uniform(-.02, .0), r.uniform(.008, .012), r.uniform(.5, .95), 1, r.uniform(.45, .85)))
    for c in np.arange(.31, .62, .030): F.append((c, c + r.uniform(-.01, .01), 0, r.uniform(.009, .013), r.uniform(.6, 1.), 2, 1))
    return Folds(F)


class Panel:
    """one half of the robe, sd = +1: the wearer's left, that lies on top. par = (s, t): s 0 the front edge .. 1 the middle of the back (below 0: the edge's thickness), t 0 at the sash .. 1 at the shoulder"""
    def __init__(s, B, sd, off, seed): s.B, s.sd, s.off, s.seed = B, sd, off, seed; s.F = robe_folds(seed); s.ch = Chart(.62, .32, 60, seed, .026, lambda a, z: a > .055)
    def edge(s, t): return np.interp(t, np.linspace(0, 1, 9), np.radians([-34, -27, -20, -12.5, -4, 6, 17, 27, 35]))                    # crosses over the middle below the breast
    def place(s, q):
        u, t = np.clip(q[..., 0], 0, 1), np.clip(q[..., 1], 0, 1); e = s.edge(t); th = e + (np.pi * 1.01 - e) * u; z = BOT + (ztop(th) - BOT) * t; return th, z, (th - e) * .195
    def fold(s, d, t, z):
        """cloth gathered at the shoulder and at the sash, taut over the breast"""
        g = A3(d, z) + s.seed; return s.F(d, t, g) * sm(d, .036, .058) + .10 * (fbm(g * [1, .4, 1], .05, 2, 2) - .5) * sm(d, .036, .06)
    def surf(s, q, fine=True):
        th, z, d = s.place(q); t = np.clip(q[..., 1], 0, 1); lip = np.clip(-q[..., 0] / .01, 0, 1); front = 1 - sm(np.abs(np.degrees(th)), 95, 150); f = s.fold(d, t, z) * (1 - .45 * bell(np.abs(np.degrees(th)) - 80, 24)); off = s.off + f * (.0098 * front + .0035 * (1 - front)) + .0022 * sm(d, .040, .034) - .008 * lip
        off = off + .004 * sm(t, .28, .03) * front                                      # it bags a little over the sash
        off = off - .020 * sm(t, .10, .0) 
        k = .93 * front * sm(z, 1.418, 1.444) * sm(np.abs(np.degrees(th)), 95, 80); off = off * (1 - k) + .0012 * k * (1 - lip)          # flat under the hood's hem
        return s.B.at(th * s.sd, z, off)
    def paint(s, q, p, n):
        th, z, d = s.place(q); t = np.clip(q[..., 1], 0, 1); f = s.fold(d, t, z); g = A3(d, z - BOT); band = sm(d, .0365, .0360); c, r, h = cloth(g + s.seed, BLUE); c2, r2, h2 = cloth(g + s.seed, DEEP); c = c * (.52 + .58 * np.clip(f, 0, 1.15) + .30 * sm(d, .075, .036))[..., None]; c = mixc(c, c2, band)
        dz = np.gradient(z)[0] if False else z; along = (z - BOT) * 1.22; e = border(along, d - .001, .034) * band; L, S_, G = s.ch(d, z - BOT); keep = (1 - band) * sm(d, .040, .050); inlay = np.maximum(L * .62, S_) * keep; c, r, h, m = stitch(c, r, h, e, along, d); c, r, h, m2 = stitch(c, r, h, inlay, along, d, .0004, GOLDL); m = np.maximum(m, m2)
        cord = np.maximum(bell(d - .0015, .0016), bell(d - .0360, .0014)); tw = .5 + .5 * np.sin((along + d * 1.5) * TAU / .0034); c = mixc(c, THREAD * (.45 + .75 * tw)[..., None], sm(cord, .3, .6)); m = np.maximum(m, .75 * sm(cord, .3, .6)); h = h + .0011 * cord * (.7 + .3 * tw); r = np.where(cord > .4, .38, r); ao = 1 - .55 * sm(t, .07, 0); c = np.where((q[..., 0] < 0)[..., None], DEEP, c) * ao[..., None]
        return dict(col=c, rough=r, metal=m, emit=(G * keep)[..., None] * GLOW * .9, bump=h)
    def design(s):
        d = np.r_[0, .004, .018, .032, .038, np.arange(.046, .30, .0088), np.arange(.312, .60, .020), .613]; u = np.r_[-.01, np.clip(d / .613, 0, 1)]; t = np.r_[0, .03, .08, np.linspace(.15, 1, 13)]; T_, U_ = np.meshgrid(t, u, indexing="ij"); par = np.stack([U_, T_], -1); P = s.surf(par, False); th, z, dd = s.place(par); uv = np.stack([dd + np.minimum(U_, 0) * .5, T_ * .30], -1); return Design(P, uv, sheet(len(t), len(u)), par, s.surf, s.paint, 1.0, P * [1, 1, 0] - [0, .03, 0])


class Shirt:
    """the pleated silk shirt in the neck opening. par = (angle, z)"""
    def __init__(s, B): s.B = B
    def f(s, q): x = q[..., 0] * .19 - .0; k = np.abs(x) / .0115 + .4 * (q[..., 1] - 1.4) / .05 * 1.5; k = k - np.floor(k); return k ** .7 * sm(k, 1, .86)
    def surf(s, q, fine=True): return s.B.at(q[..., 0], q[..., 1], .0015 - .0050 * sm(q[..., 1], 1.415, 1.444) + (.0032 * s.f(q) if fine else .0016))
    def paint(s, q, p, n): f = s.f(q); c, r, h = cloth(A3(q[..., 0] * .19, q[..., 1]), IVORY, 1.); return dict(col=mixc(IVD * .45, c, sm(f, .02, .5)), rough=r, metal=0 * f, emit=np.zeros(p.shape), bump=h)
    def design(s): return grid_design(np.radians(np.linspace(-38, 38, 13)), np.linspace(1.285, 1.478, 8), s.surf, s.paint, .8, -Y_, None)


class Sash:
    """the silk sash: folds that run round it, crossing slightly. par = (angle, v 0..1 upwards)"""
    def __init__(s, B, lo, hi): s.B, s.lo, s.hi = B, lo, hi; s.R = None
    LINES = [(b, *np.random.default_rng(40 + i).uniform([-.10, 0, -.05, 0, .55, .050], [.10, TAU, .05, TAU, 1.05, .085])) for i, b in enumerate((.02, .12, .20, .31, .40, .52, .61, .72, .80, .90, .99))]
    def f(s, q):
        """uneven folds of a cloth wound round three times: they lean, meet and die out"""
        a, v = q[..., 0], q[..., 1]; out = np.zeros(a.shape); g = np.stack([np.cos(a), np.sin(a), v * .3], -1); w0 = .05 * (noise(g, .35, 0) - .5)
        for i, (b, m1, p1, m2, p2, st, w) in enumerate(s.LINES): c = b + m1 * np.sin(a + p1) + m2 * np.sin(2 * a + p2) + w0; e = .30 + .70 * sm(noise(g + i * 3.1, .55, 1), .30, .62); x = (v - c) / w; x = np.where(x < 0, x * 2.1, x); out = np.maximum(out, st * e * np.exp(-np.abs(x) ** 1.5 * 1.3))
        return out, 0 * a
    def surf(s, q, fine=True):
        f, _ = s.f(q); v = np.clip(q[..., 1], 0, 1); a = q[..., 0]; r = np.interp(np.degrees(a), s.deg, s.rad); bulge = .004 * np.sin(np.pi * v); r = r + bulge + f * .0058 * sm(v, 0, .06) * sm(v, 1, .94); return np.stack([np.sin(a) * r, .03 - np.cos(a) * r, s.lo + (s.hi - s.lo) * v + s.tilt(a)], -1)
    def tilt(s, a): return .005 * np.sin(a) + .0 * a
    def paint(s, q, p, n): f, i = s.f(q); a = q[..., 0] * .2; g = A3(a, q[..., 1] * .12 + i * .3); c, r, h = cloth(g, IVORY, .35); st = noise(np.stack([a * .25, q[..., 1] * .12, i], -1), .004, 1); c = c * (.84 + .28 * st)[..., None]; v = q[..., 1]; ao = sm(v, .0, .10) * sm(v, 1.0, .90) * .6 + .4; return dict(col=mixc(IVD * .40, c, sm(f, .02, .55)) * ao[..., None], rough=r, metal=0 * f, emit=np.zeros(p.shape), bump=h + .00015 * st)
    def design(s, B0): return grid_design(np.linspace(0, 1, 19), np.radians(np.linspace(-180, 180, 61)), lambda q, fine: s.surf(q[..., ::-1], fine), None, .75, None)


# ---------------------------------------------------------------- brass
def brass(g, seed=0.):
    """engraver's brass: warm, a little uneven, darker in the deep"""
    b, f, s_ = fbm(g + seed, .020, 0, 3), fbm(g + seed, .0022, 1, 3), noise(g * [1, 14, 1] + seed, .006, 2); c = mixc(GOLD, GOLDL, np.clip(.25 + 1.1 * (b - .45), 0, .8)) * (.84 + .22 * f)[..., None]; c = mixc(c, GOLDD, .45 * sm(b, .52, .28)); return c, np.clip(.24 + .16 * (f - .5) + .10 * (s_ - .5) + .16 * sm(b, .5, .3), .12, .8)
def cut(c, r, h, k, deep=.0005): return c * (1 - .80 * k)[..., None] + GOLDD * .12 * k[..., None], r + .30 * k, h - deep * k


RM = .076
def bend(P): x, y = P[..., 0], P[..., 1]; return np.stack([x, y, P[..., 2] - x * x / .60 - y * y / .9], -1)


class Mater:
    """the astrolabe's body: par = (rho in metres; beyond RM: its wall, angle)"""
    def surf(s, q, fine=True):
        rho, a = q[..., 0], q[..., 1]; w = np.clip(rho - RM, 0, .02); r = np.minimum(rho, RM); limb = sm(r, .0588, .0600); z = .0010 + .0046 * limb + .0010 * bell(r - .0612, .0009) + .0012 * bell(r - .0748, .0009) - w * 1.2; return bend(np.stack([r * np.sin(a), r * np.cos(a), z], -1))
    def paint(s, q, p, n):
        rho, a = q[..., 0], q[..., 1]; x, y = rho * np.sin(a), rho * np.cos(a); c, r, h = *brass(A3(x, y)), np.zeros(x.shape); deg = np.degrees(np.mod(a, TAU)); l = lambda v, w=.00030: soft(w - np.abs(v), .00025); limb = sm(rho, .0590, .0600)
        near = lambda st: np.abs(np.mod(deg + st / 2, st) - st / 2) * np.pi / 180 * rho; k = np.maximum.reduce([l(near(2.5), .00020) * (rho > .0715), l(near(5), .00028) * (rho > .0700), l(near(15), .00040) * (rho > .0632), l(rho - .0632), l(rho - .0700), l(rho - .0715)]) * limb
        i = np.floor(deg / 15); u = (deg / 15 - i - .5) * 15 * np.pi / 180 * rho; v = rho - .0666; nst = np.mod(i, 6) + 1                  # numbers of the hours: strokes and signs
        for j in range(3): k = np.maximum(k, limb * l(u - (j - 1) * .0021 + v * np.where(np.mod(i + j, 4) == 0, .5, 0), .00034) * (np.abs(v) < .0021) * (j < np.mod(i * 7, 3) + 1))
        k = np.maximum(k, limb * l(np.hypot(u - .0040, v) - .0010, .00026) * (np.mod(i, 3) == 0))
        plate = sm(rho, .0592, .0586); E = np.zeros(x.shape)                                                    # the plate: enamel, the sky's circles for one latitude let into it as gold
        for alt in range(0, 90, 10): R_ = .0560; yc = R_ * .55 * np.cos(np.radians(alt)) / (.60 + np.sin(np.radians(alt))) * .95; rr = R_ * .80 * np.cos(np.radians(alt)) / (.60 + np.sin(np.radians(alt))) * 1.0; yc = .004 + .020 * (1 - alt / 90) * -1 + .022; E = np.maximum(E, l(np.hypot(x, y - yc * (.4 + .6 * alt / 90)) - .050 * (1 - alt / 90) ** .85, .00024))
        for az in range(0, 180, 20): E = np.maximum(E, l((x * np.cos(np.radians(az)) + (y - .0165) * np.sin(np.radians(az))) + 9 * x * y * np.cos(np.radians(az)), .00018) * (y > -.034 + x * x * 8))
        E = np.maximum.reduce([E, l(rho - .0555, .0003), l(rho - .0350, .0003), l(rho - .0230, .0003), l(x, .0003), l(y, .0003)]); stars = soft(.00055 - np.abs(noise(A3(x, y), .0035, 2) - .93) * .02, .0004); g = A3(x, y); en = mixc(lin(.03, .06, .20), lin(.07, .17, .46), sm(fbm(g, .022, 0, 4), .32, .72)); en = en * (.6 + .4 * sm(rho, .060, .050))[..., None]; pc = mixc(en, GOLDL, np.maximum(E, .0 * stars)); pr = .14 + .16 * E; c, r, h = cut(c, r, h, k); c = mixc(c, pc, plate); r = r * (1 - plate) + pr * plate; m = (1 - plate) + plate * E
        c = c * (1 - .65 * bell(rho - .0592, .0022))[..., None]; c = np.where((rho > RM)[..., None], c * .75, c); return dict(col=c, rough=r, metal=.96 * m, emit=np.zeros(p.shape), bump=h + .00012 * E * plate)
    def design(s): a = np.linspace(0, TAU, 49); return grid_design(np.array([.0005, .030, .0586, .0600, .0748, RM, RM + .0095]), a, s.surf, s.paint, 1.7, Z_, self_uv(np.array([.0005, .030, .0586, .0600, .0748, RM, RM + .0095]), a))
def self_uv(r, a): R_, A_ = np.meshgrid(r, a, indexing="ij"); return np.stack([R_ * np.sin(A_), R_ * np.cos(A_)], -1)


class BrassStrip:
    """the picture for every open-work part: par = (along, across -1..1; beyond: the wall)"""
    L, W = .20, .006
    def paint(s, q, p, n): g = A3(q[..., 0], q[..., 1] * s.W); c, r = brass(g, 4.); ax = np.abs(q[..., 1]); k = soft(.05 - np.abs(ax - .55), .05) * .8; c, r, h = cut(c, r, 0 * r, k, .0002); c = c * (1 + .25 * bell(ax - .93, .08))[..., None]; c = np.where((ax > 1.02)[..., None], c * .5, c); return dict(col=np.clip(c, 0, 1), rough=r, metal=.96 + 0 * r, emit=np.zeros(p.shape), bump=h)
    def surf(s, q, fine=True): ax = np.abs(q[..., 1]); return np.stack([q[..., 0], np.sign(q[..., 1]) * np.minimum(ax, 1) * s.W, -np.maximum(ax - 1, 0) * .004 - .0008 * sm(ax, .8, 1)], -1)
    def design(s): return grid_design(np.array([0, s.L]), np.array([-1.5, -1, 1, 1.5]), s.surf, s.paint, 2.2, Z_)


def strip(P, w, z, thick=.0019):
    """a flat bar along P (n, 2) in the disc's plane, half width w (n), top at z -> points, normals, triangles, picture places (0..1)"""
    P = np.asarray(P, float); n = len(P); w, z = np.broadcast_to(w, n), np.broadcast_to(z, n); t = unit(np.gradient(P, axis=0)); m = np.stack([-t[:, 1], t[:, 0]], 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; V, N, U = [], [], []
    for c, (off, dz, nx, nz, v) in enumerate(((-1, -thick, -1, 0, 0), (-1, 0, -.75, .65, .1667), (-.0, .0004, 0, 1, .5), (1, 0, .75, .65, .8333), (1, -thick, 1, 0, 1))): V.append(np.c_[P + m * (off * w)[:, None], z + dz]); N.append(np.c_[m * nx, np.full(n, nz)]); U.append(np.c_[np.full(n, v), np.clip(L / .2, 0, 1)])
    T = sheet(5, n); V, N, U = np.concatenate(V), unit(np.concatenate(N)), np.concatenate(U); f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); T = T if (f * N[T[:, 0]]).sum() > 0 else T[:, ::-1]; return V, N, T, U


class Gem:
    def surf(s, q, fine=True): a, b = q[..., 0], q[..., 1]; return np.stack([np.sin(b) * np.sin(a), np.sin(b) * np.cos(a), .75 * np.cos(b)], -1) * .0062
    def paint(s, q, p, n): f = fbm(p, .004, 0, 3); c = mixc(lin(.06, .14, .45), lin(.35, .62, .95), sm(f, .35, .75)); return dict(col=c, rough=.08 + 0 * f, metal=0 * f, emit=(.35 + .65 * sm(f, .4, .7))[..., None] * GLOW * 1.1)
    def design(s): a, b = np.linspace(0, TAU, 13), np.array([.02, .5, 1.0, 1.45]); A_, B_ = np.meshgrid(a, b, indexing="ij"); return grid_design(a, b, s.surf, s.paint, 1.6, np.stack([np.sin(B_) * np.sin(A_), np.sin(B_) * np.cos(A_), np.cos(B_)], -1), np.stack([B_ * np.sin(A_), B_ * np.cos(A_)], -1) * .006)


class Collar:
    """the brass collar from the astrolabe to the shoulders, one half: par = (s along, v across -1..1, beyond: edge)"""
    def __init__(s, B): s.B = B
    def mid(s, u): x = np.interp(u, [0, .2, .45, .7, 1], [.024, .052, .092, .126, .158]); z = np.interp(u, [0, .2, .45, .7, 1], [1.4000, 1.4040, 1.4180, 1.4400, 1.4660]); return x, z
    def surf(s, q, fine=True):
        u, v = q[..., 0], q[..., 1]; av = np.minimum(np.abs(v), 1) * np.sign(v); e = 2e-2; x, z = s.sm_(u); x1, z1 = s.sm_(u + e); x0, z0 = s.sm_(u - e); t = np.stack([x1 - x0, z1 - z0], -1); t = t / np.linalg.norm(t, axis=-1, keepdims=True); w = .0150 + .004 * np.sin(np.pi * np.clip(u, 0, 1)); X, Z = x - t[..., 1] * av * w, z + t[..., 0] * av * w; th = np.arcsin(np.clip(X / .195, -.95, .95))
        for _ in range(4): th = np.arcsin(np.clip(X / s.B.r(th, Z), -.95, .95))
        return s.B.at(th, Z, .0175 - .0130 * sm(Z, 1.430, 1.456) + .0022 * (1 - av ** 2) + (.0009 * bell(np.abs(av) - .90, .06) if fine else 0) - .006 * np.maximum(np.abs(v) - 1, 0) / .25)
    def sm_(s, u): from scipy.interpolate import CubicSpline; k = [0, .2, .45, .7, 1]; return CubicSpline(k, [.024, .052, .092, .126, .158])(u), CubicSpline(k, [1.4000, 1.4040, 1.4180, 1.4400, 1.4660])(u)
    def paint(s, q, p, n):
        L_ = .152; a, v = q[..., 0] * L_, q[..., 1]; b = v * .0165; c, r = brass(A3(a, b), 9.); av = np.abs(v); st = np.abs(np.mod(a, .0025) - .00125); st5 = np.abs(np.mod(a + .00125, .0125) - .00125); k = np.maximum.reduce([soft(.0003 - np.abs(av - .80) * .0165, .0003), soft(.0003 - np.abs(av - .58) * .0165, .0003), soft(.00025 - st, .0002) * (v < -.58) * (v > -.80), soft(.0004 - st5, .0002) * (v > .58) * (v < .80)]); i = np.floor(a / .021); u = a - (i + .5) * .021; m = np.where(np.mod(i, 2) > .5, crescent(u, b, .0052), star8(u, b, .0078)); en = sm(av, .56, .54); inl = soft(m, .0003); c, r, h = cut(c, r, 0 * r, k)
        e = mixc(lin(.03, .06, .20), lin(.06, .14, .40), fbm(A3(a, b), .010, 0, 3)); c = mixc(c, e, en * (1 - inl)); mt = 1 - en * (1 - inl); r = np.where(mt < .5, .18, r); c = np.where((av > 1.01)[..., None], c * .5, c); return dict(col=c, rough=r, metal=.96 * mt, emit=np.zeros(p.shape), bump=h + .0005 * inl * en - .0003 * en)
    def design(s): return grid_design(np.array([-1.25, -1, -.4, .4, 1, 1.25]), np.linspace(0, 1, 15), lambda q, f: s.surf(q[..., ::-1], f), None, 1.6, None)


def swap_axes(d, o, big=None):
    """grid_design calls surf(rows, cols): the class wants (cols, rows)"""
    d.par = d.par[:, ::-1]; d.surf, d.paint = o.surf, o.paint; return d


def chest():
    p = Piece(ME, "chest"); R = __import__("places").CHEST; torso = p.region(R["TORSO"]); ids = lambda *a: np.isin(p.part, a); inbox = lambda x, y, z: (np.abs(p.mid[:, 0]) < x) & (p.mid[:, 1] < y) & (p.mid[:, 2] > z[0]) & (p.mid[:, 2] < z[1]); small = np.bincount(p.part)[p.part] < 1100
    brooch = np.isin(p.part, np.unique(p.part[inbox(.07, -.105, (1.36, 1.48)) & small])) & ~ids(25, 28, 0); B = Body(p, ids(14, 18) | (torso & (p.mid[:, 2] > 1.05) & (np.abs(p.mid[:, 0]) < .24))); sashed = ids(33); deg = np.arange(-180, 181, 3.); cs = Caster(p.C[sashed]); rr = []
    for a in np.radians(deg): P_, _, k = cs(np.stack([0 * np.arange(5.), .03 + 0 * np.arange(5.), np.linspace(1.08, 1.165, 5)], -1), np.array([np.sin(a), -np.cos(a), 0]), True, .3); rr.append(np.nanmax(np.hypot(P_[:, 0], P_[:, 1] - .03)))
    p.gone |= ids(14, 25, 28, 38, 74, 51, 52, 60, 61, 71, 81, 33) | brooch; print("N brooch parts", np.unique(p.part[brooch])); p.weights_of(ids(18) | (torso & ~p.gone)); each = lambda d: [p.w(x) for x in d.P]; one = lambda k: p.put(k, np.eye(3), np.zeros(3), 1.0, each(p.D[k]))
    # the robe
    p.D["left"] = Panel(B, 1, .0105, 2).design(); p.D["right"] = Panel(B, -1, .0045, 5).design(); p.D["shirt"] = Shirt(B).design(); [one(k) for k in ("shirt", "right", "left")]
    s = Sash(B, 1.062, 1.182); s.deg, s.rad = deg, nd.gaussian_filter1d(np.array(rr), 1.5, mode="wrap") - .004; d = s.design(B); p.D["sash"] = swap_axes(d, s); out = d.P * [1, 1, 0] - [0, .03, 0]
    if (d.N * out).sum() < 0: d.T = d.T[:, ::-1]; d.N = -d.N
    one("sash")
    # the astrolabe
    zc = 1.322; f0 = np.array([0, 0]); C = B.at(np.zeros(1), np.array([zc]), .0215)[0]; n = B.nor(np.zeros(1), np.array([zc]))[0]; n = unit(n if n[1] < 0 else -n); y = unit(Z_ - n * n[2]); X = np.stack([np.cross(y, n), y, n]); W = p.w(C - n * .02); p.D["mater"] = Mater().design(); p.put("mater", X, C, 1.0, W); p.D["bar"] = BrassStrip().design(); tris = 0
    def bar(P, w, z, thick=.0019):
        nonlocal tris; V, N, T, U = strip(P, w, z, thick); V = bend(V); tris += len(T); p.raw("bar", V @ X + C, N @ X, T, U, [W] * len(V))
    ring = lambda r, c=(0, 0), a0=0, a1=360, k=36: np.stack([c[0] + r * np.sin(np.radians(np.linspace(a0, a1, k))), c[1] + r * np.cos(np.radians(np.linspace(a0, a1, k)))], 1); z = .0068
    bar(ring(.0560), .0017, z); bar(ring(.0330, (0, .0195), k=30), .0026, z + .0004); bar(ring(.0400, a0=118, a1=242, k=14), .0013, z); bar(np.stack([np.linspace(-.0545, .0545, 9), 0 * np.linspace(0, 1, 9) - .0065], 1), .0014, z); bar(np.stack([0 * np.linspace(0, 1, 9), np.linspace(-.0545, .054, 9)], 1), .0013, z - .0002)
    for a, r0, r1, tw, w in ((25, .054, .036, 30, 1), (62, .054, .040, 34, 1), (100, .055, .034, 26, 1.1), (140, .055, .030, 34, 1.1), (165, .041, .022, 30, .9), (200, .041, .024, -34, .9), (222, .055, .031, -30, 1.1), (262, .055, .036, -26, 1.1), (300, .054, .040, -34, 1), (336, .054, .036, -28, 1), (75, .030, .014, 40, .8), (285, .030, .013, -40, .8)):
        u = np.linspace(0, 1, 8); ang = np.radians(a + tw * np.sin(u * np.pi * .8)); r = r0 + (r1 - r0) * u; bar(np.stack([r * np.sin(ang), r * np.cos(ang)], 1), .0021 * w * (1 - u) ** .8 * (1 + .7 * bell(u - .45, .2)) + .0002, z + .0002 + .0012 * u)
    u = np.linspace(-1, 1, 15); t = np.radians(38); bar(np.stack([u * .0705 * np.sin(t), u * .0705 * np.cos(t)], 1), .0030 - .0018 * np.abs(u) + .0022 * bell(u, .12), z + .0030, .0016)                   # the rule
    p.D["gem"] = Gem().design(); p.put("gem", X, C + n * (z + .0030), 1.0, W); bar(ring(.0070, k=17), .0012, z + .0044, .003)
    a = np.linspace(-1, 1, 11); bar(np.stack([a * .021, .0755 + .0065 * (1 - np.abs(a)) ** .8 + .002 * np.cos(a * 9)], 1), .0045 * (1 - .75 * np.abs(a)), .0052, .010); bar(ring(.0062, (0, .0880), k=17), .0013, .0060, .0022)                     # the throne and its ring
    for sx in (-1, 1): q = np.linspace(0, 1, 6); bar(np.stack([sx * (.010 + .013 * np.sin(q * 2.2)), .079 + .010 * q - .004 * q * q], 1), .0022 * (1 - q) + .0005, .0050, .004)
    k = Collar(B); d = swap_axes(k.design(), k)
    if (d.N * Y_).sum() > 0: d.T = d.T[:, ::-1]; d.N = -d.N
    p.D["collar"] = d; p.put("collar", np.eye(3), np.zeros(3), 1.0, each(d)); M_ = np.diag([-1., 1, 1]); p.put("collar", M_, np.zeros(3), 1.0, [p.w(x * [-1, 1, 1]) for x in d.P]); print("N astrolabe open work", tris, "triangles")
    # the shoulder plates: their shape stays, new needlework
    for name, pair, seed in (("sh_up", (4, 89), 11), ("sh_low", (2, 110), 12)):
        for i in pair:
            T = p.M["T"][ids(i)]; used, T1 = np.unique(T, return_inverse=True); T1 = T1.reshape(-1, 3); o = np.zeros((len(p.V), 2)); o[T] = p.z["old"][:p.n][ids(i)]; o = o[used]; lo, hi = np.array([.009, .032]), np.array([.431, .588]); o = (o - lo) / (hi - lo); o = o[:, ::-1]; low = np.polyfit(o[:, 1], (p.V[used] * [np.sign(p.V[used][:, 0].mean()), 1, 1]) @ D1, 1)[0]; o[:, 1] = 1 - o[:, 1] if low > 0 else o[:, 1]
            if name not in p.D:
                V = p.V[used]; j = lambda ax: np.linalg.lstsq(np.c_[o, np.ones(len(o))], V, rcond=None)[0][ax]; e1 = p.V[T[:, 1]] - p.V[T[:, 0]]; do = o[T1[:, 1]] - o[T1[:, 0]]; hz, vt = np.abs(do[:, 1]) < 1e-3, np.abs(do[:, 0]) < 1e-3; l = np.linalg.norm(e1, axis=1); w = np.median(l[hz] / np.maximum(np.abs(do[hz, 0]), 1e-6)); h = np.median(l[vt] / np.maximum(np.abs(do[vt, 1]), 1e-6)); w, h = h, w; print("N", name, "about", w.round(3), "x", h.round(3)); ch = Chart(w, h, 26, seed, .024, lambda a, b, w=w, h=h: b > .052 and .03 < a < w - .03 and b < h - .012)
                def paint(q, P_, n_, w=w, h=h, ch=ch, seed=seed):
                    x, y = q[..., 0], q[..., 1]; g = A3(x, y) + seed; c, r, hh = cloth(g, BLUE); f = fbm(np.stack([x * 1.0, y * .22, 0 * x + seed], -1), .030, 0, 2); c = c * (.62 + .75 * f)[..., None]; c2, _, _ = cloth(g, DEEP); e = np.minimum(x, w - x); band = np.maximum(sm(y, .0405, .0400), sm(e, .0100, .0096)); c = mixc(c, c2, band); b = border(x + .012, y - .004, .035) * (y < .040) * (e > .010); L, S_, G = ch(x, y); L, S_ = L * (1 - band), S_ * (1 - band); c, r, hh, m = stitch(c, r, hh, np.maximum(b, np.maximum(S_, .62 * L)), x, y); cord = np.maximum(bell(y - .0408, .0014), bell(e - .0100, .0012) * (y > .040)); tw = .5 + .5 * np.sin((x + y) * TAU / .0034); c = mixc(c, THREAD * (.45 + .75 * tw)[..., None], sm(cord, .3, .6)); m = np.maximum(m, .75 * sm(cord, .3, .6)); return dict(col=c, rough=r, metal=m, emit=(G * (1 - band))[..., None] * GLOW * .9, bump=hh + .0011 * cord * (.7 + .3 * tw) + .0045 * (f - .5) * (1 - band))
                p.D[name] = flat_design(w, h, paint)
            W_ = [{p.M["names"][j]: float(x) for j, x in zip(p.M["J"][v], p.M["W"][v]) if x > 0} for v in used]; p.gone |= ids(i); p.raw(name, p.V[used], back(p.M["N"][used]), T1, o, W_)
    p.D["plain"] = flat_design(.10, .10, lambda q, P_, n_: (lambda c: dict(col=c[0], rough=c[1], metal=0 * c[1], emit=np.zeros(P_.shape), bump=c[2]))(cloth(A3(q[..., 0], q[..., 1]), BLUE * .75))); p.reskin("plain", ids(18))
    gold = p.region(R["S1"]) & ~p.gone; body = (torso | p.region(R["SLEEVE_L"]) | p.region(R["SLEEVE_R"])) & ~p.gone; wraps = ids(37, 39, 66, 73) & ~p.gone
    def fgold(q, n, old): c, r = brass(q, 2.); return dict(col=c, rough=r, metal=.96 + 0 * r, emit=np.zeros(q.shape), height=.0002 * fbm(q, .003, 0, 3))
    def fbody(q, n, old):
        x = np.abs(q[:, 0]); t = (np.stack([x, q[:, 1], q[:, 2]], 1) - A0) @ D1; sl = sm(x, .20, .26); rib = np.abs(np.mod(t + .010 * noise(q, .06, 0), .017) / .017 - .5) * 2; vert = fbm(q * [1, 1, .25], .03, 1, 2); f = sl * (1 - rib ** 2) * (.6 + .8 * noise(q, .05, 2)) + (1 - sl) * vert; c, r, _ = cloth(np.stack([q[:, 0] + q[:, 1], q[:, 2], 0 * x], 1), NIGHT); return dict(col=c * (.45 + .75 * f)[:, None], rough=r, metal=0 * r, emit=np.zeros(q.shape), height=.0034 * f)
    def fwrap(q, n, old): a = np.arctan2(q[:, 0], -(q[:, 1] - .03)) * .2; k = a / .0135 + .5 * (noise(q, .05, 0) - .5); k = k - np.floor(k); f = np.sin(np.pi * k ** .7) ** .8; c, r, _ = cloth(A3(a, q[:, 2]), IVORY * .92, 1.); return dict(col=mixc(IVD * .28, c, sm(f, .05, .7)), rough=r, metal=0 * r, emit=np.zeros(q.shape), height=.0030 * f)
    occ = np.load(os.path.join(ME, "..", "lapis_f", "work", "chest_bake.npz"))["occ"].astype(np.float32); p.im["occ"] = occ
    def pre(im):
        p.repaint(im, body, fbody); p.repaint(im, wraps, fwrap); p.repaint(im, gold, fgold); o = im.pop("occ"); m = nd.binary_dilation(raster(p.uv_kept[p.M["T"][gold | body | wraps]].astype(np.float64), SIZE)[0] >= 0, iterations=3); a = np.clip(o[..., :1] ** .8 * .65 + .35, 0, 1); im["base_color"][..., :3] = np.where(m[..., None], ((im["base_color"][..., :3] ** 2.2) * a) ** (1 / 2.2), im["base_color"][..., :3])
    p.pre = pre; return p


def hood():
    """only the blue cloth's picture: the big printed stars give way to the robe's fine charts; shape, borders, rings and face stay"""
    p = Piece(ME, "hood"); im = {k: v.copy() for k, v in p.im.items()}; p.uv_kept = np.stack([p.M["U_raw"][..., 0], 1 - p.M["U_raw"][..., 1]], -1); tri = p.region(__import__("places").HEAD["M1"]) & (p.mid[:, 2] < 1.99); hem = p.region(__import__("places").HEAD["S1"]) & (p.mid[:, 2] < 1.56); K = cKDTree(p.mid[hem]); ch = Chart(1.10, .62, 150, 77, .034)
    def f(q, n, old): a = (np.arctan2(q[:, 0], -(q[:, 1] - .03)) + np.pi) * .175; g = A3(a, q[:, 2] - 1.40); L, S_, G = ch(a, g[:, 1]); c, r, h = cloth(g, BLUE); d = fbm(q * [1, 1, .35], .05, 0, 3); c = c * (.55 + .85 * d)[:, None]; c, r, h, m = stitch(c, r, h, np.maximum(S_, .62 * L), a, g[:, 1], .0004, GOLDL); return dict(col=c, rough=r, metal=m, emit=G[:, None] * GLOW * .9, height=h + .0030 * d)
    print("N hood cloth", tri.sum(), "triangles, hem", hem.sum()); p.repaint(im, tri, f, lambda q, n, im, y, x: K.query(q)[0] > .037); [os.makedirs(os.path.join(ME, x), exist_ok=True) for x in ("glb", "tex_src")]; write(os.path.join(ME, "glb", "hood_rigged.glb"), p.M, p.J, p.B); save_tex(os.path.join(ME, "tex_src", "hood"), im)


def skirt(i, X, Y, hem, side, size):
    """the hanging cloth: the robe's blue with one fine chart, the ivory panels plain silk; the robe's border along the hem"""
    from robe import weave
    ivory = i in IVORY_; c, r, h, th = weave(X, Y, IVORY * .95 if ivory else BLUE, i, .7 if ivory else .1); g = np.stack([X, Y, 0 * X + i], -1); pl = noise(g * [1, .10, 1], 24, 3); c = c * (.55 + .78 * pl)[:, None]; h = h + 3. * pl; x, y, e = (X + size[0] / 2) / 1000, Y / 1000, hem / 1000; w = .034; b = sm(e, w + .0004, w); c = mixc(c, weave(X, Y, DEEP, i + 9, .3)[0], b); k = border(x + .5, np.clip(e, 0, w) - .0005, w) * b * (e > .001); k = np.maximum(k, bell(e - w, .0012))
    L, S_, G = Chart(max(size[0], 60) / 1000, size[1] / 1000, 16 if ivory else max(int(size[0] / 9), 5), 90 + i, .046 if ivory else .030, lambda a, z: .02 < a < size[0] / 1000 - .02 and z < size[1] / 1000 - .10)(x, y); k = np.maximum(k, np.maximum(S_, .62 * L) * (1 - b)); gl = G * (1 - b) * (not ivory); k = np.maximum(k, ivory * np.maximum(bell(side - 6, 1.1), bell(side - 9.5, .6)) * (1 - b))
    c = mixc(c * (.55 + .45 * sm(Y, 0, 70))[:, None], THREAD * .95, sm(k, .3, .7)); return c, r * (1 - .4 * k), .70 * sm(k, .35, .75), h + .5 * k, gl[:, None] * GLOW * .9
IVORY_ = (6,)


if __name__ == "__main__":
    sys.path.insert(0, os.path.join(ME, "..", "kit3")); p = globals()[sys.argv[1]](); p and p.build(1600., pre=getattr(p, "pre", None))
    if sys.argv[1] == "chest": from robe import panels; panels(ME, skirt)
