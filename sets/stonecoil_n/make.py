"""python stonecoil_n/make.py : the ammonites on the Stonecoil's shoulders anew (no Blender). Out of the finished chest (stonecoil_f) come the two shells, their light and their rims; in come two that are coiled round an axis
which looks outwards and forwards, so that the spiral is seen from the front: ribs that fork towards the back of the whorl, knobs where they begin, a deep seam with the light in it, polished stone flaked off over
mother-of-pearl. The surface is a formula of (turns, way round the whorl): mesh and picture are both read off it. -> glb/chest_rigged.glb, tex_src/chest"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "glacierheart_n")); os.environ.setdefault("NUMBA_NUM_THREADS", "4")
from swap import *  # noqa
SRC = os.path.join(ME, "src"); TAU = 2 * np.pi; lin = lambda *c: np.array(c, float) ** 2.2; LIGHT = np.array([.20, 1.30, .80])
CREAM, STONE, BROWN, MATRIX = lin(.90, .79, .57), lin(.70, .55, .36), lin(.34, .225, .13), lin(.19, .14, .095); PEARL = np.array([lin(.10, .42, .36), lin(.16, .62, .42), lin(.62, .74, .36), lin(.88, .66, .30), lin(.76, .32, .24)]); GOLD = lin(.80, .60, .28)
def plate_r(t): x = np.linspace(0, 1, 60); return np.interp(t, -.090 + .220 * x, (.092 + .068 * np.sin(x * np.pi / 2) ** .8) * 1.03)


R, W, DEEP, BULGE, TURNS, RIBS = .172, 2.15, .80, .16, 3.25, 21; a_ = (W - 1) / (W + 1)
NRM = unit(np.array([.74, -.66, .20])); UP_ = unit(np.array([0, 0, 1.]) - NRM * NRM[2]); SIDE = np.cross(UP_, NRM); SIDE = SIDE * np.sign(SIDE[0]); C0 = on_sh(np.array(.052), np.array(.10), plate_r(.052)) + np.array([.022, .000, .050])      # SIDE: level, away from the head: there the mouth is, and it looks down
rc = lambda t: R / (1 + a_) * W ** -t; hh = lambda t: rc(t) * a_ * 1.14; ww = lambda t: rc(t) * DEEP * .5 * 1.04; up = lambda t: BULGE * R * (1 - W ** -np.maximum(t, 0)); PH = -.13; O = lambda t: SIDE * np.cos((t + PH) * TAU)[..., None] + UP_ * np.sin((t + PH) * TAU)[..., None]


def ribs(t, q):
    """height of the relief in parts of the whorl's height; the crest 0..1"""
    b = np.abs(q); ph = RIBS * t + .42 * np.sin(b * 1.35) - .30 * sm(b, .9, 0) ; w = np.modf(ph + 100)[0]; crest = lambda w_, k: np.exp(-(np.minimum(w_, 1 - w_) / k) ** 2); fork = sm(b, 1.30, .75); one = crest(w, .20 - .05 * fork); two = crest(np.mod(w + .5, 1), .15) * fork; c = np.maximum(one, two); flank = sm(b, 2.55, 2.0); knob = crest(w, .19) * np.exp(-((b - 1.62) / .20) ** 2)
    return (.150 * c * (.75 + .25 * sm(b, .15, .5)) + .100 * knob) * flank, c * flank
def crack(p): n = np.abs(fbm(p, .062, 1, 3) - .5); return sm(n, .0085, .003) * sm(noise(p, .055, 2), .42, .58)
def flake(p): n = fbm(p, .047, 0, 4); return sm(n, .575, .590), sm(n, .555, .570)
def whorl(q, fine=True):
    t, b = q[..., 0], q[..., 1]; rel, c = ribs(t, b); g = 1 + rel - .06; h, w = hh(t), ww(t); s = lambda k: O(t) * (rc(t) + h * np.cos(b) * k)[..., None] + NRM * (up(t) + w * np.sin(b) * k)[..., None] + C0; p = s(g)
    if not fine: return p
    f1, f2 = flake(p); d = -.0007 * f1 - .0006 * f2 - .0009 * crack(p) + .0011 * (fbm(p, .016, 3, 2) - .5) + .00035 * np.sin(RIBS * t * TAU * 5 + 2 * noise(p, .03)) * c; return s(g + d / h)
