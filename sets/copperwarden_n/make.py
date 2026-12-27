"""Blender (headless): the Copper Warden's boots and gloves of copperwarden_b, without straw and wheat: a tinker's small things on the cuffs instead (a leather strip with
loops, an awl, a file, a coil of copper wire): make.py -- feet|hands. Everything else is laid down in the same order and is the same."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest_b")]
from workboot import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)
if which == "feet": last()
TWINE = (p.S3[0], p.S3[1], p.S3[0] + .17, p.S3[3]); STEEL = (p.S3[0] + .19, (p.S3[1] + p.S3[3]) / 2 + .005, p.S3[2], p.S3[3]); WOOD = (p.S3[0] + .19, p.S3[1], p.S3[2], (p.S3[1] + p.S3[3]) / 2 - .005); D_ = lambda a: np.array(S.Y) * math.cos(a) + np.array(S.X) * math.sin(a)


def tinker(G, D, split, U, tools, coil_, size=1.0):
    """a tinker's things on a turned-down cuff: G, D = its rows from the edge down and the ways out; tools = [(angle, kind, how far it stands over the loops, below)], coil_ = (angle, row 0 .. 1)"""
    n, U = G.shape[1], np.array(U); mid = np.mean([a for a, *_ in tools])
    def on_cuff(a, f, off=0.0):
        j = ((a - split + np.pi + .05) % TAU) / (TAU + .14) * (n - 1); i = f * (len(G) - 1); A_, B_ = int(j), int(i); u, v = j - A_, i - B_; A2, B2 = min(A_ + 1, n - 1), min(B_ + 1, len(G) - 1); q = (G[B_, A_] * (1 - u) + G[B_, A2] * u) * (1 - v) + (G[B2, A_] * (1 - u) + G[B2, A2] * u) * v; d = unit(D[A_] * (1 - u) + D[A2] * u); return q + d * off, d
    lo, hi = min(a for a, *_ in tools) - .27 * size, max(a for a, *_ in tools) + .27 * size; F0 = .44
    line_ = np.linspace(lo, hi, 61); bump = np.zeros(61)
    for a, *_ in tools: bump = np.maximum(bump, np.sqrt(np.clip(1 - ((line_ - a) / (.115 * size)) ** 2, 0, 1)))
    Q = [on_cuff(a, F0, .0024 + .0098 * size * b) for a, b in zip(line_, bump)]; band(np.array([q for q, _ in Q]), np.array([d for _, d in Q]), .0080 * size, p.S5, "loops", 0, .0020, 2)      # the strip, raised into a loop over every tool
    for a in [lo + .06 * size, hi - .06 * size] + [(x[0] + y[0]) / 2 for x, y in zip(tools[:-1], tools[1:])]: b, d = on_cuff(a, F0, .0026); lathe([(.0046 * size, -.0006), (.0044 * size, .0012), (.0026 * size, .0026), (0, .0030)], p.S1, b, d, 11, "rivet")
    for a, kind, over, under in tools:
        b, d = on_cuff(a, F0, .0066 * size); t = unit(np.cross(U, d)); top = on_cuff(a, .06, .0066 * size)[0]; low = on_cuff(a, .86, .0060 * size)[0]; e = unit(top - low + d * .004); g = lambda x: b + e * (x * size)
        if kind == "awl":                                            # a turned handle of pale wood, a copper ring, a steel point that goes down behind the loop
            lathe([(0, .036), (.0030, .0355), (.0056, .033), (.0066, .028), (.0060, .021), (.0046, .013), (.0044, .007), (.0050, .003), (.0050, .000), (0, .000)][::-1] if False else [(r_ * size, z_ * size) for r_, z_ in [(0, 0), (.0050, 0), (.0050, .003), (.0044, .007), (.0046, .013), (.0060, .021), (.0066, .028), (.0056, .033), (.0030, .0355), (0, .036)]], WOOD, g(over), e, 14, "handle")
            lathe([(r_ * size, z_ * size) for r_, z_ in [(.0042, -.0070), (.0054, -.0066), (.0056, -.0010), (.0052, .0012)]], p.S1, g(over), e, 14, "ferrule"); tube(np.stack([g(over - .004), g(-.004), g(-under * .7), g(-under)]), np.array([.0024, .0023, .0016, .0004]) * size, STEEL, "point", 8, 9)
        elif kind == "file":                                         # a flat file, its tang in a short handle wound with twine
            x = np.linspace(-under, over, 7); loft(np.stack([g(y) for y in x]), t, d, np.array([.0034, .0046, .0050, .0050, .0050, .0048, .0044]) * size, .0015 * size, STEEL, "file", 9, 10, .35); x = np.linspace(over - .002, over + .026, 9); loft(np.stack([g(y) for y in x]), t, d, np.array([.0046, .0052, .0048, .0046, .0048, .0054, .0060, .0056, .0030]) * size, np.array([.0036, .0040, .0038, .0036, .0038, .0042, .0046, .0042, .0022]) * size, WOOD, "handle", 9, 12, .85)
            q = np.linspace(0, TAU * 4, 49)[:, None]; tube(g(over) + e * (.0015 + .0085 * q / q[-1]) * size + t * (.0058 * size * np.cos(q)) + d * (.0046 * size * np.sin(q)), .0009 * size, TWINE, "wound", 5, 9)
        else:                                                        # tongs: two arms from a pin, their ends bent outwards
            for s_ in (-1, 1):
                x = np.array([(-under, .0012), (-under * .55, .0052), (-.004, .0020), (0, 0), (over * .35, -.0040), (over * .8, -.0066), (over, -.0072)]); C = np.stack([g(y) + t * (s_ * z * size) + d * (.0011 * s_ * size) for y, z in x]); tube(C, np.array([.0014, .0022, .0026, .0030, .0024, .0022, .0026]) * size, STEEL, "tongs", 8, 9)
            lathe([(.0040 * size, 0), (.0036 * size, .0014), (0, .0022)], p.S1, g(0) + d * .0030 * size, d, 10, "rivet")
    a, f = coil_; c, d = on_cuff(a, f, .0072 * size); up = unit(U - d * U.dot(d)); t = np.cross(up, d); size = size * 1.18; r0 = .0175 * size; h, dh = on_cuff(a, f - .27, .0030); q = np.linspace(0, TAU * 6.0, 6 * 26 + 1); k = np.random.default_rng(9)      # the coil of copper wire, bound twice, on a tab of leather
    o = np.stack([.0012 * np.sin(q / 6 * 1.0 + 1) + .0021 * np.cos(q / 6 * 2.0) , .0024 * np.sin(q / 6 * 3 + .4)], 1) * size; rr = r0 + o[:, 0] + .0008 * size * np.sin(q * .5 + 2); bent = -.0030 * size * np.cos(q) ** 2
    W_ = c + t * (rr * np.cos(q))[:, None] + up * (rr * 1.08 * np.sin(q) - .000)[:, None] + d * (o[:, 1] + bent)[:, None]; tail = W_[-1] + np.stack([t * .003 - up * .004, t * .007 - up * .009 + d * .002, t * .006 - up * .015 + d * .003]) * size; tube(np.concatenate([W_, tail]), .00125 * size, p.S1, "wire", 6, 9)
    for x in (3.75, 5.6): m = c + (t * math.cos(x) + up * math.sin(x) * 1.08) * r0 - d * .003 * size * math.cos(x) ** 2; r1 = t * math.cos(x) + up * math.sin(x); s_ = np.cross(d, r1); y = np.linspace(0, TAU * 3, 37)[:, None]; tube(m + s_ * ((y / y[-1] - .5) * .0042 * size) + r1 * (.0048 * size * np.cos(y)) + d * (.0044 * size * np.sin(y)), .0009 * size, TWINE, "wound", 5, 9)
    y = np.linspace(0, 1, 15); K_ = np.interp(y, [0, .3, .55, .75, 1], [.0, .55, 1.0, .75, .25]); O_ = np.interp(y, [0, .3, .5, .62, .75, 1], [.0010, .0070, .0118, .0118, .0030, .0006]) * size; q0 = h; q1 = c + up * r0 * 1.08 - d * .0072 * size
    P = np.stack([q0 * (1 - z) + (q1 - up * .0060 * size) * z + d * o_ for z, o_ in zip(K_, O_)]); band(P, np.broadcast_to(d, P.shape) + 0, .0062 * size, p.S5, "tab", 0, .0018, 1); lathe([(.0046 * size, 0), (.0044 * size, .0014), (.0026 * size, .0028), (0, .0032)], p.S1, h - up * .0022 * size + d * .0036 * size, d, 11, "rivet")


if which == "hands":
    import workglove as WG
    tube0, cuff0, tally0, got = WG.tube, WG.cuff, WG.tally, []
    WG.tube = lambda P, r, place, part, *a, **k: None if part == "straw" else tube0(P, r, place, part, *a, **k); WG.cuff = lambda *a, **k: got.append(cuff0(*a, **k)) or got[-1]
    WG.tally = lambda: (tinker(got[0][0], got[0][1], -2.2, LIMB_OF().up, [(-.62, "awl", .020, .030), (-.20, "tongs", .034, .026)], (.52, .56), .86), tally0()); import workboot as WB; LIMB_OF = lambda: WB.LIMB_
    WG.glove(p.M1, p.S5, p.S5, p.S1, TWINE, p.S2, p.S3, 0, 9, None, True); sys.exit()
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
tinker(G, D, -2.4, Z_, [(1.18, "file", .016, .034), (1.52, "awl", .020, .032), (1.88, "tongs", .036, .028)], (.60, .58))
tally(); end()
