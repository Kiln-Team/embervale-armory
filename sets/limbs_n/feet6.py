"""Blender: feet6.py -- <set>: boots on harvest_b/workboot.py's last for aurora, moonjelly, amberback, dunesting, emberforged, viper -> <set>_n/glb/feet_rigged.glb (tools: feet.py). Angles: 0 = front, + = the leg's outer side"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "feet.py"); exec(compile(open(__file__, encoding="utf8").read().split('\nif name == "dunewalker"')[0].replace("MOST = dict(", "MOST = dict(aurora=21500, moonjelly=21500, amberback=21500, dunesting=21500, emberforged=21500, viper=21500, "), "feet.py", "exec"))

import inspect
_n = inspect.getsource(strap).replace("(q + off) for a, d, q in zip(th, D, R)", "(q + o_) for a, d, q, o_ in zip(th, D, R, off(th))").replace("def strap(", "def strap_over("); assert "off(th)" in _n; exec(compile(_n, "strap_over", "exec"), strap.__globals__); strap_over = strap.__globals__["strap_over"]
def over(z, w, hi, lo=.0062, a0=1.6, hw=.0074, mid=None, w2=0, **k):
    """a strap that lies on the boot and climbs over the shin plate (half its angle w)"""
    def off(th): a = np.abs((np.asarray(th) + np.pi) % TAU - np.pi); u = lambda w: 1 - np.array([float(sm(x, w - .02, w + .22)) for x in a]); return lo + (hi - (mid or lo)) * u(w) + ((mid - lo) * u(w2) if mid else 0)
    return strap_over(z, p.S3, hw, off, a0, p.S1, **k)


def lames(n, z0, step, w0, w1, m, off=.0100, up=.0020, hw=.046, studs=True, dip=.010, m2=None, glow=False):
    """plates up the shin, each upper one over the lower one's head"""
    for i in range(n):
        z = z0 + step * i; w = w0 + (w1 - w0) * i / max(n - 1, 1); P, D = cut(lambda x, z=z: s_at(z + hw), lambda x, z=z: s_at(z) - dip * (1 - abs(2 * x - 1) ** 1.6), lambda k, w=w: -w, lambda k, w=w: w, off + up * i, m2 if m2 and i % 2 else m, 6, 21, .0030, puff=.0020, soft=4, edge=False); low_edge(P, D, .0018)
        if glow: tube(P[-1, 2:-2] - Z_ * .0034 + D[-1, 2:-2] * .0004, .0019, p.S5, "glow", 5, 9)
        if studs: [stud(P[3, j] + D[3, j] * .0004, D[3, j], .0032, p.S1, 8) for j in (1, 19)]
def instep(n, m, w=1.30, off=.0088, step=.034, first=.150, m2=None):
    for i in range(n): P, D = cut(lambda x, i=i: first - step * i - .010 * (1 - abs(2 * x - 1) ** 2), lambda x, i=i: first - .042 - step * i - .012 * (1 - abs(2 * x - 1) ** 2), lambda k: -w, lambda k: w, off + .0022 * (n - 1 - i), m2 if m2 and i % 2 else m, 6, 21, .0028, soft=4); low_edge(P, D, .0017)
def horn(s, a, off, d, ln, r, bend=(0, 0, 0), place=None, collar=True):
    b, n = on(s, a, off); d = unit(np.asarray(d, float) + n * .6); q = np.linspace(0, 1, 9); tube(b + d * (ln * q)[:, None] + np.asarray(bend, float) * (ln * q ** 2)[:, None], r * (1 - q) ** .75 + .0004, place or p.S2, "horn", 7, 8)
    if collar: lathe([(r * 1.5, -.003), (r * 1.6, .001), (r * 1.05, .0032)], p.S1, b, d, 11, "collar")
def greave(z0, z1, w0, w1, m, off=.0120, puff=.004, dip=.012, cols=19, rows=17): P, D = cut(lambda x: s_at(z0) + dip * abs(2 * x - 1) ** 2, lambda x: s_at(z1) - .010 * abs(2 * x - 1) ** 2, lambda k: -w0 - (w1 - w0) * k, lambda k: w0 + (w1 - w0) * k, off, m, rows, cols, .0036, puff=puff, soft=5); edge(P, D, .0023); return P, D


