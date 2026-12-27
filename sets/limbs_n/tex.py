"""python tex.py <set> <legs|feet>: paints what legs.py and feet.py lay down -> <set>_n/tex_src/<piece>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "legs_l"))
from paint_legs import *  # noqa
from PIL import Image, ImageDraw
name, w = sys.argv[1:3]; A, E, p, OUT = start(os.path.abspath(os.path.join(HERE, "..", name + "_n")), w); L = w == "legs"; os.makedirs(OUT, exist_ok=True)


def sky(r, seed, cols, light, n=40):
    """night cloth with small sewn stars, some lit"""
    cloth(A, r, cols, seed, 4.4, dirt=.1); ys, xs = box(r); h, W = ys.stop - ys.start, xs.stop - xs.start; k = 3; g = np.random.default_rng(seed); a, b = Image.new("L", (W * k, h * k)), Image.new("L", (W * k, h * k)); da, db = ImageDraw.Draw(a), ImageDraw.Draw(b)
    for i in range(n):
        x, y, q = g.uniform(8, W - 8) * k, g.uniform(8, h - 8) * k, g.uniform(3.0, 7.0) * k * (1.5 if i % 7 == 0 else 1); d = db if i % 3 == 0 else da
        if i % 2: d.ellipse([x - q * .22, y - q * .22, x + q * .22, y + q * .22], fill=255)
        else: d.polygon([(x + q * s * np.sin(t), y - q * s * np.cos(t)) for t, s in ((j * np.pi / 4, 1 if j % 2 == 0 else .22) for j in range(8))], fill=255)
    a, b = (np.asarray(z.resize((W, h), Image.LANCZOS), np.float32) / 255 for z in (a, b)); A.base[ys, xs] = A.base[ys, xs] * (1 - np.maximum(a, b))[..., None] + a[..., None] * np.array((.80, .62, .32)) + b[..., None] * np.array((.55, .76, 1.0)); A.height[ys, xs] += 1.0 * np.maximum(a, b); emit(r, E, b[..., None] * np.array(light))


if name == "dunewalker":
    LIGHT, BASE = (1.7, .72, .12), (1, .75, .35); SAND = [(122, 98, 66), (172, 142, 98), (208, 180, 132), (232, 210, 168)]; OCHRE = [(104, 54, 20), (158, 88, 34), (200, 126, 56), (228, 164, 92)]; TEAL = [(16, 40, 44), (28, 64, 68), (46, 92, 94), (80, 126, 122)]; TAN = [(58, 36, 22), (98, 64, 39), (136, 94, 60), (174, 128, 86)]; HAWK = [(92, 60, 34), (146, 100, 58), (194, 146, 92), (230, 194, 142)]
    if L:
        for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, SAND, 210 + i, 4.6, dirt=.1)
        worn(A, p.L_A, (226, 206, 168), (128, 88, 52), power=.8); cloth(A, p.M2, TEAL, 240, 4.4, dirt=.1); ys, xs = box(p.M2); h, W, yy, xx, u, v = size(p.M2); z = np.abs(np.mod(v * 16 + np.abs(u - .5) * 2.4, 1) - .5); k = smooth(z, .13, .06) * (np.abs(u - .5) < .36); A.base[ys, xs] = A.base[ys, xs] * (1 - k[..., None]) + np.array((232, 200, 142)) / 255 * k[..., None]; A.height[ys, xs] += .7 * k
    else: hide(A, p.L_A, 220, TAN); hide(A, p.L_B, 221, TAN); hide(A, p.L_SOLE, 222, [(44, 30, 20), (72, 50, 34), (98, 70, 48), (124, 92, 66)]); x0, y0, x1, y1 = p.M2; ym = (y0 + y1) / 2; plume(A, (x0, ym + .005, x1, y1), 241, HAWK, bars=5, barcol=(44, 28, 18)); cloth(A, (x0, y0, x1, ym - .005), SAND, 243, 4.4, border=[((158, 88, 34), .13, .18), ((46, 92, 94), .21, .245)])
    metal(A, p.M1, 230, .16, .18, dents=.7); rim(A, p.S1); cloth(A, p.S2, OCHRE, 250, 4.6); hide(A, p.S3, 262, TAN)
    c, n = streaks(p.S4, [(120, 92, 58), (166, 134, 90), (204, 176, 128), (228, 206, 164)] if L else [(46, 30, 20), (78, 53, 35), (108, 76, 50), (138, 102, 70)], 51, 2, 9, .22); A.set(p.S4, c, .5 * n, .84)
elif name == "sunlily":
    LIGHT, BASE = (1.6, .95, .26), (1, .88, .55); CREAM = [(136, 120, 94), (184, 168, 138), (216, 202, 174), (236, 226, 204)]; SAFF = [(104, 54, 14), (158, 92, 26), (198, 130, 46), (226, 168, 82)]; LEAFG = [(124, 82, 28), (186, 136, 54), (226, 182, 92), (248, 222, 150)]; GP = [(96, 60, 30), (128, 84, 40), (150, 108, 58), (170, 130, 80)]; SUEDE = [(92, 62, 36), (138, 98, 60), (176, 132, 88), (208, 168, 122)]; hemc = ((206, 160, 74), .06, .11), ((206, 160, 74), .15, .17), ((158, 92, 26), .19, .27)
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, CREAM, 210 + i, 4.4, dirt=.05) if L else hide(A, r, 220 + i, SUEDE if i < 2 else [(80, 54, 32), (116, 82, 52), (146, 108, 72), (172, 134, 94)])
    if L: worn(A, p.L_A, (240, 232, 212), (170, 134, 90), power=.45)
    metal(A, p.M1, 230, .12, .26, LEAFG, GP, .35, .35, (-.30, -.15, 0, .15, .30), .30); cloth(A, p.M2, CREAM, 240, 4.4, dirt=.1, border=hemc); rim(A, p.S1, LEAFG, .30); cloth(A, p.S2, SAFF, 250, 4.4); hide(A, p.S3, 262, SUEDE)
    if L: cloth(A, p.S4, SAFF, 270, 4.4, dirt=.1)
    else: c, n = streaks(p.S4, [(82, 54, 30), (122, 84, 50), (158, 114, 72), (188, 144, 98)], 52, 1.6, 20, .22); A.set(p.S4, c, .5 * n, .74)
elif name == "lapis":
    LIGHT, BASE = (.18, .50, 1.50), (.34, .60, 1.0); LAP = [(12, 20, 60), (24, 40, 106), (40, 66, 150), (74, 106, 184)]; NIGHT = [(20, 22, 48), (34, 38, 76), (52, 58, 104), (80, 88, 134)]; PALE = [(104, 110, 126), (150, 156, 170), (188, 192, 202), (216, 218, 224)]; BR = [(84, 58, 24), (150, 110, 48), (202, 160, 82), (238, 208, 136)]; NAVY = [(18, 21, 44), (32, 38, 74), (50, 60, 104), (80, 92, 138)]
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, NIGHT, 210 + i, 4.4, dirt=.05) if L else hide(A, r, 220 + i, NAVY)
    if L: worn(A, p.L_A, (112, 122, 168), (30, 30, 48), power=.5)
    sky(p.M1, 230, LAP, LIGHT, 60 if L else 34); cloth(A, p.M2, NIGHT, 240, 4.4); rim(A, p.S1, BR, .30); metal(A, p.S2, 250, .06, .06, LAP, BR, .5, .3, (), .22); hide(A, p.S3, 262, NAVY)
    if L: cloth(A, p.S4, PALE, 270, 4.4, dirt=.15)
    else: c, n = streaks(p.S4, [(70, 60, 62), (112, 98, 92), (150, 132, 118), (182, 164, 144)], 53, 1.6, 20, .22); A.set(p.S4, c, .5 * n, .76)
else:
    LIGHT, BASE = (.40, 1.25, .62), (.62, 1, .72); LACQ = [(8, 48, 40), (18, 104, 74), (46, 170, 108), (156, 232, 156)]; VIO = [(30, 26, 70), (54, 52, 120), (92, 100, 172), (150, 170, 214)]; HIDE = [(20, 32, 22), (36, 58, 40), (56, 84, 58), (86, 118, 84)]; CLOTH = [(46, 64, 30), (78, 104, 48), (112, 142, 70), (158, 184, 106)]
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, CLOTH, 210 + i, 5.0, dirt=.15) if L else hide(A, r, 220 + i, HIDE)
    if L: worn(A, p.L_A, (184, 198, 138), (70, 62, 34), power=.7); bamboo(A, p.S2, 251, nodes=2)
    else: cloth(A, p.S2, CLOTH, 250, 5.0, border=[((190, 160, 84), .12, .17)])
    metal(A, p.M1, 230, .16, .16, LACQ, VIO, .85, .35, (), .20); wing(A, p.M2, E, 240, power=.35); rim(A, p.S1); hide(A, p.S3, 262, HIDE); c, n = streaks(p.S4, [(70, 62, 34), (112, 100, 58), (152, 138, 86), (188, 174, 120)], 54, 2, 9, .22); A.set(p.S4, c, .5 * n, .84)
glow(A, p.S5, E, LIGHT, 1.5, BASE, True); finish(A, E, OUT, name + " " + w)
