"""Shapes of the Lady of the Unlit Hour, second half: the calm face, wound cloth, twisted cord, candles, the pleated gown, bell sleeves."""
from shapes import *  # noqa
import kit3 as k3
smooth01 = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
gs = lambda x, c, s: np.exp(-((np.asarray(x, float) - c) / s) ** 2)


def resample(P, step):
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(int(L[-1] / step) + 1, 4); q = L01(0, L[-1], n); return np.stack([np.interp(q, L, P[:, i]) for i in range(3)], -1), q


def cord(P, r, place=None, pitch=5.2, sides=4, strands=2, per=6):
    """a twisted cord along P, r = its half width: real strands laid round each other. pitch = the length of one turn in half widths"""
    turn = r * pitch; Q, L = resample(P, turn / per); T = unit(np.gradient(Q, axis=0)); e = unit(np.cross(T[0], (.13, .21, 1.) if abs(T[0][2]) < .9 else (1., .2, .1))); E1 = []
    for t in T: e = unit(e - t * e.dot(t)); E1.append(e)
    E1 = np.array(E1); E2 = np.cross(T, E1)
    for i in range(strands): ph = L / turn * TAU + TAU * i / strands; C = Q + (E1 * np.cos(ph)[:, None] + E2 * np.sin(ph)[:, None]) * r * .50; k3.K.tube(C, r * .60, place or S.p.S1, "cord", sides, 9)


def edge_rim(G, n, r, place=None, sides=6): tube(hoop(G) + np.concatenate([n[0], n[1:, -1], n[-1, ::-1][1:], n[::-1, 0][1:]]) * .0004, r, place or S.p.S1, "rim", sides, 8)


# ---------------------------------------------------------------- the face
EYE = (.0325, 1.7640)                                               # the middle of an eye
FW = ([1.626, 1.631, 1.640, 1.655, 1.680, 1.710, 1.740, 1.770, 1.800, 1.830, 1.852], [.0085, .0155, .0232, .0320, .0452, .0588, .0686, .0728, .0726, .0690, .0600])
fw = lambda z: pch(z, *FW)


def lash(x):
    """the line where the lid meets the cheek: a calm bow, its outer corner a little higher"""
    d = (np.abs(x) - EYE[0]) / .0175; return EYE[1] - .0052 + .0050 * d ** 2 + .0014 * d


