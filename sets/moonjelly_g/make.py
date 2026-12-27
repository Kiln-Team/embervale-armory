"""Blender: the Moonjelly's gloves: deep violet skin that pales to the finger ends, a small bell over the knuckles with arms that run out between them, a ruffled web along the outer edge, no seams, the skin pales to the finger ends."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from gloveparts import *  # noqa
from glovekit import _weights
BELL, FRILL, PEARL, TIP, CORD_, ARM, GOLD = B[:7]
begin(ME, os.path.join(ME, "..", "moonjelly_fur", "glb", "hands_rigged.glb"), top=.10, less=.42)
HUB = np.array([-.0165, -.0560])
def skin(c): d = np.hypot((c.x - HUB[0]) * .95, c.t - HUB[1]); a = np.arctan2(c.x - HUB[0], c.t - HUB[1]); return rolls(c) + gathers(c, .004, .0014) + (c.f < 0) * st(c.n[:, 2], .3, .8) * st(d, .018, .026) * (1 - st(d, .040, .052)) * .0011 * np.cos(a * 14)
shape(skin)
c0, n0 = bk(*HUB, .0); s0 = unit(np.cross(T_, n0)); t0 = np.cross(n0, s0); a = np.linspace(0, TAU, 37); rad = np.array([.0, .28, .55, .78, .94, 1.0, .93]); hgt = np.array([1.0, .95, .78, .52, .24, .02, -.02]); wave = 1 + .045 * np.cos(a * 9); Q = np.stack([c0 + (s0 * np.sin(a)[:, None] + t0 * np.cos(a)[:, None]) * (.0245 * r * (1 + (wave - 1) * min(r * 1.4, 1) ** 2))[:, None] + n0 * (.0125 * h + .0030 + (.0014 * np.cos(a * 9) * (r > .9)))[:, None] for r, h in zip(rad, hgt)]); F = outw(Q, gridfaces(7, 37), Q - (c0 - n0 * .01)); add("bell", Q, F, np.stack(np.broadcast_arrays((np.arange(37) / 36)[None], np.linspace(.98, .02, 7)[:, None]), -1), BELL, "whole"); tube("bell rim", loop(Q[5]), .0009, ARM, 4, "whole", ends=False)
for x in np.linspace(0, TAU, 9, False): z = [np.interp(np.linspace(1, 5, 6), np.arange(7), v) for v in (rad, hgt)]; tube("bell rib", np.stack([c0 + (s0 * math.sin(x) + t0 * math.cos(x)) * .0245 * r * (1 + .045 * min(r * 1.4, 1) ** 2) + n0 * (.0125 * h + .0034) for r, h in zip(*z)]), np.linspace(.0004, .0008, 6), ARM, 4, "whole", ends=False)
for j, (kx, kt, w) in enumerate([(*p, 1.) for p in zip(KX, KT - .0030)] + [((XS[i + 1]), .5 * (KT[i] + KT[i + 1]) - .001, .7) for i in range(3)]):      # its arms: ribbons that wave out over the leather, a small pearl at each end
    q = np.linspace(0, 1, 9); d = np.array([kx, kt]) - HUB; s = unit(np.array([d[1], -d[0]])); P = HUB + d * (.30 + .70 * q)[:, None] + s * (np.sin(q * 9 + j * 1.7) * .0030 * q ** .7)[:, None]; C, N = many(lambda x, y: bk(x, y, .0012), P[:, 0], P[:, 1]); tube("arm", C, np.linspace(.0017, .0006, 9) * w, ARM, 5, ends=False); p, m = bk(P[-1, 0], P[-1, 1], .0); disc("arm pearl", p, m, .0016 * (.7 + .3 * w), .0016, PEARL, 8, .9)
def ruffle(R0, D_, up, wide, tall, turns, W_=None):                  # a soft web along R0: it waves more the further out
    n = len(R0); V = np.linspace(0, 1, 5); u = np.linspace(0, 1, n); k = np.sin(np.pi * np.linspace(.05, .96, n)) ** .55; al = unit(np.gradient(R0, axis=0)); Q = np.stack([R0 + D_ * (wide * k * v)[:, None] + (up * np.sin(u * turns * TAU)[:, None] + al * .6 * np.cos(u * turns * TAU)[:, None]) * (tall * k * v ** 1.3)[:, None] for v in V]); F = outw(Q, gridfaces(5, n), np.broadcast_to(up, Q.shape)); UV = np.stack(np.broadcast_arrays(u[None], 1 - V[:, None]), -1); Wt = _weights(R0, "skin") if W_ is None else _weights(R0, W_); W5 = np.tile(Wt, (5, 1)); off = np.broadcast_to(up, Q.shape) * .0006; add("frill", Q, F, UV, FRILL, W5); add("frill", Q - off, [f[::-1] for f in F], UV, FRILL, W5)
t = np.linspace(-.102, -.004, 37); R0, _ = many(edge_, t)
for dy, w, h, tn, d in ((0, .0235, .0050, 6, (-1, .15, .45)), (.0012, .0150, .0042, 7.5, (-.75, .15, 1.0))): ruffle(R0 + [.0015, 0, dy], np.broadcast_to(unit(np.array(d)), R0.shape), unit(np.array([.45, 0, 1.])), w, h, tn)
for i, sg in ((0, -1),):                                      # it goes on, smaller, along the first bones of the little finger
    s = np.linspace(.004 if sg < 0 else .016, G.F[i].L[1] - .006, 13); R, N = many(lambda x: fin(i, x, sg * 1.25, -.0006), s); ruffle(R, unit(N + O_ * .35), unit(np.cross(N, T_) * sg + O_), .0085, .0026, 2.5)
P, _ = many(lambda x: rnd(.004, x, .0010), np.linspace(-np.pi, np.pi, 27)); tube("wrist cord", loop(P), .0019, GOLD, 5, ends=False)
end()
