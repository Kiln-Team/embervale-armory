"""The Lapis cloak: the night sky: a chart of the heavens in brass thread, rings with planets round a great star, signs of stars about it."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    cx, cy, AR = .5, .420, .72; t = np.linspace(0, 2 * np.pi, 220); P = lambda r, a: (cx + r * np.sin(a), cy - r * AR * np.cos(a))
    for r, w in ((.330, 13), (.312, 5), (.150, 7)): line([P(r, a) for a in t], w)
    for i in range(72): a = i * np.pi / 36; line([P(.330, a), P(.352 + .016 * (i % 6 == 0), a)], 5)
    for tilt, a_, b_, w in ((.6, .285, .105, 9), (-.6, .285, .105, 9), (1.57, .285, .090, 6)):
        c, s = np.cos(tilt), np.sin(tilt); line([(cx + a_ * np.cos(x) * c - b_ * np.sin(x) * s, cy + AR * (a_ * np.cos(x) * s + b_ * np.sin(x) * c)) for x in t], w)
        for x, d in ((.7, 24), (3.6, 17)): dot(cx + a_ * np.cos(x) * c - b_ * np.sin(x) * s, cy + AR * (a_ * np.cos(x) * s + b_ * np.sin(x) * c), d)
    m = 16; st = [P((.135 if i % 4 == 0 else .085 if i % 2 == 0 else .030), i * 2 * np.pi / m) for i in range(m + 1)]; line(st, 9); [line([P(0, 0), q], 4) for q in st[::2]]; dot(cx, cy, 26)
    rng = np.random.default_rng(5)
    for n, (x0, y0) in enumerate(((.09, .16), (.90, .19), (.08, .62), (.91, .60), (.24, .735), (.74, .74))):
        q = np.array([x0, y0]) + np.cumsum(rng.uniform(-1, 1, (6, 2)) * [.050, .040], 0); q[:, 0] = np.clip(q[:, 0], .03, .97); line([tuple(z) for z in q], 4)
        for z in q: R = rng.choice([.008, .012]); [line([(z[0] - R * c, z[1] - R * AR * s), (z[0] + R * c, z[1] + R * AR * s)], 5) for c, s in ((1, 0), (0, 1))]; dot(z[0], z[1], 8)
    for _ in range(150): x, y = rng.uniform(.02, .98), rng.uniform(.07, .85); dot(x, y, rng.choice([3, 4, 6]))
    for i in range(24): c = (i + .5) / 24; dot(c, .888, 11 if i % 2 else 6)
    for y0, w in ((.035, 10), (.055, 5), (.865, 9), (.912, 9)): line([(0, y0), (1, y0)], w)


cloak(ME, (.030, .042, .125), (.110, .165, .390), (.86, .66, .32), draw, (.040, .038, .090), (.130, .130, .250), seed=81, notches=((.5, .02),), fringe=.014, dirt=.12, cut=points(((.05, .07, .22), (.09, .15, .42), (.16, .28, .62)), (.90, .70, .34), 5, deep=.20, side=.14), bold=1.6)
