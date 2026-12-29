"""The long veil's picture: near black silk with a faint pattern of broken rings and stars, the violet lining folded over the edge as a border, a thin silver cord on every edge. -> tex_src/cloak here and in ../unlithour_f"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa
z = np.load(os.path.join(ME, "work", "cloak_mesh.npz")); P = z["pos"].reshape(int(z["rows"]), int(z["cols"]), 3); HW = np.linalg.norm(np.diff(P, axis=1), axis=2).sum(1) / 2; DN = np.r_[np.zeros((1, P.shape[1])), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]
s = (u - .5) * 2; wide = np.interp(v, np.linspace(0, 1, len(HW)), HW); long_ = np.interp(u, np.linspace(0, 1, P.shape[1]), DN[-1]); X_, Y_ = s * wide, v * long_; side, hem = (1 - np.abs(s)) * wide, (1 - v) * long_; edge_ = np.minimum(side, hem)      # metres on the cloth
t_ = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1)); BAND = .036


def pattern(c):
    """rings with eleven strokes and stars by turns, metres"""
    a = np.mod(X_ / c + .5 * (np.floor(Y_ / c * 1.15) % 2) + .5, 1) - .5; b = np.mod(Y_ / c * 1.15, 1) - .5; odd = (np.floor(X_ / c + .5 * (np.floor(Y_ / c * 1.15) % 2) + .5) + np.floor(Y_ / c * 1.15)) % 2 > 0; a, b = a * c, b * c / 1.15; r = np.hypot(a, b); w = np.arctan2(a, -b); q = np.mod(w / (2 * np.pi) * 12 + .5, 1) - .5
    ring = np.maximum(t_(np.abs(r - .0250), .0024, .0012) * (np.abs(w) > .3), t_(np.abs(q) * r * .5236, .0017, .0007) * (r > .0150) * (r < .0215) * (np.abs(w) > .27)); star = t_((np.sqrt(np.abs(a)) + np.sqrt(np.abs(b))) ** 2, .0215, .0190); return np.where(odd, star, ring)


def own(col, h):
    n, m = noise(26, 5), noise(9, 6); k = np.clip(.45 + .5 * n, 0, 1)[..., None]; black = np.array([.068, .057, .090]) * (1 - k) + np.array([.100, .085, .132]) * k; p = pattern(.092) * t_(edge_, BAND + .014, BAND + .030) * t_(v, .02, .10) * np.clip(.85 + .5 * m, .4, 1); black = black * (1 - .85 * p)[..., None] + np.array([.155, .126, .230]) * (.85 * p)[..., None]
    b = t_(edge_, BAND + .0008, BAND - .0008) * (v > .012); g = np.clip(.5 + .4 * m, 0, 1)[..., None]; violet = np.array([.165, .093, .242]) * (1 - g) + np.array([.238, .145, .335]) * g; c = black * (1 - b)[..., None] + violet * (.80 + .20 * h)[..., None] * b[..., None]; c = c * (1 - .5 * t_(np.abs(edge_ - BAND - .003), .010, .001) * (edge_ > BAND))[..., None]
    a = np.maximum(np.sqrt(np.clip(1 - ((edge_ - .0040) / .0032) ** 2, 0, 1)), .7 * np.sqrt(np.clip(1 - ((edge_ - BAND) / .0017) ** 2, 0, 1))) * (v > .012); on = (a > .05).astype(float)[..., None]; tw = .72 + .28 * np.sin((X_ + Y_) * 2 * np.pi / .0064); c = c * (1 - on) + np.array([.48, .47, .52]) * (tw * (.55 + .45 * a))[..., None] * on
    own.silver, own.shine = on[..., 0], (1 - on[..., 0]); return c, .30 * h + 1.1 * p + 1.0 * b + 2.4 * a, None


def finish(d):
    small = lambda q: np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8), "L").resize((S, S), Image.BOX), float) / 255; m, w = small(own.silver), small(own.shine); png = lambda q, n: Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)).save(os.path.join(d, n)); png(np.repeat((.0 * w + .85 * m)[..., None], 3, 2), "metallic.png"); png(np.repeat((.88 * w + .44 * m)[..., None], 3, 2), "roughness.png")


def draw(line, dot): pass
if __name__ == "__main__":
    cloak(ME, (.09, .08, .12), (.15, .13, .19), (.6, .59, .64), draw, seed=431, notches=(), fringe=0, dirt=.03, edge=2., own=own); d = os.path.join(ME, "tex_src", "cloak"); finish(d)
    import shutil
    o = os.path.join(ME, "..", "unlithour_f", "tex_src", "cloak"); os.makedirs(o, exist_ok=True); [shutil.copy(os.path.join(d, x), o) for x in os.listdir(d)]; print("TEX veil ok")