def gap(t, b):
    """how far this point stands from the whorl outside and the one inside, in metres; below 0: within it"""
    r = rc(t) + hh(t) * np.cos(b); y = up(t) + ww(t) * np.sin(b); g = np.full(t.shape, 9.)
    for k in (-1, 1): u = t + k; m = u >= 0; g = np.where(m, np.minimum(g, (np.hypot((r - rc(u)) / hh(u), (y - up(u)) / ww(u)) - 1) * np.minimum(hh(u), ww(u))), g)
    return g
def over_plate(p): r = p - A0; t = r @ D1; return np.linalg.norm(r - t[..., None] * D1, axis=-1) - plate_r(np.clip(t, -.09, .13))
def shell_paint(q, p, n):
    t, b = q[..., 0], q[..., 1]; rel, c = ribs(t, b); f1, f2 = flake(p); k_ = crack(p); g = gap(t, b); size = W ** -np.maximum(t, 0); fine, big, mid = fbm(p, .006, 1, 3), fbm(p, .07, 2, 2), fbm(p, .020, 3, 3); hollow = np.clip(1 - c, 0, 1) * sm(np.abs(b), 2.7, 2.2)
    k = np.clip(.62 + 1.5 * (mid - .5) + .5 * (big - .5) + .25 * (c - .5), 0, 1)[..., None]; s = STONE * (1 - k) + CREAM * k; vein = sm(np.abs(fbm(p, .030, 2, 3) - .5), .018, .004) * sm(noise(p, .04, 0), .45, .6); s = s * (1 - .30 * vein)[..., None]; k = np.clip(hollow ** 1.3 * .84 + .25 * (fine - .5), 0, .85)[..., None]; s = s * (1 - k) + BROWN * k
    band = np.clip(.5 + 1.5 * (fbm(p, .030, 0, 2) - .5) + .24 * np.sin(RIBS * t * TAU * .5 + 5 * mid) + .22 * n @ np.array([.4, .2, .9]) - .06, 0, .999) * 4; i = band.astype(int); u = (band - i)[..., None]; u = u * u * (3 - 2 * u); pearl = PEARL[i] * (1 - u) + PEARL[np.minimum(i + 1, 4)] * u
    sut = np.abs(np.mod(t * 15 + .20 * np.sin(b * 6) + .11 * np.sin(b * 17 + 1) + .06 * np.sin(b * 41) + .5, 1) - .5); sut = sm(sut, .055, .02); pearl = pearl * (1 - .72 * sut)[..., None] * (.80 + .4 * c)[..., None]; rim = np.clip(f2 - f1, 0, 1); m = np.maximum(f1, k_ * .9)[..., None]; col = s * (1 - .45 * rim)[..., None] * (1 - m) + pearl * m
    ao = (.42 + .58 * sm(g, -.001, .016 * size ** .5)) * (.60 + .40 * sm(over_plate(p), -.004, .035)); dirt = np.clip(sm(g, .010 * size ** .5, .0) * .85, 0, 1)[..., None]; col = col * (1 - dirt) + MATRIX * dirt; col = col * (ao * (.80 + .28 * c))[..., None]
    seam = np.exp(-(np.maximum(g, 0) / (.0033 * size ** .5 + .0006)) ** 2) * sm(fbm(p, .035, 1, 2), .27, .42) * sm(b, .1, .5) * sm(t, .0, .08); em = seam * .85 + .16 * sut * f1 * sm(big, .45, .62)
    return dict(col=col, rough=np.clip(.47 + .16 * hollow + .25 * (fine - .5) - .26 * m[..., 0] + .3 * dirt[..., 0], .17, .9), metal=.35 * m[..., 0] * (1 - sut), emit=em[..., None] * LIGHT)


