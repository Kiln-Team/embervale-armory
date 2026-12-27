"""Paints the Lanternjaw Reaver: tex.py <piece>. -> tex_src/<piece>/*.png, emissive_linear.npy"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from paint3 import *  # noqa
w = sys.argv[1]; A, E, p, OUT = start(ME, w); kind = places.of(w)
DEEP = [(14, 30, 52), (30, 66, 100), (56, 112, 146), (124, 176, 192)]; HIDE = [(14, 17, 22), (28, 33, 40), (46, 53, 60), (74, 82, 88)]; CLOTH = [(16, 48, 62), (30, 84, 100), (50, 122, 136), (96, 170, 176)]; TOOTH = ((92, 96, 84), (158, 160, 138), (208, 206, 182), (238, 234, 214)); LAMP = (.75, 1.25, .28)
def skin_(r, s, lit=False): scales(A, r, s, DEEP, 16, 22, E=E if lit else None, light=LAMP, lights=(.22, .78) if lit else ())
def fin_(r, s): plume(A, r, s, [(10, 40, 52), (22, 88, 98), (60, 150, 142), (150, 214, 180)]) if False else wing(A, r, E, s, ((14, 58, 80), (28, 122, 138), (70, 186, 178), (170, 236, 196)), (.35, 1.05, .50), .55, .5)
if kind is places.CHEST:
    for i, r in enumerate((p.TORSO, p.SLEEVE_L, p.SLEEVE_R)): hide(A, r, 10 + 9 * i, HIDE)
    skin_(p.M1, 20); bone(A, p.M2, 30, TOOTH); rim(A, p.S1); fin_(p.S2, 40); hide(A, p.S3, 50, HIDE); cloth(A, p.S4, CLOTH, 60, 5.2, dirt=.25, fold=.08); hem(A, p.S4, E, "waves", (196, 216, 168), (112, 190, 180), LAMP, True, 3, 61, 0.34, 1.1); glow(A, p.S5, E, LAMP, 2.0, (.92, .98, .72), True)
elif kind is places.HEAD: skin_(p.M1, 120); bone(A, p.M2, 130, TOOTH); rim(A, p.S1); fin_(p.S2, 140); dark(A, p.S3); bone(A, p.S4, 150, ((120, 132, 126), (170, 184, 172), (206, 216, 202), (232, 238, 224))); glow(A, p.S5, E, LAMP, 2.3, (.92, .98, .72), True)
elif kind is places.LIMB:
    for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)): hide(A, r, 210 + i, HIDE)
    skin_(p.M1, 220); bone(A, p.M2, 230, TOOTH); rim(A, p.S1); fin_(p.S2, 240); hide(A, p.S3, 250, HIDE); cloth(A, p.S4, CLOTH, 260, 5.2, dirt=.4); glow(A, p.S5, E, LAMP, 2.0, (.92, .98, .72), True)
else:
    bone(A, p.M1, 320, ((62, 70, 66), (112, 120, 108), (164, 168, 148), (206, 204, 180))) if w == "sawfish" else metal(A, p.M1, 320, .30, .30, [(26, 34, 40), (54, 68, 76), (94, 112, 118), (156, 174, 176)], [(18, 60, 58), (36, 96, 90), (70, 140, 126), (130, 190, 170)], .35, 1.2, (), .30)
    bone(A, p.M2, 330, TOOTH); rim(A, p.S1); fin_(p.S2, 340); hide(A, p.S3, 350, HIDE); hide(A, p.S4, 360, HIDE); glow(A, p.S5, E, LAMP, 1.7, (.92, .98, .72), True)
finish(A, E, OUT, "lanternjaw " + w)
