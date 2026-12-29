"""Blender (headless): the Dusk Swallow. A duellist in black lacquer: folded wings over the breast, a swallow's mask with its two long tail feathers, a wing on each shoulder.
make.py -- helm|chest|chest_fem|hands|legs|feet|rapier. -> glb/, work/ (chest_fem: the same chest, cut for the female body, into fem/)      (concept: feminine_designs/f1_dusk_swallow.py)"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest")]
import lean, layout
from shapes import *  # noqa
import soft
which = sys.argv[-1]; FEM = which == "chest_fem"; which = "chest" if FEM else which; begin(os.path.join(ME, "fem") if FEM else ME, which); S.p = p = NS(**layout.of(which)); V4 = [("front", (0, -1, .02)), ("tq", (.85, -1, .12)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .30))]


def helm():
    skull(lambda a: 1.606 + np.where(np.cos(a) > 0, .010, .022) * np.cos(a) ** 2, .0035, p.M1, rows=24, cols=65, rim=.0032)                      # a whole shell: no light between the parts
    a = L01(-pi, pi, 45); k = L01(0, 1, 19)[:, None]; SH = body_kit.SH; zl = 1.540; lo = [float(ip(zl, SH[:, 0], SH[:, j])) for j in (1, 2, 3)]; folds_ = .0028 * np.sin(k * 21) * np.sin(k * pi); rx, ry, cy = (ip(k, [0, .30, .80, 1], q) for q in ([.098, lo[0] + .008, lo[0] + .007, lo[0] - .006], [.128, lo[1] + .010, lo[1] + .007, lo[1] - .006], [-.002, lo[2] * .6, lo[2], lo[2]])); rx, ry = rx + folds_, ry + folds_; P = np.stack([rx * np.sin(a), cy - ry * np.cos(a), 1.655 - (1.655 - zl) * k + 0 * a], -1); face(P, sq(19, 45, p.S4), np.broadcast_to(nr(a), P.shape), "neck")
    def on(a, z, o, place, thick=.0045, rim=.0026, keel=0., rimof=None, low=False):
        P = head(a, z, o, keel); n = hn(P); slab(P, thick, place, "plate", None, n); tube((P[-1] if low else hoop(P)) + (n[-1] if low else 0) * .0004 if low else hoop(P) + np.concatenate([n[0], n[1:, -1], n[-1, ::-1][1:], n[::-1, 0][1:]]) * .0004, rim, rimof or p.S1, "rim", 6, 8); return P
    x = L01(-1, 1, 41)[None]; k = L01(0, 1, 13)[:, None]
    # ---- the swallow's red throat: three short dark feathers under the beak, the middle one on top
    for i, (a0, a1, z0, z1, w, o) in enumerate(((.33, .37, 1.738, 1.672, .0290, .0005), (0, 0, 1.730, 1.648, .0300, .0045))):
        for sd in ((1, -1) if a0 else (1,)): C, N_ = along_head([sd * a0, sd * (a0 + a1) / 2, sd * a1], [z0, (z0 + z1) / 2, z1], [.0085 + o, .0125 + o, .0105 + o], 15); quill(C, N_, w, p.M1, ([0, .2, .5, .8, 1], [.90, 1, .96, .56, 0.]), thick=.0050, cup=4.)
    # ---- the dark mask over it, its lower edge a line from the beak to a point at the temple
    up, dn = 1.862 + .004 * np.abs(x) ** 2, 1.722 + .136 * np.abs(x) ** 1.9; on(x * 1.42, up - (up - dn) * k, .0125 + .004 * np.sin(k * pi) ** 2, p.M1, keel=.006, rim=.0030)
    # ---- the beak: short, broad at its root and sharp, a little hooked; a thin copper line where it opens
    s = L01(0, 1, 17); q = L01(-1, 1, 17); W = .0350 * (1 - s) ** .80 * (1 - .10 * np.sin(s * pi)) + .0004; top = 1.772 - .030 * s ** 1.5 - .012 * s ** 6; mid = 1.733 - .004 * s - .014 * s ** 5; y = -.132 - .092 * s
    def half(sg, hi, place):
        b = q * pi / 2; si, co = np.sign(b) * np.abs(np.sin(b)) ** .9, np.abs(np.cos(b)) ** .85; H = (hi - mid)[:, None] * (.62 * co + .38 * np.clip(1 - np.abs(q) * 1.6, 0, 1) ** 1.2) / 1.; P = np.stack([W[:, None] * si, np.broadcast_to(y[:, None], (17, 17)), mid[:, None] + H], -1); face(P, np.stack(put(place, *np.broadcast_arrays((.5 + .47 * q)[None], (.98 - .96 * s)[:, None])), -1), np.stack([si * W[:, None], 0 * H - .001, H], -1) + 1e-6, "beak"); return P
    A_ = half(1, top, p.BEAK); B_ = half(-1, mid - .024 * (1 - s) ** .7 - .0004, p.BEAK)
    for j in (0, -1): tube(np.concatenate([A_[:, j]]), .0021 * ip(s, [0, .8, 1], [1, .8, .3]), p.S1, "lip", 6, 8)
    for sd in (1, -1): c = np.array([sd * .0135, -.1500, 1.7700]); lathe([(.0042, -.002), (.0040, .0010), (.0022, .0002), (0, -.0010)], p.S2, c, (sd * .7, -.35, .8), 10)
    # ---- the eyes: long amber slits in a sunk frame, under one heavy brow line each
    for sd in (1, -1):
        t = L01(0, 1, 17); xx = .24 + .60 * t; z = 1.7770 + .031 * t; at_ = lambda e, o: head(sd * xx, z + e * .0074 * np.sin(pi * np.clip(t, .02, .98) ** .8) ** .75, .0210 + o); E_ = np.stack([at_(e, .0020 * (1 - e * e)) for e in (1, .5, 0, -.5, -1)]); face(E_, sq(5, 17, p.S5), hn(E_), "eye"); tube(at_(-1.22, .0008), .0030 * ip(t, [0, .2, .8, 1], [.6, 1, 1, .5]), p.S1, "lid", 6, 8)
        C, N_ = along_head([sd * .07, sd * .40, sd * .84, sd * 1.34], [1.768, 1.799, 1.828, 1.846], [.0225, .0225, .0205, .0190], 19); quill(C, N_, .0125, p.M2, ([0, .14, .45, .8, 1], [.10, .75, 1, .66, 0.]), thick=.0100, border=.0030, bead=.0014, crown=.0034, shaft=.0010)
    # ---- a folded wing on each side of the skull: three long feathers from the brow over the temple, their ends clear of the head; the first lies on the crown
    for sd in (1, -1):
        for i, (Aa, Zz, w, lift) in enumerate((([.16, .75, 1.40, 2.05, 2.55], [1.842, 1.846, 1.832, 1.812, 1.792], .0195, .020), ([.13, .72, 1.42, 2.10, 2.62], [1.856, 1.869, 1.864, 1.849, 1.834], .0205, .026), ([.10, .66, 1.45, 2.20, 2.72], [1.868, 1.888, 1.892, 1.884, 1.874], .0200, .032))):
            q = L01(0, 1, 25); C, N_ = along_head([sd * x for x in Aa], Zz, .0165 + .0024 * i + lift * q ** 3.2, 25); quill(C, N_, w, p.M2, ([0, .10, .34, .66, .87, 1], [.36, .66, 1, .90, .50, 0.]), thick=.0055, border=.0040)
    C, N_ = along_head([0, 0, 0], [1.808, 1.856, 1.893], [.0250, .0262, .0230], 13); quill(C, N_, .0150, p.COP, ([0, .3, .7, 1], [.02, .85, 1, .0]), thick=.006, border=.003)      # the copper blaze over the beak, where the wings begin
    # ---- the knot at the back and the two long tail feathers: they leave together, swing apart and hang
    for sd in (1, -1):
        C = spline([(sd * .014, .138, 1.812), (sd * .040, .190, 1.828), (sd * .078, .262, 1.808), (sd * .118, .336, 1.742), (sd * .150, .392, 1.640), (sd * .168, .420, 1.520)], 31); T = unit(np.gradient(C, axis=0)); n = unit(np.cross(T, unit(np.array([sd * 1., -.25, .10])))); n = n * np.sign((n * np.array([0, .5, 1.])).sum(-1, keepdims=True)); n = unit(n + X_ * sd * .75); quill(C, n, .0215, p.M2, ([0, .06, .22, .45, .75, .92, 1], [.42, .55, .95, 1, .70, .34, 0.]), thick=.0072, border=.0042, bead=.0022, crown=.0042, cup=6., shaft=.0026)
    lathe([(.030, -.016), (.030, .002), (.026, .010), (.014, .013), (0, .012)], p.COP, (0, .140, 1.812), (0, 1, .25), 22); lathe([(.0125, .006), (.0125, .013), (.007, .0175), (0, .0185)], p.M1, (0, .140, 1.812), (0, 1, .25), 14)
    # ---- a bird's head is no bucket: drawn in below the eyes and at the nape, a little narrower throughout; the tail feathers keep their swing
    def bird(q): q = np.array(q, float); x, y, z = q[:, 0], q[:, 1], q[:, 2]; k = np.clip((1.765 - z) / .150, 0, 1); k = k * k * (3 - 2 * k) * (z > 1.500); near = np.clip((.185 - y) / .04, 0, 1) * np.clip((z - 1.535) / .07, 0, 1); low = np.clip((1.700 - z) / .070, 0, 1); low = low * low * (3 - 2 * low); q[:, 0] = x * (1 - (.050 + .125 * k) * near * (1 - .75 * low * np.clip(y / .07, 0, 1))); q[:, 1] = y - np.where(y > 0, .16 * y * k * (1 - low), .055 * y * k * (y > -.15)) * near; return q
    kit_mesh.V[:] = [bird(q) for q in kit_mesh.V]
    
    def neck(c):
        if c.y > .175: return {"j017": 1.}                              # the tail feathers belong to the head down to their points
        u = float(sm(c.z, 1.56, 1.665)); low = float(sm(c.z, 1.55, 1.48)); return {j: v for j, v in {"j017": u, "j016": (1 - u) * (1 - low), "j015": (1 - u) * low}.items() if v > 0}
    end(views=V4, target=(0, .06, 1.75), dist=2.9, weight=neck)


import shapes


def like_trousers():
    """the skirt goes with the bones as the cloth under it does (hipweights.py), a little smoothed; firm at the belt"""
    H = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "work", "hipweights.npz")); P, W, names = H["P"], H["W"], [str(x) for x in H["names"]]
    def f(c):
        d = ((P - np.array([c.x, c.y * .92, min(c.z, 1.035)])) ** 2 * [1, 1, 1.5]).sum(1); k = np.exp(-(d - d.min()) / (2 * .016 ** 2)); w = (W * k[:, None]).sum(0) / k.sum(); b = float(sm(c.z, 1.045, 1.078)); w = w * (1 - b); o = {n: float(x) for n, x in zip(names, w) if x > .004}; o["j001"] = o.get("j001", 0) + b; g = .65 * float(sm(c.z, .985, .900)) * float(ip(c.y, [.04, .13], [1, .3])); l = float(sm(c.x, -.045, .045)); o = {n: x * (1 - g) for n, x in o.items()}; o["j002"] = o.get("j002", 0) + g * l; o["j006"] = o.get("j006", 0) + g * (1 - l); t = sum(o.values()); return {n: x / t for n, x in o.items()}
    return f


def bare_hips():
    """the hips without armour, for view.py's distances of the hanging hand -> work/bare.npz"""
    th = np.linspace(-pi, pi, 73)[None]; z = np.linspace(1.12, .90, 23)[:, None]; P = at_body(th, z, 0.).reshape(-1, 3); T = np.array([t for r in range(22) for c in range(72) for i in [r * 73 + c] for t in ((i, i + 1, i + 74), (i, i + 74, i + 73))]); a, b, c = (P[T[80, k]] for k in range(3)); T = T if np.cross(b - a, c - a) @ (a * [1, 1, 0]) > 0 else T[:, ::-1]
    np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)), "work", "bare.npz"), all=shapes.cut(P.copy(), False), fem=shapes.cut(P.copy(), True), tri=T)