if name == "aurora":
    # a tall white felt boot, laced with silver cord, northern light wound round the ankle, a crown of icicles under the turned felt
    TOP = .350; s1 = s_at(TOP); half = lambda s: float(np.interp(s, [.115, s_at(.13), s1], [.28, .28, .34])); sole(p.S4, p.L_SOLE, p.S4, p.S1); cut(.108, s_at(.36), lambda k: -.44, lambda k: .44, .0035, p.S4, 22, 9, .003, part="tongue", puff=.002); shaft_(TOP, p.M1, half=.28); counter(p.S3); P, D = toe(.0076, p.S3, back=1.60, wide=2.0, dip=.16, rows=11, cols=29, thick=.0028); low_edge(P, D, .0021); [stud(P[-2, j] + D[-2, j] * .0004, D[-2, j], .0032, p.S1, 8) for j in (4, 9, 14, 19, 24)]
    rows = [.128 + (s_at(.300) - .128) * i / 7 for i in range(8)]; lace(rows, half, .0088, .0021, p.S1, p.S1, bow=False); strap(.150, p.S3, .0078, .0120, 1.35, p.S1, tilt=.008)
    P, D = cut(lambda x: s_at(.335) - .010 * math.cos((2 * x - 1) * 9), lambda x: s_at(.372), lambda k: -1.5, lambda k: 1.5, .0110, p.S5, 5, 37, .0026, puff=.001, soft=4, edge=False, part="ribbon"); low_edge(P, D, .0016)
    for i in range(9):                                               # icicles hang from under the cuff
        a = (i - 4) * .34; ln = (.052, .034, .046, .030, .058, .032, .044, .036, .050)[i]; b, d = on(s_at(.366), a, .0190); q = np.array([0, .12, .55, 1.0]); tube(b - Z_ * (ln * q)[:, None] + d * (.002 * q)[:, None], np.array([.0052, .0060, .0038, .0004]), p.S2, "icicle", 6, 7)
    strap(.368, p.S3, .0066, .0205, 1.35, p.S1); G, D, R = cuff(.452, .384, p.M1, seed=21, split=-2.5, hang=.004, puff=.013, off=.010, lining=p.S4); row(G[-3], D, p.S1, .0110, .0064, .0011); gem(s_at(.366), 0, .0300, .0088)
elif name == "moonjelly":
    # a soft violet boot under a blue shin panel with a wavy hem; veils ripple over the toes, a jellyfish glows below the cuff
    TOP = .345; s1 = s_at(TOP); sole(p.S4, p.L_SOLE, p.S4, p.S1); cut(.108, s_at(.35), lambda k: -.46, lambda k: .46, .0035, p.S3, 20, 9, .003, part="tongue"); shaft_(TOP, p.S3, half=.30); counter(p.M1); P, D = toe(.0072, p.M1, back=1.50, wide=2.0, dip=.14, rows=11, cols=29, thick=.0026); low_edge(P, D, .0020)
    for i in range(3): P, D = cut(lambda x, i=i: .170 - .030 * i, lambda x, i=i: .118 - .030 * i - .0060 * abs(math.sin((x * 6 + .5 * (i % 2)) * math.pi)), lambda k: -1.25 - .15 * k, lambda k: 1.25 + .15 * k, .0084 + .0026 * (2 - i), p.M2, 9, 37, .0022, puff=.002, soft=4, edge=False, part="veil"); low_edge(P, D, .0013)
    P, D = cut(lambda x: s_at(.196) + .008 * abs(math.sin(x * 5 * math.pi)), lambda x: s_at(.380), lambda k: -1.30, lambda k: 1.30, .0130, p.M1, 17, 41, .0030, puff=.003, soft=5, edge=False); tube(P[0] + D[0] * .0006, .0022, p.S1, "rim", 6, 9); [tube(P[:, j] + D[:, j] * .0006, .0019, p.S1, "rim", 6, 9) for j in (0, 40)]
    for j in (4, 12, 20, 28, 36): c, d = P[0, j], D[0, j]; lathe([(0, -.0044), (.0036, -.0026), (.0046, 0), (.0036, .0026), (0, .0044)], p.S5, c + d * .003 - Z_ * .004, d, 9, "pearl")
    f = lambda k: .60 * math.sqrt(max(1 - .86 * k ** 2, 0)); P, D = cut(lambda x: s_at(.312) + .006 * math.cos((2 * x - 1) * 3 * math.pi), lambda x: s_at(.366) - .004, lambda k: -f(k), lambda k: f(k), .0170, p.M2, 13, 25, .0030, puff=.0130, soft=4, edge=False, part="bell"); edge(P, D, .0018, p.S5); [tube(P[1:-1, j] + D[1:-1, j] * .0004, .0011, p.S2, "canal", 4, 9) for j in (6, 12, 18)]
    for k, (a, ln, r) in enumerate(((-.40, .060, .0018), (-.20, .092, .0030), (0, .074, .0019), (.20, .098, .0030), (.40, .056, .0018))): q = np.linspace(0, 1, 11); C = np.array([on(s_at(.312 - ln * x), a + .07 * math.sin(6 * x + k) * (1 + x), .0195)[0] for x in q]); tube(C, r * (1 - .6 * q), p.S2, "arm", 6, 9)
    strap(.160, p.S3, .0072, .0165, 1.4, p.S1, tilt=.008); G, D, R = cuff(.450, .388, p.S4, seed=23, split=-2.5, hang=.004, puff=.012, off=.010, lining=p.M1); row(G[-3], D, p.S1, .0105, .0062, .0010)
