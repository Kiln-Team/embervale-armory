"""Blender (headless): the Ivory Rook. A slim knight who is a fortress: a great helm with corbels and battlements, a breastplate with a gate between two turrets, three courses of ivory tassets over green cloth.
make.py -- helm|chest|chest_fem|hands|legs|feet|sword|shield. -> glb/, work/ (chest_fem: the same chest, cut for the female body, into fem/)      (concept: feminine_designs/f5_ivory_rook.py)"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest")]
import lean, layout
from carve import *  # noqa
import soft, skirt
which = sys.argv[-1]; FEM = which == "chest_fem"; which = "chest" if FEM else which; begin(os.path.join(ME, "fem") if FEM else ME, which); S.p = p = NS(**layout.of(which)); V4 = [("front", (0, -1, .02)), ("tq", (.85, -1, .12)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .30))]

# ---------------------------------------------------------------- the helm
HZ = [1.570, 1.600, 1.650, 1.700, 1.750, 1.800, 1.840, 1.870, 1.888, 1.910, 1.950, 2.020]
HX = [.1005, .0955, .0935, .1000, .1105, .1130, .1095, .1055, .1050, .1090, .1175, .1315]
low_ = lambda z: np.interp(z, [1.40, 1.60, 1.80, 1.852, 2.10], [1.40, 1.60, 1.772, 1.806, 1.985])      # 14 % lower than it is drawn, the crown 28 % (run 176: a bucket on a slim figure; until then only the crown, 15 %)
slim_ = lambda z: np.interp(z, [1.57, 1.60, 1.65, 1.70], [.97, .93, .895, .865]); slim_y = lambda z, c: np.where(c > 0, np.interp(z, [1.57, 1.62, 1.68], [.95, .90, .865]), np.interp(z, [1.60, 1.65, 1.70, 1.75, 1.80], [1., .97, .92, .88, .865]))      # and as much narrower; the game hides the head under a closed helm, only the neck has to have room
HF = [.1270, .1320, .1410, .1480, .1530, .1525, .1440, .1325, .1295, .1330, .1415, .1555]
HB = [.1290, .1200, .1110, .1130, .1265, .1330, .1300, .1250, .1235, .1290, .1385, .1535]
crease = lambda a: 1.628 + .070 * np.minimum(np.abs(a), 1.3) ** 1.1      # where the cheek breaks over into the jaw


def hs(a, z, o):
    """the helm: drawn in towards the neck and above the brow, then flaring into the crown, as a rook's neck does; a sharp keel down the face, flat cheeks, the jaw cut back under them"""
    a, z, o = np.broadcast_arrays(*(np.asarray(x, float) for x in (a, z, o))); c = np.cos(a); rx = pch(z, HZ, HX); ry = np.where(c > 0, pch(z, HZ, HF), pch(z, HZ, HB)); r = ((np.abs(np.sin(a)) / rx) ** 2.12 + (np.abs(c) / ry) ** 2.12) ** (-1 / 2.12); k = .024 * np.exp(-np.abs(a / .34) ** 1.05) * sm(z, 1.866, 1.790) * (.70 + .30 * sm(z, 1.60, 1.70)); jaw = np.clip(crease(a) - z, 0, .06) * .34 * sm(np.abs(a), 1.5, 1.0); return np.stack([(r + o) * np.sin(a) * slim_(z), .002 - (r + o + k - jaw) * c * slim_y(z, c), low_(z)], -1)


