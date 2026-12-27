"""Blender (headless): the Glasswing Skirmisher's helm, third version: a mantis knight: a narrow keeled visor, compound eyes set to the sides, a crest of glass
wings, slender feelers, the back in overlapping rings: make.py -- helm. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from sculpt import *  # noqa
which = sys.argv[-1]; p = begin(ME, which)


def glass(b, d, lead, L, w, seed=0, bow=.05, thick=.0022, rows=25, cols=11, r=.0036, tip=1.0):
    """an insect's wing: b = its root, d = along it, lead = the side of its strong front edge; bow = how far it arches out of its plane"""
    soft_ = lambda v: np.convolve(np.pad(v, 2, 'edge'), [.1, .22, .36, .22, .1], 'valid'); d = unit(np.asarray(d, float)); s = np.asarray(lead, float); s = unit(s - d * s.dot(d)); n = np.cross(d, s); k = np.linspace(0, 1, rows); f = np.interp(k, [0, .06, .18, .35, .60, .80, .92, .98, 1], [.05, .14, .42, .70, .95, 1, .80, .42, .06]); front = np.interp(k, [0, .1, .5, .80, .92, 1], [.03, .06, .10, .04, -.12, -.40]); f, front = soft_(f), soft_(front); q = np.linspace(-1, 0, cols)
    P = np.asarray(b, float) + d * (L * k)[:, None, None] + s * (w * (front[:, None] + (f + .03)[:, None] * q[None]))[..., None] + n * (L * bow * np.sin(np.pi * k * .85)[:, None] + w * .035 * np.sin(q[None] * np.pi * 3) * f[:, None])[..., None]; slab(P, thick, p.S2, "wing", np.stack(np.broadcast_arrays(.02 + .96 * (1 + q[None]), .98 - .96 * k[:, None]), -1), np.broadcast_to(n, P.shape))
    tube(P[:, -1], r * np.interp(k, [0, .5, 1], [1.5, 1, .45]), p.S1, "vein", 6, 8); [tube(P[:, j], r * x * (1.3 - k), p.S1, "vein", 4, 8) for j, x in ((5, .55), (3, .40))]; j = int(rows * .86); loft(P[j - 2:j + 2, -1] - s * w * .035, n, s, np.full(4, r * .9), np.array([.3, 1, 1, .3]) * w * .035, p.S5, "spot", 4, 6)
    lathe([(r * 1.2, -.012), (r * 3.0, -.004), (r * 3.2, .008), (r * 1.6, .022)], p.S1, b, d, 10); return P


C0 = np.array([0, -.002, 1.752]); RX, RY, RZ = .128, .160, .150
def cap(th, ph, off=0.0, comb=0.0):
    """a point of the skull: th = 0 in front, pi / 2 on the crown, pi at the back; ph = across, + to the wearer's left; comb = the ridge along the middle"""
    th, ph = np.broadcast_arrays(np.asarray(th, float), np.asarray(ph, float)); e = np.stack([np.sin(ph) * RX, -np.cos(ph) * np.cos(th) * RY, np.cos(ph) * np.sin(th) * RZ], -1); n = unit(e / np.array([RX, RY, RZ]) ** 2); x = np.abs(e[..., 0])
    return C0 + e + n * (off + comb * np.clip(1 - x / .017, 0, 1) ** 1.25)[..., None]


liner(p.S3)
# ---- the skull: a smooth cap with a sharp comb, two raised lines from the eyes back over it
ph = np.concatenate([-np.linspace(1.36, .20, 16), np.linspace(-.13, .13, 11), np.linspace(.20, 1.36, 16)]); th = np.linspace(.62, 1.92, 24)[:, None]; line = np.exp(-((np.abs(ph)[None] - (.62 - .20 * (th - .62))) / .050) ** 2); up_ = sm(th, .88, 1.15)
armour(cap(th, ph[None], .004 + .0070 * line * up_, .020 * up_ * (1 - .35 * sm(th, 1.5, 1.92))), p.M1, C0, part="skull", rim=p.S1, sides="b", r=.0032, two=False)
# ---- its back: rings, each under the one above, flaring out over the neck
for i in range(5):
    t0 = 1.80 + .30 * i; tt = np.linspace(t0, t0 + .42, 6)[:, None]; q = np.linspace(0, 1, 6)[:, None]; w = 1.36 - .02 * i; pq = np.concatenate([np.linspace(-w, -.10, 13), [0], np.linspace(.10, w, 13)]); cw = np.cos(pq)[None] ** .8; P = cap(np.minimum(tt, np.pi + .20), pq[None], -.004 + .016 * q * cw, .015 * (1 - .10 * i)); fall = np.clip(tt - np.pi - .20, 0, None)
    low_ = np.clip(tt - np.pi + .15, 0, None); P[..., 2] -= .100 * low_ ** 1.05 * (.45 + .55 * cw); P[..., 1] += .050 * low_ ** 1.3 * cw; P[..., 2] -= .012 * q * np.cos(pq[None] * 1.15) ** 2
    armour(P, p.M1 if i % 2 == 0 else p.S4, C0, part="ring", rim=p.S1, sides="b", r=.0030, uv=part_uv(6, 27, .3, .4))
