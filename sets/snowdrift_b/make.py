"""Blender (headless): the Snowdrift Warden: thick felt boots in leather overshoes with knitted cuffs, wool standing out of them, and knitted mittens with the star: make.py -- feet|hands"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest_b")]
from workboot import *  # noqa
from trim import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)
if which == "feet": last()
D_ = lambda a: np.array(S.Y) * math.cos(a) + np.array(S.X) * math.sin(a)

os.environ.setdefault("FUR", "3")
def bobble(c, r, seed=0):
    """a ball of wool"""
    q = np.random.default_rng(seed); c = np.asarray(c, float); pearl(c, r * .80, p.S5, 9)
    for i in range(46): z = 1 - 2 * (i + .5) / 46; a = i * 2.39996; o = np.array([math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z]); d = unit(o + q.normal(size=3) * .18); tube(np.array([c + d * r * .70, c + d * r * .9, c + d * r * q.uniform(1.0, 1.12)]), [r * .20, r * .20, r * .10], p.S5, "bobble", 4, 20)
def cords(b, d, down, side, ln=(.060, .085), r=.0085):
    """two twisted cords from one knot, a ball of wool at each end"""
    lathe([(0, -.006), (.005, -.004), (.0062, 0), (.005, .004), (0, .006)], p.S5, b + d * .003, side, 9, "knot")
    for i, (sg, L) in enumerate(zip((1, -1), ln)): k = np.linspace(0, 1, 8)[:, None]; C = b + d * (.003 + .008 * np.sin(k * 2.4)) + down * L * k + side * sg * (.004 + .014 * k); cord(C, .0019, p.S5); bobble(C[-1] + down * r * .7, r, i)
if which == "hands":
    from workglove import *  # noqa
    import hand
    L = ready(); hand.body(p.L_A, p.L_B, p.L_SOLE, tips=(-1, -1), fuller=.0040, relax=14); U, O, D0 = (np.array(x) for x in (S.UP, S.OUT, S.SIDE)); hand.HAND.seams = [None]
    G, N1 = hand.mitten(p.M1); f = sheet(G, N1)
    # a patch of suede in the palm, sewn on with wool
    q = np.linspace(0, TAU, 33); oval = np.stack([np.sign(np.cos(q)) * np.abs(np.cos(q)) ** .8 * .62, np.sign(np.sin(q)) * np.abs(np.sin(q)) ** .8], -1); g2 = sheet(np.concatenate([G[:, 20:], G[:, 1:21]], 1), np.concatenate([N1[:, 20:], N1[:, 1:21]], 1)); patchwork(g2, oval, (.5, .47), .050, p.M2, thick=.0020, lift=.0018, thread=p.S2)
    # the cuff: knitted, turned over, wool at both its edges
    G, D, R = cuff(min(S.top, .225) + .004, .050, p.S2, seed=2, split=None, hang=.0, puff=.007, off=.010, wave=.0008, thick=.006, roll=False)
    for z, dn, ln, o, sd in ((G[-1], -U, .030, .000, 1), (G[-2], -U, .030, .002, 2)): b = z[:-1][::2 if sd else 1] + D[:-1][::2] * o; fur(b, D[:-1][::2], dn, ln, .0100, p.S4, sd, .35)
    c = L.at(.215)
    for j in range(2): a = np.linspace(-np.pi, np.pi, 26, False) + .12 * j; m = np.array([O * math.cos(x) + D0 * math.sin(x) for x in a]); r = np.array([R[int(((x - np.pi - (-np.pi)) % TAU) / TAU * 60)] for x in a]); fur(L.at(.222) + m * (r[:, None] + .004 - .008 * j), m, U, .026, .0100, p.S4, 20 + j, .30)
    b, n = on(.046, .95, .012); cords(b, n, -U, unit(np.cross(U, n)), (.030, .046), .0080)
    tally(); end(); sys.exit()
# ---- the overshoe of leather, sewn round
sole(p.S3, p.L_SOLE, p.S2, p.S1, welt=True)
G, D = toe(.0092, p.M2, back=1.95, wide=2.05, scallop=.0, dip=.0); edge_seam(G, D, p.S3, p.S2, lines=("low",), r=.0020, ins=-.0062)
for sg in (1, -1):
    G, D = cut(lambda x: .064 + .0 * x, lambda x: .150, lambda k: sg * (.98 + .30 * k), lambda k: sg * 2.45, .0082, p.M2, 13, 13, .0036, puff=.001); edge_seam(G, D, p.S3, p.S2, lines=("left",), r=.0018)
G, D = cut(lambda x: .112 - .020 * abs(2 * x - 1) ** 1.6, .0145, lambda k: math.pi - 1.15 - .40 * k ** 1.3, lambda k: math.pi + 1.15 + .40 * k ** 1.3, .0112, p.M2, 11, 23, .0036, spine=heel_ax); edge_seam(G, D, p.S3, p.S2, lines=("top", "left", "right"), r=.0018)
# ---- the leg: felt as thick as a finger
G, D, aa = shaft_(.362, .118, p.L_A, seam=math.pi, off=.0150, thick=.0080, folds=.0030, at_=.78, wide=.30, flare=.004, low_wave=lambda a: -.014 * max(math.cos(a), 0) ** 2); f = sheet(G, D); tube(G[:, 0] + D[:, 0] * .001, .0030, p.S3, "seam", 6, 9); tube(G[-1] - D[-1] * .002, .0030, p.S3, "seam", 6, 9)
# laced crosswise with a leather thong
for sg in (1, -1): coil(shin_ax(.350, .140), S.Y, S.X, -3.0 * sg, (-3.0 + TAU * 1.5) * sg, 0, 1, .0052, .0245, p.S3, 90, .0030)
strap(.138, p.S3, .0088, .0265, 1.2, p.S1, tilt=.008)
# ---- the knitted cuff with the star, wool out of the top and below
G, D, R = cuff(.448, .335, p.M1, seed=2, split=None, hang=.0, puff=.008, off=.0185, wave=.0010, thick=.006, roll=False)
for j in range(2): b = G[-1 - j][:-1][::2] + D[:-1][::2] * .002 * j; fur(b, D[:-1][::2], -Z_, .036, .0125, p.S4, 5 + j, .30)
a = np.linspace(-np.pi, np.pi, 61); 
for j in range(3): b = np.array([-.153, .062, .446]) + D[j % 2:-1:2] * (R[j % 2:-1:2] + .012 - .006 * j)[:, None]; fur(b, D[j % 2:-1:2], Z_, .030, .0125, p.S4, 9 + j, .30 - .12 * j)
c, d = LIMB_.at(.338), D_(.75); b = c + d * ((reach(Vector(c), Vector(d), .14) or .07) + .034); cords(b, d, -Z_, unit(np.cross(Z_, d)), (.060, .088), .0145)
tally(); end()
