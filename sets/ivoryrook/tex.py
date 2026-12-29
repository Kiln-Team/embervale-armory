"""Paints the Ivory Rook's base pictures: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy      (paint.py works on them afterwards: the ivory's grain, cracks and brown depths are made there, in space)"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3")]
import layout                                                         # first: it puts this set's places into kit3's lists
from paint3 import *  # noqa
w = sys.argv[1]; A, E, _, OUT = start(ME, w); p = NS(**layout.of(w)); layout.write(w, ME); st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
IVORY = [(184, 181, 175), (197, 195, 190), (209, 207, 202), (221, 219, 215)]; OLD = [(40, 33, 26), (56, 47, 38), (76, 65, 54), (104, 92, 78)]; GILT = [(90, 59, 24), (116, 79, 34), (138, 97, 44), (168, 126, 64)]; IRON = [(28, 27, 28), (38, 37, 38), (50, 48, 49), (72, 70, 70)]
GREEN = [(13, 32, 23), (18, 43, 31), (24, 54, 39), (36, 72, 53)]; UNDER = [(17, 27, 22), (22, 35, 28), (29, 45, 36), (42, 60, 49)]; HIDE_ = [(27, 17, 11), (44, 28, 18), (62, 41, 27), (88, 61, 41)]; STEEL = [(112, 116, 122), (142, 147, 153), (170, 175, 181), (204, 209, 214)]


def flat(r, cols, s, rough, met=1.):
    """a calm surface: one tone with long, soft clouds"""
    h, W, yy, xx, u, v = size(r); n = noise(h, W, 150, 150, s); m = noise(h, W, 24, 24, s + 1); A.set(r, ramp(np.clip(.5 + .13 * n + .05 * m, 0, 1), cols), 0 * u, rough + .03 * n + .03 * m, met)


def wool(r, seed, cols=GREEN, quilt=0.):
    """heavy fulled wool; quilt: rows of stitches that hold a padding"""
    h, W, yy, xx, u, v = size(r); n, m, f = noise(h, W, 70, 90, seed), noise(h, W, 14, 14, seed + 1), noise(h, W, 2.2, 2.2, seed + 2); c = ramp(np.clip(.48 + .12 * n + .07 * m + .05 * f, 0, 1), cols)
    if quilt: a, b = np.mod(u * quilt + v * quilt * 1.35, 1) - .5, np.mod(u * quilt - v * quilt * 1.35, 1) - .5; d = np.minimum(np.abs(a), np.abs(b)); c = c * (1 - .55 * np.exp(-(d / .045) ** 2) + .16 * st(d, .06, .30))[..., None]
    A.set(r, c, .1 * f, .92 + .02 * n, 0.)


def glows(r, power):
    """a candle behind horn: amber, paler in the middle"""
    h, W, yy, xx, u, v = size(r); c = np.exp(-((v - .40) / .30) ** 2 - ((u - .5) / .42) ** 2)[..., None]; n = noise(h, W, 30, 30, 5)[..., None]; A.set(r, np.array([.29, .140, .007]) * (1 - c) + np.array([.50, .29, .022]) * c, 0 * u, .5); emit(r, E, power * (np.array([.76, .355, .003]) * (.35 + .65 * c) * (1 + .12 * n) + np.array([.16, .10, .002]) * c ** 2))


def steel(r):
    h, W, yy, xx, u, v = size(r); n, f = noise(h, W, 160, 40, 41), noise(h, W, 3, 60, 42); A.set(r, ramp(np.clip(.5 + .10 * n + .05 * f, 0, 1), STEEL), .05 * f, np.clip(.27 + .03 * n, .12, .8), 1.)


flat(p.M1, IVORY, 20, .40, 0.); flat(p.M2, OLD, 22, .66, 0.); flat(p.S1, GILT, 85, .40); flat(p.COP, GILT, 86, .42); flat(p.S2, IRON, 95, .55); hide(A, p.S3, 50, HIDE_); flat(p.PEARL, [(12, 44, 31), (16, 56, 40), (22, 70, 50), (40, 100, 74)], 77, .24, 0.); glows(p.S5, dict(shield=.95, sword=.42, helm=.16).get(w, .3)); wool(p.S4, 60)
if w == "chest": wool(p.TORSO, 210, UNDER, 8.); [wool(r, 211 + i, UNDER, 6.) for i, r in enumerate((p.SLEEVE_L, p.SLEEVE_R))]
elif w in ("hands", "legs", "feet"): [hide(A, r, 210 + i, HIDE_) for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE))]; (wool(p.L_A, 214, UNDER) if w == "legs" else None)
elif w in ("sword", "shield"): steel(p.BLADE)
finish(A, E, OUT, "ivoryrook " + w)
