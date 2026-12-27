"""Paints the Lapis Stargazer: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
from PIL import Image, ImageDraw
w = sys.argv[1]; A, E, p, OUT = start(ME, w); LIGHT = (.18, .50, 1.50); BASE = (.34, .60, 1.0); kind = places.of(w)
LAPIS = [(10, 16, 48), (20, 32, 86), (34, 54, 126), (64, 90, 164)]; NIGHT = [(14, 14, 30), (26, 28, 54), (42, 46, 80), (66, 72, 110)]; PALE = [(104, 110, 126), (150, 156, 170), (188, 192, 202), (216, 218, 224)]; BR = [(84, 58, 24), (150, 110, 48), (202, 160, 82), (238, 208, 136)]


def sky(r, seed, cols, stars=46, tall=1.0, power=1.0, border=((196, 156, 80), .035, .055), pitch=4.4):
    """woven cloth with a sky on it: stars in brass thread joined into signs, the bright ones alight; tall = how many times taller than wide the cloth is"""
    cloth(A, r, cols, seed, pitch, dirt=.2, fold=.06, border=(border, (border[0], .068, .076))); h, w_, yy, xx, u, v = size(r); rng = np.random.default_rng(seed); th = Image.new("L", (w_, h)); g = Image.new("L", (w_, h)); D, G = ImageDraw.Draw(th), ImageDraw.Draw(g); P = []
    while len(P) < stars:
        q = np.array([rng.uniform(.04, .96) * w_, rng.uniform(.03, .88) * h])
        if all(np.hypot(*(q - o)) > .55 * np.sqrt(w_ * h / stars) for o in P): P.append(q)
    P = np.array(P); used = np.zeros(len(P), int)
    for i in range(len(P)):                                         # each star to its nearest, at most three lines a star
        d = np.hypot(*(P - P[i]).T); 
        for j in np.argsort(d)[1:3]:
            if used[i] < 3 and used[j] < 3 and d[j] < 1.5 * np.sqrt(w_ * h / stars): D.line([tuple(P[i]), tuple(P[j])], 150, max(int(h / 420), 2)); used[i] += 1; used[j] += 1
    for i, q in enumerate(P):
        R = h / 190 * rng.choice([.8, 1.0, 1.6], p=[.5, .35, .15])
        for a in range(4): c, s = np.cos(a * np.pi / 4), np.sin(a * np.pi / 4); L = R * (3.4 if a % 2 == 0 else 1.7); D.line([(q[0] - c * L, q[1] - s * L), (q[0] + c * L, q[1] + s * L)], 235, max(int(R * .55), 2))
        G.ellipse([q[0] - R * .95, q[1] - R * .95, q[0] + R * .95, q[1] + R * .95], 255)
    for _ in range(stars * 5): x, y = rng.uniform(0, w_), rng.uniform(0, h); s = rng.uniform(.6, 1.6) * h / 900; D.ellipse([x - s, y - s, x + s, y + s], 170)
    m = np.asarray(th, np.float32) / 255; l = np.asarray(g, np.float32) / 255; return m, l


def lay(r, m, l, power):
    """thread over the cloth, light in the stars"""
    ys, xs = box(r); sh = m.shape; k = m[..., None]
    A.base[ys, xs] = (A.base[ys, xs] * (1 - k) + np.array([.80, .62, .32]) * k) * (1 - l[..., None]) + np.array(BASE) * l[..., None]; A.height[ys, xs] = A.height[ys, xs] + 1.2 * m; A.rough[ys, xs] = A.rough[ys, xs] * (1 - .55 * m); A.metal[ys, xs] = np.maximum(A.metal[ys, xs], .8 * m * (1 - l)); emit(r, E, np.array(LIGHT) * power * l[..., None])


def night(r, seed, cols=LAPIS, stars=46, power=1.6): m, l = sky(r, seed, cols, stars); lay(r, m, l, power)


def frame(r, big=False):
    """the cloth's gold hem and side edges (the solid robe has them as tubes); big: three eight-pointed stars down the front panel, which lies on its side, its top to the left"""
    ys, xs = box(r); h, w_ = ys.stop - ys.start, xs.stop - xs.start; v, u = np.mgrid[0:h, 0:w_]; v, u = (v + .5) / h, (u + .5) / w_; v, u = (1 - u, v) if big else (v, u); band = lambda t, a, b: np.clip(np.minimum(t - a, b - t) * max(h, w_) / 2 + .5, 0, 1)
    m = np.maximum.reduce([band(v, 0, .045), band(v, .062, .072), band(u, 0, .05), band(u, .95, 1)]); l = np.zeros_like(m)
    for c, R in ((.62, .040), (.40, .050), (.20, .062)) if big else ():      # metres, on a panel of about .13 x .65
        x, y = (u - .5) * .13, (v - c) * .65; g = np.arctan2(y, x); d = np.hypot(x, y); a4, a8 = (np.abs((g / (np.pi / 2) + o + .5) % 1 - .5) * np.pi / 2 for o in (0, .5)); e = np.maximum(R * .16 / (np.sin(a4) + .16 * np.cos(a4)), R * .55 * .22 / (np.sin(a8) + .22 * np.cos(a8))); m = np.maximum(m, np.clip((e - d) * 900, 0, 1)); l = np.maximum(l, np.clip((e * .45 - d) * 900, 0, 1))
    lay(r, m, l, 1.5)


