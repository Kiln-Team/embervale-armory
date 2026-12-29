"""The half cape's picture: heavy bottle green wool with a quiet chessboard in the weave (one square smooth, the next twilled), a gilt border with battlements. -> tex_src/cloak here and in ../ivoryrook_f"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa
z = np.load(os.path.join(ME, "work", "cloak_mesh.npz")); P = z["pos"].reshape(int(z["rows"]), int(z["cols"]), 3); W = np.linalg.norm(np.diff(P, axis=1), axis=2).sum(1); DN = np.r_[np.zeros((1, P.shape[1])), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]
wide = np.interp(v, np.linspace(0, 1, len(W)), W); long_ = np.interp(u, np.linspace(0, 1, P.shape[1]), DN[-1]); X_, Y_ = u * wide, v * long_; side, hem = np.minimum(u, 1 - u) * wide, (1 - v) * long_; edge_ = np.minimum(side, hem)      # metres on the cloth
t_ = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1)); aa = lambda d, w: t_(d, w + .0009, w - .0006); SQ = .052


def own(col, h):
    n, m, f = noise(26, 5), noise(9, 6), noise(300, 7); k = np.clip(.45 + .5 * n + .25 * f, 0, 1)[..., None]; c = np.array([.050, .122, .088]) * (1 - k) + np.array([.080, .182, .132]) * k; a, b = X_ / SQ, Y_ / SQ; odd = (np.floor(a) + np.floor(b)) % 2; ea, eb = np.abs(np.mod(a + .5, 1) - .5) * SQ, np.abs(np.mod(b + .5, 1) - .5) * SQ; soft_ = t_(np.minimum(ea, eb), 0, .0016); field = t_(hem, .058, .062) * t_(side, .040, .044); sq = np.where(odd > .5, soft_, -soft_) * field
    twill = .5 + .5 * np.sin((X_ + Y_) * 2 * np.pi / .0046); c = c * (1 + .12 * sq * np.clip(1 + .8 * m, .3, 1.5) + .07 * (twill - .5) * (odd > .5) * field)[..., None]
    q = np.where(hem < side, X_, Y_); d = edge_; period = .030; t = np.abs(np.mod(q / period, 1) - .5) * period; tower = np.maximum(aa(np.abs(d - .0320), .0030), aa(t, .0075) * (d > .0315) * aa(d - .0450, 0.)) * (hem < side); g = np.maximum.reduce([aa(np.abs(d - .0100), .0052), aa(np.abs(d - .0220), .0012), tower, aa(np.abs(side - .0320), .0012) * (side < hem)]) * (v > .012); g = g * np.clip(1.12 - .9 * np.clip(noise(70, 21) + noise(20, 22), 0, 1), .45, 1); tw = .66 + .34 * np.sin((X_ - Y_) * 2 * np.pi / .0040)
    c = c * (1 - g)[..., None] + np.array([.64, .48, .25]) * tw[..., None] * g[..., None]; fade = t_(hem, .16, 0) * np.clip(.5 + 1.0 * noise(18, 31), 0, 1); c = c * (1 - .28 * fade)[..., None] + np.array([.12, .10, .07]) * (.28 * fade)[..., None]; own.g = g; return c, .22 * h + .35 * twill * (odd > .5) * field + 1.6 * g, None


def finish(d):
    small = lambda q: np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8), "L").resize((S, S), Image.BOX), float) / 255; m = small(own.g); png = lambda q, n: Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)).save(os.path.join(d, n)); png(np.repeat((.0 * m)[..., None], 3, 2), "metallic.png"); png(np.repeat((.92 * (1 - m) + .86 * m)[..., None], 3, 2), "roughness.png")


def draw(line, dot): pass
if __name__ == "__main__":
    cloak(ME, (.05, .12, .09), (.08, .18, .13), (.6, .45, .24), draw, seed=431, notches=(), fringe=0, dirt=.04, edge=2., own=own); d = os.path.join(ME, "tex_src", "cloak"); finish(d)
    import shutil
    o = os.path.join(ME, "..", "ivoryrook_f", "tex_src", "cloak"); os.makedirs(o, exist_ok=True); [shutil.copy(os.path.join(d, x), o) for x in os.listdir(d)]; print("TEX cape ok")
