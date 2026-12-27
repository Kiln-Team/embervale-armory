"""Blender (headless): Wolfskin, fur boots with the wolf's claws: shoes and gloves under the finished greaves and bracers of zone 1 (fine/join.py puts them together): make.py -- feet|hands"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)
def lames(n, y0, step, off, more, r, wide=1.85, rimr=.0042): [wrap(foot_ax(y0 - step * i, y0 - step * i - .066), S.Z, S.X, 0, wide, off + more * (n - 1 - i), r, 6, 21, belly=.004, rimr=rimr, thick=.006) for i in range(n)]
def heel(r, off=.012, rimr=.0042): wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, off, r, 9, 27, belly=.006, rimr=rimr)
def cap(r, k=1.0): lathe([(.050 * k, -.016), (.050 * k, .000), (.045 * k, .014), (.031 * k, .025), (.013 * k, .030), (0, .0305)], r, (-.179, -.172, .042), (-.10, -1, -.10), 22)
def on_foot(y, a, o=.0): c = foot_ax(y, y - .001)(0); d = S.Z * math.cos(a) + S.X * math.sin(a); return np.array(c + d * ((reach(c, d) or .05) + o)), np.array(d)

heel(p.S3, .009, 0); wrap(foot_ax(.040, -.150), S.Z, S.X, 0, 1.95, .006, p.S3, 12, 23, belly=.003, rimr=0); cap(p.S3, .97)
for j, y in enumerate(np.linspace(-.146, .046, 7)):                                          # from the toes up, each row over the one before
    a = np.linspace(-1.75, 1.75, 16) + .05 * (j % 2); q = [on_foot(y, x, .008) for x in a]; fur(np.array([b for b, _ in q]), np.array([n for _, n in q]), np.array([0, -1, -.10]), .056 + .004 * j, .0150, p.S4 if j % 3 else p.M2, 30 + j, .34)
for j, z in enumerate((.055, .090, .125, .160)):
    a = np.linspace(1.2, TAU - 1.2, 22) if z < .12 else np.linspace(0, TAU, 32, False); b, nn = [], []
    for x in a: c = Vector((-.153, .062, z)); d = S.Y * math.cos(x) + S.X * math.sin(x); b.append(np.array(c + d * ((reach(c, d) or .06) + .012))); nn.append(list(d))
    fur(np.array(b), np.array(nn), -Z_, .070, .0160, p.S4 if j % 2 else p.M2, 60 + j, .34)
for a0, y0, y1 in ((-1.9, .030, -.055), (1.9, .030, -.055), (-1.9, -.040, -.115), (1.9, -.040, -.115)): q = np.linspace(0, 1, 24); P = [on_foot(y0 + (y1 - y0) * k, a0 * (1 - 2 * k), .0275) for k in q]; band(np.array([b for b, _ in P]), np.array([n for _, n in P]), .0072, p.M1, "strap", 0, .0045)
for x in (-.036, -.012, .012, .036): q = np.linspace(0, 1, 11)[:, None]; tusk(np.array([-.180 + x, -.186 + 1.4 * abs(x) ** 1.3, .050]) + np.array([x * .5, -.066, .012]) * q - Z_ * .046 * q ** 2, .0118, p.S2, None, 9)
end()
