"""Blender (headless): the Emberforged hammer, made anew: an anvil on a haft: a block of cast iron with a waist and a hardened face, a horn at the other end, coals behind bars in its belly, straps and wedges.
Size, grip and what hangs from it as before. -> anvil_n/shape/glb/hammer.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from late import *  # noqa
begin_(); S.p = NS(S1=p.IRON, S2=p.TUSK, S3=p.HIDE); zc = .566
def block(ys, hx, hz, z0, place, part="block", ch=.24): ys = np.asarray(ys, float); C = np.stack([0 * ys, ys, np.broadcast_to(np.asarray(z0, float), ys.shape)], -1); sweep(C, X_, Z_, cham(ch, ch), np.asarray(hx, float), np.asarray(hz, float), place, part)
# ---- the head: face, neck, belly, shoulder, horn
block([-.183, -.180, -.168, -.150, -.146], [.0520, .0560, .0575, .0560, .0520], [.0760, .0810, .0830, .0810, .0760], zc, p.STEEL, "face", .20); block([-.150, -.140, -.124, -.104, -.092], [.0540, .0530, .0465, .0430, .0430], [.0770, .0750, .0680, .0640, .0630], zc, p.CAST, "neck", .22)
block([-.098, -.092, -.084, .046, .054, .060], [.0440, .0480, .0500, .0500, .0480, .0440], [.0640, .0690, .0715, .0715, .0690, .0640], zc, p.CAST, "belly", .20); block([.056, .066, .080, .094, .100], [.0450, .0520, .0545, .0520, .0480], [.0650, .0730, .0760, .0730, .0680], zc, p.IRON, "shoulder", .24)
H = curve(np.array([(0, .094, .5720), (0, .130, .5740), (0, .175, .5660), (0, .220, .5420), (0, .256, .5080), (0, .2820, .4720)]), 34); T = unit(np.gradient(H, axis=0)); m = np.linspace(0, 1, 34); R = .0560 * np.clip(1 - m, 0, 1) ** .72 + .0012; e = np.cross(T, X_); a = np.linspace(0, TAU, 23); s8 = lambda x: np.sign(x) * np.abs(x) ** .82; G = H[:, None] + e[:, None] * (R[:, None] * 1.12 * s8(np.sin(a)))[..., None] + X_ * (R[:, None] * .84 * s8(np.cos(a)))[..., None]; face(G, uvs(p.TUSK, .02 + .96 * a[None] / TAU, .02 + .96 * m[:, None]), G - H[:, None], "horn")
def strap(y, hx, hz, w, t):
    q = np.array([(1, -.8), (1, .8), (.8, 1), (-.8, 1), (-1, .8), (-1, -.8), (-.8, -1), (.8, -1)]) * [hx + t * .1, hz + t * .1]
    for i in range(8): A, B = q[i], q[(i + 1) % 8]; d = unit(B - A); P = A - d * t * .15 + (B - A + d * t * .3) * np.linspace(0, 1, 7)[:, None]; P = np.stack([P[:, 0], 0 * P[:, 0] + y, zc + P[:, 1]], -1); D3 = np.array([d[0], 0, d[1]]); n = np.cross(D3, Y_); n = n * np.sign(n @ np.array([A[0] + B[0], 0, A[1] + B[1]])); sweep(P, Y_, n, cham(.3, .5), np.full(7, w), np.full(7, t), p.GOLD, "strap")
strap(-.0800, .0500, .0712, .0085, .0040); strap(.0430, .0500, .0712, .0085, .0040)
for x in (1, -1):
    for y in (-.0800, .0430): [lathe([(.0062, -.001), (.0058, .0026), (.0032, .0046), (0, .0050)], p.GOLD, (x * .0550, y, zc + dz), (x, 0, 0), 8, "rivet") for dz in (-.042, .042)]
    # the belly's window: a frame, coals behind three bars
    y0, y1, z0, z1 = -.058, .021, zc - .040, zc + .040; gy, gz = np.meshgrid(np.linspace(y0, y1, 11), np.linspace(z0, z1, 11), indexing="ij"); rr = np.random.default_rng(3); G = np.stack([x * (.0536 + .0022 * np.sin(gy * 260) * np.sin(gz * 240)), gy, gz], -1); face(G, uvs(p.CORE, np.linspace(.02, .98, 11)[:, None], np.linspace(.02, .98, 11)[None]), X_ * x + 0 * G, "coals")
    F_ = np.array([(y0, z0), (y1, z0), (y1, z1), (y0, z1)])
    for i in range(4): A, B = F_[i], F_[(i + 1) % 4]; d = unit(np.r_[0, B - A]); P = np.r_[x * .0555, A] - d * .0065 + (np.r_[0, B - A] + d * .013) * np.linspace(0, 1, 9)[:, None]; sweep(P, np.cross(d, X_), X_, cham(.35, .4), np.full(9, .0065), np.full(9, .0068), p.GOLD, "frame"); lathe([(.0036, 0), (.0030, .0016), (0, .0024)], p.GOLD, np.r_[x * .0620, A], X_ * x, 8, "rivet")
    for f in (.25, .5, .75): y = y0 + (y1 - y0) * f; k = np.linspace(-1, 1, 7); P = np.stack([x * (.0580 + .0045 * (1 - k ** 2)), 0 * k + y, zc + .0405 * k], -1); tw = k * 3.2; sweep(P, Y_ * np.cos(tw)[:, None] + X_ * np.sin(tw)[:, None], X_ * np.cos(tw)[:, None] - Y_ * np.sin(tw)[:, None], cham(.2, .2), np.full(7, .0031), np.full(7, .0031), p.IRON, "bar")
# ---- the haft comes through: an iron shoe below, wedges and a cap above
collar([(.0165, .470), (.0250, .473), (.0315, .480), (.0330, .489), (.0310, .497)], place=p.GOLD, seg=20); collar([(.0300, .634), (.0320, .641), (.0300, .649), (.0240, .654), (.0225, .658), (.0225, .664), (.0275, .669), (.0300, .676), (.0290, .683), (.0230, .688), (0, .689)], place=p.GOLD, seg=20)
for A in np.linspace(0, TAU, 7)[:-1]: o = np.array([math.cos(A), math.sin(A), 0]); lathe([(.0030, 0), (.0024, .0016), (0, .0024)], p.GOLD, o * .0325 + Z_ * .489, o, 7, "rivet")
pole(.098, .478, .0160, p.HAFT, 40, 0.); wound(-.118, .098, .0190, 1.04, p.HIDE, p.IRON, .0170, .0018, 0, 14); [collar([(.0165, z - .0090), (.0230, z - .0075), (.0250, z), (.0230, z + .0075), (.0165, z + .0090)], place=p.IRON, seg=18) for z in (-.122, .108, .206)]
collar([(.0165, .4000), (.0215, .4015), (.0240, .4100), (.0215, .4185), (.0165, .4200)], place=p.IRON, seg=18); a = np.linspace(0, TAU * 6, 97); rope(np.stack([.0182 * np.cos(a), .0182 * np.sin(a), .140 + .0048 * a / TAU], -1), .0023, 6, p.ROPE)
for A in (0, np.pi / 2, np.pi, -np.pi / 2): o = np.array([math.cos(A), math.sin(A), 0]); P = np.stack([o * .0168 + Z_ * z for z in (.418, .430, .455, .478)]); sweep(P, np.cross(o, Z_), o, cham(.4, .5), np.array([.0070, .0060, .0060, .0080]), np.full(4, .0030), p.IRON, "langet")
collar([(0, -.2120), (.0140, -.2105), (.0240, -.2040), (.0295, -.1930), (.0300, -.1800), (.0270, -.1680), (.0210, -.1600), (.0195, -.1560), (.0230, -.1500), (.0230, -.1420), (.0190, -.1330)], place=p.IRON, seg=22)
join("anvil_n", "hammer", "shift_soft/glb/hammer.glb", dict(CAST=gp.M1, HIDE=gp.M2, IRON=gp.S1, TUSK=gp.S2, CORD=gp.S3, LIGHT=gp.S5))