def helm():
    N1 = hs(L01(-pi, pi, 41)[None], L01(1.895, 1.640, 9)[:, None], -.012); face(N1, sq(9, 41, p.S2), N1 * [1, 1, 0], "dark")        # night inside
    a = L01(-pi, pi, 45); SH = body_kit.SH; z = np.r_[1.640, 1.628, 1.614, L01(1.600, 1.545, 9), 1.5385, 1.533][:, None]; q = np.clip(z, 1.53, 1.60); lo = [np.interp(q, SH[:, 0], SH[:, j]) for j in (1, 2, 3)]; e = np.interp(z, [1.533, 1.5385, 1.60], [-.001, .0085, .0095]); P = np.stack([(lo[0] + e) * np.sin(a) * np.interp(z, [1.575, 1.60], [1, .92]), lo[2] - (lo[1] + e - np.interp(z, [1.60, 1.62, 1.64], [0, .009, .014]) * (np.cos(a) < 0)) * np.cos(a), z + 0 * a], -1); face(P, sq(14, 45, p.S4), np.broadcast_to(nr(a), P.shape), "neck")      # the padded collar, everywhere 8 mm or more off the neck
    on = lambda a0, a1, z0, z1: (lambda U, V, O: hs(a0 + (a1 - a0) * np.asarray(U), (z0(a0 + (a1 - a0) * np.asarray(U)) if callable(z0) else z0) * (1 - np.asarray(V)) + (z1(a0 + (a1 - a0) * np.asarray(U)) if callable(z1) else z1) * np.asarray(V), O)); I, D, Gd = p.M1, p.M2, p.S1
    # ---- the skull behind: one calm shell with a spine and two turned rings
    low = lambda a: 1.592 - .003 * np.cos(a) - .013 * np.clip(np.cos(a), 0, 1) ** 2; sp = pi - 1.02; zt = 1.866
    st_ = [.050, .062, .085, .097, .125, .137, .185, .200, .640, .655, .700, .712, .745, .757, .90, .912, .955, .967]; h_ = [0, .0042, .0042, .0018, .0018, 0, 0, None, None, 0, 0, .0030, .0030, 0, 0, .0038, .0038, .0010]; fl = [(.075, .160), (.185, .262), (.287, .350)]; ed_ = .007
    v = ticks(0, 1, 15, *st_); u = ticks(0, 1, 17, .5, [.5 + s * d for s in (1, -1) for d in (.030, .036, .040, .046)], [.5 + s * d for s in (1, -1) for a_, b_ in fl for d in (a_, a_ + ed_, b_ - ed_, b_)]); U, V = np.meshgrid(u, v); q = np.abs(U - .5); H = np.interp(V, st_, [x or 0. for x in h_]) + .0060 * np.clip((.046 - q) / .006, 0, 1) + .0040 * np.clip(1 - q / .036, 0, 1); qm = (q[:-1, :-1] + q[:-1, 1:]) / 2
    for a_, b_ in fl: H -= .0044 * np.clip(np.minimum(q - a_, b_ - q) / ed_, 0, 1) * np.clip(np.minimum(V - .185, .655 - V) / .015, 0, 1)      # three tall sunk panels to each side of the spine, between stepped rings under the crown and over the nape
    carved(on(pi - sp, pi + sp, zt, low), u, v, H, .0035, G_(th=.006), (qm > .040) & (qm < .046), dark=Gd, sides="b", back=False)
    for sd in (1, -1):                                              # what the empty sides and the back carry: loopholes in the two wide panels, behind the visor two gilt hinges with a pair of short loopholes between them, a row of dentils over the nape
        for x_, zb, zs, zt_, w_ in ((pi - 2 * sp * .1175, 1.704, 1.768, 1.789, .0062), (pi - 2 * sp * .2235, 1.704, 1.768, 1.789, .0062), (1.405, 1.692, 1.738, 1.752, .0046), (1.530, 1.692, 1.738, 1.752, .0046)):
            archway(lambda x, z, o, x_=x_, b_=(.0016 if x_ > 1.6 else .0040): hs(sd * x_ + np.asarray(x) / .125, z, b_ + np.asarray(o)), arch(w_, zb, zs, zt_, 5), [(.0034, -.0010, I), (.0028, .0020, I), (.0006, .0020, I), (0, .0008, D)], p.S2, .0010, 3)
        for zc in (1.783, 1.651):
            brick(lambda x, y, z, zc=zc: hs(sd * (1.25 + .37 * x), zc + (2 * z - 1) * .0105 * (1 - .50 * x), .0030 + .0042 * y), 6, (.04, .3, .10), Gd, Gd); t = L01(-1, 1, 5); C = hs(np.full(5, sd * 1.262), zc + .0150 * t, .0095); tube(C, .0044, Gd, "edge", 8, 3); [bolt(hs(np.array(sd * x_), np.array(zc), .0070), nr(np.array(sd * x_)), .0034, Gd, 8) for x_ in (1.36, 1.55)]
    for i in range(19): c = pi + 1.72 * (i - 9) / 9; brick(lambda x, y, z, c=c: hs(c + (x - .5) * .092, 1.6300 + .0140 * z, .0028 + .0050 * y), 2, (.12, .2, .12), I)
    # ---- the face: one plate, its upper edge the lower lip of the sight; four lancets to breathe through in each cheek
    st = lambda a: 1.7650 + .0230 * np.minimum(np.abs(a), 1.2) ** 1.1; A1 = 1.14; bot = lambda a: low(a) - .016 * np.exp(-(a / .42) ** 2) + .001; u = (ticks(-1, 1, 31, 0, [s * x for s in (1, -1) for x in (.04, .09, .15, .22, .263, .40, .535, .671)]) + 1) / 2
    zz = lambda U: bot((2 * U - 1) * A1); v0 = L01(0, 1, 15); f0 = on(-A1, A1, st, bot)
    def f(U, V, O):                                                 # the lines run along the crease, so that it stays sharp
        U, V, O = np.broadcast_arrays(*(np.asarray(x, float) for x in (U, V, O))); a = (2 * U - 1) * A1; t, b = st(a), bot(a); c = np.clip((t - crease(a)) / (t - b), .2, .93); V2 = np.where(V < .6, V / .6 * c, c + (V - .6) / .4 * (1 - c)); return f0(U, V2, O)
    v = ticks(0, 1, 13, .6, .70, .715, .765, .78, .835, .85); U, V = np.meshgrid(u, v); s_ = np.abs(2 * U - 1); carved(f, u, v, np.interp(V, [.70, .715, .765, .78, .835, .85], [0, .0034, .0034, .0014, .0014, 0]) * np.clip((.90 - s_) / .05, 0, 1), .0125, G_(th=.008, k=1.15), dark=p.S2)
    for sd in (1, -1):
        for i in range(4):
            a = .300 + .155 * i; zb = crease(a) + .013 + .001 * i; zt_ = st(a) - .021 - .004 * i; g = lambda x, z, o, a=a: hs(sd * a + np.asarray(x) / .145, z, .0125 + np.asarray(o)); archway(g, arch(.0056, zb, zt_ - .012, zt_, 5), [(.0036, -.0010, I), (.0030, .0024, I), (.0006, .0024, I), (0, .0009, D)], p.S2, .0011, 3)
    # ---- the brow over the sight, a heavier lip; behind the slit a faint light
    sb = lambda a: st(a) + .0330 - .0030 * np.abs(a); x = ticks(0, 1, 41, .5); vv = np.array([0, .45, 1.]); carved(on(-1.17, 1.17, 1.846, sb), x, vv, .0045 * np.array([0, .35, 1.])[:, None], .0135, G_(th=.011, k=1.15), sides="tblr")
    a = L01(-1.05, 1.05, 41); mid = lambda a: st(a) + .0160; E = np.stack([hs(a, mid(a) + q, -.0080) for q in (.0190, 0, -.0190)]); face(E, sq(3, 41, p.S2), hs(a, 1.77, .1)[None] - E, "dark")
    for sd in (1, -1): t = L01(0, 1, 15); a = sd * (.13 + .62 * t); q = .0034 * np.sin(pi * np.clip(t, .02, .98)) ** .6; E = np.stack([hs(a, mid(a) + s * q, -.0066) for s in (1, 0, -1)]); face(E, sq(3, 15, p.S5), hs(a, 1.77, .1)[None] - E, "eye")
    for sd in (1, -1): [bolt(hs(sd * 1.090, z, .0135), nr(np.array(sd * 1.090)), .0052, Gd, 12) for z in (1.740, 1.690, 1.640)]
    lathe([(.0165, -.004), (.0165, .0020), (.0135, .0040), (.0115, .0030), (.0080, .0072), (0, .0085)], Gd, hs(np.array(1.17), np.array(1.8180), .0160), nr(np.array(1.17)), 20); lathe([(.0165, -.004), (.0165, .0020), (.0135, .0040), (.0115, .0030), (.0080, .0072), (0, .0085)], Gd, hs(np.array(-1.17), np.array(1.8180), .0160), nr(np.array(-1.17)), 20)      # the visor's pivots
    # ---- the crown: a narrow neck with turned rings, small corbels, the parapet, ten merlons that lean out a little under thin gilt copings
    th = L01(-pi, pi, 81); g = lambda x, s, h: hs(x, s, h)
    rings(g, th, [(1.852, .000, I), (1.852, .0072, I), (1.8560, .0088, I), (1.8600, .0080, I), (1.8610, .0045, D), *bead(1.8620, 1.8700, .0050, .0042, Gd, 6), (1.8710, .0040, D), (1.8720, .0068, I), (1.8790, .0074, I), (1.8800, .0040, D), (1.9010, .0045, D), (1.9015, .0118, I), (1.9030, .0142, I), (1.9060, .0150, I), (1.9085, .0140, I), (1.9090, .0118, D), (1.9100, .0118, D), *bead(1.9102, 1.9142, .0112, .0024, Gd, 5), (1.9148, .0108, I), (1.9310, .0115, I), (1.9310, .0025, I), (1.9130, .0025, D)]); m = 24
    for i in range(m): c = TAU * (i + .5) / m; w = .060; brick(lambda x, y, z, c=c, w=w: hs(c + (x - .5) * 2 * w, 1.8800 + .0218 * z, .002 + y * (.0050 + .0085 * np.sin(np.clip(z, 0, 1) * pi / 2) ** 1.4)), 2, (.14, .16, .10), I)
    n = 10
    for i in range(n): c = TAU * i / n; w = .205; brick(lambda x, y, z, c=c, w=w: hs(c + (x - .5) * 2 * w * (1 - .06 * z), 1.9300 + .0440 * z, .0026 + .0088 * y), 4, (.06, .18, .05), I, D); brick(lambda x, y, z, c=c, w=w * .94 + .012: hs(c + (x - .5) * 2 * w, 1.9736 + .0062 * z, .0004 + .0130 * y), 4, (.05, .18, .34), Gd, Gd, True)
    r = L01(0, 1, 6)[:, None]; P = hs(L01(-pi, pi, 49)[None], 1.9180, .0030) * [1, 1, 0] * (1 - r)[..., None] + Z_ * (low_(1.9180) + .008 * np.sin(r * pi / 2))[..., None]; face(P, sq(6, 49, p.S4), np.broadcast_to(Z_, P.shape), "floor"); lathe([(.026, -.004), (.026, .002), (.019, .005), (.017, .010), (.010, .012), (.007, .020), (0, .022)], Gd, (0, .002, low_(1.9180) + .009), Z_, 20)
    def neck(c): u = float(sm(c.z, 1.56, 1.665)); low = float(sm(c.z, 1.55, 1.48)); return {j: v for j, v in {"j017": u, "j016": (1 - u) * (1 - low), "j015": (1 - u) * low}.items() if v > 0}
    lean.tally(); end(views=V4, target=(0, .0, 1.77), dist=1.75, weight=neck)


