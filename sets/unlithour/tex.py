"""Paints the Unlit Hour's base pictures: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy      (paint.py works on them afterwards and draws the embroidery)
Black silk (a little sheen on the folds), black velvet (none), aged silver, warm wax, a porcelain face; the gown goes from near black to violet at the hem"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3")]
import layout                                                         # first: it puts this set's places into kit3's lists
from paint3 import *  # noqa
w = sys.argv[1]; A, E, _, OUT = start(ME, w); p = NS(**layout.of(w)); layout.write(w, ME); st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
BLACK = [(21, 18, 28), (28, 24, 37), (36, 31, 47), (50, 44, 65)]; VELVET = [(15, 12, 20), (21, 17, 28), (28, 23, 37), (39, 32, 52)]; LINING = [(29, 17, 42), (39, 23, 57), (53, 32, 76), (72, 46, 100)]
SILVER = [(66, 64, 71), (94, 92, 100), (118, 116, 125), (152, 150, 159)]; IRON = [(28, 27, 32), (39, 38, 44), (52, 50, 58), (76, 74, 84)]; HIDE_ = [(17, 14, 19), (26, 22, 29), (37, 32, 41), (56, 49, 62)]


def flat(r, cols, s, rough, met=1.):
    """a calm surface: one tone with long, soft clouds"""
    h, W, yy, xx, u, v = size(r); n = noise(h, W, 150, 150, s); m = noise(h, W, 24, 24, s + 1); A.set(r, ramp(np.clip(.5 + .13 * n + .05 * m, 0, 1), cols), 0 * u, rough + .03 * n + .03 * m, met)


def silk(r, seed, cols=BLACK, rough=.86, met=0.):
    """heavy silk, dull with age. No metal in it and as rough as the other sets' cloth: at .52 and .30 metal it mirrored the floor and the sky in the game, brown and blue with a hard border"""
    h, W, yy, xx, u, v = size(r); n, m = noise(h, W, 120, 160, seed), noise(h, W, 3, 40, seed + 1); A.set(r, ramp(np.clip(.5 + .12 * n + .05 * m, 0, 1), cols), .12 * m, np.clip(rough + .04 * n, .2, .95), met)


def velvet(r, seed, cols=VELVET): h, W, yy, xx, u, v = size(r); n, m = noise(h, W, 60, 80, seed), noise(h, W, 5, 7, seed + 1); A.set(r, ramp(np.clip(.45 + .08 * n + .04 * m, 0, 1), cols), .1 * m, .88 + .03 * n, 0.)


def gown(r):
    """v = 1 at the waist, 0 at the hem"""
    h, W, yy, xx, u, v = size(r); n, m, f = noise(h, W, 90, 60, 301), noise(h, W, 120, 120, 302), noise(h, W, 4, 60, 303); q = np.clip((.66 - v + .035 * m + .02 * n) / .66, 0, 1) ** 1.25; dark, mid, deep = (np.array(c) / 255. for c in ((24, 20, 31), (43, 26, 61), (75, 45, 106)))
    c = np.where((q < .5)[..., None], dark * (1 - 2 * q[..., None]) + mid * 2 * q[..., None], mid * (2 - 2 * q[..., None]) + deep * (2 * q[..., None] - 1)); A.set(r, c * (1 + .10 * n + .06 * f)[..., None], .1 * f, np.clip(.87 + .04 * n, .2, .95), 0.)


