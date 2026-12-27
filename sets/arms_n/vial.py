"""Blender (headless): the Spore Vial in the chosen look, made finer: a glass with swirling spores, wax and cork, root claws, a frill, a stalk with its creeper, little shelves, a puffball for a foot.
Size and grip as before. -> vial_n/shape/glb/wand.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from first import *  # noqa
begin_(); S.p = NS(S1=p.CORD, S2=p.TUSK, S3=p.HIDE); q = np.random.default_rng(8)
z = np.linspace(-.115, .352, 44); C = np.stack([.0022 * np.sin(z * 24), .0022 * np.cos(z * 20), z], -1); stem(C, .0150 * ip(z, [-.115, -.10, .09, .22, .30, .335, .352], [1.15, 1.0, .92, .95, 1.25, 2.0, 1.75]), p.TUSK, 2, 13, 4, 7., .06)
for ph, r_, z0, z1 in ((.4, .0082, .082, .330), (3.3, .0048, .090, .300)): m = np.linspace(0, 1, 40); an = ph + m * 8.6; rr = .0168 + .0030 * m ** 3; K = np.stack([rr * np.cos(an), rr * np.sin(an), z0 + (z1 - z0) * m], -1); knobby(K, r_ * ip(m, [0, .1, .8, 1], [.6, 1, .95, .4]), p.TUSK, q, 9, .2, .9, .92, .035, lumps=.5)
for zc, A, R in ((.128, 3.9, .0190), (.176, .4, .0215), (.222, 2.9, .0200), (.262, 5.0, .0230)): o = np.array([math.cos(A), math.sin(A), 0]); shelf(o * .0145 + Z_ * zc, o, Z_ - o * .12, R, R * .34, R * .60, int(zc * 900), 1.75, 9, lip=.0014, under=.0014)
wound(-.108, .078, .0182, 1.0, p.HIDE, p.CORD, .0155, .0014, 0, 14); [rope(np.stack([.0196 * np.cos(a), .0196 * np.sin(a), z0 + .0034 * a / TAU], -1), .0020, 6, p.CORD) for a in [np.linspace(0, TAU * 3, 49)] for z0 in (-.112, .073)]
# ---- the foot: a puffball with warts and its star
nz, na = 22, 40; t = np.linspace(-np.pi / 2, np.pi / 2, nz); a = np.linspace(0, TAU, na + 1); lob = 1 + .035 * np.cos(a[None] * 6) * np.cos(t)[:, None] ** .5; R = .0365 * np.cos(t)[:, None] * lob; G = np.stack([R * np.cos(a), R * np.sin(a), np.broadcast_to(-.1385 + .0315 * np.sin(t)[:, None], R.shape)], -1); face(G, uvs(p.TUSK, .02 + .96 * a[None] / TAU, np.linspace(.02, .98, nz)[:, None]), G - [0, 0, -.1385], "puffball")
for i in range(34):
    x = 1 - 2 * (i + .5) / 34; A = i * 2.39996; o = np.array([math.sqrt(1 - x * x) * math.cos(A), math.sqrt(1 - x * x) * math.sin(A), x])
    if x < .80: lathe([(.0030, -.0008), (.0022, .0012), (0, .0026)], p.CHITIN, np.array([0, 0, -.1385]) + o * [.0362, .0362, .0312], o, 6, "wart")
for i in range(7): A = TAU * i / 7; o = np.array([math.cos(A), math.sin(A), 0]); K = np.array([o * .012 + Z_ * -.1055, o * .026 + Z_ * -.1085, o * .0362 + Z_ * -.1180, o * .0385 + Z_ * -.1290]); T = unit(np.gradient(K, axis=0)); s = np.cross(o, Z_); sweep(K, s + 0 * K, np.cross(s, T), cham(.5, .5), np.array([.0100, .0095, .0062, .0008]), np.array([.0022, .0024, .0020, .0008]), p.CHITIN, "star")
# ---- the frill, the vial, wax, cork
a = np.linspace(0, TAU, 73); rows = []
for k_, (r_, h_, w_) in enumerate(((.0225, .3370, 0), (.0275, .3350, .3), (.0315, .3310, .7), (.0335, .3255, 1.))): rows.append(np.stack([(r_ + .0022 * w_ * np.cos(a * 9)) * np.cos(a), (r_ + .0022 * w_ * np.cos(a * 9)) * np.sin(a), h_ + .0048 * w_ * np.sin(a * 9)], -1))
G = np.stack(rows); [face(G + Z_ * y * .0011, uvs(p.ROSE, .02 + .96 * a[None] / TAU, np.linspace(.02, .98, 4)[:, None]), (Z_ + unit(G * [1, 1, 0]) * .5) * y, "frill") for y in (1, -1)]
lathe([(.0120, .3500), (.0215, .3520), (.0262, .3580), (.0280, .3660), (.0284, .3800), (.0284, .4300), (.0278, .4420), (.0252, .4510), (.0210, .4560), (.0195, .4600)], p.CORE, seg=36, part="vial"); lathe([(.0200, .4585), (.0236, .4600), (.0245, .4630), (.0236, .4660), (.0212, .4672)], p.PANE, seg=30, part="lip")
an = np.linspace(0, TAU, 49); dr = .0045 + .0100 * np.clip(np.sin(an * 3.5 + .4) * np.sin(an * 2 + 1.), 0, 1) ** 1.2; dr[-1] = dr[0]; rows = [np.stack([r_ * np.cos(an), r_ * np.sin(an), h_ - f_ * dr], -1) for r_, h_, f_ in ((.0195, .4790, 0), (.0232, .4775, 0), (.0252, .4720, 0), (.0258, .4660, .3), (.0258, .4640, .8), (.0246, .4630, 1.))]; G = np.stack(rows); face(G, uvs(p.ROSE, .02 + .96 * an[None] / TAU, np.linspace(.98, .02, 6)[:, None]), G * [1, 1, 0] + Z_ * .004, "wax")
collar([(.0190, .4770), (.0232, .4785), (.0246, .4830), (.0256, .5060), (.0248, .5110), (.0225, .5130), (.0100, .5138), (0, .5140)], place=p.FAN, seg=26); a = np.linspace(0, TAU * 3, 73); rope(np.stack([.0268 * np.cos(a), .0268 * np.sin(a), .4835 + .0036 * a / TAU], -1), .0020, 6, p.CORD)
for A, L, r_ in ((.0, .021, .0150), (2.2, .012, .0085), (4.1, .009, .0065)): o = np.array([math.cos(A), math.sin(A), 0]); K = curve(np.array([o * .009 * (A > 0) + Z_ * .512, o * (.002 + .010 * (A > 0)) + Z_ * (.513 + L * .6), o * (.004 + .012 * (A > 0)) + Z_ * (.513 + L)]), 8); knobby(K, np.full(8, r_ * .24), p.TUSK, q, 9, .2, .6, 1., .05, True, False); shelf(K[-1] - Z_ * .001, o, Z_ + o * .22, r_, r_ * .62, r_ * .45, int(A * 9), np.pi, 11, lip=.0013, under=.0012)
# ---- the root claws
for i in range(6):
    A = TAU * i / 6 + .2; o = np.array([math.cos(A), math.sin(A), 0]); s = np.cross(o, Z_); w = q.uniform(-.0035, .0035, 3); K = curve(np.array([o * .017 + Z_ * .318, o * .0290 + Z_ * .3440, o * .0480 + s * w[0] + Z_ * .3760, o * .0540 + s * w[1] + Z_ * .4140, o * .0460 + s * w[2] + Z_ * .4520, o * .0325 + Z_ * .4800]), 22); knobby(K, .0076 * ip(np.linspace(0, 1, 22), [0, .15, .4, .75, 1], [.8, 1.05, .95, .62, .20]), p.HAFT, q, 10, 0, 1, .9, .075, lumps=.9)
    k_ = 9 + i % 3; L = curve(np.array([K[k_], K[k_] + o * .0035 + s * .007 * (-1) ** i + Z_ * .008, K[k_] + o * .0030 + s * .013 * (-1) ** i + Z_ * .020]), 7); knobby(L, .0036 * np.linspace(1, .3, 7), p.HAFT, q, 7, .4, 1, .9, .06)
save(os.path.join(SETS, "vial_n", "shape"), "wand")
