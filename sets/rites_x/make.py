"""Blender (headless): the Bonepicker's khopesh, second look: a forged sickle with a heel, a saw of small teeth inside its bend and the ember line in a hollow; raptor's toes clasp its root,
a wound grip. Feathers and charms of rites_soft stay as they are. make.py -- <folder for the shape>"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "carrion_x"))
from forge import *  # noqa
OUT = sys.argv[-1]; begin(OUT, "khopesh"); p = squeezed("khopesh"); M_ = (p.M1[0] + .56 * .28, p.M1[1], p.M1[0] + .56 * .54, p.M1[3])
s0 = np.linspace(0, 1, 60); ang = ip(s0, [0, .30, .42, .92, 1], [0, 0, .62, -1.05, -1.25]); st = .70 / 59; y0 = -np.cumsum(np.sin(ang)) * st; z0 = .085 + np.cumsum(np.cos(ang)) * st; n = 178; TOP_ = 0.7115027; s_ = np.linspace(0, 1, n)       # the line it bends along is the first one's
C = np.stack([0 * s_, ip(s_, s0, y0), ip(s_, s0, z0)], -1)
for _ in range(4): C[1:-1] = .5 * C[1:-1] + .25 * (C[:-2] + C[2:])
T = unit(np.gradient(C, axis=0)); O = np.cross(T, X_); O *= np.sign(-O[:, 1:2] + 1e-9); w = ip(s_, [0, .28, .45, .75, .93, 1], [.0135, .0145, .030, .034, .024, .0015]); we = w - .010 * np.clip(1 - np.abs(s_ - .385) / .030, 0, 1) + .0070 * np.clip(1 - np.abs(s_ - .425) / .022, 0, 1)
t = np.clip((s_ - .52) / .34, 0, 1); saw = np.where((t > 0) & (t < 1), 1 - (t * 9) % 1, 0); wb = w + .0045 * saw * np.sin(np.pi * t) ** .5; E_, B_, E2_, B2_ = C + O * w[:, None], C - O * w[:, None], C + O * we[:, None], C - O * wb[:, None]
up_ = TOP_ - max(E2_[:, 2].max(), B2_[:, 2].max()); lift = Z_ * (up_ * sm(s_, .45, .80))[:, None]; C, E_, B_, E2_, B2_ = (q_ + lift for q_ in (C, E_, B_, E2_, B2_)); print('FORGE lifted by', up_)      # as high as the first one, to the hair
tp = ip(s_, [0, .25, .80, .95, 1], [1.05, 1.0, .92, .55, .10]); fade = sm(s_, .055, .075) * (1 - sm(s_, .84, .88)); forge(E_, B_, smithed(), p.M1, tp, fade, E2=E2_, B2=B2_)
for x in (1, -1):
    i = np.arange(12, 151); tube(C[i] - O[i] * (w[i] * .46)[:, None] + X_ * (x * .0043 * tp[i])[:, None], .0024 * ip(i, [12, 60, 151], [.8, 1, .6]), p.S5, "glow", 6, 6)
    for j, (b, d, ln, wd) in enumerate((((-.006, .092), (-.10, 1), .070, .0085), ((.006, .092), (.10, 1), .070, .0085), ((0, .090), (0, 1), .100, .0095))): vane(b, d, x, ln, wd, p.S1 if j == 2 else M_, p.S1, .0125 + .0012 * (j == 2), .0020, .0028, .0)
    q = np.linspace(0, 1, 16)[:, None]
    for sy in (-1, 1): tusk(np.array([x * .0165, sy * .011, .084]) + np.array([x * .011, sy * .006, 0]) * np.sin(q * np.pi * .86) + np.array([-x * .004, -sy * .003, .062]) * q ** 1.1, .0072, p.S4, p.S1, 10, .85, .55, .02)          # the raptor's toes
def band_(at_, hw, th):
    j = np.linspace(at_ - hw, at_ + hw, 6); Cj, Oj = (np.stack([ip(j, s_, M[:, m]) for m in range(3)], -1) for M in (C, O)); o = np.array([-.0008, .0010, .0016, .0016, .0010, -.0008]); loft(Cj, X_, Oj, .0088 + th + o, ip(j, s_, w) + .0008 + o, p.S1, "band", 8, 20, .45)
for at_ in (.178, .262, .292): band_(at_, .0085 if at_ < .2 else .0070, .0012)
j = int(.375 * (n - 1)); q = np.linspace(0, 1, 18)[:, None]; tusk(C[j] - O[j] * (w[j] - .006) - O[j] * .046 * np.sin(q * 1.5) + T[j] * .045 * q ** 1.6, .0140, p.S4, p.S1, 14, .65, .6, .02)
for m, (f, ln) in enumerate(((.445, .026), (.495, .020))): j = int(f * (n - 1)); tusk(C[j] - O[j] * (w[j] - .005) - O[j] * ln * np.sin(q * 1.5) + T[j] * ln * q ** 1.6, .0085 - .0015 * m, p.S4, p.S1, 10, .65, .6, .02)
wound(-.075, .066, .0143, 1.30, p.S3, p.S1, .0125, .0016)
for e, s in ((-.075, -1), (.062, 1)): collar_([(.0140, -.0075), (.0172, -.0062), (.0182, -.0030), (.0182, .0030), (.0172, .0062), (.0140, .0075)], p.S1, 1.26, (0, 0, e))
collar_([(.0150, .064), (.0215, .068), (.0262, .073), (.0270, .077), (.0270, .083), (.0235, .086), (.0235, .090), (.0200, .096), (.0100, .098)], p.S1, 1.0)
q = np.linspace(0, 1, 22)[:, None]; tusk(-Z_ * (.078 + .050 * np.sin(q * 2.2)) - Y_ * (.075 * q ** 1.4), .0175, p.S4, p.S1, 16, .8, .6, .02)
save(OUT, "khopesh", os.path.join(SETS, "rites_soft", "glb", "khopesh.glb"), lambda u0, u1, c0, c1: u0[1] > .205 and not (u0[1] > .69 and u0[0] > .57))
