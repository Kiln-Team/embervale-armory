"""Blender (headless): the Silverhart's hunting knife, second look: a broad silver leaf ground on both edges, toothed at its root, its body dark with raised veins and the ice light in a hollow
midrib; branching antlers for a guard, a furrowed antler grip with silver bands, a burr for its pommel. stagknife.py -- <folder for the shape>"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
from forge import *  # noqa
OUT = sys.argv[-1]; p = begin(OUT, "knife"); exec(borrow("silverhart", "drop", "antler", "leaf"))
n = 150; k = np.linspace(0, 1, n); z = .085 + .335 * k; keys = [0, .05, .14, .24, .40, .55, .70, .84, .94, 1]
we, wb = (ip(k, keys, w) for w in ([.0150, .0175, .0190, .0215, .0300, .0355, .0335, .0220, .0095, .0004], [.0140, .0160, .0170, .0195, .0270, .0320, .0295, .0190, .0080, .0004]))
for _ in range(16): we[1:-1] = .5 * we[1:-1] + .25 * (we[:-2] + we[2:]); wb[1:-1] = .5 * wb[1:-1] + .25 * (wb[:-2] + wb[2:])
mid = -.0050 * np.sin(k * np.pi); line_ = lambda y: np.stack([0 * k, y, z], -1); E_, B_ = line_(mid - we), line_(mid + wb)
teeth = ((.085, .150, .0026), (.150, .215, .0032), (.215, .285, .0034), (.285, .360, .0030)); E2, B2 = outline(E_, B_, k, teeth, back=False), outline(E_, B_, k, teeth); tp = ip(k, [0, .55, .90, 1], [1.05, .95, .62, .10]); fade = sm(k, .05, .085) * (1 - sm(k, .82, .88))
half = [[(0, .0003, .0003), (.09, .0024, .0024), (.20, .0050, .0050)], [(.20, .0050, .0050), (.31, .0044, .0050), (.415, .0050, .0056)], [(.415, .0050, .0056), (.430, .0074, .0060), (.450, .0074, .0062)]]
forge(E_, B_, half + [[(.450, .0074, .0062), (.465, .0036, .0064), (.535, .0036, .0064), (.550, .0074, .0062)]] + [[(1 - a, t, t0) for a, t, t0 in reversed(s)] for s in reversed(half)], p.M1, tp, fade, back=False, E2=E2, B2=B2)
at = lambda kk, a: np.array([ip(kk, k, (E_ + (B_ - E_) * a)[:, i]) for i in range(3)])
for x in (1, -1):
    i = np.flatnonzero((k > .075) & (k < .855)); L = E_[i] * .5 + B_[i] * .5; tube(L + X_ * (x * .0042 * tp[i])[:, None], .0026 * ip(np.linspace(0, 1, len(i)), [0, .7, 1], [1, .9, .3]), p.S5, "vein", 6, 6)
    for a0 in (.16, .27, .38, .49, .60, .70):
        for sg in (1, -1):                                          # the side veins leave the midrib and bend towards the tip
            m = np.linspace(0, 1, 11); P = np.stack([at(a0 + .105 * q ** 1.15, .5 + sg * (.055 + .225 * q ** .85)) + X_ * x * (.0056 - .0004 * q) * ip(a0 + .1 * q, k, tp) for q in m]); tube(P, .00135 * (1.15 - .75 * m), p.S1, "vein", 6, 6)
g = np.linspace(-.076, .070, 60); C = np.stack([0 * g, .0030 * np.sin(g * 30), g], -1); a = np.linspace(0, TAU, 33); fur_ = 1 + .050 * np.abs(np.sin(a[None] * 4.5 + 3 * np.sin(g[:, None] * 22))) ** 1.6 + .020 * np.sin(a[None] * 2 + g[:, None] * 60); P = C[:, None] + np.stack([.0126 * fur_ * np.cos(a), .0166 * fur_ * np.sin(a), 0 * fur_], -1)
face(P, np.stack([np.stack([np.array(put(p.S2, .02 + .96 * j / 32, .03 + .94 * v)) for j in range(33)]) for v in np.linspace(0, 1, 60)]), P - C[:, None], "antler")      # the furrowed grip
for z_ in (-.040, .040): collar_([(.0150, z_ - .0065), (.0180, z_ - .0050), (.0180, z_ - .0025), (.0195, z_ - .0018), (.0195, z_ + .0018), (.0180, z_ + .0025), (.0180, z_ + .0050), (.0150, z_ + .0065)], p.S1, 1.07)
for i in range(16): b = TAU * i / 16; o = np.array([math.cos(b), math.sin(b), 0]); q = np.linspace(0, 1, 6)[:, None]; tusk(np.array([0, .0, -.080]) + o * .0130 + (o * .0095 + Z_ * .003 * math.sin(i * 2.4)) * q, .0046, p.S2, None, 7, .9, .5, side=Z_)      # the burr
collar_([(.0150, -.071), (.0200, -.073), (.0200, -.077), (.0170, -.079)], p.S1, 1.05); lathe([(0, -.0945), (.008, -.0940), (.0145, -.0905), (.0165, -.0860), (.0165, -.0825), (.0140, -.0800)], p.S1, seg=20)
collar_([(.0150, .062), (.0205, .064), (.0205, .068), (.0185, .070), (.0185, .080), (.0225, .082), (.0225, .087), (.0170, .091)], p.S1, 1.08)
for sg in (1, -1):
    antler([(0, sg * .010, .076), (0, sg * .034, .078), (0, sg * .058, .094), (0, sg * .0690, .146)], .0118, ((.30, (0, sg * .10, 1), .042, (0, sg * .010, .012)), (.55, (0, sg * .02, 1), .034, (0, -sg * .012, .010)), (.24, (0, sg * .8, -.6), .018, (0, sg * .004, -.010))))
for x in (1, -1):
    for y_, d, L, w in ((0, 0, .064, .0125), (-.012, -.32, .044, .0095), (.012, .32, .044, .0095)): petal(np.array([x * (.0100 + .001 * (y_ == 0)), y_, .083]), (0, d, 1), (x, 0, 0), L, w, p.S1, curl=.02, cup=-.22, lift=.0, rib=p.S1, ribr=.0012, rows=11, cols=7, sharp=.75)
drop((0, .013, -.082), .026, .0052, .022, 4)
save(OUT, "knife")
