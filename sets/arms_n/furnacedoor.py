"""Blender (headless): the Emberforged shield, made anew: the door of a furnace: a thick plate of cast iron with a raised border, a deep fire hole with coals in it, bars in front of them blued by the heat,
barrel hinges, a latch, louvres that let the glow out. Outline, hand's bar and axes as before. -> furnacedoor_n/shape/glb/shield.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shields import *  # noqa
begin_(); S.p = NS(S1=p.IRON, S2=p.HEAT, S3=p.HIDE); CY, CZ, HW, HH = .150, -.12, .330, .560; DZ = CZ - .030; DW, DH, SPR = .138, .205, .075; rg = np.random.default_rng(6)      # the fire hole: half width, half height, where its arch springs (over its middle)
top = lambda y: 1 - .26 * np.abs(y) ** 2.4; bot = lambda y: -1 + .10 * np.abs(y) ** 3; bx = lambda y, z=0: .125 - .95 * (np.asarray(y, float) - CY) ** 2
s = np.linspace(-1, 1, 41); out = np.concatenate([np.c_[s, top(s)], np.c_[0 * s[1:-1] + 1, np.linspace(top(1), bot(1), 41)[1:-1]], np.c_[s[::-1], bot(s[::-1])], np.c_[0 * s[1:-1] - 1, np.linspace(bot(1), top(1), 41)[1:-1]]]) * [HW, HH] + [CY, CZ]
a = np.linspace(np.pi, 0, 33); arch = np.concatenate([np.c_[DW * np.cos(a), SPR + (DH - SPR) * np.sin(a)], np.c_[0 * np.arange(12) + DW, np.linspace(SPR, -DH, 13)[1:]], np.c_[np.linspace(DW, -DW, 13)[1:], 0 * np.arange(12) - DH], np.c_[0 * np.arange(11) - DW, np.linspace(-DH, SPR, 13)[1:-1]]]) + [CY, DZ]
ctr = np.array([CY, DZ])
def ray(L, th): d = L - ctr; t = np.arctan2(d[:, 1], d[:, 0]); r = np.linalg.norm(d, axis=1); i = np.argsort(t); t, r = t[i], r[i]; return ctr + np.interp(th, np.r_[t[-1] - TAU, t, t[0] + TAU], np.r_[r[-1], r, r[0]])[:, None] * np.stack([np.cos(th), np.sin(th)], -1)
th = np.unique(np.r_[np.linspace(-np.pi, np.pi, 81), [math.atan2(z, y) for y, z in ((DW, -DH), (-DW, -DH), (DW, SPR), (-DW, SPR), (HW, HH * (top(1)) - DZ + CZ), (-HW, HH * top(1) - DZ + CZ), (HW, HH * bot(1) - DZ + CZ), (-HW, HH * bot(1) - DZ + CZ))]]); In, Out = ray(arch, th), ray(out, th); on = lambda L, h: np.stack([bx(L[..., 0]) + h, L[..., 0], L[..., 1]], -1)
f = np.array([0, .12, .3, .5, .7, .86, .885, .93, .955, 1.0]); hgt = np.array([0, 0, 0, 0, 0, 0, .0075, .0085, .0085, .0020]); G = np.stack([on(In + (Out - In) * k, h) for k, h in zip(f, hgt)]); face(G, uvs(p.CAST, (th[None] / TAU + .5) * .96 + .02, .02 + .96 * f[:, None]), np.broadcast_to(X_, G.shape), "plate")
E_ = loop(on(ray(out, th), 0)); frame(E_, .0095, .0170, p.CAST, cham(.34, .30), (-.002, -.010)); frame(E_, .0050, .0040, p.GOLD, cham(.4, .5), (-.004, .0085))
# the back: riveted boiler plate
s_ = np.linspace(-1, 1, 21)[None]; k = np.linspace(0, 1, 9)[:, None]; Zb = bot(s_) + (top(s_) - bot(s_)) * k; B = np.stack(np.broadcast_arrays(bx(CY + HW * s_) - .0265, CY + HW * s_, CZ + HH * Zb), -1); face(B, uvs(p.CAST, .5 + .48 * s_, .02 + .96 * k), np.broadcast_to(-X_, B.shape), "back")
back(bx, lambda z: (CY - HW * .96, CY + HW * .96), (CZ + .40, CZ - .02 - .36), -.0265, p.IRON, p.IRON, CZ); y = np.linspace(-.18, .18, 9); shield_back(CY, CZ, .094)
for sd in (1, -1): zz = np.linspace(CZ - .36, CZ + .38, 6)[1:-1]; [rivet((bx(CY + sd * HW * .90) - .0265, CY + sd * HW * .90, v), (-1, 0, 0), .0075, p.IRON, 10) for v in zz]
# ---- the fire hole: its walls, the coals
Dp = .100; ring_ = np.concatenate([In, In[:1]]); W = np.stack([on(ring_, .004), on(ring_, -.006), np.c_[0 * ring_[:, 0] + Dp, ring_]]); n = np.concatenate([0 * ring_[:, :1], ctr - ring_], 1); face(W, uvs(p.CAST, np.linspace(.02, .98, len(ring_))[None], np.array([[.0], [.001], [.012]])), np.broadcast_to(n, W.shape), "wall")
sd_ = []
for _ in range(4000):
    c = np.array([rg.uniform(CY - DW, CY + DW), rg.uniform(DZ - DH, DZ + DH)])
    if all(np.linalg.norm(c - q[:2]) > .021 for q in sd_): sd_.append(np.r_[c, rg.uniform(.013, .024), rg.uniform(-.006, .010)])
sd_ = np.array(sd_); np.save(os.path.join(SETS, "furnacedoor_n", "work", "coals.npy"), sd_)
def coal(Q): d = np.linalg.norm(Q[..., None, :] - sd_[:, :2], axis=-1); return np.max(Dp + sd_[:, 3] + np.sqrt(np.clip(sd_[:, 2] ** 2 - (d * .95) ** 2, 0, None)) * 1.05, -1)
ny, nz = 37, 53; yy = np.linspace(CY - DW, CY + DW, ny)[None]; kk = np.linspace(0, 1, nz)[:, None]; zt = DZ + np.where(True, SPR + (DH - SPR) * np.sqrt(np.clip(1 - ((yy - CY) / DW) ** 2, 0, 1)), 0); zc = (DZ - DH) + (zt - DZ + DH) * kk; Q = np.stack(np.broadcast_arrays(yy, zc), -1); C = np.stack([coal(Q), Q[..., 0], Q[..., 1]], -1); face(C, uvs(p.COAL, .02 + .96 * (yy - CY + DW) / (2 * DW), .02 + .96 * kk), np.broadcast_to(X_, C.shape), "coals")
# ---- the door's frame round the hole, two bars across, five upright, all blued
Fr = loop(on(np.concatenate([In, In[:1]]), .008)); frame(Fr, .0165, .0150, p.HEAT, cham(.30, .34), (.0085, 0)); frame(Fr, .0040, .0036, p.GOLD, cham(.4, .5), (.0210, .0100))
A_ = lambda y: DZ + SPR + (DH - SPR) * math.sqrt(max(1 - ((y - CY) / DW) ** 2, 0))
for i in range(5): y = CY + (i - 2) * .0465; z = np.linspace(DZ - DH - .008, A_(y) + .010, 13); q = np.linspace(0, 1, 13); sweep(np.c_[bx(y) + .0165 + .004 * np.sin(q * np.pi) + 0 * z, y + .0025 * np.sin(q * 5 + i * 2), z], Y_, X_, cham(.55, .55), .0078 * (1 - .10 * np.sin(q * np.pi)), .0078, p.HEAT, "bar")
for zz in (-.105, .055): y = np.linspace(-DW - .006, DW + .006, 15) + CY; C = np.c_[bx(y) + .0285, y, 0 * y + DZ + zz]; T = unit(np.gradient(C, axis=0)); sweep(C, Z_, unit(np.cross(T, Z_)) * -1, cham(.22, .45), .0115, .0045, p.HEAT, "cross"); [rivet((bx(CY + (i - 2) * .0465) + .0325, CY + (i - 2) * .0465, DZ + zz), X_, .0072, p.IRON, 10) for i in range(5)]
# ---- hinges on the one side, a latch on the other
for zz in (.075, -.135):
    y0 = CY - DW - .033; x0 = bx(y0) + .0165
    for j in range(3): turned_([(.0095, -.0118), (.0128, -.0100), (.0128, .0100), (.0095, .0118)], p.GOLD if j == 1 else p.IRON, (x0, y0, DZ + zz + (j - 1) * .0245), Z_, 1, 16)
    turned_([(.0070, .036), (.0105, .040), (.0105, .046), (.0060, .053), (0, .055)], p.GOLD, (x0, y0, DZ + zz), Z_, 1, 12); turned_([(.0070, .036), (.0105, .040), (.0105, .046), (0, .050)], p.GOLD, (x0, y0, DZ + zz), -Z_, 1, 12)
    for d, L in ((-1, .062), (1, .040)): q = np.linspace(0, 1, 9); y = y0 + d * (.006 + L * q); C = np.c_[bx(y) + (.0080 if d < 0 else .0245 - 0 * q), y, 0 * y + DZ + zz]; T = unit(np.gradient(C, axis=0)); up = unit(np.cross(T, Z_)); up *= np.sign(up[:, :1]); sweep(C, Z_, up, cham(.2, .5), .0195 * (ip(q, [0, .5, .74, .9, 1], [1, .72, 1.05, .85, .06]) if d < 0 else 1 - .3 * q), .0042, p.GOLD, "strap"); [rivet(C[j] + up[j] * .0038, up[j], .0060, p.IRON, 10) for j in ((2, 6) if d < 0 else (5,))]
y0 = CY + DW + .030; x0 = bx(y0); z0 = DZ - .030; turned_([(.0230, 0), (.0230, .010), (.0180, .014), (.0135, .015), (.0135, .024), (.0090, .029), (0, .030)], p.GOLD, (x0 + .003, y0, z0), X_, 1, 20)      # the latch: a bar on a boss, its tip in a keeper
q = np.linspace(0, 1, 9); C = np.c_[x0 + .022 - .002 * q, y0 - .056 * q + .004, z0 + .012 * q ** 2]; sweep(C, Z_, X_, cham(.3, .4), .0115 * ip(q, [0, .7, 1], [1, .8, .5]), .0045, p.HEAT, "latch"); C = np.c_[x0 + .021 + .012 * q ** 2, y0 + .0 + .012 * q, z0 - .085 * q]; sweep(C, Y_, X_, cham(.4, .4), .0080 * ip(q, [0, .5, .85, 1], [1.2, .75, 1.05, .8]), .0060, p.GOLD, "lever"); turned_([(0, -.012), (.0085, -.010), (.0118, 0), (.0085, .010), (0, .012)], p.GOLD, C[-1], Z_, 1, 14); link((x0 + .015, y0 + .010, z0 + .058), Z_, Y_, .030, .023, .0052, p.GOLD, 28); lathe([(.0105, 0), (.0105, .012), (.0065, .017), (0, .018)], p.IRON, (x0 + .002, y0 + .010, z0 + .088), X_, 12)
for e in (1, -1): sweep(np.array([(bx(CY + DW - .005) + v, CY + DW - .008, z0 + .012 + e * .0155) for v in (.018, .036)]), Y_, Z_, cham(.3, .3), .0095, .0036, p.GOLD, "keeper")
# ---- bands with big rivets, louvres
for zz, hh in ((.655, 0), (-.735, 0)):
    y = np.linspace(-.965, .965, 25) * HW + CY; C = np.c_[bx(y) + .0050, y, CZ + HH * zz + 0 * y]; T = unit(np.gradient(C, axis=0)); up = unit(np.cross(T, Z_)); up *= np.sign(up[:, :1]); sweep(C, Z_, up, [(-1, -1), (-1, .2), (-.86, 1), (-.70, 1), (-.62, .6), (.62, .6), (.70, 1), (.86, 1), (1, .2), (1, -1)], .0290, .0072, p.IRON, "band"); [rivet((bx(CY + HW * v) + .0088, CY + HW * v, CZ + HH * zz), unit(np.array([1, 1.9 * HW * v, 0])), .0118, p.IRON, 14) for v in (-.86, -.52, -.18, .18, .52, .86)]
def louvre(y, z, up, L, w):
    """a slot with the glow behind it under a pressed hood"""
    up = np.array([0, *up], float); n = unit(np.array([1, 1.9 * (y - CY), 0])); s = np.cross(n, up); c = np.array([bx(y), y, z]); q = np.linspace(-1, 1, 13)[None]; k = np.linspace(0, 1, 6)[:, None]; e = np.sqrt(np.clip(1 - np.abs(q) ** 3, 0, 1)); H = c + up * (L * q)[..., None] + s * (w * (1.05 - 2.0 * k * e))[..., None] + n * (.0010 + .0165 * np.sin(k * np.pi / 2) * e)[..., None]; face(H, uvs(p.IRON, .5 + .48 * q, .02 + .96 * k), H - c + n * .01, "hood"); lip = H[-1]; T = unit(np.gradient(lip, axis=0)); sweep(lip, s, n, cham(.4, .4), .0018, .0022, p.HEAT, "lip"); D = np.stack([lip + n * -.001, c + up * (L * q[0])[:, None] - s * (w * 1.05 * e[0])[:, None] + n * .0012]); face(D, uvs(p.LIGHT, .5 + .48 * q, np.array([[.1], [.9]])), np.broadcast_to(n - s * np.sign(w), D.shape), "slot")
for sd in (1, -1): [louvre(CY + sd * .262, CZ + HH * (.32 - .245 * i), (0, 1), .046, sd * .0165) for i in range(4)]
for i in range(5): v = i - 2; louvre(CY + v * .066, CZ + HH * (.815 - .012 * abs(v)), (0, 1), .036 - .003 * abs(v), .0140)
for y_, z_ in ((-.225, .30), (.225, .30), (-.225, -.335), (.225, -.335)): rivet((bx(CY + y_) + .001, CY + y_, CZ + z_), unit(np.array([1, 1.9 * y_, 0])), .0095, p.IRON, 12)
save(os.path.join(SETS, "furnacedoor_n", "shape"), "shield")
