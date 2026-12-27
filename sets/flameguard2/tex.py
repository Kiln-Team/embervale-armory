"""Paints the Flameguard: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3")]
from paint3 import *  # noqa
import flame
w = sys.argv[1]; A, E, p, OUT = start(ME if w != "hands" else os.path.join(ME, "glove", "cuff"), w); LIGHT = (1.85, .36, .040); BASE = (1, .48, .16); kind = places.of(w)          # #ff7a28
IRON = [(25, 24, 25), (46, 44, 43), (73, 69, 66), (114, 108, 102)]; RUST = [(30, 19, 14), (58, 34, 22), (92, 54, 33), (124, 80, 50)]; BRONZE_ = [(58, 36, 18), (110, 70, 34), (156, 106, 54), (204, 156, 92)]
HIDE = [(28, 18, 13), (52, 33, 22), (80, 52, 34), (110, 75, 50)]; EMBER = [(38, 11, 7), (70, 20, 11), (100, 33, 17), (132, 56, 30)]; WOOL = [(24, 20, 19), (42, 35, 32), (60, 50, 45), (82, 70, 62)]
def iron(r, s, wd, tl, d=.8): metal(A, r, s, wd, tl, IRON, RUST, .45, d, rough=.46)
def bronze(r, s): metal(A, r, s, .25, .12, BRONZE_, RUST, .55, .3, (), .36)


def scorch(r, top, turn=False, seed=5, glow_=.22):
    """cloth that has hung too near the fire: charred from the hem up to top, a few threads still glimmer. turn: the hem lies at u = 1"""
    h, w_, yy, xx, u, v = size(r); b = 1 - u if turn else v; n, m = noise(h, w_, 44, 44, seed), noise(h, w_, 12, 12, seed + 1); f = noise(h, w_, 3, 3, seed + 2); k = smooth(b + .055 * n + .022 * m, top, top * .35); br = smooth(b + .06 * n + .03 * m, top * 1.7, top * .9) * (1 - k); ys, xs = box(r); c = A.base[ys, xs]
    c = c * (1 - .55 * br)[..., None] + np.array([.20, .095, .045]) * (.45 * br)[..., None]; c = c * (1 - .93 * k)[..., None] + (np.array([.040, .032, .030]) * (1 + .35 * f)[..., None]) * (.93 * k)[..., None]; A.base[ys, xs] = np.clip(c, 0, 1)
    if glow_: g = np.exp(-((k - .55) / .30) ** 2) * smooth(m + .8 * f, 1.2, 2.2) * smooth(n, -.2, .9); A.base[ys, xs] = A.base[ys, xs] * (1 - .8 * g)[..., None] + np.array([1, .42, .10]) * (.8 * g)[..., None]; emit(r, E, np.array(LIGHT) * glow_ * g[..., None])


def gild(r, x, y, cols, power=1.0, seed=3, thread=False):
    """the sign of the altar in bronze: worn off the raised iron, or sewn"""
    h, w_, yy, xx, u, v = size(r); d, who = flame.sign(x, y); ys, xs = box(r); n = noise(h, w_, 16, 16, seed); f = noise(h, w_, 1.6, 1.6, seed + 1)
    if thread: k = np.where(who >= 0, smooth(d, .0, .0012) * (1 - .55 * smooth(d, .0040, .0055)), 0) * np.clip(.86 + .10 * n, .3, 1); c = ramp(.62 + .10 * np.sin((xx + yy) * 1.4) + .1 * f, cols)
    else: k = smooth(d, .0002, .0016) * np.clip(1.0 - .85 * smooth(n + .5 * f, .75, 1.7), 0, 1); c = ramp(.48 + 9 * np.clip(d, 0, .03) + .10 * n + .05 * f, cols)
    k = (k * power)[..., None]; A.base[ys, xs] = A.base[ys, xs] * (1 - k) + c * k


if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, WOOL, 10 + 9 * i, 4.6)
    iron(p.M1, 20, .42, .33); iron(p.S2, 40, .22, .16, .6); hide(A, p.S3, 62, HIDE, 1.0); cloth(A, p.S4, EMBER, 70, 4.6, dirt=0); cloth(A, p.M2, EMBER, 30, 4.6, dirt=0, fold=.05); bronze(p.S1, 35); coals(A, p.S5, E, 77, light=(2.1, .42, .046), power=.80, scale=1.25)
    h, w_, yy, xx, u, v = size(p.M2); gild(p.M2, (u - .5) * .165, (v - .47) * .60, [(120, 74, 34), (168, 112, 54), (206, 150, 82), (226, 180, 110)], .85, 8, True); scorch(p.M2, .20, seed=15); scorch(p.S4, .20, True, 25)
elif kind is places.HEAD: iron(p.M1, 120, .55, .30, .9); iron(p.M2, 130, .36, .18); bronze(p.S1, 135); iron(p.S2, 140, .10, .10, .5); dark(A, p.S3); cloth(A, p.S4, EMBER, 150, 4.6, dirt=.2); glow(A, p.S5, E, LIGHT, .50, BASE); q = size(p.S5); eyes = np.exp(-((np.abs(q[4] - .5) - .19) / .085) ** 2); ys, xs = [slice(s.start // 2, s.stop // 2) for s in box(p.S5)]; E[ys, xs] *= (.05 + .95 * eyes)[::2, ::2, None]; ys, xs = box(p.S5); A.base[ys, xs] = A.base[ys, xs] * (.10 + .90 * eyes)[..., None]
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, WOOL, 210 + i, 4.6) if w == "legs" and i < 2 else hide(A, r, 220 + i, HIDE)
    iron(p.M1, 230, .26, .26); hide(A, p.M2, 240, HIDE); bronze(p.S1, 245); iron(p.S2, 250, .16, .12, .5); hide(A, p.S3, 262, HIDE); cloth(A, p.S4, EMBER, 270, 4.6, dirt=.2); glow(A, p.S5, E, LIGHT, 1.2, BASE, True)
finish(A, E, OUT, "flameguard2 " + w)