# ---------------------------------------------------------------- the chest
def bare_hips():
    """the hips without armour, for view.py's distances -> work/bare.npz"""
    th = L01(-pi, pi, 73)[None]; z = L01(1.12, .90, 23)[:, None]; P = at_body(th, z, 0.).reshape(-1, 3); T = np.array([t for r in range(22) for c in range(72) for i in [r * 73 + c] for t in ((i, i + 1, i + 74), (i, i + 74, i + 73))]); a, b, c = (P[T[80, k]] for k in range(3)); T = T if np.cross(b - a, c - a) @ (a * [1, 1, 0]) > 0 else T[:, ::-1]
    np.savez(os.path.join(ME, "work", "bare.npz"), all=cut(P.copy(), False), fem=cut(P.copy(), True), tri=T)


ZT, ZB = 1.462, 1.168                                               # breast and back plate from .. to


def cuirass(mid, hw, front):
    """a plate with a tower in relief down its middle (stones, stepped edges) and two buttresses to each side that run together at the waist"""
    f = lambda U, V, O: (lambda s, z: at_body(mid + s * pch(V, *hw), z, O))(2 * np.asarray(U) - 1, ZT - (ZT - ZB) * np.asarray(V) + (.012 * (2 * np.asarray(U) - 1) ** 2) * (1 - np.asarray(V)) + .030 * np.abs(2 * np.asarray(U) - 1) ** 3 * np.asarray(V))
    T_, B1, B2 = .235, .46, .715; w1, w2 = .040, .034; s_ = lambda x: (np.asarray(x) + 1) / 2; rows_ = [.215, .335, .455, .575, .695, .815, .925]; j1, j2 = [-.078, .078], [-.155, 0, .155]
    v = ticks(0, 1, 15, *[cut_at(q, .0075) for q in rows_], .035, .055, .095, .14); u = ticks(-1, 1, 21, *[[s * (T_ + d) for d in (-.016, 0, .004, .020, .026)] for s in (1, -1)], *[[s * (b + d * w) for d in (-1.35, -1, -.72, 0, .72, 1, 1.35)] for s in (1, -1) for b, w in ((B1, w1), (B2, w2))], *[cut_at(x, .0085) for x in j1 + j2]); u = s_(u); U, V = np.meshgrid(u, v); s = 2 * U - 1; x = np.abs(s); H = np.zeros(U.shape)
    H += np.where(x < T_ + .012, .0050, 0) + .0035 * np.clip((T_ - x) / .016 + 0, 0, 1) + .0040 * np.clip(1 - (x / T_) ** 2, 0, 1)
    fade = np.clip((V - .055) / .085, 0, 1) * 1.0
    for b, w in ((B1, w1), (B2, w2)): H += (.0060 * np.clip((1.0 * w - np.abs(x - b)) / (.28 * w), 0, 1) + .0022 * np.clip(1 - np.abs(x - b) / (.72 * w), 0, 1)) * fade
    cut_ = np.zeros(U.shape); tw = x < T_ - .016 + 1e-6; e = [0, *rows_, 1]
    for q in rows_: cut_ = np.maximum(cut_, groove(V, q, .0075) * tw)
    for i in range(len(e) - 1): cut_ = np.maximum(cut_, ((V > e[i]) & (V < e[i + 1])) * tw * sum(groove(s, c, .0085) for c in (j1 if i % 2 else j2)))
    m = (cut_[:-1, :-1] + cut_[1:, 1:] + cut_[1:, :-1] + cut_[:-1, 1:]) > 2.2; xm = (x[:-1, :-1] + x[:-1, 1:]) / 2; m |= (xm > T_ + .012) & (xm < T_ + .020); pass
    P, n = carved(f, u, v, H - .0024 * cut_, np.interp(V, [0, .055, .90, 1], [.0050, .0120, .0115, .0070]), G_(th=.007, k=1.1), m); return f, T_


