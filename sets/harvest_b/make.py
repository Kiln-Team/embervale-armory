"""Blender (headless): the Harvest Warden's boots, sewn by hand: a welted sole with hobnails, a worn toe cap, laced facings over a tongue, a turned-down linen top,
a red patch from the neckerchief, straw and wheat in the top; and gloves to go with them: make.py -- feet|hands"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ME, "..", "kit3"), ME]
from workboot import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)
if which == "feet": last()
TWINE = (p.S3[0], p.S3[1], p.S3[0] + .17, p.S3[3]); WHEAT_ = (p.S3[0] + .19, p.S3[1], p.S3[2], p.S3[3]); PLAID = (p.S5[0] + .19, p.S5[1], p.S5[2], p.S5[3]); p.S5 = (p.S5[0], p.S5[1], p.S5[0] + .17, p.S5[3]); K.use(ROPE=TWINE, STRAND=WHEAT_, WHEAT=WHEAT_)
if which == "hands":
    from workglove import glove
    glove(p.M1, p.S5, p.S5, p.S1, TWINE, p.S2, WHEAT_, 2, 5, PLAID); sys.exit()
sole(p.S4, p.L_SOLE, TWINE, p.S1)
s_top, half = s_at(.335), lambda s: float(np.interp(s, [.115, s_at(.13), s_at(.335)], [.34, .34, .42]))
cut(.108, s_at(.352), lambda k: -.46, lambda k: .46, .0035, p.L_B, 26, 11, .003, part="tongue", puff=.002)                                    # the tongue
low = lambda k: np.interp(k, [0, .22, .42, .56, 1], [1.95, 2.0, 2.45, 3.05, 3.20])
for sg in (1, -1):                                                                                                                           # the facings, from the ball of the foot up the shin, sewn together behind
    cut(lambda x: .098 - .022 * x, lambda x: s_top - .012 * math.sin(math.pi * x), lambda k: sg * (half(.115 + (s_top - .115) * k) - .10 - .10 * (1 - k) ** 3), lambda k: sg * low(k), .0062 + .0004 * sg, p.M1, 26, 19, .0036)
toe(.0074, p.M2, back=2.02, scallop=.06)                                                                                                                # the worn toe cap, its edge cut in small bows
cut(lambda x: .124 - .030 * abs(2 * x - 1) ** 1.6, .0145, lambda k: math.pi - 1.05 - .42 * k ** 1.3, lambda k: math.pi + 1.05 + .42 * k ** 1.3, .0100, p.M2, 11, 21, .0036, spine=heel_ax)      # the heel's counter
cut(.372, .112, math.pi - .19, math.pi + .19, .0112, p.S5, 14, 5, .0028, spine=heel_ax, amount=.2)                                            # a strip over the back seam
rows = [.122 + (s_top - .012 - .122) * i / 6 for i in range(7)]; lace(rows, half, .0088, .0022, TWINE, p.S1, bow=True)
strap(.142, p.S5, .0098, .0118, 1.35, p.S1, tilt=.010)
G, D, R = cuff(.448, .362, p.S2, seed=4, split=1.75, hang=.006, puff=.012)
# a patch on the outer side, sewn on with big stitches
Q, N1 = cut(s_at(.232), s_at(.306), 1.02, 1.86, .0108, PLAID, 9, 11, .0022, amount=.11, part="patch")
hoop_n = lambda A: np.concatenate([A[0], A[1:, -1], A[-1, ::-1][1:], A[::-1, 0][1:]]); O = hoop_n(Q); M = hoop_n(N1)
for x in np.arange(0, len(O) - 1, 1.55): i = int(x); f = x - i; c = O[i] * (1 - f) + O[i + 1] * f; n = unit(M[i]); t = unit(O[i + 1] - O[i]); o = np.cross(t, n); o = o if o.dot(c - O.mean(0)) > 0 else -o; w = np.linspace(-1, 1, 5)[:, None]; tube(c + (o + t * .25) * .0048 * w + n * (.0018 * (1 - w ** 2) - .0004), .0010, TWINE, "stitch", 4, 40)
# straw and wheat in the top
ax = np.array([-.153, .062, 0])
for i in range(34):
    a = rng.uniform(0, TAU) if i < 14 else rng.normal(1.5, .45); d = np.array(S.Y) * math.cos(a) + np.array(S.X) * math.sin(a); r = R[int(((a - (1.75 - np.pi)) % TAU) / TAU * 60)] - .001; g = unit(Z_ + d * rng.normal(.20, .16) + rng.normal(size=3) * .14); ln = rng.uniform(.025, .062); x = np.linspace(0, 1, 5)[:, None]; tube(ax + d * r + Z_ * .425 + g * (ln + .02) * x + d * rng.normal(.008, .010) * x ** 2, rng.uniform(.0011, .0018), WHEAT_, "straw", 4, 5)
for a, ln, le, sz in ((1.30, .105, .75, 1.1), (1.62, .125, .55, 1.2), (1.98, .095, .85, 1.05)):
    d = np.array(S.Y) * math.cos(a) + np.array(S.X) * math.sin(a); r = R[int(((a - (1.75 - np.pi)) % TAU) / TAU * 60)] - .001; x = np.linspace(0, 1, 16)[:, None]; ear(ax + d * r + Z_ * .415 + unit(Z_ + d * le * .5) * ln * x + d * .040 * le * x ** 2 - Z_ * .018 * x ** 3, sz, WHEAT_)
tally(); end()
