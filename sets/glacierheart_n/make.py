"""python glacierheart_n/make.py : the ice on the Glacierheart's shoulders anew (no Blender). Out of the finished chest (glacierheart_f) come the ten great blocks; on each shoulder a crown of twelve shards grows out of
one root of rough ice. A shard is cut by planes (sides, slanting ends), its edges rounded and chipped by blows, all of it known as a formula: the coarse mesh and the picture are both read off it.
-> glb/chest_rigged.glb, tex_src/chest"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME); os.environ.setdefault("NUMBA_NUM_THREADS", "4")
from swap import *  # noqa
SRC = os.path.join(ME, "src"); TAU = 2 * np.pi; lin = lambda *c: np.array(c, float) ** 2.2
DEEP, MID, PALE, WHITE = lin(.13, .36, .55), lin(.42, .67, .81), lin(.70, .87, .95), lin(.88, .95, .985); LIGHT = np.array([.10, .62, 1.55])


class Shard:
    """param = (height 0..L, angle). Sides i: a plane at distance body_i + slope_i z, above its shoulder one that leans to the tip"""
    def __init__(s, L, r, n, seed, chips=9):
        q = np.random.default_rng(seed); s.L, s.r, s.n = L, r, n; s.phi = np.linspace(0, TAU, n, False) + q.uniform(-.24, .24, n) * 6 / n; s.d0 = r * q.uniform(.80, 1.12, n) * .92; s.k = -s.d0 / L * q.uniform(.12, .34, n)
        z = L * q.uniform(.56, .86, n); z[q.integers(n)] = L * q.uniform(.38, .48); s.z = z; s.top = (s.d0 + s.k * z) / (L - z)
        c = []; s.seed = seed
        for j in range(chips):      # blows on the edges: scoops, few of them great
            z_ = L * q.uniform(.12, .80); i = q.integers(n); a = s.corner(np.array(z_))[i]; R = float(s.flat(np.array(z_), np.array(a))); rho = r * (.55 if j < 3 else .28) * q.uniform(.7, 1.3); c.append((z_ + q.normal() * .1 * rho, a + q.normal() * .10, R + rho * q.uniform(.62, .84), rho))
        s.chips = c; s.tone = q.uniform(.72, 1.28, n)
        m = 5; s.veil = [(np.array([q.normal() * .25 * r, q.normal() * .25 * r, L * q.uniform(.12, .85)]), unit(np.array([q.normal(), q.normal(), q.normal() * .9])), r * q.uniform(.5, 1.1), q.uniform(.4, 1)) for _ in range(m)]
        nb = 46; s.bub = [(np.array([q.normal() * .42 * r, q.normal() * .42 * r, L * q.beta(1.3, 2.6)]), r * .018 * (1 + 3 * q.random() ** 3), 1 + 5 * q.random() ** 2) for _ in range(nb)]
    def side(s, z): z = np.asarray(z, float)[..., None]; return np.maximum(np.minimum(s.d0 + s.k * z, s.top * (s.L - z)), 1e-6)
    def corner(s, z):
        d = s.side(z); e = np.roll(d, -1, -1); a, b = s.phi, np.roll(s.phi, -1); b = np.where(b < a, b + TAU, b); return np.arctan2(d * np.cos(b) - e * np.cos(a), e * np.sin(a) - d * np.sin(b)) % TAU
    def all_(s, z, a): c = np.cos(np.asarray(a)[..., None] - s.phi); return np.where(c > .05, s.side(z) / np.maximum(c, .05), 9.)
    def flat(s, z, a): return s.all_(z, a).min(-1)
    def chip(s, z, a, R):
        hit = np.zeros_like(R)
        for zc, ac, rc, rho in s.chips:
            c = np.cos(a - ac); h2 = rho ** 2 - (z - zc) ** 2 - rc ** 2 * (1 - c ** 2); x = np.where((h2 > 0) & (c > 0), rc * c - np.sqrt(np.maximum(h2, 0)), 9.); hit = np.where(x < R, 1., hit); R = np.minimum(R, np.maximum(x, R * .66))
        return R, hit
    def R(s, z, a, fine=True):
        if not fine: return s.chip(z, a, s.flat(z, a))[0]
        q = s.all_(z, a); m = q.min(-1, keepdims=True); k = np.minimum(.0011 * s.r / .034, m * .10); R = (m[..., 0] - k[..., 0] * np.log(np.exp(-np.minimum((q - m) / k, 50)).sum(-1))); R, _ = s.chip(z, a, R); p = np.stack([np.cos(a) * R, np.sin(a) * R, z], -1); g = np.clip(R / s.r, 0, 1)
        rip = np.sin(z / s.r * 24 + 6 * noise(p, s.r * .9, 1) + 2.5 * np.sin(a * 2)) * sm(noise(p, s.r * 1.3, 2), .45, .75); root = sm(z / s.L, .42, .05); return R + g * s.r * (.030 * (fbm(p, s.r * .9, 0, 2) - .5) + .0042 * rip + .034 * root * (fbm(p, s.r * .28, 3, 3) - .5))
    def surf(s, q, fine=True): z, a = np.clip(q[..., 0], 0, s.L), q[..., 1]; R = s.R(z, a, fine); return np.stack([np.cos(a) * R, np.sin(a) * R, q[..., 0]], -1)
    def mesh(s):
        z = np.unique(np.concatenate([np.linspace(0, .9, 9) * s.L, s.z, [s.L * .955, s.L]] if s.L > .08 else [[0], s.z[[0, 2]], [s.L]]).round(5)); keep = [0]
        for i in range(1, len(z)):
            if z[i] - z[keep[-1]] > .022 * s.L or i == len(z) - 1: keep.append(i)
        z = z[keep]; zz = np.minimum(z, s.L * .985); C = np.unwrap(s.corner(zz), axis=0); o = np.argsort(C[0]); C = C[:, o]; w = np.maximum(.0022 * (s.r / .034) / np.maximum(s.side(zz).mean(-1), 1e-4), 0).clip(0, .16)[:, None]; A = np.stack([C - w, C + w], -1).reshape(len(z), -1); A = np.maximum.accumulate(A, 1); A[:, -1] = np.minimum(A[:, -1], A[:, 0] + TAU); A = np.concatenate([A, A[:, :1] + TAU], 1); par = np.stack([np.repeat(z[:, None], A.shape[1], 1), A], -1); P = s.surf(par, False)
        j = np.argmax(np.linalg.norm(P[:, :, :2], axis=-1).mean(1)); x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[j], axis=0), axis=1))]; uv = np.stack(np.broadcast_arrays(x[None], z[:, None]), -1); T = sheet(*A.shape); P, par, uv = P.reshape(-1, 3), par.reshape(-1, 2), uv.reshape(-1, 2); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T[np.linalg.norm(f, axis=1) > 1e-12]; return P, smooth_normals(P, T), uv, T, par
    def paint(s, q, p, n):
        """seen straight into the ice: which facet lies behind, how much ice is between, breaks and bubbles on the way"""
        z, a = np.clip(q[..., 0], 0, s.L), q[..., 1]; v = z / s.L; al = np.sort(s.all_(z, a), -1); edge = np.clip((al[..., 1] - al[..., 0]) / s.r, 0, 1); _, ch = s.chip(z, a, s.flat(z, a)); ray = -(n * .92 + np.array([.18, .12, .30])); ray = unit(ray)
        # planes n_i . p = d_i(z): the way to each of them along the ray
        s1 = np.full(z.shape, 9.); s2 = s1.copy(); who = np.zeros(z.shape, int)
        for i in range(s.n):
            for nn, d in ((np.array([np.cos(s.phi[i]), np.sin(s.phi[i]), -s.k[i]]), s.d0[i]), (np.array([np.cos(s.phi[i]), np.sin(s.phi[i]), s.top[i]]), s.top[i] * s.L)):
                c = ray @ nn; x = np.where(c > .02, (d - p @ nn) / np.maximum(c, .02), 9.); x = np.maximum(x, 0); up = x < s1; s2 = np.where(up, s1, np.minimum(s2, x)); who = np.where(up, i, who); s1 = np.where(up, x, s1)
        thick = np.clip(s1 / (2 * s.r), 0, 1.3); crease = np.exp(-((s2 - s1) / (.075 * s.r)) ** 2) * (thick > .04); back_ = s.tone[who]
        veil = np.zeros_like(z); line = np.zeros_like(z)
        for o, nn, rad, pw in s.veil:                                # breaks inside: curved sheets with a ragged edge
            c = ray @ nn; x = (o - p) @ nn / np.where(np.abs(c) < .08, .08, c); h = p + ray * x[..., None]; e = np.linalg.norm((h - o) * [1, 1, .45], axis=-1) / rad + 2.6 * (fbm(h, s.r * .8, 2, 4) - .5); on_ = (x > 0) & (x < s1); g = np.exp(-x / (1.4 * s.r)); veil = np.maximum(veil, on_ * sm(e, 1.0, .75) * g * pw * (.25 + .9 * sm(noise(h * [1, 1, .4], s.r * .16, 1), .35, .8))); line = np.maximum(line, on_ * np.exp(-((e - .93) / .045) ** 2) * g * pw * sm(noise(h, s.r * .5, 0), .40, .70))
        bub = np.zeros_like(z)
        for o, rad, lon in s.bub:
            d = p - o; m = np.array([1, 1, 1 / lon]); d, r_ = d * m, ray * m; l = np.linalg.norm(r_, axis=-1); x = -(d * r_).sum(-1) / l ** 2; e = np.linalg.norm(d + r_ * x[..., None], axis=-1) / rad; bub = np.maximum(bub, (x > 0) * (x < s1) * (np.exp(-((e - .8) / .28) ** 2) + .35 * (e < .8)) * np.exp(-x / (1.6 * s.r)))
        grain = fbm(p, .0045, 1, 2); big = fbm(p, s.r * .8, 3, 3); frost = np.clip(sm(v + .34 * (big - .5) + .10 * (grain - .5), .56, .14), 0, 1); crust = np.clip(frost * (.62 + 1.2 * (grain - .35)), 0, 1); k = np.clip(np.exp(-thick * 2.1) * .95 * back_, 0, 1.2)[..., None]
        c = DEEP * (1 - np.clip(k, 0, 1)) + (MID * 1.1) * k; c = c * (.80 + .35 * v)[..., None]; k = np.clip(.55 * crease + .75 * line + .60 * veil + .75 * bub, 0, .92)[..., None]; c = c * (1 - k) + PALE * k; rim = np.clip(np.exp(-(edge / .055) ** 2) * (.62 + .3 * noise(p, s.r * .5, 2)), 0, 1)[..., None]; c = c * (1 - rim) + WHITE * .86 * rim; k = (ch * (.26 + .25 * grain))[..., None]; c = c * (1 - k) + PALE * k
        c = c * (1 - .80 * crust[..., None]) + WHITE * .80 * (.72 + .5 * (grain - .3))[..., None] * (.80 * crust[..., None]); sh = .42 + .58 * sm(v, -.04, .30); c = c * sh[..., None]
        glow = (np.exp(-(v / .30) ** 2) * (.25 + .75 * np.clip(thick, 0, 1)) * (1 - .45 * crust) + .10 * np.clip(thick, 0, 1) + .10 * line)[..., None] * LIGHT * .34
        return dict(col=c, rough=np.clip(.17 + .50 * crust + .10 * veil + .13 * ch + .04 * (big - .5), .16, .9), metal=0 * v, emit=glow, bump=.00028 * crust * grain * 1.6)


def plate_r(t):                     # how far out the uppermost shoulder plate lies (kit3.lames' last row)
    x = np.linspace(0, 1, 60); return np.interp(t, -.110 + .230 * x + .018 * x, (.100 + .090 * np.sin(x * np.pi / 2) ** .8) * 1.03)
TC, AC, TW, AW = .048, -.03, .098, .72                               # the root: its middle on the plate, how far it reaches
def mound(q, fine=True):
    """param = (along the arm, round it), -1..1: rough ice frozen fast to the plate, its rim ragged"""
    x, y = q[..., 0], q[..., 1]; r0 = plate_r(TC + TW * x * .9); g = on_sh(TC + TW * x, AC + AW * y, r0); rr = np.hypot(x, y); an = np.arctan2(y, x); edge = .80 + .13 * np.sin(an * 3 + 1) + .09 * np.sin(an * 7 + 2) + .05 * np.sin(an * 13); e = rr / edge
    h = .034 * np.sqrt(np.clip(1 - e ** 2, 0, 1)) * (.70 + .65 * fbm(g, .034, 0, 2)) - .0075 * sm(e, .93, 1.12)
    if fine: c = np.abs(fbm(g, .017, 1, 3) - .5); h = h + sm(e, 1.02, .80) * (.0050 * (fbm(g, .011, 2, 3) - .5) - .0030 * sm(c, .05, .0))
    return on_sh(TC + TW * x, AC + AW * y, r0 + h)
def mound_mesh():
    n, m = 17, 21; x, y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m), indexing="ij"); k = np.stack([x * np.sqrt(1 - y ** 2 / 2), y * np.sqrt(1 - x ** 2 / 2)], -1) * .97; P = mound(k, False).reshape(-1, 3); T = sheet(n, m); N = smooth_normals(P, T)
    if (N * out_sh(0 * P[:, 0] + AC)).sum() < 0: T = T[:, ::-1]; N = -N
    return P, N, np.stack([x * TW, y * AW * .19], -1).reshape(-1, 2) + [TW, AW * .19], T, k.reshape(-1, 2)
def mound_paint(q, p, n):
    g, big = fbm(p, .0042, 1, 2), fbm(p, .030, 0, 3); c_ = sm(np.abs(fbm(p, .017, 1, 3) - .5), .035, .0); up = np.clip(n[..., 2], 0, 1); k = np.clip(.66 + .30 * up + .9 * (big - .5) - .45 * c_, 0, 1)[..., None]; c = MID * .95 * (1 - k) + (WHITE * .55 + PALE * .45) * k; c = c * (.80 + .45 * (g - .4))[..., None]; e = np.hypot(q[..., 0], q[..., 1]); c = c * (.78 + .22 * sm(e, .1, .7))[..., None]
    return dict(col=c, rough=np.clip(.62 - .32 * c_ + .2 * (g - .5), .2, .9), metal=0 * e, emit=(c_ * .05 + .05 * (1 - k[..., 0]))[..., None] * LIGHT, bump=.0005 * g)


# ---------------------------------------------------------------- twelve shards from five designs: along the arm, round it, how much outwards / upwards / forwards it leans, length, design, turn
DESIGN = {"A": Shard(.320, .0400, 6, 3, 11), "B": Shard(.250, .0345, 6, 14, 10), "C": Shard(.225, .0325, 5, 27, 9), "D": Shard(.150, .0235, 6, 39, 7), "E": Shard(.105, .0180, 5, 41, 6), "F": Shard(.060, .0125, 5, 52, 2)}
ROWS = [(.045, .00, .55, 1.10, -.05, .325, "A", .4), (.006, -.14, .12, 1.25, -.10, .258, "B", 1.9), (.090, .02, .92, .78, .06, .240, "B", 4.2), (.052, .44, .55, .95, .58, .215, "C", 2.2), (.046, -.46, .55, .95, -.46, .232, "C", .3), (.006, .32, .16, 1.10, .46, .155, "D", 1.0), (.098, .42, .95, .55, .60, .150, "D", 3.7),
        (.098, -.42, .95, .62, -.40, .165, "C", 5.0), (.124, .06, 1.15, .22, .10, .120, "D", 2.8), (.004, -.46, .20, 1.05, -.48, .135, "D", 5.4), (.030, .64, .35, .60, 1.00, .100, "E", .0), (.076, .24, .80, .90, .32, .125, "E", 2.0), (.120, -.24, 1.15, .40, -.30, .105, "E", 4.0)]
rnd = np.random.default_rng(8)
for i in range(20):                                                  # a druse of small ones at the foot, leaning away from the middle
    q_ = i * 2.39996; e_ = .42 + .42 * ((i * .618) % 1); x_, y_ = e_ * np.cos(q_), e_ * np.sin(q_); ROWS.append((TC + TW * x_, AC + AW * y_, .55 + .9 * x_, .75, .9 * y_, rnd.uniform(.034, .070), "F", rnd.uniform(0, TAU)))


class Icicle:
    """hangs down: param = (0 root .. L tip, angle). Grown in rings, not quite straight, a drop at the end"""
    def __init__(s, L, r, seed, sides=7):
        q = np.random.default_rng(seed); s.L, s.r, s.seed, s.n = L, r, seed, sides; s.b = q.uniform(-1, 1, 4); s.k = q.uniform(.80, 1.05); s.ph = q.uniform(0, TAU, 5)
    def mid(s, z): v = z / s.L; return np.stack([s.r * .55 * (s.b[0] * np.sin(3.1 * v + s.ph[0]) + s.b[1] * v ** 2 * 1.2), s.r * .55 * (s.b[2] * np.sin(2.7 * v + s.ph[1]) + s.b[3] * v ** 2 * 1.2), z], -1)
    def R(s, z, a, fine):
        v = np.clip(z / s.L, 0, 1); R = s.r * ((1 - v) ** s.k * .93 + .07) * (1 + .13 * np.cos(2 * a + s.ph[2] + 2 * v) + .07 * np.cos(3 * a + s.ph[3] - 3 * v)) * (1 + .20 * np.exp(-(v / .10) ** 2)); R = R * np.where(v > .97, np.sqrt(np.clip(1 - ((v - .97) / .031) ** 2, 0, 1)), 1)
        if not fine: return np.maximum(R, 1e-5)
        p = np.stack([np.cos(a) * R, np.sin(a) * R, z], -1); w = z / (s.r * .62) + 1.6 * noise(p, s.r * 1.2, 1) + .5 * np.sin(a + s.ph[4]); return np.maximum(R * (1 + .038 * np.sin(w * TAU / 1.0) * sm(1 - v, .02, .25) * sm(noise(p, s.r * 3, 3), .3, .7) + .10 * (fbm(p, s.r * .8, 2, 3) - .5)), 1e-5)
    def surf(s, q, fine=True): z, a = np.clip(q[..., 0], 0, s.L), q[..., 1]; R = s.R(z, a, fine); return s.mid(z) + np.stack([np.cos(a) * R, np.sin(a) * R, 0 * z], -1)
    def mesh(s):
        z = s.L * np.array([0, .07, .20, .42, .66, .86, .965, 1.]); a = np.linspace(0, TAU, s.n + 1); par = np.stack(np.meshgrid(z, a, indexing="ij"), -1); P = s.surf(par, False).reshape(-1, 3); uv = np.stack([par[..., 1] * s.r * .95, par[..., 0]], -1).reshape(-1, 2); T = sheet(len(z), len(a)); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T[np.linalg.norm(f, axis=1) > 1e-13]; N = smooth_normals(P, T); par = par.reshape(-1, 2)
        if (N * (P - s.mid(par[:, 0]))).sum() < 0: T = T[:, ::-1]; N = -N
        return P, N, uv, T, par
    def paint(s, q, p, n):
        z, a = np.clip(q[..., 0], 0, s.L), q[..., 1]; v = z / s.L; w = np.stack([np.cos(a), np.sin(a), 0 * a], -1); face = np.clip(np.abs(n[..., 0] * .35 - n[..., 1] * .9), 0, 1); g, big = fbm(p, .0030, 1, 2), fbm(p, .014, 0, 3); frost = np.clip(sm(v + .30 * (big - .5) + .10 * (g - .5), .52, .05), 0, 1); ring = np.sin((z / (s.r * .62) + 1.6 * noise(p, s.r * 1.2, 1) + .5 * np.sin(a + s.ph[4])) * TAU)
        core = sm(np.abs(np.sin((a + s.ph[0] + 1.5 * (big - .5)) * 1.0)), .30, .0) * (.4 + .6 * big); k = np.clip(.30 + .35 * v + .55 * (big - .5) + .07 * ring, 0, 1)[..., None]; c = (DEEP * .35 + MID * .65) * (1 - k) + (MID * .35 + PALE * .65) * k; k = np.clip(.55 * core, 0, 1)[..., None]; c = c * (1 - k) + PALE * k; bub = sm(noise(p * [1, 1, .35], .0016, 2), .80, .90) * sm(v, .95, .4); c = c * (1 - .5 * bub[..., None]) + WHITE * .5 * bub[..., None]
        k = (.86 * frost * (.55 + .8 * g)).clip(0, .95)[..., None]; c = c * (1 - k) + WHITE * .84 * k; return dict(col=c, rough=np.clip(.15 + .55 * frost + .10 * (g - .5), .13, .9), metal=0 * v, emit=((.045 + .06 * (1 - frost)) * (.5 + .8 * big))[..., None] * LIGHT, bump=.0004 * frost * g)


class Lock:
    """a solid lock of white fur: flat, bent, its hairs drawn together to the tip; param = (0 root .. L tip, angle), +y = the side that is seen"""
    def __init__(s, L, w, seed, bend, side): s.L, s.w, s.seed, s.bend, s.side = L, w, seed, bend, side
    def mid(s, z): v = z / s.L; return np.stack([s.side * s.L * (v ** 2 * .10 + .03 * np.sin(5 * v)), -s.bend * s.L * v ** 2 * .22, z], -1)
    def hairs(s, z, a): v = z / s.L; q = np.stack([np.cos(a) * 1.0, np.sin(a) * 1.0, v * .35 + s.seed * .7], -1); return .5 * noise(q, .085, 0) + .3 * noise(q, .040, 1) + .2 * noise(q, .19, 2)
    def surf(s, q, fine=True):
        z, a = np.clip(q[..., 0], 0, s.L), q[..., 1]; v = z / s.L; f = np.interp(v, [0, .12, .38, .62, .84, .96, 1], [.62, .85, 1, .84, .50, .17, .03]); x, y = np.cos(a) * s.w * f, np.sin(a) * s.w * .42 * np.maximum(f, .12); k = 1 + (.20 * (s.hairs(z, a) - .5) + .09 * np.sin(a * 3 + s.seed + 2 * v) if fine else .09 * np.sin(a * 3 + s.seed + 2 * v)); return s.mid(z) + np.stack([x * k, y * k, 0 * z], -1)
    def mesh(s):
        z = s.L * np.array([.0, .30, .58, .82, .955, 1.]); a = np.linspace(0, TAU, 7); par = np.stack(np.meshgrid(z, a, indexing="ij"), -1); P = s.surf(par, False).reshape(-1, 3); uv = np.stack([par[..., 1] * s.w * .80, par[..., 0]], -1).reshape(-1, 2); T = sheet(len(z), len(a)); N = smooth_normals(P, T); par = par.reshape(-1, 2)
        if (N * (P - s.mid(par[:, 0]))).sum() < 0: T = T[:, ::-1]; N = -N
        return P, N, uv, T, par
    def paint(s, q, p, n):
        z, a = np.clip(q[..., 0], 0, s.L), q[..., 1]; v = z / s.L; h = s.hairs(z, a); q3 = np.stack([np.cos(a), np.sin(a), v * .2 + s.seed], -1); strand = noise(q3, .030, 3); k = np.clip(.15 + .75 * v + 1.3 * (h - .5) + .5 * (strand - .5), 0, 1)[..., None]; c = lin(.42, .45, .50) * (1 - k) + lin(.93, .945, .95) * k; gap_ = sm(h, .40, .24)[..., None] * .55; c = c * (1 - gap_) + lin(.27, .30, .35) * gap_; back_ = (.55 + .45 * sm(np.sin(a), -.6, .3)) * (.50 + .50 * sm(v, .0, .45)); c = c * back_[..., None]; ice = (sm(v + .4 * (strand - .5), .78, 1.0) * .45)[..., None]; c = c * (1 - ice) + (MID * .4 + PALE * .6) * ice
        return dict(col=c, rough=np.clip(.72 - .35 * ice[..., 0] + .15 * (h - .5), .3, .95), metal=0 * v, emit=np.zeros(p.shape))


HANG = {"I1": Icicle(.092, .0050, 61), "I2": Icicle(.070, .0045, 72), "I3": Icicle(.054, .0040, 83)}; FUR = {"L1": Lock(.105, .0160, 1, 1.0, 1), "L2": Lock(.090, .0140, 2, 1.25, -1), "L3": Lock(.075, .0150, 3, .8, .4)}


def tufts(M, p, C, o):
    """the collar's locks: (triangles' mask, root, tip) of each"""
    out = []; cand = (o[:, 0] > .75) & (o[:, 1] > .23) & (o[:, 1] < .43); num = np.bincount(p); full = np.bincount(p, cand)
    for i in np.nonzero((num == 20) & (full == 20))[0]:
        w = p == i; v = C[w].reshape(-1, 3); c = v.mean(0); E = np.linalg.eigh(np.cov((v - c).T))[1]; t = (v - c) @ E[:, 2]; a, b = v[t.argmin()], v[t.argmax()]; r = lambda q: np.hypot(q[0], q[1] - .05)
        if (r(a) > r(b)) if abs(a[2] - b[2]) < .02 else a[2] < b[2]: a, b = b, a
        out.append((i, a, b))
    return out


def locks(old, n, first, seed=4):
    """new locks where the long grey ones were, fewer and shorter, on the wearer's left (mirrored): [(root, direction, outwards, length, design)]"""
    c = sorted([(np.arctan2(a[0], -(a[1] - .05)), a, b) for _, a, b in old if a[0] > .003 and np.arctan2(a[0], -(a[1] - .05)) < 2.45], key=lambda x: x[0]); q = np.random.default_rng(seed); out = []; used = np.array([x[0] for x in c])
    A_, D_, len_ = np.array([x[1] for x in c]), np.array([unit(x[2] - x[1]) for x in c]), np.array([np.linalg.norm(x[2] - x[1]) for x in c]); cyl = np.stack([np.hypot(A_[:, 0], A_[:, 1] - .05), A_[:, 2]], 1)
    for i in range(n):                                               # combed: they follow the mean of the old ones round about, each a little of its own
        g = first + (2.42 - first) * (i + .5 + q.uniform(-.25, .25)) / n; w = np.exp(-((used - g) / .16) ** 2) + 1e-9; w /= w.sum(); rr, zz = w @ cyl; o_ = unit(np.array([np.sin(g), -np.cos(g), .35])); tn = np.array([np.cos(g), np.sin(g), 0]); rad = np.array([np.sin(g), -np.cos(g), 0]); a = np.array([0, .05, 0]) + rad * rr + [0, 0, zz]; d = w @ D_; d = unit(d - tn * (d @ tn)); d = unit(d + tn * (.10 + q.normal() * .16) + np.array([0, 0, -.12]) + o_ * q.uniform(.02, .12)); L = np.clip((w @ len_) * q.uniform(.58, .78), .066, .104) * (1 if i % 2 else .86); out.append((a + o_ * (.006 if i % 2 else .001), d, o_, L, "L%d" % (1 + i % 3)))
    return out


