"""Paints the Stormcrown Warden: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); kind = places.of(w)
SLATE = [(26, 32, 44), (44, 54, 72), (70, 84, 108), (112, 130, 158)]; BRONZE = [(66, 42, 22), (118, 78, 40), (168, 118, 64), (224, 176, 112)]; NAVY = [(16, 22, 40), (28, 38, 66), (48, 62, 100), (84, 104, 150)]; HIDE = [(34, 30, 34), (54, 48, 52), (80, 72, 76), (116, 106, 108)]; BOLT = (.42, .95, 2.6)
def slate(r, s): metal(A, r, s, .3, .2, SLATE, [(40, 46, 58), (60, 70, 86), (90, 102, 122), (130, 142, 162)], .3, .3, (), .34)
def bronze(r, s): metal(A, r, s, .3, .3, BRONZE, [(48, 74, 66), (76, 112, 98), (112, 148, 130), (150, 182, 162)], .3, .25, (), .28)
def quill(r, s):
    """slate feathers: a pale shaft, barbs, a band of storm blue near the tip and a light edge"""
    h, W, yy, xx, u, v = size(r); v = 1 - v; t = np.abs(u - .5) * 2; b = np.sin((v * 26 + t * 5) * 6.283) * .5 + .5; n = noise(h, W, 24, 24, s); c = ramp(np.clip(.34 + .20 * v + .10 * b + .08 * n, 0, 1), SLATE); k = np.exp(-((1 - v - .16) / .055) ** 2)[..., None]; c = c * (1 - .75 * k) + np.array([.22, .46, .78]) * .75 * k; e = np.exp(-((1 - v) / .05) ** 2)[..., None]; c = c * (1 - .6 * e) + np.array([.80, .88, .96]) * .6 * e; q = np.exp(-(t / .07) ** 2)[..., None]; c = c * (1 - .7 * q) + np.array([.72, .74, .76]) * .7 * q; A.set(r, c, .8 * b + 1.4 * q[..., 0], .48 + .06 * n, .08)
def cloud(r, s): h, W, yy, xx, u, v = size(r); a, b = noise(h, W, 26, 26, s), noise(h, W, 7, 7, s + 1); q = np.clip(.60 + .30 * np.cos((u - .28) * 6.283) + .10 * a + .06 * b, 0, 1); A.set(r, ramp(q, [(62, 72, 94), (112, 126, 152), (176, 190, 210), (234, 240, 248)]), .8 * a + .4 * b, .78, 0); emit(r, E, np.array((.10, .22, .60)) * (np.clip(.35 - q, 0, 1) * .8)[..., None])
def bolt(r): glow(A, r, E, BOLT, 1.8, (.60, .84, 1.0), True)
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, NAVY, 10 + 9 * i, 5.0, dirt=.12)
    slate(p.M1, 20); bronze(p.M2, 30); rim(A, p.S1); quill(p.S2, 40); cloth(A, p.S3, NAVY, 50, 5.0, dirt=.12, border=[((214, 168, 104), .026, .044), ((120, 170, 226), .060, .068)]); cloud(p.S4, 60); bolt(p.S5)
elif kind is places.HEAD: slate(p.M1, 120); bronze(p.M2, 130); rim(A, p.S1); quill(p.S2, 140); dark(A, p.S3); cloud(p.S4, 150); bolt(p.S5)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): hide(A, r, 210 + i, HIDE) if w != "legs" else cloth(A, r, NAVY, 210 + i, 5.0, dirt=.2)
    slate(p.M1, 220); bronze(p.M2, 230); rim(A, p.S1); quill(p.S2, 240); hide(A, p.S3, 250, HIDE); cloud(p.S4, 260); bolt(p.S5)
else: slate(p.M1, 320); bronze(p.M2, 330); rim(A, p.S1); quill(p.S2, 340); hide(A, p.S3, 350, HIDE); cloud(p.S4, 360); bolt(p.S5)
finish(A, E, OUT, "stormcrown " + w)