def chest():
    if not FEM: bare_hips()
    own_weights(); hip = like_trousers()
    # ---- the cuirass: one calm shell of lacquer all round the waist, open at nothing; breast and back plate over its upper edge
    th = L01(-pi, pi, 73)[None]; z = L01(1.345, 1.070, 17)[:, None]; P = at_body(th, z, .0075); slab(P, .004, p.M1, "corset", None, np.broadcast_to(nr(th), P.shape))
    x = L01(-1, 1, 41)[None]; k = L01(0, 1, 23)[:, None]; hw = ip(k, [0, .16, .40, .62, 1], [.98, 1.14, 1.24, 1.06, .52]); shell_(x * hw, 1.470 - .400 * k + .012 * x ** 2 * (1 - k) + .050 * np.abs(x) ** 3 * k, ip(k, [0, .90, 1], [.0110, .0105, .0020]), p.M1)
    hw = ip(k, [0, .16, .40, .62, 1], [.98, 1.10, 1.18, 1.02, .56]); shell_(pi + x * hw, 1.482 - .402 * k + .045 * np.abs(x) ** 3 * k, ip(k, [0, .90, 1], [.0110, .0105, .0020]), p.M1)
    # ---- a folded wing on each side of the breast: long feathers that begin at the shoulder and run together at the waist, short broad ones over their roots
    def wing(mid, sd, da, zt, zb, off):
        a = lambda x: mid + sd * x
        for i in range(3): u = i / 2; z0, z1 = zt - .012 * u, zb + (0, .040, .080)[i]; C, N_ = along_body([a(.215 + da * u), a(.220 + da * u), a(.215 + da * .97 * u), a(.175 + da * .92 * u), a(.115 + da * .84 * u)], [z0 + (z1 - z0) * q for q in (0, .28, .55, .78, 1)], off, 23); quill(C, N_, .0245, p.M2, ([0, .12, .36, .62, .84, .95, 1], [.80, .94, 1, .80, .48, .22, 0.]), thick=.0050, crown=.0024)
        for i in range(0 if sd > 0 else 1, 3): x = .425 * i; C, N_ = along_body([a(x), a(x * 1.04), a(x * 1.06)], [zt + .022 - .004 * i, zt - .034 + .002 * i, zt - .100 + .010 * i], [off - .0060 + .0004 * (2 - i), off + .0080 + .0030 * (2 - i), off + .0100 + .0040 * (2 - i), off + .0098 + .0040 * (2 - i), off + .0092 + .0040 * (2 - i)], 17); quill(C, N_, .0370, p.M2, ([0, .15, .45, .72, .90, 1], [.88, .96, 1, .82, .46, 0.]), thick=.0050, border=.0042, crown=.0026)
    for sd in (1, -1): wing(0., sd, .82, 1.428, 1.200, .0135); wing(pi, sd, .78, 1.436, 1.200, .0135)
    # ---- the spine between the wings: a slim blade in front with five studs, a broader one behind
    C, N_ = along_body([0, 0, 0, 0], [1.380, 1.31, 1.235, 1.160], [.0270, .0285, .0275, .0225], 21); quill(C, N_, .0150, p.M1, ([0, .10, .5, .85, 1], [.80, 1, .82, .52, 0.]), thick=.0060, border=.0032, shaft=0.); [bolt(C[i] + N_[i] * .0022, N_[i], .0042, p.S1, 12) for i in (5, 9, 13)]
    C, N_ = along_body([pi, pi, pi, pi], [1.385, 1.31, 1.235, 1.155], [.0250, .0280, .0270, .0215], 21); quill(C, N_, .0185, p.M1, ([0, .10, .5, .85, 1], [.80, 1, .82, .52, 0.]), thick=.0060, border=.0032, shaft=.0030)
    # ---- the collar: high, close, a little open to the front, on a calm yoke
    th = L01(-pi, pi, 65)[None]; k = L01(0, 1, 9)[:, None]; P = at_body(th, 1.572 + .008 * np.cos(th) * -1 - .070 * k, .0125 + .006 * (1 - k) ** 2); n = np.broadcast_to(nr(th), P.shape); slab(P, .0050, p.M1, "collar", None, n); tube(P[0], .0042, p.S1, "rim", 8, 8); tube(P[-1] + n[-1] * .001, .0030, p.S1, "rim", 6, 8)
    k = L01(0, 1, 9)[:, None]; P = at_body(th, 1.508 - (.052 + .010 * np.cos(2 * th)) * k, ip(k, [0, .5, 1], [.0135, .0195, .0235])); slab(P, .0050, p.M1, "yoke", None, n); tube(P[-1] + n[-1] * .0006, .0030, p.S1, "rim", 6, 8)
    C, N_ = along_body([pi, pi, pi], [1.560, 1.515, 1.440], [.0175, .0230, .0345], 13); quill(C, N_, .0205, p.M2, ([0, .2, .55, .85, 1], [.70, .92, 1, .56, 0.]), thick=.0050)      # closes the collar behind
    # ---- the belt and its clasp: a small swallow in flight with a pearl
    P, n = belt(1.082, .0165 + .0075 * np.cos(np.linspace(-pi, pi, 81)) ** 2, .0205, p.S3); [tube(P + Z_ * .0195 * e + n * .0012, .0026, p.S1, "edge", 6, 8) for e in (1, -1)]
    c = on_body(0, 1.082, .0285)
    for sd in (1, -1):
        quill(spline([c + X_ * sd * .004, c + X_ * sd * .030 + Z_ * .011 - Y_ * .003, c + X_ * sd * .062 + Z_ * .002 + Y_ * .001, c + X_ * sd * .086 - Z_ * .016 + Y_ * .010], 13), -Y_ + X_ * sd * .25, .0125, p.COP, BLADE_, thick=.0060, border=.0026); quill(spline([c - Z_ * .004 + X_ * sd * .003, c - Z_ * .026 + X_ * sd * .010 - Y_ * .002, c - Z_ * .054 + X_ * sd * .024], 9), -Y_, .0075, p.COP, BLADE_, thick=.0050, border=.0020)
    lathe([(.0150, -.004), (.0150, .003), (.0115, .0055), (.0100, .0035)], p.COP, c - Y_ * .003, -Y_, 20); pearl(c - Y_ * .0065, .0095, p.PEARL, 14)
    # ---- the skirt of feathers: a short row under a long one, all the way round; longest in front, so that it is whole without the coat
    with rides(hip):
        for i in range(12): a = (i + .5) * TAU / 12; bk = float(sm(-math.cos(a), -.05, .45)); C, N_ = along_body([a, a, a], [1.068, 1.008 + .010 * bk, .952 + .022 * bk], [.0045 - .0015 * bk, .0075 - .0030 * bk, .0090 - .0035 * bk], 11); quill(C, N_, .0440, p.M2, ([0, .2, .55, .85, 1], [.86, .96, 1, .56, 0.]), thick=.0045, cup=2.2)
        for i in range(12):
            a = i * TAU / 12; f = math.cos(a); bk = float(sm(-f, -.05, .45)); L = .140 + .060 * max(f, 0) ** 2 - .012 * bk; sd_ = (1 - .45 * math.sin(a) ** 2) * (1 - bk) + .52 * bk;      # behind they lie close and short under the tail
            C, N_ = along_body([a, a, a], [1.068, 1.074 - L * .5, 1.074 - L], [.0110 + .0010 * bk, max(.0200 * sd_, .0155 * bk), max(.0290 * sd_, .0165 * bk)], 13); quill(C, N_, .0400, p.M2, ([0, .2, .5, .8, 1], [.84, .96, 1, .62, 0.]), thick=.0050, border=.0044, cup=2.4)
    # ---- the shoulders: three close lames, the upper one ends in a feather's point
    for sd in (1, -1): lames(sd, ((.108, .176, .083, .092, 1.35), (.042, .128, .091, .102, 1.45), (-.070, .072, .062, .111, 1.55)), p.M1, rim=.0030)
    # ---- a folded wing behind each shoulder: a copper arm, five feathers in steps, short ones over their roots. It rides on the back, not on the arm
    with rides(CHEST_):
        for sd in (1, -1):
            m = np.array([sd, 1, 1]); R0, R1 = np.array([.172, .120, 1.532]), np.array([.182, .172, 1.410]); D0, D1_ = unit(np.array([.70, .68, .22])), unit(np.array([.22, .38, -.90])); n = unit(np.array([.62, -.72, .24]))
            for i in range(5):
                u = i / 4; d = unit(D0 * (1 - u) + D1_ * u); r = R0 * (1 - u) + R1 * u - n * .0052 * i; L = (.335, .315, .280, .235, .190)[i]; e = unit(n - d * n.dot(d)); C = r + d * (L * L01(0, 1, 21))[:, None] + e * (.030 * np.sin(L01(0, 1, 21) * pi * .8) * L / .3)[:, None] - Z_ * (.050 * L / .3 * L01(0, 1, 21) ** 2)[:, None]; quill(C * m, e * m, .0260, p.M2, ([0, .10, .34, .66, .86, .95, 1], [.60, .85, 1, .92, .60, .28, 0.]), back=p.M2, thick=.0060, border=.0040, bead=.0020, crown=.0040)
            for i in range(4):
                u = (i + .3) / 3.6; d = unit(D0 * (1 - u) + D1_ * u); r = R0 * (1 - u) + R1 * u + n * (.0085 - .0042 * i) - d * .010; L = (.150, .140, .125, .108)[i]; e = unit(n - d * n.dot(d)); C = r + d * (L * L01(0, 1, 13))[:, None] + e * (.014 * np.sin(L01(0, 1, 13) * pi * .8))[:, None]; quill(C * m, e * m, .0230, p.M2, ([0, .2, .5, .8, 1], [.70, 1, .96, .60, 0.]), back=p.M2, thick=.0055)
            C = spline([R1 + n * .010 - D0 * .012, (R0 + R1) / 2 + n * .017 - D0 * .030, R0 + n * .016 - D0 * .018 + Z_ * .004, R0 + D0 * .075 + n * .012 + Z_ * .016, R0 + D0 * .170 + n * .006 + Z_ * .010], 25); tube(C * m, .0085 * ip(L01(0, 1, 25), [0, .15, .5, .8, 1], [.6, 1, 1, .7, .15]), p.COP, "arm", 9, 6); lathe([(.0185, -.010), (.0185, .003), (.0135, .009), (0, .0105)], p.COP, ((R0 + R1) / 2 + n * .017 - D0 * .030) * m, n * m, 18)
    q = S.shirt.modifiers.new("lean", "DECIMATE"); q.ratio = .5; bpy.context.view_layer.objects.active = S.shirt; bpy.ops.object.modifier_apply(modifier="lean")
    tailor(FEM); soft.save(S.arm); lean.tally(); end(target=(0, .02, 1.25), dist=4.2)


