"""Blender: feet.py -- <set>: sewn boots on harvest_b/workboot.py's last for dunewalker, sunlily, lapis, glasswing -> <set>_n/glb/feet_rigged.glb. Angles: 0 = front, + = the leg's outer side"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "kit3"), os.path.join(HERE, "..", "harvest_b")]
from workboot import *  # noqa
name = sys.argv[-1]; p = begin(os.path.abspath(os.path.join(HERE, "..", name + "_n")), "feet"); last(); D_ = lambda a: np.array(S.Y) * math.cos(a) + np.array(S.X) * math.sin(a)


def thin(o, most):
    """fewer triangles: flat stretches first, edges and pictures stay"""
    n = sum(len(q.vertices) - 2 for q in o.data.polygons)
    if n > most: m = o.modifiers.new("thin", "DECIMATE"); m.ratio = most / n; m.use_collapse_triangulate = True; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="thin"); [setattr(q, "use_smooth", True) for q in o.data.polygons]
    print("PARTS thinned from", n, "to", sum(len(q.vertices) - 2 for q in o.data.polygons)); return o


MOST = dict(dunewalker=20800, sunlily=20500, lapis=20500, glasswing=22500); build0 = K3.build; K3.build = lambda n: thin(build0(n), MOST[name]) if n == "extra" else build0(n)


def edge(P, D, r=.0019, place=None, off=.0006): E, N1 = hoop(P), hoop(D); tube(np.concatenate([E, E[:2]]) + np.concatenate([N1, N1[:2]]) * off, r, place or p.S1, "rim", 6, 9)
def low_edge(P, D, r=.0021, off=.0006): tube(P[-1] + D[-1] * off, r, p.S1, "rim", 6, 9)
def row(P, D, place, gap=.0110, ln=.0064, r=.0010): stitches(P, D, place, gap, ln, r)
def shaft_(top, m, lap=3.20, half=.40, bottom=.098):
    """the two facings, from the ball of the foot up the shin, sewn together behind"""
    s1 = s_at(top); lo = lambda k: np.interp(k, [0, .22, .42, .56, 1], [1.95, 2.0, 2.45, 3.05, lap])
    for sg in (1, -1): P, D = cut(lambda x: bottom - .022 * x, lambda x: s1 - .010 * math.sin(math.pi * x), lambda k: sg * (half - .10 * (1 - k) ** 3), lambda k: sg * lo(k), .0062 + .0004 * sg, m, 26, 19, .0036); row(P[1:-1, 1], D[1:-1, 1], p.S4)
def counter(m, off=.0098): P, D = cut(lambda x: .124 - .030 * abs(2 * x - 1) ** 1.6, .0145, lambda k: math.pi - 1.05 - .42 * k ** 1.3, lambda k: math.pi + 1.05 + .42 * k ** 1.3, off, m, 11, 21, .0036, spine=heel_ax); row(P[1], D[1], p.S4)
def wound(z0, z1, n, off, m, hw=.0125, seed=0):
    q = np.random.default_rng(seed); th = np.linspace(-np.pi, np.pi, 45)
    for i, z in enumerate(np.linspace(z1, z0, n)):
        t = (.007 if i % 2 else -.007) * q.uniform(.7, 1.2); c = LIMB_.at(z); R = np.array([max(reach(Vector(c + Z_ * (t * math.sin(a) + h)), Vector(D_(a)), .13) or 0 for h in (-.01, 0, .01)) for a in th]); R = np.where(R > 0, R, np.median(R))
        for _ in range(4): R = .5 * R + .25 * (np.roll(R, 1) + np.roll(R, -1))
        R[0] = R[-1] = .5 * (R[0] + R[-1]); P = np.array([c + Z_ * (t * math.sin(a) + .0012 * math.sin(5 * a + i)) + D_(a) * (r + off + .0012 * (i % 2)) for a, r in zip(th, R)]); band(P, np.array([D_(a) + Z_ * .10 for a in th]), hw, m, "wrap", 0, .0026, 2)
def gem(s, a, off, r, n=14): b, d = on(s, a, off); lathe([(r * 1.25, -.003), (r * 1.45, .001), (r * 1.30, .0034), (r * .95, .0034)], p.S1, b, d, n + 2, "setting"); lathe([(r, .002), (r * .86, .0046), (r * .5, .0066), (0, .0072)], p.S5, b, d, n, "stone")
def blade_(s0, h, ac, wide, off, m, tip=.06, belly=.40, rows=11, cols=7, lean=0.0, puff=.003, thick=.0028, rim=.0018):
    """a leaf that lies on the boot: root at s0, h metres along the spine, wide = half its angle"""
    w = lambda k: wide * float(np.interp(k, [0, belly * .5, belly, .72, .9, 1], [.40, .88, 1, .74, .38, tip])); P, D = cut(s0, s0 + h, lambda k: ac + lean * k - w(k), lambda k: ac + lean * k + w(k), off, m, rows, cols, thick, puff=puff, edge=False, soft=4, part="petal")
    if rim: edge(P, D, rim)
    tube(P[1:-1, cols // 2] + D[1:-1, cols // 2] * .0006, np.linspace(.0016, .0007, rows - 2), p.S1, "rib", 5, 9); return P, D


if name == "dunewalker":
    x0, y0, x1, y1 = p.M2; ym = (y0 + y1) / 2; MF, MC = (x0, ym + .005, x1, y1), (x0, y0, x1, ym - .005); TOP = .335; s1 = s_at(TOP); half = lambda s: float(np.interp(s, [.115, s_at(.13), s1], [.34, .34, .40])); sole(p.S4, p.L_SOLE, p.S2, p.S1)
    cut(.108, s_at(.350), lambda k: -.46, lambda k: .46, .0035, p.S2, 24, 9, .003, part="tongue", puff=.002); shaft_(TOP, p.S3, half=.34); P, D = toe(.0076, p.M1, back=1.75, wide=2.0, dip=.18, rows=11, cols=29, thick=.0026); low_edge(P, D); [stud(P[-2, j] + D[-2, j] * .0004, D[-2, j], .0036, p.S1, 9) for j in (5, 10, 14, 18, 23)]; counter(p.S3)
    rows = [.122 + (s_at(.245) - .122) * i / 5 for i in range(6)]; lace(rows, half, .0088, .0021, p.S4, p.S1, bow=False); wound(.262, .352, 5, .0088, p.S2, .0118, 3)
    P, D = cut(lambda x: s_at(.225) + .012 * abs(2 * x - 1) ** 2, lambda x: s_at(.372) - .010 * abs(2 * x - 1) ** 2, lambda k: -.62 - .14 * k, lambda k: .62 + .14 * k, .0165, p.M1, 17, 17, .0034, puff=.004, soft=5); edge(P, D, .0023); m = P.shape[1] // 2; tube(P[2:-2, m] + D[2:-2, m] * .0004, .0018, p.S1, "ridge", 6, 9)      # a shin plate of beaten bronze
    for z in (.248, .345): strap(z, p.S3, .0078, .0205 if z > .3 else .0195, 1.35, p.S1, tilt=.004)
    G, D, R = cuff(.452, .380, MC, seed=5, split=-2.4, hang=.005, puff=.012, off=.009); row(G[-3], D, p.S2, .0125, .0072, .0012)
    for i, (a, ln, z) in enumerate(((1.62, .098, .388), (1.98, .118, .392), (2.32, .092, .386))): b = LIMB_.at(z) + D_(a) * (R[int(((a + 2.4 + np.pi) % TAU) / TAU * 60)] + .022); feather(b, -Z_ + D_(a) * .10, D_(a), ln, .0165, MF, 40 + i, .08); lathe([(.0036, -.006), (.0046, 0), (.0036, .008), (0, .010)], p.S1, b + Z_ * .002, Z_, 9, "cap")
elif name == "sunlily":
    TOP = .330; s1 = s_at(TOP); half = lambda s: float(np.interp(s, [.115, s_at(.13), s1], [.30, .30, .36])); sole(p.S4, p.L_SOLE, p.S2, p.S1)
    cut(.108, s_at(.35), lambda k: -.46, lambda k: .46, .0035, p.M2, 24, 9, .003, part="tongue", puff=.002); shaft_(TOP, p.S3, half=.30); counter(p.S3)
    rows = [.158 + (s_at(.225) - .158) * i / 4 for i in range(5)]; lace(rows, half, .0088, .0021, p.S2, p.S1, bow=True, tails=.045)
    P, D = toe(.0070, p.S3, back=1.55, wide=2.0, dip=.10, rows=11, cols=27, thick=.0026); low_edge(P, D, .0018)
    for a, h, w, l in ((-.62, .092, .40, -.62), (.62, .092, .40, .62), (-.30, .112, .36, -.34), (.30, .112, .36, .34), (0, .126, .34, 0)): blade_(.136, -h, a, w, .0094 + .0018 * (abs(a) < .5) + .0018 * (a == 0), p.M1, lean=l, belly=.5)
    gem(.134, 0, .0135, .0072)      # a lily over the toes
    wound(.300, .340, 3, .0090, p.S2, .0118, 4)
    for ring_, (n, h, w, o, z) in enumerate(((6, .118, .43, .0150, .252), (6, .098, .40, .0195, .246))):            # the flower's cup: two rings of petals up the shin
        for i in range(n): a = (i + .5 * ring_) * TAU / n; blade_(s_at(z), h, a, w, o + .0006 * (i % 2), p.M1, belly=.46)
    P, D = strap(.247, p.S2, .0072, .0262, 1.4, p.S1); gem(s_at(.247), 0, .0300, .0098)
    G, D, R = cuff(.450, .392, p.M2, seed=7, split=-2.6, hang=.003, puff=.011, off=.009, lining=p.S1); row(G[-3], D, p.S1, .0105, .0062, .0010)
elif name == "lapis":
    TOP = .350; s1 = s_at(TOP); sole(p.S4, p.L_SOLE, p.S4, p.S1); cut(.070, s_at(.20), lambda k: -1.9 - .4 * k, lambda k: 1.9 + .4 * k, .0040, p.S3, 18, 31, .0036, puff=.001)
    LAP = .62                                                        # a tall boot that closes on the outer front with brass clasps
    P, D = cut(lambda x: s_at(.135) + .018 * math.cos(x * TAU + LAP) * 0, lambda x: s_at(TOP), lambda k: LAP - TAU + .10, lambda k: LAP, .0070, p.S3, 24, 49, .0036, edge=False, soft=5); tube(P[:, -1] + D[:, -1] * .0004, .0019, p.S1, "rim", 6, 9); tube(P[0] + D[0] * .0002, .0020, p.S1, "rim", 6, 9); row(P[1:-1, -3], D[1:-1, -3], p.S4)
    for i in range(5):
        b, d = on(s_at(.165 + .038 * i), LAP - .06, .0125); t = np.array(S.X) * math.cos(LAP) - np.array(S.Y) * math.sin(LAP); t = unit(t - d * t.dot(d)); loft(b + t * np.linspace(-.021, .013, 9)[:, None] + d * (.0028 * np.sin(np.linspace(0, np.pi, 9)))[:, None], Z_, d, np.array([.0014, .0040, .0050, .0036, .0030, .0036, .0056, .0050, .0014]), .0016, p.S1, "clasp", 8, 9, .5); lathe([(.0034, 0), (.0030, .0020), (0, .0034)], p.S2, b + t * .008 + d * .0026, d, 10, "bead")
    P, D = toe(.0080, p.S1, back=1.28, wide=1.95, dip=.16, scallop=.05, rows=10, cols=31, thick=.0026, amount=.30); low_edge(P, D, .0018)
    P, D = cut(lambda x: .098 + .012 * abs(2 * x - 1), lambda x: s_at(.118) - .012 * abs(2 * x - 1) ** 2, lambda k: -.98 - .2 * k, lambda k: .98 + .2 * k, .0100, p.M1, 13, 19, .0032, puff=.003, soft=4); edge(P, D, .0019); gem((.098 + s_at(.118)) / 2, 0, .0148, .0078)
    counter(p.M1); strap(.142, p.S3, .0088, .0130, 1.5, p.S1, tilt=.012)
    P, D = cut(lambda x: s_at(.170) + .030 * abs(2 * x - 1) ** 1.5, lambda x: s_at(.388) - .004, lambda k: -1.10 + .20 * (1 - k), lambda k: .46, .0110, p.M1, 21, 15, .0032, puff=.0035, soft=5); edge(P, D, .0022); s0, a0 = s_at(.300), -.30      # the shin's sky, edged in brass
    for i in range(8):                                               # a star on it
        t = i * TAU / 8; L_ = .040 if i % 2 == 0 else .022; q = np.linspace(0, 1, 7); C = np.array([on(s0 + math.cos(t) * L_ * x, a0 + math.sin(t) * L_ * x / .062, .0166)[0] for x in q]); n = on(s0, a0)[1]; sd = unit(np.cross(unit(C[-1] - C[0]), n)); leafy(C, sd * (.0060 * (1 - q) ** .8 + .0003)[:, None], n, p.S1, "ray", cup=-.45, thick=.0016, cols=5)
    gem(s0, a0, .0178, .0070)
    G, D, R = cuff(.452, .372, p.M1, seed=9, split=2.6, hang=.002, puff=.013, off=.010, lining=p.S1); q = np.linspace(-np.pi, np.pi, 19)[:-1]
    for j in range(3, 58, 6): b, d = G[-4, j], D[j]; lathe([(.0036, -.0006), (.0034, .0012), (0, .0026)], p.S1, b + d * .0004, d, 9, "stud")
else:
    TOP = .345; s1 = s_at(TOP); half = lambda s: .30; sole(p.S4, p.L_SOLE, p.S4, p.S1); cut(.108, s_at(.35), lambda k: -.46, lambda k: .46, .0035, p.S3, 20, 9, .003, part="tongue"); shaft_(TOP, p.S3, half=.30); counter(p.M1); P, D = toe(.0084, p.M1, back=1.45, wide=2.0, dip=.20, rows=11, cols=29, thick=.0028); low_edge(P, D, .0021)
    for i in range(3): P, D = cut(lambda x, i=i: .150 - .034 * i - .010 * (1 - abs(2 * x - 1) ** 2), lambda x, i=i: .108 - .034 * i - .012 * (1 - abs(2 * x - 1) ** 2), lambda k: -1.30, lambda k: 1.30, .0088 + .0022 * (2 - i), p.M1, 6, 21, .0028, soft=4); low_edge(P, D, .0017)      # lames over the instep, each under the one above
    for i in range(6):                                               # and up the shin, like a beetle's belly
        z = .165 + .034 * i; w = 1.02 + .05 * i; P, D = cut(lambda x, z=z: s_at(z + .046) , lambda x, z=z: s_at(z) - .010 * (1 - abs(2 * x - 1) ** 1.6), lambda k, w=w: -w, lambda k, w=w: w, .0100 + .0020 * i, p.M1, 6, 21, .0030, puff=.0020, soft=4, edge=False); low_edge(P, D, .0018)
        for a in (0, 20): stud(P[3, 1 if a == 0 else 19] + D[3, 1 if a == 0 else 19] * .0004, D[3, 1 if a == 0 else 19], .0032, p.S1, 8)
    for a, h, w, o, z in ((1.95, .215, .36, .0150, .392), (2.45, .235, .38, .0190, .400), (-1.98, .185, .32, .0150, .388)):                  # folded wings lie down the calf
        f = lambda k, w=w: w * float(np.interp(k, [0, .15, .55, .85, 1], [.30, .55, 1, .85, .25])); P, D = cut(s_at(z), s_at(z - h), lambda k, a=a: a - f(k), lambda k, a=a: a + f(k), o, p.M2, 19, 11, .0018, puff=.002, edge=False, soft=5, part="wing"); edge(P, D, .0016); [tube(P[1:-1, j] + D[1:-1, j] * .0005, np.linspace(.0014, .0007, 17), p.S1, "vein", 4, 9) for j in (3, 6, 8)]
    strap(.352, p.S3, .0074, .0225, 1.45, p.S1); strap(.205, p.S3, .0070, .0215, 1.45, p.S1)
    G, D, R = cuff(.450, .386, p.S2, seed=3, split=-2.5, hang=.004, puff=.012, off=.009); row(G[-3], D, p.S1, .0110, .0064, .0010); gem(s_at(.366), 0, .0215, .0082)
tally(); end()
