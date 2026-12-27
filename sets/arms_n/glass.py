"""Shapes for the Nightglass weapons (glasssword.py, glassaxe.py): halves of knapped glass between an inner line and a worked edge. Every blow is written down (work/<piece>_blows.json): the painter
cuts the shell-shaped scars exactly where the edge is nicked."""
import json
from charms import *  # noqa
BLOWS = []


def half(E, I, prof, seed, big, small, depth=.0045, m=(0, .10, .28, .50, .72, .90, 1.0), n=60, ends=(1, 1), jut=None):
    """E, I: the edge and the inner line as (y, z) points; prof: half the thickness from the inner line (0) to the edge (1); big: how many great flakes were struck off along the edge, small: how many little ones"""
    q = np.random.default_rng(seed); E, I = (line2(x, n) for x in (E, I)); k = np.linspace(0, 1, n); cut_ = np.sort((np.arange(big) + .5 + q.uniform(-.22, .22, big)) / big); mid = np.r_[0, (cut_[1:] + cut_[:-1]) / 2, 1]
    kx = np.unique(np.r_[k, mid[1:-1]]); E, I = (np.stack([ip(kx, k, x[:, i]) for i in (0, 1)], -1) for x in (E, I)); k = kx
    d = E - I; L = np.linalg.norm(d, axis=1); d = d / np.maximum(L, 1e-6)[:, None]; nick = np.zeros(len(k)); j = np.clip(np.searchsorted(mid, k, "right") - 1, 0, big - 1); f = (k - mid[j]) / (mid[j + 1] - mid[j]); nick = depth * np.sin(np.pi * np.clip(f, 0, 1)) ** .8 * (.7 + .6 * q.random(big)[j]) * np.clip(np.minimum(k, 1 - k) * 12, 0, 1) * np.clip(L / .03, 0, 1); E2 = E - d * nick[:, None]
    M = np.asarray(m, float); th = np.array([prof(x) for x in M]); tp = np.clip(L / .022, 0, 1) ** .7; at_ = lambda a: I + (E2 - I) * a
    for x in (1, -1): P = np.stack([np.stack([x * np.maximum(th[i] * tp, .0005), *at_(a).T], -1) for i, a in enumerate(M)], 1); face(off(P), uvs(p.GLASS, (.02 + .96 * M)[None], (.02 + .96 * k)[:, None]), np.broadcast_to(X_ * x, P.shape), "glass")
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]
    for x in (1, -1):
        for c0 in cut_: c1 = c0 + q.uniform(-.01, .01); e, i_ = (np.array([ip(c1, k, A[:, v]) for v in (0, 1)]) for A in (E2, I)); W_ = arc[-1] / big; ln = np.linalg.norm(i_ - e); BLOWS.append(dict(x=x, p=e.tolist(), d=((i_ - e) / max(ln, 1e-6) + q.normal(0, .10, 2)).tolist(), L=float(ln * q.uniform(.72, 1.12)), W=float(W_ * q.uniform(1.15, 1.6)), big=1, z=float(q.random() * .35)))
        for c0 in (np.arange(small) + q.random(small)) / small: e, i_ = (np.array([ip(c0, k, A[:, v]) for v in (0, 1)]) for A in (E2, I)); ln = np.linalg.norm(i_ - e); BLOWS.append(dict(x=x, p=e.tolist(), d=((i_ - e) / max(ln, 1e-6) + q.normal(0, .22, 2)).tolist(), L=float(min(.40 * ln, q.uniform(.008, .026))), W=float(q.uniform(.9, 1.7) * arc[-1] / small), big=0, z=float(q.random() * .3)))
    return E2, I, k


def line2(pts, n):
    p_ = np.asarray(pts, float); return curve(np.c_[0 * p_[:, 0], p_], n)[:, 1:] if len(p_) > 2 else np.stack([np.linspace(p_[0, i], p_[1, i], n) for i in (0, 1)], -1)
def shard(c, d, L, r, seed=0, wide=None, flat=.45, sides=6):
    """a loose splinter: six flat sides to a slanting point"""
    q = np.random.default_rng(seed); d = unit(np.asarray(d, float)); w = np.asarray((0, 1, 0) if wide is None else wide, float); e1 = unit(w - d * w.dot(d)); e2 = np.cross(d, e1); a = np.linspace(0, TAU, sides, False) + q.uniform(-.2, .2, sides); O = e1 * np.cos(a)[:, None] + e2 * (flat * np.sin(a))[:, None]; f = q.uniform(.85, 1.1, sides)[:, None]; c = np.asarray(c, float); G = [c + O * r * .62 * f, c + d * L * (.36 + q.uniform(-.08, .08, sides))[:, None] + O * r * f, np.broadcast_to(c + d * L + e1 * r * .2 * q.normal(), O.shape) + O * r * .03]; G = np.stack([np.concatenate([g, g[:1]]) for g in G])
    for i in range(sides):
        for s in (0, 1): P = G[s:s + 2, i:i + 2]; md = P.mean((0, 1)); face(off(P), uvs(p.FLAKE, np.array([[i / sides + .03, (i + .9) / sides]]), np.array([[.98, .55, .02][s], [.98, .55, .02][s + 1]])[:, None]), np.broadcast_to(md - c - d * (md - c).dot(d), P.shape), "shard")
def eye(c, n, w, h):
    """a buckle that looks back: a violet iris under two steel lids"""
    n = unit(np.asarray(n, float)); up = Z_; s = np.cross(up, n); q = np.linspace(-1, 1, 15); c = np.array(c, float); lathe([(h * .88, -.002), (h * .82, h * .22), (h * .45, h * .42), (0, h * .48)], p.EYE, c, n, 16, "iris"); loft(c + n * h * .52 + up * (h * .55 * np.linspace(-1, 1, 5))[:, None], s, n, h * .11 * np.array([.1, .9, 1.2, .9, .1]), h * .05, p.DARK, "slit", 8, 6)
    for sg in (1, -1): y = sg * h * (1 - q ** 2) ** .8; slab(np.stack([c + s * (w * q)[:, None] + up * (y * f)[:, None] + n * o for f, o in ((1.55, -.001), (1.22, h * .40), (.72, h * .54))]), .002, p.IRON, "lid", None, np.broadcast_to(n, (3, 15, 3)))
def seam(C, W, x_, place=None):
    """a strip of light sunk between two lips of glass: C its middle line (y, z), W its half width"""
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; s = np.stack([-T[:, 1], T[:, 0]], -1); L = np.linspace(.02, .98, len(C))
    for x in (1, -1): P = np.stack([np.stack([x * np.broadcast_to(x_, len(C)), *(C + s * (W * f)[:, None]).T], -1) for f in (-1, 0, 1)], 1); P[:, 1, 0] += x * .0008; face(off(P), uvs(place or p.LIGHT, np.array([.1, .5, .9])[None], L[:, None]), np.broadcast_to(X_ * x, P.shape), "seam")
def done(piece, old):
    json.dump(BLOWS, open(os.path.join(SETS, "glass_n", "work", piece + "_blows.json"), "w")); join("glass_n", piece, old, dict(CLOTH=gp.M2, IRON=gp.S1, FLAKE=gp.S2, CORD=gp.S3, LIGHT=gp.S5))
