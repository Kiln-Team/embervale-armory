"""The Trapper's cloak: a great trap drawn in chalk, open, with the hunter's tally under it."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    cx, cy, R = .5, .43, .215; rng = np.random.default_rng(2)
    for s in (1, -1):
        a = np.linspace(.12, np.pi - .12, 40); line([(cx + R * np.cos(t), cy + s * (R * .92 * np.sin(t) + .012)) for t in a], 10); line([(cx + R * .86 * np.cos(t), cy + s * (R * .80 * np.sin(t) + .012)) for t in a], 4)
        for t in np.linspace(.28, np.pi - .28, 9): d = np.array([np.cos(t), s * np.sin(t) * .94]); n = np.array([-d[1], d[0]]); b = np.array([cx, cy + s * .012]) + d * R * .86; L = .085 + rng.uniform(-.012, .012); line([b + n * .017, b - d * L, b - n * .017], 5)
        q = np.linspace(0, 1, 60); line([(cx + s * (R + .020 + .110 * k), cy + .022 * np.sin(k * 40)) for k in q], 5); line([(cx + s * (R + .135), cy - .05), (cx + s * (R + .155), cy), (cx + s * (R + .135), cy + .05)], 8); a = np.linspace(0, 2 * np.pi, 24); line([(cx + s * (R + .006) + .024 * np.cos(t), cy + .024 * np.sin(t)) for t in a], 7)
    a = np.linspace(0, 2 * np.pi, 40); line([(cx + .040 * np.cos(t), cy + .036 * np.sin(t)) for t in a], 6); dot(cx, cy, 14)
    for i in range(23): x = .13 + .034 * i; line([(x + rng.uniform(-.004, .004), .765), (x + rng.uniform(-.004, .004), .815)], 5); (line([(x - .150, .806), (x + .012, .774)], 5) if i % 5 == 4 else None)
    line([(0, .040), (1, .040)], 7); [line([(.04 * i, .044), (.04 * i + .02, .075), (.04 * i + .04, .044)], 4) for i in range(25)]


cloak(ME, (.070, .055, .048), (.150, .120, .100), (.78, .72, .62), draw, (.055, .038, .030), (.170, .095, .055), seed=181, notches=((.12, .10), (.31, .06), (.55, .13), (.74, .07), (.90, .09)), fringe=.030, dirt=.35, cut=teeth(((.13, .13, .14), (.32, .32, .34), (.54, .54, .55), (.78, .77, .74)), (.05, .045, .04)), bold=1.8)
