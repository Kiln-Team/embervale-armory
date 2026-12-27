"""Blender (headless): the Glacierheart shield, made anew: plates of cut ice laid over each other behind a great clear pane in which something old lies frozen; two bands of cold steel
go across, hook over the frame and hold the pane with claws. Same outline, hand's bar and axes as before. -> icewall_n/shape/glb/shield.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shields import *  # noqa
from ice_n import CY, CZ, HW, HH, wd, PANE
begin_(); S.p = NS(S1=p.STEEL, S2=p.RIMICE, S3=p.HIDE); rg = np.random.default_rng(4); bx = lambda y, z=0: .118 - .85 * (np.asarray(y, float) - CY) ** 2; at_ = lambda Y, Z, h=0.: np.stack(np.broadcast_arrays(bx(CY + HW * np.asarray(Y, float)) + h, CY + HW * np.asarray(Y, float), CZ + HH * np.asarray(Z, float)), -1)
# ---- the outline, its frame, the back
K_ = np.linspace(0, 1, 33); s = np.linspace(-1, 1, 25); Y = s[None] * wd(K_)[:, None]; Zz = (-1 + 2 * K_[:, None]) - .10 * (1 - s[None] ** 2) * (1 - K_[:, None]) ** 3 + .06 * (1 - np.abs(s[None])) * K_[:, None] ** 5; P = at_(Y, Zz); E_ = even(hoop(P), 89)
Q = P - X_ * .026; face(Q, uvs(p.WOOD, .5 + .48 * Y, .5 + .45 * Zz), np.broadcast_to(-X_, P.shape), "back"); face(P + X_ * .001, uvs(p.ICE, .5 + .48 * Y, .55 + .40 * (1 - np.abs(Y))), np.broadcast_to(X_, P.shape), "under")
frame(E_, .0135, .0205, p.STEEL, cham(.38, .30), (0, -.010)); frame(E_, .0052, .0040, p.STEEL, cham(.4, .5), (-.004, .0125))
back(bx, lambda z: tuple(CY + HW * np.array([-1, 1]) * (wd((z - CZ) / HH / 2 + .5) - .02)), (CZ + .66 * HH, CZ - .62 * HH), -.026, p.STEEL, p.STEEL, CZ); shield_back(CY, CZ, .090)


# ---- cut plates
def clip_(poly, n, d):
    out = []
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        fa, fb = a @ n - d, b @ n - d
        if fa <= 0: out.append(a)
        if fa * fb < 0: out.append(a + (b - a) * fa / (fa - fb))
    return np.array(out)
def tidy(q, m):
    """short sides melt into one corner"""
    q = list(q)
    while len(q) > 4:
        L = [np.linalg.norm(q[i] - q[(i + 1) % len(q)]) for i in range(len(q))]; i = int(np.argmin(L))
        if L[i] > m: break
        j = (i + 1) % len(q); q[i] = (q[i] + q[j]) / 2; q.pop(j)
    q = np.array(q); u_ = lambda a: a / np.linalg.norm(a, axis=1)[:, None]
    while len(q) > 4:                                                # and corners that hardly turn go
        a, b = u_(q - np.roll(q, 1, 0)), u_(np.roll(q, -1, 0) - q); t = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]); i = int(np.argmin(t))
        if t[i] > .14: break
        q = np.delete(q, i, 0)
    return q
def grown(q, d):
    """every side moved outwards by d (inwards if less than 0)"""
    q = np.asarray(q); a = q - np.roll(q, 1, 0); n = np.stack([a[:, 1], -a[:, 0]], -1); n /= np.linalg.norm(n, axis=1)[:, None]; c = q.mean(0); n *= np.sign(((q - c) * n).sum(1))[:, None]; h = (q * n).sum(1) + d; n2, h2 = np.roll(n, -1, 0), np.roll(h, -1); D = n[:, 0] * n2[:, 1] - n[:, 1] * n2[:, 0]; return np.stack([(h * n2[:, 1] - h2 * n[:, 1]) / D, (n[:, 0] * h2 - n2[:, 0] * h) / D], -1)
def cut_plate(q, h0, t, bev, tilt=(0, 0), place=p.ICE, u0=0.):
    """a flat gem: sides, a steep bevel, a narrow one, a table that leans a little"""
    m = len(q); c = q.mean(0); T0 = bx(c[0]) + h0 + t; gy = -1.7 * (c[0] - CY); tab = lambda w, h: np.stack([T0 + h + (gy + tilt[0]) * (w[:, 0] - c[0]) + tilt[1] * (w[:, 1] - c[1]), w[:, 0], w[:, 1]], -1); side = lambda w, h: np.stack([bx(w[:, 0]) + h0 + h, w[:, 0], w[:, 1]], -1)
    T0 -= max(float((tab(q, 0)[:, 0] - bx(q[:, 0])).max()) - .0225, 0); T0 += max(.0085 - float((tab(np.concatenate([q, (q + np.roll(q, 1, 0)) / 2, c[None]]), 0)[:, 0] - bx(np.concatenate([q, (q + np.roll(q, 1, 0)) / 2, c[None]])[:, 0])).min()), 0); a = tab(grown(q, -bev), 0); b = tab(grown(q, -bev * .55), -t * .20); low = tab(q, -t * .62); R = [side(q, -.004), low, b, a]; V_ = [.03, .10, .26, .42]; per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(q, -1, 0) - q, axis=1))]; per /= per[-1]
    for lo in range(3):
        for i in range(m): j = (i + 1) % m; G = np.stack([np.stack([R[lo][i], R[lo][j]]), np.stack([R[lo + 1][i], R[lo + 1][j]])]); o = np.array([.5 if lo else .1, *((q[i] + q[j]) / 2 - c) / .1]); face(off(G), uvs(place, np.array([per[i], per[i + 1]])[None] * .94 + .03, np.array(V_[lo:lo + 2])[:, None]), np.broadcast_to(o, G.shape), "plate")
    cc = tab(c[None], 0)[0]; rad = np.linspace(0, 1, 3)[:, None, None]; loop_ = np.concatenate([a, a[:1]]); G = loop_[None] * (1 - rad) + cc * rad; face(off(G), uvs(place, (.03 + .94 * per)[None], (.42 + .56 * rad[:, :, 0])), np.broadcast_to(X_, G.shape), "table")


out_ = tidy(np.stack([E_[:-1, 1], E_[:-1, 2]], -1), .030); out_ = grown(out_, -.004) if len(out_) else out_
seeds = np.array([(0, .93), (-.40, .80), (.43, .83), (-.78, .60), (.80, .54), (-.90, .22), (.92, .14), (-.88, -.17), (.86, -.25), (-.70, -.53), (.68, -.60), (-.24, -.62), (.27, -.58), (-.02, -.93), (-.42, -.84), (.40, -.88), (0, .15)]) * [HW, HH] + [CY, CZ]
for i, a in enumerate(seeds[:-1]):
    q = out_.copy()
    for j, b in enumerate(seeds):
        if j != i: n = (b - a) / np.linalg.norm(b - a); q = clip_(q, n, (a + b) / 2 @ n) if j < len(seeds) - 1 else q
    pq = np.array(PANE) * [HW, HH] + [CY, CZ]; pe = np.roll(pq, -1, 0) - pq; pn = np.stack([pe[:, 1], -pe[:, 0]], -1); pn /= np.linalg.norm(pn, axis=1)[:, None]; pn *= np.sign(((pq - pq.mean(0)) * pn).sum(1))[:, None]; pd = ((a - pq) * pn).sum(1); j = int(np.argmax(pd)); q = clip_(q, -pn[j], -(pq[j] @ pn[j] - .036))      # it goes a little way under the pane
    lay = [0, 2, 1][i % 3]; q = tidy(q, .026); q = grown(q, .0035 if lay == 0 else -.0010); cut_plate(q, .000 + .0042 * lay, .0125 + .003 * rg.random(), .0135 + .004 * rg.random(), rg.uniform(-.030, .030, 2), u0=i / 16)
# ---- the pane: clear, bowed with the shield, a double bevel round it
q = np.array(PANE) * [HW, HH] + [CY, CZ]; n_ = 8; ring_ = lambda w: np.concatenate([w[i] + (w[(i + 1) % len(w)] - w[i]) * np.linspace(0, 1, n_, False)[:, None] for i in range(len(w))] + [w[:1]]); on = lambda w, h: np.stack([bx(w[:, 0]) + h, w[:, 0], w[:, 1]], -1); H0 = .0300
for (d0, h0, v0), (d1, h1, v1) in (((0, .006, .03), (0, H0 - .0125, .10)), ((0, H0 - .0125, .10), (-.0150, H0 - .0035, .24)), ((-.0150, H0 - .0035, .24), (-.0240, H0, .36))):
    a, b = ring_(grown(q, d0)), ring_(grown(q, d1))
    for i in range(len(q)): sl = slice(i * n_, (i + 1) * n_ + 1); G = np.stack([on(a[sl], h0), on(b[sl], h1)]); m_ = (a[sl].mean(0) - q.mean(0)); face(off(G), uvs(p.PANE, np.linspace(i, i + 1, n_ + 1)[None] / len(q) * .94 + .03, np.array([v0, v1])[:, None]), np.broadcast_to(np.array([.3 if h1 > h0 else .1, *m_ * 8]), G.shape), "pane")
a = ring_(grown(q, -.0240)); f = np.linspace(0, 1, 9)[:, None, None]; G = a[None] * (1 - f) + q.mean(0) * f; G3 = np.stack([bx(G[..., 0]) + H0, G[..., 0], G[..., 1]], -1); face(off(G3), uvs(p.PANE, np.linspace(.03, .97, a.shape[0])[None], .36 + .62 * f[..., 0]), np.broadcast_to(X_, G3.shape), "pane")
# ---- the bands
for zz, sg in ((.80, -1), (-.485, 1)):
    w = float(wd((zz + 1) / 2)); y = np.linspace(-w, w, 21); bow = lambda y: zz + .030 * np.cos(y * 2.6) * -sg; C = at_(y, bow(y), .0305); e = at_(np.array([w + .030]), bow(np.array([w])), 0)[0]
    tail = lambda s_: np.array([at_(s_ * (w + .040), bow(w), .012), at_(s_ * (w + .058), bow(w), -.012), at_(s_ * (w + .040), bow(w), -.0360), at_(s_ * (w - .06), bow(w), -.0345)]); C = np.concatenate([tail(-1)[::-1], C[1:-1], tail(1)]); T = unit(np.gradient(C, axis=0)); e2 = np.cross(Z_, T); e2 *= np.sign(e2[len(C) // 2][0]); sweep(C, Z_, unit(e2), [(-1, -1), (-1, .3), (-.82, 1), (-.62, 1), (-.52, .45), (.52, .45), (.62, 1), (.82, 1), (1, .3), (1, -1)], .0285 * np.r_[.62, .75, .9, 1, np.ones(len(C) - 8), 1, .9, .75, .62], .0062, p.STEEL, "band")
    for v in (-.90, -.60, .60, .90): rivet(at_(v * w, bow(v * w), .0330), unit(np.array([1, 1.7 * HW * v * w, 0])), .0085, p.STEEL, 12)
    for v in (-.36, 0, .36):                                         # claws over the pane's edge
        k = np.linspace(0, 1, 9); z = bow(v) + sg * (.03 + (.125 + .040 * (v == 0)) * k); H = at_(0 * k + v * w * (1 - .10 * k), z, ip(k, [0, .25, .55, 1], [.0312, .0345, .0355, .0308])); T = unit(np.gradient(H, axis=0)); o = np.cross(T, Y_); o *= np.sign(o[:, :1]); sweep(H, Y_, o, [(-1, -1), (-1, 0), (0, 1), (1, 0), (1, -1)], .0165 * ip(k, [0, .3, .6, .85, 1], [1.05, .62, .95, .60, .05]), .0056 * ip(k, [0, .7, 1], [1, 1, .4]), p.STEEL, "claw"); rivet(H[0] + X_ * .0035, X_, .0078, p.STEEL, 12)


# ---- ice that has grown out from behind the frame
def cut_ice(c, d, L, r, flat=.80, sides=6, bevel=.20, shoulder=.72, root=.66, seed=0):
    q = np.random.default_rng(seed); d = unit(np.asarray(d, float)); x_ = np.array([.25, 1., .1]); e1 = unit(np.cross(d, X_)); e2 = np.cross(d, e1); a = np.linspace(0, TAU, sides, False) + q.uniform(-.15, .15, sides); half_ = TAU / sides / 2 * bevel; A = np.stack([a - half_, a + half_], 1).ravel(); O = e1 * np.cos(A)[:, None] + e2 * (flat * np.sin(A))[:, None]
    w = np.repeat(q.uniform(.90, 1.10, sides), 2)[:, None]; sh = np.repeat(shoulder + q.uniform(-.10, .10, sides), 2)[:, None]; c = np.asarray(c, float); tip = c + d * L + (e1 * q.normal() * .18 + e2 * q.normal() * .12) * r; G = [c + O * r * root * w, c + d * (L * sh) + O * (r * w), c + d * (L * (sh + (1 - sh) * .62)) + O * (r * .50 * w), np.broadcast_to(tip, O.shape) + O * r * .035]; G = np.stack([np.concatenate([x, x[:1]]) for x in G]); V_ = np.array([.99, .30, .11, .01]); m = 2 * sides
    for i in range(m):
        for lo, hi in ((0, 2), (1, 4)): P = G[lo:hi, i:i + 2]; mid = P.mean((0, 1)); o = mid - (c + d * ((mid - c) @ d)); face(off(P), uvs(p.RIMICE, np.array([[.03 + .94 * i / m, .03 + .94 * (i + .9) / m]]), V_[lo:hi, None]), np.broadcast_to(o, P.shape), "ice")
def grow(Y, Z, ang, L, r, out=.12, seed=0): cut_ice(at_(Y, Z, -.004) + np.array([0, -math.sin(ang), -math.cos(ang)]) * .020, (out, math.sin(ang), math.cos(ang)), L, r, seed=seed)
for i, (Y0, ang, L, r) in enumerate(((-.60, -.52, .150, .0205), (-.44, -.30, .105, .0165), (-.29, -.20, .140, .0200), (-.14, -.06, .108, .0170), (.01, .03, .128, .0225), (.17, .12, .100, .0165), (.31, .24, .145, .0205), (.46, .34, .100, .0160), (.60, .56, .155, .0205))): r *= 1.32; grow(Y0, 1.0 + .045 * (1 - abs(Y0)), ang, min(L, (.597 - (CZ + HH * (1.0 + .045 * (1 - abs(Y0))) - .020 * math.cos(ang))) / math.cos(ang)), r, .10, 20 + i)
for i, (sd, Z0, ang, L, r) in enumerate(((1, .52, 1.05, .085, .0150), (1, .46, 1.35, .062, .0125), (1, .02, 1.25, .074, .0145), (1, -.05, 1.60, .056, .0115), (1, -.55, 1.90, .078, .0140), (-1, .50, 1.10, .078, .0145), (-1, .10, 1.20, .080, .0150), (-1, .03, 1.52, .058, .0120), (-1, -.42, 1.75, .072, .0140), (-1, -.49, 2.05, .055, .0115))): grow(sd * float(wd((Z0 + 1) / 2)), Z0, sd * ang, L * 1.15, r * 1.3, .22, 50 + i)
for i, (Y0, ang, L, r) in enumerate(((-.27, -2.62, .072, .0145), (-.12, -2.90, .085, .0165), (.03, 3.10, .1000, .0200), (.17, 2.82, .080, .0155), (.29, 2.50, .066, .0135))): z0 = -1.0 - .085 * (1 - abs(Y0) / .30 * .9); grow(Y0, z0, ang, min(L, (CZ + HH * z0 + .020 * -math.cos(ang) + .802) / -math.cos(ang)), r * 1.25, .10, 80 + i)
save(os.path.join(SETS, "icewall_n", "shape"), "shield")