elif name == "amberback":
    # copper over brown hide: plates over the toes, a ribbed shin shell with beetle legs folded at its sides
    TOP = .345; s1 = s_at(TOP); sole(p.S3, p.L_SOLE, p.S3, p.S1); cut(.108, s_at(.35), lambda k: -.46, lambda k: .46, .0035, p.S3, 20, 9, .003, part="tongue"); shaft_(TOP, p.S3, half=.30); counter(p.M1); P, D = toe(.0084, p.M1, back=1.45, wide=2.0, dip=.20, rows=11, cols=29, thick=.0030); low_edge(P, D, .0022); instep(3, p.M2)
    P, D = greave(.176, .384, 1.22, 1.62, p.M1, .0130, .006, .016, 25, 19)
    for j in (6, 12, 18): tube(P[2:-2, j] + D[2:-2, j] * .0006, .0024 if j == 12 else .0018, p.S1, "ridge", 6, 9)
    for z, ln in ((.215, .040), (.268, .046), (.321, .040)): [horn(s_at(z), a, .0150, D_(a) * .7 + Z_ * .5, ln, .0066, -Z_ * .55) for a in (1.62, -1.62)]
    [strap(z, p.S3, .0070, .0070, 2.1, p.S1) for z in (.240, .340)]; gem(s_at(.340), 0, .0225, .0165, 20); gem(.128, 0, .0145, .0100, 18); [gem(.040, sg * .95, .0130, .0066) for sg in (-1, 1)]
    P, D = cut(lambda x: s_at(.394), lambda x: s_at(.436) - .008 * abs(2 * x - 1) ** 2, lambda k: -1.5, lambda k: 1.5, .0265, p.M2, 9, 31, .0034, puff=.005, soft=5); edge(P, D, .0023); [stud(P[4, j] + D[4, j] * .0004, D[4, j], .0036, p.S1, 9) for j in (3, 9, 15, 21, 27)]; G, D, R = cuff(.452, .400, p.S4, seed=25, split=-2.6, hang=.002, puff=.009, off=.007)
elif name == "dunesting":
    # hide boots under a scorpion's rings, dark and amber by turns; two small claws at the toe
    TOP = .345; s1 = s_at(TOP); sole(p.S4, p.L_SOLE, p.S4, p.S1); cut(.108, s_at(.35), lambda k: -.46, lambda k: .46, .0035, p.S3, 20, 9, .003, part="tongue"); shaft_(TOP, p.S3, half=.30); counter(p.M1); P, D = toe(.0084, p.M1, back=1.45, wide=2.0, dip=.20, rows=11, cols=29, thick=.0030); low_edge(P, D, .0021); instep(3, p.M1, m2=p.M2)
    for sg in (-1, 1): horn(.012, sg * .42, .0110, np.array(S.Y) * 1.0 + np.array(S.X) * sg * .25 + Z_ * .1, .034, .0070, -np.array(S.X) * sg * .45 - Z_ * .25)
    lames(6, .165, .034, 1.02, 1.28, p.M1, m2=p.M2, dip=.016); [horn(s_at(z), 1.36, .0170, D_(1.36) + Z_ * .5, .030, .0050, Z_ * .5) for z in (.262, .330)]
    over(.352, 1.28, .0245, a0=1.85); over(.205, 1.06, .0170, a0=1.85); wound(.390, .398, 1, .0110, p.S4, .0125, 6); G, D, R = cuff(.450, .392, p.S4, seed=27, split=-2.5, hang=.004, puff=.012, off=.009); row(G[-3], D, p.S1, .0110, .0064, .0010); gem(s_at(.372), 0, .0262, .0084)
