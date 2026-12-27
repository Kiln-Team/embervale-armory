"""Blender (headless): Sporecap, linen wound round foot and hand, caps growing out of it: shoes and gloves under the finished greaves and bracers of zone 1 (fine/join.py puts them together): make.py -- feet|hands"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)
def lames(n, y0, step, off, more, r, wide=1.85, rimr=.0042): [wrap(foot_ax(y0 - step * i, y0 - step * i - .066), S.Z, S.X, 0, wide, off + more * (n - 1 - i), r, 6, 21, belly=.004, rimr=rimr, thick=.006) for i in range(n)]
def heel(r, off=.012, rimr=.0042): wrap(shin_ax(.150, .012), S.Y, S.X, math.pi, 1.75, off, r, 9, 27, belly=.006, rimr=rimr)
def cap(r, k=1.0): lathe([(.050 * k, -.016), (.050 * k, .000), (.045 * k, .014), (.031 * k, .025), (.013 * k, .030), (0, .0305)], r, (-.179, -.172, .042), (-.10, -1, -.10), 22)
def on_foot(y, a, o=.0): c = foot_ax(y, y - .001)(0); d = S.Z * math.cos(a) + S.X * math.sin(a); return np.array(c + d * ((reach(c, d) or .05) + o)), np.array(d)

def cap_(b, d, R, r=None): d = unit(np.asarray(d, float)); lathe([(0, .30 * R), (.35 * R, .26 * R), (.75 * R, .06 * R), (R, -.22 * R), (.90 * R, -.30 * R), (.30 * R, -.16 * R)][::-1], r or p.S5, np.array(b) + d * R * .85, d, 20, "lamp"); lathe([(.26 * R, -.20 * R), (.20 * R, -.55 * R), (.30 * R, -.95 * R)][::-1], p.S2, np.array(b) + d * R * .85, d, 12)
if which == "feet":
    heel(p.S4, .007, 0); cap(p.M1, .95)
    for i, y in enumerate(np.linspace(.040, -.150, 8)): q = np.linspace(-2.0, 2.0, 25); P = [on_foot(y + .016 * math.sin(a * .8 + i * 2.1), a, .0065 + .0022 * (i % 3)) for a in q]; band(np.array([b for b, _ in P]), np.array([n for _, n in P]), .0190, p.M1 if i % 2 else p.S4, "wrap", 0, .0035, 5)
    for i, z in enumerate((.130, .155, .180)): coil(shin_ax(z, z - .001), S.Y, S.X, -math.pi, math.pi, -14 * (i % 2), 14 * ((i + 1) % 2), .0150, .008 + .002 * (i % 2), p.M1 if i % 2 else p.S4)
    for a0, ph in ((-.9, .3), (.6, 1.9), (.1, 3.6)): q = np.linspace(0, 1, 26); tube(np.array([on_foot(.030 - .165 * k, a0 + .55 * math.sin(k * 7 + ph), .0125)[0] for k in q]), .0034 - .0018 * q, p.S5, "vein", 6, 8)
    for y, a, R in ((-.150, .55, .020), (-.128, .95, .015), (-.158, .15, .013), (-.060, -1.05, .018), (-.030, -1.30, .013), (-.088, -1.20, .012), (.020, 1.15, .016)): b, n = on_foot(y, a, .006); cap_(b, unit(n + Z_ * .5), R)
else:
    for i, t in enumerate((.004, .028, .052, .074)):                                          # strips over the back of the hand
        P = [on_hand(t + .009 * math.sin(s * 40 + i * 2), s, .0030 + .0014 * (i % 2)) for s in np.linspace(-.040, .040, 15)]; P = [h for h in P if h]; band(np.array([b for b, _ in P]), np.array([n for _, n in P]), .0125, p.M1 if i % 2 else p.S4, "wrap", 0, .0026, 5)
    for t, s, R in ((.022, -.022, .0110), (.036, -.006, .0085), (.014, -.002, .0075), (.052, -.024, .0070), (.060, .014, .0065)):
        h = on_hand(t, s, .004)
        if h: cap_(h[0], h[1], R)
    P = [on_hand(.002 + .080 * q, -.026 + .046 * q + .008 * math.sin(q * 8), .0065) for q in np.linspace(0, 1, 16)]; tube(np.array([h[0] for h in P if h]), .0022, p.S5, "vein", 6, 8)
end()