def icicles(low):
    """thin ice at the ends of every second or third of the lower locks, where the thaw ran down and froze: [(root, direction, length, design, turn)]"""
    q = np.random.default_rng(12); out = []
    for i, (b, d, o_, L, k) in enumerate(low):
        a = np.arctan2(b[0], -(b[1] - .05))
        if a > 1.95 or i % 5 in (1, 3) or a < .3: continue
        big = [1, 3, 2][i % 3]; s = FUR[k]; g = L / s.L; e2 = unit(o_ - d * (o_ @ d)); X = np.stack([np.cross(e2, d), e2, d]); p0, p1 = (s.mid(np.array(s.L * v)) * g @ X + b for v in (.66, .90)); d_ = unit(unit(p1 - p0) + np.array([0, 0, -.55]) + o_ * .10); out.append((p0, d_, [0, .092, .070, .054][big] * q.uniform(.85, 1.2), "I%d" % big, q.uniform(0, TAU)))
    return out


def build(im, dens):
    """dens: pixels a metre -> the new mesh, or None when it does not fit"""
    D = {k: d.mesh() for k, d in DESIGN.items()}; D["root"] = mound_mesh(); D |= {k: h.mesh() for k, h in (HANG | FUR).items()}; big = {"A": 1, "B": 1, "C": 1, "D": 1.12, "E": 1.12, "F": 1.12, "root": .72, "I1": 1.2, "I2": 1.2, "I3": 1.2, "L1": 1.15, "L2": 1.15, "L3": 1.15}; size = {k: np.ceil(np.ptp(v[2], axis=0) * dens * big[k]).astype(int) for k, v in D.items()}; R = rearrange(z, stay, list(size.values()))
    if R is None: return None
    step, at, moves = R; im = move(im, moves)
    touched = np.zeros((SIZE, SIZE), bool); m = Mesh()
    for (k, (P, N, uv, T, par)), (x, y, turn) in zip(list(D.items()), at):
        w, h = size[k]; q = (uv - uv.min(0)) / np.ptp(uv, axis=0); q = np.stack([1 - q[:, 1], q[:, 0]], -1) * [h, w] if turn else q * [w, h]; U = (np.array([x, y]) + q) / SIZE; D[k] = (P, N, U, T)
        s = DESIGN.get(k) or (HANG | FUR).get(k); bake(im, touched, P, N, U, T, par, s.surf if s else mound, s.paint if s else mound_paint)
    for t, a, o, u, f, L, k, tw in ROWS:
        s = DESIGN[k]; P, N, U, T = D[k]; d = unit(D1 * o * .75 + np.array([0, 0, 1.]) * u + np.array([0, -1., 0]) * f * .8 + np.array([.12, 0, 0])); e1 = unit(np.cross(d, [0, 1., 0])); e2 = np.cross(d, e1); c_, s_ = np.cos(tw), np.sin(tw); X = np.stack([e1 * c_ + e2 * s_, e2 * c_ - e1 * s_, d]); b = on_sh(np.array(t), np.array(a), plate_r(t) - .012 if k != "F" else plate_r(t) + .031 * max(0, 1 - ((t - TC) / TW) ** 2 - ((a - AC) / AW) ** 2) ** .5 - .003); g = L / s.L; m.both(P * g @ X + b, N @ X, U, T, w_of(b + d * L * .35))
    for b, d, out, L, k in LOCKS: P, N, U, T = D[k]; e2 = unit(out - d * (out @ d)); e1 = np.cross(e2, d); X = np.stack([e1, e2, d]); m.both(P * (L / FUR[k].L) @ X + b, N @ X, U, T, near_w(b))
    for b, d, L, k, tw in ICE:
        P, N, U, T = D[k]; e1 = unit(np.cross(d, [0, 1., .01])); e2 = np.cross(d, e1); c_, s_ = np.cos(tw), np.sin(tw); X = np.stack([e1 * c_ + e2 * s_, e2 * c_ - e1 * s_, d]); m.both(P * (L / HANG[k].L) @ X + b, N @ X, U, T, near_w(b))
    P, N, U, T = D["root"]; m.both(P, N, U, T, [w_of(x) for x in P]); return m, im, step


