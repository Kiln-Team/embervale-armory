"""Blender (headless): the Lilypad Warden: tall waxed fishing boots with rolled tops, a net with corks slung round them, and gloves to go with them: make.py -- feet|hands"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest_b")]
from workboot import *  # noqa
from trim import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)
if which == "feet": last()
D_ = lambda a: np.array(S.Y) * math.cos(a) + np.array(S.X) * math.sin(a)

CORK = (p.S3[0] + .19, p.S3[1], p.S3[2], p.S3[3]); HD = (p.S3[0], p.S3[1], p.S3[0] + .17, p.S3[3])


def lily(c, up, r, seed=0):
    """a water lily: three whorls of petals round a yellow heart"""
    up = unit(np.asarray(up, float)); s = unit(np.cross(up, (0, 1, .1))); t = np.cross(up, s); c = np.asarray(c, float)
    for w_, (cnt, el, L, wd) in enumerate(((9, .12, 1.0, .34), (8, .62, .86, .30), (6, 1.08, .64, .25))):
        for i in range(cnt): g = TAU * (i + .5 * (w_ % 2)) / cnt + seed; o = s * math.cos(g) + t * math.sin(g); d = o * math.cos(el) + up * math.sin(el); petal(c + o * r * .08, d, up * math.cos(el) - o * math.sin(el), r * L, r * wd, p.S2, curl=-.10, cup=.35, thick=.0014, rows=7, cols=4, sharp=.6)
    for i in range(9): g = TAU * i / 9; o = s * math.cos(g) + t * math.sin(g); tube(np.array([c + up * r * .10, c + up * r * .36 + o * r * .12, c + up * r * .46 + o * r * .22]), [r * .035, r * .035, r * .06], p.S5, "heart", 4, 14)
def leafpad(c, up, d, r):
    """a small lily pad under the flower, its notch away from d"""
    up = unit(np.asarray(up, float)); d = unit(np.asarray(d, float) - up * np.dot(d, up)); s = np.cross(up, d); a = np.linspace(-2.75, 2.75, 25); k = np.array([.04, .35, .7, .93, 1.0]); G = np.array([[c + (d * math.cos(x) + s * math.sin(x)) * r * q + up * (.0016 * q + .0022 * math.sin(x * 4) * q ** 2 - (.10 * r * q ** 2)) for x in a] for q in k]); slab(G, .0016, p.S4, "pad", np.stack(np.broadcast_arrays(np.linspace(.02, .98, 25)[None], 1 - .97 * k[:, None]), -1), np.broadcast_to(up, G.shape))
def hook(c, n, down, r=.011):
    q = np.linspace(-.2, 3.9, 13)[:, None]; s = np.cross(n, down); C = np.concatenate([c + n * .002 - down * r * 1.6 * (1 - np.linspace(0, 1, 4)[:-1, None]), c + n * .002 + s * r * .62 - s * r * .62 * np.cos(q) + down * r * .75 * np.sin(q)]); tube(C, np.interp(np.arange(len(C)), [0, len(C) - 3, len(C) - 1], [.0011, .0011, .0003]), p.S1, "hook", 6, 9); ring(c + n * .002 - down * r * 1.75, n, .0022, .0007, p.S1, n=11, sides=5)
if which == "hands":
    from workglove import *  # noqa
    import hand
    L = ready(); hand.body(p.L_A, p.L_B, p.L_SOLE, tips=(.030, .026)); hand.sew(HD, p.M2); U, O, D0 = (np.array(x) for x in (S.UP, S.OUT, S.SIDE)); ax_ = lambda k: Vector(L.at(k))
    G, N1 = cut(-.008, lambda x: -.060 - .010 * math.sin(math.pi * x), -.95, .95, .0034, HD, 10, 19, .0026, spine=L.spine, puff=.0008, part="back"); f = sheet(G, N1); edge_seam(G, N1, HD, p.M2, lines=("low", "left", "right"), r=.0012, gap=.0082)
    for k in (.3, .5, .7): lay(f, np.stack([np.zeros(6), np.linspace(-.5, .5, 6)], -1), .0017, HD, (k, .5), (.01, .036), taper=False)
    # the forearm: waxed leather laced over, a net over it, corks round the wrist
    T = np.linspace(-np.pi, np.pi, 49); Z = np.linspace(.150, .030, 9); A3 = []
    for z in Z: c = L.at(z); r = np.array([reach(Vector(c), Vector(O * math.cos(a) + D0 * math.sin(a)), .13) or np.nan for a in T]); r = np.where(np.isnan(r), np.nanmedian(r), r); r[0] = r[-1] = .5 * (r[0] + r[-1]); r = np.convolve(np.r_[r[-3:-1], r, r[1:3]], np.ones(5) / 5, "valid"); A3.append((c, r))
    N2 = O * np.cos(T)[:, None] + D0 * np.sin(T)[:, None]; G = np.array([c + N2 * (r + .0050)[:, None] for c, r in A3]); f = sheet(G, np.broadcast_to(N2, G.shape)); net(f, 0, 1, 0, 1, 12, 5, .0011, p.M2, lift=.0012)
    coil(ax_, S.OUT, S.SIDE, -np.pi, np.pi + TAU * 2, .020, .034, .0036, .0060, p.M2, 130, .0034)
    P = np.array([L.at(.050) + (O * math.cos(a) + D0 * math.sin(a)) * ((reach(Vector(L.at(.050)), Vector(O * math.cos(a) + D0 * math.sin(a)), .13) or .05) + .0125) for a in np.linspace(-np.pi, np.pi, 50)]); corks(P, .0082, .0150, CORK, p.M2, .0262, 3)
    G, D, R = cuff(min(S.top, .225) + .006, .142, p.M1, seed=8, split=None, hang=.003, puff=.013, off=.009, wave=.0022)
    d = O * math.cos(.35) + D0 * math.sin(.35); c = L.at(.150); b = c + d * ((reach(Vector(c), Vector(d), .13) or .05) + .024); leafpad(b, d, -U, .030); lily(b + d * .002, d, .0215)
    f = sheet(G, D); b, n = f(.30, .55, .0006); hook(b, n, -U, .0085)
    tally(); end(); sys.exit()
sole(p.L_SOLE, p.L_SOLE, p.M2, p.S1, out=.0100)
# ---- one waxed piece over the foot, a tongue-shaped cap on the toe, the seam high over the instep
G, D = cut(.050, s_at(.205), lambda k: -2.05 - .45 * k, lambda k: 2.05 + .45 * k, .0050, p.L_A, 20, 33, .0036, puff=.001); 
G, D = toe(.0084, HD, back=1.72, scallop=.0, dip=.16); edge_seam(G, D, HD, p.M2, lines=("low",), r=.0018, ins=-.0060)
G, D = cut(lambda x: .150 - .050 * abs(2 * x - 1) ** 1.6, .0165, lambda k: math.pi - 1.0 - .50 * k ** 1.3, lambda k: math.pi + 1.0 + .50 * k ** 1.3, .0106, HD, 13, 21, .0036, spine=heel_ax); edge_seam(G, D, HD, p.M2, lines=("top", "left", "right"), r=.0018)
# ---- the leg, waxed, with a seam down each side
G, D, aa = shaft_(.374, .118, p.L_A, seam=math.pi, off=.0095, thick=.0042, folds=.0046, at_=.80, wide=.24, flare=.002, low_wave=lambda a: -.026 * max(math.cos(a), 0) ** 2); f = sheet(G, D); tube(G[:, 0] + D[:, 0] * .001, .0030, HD, "seam", 6, 9); edge_seam(G, D, HD, p.M2, lines=("low",), r=.0020)
for x in (.25, .75): q = [f(x, y, .0004) for y in np.linspace(.02, .97, 34)]; tube(np.array([a for a, _ in q]), .0020, HD, "seam", 6, 9); stitches(np.array([f(x + .012, y, .0002)[0] for y in np.linspace(.02, .97, 34)]), q[0][1], p.M2, .0098, .0060, .0010)
strap(.140, HD, .0090, .0180, .95, p.S1, tilt=.012); strap(.318, HD, .0080, .0140, 1.9, p.S1)
# ---- the net, slung from under the top round the outer side and the back, corks along its foot
net(f, .10, .72, .16, .62, 11, 5, .0014, p.M2, lift=.0022); C_ = np.array([f(x, .62 + .035 * math.sin(math.pi * (x - .10) / .62 * 3) ** 2 + .02, .0085)[0] for x in np.linspace(.10, .72, 60)]); corks(C_, .0105, .0180, CORK, p.M2, .0330, 5); cord(np.array([f(x, .15, .0026)[0] for x in np.linspace(.0, 1, 60)]), .0024, p.M2)
# ---- the top rolled over twice, its pale lining outside
G, D, R = cuff(.446, .366, p.M1, seed=5, split=None, hang=.004, puff=.018, off=.0125, wave=.0030, thick=.005); c = np.array([-.153, .062, 0]); q = np.linspace(-np.pi, np.pi, 61); w_ = .0022 * np.sin(4 * q + 1); tube(np.concatenate([c + D * (R + .0150)[:, None] + Z_ * (.446 + w_)[:, None], (c + D * (R + .0150)[:, None] + Z_ * (.446 + w_)[:, None])[1:2]]), .0088, p.M1, "roll", 9, 7); f = sheet(G, D)
d = D_(1.0); c = LIMB_.at(.392); b = c + d * ((reach(Vector(c), Vector(d), .15) or .07) + .034); leafpad(b, d, -Z_, .040); lily(b + d * .002, d, .029)
b, n = f(.86, .55, .001); hook(b, n, -Z_, .012); b, n = f(.90, .60, .001); hook(b, n, -Z_, .010)
tally(); end()
