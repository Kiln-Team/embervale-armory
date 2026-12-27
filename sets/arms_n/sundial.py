"""Blender (headless): the Eclipse's wand, made anew: a sundial for a day without sun: a graved ring with the hours, their hands forged like flames, a ring of light, the black sun on its axle.
Size and grip as before. -> sundial_n/shape/glb/wand.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from late import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.TUSK, S3=p.HIDE); c = np.array([0, 0, .275]); DIA = [(1, 0), (.28, .62), (0, 1), (-.28, .62), (-1, 0), (-.28, -.62), (0, -1), (.28, -.62)]; D = lambda A: np.array([0, math.cos(A), math.sin(A)])
hoop(c, X_, .0920, .0062, .0062, p.GOLD, [(1, .2), (.45, 1), (-.45, 1), (-1, .2), (-1, -.5), (-.55, -1), (.55, -1), (1, -.5)], 81); hoop(c, X_, .0835, .0036, .0020, p.BRONZE, cham(.4, .4), 81); hoop(c, X_, .0740, .0023, .0026, p.LIGHT, cham(.42, .42), 73, False); hoop(c, X_, .0772, .0014, .0014, p.GOLD, cham(.4, .4), 73, False)
for i in range(12):
    A = TAU * i / 12; d = D(A); s = np.cross(X_, d); lg = i % 3 == 0; m = np.linspace(0, 1, 9)
    if i != 9:
        L = .051 if lg else .029; W = (.0100 if lg else .0078) * ip(m, [0, .10, .22, .55, 1], [.62, 1, .92, .52, .03]); P = c + d * (.0965 + L * m)[:, None] + s * ((0 if lg else .0016) * np.sin(m * 5.5) * m)[:, None]; T1 = unit(np.gradient(P, axis=0)); sweep(P, np.cross(X_, T1), X_, DIA, W, .0056 * ip(m, [0, .2, 1], [.9, 1, .12]), p.GOLD, "hand")
    for x in (1, -1): lathe([(.0036 if lg else .0024, 0), (.0030 if lg else .0019, .0014), (0, .0020)], p.LIGHT if lg else p.BRONZE, c + d * .0920 + X_ * x * .0058, X_ * x, 10, "hour")
    sweep(np.stack([c + d * r for r in (.0760, .0800, .0860)]), s, X_, cham(.4, .4), np.array([.0014, .0018, .0024]), np.array([.0014, .0016, .0020]), p.GOLD, "spoke")
# ---- the black sun and its flames, the axle
hoop(c, X_, .0372, .0040, .0024, p.GOLD, cham(.38, .4), 49); hoop(c, X_, .0350, .0050, .0012, p.LIGHT, cham(.4, .4), 49)
for x in (1, -1): lathe([(.0338, .0020), (.0325, .0064), (.0285, .0105), (.0200, .0145), (.0100, .0166), (0, .0172)], p.CORE, c, X_ * x, 32, "sun")
for i in range(16):
    A = TAU * (i + .5) / 16; d = D(A); s = np.cross(X_, d); lg = i % 2 == 0; m = np.linspace(0, 1, 11); L = .0265 if lg else .0140; P = c + d * (.0385 + L * m)[:, None] + s * ((.0036 if lg else .0014) * np.sin(m * 6.0) * (.4 + .6 * m) * (1 if i % 4 < 2 else -1))[:, None]; T1 = unit(np.gradient(P, axis=0)); sweep(P, np.cross(X_, T1), X_, DIA, (.0050 if lg else .0042) * (1 - m) ** .75 + .0003, .0032 * (1 - .75 * m), p.GOLD, "flame")
for sg in (1, -1): C = np.stack([c + Y_ * sg * r for r in (.0375, .0440, .0480, .0700, .0755)]); sweep(C, Z_, X_, cham(.42, .42), np.array([.0034, .0030, .0020, .0020, .0032]), np.array([.0034, .0030, .0020, .0020, .0032]), p.GOLD, "axle")
# ---- the neck: two horns hold the ring; stem, grip, foot
for s in (1, -1): C = curve(np.array([(0, s * .005, .152), (0, s * .015, .161), (0, s * .026, .1705), (0, s * .0400, .1865), (0, s * .0480, .1905)]), 13); T = unit(np.gradient(C, axis=0)); m = np.linspace(0, 1, 13); sweep(C, np.cross(T, X_), X_, cham(.4, .4), .0068 * ip(m, [0, .7, 1], [1.2, .8, .15]), .0072 * ip(m, [0, .7, 1], [1.2, .9, .4]), p.GOLD, "horn")
sweep(np.stack([Z_ * z for z in (.146, .160, .172, .184)]), Y_, X_, cham(.4, .4), np.array([.0095, .0070, .0070, .0100]), np.array([.0095, .0075, .0070, .0072]), p.GOLD, "neck")
pole(-.112, .152, .0108, p.CAST, 34, 0.); wound(-.074, .074, .0138, 1.0, p.HIDE, p.GOLD, .0125, .0014, 0, 12); [collar([(.0112, z - .0065), (.0160, z - .0050), (.0175, z), (.0160, z + .0050), (.0112, z + .0065)], seg=18) for z in (-.080, .080)]
collar([(.0112, .0960), (.0165, .0975), (.0200, .1030), (.0200, .1070), (.0165, .1115), (.0145, .1140), (.0145, .1175), (.0185, .1215), (.0215, .1270), (.0205, .1330), (.0160, .1385), (.0130, .1410), (.0130, .1470), (.0100, .1500)], seg=22)
c2 = np.array([0, 0, -.129]); collar([(.0112, -.1160), (.0150, -.1145), (.0160, -.1100), (.0150, -.1050), (.0112, -.1035)], seg=18); hoop(c2, X_, .0145, .0050, .0026, p.GOLD, cham(.4, .4), 33); [lathe([(.0126, .0010), (.0118, .0040), (.0080, .0066), (0, .0078)], p.CORE, c2, X_ * x, 18, "sun") for x in (1, -1)]; lathe([(.0050, 0), (.0042, .0030), (0, .0070)], p.GOLD, c2 - Z_ * .0145, -Z_, 10, "point")
save(os.path.join(SETS, "sundial_n", "shape"), "wand")
