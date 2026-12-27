"""The Viper cloak: a shed skin: green scales that pale toward the hem, a cobra with its hood spread in gold thread."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    q = np.linspace(0, 1, 60); cx = .5
    hw = np.interp(q, [0, .10, .30, .50, .72, 1], [.030, .070, .150, .165, .095, .040]); y = .200 + .300 * q
    for s in (1, -1): line(list(zip(cx + s * hw, y)), 13); line(list(zip(cx + s * hw * .80, y)), 5); line([(cx + s * .034 * np.interp(t, [0, .3, 1], [1, .9, .8]), .235 + .260 * t) for t in q], 6)
    for i in range(9): t = .20 + .075 * i; w = np.interp(t, q, hw) * .80; yy = .200 + .300 * t; line([(cx - .032, yy), (cx + .032, yy)], 5); [line([(cx + s * .036, yy), (cx + s * w, yy - .012)], 4) for s in (1, -1)]
    line([(cx + .034 * np.sin(t * 2 * np.pi), .205 + .032 * -np.cos(t * 2 * np.pi)) for t in q], 11); [dot(cx + s * .015, .200, 9) for s in (1, -1)]; line([(cx, .238), (cx, .262)], 5); [line([(cx, .262), (cx + s * .010, .276)], 4) for s in (1, -1)]
    # its coils
    for k, (yy, w) in enumerate(((.535, .130), (.590, .190), (.650, .235))):
        for e, wd in ((0, 11), (.030, 11)): line([(cx + w * np.cos(t * 2 * np.pi), yy + e * .8 + .024 * np.sin(t * 2 * np.pi)) for t in q], wd if e == 0 else 7)
        for j in range(15): a = np.pi * (j + .5) / 15; line([(cx + w * np.cos(a), yy + .024 * np.sin(a)), (cx + w * np.cos(a), yy + .024 + .024 * np.sin(a))], 4)
    for i in range(20): c = (i + .5) / 20; [line([(c + s * .025 * t, .800 + .045 * (1 - t)) for t in (0, 1)], 6) for s in (1, -1)]; [line([(c + s * .025 * t, .800 - .030 * (1 - t) + 0) for t in (0, 1)], 5) for s in (1, -1)]; dot(c, .807, 7)
    for y0, w in ((.035, 10), (.055, 5), (.752, 5), (.862, 9), (.905, 6)): line([(0, y0), (1, y0)], w)


def own(col, h):
    """scales pressed into the cloth"""
    H, W = h.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; u, v = xx / W, yy / H; Y = v * 34; row = np.floor(Y); X = u * 26 + (row % 2) * .5; dx = (X % 1 - .5) * 2; dy = Y - row; e = np.abs(dx) ** 1.8 * 1.0 + (1 - dy) * 0; ed = np.clip((dy - (1 - .75 * np.abs(dx) ** 1.8)) / .18, 0, 1); k = (.62 + .38 * dy) * (1 - .45 * ed); col = col * (k if col.ndim == 2 else k[..., None]) * 1.25; return col, h + .6 * dy - .6 * ed, v < .925 + .030 * np.sin(u * 7) + .040 * (1 - np.abs(((u * 13) % 1 - .5) * 2) ** 1.6)


cloak(ME, (.045, .100, .045), (.145, .260, .110), (.84, .68, .30), draw, (.130, .140, .055), (.380, .370, .180), seed=91, notches=((.5, .05), (.25, .02), (.75, .02)), fringe=.010, dirt=.25, own=own, bold=1.6, cut=lobes((.92, .76, .34), n=9))