def tower_top(f, T_, zc=1.413, wide=1.16):
    """the relief tower's cornice and its five merlons"""
    p_ = lambda s, z, o: f(.5 + .5 * s, (ZT - z) / (ZT - ZB), .0170 + o); w = T_ * wide; I, D, Gd = p.M1, p.M2, p.S1
    brick(lambda x, y, z: p_((2 * x - 1) * w * (.94 + .06 * z), zc + .0125 * z, -.004 + y * (.0085 + .0050 * z)), 7, (.02, .12, .14), I, Gd, True)
    for i in range(5): brick(lambda x, y, z, i=i: p_(w * ((i + .16 + .68 * x) / 2.5 - 1), zc + .0120 + .0150 * z, -.003 + .0110 * y), 2, (.12, .16, .12), I, Gd)
    for i in range(6): brick(lambda x, y, z, i=i: p_(w * .92 * ((i + .28 + .44 * x) / 3 - 1), zc - .0100 + .0105 * z, -.004 + y * (.004 + .0075 * z)), 2, (.14, .16, .10), I)
    return p_


def gate():
    """the small gate at the breast: a pointed arch in two steps, night behind it, a gilt portcullis half let down"""
    g = lambda x, z, o: on_front(x, z, .0205 + o); A_ = arch(.0270, 1.2835, 1.3340, 1.3730, 8); I, D, Gd = p.M1, p.M2, p.S1
    archway(g, A_, [(.0190, -.0040, I), (.0185, .0055, I), (.0165, .0075, I), (.0120, .0080, I), (.0112, .0056, D), (.0100, .0056, D), *bead(.0055, .0098, .0052, .0026, Gd, 5), (.0050, .0050, D), (.0040, .0062, I), (.0012, .0058, I), (0, .0040, I), (-.0010, -.0010, D)], p.S2, -.0004, 5)
    for x in (-.0180, -.0090, 0, .0090, .0180): z1 = inside(A_, x) - .001; z = np.array([1.3005, 1.3045, 1.3100, (z1 + 1.31) / 2, z1]); tube(g(np.full(5, x), z, np.full(5, .0024)), np.array([.0002, .0016, .0019, .0019, .0019]), Gd, "bar", 6, 8)
    for z in (1.3170, 1.3320, 1.3470): q = [x for x in L01(-.0262, .0262, 9) if inside(A_, x) > z]; tube(g(np.array(q), np.full(len(q), z), np.full(len(q), .0032)), .0016, Gd, "bar", 6, 8); [bolt(g(np.array([x]), np.array([z]), np.array([.0044]))[0], -Y_, .0023, Gd, 8) for x in (-.0180, -.0090, 0, .0090, .0180) if inside(A_, x) > z + .003]
    brick(lambda x, y, z: g((2 * x - 1) * .0500, 1.2715 + .0110 * z, -.004 + .0150 * y), 5, (.03, .14, .18), I, I, True); brick(lambda x, y, z: g((2 * x - 1) * .0420, 1.2625 + .0090 * z, -.004 + .0110 * y), 5, (.03, .14, .18), I, I, True)      # two steps before it
    brick(lambda x, y, z: g((x - .5) * (.0100 + .0060 * z), 1.3770 + .0150 * z, .000 + .0120 * y), 2, (.14, .16, .10), Gd, Gd, True)      # its keystone


