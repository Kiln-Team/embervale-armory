"""Blender: the Tuskreaver gauntlets: boar bristle over the back of the hand under two crossed straps, four tusks set in copper over the knuckles; heavy copper finger plates."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
HAND = open_(ME, "tuskreaver", twins=("M1",)); under(M1, rimplace=S1); wrists(M1, S1, .0016, .0024)
g = lame_h(-.006, -.0880, .0010, .0010, skew=1.0, droop=.0018, waist=.0020); slab("hide", g, .0018, S3, 13, 9, .0024, seed=3, weight=HAND, amount=.26)
q = np.random.default_rng(6)                                         # bristle: tufts that lie towards the knuckles
for r, t in enumerate((-.080, -.069, -.058, -.047, -.036, -.025)):
    for j in range(10):
        u = (j + .5 * (r % 2) + .25) / 10.0; x = hand_x(t, -1) + (hand_x(t, 1) - hand_x(t, -1)) * (.03 + .94 * min(u, 1)); w_ = q.uniform(.85, 1.15); f = blade((x, t + .016), (x + q.normal(0, .0040) + (x + .016) * .12, t - .0170 * w_), .0044 * w_, (.60, 1, .80, .45, .04), .0030 + .0005 * r, .0080 + .0005 * r + q.uniform(0, .0030), bend=q.normal(0, .0018)); k = np.linspace(0, 1, 5); M = [f(.5, a) for a in k]; leaf("bristle", np.array([m[0] for m in M]), np.array([f(1., a)[0] - f(0., a)[0] for a in k]) / 2, np.array([m[1] for m in M]), S4, cup=.30, cols=3, weight=HAND, thick=.0006, ridge=0.0)
b = lame_h(-.0790, -.1090, .0056, .0020, front=scallop(.0040, 2.2), skew=1.0, droop=.0030); slab("knuckle bar", b, .0030, M1, 0, 6, .0022, seed=7, weight=HAND, us=ku(5), amount=.24); rim(b, "all", .0018, S1, .0022, 25, HAND)
for i in range(4):
    p, n = b(.5 * (KU[i] + KU[i + 1]), .50); d = unit(b(.5 * (KU[i] + KU[i + 1]), .95)[0] - p); r = (.0040, .0046, .0046, .0042)[i]; lathe("socket", [(r * 1.42, .0026), (r * 1.45, .0048), (r * 1.12, .0066), (r * .9, .0062)], p, unit(n + d * .35), S1, 10, HAND); tooth(p + n * .0046, n * .80 + d * .62, (.0165, .0195, .0195, .0175)[i], r, S2, HAND, bend=.34, n=-d + n * .3, sides=8, rows=8, name="tusk")
def strap(x0, t0, x1, t1, o):
    k = np.linspace(0, 1, 13); L = [hb(x0 + (x1 - x0) * a, t0 + (t1 - t0) * a, o + .0022 * math.sin(math.pi * a) ** .5) for a in k]; P, N = np.array([p for p, _ in L]), np.array([n for _, n in L]); D = np.gradient(P, axis=0); s = unit(np.cross(N, D)) * .0046; h = np.array([0, .0016, .0016, 0]); Q = P[:, None] + s[:, None] * np.array([-1, -.86, .86, 1])[None, :, None] + N[:, None] * h[None, :, None]; a_, b_, x, y = true_uv(Q, .10, 5); add("strap", Q, outw(Q, gridfaces(13, 4), np.repeat(N[:, None], 4, 1)), np.stack(np.broadcast_arrays((a_ + x * np.linspace(0, 1, 4))[None], (b_ + y * k)[:, None]), -1), S3, HAND); return P, N
E1 = strap(hand_x(-.018, -1) + .001, -.018, hand_x(-.072, 1) - .001, -.066, .0086); E2 = strap(hand_x(-.064, -1) + .001, -.052, hand_x(-.018, 1) - .001, -.018, .0104)
c = E2[0][6]; n = E2[1][6]; lathe("boss", [(.0098, -.0010), (.0098, .0022), (.0076, .0036), (.0046, .0044), (0, .0050)], c, n, M1, 16, HAND, up=T_); tube("boss ring", loop(np.array([c + n * .0020 + (unit(np.cross(n, T_)) * math.cos(a) + unit(T_ - n * n.dot(T_)) * math.sin(a)) * .0098 for a in np.linspace(0, TAU, 17)[:-1]])), .0012, S1, 5, HAND, ends=False)
fingers(M1, S1, .0014, thick=.0026, crown=.0016, front=BOW(.0022), rise=.0014, nu=8)
end()
