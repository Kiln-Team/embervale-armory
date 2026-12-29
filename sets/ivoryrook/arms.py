"""The sword Straight File (its guard a battlement, its pommel a rook) and the tower shield."""
from carve import *  # noqa


def sword():
    p = S.p; I, D, Gd = p.M1, p.M2, p.S1
    grip(-.098, .040, .0132, p.S4, Gd, 1.18, 11); t_ = L01(0, 1, 90); tube(np.stack([.0142 * np.cos(t_ * 44), .0166 * np.sin(t_ * 44), -.092 + .126 * t_], -1), .0010, Gd, 'wire', 4, 9)
    # ---- the pommel: a rook, turned
    k0 = len(kit_mesh.V); c = (0, 0, -.098); lathe([(.0125, .004), (.0165, .000), (.0165, -.004)], Gd, c, Z_, 24, "carved"); lathe([(.0165, -.004), (.0135, -.0055), (.0120, -.0120), (.0115, -.0220), (.0135, -.0300), (.0185, -.0345), (.0205, -.0350)], I, c, Z_, 24, "carved"); lathe([(.0205, -.0350), (.0218, -.0365), (.0218, -.0385), (.0205, -.0400)], Gd, c, Z_, 24, "carved"); lathe([(.0205, -.0400), (.0205, -.0470), (.0140, -.0470), (.0135, -.0425), (0, -.0420)], I, c, Z_, 24, "carved")
    for i in range(6): a0 = TAU * i / 6; brick(lambda x, y, z, a0=a0: (lambda a, r: np.stack([r * np.cos(a), r * np.sin(a), -.1445 - .0095 * z], -1))(a0 + (x - .5) * .66, .0140 + .0068 * y), 3, (.10, .16, .14), I, Gd)
    for i in range(k0, len(kit_mesh.V)): kit_mesh.V[i] = (kit_mesh.V[i] - [0, 0, -.096]) * [1.24, 1.24, 1.16] + [0, 0, -.096]
    # ---- the guard: one straight wall that grows towards its ends, cut into broad merlons towards the blade, a gate block in the middle
    k = L01(0, 1, 7)
    for s in (1, -1):
        brick(lambda x, y, z, s=s: np.stack([(y - .5) * (.0190 - .0030 * x), s * (.012 + .100 * x), .0520 - .0075 - .0020 * x + (.0135 + .0020 * x) * z], -1), 6, (.03, .07, .10), p.COP, None, True)
        for y0, w in ((.0300, .0165), (.0560, .0165), (.0820, .0300)): brick(lambda x, y, z, s=s, y0=y0, w=w: np.stack([(y - .5) * (.0190 - .0030 * (y0 + w * x - .012) / .1), s * (y0 + w * x + .0050 * z * (w > .02) * x), .0530 + (.0150 + .07 * (y0 - .03)) * z], -1), 2, (.09, .16, .12), p.COP)
        P_ = np.stack([np.array([[x_, s * y_, z_] for y_ in L01(.022, .1085, 7)]) for x_, z_ in ((0, 0),)]); [tube(np.stack([np.full(7, e * .0088), s * L01(.022, .1085, 7), np.full(7, .0510)], -1), .0017, Gd, "line", 6, 8) for e in (1, -1)]
    brick(lambda x, y, z: np.stack([(y - .5) * .0310, (x - .5) * (.0500 + .008 * z), .0380 + .0400 * z], -1), 3, (.10, .12, .12), I, Gd, True)
    for s in (1, -1): A_ = arch(.0078, .0440, .0560, .0660, 6); archway(lambda x, z, o, s=s: np.stack([s * (.0155 + o), np.asarray(x) + 0 * z, z], -1), A_, [(.0040, -.0005, I), (.0036, .0022, I), (.0010, .0022, I), (0, .0002, D)], p.S5, .0004, 3)
    # ---- the blade: straight, broad at the root, a fuller to two thirds, ground edges, a stiff point
    k = L01(0, 1, 60); z = .074 + .830 * k; w = ip(k, [0, .04, .55, .86, .94, 1], [.0262, .0252, .0212, .0170, .0105, .0004]); t = ip(k, [0, .5, .92, 1], [.0060, .0048, .0034, .0003]); fl = ip(k, [0, .60, .68, 1], [1, 1, 0, 0]); q = [(-1, .03), (-.56, .74), (-.26, 1.), (-.17, 0), (0, -1), (.17, 0), (.26, 1.), (.56, .74), (1, .03)]
    for sg in (1, -1): G = np.stack([np.stack([sg * t * (np.where(fl > 0, .42 + (1 - fl) * .60, 1.02) if b == -1 else np.where(fl > 0, .52 + (1 - fl) * .49, 1.01) if b == 0 else b), w * a, z], -1) for a, b in q], 1); cells(G, p.BLADE, n=np.broadcast_to(X_ * sg, G.shape), uv=(np.broadcast_to(.5 + .48 * np.array([a for a, _ in q])[None], G.shape[:2]), np.broadcast_to((.98 - .96 * k)[:, None], G.shape[:2])))
    lean.tally(); end(views=EDGE_V, target=(0, 0, .06), dist=.95)


