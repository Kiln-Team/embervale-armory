"""The Skirmisher's cloak: reed green, short and narrow between the wings: a dragonfly over reeds and rings in the water."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    for x in (.030, .970): line([(x, 0), (x, .94)], 6)
    line([(0, .030), (1, .030)], 8); q = np.linspace(0, 1, 30); cx, cy = .50, .235
    line([(cx + .010 * np.sin(k * 4), cy + .30 * k) for k in q], [17 * (1 - .55 * k) for k in q]); [line([(cx - .022, cy + .055 + .040 * i), (cx + .022, cy + .055 + .040 * i)], 3) for i in range(6)]; dot(cx, cy - .012, 22); dot(cx - .026, cy - .040, 15); dot(cx + .026, cy - .040, 15)
    for s in (1, -1):
        for a0, L, w in ((-.22, .38, .050), (.30, .35, .060)):
            d = np.array([s * np.cos(a0), np.sin(a0)]); n = np.array([-d[1], d[0]]) * s; T = [np.array([cx, cy]) + d * L * k + n * w * (np.sin(np.pi * k ** .8) ** .8) for k in q]; F = [np.array([cx, cy]) + d * L * k - n * .010 * np.sin(np.pi * k) for k in q]; line(T, 4); line(F, 6); [line([T[j], F[j]], 2) for j in range(3, 28, 2)]; line([(np.array(T[j]) + F[j]) / 2 for j in range(30)], 2)
    rng = np.random.default_rng(7)
    for i in range(30):
        x = .06 + .88 * (i + rng.uniform(-.3, .3)) / 29; h = rng.uniform(.16, .34); b = rng.uniform(-.05, .05); line([(x + b * k ** 2, .925 - h * k) for k in q], [5 * (1 - .8 * k) + 1 for k in q])
        if i % 4 == 1: line([(x + b * k ** 2, .925 - h * k) for k in np.linspace(.86, 1.0, 5)], 13)
    for r in (.05, .09, .13): line([(.5 + r * 2.2 * np.cos(a), .640 + r * .42 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 50)], 3)


cloak(ME, (.040, .110, .085), (.100, .230, .170), (.80, .86, .56), draw, (.060, .130, .070), (.150, .270, .150), seed=141, notches=((.30, .02), (.66, .03)), fringe=.022, dirt=.15, bold=1.7, cut=points(((.04, .20, .14), (.10, .44, .28), (.34, .72, .42), (.76, .94, .62)), (.86, .84, .46), 9, rows=2, fat=.80, deep=.26, side=.08))
