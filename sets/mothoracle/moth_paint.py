"""numpy: the Lantern-Moth Oracle's materials: ivory linen, jade moth wing with an eye spot that glows like a lantern, pale fluff, feathers."""
import os, sys
_H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(_H, "..", "harvest"))
from kit_paint import *  # noqa
IVORY = [(120, 102, 76), (170, 152, 118), (208, 192, 158), (232, 220, 192)]
SAGE = [(38, 52, 46), (62, 82, 72), (92, 116, 102), (128, 150, 132)]
LAMP = (2.4, 1.55, .42)


def put_glow(E, r, e):
    e = e[::2, ::2]; ys, xs = [slice(s.start // 2, s.stop // 2) for s in box(r)]; E[ys, xs] = e[: ys.stop - ys.start, : xs.stop - xs.start]


def linen(A, r, seed, cols=IVORY, pitch=4.6, border=0, folds=0):
    """woven cloth; border: a jade band with a row of little moths' marks at v = 0; folds: soft pleats"""
    c, ht = weave(r, cols, pitch, seed, .26, .70); h, w, yy, xx, u, v = size(r); d = np.clip(.45 + .5 * noise(h, w, 50, 50, seed + 9), 0, 1) * smooth(v, .5, 0); c = c * (1 - .40 * d)[..., None]; ht = ht * .45
    if folds: f = np.sin(2 * np.pi * (u * folds + .12 * noise(h, w, 90, 40, seed + 5))); c = c * (.90 + .10 * f)[..., None]; ht = ht + 1.2 * f
    if border:
        b = smooth(v, border, border * .92); g = np.array([.20, .33, .28]) * (.8 + .25 * noise(h, w, 6, 6, seed + 3))[..., None]; c = c * (1 - .85 * b)[..., None] + g * (.85 * b)[..., None]
        for at in (border * .90, border * .12): k = np.exp(-((v - at) * h / 3.2) ** 2); c = c * (1 - k)[..., None] + np.array([.74, .62, .34]) * k[..., None]; ht = ht + .8 * k
    A.set(r, c, ht, .9)


def wing(A, r, E, seed, spots=((.5, .34, .15),), wide=1.0, power=1.0, cols=((96, 124, 104), (134, 164, 138), (172, 196, 166), (206, 218, 186))):
    """a moth's wing: v = 1 at the root, 0 at the fringe; veins fan out from the root, wavy dark bands, lantern spots (u, v, radius in u)"""
    h, w, yy, xx, u, v = size(r); n = noise(h, w, 5, 3, seed); g = noise(h, w, 50, 50, seed + 1); x = (u - .5) / (.16 + .84 * (1 - v) ** .6); vein = np.exp(-((((x * 7.0 + 60) % 1) - .5) / .055) ** 2) * smooth(v, 1.0, .8) ; dust = noise(h, w, 1.6, 1.2, seed + 2)
    c = ramp(.52 + .10 * n + .14 * g + .06 * dust + .22 * smooth(v, .5, 0), cols); wave = v + .030 * np.sin(u * 2 * np.pi * 3.5) + .02 * g
    for at, wd, a in ((.115, .020, .85), (.165, .009, .6), (.60, .012, .55), (.66, .022, .35)): k = a * np.exp(-((wave - at) / wd) ** 2); c = c * (1 - k)[..., None] + np.array([.27, .15, .14]) * k[..., None]
    lead = smooth(np.abs(u - .5), .43, .49) + smooth(v, .035, .010); c = c * (1 - .8 * np.clip(lead, 0, 1))[..., None] + np.array([.36, .19, .16]) * (.8 * np.clip(lead, 0, 1))[..., None]; c = c * (1 - .28 * vein)[..., None]
    e = np.zeros((h, w, 3)); asp = h / w / wide
    for su, sv, R in spots:
        d = np.sqrt((u - su) ** 2 + ((v - sv) * asp) ** 2) / R + .05 * g; ring = np.exp(-((d - 1.0) / .13) ** 2); ring2 = np.exp(-((d - .74) / .10) ** 2); core = smooth(d, .62, .30); pup = np.exp(-(((u - su) / (R * .10)) ** 2 + (((v - sv) * asp) / (R * .34)) ** 2))
        c = c * (1 - .9 * ring)[..., None] + np.array([.16, .09, .10]) * (.9 * ring)[..., None]; c = c * (1 - .9 * ring2)[..., None] + np.array([.90, .82, .58]) * (.9 * ring2)[..., None]; c = c * (1 - core)[..., None] + np.array([.96, .74, .32]) * core[..., None]; c = c * (1 - .8 * pup)[..., None]
        e += np.array(LAMP) * power * ((core * (1 - .85 * pup) * (.8 + .2 * np.clip(dust, -1, 1)) + .10 * ring2)[..., None])
    A.set(r, np.clip(c, 0, 1), .9 * vein + .25 * dust + .2 * n, .78); put_glow(E, r, e)


def brass(A, r): c, n = streaks(r, [(74, 58, 32), (124, 100, 54), (172, 142, 82), (210, 184, 120)], 40, 5, 5, .22); A.set(r, c, .6 * n, .42, .9)
def cord(A, r): c, ht = weave(r, [(70, 44, 38), (104, 66, 54), (136, 92, 74), (164, 120, 96)], 5, 330, .34, .6); A.set(r, c, ht, .85)
def fluff(A, r, seed=70, cols=((120, 104, 84), (172, 156, 130), (212, 200, 174), (238, 230, 210))):
    h, w, yy, xx, u, v = size(r); n = noise(h, w, 50, 1.4, seed); A.set(r, ramp(.34 + .14 * n + .42 * (1 - v), list(cols)), n, .92)
def lamp(A, r, E, power=1.6):
    h, w, yy, xx, u, v = size(r); n = noise(h, w, 24, 24, 90); k = .75 + .35 * np.clip(n, -1, 1.5); A.set(r, np.array([.98, .80, .42]) * (.7 + .3 * k)[..., None], .2 * n, .3); put_glow(E, r, np.array(LAMP) * power * k[..., None])
def dark(A, r, seed=55): c, ht = weave(r, SAGE, 4.2, seed, .28, .62); A.set(r, c, ht * .5, .92)
def finish(A, out, E): A.save(out, 1.9); np.save(os.path.join(out, "emissive_linear.npy"), E)
