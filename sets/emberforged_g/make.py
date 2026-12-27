"""Blender: the Emberforged gauntlets: one thick riveted mitten plate with a small grate over the fire, square riveted finger plates."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
HAND = open_(ME, "emberforged", twins=("M1",)); under(M1, rimplace=S1); wrists(M1, S1, .0017, .0024)
g = lame_h(-.003, -.1090, .0056, .0008, front=scallop(.0050, 2.2), skew=1.0, droop=.0030, waist=.0030); slab("mitten plate", g, .0038, M1, 0, 13, .0030, seed=3, weight=HAND, us=ku(4), amount=.26); rim(g, "all", .0023, S1, .0028, 29, HAND)
top = lambda u, v: .0038 + .0030 * max((1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), 0) ** .6
def on(u, v, o=0.0): p, n = g(u, v); return p + n * (top(u, v) + o), n
for u, v in [(x, y) for x in (.075, .925) for y in (.065, .36, .64)] + [(x, .935) for x in (.13, .255, .38, .505, .625, .745, .87)]: rivet(*on(u, v, -.0002), .0029, S1, HAND)
# the grate: an arched opening, fire behind iron bars
CX, CV, HW, HL = .485, .47, .185, .215
def gate(a):
    """round the opening: a 0..1"""
    q = a * 4; k = a * TAU; return CX + HW * np.sign(np.sin(k)) * abs(np.sin(k)) ** (.55 if np.cos(k) < 0 else .9), CV - HL * np.sign(np.cos(k)) * abs(np.cos(k)) ** (.55 if np.cos(k) < 0 else .9)
ring = [on(*gate(a), .0004) for a in np.linspace(0, 1, 25)[:-1]]; P, N = np.array([p for p, _ in ring]), np.array([n for _, n in ring]); tube("grate frame", loop(P), .0026, S1, 6, HAND, ends=False, n=loop(N)); tube("grate frame", loop(P + (P - P.mean(0)) * .19), .0011, S1, 4, HAND, ends=False, n=loop(N))
c, n = on(CX, CV, .0012); add("fire", np.r_[P + N * .0008, [c]], [[i, (i + 1) % 24, 24] if np.cross(P[i] - c, P[(i + 1) % 24] - c) @ n > 0 else [(i + 1) % 24, i, 24] for i in range(24)], np.r_[.5 + .45 * np.c_[np.sin(np.linspace(0, TAU, 25)[:-1]), np.cos(np.linspace(0, TAU, 25)[:-1])], [[.5, .5]]], S5, HAND)
for x in (-.62, -.21, .21, .62): h = HL * (1 - abs(x) ** 3) * .98; Q, M_ = zip(*[on(CX + HW * x, CV + y, .0026) for y in np.linspace(-h, h, 5)]); tube("bar", np.array(Q), .0017, S2, 5, HAND, n=np.array(M_))
Q, M_ = zip(*[on(CX + HW * x, CV + .035, .0040) for x in np.linspace(-.97, .97, 5)]); tube("bar", np.array(Q), .0015, S2, 5, HAND, n=np.array(M_))
def studs(i, k, f, w):
    if k < 2:
        for u in (.17, .83): p, n = f(u, .52); rivet(p + n * .0026, n, .0019, S1, w, 7)
fingers(M1, S1, .0014, thick=.0028, crown=.0010, front=BOW(.0015), rise=.0014, fn=studs, nu=8)
end()
