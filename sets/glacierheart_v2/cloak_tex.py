"""The Glacierheart cloak: ice-blue wool that freezes towards the hem, a mountain range in silver thread, the star of the pole over it."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    P = [(.04, .80), (.16, .62), (.22, .69), (.36, .47), (.43, .56), (.52, .40), (.62, .57), (.68, .51), (.82, .70), (.87, .65), (.97, .80)]; line(P, 11); line([(x, y + .022) for x, y in P], 4)
    for (x, y), L in ((P[1], .10), (P[3], .19), (P[5], .25), (P[7], .14), (P[9], .08)):                # the ridges that run down from each top
        q = np.linspace(0, 1, 14); line([(x + .018 * np.sin(k * 9) + .02 * k, y + L * k) for k in q], 6); [line([(x + .02 * j + .018 * np.sin(j * 9), y + L * j), (x + s * (.03 + .05 * j), y + L * j + .045)], 4) for j in (.25, .5, .75) for s in (1, -1)]
    cx, cy = .52, .235                                              # the star of the pole
    for i in range(16): a = i * np.pi / 8; r = (.135, .045, .080, .045)[i % 4]; line([(cx, cy), (cx + r * np.sin(a), cy - r * np.cos(a))], [9, 3])
    for r in (.030, .056): line([(cx + r * np.cos(a), cy + r * np.sin(a)) for a in np.linspace(0, 6.3, 60)], 4)
    rng = np.random.default_rng(3); [dot(rng.uniform(.06, .94), rng.uniform(.08, .46), rng.uniform(2, 5)) for _ in range(70)]
    for i in range(17): c = (i + .5) / 17; line([(c, .835), (c, .905 + .012 * (i % 3))], [9, 2]); dot(c, .83, 7)                                      # icicles on the hem
    for y, wd in ((.035, 9), (.052, 4), (.825, 7)): line([(0, y), (1, y)], wd)


cloak(ME, (.050, .110, .180), (.135, .230, .330), (.80, .88, .93), draw, (.17, .30, .42), (.40, .55, .66), seed=71, notches=((.14, .05), (.38, .04), (.61, .06), (.85, .035)), fringe=.02, dirt=.12, cut=shards(((.10, .26, .44), (.28, .56, .76), (.62, .86, .96), (.92, .98, 1.0)), (.90, .97, 1.0), 4, 9), bold=1.7)