if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, NIGHT, 10 + 9 * i, 4.4, dirt=.25)
    night(p.M1, 20, LAPIS, 60); night(p.M2, 30, NIGHT, 30); frame(p.M1); rim(A, p.S1, BR, .30); metal(A, p.S2, 40, .06, .06, LAPIS, BR, .5, .3, (), .22); night(p.S3, 62, NIGHT, 24); frame(p.S3, True); cloth(A, p.S4, PALE, 70, 4.4, dirt=.3, border=[((52, 74, 140), .05, .09), ((52, 74, 140), .11, .12)]); glow(A, p.S5, E, LIGHT, 1.5, BASE, True)
elif kind is places.HEAD: night(p.M1, 120, LAPIS, 44); night(p.M2, 130, NIGHT, 26, 1.0); rim(A, p.S1, BR, .30); metal(A, p.S2, 140, .06, .06, LAPIS, BR, .5, .3, (), .22); dark(A, p.S3); cloth(A, p.S4, PALE, 150, 4.4); glow(A, p.S5, E, LIGHT, 1.7, BASE, True)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, NIGHT, 210 + i, 4.4, dirt=.3) if w != "feet" else hide(A, r, 220 + i, [(20, 22, 38), (36, 40, 62), (56, 62, 90), (84, 92, 122)])
    night(p.M1, 230, LAPIS, 24); night(p.M2, 240, NIGHT, 16); rim(A, p.S1, BR, .30); metal(A, p.S2, 250, .06, .06, LAPIS, BR, .5, .3, (), .22); hide(A, p.S3, 262, stitch=True); cloth(A, p.S4, PALE, 270, 4.4); glow(A, p.S5, E, LIGHT, 1.5, BASE, True)
else: metal(A, p.M1, 320, .16, .16, [(150, 156, 170), (190, 196, 208), (220, 224, 232), (242, 244, 248)], LAPIS, .4, .3, (), .22); metal(A, p.M2, 330, .08, .08, LAPIS, BR, .5, .3, (), .22); rim(A, p.S1, BR, .30); wood_(A, p.S2, ((16, 18, 34), (28, 32, 56), (44, 50, 82), (66, 74, 112))); hide(A, p.S3, 350, [(30, 34, 58), (50, 56, 88), (74, 82, 118), (102, 110, 146)]); metal(A, p.S4, 340, .06, .06, [(120, 70, 40), (170, 110, 66), (206, 150, 98), (232, 190, 144)], PATINA, .4, .4, (), .35); glow(A, p.S5, E, LIGHT, 1.8, BASE, True)
finish(A, E, OUT, "lapis " + w)
