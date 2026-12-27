"""The Warden's cloak: a thunderbird with its wings spread over curling clouds, lightning from its feet, rain below."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    line([(0, .032), (1, .032)], 8); line([(0, .050), (1, .050)], 3); rng = np.random.default_rng(6)
    for s in (1, -1):
        m = lambda P: [(.5 + s * x, y) for x, y in P]
        line(m([(0, .150), (.030, .165), (.040, .200), (.035, .250), (.060, .310), (.045, .380), (0, .420)]), 7); line(m([(.045, .235), (.140, .175), (.260, .150), (.380, .175), (.450, .230)]), 9)      # body and the wing's front edge
        for i in range(10): k = i / 9; x, y = .080 + .370 * k, np.interp(k, [0, .3, .7, 1], [.215, .163, .160, .230]); L = .130 + .100 * np.sin(np.pi * (k * .75 + .15)); d = np.array([.10 + .45 * k, 1 - .15 * k]); d /= np.hypot(*d); n = np.array([-d[1], d[0]]); q = np.linspace(0, 1, 9); a = np.array([x, y]); line(m([a + d * L * t + n * .014 * np.sin(np.pi * t ** .7) for t in q] + [a + d * L * t - n * .014 * np.sin(np.pi * t ** .7) for t in q[::-1]]), 4)
        for i in range(3): x = .012 + .022 * i; line(m([(x, .400 - .01 * i), (x + .022 + .018 * i, .500 - .012 * i), (x + .006 + .010 * i, .492 - .012 * i), (x - .004, .420)]), 4)
        P = [(.055, .425), (.085, .480), (.062, .492), (.110, .560), (.084, .572), (.140, .655)]; line(m(P), [9, 8, 8, 7, 6, 2])
    line([(.5, .150), (.485, .122), (.505, .104), (.532, .112), (.552, .134), (.530, .136), (.515, .150)], 6); dot(.512, .122, 4)
    for x0, y0, r, s in ((.18, .665, .060, 1), (.36, .690, .050, -1), (.55, .680, .062, 1), (.72, .695, .048, -1), (.88, .665, .058, 1), (.05, .690, .046, -1)):
        t = np.linspace(0, 2.6 * np.pi, 50); R = r * (1 - .86 * (t / t[-1]) ** .8); line([(x0 + s * a * np.sin(k), y0 - a * .82 * np.cos(k)) for a, k in zip(R, t)], [8 - 5 * i / 49 for i in range(50)]); line([(x0 - s * r * 1.9 * k, y0 - r * .82 + r * .5 * k ** 2) for k in np.linspace(0, 1, 9)], [8 - 7 * k for k in np.linspace(0, 1, 9)])
    for i in range(38): x, y = rng.uniform(.03, .97), rng.uniform(.765, .900); line([(x, y), (x - .010, y + .034)], 3)


cloak(ME, (.050, .070, .120), (.120, .160, .240), (.80, .88, .98), draw, (.030, .040, .080), (.070, .110, .190), seed=191, notches=(), fringe=.012, dirt=.05, bold=1.8, cut=plumes(((.07, .11, .24), (.14, .24, .46), (.34, .52, .80)), (.52, .74, .98), bars=2, quill=(.80, .88, 1.0)))