def face_y(x, z):
    """how far the mask stands out to the front (metres) at x across, z high"""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); ax = np.abs(x); w = 1 - np.minimum(ax / .1020, .985) ** 2.35 - np.minimum(np.abs(z - 1.748) / .205, .985) ** 2.7; y = .151 * np.sqrt(np.clip(w, .02, 1)); y = y - .010 * smooth01(z, 1.690, 1.630)
    bz = 1.7885 + .0060 * np.sin(np.clip((ax - .008) / .050, 0, 1) * pi * .80) - .0045 * smooth01(ax, .040, .062); y += .0046 * gs(z, bz + .0030, .0062) * smooth01(ax, .003, .012) * smooth01(ax, .066, .040) + .0034 * gs(z, bz + .0004, .0019) * smooth01(ax, .007, .014) * smooth01(ax, .058, .044)                                                    # the brow
    y -= .0135 * gs(ax, .0300, .0205) * gs(z, 1.7665, .0145) + .0040 * gs(ax, .0130, .0070) * gs(z, 1.7700, .0100)                               # the sockets
    d = ((ax - EYE[0]) / .0195) ** 2 + ((z - EYE[1] - .0008) / .0125) ** 2; y += .0105 * np.clip(1 - d, 0, 1) ** .62                              # the closed lid over the ball
    q = np.clip(1 - ((ax - EYE[0]) / .0180) ** 2, 0, 1) ** .5; y -= .0030 * gs(z, lash(x) - .0010, .0013) * q; y += .0012 * gs(z, lash(x) + .0018, .0016) * q; y -= .0014 * gs(z, 1.7765 + .10 * (.0325 - ax) * (ax > .0325), .0013) * q      # the slit, the lashes' edge, the fold above
    h = np.interp(z, [1.7085, 1.7125, 1.7165, 1.7210, 1.7290, 1.7450, 1.7650, 1.7820, 1.8000], [0, .0085, .0175, .0212, .0196, .0142, .0092, .0062, .0]); sx = np.interp(z, [1.710, 1.720, 1.735, 1.765, 1.790], [.0074, .0072, .0056, .0056, .0095]); y += h * np.exp(-(ax / sx) ** 2 * .9)       # the nose
    y += .0062 * gs(ax, .0094, .0042) * gs(z, 1.7180, .0050) - .0020 * gs(ax, .0142, .0030) * gs(z, 1.7170, .0070) - .0030 * gs(ax, .0060, .0032) * gs(z, 1.7105, .0022)
    y += .0065 * gs(ax, 0, .0300) * gs(z, 1.6860, .0200); y -= .0016 * gs(ax, 0, .0028) * gs(z, 1.7010, .0060) * 1.                               # the round of the mouth, the groove under the nose
    up = 1.6868; m = np.clip(1 - (ax / .0205) ** 2, 0, 1) ** .7; top = up + .0062 + .0016 * gs(ax, .0050, .0030) - .0012 * gs(ax, 0, .0022) - .0052 * (ax / .0205) ** 2; mid = (up + top) / 2; y += .0060 * m * gs(z, mid, .0036); y += .0074 * np.clip(1 - (ax / .0165) ** 2, 0, 1) ** .7 * gs(z, up - .0050, .0040); y -= .0032 * m ** .5 * gs(z, up + .0006 * np.cos(ax * 280) - 6. * ax ** 2 * 0, .0012); y -= .0010 * gs(ax, .0215, .0030) * gs(z, up - .0010, .0035)
    y -= .0036 * gs(ax, 0, .0160) * gs(z, 1.6705, .0045); y += .0062 * gs(ax, 0, .0125) * gs(z, 1.6535, .0100)                                       # under the lip, the chin
    y += .0055 * gs(ax, .0470, .0170) * gs(z, 1.7370, .0150) - .0045 * gs(ax, .0480, .0160) * gs(z, 1.6980, .0200); return y                      # cheekbones, the hollow under them


def mask(place, slit, back=None):
    """porcelain: a face of real thickness, turned edge"""
    u = np.r_[0, .055, .12, .19, .25, .30, .345, .39, .425, .455, .48, .505, .535, .57, .615, .66, .705, .75, .80, .86, .93, 1]; s = np.r_[-u[::-1], u[1:]]; z = np.unique(np.r_[np.arange(1.626, 1.644, .0040), np.arange(1.644, 1.674, .0036), np.arange(1.674, 1.700, .0019), np.arange(1.700, 1.728, .0025), np.arange(1.728, 1.752, .0040), np.arange(1.752, 1.762, .00125), np.arange(1.762, 1.782, .0020), np.arange(1.782, 1.800, .0036), np.linspace(1.801, 1.852, 10)])[::-1]
    W = fw(z)[:, None]; X = s[None] * W; Z = np.broadcast_to(z[:, None], X.shape); y = face_y(X, Z); e = np.maximum(np.abs(s[None]), 0) ** 14; P = np.stack([X, -y + .004 * e, Z], -1); du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); n = unit(np.cross(du, dv)); n = n * np.sign((n * -Y_).sum(-1, keepdims=True)); uv = np.stack([.5 + X / .165, (Z - 1.622) / .250], -1)
    face(P, np.stack(put(place, uv[..., 0], uv[..., 1]), -1), n, "mask"); j = np.unique(np.r_[np.arange(0, len(s), 4), len(s) - 1]); i = np.unique(np.r_[np.arange(0, len(z), 6), len(z) - 1]); Q = P[np.ix_(i, j)] * [1.075, 1, 1] + [0, .0125, 0]; face(Q, np.stack(put(back or place, uv[np.ix_(i, j)][..., 0], uv[np.ix_(i, j)][..., 1]), -1), np.broadcast_to(Y_, Q.shape), "maskback")
    e_ = hoop(P); r = hoop(np.stack([P[..., 0] * .97, P[..., 1] + .0065, P[..., 2]], -1)); G = np.stack([e_, r]); face(G, np.stack(put(place, np.broadcast_to(L01(.02, .98, len(e_)), G.shape[:2]), np.array([[.03], [.01]]) + 0 * G[..., 0]), -1), unit(G - G.mean((0, 1)) + 1e-9), "maskedge")
    for sd in (1, -1):                                              # narrow light under the closed lids
        t = L01(0, 1, 17); x = sd * (EYE[0] + .0172 * (2 * t - 1)); zc = lash(x) - .0004; h_ = .0025 * np.sin(pi * np.clip(t, .015, .985)) ** .6; O = np.stack([np.stack([x, -face_y(x, zc) - .0010 - .0006 * (1 - e * e), zc + e * h_ - .0004], -1) for e in (1, 0, -1)]); face(O, sq(3, 17, slit), np.broadcast_to(-Y_, O.shape), "eye")
        q = lash(x) + .0014 + .0004; tube(np.stack([x, -face_y(x, q) - .0004, q], -1), .0011 * ip(t, [0, .2, .8, 1], [.5, 1, 1, .8]), S.p.S2, "lashes", 5, 8)
    return P


