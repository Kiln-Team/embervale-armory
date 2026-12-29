"""Blender (headless): the Dusk Swallow's second mesh (2026-12-29): make.py with new parts. make2.py -- <piece>      -> $GEAR_WORK/duskswallow/mesh2/src (glb, work; tex_src from tex.py stays as it was)
helm: a bird's head of its own (bird_()): narrow, drawn in at the nape, laid with rows of small feathers that run from the forehead back and down, as on the bird."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); OUT = (gear_paths.WORK + "/duskswallow/mesh2/src"); T = open(os.path.join(ME, "make.py"), encoding="utf8").read(); SPINE = T[T.index("    # ---- the spine between the wings: a slim blade"):T.index("    C, N_ = along_body([pi, pi, pi, pi], [1.385")]
for old, new in (('begin(os.path.join(ME, "fem") if FEM else ME, which)', 'begin(OUT + "/fem" if FEM else OUT, which)'), ("\nglobals()[which]()", ""),
    # ---- the chest: no long drops on breast, back and belly, no lines down the flanks; rows of laid feathers all round the waist; slimmer shoulders, feathers on the upper arm
    ("        for i in range(3): u = i / 2; z0, z1 = zt", "        for i in (): u = i / 2; z0, z1 = zt"), ("ip(k, [0, .90, 1], [.0110, .0105, .0020]), p.M1)\n    hw = ", "ip(k, [0, .90, 1], [.0085, .0080, .0020]), p.M1, rim=0)\n    hw = "), ("+ .045 * np.abs(x) ** 3 * k, ip(k, [0, .90, 1], [.0110, .0105, .0020]), p.M1)", "+ .045 * np.abs(x) ** 3 * k, ip(k, [0, .90, 1], [.0085, .0080, .0020]), p.M1, rim=0)"),
    (SPINE, "    belly()\n"),
    ("    for sd in (1, -1): lames(sd, ((.108, .176, .083, .092, 1.35), (.042, .128, .091, .102, 1.45), (-.070, .072, .062, .111, 1.55)), p.M1, rim=.0030)", "    shoulders()")): assert T.count(old) == 1, old; T = T.replace(old, new)
__file__ = os.path.join(ME, "make.py"); exec(compile(T, __file__, "exec"))
import shapes

# ---------------------------------------------------------------- a bird's head
HZ = [1.540, 1.600, 1.640, 1.680, 1.720, 1.760, 1.795]; HX = [.0980, .0835, .0830, .0890, .0985, .1045, .1040]; HF = [.0440, .0560, .0800, .0990, .1185, .1310, .1290]; HB = [.1260, .1080, .1060, .1110, .1215, .1310, .1330]; HT = .090


def radii(z):
    z = np.asarray(z, float); q = np.clip((z - HZ[-1]) / HT, 0, 1); s = np.sqrt(np.clip(1 - q ** 2.15, 0, 1)); w = np.clip(z, HZ[0], HZ[-1]); return pch(w, HZ, HX) * s, pch(w, HZ, HF) * s, pch(w, HZ, HB) * s


def bird_(a, z, off=0., keel=0.):
    """a point of the bird's head: a = 0 in front, + to the wearer's left (as kit3's head)"""
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); rx, rf, rb_ = radii(z); q = np.clip((z - HZ[-1]) / HT, 0, 1); ry = np.where(np.cos(a) > 0, rf, rb_); m = keel * np.exp(-(a / .42) ** 2)
    return np.stack([(rx + off) * np.sin(a), -(ry + off + m) * np.cos(a), z + off * q], -1)


def inside(P): rx, rf, rb_ = radii(P[..., 2]); return np.hypot(P[..., 0] / np.maximum(rx, 1e-6), P[..., 1] / np.maximum(np.where(P[..., 1] < 0, rf, rb_), 1e-6)) - 1 + 9 * (P[..., 2] > HZ[-1] + HT)
def out_of(P): e = 5e-4; g = np.stack([inside(P + np.eye(3)[i] * e) - inside(P - np.eye(3)[i] * e) for i in range(3)], -1); return unit(np.clip(g, -400, 400) + 1e-9)


PIV = lambda th: np.stack([0 * th, np.interp(th, [.25, 1.25], [-.235, -.165]), np.interp(th, [.25, 1.25], [1.605, 1.775])], -1)      # every row lies in a plane through a line in front of the head, at the beak's root for the forehead, before the throat for the neck: close there, wide at the nape