elif name == "emberforged":
    # a smith's boot: riveted hide, an iron shin with a grate the fire shows through, an iron toe
    TOP = .345; s1 = s_at(TOP); sole(p.S3, p.L_SOLE, p.S4, p.S1); cut(.108, s_at(.35), lambda k: -.46, lambda k: .46, .0035, p.S3, 20, 9, .003, part="tongue"); shaft_(TOP, p.S3, half=.30); counter(p.M1); P, D = toe(.0084, p.M1, back=1.70, wide=2.05, dip=.18, rows=12, cols=31, thick=.0034); low_edge(P, D, .0023); [stud(P[-3, j] + D[-3, j] * .0004, D[-3, j], .0042, p.S1, 9) for j in (3, 9, 15, 21, 27)]
    instep(3, p.M1, 1.30, .0088, .034, .152); [tube(np.array([on(s, a, .0125)[0] for a in np.linspace(-.42, .42, 11)]), .0038 * np.sin(np.linspace(.3, np.pi - .3, 11)) ** .5, p.S5, "ember", 6, 8) for s in (.052, .038)]; P, D = greave(.182, .376, 1.20, 1.62, p.M1, .0130, .005, .014, 23, 19); [stud(P[i, j] + D[i, j] * .0004, D[i, j], .0040, p.S1, 9) for i in (2, 9, 16) for j in (2, 20)]
    a_ = np.linspace(-.46, .46, 13); bar = np.sin(np.linspace(.3, np.pi - .3, 13)) ** .5
    for z in (.236, .262, .288, .314): C = np.array([on(s_at(z), a, .0182)[0] for a in a_]); tube(C, .0056 * bar, p.S5, "ember", 7, 8); [tube(np.array([on(s_at(z + dz), a * 1.1, .0186)[0] for a in a_]), .0019, p.S1, "slot", 6, 9) for dz in (-.0075, .0075)]
    for a in (-.52, .52): tube(np.array([on(s_at(z), a, .0190)[0] for z in np.linspace(.224, .326, 11)]), .0026, p.S1, "slot", 6, 9)
    over(.350, 1.60, .0215, hw=.0080, a0=2.1); over(.205, 1.26, .0200, a0=2.1)
    G, D, R = cuff(.452, .384, p.M2, seed=29, split=-2.5, hang=.002, puff=.012, off=.010); row(G[-3], D, p.S4, .0125, .0072, .0013); [stud(G[4, j] + D[j] * .0006, D[j], .0042, p.S1, 9) for j in range(5, 58, 8)]
else:
    # snakeskin: belly plates run from the toe up the shin between scaled sides, two fangs over the toe
    TOP = .350; s1 = s_at(TOP); sole(p.S4, p.L_SOLE, p.S4, p.S1); cut(.070, s_at(.20), lambda k: -1.9 - .4 * k, lambda k: 1.9 + .4 * k, .0040, p.M1, 18, 31, .0036, puff=.001); shaft_(TOP, p.M1, half=.30); counter(p.M1); P, D = toe(.0084, p.M1, back=1.45, wide=2.0, dip=.18, rows=11, cols=29, thick=.0030); low_edge(P, D, .0021)
    for sg in (1, -1): P, D = cut(lambda x: s_at(.160) + .030 * x, lambda x: s_at(.384), lambda k: sg * .30, lambda k: sg * (1.55 + .35 * k), .0105, p.M1, 19, 17, .0032, puff=.004, soft=5); edge(P, D, .0021)
    lames(9, .160, .0245, .40, .46, p.S2, .0150, .0010, .034, False, .009, glow=True)
    for i in range(4): P, D = cut(lambda x, i=i: .152 - .024 * i - .008 * (1 - abs(2 * x - 1) ** 2), lambda x, i=i: .120 - .024 * i - .010 * (1 - abs(2 * x - 1) ** 2), lambda k: -.62, lambda k: .62, .0092 + .0016 * (3 - i), p.S2, 6, 15, .0026, soft=4); low_edge(P, D, .0013)
    for sg in (-1, 1): horn(.030, sg * .46, .0120, np.array(S.Y) * .9 + Z_ * .1, .030, .0056, -Z_ * .9); b, d = on(.052, sg * .62, .0120); lathe([(.0070, -.003), (.0080, .001), (.0070, .003), (.0052, .003)], p.S1, b, d, 12, "setting"); lathe([(.0052, .002), (.0040, .0046), (0, .0060)], p.S5, b, d, 10, "eye")
    over(.205, .46, .0215, a0=2.1, hw=.0068, mid=.0165, w2=1.60); over(.352, .50, .0255, a0=2.3, mid=.0170, w2=1.84); G, D, R = cuff(.452, .388, p.M1, seed=31, split=-2.5, hang=.003, puff=.012, off=.010, lining=p.S4); gem(s_at(.372), 0, .0320, .0090)
tally(); end()
