"""Blender (headless): the Dunesting's claw blade, second look: a pincer that cuts with both fingers, each with a pale ground edge on dark shell; blunt teeth where they meet, spined plates down the
long finger's back, the light in a hollow between two ribs; both grow out of one shell knuckle; a wound grip, the scorpion's tail as before. sandclaw.py -- <folder for the shape>"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
from forge import *  # noqa
OUT = sys.argv[-1]; p = begin(OUT, "claw"); exec(borrow("dunesting", "path", "tail"))
k0 = np.linspace(0, 1, 48); ang = ip(k0, [0, .30, .70, 1], [-.16, -.05, .22, .62]); st = .640 / 47; y0 = -np.cumsum(np.sin(ang)) * st; z0 = .090 + np.cumsum(np.cos(ang)) * st      # the line of the first one
n = 168; k = np.linspace(0, 1, n); C = np.stack([0 * k, ip(k, k0, y0), ip(k, k0, z0)], -1); keys = [0, .06, .22, .42, .60, .78, .90, .97, 1]; we = ip(k, keys, [.0200, .0270, .0300, .0380, .0460, .0440, .0290, .0110, .0004]); wb = ip(k, keys, [.0190, .0270, .0310, .0340, .0330, .0270, .0170, .0070, .0004])
for _ in range(14): C[1:-1] = .5 * C[1:-1] + .25 * (C[:-2] + C[2:]); we[1:-1] = .5 * we[1:-1] + .25 * (we[:-2] + we[2:]); wb[1:-1] = .5 * wb[1:-1] + .25 * (wb[:-2] + wb[2:])
T = unit(np.gradient(C, axis=0)); O = np.cross(T, X_); O *= np.sign(-O[:, 1:2] + 1e-9); E_, B_ = C + O * we[:, None], C - O * wb[:, None]; tp = ip(k, [0, .55, .90, 1], [1.55, 1.25, .75, .12]); fade = sm(k, .05, .08) * (1 - sm(k, .82, .88))
E2 = outline(E_, B_, k, [(a, a + .040, .0052) for a in (.075, .120, .165, .210, .255, .300)], back=False); B2 = outline(E_, B_, k, [(a, b, .0056) for a, b in ((.10, .235), (.235, .37), (.37, .505), (.505, .64), (.64, .765), (.765, .87))])
forge(E_, B_, smithed(), p.M1, tp, fade, E2=E2, B2=B2)
for x in (1, -1):
    i = np.flatnonzero((k > .085) & (k < .85)); L = E_[i] + (B_[i] - E_[i]) * .730; tube(L + X_ * (x * .0043 * tp[i])[:, None], .0036 * ip(np.linspace(0, 1, len(i)), [0, .7, 1], [1, .9, .3]), p.S5, "seam", 6, 6)
for a, b, h in ((.10, .235, 1.0), (.235, .37, 1.0), (.37, .505, .95), (.505, .64, .88), (.64, .765, .76)):       # shell plates that saddle the back, one under the next, each with its spine
    q = np.linspace(0, 1, 9)[:, None]; kk = (a - .006) + (b - a + .012) * q; v = np.linspace(-1, 1, 17)[None]; at = lambda M: np.stack([ip(kk[:, 0], k, M[:, m]) for m in range(3)], -1)[:, None]; w = (.155 - .02 * np.cos(q * np.pi)) * np.abs(v) ** 1.2
    P = at(B_) + (at(E_) - at(B_)) * w[..., None] - unit(at(E_) - at(B_)) * ((.0050 + .0062 * q ** 1.5) * (1 - np.abs(v) ** 2.2))[..., None] + X_ * (np.sign(v) * np.sqrt(np.clip(1 - (1 - np.abs(v)) ** 2, 0, 1)) * (.0092 + .0016 * q) * ip(kk[:, 0], k, tp)[:, None])[..., None]
    mid = at(B_) + (at(E_) - at(B_)) * .25; face(P, np.stack([np.stack([np.array(put(p.M2, .05 + .9 * (u + 1) / 2, .10 + .8 * w_)) for u in v[0]]) for w_ in q[:, 0]]), P - mid, "shell"); tube(P[-1], .0011, p.S1, "lip", 5, 8)
    j = int(ip(b - .022, k, range(n))); g = np.linspace(0, 1, 10)[:, None]; tusk(B_[j] - O[j] * .002 + (-O[j] + T[j] * .55) * .034 * h * g + T[j] * .012 * h * g ** 2, .0088 * h, p.S2, None, 9, .7, .62, side=X_)
q0 = np.linspace(0, 1, 22); F0 = np.stack([0 * q0, -.030 - .085 * np.sin(q0 * 2.2) + .020 * q0, .085 + .235 * q0], -1); m = 84; q = np.linspace(0, 1, m); F = np.stack([ip(q, q0, F0[:, a]) for a in range(3)], -1)      # the short finger, on the first one's line
for _ in range(20): F[1:-1] = .5 * F[1:-1] + .25 * (F[:-2] + F[2:])
TF = unit(np.gradient(F, axis=0)); OF = np.cross(TF, X_); OF *= np.sign(OF[m // 3, 1]); w = ip(q, [0, .12, .35, .65, .88, 1], [.0150, .0180, .0185, .0150, .0070, .0004]); Fe, Fb = F + OF * (w * .95)[:, None], F - OF * (w * .72)[:, None]; tf = ip(q, [0, .5, .9, 1], [1.5, 1.2, .7, .12])
forge(Fe, Fb, [[(0, .0003, .0003), (.14, .0026, .0026), (.32, .0058, .0058)], [(.32, .0058, .0058), (.55, .0066, .0066), (.80, .0056, .0056)], [(.80, .0056, .0056), (1, .0022, .0022)]], p.M1, tf, E2=outline(Fe, Fb, q, [(a, a + .085, .0038) for a in (.16, .25, .34, .43)], back=False))
for x in (1, -1): i = np.arange(8, 70); tube(F[i] - OF[i] * (w[i] * .30)[:, None] + X_ * (x * .0062 * tf[i])[:, None], .0021 * ip(np.linspace(0, 1, 62), [0, .6, 1], [1, 1, .3]), p.S1, "rib", 6, 7)
for j, h in ((26, 1), (42, .9), (57, .75)): g = np.linspace(0, 1, 8)[:, None]; tusk(Fb[j] + OF[j] * .004 + (-OF[j] + TF[j] * .9) * .0165 * h * g + TF[j] * .008 * g ** 2, .0066 * h, p.S2, None, 8, .7, .62, side=X_)
a = np.linspace(0, 1, 15); c = np.stack([0 * a, .002 - .010 * np.sin(np.pi * a), .070 + .066 * a], -1); rr = np.sin(np.pi * np.clip(.14 + .82 * a, 0, 1)) ** .6; loft(c, X_, Y_, .0225 * rr, .0425 * rr, p.M2, "knuckle", 4, 26, .85)      # the knuckle both fingers grow from
for x in (1, -1):
    for y_, r in ((.016, .0055), (-.026, .0048)): lathe([(r, -.004), (r * .95, .0018), (r * .5, .0030), (0, .0034)], p.S1, (x * .0205, y_, .101), (x, .1 * np.sign(y_), 0), 14)
    t = np.linspace(-1, 1, 21); tube(np.stack([x * (.0212 - .0030 * t ** 2), -.006 + .030 * t, .1185 + .0060 * np.cos(t * 2.6)], -1), .0019 * np.sin(np.linspace(.2, np.pi - .2, 21)) + .0003, p.S5, "seam", 6, 8)
wound(-.075, .060, .0152, 1.25, p.S3, p.S1, .0120, .0016)
collar_([(.0160, .054), (.0215, .057), (.0250, .063), (.0250, .069), (.0225, .072), (.0225, .076), (.0190, .080)], p.S1, 1.22); collar_([(.0150, -.081), (.0190, -.079), (.0200, -.075), (.0190, -.070), (.0155, -.068)], p.S1, 1.22)
tail([(0, 0, -.075), (0, .004, -.105), (0, .014, -.135)], 2, .021, .017, sting=.050, hook=(0, 1, .1))
save(OUT, "claw")
