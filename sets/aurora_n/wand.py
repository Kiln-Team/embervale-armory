"""Blender (headless): Perfect Pitch, made anew: a silver yoke with two long prongs of cut ice, and between them the northern light as a folded curtain that rises out of a small crystal,
narrows and thins out into rays. Length, grip and axes as before. wand.py -> shape/glb/wand.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ME, "..", "dunesting_n"), os.path.join(ME, "..", "flameguard_w2")]
from w2 import *  # noqa
from kinds_n import KIND
p = NS(**KIND); begin_(); rg = np.random.default_rng(5)


def cut_ice(c, d, L, r, x_=None, flat=.80, sides=6, bevel=.20, shoulder=.74, root=.70, seed=0, lean=0.0, rows=((0, None), (.30, .93), (None, 1.0))):
    """a long crystal, its broad faces parted by narrow bevels, cut to a slanting point. x_: the way it is widest"""
    q = np.random.default_rng(seed); d = unit(np.asarray(d, float)); x_ = np.asarray((1, 0, 0) if x_ is None else x_, float); e1 = unit(x_ - d * x_.dot(d)); e2 = np.cross(d, e1); a = np.linspace(0, TAU, sides, False) + q.uniform(-.13, .13, sides) + TAU / sides / 2 * (sides % 2); half_ = TAU / sides / 2 * bevel; A = np.stack([a - half_, a + half_], 1).ravel()
    O = e1 * np.cos(A)[:, None] + e2 * (flat * np.sin(A))[:, None]; w = np.repeat(q.uniform(.92, 1.08, sides), 2)[:, None]; sh = np.repeat(shoulder + q.uniform(-.085, .085, sides), 2)[:, None]; c = np.asarray(c, float); tip = c + d * L + (e1 * q.normal() * .18 + e2 * q.normal() * .12) * r
    R = [c + O * r * root * w, c + d * (L * .34) + O * (r * .95 * w), c + d * (L * sh) + O * (r * w), c + d * (L * (sh + (1 - sh) * .62)) + O * (r * .50 * w)]; R.append(np.broadcast_to(tip, O.shape) + O * r * .035)
    R = [x + e1 * lean * ((x - c) @ d)[:, None] ** 2 / L for x in R]; G = np.stack([np.concatenate([x, x[:1]]) for x in R]); V_ = np.array([.99, .66, .26, .10, .01]); m = 2 * sides
    for i in range(m):
        for lo, hi in ((0, 3), (2, 5)): P = G[lo:hi, i:i + 2]; o = P.mean((0, 1)) - (c + d * ((P.mean((0, 1)) - c) @ d)); face(off(P), uvs(p.ICE, np.array([[.03 + .94 * i / m, .03 + .94 * (i + .9) / m]]), V_[lo:hi, None]), np.broadcast_to(o, P.shape), "ice")
    face(off(np.stack([G[-1], np.broadcast_to(G[-1].mean(0), G[-1].shape)])), uvs(p.ICE, np.linspace(.1, .9, m + 1)[None], np.array([.02, .01])[:, None]), np.broadcast_to(d, (2, m + 1, 3)), "ice")


def curtain(z0, top, w, x0, y0, depth, folds, phase, turn, cols, rows, place=p.RIBBON, thick=.0016, foot=.14):
    """a curtain of light: folds across, rays along; top(s) where each ray ends; w(k) half its width"""
    s = np.linspace(-1, 1, cols)[None]; k = np.linspace(0, 1, rows)[:, None]; kk = k ** .95; W_ = w(kk); ph = np.pi * folds * s + phase + turn * kk; open_ = foot + (1 - foot) * sm(kk, 0, .38)
    X = x0(kk) + W_ * (s + 1.55 / (np.pi * folds) * np.sin(ph)) ; Y = y0(kk) + depth * open_ * (1 - .45 * kk) * np.cos(ph + .25); Z = z0 + (top(s) - z0) * kk; P = np.stack(np.broadcast_arrays(X, Y, Z), -1)
    slab(P, thick, place, "curtain", np.stack(np.broadcast_arrays(.02 + .96 * (s + 1) / 2, .02 + .96 * kk), -1))


# ---- pommel, shaft, grip
turned_([(.0030, -.1500), (.0120, -.1445), (.0165, -.1370), (.0172, -.1290), (.0150, -.1190), (.0118, -.1130), (.0142, -.1090), (.0142, -.1050), (.0106, -.1015)], p.SILVER, seg=16); cut_ice((0, 0, -.1385), (0, 0, -1), .0415, .0098, seed=3, flat=1.0, shoulder=.55)
for z0, z1 in ((-.104, -.070), (.070, .098)): turned_([(.0106, z0), (.0108, (z0 + z1) / 2), (.0106, z1)], p.BIRCH, seg=14)
wound(-.072, .072, .0136, 1.0, p.HIDE, None, .0160, .0014, 0, 12)
for z in (-.0715, .0715): turned_([(.0118, z - .0042), (.0163, z - .0032), (.0170, z), (.0163, z + .0032), (.0118, z + .0042)], p.SILVER, seg=16)
turned_([(.0112, .0920), (.0172, .0960), (.0180, .1010), (.0140, .1060), (.0126, .1120), (.0150, .1190), (.0195, .1270), (.0200, .1330), (.0165, .1400), (.0120, .1460), (.0100, .1530)], p.SILVER, seg=18)
# ---- the yoke
q = np.linspace(-1, 1, 33); f = np.clip((np.abs(q) - .55) / .45, 0, 1); b = np.clip(np.abs(q) / .55, 0, 1); C = np.stack([np.sign(q) * .038 * np.sin(b * np.pi / 2), 0 * q, .155 + .042 * (1 - np.cos(b * np.pi / 2)) + .088 * f], -1); T = unit(np.gradient(C, axis=0)); g = 1 - .16 * np.abs(q); sweep(C, Y_, np.cross(T, Y_), cham(.42, .42), .0092 * g, .0080 * g, p.SILVER, "yoke", v=(.04, .96)); turned_([(.0070, .146), (.0125, .150), (.0128, .158), (.0080, .166), (.0030, .168)], p.SILVER, seg=14)
for sd in (1, -1):                                                   # a socket with three claws round the root of each prong
    turned_([(.0095, .262), (.0128, .267), (.0136, .274), (.0118, .281), (.0118, .286), (.0142, .291), (.0146, .299), (.0128, .303)], p.SILVER, (sd * .038, 0, 0), flat=.88, seg=14, part="socket")
    for a in (0, 2.1, 4.2): m = np.array([np.cos(a), .88 * np.sin(a), 0]); k = np.linspace(0, 1, 5); H = np.array([sd * .038, 0, .294]) + m * (.0128 + .0018 * np.sin(k * 2.6))[:, None] + Z_ * (.030 * k)[:, None]; sweep(H, np.cross(Z_, m), m, SQ, .0042 * (1 - .75 * k), .0016 * (1 - .4 * k), p.SILVER, "claw", caps=False)
    cut_ice((sd * .0385, 0, .282), (sd * .022, 0, 1), .2976, .0128, seed=11 + sd, flat=.86, shoulder=.80, root=.72, bevel=.24)
    for i, (z, L, r, a, y) in enumerate(((.268, .054, .0086, .72, .30), (.318, .046, .0072, .60, -.34), (.352, .040, .0062, .80, .22), (.232, .040, .0066, .95, -.20))): cut_ice((sd * (.0400 + .004 * (i < 2)), .004 * np.sign(y), z), (sd * a, y, 1), L, r, seed=30 + i + 7 * sd, flat=.9, shoulder=.62, root=.62)
# ---- the light
cut_ice((0, 0, .158), (.03, 0, 1), .066, .0088, seed=21, flat=.85, shoulder=.66)
top = lambda s: .500 + .028 * np.sin(s * 2.1 + .9) + .034 * np.clip(np.sin(s * 7.3 + .4), 0, 1) ** 1.3 - .055 * np.abs(s) ** 3
curtain(.204, top, lambda k: .0245 * (.13 + .87 * sm(k, -.02, .30)) * (1 - .60 * sm(k, .46, 1.0)), lambda k: .0062 * np.sin(k * 5.4) * k, lambda k: .002 * np.sin(k * 3), .0115, 3.0, .4, 1.5, 33, 19)
curtain(.206, lambda s: .548 - .030 * s ** 2, lambda k: .0075 * (.25 + .75 * sm(k, 0, .3)) * (1 - .93 * sm(k, .35, 1)), lambda k: -.0085 * sm(k, 0, .2) + .0165 * sm(k, .2, .95), lambda k: .0095 * sm(k, 0, .2) - .008 * k, .0050, 1.6, 2.0, 1.2, 11, 13, foot=.3)
curtain(.206, lambda s: .470 - .022 * s ** 2, lambda k: .0065 * (.25 + .75 * sm(k, 0, .3)) * (1 - .93 * sm(k, .35, 1)), lambda k: .0095 * sm(k, 0, .2) - .021 * sm(k, .2, .95), lambda k: -.0100 * sm(k, 0, .2) + .006 * k, .0045, 1.6, .4, -1.2, 11, 12, foot=.3)
save(os.path.join(ME, "shape"), "wand")