def ring_(th, ph):
    """th: how steep the row's plane stands (radians), ph: the way round it (0 = in front / below, pi = behind / above)"""
    th, ph = np.broadcast_arrays(np.asarray(th, float), np.asarray(ph, float)); t = np.array([0 * th, np.cos(th), np.sin(th)]).transpose(*range(1, th.ndim + 1), 0); far = np.linspace(.02, .50, 200); v0 = PIV(th); q = v0[..., None, :] + t[..., None, :] * far[:, None]; i = inside(q) < 0; f0 = far[np.argmax(i, -1)]; f1 = far[len(far) - 1 - np.argmax(i[..., ::-1], -1)]; c = v0 + t * ((f0 + f1) / 2)[..., None]
    d = X_ * np.sin(ph)[..., None] - t * np.cos(ph)[..., None]; lo, hi = np.zeros(th.shape), np.full(th.shape, .30)
    for _ in range(26): m = (lo + hi) / 2; k = inside(c + d * m[..., None]) < 0; lo, hi = np.where(k, m, lo), np.where(k, hi, m)
    return c + d * lo[..., None]


def small_feather(c, d, n, L, w, place, lift=.0030, thick=.0024, cup=5., bend=0.):
    """one laid feather: vane, shaft and a turned-down edge in one skin, its tip clear of the next row"""
    d = unit(d); n = unit(n - d * n.dot(d)); s = np.cross(d, n); k = np.array([0, .30, .58, .78, .92, 1.]); W = w * np.array([.72, .96, 1., .84, .50, .06]); x = np.array([-1, -.90, -.45, 0, .45, .90, 1.]); m = W[:, None] * x
    h = -cup * m ** 2 + .0010 * np.exp(-(x / .22) ** 2) - thick * (np.abs(x) > .95) + (lift * k ** 1.4 - bend * k ** 2)[:, None]; h[-1] -= thick * .9
    G = np.asarray(c) + d * (L * k)[:, None, None] + s * m[..., None] + n * h[..., None]; face(G, np.stack(put(place, *np.broadcast_arrays((.5 + .47 * x)[None], (.98 - .96 * k)[:, None])), -1), np.broadcast_to(n, G.shape), "small feather")


