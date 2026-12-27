"""Blender (headless): the Lantern sea set's anchor, made anew: a ship's anchor held by its shank: a heavy crown at the far end, two arms that sweep back towards the hand and end in broad flukes,
a stock through the shank, rope wound on it, a scallop with the lantern pearl on the crown, coral and barnacles. Length, grip, charms and pommel chain as before. -> anchor_n/shape/glb/mace.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charms import *  # noqa
from kit3 import coral, scallop, pearl, barnacles
begin_(); S.p = NS(S1=p.GOLD, S2=p.CORAL, S3=p.HIDE)
# ---- grip, pommel, chain
wound(-.112, .108, .0172, 1.05, p.HIDE, p.GOLD, .0170, .0017, 0, 16); collar_([(.0160, -.106), (.0240, -.112), (.0262, -.122), (.0262, -.138), (.0190, -.148), (.0140, -.154), (0, -.156)], p.GOLD); collar_([(.0170, .104), (.0250, .108), (.0250, .116), (.0290, .122), (.0290, .136), (.0225, .142), (.0210, .150)], p.GOLD)
for i in range(4): link((0, 0, -.176 - .0445 * i), Z_, (X_, Y_)[i % 2], .0300, .0160, .0062, p.GOLD, 24)
# ---- the shank: eight-sided, slim where the charms hang, thick at the crown
z = np.array([.140, .200, .262, .275, .425, .440, .520, .620, .700, .760]); r = np.array([.0200, .0205, .0205, .0190, .0190, .0225, .0245, .0290, .0340, .0370]); sweep(np.c_[0 * z, 0 * z, z], X_, Y_, cham(.42, .42), r * .92, r, p.BRONZE, "shank")
# ---- the stock: a bar through a block, balls at its ends
sweep(np.c_[0 * np.arange(5), 0 * np.arange(5), [.160, .166, .182, .204, .210]], X_, Y_, cham(.3, .3), np.array([.021, .029, .031, .029, .021]), np.array([.022, .027, .029, .027, .022]), p.BRONZE, "block"); x = np.linspace(-.128, .128, 17); sweep(np.c_[x, 0 * x, 0 * x + .185], Y_, Z_, cham(.42, .42), .0125 * (1.12 - .35 * np.abs(x / .128)), .0140 * (1.12 - .35 * np.abs(x / .128)), p.BRONZE, "stock")
for s in (1, -1): pearl((s * .1355, 0, .185), .0175, p.GOLD, 16, X_); turned_([(.0125, -.006), (.0165, -.003), (.0165, .003), (.0125, .006)], p.GOLD, (s * .114, 0, .185), X_, 1, 14); [rivet((sx * .0305, s * .013, .185), (sx, 0, 0), .0062, p.GOLD, 10) for sx in (1, -1)]
# ---- rope, wound tight over the shank and once across the stock
def rope(C, r, strands=3, pitch=.030, n=5):
    """three strands laid round each other"""
    C = np.asarray(C, float); T = unit(np.gradient(C, axis=0)); u = unit(np.cross(T, np.where(np.abs(T[:, 2:]) > .9, Y_, Z_))); v = np.cross(T, u); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    a = np.linspace(0, TAU, 13); R = r * (1 + .13 * np.abs(np.cos(1.5 * a)) ** .6 - .06); G = C[:, None] + u[:, None] * (R * np.cos(a))[None, :, None] + v[:, None] * (R * np.sin(a))[None, :, None]; face(G, uvs(p.ROPE, (.02 + .96 * a / TAU)[None], (np.clip(L / 1.6, 0, .98))[:, None]), G - C[:, None], "rope")
    for i, s in ((0, -1), (-1, 1)): lathe([(r * 1.02, -.0006), (r * .7, r * .35), (0, r * .5)], p.ROPE, C[i], T[i] * s, 12, "end")
for z0, turns in ((.452, 6), (.224, 3)): a = np.linspace(0, TAU * turns, turns * 14 + 1); zz = z0 + .0108 * a / TAU; R = ip(zz, z, r) * 1.08 + .0050; rope(np.c_[R * np.cos(a), R * np.sin(a), zz], .0058)
q = np.linspace(0, 1, 20); C = np.c_[.0290 + .010 * np.sin(q * 3.1), -.012 - .035 * q - .010 * np.sin(q * 6), .238 - .115 * q]; rope(C, .0052); coil_ = C[-1]; lathe([(.0045, -.006), (.0085, -.002), (.0100, .008), (.0080, .022), (.0030, .026)], p.ROPE, coil_, unit(C[-1] - C[-2]), 10, "knot")
# ---- the crown and the arms: one bowed bar, thick in the middle, a point below
R0, th = .262, np.linspace(-1.42, 1.42, 49); C = np.stack([0 * th, R0 * np.sin(th) * .985, .790 - R0 * (1 - np.cos(th)) * .98], -1); T = unit(np.gradient(C, axis=0)); o = np.cross(T, X_); o *= np.sign((o * (C - [0, 0, .55])).sum(1))[:, None]; k = np.abs(th) / 1.42
hexa_ = [(-1, -.45), (-1, .25), (-.42, 1), (.42, 1), (1, .25), (1, -.45), (.60, -1), (-.60, -1)]; sweep(C, X_, o, hexa_, .0320 * ip(k, [0, .25, .6, 1], [1.12, 1, .76, .42]), .0400 * ip(k, [0, .12, .5, .85, 1], [1.12, 1.0, .70, .48, .30]), p.BRONZE, "arms")
sweep(np.array([(0, 0, .800), (0, 0, .822), (0, 0, .840), (0, 0, .8535)]), X_, Y_, cham(.42, .42), np.array([.0290, .0230, .0130, .0008]), np.array([.0430, .0320, .0170, .0008]), p.BRONZE, "bill")
turned_([(.0360, .690), (.0440, .697), (.0440, .716), (.0370, .724)], p.GOLD, flat=1.06, seg=24)
# ---- the flukes: heart-shaped palms, dished, on the inner side of the arms, their bills over the ends
for sd in (1, -1):
    i0 = 48 if sd > 0 else 0; e = C[i0]; t = unit(C[i0] - C[i0 - sd * 5]); inn = -o[i0 - sd * 2]; k = np.linspace(0, 1, 17); mid = e - t * .150 + t * (.212 * k)[:, None] + inn * (.0195 * (1 - k) + .010 * np.sin(np.pi * k))[:, None]; mid += inn * ip(k, [0, .3, .7, 1], [.010, .004, 0, 0])[:, None]; W = .0900 * ip(k, [0, .06, .16, .30, .50, .75, .92, 1], [.10, .62, .92, 1.0, .88, .50, .18, .012]); s_ = np.linspace(-1, 1, 13); dish = lambda w, th_: mid[:, None] + X_ * (W[:, None] * s_)[..., None] + inn * (th_ * W[:, None] * .22 * np.abs(s_) ** 1.6 + w * (1 - .55 * np.abs(s_) ** 3))[..., None]
    f_, b_ = dish(.0055, 1), dish(-.0070, 1); uv_ = lambda lo: (.5 + .46 * s_[None], lo + .44 * k[:, None]); face(f_, uvs(p.FAN, *uv_(.04)), np.broadcast_to(inn, f_.shape), "palm"); face(b_, uvs(p.FAN, *uv_(.52)), np.broadcast_to(-inn, f_.shape), "palm")
    E_ = even((hoop((f_ + b_) / 2)), 65); cen = E_[:-1].mean(0); T2 = unit(np.roll(E_[:-1], -1, 0) - np.roll(E_[:-1], 1, 0)); T2 = np.concatenate([T2, T2[:1]]); o2 = unit(np.cross(T2, inn)); sweep(E_, o2, np.cross(o2, T2), cham(.4, .4), .0060, .0078, p.GOLD, "rim", caps=False); rib = mid + inn * .0068; sweep(rib[1:-1], X_, inn, cham(.3, .5), .0075 * (1.1 - .8 * k[1:-1]), .0042, p.GOLD, "rib"); [rivet(rib[j] + inn * .0040, inn, .0058, p.GOLD, 10) for j in (3, 8)]
# ---- the lantern: a scallop on each side of the crown, the pearl in its hinge
for s in (1, -1): scallop((s * .0375, 0, .708), Z_, s * X_, .098, p.NACRE, .98, 9, .20, 0, .006, 12, p.GOLD, .0036, .035, rib=.05); lathe([(.0215, -.006), (.0245, .000), (.0235, .008), (.0180, .012)], p.GOLD, (s * .0420, 0, .712), s * X_, 18, "cup"); pearl((s * .0530, 0, .712), .0195, p.LIGHT, 20, X_)
# ---- what the sea put on it
for i, (c, d, L, r_) in enumerate((((.022, .135, .752), (.75, .75, .28), .050, .0088), ((-.020, -.120, .762), (-.75, -.70, .30), .046, .0085), ((.010, -.018, .560), (.75, -.55, .35), .050, .0078), ((-.012, .016, .640), (-.8, .5, .25), .046, .0074))): coral(c, d, L, r_, p.CORAL, 40 + i, 2, .62)
for c, d, r_, n, spread, sd in (((.0255, .150, .741), (.9, -.3, .1), .0085, 7, 2.2, 3), ((-.0250, -.165, .732), (-.9, .3, .1), .0085, 7, 2.2, 5), ((.0250, -.004, .598), (1, -.1, 0), .0075, 5, 2.2, 7), ((-.050, 0, .1965), (-.1, .1, 1), .0062, 4, 2.0, 9)): barnacles(c, d, r_, p.BARN, n, spread, sd)
join("anchor_n", "mace", "holdfast_soft/glb/mace.glb", dict(BRONZE=gp.M1, NACRE=gp.M2, GOLD=gp.S1, CORD=gp.S3, LIGHT=gp.S5))