def grid_piece(T_, B_, surf):
    t, b = np.meshgrid(T_, B_, indexing="ij"); par = np.stack([t, b], -1); P = surf(par, False); T = sheet(len(T_), len(B_)); x = np.linalg.norm(np.diff(P, axis=1), axis=-1).mean(0); y = np.linalg.norm(np.diff(P, axis=0), axis=-1); y = y[:, y.sum(0).argmax()]; uv = np.stack(np.broadcast_arrays(np.r_[0, np.cumsum(x)][None], np.r_[0, np.cumsum(y)][:, None]), -1); return P.reshape(-1, 3), uv.reshape(-1, 2), T, par.reshape(-1, 2)
def bronze(q, p, n, edge):
    big, fine = fbm(p, .018, 0, 3), fbm(p, .004, 1, 2); wear = np.clip(edge + .7 * (fine - .5), 0, 1)[..., None]; c = GOLD * .55 * (.75 + .6 * big)[..., None]; c = c * (1 - wear) + GOLD * 1.15 * wear; pat = (sm(big, .52, .66) * (1 - wear[..., 0]) * .55)[..., None]; c = c * (1 - pat) + lin(.20, .40, .33) * pat; c = c * (.45 + .55 * sm(over_plate(p), -.006, .02))[..., None]
    return dict(col=c, rough=np.clip(.36 + .3 * (big - .5) - .10 * wear[..., 0] + .25 * pat[..., 0], .2, .9), metal=.95 - .7 * pat[..., 0], emit=np.zeros(p.shape), bump=.00030 * big + .00010 * fine)
def lip(q, fine=True):                                               # a cast ring round the mouth: (round the whorl, round the ring's own section)
    b, s = q[..., 0], q[..., 1]; t = 0 * b + .012; h, w = hh(t), ww(t); d = O(t) * np.cos(b)[..., None] * h[..., None] + NRM * np.sin(b)[..., None] * w[..., None]; r = .0085 * (1 + (.10 * np.sin(b * 28) * sm(np.cos(s), .2, .8) if fine else 0)); tan = -(UP_ * np.cos((t + PH) * TAU)[..., None] - SIDE * np.sin((t + PH) * TAU)[..., None]); return C0 + O(t) * rc(t)[..., None] + d * (1.045 + 0 * b)[..., None] + unit(d) * (np.cos(s) * r)[..., None] + tan * (np.sin(s) * r * 1.5)[..., None]
CLAWS = [(.60, .015), (.77, .019), (.94, .015)]
def claw(tk, wd):
    def f(q, fine=True):                                             # (along it from under the plate over the shell's edge, across it)
        k, x = q[..., 0], q[..., 1]; b = -1.0 + 2.75 * k; half = wd * (1 - k ** 2.2) ** .75 + .0004; t = tk + x * half / (TAU * rc(tk) * (1 + a_)); h, w = hh(t), ww(t); g = 1.075; base = O(t) * (rc(t) + h * np.cos(b) * g)[..., None] + NRM * (up(t) + w * np.sin(b) * g)[..., None] + C0; d = unit(O(t) * (np.cos(b) / h)[..., None] + NRM * (np.sin(b) / w)[..., None]); z = .0066 * (1 - np.abs(x) ** 3.0) * (1 - .45 * k) - .0030 + (.0022 * np.exp(-(x / .16) ** 2) * (1 - k) if fine else .0012 * (np.abs(x) < .1)); return base + d * z[..., None]
    return f