def hands():
    ax = lambda t0, t1: arm_ax(t0, t1); f = on_limb(ax(.235, .010), S.OUT, S.SIDE, 0, 1.75)
    G = wrap(ax(.226, .020), S.OUT, S.SIDE, math.pi, 1.45, .0070, p.S3, 9, 21, belly=.002, rimr=.0024)
    U = L01(0, 1, 33)[None]; V = L01(0, 1, 13)[:, None]; P = f(U, V, .0105 + .003 * np.sin(V * pi)); n = unit(f(U, V, .02) - f(U, V, .01)); P[0] += np.array(S.UP) * (.016 * np.cos((U[0] - .5) * pi * 1.0) ** 2)[:, None]; slab(P, .0050, p.M1, "vambrace", None, n); tube(hoop(P), .0030, p.S1, "rim", 7, 8)
    for i, (u, v0, v1, w) in enumerate(((.29, .99, .72, .0185), (.71, .99, .72, .0185), (.50, .99, -.04, .0215))): C, N_ = along(f, [.5 + (u - .5) * .30, .5 + (u - .5) * .85, u], [v0, (v0 + v1 * (1 if i == 2 else -.45)) / 2 if i == 2 else .62, v1 if i == 2 else .20], [.0180 + .004 * (i == 2), .0185 + .004 * (i == 2), .0165 + .003 * (i == 2)], 19); quill(C, N_, w, p.M2, ([0, .12, .40, .68, .87, 1], [.50, .74, 1, .90, .50, 0.]), thick=.0055)
    hand_lames(3, p.M1, rim=.0026)
    end()


