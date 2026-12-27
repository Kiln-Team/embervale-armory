"""The Dunewalker's cloak: sand-coloured wool that darkens to ochre, dune lines in pale thread, a hawk with spread wings above them."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    cx, cy = .5, .300
    for s in (1, -1):
        q = np.linspace(0, 1, 60); arm = np.stack([cx + s * (.020 + .340 * q), cy - .075 * np.sin(q * np.pi * .62) + .060 * q ** 2], -1); line([tuple(x) for x in arm], 11 - 5 * q)
        for i in range(6, 60, 3): f = i / 59; L = .050 + .110 * np.sin(np.pi * (.25 + .62 * f)); d = np.array([s * (.10 + .62 * f), .96 - .35 * f]); b = arm[i]; e = b + d * L * np.array([1, .72]); line([tuple(b), tuple(b + (e - b) * .5 + [s * .004, 0]), tuple(e)], [6, 7, 3])
        for j in range(3): line([(cx + s * .006 * j, cy + .075), (cx + s * (.012 + .024 * j), cy + .175 - .012 * j)], [6, 9])
        line([(cx + s * .020, cy - .004), (cx + s * .024, cy + .040), (cx + s * .010, cy + .090)], 8)
    line([(cx - .016, cy - .010), (cx, cy - .048), (cx + .016, cy - .010)], 9); line([(cx, cy - .048), (cx + .016, cy - .042), (cx + .018, cy - .030)], 6); dot(cx, cy - .026, 7)
    for i in range(5): line([(cx - .012, cy + .012 + .014 * i), (cx, cy + .022 + .014 * i), (cx + .012, cy + .012 + .014 * i)], 4)
    x = np.linspace(0, 1, 300)
    for j in range(9): y = .600 + .030 * j + .030 * np.abs(np.sin(np.pi * (x * 2.4 + .37 * j))) ** 1.4 * (1 - .06 * j) * np.sin(x * 5 + j * .4); line(list(zip(x, y)), 7 - .5 * j)
    for y0, w in ((.035, 9), (.055, 5), (.900, 6), (.915, 6)): line([(0, y0), (1, y0)], w)
    for i in range(24): c = (i + .5) / 24; line([(c - .014, .893), (c, .876), (c + .014, .893)], 5)


cloak(ME, (.300, .215, .125), (.600, .470, .300), (.86, .78, .58), draw, (.190, .100, .045), (.430, .250, .125), seed=31, cut=plumes(((.36, .23, .12), (.58, .39, .22), (.78, .58, .36)), (.17, .10, .06)), bold=1.7)