def pieces():
    E = []; cut = [0, .5, 1, 1.6, 2.3, TURNS]; seg = [38, 34, 30, 22, 18]; B_ = np.r_[np.linspace(-1.75, 1.75, 11), [2.10, 2.42, 2.75]]
    for a, b, n in zip(cut, cut[1:], seg): E.append((*grid_piece(np.linspace(a, b, n + 1), B_, whorl), whorl, shell_paint, 1.0 if a < 1 else 1.25))
    end = lambda q, fine=True: whorl(np.stack([0 * q[..., 0] + TURNS, q[..., 1]], -1), fine) * q[..., :1] + (C0 + O(np.array(TURNS)) * rc(TURNS) * .6 + NRM * (up(TURNS) + ww(TURNS) * .9)) * (1 - q[..., :1]); E.append((*grid_piece(np.array([1, .5, .02]), np.linspace(-1.75, 2.75, 9), end), end, lambda q, p, n: shell_paint(np.stack([0 * q[..., 0] + TURNS, 0 * q[..., 1] + 1.2], -1), p, n), 1.2))
    boss = lambda q, fine=True: C0 + (SIDE * np.cos(q[..., 1])[..., None] + UP_ * np.sin(q[..., 1])[..., None]) * (q[..., :1] * rc(TURNS) * 1.25) + NRM * (up(TURNS) + ww(TURNS) * (.95 - 1.1 * q[..., 0] ** 2))[..., None]; E.append((*grid_piece(np.array([1., .6, .02]), np.linspace(0, TAU, 11), boss), boss, lambda q, p, n: dict(shell_paint(np.stack([0 * q[..., 0] + 2.2, 0 * q[..., 1] + 1.2], -1), p, n), emit=np.zeros(p.shape)), 1.2))
    lid = lambda q, fine=True: C0 + O(0 * q[..., 0] + .010) * (rc(0) + hh(0) * np.cos(q[..., 1]) * q[..., 0])[..., None] + NRM * (ww(0) * np.sin(q[..., 1]) * q[..., 0])[..., None]; E.append((*grid_piece(np.array([1.02, .5, .03]), np.linspace(0, TAU, 17), lid), lid, lambda q, p, n: shell_paint(np.stack([.5 + .1 * q[..., 0], 0 * q[..., 1] + 1.1], -1), p, n), .6))
    E.append((*grid_piece(np.linspace(0, TAU, 29), np.linspace(-1.9, 1.9, 6), lip), lip, lambda q, p, n: bronze(q, p, n, sm(np.cos(q[..., 1]), .55, .95) * (.5 + .5 * np.sin(q[..., 0] * 28))), .9))
    for tk, wd in CLAWS: f = claw(tk, wd); E.append((*grid_piece(np.r_[np.linspace(0, .9, 9), .97, 1.0], np.array([-1, -.72, -.3, 0, .3, .72, 1]), f), f, lambda q, p, n: bronze(q, p, n, np.maximum(sm(np.abs(q[..., 1]), .55, .85), np.exp(-(q[..., 1] / .15) ** 2))), 1.0))
    return E


def mesh_of(E):
    """all pieces as one mesh that looks outwards -> points, normals, triangles, where each piece begins"""
    P = np.concatenate([e[0] for e in E]); o = np.cumsum([0] + [len(e[0]) for e in E]); T = np.concatenate([e[2] + k for e, k in zip(E, o)]); T = T[np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) > 1e-12]; N = np.zeros_like(P); out = []
    for i, e in enumerate(E):                                        # each part looks outwards: the shell from the middle of its whorl, the rest from the shell
        w_ = (T[:, 0] >= o[i]) & (T[:, 0] < o[i + 1]); t = T[w_]; f = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); c = P[t].mean(1); r = c - C0; y = r @ NRM; pl = r - y[:, None] * NRM
        if i < 5: tt = e[3][t - o[i]].mean(1)[:, 0]; mid = O(tt) * rc(tt)[:, None] + NRM * up(tt)[:, None]
        elif i == 5: mid = r - NRM
        elif i == 6: mid = r - NRM
        elif i == 7: mid = r + UP_
        elif i == 8: b = e[3][t - o[i]].mean(1)[:, 0]; tt = 0 * b + .012; mid = O(tt) * (rc(tt) + hh(tt) * np.cos(b) * 1.045)[:, None] + NRM * (ww(tt) * np.sin(b) * 1.045)[:, None]
        else: tt = 0 * y + CLAWS[i - 9][0]; mid = O(tt) * rc(tt)[:, None] + NRM * up(tt)[:, None]
        if (f * (r - mid)).sum() < 0: T[w_] = t[:, ::-1]
    g = np.r_[np.full(o[8], 0), np.full(len(P) - o[8], 1)]; N = smooth_normals(P + g[:, None] * 50, T)
    return P, N, T, o


