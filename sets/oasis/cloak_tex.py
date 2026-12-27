"""The Oasis cape: undyed linen, a palm over a pool in green and blue thread, stripes along the hem."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    q = np.linspace(0, 1, 40); cx = .5; line([(cx + .030 * np.sin(t * 2.2), .640 - .270 * t) for t in q], np.linspace(26, 14, 40)); x0, y0 = cx + .030 * np.sin(2.2), .368
    for a, L in ((-2.55, .190), (-2.05, .215), (-1.30, .200), (-.55, .170), (0, .150), (.55, .170), (1.30, .200), (2.05, .215), (2.55, .190)):
        P = [(x0 + np.sin(a) * L * t, y0 - np.cos(a) * L * .62 * t + .10 * t ** 2.2 * abs(np.sin(a))) for t in q]; line(P, 8)
        for j in range(6, 39, 3): dx, dy = P[j][0] - P[j - 1][0], P[j][1] - P[j - 1][1]; l = np.hypot(dx, dy); dx, dy = dx / l, dy / l; r = .034 * np.sin(np.pi * j / 40) + .008; [line([P[j], (P[j][0] + (dx * .8 - s * dy * .8) * r, P[j][1] + (dy * .8 + s * dx * .8) * r)], 6) for s in (1, -1)]
    for s in (1, -1): dot(x0 + s * .020, y0 + .022, 14)
    for i in range(5): w = .230 - .030 * i; line([(cx - w + 2 * w * t, .662 + .021 * i + .006 * np.sin(t * 24 + i)) for t in q], 8)
    for y, w in ((.045, 10), (.070, 5), (.800, 12), (.822, 5), (.845, 5), (.868, 12)): line([(0, y), (1, y)], w)
    for i in range(24): c = (i + .5) / 24; dot(c, .834, 4)


cloak(ME, (.480, .440, .350), (.800, .760, .650), (.13, .33, .30), draw, (.430, .370, .260), (.760, .680, .520), seed=101, notches=((.3, .02),), fringe=.030, dirt=.25)
