"""Blender (headless): the Heartwood Stag in the chosen look, made finer: limbs of two stems that part round a glowing eye and wind round each other, a vine with leaves and berries, an antler above, roots below.
Line, size, grip and string as before. -> heartwood_n/shape/glb/bow.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from first import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.TUSK, S3=p.HIDE); q = np.random.default_rng(11)
MID = {1: ([0, .06, .10, .15, .20, .25, .30, .35, .40, .45, .50, .55, .60, .64], [-.013, -.008, .000, .004, -.012, -.034, -.056, -.078, -.102, -.128, -.156, -.188, -.224, -.246]), -1: ([0, .06, .10, .15, .20, .25, .30, .35, .40, .45, .50, .55, .60, .64], [-.013, -.012, -.006, -.010, -.024, -.044, -.066, -.088, -.114, -.142, -.174, -.204, -.228, -.246])}
def leaf(c, d, up, L, w, i): d = unit(np.asarray(d, float)); up = np.asarray(up, float); quill(np.array([c + d * L * k + up * (L * (.22 * math.sin(k * 2.4) - .10 * k)) for k in (0, .25, .5, .75, 1)]), 1 if up[0] >= 0 else -1, w, .0015, p.LEAF, .0, 0, i)
for sd in (1, -1):
    zz, yy = MID[sd]; z = np.linspace(.045, .640, 84); y = np.interp(z, zz, yy)
    for _ in range(8): y[1:-1] = .5 * y[1:-1] + .25 * (y[:-2] + y[2:])
    C = np.stack([0 * z, y, sd * z], -1); T = unit(np.gradient(C, axis=0)); e = unit(np.cross(T, X_)); e *= np.sign(e[:, 1:2]); eye = np.exp(-((z - .137) / .040) ** 4); ph = np.maximum(z - .215, 0) * 17 * sd; off_ = .0088 + .0205 * eye; r = .0172 * ip(z, [.045, .10, .20, .30, .45, .58, .64], [.98, .78, 1.0, 1.06, .95, .82, .74]) * (1 - .10 * eye); D = e * np.cos(ph)[:, None] + X_ * np.sin(ph)[:, None]
    for s in (1, -1): stem(C + D * (s * off_)[:, None], r * (1 + .05 * np.sin(z * 70 + s)), p.HAFT, 3 * s + sd, 7, 4, 7. * s, .085)
    ph3 = ph * 1.0 + 1.57; m = (z > .225) & (z < .60); K = C + (e * np.cos(ph3)[:, None] + X_ * np.sin(ph3)[:, None]) * .0165; stem(K[m], (.0072 * ip(z, [.225, .26, .55, .60], [.3, 1, .9, .3]))[m], p.HAFT, 5, 5, 3, 9., .08)
    # ---- the eye: the sap's edge, a lens of it in the middle
    m = (z > .094) & (z < .181)
    for s in (1, -1): Q = (C + e * (s * (off_ - r * .86))[:, None])[m]; k_ = np.linspace(-1, 1, m.sum()); sweep(Q, X_ + 0 * Q, e[m] * -s, cham(.4, .5), .0062 * (1.03 - k_ ** 2) ** .5, .0034 * (1.03 - k_ ** 2) ** .5, p.LIGHT, "sap")
    # ---- knots where branches were
    for k_, s in ((.262, 1), (.355, -1), (.470, 1)): i = int(np.argmin(np.abs(z - k_))); o = unit(e[i] * .8 + X_ * s * .7); lathe([(.0120, .0085), (.0112, .0150), (.0082, .0172), (.0050, .0150), (0, .0140)], p.HAFT, C[i] + o * .0085, o, 12, "knot")
    # ---- the vine, its leaves and berries
    an = 1.2 + (z - .1) * 23 * -sd; rv = .0325 + .012 * eye; m = (z > .085) & (z < .575); V = C + (e * np.cos(an)[:, None] + X_ * np.sin(an)[:, None]) * (rv * ip(z, [.08, .3, .58], [1.0, 1.0, .82]))[:, None]; stem(V[m], .0044 * ip(z[m], [.085, .3, .575], [1.15, 1, .5]), p.SEAM, 1, 4, 3, 9., .06)
    for i, k_ in enumerate((.112, .182, .238, .292, .343, .398, .452, .505, .552)):
        j = int(np.argmin(np.abs(z - k_))); o = unit(V[j] - C[j]); t = T[j]; side = unit(np.cross(o, t)); d = unit(o * .75 + t * .55 + side * (.5 if i % 2 else -.5)); L = .030 - .0012 * i; tw = V[j] + d * .010; rope(np.array([V[j], V[j] + d * .005, tw]), .0014, 5, p.SEAM)
        for a_ in (-.9, .0, .9): leaf(tw, d + side * a_ + t * (.25 if a_ == 0 else 0), unit(np.cross(d, side) + o * .3), L * (1 if a_ == 0 else .82), L * .30, i)
        if i % 2 == 0: [(rope(np.array([V[j], V[j] - side * u_ * .004 + o * .006, V[j] - side * u_ * .007 + o * .010 - t * .004 * u_]), .0009, 5, p.SEAM), ball(V[j] - side * u_ * .0075 + o * .0125 - t * .005 * u_, .0046, p.PEARL, o, 9, 6)) for u_ in (1, -1)]
    # ---- the binding, what the string is tied to
    c0 = np.array([0, float(np.interp(.602, z, y)), sd * .602]); td = T[int(np.argmin(np.abs(z - .602)))]; ee = unit(np.cross(td, X_)); a = np.linspace(0, TAU * 7, 120); rope(c0 + td * ((a / a[-1] - .5) * .040)[:, None] + (X_ * np.cos(a)[:, None] + ee * np.sin(a)[:, None]) * .0243, .0031, 6, p.CORD); lathe([(.0235, -.026), (.0262, -.0245), (.0262, .0245), (.0235, .026)], p.HIDE, c0, td, 20, "band"); [turned_([(.0245, -.0035), (.0278, -.0018), (.0278, .0018), (.0245, .0035)], p.HIDE, c0 + td * u_ * .0250, td, seg=20) for u_ in (1, -1)]
# ---- the antler above
beam = curve(np.array([(0, -.236, .612), (0, -.250, .650), (.004, -.282, .692), (.004, -.318, .738), (0, -.352, .786)]), 20); antler(beam, .0155 * ip(np.linspace(0, 1, 20), [0, .2, .6, .9, 1], [1.1, 1, .66, .28, .03]), .0, 1., 13, 1)
for i, (k_, d, L, r_) in enumerate(((4, (.55, .75, .55), .082, .0098), (7, (-.50, .55, .85), .100, .0094), (10, (.35, .35, 1), .088, .0082), (13, (-.35, -.45, .9), .060, .0066), (6, (-.35, -.85, .45), .050, .0068))): d = unit(np.array(d, float)); m = np.linspace(-.06, 1, 13)[:, None]; Q = beam[k_] + d * L * m + np.array([0, -.10, .30]) * L * np.maximum(m, 0) ** 2; Q[:, 2] = np.minimum(Q[:, 2], .789); antler(Q, r_ * ip(np.linspace(0, 1, 13), [0, .12, .5, .85, 1], [1.1, .95, .62, .26, .03]), .25, 1., 10, i + 3, Y_)
# ---- the roots below
c = np.array([0, -.242, -.618])
for i in range(8):
    A = TAU * i / 8 + q.normal(0, .15); o = np.array([math.cos(A), math.sin(A), 0]); s = np.cross(o, Z_); R = q.uniform(.026, .044); e_ = c + np.array([o[0] * R, .022 + o[1] * R * 1.5, -q.uniform(.120, .168)]); K = curve(np.array([c + o * .008 + Z_ * .012, c + o * .014 + np.array([0, .004, -.030]), c + o * R * .9 + s * .006 * (-1) ** i + np.array([0, .010, -.072]), c + (e_ - c) * .78 + s * .010 * (-1) ** i, e_]), 15); knobby(K, .0090 * ip(np.linspace(0, 1, 15), [0, .4, 1], [1.1, .80, .22]), p.HAFT, q, 8, 0, .9, .9, .08, lumps=.8)
    j = 8; d = unit(K[j + 1] - K[j]) + s * .8 * (-1) ** i; L_ = curve(np.array([K[j], K[j] + d * .018, K[j] + d * .030 - Z_ * .012]), 7); knobby(L_, .0046 * np.linspace(1, .28, 7), p.HAFT, q, 6, .3, .9, .9, .08)
# ---- the grip and the string
wound(-.058, .058, .0215, 1.0, p.HIDE, p.CORD, .0135, .0015, 0, 14, bend=lambda z_: np.stack([0 * z_, 0 * z_ - .013], -1)); [turned_([(.0205, -.0052), (.0262, -.0036), (.0272, 0), (.0262, .0036), (.0205, .0052)], p.HIDE, (0, -.0130 + .001 * x, x * .0590), seg=20) for x in (1, -1)]
g = np.linspace(-.603, .619, 23); tube(np.stack([0 * g, -.2452 - .0590 * g, g], -1), .0021, p.ROPE, "string", 6, 6); m = np.abs(g - .003) < .08; g = np.linspace(-.066, .066, 9); tube(np.stack([0 * g, -.2452 - .0590 * g, g], -1), .0036, p.CORD, "string", 6, 14)
save(os.path.join(SETS, "heartwood_n", "shape"), "bow")