def helm():
    """helm of the second mesh"""
    shapes.head = bird_; shapes.hn = out_of; head = bird_; hn = out_of
    # ---- under the feathers: a dark cap down to the neck, closed inside with the neck's cloth
    a = L01(-pi, pi, 49); k = L01(0, 1, 22)[:, None]; z = HZ[-1] + HT * .998 - (HZ[-1] + HT * .998 - 1.575) * k ** 1.25; P = bird_(a[None], z, -.0025 - .005 * np.clip((1.66 - z) / .04, 0, 1)); P[0] = P[0].mean(0); face(P, sq(22, 49, p.S4), unit(P - np.array([0, 0, 1.74])), "cap")
    k = L01(0, 1, 8)[:, None]; SH = body_kit.SH; zz = 1.595 - .058 * k; r = [np.interp(zz, SH[:, 0], SH[:, j]) for j in (1, 2, 3)]; P = np.stack([(r[0] + .002 - .012 * k) * np.sin(a), r[2] - (r[1] + .002 - .012 * k) * np.cos(a), zz + 0 * a], -1); face(P, sq(8, 49, p.S4), np.broadcast_to(nr(a), P.shape), "neck")
    # ---- the mask: smooth and dark round eyes and beak, drawn out to a point behind the eye
    x = L01(-1, 1, 41)[None]; k = L01(0, 1, 11)[:, None]; up, dn = 1.803 + .032 * np.abs(x) ** 1.2, 1.727 + .105 * np.abs(x) ** 1.5; up = np.maximum(up, dn + .003)
    M = bird_(x * 1.50, up - (up - dn) * k, .0085 + .0035 * np.sin(k * pi) ** 2, .004); n = out_of(M); slab(M, .0045, p.M1, "plate", None, n); tube(hoop(M) + hoop(n) * .0004, .0024, p.S1, "rim", 6, 8)
    masked = lambda P: (lambda a, z: (np.abs(a) < 1.42) & (z < 1.795 + .032 * np.abs(a / 1.5) ** 1.2) & (z > 1.735 + .105 * np.abs(a / 1.5) ** 1.5))(np.arctan2(P[..., 0], -P[..., 1]), P[..., 2])
    # ---- rows of small feathers, forehead to neck; each row covers the root of the one below it
    TH = [1.44]; 
    while TH[-1] > -.16: TH.append(TH[-1] - .078)
    c0 = 0
    for i, t in enumerate(TH):
        q = L01(0, TAU, 721); R = ring_(t, q); ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]; away = np.linalg.norm((R - PIV(np.array(t)))[:, 1:], axis=1); size = np.clip(away * .092, .0115, .0245); dens = np.r_[0, np.cumsum(np.diff(ln) / ((size[1:] + size[:-1]) / 2))]; m = max(int(round(dens[-1])), 6); u = (np.arange(m) + .5 * (i % 2)) / m * dens[-1]; ph = np.interp(u, dens, q); w = np.interp(ph, q, size)
        C = ring_(t + 0 * ph, ph); D = ring_(t - .02 + 0 * ph, ph) - C; N_ = out_of(C); step = np.linalg.norm(D, axis=1) / .02 * .078
        for j in range(m):
            if step[j] < .5 * w[j] and i % 2 or step[j] < .0015 or step[j] > .06 or abs(float(inside(C[j]))) > .02: continue
            if C[j, 2] < 1.548 or C[j, 1] < -.050 and 1.79 < C[j, 2] < 1.874 or masked(C[j] + unit(D[j]) * w[j] * .5): continue
            L = np.clip(step[j] * 1.95, w[j] * 1.15, w[j] * 2.3) * rng.uniform(.93, 1.08); d = unit(D[j]) + np.cross(N_[j], unit(D[j])) * rng.normal() * .045; e = C[j] + unit(D[j]) * L; e2 = out_of(e[None])[0]; short = e[2] < 1.567 and e[1] < .0
            if short: continue
            bend = max(float((e - ring_near(e)).dot(e2)), 0)
            small_feather(C[j] + N_[j] * .0008, d, N_[j], L, w[j] * .60, p.M2, lift=.0028 + .0016 * (t < .15), bend=bend); c0 += 1
    print("KIT small feathers", c0)
    for i, z in reversed(list(enumerate(np.arange(1.801, 1.876, .0098)))):      # the forehead: they begin at the beak and run up and back, the front row on top
        rx, rf, _ = radii(z); m = 9 - i % 2 if z < 1.86 else 7 - i % 2; A_ = (np.arange(m) - (m - 1) / 2) * .0172; A_ = np.arctan2(A_ / rx, np.sqrt(np.clip(1 - (A_ / rx) ** 2, .05, 1))); C = bird_(A_, z + .012 * np.abs(A_) ** 1.5); D = bird_(A_ * 1.10, z + .004 + .012 * np.abs(A_) ** 1.5) - C; N_ = out_of(C)
        for j in range(m): e = C[j] + unit(D[j]) * .024; e2 = out_of(e[None])[0]; small_feather(C[j] + N_[j] * .0008, D[j], N_[j], .024 * rng.uniform(.94, 1.06), .0108, p.M2, lift=.0024, bend=max(float((e - ring_near(e)).dot(e2)), 0)); c0 += 1
    # ---- the beak: broad at its root, sharp, a little hooked; it opens along a line that runs back under the eye
    s = L01(0, 1, 17); q = L01(-1, 1, 17); W = .0330 * (1 - s) ** .85 * (1 - .12 * np.sin(s * pi)) + .0004; top = 1.7760 - .028 * s ** 1.5 - .018 * s ** 5; mid = 1.7360 - .003 * s - .019 * s ** 4; y = -.118 - .106 * s
    def half(hi, place):
        b = q * pi / 2; si, co = np.sign(b) * np.abs(np.sin(b)) ** .9, np.abs(np.cos(b)) ** .85; H = (hi - mid)[:, None] * (.60 * co + .40 * np.clip(1 - np.abs(q) * 1.6, 0, 1) ** 1.2); P = np.stack([W[:, None] * si, np.broadcast_to(y[:, None], (17, 17)), mid[:, None] + H], -1); face(P, np.stack(put(place, *np.broadcast_arrays((.5 + .47 * q)[None], (.98 - .96 * s)[:, None])), -1), np.stack([si * W[:, None], 0 * H - .001, H], -1) + 1e-6, "beak"); return P
    A_ = half(top, p.BEAK); half(mid - .021 * (1 - s) ** .7 - .0004, p.BEAK)
    for j in (0, -1): tube(A_[:, j], .0019 * ip(s, [0, .8, 1], [1, .8, .3]), p.S2, "lip", 6, 8)
    for sd in (1, -1):
        lathe([(.0040, -.002), (.0038, .0010), (.0020, .0002), (0, -.0010)], p.S2, np.array([sd * .0125, -.1400, 1.7715]), (sd * .7, -.35, .8), 10)
    # ---- the eyes: as they were
    for sd in (1, -1):
        t = L01(0, 1, 17); xx = .27 + .62 * t; z = 1.7740 + .030 * t; at_ = lambda e, o: head(sd * xx, z + e * .0076 * np.sin(pi * np.clip(t, .02, .98) ** .8) ** .75, .0150 + o, .004); E_ = np.stack([at_(e, .0020 * (1 - e * e)) for e in (1, .5, 0, -.5, -1)]); face(E_, sq(5, 17, p.S5), hn(E_), "eye"); tube(at_(-1.22, .0008), .0028 * ip(t, [0, .2, .8, 1], [.6, 1, 1, .5]), p.S1, "lid", 6, 8)
        C, N_ = along_head([sd * .09, sd * .42, sd * .88, sd * 1.42], [1.766, 1.796, 1.826, 1.846], [.0175, .0175, .0160, .0150], 19); quill(C, N_, .0115, p.M2, ([0, .14, .45, .8, 1], [.10, .75, 1, .66, 0.]), thick=.0090, border=.0026, bead=.0012, crown=.0032, shaft=.0010)
        # ---- two long feathers sweep from the brow over the temple, their ends clear of the nape
        for i, (Aa, Zz, w, lift) in enumerate((([.62, 1.10, 1.62, 2.12, 2.58], [1.838, 1.846, 1.838, 1.818, 1.794], .0150, .024), ([.58, 1.12, 1.72, 2.28, 2.74], [1.856, 1.866, 1.862, 1.848, 1.830], .0160, .030))):
            q = L01(0, 1, 25); C, N_ = along_head([sd * x for x in Aa], Zz, .0085 + .0020 * i + lift * q ** 3.0, 25); quill(C, N_, w, p.M2, ([0, .10, .34, .66, .87, 1], [.20, .62, 1, .90, .50, 0.]), thick=.0048, border=.0032)
    # ---- the knot at the back and the two long tail feathers: as they were
    for sd in (1, -1):
        C = spline([(sd * .014, .138, 1.812), (sd * .040, .190, 1.828), (sd * .078, .262, 1.808), (sd * .118, .336, 1.742), (sd * .150, .392, 1.640), (sd * .168, .420, 1.520)], 31); T = unit(np.gradient(C, axis=0)); n = unit(np.cross(T, unit(np.array([sd * 1., -.25, .10])))); n = n * np.sign((n * np.array([0, .5, 1.])).sum(-1, keepdims=True)); n = unit(n + X_ * sd * .75); quill(C, n, .0215, p.M2, ([0, .06, .22, .45, .75, .92, 1], [.42, .55, .95, 1, .70, .34, 0.]), thick=.0072, border=.0042, bead=.0022, crown=.0042, cup=6., shaft=.0026)
    lathe([(.024, -.020), (.024, .002), (.021, .009), (.012, .012), (0, .011)], p.COP, (0, .140, 1.812), (0, 1, .25), 22); lathe([(.0100, .006), (.0100, .012), (.006, .016), (0, .017)], p.M1, (0, .140, 1.812), (0, 1, .25), 14)

    def neck(c):
        if c.y > .175: return {"j017": 1.}
        u = float(sm(c.z, 1.56, 1.665)); low = float(sm(c.z, 1.55, 1.48)); return {j: v for j, v in {"j017": u, "j016": (1 - u) * (1 - low), "j015": (1 - u) * low}.items() if v > 0}
    end(views=V4, target=(0, .06, 1.75), dist=2.9, weight=neck)


