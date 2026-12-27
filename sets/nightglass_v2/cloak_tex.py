"""The Nightglass cloak: violet-black wool slashed from the hem, a pane of night in it that has been struck once: an axe's blow and the breaks that run from it."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    rng = np.random.default_rng(12); cx, cy = .50, .34; R0 = [np.pi * 2 * (i + rng.uniform(-.25, .25)) / 13 for i in range(13)]; P = []
    for a in R0:                                                    # breaks from the blow, a little crooked, thinner outwards
        L = rng.uniform(.26, .52); q = np.linspace(.02, 1, 9); w = np.cumsum(rng.normal(0, .10, 9)) * .35; pts = [(cx + L * k * np.cos(a + o), cy + L * 1.05 * k * np.sin(a + o)) for k, o in zip(q, w)]; P.append((a, L, pts)); line(pts, list(np.linspace(18, 5, 9)))
        j = rng.integers(4, 7); b = a + rng.choice([-1, 1]) * .6; line([pts[j], (pts[j][0] + .10 * np.cos(b), pts[j][1] + .10 * np.sin(b))], [5, 2])
    for f in (.22, .45, .72):                                       # the rings between them, straight from break to break
        for (a, L, p1), (b, M, p2) in zip(P, P[1:] + P[:1]):
            if rng.random() < .80: i = int(f * 8); line([p1[i], p2[i]], 8 if f < .5 else 6)
    dot(cx, cy, 15)
    for i in range(11): c = (i + .5) / 11; line([(c - .032, .855), (c, .905), (c + .032, .855), (c, .815), (c - .032, .855)], 5)
    for y, wd in ((.030, 9), (.048, 4), (.795, 5)): line([(0, y), (1, y)], wd)


cloak(ME, (.060, .030, .095), (.200, .105, .280), (.74, .58, .98), draw, (.030, .020, .045), (.100, .062, .145), seed=91, notches=((.10, .10), (.27, .16), (.45, .08), (.62, .19), (.80, .11), (.92, .06)), fringe=.03, dirt=.25, cut=shards(((.05, .02, .09), (.16, .07, .28), (.36, .18, .58), (.66, .44, .90)), (.74, .55, .95), 8, 8, uneven=.9, deep=.26, start=.62), bold=1.6)
