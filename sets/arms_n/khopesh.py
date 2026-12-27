"""Blender (headless): the Bonepicker's khopesh, made anew as the glaive's younger brother: a sickle forged in layers, ground outside, embers in its channel, small feathers of steel over one another
inside its bend, bone hooks tied on; a raptor's scaled toes clasp the shank. Outline, length, grip and charms as before. -> khopesh_n/shape/glb/khopesh.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from birds import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.HAFT, S3=p.HIDE)
s0 = np.linspace(0, 1, 60); ang = ip(s0, [0, .30, .42, .92, 1], [0, 0, .62, -1.05, -1.25]); st_ = .70 / 59; y0 = -np.cumsum(np.sin(ang)) * st_; z0 = .085 + np.cumsum(np.cos(ang)) * st_; n = 90; s = np.linspace(0, 1, n); C = np.stack([0 * s, ip(s, s0, y0), ip(s, s0, z0)], -1)
for _ in range(3): C[1:-1] = .5 * C[1:-1] + .25 * (C[:-2] + C[2:])
T = unit(np.gradient(C, axis=0)); O = np.cross(T, X_); O *= np.sign(-O[:, 1:2] + 1e-9); w = ip(s, [0, .28, .36, .45, .60, .75, .90, .96, 1], [.0135, .0145, .020, .031, .035, .034, .026, .016, .0010]); we = w - .011 * np.clip(1 - np.abs(s - .385) / .030, 0, 1) + .0070 * np.clip(1 - np.abs(s - .425) / .022, 0, 1)
for c, d, v in ((.55, .0030, .008), (.70, .0040, .009), (.83, .0024, .007)): we = we - d * np.exp(-((s - c) / v) ** 2)
E, B = C + O * we[:, None], C - O * w[:, None] * .90; lift = Z_ * ((.7113 - max(E[:, 2].max(), B[:, 2].max())) * sm(s, .45, .80))[:, None]; C, E, B = C + lift, E + lift, B + lift
tp = ip(s, [0, .25, .80, .95, 1], [1.05, 1.0, .92, .55, .06]); bev = ip(s, [0, .36, .42, .60, .90, 1], [.10, .10, .30, .34, .38, .55]); g = .575; on = sm(s, .075, .095) * (1 - sm(s, .85, .88)); blade(E, B, tp, bev, g, on, 2, .0068, .034)
P0 = lambda q, a: np.array([np.interp(q, s, (E + (B - E) * a)[:, i]) for i in range(3)]); To = lambda q: unit(np.array([np.interp(q, s, T[:, i]) for i in range(3)])); Oo = lambda q: unit(np.array([np.interp(q, s, O[:, i]) for i in range(3)]))
for x in (1, -1):
    for q_ in (.52, .69): c0, c1 = P0(q_, .52), P0(q_, .63); q = np.linspace(-1.4, 1.4, 7)[:, None]; L = (c0 + c1) / 2 + (c1 - c0) / 2 * q; L[:, 0] = x * float(np.interp(q_, s, tp)) * .0068 * np.array([.95, 1.05, 1.22, 1.26, 1.22, 1.05, .95]); sweep(L, To(q_), X_ * x, cham(.35, .5), .0040, .0013, p.BRONZE, "clasp"); [rivet(L[j] + X_ * x * .0010, (x, 0, 0), .0024, p.BRONZE, 8) for j in (1, 5)]
    N = 7
    for i in range(N):
        k0 = .435 + .066 * i; L = .150 - .006 * i; f = lambda t: P0(k0 + L * t, .76 + (.36 + .012 * i) * t ** 1.4); C1 = np.array([f(t) + X_ * x * (float(np.interp(k0 + L * t, s, tp)) * .0070 + .0016 + .0002 * (N - i)) for t in (0, .25, .5, .75, 1)]); C2 = quill(C1, x, .0118 * (1 - .035 * i), .0023, p.SHELL if i % 2 else p.IRON, .0024, 2, 5 * i + (x > 0)); [rivet(C2[j] + X_ * x * .0020, (x, 0, 0), .0026, p.GOLD, 8) for j in (1, 3)]
# ---- hooks of bone inside the bend
for q_, r, L in ((.372, .0125, .060), (.448, .0080, .034), (.505, .0068, .027)): b = P0(q_, .90); o, t = -Oo(q_), To(q_); horn(np.array([b - o * r * .8 - t * .1 * L, b + o * L * .22, b + o * L * .52 + t * L * .22, b + o * L * .68 + t * L * .58, b + o * L * .66 + t * L * .95]), r, rope_=2 if r > .01 else 1, seg=12)
# ---- bands round the shank, the toes
for q_, h in ((.180, .0090), (.262, .0068), (.292, .0068)):
    c, t, o = P0(q_, .5), To(q_), Oo(q_); hw = float(np.interp(q_, s, w)); rows = [(-h, -.0004), (-h * .85, .0018), (-h * .45, .0024), (0, .0016), (h * .45, .0024), (h * .85, .0018), (h, -.0004)]; sec = np.array(cham(.22, .55) + [cham(.22, .55)[0]])
    for (a0, r0), (a1, r1) in zip(rows[:-1], rows[1:]): P = np.stack([c + t * a_ + o * (sec[:, :1] * (hw * .97 + r_)) + X_ * (sec[:, 1:] * (.0078 + r_)) for a_, r_ in ((a0, r0), (a1, r1))]); face(off(P), uvs(p.GOLD, np.linspace(.02, .98, 9)[None], np.array([[.2], [.8]])), P - c, "band")
for x in (1, -1):
    for sy in (-1, 0, 1):
        far_ = 1.0 if sy else 1.12; ctl = np.array([[x * .0150, sy * .0125, .080], [x * .0235, sy * .0160, .096], [x * .0215, sy * .0150, .118 * 1.0], [x * .0195, sy * .0125, .134 * far_], [x * .0125, sy * .0100, .152 * far_]]); Q = curve(ctl, 19); k = np.linspace(0, 1, 19); T1 = unit(np.gradient(Q, axis=0)); e = unit(np.cross(T1, X_ + .01 * Y_)); r = .0062 * (1 + .26 * np.abs(np.cos(k * np.pi * 2.5)) ** 4 - .30 * k); sweep(Q, e, np.cross(T1, e), RND, r, r * .9, p.CHITIN, "toe", hard=False); t = T1[-1]; c = Q[-1]; horn(np.array([c - t * .004, c + t * .005, c + t * .013 - X_ * x * .0010, c + t * .020 - X_ * x * .0034, c + t * .026 - X_ * x * .0064 * .9]), .0056, rope_=0, seg=9)
# ---- hilt
collar([(.0150, .060), (.0205, .0625), (.0240, .066), (.0262, .070), (.0272, .0745), (.0272, .080), (.0245, .0835), (.0225, .086), (.0225, .090), (.0190, .095), (.0100, .097)]); wound(-.075, .058, .0140, 1.28, p.HIDE, p.BRONZE, .0145, .0017, 0, 14)
for e, s_ in ((-.077, -1), (.056, 1)): collar([(.0138, -.0070), (.0172, -.0058), (.0184, -.0028), (.0184, .0028), (.0172, .0058), (.0138, .0070)], (0, 0, e), 1.24)
q = np.linspace(0, 1, 6); horn(np.stack([0 * q, -.075 * q ** 1.4, -.078 - .050 * np.sin(q * 2.2)], -1), .0168, rope_=2)
for r_, m, z_, L, wd, le, sd in ((.0150, 10, -.086, .100, .0105, .32, 1), (.0165, 9, -.084, .074, .0092, .52, 40)):
    for i in range(m): A = TAU * (i + .5 * (sd > 1)) / m; d = np.array([math.cos(A), 1.22 * math.sin(A), 0]); plume(d * r_ + Z_ * z_, -Z_ + d * le, d, L * (1 + .10 * math.sin(i * 2.7)), wd, p.WING if (i + (sd > 1)) % 3 else p.FAN, sd + i, .35)
rope(np.array([[.0182 * math.cos(x), .0212 * math.sin(x), -.0870 + .0036 * x / TAU] for x in np.linspace(0, TAU * 2, 41)]), .0022, 7, p.ROPE)
join("khopesh_n", "khopesh", "rites_soft/glb/khopesh.glb", dict(WING=gp.M1, FAN=gp.M2, GOLD=gp.S1, TUSK=gp.S2, CORD=gp.S3, LIGHT=gp.S5))
