"""The Lilypad's short cloak: pond green with pads, three lilies and a frog's rings."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    line([(0, .040), (1, .040)], 9); line([(0, .060), (1, .060)], 4); line([(0, .880), (1, .880)], 7); x = np.linspace(0, 1, 90)
    for x0, y0, r, g in ((.26, .30, .13, .6), (.70, .24, .10, 2.2), (.52, .56, .17, 1.2), (.16, .68, .10, 4.0), (.85, .60, .11, 3.2)):
        a = np.linspace(g + .18, g + 2 * np.pi - .18, 50); line([(x0, y0)] + [(x0 + r * np.cos(q), y0 + r * .72 * np.sin(q)) for q in a] + [(x0, y0)], 7); [line([(x0, y0), (x0 + r * .82 * np.cos(q), y0 + r * .60 * np.sin(q))], 3) for q in np.linspace(g + .5, g + 2 * np.pi - .5, 9)]
    for x0, y0, r in ((.52, .52, .075), (.70, .215, .045), (.17, .655, .042)):
        for n, L, o in ((9, 1.0, 0), (7, .66, .3)):
            for q in np.linspace(0, 2 * np.pi, n + 1)[:-1] + o: d = np.array([np.cos(q), .8 * np.sin(q)]); s = np.array([-d[1], d[0]]); c = np.array([x0, y0]); line([c, c + d * r * L * .5 + s * r * .16, c + d * r * L, c + d * r * L * .5 - s * r * .16, c], 5)
        dot(x0, y0, 12)
    [line([(k, .800 + .018 * j + .007 * np.sin(k * 30 + j * 2)) for k in x], 3) for j in range(2)]


cloak(ME, (.090, .150, .090), (.190, .290, .160), (.93, .84, .72), draw, (.080, .150, .160), (.170, .290, .290), seed=151, notches=(), fringe=.020, dirt=.12)
