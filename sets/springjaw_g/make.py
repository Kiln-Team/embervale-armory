"""Blender: the Springjaw gauntlets: a set trap: two jaws of steel teeth lie open round the pan, a hinge with coil springs at the wrist; riveted rusty plates on the fingers."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
HAND = open_(ME, "springjaw", twins=("M1", "M2")); under(M2, rimplace=M1); wrists(M1, M2, .0015, .0024)
g = lame_h(-.004, -.1080, .0040, .0008, front=scallop(.0040, 2.0), skew=1.0, droop=.0028, waist=.0040); slab("bed plate", g, .0026, M1, 0, 11, .0016, seed=3, weight=HAND, us=ku(4), amount=.26); rim(g, "all", .0017, M2, .0020, 25, HAND)
C0 = np.array([-.0165, -.0600]); RX, RY = .0325, .0375
def jaw(sg, k, o=0.0, q=0.0): a = math.pi / 2 - sg * (math.pi * (.045 + .91 * k)); r = 1 - q; x = C0[0] + RX * r * math.cos(a); t = C0[1] + RY * r * math.sin(a); return hb(x, t, .0072 + o)
for sg in (1, -1):                                                   # the jaws and their teeth, which point to the pan
    k = np.linspace(0, 1, 19); L = [jaw(sg, x) for x in k]; P, N = np.array([p for p, _ in L]), np.array([n for _, n in L]); tube("jaw", P + N * .0018, .0050 * np.interp(k, [0, .12, .88, 1], [.62, 1, 1, .62]), M2, 8, HAND, n=N, squash=.80); tube("jaw edge", P + N * .0056, .0011, S2, 5, HAND, n=N)
    for j, x in enumerate(np.linspace(.12, .88, 5)): p, n = jaw(sg, x + (.035 if sg < 0 else -.035), .0030); c, m = hb(C0[0], C0[1], .0072); d = unit(c - p); tooth(p + d * .0008, d * .86 + n * .52, .0185 if j % 2 == 0 else .0150, .0046, S2, HAND, bend=-.10, n=n, sides=4, rows=5, flat=.62)
p, n = hb(C0[0], C0[1], .0076); lathe("pan", [(.0100, -.0040), (.0100, .0010), (.0086, .0022), (.0054, .0014), (.0042, .0030), (.0018, .0036), (0, .0036)], p, n, S2, 18, HAND, up=T_)
for s in (1, -1):                                                    # hinge pins
    q, m = hb(C0[0], C0[1] + s * RY * 1.0, .0082); lathe("hinge", [(.0058, -.0036), (.0060, .0012), (.0048, .0028), (.0024, .0028), (.0020, .0044), (0, .0046)], q, m, S2, 12, HAND, up=T_)
for sg in (1, -1):                                                   # the springs, beside the upper hinge
    x0 = C0[0] + sg * .0085; k = np.linspace(0, 1, 57); L = [hb(x0 + sg * .0150 * a, -.0195 - .0030 * a, .0092) for a in k]; P, N = np.array([p for p, _ in L]), np.array([n for _, n in L]); w = k * TAU * 7; ax = unit(P[-1] - P[0]); e = np.cross(ax, N); tube("spring", P + N * (np.cos(w) * .0036)[:, None] + e * (np.sin(w) * .0036)[:, None], .0010, S2, 4, HAND)
for u, v in ((.07, .10), (.93, .10), (.08, .88), (.92, .88), (.36, .95), (.62, .95)): q, m = g(u, v); rivet(q + m * .0024, m, .0024, S2, HAND)
def stud(i, k, f, w):
    if k == 0:
        p, n = f(.5, .60); d = unit(f(.5, 1.)[0] - f(.5, .2)[0]); tooth(p + n * .0014, n * .9 + d * .55, .0108, .0037, S2, w, sides=4, rows=4, flat=.8)
    if k < 2:
        for u in (.14, .86): p, n = f(u, .35); rivet(p + n * .0019, n, .0015, S2, w, 6)
fingers(M1, M2, .0013, thick=.0024, crown=.0010, front=BOW(.0018), rise=.0014, fn=stud, nu=8)
end()
