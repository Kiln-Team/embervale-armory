"""Blender (headless): the Coral Regent's shield, made anew: one single great scallop: nine strong ribs from the hinge to a deeply scalloped edge, fine growth across them, ears at the hinge, the pearl in the
hinge's own mount; coral that swells, forks and thins out, barnacles; the back is the hollow inside of the same shell. Outline, hand's bar and axes as before; the front stands at
least as far out as the old one's ribs. -> clamshield2_n/shape/glb/shield.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wild import *  # noqa
import importlib
begin_(); S.p = NS(S1=p.GOLD, S2=p.CORAL, S3=p.HIDE); CY, CZ = .150, -.12; H0 = np.array([.080, CY, CZ - .560]); WD, R, SX = 1.22, 1.060, .375; rg = np.random.default_rng(4)
GR = np.array([.16, .27, .37, .465, .55, .63, .70, .765, .825, .88, .93, .97, 1.0]); T8 = .0095
def prof(a_): f = np.cos(8 * np.pi * np.asarray(a_) / WD); u = (1 - f) / 2; return 1 - 2 * u ** 1.9, np.clip((u - .62) / .38, 0, 1) ** 1.5
def srf(k, a_, lv=0., sh=0.):
    """the shell's front at k (0 hinge, 1 edge), a_ (angle); ridges where the old one had them, wider on top, so never behind it; sh: that far towards the back"""
    g = np.abs(a_) / WD; p_, no = prof(a_); rad = R * k * (1 + .030 * p_ * k ** 2 - .040 * no * np.clip((k - .80) / .20, 0, 1) ** 1.5) * (1 - .10 * g ** 3); h = R * (.125 * np.sin(np.pi * np.clip(.10 + .74 * k, 0, 1)) * (1 - .75 * g ** 2) + .024 * p_ * k ** .8 + .016 * p_ * k ** 4 - .02 * k ** 3) + .0145 + .0026 * np.asarray(lv) ** 2 * (.4 + .6 * (p_ > -.6)) - sh
    return H0 + np.stack(np.broadcast_arrays(h, SX * np.sin(a_) * rad, np.cos(a_) * rad), -1)
am = np.linspace(-WD, WD, 8 * 11 + 1); ks, lv = [.05], [0.]
for j, s_ in enumerate(GR):
    p0 = .05 if j == 0 else GR[j - 1]
    for t in ((.4, .75, 1) if s_ - p0 > .045 else (.6, 1)): ks.append(p0 + (s_ - p0) * t); lv.append(t)
    if j < len(GR) - 1: ks.append(s_ + .0022); lv.append(0.)
