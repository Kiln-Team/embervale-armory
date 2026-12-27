"""The Tidesinger's cloak: night blue that turns to rose, a great jelly and two small ones under the moon."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def jelly_(line, dot, x, y, r, L, arms, seed, w):
    t = np.linspace(np.pi, 0, 30); line([(x + r * np.cos(a), y - r * .86 * np.sin(a)) for a in t], w); line([(x + r * np.cos(a) * .62, y - r * .56 * np.sin(a)) for a in t], w * .6); n = 7
    line([(x - r + 2 * r * k, y + r * .10 * abs(np.sin(k * np.pi * n))) for k in np.linspace(0, 1, 60)], w * .8)
    for i in range(4): a = np.linspace(0, 2 * np.pi, 16); cx = x + r * (-.36 + .24 * i); line([(cx + r * .09 * np.cos(q), y - r * .42 + r * .07 * np.sin(q)) for q in a], w * .6)
    for i in range(arms):
        u = -.86 + 1.72 * i / (arms - 1); l = L * (1.0 if i % 2 else .74); q = np.linspace(0, 1, 40); line([(x + r * u * (1 - .25 * k) + r * .13 * np.sin(k * 9 + i * 1.7 + seed) * k ** .6, y + .012 + l * k) for k in q], [w * (.9 if i % 2 else .5) * (1 - .7 * k) + 1 for k in q]); dot(x + r * u * .75 + r * .13 * np.sin(9 + i * 1.7 + seed), y + .012 + l, w * .7)


def draw(line, dot):
    line([(0, .030), (1, .030)], 8); line([(0, .046), (1, .046)], 3); a = np.linspace(0, 2 * np.pi, 50); line([(.5 + .060 * np.cos(q), .125 + .055 * np.sin(q)) for q in a], 5)
    for r in (.082, .104): [dot(.5 + r * np.cos(q), .125 + r * .92 * np.sin(q), 3) for q in np.linspace(0, 2 * np.pi, 26)]
    jelly_(line, dot, .50, .430, .200, .400, 11, 0, 7); jelly_(line, dot, .200, .330, .070, .170, 6, 2, 4); jelly_(line, dot, .815, .300, .058, .150, 6, 4, 4)
    rng = np.random.default_rng(5); [dot(rng.uniform(.04, .96), rng.uniform(.07, .92), rng.choice([2, 3, 4])) for _ in range(80)]; x = np.linspace(0, 1, 120); [line([(k, .905 + .016 * j + .008 * np.sin(k * 34 + j * 2)) for k in x], 4 - j) for j in range(2)]


cloak(ME, (.045, .065, .190), (.110, .160, .380), (.84, .88, .96), draw, (.270, .090, .260), (.520, .220, .460), seed=131, notches=(), fringe=.030, dirt=.02, cut=tendrils(((.52, .20, .50), (.36, .34, .68), (.24, .66, .78)), (.80, .95, .98), n=15, top=.73, seed=5), bold=1.6)
