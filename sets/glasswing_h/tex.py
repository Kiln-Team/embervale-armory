"""Paints the Glasswing Skirmisher: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); kind = places.of(w)
BRASS = [(104, 72, 28), (160, 116, 46), (208, 162, 76), (244, 212, 136)]; DEEP = [(10, 28, 34), (16, 50, 54), (30, 84, 84), (92, 160, 150)]; LACQ = [(8, 48, 40), (18, 104, 74), (46, 170, 108), (156, 232, 156)]; VIO = [(30, 26, 70), (54, 52, 120), (92, 100, 172), (150, 170, 214)]; HIDE = [(34, 26, 20), (60, 46, 34), (90, 70, 52), (122, 98, 74)]; CLOTH = [(40, 62, 26), (74, 106, 42), (114, 150, 66), (168, 200, 110)]; GREEN = (.40, 1.25, .62)
def lacquer(r, s): metal(A, r, s, .30, .30, LACQ, VIO, .85, .45, (), .20)
def eye(r, s):
    """a fly's eye: hundreds of small facets, green to violet as the light runs over them"""
    h, W, yy, xx, u, v = size(r); n = 34; b = v * n * .866 * h / W * 1.0; j = np.floor(b); a = u * n + .5 * (j % 2); d = np.hypot((a % 1) - .5, (b % 1) - .5) * 2; f = 1 - smooth(d, .72, 1.05); t = np.clip(.5 + .42 * np.sin(v * 5.2 + u * 2.4) + .10 * noise(h, W, 40, 40, s), 0, 1); c = ramp(t, [(34, 18, 78), (16, 70, 104), (24, 140, 92), (176, 210, 70)]) * (.30 + .70 * f)[..., None]; hi = np.exp(-(((u - .36) / .13) ** 2 + ((v - .70) / .13) ** 2))[..., None]; c = c * .72 * (1 - .28 * hi) + .20 * hi; A.set(r, c, 1.8 * f, .14, .2); emit(r, E, c * (.62 * f * (.55 + .45 * smooth(v, .1, .8)))[..., None])
def reed(r, s): bamboo(A, r, s, nodes=2)
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, CLOTH, 10 + 9 * i, 5.2, dirt=.25, fold=.07 if i == 0 else 0)
    hem(A, p.TORSO, E, "cells", (226, 194, 108), (70, 190, 140), GREEN, False, 4, 14, .40, .7)
    lacquer(p.M1, 20); eye(p.M2, 30); rim(A, p.S1); wing(A, p.S2, E, 40, light=(.30, 1.15, .72), power=.62); hide(A, p.S3, 50, HIDE, stitch=True); reed(p.S4, 60); glow(A, p.S5, E, GREEN, 1.4, (.86, 1.0, .82), True)
elif kind is places.HEAD: lacquer(p.M1, 120); eye(p.M2, 130); metal(A, p.S1, 135, .25, .12, BRASS, [(40, 34, 18), (70, 58, 28), (104, 84, 40), (140, 112, 56)], .5, .3, (), .30); wing(A, p.S2, E, 140, power=.6); dark(A, p.S3); metal(A, p.S4, 150, .4, .3, DEEP, VIO, .8, .3, (), .28); glow(A, p.S5, E, GREEN, 1.8, (.86, 1.0, .82), True)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): hide(A, r, 210 + i, HIDE) if w != "legs" else cloth(A, r, CLOTH, 210 + i, 5.2, dirt=.3)
    lacquer(p.M1, 220); eye(p.M2, 230); rim(A, p.S1); wing(A, p.S2, E, 240, power=.6); hide(A, p.S3, 250, HIDE, stitch=True); reed(p.S4, 260); glow(A, p.S5, E, GREEN, 1.4, (.86, 1.0, .82), True)
else: lacquer(p.M1, 320); eye(p.M2, 330); rim(A, p.S1); wing(A, p.S2, E, 340, light=(.30, 1.15, .72), power=.75); hide(A, p.S3, 350, HIDE, stitch=True); bamboo(A, p.S4, 360, nodes=1); glow(A, p.S5, E, GREEN, 1.6, (.86, 1.0, .82), True)
finish(A, E, OUT, "glasswing " + w)
