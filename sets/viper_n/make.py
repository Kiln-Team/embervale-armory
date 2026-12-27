"""python viper_n/make.py chest|hood : the Sunscale Viper in real scales (no Blender). Chest: out come the printed diamonds, the flat belly bands with their neon tubes and the shoulder plates' rims; in come single scales with keel
and thickness, laid row over row like a snake's (great ones beside the belly, small ones towards the spine, golden diamonds counted out scale by scale), broad belly shields, and shoulder plates that end in great scales.
-> glb/<piece>_rigged.glb, tex_src/<piece>"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit import *  # noqa
import places
which = sys.argv[1] if len(sys.argv) > 1 else ""; LIGHT = np.array([.42, 1.40, .10])
G1 = (lin(.05, .14, .065), lin(.125, .37, .17), lin(.40, .63, .25)); G2 = (lin(.045, .12, .065), lin(.095, .30, .15), lin(.28, .52, .21)); G3 = (lin(.035, .08, .05), lin(.06, .18, .105), lin(.17, .35, .17)); OLIVE = (lin(.10, .13, .05), lin(.28, .36, .12), lin(.52, .55, .22)); SUN = (lin(.22, .16, .04), lin(.62, .48, .15), lin(.90, .77, .38)); IVORY = (lin(.33, .28, .16), lin(.74, .67, .46), lin(.92, .87, .70))
TONES = dict(a=G1, b=G2, c=G1, d=G3, e=OLIVE, f=SUN, g=SUN)


def skin_paint(q, p, n):
    g = fbm(np.stack([q[..., 0], q[..., 1], 0 * q[..., 0]], -1), .004, 0, 3); return dict(col=DARKSKIN * (.45 + .9 * g)[..., None], rough=.62 + .3 * (g - .5), metal=0 * g, emit=np.zeros(p.shape), bump=.0003 * g)


class Scute:
    """a belly shield: x across (-1..1), y down (0 under the one above .. 1 its free edge); bent round the body by the caller"""
    def __init__(s, seed, glow=False): s.seed, s.glow, s.off = seed, glow, np.random.default_rng(seed).uniform(0, 9, 3)
    def flat(s, x, y, fine):
        """where across, how far down (parts of the width / height), how high (metres)"""
        ax = np.clip(np.abs(x), 0, 1); over = np.clip(y - 1, 0, 1) / .25; side = np.maximum(np.abs(x) - 1, 0) / .2; yy = np.minimum(y, 1); down = yy * (1 - .30 * ax ** 3.2 * sm(yy, 0, 1)); z = .0030 + .0062 * yy ** 1.5 * (1 - .55 * ax ** 6) + .0016 * bell(yy - .93, .07) - .0052 * over - .0045 * side - .003 * ax ** 8
        z = z + .0016 * np.maximum(1 - ax / .07, 0) * sm(yy, .1, .4)
        if fine: g = np.stack([x * .08, yy * .05, 0 * x], -1) + s.off; z = z + .00055 * np.sin(yy * 46 + 3 * noise(g, .02, 1) + 6 * ax ** 2) * sm(yy, .2, .5) * sm(yy, .98, .85) + .0011 * (fbm(g, .012, 0, 4) - .5) - .0012 * bell(yy - .82 + .05 * noise(g, .01, 2), .018) * sm(noise(g, .03, 3), .45, .6)
        return x, down, z
    def paint(s, q, p, n):
        x, y = q[..., 0], q[..., 1]; ax = np.clip(np.abs(x), 0, 1); g = np.stack([x * .08, y * .05, 0 * x], -1) + s.off; big, fine = fbm(g, .025, 0, 3), fbm(g, .0035, 1, 3); st = noise(g * [8, 1, 1], .02, 2); D, M_, L_ = IVORY; k = np.clip(.45 + .30 * sm(y, .4, .95) + .9 * (big - .5) + .3 * (fine - .5) + .12 * (st - .5), 0, 1); c = mixc(D, M_, sm(k, 0, .5)); c = mixc(c, L_, sm(k, .5, 1))
        e = sm(ax + .10 * (big - .5), .74, .99); c = mixc(c, mixc(G1[1], OLIVE[1], big), .88 * e); c = mixc(c, D * .7, .5 * bell(np.sin(y * 46 + 3 * noise(g, .02, 1) + 6 * ax ** 2) + 1, .35) * sm(y, .2, .5)); c = mixc(c, L_, .5 * bell(y - .95, .04)); c = np.where((y > 1.001)[..., None], D * .55, c)
        ao = .16 + .84 * sm(y, .26, .56); c = c * ao[..., None]; em = np.zeros(p.shape)
        if s.glow: em = (bell(y - .315, .030) * sm(ax, .80, .55) * (.5 + .5 * sm(big, .35, .6)))[..., None] * LIGHT * 1.15
        return dict(col=c, rough=np.clip(.40 + .5 * (fine - .5) + .2 * (1 - ao), .15, .9), metal=0 * x, emit=em)


def tones(rng, d, belly):
    """d: steps from the middle of a diamond, counted in scales"""
    if d <= 1: return "fg"[rng.integers(2)]
    if d == 2: return "d"
    if belly and rng.random() < .55: return "e"
    return "aabbc"[rng.integers(5)] if rng.random() > .10 else "e"


def chest():
    ROOM = cloak_room("viper")
    p = Piece(ME, "chest"); R = places.CHEST; m1, s1, s2, s5 = (p.region(R[k]) for k in ("M1", "S1", "S2", "S5")); at = lambda *k: np.isin(p.part, k)
    has = lambda i: p.mid[p.part == i]; torso = at(28, 43); lames_ = [(3, -1), (2, -1), (6, -1), (5, -1), (9, -1), (8, -1), (13, -1), (12, -1), (105, 1), (115, 1)]; tass = [24, 26, 29, 32, 35, 36, 99, 101, 104, 107, 110, 113]
    assert m1[torso].mean() > .85
    # ---- designs
    p.D["skin"] = flat_design(.10, .10, skin_paint)
    for i, (k, t) in enumerate(TONES.items()): p.D["s" + k] = Scale(.040, .0165, t, 20 + i, glow=None).design(C3, FINE_ROWS, 1.9)
    for i, (k, t) in enumerate(TONES.items()):
        if k in "bdf": p.D["m" + k] = Scale(.040, .0165, t, 20 + i).design(C3, np.array([0, .55, 1.]), 1.0)
        if k not in "cg": p.D["b" + k] = Scale(.062, .0245, t, 40 + i, dome=.20, keel=.07, lift=.13, thick=.0042, hidden=.38, metal=.18).design(C7, np.array([0, .25, .5, .72, .9, 1.]), 1.55)
    # ---- what goes, what turns into dark skin between the scales
    glow_tubes = s5 & (np.abs(p.mid[:, 0]) < .09) & (p.mid[:, 1] < -.06) & (p.mid[:, 2] > 1.10) & (p.mid[:, 2] < 1.52); belly = s2 & (np.abs(p.mid[:, 0]) < .08) & (p.mid[:, 1] < -.07) & (p.mid[:, 2] > 1.06) & (p.mid[:, 2] < 1.51); rims = s1 & at(53, 54, 58, 59, 63, 64, 67, 73, 76, 1, 4, 7, 11, 108, 114, 40, 41, 47, 89, 23, 25, 27, 31, 33, 39, 98, 100, 102, 106, 109, 112); nrm = np.cross(p.C[:, 1] - p.C[:, 0], p.C[:, 2] - p.C[:, 0]); inside = at(28) & ((unit(nrm) * unit((p.mid - [0, .03, 0]) * [1, 1, 0])).sum(1) < -.3); p.gone |= belly | rims | glow_tubes | inside
    print("N out: belly", belly.sum(), "rims", rims.sum(), "light", glow_tubes.sum())
    V = {k: p.C[at(k)] for k, _ in lames_}; VT = p.C[torso]; VA = {k: p.C[at(k)] for k in tass}; tor = Caster(VT); rng = np.random.default_rng(6); AX = np.array([0, .03, 0]); out = lambda th: np.stack([np.sin(th), -np.cos(th), 0 * np.asarray(th)], -1)
    # ---- the torso, row over row
    p.weights_of(torso); n = 0; hz = 1.30; th = np.linspace(.36, np.pi, 400); q, _, ok = tor(AX + Z_ * hz, out(th)); q = q[ok]; th = th[ok]; arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; wid = lambda a: np.interp(a / arc[-1], [0, .35, .7, 1], [.0335, .030, .0245, .0225]); cols = [0.]
    while cols[-1] < arc[-1]: cols.append(cols[-1] + wid(cols[-1]))
    cols = np.array(cols) * arc[-1] / cols[-1]; z = [1.512]
    while z[-1] > 1.150: z.append(z[-1] - np.interp(z[-1], [1.12, 1.36, 1.50], [.0235, .0215, .0150]))
    for sd in (1, -1):
        for i, zz in enumerate(z):
            for j in range(len(cols) - 1):
                a = cols[j] + (.5 * (cols[j + 1] - cols[j]) if i % 2 else 0); t = np.interp(a, arc, th); w_ = wid(a)
                if j == 0 and i % 2 == 0 and sd == -1 and False: continue
                P, N, ok = tor(AX + Z_ * zz, out(sd * t));
                if not ok: continue
                lean = .30 * np.exp(-a / .09) * sd; T_ = unit(-Z_ + np.array([np.cos(sd * t), np.sin(sd * t), 0]) * lean); back_ = t > 1.9
                u, v = j + .5 * (i % 2), i; d = min(abs(v - (v0 + 9 * r)) / 1.0 * .5 + abs(u - (3.5 + 6.5 * c)) for c in range(4) for r in range(-1, 4) for v0 in [4 + 4.5 * (c % 2)]); d = 0 if d < .8 else 1 if d < 1.55 else 2 if d < 2.3 else 3
                step = np.interp(zz, [1.12, 1.36, 1.50], [.0235, .0215, .0150]); sc = np.array([w_ * 1.10 / .033, step * 1.80 / .040 * rng.uniform(.96, 1.06), .55 if back_ else 1.0]); X = frame(N + rng.normal(size=3) * .035, T_ + rng.normal(size=3) * .04); p.put("m" + "ffdb"[d] if back_ else "s" + tones(rng, d, j < 1), X, P + N * .0006, 1.0, None, sc); n += 1
    print("N torso scales", n)
    # ---- belly shields: a neck of narrow ones, broader to the belt, each over the next
    zb = np.linspace(1.500, 1.085, 12); half = np.interp(np.arange(11), [0, 3, 7, 10], [.056, .066, .078, .074]); ext = np.array([-1.2, -1, -.82, -.55, -.27, 0, .27, .55, .82, 1, 1.2]); rows = np.array([0, .30, .60, .86, 1., 1.25]); mid_front = Caster(p.C[(at(43) | at(42)) & (p.mid[:, 1] < 0)])
    xs = np.linspace(-.13, .13, 27); zs = np.linspace(1.03, 1.515, 25); PX, PZ = np.meshgrid(xs, zs); Q, _, ok = mid_front(np.stack([PX, 0 * PX, PZ], -1), -Y_); y = np.where(ok, Q[..., 1], np.nan)
    for j in range(len(xs)): g = ~np.isnan(y[:, j]); y[:, j] = np.interp(zs, zs[g], y[g, j])
    y = nd.gaussian_filter(y, 1.2); base = lambda x, z_: nd.map_coordinates(y, [(np.asarray(z_) - zs[0]) / (zs[1] - zs[0]), (np.asarray(x) - xs[0]) / (xs[1] - xs[0])], order=1, mode="nearest")
    def surf_of(sc, k):
        z0, H, W = zb[k], (zb[k] - zb[k + 1]) * 1.42, half[k]
        def surf(q, fine=True):
            x, d, h = sc.flat(q[..., 0], q[..., 1], fine); X = np.clip(x, -1.03, 1.03) * W; Z = z0 - d * H; e = .002; nx = (base(X + e, Z) - base(X - e, Z)) / (2 * e); bulge = .007 * (1 - (X / .085) ** 2).clip(0, 1); return np.stack([X + nx * (h + bulge), base(X, Z) - (h + bulge) - .0015, Z], -1)
        return surf
    for k in range(11): sc = Scute(60 + k, k in (1, 2, 3, 4)); A, B = np.meshgrid(rows, ext, indexing="ij"); par = np.stack([B, A], -1); f = surf_of(sc, k); P = f(par, False); uv = np.stack([B * half[k], -A * .05], -1); p.D["belly%d" % k] = Design(P, uv, sheet(len(rows), len(ext)), par, f, sc.paint, 1.25, -Y_); p.lay.append(("belly%d" % k, np.eye(3), np.zeros(3), 1.0, [p.w(x) for x in p.D["belly%d" % k].P], None))
    # ---- shoulder plates: small scales above, great ones over the edge
    for (k, sd) in lames_:
        tri = at(k) & m1; c = Caster(V[k]); m = np.array([sd, 1, 1]); p.weights_of(at(k)); inner = k in (3, 6, 9, 13); t = ((V[k].reshape(-1, 3) * m - A0) @ D1); t0, t1 = t.min(), t.max()
        if inner: continue
        ang = np.linspace(-1.95, 1.95, 160); rows_ = [(t1 - .040, "b", .0385)] + [(t1 - .066 - .0195 * i, "s", .0285 - .0004 * i) for i in range(12 if k in (12, 105) else 4)]
        for ri, (tt, kind, w_) in list(enumerate(rows_)):
            if tt < t0 - .004: continue
            P, N, ok = c((A0 + D1 * tt) * m, out_sh(ang) * m)
            if ok.sum() < 6: continue
            a, P, N = ang[ok], P[ok], N[ok]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; num = max(int(round(L[-1] / w_)), 1); s_ = (np.arange(num) + (.5 if ri % 2 == 0 else 0)) * L[-1] / num
            for i, s0 in enumerate(s_):
                g = np.array([np.interp(s0, L, P[:, i_]) for i_ in range(3)]); nn = unit(np.array([np.interp(s0, L, N[:, i_]) for i_ in range(3)])); key = kind + ("f" if (i + ri) % 5 == 2 and kind == "b" else "d" if (i + ri) % 5 in (1, 3) and kind == "b" else tones(rng, 9, False).replace("c", "a") if kind == "b" else tones(rng, 9, False)); sc = np.array([L[-1] / num * 1.12 / .049, 1.0, .9]) if kind == "b" else np.array([L[-1] / num * 1.10 / .033, .95, .9])
                p.put(key, frame(nn + rng.normal(size=3) * .03, D1 * m + rng.normal(size=3) * .04), g + nn * .0004, 1.0, None, sc) if abs(g[0]) > .115 and not (g[2] > 1.535 and g[1] > .03) and not np.nanmin(np.r_[ROOM(np.array([g, g + D1 * m * .035]) + nn * .006), 9]) < .013 else None
    # ---- the plates of the skirt
    for k in tass:
        v = VA[k].reshape(-1, 3); ctr = v.mean(0); o = unit((ctr - [0, .03, ctr[2]]) * [1, 1, 0]); c = Caster(VA[k]); s_ = np.cross(Z_, o); p.weights_of(at(k)); x = (v - ctr) @ s_; W = np.ptp(x); z1, z0 = v[:, 2].max(), v[:, 2].min(); dn = None
        for ri, zz in enumerate(np.arange(z0 + .040, z1 + .004, .0235)):
            big = ri == 0; w_ = .036 if big else .0285; num = max(int(round(W / w_)), 2); w_ = W / num; xx = (np.arange(num) + .5) * w_ + x.min() if ri % 2 == 0 else np.arange(num + 1) * w_ + x.min()
            for i, x0 in enumerate(xx):
                x0 = np.clip(x0, x.min() + .006, x.max() - .006); g, nn, ok = c(ctr * [1, 1, 0] + Z_ * zz + s_ * x0 - o * .2, o)
                if not ok: continue
                nn = unit(nn + o * .5); key = "bd" if big and i % 2 else "be" if big else "s" + tones(rng, 9, False); p.put(key, frame(nn + rng.normal(size=3) * .03, -Z_ + rng.normal(size=3) * .03), g - nn * .001, 1.0, None, np.array([w_ * 1.12 / (.049 if big else .033), .82 if big else 1.0, .8]))
    under_ = (torso | at(*[k for k, _ in lames_]) | at(*tass)) & m1 & ~inside; sleeve_ = (p.region(places_.CHEST['SLEEVE_L']) | p.region(places_.CHEST['SLEEVE_R'])) & ~p.gone & (np.abs(p.mid[:, 0]) > .10); print('N sleeves', sleeve_.sum()); arm_ = (under_ | sleeve_) & (np.abs(p.mid[:, 0]) > .175) & (p.mid[:, 2] > 1.0); tt_ = np.clip(((p.mid * np.where(p.mid[:, :1] < 0, np.array([-1., 1, 1]), 1.) - A0) @ D1), 0, .263)[:, None]; arm_ &= (np.linalg.norm(p.mid * np.where(p.mid[:, :1] < 0, np.array([-1., 1, 1]), 1.) - A0 - D1 * tt_, axis=1) < .115) | sleeve_ | at(*[k for k, _ in lames_]); side_ = ((under_ & ~arm_ & torso) | (p.region(places_.CHEST['TORSO']) & ~p.gone & ~arm_ & (p.mid[:, 2] > 1.03))) & (np.abs(p.mid[:, 0]) > .12) & (p.mid[:, 2] < 1.42); p.reskin("skin", under_ & ~arm_ & ~side_); armskin(p, arm_); sideskin(p, side_); from snake import snake; snake(p); return p


import places as places_
def flat_scales(q, P_, size=.0165):
    L = lattice(q[..., 0], q[..., 1], size); t = np.clip(.25 + .75 * L["id"], 0, 1); g = fbm(np.stack([q[..., 0], q[..., 1], 0 * t], -1), .05, 0, 2); c = mixc(G2[0], G1[1], sm(t, .1, .8)); c = mixc(c, G1[2], .45 * sm(t, .8, 1.) + .35 * bell(L["e"] - .66, .10)); c = c * (.55 + .65 * sm(L["dy"], .15, .75))[..., None] * (.8 + .4 * g)[..., None]; c = mixc(c, DARKSKIN * .8, sm(L["e"], .84, .98)); return dict(col=c, rough=.38 + .3 * sm(L["e"], .8, 1), metal=.08 + 0 * t, emit=np.zeros(P_.shape), bump=.0034 * L["h"])
def sideskin(p, tri):
    """the flanks under the arms, where no scale can lie: the same small flat scales; both sides alike"""
    a0, a1, z0, z1 = np.radians(45), np.radians(135), 1.03, 1.43; w, h = (a1 - a0) * .195, z1 - z0; p.D["sideskin"] = flat_design(w, h, lambda q, P_, n_: flat_scales(q, P_, .030)); T = p.M["T"][tri]; used, T1 = np.unique(T, return_inverse=True); V = p.V[used]; a = np.abs(np.arctan2(V[:, 0], .03 - V[:, 1])); q = np.stack([np.clip((z1 - V[:, 2]) / h, .01, .99), np.clip((a - a0) / (a1 - a0), .01, .99)], 1); W = [{p.M["names"][j]: float(x) for j, x in zip(p.M["J"][i], p.M["W"][i]) if x > 0} for i in used]; p.weights_of(tri & (p.mid[:, 2] < 1.32)); p.gone |= tri
    for sd in (-1, 1):                                               # the open slits between the front and the back half
        Y0, Z0 = np.meshgrid(np.linspace(-.035, .065, 5), np.linspace(1.045, 1.325, 9)); X0 = np.interp(Z0, [1.045, 1.15, 1.25, 1.325], [.186, .186, .192, .203]) - .5 * (Y0 - .015) ** 2; G = np.stack([sd * X0, Y0, Z0], -1).reshape(-1, 3); T2 = sheet(9, 5); nn = smooth_normals(G, T2); flip = nn[:, 0].mean() * sd < 0; nn, T2 = (-nn, T2[:, ::-1]) if flip else (nn, T2); p.raw("sideskin", G, nn, T2, np.stack([np.clip((z1 - G[:, 2]) / h, .01, .99), np.clip((np.radians(90) + (G[:, 1] - .03) / .19 - a0) / (a1 - a0), .01, .99)], 1), [p.w(x) for x in G])
    p.raw("sideskin", V, back(p.M["N"][used]), T1.reshape(-1, 3), q, W); print("N flanks", tri.sum(), "triangles")


def armskin(p, tri):
    """what the scales leave open when the elbow bends is snake skin too, not a smooth dark patch: small flat scales as a picture, laid along the arm"""
    w, h = .62, .60; E0, E1, E2 = A0, np.array([.351, .116, 1.235]), np.array([.521, .077, 1.044])
    def paint(q, P_, n_):
        L = lattice(q[..., 0], q[..., 1], .031); t = np.clip(.25 + .75 * L["id"], 0, 1); g = fbm(np.stack([q[..., 0], q[..., 1], 0 * t], -1), .05, 0, 2); c = mixc(G2[0], G1[1], sm(t, .1, .8)); c = mixc(c, G1[2], .45 * sm(t, .8, 1.) + .35 * bell(L["e"] - .66, .10)); c = c * (.55 + .65 * sm(L["dy"], .15, .75))[..., None] * (.8 + .4 * g)[..., None]; c = mixc(c, DARKSKIN * .8, sm(L["e"], .84, .98)); return dict(col=c, rough=.38 + .3 * sm(L["e"], .8, 1), metal=.08 + 0 * t, emit=np.zeros(P_.shape), bump=.0034 * L["h"])
    p.D["armskin"] = flat_design(w, h, paint); p.D["armskin"].big = .62; T = p.M["T"][tri]; V = p.V[T] * np.where(p.mid[tri][:, None, :1] < 0, np.array([-1., 1, 1]), 1.); up = unit(E1 - E0); lo = unit(E2 - E1); l0 = np.linalg.norm(E1 - E0); d = V - E1; s_ = np.where((d @ (up + lo)) < 0, d @ up, d @ lo); ax = np.where(((d @ (up + lo)) < 0)[..., None], up, lo); c0 = E1 + ax * s_[..., None]; r = V - c0; e1 = unit(np.cross(ax, Y_)); e2 = np.cross(ax, e1); a = np.arctan2((r * e2).sum(-1), (r * e1).sum(-1)); a = a[:, :1] + np.mod(a - a[:, :1] + np.pi, TAU) - np.pi
    m = a.mean(1, keepdims=True); a = a - TAU * np.floor((m + np.pi) / TAU); u = np.clip((a + np.pi) / TAU * .94 + .03, 0, 1); v = np.clip((s_ + l0 + .05) / h, 0, 1); q = np.stack([v, u], -1)                # raw wants (along the second, along the first)
    key = np.concatenate([T.reshape(-1, 1), (q.reshape(-1, 2) * 4096).round()], 1).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); vid = T.reshape(-1)[first]; W = [{p.M["names"][j]: float(x) for j, x in zip(p.M["J"][i], p.M["W"][i]) if x > 0} for i in vid]; p.gone |= tri; p.raw("armskin", p.V[vid], back(p.M["N"][vid]), inv.reshape(-1, 3), q.reshape(-1, 2)[first], W); print("N arm skin", tri.sum(), "triangles")


def hood():
    p = Piece(ME, "hood"); R = places.HEAD; m1, m2, s1, s2, s4, s5 = (p.region(R[k]) for k in ("M1", "M2", "S1", "S2", "S4", "S5")); at = lambda *k: np.isin(p.part, k); b = np.load(os.path.join(ME, "..", "viper_f", "work", "hood_bake.npz"))["occ"].astype(np.float32); p.im["occ"] = b
    eyes = at(24, 35, 41, 55); p.gone |= at(1, 2, 0, 17, 28, 52) | (s5 & ~eyes); p.weights_of(at(1, 2)); rng = np.random.default_rng(9)
    # ---- the hood: the old one's bend, a rounder outline, ribs that spread it like fingers and skin that sags between them
    v = np.concatenate([p.C[at(1)], p.C[at(2)]]).reshape(-1, 3); ex = [(i, j) for i in range(0, 7, 1) for j in range(0, 5) if i + j < 8]; mon = lambda x, z: np.stack([(np.abs(x) / .3) ** i * ((z - 1.78) / .25) ** j for i, j in ex], -1); co = np.linalg.lstsq(mon(v[:, 0], v[:, 2]), v[:, 1], rcond=None)[0]; print("N hood bend fits to %.4f" % np.abs(mon(v[:, 0], v[:, 2]) @ co - v[:, 1]).mean())
    ZT, ZB, NR = 2.052, 1.508, 9.0; kk = np.linspace(0, 1, 200); hw0 = np.interp(kk, [0, .02, .06, .13, .22, .33, .44, .56, .70, .84, 1], [.055, .110, .172, .245, .315, .365, .386, .374, .310, .215, .100]); hw0 = nd.gaussian_filter1d(hw0, 6, mode="nearest"); hw = lambda k: np.interp(k, kk, hw0)
    phase = lambda s_, k: NR * (k + .02) + 2.0 * (.55 - k) * np.abs(s_) ** 1.5 * .9 + .35 * np.abs(s_)                       # ribs: whole numbers; they fan out from the neck
    def ribs(s_, k): d = np.abs(phase(s_, k) - np.round(phase(s_, k))); return d, bell(d, .13) + .35 * bell(d, .30)
    amp = lambda s_: sm(np.abs(s_), .22, .85)
    def mid(s_, k):
        d, r = ribs(s_, k); a = amp(s_); X = s_ * hw(k) * (1 + .055 * a ** 2 * (bell(d, .22) - .55)); Z = ZT - (ZT - ZB) * k - .02 * (1 - np.abs(s_)) * 0; Y = mon(np.clip(np.abs(X), 0, .385), Z) @ co; top = .030 * bell(k, .10) * (1 - s_ ** 2); return X, Y - .016 * a * np.abs(s_) ** 3 + .017 * a * (1 - bell(d, .20)) * sm(np.abs(s_), 1.02, .80) * .8 + top * 0, Z
    def shell(side):
        def surf(q, fine=True):
            s_, k = np.clip(q[..., 1], -1, 1), q[..., 0]; X, Y, Z = mid(s_, k); d, r = ribs(s_, k); a = amp(s_); t = .0035 + .0050 * a * r + .004 * bell(s_, .10); t = t * np.sqrt(np.clip(1 - s_ ** 8, 0.0, 1)) + .0004; return np.stack([X + side * t * 1.2 * np.sign(X) * np.abs(X) / .3, Y + side * t, Z], -1)
        return surf
    def fan(s_, k):                                                  # metres outwards and across the ribs
        return np.abs(s_) * hw(k), phase(s_, k) * .058
    def membrane(side):
        f0 = shell(side)
        def relief(s_, k):
            o, c = fan(s_, k); L = lattice(c, o, .0135, 3); return L, o, c
        def surf(q, fine=True):
            P = f0(q)
            if not fine: return P
            s_, k = np.clip(q[..., 1], -1, 1), q[..., 0]; L, o, c = relief(s_, k); cen = sm(o + .030 * (L['id'] - .5), .113, .109) if side < 0 else 0 * o; st = np.mod((k * (ZT - ZB) + .10 * o) / .0265, 1); h = (.0032 * L["h"] * (L["e"] < .97)) * (1 - cen) + cen * (.0052 * st ** 1.2 * sm(st, 1.0, .93)); P = P.copy(); P[..., 1] += side * h; return P
        def paint(q, p_, n):
            s_, k = np.clip(q[..., 1], -1, 1), q[..., 0]; L, o, c = relief(s_, k); d, r = ribs(s_, k); a = amp(s_); big, fine = fbm(p_, .05, 0, 3), fbm(p_, .004, 1, 3); t = np.clip(.42 + .55 * (L["id"] - .5) + .8 * (big - .5) + .30 * r * a, 0, 1); col = mixc(G3[1], G1[1], sm(t, .1, .6)); col = mixc(col, G1[2], sm(t, .55, 1.0) * .75)
            band = bell(np.mod(phase(s_, k) / 3 + .10, 1) - .5, .13) * sm(np.abs(s_), .30, .5); col = mixc(col, SUN[1] * (.7 + .6 * L["id"][..., None]), .75 * band * (L["id"] > .25)); ed = np.clip(L["e"], 0, 1); col = mixc(col, DARKSKIN * .8, sm(ed, .78, .95)); col = mixc(col, col * 1.7, bell(ed - .70, .07) * .4 + bell(L["dx"], .10) * .25); col = col * (.40 + .60 * sm(L["dy"], .20, .60))[..., None]
            shade = (.50 + .50 * bell(d, .24)) * a + (1 - a); rough = .36 + .3 * (fine - .5) + .22 * sm(ed, .8, 1); em = np.zeros(p_.shape)
            if side < 0:
                cen = sm(o + .030 * (L['id'] - .5), .113, .109); st = np.mod((k * (ZT - ZB) + .10 * o) / .0265, 1); iv = mixc(IVORY[0], IVORY[1], np.clip(.55 + .9 * (big - .5) + .3 * (fine - .5) + .25 * st, 0, 1)); iv = mixc(iv, IVORY[2], .5 * sm(st, .7, .92)); iv = iv * (.28 + .72 * sm(st, .0, .22))[..., None] * (1 - .55 * sm(st, .93, 1.0))[..., None]; iv = mixc(iv, G2[1], .85 * sm(o + .02 * (big - .5), .072, .118)); num = np.floor((k * (ZT - ZB) + .10 * o) / .0265); iv = mixc(iv, G3[0], .70 * ((num == 5) | (num == 6) | (num == 11)) * 1.0); col = mixc(col, iv, cen); rough = rough * (1 - cen) + cen * (.42 + .3 * (fine - .5)); shade = shade * (1 - cen) + cen
                rb = np.round(phase(s_, k)); em = (bell(d, .022 + .012 * (1 - np.abs(s_))) * np.isin(rb, [2, 3, 4, 5]) * sm(np.abs(s_), .40, .52) * sm(np.abs(s_), .93, .80))[..., None] * LIGHT * 1.15; head_shadow = .45 + .55 * sm(np.hypot(p_[..., 0] / .17, (p_[..., 2] - 1.79) / .16), .75, 1.35); shade = shade * head_shadow
            col = col * shade[..., None]; return dict(col=col, rough=np.clip(rough, .15, .9), metal=.10 + 0 * o, emit=em)
        return surf, paint
    ka = np.unique(np.r_[np.linspace(0, 1, 45)]); sa = np.sin(np.linspace(-1, 1, 33) * np.pi / 2 * .93) / np.sin(np.pi / 2 * .93)
    for name, side in (("front", -1), ("rear", 1)):
        f, g = membrane(side); g_ = f if side < 0 else shell(1)
        if side > 0:
            def plain(q, p_, n): c = skin_paint(q * .3, p_, n); s_, k = q[..., 1], q[..., 0]; d, r = ribs(s_, k); c["col"] = c["col"] * 1.3 * (.5 + .5 * bell(d, .3))[..., None]; return c
        p.D[name] = grid_design(ka, sa, f if side < 0 else g_, g if side < 0 else plain, 1.0 if side < 0 else .30, Y_ * side); D = p.D[name]; p.lay.append((name, np.eye(3), np.zeros(3), 1.0, [p.w(x) for x in D.P], None))
    # ---- real scales over the back, along the ribs, a ring of gold round a black pupil: the eye that looks behind
    for i, (k, t) in enumerate(TONES.items()): p.D["s" + k] = Scale(.036, .0135, t, 80 + i, dome=.18, keel=.06, lift=.09).design(C3, np.array([0, .34, .68, .89, 1.]), 1.7)
    for i, (k, t) in enumerate(TONES.items()):
        if k in "bdfe": p.D["b" + k] = Scale(.050, .0165, t, 100 + i, dome=.15, keel=.10, lift=.04, thick=.0034, hidden=.34, metal=.2, tip=1.05).design(C5, np.array([0, .30, .62, .86, 1.]), 1.4)
    f1 = shell(1); e = 1e-3
    def fr(s_, k, f, side): P = f(np.array([k, s_])); a = f(np.array([k, s_ + e])) - f(np.array([k, s_ - e])); c = f(np.array([k + e, s_])) - f(np.array([k - e, s_])); n = unit(np.cross(a, c)); return P, n * np.sign(n[1] * side), unit(a), unit(c)
    n = 0; ph = np.arange(0.0, 13.0, .285); ks = np.linspace(0, 1, 400)
    for i, f0 in enumerate(ph):
        for sd in (1, -1):
            o = (.5 if i % 2 else 0) * .0215 + .006
            while o < .40:
                s0 = .5
                for _ in range(12):                                  # where along this row it is o metres out
                    kv = np.interp(f0, phase(s0, ks), ks); s0 = np.clip(o / hw(kv), 0, 1.05)
                if s0 > .93 or not (.02 < kv < .985) or f0 > phase(s0, 1.0) or f0 < phase(s0, 0.0): o += .0215; continue
                P, N, a, c = fr(sd * s0, kv, f1, 1); tip = unit(a * sd + c * (.25 + .9 * bell(o, .05))); u, w = o, (P[2] - 1.795); q = np.hypot(u / .118, w / .092); q2 = np.hypot(u / .026, w / .070); key = "d" if q < .74 else "f" if q < .90 else "g" if q < 1.05 else "d" if q < 1.30 else ("f" if o > .16 and i % 14 in (5, 6) and (i + int(o / .0215)) % 2 else "d" if o > .13 and i % 14 in (4, 7) else "aabbae"[rng.integers(6)])
                p.put("s" + key, frame(N + rng.normal(size=3) * .04, tip + rng.normal(size=3) * .05), P - N * .0006, 1.0, None, np.array([1.02, .98 * rng.uniform(.94, 1.06), 1])); n += 1; o += .0215
    print("N scales on the back of the hood", n)
    def slit(q, fine=True): t, x = q[..., 0], q[..., 1]; z = 1.795 + .072 * t; w = .0125 * (1 - t ** 2) ** .75 + .0003; X = x * w; kv = (ZT - z) / (ZT - ZB); P = f1(np.stack([kv, 0 * kv], -1)); return np.stack([X, P[..., 1] + .0085 - .010 * x ** 2 * (w / .0125) - .004 * t ** 6, z], -1)
    p.D["slit"] = grid_design(np.linspace(-1, 1, 13), np.linspace(-1, 1, 5), slit, lambda q, p_, n: dict(col=mixc(DARKSKIN, lin(.35, .62, .10), bell(q[..., 1], .5)), rough=.25 + 0 * q[..., 0], metal=0 * q[..., 0], emit=(bell(q[..., 1], .34) * (.5 + .6 * fbm(p_, .012, 1, 3)))[..., None] * LIGHT * 1.1), 1.5, Y_); p.lay.append(("slit", np.eye(3), np.zeros(3), 1.0, [p.w(x) for x in p.D["slit"].P], None))
    # ---- the rim: great scales point outwards all round, on both faces
    kr = np.linspace(.0, .99, 400)
    for sd in (1, -1):
        E = np.stack([shell(0)(np.array([k, sd * .985])) for k in kr]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; num = 42
        for i in range(num):
            kv = np.interp((i + .5) / num * L[-1], L, kr)
            for side in (1, -1):
                P, N, a, c = fr(sd * .955, kv, shell(side), side); P0 = P; j = np.clip(int(kv * 399), 1, 398); tn = unit(E[j + 1] - E[j - 1]); o_ = np.cross(tn, N); o_ = o_ * np.sign(o_[0] * sd + 1e-9); tip = unit(o_ + tn * .30); d = ribs(.95, kv)[0]; key = "bf" if d < .20 else "be" if d < .30 else "bd" if i % 2 else "bb"; p.put(key, frame(N - o_ * .10, tip), P0 - tip * .016 - N * .0005, 1.0, None, np.array([L[-1] / num * 1.25 / .033, 1.12 if d < .2 else .92, .85]))
    top = [np.array([x, (lambda q: q[1])(shell(0)(np.array([.004, 0]))), ZT]) for x in np.linspace(-.045, .045, 4)]
    for x in np.linspace(-.05, .05, 5):
        for side in (1, -1): P, N, a, c = fr(x / hw(.01), .012, shell(side), side); p.put("bf" if abs(x) < .01 else "bd", frame(N, Z_ + X_ * x * 4), P - Z_ * .014, 1.0, None, np.array([1.0, .95, .85]))
    # ---- the head: shields like a cobra's on the crown, small scales behind them, a ridge over each eye
    k_ = np.linspace(0, 1, 34); w_ = np.interp(k_, [0, .12, .30, .50, .66, .80, .92, 1], [.070, .116, .138, .150, .136, .098, .062, .012]); h_ = np.interp(k_, [0, .10, .28, .48, .66, .80, .92, 1], [.040, .086, .122, .118, .092, .068, .046, .010])
    for _ in range(3): w_[1:-1] = .5 * w_[1:-1] + .25 * (w_[:-2] + w_[2:]); h_[1:-1] = .5 * h_[1:-1] + .25 * (h_[:-2] + h_[2:])
    W = lambda k: np.interp(k, k_, nd.gaussian_filter1d(w_, .8, mode="nearest")); H = lambda k: np.interp(k, k_, nd.gaussian_filter1d(h_, .8, mode="nearest"))
    S1_ = [(0, -.262), (0, -.166), (0, -.232)]; S2_ = [(.024, -.250), (.030, -.214), (.062, -.172), (.040, -.108), (.074, -.232), (.092, -.205), (.108, -.176), (.112, -.138), (.090, -.120), (.085, -.082), (.030, -.060), (.120, -.100), (.112, -.066)] + [(.150, y) for y in np.arange(-.250, -.04, .026)]; seeds = np.array(S1_ + [(sg * a, b_) for a, b_ in S2_ for sg in (1, -1)])
    def shields(a, b_):
        d = np.sqrt(((a[..., None] - seeds[:, 0]) / 1.0) ** 2 + (b_[..., None] - seeds[:, 1]) ** 2); i = np.argsort(d, -1)[..., :2]; d1, d2 = (np.take_along_axis(d, i[..., j:j + 1], -1)[..., 0] for j in (0, 1)); sep = np.linalg.norm(seeds[i[..., 0]] - seeds[i[..., 1]], axis=-1); return (d2 ** 2 - d1 ** 2) / (2 * np.maximum(sep, 1e-6)), i[..., 0]
    def skull(q, fine=True):
        k, g = q[..., 0], q[..., 1]; cl = np.sqrt(np.clip(1 - (np.maximum(k - .93, 0) / .0705) ** 2, 0, 1)); w, h = W(k) * cl, H(k) * cl; ridge = 1 + .04 * bell(g - np.pi / 2, .12); X = w * np.cos(g); hh = h * np.sign(np.sin(g)) * np.abs(np.sin(g)) ** .85 * ridge; zb = 1.806 + .006 * np.sin(k * 3) + .016 * k ** 2; y = .150 - .425 * k; P = np.stack([X, y, zb + hh], -1); o = np.stack([X / np.maximum(w, .02), -.35 * sm(k, .7, 1), hh / np.maximum(h, .02)], -1); o = unit(o); gm = np.pi / 2 - np.abs(g - np.pi / 2); brow = bell(gm - (.86 - .30 * (k - .4)), .12) * sm(k, .36, .50) * sm(k, .93, .72); socket = bell(np.hypot((k - .636) * .425, (gm - .42) * .115), .021); up = (.0075 + .013 * brow) * (1 - .9 * socket) - .006 * socket
        if fine: up = up + hrel(k, g)[0]
        return P + o * up[..., None]
    def coords(k, g): w, h = W(k), H(k); a = (np.pi / 2 - g) * (.5 * (w + h)); return a, .150 - .425 * k
    def hrel(k, g):
        a, y = coords(k, g); e_, i = shields(a, y); L = lattice(np.abs(a) + 0, -y + .2, .0150, 7); rear = sm(y, -.052, -.040); gr = 1 - sm(e_, .0004, .0022); hs = .0040 * np.sqrt(sm(e_, 0, .013)) - .0010 * gr; hl = .0034 * L["h"] * (L["e"] < .96); return hs * (1 - rear) + hl * rear, e_, i, L, rear, gr
    tone = np.random.default_rng(4).random(len(seeds))
    def skull_paint(q, p_, n):
        k, g = q[..., 0], q[..., 1]; h, e_, i, L, rear, gr = hrel(k, g); big, fine = fbm(p_, .030, 0, 4), fbm(p_, .0035, 1, 3); tn = np.where(i < 3, tone[i], tone[(i - 3) // 2 + 3 if False else i - (i % 2 == 0) * (i > 3)]); t = np.clip(.40 + .5 * (tn - .5) + 1.0 * (big - .5) + .25 * (fine - .5), 0, 1); c = mixc(G2[1], G1[1] * 1.15, sm(t, .1, .6)); c = mixc(c, OLIVE[1], sm(t, .55, 1.0) * .8); c = mixc(c, OLIVE[2], .45 * bell(e_ - .0038, .0014) * (.4 + .9 * (fine - .2))); c = c * (.78 + .30 * sm(e_, .002, .012))[..., None]; c = mixc(c, G3[0] * .5, gr * .9)
        t = np.clip(.40 + .6 * (L["id"] - .5) + .8 * (big - .5), 0, 1); s_ = mixc(G2[1], G1[2], sm(t, .3, 1.0)); s_ = s_ * (.35 + .65 * sm(L["dy"], .2, .6))[..., None]; s_ = mixc(s_, DARKSKIN * .7, sm(L["e"], .78, .96)); c = c * (1 - rear)[..., None] + s_ * rear[..., None]; gm = np.pi / 2 - np.abs(g - np.pi / 2); under = .45 + .55 * sm(gm, .02, .35); c = c * under[..., None]
        return dict(col=c, rough=np.clip(.27 + .45 * (fine - .5) + .30 * gr + .12 * (big - .5), .12, .9), metal=.12 + 0 * k, emit=np.zeros(p_.shape))
    p.weights_of(at(17)); D = p.D["skull"] = grid_design(np.r_[np.linspace(0, .94, 27), .97, 1.0], np.linspace(-.12, np.pi + .12, 33), skull, skull_paint, 1.5, Z_); p.lay.append(("skull", np.eye(3), np.zeros(3), 1.0, [p.w(x) for x in D.P], None))
    neck = at(21); wrap_ = at(23, 19); cowl_ = at(11)
    # ---- the skirt of the hood over the shoulders: rows of scales like the chest's, the great ones at its hem
    fn = np.cross(p.C[:, 1] - p.C[:, 0], p.C[:, 2] - p.C[:, 0]); lining = cowl_ & (p.mid[:, 2] > 1.505) & ((unit(fn) * unit((p.mid - [0, .03, 0]) * [1, 1, 0])).sum(1) < -.25); p.gone |= lining; print('N lining nobody sees', lining.sum())
    cs = Caster(p.C[cowl_]); p.weights_of(cowl_); AX = np.array([0, .03, 0]); ths = np.linspace(-np.pi, np.pi, 241); O_ = np.stack([np.sin(ths), -np.cos(ths), 0 * ths], -1); zs = np.arange(1.452, 1.622, .004); G_ = np.full((len(ths), len(zs), 3), np.nan); GN = G_.copy()
    for j, z in enumerate(zs): P_, N_, ok = cs(AX + Z_ * z, O_); G_[ok, j], GN[ok, j] = P_[ok], N_[ok]
    hem = np.array([np.nonzero(~np.isnan(g[:, 0]))[0][0] for g in G_]); hem = nd.gaussian_filter1d(zs[hem], 3, mode="wrap"); prof = [(lambda i, l: (l, G_[a][i], GN[a][i]))(i := np.nonzero(~np.isnan(G_[a, :, 0]) & (zs >= hem[a] - .003))[0], np.r_[0, np.cumsum(np.linalg.norm(np.diff(G_[a][i], axis=0), axis=1))]) for a in range(len(ths))]; ns = 0
    def on(th, l):
        a = int(np.round((np.mod(th + np.pi, TAU)) / TAU * 240)) % 240; L_, P_, N_ = prof[a]
        if l > L_[-1]: return None
        return np.array([np.interp(l, L_, P_[:, c]) for c in range(3)]), unit(np.array([np.interp(l, L_, nd.gaussian_filter1d(N_[:, c], 2)) for c in range(3)]))
    for ri, (l, m_, big_) in enumerate(((.037, 34, 1), (.056, 38, 0), (.075, 38, 0), (.094, 36, 0), (.112, 34, 0))):
        for i in range(m_):
            th = -np.pi + TAU * (i + .5 * (ri % 2)) / m_ + rng.normal() * .012; o = on(th, l); q_ = on(th, max(l - .02, 0))
            if o is None: continue
            P, N = o; dn = unit(q_[0] - P); r_ = np.hypot(P[0], P[1] - .03); wd = TAU * r_ / m_; g5 = (i * 2 + (ri % 2)) % 12; key = "b" + ("f" if g5 in (0, 1) else "d" if i % 2 else "b") if big_ else "s" + ("f" if ri == 1 and g5 in (0, 1, 11) else "aabdbe"[rng.integers(6)]); p.put(key, frame(N + rng.normal(size=3) * .03, dn + rng.normal(size=3) * .03), P + N * .0004, 1.0, None, np.array([wd * 1.12 / (.033 if big_ else .027), .80 if big_ else 1.02, .8])); ns += 1
    print("N scales on the skirt of the hood", ns)
    def pre(im):
        occ = im.pop("occ"); look = {}
        def snake_cloth(size, base, metal_, seed, bord=None):
            def f(q, n, old):
                th = np.arctan2(q[:, 0], -q[:, 1] + .03); r = .135; L = lattice(th * r, -q[:, 2] + 3 + .02 * np.cos(th), size, seed); big, fine = fbm(q, .05, 0, 3), fbm(q, .004, 1, 2); t = np.clip(.42 + .5 * (L["id"] - .5) + .9 * (big - .5), 0, 1); c = mixc(base[0], base[1], sm(t, 0, .6)); c = mixc(c, base[2], .7 * sm(t, .5, 1)); c = c * (.42 + .58 * sm(L["dy"], .15, .6))[:, None]; c = mixc(c, base[0] * .45, sm(L["e"], .80, .97)); return dict(col=c, rough=np.clip(.42 + .4 * (fine - .5) + .2 * sm(L["e"], .8, 1), .15, .95), metal=0 * r + metal_ * np.ones(len(q)), emit=np.zeros(q.shape), height=.0016 * L["h"] * (size / .012) * (L["e"] < .97))
            return f
        def linen(q, n, old):                                        # plain cloth, wound: threads run round the head
            th = np.arctan2(q[:, 0], -q[:, 1] + .03) * .13; a, b_ = th / .0021, q[:, 2] / .0021; w1, w2 = np.abs(np.sin(a * np.pi)), np.abs(np.sin(b_ * np.pi)); ov = (np.floor(a) + np.floor(b_)) % 2; h = np.where(ov, w1 * (.5 + .5 * w2), w2 * (.5 + .5 * w1)); big, fine = fbm(q * [1, 1, 3], .06, 0, 4), fbm(q * [.3, .3, 6], .010, 1, 2); turn = (q[:, 2] + .16 * (np.sqrt((q[:, 0] - .05) ** 2 + .003) - .1) * np.sign(.03 - q[:, 1]).clip(0, 1) + .010 * np.sin(th * 23)) / .036; st = 1 - np.mod(turn, 1); lap = sm(st, .02, .10) * sm(st, 1.0, .985); c = mixc(lin(.13, .18, .11), lin(.34, .42, .24), np.clip(.45 + 1.2 * (big - .5) + .5 * (fine - .5) + .25 * (st - .5), 0, 1)) * ((.66 + .5 * h) * (.35 + .65 * lap))[:, None]; c = mixc(c, SUN[1], .7 * bell(st - .88, .022) * (np.sin(a * np.pi / 2) > -.3)); return dict(col=c, rough=.84 + 0 * h, metal=0 * h, emit=np.zeros(q.shape), height=.00045 * h + .0009 * (fine - .5) + .0030 * st ** .7)
        def with_occ(f):
            def g(q, n, old): return f(q, n, old)
            return g
        for tri, f in ((neck, snake_cloth(.0190, G2, .1, 5)), (cowl_, snake_cloth(.0185, (lin(.05, .12, .06), lin(.15, .33, .15), lin(.42, .56, .26)), .08, 6)), (wrap_, linen)): p.repaint(im, tri & (m1 | s4), f)
        a = np.clip(occ[..., 0] ** .7 * .75 + .25, 0, 1); uv = p.uv_kept[p.M["T"][(neck | cowl_ | wrap_) & (m1 | s4)]].astype(np.float64); m = nd.binary_dilation(raster(uv, SIZE)[0] >= 0, iterations=3); lin_ = im["base_color"] ** 2.2; im["base_color"] = np.where(m[..., None], (lin_ * a[..., None]) ** (1 / 2.2), im["base_color"]).astype(np.float32)
    p.pre = pre; return p


if __name__ == "__main__":
    p = globals()[which](); im = p.build(1250., pre=getattr(p, "pre", None))