def legs():
    from trousers import trousers
    ax, zk, dirn = trousers(); F_, D_ = S.F, S.S; f = on_limb(thigh_ax(.82, .16), F_, D_, .30, 1.30)
    U = L01(0, 1, 27)[None]; V = L01(0, 1, 15)[:, None]; P = f(U, V, .0060 + .002 * np.sin(V * pi)); n = unit(f(U, V, .02) - f(U, V, .01)); P[0] += np.array(S.D) * (.030 * (1 - np.cos((U[0] - .5) * pi)))[:, None] * .6; slab(P, .0050, p.M1, "cuisse", None, n); tube(hoop(P), .0032, p.S1, "rim", 7, 8)
    for u, v0, v1, w, o in ((.14, .03, .62, .0270, 0), (.88, .03, .62, .0270, 0), (.30, .02, .80, .0290, .0030), (.72, .02, .80, .0290, .0030), (.51, .01, .97, .0310, .0060)): C, N_ = along(f, [.51 + (u - .51) * .62, .51 + (u - .51) * .90, u], [v0, (v0 + v1) / 2, v1], [.0105 + o, .0122 + o, .0100 + o], 19); quill(C, N_, w, p.M2, ([0, .12, .40, .68, .87, 1], [.72, .86, 1, .86, .48, 0.]), thick=.0055)
    r0 = knee(p.M1, wide=1.12, tall=.064, off=.0095, keel=.020); K_ = np.array(S.KNEE); f_, u_ = np.array(F_), np.array(S.D); quill(spline([K_ + f_ * (r0 + .012) - u_ * .050, K_ + f_ * (r0 + .021), K_ + f_ * (r0 + .016) + u_ * .046, K_ + f_ * (r0 + .008) + u_ * .082], 13), f_, .0190, p.M2, ([0, .15, .5, .8, 1], [0, .62, 1, .6, 0.]), thick=.0055)
    end()