def ring_near(P):
    """the point of the head's surface under or over P"""
    n = out_of(P[None])[0]; t = np.linspace(-.06, .06, 121); i = inside(P + n * t[:, None]) < 0; return P + n * (t[i].max() if i.any() else 0.)


# ---------------------------------------------------------------- plates of laid feathers for arm, thigh, shin and belly
def laid(f, rows, off, L, place, lift=.0045, thick=.0030, cup=4., slim=1.12, hem=0.):
    """rows of feathers on the surface f(U, V, O): rows = (v of the roots, how many across, from u, to u); every row lies on the one below it, the tips stand clear: real steps. L = their length in v"""
    for i, (v, m, u0, u1) in enumerate(rows):
        u = u0 + (u1 - u0) * (np.arange(m) + .5) / m; g = lambda du, dv, o: f(u + du, v + dv + 0 * u, off + o); C = g(0, 0, 0); E_ = g(0, L, 0); N_ = unit(g(0, L * .3, .004) - g(0, L * .3, 0)); w = np.linalg.norm(g(.5 * (u1 - u0) / m, L * .4, 0) - g(-.5 * (u1 - u0) / m, L * .4, 0), axis=1) * .5 * slim
        for j in range(m):
            d = E_[j] - C[j]; ln = np.linalg.norm(d); k = np.array([0, .30, .58, .78, .92, 1.]); under = f(u[j] + 0 * k, v + L * k, off + 0 * k); n = unit(N_[j] - unit(d) * N_[j].dot(unit(d))); s = np.cross(unit(d), n); W = w[j] * np.array([.42, .90, 1., .84, .50, .06]); x = np.array([-1, -.92, -.45, 0, .45, .92, 1.]); m_ = W[:, None] * x
            h = -cup * m_ ** 2 + .0014 * np.exp(-(x / .20) ** 2) - thick * (np.abs(x) > .95) + (lift * k ** 1.2 - .0026 * np.clip(1 - k / .55, 0, 1))[:, None]; h[-1] -= thick * .9
            G = under[:, None] + s * m_[..., None] + n * h[..., None]; face(G, np.stack(put(place, *np.broadcast_arrays((.5 + .47 * x)[None], (.98 - .96 * k)[:, None])), -1), np.broadcast_to(n, G.shape), "laid feather")


