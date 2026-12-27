"""Blender (headless): the Stonecoil shield, made anew: a great ammonite seated in a bronze plate: ribs that follow the coil, the outer shell broken away in places down to mother-of-pearl, and one
stretch cut open on its chambers. Rim, outline, hand's bar and axes as before. -> coilshield_n/shape/glb/shield.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shields import *  # noqa
import coil as c_
begin_(); S.p = NS(S1=p.GOLD, S2=p.TUSK, S3=p.HIDE); CY, CZ, HW, HH = .165, -.10, .335, .500; bx = lambda y, z: .118 - .85 * (np.asarray(y, float) - CY) ** 2 - .16 * (np.asarray(z, float) - CZ) ** 2; prof = lambda a_: 1 + .06 * np.cos(3 * a_ + np.pi / 2 * 3)
# ---- the plate: hollowed towards a raised border, planks behind
def disc(r, a, h): y, z = CY + HW * r * np.cos(a) * prof(a), CZ + HH * r * np.sin(a); return np.stack(np.broadcast_arrays(bx(y, z) + h, y, z), -1)
a = np.linspace(0, TAU, 73)[None]; r = np.array([0, .2, .4, .55, .68, .78, .84, .855, .875, .90, .92, .935, .955, 1.0])[:, None]; h = ip(r, [0, .84, .855, .875, .92, .935, 1], [.004, .006, .0105, .0115, .0115, .006, .004]); face(disc(r, a, h), uvs(p.BRONZE, a / TAU * .96 + .02, .02 + .96 * r), np.broadcast_to(X_, (len(r), 73, 3)), "disc")
r = np.linspace(0, 1, 6)[:, None]; face(disc(r, a, -.022), uvs(p.WOOD, a / TAU * .96 + .02, .02 + .96 * r), np.broadcast_to(-X_, (6, 73, 3)), "back"); E = disc(np.array([[1.0]]), np.linspace(0, TAU, 97)[None], 0)[0]; frame(E, .0125, .0190, p.GOLD, cham(.42, .34), (0, -.006)); frame(E, .0040, .0035, p.GOLD, cham(.4, .5), (-.003, .0140))
back(bx, lambda z: tuple(CY + np.array([-1, 1]) * HW * .97 * math.sqrt(1 - ((z - CZ) / HH) ** 2) * (1.03 if z > CZ else .93)), (CZ + .60 * HH, CZ - .60 * HH), -.022, p.BRONZE, p.GOLD, CZ); shield_back(CY, CZ, .086)
for i in range(7): b_ = np.pi * (.06 + .147 * i); q = disc(np.array(.895), np.array(b_), .0112); rivet(q, X_, .0125, p.GOLD, 14)
# ---- the shell
Y0, Z0 = CY - .055, CZ - .010; assert abs(Y0 - c_.C[0]) < 1e-6 and abs(Z0 - c_.C[1]) < 1e-6
seat = lambda y, z: .118 - .62 * (y - CY) ** 2 - .10 * (z - CZ) ** 2 - .004
def spot(a, t, hh): r = (c_.Ri(a) + c_.Ro(a)) / 2 + (c_.Ro(a) - c_.Ri(a)) / 2 * t; g = c_.A0 - a; y, z = Y0 + r * np.cos(g), Z0 + r * np.sin(g); return np.stack([seat(y, z) + hh, y, z], -1)
def whorl(a0, a1, step, ts):
    n = int((a1 - a0) / step) + 1; A = np.linspace(a0, a1, n)[:, None]; T_ = np.asarray(ts)[None]; H = c_.height(A, T_); P = spot(A, T_, H); inn, out = spot(A, 0 * A - 1.0, 0 * A - .012), spot(A, 0 * A + 1.0, 0 * A - .030); out[..., 0] = np.maximum(out[..., 0], bx(out[..., 1], out[..., 2]) - .008); inn[..., 0] = np.maximum(inn[..., 0], bx(inn[..., 1], inn[..., 2]) - .008); P = np.concatenate([inn, P, out], 1); U_ = np.concatenate([[0], (np.asarray(ts) + 1) / 2, [1]]); face(P, uvs(p.SHELL, .01 + .98 * U_[None], .01 + .98 * A / c_.ALL), np.broadcast_to(X_, P.shape), "shell")
rib_ = TAU / c_.NRIB; tt = lambda n: np.sin(np.linspace(-np.pi / 2, np.pi / 2, n)) * .55 + np.linspace(-1, 1, n) * .45
whorl(0, c_.W0 - .10, rib_ / 8, tt(17)); whorl(c_.W0 - .10, c_.W1 + .10, rib_ / 9, np.sort(np.r_[tt(17), -.70, .74, -.76, .79])); whorl(c_.W1 + .10, TAU, rib_ / 8, tt(17)); whorl(TAU, 2 * TAU, rib_ / 7, tt(13)); whorl(2 * TAU, c_.ALL, rib_ / 5, tt(9))
g = np.linspace(0, TAU, 17); e_ = c_.Ro(np.array(c_.ALL)); lathe([(e_ * 1.25, -.004), (e_ * 1.1, e_ * .30), (e_ * .6, e_ * .55), (0, e_ * .62)], p.GOLD, (seat(Y0, Z0), Y0, Z0), X_, 14, "heart")
# the mouth: a lip that turns out, and the dark behind it with a light far in
ts = np.linspace(-1, 1, 23); arc = spot(0 * ts, ts, c_.height(0 * ts, ts)); base = spot(0 * ts, ts, 0 * ts - .020); g0 = c_.A0; tan = np.array([0, -math.sin(g0), math.cos(g0)]); mid = arc.mean(0) * .6 + base.mean(0) * .4; lipo = arc + (arc - mid) * .10 + tan * .010; rows = np.stack([arc, lipo, lipo + (mid - lipo) * .10 + tan * .003]); face(rows, uvs(p.TUSK, np.linspace(.02, .98, 23)[None], np.array([.95, .85, .75])[:, None]), rows - mid + tan * .01, "lip")
ins = lambda f, b: mid + (lipo - mid) * f - tan * b; R = np.stack([ins(.90, -.003), ins(.84, .003), ins(.74, .008), ins(.45, .013), ins(.0, .015)]); face(R[:3], uvs(p.NACRE, np.linspace(.02, .98, 23)[None], np.array([.9, .6, .3])[:, None]), np.broadcast_to(tan, R[:3].shape), "mouth"); face(R[2:], uvs(p.LIGHT, np.linspace(.02, .98, 23)[None], np.array([.8, .5, .2])[:, None]), np.broadcast_to(tan, R[2:].shape), "mouth"); q = np.stack([lipo[[0, -1]], ins(.84, .003)[[0, -1]], ins(.74, .008)[[0, -1]]]); face(q, uvs(p.DARK, np.array([[.1, .9]]), np.array([.1, .5, .9])[:, None]), np.broadcast_to(X_, q.shape), "floor")
# a bronze seat round the outer whorl, with claws that hold it
A = np.linspace(.10, TAU - .10, 91); L = spot(A, 0 * A + 1.0, 0 * A); L[:, 1:] += (L[:, 1:] - [Y0, Z0]) / np.linalg.norm(L[:, 1:] - [Y0, Z0], axis=1)[:, None] * .0055; L[:, 0] = np.maximum(bx(L[:, 1], L[:, 2]) + .006, L[:, 0] - .010); T = unit(np.gradient(L, axis=0)); o = unit(np.cross(T, X_)); sweep(L, o, X_, cham(.4, .4), .0065, .0125, p.GOLD, "seat")
for a_ in (.62, 3.55, 4.60, 5.45):                                   # clasps: a tongue from the seat over the back of the shell
    t_ = np.linspace(1.03, .46, 11); C = spot(a_ + 0 * t_, np.minimum(t_, 1), c_.height(a_ + 0 * t_, np.minimum(t_, .985)) + .0035 + .062 * (c_.Ro(a_) - c_.Ri(a_)) * (1 - c_.ribs(a_ + 0 * t_, np.minimum(t_, .985)))); C[0] = spot(np.array(a_), np.array(1.0), np.array(-.004)); C[0, 1:] += unit(C[0, 1:] - [Y0, Z0]) * .008; C = smoothed(C, 1); T = unit(np.gradient(C, axis=0)); s_ = unit(np.cross(T, X_ + 0 * T)); n_ = np.cross(s_, T); n_ *= np.sign(n_[5, 0]); sweep(C, s_, n_, cham(.3, .6), .0175 * ip(np.linspace(0, 1, 11), [0, .3, .7, .85, 1], [1.25, .85, .75, 1.0, .12]), .0034, p.GOLD, "clasp"); rivet(C[8] + n_[8] * .002, n_[8], .0058, p.GOLD, 12)
# ---- ribs grown round the lower half, their tips over the shell
for i in range(9):
    b_ = -np.pi * (.02 + .96 * i / 8); q = np.linspace(0, 1, 18); rr = 1.035 - .30 * q; P = disc(rr, 0 * q + b_, -.008 + .062 * np.sin(np.pi * q * .74)); tusk(P, .0200, p.TUSK, None, 12, .85, .55, ribs=.0); d = unit(P[1] - P[0]); lathe([(0, -.0065), (.0170, -.0060), (.0200, -.004), (.0240, .000), (.0240, .008), (.0222, .011), (.0222, .016), (.0236, .018), (.0230, .023), (.0196, .026)], p.GOLD, P[0] - d * .002, d, 18, "ferrule")
save(os.path.join(SETS, "coilshield_n", "shape"), "shield")
