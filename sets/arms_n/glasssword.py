"""Blender (headless): the Nightglass sword, made anew: one great leaf of knapped obsidian, struck in two halves along a seam of light, held at the root by steel jaws.
Length, grip, pommel's place and charms as before. -> glass_n/shape/glb/sword.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glass import *  # noqa
begin_(); S.p = NS(S1=p.IRON, S2=p.HAFT, S3=p.HIDE)
prof = lambda a: ip(a, [0, .12, .45, .80, 1], [.0112, .0122, .0098, .0042, .0004])
# ---- the blade
z = np.linspace(.118, 1.019, 40); w = ip(z, [.118, .17, .25, .42, .62, .80, .88, .94, .985, 1.019], [.040, .056, .061, .0555, .058, .068, .066, .049, .025, .0010]); w = smoothed(w[:, None], 2)[:, 0]; w[-1] = .0010
cy = lambda z: .0035 * np.sin((z - .1) * 9.5) * np.clip((1.0 - z) / .25, 0, 1); sw = lambda z: ip(z, [.118, .16, .55, .80, .905, .93, 1.02], [.0052, .0058, .0046, .0034, .0008, .0002, .0002])
for sg, sd in ((1, 3), (-1, 8)): half(np.c_[sg * w, z], np.c_[cy(z) + sg * sw(z), z], prof, sd, 11 if sg > 0 else 10, 34, .0052, n=34, m=(0, .12, .30, .55, .80, 1))
zs = np.linspace(.12, .925, 30); seam(np.c_[cy(zs), zs], sw(zs) + .0010, .0072 * ip(zs, [.1, .8, .93], [1, .9, .6]))
for zz in (.262, .430, .585, .725): t = np.linspace(-1, 1, 5); [sweep(np.stack([x * (.0118 + .0012 * (1 - t ** 2)), float(cy(zz)) + .0125 * t, zz + .004 * t], -1), Z_, X_, cham(.3, .5), .0046 * (1.1 - .5 * np.abs(t)), .0016, p.IRON, "stitch") for x in (1, -1)]
# ---- the jaws, the guard, the eye
for x in (1, -1):
    for sg in (1, -1): k = np.linspace(0, 1, 8); C = np.stack([x * ip(k, [0, .5, 1], [.0150, .0150, .0108]), sg * ip(k, [0, .35, 1], [.010, .026, .040]), .098 + .088 * k], -1); T = unit(np.gradient(C, axis=0)); sweep(C, np.cross(T, X_), X_, cham(.35, .5), .0100 * ip(k, [0, .5, 1], [1.2, .85, .05]), .0042 * ip(k, [0, .7, 1], [1, .8, .3]), p.IRON, "jaw", caps=False)
turned_([(.0145, .056), (.0205, .060), (.0220, .068), (.0220, .092), (.0190, .104), (.0150, .112)], p.IRON, flat=1.45, seg=14)
q = np.linspace(-1, 1, 21); C = np.stack([0 * q, .118 * q, .078 + .034 * np.abs(q) ** 2.0], -1); T = unit(np.gradient(C, axis=0)); sweep(C, X_, np.cross(T, X_), cham(.35, .5), .0130 * (1 - .55 * np.abs(q)), .0098 * (1.05 - .45 * np.abs(q)), p.IRON, "guard")
for sg in (1, -1): shard((0, sg * .106, .106), (0, sg * .80, .62), .060, .0140, 5 + sg, (0, -.6 * sg, .8)); turned_([(.0070, -.005), (.0098, -.003), (.0098, .003), (.0070, .005)], p.IRON, (0, sg * .110, .1085), (0, sg * .8, .6), 1.0, 10)
[eye((sg * .0195, 0, .080), (sg, 0, 0), .030, .0175) for sg in (1, -1)]
# ---- grip and pommel
wound(-.122, .054, GRIP_R := .0140, 1.25, p.HIDE, p.IRON, .0165, .0016, 0, 11); collar_([(.0140, -.134), (.0185, -.131), (.0185, -.125), (.0150, -.121)], p.IRON, 1.2, seg=14); turned_([(.0040, -.187), (.0135, -.181), (.0205, -.163), (.0205, -.152), (.0150, -.140), (.0140, -.132)], p.IRON, seg=8, faces=True); shard((0, 0, -.172), (0, 0, -1), .049, .0125, 1, flat=.9)
done("sword", "word_soft/glb/sword.glb")