# ---------------------------------------------------------------- the shield
SZ = [-.565, -.500, -.430, -.340, -.220, -.080, .080, .220, .300, .370]; SW = [.1950, .1860, .1720, .1610, .1540, .1520, .1550, .1610, .1660, .1740]; SW_ = lambda z: pch(z, SZ, SW)
FZ = [-.575, -.560, -.528, -.524, -.496, -.492, -.462, -.440, -.425]; FW = [.2120, .2140, .2120, .2060, .2040, .1980, .1960, .1930, .1920]      # the foot, a rook's: two broad steps and a roll
bow = lambda y, z: .118 - 1.35 * np.asarray(y) ** 2 - .16 * (np.asarray(z) + .02) ** 2 + .020 * np.clip(1 - np.abs(np.asarray(y)) / .16, 0, 1) ** 1.2 * sm(np.asarray(z), .29, .10)


def wall(y, z, o):
    """a point of the shield's front: y across, z up, o out of it"""
    y, z, o = np.broadcast_arrays(*(np.asarray(q, float) for q in (y, z, o))); n = unit(np.stack([np.ones(y.shape), 2.7 * y, .32 * (z + .02)], -1)); return np.stack([bow(y, z), y, z], -1) + n * o[..., None]


def shield():
    p = S.p; I, D, Gd = p.M1, p.M2, p.S1; Z0, Z1 = .318, -.440
    # ---- the tower's wall, narrow under its crown, slim in the middle and spreading into its foot: a raised border, large stones cut into the field, a ridge down the middle
    f = lambda U, V, O: (lambda z: wall((2 * np.asarray(U) - 1) * SW_(z), z, O))(Z0 + (Z1 - Z0) * np.asarray(V)); zr = [.200, .076, -.050, -.176, -.302]; rows_ = [(Z0 - z) / (Z0 - Z1) for z in zr]; m = len(rows_) + 1; T = .80; ja, jb = [-.42, .42], [0.]; q = np.random.default_rng(4); w = .0042
    u = ticks(-1, 1, 17, *[cut_at(x, .0120) for x in ja + jb], *[[s * (T + d) for d in (-.020, 0, .030, .042)] for s in (1, -1)]); v = ticks(0, 1, 20, *[cut_at(x, w) for x in rows_]); U, V = np.meshgrid((u + 1) / 2, v); s = 2 * U - 1; x = np.abs(s); inn = x <= T - .020 + 1e-9; C = np.zeros(U.shape); up = np.zeros(U.shape); e = [0, *rows_, 1]
    for r in rows_: C = np.maximum(C, groove(V, r, w) * inn)
    for i in range(m):
        J = ja if i % 2 else jb; on_ = (V > e[i]) & (V < e[i + 1]) & inn; C = np.maximum(C, on_ * sum(groove(s, c, .0120) for c in J)); b = [-T, *J, T]
        for a0, a1 in zip(b[:-1], b[1:]): up += on_ * (s > a0) * (s < a1) * q.choice([0, .0008, .0018])
    H = up * (1 - C) - .0030 * C + .0070 * np.clip((x - T) / .030, 0, 1); xm = (x[:-1, :-1] + x[:-1, 1:]) / 2; mk = (C[:-1, :-1] + C[1:, 1:] + C[1:, :-1] + C[:-1, 1:]) > 3.2; mk |= (xm > T - .021) & (xm < T + .001)
    carved(f, (u + 1) / 2, v, H, 0., G_(th=.016, k=1.7), mk, sides="lr", back=False); yy = L01(-1, 1, 41)
    # ---- the crown: turned rings, corbels, the parapet, five merlons
    g = lambda y, k, o: wall(y * (.1830 + .0270 * np.clip((np.asarray(k) - .345) / .050, 0, 1) ** .8 + .06 * np.clip(np.asarray(k) - .41, 0, 1)), k, o); P = rings(g, yy, [(.2900, -.004, I), (.2905, .0085, I), (.3000, .0110, I), (.3080, .0095, I), (.3090, .0060, D), *bead(.3100, .3230, .0065, .0070, Gd, 7), (.3240, .0060, D), (.3250, .0105, I), (.3360, .0120, I), (.3370, .0060, D), (.3860, .0060, D), (.3870, .0230, I), (.3900, .0270, I), (.3960, .0285, I), (.4010, .0265, I), (.4020, .0215, D), *bead(.4025, .4085, .0210, .0034, Gd, 6), (.4095, .0195, I), (.4400, .0205, I), (.4400, .0000, I), (.4000, -.0060, p.S2), (.3400, -.0060, p.S2)])
    for j, s_ in ((0, -1), (-1, 1)): c = P[:, j]; q_ = np.stack([c, np.broadcast_to(c.mean(0), c.shape)]); cells(q_, I, n=np.broadcast_to(Y_ * s_, q_.shape))
    for i in range(9): brick(lambda x, y, z, i=i: g(((i + .24 + .52 * x) / 4.5 - 1) * .97, .3372 + .0500 * z, .004 + y * (.0055 + .0160 * np.sin(np.clip(z, 0, 1) * pi / 2) ** 1.6)), 2, (.12, .14, .06), I)
    for i in range(5):
        a, b = (i + .15) / 2.5 - 1, (i + .85) / 2.5 - 1; a, b = (-1 if i == 0 else a), (1 if i == 4 else b); hh = .064 - .006 * abs(i - 2); brick(lambda x, y, z, a=a, b=b: g(a + (b - a) * x, .4390 + hh * z, -.0005 + .0210 * y), 4, (.06, .16, .05), I); d = .020; brick(lambda x, y, z, a=a - d, b=b + d: g(a + (b - a) * x, .4386 + hh + .0075 * z, -.0030 + .0265 * y), 4, (.05, .16, .34), Gd, Gd, True)
    # ---- the foot: a roll of gilt, a hollow, two broad steps, the sole
    g2 = lambda y, k, o: wall(y * pch(k, FZ, FW), k, o); P = rings(g2, yy, [(-.4180, -.004, I), (-.4185, .0100, I), (-.4300, .0130, I), (-.4395, .0110, I), (-.4400, .0075, D), *bead(-.4550, -.4410, .0085, .0075, Gd, 7)[::-1], (-.4560, .0075, D), (-.4570, .0140, I), (-.4700, .0170, I), (-.4900, .0230, I), (-.4920, .0215, D), (-.4940, .0215, D), (-.4960, .0290, I), (-.5220, .0320, I), (-.5240, .0290, D), *bead(-.5310, -.5250, .0290, .0036, Gd, 5)[::-1], (-.5320, .0300, D), (-.5340, .0380, I), (-.5600, .0405, I), (-.5700, .0380, I), (-.5750, .0330, I), (-.5750, -.0165, I), (-.5700, -.0100, p.S2), (-.4600, -.0060, p.S2)])
    for j, s_ in ((0, -1), (-1, 1)): c = P[:, j]; q_ = np.stack([c, np.broadcast_to(c.mean(0), c.shape)]); cells(q_, I, n=np.broadcast_to(Y_ * s_, q_.shape))
    # ---- a banner under the window: green, stiff, two tails, bound in gilt
    def flag(U, V, O): U, V, O = np.broadcast_arrays(*(np.asarray(x, float) for x in (U, V, O))); s = 2 * U - 1; hw = .0480 + .0080 * V; z = -.0060 - (.300 - .050 * (1 - np.abs(s)) ** 1.1) * V; return wall(s * hw, z, 0.0100 + .0042 * np.sin(s * 4.6 + 1.5 * V) * np.clip(V * 2, 0, 1) + O)
    carved(flag, ticks(0, 1, 13, .5), L01(0, 1, 13), None, .0010, [(0, 0, p.S4), (.0006, .0014, Gd), (.0040, .0014, Gd), (.0046, .0002, p.S4), (.0070, -.0010, p.S4), (.0070, -.0060, p.S4)], place=p.S4, back=False)
    for z in (-.075,): r0 = .0205; c = wall(np.array(0.), z, .0115); lathe([(r0, -.002), (r0, .0016), (r0 - .003, .0024), (r0 - .0035, .0010)], Gd, c, X_, 26)
    w_ = [.0145, .0145, .0112, .0088, .0070, .0098, .0128, .0128]; z_ = [-.0125, -.0095, -.0088, -.0010, .0040, .0060, .0072, .0098]; x = L01(-1, 1, 5); P = np.stack([wall(x * a, np.full(5, -.076 + b), .0116 + .0036 * np.sqrt(np.clip(1 - .9 * x ** 2, 0, 1))) for a, b in zip(w_, z_)]); cells(P, Gd, n=np.broadcast_to(X_, P.shape)); [brick(lambda x, y, z, i=i: wall(.0128 * ((i + .14 + .72 * x) / 1.5 - 1), -.0664 + .0050 * z, .0110 + .0040 * y), 2, (.12, .2, .16), Gd) for i in range(3)]      # the sign on it
    # ---- the window: light behind a gilt lattice, a frame in two steps, voussoirs round it, a sill on two brackets
    A_ = arch(.0330, .0300, .1180, .1680, 9); g = lambda x, z, o: wall(x, z, o); archway(g, A_, [(.0215, -.006, D), (.0210, .0030, D), (.0170, .0030, D), (.0165, .0125, I), (.0145, .0145, I), (.0100, .0145, I), (.0092, .0110, D), (.0080, .0110, D), *bead(.0035, .0078, .0108, .0030, Gd, 5), (.0030, .0100, D), (.0015, .0110, I), (0, .0098, I), (-.0010, .0062, D)], p.S5, .0066, 5); C, N_ = A_
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; m = 15
    for i in range(m):
        long_ = .0110 if i % 2 else .0185; t0, t1 = (i + .04) / m * L[-1], (i + .96) / m * L[-1]
        def vs(x, y, z, t0=t0, t1=t1, long_=long_): t = t0 + (t1 - t0) * x; q = lambda a: np.interp(t, L, a); nx, nz = q(N_[:, 0]), q(N_[:, 1]); d = .0185 + long_ * z; return wall(q(C[:, 0]) + nx * d, q(C[:, 1]) + nz * d, -.004 + .0125 * y)
        brick(vs, 3, (.08, .16, .12), I)
    for x in (-.0125, .0125): z1 = inside(A_, x); z = L01(.030, z1 - .001, 5); tube(wall(np.full(5, x), z, .0092), .0024, Gd, "bar", 6, 8)
    for z in (.0560, .0840, .1120, .1380): q_ = np.array([x for x in L01(-.0322, .0322, 7) if inside(A_, x) > z]); tube(wall(q_, np.full(len(q_), z), .0102), .0022, Gd, "bar", 6, 8); [bolt(wall(np.array(x), z, .0118), X_, .0036, Gd, 8) for x in (-.0125, .0125) if inside(A_, x) > z + .004]
    brick(lambda x, y, z: wall((2 * x - 1) * .0640, .0130 + .0170 * z, -.004 + .0260 * y), 5, (.03, .12, .16), I, Gd, True); [brick(lambda x, y, z, s_=s_: wall(s_ * .0400 + (x - .5) * .0200, -.0130 + .0265 * z, -.004 + y * (.008 + .0140 * np.sin(np.clip(z, 0, 1) * pi / 2) ** 1.4)), 2, (.12, .14, .08), I, None, True) for s_ in (1, -1)]
    # ---- the back: planks and three iron battens, the bar for the hand; no straps
    y = L01(-1, 1, 29); z = np.array([.4360, .400, .380, .365, .350, .330, .200, .050, -.120, -.280, -.400, -.480, -.565]); b = lambda s, z, o: wall(s * (SW_(np.clip(z, -.565, .33)) - .002 + .040 * np.clip((np.asarray(z) - .345) / .050, 0, 1) ** .8), z, -.0165 - o); k = np.where(np.arange(29) % 4 == 2, 1., 0.); P = np.stack([b(y, np.full(29, t), .0030 * float(t < -.45)) + X_ * (.0030 * k * float(sm(t, .285, .22)))[:, None] for t in z]); cells(P, p.S4 if False else p.S3, n=np.broadcast_to(-X_, P.shape))
    for t in (.300, -.300): q_ = b(y * .97, np.full(29, t), .0050); band(q_, -X_, .0150, p.S2, "batten", thick=.006, v=1); [bolt(q_[j] - X_ * .0008, -X_, .0070, Gd, 10) for j in (2, 9, 19, 26)]
    q_ = np.stack([b(np.zeros(9), L01(.150, -.150, 9), .005)]) [0]; band(q_, -X_, .0270, p.S2, "batten", thick=.006, v=1)
    k3.shield_back(0, 0, .100); lean.tally(); end(views=SHIELD_V, target=(.05, 0, -.05), dist=2.7)
