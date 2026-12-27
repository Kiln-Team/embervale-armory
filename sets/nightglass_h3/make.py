"""Blender (headless): the Nightglass Headsman's hood, third version: heavy dark cloth in deep folds, a hem of knapped obsidian flakes, a half mask of black glass
far back in its shadow, a broken crown behind: make.py -- helm. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from sculpt import *  # noqa
which = sys.argv[-1]; p = begin(ME, which); PI = np.pi


def flake(c, d, n, L, w, th=.30, seed=0, edge=.0011, both=True, notch=.06, root=.55):
    """a knapped flake of volcanic glass: c = the middle of its root, d = along it, n = its outer side; w = half width. Two crooked ridges, small facets broken out
    of its edges, and along every sharp edge a thread of pale glass that takes the light"""
    q = np.random.default_rng(seed); d = unit(d); n = np.asarray(n, float); n = unit(n - d * n.dot(d)); s = np.cross(d, n); c = np.asarray(c, float); at_ = lambda y, x, h: c + d * (L * y) + s * (w * x) + n * (w * th * h)
    ys = np.array([0, .16, .34, .52, .68, .84]); lf = -np.interp(ys, [0, .22, .60, 1], [root, 1, .74, .08]) * (1 + q.uniform(-notch, notch, 6)); rt = np.interp(ys, [0, .40, .72, 1], [root * .8, 1, .62, .08]) * (1 + q.uniform(-notch, notch, 6)); tip = at_(1.0, q.uniform(-.18, .18), 0); my = ys[[0, 1, 3, 5]]; m = [at_(y, q.uniform(-.24, .24), h * q.uniform(.85, 1.1)) for y, h in zip(my, (.75, 1.0, .95, .55))]
    Lp, Rp = [at_(y, x, 0) for y, x in zip(ys, lf)], [at_(y, x, 0) for y, x in zip(ys, rt)]; u0 = q.uniform(.05, .55); used = []
    def tri(a, b, e, f):
        o = np.cross(b - a, e - a); o = unit(o); o = o if o @ f > 0 else -o; G = np.array([[a, b], [e, e]]); uu = u0 + q.uniform(0, .30); vv = q.uniform(.25, .70); W_ = np.array([[(uu, vv), (uu + .10, vv)], [(uu + .05, vv + .22), (uu + .05, vv + .22)]]); face(apart(G), np.stack(put(p.M1, W_[..., 0], W_[..., 1]), -1), np.broadcast_to(o, G.shape), "flake")
    for sgn, M_ in ((1, m), (-1, [at_(y, 0, -.35) for y in my])) if both else ((1, m),):
        for E_ in (Lp, Rp):
            for i in range(3):                                        # ridge from M[i] to M[i + 1] to the edge's points
                a, b = (0, 1, 3)[i], (1, 3, 5)[i]
                for j in range(a, b): tri(E_[j], E_[j + 1], M_[i] if j < (a + b) / 2 else M_[i + 1], n * sgn)
                j = a + (b - a + 1) // 2; tri(M_[i], M_[i + 1], E_[j], n * sgn)
            tri(E_[5], M_[3], tip, n * sgn)
    k3.K.rng = k3.K.rng
    for E_ in (Lp, Rp): tube(np.array(E_ + [tip]), edge * np.array([.8, 1, 1, 1, 1, .8, .2]), p.S4, "edge", 3, 9)
    tube(np.array(m + [tip]), edge * .7 * np.array([.3, 1, 1, .8, .2]), p.S4, "edge", 3, 9); return tip


# ---- the hood. t = -1 .. 1 from the left hem over the top to the right one, u = 0 at the opening, 1 at the seam down the back
fold = lambda x, s=0: folds(x)
def hood(u, t, off=0.0):
    u, t = np.broadcast_arrays(np.asarray(u, float), np.asarray(t, float)); ps = -.98 + u * (PI / 2 + .98); a = np.abs(t); an = np.clip(a / .46, 0, 1) * PI / 2; s = np.clip((a - .46) / .54, 0, 1); f = np.clip(-ps / .98, 0, 1); bk = np.clip(ps / (PI / 2), 0, 1); hw = .146 * np.cos(np.clip(ps, 0, PI / 2)) ** .75 * (1 - .24 * f ** 1.6) * (1 - .10 * s * (1 - s) * 4 + .02 * s)
    zs = 1.800; zt = 1.936 - .030 * f ** 2 - .040 * bk ** 2; x = np.sign(t) * hw * np.where(s > 0, 1, np.sin(an) ** .92); z = np.where(s > 0, zs - s * (zs - 1.560), zs + (zt - zs) * np.cos(an) ** .92)
    y = np.where(ps < 0, np.sin(ps) * .205, np.sin(ps) * .152) + f * (.062 * s ** .8 - .030 * np.cos(an) ** 2 * (s == 0)) ; y = y + bk ** 3 * (.050 * np.exp(-((z - 1.86) / .05) ** 2)); return np.stack([x, y, z], -1)


nu, nt = 56, 101; u = np.linspace(0, 1, nu)[:, None] ** 1.05; t = np.linspace(-1, 1, nt)[None]; P = hood(u, t); n = normals(P, (0, .01, 1.74)); n = np.where((n * unit(P - np.array([0, .01, 1.74]))).sum(-1, keepdims=True) < 0, -n, n); a = np.abs(t); lat = sm(a, .40, .62); sd_ = np.sign(t)
warp = .22 * np.sin(5 * u + 3 * a + .8 * sd_) + .12 * np.sin(11 * u - 4 * t); grow = sm(u, .04, .22) * (1 - .55 * sm(u, .86, 1))
crown = fold(a * 2.9 - 1.15 * u + warp * .7) * .030 + fold(a * 6.2 + 1.5 * u + warp + .2) * .010      # over the top: from the opening back to the seam
side_ = fold(u * 3.6 + .75 * a + warp * .8 + .11 * sd_) * .036 + fold(u * 8.0 - 1.1 * a + warp) * .012      # beside the face: long folds that fall to the shoulders
drape = fold((P[..., 2] - 1.56) / .092 + 1.1 * u + .16 * np.sin(6 * t)) * .024 * sm(u, .55, .85) * (1 - .6 * lat)
P = P + n * ((crown * (1 - lat) + side_ * lat * (.55 + .45 * sm(a, .5, .9)) + drape - .018) * grow)[..., None]; P = P - n * (.030 * sm(a, .88, .98) * sm(u, .22, .45))[..., None]; P[-1] = (P[-1] + P[-1, ::-1] * [-1, 1, 1]) / 2 * [0, 1, 1]; pin = np.exp(-((P[..., 2] - 1.655) / .055) ** 2) * sm(u, .30, .75); P[..., 1] -= .034 * pin * np.clip(P[..., 1] / .15, 0, 1); P[..., 0] *= 1 - .13 * pin; both_ = np.concatenate([P, P[-2::-1, ::-1]]); both_ = iron(both_); P = both_[:nu]; P[-1, :, 0] = 0; n = normals(P, (0, .01, 1.74))
face(P, np.stack(put(p.M2, *np.broadcast_arrays(.5 + .47 * t, .97 - .93 * u)), -1), n, "hood"); In = P[:16] - n[:16] * .008; face(In, np.stack(put(p.S2, *np.broadcast_arrays(.5 + .47 * t, .95 - .9 * np.linspace(0, 1, 16)[:, None])), -1), -n[:16], "lining"); tube(P[0] - n[0] * .004, .0068, p.M2, "hem", 8, 7)
# ---- its shoulders: cloth that piles up round the neck
th, q = np.linspace(-PI, PI, 97), np.linspace(0, 1, 30)[:, None]; R = np.interp(q, [0, .15, .42, .72, 1], [.112, .134, .142, .172, .212]); z = np.interp(q, [0, .15, .42, .72, 1], [1.664, 1.652, 1.592, 1.530, 1.488]) - .014 * np.cos(th[None]) * q - .018 * np.exp(-(th[None] / .5) ** 2) * q
f = fold(q * 2.7 + .34 * np.cos(th[None] + .5) + .16 * np.sin(2 * th[None]) + .06 * np.sin(5 * th[None]), 1.7) * .034 * (1 - .5 * q) + fold(th[None] * 1.75 + .9 * q + .2 * np.sin(3 * th[None]), 1.4) * .022 * sm(q, .40, .9) - .012; C = np.stack(np.broadcast_arrays((R + f) * np.sin(th[None]) * (1 + .15 * q), .030 - (R + f) * np.cos(th[None]) * (.99 - .12 * q), z + .3 * f), -1); C = iron(C, wrap=True); cn = np.broadcast_to(unit(np.stack([np.sin(th), -np.cos(th), .4 + 0 * th], -1))[None], C.shape)
face(C, np.stack(put(p.M2, *np.broadcast_arrays(.5 + .47 * th[None] / PI, .97 - .94 * q)), -1), cn, "cowl"); tube(C[-1] + [0, 0, .003], .0052, p.S3, "hem", 7, 6)
liner(p.S2, .094, .116, .158, (0, -.002, 1.762))
# ---- in the shadow: a half mask of black glass, broken off under the eyes; two cold lights
Zs = np.array([1.775, 1.745, 1.705, 1.660, 1.620, 1.585]); KEEL = [-.140, -.152, -.156, -.152, -.142, -.126]; XE = [.092, .092, .086, .072, .050, .022]; YE = [-.050, -.052, -.056, -.066, -.082, -.104]
def mask(s, z, off=0.0): s, z = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float)); it = lambda V: np.interp(z, Zs[::-1], np.array(V)[::-1]); a = np.abs(s); k = it(KEEL); return np.stack([np.sign(s) * it(XE) * (a * .82 + .18 * a ** .5 * a), k + (it(YE) - k) * a ** 1.35 - off, z], -1)
g = np.random.default_rng(8)
for sd in (1, -1):
    A_ = np.array([0, .17, .36, .56, .78, 1.0]); kk = np.linspace(0, 1, 7)[:, None]; zt = 1.750 + .024 * A_ + np.array([.008, -.006, .004, .010, -.004, .012]); zb = 1.590 + .092 * A_ ** 1.2; zz = zt[None] * (1 - kk) + zb[None] * kk; aa = np.broadcast_to(sd * A_[None], zz.shape).copy(); aa[1:-1, 1:-1] += g.normal(0, .035, (5, 4)); zz = zz.copy(); zz[1:-1, 1:-1] += g.normal(0, .006, (5, 4)); M = mask(aa, zz); UV = np.stack([.5 + sd * .46 * np.abs(aa).clip(0, 1), np.broadcast_to(.97 - .93 * kk, zz.shape)], -1); facets(M, UV, unit(M - np.array([0, -.02, 1.69])), p.M1, .0042, 11 + (sd > 0)); [tube(L_, .0016, p.S4, "edge", 4, 9) for L_ in (M[0] + [0, -.001, 0], M[:, -1])]
    for i, j, m in ((1, 2, 1), (3, 3, -1), (4, 1, 1)): tube(np.stack([M[i, j], M[i + 1, j], M[min(i + 2, 6), min(max(j + m, 0), 5)]]) + [0, -.0012, 0], np.array([.0010, .0009, .0003]), p.S4, "edge", 3, 9)
    k = np.linspace(-1, 1, 13); E = np.stack([sd * (.0395 + .0225 * k), -.1240 + .010 * (k + 1) ** 1.6 * .5, 1.7890 + .0115 * k + .0025 * (1 - k ** 2)], -1); tube(E, .0048 * (1 - np.abs(k) ** 2.2) ** .8 + .0002, p.S5, "eye", 8, 5)
zz = np.linspace(1.756, 1.588, 9); tube(mask(0 * zz, zz, .0012), .0018, p.S4, "edge", 4, 9)
# ---- the hem of flakes: laid like a crow's feathers from the brow down both sides, the greatest over the brow
hn_ = lambda u0, t0: (lambda i, j: (P[i, j], n[i, j]))(int(np.clip(round(u0 * (nu - 1)), 0, nu - 1)), int(np.clip(round((t0 + 1) / 2 * (nt - 1)), 0, nt - 1)))
k_ = 0
for row, ts, L0, w0, u0, li in ((1, np.linspace(-.86, .86, 16), .072, .0200, .15, .20), (0, np.concatenate([-np.linspace(.93, .07, 13), np.linspace(.07, .93, 13)]), .066, .0180, .045, .30)):
    for t0 in ts:
        c, m = hn_(u0, t0); at0 = abs(t0); back = unit(hn_(u0 + .12, t0)[0] - c); along = unit(hn_(u0, t0 * .92)[0] - c); k_ += 1; r_ = np.random.default_rng(200 + k_); big = 1 + .75 * math.exp(-(at0 / .16) ** 2) - .25 * at0; d = unit(back * .75 + along * (.75 if at0 > .1 else .0) + m * li * r_.uniform(.7, 1.3)); flake(c - d * .004 + m * .0075, d, m + back * -.25, L0 * big * r_.uniform(.88, 1.15), w0 * (.85 + .15 * big) * r_.uniform(.8, 1.2), .46, 300 + k_, notch=.17)
c, m = hn_(.03, 0); flake(c + m * .004 - Y_ * .004, unit([0, -.30, 1.0]), -Y_, .118, .0270, .55, 77, .0014); [flake(c + m * .003 + X_ * sg * .020, unit([sg * .42, -.16, 1.0]), unit([sg * .3, -1, 0]), .082, .0200, .5, 78 + sg, .0012) for sg in (1, -1)]; lathe([(.0135, -.004), (.0145, .002), (.0110, .0055), (.0100, .0045)], p.S1, c + [0, -.0085, .012], (0, -1, .25), 16); crystal(c + [0, -.0075, .012], unit([0, -1, .25]), .012, .0098, p.S5, 5, 7, .35, .02)
# ---- the broken crown: a band of steel behind the hood, blades of glass standing free in it
a = np.linspace(-1.45, 1.45, 41); cr = lambda x, o=0.0: np.array([(.150 + o) * math.sin(x), .014 + (.176 + o) * math.cos(x), 1.838 + .030 * math.cos(x)]); B = np.stack([np.array([cr(x, o_) + [0, 0, e] for x in a]) for e, o_ in ((.013, 0), (.007, .0045), (-.007, .0045), (-.013, 0))]); slab(B, .004, p.S1, "band", None, np.broadcast_to(np.stack([np.sin(a), np.cos(a), 0 * a], -1), B.shape))
for i, (x, L, w) in enumerate(((0, .375, .050), (-.42, .305, .043), (.42, .255, .042), (-.84, .335, .041), (.84, .190, .036), (-1.24, .195, .033), (1.24, .245, .034), (-.21, .20, .030), (.22, .23, .030), (-.63, .175, .027), (.64, .16, .027), (-1.05, .15, .025), (1.05, .135, .024))):
    o = unit([math.sin(x), math.cos(x), 0]); c = cr(x, .010 if i < 7 else .018); d = unit([.62 * math.sin(x), .30 + .22 * math.cos(x), 1.0]) if i < 7 else unit([.85 * math.sin(x), .62, .95]); flake(c - d * .030, d, o, L, w, .46, 500 + i, .0017 if i < 7 else .0013, notch=.10); 
    if i < 7: lathe([(.0100, -.004), (.0110, .004), (.0070, .0085), (0, .010)], p.S1, cr(x, .012 + w * .30), o, 10)
census(); end(views=[("front", (0, -1, .05)), ("tq", (.75, -1, .15)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, .02, 1.82), dist=2.0)