def on_front(x, z, o): return at_body(np.asarray(x) / rb(0., np.asarray(z)), z, o)


def loophole(g, zc):
    """a cross loop for the back's tower"""
    I, D = p.M1, p.M2
    for a, b, h in ((.0052, .034, 0), (.0165, .0052, .0002)):
        x = np.array([-1, 1, 1, -1, -1.]); z = np.array([-1, -1, 1, 1, -1.]); P = np.stack([g(x * (a + s), zc + z * (b + s), np.full(5, o)) for s, o in ((.0036, -.002), (.0034, .0026 + h), (.0010, .0026 + h), (0, .0004))]); cells(P, I, np.array([[False] * 4, [False] * 4, [True] * 4]), D, n=np.broadcast_to(g(np.zeros(5), np.full(5, zc), np.full(5, .1)) - g(np.zeros(5), np.full(5, zc), np.zeros(5)), P.shape)); q = np.stack([g(np.array([-a, a]), np.full(2, zc + e * b), np.full(2, .0030 + h)) for e in (1, -1)]); face(q, sq(2, 2, p.S2), np.broadcast_to(q.mean((0, 1)) * [1, 1, 0], q.shape), "dark")


def slit(g, zc, a=.0046, b=.0230):
    """an arrow slit on g(x, z, up): a raised stone frame, night in it"""
    I, D = p.M1, p.M2
    for h in (0,):
        x = np.array([-1, 1, 1, -1, -1.]); z = np.array([-1, -1, 1, 1, -1.]); P = np.stack([g(x * (a + s), zc + z * (b + s), np.full(5, o)) for s, o in ((.0056, -.004), (.0050, .0052), (.0012, .0056), (0, .0022))]); n = g(np.zeros(5), np.full(5, zc), np.full(5, .1)) - g(np.zeros(5), np.full(5, zc), np.zeros(5)); cells(P, I, np.array([[False] * 4, [False] * 4, [True] * 4]), D, n=np.broadcast_to(n, P.shape)); q = np.stack([g(np.array([-a, a]), np.full(2, zc + e * b), np.full(2, .0030)) for e in (1, -1)]); face(q, sq(2, 2, p.S2), np.broadcast_to(n[0], q.shape), "dark")


