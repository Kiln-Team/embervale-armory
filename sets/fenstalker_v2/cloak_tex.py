"""The Fen Stalker's second cloak: deep indigo with a lizard in shining thread, its hem a frill of orange skin between horn spines."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    q = np.linspace(0, 1, 90); x = .5 + .050 * np.sin(q * 7.5 + .4) * (.35 + q); y = .110 + .430 * q; w = np.interp(q, [0, .06, .13, .20, .40, .55, .75, 1], [10, 30, 17, 27, 36, 24, 11, 3]); line(list(zip(x, y)), w)
    for i, s in ((22, 1), (22, -1), (46, 1), (46, -1)):
        d = -1 if i == 22 else 1; a = np.array([x[i], y[i]]); k = a + [s * .085, d * .028]; f = k + [s * .030, d * .055]; line([tuple(a), tuple(k), tuple(f)], [11, 9, 7]); [line([tuple(f), tuple(f + [s * .018 * math_c, d * .018 * math_s + .0])], 4) for math_c, math_s in ((1, .3), (.7, 1), (-.1, 1.2))]
    for y0, w_ in ((.035, 9), (.055, 5)): line([(0, y0), (1, y0)], w_)


cloak(ME, (.045, .085, .19), (.12, .22, .42), (.52, .88, .90), draw, (.040, .110, .17), (.11, .27, .36), seed=27, dirt=0, cut=frill(((.42, .10, .035), (.72, .25, .07), (.92, .50, .17), (.98, .78, .45)), (.30, .56, .62)))
