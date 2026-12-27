"""Blender: the Eclipse Duelist's gauntlets: a black sun in a ring of gold on one great plate over the back of the hand; its rays run out over the knuckles and down the fingers to gilded points."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
SEAM, STRAP = B[:2]
begin(ME, os.path.join(ME, "..", "eclipse_fur", "glb", "hands_rigged.glb"), top=.12, less=.55)
ME_[0] = ME; twin("M1"); shape(lambda c: rolls(c)); forms(); sewn(SEAM, 1.45)
HAND = at_hand(-.02, -.05); C0 = np.array([-.0150, -.0500])
under(M1, rimplace=S1)
# the wrist: two lames that bend with it, then the great plate, its lower edge in a point over every finger
f = lame_h(.034, .004, .0010, .0012, x0=.004, x1=-.004); slab("wrist", f, .0018, M1, 11, 5, .0010, seed=1, weight="skin"); rim(f, "front", .0011, S1, .0010, 13, "skin")
f = lame_h(.014, -.017, .0030, .0014, x0=.001, x1=-.001); slab("wrist", f, .0018, M1, 11, 5, .0010, seed=2, weight="skin"); rim(f, "front", .0011, S1, .0010, 13, "skin")
def waves(x):
    u = (x + 1) / 2; k = int(np.clip(np.searchsorted((.255, .505, .745), u), 0, 3)); a, b = (0, .255, .505, .745, 1)[k:k + 2]; q = abs((u - a) / (b - a) * 2 - 1); return -.0085 * (1 - q) ** 1.25
US = np.unique(np.concatenate([np.linspace(a, b, 5) for a, b in ((0, .255), (.255, .505), (.505, .745), (.745, 1))]))
g = lame_h(-.004, -.1080, .0052, .0008, front=waves, skew=1.0, droop=.0022, waist=.0045); slab("great plate", g, .0030, M1, 17, 13, .0020, seed=3, weight=HAND, us=US, amount=.24); rim(g, "all", .0019, S1, .0022, 33, HAND)
# the sun
c, n = hb(*C0, .0100); lathe("sun", [(.0215, -.0030), (.0215, .0014), (.0205, .0028), (.0185, .0030), (.0176, .0016), (.0168, .0012), (.0120, .0026), (.0060, .0036), (0, .0040)], c, n, M1, 28, HAND)
a = np.linspace(0, TAU, 33)[:-1]; e1 = unit(np.cross(n, T_)); e2 = np.cross(n, e1); R = c + (e1 * np.cos(a)[:, None] + e2 * np.sin(a)[:, None]) * .0196 + n * .0026; tube("ring", loop(R), .0019, S1, 6, HAND, ends=False); R = c + (e1 * np.cos(a)[:, None] + e2 * np.sin(a)[:, None]) * .0171 + n * .0020; tube("light", loop(R), .0008, S5, 4, HAND, ends=False)
def flame(p, q, w, h, wave=.0016, off=.0104, place=S2, n=11, weight=HAND, turns=1.0):
    """a ray from p to q (x, t) that swings like a flame"""
    k = np.linspace(0, 1, n); d = np.subtract(q, p); s = unit(np.array([d[1], -d[0]])); z = np.asarray(p) + d * k[:, None] + s * (np.sin(k * TAU * turns) * wave * (1 - .3 * k))[:, None]; P, N = many(lambda x, t: hb(x, t, off), z[:, 0], z[:, 1]); ridge(P, N, w * np.interp(k, [0, .12, .6, 1], [.7, 1, .62, .06]), h * np.interp(k, [0, .7, 1], [1, .8, .2]), place, "ray", weight)
K = [knuck(i)[0] for i in range(4)]
for i in range(4): d = K[i][:2] - C0; e = d / np.linalg.norm(d); flame(C0 + e * .0215, K[i][:2] - e * -.0010, .0052, .0030, .0016 * (-1) ** i)
for i, an in enumerate(np.radians([20, 52, 84, 112, 146, 176, 212, 334])): e = np.array([math.cos(an), math.sin(an)]); L = (.0150, .0100)[i % 2]; flame(C0 + e * .0210, C0 + e * (.0215 + L), .0036, .0026, .0011 * (-1) ** i, n=7)
# the fingers: black plates with a pointed edge, the ray goes on over them; the last one gilded and drawn out to a point
def ray(i, k, f, w):
    if k == 2: return
    q = np.linspace(.08, .98, 8); P, N = many(lambda v: f(.5, v), q); s = np.cross(unit(np.gradient(P, axis=0)), N); P = P + s * (np.sin(np.linspace(0, TAU, 8)) * .0007)[:, None] + N * .0026; ridge(P, N, np.interp(q, [0, .2, .8, 1], [.4, 1, .6, .1]) * (.0032 if k == 0 else .0027), .0017, S2, "ray", w)
fingers(M1, S1, .0010, front=POINT(.0050), back=None, segs=(0, 1), fn=ray, keel=.0006)
for i in range(5):                                                   # the last: gilded, running out in a point past the finger
    s0, s1 = phalanx(i, 2, .0035); f = span(i, s0, s1 - .0010, 1.06, POINT(.0110, 1.0), POINT(-.0065, 1.6), .0014, .0004, .66, dive=.0040); w = bone_of(i, s1); slab("tip", f, .0018, M2, 11, 8, .0006, .0011, .0020, .0012, w, 40 + i, .16, keel=.0018, keelw=.12); rim(f, "back", .0010, S1, .0012, 11, w)
end()