# ---------------------------------------------------------------- the hennin
def wound_cone(C, rx, ry, place, cordplace, turns=6.0, shrink=1.35, over=.22, lap=.0085, r_cord=.0033, per=44, a0=0.):
    """a tall cap of cloth wound round and round, each turn over the one above it, a cord along every lower edge. C = its axis (n, 3) from the brim to the tip; rx, ry = half widths along it"""
    k = L01(0, 1, len(C)); T = unit(np.gradient(C, axis=0)); ax = lambda q: np.stack([np.interp(q, k, C[:, i]) for i in range(3)], -1); tx = lambda q: unit(np.stack([np.interp(q, k, T[:, i]) for i in range(3)], -1)); Q = lambda u: 1 - np.clip(1 - u / turns, 0, 1) ** shrink
    def at_(u, o):
        q = np.clip(Q(np.clip(u, 0, turns)), 0, 1); c, t = ax(q), tx(q); e2 = unit(np.cross(t, np.broadcast_to(X_, t.shape))); a = a0 + u * TAU; R1, R2 = np.interp(q, k, rx) + o, np.interp(q, k, ry) + o; d = X_ * np.sin(a)[..., None] * R1[..., None] - e2 * np.cos(a)[..., None] * R2[..., None] * np.sign((e2 * Y_).sum(-1, keepdims=True)); return c + d
    m = int(turns * per); U = L01(0, turns, m)[None]; w = np.array([0, .06, .22, .45, .72, 1.])[:, None]; q0 = Q(np.clip(U, 0, turns)); size_ = np.clip(1 - q0, .12, 1) ** .7
    A = U * TAU; wr = .0034 * (1 - np.abs(np.sin(A * 4. + 2.2 * w))) ** 2 + .0016 * (1 - np.abs(np.sin(A * 7. - 3.0 * w + 1.))) ** 2 - .0010; fall = lap * (1 - w) ** 1.2 + .0050 * np.sin(np.clip(w, 0, 1) * pi) * size_; O = (fall + wr * size_ * np.sin(pi * np.clip(w * .8 + .1, 0, 1))); u_ = U + w * (1 + over); P = np.zeros((6, m, 3))
    base = np.stack([at_(U[0], 0 * U[0]) * (1 - x) + at_(np.minimum(U[0] + 1 + over, turns), 0 * U[0]) * x if False else at_level(at_, U[0], x * (1 + over), turns, a0) for x in w[:, 0]]); cen = ax(np.clip(Q(np.clip(u_, 0, turns)), 0, 1)); n = unit(base - cen); P = base + n * O[..., None]
    n2 = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); n2 = unit(n2) * np.sign((n2 * n).sum(-1, keepdims=True)); v = 1 - np.interp(Q(np.clip(u_, 0, turns)), [0, 1], [.02, .98]); uu = np.mod(np.broadcast_to(U, v.shape), 2); uu = np.where(uu < 1, uu, 2 - uu)
    slab(P, .0032, place, "wound", np.stack([.02 + .96 * uu, v], -1), n); cord(P[0] + n[0] * .0012, r_cord, cordplace); return P, n


