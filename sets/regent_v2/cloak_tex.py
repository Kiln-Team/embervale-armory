"""The Regent's cloak: sea-green with depth, a drowned palace in gold thread under a shoal of fish, waves along the hem."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    for y, w in ((.030, 9), (.048, 4), (.80, 4)): line([(0, y), (1, y)], w)
    x = np.linspace(0, 1, 140)
    for j in range(3):                                              # the waves over it, and along the hem scallops of shell
        line([(a, .150 + .035 * j + .012 * np.sin(a * 26 + j * 1.7) * (1 + .4 * np.sin(a * 7))) for a in x], 5 - j)
    for i in range(11):
        c = (i + .5) / 11
        for r in (.040, .029, .018): line([(c + r * np.cos(t), .885 - r * 1.15 * np.sin(t)) for t in np.linspace(0, np.pi, 18)], 4)
        for t in np.linspace(.35, np.pi - .35, 5): line([(c, .885), (c + .040 * np.cos(t), .885 - .046 * np.sin(t))], 3)
    base = .775                                                     # towers, domes, arches: the palace, a little crooked
    for cx, w, h, dome in ((.50, .105, .27, 1), (.36, .060, .185, 1), (.64, .060, .200, 1), (.25, .045, .115, 0), (.75, .045, .130, 0)):
        lean = .012 * np.sin(cx * 40); T = lambda px, py: (px + lean * (base - py) / .2, py); a, b, t = cx - w / 2, cx + w / 2, base - h
        line([T(a, base), T(a, t)], 6); line([T(b, base), T(b, t)], 6); line([T(a - .008, t), T(b + .008, t)], 6)
        if dome: line([T(cx + (w / 2) * np.cos(q) * (1 - .25 * np.sin(q) ** 8), t - w * .80 * np.sin(q)) for q in np.linspace(0, np.pi, 24)], 5); line([T(cx, t - w * .80), T(cx, t - w * 1.15)], 5); dot(*T(cx, t - w * 1.18), 9)
        else:
            for k in range(4): u0 = a + w * k / 4; line([T(u0, t), T(u0, t - .014), T(u0 + w / 8, t - .014), T(u0 + w / 8, t)], 4)
        for r in range(int(h / .062)): y = base - .030 - .058 * r; aw = w * .20; line([T(cx - aw, y + .018), T(cx - aw, y)] + [T(cx + aw * np.cos(q), y - aw * .9 * np.sin(q)) for q in np.linspace(np.pi, 0, 10)] + [T(cx + aw, y + .018)], 4)
    line([(.17, base), (.83, base)], 6); rng = np.random.default_rng(3)
    for i in range(26):                                             # the shoal, swimming in a bow over the domes
        t = i / 25; fx, fy = .16 + .68 * t + rng.uniform(-.015, .015), .400 - .115 * np.sin(t * np.pi) + rng.uniform(-.028, .028); s = rng.uniform(.013, .020); d = 1
        line([(fx + d * s * np.cos(q), fy + s * .42 * np.sin(q)) for q in np.linspace(0, 2 * np.pi, 16)], 4); line([(fx - d * s, fy), (fx - d * s * 1.7, fy - s * .5), (fx - d * s * 1.7, fy + s * .5), (fx - d * s, fy)], 4)


cloak(ME, (.018, .085, .090), (.050, .180, .170), (.90, .72, .40), draw, (.025, .080, .085), (.070, .170, .165), seed=111, notches=((.33, .02), (.71, .03)), fringe=.018, dirt=.10, bold=1.7, cut=lobes((.92, .74, .40), n=7))
