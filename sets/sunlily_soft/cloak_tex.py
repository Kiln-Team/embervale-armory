"""The Sunlily cloak: cream linen that warms to saffron, one great lily in gold thread with its rays, buds along the hem."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    cx, cy = .5, .430; AR = .70
    def pt(a, r): return (cx + r * np.sin(a), cy - r * np.cos(a) * AR)
    def petal(a, L, w, wd):
        q = np.linspace(0, 1, 40); hw = w * np.sin(np.pi * np.clip(q, 0, 1) ** .8) ** .8
        for s in (1, -1): line([pt(a + s * h / max(L * x, .03) * 1.0, .030 + L * x) for x, h in zip(q, hw)], wd)
        line([pt(a, .035 + L * x) for x in np.linspace(0, .72, 12)], 4)
    for i in range(6): petal(i * np.pi / 3, .235, .046, 9)
    for i in range(6): petal((i + .5) * np.pi / 3, .165, .034, 6)
    for i in range(6): a = i * np.pi / 3 + .26; line([pt(a, .02 + .11 * x) for x in np.linspace(0, 1, 8)], 4); dot(*pt(a, .138), 11)
    t = np.linspace(0, 2 * np.pi, 200); line([pt(a, .300) for a in t], 9); line([pt(a, .314) for a in t], 4)
    for i in range(36): a = i * np.pi / 18; line([pt(a, .325), pt(a, .350 + .030 * (i % 3 == 0))], [7, 3])
    for y0, w in ((.035, 9), (.055, 5), (.872, 8), (.890, 4), (.915, 8)): line([(0, y0), (1, y0)], w)
    for i in range(15):
        c = (i + .5) / 15; q = np.linspace(0, 1, 14)
        for s in (1, -1): line([(c + s * .015 * np.sin(np.pi * x ** .8), .866 - .060 * x) for x in q], 5)
        line([(c, .866), (c, .826)], 4); dot(c, .798, 5)


cloak(ME, (.500, .430, .320), (.830, .770, .640), (.88, .62, .22), draw, (.330, .175, .055), (.720, .450, .190), seed=41, notches=((.25, .02), (.72, .03)), fringe=.020, dirt=.2, cut=points(((.62, .40, .14), (.90, .66, .28), (.98, .86, .60)), (.72, .42, .10), 6, rows=2), bold=1.8)