# ---- the visor. Its section: a sharp keel, a plane to the cheekbone, a plane back to the jaw's edge
Zs = np.array([1.880, 1.840, 1.800, 1.760, 1.710, 1.660, 1.610, 1.572]); KEEL = [-.088, -.140, -.170, -.186, -.193, -.190, -.178, -.160]; XC = [.040, .058, .069, .070, .060, .046, .030, .012]; YC = [-.080, -.116, -.134, -.142, -.146, -.148, -.146, -.142]; XE = [.074, .098, .113, .116, .107, .088, .058, .020]; YE = [-.058, -.066, -.060, -.052, -.050, -.058, -.082, -.122]
def visor(s, z, off=0.0):
    s, z = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float)); it = lambda V: np.interp(z, Zs[::-1], np.array(V)[::-1]); a = np.abs(s); xs = np.stack([0 * z, .10 * it(XC), it(XC), it(XE)], -1); ys = np.stack([it(KEEL), it(KEEL) * .86 + .14 * it(YC), it(YC), it(YE)], -1); at_ = [0, .10, .58, 1.0]; i = np.clip(np.searchsorted(at_, a, "right") - 1, 0, 2); f = (a - np.take(at_, i)) / np.diff(at_)[i]; g = lambda V: np.take_along_axis(V, i[..., None], -1)[..., 0] * (1 - f) + np.take_along_axis(V, i[..., None] + 1, -1)[..., 0] * f
    x, y = g(xs), g(ys); bulge = .006 * np.sin(np.pi * np.clip((a - .1) / .48, 0, 1)) + .005 * np.sin(np.pi * np.clip((a - .58) / .42, 0, 1)); n = unit(np.stack([x * 1.1, y + .02, 0 * x], -1)); return np.stack([x * np.sign(s), y, z], -1) + n * (bulge + off)[..., None]


half = np.array([0, .045, .10, .18, .28, .38, .48, .56, .60, .68, .78, .88, 1.0]); ss = np.concatenate([-half[::-1], half[1:]]); A_ = np.abs(ss); q = np.linspace(0, 1, 15)[:, None]
slit = lambda a: 1.772 + .030 * a ** 1.2 + .010 * np.clip(1 - a / .10, 0, 1)
z = (1.886 - .016 * A_)[None] * (1 - q) + (slit(A_) + .0065)[None] * q; armour(visor(ss[None], z, .001 + .007 * sm(q, .55, 1.0) + .003 * np.exp(-(A_ / .06) ** 2)), p.M1, C0, part="brow", rim=p.S1, sides="b", r=.0036, uv=part_uv(15, 25, .3, .4))
q = np.linspace(0, 1, 34)[:, None]; bot = 1.560 + .150 * A_ ** 1.9; z = (slit(A_) - .0065)[None] * (1 - q) + bot[None] * q; groove = np.exp(-((A_[None] - (.42 - .16 * q)) / .045) ** 2) * sm(q, .10, .30) * (1 - sm(q, .80, .97))
F_, Fn = armour(visor(ss[None], z, .002 - .0045 * groove), p.M1, C0, part="visor", rim=p.S1, r=.0034)
zz = np.linspace(1.884, 1.566, 30); K_ = visor(0 * zz, zz, .0055); blade_(K_, Z_ * 0 + X_, unit(np.stack([0 * zz, 0 * zz - 1, .15 + 0 * zz], -1)), .0070 * np.interp(np.linspace(0, 1, 30), [0, .3, .8, 1], [.35, 1.1, .8, .3]), .0062, p.S1, "keel")
s_ = np.linspace(-.96, .96, 41); face(np.stack([visor(s_, slit(np.abs(s_)) + e, -.0070) for e in (.014, -.014)]), np.stack(put(p.S3, *np.broadcast_arrays(np.linspace(.05, .95, 41)[None], np.array([.70, .30])[:, None])), -1), np.broadcast_to(-Y_, (2, 41, 3)), "slit")
for sd in (1, -1):
    # a second plate over the cheekbone, swept up like a folded wing; breaths cut below it
    q = np.linspace(0, 1, 12)[:, None]; w = np.linspace(0, 1, 15)[None]; s_ = .20 + .78 * w; zt = slit(s_) - .0065; zb = zt - .020 - .082 * np.sin(np.pi * np.clip(w * .62 + .02, 0, 1)) ** 1.2; armour(mirror(visor(s_, zt + (zb - zt) * q, .0085 - .0015 * q), sd), p.S4, part="cheekbone", rim=p.S1, sides="blr", r=.0024, two=False, uv=part_uv(12, 15, .15, .4))
    for i in range(3): m = np.linspace(0, 1, 9); s0 = .20 + .125 * i; B_ = mirror(visor(s0 + .055 * m, 1.626 + .014 * i + (.040 - .004 * i) * m, .0034), sd); T = unit(np.gradient(B_, axis=0)); n_ = unit(B_ - np.array([0, -.05, 1.68])); blade_(B_, unit(np.cross(T, n_)), n_, .0036 * np.sin(np.pi * np.clip(m, .03, .97)) ** .7, .0010, p.S3, "breath", 5); tube(np.concatenate([B_ + unit(np.cross(T, n_)) * (.0042 * np.sin(np.pi * m) ** .7)[:, None], (B_ - unit(np.cross(T, n_)) * (.0042 * np.sin(np.pi * m) ** .7)[:, None])[::-1]]), .0011, p.S1, "rim", 5, 9)
    for i in range(4):                                              # soft rings under the jaw
        a = np.linspace(.12, 1.25, 13)[None]; k = np.linspace(0, 1, 4)[:, None]; z = 1.770 - .034 * i - .044 * k; armour(mirror(head(a, z, -.010 + .007 * k), sd), p.S4, (0, 0, 1.72), .002, .001, part="gullet", two=False, uv=part_uv(4, 13, .2, .4))