def under(f, o, place, v0=0., v1=1., u=33, v=11): P = f(L01(0, 1, u)[None], v0 + (v1 - v0) * L01(0, 1, v)[:, None], o); n = unit(f(L01(0, 1, u)[None], v0 + (v1 - v0) * L01(0, 1, v)[:, None], o + .01) - P); slab(P, .0032, place, "under plate", None, n); return P, n
def bound(P, r=.0026): tube(P, r, p.S1, "rim", 7, 8)
def keel(f, u, v0, v1, off, w): C, N_ = along(f, [u, u, u], [v0, (v0 + v1) / 2, v1], [off, off + .0015, off], 17); quill(C, N_, w, p.M1, ([0, .08, .35, .75, 1], [.55, .85, 1, .62, 0.]), thick=.0060, border=.0030, crown=.0050, shaft=0.)


def belly():
    f = lambda U, V, O: at_body(pi * (2 * np.asarray(U) - 1), 1.392 - .300 * np.asarray(V), O); laid(f, [(v, 24, .5 / 24 * (i % 2), 1 + .5 / 24 * (i % 2)) for i, v in reversed(list(enumerate((.0, .12, .24, .36, .48, .60, .69))))], .0100, .265, p.M1, lift=.0062, thick=.0026, cup=3.)


def shoulders():
    for sd in (1, -1):
        f = on_shoulder(sd, .030, .182, .0790, .0860, 1.50); P = f(L01(0, 1, 25)[None], L01(0, .92, 7)[:, None], 0.); n = unit(f(L01(0, 1, 25)[None], L01(0, .92, 7)[:, None], .01) - P); slab(P, .0032, p.M1, "under plate", None, n); laid(f, [(v, 7 - i % 2, .02 + .06 * (i % 2), .98 - .06 * (i % 2)) for i, v in reversed(list(enumerate((.10, .36, .62))))], .0024, .44, p.M2, lift=.0060, thick=.0034)
        lames(sd, ((-.066, .064, .056, .0985, 1.55),), p.M1, rim=.0028)


def hands():
    """the bracer: close to the arm, four rows of feathers that step over one another, a bright ridge along its middle"""
    ax = lambda t0, t1: arm_ax(t0, t1); f = on_limb(ax(.235, .010), S.OUT, S.SIDE, 0, 1.75); wrap(ax(.226, .020), S.OUT, S.SIDE, math.pi, 1.45, .0050, p.S3, 9, 21, belly=.001, rimr=.0020)
    P, n = under(f, .0060, p.M1); bound(P[0]); bound(P[-1]); laid(f, [(v, 7 - i % 2, .02 + .05 * (i % 2), .98 - .05 * (i % 2)) for i, v in reversed(list(enumerate((.03, .24, .45, .66))))], .0078, .32, p.M2); keel(f, .5, -.05, .93, .0150, .0095); hand_lames(3, p.M1, rim=.0022); end()


