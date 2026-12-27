"""Blender (headless): the Copper Warden's boots: dark hobnailed leather with a copper toe guard, a blue-grey canvas gaiter buttoned at the side with copper, a turned-down
navy wool top: make.py -- feet|hands"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest_b")]
from workboot import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)
if which == "feet": last()
if which == "chest":
    sys.path.insert(0, ME); from chest import build_chest
    build_chest(ME); sys.exit()
TWINE = (p.S3[0], p.S3[1], p.S3[0] + .17, p.S3[3]); STRAW = (p.S3[0] + .19, p.S3[1], p.S3[2], p.S3[3]); D_ = lambda a: np.array(S.Y) * math.cos(a) + np.array(S.X) * math.sin(a)
if which == "hands":
    from workglove import glove
    glove(p.M1, p.S5, p.S5, p.S1, TWINE, p.S2, STRAW, 0, 9, None, True); sys.exit()
sole(p.S4, p.L_SOLE, TWINE, p.S1)
cut(.060, s_at(.225), lambda k: -2.0 - .5 * k, lambda k: 2.0 + .5 * k, .0040, p.M1, 20, 33, .0036, puff=.001)                                   # the vamp, in one piece over the instep
toe(.0074, p.M1, back=1.90, scallop=.0)
G_, N1 = toe(.0092, p.S1, back=1.12, wide=1.95, dip=.10, rows=9, cols=29, thick=.0022, amount=.30); E_ = G_[-1]; tube(E_ + N1[-1] * .0002, .0021, p.S1, "rim", 6, 9)      # the copper guard
for j in (4, 9, 14, 19, 24): stud(G_[-2, j] + N1[-2, j] * .0002, N1[-2, j], .0044, p.S1, 9)
cut(lambda x: .124 - .034 * abs(2 * x - 1) ** 1.6, .0175, lambda k: math.pi - 1.05 - .42 * k ** 1.3, lambda k: math.pi + 1.05 + .42 * k ** 1.3, .0085, p.S5, 11, 21, .0036, spine=heel_ax)      # the heel's counter
# the gaiter: canvas once round the shin, lapped on the outer side, spread over the instep
LAP = 1.45; ROW, COL = 24, 61; low = lambda a: .150 - .038 * max(math.cos(a), 0) ** 2.2 - .012 * max(-math.cos(a), 0)
def leg(a, z, o):
    c, u = heel_ax(z); d = D_(a); q = max([reach(Vector(c + Z_ * h), Vector(d), .16) or .03 for h in (-.008, 0, .008)]); return c, d, q
aa = np.linspace(LAP - .10, LAP + TAU + .12, COL); C, DD, R = np.zeros((ROW, COL, 3)), np.zeros((ROW, COL, 3)), np.zeros((ROW, COL))
for j, a in enumerate(aa):
    for i, k in enumerate(np.linspace(0, 1, ROW)): C[i, j], DD[i, j], R[i, j] = leg(a, .372 + (low(a) - .372) * k, 0)
for _ in range(6): R[:, 1:-1] = np.maximum(R[:, 1:-1], .5 * R[:, 1:-1] + .25 * (R[:, 2:] + R[:, :-2])); R[1:-1] = np.maximum(R[1:-1] * .96, .5 * R[1:-1] + .25 * (R[2:] + R[:-2])); q = .5 * (R[:, 2:4].mean(1) + R[:, -5:-3].mean(1)); R[:, :3] = .5 * R[:, :3] + .5 * q[:, None]; R[:, -4:] = .5 * R[:, -4:] + .5 * q[:, None]
k = np.linspace(0, 1, ROW)[:, None]; wr = .0030 * np.sin(k * 24 + 2.2 * np.sin(aa * 2)) * np.exp(-((k - .62) / .30) ** 2) + .0016 * np.sin(aa * 9 + k * 5); lap = np.interp(np.arange(COL), [0, 2, COL - 5, COL - 1], [.0, .0, .0045, .0055]); P = C + DD * (R + .0078 + wr + lap + .006 * k ** 6)[..., None]
slab(P, .0032, p.M2, "gaiter", np.stack(np.broadcast_arrays(.02 + .96 * np.linspace(0, 1, COL)[None], .97 - .60 * k), -1), DD); tube(P[-1] - DD[-1] * .0014, .0032, p.S5, "hem", 6, 9); tube(P[:, -1] - DD[:, -1] * .0012, .0028, p.S5, "hem", 6, 9)
for i in (2, 5, 8, 11, 14, 17, 20): b, n = P[i, -3], unit(DD[i, -3]); lathe([(.0072, -.0012), (.0074, .0010), (.0062, .0022), (.0046, .0016), (.0030, .0026), (0, .0032)], p.S1, b + n * .0014, n, 12, "button"); t = unit(P[i, -1] - P[i, -4]); q = np.linspace(0, np.pi, 9); u = np.cross(n, t); tube(b + n * .0008 + t * (.0062 + .0075 * np.sin(q))[:, None] + u * (.0052 * np.cos(q))[:, None], .0012, TWINE, "loop", 5, 9)
for a in (LAP + .35, LAP + math.pi + 1.0):                                                                                                       # the strap under the arch
    b = leg(a, low(a) + .012, 0); s = np.linspace(0, 1, 9); T0 = b[0] + b[1] * (b[2] + .0125); y = -.004; x = -.172 + (1 if D_(a)[0] > 0 else -1) * .058; T1 = np.array([x, .012, .016]); C1 = T0 * (1 - s[:, None]) + T1 * s[:, None] + np.array([np.sign(D_(a)[0]), 0, 0]) * (.007 * np.sin(np.pi * s))[:, None]; band(C1, np.array([np.sign(D_(a)[0]), -.15, .25]), .0085, p.S5, "strap", 0, .0030, 1); stud(T0 + b[1] * .002 + Z_ * -.004, b[1], .0046, p.S1, 9)
strap(.338, p.S5, .0092, .0190, .72, p.S1)
G, D, R2 = cuff(.448, .372, p.S2, seed=11, split=-2.4, hang=.004, puff=.013, off=.010)
Bk = len(G); i0 = Bk - 3
stitches(G[i0], D, p.S1, .0125, .0075, .0011)                                                                                                    # a hem sewn with copper-red thread
ax = np.array([-.153, .062, 0]); at_ = lambda a: R2[int(((a - (-2.4 - np.pi)) % TAU) / TAU * 60)] + .001
for i in range(26):
    a = rng.uniform(0, TAU) if i < 9 else rng.normal(1.7, .40); d = D_(a); g = unit(Z_ + d * rng.normal(.20, .16) + rng.normal(size=3) * .14); ln = rng.uniform(.022, .055); x = np.linspace(0, 1, 5)[:, None]; tube(ax + d * at_(a) + Z_ * .425 + g * (ln + .02) * x + d * rng.normal(.008, .010) * x ** 2, rng.uniform(.0011, .0017), STRAW, "straw", 4, 5)
for a, ln, le in ((1.45, .100, .70), (1.85, .085, .85)): d = D_(a); x = np.linspace(0, 1, 16)[:, None]; ear(ax + d * at_(a) + Z_ * .415 + unit(Z_ + d * le * .5) * ln * x + d * .040 * le * x ** 2 - Z_ * .018 * x ** 3, 1.05, STRAW)
tally(); end()
