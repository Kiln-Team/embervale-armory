"""Blender (headless): the Glacierheart's mace, made anew: a burst of cut ice held in a cage of cold steel; big shards, each with its facets, small ones at their feet, the cold light between them.
Size, grip and what hangs from it as before. -> icemace_n/shape/glb/mace.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from late import *  # noqa
begin_(); S.p = NS(S1=p.STEEL, S2=p.ICE, S3=p.HIDE); c = np.array([0, 0, .545])
def shard(o, d, L, r, seed, flat=.82):
    """a cut crystal: seven sides that are not alike, a shoulder, a long point with a second facet; pale at the tip (v = 1)"""
    q = np.random.default_rng(seed); d = unit(np.asarray(d, float)); e1 = unit(np.cross(d, X_ + .23 * Y_ + .1 * Z_)); e2 = np.cross(d, e1); m = 7; a = np.linspace(0, TAU, m, False) + q.uniform(-.20, .20, m); w = q.uniform(.80, 1.12, m)[:, None]; O = (e1 * np.cos(a)[:, None] + e2 * flat * np.sin(a)[:, None]) * w; o = np.asarray(o, float); s1 = (.52 + q.uniform(-.09, .09, m))[:, None]; s2 = (.80 + q.uniform(-.05, .05, m))[:, None]; tip = o + d * L + e1 * r * q.normal() * .25
    G = np.stack([o + O * r * .62, o + d * L * .26 + O * r * .96, o + d * L * s1 + O * r, o + d * L * s2 + O * r * .52 + (tip - o - d * L) * .7, tip + O * r * .03]); G = np.concatenate([G, G[:, :1]], 1); V_ = [.02, .28, .55, .82, .99]
    for i in range(m):
        for j in range(4): P = G[j:j + 2, i:i + 2]; mid = P.mean((0, 1)); face(off(P), uvs(p.ICE, np.array([[(i + .05) / m, (i + .95) / m]]), np.array([[V_[j]], [V_[j + 1]]])), np.broadcast_to(mid - o - d * (mid - o).dot(d), P.shape), "shard")
rg = np.random.default_rng(8); D = lambda el, az: np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
shard(c + Z_ * .020, Z_, .200, .0340, 1); big = []
for n_, el, L, r, a0 in ((5, .80, .140, .0270, .3), (6, .10, .124, .0290, 0.), (5, -.52, .118, .0215, .55)):
    for i in range(n_): d = D(el + rg.normal(0, .06), a0 + TAU * i / n_ + rg.normal(0, .07)); big.append(d); f = rg.uniform(.88, 1.10); shard(c + d * .026, d, L * f, r * (.85 + .15 * f), 10 + len(big))
for i in range(22):                                                  # small ones at their feet
    el = math.asin(-.62 + 1.55 * (i + .5) / 22); d = D(el, i * 2.39996)
    if max(float(d @ b) for b in big) > .955 or d[2] > .93: continue
    shard(c + d * .034, d + rg.normal(0, .15, 3), rg.uniform(.034, .054), .0105, 60 + i)
v = np.linspace(-np.pi / 2, np.pi / 2, 11); lathe([(max(.0470 * math.cos(x), 0), .0470 * math.sin(x)) for x in v], p.LIGHT, c, Z_, 20, "heart")
# ---- the cage: five claws rise out of a crown and close over the heart, a band across them
for i in range(5):
    A = .30 + TAU * (i + .5) / 5; o = np.array([math.cos(A), math.sin(A), 0]); C = curve(np.array([o * .020 + Z_ * .418, o * .036 + Z_ * .446, o * .0545 + Z_ * .486, o * .0610 + Z_ * .530, o * .0560 + Z_ * .570, o * .0520 + Z_ * .594]), 15); T = unit(np.gradient(C, axis=0)); s = np.cross(o, Z_); k = np.linspace(0, 1, 15); sweep(C, s + 0 * C, np.cross(s, T), cham(.38, .40), .0086 * ip(k, [0, .3, .75, 1], [1.1, .9, .8, .12]), .0052 * ip(k, [0, .7, 1], [1.2, .9, .3]), p.STEEL, "claw"); lathe([(.0052, -.001), (.0046, .0020), (0, .0034)], p.IRON, C[5] + unit(np.cross(s, T[5])) * .0046 * np.sign(np.cross(s, T[5]) @ o), o, 8, "rivet")
collar([(.0145, .372), (.0205, .374), (.0225, .380), (.0205, .386), (.0190, .390), (.0215, .396), (.0300, .404), (.0355, .413), (.0365, .421), (.0340, .428), (.0240, .432), (.0100, .433)], place=p.STEEL, seg=24)
for i in range(10): A = TAU * i / 10; o = np.array([math.cos(A), math.sin(A), 0]); P = np.array([o * .0355 + Z_ * .416, o * .0385 + Z_ * .427, o * .0400 + Z_ * .440]); sweep(P, np.cross(o, Z_), o, [(1, 0), (0, 1), (-1, 0), (0, -1)], np.array([.0075, .0055, .0003]), np.array([.0030, .0026, .0006]), p.STEEL, "crown")
# ---- the haft, grip, foot
pole(.095, .375, .0138, p.HAFT, 34, 0.); wound(-.118, .096, .0172, 1.05, p.HIDE, p.STEEL, .0165, .0017, 0, 14); [collar([(.0150, z - .0085), (.0215, z - .0070), (.0235, z), (.0215, z + .0070), (.0150, z + .0085)], place=p.STEEL, seg=18) for z in (-.122, .104)]
collar([(.0138, .262), (.0180, .2635), (.0195, .270), (.0180, .2765), (.0138, .278)], place=p.STEEL, seg=18); a = np.linspace(0, TAU * 5, 81); [rope(np.stack([.0156 * np.cos(a), .0156 * np.sin(a), z0 + .0043 * a / TAU], -1), .0021, 6, p.ROPE) for z0 in (.300, .345)]
collar([(.0080, -.202), (.0180, -.199), (.0245, -.190), (.0258, -.178), (.0235, -.166), (.0180, -.158), (.0165, -.152), (.0205, -.146), (.0205, -.138), (.0165, -.130)], place=p.STEEL, seg=20); shard(-Z_ * .190, -Z_, .050, .0128, 90); [shard(np.array([math.cos(A) * .010, math.sin(A) * .010, -.194]), -Z_ + D(0, A) * .75, .026, .0065, 91 + i) for i, A in enumerate((.4, 2.5, 4.6))]
join("icemace_n", "mace", "frost_soft/glb/mace.glb", dict(ICE=gp.M1, STEEL=gp.S1, RIMICE=gp.S2, CORD=gp.S3, LIGHT=gp.S5))
