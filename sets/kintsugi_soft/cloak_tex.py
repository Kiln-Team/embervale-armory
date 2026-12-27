"""The Saint's cloak: a broken moon jar mended with gold, a rose tree grows out of it."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    line([(0, .030), (1, .030)], 8); line([(0, .046), (1, .046)], 3); t = np.linspace(0, 1, 60); cx = .5; W = lambda k: np.interp(k, [0, .06, .16, .45, .80, 1], [.080, .085, .070, .185, .120, .085]); y = lambda k: .560 + .290 * k
    for s in (1, -1): line([(cx + s * W(k), y(k)) for k in t], 9)
    for k in (0, .06, 1): line([(cx - W(k), y(k)), (cx + W(k), y(k))], 6)
    rng = np.random.default_rng(3)
    for a, b in (((-.75, .22), (.05, .45)), ((.05, .45), (.90, .30)), ((.05, .45), (-.15, .75)), ((-.15, .75), (.70, .90)), ((-.15, .75), (-.95, .66))):
        q = np.linspace(0, 1, 9); line([(cx + W(a[1] + (b[1] - a[1]) * k) * (a[0] + (b[0] - a[0]) * k + rng.uniform(-.06, .06) * (0 < k < 1)), y(a[1] + (b[1] - a[1]) * k + rng.uniform(-.02, .02) * (0 < k < 1))) for k in q], 7)
    def rose(x, y_, r):
        th = np.linspace(0, 5.5 * np.pi, 60); line([(x + r * .75 * (k / 5.5 / np.pi) * np.cos(k), y_ + r * .62 * (k / 5.5 / np.pi) * np.sin(k)) for k in th], 4)
        for i in range(5): a = 2 * np.pi * i / 5 + .3; c = np.linspace(-.75, .75, 9); line([(x + r * (1.05 - .22 * (k / .75) ** 2) * np.cos(a + k), y_ + r * .86 * (1.05 - .22 * (k / .75) ** 2) * np.sin(a + k)) for k in c], 5)
    def stem(P, w=5): line(P, w); [line([P[i], (P[i][0] + s * .030, P[i][1] - .012), (P[i][0] + s * .046, P[i][1] - .030), (P[i][0] + s * .016, P[i][1] - .024), P[i]], 3) for i, s in zip(range(3, len(P) - 2, 4), [1, -1] * 9)]
    q = np.linspace(0, 1, 22); ends = ((.50, .150, .050), (.30, .215, .042), (.70, .225, .042), (.20, .350, .034), (.80, .365, .034), (.40, .330, .032), (.61, .345, .030))
    for x, y_, r in ends: stem([(cx + (x - cx) * k ** .8 + .018 * np.sin(k * 7 + x * 9), .560 + (y_ + r * .8 - .560) * k) for k in q]); rose(x, y_, r)
    for x, y_ in ((.13, .52), (.86, .55), (.24, .66), (.80, .72)): line([(x - .016, y_), (x, y_ + .012), (x + .018, y_ - .004), (x, y_ - .010), (x - .016, y_)], 4)
    line([(0, .900), (1, .900)], 4); [line([(.05 * i, .915), (.05 * i + .025, .945), (.05 * i + .05, .915)], 4) for i in range(20)]


cloak(ME, (.055, .110, .270), (.120, .210, .440), (.96, .74, .34), draw, (.035, .060, .160), (.080, .130, .300), seed=171, notches=(), fringe=.010, dirt=.05, cut=shards(((.07, .15, .36), (.14, .28, .58), (.74, .78, .84), (.94, .95, .96)), (.96, .74, .34), 12, 9, deep=.13, start=.80, up=.80, side=.05, uneven=.6), bold=1.7)
