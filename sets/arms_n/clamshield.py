"""Blender (headless): the Coral Regent's shield, made anew: a great scallop with real ribs, its growth in layers one over the other, spines of shell where a layer ends; the small valve below holds the
pearl in gold claws; coral that swells, forks and thins out, barnacles, a string of pearls; mother-of-pearl and bronze bars behind. Outline, hand's bar and axes as before; the front stands at
least as far out as the old one's ribs. -> clamshield_n/shape/glb/shield.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from more import *  # noqa
import importlib
begin_(); S.p = NS(S1=p.GOLD, S2=p.CORAL, S3=p.HIDE); CY, CZ = .150, -.12; H0 = np.array([.080, CY, CZ - .560]); WD, R, SX = 1.22, 1.060, .375; rg = np.random.default_rng(4)
env = lambda k, g: R * (.125 * np.sin(np.pi * np.clip(.10 + .74 * k, 0, 1)) * (1 - .75 * g ** 2) + .024 * k ** .8 - .02 * k ** 3 + .016 * k ** 4)      # as far out as the old ribs stood
STEPS = np.array([.30, .43, .545, .645, .73, .80, .86, .91, .955, 1.0])
def valve(c, k_env, R, wd, sx, nr, steps, fine=7, amp=.0135, lay=.0060, base=0., thick=.024, seed=1, spines=True, up=0., bow=(.10, .74)):
    """one valve: ribs with flat tops and narrow furrows, layers of growth that end in small lips; -> the margin, at(k, a) on the front, back(k, a)"""
    q = np.random.default_rng(seed); na = nr * fine + 1; a = np.linspace(-wd, wd, na); ph = (a / wd + 1) / 2 * nr; cr = np.abs(np.modf(ph)[0] - .5) * 2; cr = np.where(np.arange(na) % fine == 0, 1.0, cr); rib = 1 - np.clip((cr - .42) / .58, 0, 1) ** 1.6; own = q.uniform(-.10, .10, nr + 1)[np.minimum(ph.astype(int), nr)]
    wob = .010 * np.sin(a * 7 + seed) + .006 * np.sin(a * 17 + 2 * seed); ks, lv, lip = [.05], [0.], [0]
    for j, s in enumerate(steps):
        p0 = 0.05 if j == 0 else steps[j - 1]; m = 5 if s - p0 > .10 else 4 if s - p0 > .06 else 3
        for t in np.linspace(0, 1, m + 1)[1:]: ks.append(p0 + (s - p0) * t); lv.append(t); lip.append(0)
        if j < len(steps) - 1: ks.append(s + .0025); lv.append(0.); lip.append(1)
    ks, lv = np.array(ks), np.array(lv)
    def srf(k, a_, rib_, lv_, own_=0., wob_=0.):
        g = np.abs(a_) / wd; k2 = k * (1 + wob_ * np.clip(k * 2 - .4, 0, 1) * (k < .999)); rad = R * k2 * (1 + .030 * (rib_ - .35) * k ** 3) * (1 - .10 * g ** 3); h = k_env(np.clip(k2, 0, 1), g) + base + up * k2 + amp * (R / 1.06) * k ** .8 * (rib_ * (1 + own_) - .12) + lay * lv_ ** 1.7 * (.45 + .55 * rib_) * np.clip(k * 3, 0, 1); return np.asarray(c) + np.stack(np.broadcast_arrays(h, sx * np.sin(a_) * rad, np.cos(a_) * rad), -1)
    K = ks[:, None]; G = srf(K, a[None], rib[None], lv[:, None], own[None], wob[None]); cuts = [0] + [i for i in range(len(ks)) if lip[i]] + [len(ks)]; U_ = .02 + .96 * (a / wd + 1) / 2; V_ = .02 + .96 * ks
    for i0, i1 in zip(cuts[:-1], cuts[1:]):
        P = G[i0:i1]; face(P if i1 - i0 > 1 else G[i0 - 1:i1], uvs(p.SHELL, U_[None], V_[i0:i1][:, None]), X_ + 0 * P, "shell")
        if i1 < len(ks): P = np.stack([G[i1 - 1], G[i1]]); face(off(P), uvs(p.SHELL, U_[None], np.array([[V_[i1 - 1]], [V_[i1 - 1] + .004]])), Z_ * .7 + X_ * .4 + 0 * P, "step")
    # the inner side: smooth, mother-of-pearl; the margin between them
    ab = np.linspace(-wd, wd, nr * 3 + 1); kb = np.linspace(.05, 1, 15); inn = lambda k, a_, r_=.35: srf(k, a_, r_, 0.) - X_ * thick * (.35 + .65 * np.clip((1.02 - k) * 5, 0, 1))[..., None]; Bk = inn(kb[:, None], ab[None]); face(Bk, uvs(p.NACRE, .02 + .96 * (ab[None] / wd + 1) / 2, .02 + .96 * kb[:, None]), -X_ + 0 * Bk, "inside"); E = G[-1]; I = inn(np.ones(na), a, rib); I[:, 1:] = E[:, 1:]; F = np.stack([E, I]); o = unit(np.stack([0 * a, np.sin(a) * .8, np.cos(a) * .6 + .3], -1)); face(off(F), uvs(p.NACRE, U_[None], np.array([[.965], [.98]])), o[None] + 0 * F, "margin")
    I2 = inn(np.ones(len(ab)), ab)
    for e, sg in ((0, -1), (-1, 1)):                                 # the two straight sides
        A = G[:, e]; Bq = np.stack([ip(ks, kb, Bk[:, e, i]) for i in range(3)], -1); Bq[:, 1:] = A[:, 1:]; F = np.stack([A, Bq]); face(off(F), uvs(p.NACRE, np.array([[.02], [.04]]), V_[None]), Y_ * sg + 0 * F, "side")
    if spines:
        for j, s in enumerate(steps[2:-1], 2):
            for r in range(nr):
                if q.random() < .42 or not 0 < r < nr - 1: continue
                i = r * fine + fine // 2 + 1; P0 = G[cuts[j + 1] - 1, i - 2:i + 2]; w = P0[-1] - P0[0]; m_ = P0.mean(0); d = unit(m_ - G[cuts[j + 1] - 3, i - 2:i + 2].mean(0)); L = q.uniform(.010, .022) * (.6 + .6 * s); nn = unit(X_ * .9 + d * .3); t = np.linspace(0, 1, 5); x = np.linspace(-1, 1, 5); W_ = np.linalg.norm(w) / 2 * np.array([1.05, 1.0, .86, .58, .12]); s_ = unit(w); C = m_ - d * .004 - nn * .001 + d * (L * t)[:, None] + nn * (L * .75 * t ** 1.7)[:, None]; Q = C[:, None] + s_ * (W_[:, None] * x)[..., None] + nn * (.35 * W_[:, None] * (1 - x ** 2))[..., None]; [face(Q + nn * y * .0008, uvs(p.SHELL if y > 0 else p.NACRE, .02 + .96 * (a[i] / wd + 1) / 2 + .010 * x[None], V_[cuts[j + 1] - 1] + .012 * t[:, None]), nn * y + 0 * Q, "scale") for y in (1, -1)]
    at = lambda k, x, h=0.: srf(np.array(float(k)), np.array(float(x) * wd), .7, 0.5) + X_ * h
    return G[-1], at, inn, a
M, at, inn, am = valve(H0, env, R, WD, SX, 15, STEPS, base=.0010)
# ---- a gold mount round the margin, thin, with claws that hold the shell
sd0, sd1 = [np.array([at(k, s, -.010) for k in np.linspace(.42, .985, 7)]) for s in (-1, 1)]; L = np.concatenate([sd0, M[::2], sd1[::-1]]); L[:, 0] -= .006; T = unit(np.gradient(L, axis=0)); o = unit(np.cross(X_, T)); o = o * np.sign((o * (L - [0, CY, CZ])).sum(1))[:, None]; o = unit(o + .3 * unit((L - [0, CY, CZ]) * [0, 1, 1])); sweep(L + o * .0020, o, X_ + 0 * L, cham(.4, .45), .0046, .0095, p.GOLD, "mount")
for x in (-.93, -.62, -.31, 0, .31, .62, .93):
    q = np.linspace(0, 1, 9); a_ = x * WD; e = at(1.0, x); d = unit((e - at(.93, x)) * [0, 1, 1]); f = at(.962, x) ; C = np.array([e + d * .008 - X_ * .030, e + d * .0125 - X_ * .012, e + d * .0125 + X_ * .008, e + d * .004 + X_ * .0165, e - d * .014 + X_ * .0165, e - d * .034 + X_ * .0125]); C = curve(C, 13); T = unit(np.gradient(C, axis=0)); s = unit(np.cross(X_, d)); sweep(C, s, np.cross(T, s), cham(.35, .5), .0110 * ip(np.linspace(0, 1, 13), [0, .5, .8, 1], [1, 1, 1.15, .25]), .0028, p.GOLD, "claw"); rivet(C[9] + X_ * .002, X_, .0050, p.GOLD, 10)
# ---- the hinge: ears, a bronze foot, the small valve, the pearl
for sg in (1, -1):
    u_ = np.linspace(0, 1, 13); v_ = np.linspace(0, 1, 9); Y0 = .030 + .150 * u_; zl = .012 - .010 * u_; zh = .175 * (1 - .42 * u_ ** 1.5) + .02 * u_; rid = lambda u: .0045 * np.abs(np.sin(u * np.pi * 5)); Q = np.stack([np.stack([.030 + .022 * np.sin(np.pi * (.2 + .7 * u_)) + rid(u_) + .012 * (1 - v), sg * (Y0 + (np.maximum(.030, .012 + .163 * v - .012) - .030) * (1 - u_)), zl + (zh - zl) * v], -1) for v in v_]) + H0; face(Q, uvs(p.SHELL, .5 + .48 * sg * u_[None], .10 + .5 * v_[:, None]), X_ + 0 * Q, "ear"); face(Q - X_ * .012, uvs(p.NACRE, .5 + .48 * sg * u_[None], .10 + .5 * v_[:, None]), -X_ + 0 * Q, "ear"); ring_ = np.concatenate([Q[0], Q[1:, -1], Q[-1][::-1][1:]]) - X_ * .006; T = unit(np.gradient(ring_, axis=0)); sweep(ring_, unit(np.cross(T, X_)), X_ + 0 * ring_, cham(.4, .4), .0042, .0095, p.GOLD, "mount")
env2 = lambda k, g: .440 * (.22 * np.sin(np.pi * np.clip(.10 + .74 * k, 0, 1)) * (1 - .75 * g ** 2) + .034 * k ** .8 - .02 * k ** 3 + .02 * k ** 4)
c2 = H0 + [.060, 0, -.012]; valve(c2, env2, .440, 1.25, .62, 11, np.array([.40, .62, .80, .92, 1.0]), fine=6, amp=.0170, lay=.0045, thick=.012, seed=6, spines=False, up=.018)
turned_([(0, -.037), (.0300, -.036), (.0520, -.030), (.0640, -.014), (.0660, .002), (.0600, .014), (.0480, .020), (.0460, .028), (.0360, .037), (.0220, .041), (0, .042)], p.BRONZE, H0 + [.034, 0, -.008], X_, seg=28); a = np.linspace(0, TAU, 73); rope(H0 + [.040, 0, -.008] + np.stack([0 * a, .0670 * np.cos(a), .0670 * np.sin(a)], -1), .0062, 8, p.ROPE, 3, True)
cp = H0 + np.array([.160, 0, .128]); q = np.linspace(-np.pi / 2, np.pi / 2, 15); lathe([(max(.062 * math.cos(x), 0), .062 * math.sin(x)) for x in q], p.LIGHT, cp, X_, 30, "pearl"); turned_([(.0480, -.062), (.0640, -.050), (.0700, -.030), (.0735, -.018), (.0735, -.008), (.0690, -.002), (.0610, -.004)], p.GOLD, cp, X_, seg=30)
for i in range(7): A = TAU * i / 7 + .22; d = np.array([0, math.cos(A), math.sin(A)]); q = np.linspace(0, 1, 9); th = -.12 + 1.02 * q; C = cp + d * (.0660 * np.cos(th))[:, None] + X_ * (.0660 * np.sin(th))[:, None]; T = unit(np.gradient(C, axis=0)); s = np.cross(X_, d); sweep(C, s, unit(C - cp), cham(.4, .5), .0098 * (1 - q) ** .7 + .0016, .0034 * (1.1 - .5 * q), p.GOLD, "claw")
# ---- the back: bars of bronze, the hand's bar
def on_back(y, z):
    v = np.array([(y - CY) / SX, z - H0[2]]); a_ = math.atan2(v[0], v[1]); r = np.hypot(*v); k = r / R / (1 - .10 * (abs(a_) / WD) ** 3); return float(inn(np.array(min(k, 1.)), np.array(np.clip(a_, -WD, WD)))[0])
for z_, w0 in ((.130, .235), (-.130, .300)):
    y = np.linspace(CY - w0, CY + w0, 21); C = np.stack([[on_back(v, z_) - .003 for v in y], y, 0 * y + z_], -1); C[:, 0] = np.minimum(C[:, 0], .5 * C[:, 0] + .25 * (np.roll(C[:, 0], 1) + np.roll(C[:, 0], -1))) if 0 else C[:, 0]; T = unit(np.gradient(C, axis=0)); sweep(C, Z_, unit(np.cross(T, Z_)), cham(.16, .5), .0165, .0040, p.BRONZE, "backbar"); [rivet(C[j] - X_ * .0036, (-1, 0, 0), .0064, p.GOLD) for j in (1, 6, 10, 14, 19)]
bx = min(on_back(0, .088), on_back(0, -.088)); shield_back(CY, CZ, bx + .003)


# ---- coral: it grows out of a foot spread over the shell, swells at each fork, leans to the light and thins out in blunt tips
def branch(c, d, L, r, depth, q, lean, v0=0., first=True):
    d = unit(d); m = 7; t = np.linspace(0, 1, m); s = unit(np.cross(d, X_ + .1 * Y_)); w = np.cross(s, d); b1, b2 = q.normal(0, .16, 2); C = np.asarray(c, float) + d * (L * t)[:, None] + (s * b1 + w * b2) * (L * np.sin(t * 2.2))[:, None] + lean * (L * .16 * t ** 2)[:, None]; T = unit(np.gradient(C, axis=0)); e = unit(np.cross(T, s + 0 * T)); f = np.cross(T, e); last = depth == 0; r1 = r * (.72 if not last else .60); rr = r + (r1 - r) * t ** .8
    if first: rr = rr * ip(t, [0, .10, .25, 1], [2.3, 1.45, 1.05, 1])
    if not last: rr = rr * ip(t, [0, .7, 1], [1, 1, 1.22])
    else: C = np.concatenate([C, C[-1:] + T[-1] * r1 * .7, C[-1:] + T[-1] * r1 * 1.05]); e, f = np.concatenate([e, e[-1:], e[-1:]]), np.concatenate([f, f[-1:], f[-1:]]); rr = np.r_[rr * ip(t, [0, .7, 1], [1, .95, 1.25]), r1 * .85, r1 * .12]
    n = 9 if depth > 1 else 8 if depth else 7; a = np.linspace(0, TAU, n + 1); bump = 1 + .13 * np.sin(a[None] * 3 + np.arange(len(C))[:, None] * 1.7 + q.uniform(0, 6)) + .09 * q.normal(size=(len(C), n + 1)) * np.r_[np.ones(n), 0]; bump[:, -1] = bump[:, 0]; G = C[:, None] + (e[:, None] * np.cos(a)[None, :, None] + f[:, None] * np.sin(a)[None, :, None] * .82) * (rr[:, None] * bump)[..., None]; v1 = v0 + (1 - v0) * (.42 if depth else 1.); face(G, uvs(p.CORAL, .02 + .96 * a[None] / TAU, .02 + .96 * (v0 + (v1 - v0) * np.linspace(0, 1, len(C)))[:, None]), G - C[:, None], "coral")
    if last: return
    k = 3 if (depth == 2 and q.random() < .55) else 2; A0 = q.uniform(0, TAU)
    for i in range(k): A = A0 + TAU * i / k + q.normal(0, .3); o = e[-1] * math.cos(A) + f[-1] * math.sin(A) * .75; g = q.uniform(.50, .82) * (.75 if i == 0 else 1.05); branch(C[-1] - T[-1] * r1 * .35, T[-1] + o * g, L * q.uniform(.62, .92), r1 * (1.02 if i == 0 else .84), depth - 1, q, lean, v1, False)
    if depth >= 1 and q.random() < .7: A = q.uniform(0, TAU); o = e[3] * math.cos(A) + f[3] * math.sin(A); branch(C[3] + o * rr[3] * .4, o + T[3] * .5, L * .30, rr[3] * .52, 0, q, lean, v1 * .8, False)
for i, (k, x, L, r, dep, d) in enumerate(((.965, .72, .105, .0165, 3, (.55, .8, .75)), (.90, .97, .090, .0140, 3, (.45, .95, .35)), (.955, -.80, .088, .0145, 3, (.55, -.9, .55)), (.64, -.985, .080, .0135, 2, (.50, -.95, .30)), (.50, .985, .072, .0125, 2, (.60, .9, .25)), (.985, .27, .062, .0110, 2, (.55, .15, .8)))): branch(at(k, x, -.006), np.array(d), L, r, dep, np.random.default_rng(31 + i), Z_ * .6 + X_ * .2)
# ---- barnacles, a string of pearls
def barnacle(c, n, r, q):
    n = unit(n); e = unit(np.cross(n, (.2, .5, 1))); f = np.cross(n, e); a = np.linspace(0, TAU, 13); rid = 1 + .10 * np.cos(a * 6 + q.uniform(0, 6)); rows = [(1.05, -.15), (.96, .22), (.78, .58), (.58, .82), (.44, .84), (.36, .60)]; G = np.stack([c + n * (r * h) + (e * np.cos(a)[:, None] + f * np.sin(a)[:, None]) * (r * w * (rid if i < 3 else 1 + 0 * a))[:, None] for i, (w, h) in enumerate(rows)]); lean = (e * q.normal(0, .10) + f * q.normal(0, .10)); G += lean * (r * np.array([h for _, h in rows]))[:, None, None]; face(G[:4], uvs(p.BARN, .02 + .96 * a[None] / TAU, np.linspace(.02, .7, 4)[:, None]), G[:4] - c, "barnacle"); face(off(G[3:]), uvs(p.BARN, .02 + .96 * a[None] / TAU, np.linspace(.7, .98, 3)[:, None]), n + 0 * G[3:], "barnacle"); lathe([(.37 * r, 0), (0, .08 * r)], p.DARK, G[-1].mean(0) - n * .02 * r, n, 8, "dark")
for j, (k, x, m, R0) in enumerate(((.80, -.62, 7, .0165), (.70, .52, 7, .0155), (.56, -.38, 6, .0150), (.92, -.18, 5, .0140), (.52, .66, 5, .0145), (.86, .40, 4, .0125))):
    q = np.random.default_rng(60 + j)
    for i in range(m): rr = R0 * (1 - .10 * i) * q.uniform(.8, 1.1); A = i * 2.4 + q.uniform(-.3, .3); dd = R0 * 1.05 * math.sqrt(i) * 1.02; a_ = x * WD; dy, dz = dd * math.cos(A), dd * math.sin(A); v = at(k, x) + [0, dy, dz]; w_ = np.array([(v[1] - CY) / SX, v[2] - H0[2]]); aa = math.atan2(*w_); kk = np.hypot(*w_) / R / (1 - .10 * (abs(aa) / WD) ** 3); c = at(kk, aa / WD, -.0005); barnacle(c, X_ + Y_ * dy * 8 + Z_ * dz * 8, rr, q)
for sg in (1, -1):
    A, Bp = at(.60, sg * .93, .012), c2 + np.array([.110, sg * .085, .250]); t = np.linspace(0, 1, 60); C = A + (Bp - A) * t[:, None] - Z_ * (.075 * np.sin(np.pi * t))[:, None] + X_ * (.050 * np.sin(np.pi * t))[:, None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; n = 15; sz = .0078 + .0052 * np.sin(np.pi * (np.arange(n) + .5) / n); pos_ = np.cumsum(sz * 2) - sz; pos_ = pos_ / (pos_[-1] + sz[-1]) * L[-1]; tube(C[::4], .0017, p.CORD, "cord", 5, 4)
    for s_, r in zip(pos_, sz * min(1, L[-1] / (sz * 2).sum())): c = np.array([np.interp(s_, L, C[:, i]) for i in range(3)]); q = np.linspace(-np.pi / 2, np.pi / 2, 7); lathe([(max(r * math.cos(x), 0), r * math.sin(x)) for x in q], p.PEARL, c, X_, 10, "bead")
    for c in (A, Bp): turned_([(.0100, -.010), (.0125, -.004), (.0100, .003), (.0050, .006), (0, .0065)], p.GOLD, c, X_, seg=12)
save(os.path.join(SETS, "clamshield_n", "shape"), "shield")