def feet():
    ax = lambda z0, z1: shin_ax(z0, z1)
    wrap(ax(.440, .135), S.Y, S.X, math.pi, 1.50, .0070, p.S3, 12, 23, belly=.002, rimr=.0024)
    for z in (.375, .285, .195): coil(ax(.440, .120), S.Y, S.X, math.pi - 1.55, math.pi + 1.55, (.440 - z) / .32, (.440 - z) / .32, .0085, .0105, p.S3, n=30); c = shin_at(z, math.pi, .0135); lathe([(.0095, -.001), (.0090, .003), (.0050, .0045), (0, .0045)], p.S1, c, shin_n(math.pi), 12)
    f = on_limb(ax(.462, .105), S.Y, S.X, 0, 1.68); U = L01(0, 1, 33)[None]; V = L01(0, 1, 17)[:, None]; P = f(U, V, .0080 + .002 * np.sin(V * pi)); n = unit(f(U, V, .02) - f(U, V, .01)); P[0, :, 2] += .034 * np.cos((U[0] - .5) * pi) ** 2; P[-1, :, 2] -= .010 * np.cos((U[0] - .5) * pi) ** 2; slab(P, .0050, p.M1, "greave", None, n); tube(hoop(P), .0032, p.S1, "rim", 7, 8)
    for u, v0, v1, w, o in ((.28, .02, .68, .0215, 0), (.72, .02, .68, .0215, 0), (.50, -.05, .95, .0245, .0045)): C, N_ = along(f, [.5 + (u - .5) * .50, .5 + (u - .5) * .88, u], [v0, (v0 + v1) / 2, v1], [.0140 + o, .0152 + o, .0125 + o], 19); quill(C, N_, w, p.M2, ([0, .12, .40, .68, .87, 1], [.66, .84, 1, .86, .48, 0.]), thick=.0055)
    S.p.S1 = p.S1
    for i in range(4): y0, y1 = .024 - .040 * i, -.040 - .040 * i; g = on_limb(foot_ax(y0, y1), S.Z, S.X, 0, (1.50, 1.52, 1.50, 1.42)[i], 1.); U = L01(0, 1, 21)[None]; V = L01(0, 1, 5)[:, None]; bow = .20 * np.cos((U - .5) * pi) ** 2; Q = g(U, V * (1 + bow), .0060 + .0020 * (3 - i)); n = unit(g(U, V, .02) - g(U, V, .01)); slab(Q, .0042, p.M1, "lame", None, n); tube(Q[-1], .0026, p.S1, "rim", 6, 8)
    tip = min((S.half.ray_cast(Vector((x, -.45, .030)), Vector((0, 1, 0)))[0] or Vector((0, -.19, 0))).y for x in (-.172, -.180, -.165)); y0 = -.150; A_ = L01(-1.62, 1.62, 25); R, D = round_limb(lambda k: Vector((-.174, y0, .020)), [0, 0, 0], S.Z, S.X, A_); R = R[1] + .0045; ph = L01(0, np.pi / 2, 11)[:, None]; L_ = y0 - tip + .020; P = np.array([-.174, y0, .020]) + D[None] * (R[None] * np.cos(ph) ** .72)[..., None]; P[..., 1] = y0 - L_ * np.sin(ph) ** .9; P[..., 2] = np.maximum(P[..., 2], .006); n = unit(D[None] * np.cos(ph)[..., None] + np.array([0, -1, 0]) * np.sin(ph)[..., None]); slab(P, .0045, p.M1, "cap", None, n); tube(np.concatenate([P[:, 0], P[::-1, -1]]), .0024, p.S1, "rim", 5, 10)
    end()


