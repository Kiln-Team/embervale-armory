"""Blender (headless): the Steppe Warden's riding gloves and boots, soft buckskin and red felt with sewn ornaments: make.py -- feet|hands"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest_b")]
from workboot import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)
if which == "feet": last()
TWINE = (p.S3[0], p.S3[1], p.S3[0] + .17, p.S3[3]); ORN = (p.S3[0] + .19, p.S3[1], p.S3[2], p.S3[3]); D_ = lambda a: np.array(S.Y) * math.cos(a) + np.array(S.X) * math.sin(a)
if which == "hands":
    from workglove import *  # noqa
    import hand
    from trim import *  # noqa
    L = ready(); hand.body(p.L_A, p.L_B, p.L_SOLE, tips=(.030, .027)); hand.sew(p.S5, TWINE)
    for i in range(4): hand.pad(i, .03, .33, .80, p.M1, off=.0036)
    # the ram's horn, laid on the back of the hand with red cord
    a_, t_ = np.linspace(-.62, .72, 15), np.linspace(-.006, -.082, 13); q = [[on(t, a, .0030) for a in a_] for t in t_]; back_ = sheet([[x[0] for x in r] for r in q], [[x[1] for x in r] for r in q])
    horns(back_, (.5, .56), .0125, .0016, p.S2, p.S1, both=True); [lay(back_, np.stack([np.sin(k * 2) * 0 + x, k], -1), .0011, TWINE, (.5, .56), (.030, .036)) for x in () for k in (np.linspace(-1, 1, 9),)]
    strap(.030, p.S5, .0080, .0070, 2.3, p.S1)
    # a wide felt cuff, bound in leather, the same sign round it, cut leather fringe along its lower edge
    G, D, R = cuff(min(S.top, .225) + .006, .092, p.M2, seed=3, split=-2.6, hang=.002, puff=.007, off=.007, wave=.0012, lining=p.S5); f = sheet(G, D); n = 6
    for i in range(n): horns(f, ((i + .5) / n, .74), .0125, .0015, ORN, p.S1, lift=.0004)
    for y in (.20, .82): P = np.array([f(x, y, .0006)[0] for x in np.linspace(.01, .99, 80)]); cord(P, .0013, ORN)
    fringe(G[-1][4:-3] - D[4:-3] * .003, D[4:-3], -np.array(L.up), .036, .0088, p.M1, seed=4, tip=.72, spread=.06)
    tally(); end(); sys.exit()
from trim import *  # noqa
softsole(p.S4, p.L_SOLE, TWINE, lift=.004)
# the vamp in two halves, a red cord on the ridge between them; a counter behind
G, D = cut(.034, s_at(.168), lambda k: -2.25 - .35 * k, lambda k: 2.25 + .35 * k, .0052, p.M1, 20, 35, .0034, puff=.001)
ridge = [on(s, 0, .0062) for s in np.linspace(.034, s_at(.166), 30)]; P, n = np.array([a for a, _ in ridge]), np.array([b for _, b in ridge]); tube(P, .0022, p.S2, "seam", 6, 9)
for sd in (1, -1): stitches(P + np.array(S.X) * sd * .0062 - n * .0002, n, TWINE, .0090, .0056, .0010)
G, D = toe(.0094, p.S5, back=1.72, wide=3.14, cols=41, scallop=.0, dip=.10); edge_seam(G, D, p.S5, TWINE, lines=("low",), r=.0018, ins=-.0060)
cut(lambda x: .118 - .030 * abs(2 * x - 1) ** 1.6, .0135, lambda k: math.pi - 1.0 - .42 * k ** 1.3, lambda k: math.pi + 1.0 + .42 * k ** 1.3, .0088, p.S5, 11, 19, .0036, spine=heel_ax)
# the leg: soft buckskin that slouches at the ankle, sewn behind
G, D, aa = shaft_(.378, .128, p.L_A, seam=math.pi, off=.0085, folds=.0040, at_=.80, wide=.26, low_wave=lambda a: -.020 * max(math.cos(a), 0) ** 2); f = sheet(G, D)
B_ = G[:, 0] + D[:, 0] * .0010; tube(B_, .0024, p.S5, "seam", 6, 9); [stitches(np.array([f(.5 * 0 + x, y, .0004)[0] for y in np.linspace(.03, .97, 30)]), D[0, 0], TWINE, .0092, .0056, .0010) for x in (.018, .982)]
edge_seam(G, D, p.S5, TWINE, lines=("low",))
# the ram's horn in red felt cord on the outer and the inner side
X_ = lambda a: ((a - aa[0]) % TAU) / TAU
for a in (1.45, -1.45): horns(f, (X_(a), .42), .0200, .0024, p.S2, p.S1, both=True); lay(f, np.stack([np.zeros(7), np.linspace(-1, 1, 7)], -1), .0012, TWINE, (X_(a), .42), (.01, .062), taper=False)
# a strap at the ankle with a buckle, wound twice
strap(.150, p.S5, .0080, .0165, 1.05, p.S1, tilt=.012)
# the top: red felt, higher in front, bound in leather, the sign all round it, a fringe below
G, D, R = cuff(.452, .362, p.M2, seed=6, split=-2.5, hang=.0015, puff=.006, off=.0105, wave=.0012, lining=p.S5); f = sheet(G, D); n = 7
for i in range(n): horns(f, ((i + .5) / n, .76), .0150, .0018, ORN, p.S1, lift=.0004)
for y in (.16, .86): cord(np.array([f(x, y, .0006)[0] for x in np.linspace(.01, .99, 70)]), .0015, ORN)
fringe(G[-1][3:-2] - D[3:-2] * .003, D[3:-2], -Z_, .046, .0100, p.M1, seed=5, tip=.72, spread=.05)
tally(); end()
