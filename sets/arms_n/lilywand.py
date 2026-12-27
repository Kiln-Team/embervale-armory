"""Blender (headless): the Sunlily wand, made anew: a lily in full flower: three broad petals and three narrow ones that curl back, ruffled at the edge, a furrow and a rib in each; six stamens with
pollen, a pistil, a light deep in the throat; a stem with leaves. Length, grip and haft as before. -> lilywand_n/shape/glb/wand.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shields import *  # noqa
from kit3 import shaft
begin_(); S.p = NS(S1=p.GOLD, S2=p.HAFT, S3=p.HIDE); sway = lambda z: .006 * math.sin(z * 3.1)
shaft(-.125, .300, .0108, p.HAFT, .006, .0008, 2.4); wound(-.070, .070, .0136, 1.0, p.HIDE, p.GOLD, .0125, .0013, .006, 14)
for z in (-.074, .074): turned_([(.0115, z - .0065), (.0160, z - .0045), (.0172, z), (.0160, z + .0045), (.0115, z + .0065)], p.GOLD, (0, sway(z), 0), seg=20)
turned_([(0, -.1765), (.0055, -.172), (.0110, -.156), (.0150, -.142), (.0150, -.136), (.0125, -.132), (.0145, -.127), (.0145, -.121), (.0110, -.116)], p.GOLD, (0, sway(-.14), 0), seg=20)
c0 = np.array([0, sway(.31), .310]); turned_([(.0112, -.030), (.0150, -.026), (.0150, -.020), (.0125, -.016)], p.GOLD, c0, seg=20)
# ---- the flower's foot: a green cup that swells into the throat
turned_([(.0118, -.016), (.0150, -.006), (.0172, .006), (.0176, .014)], p.LEAF, c0, seg=18)
def petal(A, L, W, outer, seed):
    """one petal: up the throat, out, over and back; k along, s across"""
    q = np.random.default_rng(seed); nk, ns = 27, 13; k = np.linspace(0, 1, nk); s = np.linspace(-1, 1, ns); bend = ip(k, [0, .22, .45, .66, .84, 1], np.radians([9, 17, 32, 66, 122, 188 if not outer else 200])) + q.normal(0, .04); r = .0150 + (.0012 if outer else 0) + np.r_[0, np.cumsum(np.sin((bend[1:] + bend[:-1]) / 2) * L / (nk - 1))]; z = -.002 + np.r_[0, np.cumsum(np.cos((bend[1:] + bend[:-1]) / 2) * L / (nk - 1))]
    d, t = np.array([math.cos(A), math.sin(A), 0]), np.array([-math.sin(A), math.cos(A), 0]); T = np.stack([np.sin(bend), np.cos(bend)], -1); N_ = np.stack([-np.cos(bend), np.sin(bend)], -1)      # inner side
    w = W * ip(k, [0, .10, .30, .55, .75, .90, .97, 1], [.40, .50, .80, 1.0, .86, .46, .18, .02]); cup = ip(k, [0, .3, .6, 1], [.55, .42, .18, .05]); ruf = .0036 * np.sin(k * 24 + q.uniform(0, 6))[:, None] * np.abs(s) ** 3 * np.clip(k * 2 - .4, 0, 1)[:, None] * np.sign(s); furrow = -.0022 * np.exp(-(s / .10) ** 2)[None] * np.clip(1.2 - k, 0, 1)[:, None] + .0014 * np.exp(-((np.abs(s) - .26) / .12) ** 2)[None] * np.clip(1.1 - k, 0, 1)[:, None]; up = cup[:, None] * w[:, None] * np.abs(s) ** 1.8 + ruf + furrow
    C = c0 + d * r[:, None] + Z_ * z[:, None]; n3 = d * N_[:, :1] + Z_ * N_[:, 1:]; G = C[:, None] + t * (w[:, None] * s)[..., None] + n3[:, None] * up[..., None]; nn = np.broadcast_to(n3[:, None], G.shape); th = .0012 * (1 - .75 * np.abs(s) ** 4)[None, :, None] * np.clip((1 - k) * 8, .2, 1)[:, None, None]
    face(G + nn * th, uvs(p.PETAL, .5 + .48 * s[None], .02 + .46 * k[:, None]), nn, "petal"); rib = .0016 * np.exp(-(s / .08) ** 2)[None, :, None] * np.clip(1.1 - k, 0, 1)[:, None, None]; face(G - nn * (th + rib), uvs(p.PETAL, .5 + .48 * s[None], .52 + .46 * k[:, None]), -nn, "petal")
for i in range(6): A = TAU * i / 6 + .26; outer = i % 2; petal(A, .194 if not outer else .186, .0345 if not outer else .0225, outer, 5 + i)
# ---- the light in the throat, the stamens, the pistil
turned_([(.0128, .000), (.0138, .012), (.0120, .026), (.0070, .038), (0, .044)], p.LIGHT, c0, seg=16)
for i in range(6):
    A = TAU * i / 6 + .26 + TAU / 12; d = np.array([math.cos(A), math.sin(A), 0]); k = np.linspace(0, 1, 11); C = c0 + d * (.0085 + .030 * k ** 2.0)[:, None] + Z_ * (.020 + (.124 + .008 * (i % 2)) * k)[:, None]; T = unit(np.gradient(C, axis=0)); s = np.cross(Z_, d); sweep(C, s, np.cross(T, s), cham(.5, .5), .0014 * (1.3 - .5 * k), .0014 * (1.3 - .5 * k), p.STAMEN, "thread", hard=False, v=(.52, .98)); m = unit(T[-1] * .25 + d + Z_ * .1 * (-1) ** i); q = np.linspace(-1, 1, 7); loft(C[-1] + m * (.0115 * q)[:, None] - Z_ * (.0025 * q ** 2)[:, None], np.cross(m, unit(np.cross(m, Z_))), unit(np.cross(m, Z_)), .0034 * np.clip(1 - q ** 4, .1, 1), .0030 * np.clip(1 - q ** 4, .1, 1), p.STAMEN, "anther", 1, 8)
k = np.linspace(0, 1, 11); C = c0 + np.c_[.004 * np.sin(k * 2), -.004 * k, .022 + .150 * k]; sweep(C, X_, Y_, cham(.5, .5), .0019 + 0 * k, .0019 + 0 * k, p.LEAF, "pistil", hard=False); e = C[-1]
for i in range(3): A = TAU * i / 3; d = np.array([math.cos(A), math.sin(A), 0]); turned_([(0, -.0044), (.0030, -.0028), (.0040, 0), (.0030, .0028), (0, .0042)], p.LEAF, e + d * .0030 + Z_ * .001, unit(d * .5 + Z_), 1, 10)
# ---- a tendril up the haft, long leaves with a fold in them, a bud
q = np.linspace(0, 1, 58); an = q * 13.0; R_ = .0128; C = np.stack([R_ * np.cos(an), R_ * np.sin(an) + np.array([sway(z) for z in .083 + .205 * q]), .083 + .205 * q], -1); T = unit(np.gradient(C, axis=0)); o = np.stack([np.cos(an), np.sin(an), 0 * an], -1); sweep(C, o, np.cross(T, o), cham(.5, .5), .0024 * (1.1 - .4 * q), .0024 * (1.1 - .4 * q), p.LEAF, "vine", hard=False)
def leaf(z, A, L, W, droop, seed):
    d = np.array([math.cos(A), math.sin(A), 0]); t = np.array([-math.sin(A), math.cos(A), 0]); k = np.linspace(0, 1, 15); b = np.radians(22) + np.radians(droop) * k ** 1.4; r = .0118 + np.r_[0, np.cumsum(np.sin(b[1:]) * L / 14)]; zz = z + np.r_[0, np.cumsum(np.cos(b[1:]) * L / 14)]; C = np.array([0, sway(z), 0]) + d * r[:, None] + Z_ * zz[:, None]; n = d * -np.cos(b)[:, None] + Z_ * np.sin(b)[:, None]; w = W * np.sin(np.pi * np.clip(.10 + .90 * k, 0, 1)) ** .75 + .0003; s = np.linspace(-1, 1, 7); G = C[:, None] + t * (w[:, None] * s)[..., None] + n[:, None] * (w[:, None] * .45 * np.abs(s) ** 1.3 + .0016 * np.sin(k * 15 + seed)[:, None] * np.abs(s) ** 2)[..., None]; nn = np.broadcast_to(n[:, None], G.shape); face(G + nn * .0006, uvs(p.LEAF, .5 + .48 * s[None], .02 + .96 * k[:, None]), nn, "leaf"); face(G - nn * .0006, uvs(p.LEAF, .5 + .48 * s[None], .02 + .96 * k[:, None]), -nn, "leaf")
for i, (z, A, L, W, dr) in enumerate(((.105, .4, .086, .0098, 78), (.150, 2.7, .092, .0104, 95), (.196, 4.7, .082, .0096, 82), (.240, 1.1, .066, .0084, 100))): leaf(z, A, L, W, dr, i)
for i in range(5): leaf(.296, TAU * i / 5 + .5, .046, .0072, 105, 9 + i)
A = 3.7; d = np.array([math.cos(A), math.sin(A), 0]); k = np.linspace(0, 1, 9); C = np.array([0, sway(.17), .172]) + d * (.011 + .026 * k ** .8)[:, None] + Z_ * (.045 * k)[:, None]; sweep(C, Z_, np.cross(d, Z_), cham(.5, .5), .0018 + 0 * k, .0018 + 0 * k, p.LEAF, "stalk", hard=False)
b_ = C[-1]; dd = unit(d * .5 + Z_); a = np.linspace(0, TAU, 19)[None]; k = np.linspace(0, 1, 9)[:, None]; e1 = unit(np.cross(dd, X_)); e2 = np.cross(dd, e1); R2 = .0085 * np.sin(np.pi * np.clip(.13 + .85 * k, 0, 1)) ** .7 * (1 + .10 * np.cos(3 * a)); G = b_ + dd * (.034 * k)[..., None] - dd * .003 + e1 * (R2 * np.cos(a))[..., None] + e2 * (R2 * np.sin(a))[..., None]; face(G, uvs(p.PETAL, .02 + .96 * a / TAU, .55 + .35 * k), G - b_ - dd * (.034 * k)[..., None], "bud")
save(os.path.join(SETS, "lilywand_n", "shape"), "wand")
