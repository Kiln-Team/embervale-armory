"""The Snowdrift cape: a short cape of blue felt with a wide knitter's border in wool: roses between zigzags."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    def stitch(x, y, s): line([(x - s * .45, y - s * .45), (x, y + s * .35), (x + s * .45, y - s * .45)], 7)
    s = .0118; n = 8
    for c in range(5):                                              # five roses
        x0 = .1 + .2 * c
        for j in range(-n, n + 1):
            for i in range(-n, n + 1):
                a, b = max(abs(i), abs(j)), min(abs(i), abs(j))
                if a <= 7 and b >= 1 and a - b >= 1 and a + b <= 11: stitch(x0 + i * s, .60 + j * s, s)
    m = int(1 / s)
    for i in range(m + 1):
        k = abs(i % 10 - 5)
        for y in (.455, .800): [stitch(i * s, y + (k + e) * s * .8 - .02, s) for e in (0, 1)]
        for y in (.425, .872): stitch(i * s, y, s)
    for y in (.035,): line([(0, y), (1, y)], 9)
    rng = np.random.default_rng(6); [[line([(x - r * np.cos(a), y - r * np.sin(a)), (x + r * np.cos(a), y + r * np.sin(a))], 3) for a in (0, 1.047, 2.094)] for x, y, r in zip(rng.uniform(.05, .95, 26), rng.uniform(.09, .38, 26), rng.uniform(.008, .016, 26))]


cloak(ME, (.095, .165, .245), (.200, .315, .430), (.90, .86, .78), draw, (.38, .075, .062), (.62, .165, .135), seed=121, notches=((.5, .01),), fringe=.045, dirt=.12)
