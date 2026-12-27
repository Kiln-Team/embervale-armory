"""Blender (headless): the Thornmother's Claw in the chosen look, made finer: a handle of wound wood, a crescent of it with bark at its joints and long thorns, a brass rim, a line of sap, a ground edge of steel,
leaves with veins, a vine, a bead of jade. Size and grip as before. -> thornclaw_n/shape/glb/sickle.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from first import *  # noqa
begin_(); S.p = NS(S1=p.IRON, S2=p.TUSK, S3=p.HIDE); q = np.random.default_rng(6); P0 = np.array([0, -.32, .27]); on = lambda r, t: P0 + np.stack([0 * t, r * np.cos(t), r * np.sin(t)], -1); tk = [-.1, .1, .3, .5, .7, .9, 1.1, 1.3, 1.5, 1.7, 1.9, 2.1, 2.3, 2.5, 2.7, 2.9, 3.0]
inner = lambda t: ip(t, tk, [.176, .168, .159, .150, .144, .141, .140, .140, .143, .149, .157, .168, .180, .196, .213, .232, .243]); mid = lambda t: ip(t, tk, [.236, .226, .215, .208, .204, .202, .201, .202, .204, .208, .214, .220, .226, .233, .239, .244, .247])
# ---- the wood: handle and crescent in one, two stems wound round each other
H = curve(np.array([(0, -.015, -.146), (0, -.012, -.115), (0, -.003, -.066), (0, .000, -.011), (0, -.014, .043), (0, -.044, .108), (0, -.062, .180), (0, -.072, .235)]), 34); A = on(mid(np.linspace(.16, 2.96, 62)), np.linspace(.16, 2.96, 62)); C = np.concatenate([H, A]); 
for _ in range(5): C[1:-1] = .5 * C[1:-1] + .25 * (C[:-2] + C[2:])
L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; ll = L / L[-1]; T = unit(np.gradient(C, axis=0)); e = np.cross(T, X_); r = ip(ll, [0, .05, .10, .28, .36, .55, .80, .93, 1], [.0165, .0170, .0148, .0146, .0165, .0168, .0128, .0072, .0024]); an = L * 15.
for s in (1, -1): f = .0075 * ip(ll, [0, .3, .7, 1], [1, 1, .8, .1]); stem(C + (e * np.cos(an)[:, None] + X_ * np.sin(an)[:, None]) * (s * f)[:, None], r * (1 + .05 * np.sin(L * 60 + s)), p.HAFT, 2 * s, 8, 4, 5. * s, .075)
lathe([(0, -.0215), (.0130, -.0190), (.0215, -.0100), (.0235, .0010), (.0205, .0110), (.0140, .0180)], p.HAFT, C[0] + T[0] * .006, T[0], 18, "butt")
for k_, s in ((.20, 1), (.29, -1), (.42, 1)): i = int(np.argmin(np.abs(ll - k_))); o = unit(e[i] * .75 + X_ * s * .7); lathe([(.0115, .0100), (.0105, .0165), (.0078, .0186), (.0046, .0165), (0, .0155)], p.HAFT, C[i] + o * .0070, o, 12, "knot")
# ---- the thorns, bark risen round their roots
for t, Ln, lean in ((.30, .066, -.35), (.62, .068, -.20), (1.02, .064, -.05), (1.42, .068, .05), (1.88, .060, -.30)):
    m = float(mid(np.array([t]))[0]); o = np.array([0, math.cos(t), math.sin(t)]); w = np.array([0, -math.sin(t), math.cos(t)]); b = on(np.array([m + .010]), np.array([t]))[0]; Q = np.array([b, b + o * Ln * .35 + w * Ln * lean * .1, b + o * Ln * .72 + w * Ln * lean * .45, b + o * Ln + w * Ln * lean * 1.1]); horn(Q, .0140, rope_=0, place=p.TUSK, seg=14, squash=.86); lathe([(.0200, -.0040), (.0190, .0030), (.0160, .0085), (.0128, .0100)], p.HAFT, b + o * .002, o, 14, "bark")
# ---- brass, sap, steel
t = np.linspace(.02, 2.985, 66); k = np.linspace(0, 1, 66); ri, rm = inner(t), mid(t); wood_in = rm - .0150 * ip(k, [0, .6, .9, 1], [1, 1, .6, .2]); E, B = on(ri, t), on(np.maximum(wood_in + .006, ri + .002), t); blade(E, B, ip(k, [0, .05, .7, 1], [.7, 1, .8, .25]), np.full(66, .44), .80, 0 * k, 3, .0048, .03, edge=p.STEEL)
for f_, half, up_, place in ((.80, .0062, .0066, p.GOLD), (.615, .0021, .0052, p.LIGHT)):
    Q = on(ri + (wood_in - ri) * f_, t); g = ip(k, [0, .04, .85, 1], [.5, 1, .75, .2]); T1 = unit(np.gradient(Q, axis=0)); s_ = np.cross(T1, X_)
    for x in (1, -1): sweep(Q + X_ * (x * (up_ - .0016) * ip(k, [0, .7, 1], [1, .85, .35]))[:, None], s_, X_ * x + 0 * Q, cham(.3, .5), half * g, np.full(66, .0018), place, "rim")
for i in range(9):
    tt = .22 + .285 * i; r_ = float(inner(np.array([tt]))[0]); w_ = float(mid(np.array([tt]))[0]) - .0150; c = on(np.array([r_ + (w_ - r_) * .80]), np.array([tt]))[0]; [lathe([(.0031, -.0010), (.0028, .0012), (0, .0024)], p.GOLD, c + X_ * x * .0062, (x, 0, 0), 8, "rivet") for x in (1, -1)]
# ---- the vine and its leaves
z_ = np.linspace(0, 1, 60); an = z_ * TAU * 2.6 + .5; ix = .225 + .105 * z_; V = np.stack([np.interp(ix, ll, C[:, i]) for i in range(3)], -1); eV = np.stack([np.interp(ix, ll, e[:, i]) for i in range(3)], -1); V = V + (eV * np.cos(an)[:, None] + X_ * np.sin(an)[:, None]) * .0245; stem(V, .0046 * ip(z_, [0, .1, .9, 1], [.35, 1, 1, .5]), p.SEAM, 0, 5, 3, 8., .07)
hub = np.array([0, -.066, .212]); 
for x in (1, -1):
    for i, (A_, Ln, wd) in enumerate(((1.75, .078, .0205), (.65, .070, .0190), (2.75, .072, .0190), (-.55, .072, .0190), (4.35, .078, .0200), (3.55, .066, .0175))):
        d = np.array([.16 * x, math.cos(A_), math.sin(A_)]); c = hub + X_ * x * (.0245 + .0016 * (i % 3)) + d * .004; quill(np.array([c + unit(d) * Ln * k_ + X_ * x * (.0135 * math.sin(k_ * 2.5) - .010 * k_ ** 2) for k_ in (0, .22, .48, .75, 1)]), x, wd, .0018, p.LEAF, .0, 0, i + 6 * (x > 0))
    for i in range(3): A_ = 1.2 + 2.1 * i; ball(hub + X_ * x * .0335 + np.array([0, math.cos(A_), math.sin(A_)]) * .0058, .0050, p.PEARL, (x, 0, 0), 10, 7)
# ---- the pendant
zt = -.108; i = int(np.argmin(np.abs(C[:34, 2] - zt))); a = np.linspace(0, TAU * 2, 50); rope(C[i] + (X_ * np.cos(a)[:, None] + Y_ * np.sin(a)[:, None]) * .0232 + Z_ * ((a / a[-1] - .5) * .010 + .012 * np.sin(a))[:, None], .0024, 6, p.CORD); K = curve(np.array([(0, .009, -.118), (0, .0150, -.140), (0, .0125, -.165), (0, .0110, -.186)]), 9); rope(K, .0019, 6, p.CORD); c = np.array([0, .0110, -.190]); ball(c, .0088, p.IRON, Z_, 14, 8)
for z0 in (-.2010, -.2440): turned_([(.0050, -.0022), (.0092, -.0012), (.0092, .0012), (.0050, .0022)], p.IRON, (0, .011, z0), seg=16)
lathe([(.0040, -.0205), (.0100, -.0170), (.0142, -.0085), (.0152, 0), (.0142, .0085), (.0100, .0170), (.0040, .0205)], p.PEARL, (0, .011, -.2225), Z_, 20, "bead"); ball((0, .011, -.2525), .0062, p.IRON, Z_, 12, 7); lathe([(0, -.0080), (.0022, -.0066), (.0030, -.0040), (.0014, 0)], p.IRON, (0, .011, -.2580), Z_, 8, "drop")
save(os.path.join(SETS, "thornclaw_n", "shape"), "sickle")
