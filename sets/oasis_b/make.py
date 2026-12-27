"""Blender (headless): the Oasis Warden: rope-soled sandal boots wound with striped cloth, and gloves wound the same way: make.py -- feet|hands"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest_b")]
from workboot import *  # noqa
from trim import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)
if which == "feet": last()
D_ = lambda a: np.array(S.Y) * math.cos(a) + np.array(S.X) * math.sin(a)

def drop(c, r, d): lathe([(0, -1.0 * r), (.62 * r, -.80 * r), (.95 * r, -.25 * r), (.85 * r, .25 * r), (.45 * r, .85 * r), (.14 * r, 1.45 * r), (0, 1.6 * r)], p.S5, c, d, 14, "drop")
def jewel(b, n, up, r=.0085):
    lathe([(r * 1.9, -.004), (r * 2.0, .0012), (r * 1.75, .0030), (r * 1.35, .0032), (0, .0026)], p.S1, b, n, 18, "disc"); drop(b + n * .0052 - up * r * .2, r, up)
    for i in range(12): a = TAU * i / 12; s = np.cross(up, n); stud(b + n * .0030 + (up * math.cos(a) + s * math.sin(a)) * r * 1.62, n, .0013, p.S1, 6)
def ends(b, d, down, side, ln=(.075, .055), w=.012):
    """the two loose ends of a tied band, with a knot"""
    lathe([(0, -.008), (.006, -.006), (.0085, 0), (.006, .006), (0, .008)], p.S2, b + d * .004, side, 10, "knot")
    for sg, L in zip((1, -1), ln):
        k = np.linspace(0, 1, 9)[:, None]; C = b + d * (.005 + .006 * np.sin(k * 2.6)) + down * L * k + side * sg * (.006 + .012 * k) ; t = unit(side + down * .15 * sg); G = np.stack([C + t * w * x * (.55 + .45 * k) + d * .0016 * math.cos(x * 2.4) for x in np.linspace(-1, 1, 5)], 1); slab(G, .0016, p.S2, "ends", None, np.broadcast_to(d, G.shape)); fringe(G[-1], np.broadcast_to(d, G[-1].shape), down, .012, .0035, p.S2, seed=3, thick=.0008, tip=.8)
if which == "hands":
    from workglove import *  # noqa
    import hand
    L = ready(); hand.body(p.L_A, p.L_B, p.L_SOLE, tips=(.020, .018)); hand.sew(p.S3, p.S2); U, O, D0 = (np.array(x) for x in (S.UP, S.OUT, S.SIDE)); ax_ = lambda k: Vector(L.at(k))
    # one long striped band: round the palm behind the thumb, crossed over the back of the hand, up the arm to the elbow
    for a0, a1, k0, k1, o in ((-2.9, -2.9 + TAU * 2.6, -.024, .016, .0018),):
        A_ = np.linspace(a0, a1, 110); K_ = np.linspace(k0, k1, 110) + .005 * np.cos(A_); C = []; dd = []
        for a, k in zip(A_, K_): c, u = L.spine(k); d = u * math.cos(a) + np.array(S.X) * math.sin(a); r = max([reach(Vector(c + U * h), Vector(d), .09) or 0 for h in (-.007, 0, .007)]); C.append((c, r, k)); dd.append(d)
        R = np.array([x[1] for x in C]); R = np.where(R > 0, R, np.median(R)); R = np.minimum(R, np.median(R) * 1.22)
        for _ in range(8): R[1:-1] = .5 * R[1:-1] + .25 * (R[2:] + R[:-2])
        P = np.array([c[0] + d * (r + o) for c, d, r in zip(C, dd, R)]); band(P, np.array(dd), .0095, p.S4, "wrap", 0, .0024, 3)
    coil(ax_, S.OUT, S.SIDE, -2.8, -2.8 + TAU * 4.6, .012, .204, .0190, .0050, p.S4, 150, .0028, .0016)
    G, D = cut(.158, .060, -1.02, 1.02, .0125, p.M1, 13, 19, .0032, spine=L.spine, puff=.002, part="guard"); f = sheet(G, D); edge_seam(G, D, p.S3, None, lines=("top", "low", "left", "right"), r=.0017)
    for z in (.050, .168): coil(ax_, S.OUT, S.SIDE, -np.pi, np.pi, z, z, .0085, .0125, p.S2, 60)
    b, n = f(.5, .46, .0); jewel(b, n, U, .0095)
    for sg in (1, -1): lay(f, horn(turns=.9) * [sg, 1], .0012, p.S1, (.5, .30), (.013, .013)); lay(f, horn(turns=.9) * [sg, -1], .0012, p.S1, (.5, .66), (.013, .013))
    b, n = on(.168, -1.5, .016); ends(b, n, -U, unit(np.cross(U, n)), (.050, .038), .009)
    tally(); end(); sys.exit()
# ---- the sole: leather, two rounds of plaited rope on it
P, N_, up = softsole(p.S3, p.L_SOLE, None, out=.0040, lift=.006)
for z, o, r in ((.0050, .0052, .0050), (.0128, .0040, .0044)): Q = P + N_ * o; Q = np.concatenate([Q, Q[:2]]); tube(np.c_[Q, z + up(Q[:, 1])], r, p.M2, "rope", 8, 16)
# ---- a soft closed shoe, its seam over the instep, broad straps over it
G, D = cut(.030, s_at(.190), lambda k: -2.25 - .30 * k, lambda k: 2.25 + .30 * k, .0040, p.L_B, 20, 33, .0032, puff=.001)
ridge = [on(s, 0, .0046) for s in np.linspace(.040, s_at(.180), 26)]; tube(np.array([a for a, _ in ridge]), .0019, p.S3, "seam", 5, 9)
for a, b, o, tl in ((.062, .034, .0095, .010), (.104, .076, .0100, -.008), (.148, .120, .0095, .010)):
    G, D = cut(lambda x: a + tl * (2 * x - 1) - .010 * abs(2 * x - 1) ** 2, lambda x: b + tl * (2 * x - 1) - .012 * abs(2 * x - 1) ** 2, lambda k: -2.0, lambda k: 2.0, o, p.M1, 6, 27, .0034, puff=.0012, part="straps"); edge_seam(G, D, p.S3, p.S2, r=.0013, gap=.0095)
G, D = cut(lambda x: .118 - .024 * abs(2 * x - 1) ** 1.6, .0145, lambda k: math.pi - 1.15 - .30 * k ** 1.3, lambda k: math.pi + 1.15 + .30 * k ** 1.3, .0125, p.M1, 11, 21, .0036, spine=heel_ax); edge_seam(G, D, p.S3, p.S2, lines=("top", "left", "right"), r=.0015)
# ---- the leg: striped bands, wound and wound again, thongs crossed over them
coil(shin_ax(.448, .112), S.Y, S.X, -2.8, -2.8 + TAU * 5.2, .10, .97, .0290, .0055, p.S4, 180, .0030, .0024)
coil(shin_ax(.300, .180), S.Y, S.X, 1.0, 1.0 - TAU * 1.5, .0, 1, .0150, .0120, p.S2, 70, .0026, .0020)
for sg in (1, -1): coil(shin_ax(.400, .128), S.Y, S.X, -3.0 * sg, (-3.0 + TAU * 2.0) * sg, .0, 1, .0056, .0200, p.S3, 110, .0028)
strap(.128, p.S3, .0085, .0190, 1.15, p.S1, tilt=.010)
coil(shin_ax(.434, .432), S.Y, S.X, -math.pi, math.pi, 0, 1, .0125, .0125, p.S2)
c = LIMB_.at(.400); d = D_(.95); b = c + d * ((reach(Vector(c + Z_ * .026), Vector(d), .14) or .07) + .021) + Z_ * .026; ends(b, d, -Z_, unit(np.cross(Z_, d)), (.100, .072), .0125)
c, d = LIMB_.at(.300), D_(.20); r = reach(Vector(c), Vector(d), .14) or .07; jewel(c + d * (r + .0215), d, Z_, .0105)
tally(); end()
