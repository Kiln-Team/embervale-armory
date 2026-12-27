"""Blender (headless): the Lantern-Moth Oracle's wand, the staff's pair: a cocoon of light in a net of silk, held by brass leaves between the wings of a luna moth, a ruff of fur, twisted wood.
Length and grip as before. -> moth_n/shape/glb/wand.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mothkit import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.HAFT, S3=p.HIDE); sway = lambda z: (.006 * np.sin(z * 11) * ip(np.abs(z), [0, .07, .12], [0, 0, 1]), 0 * z); at_ = lambda z: np.array([float(sway(np.array(z))[0]), 0, z])
twisted(-.130, .335, lambda z: .0124 - .0028 * (z + .13) / .46 + .0006 * np.sin(z * 40), 3.2, sway, 34, deep=.15); wound(-.069, .069, .0138, 1.0, p.HIDE, p.GOLD, .0135, .0014, 0, 11)
for z in (-.074, .074): turned_([(.0118, -.0060), (.0158, -.0045), (.0170, 0), (.0158, .0045), (.0118, .0060)], p.GOLD, (0, 0, z), seg=18)
turned_([(0, -.168), (.0050, -.1655), (.0085, -.1580), (.0135, -.1450), (.0145, -.1400), (.0122, -.1360), (.0122, -.1320), (.0145, -.1285), (.0145, -.1210), (.0115, -.1150)], p.GOLD, at_(-.13) * [1, 1, 0], seg=16)
q = np.linspace(0, 1, 36); zz = .084 + .222 * q; x = q * 11.5; C = np.stack([sway(zz)[0] + .0125 * np.cos(x), .0125 * np.sin(x), zz], -1); T = unit(np.gradient(C, axis=0)); o = np.stack([np.cos(x), np.sin(x), 0 * x], -1); sweep(C, np.cross(T, o), o, SQ8, .0019, .0016, p.GOLD, "vine", hard=False)
for i in range(4, 34, 8): s = (-1) ** i; k = np.linspace(0, 1, 6); d = unit(T[i] + np.cross(o[i], T[i]) * s * .9); L = C[i] + d * (.0165 * k)[:, None] + o[i] * (.0028 * np.sin(k * 2.6))[:, None]; sweep(L, np.cross(o[i], d), o[i], SQ, .0042 * np.sin(np.pi * np.clip(.08 + .92 * k, 0, 1)) ** .8 + .0003, .0007, p.GOLD, "leaf", caps=False)
c = np.array([.006 * math.sin(.33 * 11), 0, .425]); turned_([(.0095, -.108), (.0160, -.103), (.0172, -.098), (.0130, -.091), (.0130, -.085), (.0205, -.075), (.0250, -.068), (.0258, -.063), (.0235, -.060), (0, -.058)], p.GOLD, c, seg=20)
# ---- the cocoon, its silk, the leaves that hold it
k = np.linspace(0, 1, 14); r = .0245 * np.sin(np.pi * np.clip(.10 + .88 * k ** .92, 0, 1)) ** .62; h_ = lambda k: -.062 + .128 * k; a = np.linspace(0, TAU, 19); G = c + np.stack([np.outer(r, np.cos(a)), np.outer(r, np.sin(a)), np.repeat(h_(k)[:, None], 19, 1)], -1); face(G, uvs(p.LIGHT, .02 + .96 * a[None] / TAU, .02 + .96 * k[:, None]), G - c - Z_ * h_(k)[:, None, None], "cocoon")
for i in range(5):
    for w in (1, -1): x = w * k * 4.4 + i * TAU / 5; o = np.stack([np.cos(x), np.sin(x), 0 * x], -1); C = c + o * (r + .0005 + (.0005 if w > 0 else 0))[:, None] + Z_ * h_(k)[:, None]; T = unit(np.gradient(C, axis=0)); sweep(C, np.cross(T, o), o, [(-1, -.5), (0, 1), (1, -.5)], .0014 if w > 0 else .0010, .0008, p.TUSK, "silk", hard=False, caps=False)
for i in range(5): A = TAU * i / 5 + .3; d = np.array([math.cos(A), math.sin(A), 0]); q = np.linspace(0, 1, 9); C = c + d * ip(q, [0, .3, .7, 1], [.0215, .0262, .0275, .0300])[:, None] + Z_ * (-.064 + .046 * q)[:, None]; s = np.cross(Z_, d); T = unit(np.gradient(C, axis=0)); sweep(C, s, np.cross(T, s), cham(.4, .5), .0078 * np.sin(np.pi * np.clip(.25 + .75 * q, 0, 1)) ** .8 + .0003, .0012, p.GOLD, "leaf")
turned_([(.0135, .0555), (.0142, .0590), (.0105, .0635), (.0072, .0670), (.0080, .0700), (.0056, .0740), (.0034, .0860), (.0044, .0885), (.0030, .0915), (.0018, .1040), (0, .1220)], p.GOLD, c, seg=14)
for sd in (1, -1):
    wing(c + [sd * .012, .012, -.066], sd, .118, back=.02, tilt=-.05, seed=1, nk=9, nu=25, thick=.0010, eye=.60); wing(c + [sd * .012, .016, -.068], sd, .078, True, back=.06, tilt=.08, tail=.098, seed=2, nk=8, nu=21, thick=.0010, eye=.60)
    feeler(c + np.array([[sd * .004, -.002, .068], [sd * .018, -.004, .082], [sd * .036, -.007, .088], [sd * .052, -.010, .083]]), Y_, .0110, .0013, 10)
ruff(c + Z_ * -.088, .0125, .034, 15, 7, lift=.75, w=.0042)
eyes_("moth_n", "wand"); save(os.path.join(SETS, "moth_n", "shape"), "wand")
