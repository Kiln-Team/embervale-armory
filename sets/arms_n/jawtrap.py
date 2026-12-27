"""Blender (headless): the thrown trap, made anew in the manner of the snap hatchet: two forged jaws with ground teeth riveted in, a coal in a cage for a plate, coil springs, a chain.
Size and lie as before (in the plane of X and Y, its middle at the origin). -> springtrap_n/shape/glb/trap.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from late import *  # noqa
begin_(); S.p = NS(S1=p.IRON, S2=p.TUSK, S3=p.HIDE); R = .165; cr = np.array([(1, 0), (.30, 1), (-.30, 1), (-1, 0), (-.30, -1), (.30, -1), (1, 0)])
hoop((0, 0, -.007), Z_, R * .965, .0095, .0060, p.CAST, cham(.35, .4), 73)
for g0 in (0, math.pi):
    g = np.linspace(g0 + .10, g0 + math.pi - .10, 41); d = np.stack([np.cos(g), np.sin(g), 0 * g], -1); C = d * R + Z_ * (.012 + .020 * np.sin(g - g0))[:, None]; IN = unit(Z_ - d * .45); N_ = unit(d + Z_ * .45); q = np.linspace(0, 1, 41); hh = .0135 * ip(q, [0, .06, .5, .94, 1], [.8, 1, 1.12, 1, .8]); sweep(C, IN, N_, cham(.30, .45), hh, np.full(41, .0068), p.CAST, "jaw"); sweep(C - IN * .0095, IN, N_, cham(.4, .4), np.full(41, .0040), np.full(41, .0092), p.IRON, "rail")
    for i in range(11):
        f = .055 + .89 * i / 10; a_ = lambda M: np.array([np.interp(f, q, M[:, j]) for j in range(3)]); b, u, n = a_(C), unit(a_(IN)), unit(a_(N_)); t = unit(np.cross(u, n)); L = .066 if i % 2 == 0 else .050; w, th = .0165, .0078; rows = [(-.002, .72, 1.18), (.0085, 1.0, 1.42), (.0160, .94, 1.05), (.45 * L, .66, .72), (L, .04, .06)]; V_ = (.92, .76, .62, .36, .04)
        for (r0, r1), (v0, v1) in zip(zip(rows, rows[1:]), zip(V_, V_[1:])):
            for j in range(6): P = np.stack([b + u * h_ + t * w * w_ * cr[j:j + 2, :1] + n * th * t_ * cr[j:j + 2, 1:] for h_, w_, t_ in (r0, r1)]); face(off(P), uvs(p.STEEL, np.array([[.1 + .13 * j, .22 + .13 * j]]), np.array([[v0], [v1]])), P - (b + u * (r0[0] + r1[0]) / 2), "tooth")
        [lathe([(.0044, -.001), (.0040, .0018), (.0022, .0030), (0, .0034)], p.GOLD, b + u * .0045 + n * x * th * 1.18, n * x, 7, "rivet") for x in (1, -1)]
# ---- the cross, bolted; the plate: a coal in its cage
for d in (X_, Y_): x = np.array([-1, -.93, -.88, -.40, -.34, .34, .40, .88, .93, 1.]) * R * .97; s = np.cross(Z_, d); sweep(d * x[:, None] - Z_ * .010, s, Z_, cham(.28, .4), .0170 * np.array([.9, 1.1, 1.0, .82, 1.05, 1.05, .82, 1.0, 1.1, .9]), np.full(10, .0055), p.CAST, "bar"); [lathe([(.0066, -.001), (.0060, .0026), (.0034, .0046), (0, .0050)], p.GOLD, d * m * R - Z_ * .0050, Z_, 6, "bolt") for m in (-.80, -.48, .48, .80)]
turned_([(.050, -.0150), (.0590, -.0120), (.0605, .0030), (.0575, .0085), (.0520, .0110), (.0440, .0120), (.0425, .0080)], p.IRON, (0, 0, 0), Z_, seg=32); lathe([(0, -.0165), (.0440, -.0160), (.0520, -.0145)][::1], p.CAST, (0, 0, 0), Z_, 24, "under")
v = np.linspace(0, np.pi / 2, 7); lathe([(.0430 * math.cos(x), .0060 + .0165 * math.sin(x)) for x in v], p.CORE, (0, 0, 0), Z_, 28, "coal")
for i in range(6): A = TAU * i / 6; o = np.array([math.cos(A), math.sin(A), 0]); P = curve(np.array([o * .0500 + Z_ * .0100, o * .0445 + Z_ * .0165, o * .0300 + Z_ * .0230, o * .0140 + Z_ * .0262, o * .0040 + Z_ * .0268]), 9); T = unit(np.gradient(P, axis=0)); s = np.cross(Z_, o); sweep(P, s, np.cross(T, s), cham(.35, .4), .0040 * np.linspace(1.15, .8, 9), np.full(9, .0024), p.IRON, "cage"); lathe([(.0040, -.001), (.0036, .0018), (0, .0032)], p.GOLD, o * .0520 + Z_ * .0108, Z_, 7, "rivet")
lathe([(.0110, .0240), (.0105, .0285), (.0060, .0305), (0, .0310)], p.GOLD, (0, 0, 0), Z_, 12, "cap")
# ---- hinges, springs, the chain
def coil_(a, b, Rr, r, turns): a, b = np.array(a, float), np.array(b, float); d = unit(b - a); s = unit(np.cross(d, Z_)); u = np.cross(d, s); q = np.linspace(0, 1, turns * 14 + 1); th = q * turns * TAU; o = s * np.cos(th)[:, None] + u * np.sin(th)[:, None]; rr = np.full(len(q), r); sweep(a + (b - a) * q[:, None] + o * Rr, o, d + 0 * o, RND, rr, rr, p.IRON, "spring", hard=False)
for sd in (1, -1):
    x0 = R * 1.02; P = np.stack([X_ * sd * (x0 + o) + Z_ * .004 for o in (-.0150, -.0125, .0125, .0165)]); sweep(P, Y_, Z_, cham(.3, .3), np.array([.0250, .0275, .0275, .0240]), np.array([.0180, .0205, .0205, .0170]), p.CAST, "hinge")
    for g in (1, -1): turned_([(.0070, -.0060), (.0085, -.0030), (.0085, .0040), (.0055, .0065), (.0, .0070)], p.GOLD, (sd * x0, g * .0290, .004), Y_ * g, seg=12)
    for g in (1, -1): A = (sd * (R + .016), g * .013, .002); B = (sd * (R + .102), g * .040, -.004); coil_(A, B, .0135, .0042, 6); d = unit(np.subtract(B, A)); sweep(np.stack([np.array(A) - d * .002, np.array(B)]), Z_, np.cross(d, Z_), RND, np.full(2, .0050), np.full(2, .0050), p.STEEL, "rod", hard=False)
    P = curve(np.array([[sd * (R + .098), .058, -.004], [sd * (R + .108), .030, -.004], [sd * (R + .1105), 0, -.004], [sd * (R + .108), -.030, -.004], [sd * (R + .098), -.058, -.004]]), 15); T = unit(np.gradient(P, axis=0)); sweep(P, np.cross(T, Z_), Z_, cham(.35, .35), np.full(15, .0085), .0100 * ip(np.linspace(0, 1, 15), [0, .1, .5, .9, 1], [.8, 1.1, .8, 1.1, .8]), p.CAST, "yoke")
hoop((0, -(R + .012), -.006), X_, .0100, .0034, .0034, p.IRON, RND, 21)
for i in range(4):
    c = np.array([0, -(R + .034 + .0272 * i), -.006 + .002 * (-1) ** i]); a = np.linspace(0, TAU, 23); e = Z_ if i % 2 else X_; e = unit(e + .25 * (X_ if i % 2 else Z_)); P = c + Y_ * (np.cos(a) * (.0165 if i < 3 else .0152))[:, None] + e * (np.sin(a) * .0098)[:, None]; T = np.gradient(P, axis=0); T[0] = T[-1] = T[0] + T[-1]; T = unit(T); nn = np.cross(Y_, e); sweep(P, np.cross(T, nn), nn + 0 * P, RND, np.full(23, .0034), np.full(23, .0034), p.IRON, "link", caps=False, hard=False)
save(os.path.join(SETS, "springtrap_n", "shape"), "trap")