ks, lv = np.array(ks), np.array(lv); G = srf(ks[:, None], am[None], lv[:, None]); U_ = .02 + .96 * (am / WD + 1) / 2; face(G, uvs(p.SHELL, U_[None], (.02 + .96 * ks)[:, None]), X_ + 0 * G, "shell"); M = G[-1]
kb = np.r_[np.linspace(.05, .93, 15), .985, 1.0]; ab = np.linspace(-WD, WD, 8 * 8 + 1); Bk = srf(kb[:, None], ab[None], 0., T8 * np.where(kb > .99, .75, 1)[:, None]); face(Bk, uvs(p.NACRE, (.02 + .96 * (ab / WD + 1) / 2)[None], (.02 + .96 * kb)[:, None]), -X_ + 0 * Bk, "inside")
I = srf(1., am, 0., T8 * .75); F = np.stack([M, I]); o = unit(np.stack([0 * am, np.sin(am) * .8, np.cos(am) * .6 + .3], -1)); face(off(F), uvs(p.NACRE, U_[None], np.array([[.965], [.98]])), o[None] + 0 * F, "margin")
for e, sg in ((0, -1), (-1, 1)): A = G[:, e]; Bq = A - X_ * T8; F = np.stack([A, Bq]); face(off(F), uvs(p.NACRE, np.array([[.02], [.04]]), (.02 + .96 * ks)[None]), Y_ * sg + 0 * F, "side")
at = lambda k, x, h=0.: srf(np.array(float(k)), np.array(float(x) * WD)) + X_ * h
inn = lambda k, a_: srf(k, a_, 0., T8)
# ---- the gold edge
sd0, sd1 = [np.array([at(k, s, -T8 / 2) for k in np.linspace(.50, .985, 9)]) for s in (-1, 1)]; L = np.concatenate([sd0, M - X_ * T8 / 2, sd1[::-1]]); T = unit(np.gradient(L, axis=0)); o = unit(np.cross(X_, T)); o = o * np.sign((o * (L - [0, CY, CZ])).sum(1))[:, None]; sweep(L + o * .0012, o, unit(np.cross(o, T)) * 1.0, cham(.45, .45), .0056, .0088, p.GOLD, "mount")
# ---- ears at the hinge, ribbed like the shell; the hinge's mount and in it the pearl
for sg in (1, -1):
    u_, v_ = np.linspace(.10, 1, 11), np.linspace(0, 1, 17); E0 = np.stack([ip(v_, [0, .5, 1], [.232, .210, .184]) - .012 * np.sin(np.pi * v_), ip(v_, [0, .5, 1], [.116, .154, .196])], -1); ku = u_ * .190 / (math.cos(WD) * R * .9); hs = np.array([srf(np.array(k), np.array(WD))[0] for k in ku]); rd = .0042 * np.abs(np.sin(v_ * np.pi * 4)) ** .7; Q = np.stack([hs[:, None] - .003 - .034 * ((1 - v_)[None] * u_[:, None]) + rd[None] * u_[:, None], CY + sg * u_[:, None] * E0[None, :, 0], H0[2] + u_[:, None] * E0[None, :, 1]], -1)
    face(Q, uvs(p.SHELL, (.5 + sg * (.02 + .10 * v_))[None], .04 + .55 * u_[:, None]), X_ + 0 * Q, "ear"); face(Q - X_ * .008, uvs(p.NACRE, (.5 + sg * (.02 + .10 * v_))[None], .04 + .55 * u_[:, None]), -X_ + 0 * Q, "ear"); L = np.concatenate([Q[:, 0], Q[-1, 1:]]) - X_ * .004; T = unit(np.gradient(L, axis=0)); o = unit(np.cross(T, X_)); sweep(L, o, unit(np.cross(o, T)), cham(.45, .45), .0052, .0082, p.GOLD, "mount")
hz = H0 + [.040, 0, .004]; turned_([(0, -.044), (.0300, -.043), (.0500, -.036), (.0600, -.018), (.0620, .000), (.0580, .016), (.0480, .026), (.0470, .034), (.0400, .042), (.0330, .046), (0, .047)], p.BRONZE, hz, X_, seg=28); a = np.linspace(0, TAU, 65); rope(hz + np.stack([0 * a + .006, .0635 * np.cos(a), .0635 * np.sin(a)], -1), .0056, 8, p.ROPE, 3, True)
rp = .0400; cp = hz + [.078, 0, .010]; q = np.linspace(-np.pi / 2, np.pi / 2, 13); lathe([(max(rp * math.cos(x), 0), rp * math.sin(x)) for x in q], p.LIGHT, cp, X_, 26, "pearl"); turned_([(.0300, -.040), (.0400, -.034), (.0440, -.024), (.0455, -.012), (.0435, -.006), (.0390, -.007)], p.GOLD, cp, X_, seg=26)
for i in range(5): A = TAU * i / 5 + np.pi / 2; d = np.array([0, math.cos(A), math.sin(A)]); q = np.linspace(0, 1, 9); th = -.12 + .98 * q; C = cp + d * ((rp + .0022) * np.cos(th))[:, None] + X_ * ((rp + .0022) * np.sin(th))[:, None]; sweep(C, np.cross(X_, d), unit(C - cp), cham(.4, .5), .0076 * (1 - q) ** .7 + .0013, .0026 * (1.1 - .5 * q), p.GOLD, "claw")
# ---- the back: the hand's bar on two feet
def on_back(y, z): v = np.array([(y - CY) / SX, z - H0[2]]); a_ = math.atan2(v[0], v[1]); k = np.hypot(*v) / R / (1 - .10 * (abs(a_) / WD) ** 3); return float(inn(np.array(min(k, 1.)), np.array(np.clip(a_, -WD, WD)))[0])
bx = min(on_back(0, .088), on_back(0, -.088)); shield_back(CY, CZ, bx + .004)


