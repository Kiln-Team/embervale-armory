"""Blender (headless): Greenwood, bark over moss, roots and leaves: shoes and gloves under the finished greaves and bracers of zone 1 (fine/join.py puts them together): make.py -- feet|hands"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)
def lames(n, y0, step, off, more, r, wide=1.85, rimr=.0042): [wrap(foot_ax(y0 - step * i, y0 - step * i - .066), S.Z, S.X, 0, wide, off + more * (n - 1 - i), r, 6, 21, belly=.004, rimr=rimr, thick=.006) for i in range(n)]
def heel(r, off=.012, rimr=.0042): wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, off, r, 9, 27, belly=.006, rimr=rimr)
def cap(r, k=1.0): lathe([(.050 * k, -.016), (.050 * k, .000), (.045 * k, .014), (.031 * k, .025), (.013 * k, .030), (0, .0305)], r, (-.179, -.172, .042), (-.10, -1, -.10), 22)
def on_foot(y, a, o=.0): c = foot_ax(y, y - .001)(0); d = S.Z * math.cos(a) + S.X * math.sin(a); return np.array(c + d * ((reach(c, d) or .05) + o)), np.array(d)

cnt = [0]
def leaf(b, d, n, ln, wd, r=None): cnt[0] += 1; petal(np.array(b), d, n, ln, wd, r or (p.M2 if cnt[0] % 4 else p.S4), curl=.10, cup=-.16, lift=.06, rib=p.S1, ribr=.0013, rows=9, cols=7, sharp=.75)
if which == "feet":
    heel(p.M1, .010, 0); lames(4, .030, .047, .008, .0045, p.M1, 1.80, 0); cap(p.M1, .96)
    for i, (a0, ph) in enumerate(((-1.7, .2), (-1.5, 1.4), (-1.8, 2.7))):                    # roots over the bark, their ends round the toes
        q = np.linspace(0, 1, 30); y = .030 - .200 * q + .010 * np.sin(q * 7 + ph); a = a0 * (1 - q) * np.cos(ph) + 1.1 * np.sin(q * 5.0 + ph); tube(np.array([on_foot(y_, a_, .0235 - .006 * k_)[0] for y_, a_, k_ in zip(y, a, q)]), .0062 - .0032 * q, p.S3, "root", 7, 8)
    for z in (.150, .195): coil(shin_ax(z, z - .001), S.Y, S.X, -math.pi, math.pi, 0, 1, .0060, .012, p.S3)
    for j, (z, m, ln) in enumerate(((.205, 13, .105), (.175, 12, .098), (.145, 11, .085))):
        for i in range(m): s = TAU * (i + .5 * (j % 2)) / m; c = Vector((-.153, .062, z)); d = np.array(S.Y * math.cos(s) + S.X * math.sin(s)); leaf(np.array(c) + d * ((reach(c, Vector(d)) or .06) + .012 + .003 * j), unit(-Z_ + d * .42), d, ln, .0290)
    for y, a, ln in ((-.010, .45, .085), (-.030, -.55, .080), (-.075, .10, .085), (-.110, .75, .062), (-.105, -.80, .062)): b, n = on_foot(y, a, .024); leaf(b, unit(np.array([a * -.4, -1, -.12])), n, ln, .0260)
else:
    U = np.array(S.UP)
    for t, s, ln in ((.008, -.024, .060), (.008, .004, .066), (.008, .030, .056), (.044, -.012, .054), (.044, .020, .054)):
        h = on_hand(t, s, .006)
        if h: leaf(h[0], unit(-U + np.array(S.SIDE) * s * 9), h[1], ln, .0175)
    for s0, s1 in ((-.034, .026), (.030, -.030)):                                              # two roots cross the back of the hand
        P = [on_hand(.004 + .082 * q, s0 + (s1 - s0) * q + .006 * math.sin(q * 6), .0045) for q in np.linspace(0, 1, 14)]; P = np.array([h[0] for h in P if h]); tube(P, np.linspace(.0046, .0024, len(P)), p.S3, "root", 7, 8)
end()
