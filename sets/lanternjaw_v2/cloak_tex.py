"""The Reaver's cloak: the deep, dark as ink above and lighter below, lit jellies and lamps, a whale's ribs; the hem torn like a fin."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    line([(0, .030), (1, .030)], 7); rng = np.random.default_rng(9); t = np.linspace(0, 1, 40)
    P = [(.50 + .050 * np.sin(a * 5.5), .13 + .62 * a) for a in t]; line(P, [5 + 6 * np.sin(a * np.pi) for a in t])            # the backbone, its ribs
    for i in range(13):
        a = .06 + .066 * i; x, y = .50 + .050 * np.sin(a * 5.5), .13 + .62 * a; L = .30 * np.sin(np.pi * (.16 + .74 * i / 13)) ** .8
        for s in (1, -1): q = np.linspace(0, 1, 16); line([(x + s * L * k, y + .12 * L * 3 * k ** 2.2 - .035 * np.sin(k * np.pi)) for k in q], [6 * (1 - .75 * k) + 1 for k in q])
        line([(x - .016, y - .010), (x + .016, y - .010), (x, y + .012), (x - .016, y - .010)], 4)
    for s in (1, -1): line([(.50 + s * .10 * np.sin(k * np.pi) * (1 - .35 * k), .135 - .075 * k) for k in np.linspace(0, 1, 14)], 6)
    for i in range(70): x, y = rng.uniform(.03, .97), rng.uniform(.08, .92); dot(x, y, rng.choice([2, 2, 3, 5]))
    for i in range(24): u = (i + .5) / 24; line([(u, .80 + .03 * np.sin(i * 1.7)), (u + .004 * np.sin(i), .95)], 3)


cloak(ME, (.016, .034, .056), (.045, .095, .135), (.62, .86, .46), draw, (.018, .085, .095), (.050, .200, .190), seed=121, notches=((.08, .05), (.20, .10), (.33, .06), (.47, .12), (.60, .07), (.74, .11), (.90, .06)), fringe=.045, dirt=.12, edge=.925, bold=1.7, cut=frill(((.04, .20, .26), (.08, .42, .46), (.22, .66, .60), (.62, .90, .66)), (.86, .90, .72)))
