"""Blender (headless): the Dunewalker's kukri, second look: a deep forward belly with a pale ground edge on a dark bronze body, the back stepped like a hawk's long feathers, the light in a
hollow between two ribs; a hawk's head for its pommel, bronze feathers up the blade's root, a strap-wound grip. kukri.py -- <folder for the shape>"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
from forge import *  # noqa
OUT = sys.argv[-1]; p = begin(OUT, "kukri"); exec(borrow("dunewalker", "plumes", "seed", "rng"))
k0 = np.linspace(0, 1, 40); st = .400 / 39; ang = ip(k0, [0, .22, .42, .62, 1], [0, -.10, -.02, .46, .30]); y0 = -np.cumsum(np.sin(ang)) * st - .004; z0 = .075 + np.cumsum(np.cos(ang)) * st       # the line of the first one
n = 150; k = np.linspace(0, 1, n); C = np.stack([0 * k, ip(k, k0, y0), ip(k, k0, z0)], -1); we = ip(k, [0, .10, .24, .36, .50, .64, .76, .88, .96, 1], [.0165, .0170, .0160, .0185, .0300, .0410, .0400, .0270, .0120, .0004]); wb = ip(k, [0, .10, .30, .50, .70, .85, .95, 1], [.0165, .0175, .0190, .0215, .0225, .0170, .0080, .0004])
for _ in range(14): C[1:-1] = .5 * C[1:-1] + .25 * (C[:-2] + C[2:]); we[1:-1] = .5 * we[1:-1] + .25 * (we[:-2] + we[2:]); wb[1:-1] = .5 * wb[1:-1] + .25 * (wb[:-2] + wb[2:])
T = unit(np.gradient(C, axis=0)); O = np.cross(T, X_); O *= np.sign(-O[:, 1:2] + 1e-9); E_, B_ = C + O * we[:, None], C - O * wb[:, None]; tp = ip(k, [0, .55, .90, 1], [1.0, .95, .62, .10]); fade = sm(k, .05, .08) * (1 - sm(k, .80, .87))
E2 = outline(E_, B_, k, notches=((.075, .105, .0050), (.108, .138, .0050)), back=False); B2 = outline(E_, B_, k, steps=((.30, .46, .0050), (.46, .62, .0062), (.62, .77, .0060), (.77, .89, .0045)))
forge(E_, B_, smithed(), p.M1, tp, fade, E2=E2, B2=B2)
for x in (1, -1):
    i = np.flatnonzero((k > .075) & (k < .84)); L = E_[i] + (B_[i] - E_[i]) * .730; tube(L + X_ * (x * .0042 * tp[i])[:, None], .0026 * ip(np.linspace(0, 1, len(i)), [0, .7, 1], [1, .9, .3]), p.S5, "glow", 6, 6)
    for b, d, ln, wd, pl, h in (((-.008, .078), (-.22, 1), .070, .0085, p.S1, .0082), ((.012, .078), (.10, 1), .066, .0085, p.S1, .0082), ((.002, .076), (-.05, 1), .092, .0095, p.S1, .0098)): vane(b, d, x, ln, wd, pl, p.S1, h, .0020, .0030, .02, 13)
    for kk in (.38, .54, .70): j = int(kk * (n - 1)); stud(E_[j] + (B_[j] - E_[j]) * .895 + X_ * x * .0076 * tp[j], X_ * x, .0040, p.S1, 12)
wound(-.058, .054, .0128, 1.35, p.S3, p.S1, .0112, .0015)
collar_([(.0140, .052), (.0190, .054), (.0205, .058), (.0205, .063), (.0180, .065), (.0180, .070), (.0225, .072), (.0225, .078), (.0150, .082)], p.S1, 1.18); collar_([(.0130, -.066), (.0170, -.064), (.0180, -.060), (.0165, -.056), (.0130, -.054)], p.S1, 1.28)
q = np.linspace(0, 1, 16)[:, None]; tusk(np.array([0, -.016, .066]) + np.array([0, -.036, -.002]) * q + Z_ * .020 * q ** 2.2, .0085, p.S1, None, 12, .8, .55); tusk(np.array([0, .016, .066]) + np.array([0, .016, -.002]) * q - Z_ * .010 * q ** 2, .0080, p.S1, None, 12, .8, .55)      # a talon before the fingers
wound(-.074, -.063, .0125, 1.25, p.S4, None, .0050, .0014)
hawk_((0, -.002, -.088), (0, -1, -.12), -Z_, .070, p.S1, p.S1, p.S5, p.M2)
for i in range(3): plumes(np.array([.004 * (i - 1), .010, -.082]), -Z_ + Y_ * .25 + X_ * .25 * (i - 1), X_ * (i - 1) + Y_, .095, .0095, p.M2, .02)
for i in range(2): plumes(np.array([.007 * (2 * i - 1), .012, -.080]), -Z_ * .8 + Y_ * .55 + X_ * .22 * (2 * i - 1), X_ * (2 * i - 1) + Y_, .072, .0080, p.M2, .02)
save(OUT, "kukri")
