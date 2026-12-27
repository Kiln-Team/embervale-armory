"""Paints the Glacierheart Warden: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
from PIL import Image, ImageDraw, ImageFilter
w = sys.argv[1]; A, E, p, OUT = start(ME, w); LIGHT = (.10, .62, 1.55); BASE = (.55, .86, 1.0); kind = places.of(w)
STEEL = [(44, 50, 58), (78, 88, 98), (118, 130, 142), (170, 182, 194)]; FROST = [(120, 146, 166), (168, 192, 208), (208, 224, 234), (238, 246, 250)]; SILVER = [(88, 94, 102), (140, 148, 158), (190, 198, 206), (232, 238, 242)]; WOOL = [(20, 32, 48), (34, 54, 78), (54, 80, 108), (84, 112, 140)]; HIDE = [(28, 26, 28), (50, 46, 48), (76, 70, 70), (106, 98, 96)]
def steel(r, s, wd, tl, d=.8): metal(A, r, s, wd, tl, STEEL, FROST, .34, d * .55, rough=.40)
def ices(r, s, pw=.8): ice(A, r, E, s, power=pw)
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, WOOL, 10 + 9 * i, 4.8)
    steel(p.M1, 20, .44, .44); ices(p.M2, 30); rim(A, p.S1, SILVER, .30); cloth(A, p.S2, WOOL, 40, 4.8, border=[((196, 210, 222), .10, .14), ((196, 210, 222), .17, .18)]); hide(A, p.S3, 62, HIDE, stitch=True); pelt(A, p.S4, 70); glow(A, p.S5, E, LIGHT, 1.6, BASE, True)
elif kind is places.HEAD: steel(p.M1, 120, .50, .32); ices(p.M2, 130); rim(A, p.S1, SILVER, .30); steel(p.S2, 140, .1, .1, .5); dark(A, p.S3); pelt(A, p.S4, 150); glow(A, p.S5, E, LIGHT, 1.8, BASE, True)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, WOOL, 210 + i, 4.8) if w == "legs" and i < 2 else hide(A, r, 220 + i, HIDE)
    steel(p.M1, 230, .26, .26); ices(p.M2, 240); rim(A, p.S1, SILVER, .30); steel(p.S2, 250, .10, .10, .5); hide(A, p.S3, 262, HIDE, stitch=True); pelt(A, p.S4, 270); glow(A, p.S5, E, LIGHT, 1.6, BASE, True)
elif w == "shield":
    # the slab: clear in its middle, and something lies in it: a fish-lizard's bones, coiled, one eye still alight
    h, W, yy, xx, u, v = size(p.M1); ice(A, p.M1, E, 320, power=0, deep=.30, frost=.35); im = Image.new("L", (W, h), 0); D = ImageDraw.Draw(im); t = np.linspace(0, 1, 90); ang = 1.9 + 4.9 * t; R = .37 - .23 * t; cx, cy = .50 + .92 * R * np.cos(ang), .50 + .74 * R * np.sin(ang)
    for i in range(89): r_ = W * (.016 * (1 - t[i]) + .004); D.line([(cx[i] * W, cy[i] * h), (cx[i + 1] * W, cy[i + 1] * h)], 235, int(r_)); 
    for i in range(3, 80, 3):
        tx, ty = cx[i + 1] - cx[i - 1], (cy[i + 1] - cy[i - 1]); L = np.hypot(tx, ty); nx, ny = -ty / L, tx / L; ln = .085 * np.sin(np.pi * min(t[i] * 1.15 + .10, 1)) ** .7
        for sg in (1, -1): q = np.linspace(0, 1, 9); D.line([((cx[i] + sg * nx * ln * x + tx / L * .035 * x * x) * W, (cy[i] + sg * ny * ln * x * .8 + ty / L * .035 * x * x) * h) for x in q], 200, max(int(W * .0075), 2))
    hx, hy = cx[0], cy[0]; tx, ty = cx[0] - cx[3], cy[0] - cy[3]; L = np.hypot(tx, ty); tx, ty = tx / L, ty / L; nx, ny = -ty, tx; pt = lambda a, b: ((hx + tx * a + nx * b) * W, (hy + (ty * a + ny * b) * .8) * h)
    D.polygon([pt(-.02, -.045), pt(.05, -.052), pt(.17, -.020), pt(.19, -.004), pt(.06, .004), pt(-.02, .02)], 245); D.polygon([pt(-.01, .022), pt(.05, .020), pt(.165, .026), pt(.15, .042), pt(.03, .046)], 235); [D.polygon([pt(.07 + .022 * i, -.002), pt(.082 + .022 * i, -.001), pt(.076 + .022 * i, .017)], 235) for i in range(5)]
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(W / 260)), np.float32) / 255; hl = np.asarray(im.filter(ImageFilter.GaussianBlur(W / 28)), np.float32) / 255; ys, xs = box(p.M1); clear = np.clip(1 - .55 * smooth(noise(h, W, 50, 50, 5), .2, 1.4), .2, 1); k = (m * .82 * clear)[..., None]; A.base[ys, xs] = A.base[ys, xs] * (1 - .30 * hl[..., None]) * (1 - k) + np.array([.030, .060, .095]) * k
    ex, ey = pt(.045, -.026); d2 = ((xx - ex) ** 2 + (yy - ey) ** 2) / W ** 2; eye = np.exp(-d2 / .009 ** 2); hal = np.exp(-d2 / .06 ** 2); A.base[ys, xs] = A.base[ys, xs] * (1 - eye[..., None]) + np.array([.8, .97, 1]) * eye[..., None]; mid = np.exp(-(((u - .5) / .42) ** 2 + ((v - .5) / .42) ** 2))
    emit(p.M1, E, np.array(LIGHT) * (2.2 * eye + .28 * hal + .15 * mid * (1 - .85 * m) * np.clip(.7 + .4 * noise(h, W, 40, 40, 6), .1, 1.5))[..., None])
    steel(p.M2, 330, .3, .3); rim(A, p.S1, SILVER, .30); ices(p.S2, 340); hide(A, p.S3, 350, HIDE); wood_(A, p.S4, ((34, 34, 38), (58, 58, 64), (84, 84, 92), (112, 114, 122))); glow(A, p.S5, E, LIGHT, 1.8, BASE, True)
else: steel(p.M1, 420, .10, .10, .6); ices(p.M2, 430); rim(A, p.S1, SILVER, .30); steel(p.S2, 440, .06, .10, .5); hide(A, p.S3, 450, HIDE); pelt(A, p.S4, 460); glow(A, p.S5, E, LIGHT, 2.0, BASE, True)
finish(A, E, OUT, "glacierheart " + w)
