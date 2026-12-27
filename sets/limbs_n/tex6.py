"""python tex6.py <set> <legs|feet>: the set's own colours (<set>/tex.py), with cleaner cloth and lighter boot leather -> <set>_n/tex_src/<piece>"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); name, piece = sys.argv[1:3]; N = os.path.abspath(os.path.join(H, "..", name + "_n")); sys.path[:0] = [os.path.join(H, "..", "legs_l"), os.path.join(H, "..", "kit3")]; L = piece == "legs"
BOOT = dict(aurora=[(66, 76, 92), (98, 110, 128), (134, 147, 165), (174, 187, 202)], moonjelly=[(40, 36, 68), (66, 60, 104), (96, 88, 142), (134, 126, 180)], amberback=[(48, 30, 19), (82, 53, 33), (116, 78, 50), (152, 110, 75)], dunesting=[(62, 40, 24), (100, 68, 41), (138, 98, 61), (174, 133, 89)], emberforged=[(44, 27, 20), (74, 46, 32), (106, 69, 47), (142, 98, 69)], viper=[(52, 34, 20), (86, 58, 34), (122, 86, 52), (160, 118, 76)])[name]
SOLE = [tuple(int(c * .72) for c in x) for x in BOOT]; WORN = dict(aurora=((206, 222, 234), (74, 88, 104)), moonjelly=((226, 190, 226), (74, 46, 92)), amberback=((120, 136, 186), (40, 34, 40)), dunesting=((216, 188, 146), (96, 66, 42)), emberforged=((196, 104, 74), (52, 24, 18)), viper=((136, 152, 104), (44, 44, 26)))[name]
if name == "amberback":
    G_ = {}; sys.path.insert(0, os.path.join(H, "..", "amberback")); exec(compile("from amber_paint import *", "a", "exec"), G_); sys.path.pop(0)
    from paint_legs import *  # noqa
    w = piece; A, E, p, OUT = start(os.path.abspath(os.path.join(H, "..", name + "_n")), w); G_["copper"](A, p.M1, 220, (-.34, -.17, 0, .17, .34), .24, .26); G_["copper"](A, p.M2, 230, (), .24, .08); rim(A, p.S1, [(96, 56, 24), (160, 100, 46), (212, 150, 80), (244, 200, 132)], .30); bone(A, p.S2, 250, ((20, 14, 10), (46, 31, 22), (78, 54, 38), (116, 84, 60))); G_["amber"](A, p.S5, E)
    BLUE = [(20, 26, 58), (36, 46, 92), (56, 70, 126), (88, 104, 160)]; cloth(A, p.S4, BLUE, 270, 4.4, dirt=.1); [cloth(A, r, BLUE, 210 + i, 4.4, dirt=.08) for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE)) if L]
else:
    src = os.path.abspath(os.path.join(H, "..", name, "tex.py")); t = "\n".join(x for x in open(src, encoding="utf8").read().split("\n") if not x.startswith("finish(")); G = {"__file__": os.path.join(N, "tex.py"), "__name__": "x"}; sys.argv = [src, piece]; exec(compile(t, src, "exec"), G); A, E, p, OUT = G["A"], G["E"], G["p"], G["OUT"]
    from paint_legs import *  # noqa
    if L:
        C = dict(aurora=G.get("PALE"), moonjelly=G.get("VEIL"), dunesting=[(100, 72, 46), (140, 106, 70), (176, 140, 98), (206, 174, 132)], emberforged=[(78, 24, 16), (122, 40, 26), (158, 62, 40), (188, 92, 62)], viper=[(34, 54, 28), (56, 84, 42), (82, 114, 60), (116, 148, 88)])[name]; [cloth(A, r, C, 210 + i, 4.4, dirt=.08) for i, r in enumerate((p.L_A, p.L_B, p.L_SOLE))]
os.makedirs(OUT, exist_ok=True)
if L: worn(A, p.L_A, *WORN, power=.5)
else: hide(A, p.L_A, 220, BOOT); hide(A, p.L_B, 221, BOOT); hide(A, p.L_SOLE, 222, SOLE)
hide(A, p.S3, 262, BOOT); finish(A, E, OUT, name + " " + piece)
