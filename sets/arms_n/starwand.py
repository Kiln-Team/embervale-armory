"""Blender (headless): the Lapis Stargazer's wand, made anew: a great star, each facet of its own, a stone of light in its heart, hung in two rings: a meridian with its scale, a band of enamelled sky.
Size and grip as before. -> starwand_n/shape/glb/wand.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from late import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.HAFT, S3=p.HIDE); c = np.array([0, 0, .408]); R = .0935
pole(-.140, .300, .0116, p.HAFT, 14, 0.); wound(-.076, .076, .0142, 1.0, p.HIDE, p.GOLD, .0130, .0014, 0, 10); [collar([(.0120, z - .0070), (.0165, z - .0055), (.0180, z), (.0165, z + .0055), (.0120, z + .0070)], seg=14) for z in (-.082, .082, .118)]
collar([(0, -.1840), (.0040, -.1770), (.0068, -.1680), (.0120, -.1520), (.0162, -.1420), (.0170, -.1360), (.0140, -.1310), (.0140, -.1260), (.0165, -.1220), (.0165, -.1130), (.0118, -.1070)], seg=16)
for f, pl, w_ in ((0, p.LIGHT, .0011), (np.pi, p.GOLD, .0016)): q = np.linspace(0, 1, 34); an = q * 11 + f; C = np.stack([.0124 * np.cos(an), .0124 * np.sin(an), .128 + .138 * q], -1); T = unit(np.gradient(C, axis=0)); o = np.stack([np.cos(an), np.sin(an), 0 * an], -1); sweep(C, np.cross(T, o), o, cham(.5, .6), .0021, w_, pl, "thread", caps=False)
collar([(.0116, .2620), (.0165, .2635), (.0180, .2680), (.0150, .2725), (.0150, .2765), (.0215, .2830), (.0255, .2890), (.0262, .2935), (.0240, .2980), (.0160, .3000), (.0120, .3040), (.0080, .3110), (.0060, .3150)], seg=18)
for i in range(8): A = TAU * i / 8; o = np.array([math.cos(A), math.sin(A), 0]); lathe([(.0024, 0), (.0018, .0016), (0, .0021)], p.PORC, o * .0256 + Z_ * .2912, o, 8, "stone")
# ---- the meridian, its feet in the cup; the band of sky, tilted, on two pins
hoop(c, Y_, R, .0046, .0032, p.GOLD, None, 57); hoop(c, Y_, R - .0042, .0020, .0010, p.LIGHT, cham(.4, .4), 57)
for s in (1, -1): C = curve(np.array([(s * .010, 0, .298), (s * .027, 0, .306), (s * .043, 0, .322), (s * .0545, 0, .3335)]), 9); T = unit(np.gradient(C, axis=0)); sweep(C, Y_, np.cross(T, Y_), cham(.4, .4), .0044 * np.linspace(1.25, .8, 9), .0036 * np.linspace(1.4, .7, 9), p.GOLD, "fork")
n2_ = unit(np.array([.34, -.42, .84])); r2 = .0745; hoop(c, n2_, r2, .0072, .0011, p.FAN, [(-1, -.8), (1, -.8), (1, .8), (-1, .8)], 53); [hoop(c + n2_ * h_, n2_, r2, .0011, .0024, p.GOLD, cham(.5, .5), 53) for h_ in (.0074, -.0074)]
ax = unit(np.cross(n2_, Y_)); [sweep(np.stack([c + ax * s * x for x in (r2 - .003, r2 + .006, R - .001)]), Y_, np.cross(ax, Y_), cham(.4, .4), np.full(3, .0020), np.full(3, .0020), p.GOLD, "pin") for s in (1, -1)]; [ball(c + ax * s * (r2 + .0065), .0042, p.GOLD, ax, 12, 7) for s in (1, -1)]
for A, r_, pl in ((.9, .0092, p.PORC), (3.3, .0060, p.PEARL), (4.9, .0072, p.AMBER)): e_ = unit(np.cross(n2_, X_)); f_ = np.cross(n2_, e_); o = e_ * math.cos(A) + f_ * math.sin(A); m = c + o * r2; ball(m, r_, pl, n2_, 12, 7); hoop(m, n2_, r_ * 1.02, .0011, .0013, p.GOLD, cham(.5, .5), 17)
# ---- the star
star(c, Y_, Z_, .0700, p.STEEL, 8, .40, .30, 1.05); star(c, X_, Z_, .0520, p.STEEL, 4, .30, .24, 1.0, 0.)
for y in (1, -1): turned_([(.0130, .0150), (.0137, .0178), (.0124, .0200), (.0105, .0205)], p.GOLD, c, Y_ * y, seg=20); lathe([(.0110 * math.cos(x), .0185 + .0070 * math.sin(x)) for x in np.linspace(0, np.pi / 2, 6)], p.LIGHT, c, Y_ * y, 18, "heart")
sweep(np.stack([c + Z_ * z for z in (.060, .075, R + .001)]), X_, Y_, cham(.5, .5), np.array([.0012, .0020, .0020]), np.array([.0012, .0020, .0020]), p.GOLD, "pin"); sweep(np.stack([c - Z_ * z for z in (.048, .075, R + .001)]), X_, Y_, cham(.5, .5), np.array([.0012, .0020, .0020]), np.array([.0012, .0020, .0020]), p.GOLD, "pin"); lathe([(.0042, 0), (.0050, .0025), (.0030, .0050), (0, .0075)], p.GOLD, c + Z_ * (R + .0005), Z_, 10, "knob")
save(os.path.join(SETS, "starwand_n", "shape"), "wand")