# ---- the sides behind the visor, and the throat in rings
for sd in (1, -1):
    a = np.linspace(.80, 2.45, 19)[None]; k = np.linspace(0, 1, 13)[:, None]; top, bot = 1.800, 1.640 - .030 * np.cos((a - 1.5) * 1.2); P = head(a, top + (bot - top) * k, -.004 + .005 * sm(a, .8, 1.2) + .006 * np.sin(np.pi * k)); armour(mirror(P, sd), p.M1, (0, 0, 1.72), part="cheek", rim=p.S1, sides="b", r=.0030, two=False, uv=part_uv(13, 19, .2, .4))
for i in range(-1, 5):
    a = np.linspace(-np.pi, np.pi, 33)[None]; k = np.linspace(0, 1, 4)[:, None]; z = 1.678 - .024 * i - .034 * k - .010 * np.cos(a); r_ = .092 + .0035 * i + .007 * k; armour(np.stack(np.broadcast_arrays(r_ * np.sin(a) * 1.02, .012 - r_ * np.cos(a) * 1.12, z), -1), p.S4, (0, 0, 1.64), .003, .001, part="throat", rim=p.S1 if i == 4 else None, sides="b", r=.0030, two=False, uv=part_uv(4, 33, .4, .4))
for sd in (1, -1):
    # ---- the compound eyes: long domes at the temples that lean up and back, in a socket
    o = unit(np.array([sd * .80, -.58, .30])); u = unit(np.array([sd * .62, .50, .80])); c = np.array([sd * .0950, -.082, 1.832]); u = unit(u - o * u.dot(o)); s = np.cross(u, o); a = np.linspace(0, TAU, 45)[None]; k = np.linspace(.002, 1.10, 16)[:, None] * np.pi / 2
    egg = 1 - .22 * np.sin(a + 0) ** 2 * 0 - .20 * np.clip(-np.cos(a), 0, 1) ** 1.5; D = lambda ru, rs, h, o_: c + o * o_ + (u * np.cos(a)[..., None] * ru + s * (np.sin(a) * egg)[..., None] * rs) * np.sin(k)[..., None] + o * (h * np.cos(k))[..., None]
    P = D(.071, .038, .040, 0); nn = unit(o * np.cos(k)[..., None] + (u * np.cos(a)[..., None] + s * np.sin(a)[..., None]) * np.sin(k)[..., None]); face(P, np.stack(put(p.M2, .5 + .48 * np.sin(k) * np.sin(a), .5 + .48 * np.sin(k) * np.cos(a)), -1), nn, "eye")
    R_ = P[-2]; m = R_[:-1].mean(0); out = unit(R_ - m); fl = 1 + .55 * np.clip((out @ unit(u - Y_ * .6)), 0, 1)[:, None]; G = np.stack([R_ + out * .0010 + o * .007, R_ + out * .0055 * fl + o * .0085, R_ + out * .0105 * fl + o * .003, R_ + out * .0130 * fl - o * .012]); face(G, np.stack(put(p.S1, *np.broadcast_arrays(np.linspace(0, 1, 45)[None] * 3 % 1 * .9 + .05, np.linspace(.1, .9, 4)[:, None])), -1), np.stack([out + o] * 4), "socket")
    b_ = np.linspace(-.45, .52, 21) * np.pi; L_ = lambda f, h: c + o * h + (u * np.cos(b_)[:, None] * .071 + s * (np.sin(b_) * (-sd) * (1 if (s * -sd)[2] > 0 else -1) * .038)[:, None]) * f; tp = np.sin(np.pi * np.linspace(.02, .98, 21))[:, None] ** .6; G = np.stack([L_(1.16, .004), L_(1.16 + .02 * tp, .018 * tp + .006), L_(1.10 - .16 * tp, .033 * tp + .006), L_(1.06 - .22 * tp, .034 * tp + .004)]); armour(G, p.M1, c - o * .02, .003, .001, part="lid", rim=p.S1, sides="b", r=.0024, uv=part_uv(4, 21, .2, .4))      # a brow that hangs over it
    # ---- jaws: two sickles that close before the chin
    J = smoothline([(sd * .112, -.052, 1.722), (sd * .108, -.092, 1.672), (sd * .086, -.142, 1.628), (sd * .052, -.186, 1.598), (sd * .012, -.212, 1.590)], 26, 6); w = np.linspace(0, 1, 26); T = unit(np.gradient(J, axis=0)); O_ = unit(J - np.array([0, -.04, 1.66])); O_ = unit(O_ - T * (O_ * T).sum(-1, keepdims=True)); W_ = np.cross(T, O_); blade_(J, W_, O_, .0170 * np.interp(w, [0, .15, .45, .85, 1], [.55, 1, .85, .32, .02]), .0068 * np.interp(w, [0, .6, 1], [1, .9, .1]), p.M1, "jaw", 9)
    up_s = np.sign((W_ @ Z_).mean()); [tube(J[j] - W_[j] * up_s * -.008 * np.interp(w[j], [0, 1], [1, .3]) + np.stack([W_[j] * up_s * x + T[j] * x * .5 for x in (0, .008, .014)]), np.array([.0030, .0020, .0003]), p.S1, "tooth", 5, 5) for j in (12, 15, 18, 21)]; lathe([(.0165, -.004), (.0175, .003), (.0120, .008), (.0085, .0065), (0, .009)], p.S1, J[0] + O_[0] * .002, O_[0], 20)
    # ---- the crest: glass wings folded back from the temples
    b = np.array([sd * .116, .010, 1.830]); lathe([(.034, -.012), (.036, .004), (.028, .013), (.020, .016), (.012, .022), (0, .024)], p.M1, b, (sd, .05, .22), 26); ring(b + unit([sd, .05, .22]) * .005, (sd, .05, .22), .0350, .0032, p.S1)
    for i, (d, L, w) in enumerate((((sd * .34, .66, .86), .350, .082), ((sd * .42, .98, .42), .290, .076), ((sd * .40, 1.0, .02), .200, .058))): glass(b + np.array([sd * .012, .012 + .006 * i, .012 - .012 * i]), d, (0, -.5, 1) if i < 2 else (0, -.2, 1), L, w, i, .05 * sd, r=.0030, rows=23, cols=8)
    # ---- feelers
    H = smoothline([(sd * .021, -.108, 1.876), (sd * .034, -.130, 1.935), (sd * .068, -.104, 2.030), (sd * .112, -.020, 2.095), (sd * .150, .100, 2.105), (sd * .176, .200, 2.070)], 40, 8); w = np.linspace(0, 1, 40); tube(H, .0050 * (1.05 - .85 * w) * (1 + .22 * (np.arange(40) % 3 == 0)), p.S1, "feeler", 7, 7); lathe([(.0125, -.004), (.0130, .004), (.0085, .010), (.0060, .018)], p.S1, H[0], unit(H[1] - H[0]), 14)
for x, z, r_ in ((0, 1.856, .0072), (-.24, 1.838, .0052), (.24, 1.838, .0052)): b = visor(np.array(x), np.array(z), .003); n = unit(b - np.array([0, -.02, 1.80])); lathe([(r_ * 1.35, -.004), (r_ * 1.4, .002), (r_, .0035)], p.S1, b, n, 16); lathe([(r_, .001), (r_ * .85, r_ * .5), (r_ * .5, r_ * .85), (0, r_)], p.S5, b, n, 14, "ocellus")
census(); end(views=[("front", (0, -1, .05)), ("tq", (.75, -1, .15)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .35))], target=(0, .03, 1.82), dist=1.75)
