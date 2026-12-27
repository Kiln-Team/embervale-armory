"""The Amberback cloak: indigo linen, a stag beetle in resin-coloured thread, wing cases along the hem."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    t = np.linspace(0, np.pi, 40)
    for s in (1, -1):
        X = lambda x: .5 + s * x * 1.25; Y = lambda y: .40 + (y - .40) * 1.15
        line([(X(.006), Y(.385))] + [(X(.004 + .118 * np.sin(q) ** .8), Y(.385 + .235 * (1 - np.cos(q)) / 2)) for q in t] + [(X(.006), Y(.62))], 13)
        for i in range(1, 4): line([(X(.005 + i * .029 * np.sin(q) ** .8), Y(.395 + .212 * (1 - np.cos(q)) / 2)) for q in t[3:-3]], 7)
        for w, pts in ((12, ((0, .330), (.050, .332), (.088, .350), (.096, .378), (0, .378))), (12, ((0, .285), (.036, .288), (.050, .305), (.046, .328))), (18, ((.034, .288), (.070, .250), (.084, .212), (.070, .172), (.040, .150))), (14, ((.080, .214), (.052, .204))), (6, ((.050, .300), (.100, .290), (.124, .268))), (10, ((.10, .36), (.150, .325), (.176, .268), (.198, .262))), (10, ((.10, .44), (.168, .450), (.214, .430), (.236, .444))), (10, ((.112, .53), (.160, .565), (.196, .628), (.220, .634)))): line([(X(x), Y(y)) for x, y in pts], w)
    for y0, w in ((.035, 9), (.055, 5)): line([(0, y0), (1, y0)], w)


cloak(ME, (.070, .092, .175), (.200, .260, .430), (.86, .54, .18), draw, (.050, .062, .130), (.150, .190, .330), seed=31, cut=lobes((.92, .60, .22)), bold=1.7)