# ---- coral: it grows out of a foot spread over the shell, swells at each fork, leans to the light and thins out in blunt tips
for i, (k, x, L, r, dep, d) in enumerate(((.965, .70, .110, .0270, 3, (.55, .8, .75)), (.88, .97, .095, .0235, 3, (.45, .95, .35)), (.945, -.80, .092, .0240, 3, (.55, -.9, .55)), (.64, -.985, .084, .0215, 2, (.50, -.95, .30)), (.60, .985, .076, .0200, 2, (.60, .9, .25)), (.985, .25, .066, .0170, 2, (.55, .15, .8)))): branch(at(k, x * .97, -.016), np.array(d), L, r, dep, np.random.default_rng(31 + i), Z_ * .6 + X_ * .2)
# ---- barnacles, a string of pearls
def barnacle(c, n, r, q):
    n = unit(n); e = unit(np.cross(n, (.2, .5, 1))); f = np.cross(n, e); a = np.linspace(0, TAU, 13); rid = 1 + .10 * np.cos(a * 6 + q.uniform(0, 6)); rows = [(1.05, -.15), (.96, .22), (.78, .58), (.58, .82), (.44, .84), (.36, .60)]; G = np.stack([c + n * (r * h) + (e * np.cos(a)[:, None] + f * np.sin(a)[:, None]) * (r * w * (rid if i < 3 else 1 + 0 * a))[:, None] for i, (w, h) in enumerate(rows)]); lean = (e * q.normal(0, .10) + f * q.normal(0, .10)); G += lean * (r * np.array([h for _, h in rows]))[:, None, None]; face(G[:4], uvs(p.BARN, .02 + .96 * a[None] / TAU, np.linspace(.02, .7, 4)[:, None]), G[:4] - c, "barnacle"); face(off(G[3:]), uvs(p.BARN, .02 + .96 * a[None] / TAU, np.linspace(.7, .98, 3)[:, None]), n + 0 * G[3:], "barnacle"); lathe([(.37 * r, 0), (0, .08 * r)], p.DARK, G[-1].mean(0) - n * .02 * r, n, 8, "dark")
for j, (k, x, m, R0) in enumerate(((.84, -.50, 6, .0150), (.72, .50, 7, .0145), (.50, -.50, 5, .0135), (.93, .02, 4, .0120), (.44, .75, 4, .0120))):
    q = np.random.default_rng(60 + j)
    for i in range(m): rr = R0 * (1 - .10 * i) * q.uniform(.8, 1.1); A = i * 2.4 + q.uniform(-.3, .3); dd = R0 * 1.05 * math.sqrt(i) * 1.02; a_ = x * WD; dy, dz = dd * math.cos(A), dd * math.sin(A); v = at(k, x) + [0, dy, dz]; w_ = np.array([(v[1] - CY) / SX, v[2] - H0[2]]); aa = math.atan2(*w_); kk = np.hypot(*w_) / R / (1 - .10 * (abs(aa) / WD) ** 3); c = at(kk, aa / WD, -.0005); barnacle(c, X_ + Y_ * dy * 8 + Z_ * dz * 8, rr, q)
save(os.path.join(SETS, "clamshield2_n", "shape"), "shield")
