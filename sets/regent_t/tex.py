"""Paints the Drowned Regent: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); kind = places.of(w)
OLD = [(94, 62, 24), (162, 114, 44), (214, 166, 78), (250, 216, 134)]; VERD = [(18, 70, 66), (40, 114, 104), (92, 164, 146), (156, 206, 186)]; KELP = [(12, 54, 62), (22, 90, 96), (40, 126, 126), (86, 172, 160)]; WET = [(30, 24, 22), (54, 42, 36), (82, 64, 52), (112, 92, 76)]; ROCK = ((74, 72, 60), (126, 122, 102), (174, 168, 144), (210, 204, 180)); AQUA = (.12, 1.05, .95)
B_ = [((206, 166, 92), .030, .050), ((132, 206, 196), .064, .070), ((206, 166, 92), .084, .092)]
def gold(r, s, green=.38): metal(A, r, s, .34, .34, OLD, VERD, green, 1.0, (), .30)
def pearls(r, s, crust=0.0, bands=22): nacre(A, r, s, bands=bands, crust=crust)
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): cloth(A, r, KELP, 10 + 9 * i, 4.6, dirt=.3)
    gold(p.M1, 20); pearls(p.M2, 30); rim(A, p.S1); coral_(A, p.S2, E, 40); hide(A, p.S3, 50, WET); cloth(A, p.S4, KELP, 60, 4.6, dirt=.35, fold=.08); hem(A, p.S4, E, "waves", (220, 178, 96), (150, 214, 200), AQUA, True, 3, 61, .34, .9); glow(A, p.S5, E, AQUA, 1.3, (.80, .97, .93), True)
elif kind is places.HEAD: gold(p.M1, 120, .36); pearls(p.M2, 130, 0, 14); rim(A, p.S1); coral_(A, p.S2, E, 140); dark(A, p.S3); bone(A, p.S4, 150, ROCK); glow(A, p.S5, E, AQUA, 1.6, (.80, .97, .93), True)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): hide(A, r, 210 + i, WET) if w != "legs" else cloth(A, r, KELP, 210 + i, 4.6, dirt=.3)
    gold(p.M1, 220); pearls(p.M2, 230, 0, 16); rim(A, p.S1); coral_(A, p.S2, E, 240); hide(A, p.S3, 250, WET); bone(A, p.S4, 260, ROCK); glow(A, p.S5, E, AQUA, 1.3, (.80, .97, .93), True)
else:
    pearls(p.M1, 320, .75, 30) if w == "shield" else gold(p.M1, 320, .6)
    bone(A, p.M2, 330, ROCK) if w == "shield" else pearls(p.M2, 330, 0, 14); rim(A, p.S1); coral_(A, p.S2, E, 340); hide(A, p.S3, 350, WET); metal(A, p.S4, 360, .4, .4, OLD, VERD, .9) if w == "shield" else bone(A, p.S4, 360, ROCK); glow(A, p.S5, E, AQUA, 1.5, (.80, .97, .93), True)
finish(A, E, OUT, "regent " + w)
