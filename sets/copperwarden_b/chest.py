"""Blender, called by make.py -- chest: the Copper Warden's own chest: a smith's leather jerkin buttoned across in two rows, a work shirt with its sleeves rolled up over a pale undershirt, an indigo
neckerchief, a belt with loops for punches, a hammer, tongs and a copper mug. The hanging apron and shirt tails keep the shape and weights of copperwarden_soft, only their uv is new."""
from kit3 import *  # noqa
import kit3 as K3, shutil


def build_chest(ME):
    p = S.p; OLD = os.path.join(ME, "..", "copperwarden_soft", "work"); K = .95
    # ---- the moving cloth: same points, same bones, a new picture
    z = dict(np.load(os.path.join(OLD, "chest_soft.npz"), allow_pickle=True)); n = int(z["count"])
    for i in range(n):
        P = z["P%d" % i].astype(float); a, b = P.shape[:2]; down = np.concatenate([np.zeros((1, b)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]); across = np.concatenate([np.zeros((a, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); r = p.M2 if i == 0 else p.TORSO; k = K if i == 0 else .68
        U = r[0] + (r[2] - r[0]) * (.03 + .94 * np.linspace(0, 1, b)[None].repeat(a, 0)) if i == 0 else (r[0] + r[2]) / 2 + .10 * (1 if i % 2 else -1) + (across - across[:, -1:] / 2) * k
        z["U%d" % i] = np.stack([np.clip(U, r[0] + .003, r[2] - .003), np.clip(r[3] - .006 - down * k, r[1] + .003, None)], -1).astype(z["U%d" % i].dtype).reshape(z["U%d" % i].shape)
    np.savez(os.path.join(ME, "work", "chest_soft.npz"), **z); shutil.copy(os.path.join(OLD, "chest_chains.json"), os.path.join(ME, "work"))
    def tile(P, r, k=K, v0=0.0):
        """uv in true measure: metres along rows and columns, turned back at the place's edges"""
        a, b = P.shape[:2]; x = np.concatenate([np.zeros((a, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); x = np.broadcast_to(x[a // 2], (a, b)); y = np.concatenate([np.zeros((1, b)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]) + v0; w, h = r[2] - r[0], r[3] - r[1]; t = lambda q: 1 - np.abs(np.mod(q, 2) - 1); return np.stack([.02 + .96 * t(x * k / w), .98 - .96 * t(y * k / h)], -1)
    # ---- the shirt under the belt, rigid, behind the moving tails
    for m, hf in ((0, .80), (1.57, .84), (-1.57, .84), (np.pi, .84)):
        T = np.broadcast_to(m + hf * np.linspace(-1, 1, 17), (6, 17)); P = skin(T, np.linspace(1.075, .905, 6), .002); slab(P, .004, p.TORSO, "panel", tile(P, p.TORSO, .68), nr(T))
    # ---- the jerkin: closed across the breast, open at the neck
    A0, A1, C_, R_ = -.36, TAU + .26, 91, 24; a = np.linspace(A0, A1, C_); ang = (a + np.pi) % TAU - np.pi; top = 1.500 - .150 * np.exp(-(np.abs(ang) / .40) ** 2.6); lap = .0085 * sm(a, TAU - .52, TAU - .30); k = np.linspace(0, 1, R_)[:, None]; ZZ = top[None] + (1.052 - top[None]) * k; T = np.broadcast_to(ang, (R_, C_)); zg = np.linspace(1.505, 1.045, 30); Q = skin(np.broadcast_to(ang, (30, C_)), zg, .0215, False); P = np.stack([np.stack([np.interp(-ZZ[:, j], -zg, Q[:, j, i]) for j in range(C_)], 1) for i in range(3)], -1); n_ = nr(T); w = .0030 * np.sin(ang * 6 + 3 * k) * np.sin(np.pi * k) + .0045 * np.exp(-((k - .93) / .09) ** 2) * np.sin(ang * 15) ; P = P + n_ * (lap[None] + w)[..., None]
    slab(P, .0050, p.M1, "waistcoat", tile(P, p.M1), n_); tube(P[0] - n_[0] * .0015, .0042, p.S3, "hem", 7, 7); tube(P[:, -1] - n_[:, -1] * .001, .0034, p.S3, "hem", 6, 7)
    # its shoulders: leather from the upper edge over the shoulders to the neck, open in front
    from mathutils.bvhtree import BVHTree
    mw = S.shirt.matrix_world; BT = BVHTree.FromPolygons([mw @ v.co for v in S.shirt.data.vertices], [tuple(q.vertices) for q in S.shirt.data.polygons]); J_ = np.flatnonzero((a > .56) & (a < TAU - .56)); YA = ang[J_]; IN = np.concatenate([skin(np.array([[y]]), np.array([1.545]), .010, False)[0] for y in YA]); IN[:, 2] = 1.532 + .014 * sm(np.abs(YA), .9, 2.4); YK = np.linspace(0, 1, 11)
    G = np.stack([P[0, J_] + (IN - P[0, J_]) * y + Z_ * .010 * math.sin(math.pi * y) for y in YK])
    for i in range(1, 11):
        for j in range(len(J_)):
            h = BT.ray_cast(Vector((G[i, j, 0], G[i, j, 1], 1.70)), Vector((0, 0, -1)), .4)
            if h[0] and h[0].z < 1.60: G[i, j, 2] = max(G[i, j, 2], h[0].z + .0065)
    for _ in range(3): G[1:-1, 1:-1] = .5 * G[1:-1, 1:-1] + .125 * (G[2:, 1:-1] + G[:-2, 1:-1] + G[1:-1, 2:] + G[1:-1, :-2])
    YN = unit(np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))); YN *= np.where(YN[..., 2:] < 0, -1, 1); slab(G, .0048, p.M1, "yoke", tile(G, p.M1, v0=.3), YN); tube(G[-1], .0036, p.S3, "hem", 6, 7); [tube(G[:, j] + YN[:, j] * .0004, .0036, p.S3, "hem", 6, 7) for j in (0, -1)]
    def f(ang_, z_, lift=0.0):                                         # a point on the jerkin
        e = np.abs((ang - ang_ + np.pi) % TAU - np.pi); h = C_ // 2; j = h + int(e[h:].argmin()) if e[h:].min() < .05 else int(e.argmin()); col = P[:, j]; q = np.array([np.interp(-z_, -col[:, 2], col[:, i]) for i in range(3)]); m = nr(np.array(float(ang_))); return q + m * lift, m
    for z_ in (1.335, 1.265, 1.195, 1.130):                             # two rows of copper buttons
        for x in (-.235, .165): q, m = f(x, z_, .0010); lathe([(.0118, -.002), (.0122, .0018), (.0104, .0044), (.0082, .0036), (.0058, .0050), (0, .0058)], p.S1, q, m, 16, "button")
    # darts and seams: a cord of leather with stitches along each
    def seamline(pts, r=.0021): q = np.array([x for x, _ in pts]); m = np.array([y for _, y in pts]); tube(q, r, p.S3, "seam", 5, 9); return q, m
    for x in (.62, -.74, 1.55, -1.55): seamline([f(x, y, .0006) for y in np.linspace(1.330 if abs(x) < 1 else 1.30, 1.075, 18)])
    seamline([f(np.pi - .001, y, .0006) for y in np.linspace(1.485, 1.075, 24)])
    # a pocket on the breast with chisels in it
    PK = np.array([[f(x, y - .006 * (1 - ((x - .60) / .21) ** 2) * (i / 6), .0060 + .006 * math.sin(math.pi * min(i / 6 * .9 + .1, 1)))[0] for x in np.linspace(.39, .81, 11)] for i, y in enumerate(np.linspace(1.330, 1.225, 7))]); nn = np.broadcast_to(nr(np.linspace(.39, .81, 11)), PK.shape); slab(PK, .0040, p.M1, "pocket", tile(PK, p.M1, v0=.2), nn); tube(PK[0], .0030, p.S3, "hem", 6, 7); [stud(PK[i, j], nn[i, j], .0046, p.S1, 9) for i, j in ((1, 0), (1, 10), (5, 1), (5, 9))]
    for x, h, r in ((.50, .062, .0062), (.60, .078, .0070), (.70, .050, .0056)): q, m = f(x, 1.318, .0080); u = unit(Z_ + np.array([(x - .6) * .5, 0, 0])); lathe([(r * .62, -.030), (r * .70, 0), (r * 1.0, h * .30), (r * 1.08, h * .75), (r * .8, h * .95), (0, h)], p.S5, q, u, 10, "chisel"); lathe([(r * .78, -.002), (r * .84, .004), (r * .78, .010)], p.S1, q, u, 10, "chisel")
    # the jerkin's short cut-off sleeves, bound at the edge
    for sd in (1, -1):
        x = np.linspace(-np.pi, np.pi, 41); T_ = np.linspace(-.045, .042, 8); G = np.array([[on_sh(sd, t_ + .010 * math.cos(y) * (i / 7), y, np.interp(t_, [-.045, -.02, .0, .042], [.080, .0960, .1000, .1025]) + .0012 * math.sin(y * 5 + i)) for y in x] for i, t_ in enumerate(T_)]); N_ = np.array([[out_sh(sd, y) for y in x]] * 8); slab(G, .0045, p.M1, "sleeve", tile(G, p.M1), N_); tube(G[-1] - N_[-1] * .001, .0036, p.S3, "sleeve", 6, 7); tube(G[-3] + N_[-3] * .0006, .0016, p.S3, "sleeve", 5, 9)
        # the sleeve of the work shirt, rolled up above the elbow
        x = np.linspace(-np.pi, np.pi, 37); T_ = np.linspace(.000, .262, 14); q = np.linspace(0, 1, 14); G = np.array([[on_sh(sd, t_, y, np.interp(t_, [0, .1, .262], [.093, .094, .081]) + .0028 * math.sin(t_ * 95 + 1.7 * math.sin(y + 1)) * math.sin(math.pi * min(t_ / .262, 1)) ** .5) for y in x] for t_ in T_]); slab(G, .004, p.TORSO, "sleeve", tile(G, p.TORSO, .68), np.array([[out_sh(sd, y) for y in x]] * 14)); D1 = np.array(d1) * [sd, 1, 1]
        for t_, r_, h_ in ((.236, .0840, .0150), (.262, .0860, .0165), (.284, .0825, .0125)): C = np.array([on_sh(sd, t_ + .003 * math.sin(2 * y + t_ * 40), y, r_ + .0012 * math.sin(3 * y + t_ * 90)) for y in x]); loft(C, np.broadcast_to(D1, C.shape), np.array([out_sh(sd, y) for y in x]), h_, .0070, p.TORSO, "cuff", 2.4, 10)
        q = np.array([on_sh(sd, t_, .75, .0960) for t_ in np.linspace(.196, .292, 9)]); band(q, np.broadcast_to(out_sh(sd, .75), q.shape), .0090, p.TORSO, "sleeve", thick=.003); stud(q[1], out_sh(sd, .75), .0062, p.S1, 10)
    # ---- the neckerchief: a roll round the neck, a knot of copper, two ends
    x = np.linspace(-np.pi, np.pi, 49); C = np.concatenate([skin(np.array([[y]]), np.array([1.555]), .024, False)[0] for y in x]); C[:, 2] = 1.558 - .030 * np.exp(-(x / .8) ** 2) + .004 * np.sin(5 * x); Tn, N_ = unit(np.gradient(C, axis=0)), nr(x); loft(C, np.cross(Tn, N_), N_, .023 * (1 + .10 * np.sin(x * 6 + 1)), .0135 * (1 + .12 * np.cos(x * 9)), p.S2, "scarf", 3, 12); C2 = C + Z_ * -.020 + N_ * .006; loft(C2, np.cross(Tn, N_), N_, .014 * (1 + .12 * np.sin(x * 7 + 3)), .0095, p.S2, "scarf", 3, 10)
    b = C[24] - Z_ * .018 + N_[24] * .016
    for sg, L in ((1, .135), (-1, .112)):
        k = np.linspace(0, 1, 13); E_ = b - Z_ * (L * k)[:, None] + X_ * sg * (.006 + .030 * k)[:, None] - Y_ * (.004 + .012 * np.sin(k * 2.4))[:, None] * 1.0; t = unit(X_ * 1.0 + Z_ * .12 * sg); G = np.stack([E_ + t * (.008 + .030 * k ** .9 * (1 - .75 * np.clip((k - .72) / .28, 0, 1)))[:, None] * y - Y_ * (.0045 * np.cos(y * 5 + k * 3))[:, None] for y in np.linspace(-1, 1, 9)], 1); slab(G, .0025, p.S2, "scarf", None, np.broadcast_to(-Y_, G.shape))
    lathe([(.0125, -.010), (.0150, -.008), (.0158, 0), (.0150, .008), (.0125, .010)], p.S1, b - Z_ * .004 - Y_ * .004, Z_, 16, "scarf")
    # ---- the belt: a copper buckle, loops with punches, hammer, tongs, mug
    P2, n2 = belt(1.086, .0310, .0290, p.S3); at_ = lambda x: int(np.argmin(np.abs(np.linspace(-np.pi, np.pi, 81) - x))); i = 40; c, m = P2[i] + n2[i] * .0045, n2[i]; w, h = .034, .036; q = np.array([(-w, -h), (-w, h), (w, h), (w, -h), (-w, -h), (-w, 0)]); q = np.concatenate([np.linspace(q[j], q[j + 1], 6)[:-1] for j in range(5)]); tube(np.array([c + X_ * u - m * 0 + Z_ * v for u, v in q]), .0048, p.S1, "buckle", 7, 9); tube(np.array([c - X_ * w, c + m * .006, c + X_ * w * 1.08 + m * .002]), .0032, p.S1, "buckle", 6, 9); T_ = np.array([P2[i + j] + n2[i + j] * (.0065 + .0016 * (j > 6)) for j in range(1, 10)]); band(T_, n2[i + 1:i + 10], .0235, p.S3, "strap", thick=.0035)
    for x in (.40, .50, .60, .70, .80):                                 # loops for punches at the left
        j = np.interp(x, np.linspace(-np.pi, np.pi, 81), np.arange(81)); q = np.array([np.interp(j, np.arange(81), P2[:, u]) for u in range(3)]); m = nr(np.array(x)); s = np.cross(Z_, m); e = np.linspace(0, np.pi, 9); band(q + m * (.0030 + .0105 * np.sin(e))[:, None] + s * (.0125 * np.cos(e))[:, None], unit(m * np.sin(e)[:, None] + s * np.cos(e)[:, None] * .8 + m * .15), .0115, p.S3, "loop", thick=.0028); r = .0052 + .0012 * math.sin(x * 31); o = q + m * .0075; h = .030 + .012 * math.sin(x * 23); lathe([(0, -.052), (r * .5, -.050), (r * .75, -.030), (r, -.010), (r, h * .5), (r * 1.25, h * .7), (r * 1.3, h), (0, h * 1.06)], p.S4 if int(x * 10) % 2 else p.S5, o, unit(Z_ + s * .05 * math.sin(x * 50)), 10, "punch")
    j = at_(-.98); b, m = P2[j] + n2[j] * .020, n2[j]; s = np.cross(Z_, m); ring(P2[j] + n2[j] * .012 - Z_ * .012, unit(Z_ + m * .1), .021, .0042, p.S3); top_ = b + Z_ * .040; dn = unit(-Z_ + m * .10); lathe([(.0085, 0), (.0100, .02), (.0086, .09), (.0098, .20), (.0120, .235), (.0095, .245), (0, .248)], p.S5, top_, dn, 12, "hammer")
    H_ = np.linspace(-1, 1, 9); loft(top_ + Z_ * .004 + s * (.046 * H_)[:, None], Z_, m, .0165 * np.interp(H_, [-1, -.86, -.5, 0, .4, 1], [1.12, 1.15, .86, .98, .86, .55]), .0150 * np.interp(H_, [-1, -.86, -.5, 0, .4, 1], [1.12, 1.15, .86, .98, .80, .22]), p.S4, "hammer", 6, 14, .6); lathe([(.0125, -.002), (.0125, .003), (0, .006)], p.S1, top_ + Z_ * .020, Z_, 10, "hammer")
    j = at_(-1.95); b, m = P2[j] + n2[j] * .024, n2[j]; s = np.cross(Z_, m); ring(P2[j] + n2[j] * .014 - Z_ * .004, unit(Z_ + m * .1), .024, .0042, p.S3)      # tongs
    for sg in (1, -1): k = np.linspace(0, 1, 16)[:, None]; tube(b + Z_ * (.075 - .300 * k) + s * sg * (.013 * np.cos(k * 3.6) + .004) + m * (.004 * sg + .010 * k), np.interp(np.arange(16), [0, 3, 15], [.0062, .0050, .0042]), p.S4, "tongs", 7, 9)
    lathe([(.0095, -.006), (.0095, .006), (.006, .009), (0, .009)], p.S1, b - Z_ * .055 + m * .006, m, 10, "tongs")
    j = at_(1.35); b, m = P2[j] + n2[j] * .040 - Z_ * .078, n2[j]; s = np.cross(Z_, m); lathe([(0, -.036), (.024, -.036), (.0275, -.032), (.0285, 0), (.0290, .028), (.0310, .036), (.0295, .0375), (.0270, .034), (.0255, -.028), (0, -.030)], p.S1, b, unit(Z_ + s * .10), 24, "mug"); q = np.linspace(-1.25, 1.25, 11); tube(np.array([b + m * (.026 + .024 * math.cos(y)) + Z_ * (.024 * math.sin(y)) for y in q]), .0040, p.S1, "mug", 7, 9); tube(np.array([P2[j] + n2[j] * .006 + Z_ * .010, P2[j] + n2[j] * .050 - Z_ * .012, b + m * .049 + Z_ * .010, b + m * .040 - Z_ * .014 + s * .003]), .0026, p.S3, "strap", 6, 9)
    j = at_(2.15); b, m = P2[j] - Z_ * .080 + n2[j] * .026, n2[j]; s = np.cross(Z_, m); q = np.linspace(-1, 1, 11); w_ = np.interp(q, [-1, -.8, 0, .7, 1], [.72, .92, 1.0, .92, .86]); loft(b + Z_ * (.054 * q)[:, None], s, m, .046 * w_, .026 * w_, p.M1, "bag", 3, 16, .6); FL = np.array([[b + Z_ * (.060 - .058 * y) + m * (.030 - .012 * (1 - min(y * 3, 1)) + .002 * math.sin(3 * y)) + s * (.047 * x * (1 - .25 * y ** 3)) - m * (.010 * x ** 4) for x in np.linspace(-1, 1, 11)] for y in np.linspace(0, 1, 7)]); slab(FL, .004, p.M1, "bag", tile(FL, p.M1), np.broadcast_to(m, FL.shape)); tube(np.concatenate([FL[:, 0], FL[-1], FL[::-1, -1]]), .0026, p.S3, "bag", 5, 8); stud(FL[-2, 5] + m * .001, m, .0070, p.S1, 10)
    # the strap that draws the jerkin in behind
    x = np.linspace(-.62, .62, 21); G = np.array([f(np.pi + y - (TAU if np.pi + y > np.pi else 0), 1.165 + .006 * math.cos(y * 3), .0040)[0] for y in x]); n3 = nr(np.pi + x); band(G, n3, .0115, p.S3, "strap", thick=.0032); c = G[10] + n3[10] * .004; ring(c, n3[10], .0170, .0030, p.S1, .0135); tube(np.stack([c - X_ * .017, c + n3[10] * .004, c + X_ * .017]), .0022, p.S1, "buckle", 5, 9); [stud(G[i] + n3[i] * .001, n3[i], .0050, p.S1, 9) for i in (1, 19)]
    # the pocket on the apron, where it was, with rivets at its corners
    T = np.linspace(-.27, .27, 13); zz = np.linspace(.965, .835, 8); q = np.broadcast_to(T, (8, 13)); PK = skin(q, zz, .030) + nr(q) * (.010 + .046 * (1.070 - zz[:, None]) / .5 + .014 * np.sin(np.pi * np.linspace(.15, 1, 8))[:, None] * np.cos(np.linspace(-1.4, 1.4, 13))[None])[..., None]; slab(PK, .005, p.M1, "pocket", tile(PK, p.M1, v0=.1), nr(q)); tube(PK[0], .0038, p.S3, "hem", 5, 6); [stud(PK[i, j], nr(np.array(T[j])), .0052, p.S1, 9) for i in (1, 6) for j in (0, 12)]
    def shots(mat):
        q = np.load(os.path.join(ME, "work", "chest_soft.npz"), allow_pickle=True)
        for i in range(int(q["count"])):
            P, U = q["P%d" % i], q["U%d" % i].reshape(-1, 2); a, b = P.shape[:2]; F_ = [[r * b + c, r * b + c + 1, (r + 1) * b + c + 1, (r + 1) * b + c] for r in range(a - 1) for c in range(b - 1)]; me = bpy.data.meshes.new("s"); me.from_pydata(P.reshape(-1, 3).tolist(), [], F_); l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.array([U[x] for k in F_ for x in k], np.float32).ravel()); me.materials.append(mat); [setattr(x, "use_smooth", True) for x in me.polygons]; bpy.context.collection.objects.link(bpy.data.objects.new("s", me))
    K3.BEFORE_SHOTS = shots; end()