def chest():
    if not FEM: bare_hips()
    own_weights(); hip = skirt.like_trousers(); I, D, Gd = p.M1, p.M2, p.S1; th = L01(-pi, pi, 61)
    # ---- the waist: turned rings like a chess piece's, each under the one above
    for i in range(4): z = 1.186 - .0235 * i; o = .0058 + .0022 * i; L_ = p.S3; rings(lambda x, s, h: at_body(x, s, h), th, [(z, .000, L_), (z, o + .0010, L_), (z - .0045, o + .0040, L_), (z - .0150, o + .0052, L_), (z - .0190, o + .0044, L_), *bead(z - .0232, z - .0192, o + .0036, .0022, Gd, 5)[::-1], (z - .0250, o - .001, L_)])
    # ---- breast and back
    f, T_ = cuirass(0., ([0, .16, .40, .66, 1], [.90, 1.08, 1.27, 1.16, .92]), True); tower_top(f, T_); gate()
    f, T_ = cuirass(pi, ([0, .16, .40, .66, 1], [.92, 1.08, 1.22, 1.12, .92]), False); tower_top(f, T_, 1.392); loophole(lambda x, z, o: at_body(pi - np.asarray(x) / .16, z, .0205 + o), 1.300)
    for sd in (1, -1):                                              # the plates are strapped together at the flanks
        for z in (1.335, 1.255): a = L01(1.12, 2.02, 9); C = at_body(sd * a, z, .0170); band(C, nr(sd * a), .0095, p.S3, thick=.003, v=1); c = at_body(np.array(sd * 1.40), z, .0205); ring(c, nr(np.array(sd * 1.40)), .0105, .0020, Gd, b=.0125, n=17, sides=6)
    # ---- the gorget: a tall drum with stepped rings, and a broad stepped yoke with a row of dentils; behind it stands off, the cape hangs from under it
    bk = lambda x: .5 - .5 * np.cos(x)
    with rides(CHEST_):
        g = lambda x, s, h: at_body(x, s + .004 * np.cos(x) * (-1) * (s > 1.54), h); rings(g, th, [(1.5400, .0060, D), (1.5700, .0085, D), (1.5745, .0090, I), *bead(1.5650, 1.5760, .0125, .0050, Gd, 7)[::-1], (1.5640, .0140, D), (1.5625, .0140, D), (1.5615, .0165, I), (1.5540, .0170, I), (1.5530, .0135, D), (1.5515, .0125, I), (1.5180, .0125, I), (1.5170, .0150, I), (1.5130, .0185, I), (1.5080, .0195, I), (1.5030, .0185, I), (1.5020, .0150, D)])
        zy = lambda x: .010 * np.cos(2 * x); g = lambda x, s, h: at_body(x, 1.5060 - s - zy(x) * s / .06, h + .0105 * bk(x) * np.clip(s / .05, 0, 1))
        g0 = g; g = lambda x, s, h: g0(x, np.asarray(s) * (1 - .45 * np.sin(x) ** 4), h); rings(g, th, [(.000, .0120, I), (.0030, .0150, I), (.0200, .0205, I), (.0210, .0185, D), (.0222, .0185, D), *bead(.0225, .0275, .0190, .0026, Gd, 5), (.0285, .0200, D), (.0290, .0235, I), (.0480, .0270, I), (.0530, .0262, I), (.0550, .0235, I), (.0552, .0165, I), (.0500, .0140, D), (.020, .010, D)]); m = 30
        for i in range(m): c = TAU * (i + .5) / m; brick(lambda x, y, z, c=c: g(c + (x - .5) * .126, .0650 - .0100 * z, .0150 + .0095 * y), 2, (.14, .18, .10), I)
        for sd in (1, -1): c = g(np.array([sd * .72]), np.array([.0385]), np.array([.0255]))[0]; lathe([(.0125, -.002), (.0125, .0020), (.0095, .0040), (.0080, .0030), (.0055, .0062), (0, .0072)], Gd, c, nr(np.array(sd * .72)) + Z_ * .35, 18)
    # ---- the shoulders: a calm cap, two lames under it, and on the cap a small round tower top
    for sd in (1, -1):
        for i, (t0, t1, r0, r1, wd) in enumerate(((.104, .166, .080, .0885, 1.30), (.050, .120, .087, .0955, 1.42))): carved(on_shoulder(sd, t0, t1, r0, r1, wd), ticks(0, 1, 17), np.array([0, .3, .62, 1.]), None, .001, G_(th=.0055), back=True)
        f = on_shoulder(sd, -.060, .066, .058, .1040, 1.52); v = ticks(0, 1, 9, .60, .615, .66, .675, .76, .775, .82, .835); u_ = ticks(0, 1, 13, [x + d for x in L01(.14, .86, 7) for d in (-.022, 0, .022)]); H = np.interp(v, [0, .60, .615, .66, .675, .76, .775, .82, .835, 1], [0, 0, .0030, .0030, .0052, .0052, .0030, .0030, 0, 0])[:, None] + .0042 * sum(np.clip(1 - np.abs(u_ - x) / .022, 0, 1) for x in L01(.14, .86, 7))[None] * (sm(v, .06, .20) * sm(v, .60, .52))[:, None]; carved(f, u_, v, H, .001, G_(th=.007, k=1.1), np.repeat(((v[:-1] > .605) & (v[:-1] < .62) | (v[:-1] > .77) & (v[:-1] < .78))[:, None], len(u_) - 1, 1))
        up = unit(np.array([sd * -.40, 0, 1.])); c0 = f(np.array(.5), np.array(.42), 0.) - up * .006; R0 = .0385; S1_ = unit(np.cross(Y_, up)); q = lambda x, r, h: c0 + (S1_ * np.cos(x)[..., None] + Y_ * np.sin(x)[..., None]) * np.asarray(r)[..., None] + up * np.asarray(h)[..., None]      # a low round tower top, upright when the arm hangs down (not in the rest pose)
        lathe([(R0 + .0085, -.026), (R0 + .0060, -.0010), (R0 + .0035, .0020), (R0 + .0005, .0036)], I, c0, up, 32, "carved"); lathe([(R0 + .0005, .0036), (R0 + .0036, .0044), (R0 + .0048, .0060), (R0 + .0036, .0076), (R0 + .0010, .0082)], Gd, c0, up, 32, "carved"); lathe([(R0 + .0010, .0082), (R0 + .0050, .0100), (R0 + .0072, .0130), (R0 + .0072, .0180), (R0 - .0080, .0180), (R0 - .0080, .0135)], I, c0, up, 32, "carved"); lathe([(R0 - .0080, .0135), (R0 * .5, .0155), (0, .0165)], p.S4, c0, up, 24, "floor")
        for i in range(6): brick(lambda x, y, z, i=i: q(*np.broadcast_arrays(TAU * (i + .5 + (x - .5) * (.64 - .05 * z)) / 6, R0 - .0076 + (.0148 - .0012 * z) * y, .0174 + .0112 * z)), 5, (.07, .16, .22), I)
        for a in (-.92, .92): c = f(np.array(.5 + a / 3.04), np.array(.90), .001); bolt(c, unit(c - f(np.array(.5 + a / 3.04), np.array(.90), -.05)), .0062, Gd, 12)
        # the elbow: a turned disc on a strap, stiff
        E0 = np.array(B.A1) * [sd, 1, 1]; o_ = unit(np.array([sd * .80, .52, .30])); wj = w_of(Vector(E0 + o_ * .06), True)
        with rides(wj):
            c = E0 + o_ * .0605; lathe([(.0400, -.022), (.0430, -.014), (.0445, -.004), (.0445, .0012)], I, c, o_, 30, "carved"); lathe([(.0445, .0012), (.0450, .0026), (.0425, .0042), (.0405, .0030)], Gd, c, o_, 30, "carved"); lathe([(.0405, .0030), (.0380, .0030), (.0375, .0068), (.0310, .0105), (.0300, .0085), (.0285, .0085)], I, c, o_, 30, "carved"); lathe([(.0285, .0085), (.0275, .0115), (.0240, .0115), (.0230, .0088)], Gd, c, o_, 26, "carved"); lathe([(.0230, .0088), (.0190, .0150), (.0110, .0185), (0, .0195)], I, c, o_, 26, "carved")
        mw = S.shirt.matrix_world; mi = mw.inverted()                 # the sleeve is pressed flat under it: its folds came over the rim and cut it ragged
        for v in S.shirt.data.vertices:
            q = np.array(mw @ v.co) - c; t = float(q @ o_); r_ = float(np.linalg.norm(q - t * o_)); lim = -.0065 + .030 * max(0, (r_ - .050) / .020)
            if t > lim and r_ < .066 and t < .06: v.co = mi @ Vector(np.array(mw @ v.co) - o_ * (t - lim))
    # ---- the belt, on its clasp a rook
    ride_ = rides(skirt.BELT); ride_.__enter__(); th_ = L01(-pi, pi, 81); P, n = at_body(th_, 1.079, .0150), nr(th_); band(P, n, .0190, p.S3, v=5); [tube(P + Z_ * .0180 * e + n * .0012, .0026, Gd, "edge", 6, 8) for e in (1, -1)]
    for a in np.r_[L01(.42, 2.72, 9), -L01(.42, 2.72, 9)]: c = at_body(np.array(a), 1.079, .0195); brick(lambda x, y, z, a=a: at_body(a + (x - .5) * .085, 1.0720 + .0140 * z, .0150 + .0070 * y), 2, (.12, .2, .12), Gd, Gd, True)
    skirt.clasp(1.079); ride_.__exit__()
    # ---- three courses of tassets: plates like dressed stones, the joints of one course over the middle of the next; under them green cloth
    with rides(hip): skirt.courses()
    q = S.shirt.modifiers.new("lean", "DECIMATE"); q.ratio = .45; bpy.context.view_layer.objects.active = S.shirt; bpy.ops.object.modifier_apply(modifier="lean")
    tailor(FEM); skirt.cloth(S.dir, hip, FEM); k3.BEFORE_SHOTS = soft.show; lean.tally(); end(target=(0, .02, 1.05), dist=4.4)