def bake_all(im, E, D, at, size):
    P, N, T, o = D; touched = np.zeros((SIZE, SIZE), bool)
    U = np.zeros((len(P), 2))
    for i, (e, (x, y, turn)) in enumerate(zip(E, at)):
        w, h = size[i]; q = (e[1] - e[1].min(0)) / np.ptp(e[1], axis=0); q = np.stack([1 - q[:, 1], q[:, 0]], -1) * [h, w] if turn else q * [w, h]; U[o[i]:o[i + 1]] = (np.array([x, y]) + q) / SIZE; k = slice(o[i], o[i + 1]); w_ = (T[:, 0] >= o[i]) & (T[:, 0] < o[i + 1]); bake(im, touched, P[k], N[k], U[k], T[w_] - o[i], e[3], e[4], e[5])
    return U


def small(m, E, D, U, c, nrm, up_, side, scale, flat, weight, coarse=False, mirror=False):
    """the same shell, smaller and flatter, without its claws: c middle, nrm where it looks, up_, side: where its mouth is (made square to the others)"""
    P, N, T, o = D; nrm = unit(np.array(nrm, float)); up_ = np.array(up_, float); up_ = unit(up_ - nrm * (up_ @ nrm)); X = np.cross(up_, nrm); X = X * np.sign(X @ np.array(side, float)); B = np.stack([SIDE, UP_, NRM]); q = (P - C0) @ B.T * [scale, scale, scale * flat]; n = unit(N @ B.T * [1, 1, 1 / flat]); A = np.stack([X, up_, nrm]); P2, N2 = q @ A + c, n @ A; keep = np.arange(o[9])
    if coarse:                                                       # every second row and column
        F = []
        for i in range(9): e = E[i][3]; cols = int((e[:, 0] == e[0, 0]).sum()); rows = len(e) // cols; a = np.unique(np.r_[np.arange(0, rows, 2), rows - 1]); b = np.unique(np.r_[np.arange(0, cols, 2), cols - 1]); g = (a[:, None] * cols + b[None]).ravel() + o[i]; F.append(g[sheet(len(a), len(b))])
        F = np.concatenate(F)
    else: F = T[T.max(1) < o[9]]
    f = np.cross(P2[F[:, 1]] - P2[F[:, 0]], P2[F[:, 2]] - P2[F[:, 0]]); ok = np.linalg.norm(f, axis=1) > 1e-13; F, f = F[ok], f[ok]; w = (f * N2[F].sum(1)).sum(1) < 0; F[w] = F[w][:, ::-1]; use, F = np.unique(F, return_inverse=True); m.add(P2[use], N2[use], U[use], F.reshape(-1, 3), weight); return P2[use]


def build(im, dens):
    E = pieces(); size = [np.ceil(np.ptp(e[1], axis=0) * dens * e[6]).astype(int) + 1 for e in E]; Q = rearrange(z, stay, size)
    if Q is None: return None
    step, at, moves = Q; im = move(im, moves); m = Mesh(); D = mesh_of(E); U = bake_all(im, E, D, at, size); P, N, T, o = D
    m.both(P, N, U, T, w_of(C0 - NRM * .03))
    x = small(m, E, D, U, np.array([-.0135, -.186, 1.336]), (0, -1, .06), (0, 0, 1), (1, 0, 0), .69, .70, OLD["medal"]); print("N medallion", x.min(0).round(3), x.max(0).round(3)); x = small(m, E, D, U, np.array([-.003, -.1830, 1.0850]), OLD["n"], (0, 0, 1), (1, 0, 0), .150, .80, OLD["buckle"], coarse=True); print("N buckle", x.min(0).round(3), x.max(0).round(3)); return m, im, step


def mean_w(M, w):
    a = {}; v = np.unique(M["T"][w])
    for j, x in zip(M["J"][v].ravel(), M["W"][v].ravel()): a[M["names"][j]] = a.get(M["names"][j], 0) + float(x) / len(v)
    return {k: x for k, x in a.items() if x > .004}


