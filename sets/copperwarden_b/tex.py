"""Paints the Copper Warden's boots and gloves: tex.py feet|hands -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w)
DARK = [(34, 23, 17), (58, 39, 28), (82, 57, 41), (112, 82, 60)]; BOOT = [(46, 29, 20), (78, 50, 34), (108, 72, 49), (146, 104, 74)]; COPPER = [(72, 32, 18), (136, 66, 38), (190, 104, 64), (232, 158, 112)]
if w == "chest":                                                      # the smith's jerkin, apron and work shirt
    WOOL = [(66, 78, 92), (92, 108, 124), (118, 136, 152), (146, 164, 178)]; PALE = [(142, 134, 118), (182, 174, 156), (208, 201, 184), (228, 222, 208)]; HIDE_ = [(48, 31, 22), (80, 53, 37), (110, 75, 52), (144, 104, 74)]; APRON = [(66, 46, 32), (102, 73, 51), (134, 99, 71), (166, 128, 96)]
    cloth(A, p.TORSO, WOOL, 461, 6.0, .10); [cloth(A, r, PALE, 462 + i, 6.0, .10) for i, r in enumerate((p.SLEEVE_L, p.SLEEVE_R))]; hide(A, p.M1, 464, HIDE_)
    hide(A, p.M2, 465, APRON); c, ht, ro = leather(p.M2, APRON, 465, .8); h, W, yy, xx, u, v = size(p.M2)               # the hanging apron: heavy split leather, u across it, v = 1 at the belt
    wave = np.sin(u * TAU_ * 2.1 + 1.3 * np.sin(v * 5) + .5 * noise(h, W, 90, 60, 466)) * smooth(v, .95, .30); soft_ = noise(h, W, 70, 46, 467); c = c * (1 + .13 * wave + .07 * soft_)[..., None]      # soft folds, wider towards the hem
    pull = np.sin((v * 9 + (u - .5) ** 2 * 7) * np.pi + .8 * noise(h, W, 40, 60, 468)) * smooth(v, .72, .98) * .5; c = c * (1 + .10 * pull)[..., None]
    worn = np.exp(-((u - .5) / .30) ** 2 - ((v - .30) / .17) ** 2) * np.clip(.7 + .4 * noise(h, W, 18, 18, 469), 0, 1); c = c * (1 - .28 * worn)[..., None] + np.array([.62, .50, .39]) * (.28 * worn)[..., None]           # rubbed pale at the knees
    soot = smooth(noise(h, W, 34, 30, 470) + 1.2 * smooth(v, .16, .0), .9, 2.0); c = c * (1 - .42 * soot)[..., None]; rng = np.random.default_rng(471); burn = np.zeros((h, W))
    for _ in range(38): cy, cx, r_ = rng.uniform(.03, .80) * h, rng.uniform(.08, .92) * W, rng.uniform(2.5, 7.5); burn = np.maximum(burn, np.exp(-(((v * h - cy) ** 2 + (u * W - cx) ** 2) / r_ ** 2) ** 1.4))              # where sparks fell
    c = c * (1 - .72 * burn)[..., None]; ht = ht + 1.6 * wave + 1.0 * pull - 1.5 * burn; X_, Y_ = u * W, v * h; d = np.minimum(np.minimum(X_, W - X_), Y_); side = np.minimum(X_, W - X_) < Y_; along = np.where(side, Y_, X_)
    b = smooth(np.abs(d - 17), 17, 14); c = c * (1 - .30 * b)[..., None]; ht = ht + 1.2 * b                                 # a doubled edge, two rows of stitches
    for at in (7, 29): c, ht = seam(c, ht, d - at, along=along, pitch=15, width=2.0)
    me = np.zeros((h, W)); pt = [(17, y) for y in np.arange(30, h - 20, 118)] + [(W - 17, y) for y in np.arange(30, h - 20, 118)] + [(x, 17) for x in np.linspace(17, W - 17, 6)[1:-1]]
    for x, y in pt: q = np.hypot(X_ - x, Y_ - y); m = smooth(q, 10.5, 9.0); c = c * (1 - .45 * np.exp(-((q - 11) / 3.0) ** 2))[..., None]; c = c * (1 - m)[..., None] + (np.array([.76, .42, .26]) * (.70 + .30 * np.sqrt(np.clip(1 - (q / 10.5) ** 2, 0, 1)))[..., None]) * m[..., None]; ht = ht * (1 - m) + 7.0 * np.sqrt(np.clip(1 - (q / 10.5) ** 2, 0, 1)) * m; me = np.maximum(me, m)
    A.set(p.M2, np.clip(c, 0, 1), ht, np.clip(ro + .12 * soot - .28 * me, .2, .95), .95 * me)
    metal(A, p.S1, 440, .1, .1, COPPER, green=.35, dents=.5, rough=.34); cloth(A, p.S2, [(26, 34, 62), (40, 52, 88), (56, 72, 112), (82, 100, 140)], 472, 6.0, .1, border=(((186, 108, 68), .04, .06), ((206, 190, 158), .08, .09))); hide(A, p.S3, 473, [(30, 20, 14), (50, 34, 24), (74, 51, 36), (102, 74, 54)])
    metal(A, p.S4, 474, .1, .1, [(38, 38, 40), (72, 72, 74), (112, 112, 112), (158, 158, 156)], [(52, 34, 24), (84, 54, 34), (112, 72, 44), (136, 92, 58)], .45, .5); h, W, yy, xx, u, v = size(p.S5); n = noise(h, W, 60, 1.6, 43) + .5 * noise(h, W, 90, 5, 44); A.set(p.S5, ramp(np.clip(.52 + .13 * n, 0, 1), [(92, 62, 36), (134, 94, 58), (168, 126, 82), (198, 160, 112)]), .7 * n, .6)
    finish(A, E, OUT, "copperwarden chest"); sys.exit()
for i, r in enumerate((p.L_A, p.L_B)): hide(A, r, 410 + i, DARK if w == "feet" else [(50, 41, 33), (84, 70, 57), (114, 97, 80), (148, 129, 108)])
if w == "hands": hide(A, p.L_B, 411, [(36, 24, 17), (60, 41, 29), (84, 59, 42), (110, 80, 58)])
hide(A, p.L_SOLE, 412, [(34, 24, 17), (56, 40, 28), (78, 57, 40), (100, 76, 54)]); hide(A, p.M1, 420, BOOT); cloth(A, p.M2, [(88, 92, 92), (122, 128, 128), (150, 156, 154), (178, 182, 176)], 430, 5.0, .30, .05)
metal(A, p.S1, 440, .1, .1, COPPER, green=.35, dents=.5, rough=.34); cloth(A, p.S2, [(26, 34, 62), (40, 52, 88), (56, 72, 112), (82, 100, 140)], 450, 5.0, .2, border=[((186, 108, 68), .15, .19), ((206, 190, 158), .23, .245)])
x0, y0, x1, y1 = p.S3; TW, ST = (x0, y0, x0 + .17, y1), (x0 + .19, y0, x1, y1)
c, n = streaks(TW, [(84, 62, 42), (122, 94, 66), (156, 126, 92), (184, 158, 122)], 41, 1.2, 6, .24); yy = size(TW)[2]; A.set(TW, c, .3 * n + .5 * np.sin(yy * .9 + n), .88)
c, n = streaks(ST, [(128, 88, 36), (174, 128, 56), (206, 164, 84), (226, 194, 122)], 42, 1.4, 12, .26); A.set(ST, c, .5 * n, .66)
h, W, yy, xx, u, v = size(p.S4); c, n = streaks(p.S4, [(40, 27, 18), (70, 48, 32), (100, 70, 47), (130, 96, 66)], 43, 1.6, 30, .26); g = np.exp(-((v * 4 % 1 - .5) / .08) ** 2); A.set(p.S4, c * (1 - .35 * g)[..., None], .7 * n - 1.2 * g, .74)
hide(A, p.S5, 460, [(44, 27, 18), (74, 46, 30), (104, 68, 45), (138, 96, 66)])
finish(A, E, OUT, "copperwarden " + w)
