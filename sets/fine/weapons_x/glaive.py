"""Blender (headless): the Bonepicker's glaive, second look: the blade forged with a true bevel, a hollow for the ember line and a back stepped like a wing's long feathers;
a carrion bird's skull holds it, metal feathers lie up its sides; wound grips, bone rings. Feathers and charms of carrion_soft stay as they are. glaive.py -- <folder for the shape>"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
from forge import *  # noqa
OUT = sys.argv[-1]; begin(OUT, "glaive"); p = squeezed("glaive"); M_ = (p.M1[0] + .56 * .28, p.M1[1], p.M1[0] + .56 * .54, p.M1[3])
n = 112; k = np.linspace(0, 1, n); z = .800 + .720 * k; ed = -.046 - .172 * np.sin(np.pi * np.clip(k * .80 + .06, 0, 1)) + .010 * k + .262 * k ** 3.2; bk = .036 - .024 * np.sin(k * 3.0) + .150 * k ** 2.6; ed = np.minimum(ed, bk - .001)
ed0, bk0 = ed.copy(), bk.copy(); ed = np.minimum(ed + ip(k, [0, .040, .066, .125], [.034, .030, -.014, 0]), bk - .001)                      # a barb at the heel of the edge
for a, b, h in ((.02, .20, .010), (.20, .41, .013), (.41, .62, .014), (.62, .80, .011)): t = np.clip((k - a) / (b - a), 0, 1); bk = bk + np.where((k >= a) & (k < b), h * t ** 1.6, 0)      # the back steps out below each hook
line_ = lambda y, u: np.stack([0 * k, y, z + .035 * k * u], -1); E_, B_ = line_(ed0, 0), line_(bk0, 1); tp = ip(k, [0, .55, .90, 1], [1.10, 1, .72, .10]); fade = sm(k, .045, .075) * (1 - sm(k, .80, .86)); forge(E_, B_, smithed(), p.M1, tp, fade, E2=line_(ed, 0), B2=line_(bk, 1))
for x in (1, -1):
    i = np.arange(9, 95); L = E_[i] + (B_[i] - E_[i]) * .730; tube(L + X_ * (x * .0042 * tp[i])[:, None], .0030 * ip(i, [9, 95], [1, .45]), p.S5, "glow", 6, 6)
    for j, (b, d, ln, wd) in enumerate((((-.006, .822), (-.62, 1), .165, .0165), ((.002, .826), (-.36, 1), .215, .0170), ((.010, .822), (-.12, 1), .185, .0150))): vane(b, d, x, ln, wd, p.S1 if j == 1 else M_, p.S1, .0125 + .0016 * (j == 1), .0024, .0035, .05)          # metal feathers up the blade
    for kk in (.30, .47, .63): j = int(kk * (n - 1)); stud(E_[j] + (B_[j] - E_[j]) * .905 + X_ * x * .0076 * tp[j], X_ * x, .0062, p.S1, 12)
for i in range(3): j = int((.205 + .21 * i) * (n - 1)); c = np.array([0, bk[j] - .010, z[j] + .035 * k[j] - .004]); q = np.linspace(0, 1, 18)[:, None]; tusk(c + Y_ * (.078 - .012 * i) * np.sin(q * 1.5) + Z_ * (.060 * q ** 1.7), .0180 - .002 * i, p.S4, p.S1, 14, .62, .60, .02)
shaft(-.36, .80, .0165, p.S2, .006); collar_([(.0170, .640), (.0215, .644), (.0215, .652), (.0195, .656), (.0195, .690), (.0225, .694), (.0290, .706), (.0290, .716), (.0245, .722), (.0245, .734), (.0300, .742), (.0300, .752), (.0180, .762)], p.S1)
skull_((0, .000, .786), (0, 1, .10), Z_, .172, p.S4, p.S2, p.S1)
for a, b in ((-.11, .12), (.34, .52)):
    wound(a, b, .0203, 1.15, p.S3, p.S1, .0150, .0018, .006); 
    for e, s in ((a, -1), (b, 1)): collar_([(.0195, -.0100), (.0240, -.0085), (.0258, -.0045), (.0258, .0045), (.0240, .0085), (.0195, .0100)], p.S1, 1.13, (0, .006 * math.sin(e * 3.1), e + s * .002))
for zc in (-.150, -.175, .165, .575): c = np.array([0, .006 * math.sin(zc * 3.1), zc]); ring(c, Z_, .0190, .0052, p.S4, n=25, sides=8)                       # bone rings
for x in (1, -1):
    g = np.linspace(0, 1, 9); P = np.stack([np.stack([0 * g + x * (.0205 - .0030 * abs(u) ** 2), .0075 * u * ip(g, [0, .2, 1], [.35, 1, 1]) + .006 * np.sin((.585 + .080 * g) * 3.1), .585 + .080 * g], -1) for u in np.linspace(-1, 1, 5)], 1); slab(P, .0030, p.S1, "langet", None, np.broadcast_to(X_ * x, P.shape))
collar_([(.0170, -.330), (.0205, -.334), (.0205, -.342), (.0185, -.346), (.0235, -.356), (.0258, -.368), (.0258, -.376), (.0215, -.386), (.0150, -.390)], p.S1); q = np.linspace(0, 1, 22)[:, None]; tusk(-Z_ * (.380 + .105 * q) + Y_ * .030 * q ** 2, .0200, p.S4, p.S1, 16, .8, .6, .02)
save(OUT, "glaive", os.path.join(SETS, "carrion_soft", "glb", "glaive.glb"), lambda u0, u1, c0, c1: u0[1] > .205 and not (u0[1] > .69 and u0[0] > .57))