# ---------------------------------------------------------------- the limbs
def hands():
    ax = lambda t0, t1: arm_ax(t0, t1); f = on_limb(ax(.225, .016), S.OUT, S.SIDE, 0, 1.80); I, D, Gd = p.M1, p.M2, p.S1
    wrap(ax(.222, .020), S.OUT, S.SIDE, pi, 1.42, .0068, p.S3, 9, 19, belly=.002, rimr=.0022)
    flare = lambda V: .0190 * np.clip(1 - np.asarray(V) / .42, 0, 1.2) ** 1.8; g = lambda U, V, O: f(U, V, O + flare(V)); st = [.070, .085, .125, .140, .175, .190, .270, .285, .690, .705, .760, .775, .815, .830, .880, .895]; hh = [0, .0036, .0036, .0062, .0062, 0, 0, 0, 0, 0, 0, .0036, .0036, .0060, .0060, 0]; pn = [(.60, .70), (.735, .86)]; e_ = .012
    v = ticks(0, 1, 7, *st); u = ticks(0, 1, 13, .5, .455, .545, [.5 + s * (d - .5) for s in (1, -1) for a, b in pn for d in (a, a + e_, b - e_, b)]); U, V = np.meshgrid(u, v); x = np.abs(U - .5) + .5; H = np.interp(V, st, hh) + .0105 * np.clip(1 - np.abs(U - .5) / .075, 0, 1) * sm(V, .56, .62) * sm(V, .76, .72)
    for a, b in pn: H -= .0036 * np.clip(np.minimum(x - a, b - x) / e_, 0, 1) * np.clip(np.minimum(V - .270, .705 - V) / .015, 0, 1)
    vm = (v[:-1] + v[1:]) / 2; carved(g, u, v, H, .0095, G_(th=.0065), np.repeat((((vm > .125) & (vm < .140)) | ((vm > .815) & (vm < .830)))[:, None], len(u) - 1, 1), dark=Gd); slit(lambda x, z, o: g(.5 + np.asarray(x) / .185, .42 - np.asarray(z) / .209, .0095 + np.asarray(o)), 0., .0034, .0230)
    for i in range(7): brick(lambda x, y, z, i=i: g(.5 + ((i + .16 + .68 * x) / 7 - .5) * .86, -.040 - .060 * z, .0035 + .0085 * y), 2, (.12, .18, .12), I, Gd)      # the cuff's edge: battlements
    hand_lames(3, I, rim=.0022); end()


def legs():
    from kit3 import right
    from trousers import trousers
    ax, zk, dirn = trousers(); mw = S.body.matrix_world; inv = mw.inverted()
    for v in S.body.data.vertices:                                    # the breeches lie closer under the front of the knee plate: bent, they came through it
        c = mw @ v.co; q = right(c); d = q - (S.KNEE + (S.HIP - S.KNEE) * ((q.z - S.KNEE.z) / (S.HIP.z - S.KNEE.z))); d.z = 0; k_ = float(sm(d.normalized().dot(S.F), .15, .65)) * float(sm(q.z, S.KNEE.z - .05, S.KNEE.z)) * float(sm(q.z, S.KNEE.z + .15, S.KNEE.z + .09)); q = q - d.normalized() * .018 * k_; v.co = inv @ Vector((q.x if c.x < 0 else -q.x, q.y, q.z))
    F_, D_ = S.F, S.S; f = on_limb(thigh_ax(.70, .17), F_, D_, .28, 1.25); I, D, Gd = p.M1, p.M2, p.S1; u = ticks(0, 1, 21, .5, .42, .58); v = ticks(0, 1, 9, .78, .80, .86, .88); U, V = np.meshgrid(u, v)
    carved(f, u, v, .0070 * np.clip(1 - np.abs(U - .5) / .28, 0, 1) * sm(V, .02, .3) * sm(V, .76, .60) + np.interp(V, [0, .78, .80, .86, .88, 1], [0, 0, .0026, .0026, 0, 0]), .0075, G_(th=.006))
    r0 = knee(I, wide=1.14, tall=.060, off=.0070, keel=.006); K_ = np.array(S.KNEE); f_ = np.array(F_); c = K_ + f_ * (r0 + .0035); lathe([(.0370, -.012), (.0370, .0010), (.0345, .0030), (.0315, .0030), (.0310, .0010), (.0290, .0010), (.0285, .0045), (.0230, .0062), (.0220, .0045)], I, c, f_, 26, "carved"); lathe([(.0220, .0045), (.0212, .0066), (.0180, .0066), (.0172, .0048)], Gd, c, f_, 26, "carved"); lathe([(.0172, .0048), (.0140, .0078), (.0080, .0094), (0, .0098)], I, c, f_, 26, "carved"); end()