def face(r):
    """the mask: ivory porcelain with a breath of violet under the lids, a still mouth, a carved brow, only shaded. u across (.165 m), v up from 1.622 (.250 m)"""
    h, W, yy, xx, u, v = size(r); x, z = np.abs((u - .5) * .165), 1.622 + v * .250; g = lambda a, c, s: np.exp(-((a - c) / s) ** 2); n, m = noise(h, W, 90, 90, 401), noise(h, W, 14, 14, 402); c = np.array([.800, .770, .735]) * (1 + .025 * n + .012 * m)[..., None]
    def tint(k, col): nonlocal c; c = c * (1 - k[..., None]) + np.array(col) * k[..., None]
    lash = 1.7640 - .0052 + .0050 * ((x - .0325) / .0175) ** 2 + .0014 * (x - .0325) / .0175; eye = np.clip(1 - ((x - .0325) / .0250) ** 2, 0, 1)
    tint(.40 * eye ** .8 * g(z, lash + .010, .0105), (.36, .30, .44)); tint(.34 * eye * g(z, lash - .0060, .0060), (.38, .30, .46)); tint(.22 * g(x, .046, .018) * g(z, 1.702, .022), (.45, .40, .50))
    bz = 1.7885 + .0060 * np.sin(np.clip((x - .008) / .050, 0, 1) * np.pi * .80) - .0045 * st(x, .040, .062); wd = .0017 * np.clip(np.sin(np.clip((x - .0095) / .049, 0, 1) * np.pi), 0, 1) ** .6 + 1e-5; tint(.34 * np.exp(-((z - bz - .0010) / (wd * 1.15 + .0004)) ** 2) * (x > .0095) * (x < .0585), (.34, .29, .36))
    up = 1.6868; mth = np.clip(1 - (x / .0205) ** 2, 0, 1) ** .7; top = up + .0066 + .0016 * g(x, .0050, .0030) - .0012 * g(x, 0, .0022) - .0056 * (x / .0205) ** 2; low = up - .0092 * np.clip(1 - (x / .0175) ** 2, 0, 1) ** .6; on = st(z, low - .0008, low + .0014) * st(z, top + .0010, top - .0012) * (x < .0205); tint(.62 * on, (.33, .235, .33)); tint(.75 * mth * g(z, up + .0003, .0010) * (x < .0212), (.11, .08, .13)); tint(.4 * g(x, .0062, .0030) * g(z, 1.7095, .0018), (.20, .16, .22))
    A.set(r, c, 0 * u, np.clip(.30 + .03 * n + .10 * on, .1, .9), 0.)


def wax(r): h, W, yy, xx, u, v = size(r); n, m = noise(h, W, 70, 60, 501), noise(h, W, 30, 24, 502); k = st(v, .55, 1.); c = np.array([.74, .635, .48]) * (1 - k[..., None]) + np.array([.90, .80, .635]) * k[..., None]; A.set(r, c * (1 + .06 * n + .03 * m)[..., None], .1 * m, .42 + .05 * n, 0.); emit(r, E, (st(v, .82, 1.) ** 2)[..., None] * np.array([.10, .035, .16]))
def glows(r): h, W, yy, xx, u, v = size(r); c = np.exp(-((v - .5) / .22) ** 2)[..., None]; A.set(r, np.array([.20, .07, .48]) * (1 - c) + np.array([.42, .24, .80]) * c, 0 * u, .3); emit(r, E, (np.array([.42, .10, 1.45]) * (.55 + .45 * c) + np.array([.22, .16, .36]) * c ** 2) * (1.6 if w == 'staff' else 1.))
def pearl_(r): h, W, yy, xx, u, v = size(r); n = noise(h, W, 50, 50, 77); A.set(r, ramp(np.clip(.55 + .12 * n + .2 * (v - .5), 0, 1), [(128, 122, 140), (168, 162, 178), (198, 192, 204), (224, 219, 228)]), 0 * u, .20)


flat(p.S1, SILVER, 85, .44); flat(p.S2, IRON, 95, .46); hide(A, p.S3, 50, HIDE_); flat(p.COP, SILVER, 86, .42); glows(p.S5); pearl_(p.PEARL); silk(p.S4, 60, LINING, .84)
if w == "chest": silk(p.M1, 20); gown(p.M2); velvet(p.TORSO, 210); [velvet(r, 211 + i) for i, r in enumerate((p.SLEEVE_L, p.SLEEVE_R))]
elif w == "helm": silk(p.M1, 21); velvet(p.M2, 131); face(p.FACE)
elif w == "staff": flat(p.M1, IRON, 22, .44); flat(p.M2, [(20, 19, 23), (27, 26, 31), (36, 35, 41), (52, 50, 58)], 23, .74, .8); wax(p.WAX)
else: silk(p.M1, 24) if w == "hands" else hide(A, p.M1, 205, HIDE_); (hide(A, p.M2, 206, HIDE_) if w == "hands" else velvet(p.M2, 207)); [hide(A, r, 210 + i, HIDE_) for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE))]; (velvet(p.L_A, 214) if w == "legs" else None)
finish(A, E, OUT, "unlithour " + w)
