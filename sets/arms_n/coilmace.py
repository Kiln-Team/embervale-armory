"""Blender (headless): the Stonecoil mace, made anew: seven blades of ribbed shell round a clear crystal that stands free between them, held by bronze crowns above and below; an ammonite for a pommel.
Length, grip, charms as before. -> coilmace_n/shape/glb/mace.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charms import *  # noqa
from kit3 import shaft, ammonite
begin_(); S.p = NS(S1=p.GOLD, S2=p.HAFT, S3=p.HIDE)
shaft(-.155, .480, .0155, p.HAFT); wound(-.128, .108, .0188, 1.05, p.HIDE, p.GOLD, .0165, .0018, 0, 16)
for v in (-.132, .113): collar_([(.0180, v - .008), (.0240, v - .005), (.0252, v), (.0240, v + .005), (.0180, v + .008)], p.GOLD, 1.04)
collar_([(.0165, -.139), (.0210, -.144), (.0260, -.154), (.0240, -.164), (.0150, -.172)], p.BRONZE); ammonite((0, 0, -.176), (0, -1, 0), (0, 0, -1), .034, p.SHELL, turns=2.6, deep=1.7, ribs=17, sides=10)
for v in (.300, .325): collar_([(.0165, v - .008), (.0235, v - .005), (.0248, v), (.0235, v + .005), (.0165, v + .008)], p.GOLD)
# ---- the crowns that hold the blades
turned_([(.0170, .396), (.0250, .402), (.0270, .410), (.0230, .420), (.0230, .428), (.0340, .444), (.0430, .458), (.0450, .468), (.0410, .476), (.0300, .480), (0, .482)], p.BRONZE, seg=28); collar_([(.0435, .456), (.0490, .460), (.0490, .468), (.0440, .472)], p.GOLD)
turned_([(0, .692), (.0300, .694), (.0420, .698), (.0450, .705), (.0410, .716), (.0290, .728), (.0220, .736), (.0220, .741), (.0190, .748), (.0110, .770), (.0040, .785), (0, .790)], p.BRONZE, seg=28); collar_([(.0440, .700), (.0490, .704), (.0490, .711), (.0435, .715)], p.GOLD)
# ---- the crystal: six sides, two points, smaller ones round its foot
def crystal_(c, d, L, r, seed, back=True):
    q = np.random.default_rng(seed); d = unit(np.asarray(d, float)); e1 = unit(np.cross(d, (.3, 1, .1))); e2 = np.cross(d, e1); a = np.linspace(0, TAU, 6, False) + q.uniform(-.10, .10, 6); w = q.uniform(.88, 1.08, 6)[:, None]; O = (e1 * np.cos(a)[:, None] + e2 * np.sin(a)[:, None]) * w; c = np.asarray(c, float); s1, s0 = .74 + q.uniform(-.06, .06, 6)[:, None], (.17 + q.uniform(-.04, .04, 6)[:, None]) if back else 0 * w; tip = c + d * L + e1 * r * q.normal() * .12; foot = c + e2 * r * q.normal() * .1
    G = np.stack([foot + O * r * (.06 if back else .85), c + d * L * s0 + O * r, c + d * L * s1 + O * r * .94, tip + O * r * .05]); G = np.concatenate([G, G[:, :1]], 1); V_ = [.02, .22, .74, .98]
    for i in range(6):
        for j in range(3): P = G[j:j + 2, i:i + 2]; m = P.mean((0, 1)); face(off(P), uvs(p.CORE, np.array([[(i + .06) / 6, (i + .94) / 6]]), np.array([[V_[j]], [V_[j + 1]]])), np.broadcast_to(m - c - d * (m - c).dot(d), P.shape), "crystal")
crystal_((0, 0, .478), (0, 0, 1), .218, .0350, 3)
for i, (A, t, L, r) in enumerate(((.4, .38, .066, .0125), (2.2, .30, .054, .0110), (3.9, .42, .060, .0118), (5.3, .33, .048, .0100))): d = np.array([math.cos(A), math.sin(A), 0]); crystal_(d * .018 + Z_ * .474, d * t + Z_, L, r, 10 + i, False)
for i, (A, t, L, r) in enumerate(((1.2, .36, .050, .0105), (3.2, .30, .044, .0095), (4.8, .40, .052, .0105))): d = np.array([math.cos(A), math.sin(A), 0]); crystal_(d * .018 + Z_ * .702, d * t - Z_, L, r, 20 + i, False)
# ---- the blades: each a fan of ribs that sweeps up and out, thick at its root, a cutting edge outside
NR = 10; q = np.linspace(0, 1, 61); w = np.array([0, .10, .24, .40, .56, .72, .86, .95, 1.0]); rb = .5 + .5 * np.cos(TAU * NR * q)
for i in range(7):
    A = TAU * i / 7 - np.pi / 2; d = np.array([math.cos(A), math.sin(A), 0]); s = np.cross(Z_, d); env = np.sin(np.pi * np.clip(.045 + .91 * q, 0, 1)); Ri = .0405 + .0165 * env ** .7; Ro = .0480 + .0770 * env ** .85 + .0050 * rb * env ** .5 + .0135 * np.exp(-((q - .50) / .035) ** 2); zz = .462 + .246 * q
    W = w[None]; R = Ri[:, None] + (Ro - Ri)[:, None] * W; Zz = zz[:, None] + .016 * np.sin(np.pi * W * .5) * np.sin(np.pi * q)[:, None]; ph = TAU * NR * q[:, None]; fold = (.5 + .5 * np.cos(ph)) ** .8; th = (.0105 * (1 - W) ** .75 * (.65 + .35 * env[:, None]) + .0006) + .0030 * fold * np.clip(1 - W ** 6, 0, 1) * env[:, None] ** .5 * np.clip(W * 6 + .3, 0, 1)
    for sg in (1, -1): G = d * R[..., None] + Z_ * Zz[..., None] + s * (sg * th)[..., None]; G = np.concatenate([(d * (Ri[:, None] - .0035) + Z_ * zz[:, None])[:, None], G], 1); face(G, uvs(p.FLANGE, np.r_[0, .04 + .94 * w][None], .02 + .96 * q[:, None]), np.broadcast_to(s * sg, G.shape), "blade")
join("coilmace_n", "mace", "caged_soft/glb/mace.glb", dict(SHELL=gp.M1, GOLD=gp.S1, CORD=gp.S3, LIGHT=gp.S5))
