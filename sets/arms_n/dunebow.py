"""Blender (headless): the Dune Walker's bow, made anew: limbs of horn, wood and sinew glued in layers, lashed; tips carved as hawks' heads; bronze mounts, barred feathers with quills on the back.
Line, size, grip and string as before. -> dunebow_n/shape/glb/bow.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bows import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.TUSK, S3=p.HIDE); rg = np.random.default_rng(2)
b = Bow([.004, .000, -.006, .000, .018, .050, .108, .174, .228, .262, .268, .246, .218], [.0140, .0150, .0205, .0255, .0225, .0135, .0095, .0045], [.019, .019, .023, .0150, .0125, .0100, .0085, .0035])
def feather(c, d, up, L, W, n, quill=p.TUSK):
    k = np.linspace(0, 1, 9); d, up = unit(d), unit(up); C = c + d * (L * k)[:, None] + up * (L * .16 * np.sin(k * 2.0))[:, None]; T = unit(np.gradient(C, axis=0)); s = unit(np.cross(n, T)); w = W * np.interp(k, [0, .12, .22, .55, .82, .94, 1], [.05, .10, .74, 1.0, .82, .46, .04]); j = 1 + .07 * np.sin(k * 40 + L * 900); leafy(C, s * (w * j)[:, None], n, p.FAN, "feather", cup=.12, thick=.0018, cols=5); r = .0016 * (1.15 - k)
    for x in (1, -1): sweep(C[:-1] + unit(n) * x * .0011, s[:-1], np.broadcast_to(unit(n) * x, C[:-1].shape), [(-1, -.5), (-.5, .8), (.5, .8), (1, -.5)], r[:-1], r[:-1], quill, "quill", caps=False, hard=False)
for sd in (1, -1):
    b.side(sd); b.layers(p.TUSK, p.HAFT, p.SHELL)
    b.cuff([.074, .078, .084, .098, .110, .116, .119], [-.001, .0020, .0036, .0024, .0036, .0024, -.0004], p.GOLD); b.cuff([.612, .615, .618, .630, .633, .636], [.0002, .0022, .0028, .0028, .0022, .0002], p.GOLD); b.cuff([.698, .701, .704, .714, .718, .722, .725], [.0004, .0026, .0034, .0030, .0036, .0026, .0004], p.GOLD)
    for y0, n in ((.137, 5), (.290, 4), (.440, 4), (.592, 5), (.655, 4)): b.lash(y0, n)
    for y0, y1 in ((.155, .276), (.304, .426), (.454, .575)): b.inlay(y0, y1, .0008, p.LIGHT)
    # a tongue of bronze over the back, from the cuff up
    y = np.linspace(.112, .205, 9); c, t, e, w, h_ = b.at(y); sweep(c + e * (h_ + .0008)[:, None], np.broadcast_to(X_, c.shape), e, [(-1, -1), (-1, .1), (-.55, .8), (0, 1.15), (.55, .8), (1, .1), (1, -1)], w * np.interp(np.linspace(0, 1, 9), [0, .25, .5, .8, 1], [.86, .80, .55, .34, .03]), np.full(9, .0022), p.GOLD, "tongue"); rivet(c[3] + e[3] * (h_[3] + .0030), e[3], .0040, p.TUSK, 10)
    # the hawk's head: neck with cut rings, brow, eye, beak
    H = curve(bl(np.array([(0, .718 * sd, .2690), (0, .738 * sd, .2660), (0, .758 * sd, .2540), (0, .775 * sd, .2380), (0, .789 * sd, .2190), (0, .7985 * sd, .2010), (0, .7965 * sd, .1850), (0, .7860 * sd, .1770)])), 34); T = unit(np.gradient(H, axis=0)); q = np.linspace(0, 1, 34); e = np.cross(T, X_); e = e * np.sign((e * b.E[-1]).sum(1))[:, None]; rr = np.interp(q, [0, .10, .32, .42, .52, .64, .72, .80, .90, 1], [.0088, .0076, .0072, .0095, .0118, .0112, .0086, .0064, .0040, .0006]) * (1 + .09 * np.abs(np.sin(q * 48)) * (q < .34)); a = np.linspace(0, TAU, 17); fl = np.interp(q, [0, .3, .55, .8, 1], [.95, .92, .78, .60, .6]); G = H[:, None] + (e[:, None] * np.cos(a)[None, :, None] + X_ * (np.sin(a)[None] * fl[:, None])[..., None]) * rr[:, None, None]
    n0 = 24; face(G[:n0 + 1], uvs(p.TUSK, .02 + .96 * a[None] / TAU, .02 + .96 * q[:n0 + 1, None]), G[:n0 + 1] - H[:n0 + 1, None], "head"); face(G[n0:], uvs(p.GOLD, .02 + .96 * a[None] / TAU, .02 + .96 * q[n0:, None]), G[n0:] - H[n0:, None], "beak"); ring_ = G[n0]; Tn = unit(np.gradient(ring_, axis=0)); sweep(ring_, T[n0][None].repeat(17, 0), np.cross(Tn, T[n0]), cham(.4, .4), .0011, .0008, p.GOLD, "cere", caps=False)
    for x in (1, -1):
        i = 18; c = H[i] + X_ * x * rr[i] * fl[i] * .93 + e[i] * .0022 * sd * 0; lathe([(.0036, -.001), (.0040, .0004), (.0030, .0013), (.0022, .0008)], p.GOLD, c, X_ * x, 14, "ring"); lathe([(.0023, 0), (.0016, .0012), (0, .0016)], p.LIGHT, c + X_ * x * .0004, X_ * x, 10, "eye")
        k = np.linspace(0, 1, 7); j = (14 + 9 * k).astype(int); up = -np.sign((T[i] * Z_ * sd).sum()) ; B = H[j] + X_ * (x * rr[j] * fl[j] * .82)[:, None] - e[j] * (rr[j] * .52)[:, None]; sweep(B, e[j], np.broadcast_to(X_ * x, B.shape), cham(.4, .5), .0018 * np.sin(np.pi * np.clip(.1 + .85 * k, 0, 1)) + .0003, .0014, p.TUSK, "brow", hard=False)
    # feathers on the back, two rows, long near the grip; three that hang from the upper lashing
    for i, y in enumerate((.150, .186, .222, .258, .294, .330, .366, .402, .438, .474)):
        c, t, e_, w, h_ = b.at(np.array([y])); f = i / 9; x = (.0075 - .003 * f) * (1 if i % 2 else -1); d = t[0] * (1.0 + .3 * f) + e_[0] * (.92 - .34 * f); L = (.128 - .058 * f) * (1.06 if i % 2 else .92); feather(c[0] + e_[0] * h_[0] * .86 + X_ * x, d, -e_[0] * .6, L, .0150 - .0046 * f, X_ + e_[0] * .16 * np.sign(x))
    c, t, e_, w, h_ = b.at(np.array([.655]))
    for i in (-1, 0, 1): d = -Z_ * sd * 1.0 + X_ * i * .16 + e_[0] * (.42 + .10 * abs(i)); feather(c[0] + e_[0] * h_[0] * .9 + X_ * i * w[0] * .8, d, e_[0] * .3, .088 - .014 * abs(i), .0092, X_ * 1.0 + Z_ * .3 * i)
b.grip(p.HIDE, p.GOLD); b.string(.262, .69, p.CORD)
save(os.path.join(SETS, "dunebow_n", "shape"), "bow")
