"""Blender (headless): the Sunscale Viper's fang, second look: the tooth stands in the snakes' throats (it hung free in the air before), hollow ground with a venom groove between two lips,
gold scales at its root, both snakes bite it; a wound grip with a gold wire. make.py -- <folder for the shape>"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "carrion_x"))
from forge import *  # noqa
OUT = sys.argv[-1]; p = begin(OUT, "fang"); src = open(os.path.join(SETS, "viper", "make.py"), encoding="utf8").read(); exec(src[src.index("def snake("):src.index('if which == "hood"')])
k0 = np.linspace(0, 1, 40); st = .390 / 39; ang = ip(k0, [0, .30, .70, 1], [-.12, .06, .36, .52]); y0 = -np.cumsum(np.sin(ang)) * st; z0 = .105 + np.cumsum(np.cos(ang)) * st; hw0 = ip(k0, [0, .10, .35, .65, .88, 1], [.0180, .0215, .0225, .0185, .0095, .0004])
r = -np.linspace(6, 1, 6) * st; k = np.r_[r / .390, np.linspace(0, 1, 118)]; C = np.stack([0 * k, np.where(k < 0, y0[0] + k * .390 * .10, ip(k, k0, y0)), np.where(k < 0, z0[0] + k * .390, ip(k, k0, z0))], -1); hw = np.where(k < 0, .0180 + .030 * k, ip(k, k0, hw0))      # the old line, and a root below it
for _ in range(5): C[1:-1] = .5 * C[1:-1] + .25 * (C[:-2] + C[2:]); hw[1:-1] = .5 * hw[1:-1] + .25 * (hw[:-2] + hw[2:])
T = unit(np.gradient(C, axis=0)); O = np.cross(T, X_); O *= np.sign(-O[:, 1:2] + 1e-9); tp = ip(k, [-.2, 0, .5, .88, 1], [1.0, 1.05, 1, .62, .10]); fade = sm(k, .02, .06) * (1 - sm(k, .78, .86))
forge(C + O * hw[:, None], C - O * hw[:, None], [[(0, .0003, .0003), (.09, .0022, .0022), (.22, .0050, .0050), (.36, .0072, .0072)], [(.36, .0072, .0072), (.46, .0078, .0080), (.535, .0086, .0086)], [(.535, .0086, .0086), (.565, .0042, .0088), (.665, .0040, .0088), (.735, .0042, .0086), (.765, .0088, .0084)], [(.765, .0088, .0084), (.84, .0080, .0078), (.92, .0062, .0062)], [(.92, .0062, .0062), (1, .0030, .0030)]], p.M1, tp, fade)
for x in (1, -1):
    i = np.flatnonzero((k > .045) & (k < .815)); tube(C[i] - O[i] * (hw[i] * .30)[:, None] + X_ * (x * .0048 * tp[i])[:, None], .0027 * ip(np.linspace(0, 1, len(i)), [0, .7, 1], [1, .9, .3]), p.S5, "venom", 6, 6)
    for row, (zz, ln, off) in enumerate(((.150, .034, (-.5, .5)), (.136, .032, (-1, 0, 1)), (.121, .030, (-.5, .5)))):      # gold scales over the root, the lowest on top
        for u in off: vane((u * .0145 + .002, zz - .022), (.10 * u, 1), x, ln, .0088, p.S1, None, .0094 + .0011 * row, .0018, .0010, 0, 9)
a = np.linspace(0, TAU, 41); [tube(np.stack([(.0128 + e) * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .7, .002 + (.0235 + e) * np.sin(a), 0 * a + zz + .004 * np.cos(a * 2)], -1), rr, p.S1, "gum", 8, 9) for zz, rr, e in ((.094, .0040, .0), (.102, .0026, -.0008))]
snakehead((0, .010, .050), (0, .10, 1), (0, 1, 0), .105, tongue=False, fangs=True); snakehead((0, -.006, .050), (0, -.22, 1), (0, -1, 0), .082, tongue=False, fangs=True, eye=p.S1)
wound(-.060, .050, .0127, 1.30, p.S3, p.S1, .0110, .0015); [collar_([(.0125, -.0060), (.0155, -.0050), (.0165, -.0020), (.0165, .0020), (.0155, .0050), (.0125, .0060)], p.S1, 1.28, (0, 0, e)) for e in (-.060, .050)]
g = np.linspace(0, 1, 44); a = g * 7.2; R = .030 * (1 - .75 * g); C2 = np.stack([0 * g + .010 * g, .030 * (1 - 1 * np.cos(a) * (1 - .75 * g)) - .0, -.060 - .020 * g ** .3 - R * np.sin(a)], -1); C2 = C2 - C2[0] + np.array([0, 0, -.058]); snake(C2, .0135 * (1 - .82 * g), (1, 0, 0), n=16, vs=5)
save(OUT, "fang")