def mean_w(M, w):
    a = {}; v = np.unique(M["T"][w])
    for j, x in zip(M["J"][v].ravel(), M["W"][v].ravel()): a[M["names"][j]] = a.get(M["names"][j], 0) + float(x) / len(v)
    return {k: x for k, x in a.items() if x > .004}


if __name__ == "__main__":
    M, J, B = read(os.path.join(SRC, "glb", "chest_rigged.glb")); z = np.load(os.path.join(SRC, "work", "chest_fine.npz")); o = z["old"].mean(1); C = back(M["P"][M["T"]].mean(1)); ice = (o[:, 0] > .45) & (o[:, 0] < .75) & (o[:, 1] > .01) & (o[:, 1] < .61); p = parts(M["P"], M["T"]); far = np.abs(C[:, 0]) > .2; gone = np.isin(p, np.unique(p[ice & far])) ; assert (ice[gone]).all(); print("N gone", gone.sum(), "triangles")
    C3 = back(M["P"][M["T"]]); L_ = tufts(M, p, C3, o); rub = lambda i: np.linalg.norm(C3[p == i].reshape(-1, 3) * [np.sign(C3[p == i][..., 0].mean()), 1, 1] - [.14, .07, 1.57], axis=1).min() < .012; drop = {t[0] for t in L_ if (t[2][2] < 1.494 and not (abs(np.arctan2(t[1][0], -(t[1][1] - .05))) > 2.30 and t[2][2] > 1.425)) or rub(t[0])}; out_ = [t for t in L_ if t[0] in drop]; left = [t for t in L_ if t[0] not in drop];     # rub: the locks the helmet touched when the wearer looks up
    fur = np.isin(p, [t[0] for t in L_]); gone |= np.isin(p, [t[0] for t in out_]); print("N locks", len(L_), "out", len(out_)); LOW = locks([t for t in out_ if t[2][2] < 1.455], 48, .10); LOCKS = LOW + locks([t for t in out_ if 1.455 <= t[2][2] < 1.494], 50, .02, 5); ICE = icicles(LOW); print("N a side: icicles", len(ICE), "new locks", len(LOCKS)); roots = np.array([t[1] for t in L_]); lw = [mean_w(M, p == t[0]) for t in L_]
    near_w = lambda b: lw[int(np.linalg.norm(roots - b, axis=1).argmin())]
    stay = np.ones(len(z["old"]), bool); stay[:len(gone)] = ~gone; d = 1500.; old = load_tex(os.path.join(SRC, "tex_src", "chest"))
    while (R := build(old, d)) is None: d *= .94; print("N tries %.0f" % d, flush=True)
    m, im, step = R; print("N %.2f mm a pixel" % (1000 / d)); solid = ~z["cloth"][stay]; uv = z["new"][stay] + step[:, None] / SIZE; M["U_raw"], M["T"] = moved(M, gone, step[solid])
    # rime on the steel round the root
    who, bc = raster(uv.astype(np.float64), SIZE); on = who >= 0; pos = np.zeros((SIZE, SIZE, 3), np.float32); pos[on] = (z["P"][stay][who[on]] * bc[on][..., None]).sum(1); a = np.abs(pos) * [1, 0, 0] + pos * [0, 1, 1]; r = a - A0; t = r @ D1; an = np.arctan2(r @ FW, r @ UP0); rad = np.linalg.norm(r - t[..., None] * D1, axis=-1); near = on & (np.abs(pos[..., 0]) > .15) & (rad > plate_r(t) - .012) & (rad < .24) & (t < .2) & (t > -.13)
    e = np.hypot((t - TC) / TW, (an - AC) / AW); g = noise(a, .0035, 1); feather = fbm(a, .022, 0, 3); f = near * np.clip(sm(e + .9 * (feather - .5), 1.55, .80) * (.55 + .8 * (g - .25)), 0, .93); from scipy.spatial import cKDTree; steel = ((o[:, 0] < .45) & (o[:, 1] < .61))[stay]; low = [t for t in out_ if t[2][2] < 1.47]; line = np.concatenate([t[1] + (t[2] - t[1]) * np.linspace(.15, 1, 12)[:, None] for t in low]); sp = np.zeros((SIZE, SIZE), bool); sp[on] = steel[who[on]]; ys, xs = np.nonzero(sp); dd = np.full((SIZE, SIZE), 9.); dd[ys, xs] = cKDTree(line).query(pos[ys, xs], distance_upper_bound=.09, workers=4)[0].clip(0, 9)
    f = np.maximum(f, sp * np.clip(sm(dd + .040 * (feather - .5), .046, .012) * (.62 + .7 * (g - .2)), 0, .90)); f = nd.gaussian_filter(f, .5).astype(np.float32);      # hoar frost where the long locks lay: their shadow was in the picture
    f[~on] = 0; k = f[..., None]; c = im["base_color"] ** 2.2; im["base_color"] = (c * (1 - k) + WHITE * (.66 + .3 * g)[..., None] * k) ** (1 / 2.2); im["roughness"] = im["roughness"] * (1 - k) + .66 * k; im["metallic"] = im["metallic"] * (1 - k); im["emissive"] = im["emissive"] * (1 - k)
    h = nd.gaussian_filter(f * (.5 + g), .8) * .0016; mm = .00165; nn = im["normal"] * 2 - 1; on_ = (f > .01)[..., None]; nn = np.where(on_, unit(nn - np.stack([np.gradient(h, axis=1) / mm, np.gradient(h, axis=0) / mm, 0 * h], -1)), nn); im["normal"] = np.where(on_, nn * .5 + .5, im["normal"])
    O = m.into(M, gone); os.makedirs(os.path.join(ME, "glb"), exist_ok=True); write(os.path.join(ME, "glb", "chest_rigged.glb"), O, J, B); save_tex(os.path.join(ME, "tex_src", "chest"), im); print("N points %d -> %d, triangles %d -> %d; box of the new parts %s %s" % (len(M["P"]), len(O["P"]), len(M["T"]), len(O["T"]), np.concatenate(m.P).min(0).round(3), np.concatenate(m.P).max(0).round(3)), "inner edge %.3f" % np.abs(np.concatenate(m.P)[:, 0]).min())
