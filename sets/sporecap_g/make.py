"""Blender: the Sporecap's gloves: strips of linen wound round the hand and each finger bone over grey leather, small shelf fungi grown out of the knuckles and the outer edge, a cord with a few caps at the wrist."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from gloveparts import *  # noqa
LIN, LIN2, CAP_, GILL, TIP, CORD_, STEM = B[:7]
begin(ME, os.path.join(ME, "..", "sporecap_b", "glb", "hands_rigged.glb"), top=.145, less=.60, drop=lambda c: c.t1 < .16)
shape(lambda c: rolls(c) + gathers(c, .012, .0010))
q = np.random.default_rng(6)
def wind(name, P, N, half, place, weight, ph, thick=.0011):          # a strip along P: its middle line, square to it a little uneven, its edges lifted
    T = unit(np.gradient(P, axis=0)); S = unit(np.cross(T, N)); n = len(P); us = np.linspace(0, 1, n); f = lambda u, v: (lambda i: (P[i] + S[i] * (2 * v - 1) * half * (1 + .10 * math.sin(i * 1.3 + ph)) + N[i] * (.0003 * math.sin(i * .9 + ph)), N[i]))(int(round(u * (n - 1)))); sheet(name, f, thick, place, n, 3, .0011, .0012, weight, us=us, crown=.0004)
for i in range(5):                                                   # the fingers: each bone wound for itself, turn over turn; nothing lies over a joint
    F = G.F[i].L; spans = ((.0215, F[1] - .0075, 2), (F[1] + .0080, F[2] - .0065, 2)) if i < 4 else ((F[1] + .0085, F[2] - .0070, 3),)
    for a, b, n in spans:
        h = (b - a) / n * .5
        for j in range(n): m = a + h * (2 * j + 1); tl = q.uniform(.0006, .0014) * (1 if j % 2 else -1); P, N = many(lambda x: fin(i, m + tl * math.sin(x + 1.2 * j), x, .0011 + .0006 * (n - 1 - j)), np.linspace(-np.pi, np.pi, 13)); wind("finger wrap", P, N, h * 1.30 + .0003, LIN if (i + j) % 2 else LIN2, "skin", i + 2 * j)
for j, te in enumerate((-.0820, -.0640, -.0470, -.0310)):            # the hand: strips that spring from under the wrist's turns at the thumb and fan out over the back to the outer edge
    A = np.linspace((-.88, -1.10, -1.22, -1.22)[j], 1.20, 17); P, N = many(lambda a: rnd(.0030 + (te - .0030) * ((1.20 - a) / 2.42) ** .85, a, .0004 + .0005 * j), A); wind("palm wrap", P, N, .0092, LIN if j % 2 else LIN2, "skin", j)
for j, (t0, sl) in enumerate(((.0070, .0012), (.0140, -.0015), (.0205, .0012))): P, N = many(lambda a: rnd(t0 + sl * math.sin(a + j), a, .0022 + .0005 * (j % 2)), np.linspace(-np.pi, np.pi, 25)); wind("wrist wrap", P, N, .0076, LIN2 if j % 2 else LIN, "skin", j + 7)
def fungus(p, n, d, r, seed, w=None):                                # a shelf fungus: a low cap that leans out of p along d, its back edge grown into the glove, gills under the free edge
    n = unit(n); d = unit(d - n * n.dot(d)); s = np.cross(d, n); ax = unit(n - d * .42); e = unit(d - ax * ax.dot(d)); w = w or ("at", p); m = 15; a = np.linspace(-np.pi, np.pi, m); wob = 1 + .07 * np.sin(a * 3 + seed); wob[-1] = wob[0]; base = p + n * r * .16
    ring = lambda x, y: base + (e * (np.cos(a) * .92 + .12)[:, None] + s * (np.sin(a) * 1.12)[:, None]) * (r * x * wob)[:, None] + ax * r * y; Q = np.stack([ring(x, y) for x, y in ((0, .46), (.40, .41), (.76, .26), (1.0, .02), (.96, -.07))]); u = (np.arange(m) / (m - 1))[None]; add("cap", Q, outw(Q, gridfaces(5, m), Q - (base - ax * r)), np.stack(np.broadcast_arrays(u, np.array([.98, .70, .42, .10, .02])[:, None]), -1), CAP_, w)
    U = np.stack([Q[4], ring(.30, -.34)]); add("gills", U, outw(U, gridfaces(2, m), -ax), np.stack(np.broadcast_arrays(u, np.array([.02, .98])[:, None]), -1), GILL, w)
for i in range(4):
    p, n = kn(i, 0., .0010); d = np.array([(KX[i] + .012) * 9, -1, 0]); fungus(p, n, d, (.0092, .0108, .0100, .0088)[i], i)
    if i in (1, 2): e, m = kn(i, 0., .0075, (-.0088, .0092)[i - 1]); fungus(e, m, d + [(-.6, .6)[i - 1], 0, 0], .0062, 10 + i)
for j, (t, r) in enumerate(((-.0770, .0072), (-.0610, .0092), (-.0450, .0076), (-.0300, .0060))): p, n = edge_(t); fungus(p + [.001, 0, .002], unit(n * .45 + O_ * .9), np.array([-1, -.15, 0]), r, 20 + j)
P, _ = many(lambda a: rnd(.0255 + .0010 * math.sin(3 * a), a, .0024), np.linspace(-np.pi, np.pi, 27)); tube("wrist cord", loop(P), .0019, CORD_, 5, ends=False)
end()