def legs():
    """the thighs: three rows of broad feathers under the belt's skirt, slimmer than the old plate"""
    from trousers import trousers
    ax, zk, dirn = trousers(); F_, D_ = S.F, S.S; f = on_limb(thigh_ax(.82, .16), F_, D_, .30, 1.25); P, n = under(f, .0030, p.M1, .03, .86); bound(P[-1], .0022)
    laid(f, [(v, 5 - i % 2, .03 + .07 * (i % 2), .97 - .07 * (i % 2)) for i, v in reversed(list(enumerate((.02, .22, .42, .62))))], .0050, .33, p.M2, lift=.0055, thick=.0034)
    r0 = knee(p.M1, wide=.92, tall=.056, off=.0045, keel=.020); K_ = np.array(S.KNEE); f_, u_ = np.array(F_), np.array(S.D); quill(spline([K_ + f_ * (r0 + .019) - u_ * .050, K_ + f_ * (r0 + .0285), K_ + f_ * (r0 + .024) + u_ * .040, K_ + f_ * (r0 + .008) + u_ * .074], 13), f_, .0165, p.M2, ([0, .15, .5, .8, 1], [0, .62, 1, .6, 0.]), thick=.0050); end()


def feet():
    """the greave: rows of feathers on both sides of a bright ridge, close to the shin"""
    ax = lambda z0, z1: shin_ax(z0, z1); wrap(ax(.440, .135), S.Y, S.X, math.pi, 1.50, .0050, p.S3, 12, 23, belly=.001, rimr=.0020)
    for z in (.375, .285, .195): coil(ax(.440, .120), S.Y, S.X, math.pi - 1.55, math.pi + 1.55, (.440 - z) / .32, (.440 - z) / .32, .0065, .0095, p.S3, n=30); c = shin_at(z, math.pi, .0110); lathe([(.0085, -.001), (.0080, .003), (.0045, .0045), (0, .0045)], p.S1, c, shin_n(math.pi), 12)
    f = on_limb(ax(.462, .105), S.Y, S.X, 0, 1.68); P, n = under(f, .0050, p.M1); bound(P[0], .0030); bound(P[-1])
    laid(f, [(v, 7 - i % 2, .02 + .05 * (i % 2), .98 - .05 * (i % 2)) for i, v in reversed(list(enumerate((.02, .18, .34, .50, .66))))], .0068, .27, p.M2, lift=.0050); keel(f, .5, -.015, .92, .0145, .0110)
    for i in range(4): y0, y1 = .024 - .040 * i, -.040 - .040 * i; g = on_limb(foot_ax(y0, y1), S.Z, S.X, 0, (1.50, 1.52, 1.50, 1.42)[i], 1.); U = L01(0, 1, 21)[None]; V = L01(0, 1, 5)[:, None]; bow = .20 * np.cos((U - .5) * pi) ** 2; Q = g(U, V * (1 + bow), .0050 + .0017 * (3 - i)); n = unit(g(U, V, .02) - g(U, V, .01)); slab(Q, .0038, p.M1, "lame", None, n); tube(Q[-1], .0022, p.S1, "rim", 6, 8)
    tip = min((S.half.ray_cast(Vector((x, -.45, .030)), Vector((0, 1, 0)))[0] or Vector((0, -.19, 0))).y for x in (-.172, -.180, -.165)); y0 = -.150; A_ = L01(-1.62, 1.62, 25); R, D = round_limb(lambda k: Vector((-.174, y0, .020)), [0, 0, 0], S.Z, S.X, A_); R = R[1] + .0045; ph = L01(0, np.pi / 2, 11)[:, None]; L_ = y0 - tip + .020; P = np.array([-.174, y0, .020]) + D[None] * (R[None] * np.cos(ph) ** .72)[..., None]; P[..., 1] = y0 - L_ * np.sin(ph) ** .9; P[..., 2] = np.maximum(P[..., 2], .006); n = unit(D[None] * np.cos(ph)[..., None] + np.array([0, -1, 0]) * np.sin(ph)[..., None]); slab(P, .0045, p.M1, "cap", None, n); tube(np.concatenate([P[:, 0], P[::-1, -1]]), .0024, p.S1, "rim", 5, 10); end()


if __name__ == "__main__": globals()[which]()
