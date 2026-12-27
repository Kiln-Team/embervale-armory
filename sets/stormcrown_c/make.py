"""Blender: Stormcrown, the back: layered feathers like a folded wing, a bolt down the middle"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from backs import *  # noqa
g = boot("stormcrown", ME); p = S.p
calf(p.M1, rows=5, cols=8); B = Back(); s_ = 0
for i, (k, us) in enumerate(((4.7, (-.42, 0, .42)), (6.0, (-.62, -.21, .21, .62)), (7.3, (-.45, 0, .45)), (8.6, (-.62, -.21, .21, .62)))):
    for u in us: s_ += 1; leaf(B, k, k - 2.85, u, u * .86, .24, .0025 + .0022 * i, p.M2 if i % 2 else p.S2, None, .0014, rows=4, cols=3, blunt=.42, start=.22, lift=.004, part="feather")
J = [(8.75, .05), (7.2, -.17), (7.35, .13), (5.3, -.13), (5.5, .15), (3.4, -.08), (3.6, .10), (2.0, -.01)]; J = [tuple(np.array(a) * (1 - t) + np.array(b) * t) for a, b in zip(J, J[1:]) for t in (0, .5)] + [J[-1]]      # sharp, no soft line
C = np.array([B.at(k, u, .0170)[0] for k, u in J]); tube(C, .0058 * np.interp(np.linspace(0, 1, len(C)), [0, .12, .75, 1], [.4, 1, .8, .12]), p.S5, "arc", 3, len(C))
done()
