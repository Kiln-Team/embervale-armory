"""Blender (headless): the Kintsugi shield, made anew: one great porcelain plate, broken, put together again with gold: a middle that stands forward over the arm, a flange, a rolled lip, a foot ring behind; every shard sits a little
off its neighbour, its broken edges bevelled, thin gold in the cracks. The gap with the roses is kept. -> mendshield_n/shape/glb/shield.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shields import *  # noqa
from kit3 import leafy
from mend_n import CY, CZ, R, prof, CUTS, HUB, edge_a, arc_r, spot, MIDS
begin_(); S.p = NS(S1=p.GOLD, S2=p.ROSE, S3=p.HIDE); rg = np.random.default_rng(3); rad = lambda W: np.linalg.norm(W, axis=-1) / R
def shard(i, r0, r1, seed, broken=False):
    q = np.random.default_rng(seed); nu, nv = (17, 11 if r1 is None or r0 is None else 8); u = np.linspace(0, 1, nu); lo = np.full(nu, .02) if r0 is None else arc_r(i, u, r0); hi = np.full(nu, 1.) if r1 is None else arc_r(i, u, r1); k = np.linspace(0, 1, nv)
    W = np.stack([spot(i, u, lo + (hi - lo) * x) for x in k])        # rows from the hub outwards
    def inset(Q, g0, g1):
        """a first line close to the break, a second one where the bevel ends"""
        a, b = Q[0], Q[1]; d = b - a; L = np.linalg.norm(d, axis=-1, keepdims=True); d = d / np.maximum(L, 1e-9); m0, m1 = np.minimum(g0, L * .2), np.minimum(g1, L * .55); return np.concatenate([(a + d * m0)[None], (a + d * m1)[None], Q[1:]])
    g0, g1 = .0011, .0042; W = inset(W, g0, g1); W = inset(W[::-1], g0 if r1 else 0., g1 if r1 else .0001)[::-1]; W = inset(W.transpose(1, 0, 2), g0, g1); W = inset(W[::-1], g0, g1)[::-1].transpose(1, 0, 2)
    drop = np.zeros(W.shape[:2]); e = .0030; drop[:, [0, -1]] = e; drop[0] = e
    if r1: drop[-1] = e
    c = W.reshape(-1, 2).mean(0); tl = q.normal(0, .010, 2); ofs = q.uniform(-.0018, .0018); hh = lambda W: prof(rad(W)) + ofs + (W - c) @ tl; X3 = lambda W, x: np.stack([x, CY + W[..., 0], CZ + W[..., 1]], -1); F_ = X3(W, hh(W) - drop); U_ = lambda W: uvs(p.PORC, .5 + .49 * W[..., 0] / R, .5 + .49 * W[..., 1] / R); face(F_, U_(W), np.broadcast_to(X_, F_.shape), "shard")
    Wb = W[::2, ::2] if W.shape[0] % 2 else np.concatenate([W[:-1:2, ::2], W[-1:, ::2]]); Bk = X3(Wb, hh(Wb) - .0145); face(Bk, U_(Wb), np.broadcast_to(-X_, Bk.shape), "back")
    for a_, wl in ((F_[:, 0], W[:, 0]), (F_[:, -1], W[:, -1]), (F_[0], W[0]), (F_[-1], W[-1])):
        if not broken and not (a_ is F_[-1]): continue
        if not broken and r1: continue
        S_ = np.stack([a_, X3(wl, hh(wl) - .0145)]); o = np.stack([0 * wl[:, 0], *(wl - c).T], -1); face(off(S_), uvs(p.PORC, np.linspace(.02, .98, len(wl))[None], np.array([[.001], [.004]])), np.stack([o, o]), "side")
def seam(L, seed, w0=.0026, w1=.0062, back_=True):
    """gold drawn along a crack: it swells and thins, stands a little over the glaze"""
    q = np.random.default_rng(seed); n = len(L); s = np.linspace(0, 1, n); w = w0 + (w1 - w0) * np.clip(.35 + .5 * np.sin(s * q.uniform(14, 24) + q.uniform(0, 6)) + .35 * np.sin(s * q.uniform(34, 50) + 1), 0, 1); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; nrm = np.stack([-T[:, 1], T[:, 0]], -1)
    for sg, x in ((1, prof(rad(L))), (-1, prof(rad(L)) - .0145)):
        if sg < 0 and not back_: continue
        P = np.stack([np.stack([x + sg * o, CY + (L + nrm * (w * f)[:, None])[:, 0], CZ + (L + nrm * (w * f)[:, None])[:, 1]], -1) for f, o in ((-1.0, -.0030), (-.72, .0012), (0, .0026), (.72, .0012), (1.0, -.0030))], 1); face(P, uvs(p.SEAM, np.array([[.05, .25, .5, .75, .95]]), .02 + .96 * s[:, None]), np.broadcast_to(X_ * sg, P.shape), "seam")
for i in range(9):
    m = MIDS[i]
    if i == 5: shard(i, None, .56, 50, True); continue
    if m is None: shard(i, None, None, 10 + i)
    else: shard(i, None, m, 10 + i); shard(i, m, None, 30 + i); u = np.linspace(0, 1, 25); seam(spot(i, u, arc_r(i, u, m)), 60 + i)
for i in range(9):
    r1 = 1.0; r = np.linspace(.0, r1, 41); L = edge_a(i, r); seam(L, 80 + i) if i not in (5, 6) else (seam(L[:25], 80 + i), seam(L[24:], 90 + i, .0020, .0045))
u = np.linspace(0, 1, 33); seam(spot(5, u, arc_r(5, u, .56)), 99, .0022, .0050); turned_([(.0135, -.001), (.0110, .0030), (.0050, .0048), (0, .0052)], p.SEAM, (prof(np.linalg.norm(HUB) / R) + .001, CY + HUB[0], CZ + HUB[1]), X_, 1, 14)
# ---- the lip, dipped in gold; the foot ring behind
a = np.linspace(edge_a(6, np.array([1.]))[0] @ [0, 0], 0, 2); al = lambda i: math.atan2(*edge_a(i, np.array([1.]))[0]); a = np.linspace(al(6), al(5) + TAU, 121); L = np.stack([prof(1.0) - .0072 + 0 * a, CY + R * np.sin(a), CZ + R * np.cos(a)], -1); o = np.stack([0 * a, np.sin(a), np.cos(a)], -1); sweep(L, o, X_, [(math.cos(t), math.sin(t)) for t in np.linspace(0, TAU, 9)[:-1]], .0062, .0105, p.SEAM, "lip", hard=False)
xb = float(prof(.47)) - .0145; turned_([(R * .455, -.002), (R * .463, .0075), (R * .470, .0100), (R * .482, .0100), (R * .490, .0075), (R * .500, -.002)], p.PORC, (xb, CY, CZ), -X_, 1, 60); shield_back(CY, CZ, float(prof(.35)) - .010)


# ---- the roses: thin petals, each with a rolled lip
def rose(c, n, r, seed, petals=(3, 4, 5, 6)):
    q = np.random.default_rng(seed); n = unit(np.asarray(n, float)); e1 = unit(np.cross(n, Z_)); e2 = np.cross(n, e1); tot = len(petals); c = np.asarray(c, float); lathe([(0, .50 * r), (.10 * r, .46 * r), (.13 * r, .30 * r), (.08 * r, 0)][::-1], p.ROSE, c, n, 8, "heart")
    for l, m in enumerate(petals):
        f = (l + 1) / tot; k = np.linspace(0, 1, 6 if l > 0 else 5)[:, None]; s = np.linspace(-1, 1, 7 if l > 0 else 5)[None]; ph = q.uniform(0, TAU)
        for j in range(m):
            A = ph + TAU * j / m + q.normal(0, .08); hw = (1.25 - .30 * f) * q.uniform(.92, 1.08) * TAU / m * .74 + .10; size = r * (.24 + .76 * f ** 1.1) * q.uniform(.94, 1.06); wd = np.sin(np.pi * np.clip(.16 + .62 * k, 0, 1)); rho = size * (.16 + .84 * k ** (.85 + .55 * (1 - f))) * (1 - .10 * np.abs(s) ** 2.5 * k); top = r * (.58 - .34 * f) * np.sin(np.clip(k * (1.15 + .42 * f), 0, 1.9) * np.pi / 2 * .92) - r * .085 * f * k ** 5 - r * .06 * np.abs(s) ** 2 * k + r * .025 * np.sin(s * 5 + j) * k ** 3
            an = A + hw * s * wd; P = c + e1 * (rho * np.cos(an))[..., None] + e2 * (rho * np.sin(an))[..., None] + n * top[..., None]; UV_ = uvs(p.ROSE, .5 + .46 * s * wd, .03 + .94 * k); nn = n + 0 * P; face(P, UV_, nn, "petal"); face(P - n * .0009, UV_, -nn, "petal")
    for j in range(4): A = q.uniform(0, 1) + TAU * j / 4; d = e1 * math.cos(A) + e2 * math.sin(A); k = np.linspace(0, 1, 7); C = c + d * (r * (.35 + .95 * k))[:, None] + n * (r * (.02 + .14 * np.sin(k * 2.4)))[:, None]; sd = np.cross(n, d); leafy(C, sd * (r * .26 * np.sin(np.pi * np.clip(.10 + .90 * k, 0, 1)) ** .8 + .0006)[:, None], n, p.LEAF, "leaf", cup=.22, thick=.0012, cols=5)
am = .90; dm, dt = np.array([0, math.sin(am), math.cos(am)]), np.array([0, math.cos(am), -math.sin(am)]); c = np.array([.0985, CY, CZ])
for i, (o, t, r, x) in enumerate(((.305, .004, .066, .020), (.398, .066, .046, .014), (.392, -.074, .050, .016), (.300, .104, .036, .021), (.292, -.098, .036, .023), (.448, -.006, .038, .010), (.238, .028, .030, .024))): rose(c + dm * o + dt * t + X_ * x, X_ + dm * .22 + dt * t * 2.2, r, 150 + i, (3, 4, 5, 6) if r > .045 else (3, 4, 5))
q = np.linspace(0, 1, 15)
for L, b in ((.33, .0), (.31, .07), (.29, -.075), (.25, .03), (.24, -.03)): C = c + dm * (.262 + (L - .08) * q * .9)[:, None] + dt * (b + .030 * np.sin(q * 5 + b * 30))[:, None] + X_ * (-.006 + .010 * np.sin(q * 7))[:, None]; T = unit(np.gradient(C, axis=0)); sweep(C, unit(np.cross(T, X_)), X_, cham(.5, .5), .0030 * (1.2 - .7 * q), .0030 * (1.2 - .7 * q), p.LEAF, "stem", hard=False)
save(os.path.join(SETS, "mendshield_n", "shape"), "shield")
