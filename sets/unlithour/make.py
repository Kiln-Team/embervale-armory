"""Blender (headless): the Lady of the Unlit Hour. She keeps the last candles of a chapel nobody remembers: a wound hennin, a sleeping mask, a fan of eleven snuffers behind the head, a pleated gown.
make.py -- helm|chest|chest_fem|hands|legs|feet|staff. -> glb/, work/ (chest_fem: the same chest, cut for the female body, into fem/)      (concept: feminine_designs/f4_unlit_hour.py)"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3"), os.path.join(ME, "..", "harvest")]
import lean, layout
from forms import *  # noqa
import bmesh, shapes, soft
which = sys.argv[-1]; FEM = which == "chest_fem"; which = "chest" if FEM else which; begin(os.path.join(ME, "fem") if FEM else ME, which); S.p = p = NS(**layout.of(which)); V4 = [("front", (0, -1, .02)), ("tq", (.85, -1, .12)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .30))]


def helm():
    # ---- the mask
    mask(p.FACE, p.S5, p.M2)
    # ---- the coif: one cloth round the face, drawn together under the chin, down into the collar; it creases from the temples to the chin and hangs in bows on the neck
    z = np.r_[L01(1.860, 1.660, 21), L01(1.652, 1.632, 5), L01(1.624, 1.535, 13)][:, None]; s = np.sort(np.r_[L01(-1, 1, 85), -.988, -.965, .965, .988])[None]; q = np.abs(s); zk = [1.535, 1.560, 1.590, 1.620, 1.660, 1.700, 1.745, 1.790, 1.862]; Rx, Rf, Rb, Cy = (pch(z, zk, v) for v in ([.0995, .1000, .0915, .0925, .1010, .1140, .1270, .1300, .1130], [.0880, .0905, .0925, .1090, .1300, .1450, .1500, .1500, .1300], [.0950, .0945, .0968, .1040, .1180, .1370, .1500, .1530, .1400], [.0360, .0330, .0230, .0130, .0040, 0., 0., 0., 0.]))
    opn = z > 1.634; W_ = np.where(opn, fw(np.maximum(z, 1.634)) + .0070 * smooth01(z, 1.636, 1.660), 0.) * smooth01(z, 1.631, 1.6345); yf = np.where(opn, -face_y(W_, z) - .0050, Cy - Rf); aE = np.arctan2(W_, -(yf - Cy)); a = aE + (pi - aE) * (1 - q); ell = lambda a: (np.abs(np.sin(a) / Rx) ** 2.1 + np.abs(np.cos(a) / np.where(np.cos(a) > 0, Rf, Rb)) ** 2.1) ** (-1 / 2.1); rE = np.hypot(W_, yf - Cy); r = ell(a) * (1 + (rE / ell(aE) - 1) * smooth01(q, .62, 1.))
    crease = lambda x: (1 - np.abs(np.sin(x))) ** 1.6; side_ = smooth01(z, 1.640, 1.690) * smooth01(z, 1.862, 1.80); bow = smooth01(z, 1.650, 1.615) * smooth01(z, 1.533, 1.550); f = .0100 * side_ * crease((q * 1.0 - 1.15 * (z - 1.75)) * 9 + .5 * np.sin(q * 6)) * smooth01(q, .97, .80) + bow * .0085 * crease((z - 1.54) * 92 + 1.35 * np.cos(a) + .35 * np.sin(2 * a + 1.)) + .0022 * bow * np.sin(z * 210 + 3 * np.cos(a)); r = r + f; sg = np.where(s < 0, -1, 1); P = np.stack([sg * r * np.sin(a), Cy - r * np.cos(a), z + 0 * s], -1); top = 1.806 - .26 * (P[..., 1] + .006); P[..., 2] = np.where(z > 1.70, 1.70 + (z - 1.70) * np.minimum((top - 1.70) / .160, 1), P[..., 2]); n = unit(np.stack([sg * np.sin(a), -np.cos(a), .15 + 0 * a], -1)); slab(P, .0040, p.M2, "coif", None, n, p.S4); m = int((z[:, 0] > 1.6345).sum())
    for j in (0, -1): c = P[:m + 1, j] - Y_ * .0010; tube(c, .0044, p.M2, "roll", 7, 7); cord(np.concatenate([c, [[0, c[-1, 1] - .001, c[-1, 2] - .004]]]) - Y_ * .0042, .0018)
    # ---- the hennin: it leans back; seven turns of dark cloth, a silver cord on every edge
    C = spline([(0, -.006, 1.796), (0, .026, 1.880), (0, .088, 1.985), (0, .166, 2.090), (0, .258, 2.192)], 41); k = L01(0, 1, 41); f = (1 - k) ** 1.10 * (1 - .20 * np.sin(k * pi)); rx, ry = .1240 * f + .0165 * k, .1545 * ((1 - k) ** 1.28) * (1 - .14 * np.sin(k * pi)) + .0165 * k; T = unit(np.gradient(C, axis=0)); e2 = np.cross(T, X_); a = L01(0, TAU, 41); I = C[:, None] + X_ * (np.sin(a)[None] * (rx + .0008)[:, None])[..., None] + e2[:, None] * (np.cos(a)[None] * (ry + .0008)[:, None])[..., None]; I = I[::3]; face(I, sq(len(I), 41, p.M1), I - C[::3][:, None], "innercone")
    wound_cone(C, rx, ry, p.M1, p.S1, turns=9.0, shrink=1.18, a0=pi * .985, lap=.0060, r_cord=.0022, per=29)
    # ---- its frontlet: a stiff velvet band bound with cord, its two ends hang down beside the face as lappets
    a = L01(0, TAU, 73)[None]; h = L01(-.012, .017, 5)[:, None]; T0 = T[0]; sg = np.sign(e2[0][1]); fw_ = .0095 * np.clip(-np.cos(a) * -1, 0, 1) ** 3; h = h * (1 + .30 * gs(np.minimum(a, TAU - a), 0, .55)); gr = np.interp(np.maximum(h, 0), [0, .036, .06], [1., .955, .92]); B1 = C[0] + T0 * h[..., None] + X_ * (np.sin(a) * (rx[0] * gr + .0085))[..., None] - e2[0] * sg * (np.cos(a) * (ry[0] * gr + .0085))[..., None]; B1[:, -1] = B1[:, 0]; B1 = B1 ; n = unit(B1 - (C[0] + T0 * h[..., None])); slab(B1, .0045, p.M2, "frontlet", None, n); [cord(B1[j] + n[j] * .0014, .0024) for j in (0, -1)]; B0 = B1[2]
    for sd in (1, -1):                                              # the lappets
        q = L01(0, 1, 27)[:, None]; w = L01(-1, 1, 9)[None]; z_ = 1.822 - .252 * q; ang = ip(q, [0, .25, .6, 1], [.92, .86, .80, .62]) + w * ip(q, [0, .1, .85, .93, 1], [.135, .150, .185, .175, .02]); H_ = head(sd * ang, np.maximum(z_, 1.60), ip(q, [0, .12, .5, 1], [.0150, .0185, .0170, .0200])); H_[..., 2] = z_; low = smooth01(z_, 1.715, 1.585); H_[..., 0] *= 1 - .045 * low; H_[..., 1] *= 1 - .030 * low; H_ = H_ + hn(H_) * (.0035 * np.sin(q * 9 + w * 1.3) * q)[..., None]; n = hn(H_); slab(H_, .0032, p.M2, "lappet", None, n, p.S4); ed_ = np.concatenate([H_[:, 0], H_[::-1, -1]]); tube(ed_ + np.concatenate([n[:, 0], n[::-1, -1]]) * .0004, .0022, p.S1, "rim", 6, 8); t_ = H_[-1].mean(0); lathe([(.0010, .008), (.0046, 0), (.0056, -.006), (.0032, -.012), (0, -.014)], p.S1, t_ - Z_ * .010, Z_, 12)
    b = np.array([0, B0[0][1] - .0060, B0[0][2] + .004]); d = unit([0, -.95, .30]); lathe([(.0150, -.006), (.0162, 0), (.0150, .0030), (.0118, .0038), (.0106, .0026)], p.S1, b, d, 26); pearl(b + d * .0040, .0088, p.PEARL, 16)
    for sd in (1, -1):
        for i in range(3): ang = .55 + .62 * i; v = np.array([sd * math.sin(ang), 0, math.cos(ang)]); v = unit(v - d * v.dot(d)); quill_leaf(b + v * .014 - d * .002, v, d, .026 - .005 * i, .0042)
    Q = spline([b + [0, 0, -.013], b + [0, -.003, -.020], b + [0, -.004, -.028]], 5); tube(Q, .0012, p.S1, "drop", 5, 6); lathe([(.0010, .010), (.0046, .001), (.0052, -.004), (.0034, -.009), (0, -.011)], p.S5, Q[-1] - Z_ * .004, Z_, 12)
    # ---- the tip: a silver cap with a ring; the short veil leaves it and falls behind, above the collar
    t1 = T[-1]; lathe([(.0205, -.014), (.0215, -.008), (.0190, -.003), (.0196, .002), (.0120, .007), (.0040, .010), (.0052, .014), (.0028, .018), (0, .019)], p.S1, C[-1], t1, 18)
    rows, cols = 27, 37; k = L01(0, 1, rows)[:, None]; s = L01(-1, 1, cols)[None]; w = .012 + .118 * k ** .72; L_ = .378 + .014 * np.abs(s) ** 2.2; y = C[-1][1] + .012 + .046 * np.sin(np.clip(k * 1.25, 0, 1) * pi / 2) + .012 * k; amp = .0035 + .0165 * k ** .8; fold = np.cos(s * pi * 5.0 + .5 * np.sin(k * 4) * s); P = np.stack([w * s * (1 + .03 * np.sin(k * 7)), y + amp * fold - .026 * s ** 2 * k, C[-1][2] - .006 - L_ * (k - .05 * np.sin(k * pi)) + .012 * np.sin(np.clip(k * 6, 0, 1) * pi) ], -1)
    slab(P, .0022, p.S4, "veil", None, np.broadcast_to(Y_, P.shape), p.M2); cord(P[-1], .0021)
    for j in (0, -1): tube(P[:, j], .0016, p.S1, "hem", 5, 8); q = P[-1, j]; tube(np.stack([q, q - Z_ * .010]), .0010, p.S1, "drop", 4, 6); lathe([(.0010, .008), (.0042, 0), (.0050, -.006), (.0030, -.011), (0, -.013)], p.S1, q - Z_ * .017, Z_, 10)
    def neck(c): u = float(sm(c.z, 1.575, 1.665)); low = float(sm(c.z, 1.560, 1.500)); return {j: v for j, v in {"j017": u, "j016": (1 - u) * (1 - low), "j015": (1 - u) * low}.items() if v > 0}
    end(views=V4, target=(0, .06, 1.88), dist=3.6, weight=neck)


def quill_leaf(b, d, n, L, w):
    """a small pointed silver leaf"""
    k = L01(0, 1, 9); C = b + d * (L * k)[:, None] + n * (.004 * np.sin(k * pi))[:, None]; leafy(C, np.cross(d, n) * (w * ip(k, [0, .3, .7, 1], [.4, 1, .62, .03]))[:, None], n, p.S1, "leaf", cup=.5, thick=.0022, cols=5)


def fan():
    """eleven ribs, eleven hours; the twelfth, the one in front, stays open. Every rib ends in a candle snuffer"""
    m = 11; half = 2.12; per = 8; A_ = L01(-half, half, (m - 1) * per + 1); k = np.r_[0, .08, .2, .34, .5, .66, .8, .91, 1][:, None]; j = np.abs(A_) / half; f = np.abs(np.cos(L01(0, (m - 1) * pi, len(A_)))) ** .8                       # f = 1 at a rib
    hgt = pch(j, [0, .20, .45, .62, .80, 1.], [.250, .262, .300, .298, .232, .110]) * (1 - .17 * (1 - f)); out = pch(j, [0, .3, .6, .85, 1], [.135, .160, .205, .185, .095]); R0x, R0y, R1 = .136, .118, 0
    th = pi + A_; r = np.stack([(R0x + .012 * np.cos(th * 1) * 0) * np.sin(th), -R0y * np.cos(th)], -1)[None]; o = np.stack([np.sin(th), -np.cos(th)], -1)[None]; bul = .013 * (1 - f)[None] * np.sin(k * pi * .75); q = out[None] * (k ** 1.55 * .80 + .20 * k) + bul; P = np.concatenate([r + o * q[..., None], (1.494 + .010 * np.cos(th)[None] + hgt[None] * k ** .92)[..., None]], -1); P[..., 1] += .030
    n = unit(np.concatenate([np.broadcast_to(o, P.shape[:2] + (2,)), -.75 * k[..., None] ** .5 + 0 * P[..., :1]], -1)); slab(P, .0042, p.M1, "fan", None, n, p.S4); [tube(P[:, j_] + n[:, j_] * -.002, .0032, p.S1, "rim", 6, 8) for j_ in (0, -1)]; tube(P[-1] - n[-1] * .002, .0032, p.S1, "rim", 6, 8); cord(P[0] + n[0] * .003 + Z_ * .002, .0040)
    for i in range(m):
        j_ = i * per; c = P[:, j_] + n[:, j_] * .0016; tube(c, .0044 * ip(k[:, 0], [0, .4, 1], [1.15, .95, .72]), p.S1, "rib", 7, 8); t = unit(P[-1, j_] - P[-3, j_]); e = P[-1, j_] - n[-1, j_] * .001; tube(P[2:, j_] - n[2:, j_] * .0058, .0022, p.S1, "rib", 5, 8)
        lathe([(.0050, -.004), (.0062, 0), (.0042, .003), (.0092, .006), (.0098, .0085), (.0064, .017), (.0036, .026), (.0030, .029), (.0042, .032), (.0026, .036), (0, .037)], p.S1, e, t, 12)
    return P


def chest():
    own_weights(); H = 1 if FEM else 0
    # ---- the bodice: close cloth from the collar to a point below the waist; bones under it
    th = L01(-pi, pi, 97)[None]; low = 1.030 - .056 * gs(th, 0, .36) - .024 * gs(np.abs(th), pi, .5) + .012 * gs(np.abs(th), 1.55, .5); k = L01(0, 1, 27)[:, None]; z = 1.470 - (1.470 - low) * k; P = at_body(th, z, .0065 + .0110 * smooth01(z, 1.095, 1.02)); n = np.broadcast_to(nr(th), P.shape); slab(P, .0040, p.M1, "bodice", None, n, p.S4)
    cord(P[-1] + n[-1] * .002, .0032); basque = P[-1]
    # ---- its front: two stiff halves that do not meet, laced over dark silk
    ed = lambda z: pch(z, [0.995, 1.030, 1.075, 1.16, 1.26, 1.36, 1.445], [.022, .045, .080, .118, .175, .245, .300]); zt = 1.452
    F_ = {}
    for mid, fr in ((0., 1), (pi, 0)):
        for sd in (1, -1):
            k = L01(0, 1, 25)[:, None]; s = np.r_[0, .03, .08, L01(.18, 1, 9)][None]; e = lambda z: ed(z) if fr else .55 * ed(z) + .02; lo = (1.000 if fr else 1.022) + (.040 if fr else .026) * smooth01(s, 0, .8); up = zt + (.0 if fr else .012) - .020 * s ** 2; z = up - (up - lo) * k; wide = ip(z, [1.02, 1.08, 1.20, 1.32, 1.45], [1.00, 1.02, 1.16, 1.30, 1.20]); A_ = e(z) + (wide - e(z)) * s; P = at_body(mid + sd * A_, z, .0135 + .0110 * smooth01(z, 1.095, 1.02) + .0022 * np.sin(np.clip(s, 0, 1) * pi) - .0045 * smooth01(s, .90, 1.)); n = nr(mid + sd * A_); slab(P, .0050, p.M1, "half", None, n, p.S4); F_[mid, sd] = (P, n, z); edge_rim(P, n, .0024)
            for q in ((.34, .62), (.66, .86)):                     # the bones: raised ribs that sweep from the breast to the waist
                w = np.interp(k[:, 0], [0, .55, 1], [q[1], q[0] * 1.02, q[0]]); C = at_body(mid + sd * (e(z[:, 5]) + (ip(z[:, 5], [1.02, 1.08, 1.20, 1.32, 1.45], [1.00, 1.02, 1.16, 1.30, 1.20]) - e(z[:, 5])) * w), z[:, 5], .0150 + .0110 * smooth01(z[:, 5], 1.095, 1.02)); tube(C[1:-1], .0032 * ip(k[1:-1, 0], [0, .1, .9, 1], [.4, 1, 1, .4]), p.M1, "bone", 6, 8)
        # eyelets and the crossed cord
        ze = L01(1.432, 1.062, 10) if fr else L01(1.425, 1.075, 9); L_, R_ = (np.stack([at_body(mid + sd * ((ed(q) if fr else .55 * ed(q) + .02) + .055), q, .0165 + .0110 * smooth01(q, 1.095, 1.02)) for q in ze]) for sd in (1, -1)); nn = -Y_ if fr else Y_
        for G in (L_, R_): [lathe([(.0052, -.001), (.0054, .0010), (.0038, .0018), (.0026, .0004)], p.S1, c, unit((c - [0, .03, c[2]]) * [1, 1, 0]), 10) for c in G]
        for i in range(len(ze) - 1):
            for a_, b_, up in ((L_[i], R_[i + 1], .0040), (R_[i], L_[i + 1], .0075)): x = L01(0, 1, 9)[:, None]; C = a_ * (1 - x) + b_ * x; C = C + nn * (up * np.sin(x * pi) ** .7 + .0010); tube(C, .0021, p.S1, 'lace', 5, 9)
        x = L01(0, 1, 9)[:, None]; tube(L_[0] * (1 - x) + R_[0] * x + nn * (.0035 * np.sin(x * pi) + .001), .0021, p.S1, 'lace', 5, 9)
        if fr:                                                      # a bow at the point, its ends hang down over the gown
            c = (L_[-1] + R_[-1]) / 2 + nn * .008
            for sd in (1, -1): tube(spline([c, c + [sd * .020, -.006, .012], c + [sd * .040, -.004, .002], c + [sd * .030, -.006, -.014], c + [sd * .006, -.006, -.004]], 21), .0023, p.S1, 'lace', 5, 9)
            pearl(c + nn * .006, .0060, p.PEARL, 12)
    # ---- the yoke over the breast: fine pleats from the collar, a pointed edge
    th = L01(-pi, pi, 121)[None]; k = L01(0, 1, 8)[:, None]; pt = np.abs(np.sin(th * 4.5)); z = 1.520 - (.074 + .016 * (1 - pt) ** 1.2 + .012 * np.cos(2 * th) + .010 * np.sin(th) ** 6) * k; P = at_body(th, z, (ip(k, [0, .5, 1], [.0100, .0185, .0250]) + .0050 * k * np.sin(th) ** 2) + .0016 * np.sin(th * 45) * k); n = np.broadcast_to(nr(th), P.shape); slab(P, .0040, p.M1, "yoke", None, n, p.S4); cord(P[-1] + n[-1] * .001, .0022)
    # ---- the neck: a high close collar with a knot of silver in front
    k = L01(0, 1, 9)[:, None]; P = at_body(th[:, ::2], 1.566 - .052 * k + .006 * np.abs(th[:, ::2]) / pi, .0120 + .0055 * (1 - k) ** 2); n = np.broadcast_to(nr(th[:, ::2]), P.shape); slab(P, .0045, p.M1, "collar", None, n, p.S4); cord(P[0], .0034); cord(P[-1] + n[-1] * .002, .0026); [tube(P[1:-1, j] + n[1:-1, j] * .0004, .0016, p.S1, "bar", 5, 8) for j in range(0, 60, 5)]
    c = at_body(0., 1.500, .0200); d = -Y_; lathe([(.0200, -.005), (.0215, .001), (.0195, .0045), (.0150, .0050), (.0140, .0030)], p.S1, c, d, 26); lathe([(.0135, .0030), (.0105, .0085), (.0050, .0115), (0, .0120)], p.S5, c, d, 18, "stone"); [quill_leaf(c + v * .019, v, d, .022 + .010 * (i == 0), .0050) for i, v in enumerate(unit([math.sin(x), 0, -math.cos(x)]) for x in (0, .75, -.75, 1.5, -1.5))]
    # ---- the fan
    with rides(CHEST_): fan()
    # ---- small caps on the shoulders: five flutes, like a shell of cloth over stiffening, bound in silver; a gathered ring of cloth under them
    for sd in (1, -1):
        f = on_shoulder(sd, -.066, .072, .054, .100, 1.62); U = L01(0, 1, 49)[None]; V = L01(0, 1, 13)[:, None]; fl = np.abs(np.cos((U - .5) * 6 * pi)) ** .8; O_ = lambda U, V, fl: .0040 + (.0030 + .0050 * fl) * V ** .8 + .016 * V ** 3; G = f(U, V * (1 + .16 * np.cos((U - .5) * pi) ** 1.5 + .15 * fl), O_(U, V, fl)); n = unit(f(U, V, .02) - f(U, V, .01)); slab(G, .0046, p.M1, "cap", None, n, p.S4); tube(np.concatenate([G[:, 0], G[-1, 1:], G[::-1, -1][1:]]), .0028, p.S1, "rim", 6, 8)
        for j in (8, 16, 24, 32, 40):                               # the fan's ribs again, small: each ends in a snuffer
            c = G[:, j] + n[:, j] * .0014; tube(c, .0036 * ip(V[:, 0], [0, .5, 1], [1.1, .95, .75]), p.S1, "rib", 6, 8); t = unit(G[-1, j] - G[-3, j]); lathe([(.0036, -.003), (.0045, 0), (.0030, .002), (.0066, .0045), (.0070, .0062), (.0046, .012), (.0026, .019), (.0030, .022), (.0018, .025), (0, .026)], p.S1, G[-1, j] - n[-1, j] * .001, t, 10)
        A0_, D1_, U0_, W0_ = np.array(B.A0), np.array(k3.d1), np.array(k3.up0), np.array(k3.fw); a = L01(-pi, pi, 61)[None]; k = L01(0, 1, 9)[:, None]; t = .062 + .080 * k; r = .080 + .0165 * np.sin(k * pi) ** .8 + .0045 * np.sin(a * 13) * np.sin(k * pi); G = (A0_ + D1_ * t[..., None] + (U0_ * np.cos(a)[..., None] + W0_ * np.sin(a)[..., None]) * r[..., None]) * [sd, 1, 1]; n = (U0_ * np.cos(a)[..., None] + W0_ * np.sin(a)[..., None]) * [sd, 1, 1]; slab(G, .0035, p.M2 if False else p.M1, "puff", None, np.broadcast_to(n, G.shape)); cord(G[-1] + n[0] * .002, .0030)
    # ---- the girdle: a heavy cord that lies low on the hips, knotted in front; two snuffers hang on it
    a = L01(-pi, pi, 97); z = 1.060 - .040 * gs(a, 0, .50) - .004 * np.cos(2 * a) + .012 * smooth01(np.abs(a), 1.3, 2.3); G = at_body(a, z, .0262 - .0110 * np.sin(a) ** 2); G = outside_gown(G, .0135 * smooth01(np.abs(a), 1.0, 1.8) - .05 * (np.abs(a) < 1.0)); G[0] = G[-1] = (G[0] + G[-1]) / 2; cord(G, .0062, pitch=5.6, sides=6, per=8)
    c = at_body(0., 1.018, .0340); lathe([(.0150, -.007), (.0165, -.001), (.0150, .005), (.0095, .008), (.0085, .0065)], p.S1, c, -Y_, 22); pearl(c - Y_ * .0070, .0072, p.PEARL, 14)
    for sd, L in ((1, .235), (-1, .165)):
        def hang(Q):
            cord(Q, .0042, pitch=5.6, sides=5); e = Q[-1]; d = unit(Q[-1] - Q[-2]); lathe([(.0050, -.006), (.0075, -.002), (.0060, .003), (.0050, .006), (.0085, .012), (.0125, .030), (.0170, .052), (.0182, .054), (.0165, .0555), (.0100, .030), (0, .022)], p.S1, e, d, 16)
        soft.swing(c + np.array([sd * .009, -.002, -.010]), -Z_ + X_ * sd * .10 - Y_ * .10, L, 4, hang)
    me = S.shirt.data; g_ = S.shirt.vertex_groups.new(name="sleeve"); [g_.add([v.index], float(sm(abs(v.co.x), .215, .27)), "REPLACE") for v in me.vertices]; q = S.shirt.modifiers.new("calm", "SMOOTH"); q.factor, q.iterations, q.vertex_group = .6, 45, "sleeve"; bpy.context.view_layer.objects.active = S.shirt; bpy.ops.object.modifier_apply(modifier="calm"); S.shirt.vertex_groups.clear()          # a close sleeve, not a jersey
    no = [v.normal.copy() for v in me.vertices]
    for v, m in zip(me.vertices, no): t, foot, _ = body_kit.on_arm(v.co); r_ = Vector((abs(v.co.x), v.co.y, v.co.z)) - foot; w = float(sm(abs(v.co.x), .24, .28)); tw = math.atan2(r_.y, r_.z); v.co = v.co + m * w * (.004 + .0042 * (1 - abs(math.sin(t * 62 + 1.3 * math.sin(tw + .6)))) ** 1.5 * math.exp(-((t - .27) / .075) ** 2) * (1.2 - .5 * math.cos(tw)))
    me.update(); q = S.shirt.modifiers.new("lean", "DECIMATE"); q.ratio = .40; bpy.context.view_layer.objects.active = S.shirt; bpy.ops.object.modifier_apply(modifier="lean")
    # ---- the gown: cloth, one sheet
    P, uv, n, free = gown(); shapes.tailor(FEM); P = cut(P, FEM); uv = np.stack(put(p.M2, uv[..., 0], uv[..., 1]), -1); soft.SHEETS.append((P, uv, n, 2)); soft.CHAINS[:] = [dict(c, points=cut(np.array(c["points"]), FEM).tolist(), verts=cut(np.array(c["verts"]), FEM).round(6).tolist()) for c in soft.CHAINS]
    old = k3.export
    def cut_alike(f, objs, arm):                                    # every four-cornered face cut the same way on both bodies: left to itself the exporter takes the shorter diagonal, and the twin would not match
        for o in objs: b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b, faces=b.faces, quad_method="FIXED", ngon_method="EAR_CLIP"); b.to_mesh(o.data); b.free()
        old(f, objs, arm)
    k3.export = cut_alike
    soft.save(S.arm); np.savez(os.path.join(S.dir, "work", "gown_free.npz"), free=free); k3.BEFORE_SHOTS = soft.show; lean.tally(); end(target=(0, .02, 1.02), dist=4.6)


def bell():
    """a wide sleeve from the elbow: close, then open, longest on the side of the little finger, so that it hangs down when the arm is raised"""
    m = 13; cols = m * 6 + 1; A_ = L01(-pi, pi, cols); k = np.r_[0, .05, L01(.13, 1, 14)]; R = np.array([[reach(S.W + S.UP * float(t), S.OUT * math.cos(a) + S.SIDE * math.sin(a)) or np.nan for a in A_] for t in L01(.245, .03, 12)]); R = np.where(np.isnan(R), np.nanmedian(R), R); base = np.array([np.interp(L01(0, 1, 12), L01(0, 1, 12), np.full(12, np.quantile(R[i], .8))) .mean() for i in range(12)]); base = np.maximum.accumulate(np.minimum(base, .070)[::1])
    lowside = np.clip(-np.sin(A_) * .70 + np.cos(A_) * .78, -1, 1); g = np.random.default_rng(4); am = g.uniform(.7, 1.3, m + 1); am[-1] = am[0]; am = np.interp(L01(0, m, cols), np.arange(m + 1), am); fold = np.cos(A_ * m + .45 * np.sin(A_ * m)); G = np.zeros((len(k), cols, 3)); N_ = np.zeros_like(G)
    for i, q in enumerate(k):
        end_ = .012 - .115 * ((lowside + 1) / 2) ** 1.5; t = .248 + (end_ - .248) * q; r0 = np.interp(1 - (t - .03) / .215, L01(0, 1, 12), base) + .0090 + .0075 * (1 - smooth01(q, .05, .35)); fl = smooth01(q, .22, 1.) ** 1.35 * (.018 + .132 * ((lowside + 1) / 2) ** 1.5); r = r0 + fl + fold * am * (.0012 + .0110 * q ** 1.4)
        for j, a in enumerate(A_): d = np.array(S.OUT * math.cos(a) + S.SIDE * math.sin(a)); G[i, j] = np.array(S.W + S.UP * float(t[j])) + d * r[j]; N_[i, j] = d
    G[:, -1] = G[:, 0]; slab(G, .0045, p.M1, "bell", np.stack(np.broadcast_arrays(L01(.02, .98, cols)[None], (.98 - .96 * k)[:, None]), -1), N_, p.S4); cord(G[-1], .0038, per=5); tube(G[-3] + N_[-3] * .0012, .0015, p.S1, 'line', 5, 9); cord(G[0] + N_[0] * .001, .0040, per=5); return G


def hands():
    from shapes import rides
    with rides({"fore": 1.}): bell()
    # ---- the glove: close leather to the elbow with a row of small buttons, silver at the wrist, a point over the back of the hand
    G = wrap(arm_ax(.190, .012), S.OUT, S.SIDE, 0, 3.12, .0045, p.M2, 12, 33, rimr=0); [coil(arm_ax(0, 1), S.OUT, S.SIDE, -pi, pi, t, t, .0030, .0085, p.S1, n=33) for t in (.020, .030, .150)]
    for i in range(7): c = S.W + S.UP * (.046 + .0145 * i); h = np.array(c + S.OUT * ((reach(c, S.OUT) or .045) + .0085)); lathe([(.0042, -.001), (.0040, .0018), (.0022, .0032), (0, .0036)], p.S1, h, S.OUT, 8)
    hand_lames(1, p.M2, rim=.0018)
    old = k3.weigh
    def weigh_(o, arm, f):
        from mathutils.kdtree import KDTree
        A_ = [q for g, w in MARKS for q in g]; kd = KDTree(len(A_)); [kd.insert(Vector(q), i) for i, q in enumerate(A_)]; kd.balance(); old(o, arm, lambda c: {("j072" if c.x < 0 else "j042"): 1.} if kd.find(right(c))[2] < 2e-5 else f(c))
    k3.weigh = weigh_; end()


def legs():
    from trousers import trousers
    ax, zk, dirn = trousers(); f = on_limb(thigh_ax(.62, .0), S.F, S.S, 0, 3.10)
    for v in (.10, .16): U = L01(0, 1, 41); P = f(U, v + 0 * U, .0032); n = unit(f(U, v + 0 * U, .02) - f(U, v + 0 * U, .01)); band(P, n, .0055, p.S3, thick=.003); stitches(P + np.array(S.D) * .0030, n, .0007, .010, p.S3)
    end()


def feet():
    ax = lambda z0, z1: shin_ax(z0, z1)
    # ---- a slender laced boot: the shaft in two halves, a dark tongue between them, its cuff cut to a point
    f = on_limb(ax(.462, .105), S.Y, S.X, 0, 3.12); fr = lambda U: np.cos((U - .5) * TAU); U = L01(0, 1, 33)[None]; V = L01(0, 1, 13)[:, None]; g_ = lambda w: (lambda U, V, O: f(w / TAU / 2 / .994 * 0 + .5 + np.where(U < .5, -1, 1) * (w + (pi - w) * np.abs(2 * U - 1)) / (2 * 3.12), V, O))
    V = L01(0, 1, 27)[:, None]; crs = lambda V, a: .0062 * (1 - np.abs(np.sin(V * 34 + 1.1 * np.cos(a)))) ** 1.5 * gs(V, .86, .13) + .0040 * (1 - np.abs(np.sin(V * 30 - 1.4 * np.cos(a)))) ** 1.5 * gs(V, .20, .07) * (.5 - .5 * np.cos(a))
    for sd in (1, -1):
        s = np.r_[0, .05, L01(.14, 1, 15)][None]; op = .17 + .07 * (1 - V); a = sd * (op + (3.12 - op) * s); P = f(.5 + a / 6.24, V, .0060 + crs(V, a)); n = unit(f(.5 + a / 6.24, V, .02) - f(.5 + a / 6.24, V, .01)); slab(P, .0042, p.M1, "shaft", None, n); tube(P[:, 0] + n[:, 0] * .0004, .0021, p.S1, "rim", 6, 8); tube(P[-1] + n[-1] * .0004, .0018, p.S1, "rim", 6, 8)
        k = L01(0, 1, 9)[:, None]; a = sd * (.10 + (3.14 - .10) * L01(0, 1, 27)[None]); drop = .13 + .10 * gs(np.abs(a), 1.7, .55) + .02 * gs(np.abs(a), 3.14, .5); P = f(.5 + a / 6.24, -.010 + drop * k, .0100 + .0070 * np.sin(np.clip(k * 1.1, 0, 1) * pi / 2) + .0035 * k); n = unit(f(.5 + a / 6.24, .1 + 0 * k, .02) - f(.5 + a / 6.24, .1 + 0 * k, .01)); slab(P, .0045, p.M2, "cuff", None, n); edge_rim(P, n, .0020)      # the cuff turned over, a point on the outside
    a = L01(-.42, .42, 9)[None]; P = f(.5 + a / 6.24, V, .0028 + .4 * crs(V, a)); face(P, sq(27, 9, p.M2), np.broadcast_to(-Y_, P.shape), "tongue")
    ze = L01(.20, .96, 9); at_ = lambda sd, v: f(np.array(.5 + sd * (.17 + .07 * (1 - v) + .09) / 6.24), np.array(v), np.array(.0095 + .003 * gs(v, .86, .13))); L_, R_ = (np.stack([at_(sd, v) for v in ze]) for sd in (1, -1))
    for G in (L_, R_): [lathe([(.0042, -.001), (.0042, .0012), (.0020, .0016)], p.S1, c, -Y_, 8) for c in G]
    for i in range(8):
        for a_, b_, up in ((L_[i], R_[i + 1], .007), (R_[i], L_[i + 1], .0100)): x = L01(0, 1, 7)[:, None]; tube(a_ * (1 - x) + b_ * x - Y_ * up * np.sin(x * pi) ** .7, .0018, p.S1, "lace", 5, 9)
    # ---- over the foot: smooth leather, a strap over the instep, a silver tip
    S.p.S1 = p.S1; g = on_limb(foot_ax(.030, -.150), S.Z, S.X, 0, 1.55, 1.); U = L01(0, 1, 25)[None]; V = L01(0, 1, 11)[:, None]; Q = g(U, V, .0055); n = unit(g(U, V, .02) - g(U, V, .01)); slab(Q, .0040, p.M1, "vamp", None, n); edge_rim(Q, n, .0018)
    U = L01(0, 1, 25)[None]; V = np.array([[.16], [.26], [.36]]); Q = g(U, V, .0095); slab(Q, .0040, p.S3, "strap", None, unit(g(U, V, .02) - g(U, V, .01))); [tube(Q[i], .0014, p.S1, "edge", 5, 8) for i in (0, -1)]
    tip = min((S.half.ray_cast(Vector((x, -.45, .030)), Vector((0, 1, 0)))[0] or Vector((0, -.19, 0))).y for x in (-.172, -.180, -.165)); y0 = -.142; A_ = L01(-1.62, 1.62, 25); R, D = round_limb(lambda k: Vector((-.174, y0, .020)), [0, 0, 0], S.Z, S.X, A_); R = R[1] + .0050; ph = L01(0, np.pi / 2, 13)[:, None]; L__ = y0 - tip + .034; P = np.array([-.174, y0, .020]) + D[None] * (R[None] * np.cos(ph) ** .95)[..., None]; P[..., 1] = y0 - L__ * np.sin(ph) ** .92; P[..., 2] = np.maximum(P[..., 2], .006); n = unit(D[None] * np.cos(ph)[..., None] + np.array([0, -1, 0]) * np.sin(ph)[..., None]); slab(P, .0045, p.M1, "toe", None, n); i = 7; slab(P[i:] + n[i:] * .0016, .0030, p.S1, "tip", None, n[i:])
    end()


def staff():
    """grip at the origin. A processional candlestick: a twisted iron bar, a broken ring of hours, five candles that have burnt for different times"""
    lathe([(0, -.835), (.0060, -.822), (.0110, -.790), (.0150, -.770), (.0120, -.760), (.0205, -.746), (.0215, -.736), (.0140, -.724), (.0118, -.695), (.0125, -.685)], p.S1, seg=20)
    def bar(z0, z1, r, tw, n):                                      # a square bar, twisted
        z = L01(z0, z1, n); a = L01(0, TAU, 9)[None]; sq_ = r * (1 + .22 * np.cos(4 * a)); q = a + ((z - z0) * tw)[:, None]; G = np.stack([sq_ * np.sin(q), -sq_ * np.cos(q), z[:, None] + 0 * a], -1); grid(G, np.stack(put(p.M1, np.broadcast_to(.03 + .94 * a / TAU, G.shape[:2]), np.broadcast_to(.98 - .96 * np.mod(L01(0, 1.99, n), 1)[:, None], G.shape[:2])), -1), "bar")
    bar(-.700, -.470, .0122, 0., 4); bar(-.470, -.180, .0122, 30., 42); grip(-.150, .150, .0150, p.S3, p.S1, 1.0, 17); bar(.180, .400, .0122, 30., 32)
    for z, r in ((-.470, .0205), (-.165, .0215), (.165, .0215), (.400, .0235)): lathe([(.0125, z - .021), (r * .78, z - .013), (r * .66, z - .007), (r, z - .0015), (r, z + .0035), (r * .66, z + .009), (r * .78, z + .014), (.0125, z + .021)], p.S1, seg=22)
    cord(np.stack([.0160 * np.sin(q := L01(0, 6 * TAU, 80)), -.0160 * np.cos(q), .100 + .042 * q / (6 * TAU)], -1), .0022, per=4)
    # ---- the knot, and the arms: each a long S out of it, with a scroll under its bow
    bar(.400, .640, .0105, 0., 5); pearl((0, 0, .447), .0300, p.M1, 20); [lathe([(.0312, z_ - .0025), (.0330, z_), (.0312, z_ + .0025)], p.S1, seg=22) for z_ in (.439, .455)]
    for i in range(8): x = TAU * i / 8; o = np.array([math.cos(x), math.sin(x), 0]); quill_leaf(Z_ * .474 + o * .022, unit(Z_ * .8 + o * .5), unit(o * .8 - Z_ * .5), .040, .0095)
    arms_ = ((90, .218, .455, .560, .150, .0150), (-90, .218, .455, .572, .060, .0165), (62, .118, .560, .690, .036, .0150), (-118, .122, .560, .676, .105, .0142))
    for i, (g, r, z0, z1, h, rc) in enumerate(arms_):
        d = np.array([math.cos(math.radians(g)), math.sin(math.radians(g)), 0]); C = spline([Z_ * z0 + d * .012, Z_ * (z0 - .052) + d * r * .34, Z_ * (z0 - .052) + d * r * .70, Z_ * (z0 + .012) + d * r * 1.0, Z_ * (z1 - .022) + d * r], 31); pipe(C, .0098 * ip(L01(0, 1, 31), [0, .5, 1], [1.15, .92, .82]), p.M1, "arm", 6, 10); candle(Z_ * z1 + d * r, h, rc, i + 2, (.03 * math.sin(i * 2.), .03 * math.cos(i)), .0370)
        c = C[7]; T = unit(C[8] - C[6]); s = L01(0, 1, 23); q = s * 6.4; w = .046 * (.72 if i > 1 else 1); Q = c + (-unit(np.cross(T, np.cross(Z_, d))) * np.sin(q)[:, None] * 1. + T * (1 - np.cos(q))[:, None]) * (w * .52 * (1 - .72 * s))[:, None]; pipe(Q, .0064 * (1 - .50 * s), p.M1, "scroll", 6, 8); pearl(Q[-1], .0072, p.S1, 10)
        lathe([(.0120, -.006), (.0148, 0), (.0120, .006)], p.S1, C[3], unit(C[4] - C[2]), 14); lathe([(.0090, -.005), (.0128, 0), (.0090, .005)], p.S1, C[-6], unit(C[-5] - C[-7]), 14)
    lathe([(.0125, .612), (.0205, .621), (.0150, .631), (.0135, .660), (.0240, .672), (.0130, .684), (.0100, .712)], p.S1, seg=22); candle((0, 0, .728), .165, .0178, 1, (.012, -.02), .0450)
    # ---- the ring of hours behind the arms: a hoop with eleven strokes, broken off where the twelfth would be
    R_ = .148; c = np.array([0, 0, .560]); a = L01(.34, TAU - .34, 67); Q = c + np.stack([0 * a, R_ * np.sin(a), R_ * np.cos(a)], -1); band(Q, X_, .0085, p.S1, thick=.0055, off=.00275); [tube(c + np.stack([x_ + 0 * a, (R_ + e) * np.sin(a), (R_ + e) * np.cos(a)], -1), .0018, p.S2, "line", 5, 8) for x_ in (.0032, -.0032) for e in (.0085, -.0085)]; [pearl(Q[j], .0118, p.S1, 12) for j in (0, -1)]
    for i in range(1, 12): x = TAU * i / 12; o = np.array([0, math.sin(x), math.cos(x)]); spine(c + o * (L01(R_ + .005, R_ + (.046 if i % 3 == 0 else .030), 6))[:, None], .0068, .0030, X_, p.S1)
    [tube(np.stack([c + np.array([0, sd * R_, 0]), np.array([0, sd * .006, .560])]), .0045, p.M1, "stay", 6, 8) for sd in (1, -1)]
    kit_mesh.V[:] = [np.stack([-q[:, 1], q[:, 0], q[:, 2]], -1) for q in kit_mesh.V]          # the arms spread from side to side: seen whole from before and behind
    end(target=(0, 0, .0), dist=5.0)


globals()[which]()
