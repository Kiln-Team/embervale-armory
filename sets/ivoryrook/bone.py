"""What age leaves in polished ivory, drawn in the picture's own flat metres (paint.py calls it): hairlines(...) fine, almost parallel cracks along a plate's length, each with a beginning and an end; cracks(...) a few longer
ones that start at an edge or a rivet, wander along the plate and branch; pores(...) tiny dark dots in small groups. No line ever closes on itself, or the ivory reads as wood."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def lay(lab, boxes, px, z, wide):
    """for every island: its length as a unit vector in the picture: upright pieces along the height, narrow strips along the strip; and each pixel's place along and across it in metres"""
    S = lab.shape[0]; along, across = (np.zeros((S, S), np.float32) for _ in "ab"); way = {}
    for i, q in enumerate(boxes):
        if q is None: continue
        y, x = np.nonzero(lab[q] == i + 1); k = float(px[q][y[0], x[0]]); zz = z[q][y, x]
        if len(y) < 12: way[i] = (1., 0.); continue
        c = np.stack([x - x.mean(), y - y.mean()], 1) * k; w, v = np.linalg.eigh(c.T @ c / len(c)); g = np.linalg.lstsq(c, zz - zz.mean(), rcond=None)[0]; n = np.linalg.norm(g); d = g / n if n > .45 and not (wide[i] < .016 and w[1] > 9 * w[0]) else v[:, 1]
        way[i] = (float(d[0]), float(d[1])); along[q][y, x] = c @ d; across[q][y, x] = c @ np.array([-d[1], d[0]])
    return along, across, way


def rnd(a, b, s): q = np.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453; return q - np.floor(q)


def hairlines(along, across, isl, px, warp, step, reach, share, seed):
    """step: metres between neighbours, reach: metres of one crack, share: how many of the places hold one, warp: a soft noise in metres that bends them all together"""
    t = (across + warp) / step; k = np.floor(t); off = rnd(k, isl, seed); m = along / reach + off * 7; n = np.floor(m); f = m - n; r = rnd(k * 1.7 + n * 3.1, isl, seed + 1); L = .35 + .6 * rnd(k, n + isl, seed + 2); d = np.abs(t - k - .25 - .5 * rnd(k + n * 5.3, isl, seed + 3)) * step
    body = st(f, 0, .22) * st(L - f, 0, .25) * (r < share) * (.45 + .55 * rnd(n, k + isl, seed + 4)); return np.clip(1.3 - d / np.maximum(px, .00030), 0, 1) * body * np.clip(.00045 / px, .45, 1) ** .5


def cracks(lab, boxes, px, D, way, on, pos, rivets, per, seed):
    """drawn at twice the size: thick where it starts, a hair at the end"""
    S = lab.shape[0]; rng = np.random.default_rng(seed); im = Image.new("L", (2 * S, 2 * S)); dr = ImageDraw.Draw(im); start = []
    for i, q in enumerate(boxes):
        if q is None or not way.get(i): continue
        own = (lab[q] == i + 1) & (on[q] > .5); k = float(px[q].flat[0] if not own.any() else px[q][own][0]); area = own.sum() * k * k
        if area < .0009: continue
        rim = np.argwhere(own & (D[q] < 2.2 * k)); n = rng.poisson(area / per)
        if len(rim): start += [(rim[rng.integers(len(rim))] + (q[0].start, q[1].start), i, k) for _ in range(min(n, 9))]
    if len(rivets):
        y, x = np.nonzero(on[::2, ::2] > .5); y, x = y * 2, x * 2; d, at = cKDTree(pos[y, x]).query(rivets); start += [(np.array([y[a], x[a]]), lab[y[a], x[a]] - 1, float(px[y[a], x[a]])) for r, a in zip(d, at) if r < .014 and rng.random() < .42 and lab[y[a], x[a]] > 0]
    def walk(p, i, k, ang, w, left, deep):
        base = ang; step = max(.0011, k)
        while left > 0 and w > .00010:
            ang += rng.normal(0, .20) + .16 * (base - ang) + (rng.choice([-1, 1]) * .5 if rng.random() < .07 else 0); q = p + np.array([np.sin(ang), np.cos(ang)]) * step / k; a, b = (np.clip(np.round(q).astype(int), 0, S - 1)); 
            if lab[a, b] != i + 1 or on[a, b] < .5: return
            dr.line([(2 * p[1] + 1, 2 * p[0] + 1), (2 * q[1] + 1, 2 * q[0] + 1)], fill=int(255 * np.clip(w / k * 1.3, .22, 1)), width=max(1, round(2 * w / k))); p = q; left -= step; w *= .985
            if deep < 2 and rng.random() < step / .022: walk(p.copy(), i, k, ang + rng.choice([-1, 1]) * rng.uniform(.35, .8), w * .7, left * rng.uniform(.25, .6), deep + 1)
    for p, i, k in start:
        d = way.get(i, (1., 0.)); a = np.arctan2(d[1], d[0]); q = np.clip(np.round(p + np.array([d[1], d[0]]) * .006 / k).astype(int), 0, S - 1); a += np.pi * (lab[q[0], q[1]] != i + 1); walk(p.astype(float), i, k, a + rng.normal(0, .30), rng.uniform(.00045, .00085), rng.uniform(.018, .075), 0)
    return np.asarray(im.resize((S, S), Image.BOX), np.float32) / 255


def pores(px, group, seed):
    """group 0..1: where they sit. About 120 on each square inch of a full group"""
    r = np.random.default_rng(seed).random(px.shape).astype(np.float32); q = (r < np.clip(px * px * 1.8e5, 0, .12) * group).astype(np.float32); return np.clip(nd.gaussian_filter(q, .55) * 2.2, 0, 1)
