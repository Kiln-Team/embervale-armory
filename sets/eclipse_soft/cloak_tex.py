"""The Duelist's cloak: night with a black sun over a horizon, its phases above."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    line([(0, .030), (1, .030)], 9); line([(0, .048), (1, .048)], 3); a = np.linspace(0, 2 * np.pi, 80); cx, cy, r = .5, .47, .150; line([(cx + r * np.cos(q), cy + r * np.sin(q)) for q in a], 12); line([(cx + r * 1.12 * np.cos(q), cy + r * 1.12 * np.sin(q)) for q in a], 3)
    for i in range(32):
        g = 2 * np.pi * i / 32; L = (.150, .070, .100, .070)[i % 4]; d, n = np.array([np.cos(g), np.sin(g)]), np.array([-np.sin(g), np.cos(g)]); q = np.linspace(0, 1, 16); line([np.array([cx, cy]) + d * (r * 1.18 + L * k) + n * (.010 * np.sin(k * 8) if i % 2 == 0 else 0) for k in q], [9 * (1 - k) + 2 for k in q])
    for i in range(7):                                              # the phases
        x, y, R = .17 + .11 * i, .125 - .020 * np.cos((i - 3) * .5), .026; line([(x + R * np.cos(q), y + R * np.sin(q)) for q in a], 3); s = (i - 3) / 3 * R * 1.6
        if i == 3: [line([(x + R * 1.2 * np.cos(g), y + R * 1.2 * np.sin(g)), (x + R * 1.7 * np.cos(g), y + R * 1.7 * np.sin(g))], 3) for g in np.linspace(0, 2 * np.pi, 13)[:-1]]
        else: [line([(x - np.sign(s) * R * np.cos(t), y + R * np.sin(t)), (x - np.sign(s) * R * np.cos(t) + (abs(s)) * .55 * np.sign(s) * np.cos(t), y + R * np.sin(t))], 3) for t in np.linspace(-1.3, 1.3, 15)]
    x = np.linspace(0, 1, 100); line([(k, .800 - .020 * np.sin(k * np.pi)) for k in x], 6)
    for i in range(41): k = i / 40; line([(k, .815 - .020 * np.sin(k * np.pi)), (.5 + (k - .5) * 1.25, .925)], 3)
    rng = np.random.default_rng(4); [dot(rng.uniform(.03, .97), rng.uniform(.07, .76), rng.choice([2, 2, 3, 5])) for _ in range(90)]


cloak(ME, (.030, .028, .040), (.085, .078, .100), (.95, .76, .40), draw, (.050, .036, .036), (.130, .090, .070), seed=161, notches=(), fringe=.012, dirt=.03, cut=points(((.10, .06, .05), (.44, .20, .06), (.90, .56, .16)), (.98, .82, .44), 11, fat=.72, deep=.27, rib=False), bold=1.7)
