"""Blender (headless): the Fang-Back in the chosen look, made finer: a ground edge, runes cut into the steel and filled with ember, wolf teeth lashed into a rail along the back, a guard of iron bones;
the wolf's head at the foot is the present one. Size, grip and what hangs from it as before. -> fangback_n/shape/glb/falchion.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from first import *  # noqa
import numpy as np
sys.path.insert(0, os.path.join(SETS, "pairs_throw_trial")); from make_fine import read, write
begin_(); S.p = NS(S1=p.GOLD, S2=p.TUSK, S3=p.HIDE); n = 60; k = np.linspace(0, 1, n); z = .128 + .822 * k
ed = ip(z, [.128, .16, .19, .24, .28, .33, .37, .42, .46, .51, .55, .60, .64, .69, .73, .78, .82, .87, .91, .95], [-.040, -.040, -.0415, -.044, -.047, -.051, -.0555, -.060, -.063, -.065, -.065, -.0638, -.061, -.0565, -.050, -.0415, -.0305, -.0145, .004, .0322]); bk = ip(z, [.128, .20, .30, .40, .50, .56, .62, .68, .73, .765, .782, .80, .84, .88, .92, .95], [.044, .046, .049, .051, .053, .055, .057, .062, .074, .088, .0925, .0885, .0770, .0640, .0480, .0338])
E, B = np.stack([0 * k, ed, z], -1), np.stack([0 * k, bk, z], -1); tp = ip(k, [0, .6, .85, 1], [1.05, 1, .85, .06]); blade(E, B, tp, ip(k, [0, .8, 1], [.235, .22, .42]), .735, 0 * k, 5, .0078, .032)
at = lambda q, a_: np.array([np.interp(q, k, (E + (B - E) * a_)[:, i]) for i in range(3)]); hx = lambda q: float(np.interp(q, k, tp)) * .0078
# ---- the runes: a cut with a bright lip, ember in it
RUNES = [[[(-.8, -1), (-.6, .55), (.8, 1), (.5, -1)]], [[(0, 1), (.8, 0), (0, -1), (-.8, 0), (0, 1)]], [[(-.9, -.6), (.9, .5)], [(.05, 1), (-.1, -1)]], [[(-.8, 1), (.8, 0), (-.7, -1)]], [[(0, -1), (0, 1)], [(-.9, .2), (0, 1), (.9, .2)]], [[(.5, -1), (.3, 1), (-.8, .1), (.35, -.25)]], [[(-.8, 1), (.8, -1)], [(.8, 1), (-.8, -1)]], [[(.7, -1), (.4, 1), (-.7, .35)], [(.55, .15), (-.5, -.45)]]]
for i, R in enumerate(RUNES):
    q = .855 - .0915 * i; c = at(q, .455); w_ = float(np.linalg.norm(at(q, 1) - at(q, 0))) * .135; t = unit(at(q + .02, .455) - at(q - .02, .455)); o = np.array([0, t[2], -t[1]])
    for L in R:
        P = np.array([c + o * a_ * w_ + t * b_ * .0215 for a_, b_ in L])
        for A, D in zip(P[:-1], P[1:]):
            d = unit(D - A); s = np.cross(d, X_); Q = np.stack([A - d * .0012, A + (D - A) * .5, D + d * .0012])
            for x in (1, -1): h_ = X_ * x * hx(q); sweep(Q + h_ * 1.005, s, X_ * x, cham(.25, .5), np.full(3, .0036), np.full(3, .0010), p.STEEL, "lip"); sweep(Q + h_ * 1.02, s, X_ * x, cham(.3, .5), np.full(3, .0021), np.full(3, .0015), p.LIGHT, "rune")
# ---- the rail and its teeth
qs = np.linspace(.035, .485, 30); C = np.stack([at(v, 1.0) for v in qs]) - Y_ * .0030; T = unit(np.gradient(C, axis=0)); sweep(C, np.cross(T, X_), X_, cham(.35, .35), np.full(30, .0085), np.full(30, .0118), p.IRON, "rail")
for i in range(9):
    v = .062 + .0505 * i; b = at(v, 1.0); f = .92 + .16 * ((i * 5) % 3) / 2; horn(np.array([b + np.array([0, -.004, -.004]), b + np.array([0, .0055, .008]), b + np.array([0, .0135, .021 * f]), b + np.array([0, .0165, .040 * f])]), .0098, rope_=0, place=p.TUSK, seg=12, squash=.88)
    for x in (1, -1): lathe([(.0036, -.001), (.0033, .0016), (0, .0028)], p.GOLD, b + np.array([x * .0114, -.0030, .0215]), (x, 0, 0), 7, "rivet")
    a = np.linspace(0, TAU * 2, 33); rope(np.stack([.0132 * np.cos(a), b[1] - .0030 + .0112 * np.sin(a), b[2] + .001 + .0038 * a / TAU], -1), .0018, 5, p.CORD)
# ---- the guard: two bones of iron, a tooth over the blade's root
G_ = curve(np.array([(0, -.113, .128), (0, -.090, .1085), (0, -.055, .0985), (0, 0, .0960), (0, .055, .1010), (0, .090, .1150), (0, .113, .1400)]), 31); m = np.linspace(-1, 1, 31); q_ = np.random.default_rng(2); knobby(G_, .0118 * (1 + .30 * np.abs(m) ** 6 - .16 * np.exp(-((np.abs(m) - .55) / .25) ** 2)), p.CAST, q_, 14, .0, 1., .92, .030)
for g, e_ in ((-1, 0), (1, -1)): d = unit(G_[e_] - G_[e_ + (1 if e_ == 0 else -1)]); s = np.cross(d, X_); [orb(G_[e_] + d * .002 + s * u_ * .0098, .0118, p.CAST, d, 16, 9) for u_ in (1, -1)]
sweep(np.stack([(0, 0, v) for v in (.074, .079, .092, .110, .122, .132, .137)]).astype(float) + Y_ * .001, Y_, X_, cham(.30, .35), np.array([.0230, .0262, .0275, .0400, .0440, .0445, .0425]), np.array([.0205, .0225, .0205, .0170, .0160, .0135, .0110]), p.CAST, "block")
for x in (1, -1): horn(np.array([(x * .0150, -.002, .088), (x * .0205, -.002, .108), (x * .0180, -.001, .130), (x * .0095, 0, .158)]), .0125, rope_=0, place=p.TUSK, seg=12, squash=.62); [lathe([(.0042, -.001), (.0038, .0018), (0, .0034)], p.GOLD, (x * .0180, y, .1120), (x, 0, 0), 8, "rivet") for y in (-.026, .028)]
wound(-.062, .070, .0200, 1.0, p.HIDE, p.CAST, .0150, .0015, 0, 14); [collar([(.0190, z0 - .0060), (.0232, z0 - .0045), (.0245, z0), (.0232, z0 + .0045), (.0190, z0 + .0060)], place=p.IRON, seg=20) for z0 in (-.0640, .0700)]
# ---- the wolf's head: the present one's shape, beside what hangs
P, N, U, F = read(os.path.join(SETS, "weapons_trial/glb/falchion.glb")); keep = (P[F][:, :, 1] < -.0600).all(1); F = F[keep]; i, F = np.unique(F, return_inverse=True); P, N = P[i], N[i]; F = F.reshape(-1, 3); cc = (P.min(0) + P.max(0)) / 2; ang = np.abs(np.arctan2(P[:, 0], P[:, 2] - cc[2])) / np.pi; U = np.stack([2.02 + .96 * ang, 1.02 + .96 * (P[:, 1] - P[:, 1].min()) / np.ptp(P[:, 1])], -1).astype(np.float32); print("HEAD", len(F), P.min(0), P.max(0))
P1, N1, U1, F1 = read(os.path.join(SETS, "fangback_soft/glb/falchion.glb")); os.makedirs(os.path.join(SETS, "fangback_n/shape/work"), exist_ok=True); write(os.path.join(SETS, "fangback_n/shape/work/extra.glb"), np.concatenate([P1, P]).astype(np.float32), np.concatenate([N1, N]).astype(np.float32), np.concatenate([U1, U]).astype(np.float32), np.concatenate([F1, F + len(P1)]))
join("fangback_n", "falchion", "fangback_n/shape/work/extra.glb", dict(CAST=(2., -1., 3., 0.), FAN=gp.M1, HIDE=gp.M2, GOLD=gp.S1, TUSK=gp.S2, CORD=gp.S3, LIGHT=gp.S5))
