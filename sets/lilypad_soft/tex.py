"""Paints the Lilypad Warden: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); kind = places.of(w); LIGHT = (1.45, 1.05, .25); BASE = (1.0, .92, .50)
INDIGO = [(26, 42, 78), (44, 68, 116), (72, 102, 152), (120, 148, 184)]; LINEN = [(120, 104, 76), (164, 146, 110), (200, 184, 146), (228, 216, 184)]; ROSE = [(150, 70, 104), (208, 118, 148), (238, 176, 192), (252, 226, 228)]; HIDE = [(52, 36, 24), (86, 62, 42), (122, 90, 60), (156, 122, 86)]; BR = [(80, 56, 26), (138, 102, 48), (190, 150, 80), (226, 194, 124)]; REED = ((112, 96, 48), (158, 140, 74), (198, 180, 108), (224, 210, 148)); LEAF = [(28, 58, 26), (52, 98, 42), (88, 140, 62), (146, 188, 98)]
def pad(r, s):
    """a lily pad: u round it, v = 1 at the middle: pale veins that fork outwards, a reddish rim, drops of water"""
    h, W, yy, xx, u, v = size(r); big, mid = noise(h, W, 60, 50, s), noise(h, W, 14, 14, s + 1); d = np.abs((u * 14 + .10 * mid) % 1 - .5) * 2; vein = np.exp(-((1 - d) / .05) ** 2); fork = np.exp(-((np.abs((u * 28 + .16 * mid) % 1 - .5) * 2 - 1) / .07) ** 2) * smooth(v, .55, .30); t = np.clip(.42 + .16 * big + .10 * mid + .12 * v, 0, 1); c = ramp(t, LEAF); k = np.clip(vein + .6 * fork, 0, 1)[..., None]; c = c * (1 - .55 * k) + np.array([.72, .80, .46]) * .55 * k; e = (smooth(v + .02 * big, .10, .0) * .7)[..., None]; c = c * (1 - e) + np.array([.42, .20, .16]) * e; A.set(r, c, 1.4 * k[..., 0] + .5 * mid, .34 + .05 * mid)
def frogskin(r, s): h, W, yy, xx, u, v = size(r); b = noise(h, W, 26, 22, s); c = ramp(np.clip(.60 + .16 * noise(h, W, 60, 60, s + 1), 0, 1), [(46, 92, 34), (88, 146, 50), (140, 192, 76), (196, 226, 126)]); k = smooth(b, .8, 1.2)[..., None] * .5; A.set(r, c * (1 - k) + np.array([.14, .30, .12]) * k, .5 * b, .32)
def petals(r, s): h, W, yy, xx, u, v = size(r); f = noise(h, W, 60, 1.6, s); c = ramp(np.clip(1.02 - .75 * smooth(v, .15, 1.0) + .05 * f, 0, 1), ROSE); A.set(r, c, .35 * f, .52)
B_ = [((226, 220, 200), .040, .052), ((226, 220, 200), .070, .076)]
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, LINEN, 10 + 9 * i, 6.0, dirt=.2)
    cloth(A, p.M1, INDIGO, 20, 6.0, dirt=.25, fold=.08, border=B_); pelt(A, p.M2, 30, REED); rim(A, p.S1, [(70, 84, 92), (120, 136, 142), (170, 184, 184), (218, 226, 220)]); cloth(A, p.S2, ROSE, 40, 5.0, dirt=.1); cloth(A, p.S3, [(18, 26, 48), (28, 40, 68), (42, 58, 92), (70, 88, 124)], 50, 5.0, dirt=.2); straw(A, p.S4, seed=60, cols=((90, 74, 36), (146, 122, 66), (188, 162, 98), (216, 194, 134), (234, 218, 164))); glow(A, p.S5, E, LIGHT, 1.5, BASE, True)
elif kind is places.HEAD: pad(p.M1, 120); pelt(A, p.M2, 130, REED); rim(A, p.S1, BR); petals(p.S2, 140); hide(A, p.S3, 160, [(26, 24, 26), (44, 40, 40), (64, 58, 54), (88, 80, 72)]); frogskin(p.S4, 150); glow(A, p.S5, E, LIGHT, 1.3, BASE, True)
else:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)):
        if w == "feet": hide(A, r, 210 + i, HIDE)
        else: cloth(A, r, LINEN, 215 + i, 6.0, dirt=.35) if w == "legs" else hide(A, r, 215 + i, HIDE)
    cloth(A, p.M1, INDIGO if w != "hands" else LINEN, 230, 6.0, dirt=.3, border=B_ if w != "hands" else None); straw(A, p.M2, seed=240, cols=((90, 74, 36), (146, 122, 66), (188, 162, 98), (216, 194, 134), (234, 218, 164))); rim(A, p.S1, BR); petals(p.S2, 250) if w != "legs" else cloth(A, p.S2, INDIGO, 250, 6.0); hide(A, p.S3, 262, HIDE, stitch=True); hide(A, p.S4, 270, HIDE) if w != "hands" else frogskin(p.S4, 270); glow(A, p.S5, E, LIGHT, 1.2, BASE, True)
finish(A, E, OUT, "lilypad " + w)