def at_level(at_, U, dw, turns, a0):
    """the cone's surface over the angle of U, but dw turns higher up"""
    # the angle of at_ runs with u: a whole turn keeps it, a part of a turn has to be taken back
    lo, hi = at_(U, 0 * U), at_(np.minimum(U + 1, turns), 0 * U); hi2 = at_(np.minimum(U + 2, turns), 0 * U); return lo * (1 - dw) + hi * dw if dw <= 1 else hi * (2 - dw) + hi2 * (dw - 1)


# ---------------------------------------------------------------- candles
def candle(c, h, r=.0105, seed=0, lean=(0, 0), pan=.030):
    """a drip pan, a candle burnt down unevenly, wax that has run over, a cold flame"""
    q = np.random.default_rng(seed); p = S.p; c = np.asarray(c, float); lathe([(.0088, -.024), (.0098, -.014), (.0055, -.008), (.0100, -.004), (pan * .80, .0005), (pan, .0065), (pan * .97, .0085), (pan * .78, .0040), (r * 1.25, .0030), (r * 1.25, .0105), (r * .9, .0110)], p.M2, c, Z_, 22)      # dull iron: silver there was lit white by its own flame
    a = L01(0, TAU, 17); z = np.array([.004, .10, .35, .62, .84, .95, 1.0, 1.0, .985]); tilt = q.uniform(0, TAU); rows = []
    for i, k in enumerate(z):
        run = 1 + .10 * np.sin(a * 3 + seed) * k + .07 * np.sin(a * 5 + 2 * seed) * (1 - k); R = r * run * (1.10, 1.0, .98, .97, 1.0, 1.06, 1.0, .72, .20)[i]; top = h * .085 * np.cos(a - tilt) * smooth01(k, .55, 1.) * (i < 8); R = np.r_[R[:-1], R[0]]; rows.append(c + np.stack([R * np.sin(a) + lean[0] * k * h, -R * np.cos(a) + lean[1] * k * h, .003 + h * k + top - .004 * (i == 8)], -1))
    G = np.stack(rows); grid(G, np.stack(put(p.WAX, np.broadcast_to(.03 + .94 * a / TAU, G.shape[:2]), np.broadcast_to(np.array([.02, .10, .35, .6, .82, .9, .94, .97, .99])[:, None], G.shape[:2])), -1), "wax")
    for i in range(4):                                              # runs of wax, each ends in a drop, one hangs over the pan
        b = tilt + (i - 1.4) * 1.25 + q.uniform(-.3, .3); L = h * q.uniform(.35, .85); s = L01(0, 1, 9); zt = h * (1 + .06 * math.cos(b - tilt)); C = np.stack([np.full(9, r * 1.02) * np.sin(b), -np.full(9, r * 1.02) * np.cos(b), zt - L * s], -1) + np.stack([lean[0] * (zt - L * s), lean[1] * (zt - L * s), 0 * s], -1); tube(c + C, r * np.array([.10, .22, .20, .17, .16, .17, .22, .30, .06]), p.WAX, "drip", 5, 9)
    t = c + np.array([lean[0] * h, lean[1] * h, h * .985]); tube(np.stack([t, t + [0, 0, .006], t + [.0012, 0, .011]]), .0011, p.S2, "wick", 4, 6)
    s = L01(0, 1, 11); f = np.stack([.0035 * np.sin(s * 3.0 + seed) * s, .0025 * np.sin(s * 2.6 + 2 * seed) * s, .006 + .060 * s], -1); pipe(t + f, r * np.array([.12, .46, .66, .72, .66, .55, .42, .30, .19, .10, .01]) * 1.12, p.S5, "flame", 5, 10)


