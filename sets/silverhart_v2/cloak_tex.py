"""The Silverhart cloak: pine-green wool, a stag's head in silver thread whose antlers grow into a tree with stars in it, firs along the hem."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    q = np.linspace(0, 1, 26)
    for s in (1, -1):
        X = lambda x: .5 + s * x
        line([(X(.012), .640), (X(.034), .600), (X(.040), .560), (X(.052), .520), (X(.046), .492), (X(.022), .478), (X(0), .474)], 9); line([(X(0), .655), (X(.012), .640)], 9); line([(X(.046), .497), (X(.092), .478), (X(.118), .488), (X(.088), .512), (X(.052), .516)], 7); dot(X(.030), .535, 13)
        B = lambda k: (.030 + .300 * k ** .75 * (1 - .28 * k ** 3), .474 - .355 * k); line([(X(B(k)[0]), B(k)[1]) for k in q], list(np.linspace(22, 8, 26)))
        for k0, dx, dy, L in ((.10, .8, -.6, .10), (.25, -.55, -.9, .13), (.40, .9, -.5, .12), (.52, -.6, -.9, .13), (.68, .8, -.7, .09), (.80, -.7, -.8, .09)):
            x0, y0 = B(k0); line([(X(x0 + dx * L * t), y0 + dy * L * (t + .35 * t * t)) for t in q], list(np.linspace(13, 5, 26))); xe, ye = x0 + dx * L, y0 + dy * L * 1.35; dot(X(xe), ye - .014, 8); [line([(X(xe) - .013 * np.cos(a), ye - .014 - .013 * np.sin(a)), (X(xe) + .013 * np.cos(a), ye - .014 + .013 * np.sin(a))], 2) for a in (0, np.pi / 2)]
        line([(X(0), .60), (X(.012), .592)], 5)
    rng = np.random.default_rng(3)
    for i in range(15):                                             # firs
        x = (i + .5) / 15; h = .055 + .045 * rng.random(); line([(x, .885), (x, .885 - h)], 5); [line([(x - (.008 + .020 * j / 4), .885 - h + h * (j + .9) / 5), (x, .885 - h + h * j / 5), (x + (.008 + .020 * j / 4), .885 - h + h * (j + .9) / 5)], 4) for j in range(5)]
    for y, w in ((.030, 9), (.048, 4), (.89, 8), (.908, 3)): line([(0, y), (1, y)], w)
    [dot(rng.uniform(.04, .96), rng.uniform(.70, .80), rng.uniform(2, 5)) for _ in range(40)]


cloak(ME, (.062, .150, .120), (.175, .325, .265), (.90, .95, .94), draw, (.045, .100, .085), (.125, .235, .195), seed=111, notches=((.18, .05), (.44, .03), (.66, .06), (.88, .035)), fringe=.03, dirt=.35, bold=1.6, cut=shards(((.10, .26, .26), (.24, .50, .52), (.56, .80, .84), (.90, .98, 1.0)), (.80, .96, 1.0), seed=5, n=11))
