"""Paints the Lapis Stargazer's gloves (after make.py): PYTHONPATH=$GEAR_WORK/py python lapis_g/tex.py"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
from glovepaint import *  # noqa
c = start(ME, os.path.join(ME, "..", "lapis_fur"), os.path.join(ME, "..", "lapis_f", "work", "hands_kinds.json")); z = D.z
LAPIS = [(12, 17, 44), (22, 33, 78), (35, 52, 110), (60, 82, 144)]; NIGHT = [(10, 11, 24), (19, 21, 42), (31, 35, 62), (52, 57, 90)]; PALE = [(66, 82, 132), (100, 118, 166), (146, 160, 194)]; BR = [(92, 62, 26), (158, 114, 50), (206, 164, 84), (240, 210, 138)]; GOLD = (232, 194, 116)
k = leather(LAPIS, 0, .9); side = 1 - st(c.back, .22, .36); mix(side * (c.f >= 0) + (c.f < 0) * (1 - st(c.back, -.12, .02)), ramp(NIGHT, k + .3 * (fbm(.004, 2, 2) - .5)), .90)      # palm and the sides of the fingers of dark suede
folds(1.0); worn(PALE, .9)
for n in z.files:
    if n.startswith("L_side") or n == "L_outer": seam(*z[n], (150, 122, 78), off=.0032, pitch=.0060, wide=.0007, shine=.3)
a = np.arctan2(c.x, c.o + .004); d = np.abs(c.t - .010); q = st(d, .006, .010) * (1 - st(d, .014, .030)); c.col *= (1 - .38 * q * (.5 - .5 * np.cos(a * 17 + 1.5 * np.sin(a * 3))))[:, None]; lay()
# the panel with the sky on it
c = patch("panel", A_); k = leather(NIGHT, 1, .7, rough=.62); HUB = (-.012, -.060); r = np.random.default_rng(5); P = []
while len(P) < 24:
    q = np.array([r.uniform(-.058, .022), r.uniform(-.106, -.024)])
    if all(np.hypot(*(q - o)) > .0105 for o in P) and np.hypot(q[0] - HUB[0], q[1] - HUB[1]) > .021: P.append(q)
P = np.array(P)
def sky(d, at, px):
    """small stars in thread, the near ones joined into signs"""
    used = np.zeros(len(P))
    for i in range(len(P)):
        e = np.hypot(*(P - P[i]).T)
        for j in np.argsort(e)[1:3]:
            if used[i] < 2 and used[j] < 2 and e[j] < .019: d.line([at(*P[i]), at(*P[j])], 170, int(.0009 * px)); used[i] += 1; used[j] += 1
    for i, q in enumerate(P):
        R = (.0034, .0026, .0042)[i % 3]
        for a in range(4): C, S_ = np.cos(a * np.pi / 4), np.sin(a * np.pi / 4); L = R if a % 2 == 0 else R * .5; d.line([at(q[0] - C * L, q[1] - S_ * L), at(q[0] + C * L, q[1] + S_ * L)], 255, int(.0011 * px))
    for a in np.arange(24) * np.pi / 12: d.line([at(HUB[0] + .0108 * np.cos(a) * .9, HUB[1] + .0108 * np.sin(a)), at(HUB[0] + .0132 * np.cos(a) * .90, HUB[1] + .0132 * np.sin(a))], 220, int(.0008 * px))
m = picture(sky, -.075, .035, -.130, -.005); line = np.sqrt(np.clip(1 - ((c.rim - .0042) / .0008) ** 2, 0, 1)) * (c.rim < .0055); m = np.maximum(m, line); c.h += m * .0004; tw = .8 + .3 * np.sin((c.x + c.t) / .0011 * 6.28); mix(m, np.array(GOLD, np.float32) / 255 * tw[:, None], .42, .75)
for n in ("L_orbit1", "L_orbit2", "L_ray0", "L_ray1", "L_ray2", "L_ray3"): d, _, _ = near_line(z[n][0], None, .006); q = np.exp(-(d / .0018) ** 2); c.col *= (1 - .45 * q)[:, None]; c.h -= q * .0002           # the leather pulled in under the thread
lay()
u, v = uv2(B[0]); ring = np.maximum(np.exp(-((v - .80) / .014) ** 2), np.exp(-((v - .64) / .014) ** 2)); dim = np.hypot((u * 14 + .5 * (np.floor(v * 10) % 2)) % 1 - .5, (v * 10) % 1 - .5); dim = st(.36 - dim, 0, .2) * 0
p_metal(B[6], BR, 21, .30, .8); p_metal(B[0], BR, 1, .32, 1, -ring * .0005, .8 * ring); p_thread(B[1], BR, 2, 11, metal=.8, rough=.42); p_gem(B[2], [(14, 30, 96), (30, 66, 170), (70, 126, 224), (150, 196, 250)], 3, .35); p_leather(B[3], NIGHT, 4); p_leather(B[4], [(16, 18, 40), (28, 33, 68), (44, 52, 96), (74, 86, 130)], 5)
p_leather(B[5], NIGHT, 6)
save({"A_": "set", "B0": "rim", "B1": "rim", "B2": "ice", "B3": "hide", "B4": "hide", "B5": "hide", "B6": "rim"})