# ---------------------------------------------------------------- the gown, one sheet of cloth
GZ = [.05, .11, .35, .60, .80, .92, 1.00, 1.045, 1.075]
GW = [.440, .424, .366, .328, .290, .254, .222, .197, .186]           # half width of the cloth's valleys, front depth, back depth: clear of the game's body shapes
GF = [.320, .306, .250, .212, .192, .178, .166, .156, .150]
GB = [.335, .325, .285, .258, .238, .226, .212, .196, .186]
PLEATS = 24; PER = (0., .20, .42, .60, .80)                          # points in one pleat
PROF = (0., .42, .96, 1.0, .46)                                      # a soft roll that leans to one side


OPEN = (.27, .50)


def outside_gown(G, o):
    """points of a girdle pushed out to lie at least o metres outside the gown's smooth shape at their height"""
    G = np.array(G, float); x, y = G[:, 0], G[:, 1] - .024; r = np.hypot(x, y); a, f, b = (np.interp(G[:, 2], GZ[::-1] if GZ[0] > GZ[-1] else GZ, np.array(w)[::-1] if GZ[0] > GZ[-1] else w) for w in (GW, GF, GB)); d = np.where(y < 0, f, b); R = ((np.abs(y) / r / d) ** 2.15 + (np.abs(x) / r / a) ** 2.15) ** (-1 / 2.15) + o; k = np.maximum(R, r) / r; G[:, 0] = x * k; G[:, 1] = .024 + y * k; return G


def gown(rows=16, seed=5):
    """one sheet from the slit in front round the back to the slit again; the pleats are pressed narrow at the waist and open towards the hem -> points, uv, normals, freedom"""
    g = np.random.default_rng(seed); x = np.r_[np.ravel([[i + q for q in PER] for i in range(PLEATS)]), PLEATS]; h = np.r_[np.tile(PROF, PLEATS), 0.]; amp = np.interp(x, np.arange(PLEATS + 1), g.uniform(.72, 1.32, PLEATS + 1)); wide = np.cumsum(np.r_[0, g.uniform(.78, 1.24, PLEATS)]); s = np.interp(x, np.arange(PLEATS + 1), wide / wide[-1]) * 2 - 1
    s = (s - s[::-1]) / 2; h = np.where(s > 0, h[::-1], h); amp = (amp + amp[::-1]) / 2; mid = len(s) // 2; h[mid] = 1.                                                                    # both sides alike, so that one picture serves both
    k = np.r_[0, .028, .075, L01(.14, 1, rows - 4), 1.]; P, N_ = np.zeros((rows, len(s), 3)), np.zeros((rows, len(s), 3))
    for i, q in enumerate(k):
        op = OPEN[0] + OPEN[1] * smooth01(q, .0, .75); th = pi + s * (pi - op); front = np.cos(th); hem = .130 + .075 * np.clip(front, 0, 1) ** 1.5 + .075 * gs(np.abs(s), 1., .10); z = 1.078 - (1.078 - hem) * q; a, f, b = (np.interp(z, GZ, w) for w in (GW, GF, GB)); d = np.where(front > 0, f, b); c, sn = np.abs(np.cos(th)), np.abs(np.sin(th)); r = ((c / d) ** 2.15 + (sn / a) ** 2.15) ** (-1 / 2.15)
        A = np.interp(q, [0, .03, .2, .5, 1], [.0030, .0055, .0165, .0290, .0400]) * amp * (1 - .55 * smooth01(1 - np.abs(s), .55, .85)); r = r + A * h + .008 * q * np.sin(s * 9 + 2.); P[i] = np.stack([r * np.sin(th), .024 - r * np.cos(th), z], -1); N_[i] = np.stack([np.sin(th), -np.cos(th), 0 * th], -1)
    i_ = unit(N_[-1]) * [1, 1, 0]; P[-1] = P[-2] - i_ * .0085 - Z_ * .0085; kv = k.copy(); kv[-1] = 1.013                                # the hem turned in and down, so that it looks thick; turned in and up it flips outwards in the cloth
    uv = np.stack(np.broadcast_arrays(.02 + .48 * (1 + s)[None], (.985 - .955 * kv)[:, None]), -1); free = np.broadcast_to(1 - .62 * smooth01(1 - np.abs(s), .55, .85)[None], P.shape[:2]); return P, uv, N_, free
