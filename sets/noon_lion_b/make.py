"""Blender (headless): Noon Lion, lion's paws in steel and gold: shoes and gloves under the finished greaves and bracers of zone 1 (fine/join.py puts them together): make.py -- feet|hands"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)
def lames(n, y0, step, off, more, r, wide=1.85, rimr=.0042): [wrap(foot_ax(y0 - step * i, y0 - step * i - .066), S.Z, S.X, 0, wide, off + more * (n - 1 - i), r, 6, 21, belly=.004, rimr=rimr, thick=.006) for i in range(n)]
def heel(r, off=.012, rimr=.0042): wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, off, r, 9, 27, belly=.006, rimr=rimr)
def cap(r, k=1.0): lathe([(.050 * k, -.016), (.050 * k, .000), (.045 * k, .014), (.031 * k, .025), (.013 * k, .030), (0, .0305)], r, (-.179, -.172, .042), (-.10, -1, -.10), 22)
def on_foot(y, a, o=.0): c = foot_ax(y, y - .001)(0); d = S.Z * math.cos(a) + S.X * math.sin(a); return np.array(c + d * ((reach(c, d) or .05) + o)), np.array(d)

if which == "feet":
    heel(p.M1); lames(4, .036, .048, .011, .0040, p.M1); cap(p.M1, 1.02)
    wrap(shin_ax(.400, .125), S.Y, S.X, math.pi, 1.30, .007, p.M1, 12, 21, belly=.004, rimr=.0036)
    for x in (-.036, -.012, .012, .036): q = np.linspace(0, 1, 11)[:, None]; b = np.array([-.180 + x, -.178 + 1.4 * abs(x) ** 1.3, .056]); pearl(b + [0, .006, .002], .0150, p.S1, 12); tusk(b + np.array([x * .5, -.062, .008]) * q - Z_ * .044 * q ** 2, .0112, p.S2, p.S1, 9)      # toes and claws
    b, n = on_foot(-.040, 0, .024); lathe([(0, -.006), (.0225, -.005), (.0240, .003), (.0175, .006)], p.S1, b, n, 24); lathe([(.0175, .003), (.013, .009), (0, .012)], p.S5, b, n, 20, "lamp")
    for i in range(12): a = TAU * i / 12; o = np.array([math.cos(a), math.sin(a), 0]); o = unit(o - n * o.dot(n)); tusk(b + o * (.021 + (.022 if i % 2 else .013) * np.linspace(0, 1, 6)[:, None]), .0052, p.S1, None, 6, .6)
else:
    hand_lames(4, p.M1, .025)
    for s in (-.031, -.011, .010, .030):
        h = on_hand(.092, s, .004)
        if h: k = np.linspace(0, 1, 9)[:, None]; pearl(h[0], .0100, p.S1, 12); tusk(h[0] + (h[1] * .55 - np.array(S.UP)) * .034 * k - h[1] * .016 * k ** 2, .0068, p.S2, None, 8)
end()