def feet():
    ax = lambda z0, z1: shin_ax(z0, z1); I, D, Gd = p.M1, p.M2, p.S1
    wrap(ax(.440, .135), S.Y, S.X, pi, 1.50, .0068, p.S3, 12, 21, belly=.002, rimr=.0022)
    for z in (.385, .300, .215): coil(ax(.440, .120), S.Y, S.X, pi - 1.55, pi + 1.55, (.440 - z) / .32, (.440 - z) / .32, .0085, .0105, p.S3, n=24); c = shin_at(z, pi, .0140); ring(c, shin_n(pi), .0085, .0018, Gd, b=.0110, n=15, sides=6)
    f = on_limb(ax(.462, .102), S.Y, S.X, 0, 1.42); g = lambda U, V, O: f(U, V, O) + Z_ * (.026 * np.cos((np.asarray(U) - .5) * pi) ** 2 * np.clip(1 - np.asarray(V) * 3, 0, 1))[..., None]; st = [.055, .065, .095, .105, .135, .145, .205, .215, .690, .700, .780, .790, .825, .835, .870, .880, .925, .935]; hh = [0, .0036, .0036, .0064, .0064, 0, 0, 0, 0, 0, 0, .0036, .0036, .0066, .0066, .0036, .0036, 0]; pn = [(.595, .690), (.725, .830)]; e_ = .012
    v = ticks(0, 1, 7, *st); u = ticks(0, 1, 13, .5, .455, .545, [.5 + s * (d - .5) for s in (1, -1) for a, b in pn for d in (a, a + e_, b - e_, b)]); U, V = np.meshgrid(u, v); x = np.abs(U - .5) + .5; H = np.interp(V, st, hh) + .0125 * np.clip(1 - np.abs(U - .5) / .075, 0, 1) * sm(V, .40, .47) * sm(V, .78, .74); vm = (v[:-1] + v[1:]) / 2
    for a, b in pn: H -= .0038 * np.clip(np.minimum(x - a, b - x) / e_, 0, 1) * np.clip(np.minimum(V - .205, .700 - V) / .010, 0, 1)
    carved(g, u, v, H, .0080, G_(th=.007), np.repeat((((vm > .095) & (vm < .105)) | ((vm > .825) & (vm < .835)))[:, None], len(u) - 1, 1), dark=Gd); slit(lambda x, z, o: g(.5 + np.asarray(x) / .185, .305 - np.asarray(z) / .36, .0080 + np.asarray(o)), 0., .0038, .0290)
    for i in range(4): y0, y1 = .026 - .040 * i, -.036 - .040 * i; q = on_limb(foot_ax(y0, y1), S.Z, S.X, 0, (1.50, 1.52, 1.50, 1.42)[i], 1.); bow = lambda U, V: np.asarray(V) * (1 + .20 * np.cos((np.asarray(U) - .5) * pi) ** 2); carved(lambda U, V, O, q=q: q(U, bow(U, V), O), ticks(0, 1, 13, .5), np.array([0, .4, .8]), .0030 * np.clip(1 - np.abs(ticks(0, 1, 13, .5) - .5) / .2, 0, 1)[None], .0060 + .0020 * (3 - i), G_(th=.0045, k=.72))
    tip = min((S.half.ray_cast(Vector((x, -.45, .030)), Vector((0, 1, 0)))[0] or Vector((0, -.19, 0))).y for x in (-.172, -.180, -.165)); y0 = -.150; A_ = L01(-1.62, 1.62, 25); R, D_ = round_limb(lambda k: Vector((-.174, y0, .020)), [0, 0, 0], S.Z, S.X, A_); R = R[1] + .0045; ph = L01(0, pi / 2, 11)[:, None]; L_ = y0 - tip + .026; P = np.array([-.174, y0, .020]) + D_[None] * ((R + .003 * np.clip(1 - np.abs(A_) / .5, 0, 1))[None] * np.cos(ph) ** .72)[..., None]; P[..., 1] = y0 - L_ * np.sin(ph) ** .9; P[..., 2] = np.maximum(P[..., 2], .006); n = unit(D_[None] * np.cos(ph)[..., None] + np.array([0, -1, 0]) * np.sin(ph)[..., None]); slab(P, .0045, I, "cap", None, n); tube(np.concatenate([P[:, 0], P[::-1, -1]]), .0024, Gd, "rim", 5, 10); tube(P[0] + n[0] * .0006, .0024, Gd, "rim", 5, 10); end()


import arms
if which in ("sword", "shield"): getattr(arms, which)()
else: globals()[which]()
