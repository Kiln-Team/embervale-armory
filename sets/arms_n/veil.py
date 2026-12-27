"""Blender (headless): the Veiled Lady in the chosen look, made finer: a morel with real pits, a skirt of real lace over a glowing veil, drops at its hem, a stalk of wound fibres, shelves with gills,
a wrapped grip, roots. Size and grip as before. -> veil_n/shape/glb/staff.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from first import *  # noqa
begin_(); S.p = NS(S1=p.CORD, S2=p.TUSK, S3=p.HIDE); q = np.random.default_rng(3)
z = np.concatenate([np.linspace(-.50, -.17, 26), np.linspace(-.15, .09, 6), np.linspace(.10, .70, 46)]); C = np.stack([.0035 * np.sin(z * 11), .0035 * np.cos(z * 9 + 1) - .0025, z], -1); C[(z > -.17) & (z < .10), :2] *= .4; stem(C, .0205 * ip(z, [-.50, -.42, -.2, .1, .2, .5, .70], [1.35, 1.06, .95, .92, 1.05, 1.10, 1.2]), p.TUSK, 1, 15, 5, 8., .085)
# ---- the roots
for i in range(7):
    A = TAU * i / 7 + q.normal(0, .15); o = np.array([math.cos(A), math.sin(A), 0]); s = np.cross(o, Z_); R = q.uniform(.088, .126); b = q.uniform(-.02, .02); K = curve(np.array([o * .006 + Z_ * -.405, o * .019 + Z_ * -.475, o * .034 + s * b * .4 + Z_ * -.535, o * (R * .60) + s * b + Z_ * -.592, o * (R * .82) + s * b * .2 + Z_ * -.618, o * R - s * b + Z_ * -.655]), 15); r = .0118 * ip(np.linspace(0, 1, 15), [0, .3, .7, 1], [.9, 1.0, .62, .26]); knobby(K, r, p.TUSK, q, 9, .0, .9, .9, .07, lumps=.8)
    if i % 2 == 0: k_ = 8; d = unit(K[k_ + 1] - K[k_]) + s * (.7 if i % 4 else -.7); L = curve(np.array([K[k_], K[k_] + d * .022, K[k_] + d * .040 - Z_ * .016]), 7); knobby(L, .0058 * np.linspace(1, .32, 7), p.TUSK, q, 7, .3, 1., .9, .07)
wound(-.180, .090, .0225, 1.0, p.CLOTH, p.CORD, .0210, .0016, 0, 14)
for z0 in (-.184, .094): a = np.linspace(0, TAU * 3, 55); rope(np.stack([.0238 * np.cos(a), .0238 * np.sin(a), z0 - .0045 + .0040 * a / TAU], -1), .0023, 6, p.CORD)
for zc, A, R in ((.236, -.35, .048), (.300, 2.9, .046), (.352, -1.9, .054), (.178, 1.5, .030)): o = np.array([math.cos(A), math.sin(A), 0]); shelf(o * .0165 + Z_ * zc, o, Z_ - o * .10, R, R * .30, R * .55, int(zc * 1000), 1.75, 12)
# ---- the skirt: lace over a veil, its hem with drops
rad = lambda z_: .047 + .083 * np.clip((.690 - z_) / .235, 0, 1.05) ** 1.12
lace(rad, .690, .462, 15, 8, .0025, .0030, p.FLANGE, 5); a = np.linspace(0, TAU, 61); zh = .458 + .0045 * np.cos(a * 15); H = np.stack([rad(zh) * np.cos(a), rad(zh) * np.sin(a), zh], -1); rope(H, .0040, 7, p.FLANGE)
zv = np.linspace(.692, .474, 13); a = np.linspace(0, TAU, 49); fold = 1 + .035 * np.sin(a[None] * 12) * np.linspace(0, 1, 13)[:, None]; RV = (rad(zv) * .885)[:, None] * fold
for s_ in (1, -1): G = np.stack([(RV + s_ * .0007) * np.cos(a), (RV + s_ * .0007) * np.sin(a), np.broadcast_to(zv[:, None], RV.shape)], -1); face(G, uvs(p.WING, .02 + .96 * a[None] / TAU, np.linspace(.02, .98, 13)[:, None]), G * [1, 1, 0] * s_, "veil")
for i in range(15): A = TAU * (i + .0) / 15; o = np.array([math.cos(A), math.sin(A), 0]); zt = .4625; L = .010 + .006 * (i % 2); rr = float(rad(.460)); lathe([(.0014, 0), (.0016, -L)][::-1], p.FLANGE, o * rr + Z_ * zt, Z_, 6, "string"); lathe([(0, -.0150), (.0034, -.0136), (.0056, -.0100), (.0050, -.0062), (.0024, -.0022), (.0008, .0010)], p.PEARL, o * rr + Z_ * (zt - L), Z_, 10, "drop")
# ---- the morel
nz, na = 40, 60; t = np.linspace(0, 1, nz); zz = .668 + .172 * t; prof = .0745 * ip(t, [0, .06, .20, .42, .66, .84, .95, 1], [.86, .97, 1, .92, .68, .42, .20, .015]); a = np.linspace(0, TAU, na + 1); seeds = np.stack([q.uniform(0, TAU, 95), q.uniform(0, 1, 95) ** 1.15], -1); AA, TT = np.meshgrid(a, t, indexing="xy"); da = np.abs(AA[..., None] - seeds[:, 0]); da = np.minimum(da, TAU - da) * prof[:, None, None] * 1.75; dt = (TT[..., None] - seeds[:, 1]) * .172 * .80; D = np.sort(np.hypot(da, dt), -1); wall = np.clip((D[..., 1] - D[..., 0]) / .0075, 0, 1); dep = -.0090 * wall ** .7 * ip(t, [0, .05, .8, .95, 1], [0, 1, 1, .4, 0])[:, None]; R = prof[:, None] + dep; G = np.stack([R * np.cos(AA) - .004, R * np.sin(AA) - .004, np.broadcast_to(zz[:, None], R.shape)], -1); face(G, uvs(p.CHITIN, .02 + .96 * a[None] / TAU, np.clip(.98 - .96 * wall, .02, .98)), G - np.array([-.004, -.004, .70]), "morel")
G = np.stack([np.stack([r_ * np.cos(a) - .004, r_ * np.sin(a) - .004, 0 * a + h_], -1) for r_, h_ in ((.064, .668), (.055, .672), (.020, .690))]); face(G, uvs(p.TUSK, .02 + .96 * a[None] / TAU, np.array([.3, .4, .5])[:, None]), -Z_ + 0 * G, "under")
save(os.path.join(SETS, "veil_n", "shape"), "staff")