OLD = {}
if __name__ == "__main__":
    M, J, B = read(os.path.join(SRC, "glb", "chest_rigged.glb")); z = np.load(os.path.join(SRC, "work", "chest_fine.npz")); p = parts(M["P"], M["T"]); C = back(M["P"][M["T"]]); gone = np.zeros(len(p), bool); o = z["old"].mean(1)[:len(p)]
    for i in np.unique(p):
        w = p == i; c = C[w].reshape(-1, 3); lo, hi = np.abs(c[:, 0]).min(), np.abs(c[:, 0]).max(); u = o[w].mean(0); shell = .45 < u[0] < .75 and .01 < u[1] < .61; glow = u[0] > .75 and u[1] < .23; rim = u[0] > .75 and u[1] > .81 and w.sum() == 196 and c[:, 2].min() > 1.47
        medal = hi < .10 and c[:, 2].min() > 1.26 and c[:, 1].max() < -.16 and (shell or glow or (w.sum() == 196 and c[:, 2].min() > 1.38)); buckle = hi < .03 and shell and c[:, 2].max() < 1.12
        if medal and shell: OLD["medal"] = mean_w(M, w)
        if buckle: OLD["buckle"] = mean_w(M, w); OLD["n"] = (-.03, -1, 0)
        if medal or buckle or (lo > .25 and (shell or glow or rim)): gone |= w; print("N out", i, w.sum(), c.min(0).round(2), c.max(0).round(2))
    stay = np.ones(len(z["old"]), bool); stay[:len(gone)] = ~gone; d = 1500.; old = load_tex(os.path.join(SRC, "tex_src", "chest"))
    while (Q := build(old, d)) is None: d *= .94; print("N tries %.0f" % d, flush=True)
    m, im, step = Q; uv = z["new"][stay] + step[:, None] / SIZE; disc = np.zeros(len(stay), bool)       # the medallion's floor kept the old shell's shadow: bronze anew
    for i in np.unique(p[~gone]):
        w = p == i; c = C[w].reshape(-1, 3)
        if w.sum() == 288 and abs(np.ptp(c[:, 0]) - .248) < .006 and abs(c[:, 0].mean()) < .02: disc[:len(p)] |= w
    d_ = disc[stay]; print("N disc", d_.sum()); q = z["P"][stay]; uv_ = np.where(d_[:, None, None], uv, -9.).astype(np.float64); who, bc = raster(uv_, SIZE); y, x = np.nonzero(who >= 0); w = who[y, x]; pos = (q[w] * bc[y, x][..., None]).sum(1); rr = np.hypot(pos[:, 0], pos[:, 2] - 1.340); a = np.arctan2(pos[:, 2] - 1.34, pos[:, 0]); k = sm(rr, .1085, .1060)
    big, fine = fbm(pos, .030, 0, 3), fbm(pos, .004, 1, 2); ring = np.exp(-((rr - .0995) / .0012) ** 2) + np.exp(-((rr - .0960) / .0008) ** 2); pat = sm(big, .55, .70) * .45; c = GOLD * (.42 + .30 * big + .10 * (fine - .5))[:, None]; c = c * (1 - pat[:, None]) + lin(.20, .40, .33) * .8 * pat[:, None]; c = c * (.45 + .55 * sm(rr, .074, .100))[:, None] * (1 - .5 * ring)[:, None]
    for n_, v in (("base_color", c ** (1 / 2.2)), ("normal", np.array([[.5, .5, 1.]]).repeat(len(k), 0)), ("roughness", np.repeat(np.clip(.36 + .3 * (fine - .5) + .2 * pat, .2, .9)[:, None], 3, 1)), ("metallic", np.repeat((.95 - .6 * pat)[:, None], 3, 1)), ("emissive", np.zeros((len(k), 3)))): im[n_][y, x, :3] = im[n_][y, x, :3] * (1 - k[:, None]) + v * k[:, None]
    print("N %.2f mm a pixel" % (1000 / d)); solid = ~z["cloth"][stay]; M["U_raw"], M["T"] = moved(M, gone, step[solid]); O_ = m.into(M, gone); os.makedirs(os.path.join(ME, "glb"), exist_ok=True); write(os.path.join(ME, "glb", "chest_rigged.glb"), O_, J, B); save_tex(os.path.join(ME, "tex_src", "chest"), im); q = np.concatenate(m.P)
    print("N points %d -> %d, triangles %d -> %d; box of the new parts %s %s" % (len(M["P"]), len(O_["P"]), len(M["T"]), len(O_["T"]), q[q[:, 0] > 0].min(0).round(3), q.max(0).round(3)))