def rapier():
    """grip at the origin, the knuckles towards -y. The guard is a swallow that dives along the blade: wings out to both sides, its forked tail the bow over the knuckles and a loop behind"""
    grip(-.098, .050, .0128, p.S3, p.S1, 1.15, 15); lathe([(0, -.060), (.012, -.056), (.0205, -.040), (.0215, -.026), (.014, -.008), (.0135, .004)], p.COP, (0, 0, -.098), Z_, 22); lathe([(.0165, .046), (.0195, .052), (.0195, .058), (.0150, .064)], p.COP, seg=20)
    z = np.array([.056, .066, .080, .098, .116, .130, .142, .150]); w = np.array([.0120, .0190, .0225, .0205, .0165, .0150, .0100, .0060]); loft(np.stack([0 * z, 0 * z, z], -1), X_, Y_, w * .82, w, p.M1, "bird", 5, 18, .92)                               # its body, breast and head
    for x in (1, -1): lathe([(.0036, -.001), (.0034, .0012), (0, .0022)], p.S5, (x * .0112, -.0040, .128), (x, -.25, .15), 10)
    for s in (1, -1):
        B0 = np.array([0, s * .010, .098])
        for i, (d, L, wd) in enumerate((((.0, 1., .30), .138, .0165), ((.0, 1., -.08), .118, .0165), ((.0, 1., -.52), .092, .0150))):
            for x in (1, -1): dd = unit(np.array(d) * [1, s, 1]); k = L01(0, 1, 17); C = B0 + np.array([x * (.0095 - .0022 * i), 0, -.006 * i]) + dd * (L * k)[:, None] - Z_ * (.045 * (L / .17) * k ** 2.2)[:, None] - X_ * x * (.0058 * k ** .7)[:, None]; quill(C, X_ * x, wd, p.M2 if i else p.COP, ([0, .10, .34, .66, .88, 1], [.62, .86, 1, .84, .46, 0.]), thick=.0046, border=.0030, bead=.0014, crown=.0026)
    C = spline([(0, -.012, .064), (0, -.046, .052), (0, -.070, .010), (0, -.070, -.046), (0, -.048, -.100), (0, -.014, -.128)], 31); quill(C, unit(np.stack([0 * C[:, 0], C[:, 1] - .0, .55 * (C[:, 2] + .035)], -1)), .0095, p.COP, ([0, .1, .5, .9, 1], [.75, 1, .92, .70, .45]), thick=.0058, border=.0026)
    C = spline([(.0, .012, .064), (.010, .040, .054), (.022, .058, .024), (.030, .058, -.012), (.034, .046, -.040)], 21); quill(C, unit(np.stack([.3 + 0 * C[:, 0], C[:, 1], .4 * C[:, 2]], -1)), .0085, p.COP, ([0, .1, .5, .85, 1], [.75, 1, .85, .45, 0.]), thick=.0052, border=.0024)
    k = L01(0, 1, 60); z = .140 + .960 * k; w = ip(k, [0, .05, .5, .93, 1], [.0118, .0112, .0088, .0054, .0003]); t = ip(k, [0, .5, .95, 1], [.0042, .0032, .0022, .0002]); q = [(-1, .02), (-.62, .55), (-.24, 1.), (-.16, .62), (0, .45), (.16, .62), (.24, 1.), (.62, .55), (1, .02)]
    for sg in (1, -1): G = np.stack([np.stack([sg * t * b, w * a, z], -1) for a, b in q], 1); face(G, np.stack(put(p.BLADE, *np.broadcast_arrays((.5 + .48 * np.array([a for a, _ in q]))[None], (.98 - .96 * k)[:, None])), -1), np.broadcast_to(X_ * sg, G.shape), "blade")
    lathe([(.0150, .138), (.0150, .144), (.0125, .150), (.0060, .152)], p.S1, seg=16); end()


globals()[which]()
