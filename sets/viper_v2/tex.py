"""Paints the Sunscale Viper: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); LIGHT = (.42, 1.40, .10); BASE = (.55, 1.0, .20); kind = places.of(w)
GREEN = [(16, 44, 22), (36, 92, 42), (78, 148, 60), (172, 200, 92)]; SUN = [(104, 78, 20), (176, 140, 44), (224, 188, 78), (250, 228, 142)]; CLOTH = [(28, 48, 28), (48, 80, 46), (74, 112, 66), (108, 144, 92)]; GO = [(84, 60, 20), (150, 112, 40), (204, 162, 74), (240, 210, 128)]; IVORY = [(112, 96, 62), (168, 150, 104), (210, 194, 148), (236, 226, 188)]


def scales(r, s, wd, tl, size_=.018, belly=None, pattern=1.0):
    """overlapping scales, tips to v = 0, each with a keel; belly: (from, to) in u, pale broad bands there; pattern: gold diamonds down the back"""
    h, w_, yy, xx, u, v = size(r); nx = max(round(wd / size_), 4); X, Y = u * nx, v * tl / (size_ * .62); rng = np.random.default_rng(s); tone = rng.random((4096,)); best = np.full((h, w_), -1.0); H_ = np.zeros((h, w_)); I_ = np.zeros((h, w_), int); ED = np.zeros((h, w_)); KX = np.zeros((h, w_))
    for up in (2, 1, 0):                                            # the row above lies over the one below
        row = np.floor(Y) + up; ox = (row % 2) * .5; cx = np.floor(X - ox) + .5 + ox; dx = (X - cx) / .5; dy = (row - Y) / 1.9; e = np.abs(dx) ** 1.7 + np.clip(dy, 0, 9) ** 2.2; hit = (e < 1) & (best < 0); best = np.where(hit, 1, best); H_ = np.where(hit, .35 + .65 * dy, H_); ED = np.where(hit, e, ED); KX = np.where(hit, dx, KX); I_ = np.where(hit, ((row * 131 + np.floor(X - ox) * 17) % 4096).astype(int), I_)
    big, fine = noise(h, w_, 40, 40, s), noise(h, w_, .8, 2, s + 1); t = tone[I_]; g = np.clip(.40 + .30 * (t - .5) + .12 * big + .05 * fine + .22 * (1 - ED), 0, 1); c = ramp(g, GREEN)
    dm = np.abs(((v * tl / .085) % 1) - .5) * 2 + np.abs(((u * wd / .10) % 1) - .5) * 2; wv = noise(h, w_, 60, 60, s + 5); m = smooth(.62 - dm + .30 * (t - .5) + .16 * wv, 0, .30) * pattern; ringm = np.exp(-((dm - .72 - .16 * wv) / .10) ** 2) * pattern * .7; c = c * (1 - .85 * m)[..., None] + ramp(np.clip(g + .1, 0, 1), SUN) * (.85 * m)[..., None]; c = c * (1 - .55 * ringm)[..., None]
    keel = np.exp(-(KX / .12) ** 2); c = c * (.45 + .55 * smooth(1 - ED, .0, .22))[..., None] * (1 + .25 * keel * (ED < .8))[..., None]; ht = 1.6 * H_ + .8 * keel - 1.2 * smooth(ED, .8, 1); ro = np.clip(.30 + .10 * fine + .25 * smooth(ED, .7, 1), .15, .9); me = np.full((h, w_), .25)
    if belly:
        k = smooth(u, belly[0] - .02, belly[0] + .02) * smooth(u, belly[1] + .02, belly[1] - .02); f = (v * tl / .016) % 1; bc = ramp(np.clip(.62 + .12 * big + .08 * fine - .45 * smooth(f, .25, 0), 0, 1), IVORY); c = c * (1 - k)[..., None] + bc * k[..., None]; ht = ht * (1 - k) + k * 2 * f; ro = ro * (1 - k) + .45 * k; me = me * (1 - k)
    A.set(r, c, ht, ro, me)


def ivory(r, s, bands=1.0): bone(A, r, s, IVORY)


if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, CLOTH, 10 + 9 * i, 4.6)
    scales(p.M1, 20, .60, .52, .020); scales(p.M2, 30, .20, .46, .014, (.60, .90), .8); rim(A, p.S1, GO, .32); ivory(p.S2, 40); hide(A, p.S3, 62, stitch=True); cloth(A, p.S4, CLOTH, 70, 4.6, border=[((186, 150, 70), .05, .08), ((186, 150, 70), .10, .115)]); glow(A, p.S5, E, LIGHT, 1.9, BASE, True)
elif kind is places.HEAD: scales(p.M1, 120, .46, .42, .015); h_ = None; scales(p.M2, 130, .56, .42, .017, (.17, .83), 1.0); rim(A, p.S1, GO, .32); ivory(p.S2, 140); dark(A, p.S3); cloth(A, p.S4, CLOTH, 150, 4.6); glow(A, p.S5, E, LIGHT, 1.6, BASE, True)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): cloth(A, r, CLOTH, 210 + i, 4.6) if w == "legs" and i < 2 else hide(A, r, 220 + i, [(28, 24, 15), (50, 44, 28), (76, 68, 44), (104, 94, 64)])
    scales(p.M1, 230, .24, .32, .014); scales(p.M2, 240, .08, .30, .009, (.60, .90), .8); rim(A, p.S1, GO, .32); ivory(p.S2, 250); hide(A, p.S3, 262, stitch=True); cloth(A, p.S4, CLOTH, 270, 4.6); glow(A, p.S5, E, LIGHT, 1.4, BASE, True)
elif w == "bow": scales(p.M1, 320, .2, .4, .012); scales(p.M2, 330, .13, .40, .011, (.60, .90), 1.0); rim(A, p.S1, GO, .32); ivory(p.S2, 340); hide(A, p.S3, 350); metal(A, p.S4, 360, .05, .2, SUN, GREEN, .5, .4, (), .35); glow(A, p.S5, E, LIGHT, 1.6, BASE)
else: bone(A, p.M1, 420, ((150, 138, 100), (196, 184, 142), (226, 216, 180), (244, 238, 212))); scales(p.M2, 430, .09, .30, .009, (.60, .90), 1.0); rim(A, p.S1, GO, .32); ivory(p.S2, 440); hide(A, p.S3, 450, [(24, 30, 18), (44, 54, 32), (68, 82, 50), (96, 112, 74)]); cloth(A, p.S4, CLOTH, 460, 4.6); glow(A, p.S5, E, LIGHT, 1.8, BASE)
finish(A, E, OUT, "viper " + w)
