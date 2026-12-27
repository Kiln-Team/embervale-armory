"""The Stonecoil cloak: brick-red wool, a great coiled shell in pale thread, waves of an old sea along the hem."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    t = np.linspace(0, 3.2, 420); r = .315 * 2.15 ** -t; a = t * 2 * np.pi - 1.9; X, Y = lambda r_, a_: .5 + r_ * np.cos(a_) * .86, lambda r_, a_: .400 + r_ * np.sin(a_) * .66; line(list(zip(X(r, a), Y(r, a))), 11 - 2.2 * t)
    for i in range(0, 74): q = i / 24.0; r0, r1 = .315 * 2.15 ** -q, .315 * 2.15 ** -(q + 1); b = q * 2 * np.pi - 1.9; s = np.linspace(.10, .86, 8); line([(X(r0 + (r1 - r0) * x, b - .10 * np.sin(x * 3)), Y(r0 + (r1 - r0) * x, b - .10 * np.sin(x * 3))) for x in s], 7 - 1.6 * q)
    a0 = -1.9; line([(X(.315 * f, a0), Y(.315 * f, a0)) for f in (.40, .7, 1.0, 1.08)], 10)
    x = np.linspace(0, 1, 260)
    for j, y0 in enumerate((.735, .775, .815)): line(list(zip(x, y0 + .010 * np.sin(x * 2 * np.pi * 9 + j * 2.1))), 7 - j)
    for j in range(9): c = (j + .5) / 9; q = np.linspace(0, 4.6, 40); line([(c + .022 * np.exp(-.32 * z) * np.cos(z + 2.4), .690 + .016 * np.exp(-.32 * z) * np.sin(z + 2.4)) for z in q], 5)
    for y0, w in ((.035, 9), (.055, 5), (.865, 5), (.900, 9)): line([(0, y0), (1, y0)], w)


cloak(ME, (.17, .045, .032), (.42, .135, .085), (.80, .70, .48), draw, (.12, .040, .035), (.32, .115, .080), seed=11, cut=lobes((.84, .72, .46)), bold=1.9)
