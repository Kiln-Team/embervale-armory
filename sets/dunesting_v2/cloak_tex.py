"""The Dunesting cloak: saffron that burns down to dark amber, a scorpion with its tail raised, dunes along the hem."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line_, dot):
    line = lambda pts, wd: line_(pts, np.asarray(wd) * 1.7 if np.ndim(wd) else wd * 1.7)
    q = np.linspace(0, 1, 40); cx = .5
    for i in range(6): y = .600 - .030 * i; w = .060 + .020 * np.sin(np.pi * (i + .6) / 6); line([(cx - w * np.cos(t), y + .016 * np.sin(t)) for t in np.linspace(0, np.pi, 24)], 10); line([(cx - w * np.cos(t), y - .014 * np.sin(t)) for t in np.linspace(0, np.pi, 24)], 5)
    line([(cx - .062 * np.cos(t), .440 - .050 * np.sin(t)) for t in np.linspace(0, np.pi, 24)], 11); [dot(cx + s * .020, .424, 7) for s in (1, -1)]
    # the tail: joints that swing up over the back, drawn beside the body and over the head
    a = np.linspace(-1.9, 1.75, 9); X = cx + .006 + .175 * np.cos(a); Y = .455 + .165 * np.sin(-a) * 1.0
    P = [(cx, .628), (cx + .060, .668), (cx + .130, .655), (cx + .185, .610), (cx + .215, .545), (cx + .220, .470), (cx + .200, .395), (cx + .160, .335), (cx + .100, .300)]
    for i in range(len(P) - 1):
        (x0, y0), (x1, y1) = P[i], P[i + 1]; dx, dy = x1 - x0, y1 - y0; L = np.hypot(dx, dy); nx, ny = -dy / L, dx / L; r = .022 - .0012 * i; line([(x0 + dx * t + s * nx * r * np.sin(np.pi * t) ** .6, y0 + dy * t + s * ny * r * np.sin(np.pi * t) ** .6) for s, Q in ((1, q), (-1, q[::-1])) for t in Q], 7)
    line([(cx + .100 - .052 * np.sin(t * 2.6), .300 + .062 * t - .020 * np.sin(t * 3)) for t in q], np.linspace(10, 3, 40)); dot(cx + .082, .296, 13)
    for s in (1, -1):                                               # legs and pincers
        for i in range(4): y = .470 + .036 * i; line([(cx + s * .070, y), (cx + s * (.120 + .006 * i), y - .030 + .012 * i), (cx + s * (.165 + .004 * i), y + .020 + .022 * i)] if s < 0 or i < 2 else [(cx + s * .070, y), (cx + s * .110, y - .012), (cx + s * .135, y + .030)], 6)
        line([(cx + s * .045, .405), (cx + s * .115, .385), (cx + s * .135, .325)], 9)
        for e, L in ((1, .115), (-1, .100)): line([(cx + s * (.135 + e * .034 * np.sin(np.pi * t ** .8) - .012 * t), .325 - L * t) for t in q], np.linspace(10, 4, 40))
    x = np.linspace(0, 1, 260)
    for j, y0 in enumerate((.775, .808, .838)): line(list(zip(x, y0 + .013 * np.abs(np.sin(x * np.pi * 5 + j * .9)) ** 1.5)), 7 - j)
    for y0, w in ((.035, 9), (.055, 5), (.868, 5), (.900, 9)): line([(0, y0), (1, y0)], w)


cloak(ME, (.300, .150, .035), (.690, .420, .120), (.12, .055, .025), draw, (.210, .100, .030), (.520, .300, .100), seed=71, notches=((.15, .04), (.38, .025), (.63, .045), (.86, .03)), fringe=.016, dirt=.3, bold=1.7, cut=teeth(((.10, .045, .015), (.40, .20, .04), (.86, .52, .12), (.98, .78, .30)), (1.0, .74, .26)))
