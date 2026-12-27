"""Blender (headless): the Sunlily Augur's staff, made anew in the wand's language: a great double lily that nods on its stalk, broad and narrow petals that curl back, long stamens that carry a
ring of gold and light, a haft with a climbing stem, leaves with a fold, seed lanterns on cords. Length, grip and chains as before. -> lilystaff_n/shape/glb/staff.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from swing import *  # noqa
from kit3 import shaft
begin_(); S.p = NS(S1=p.GOLD, S2=p.HAFT, S3=p.HIDE); hung("lilystaff_n", "staff"); sway = lambda z: .008 * math.sin(z * 3.1)
shaft(-.615, .505, .0136, p.HAFT, .008, .0009, 1.0); wound(-.103, .103, .0160, 1.0, p.HIDE, p.GOLD, .0140, .0015, .008, 14)
for z in (-.110, .110): turned_([(.0140, z - .0075), (.0190, z - .0055), (.0205, z), (.0190, z + .0055), (.0140, z + .0075)], p.GOLD, (0, sway(z), 0), seg=20)
f0 = np.array([0, sway(-.63), 0]); turned_([(0, -.740), (.0050, -.722), (.0072, -.706), (.0125, -.676), (.0185, -.654), (.0195, -.646), (.0160, -.640), (.0160, -.634), (.0190, -.628), (.0190, -.618), (.0165, -.612), (.0140, -.600)], p.GOLD, f0, seg=16)
for i in range(5): A = TAU * i / 5; d = np.array([math.cos(A), math.sin(A), 0]); q = np.linspace(0, 1, 9); C = f0 + d * ip(q, [0, .3, 1], [.0165, .0172, .0160])[:, None] + Z_ * (-.612 + .060 * q)[:, None]; sweep(C, np.cross(Z_, d), d, cham(.4, .5), .0075 * np.sin(np.pi * np.clip(.25 + .75 * q, 0, 1)) ** .8 + .0003, .0014, p.GOLD, "sepal")
# ---- the stalk turns over into the flower
F_ = unit(np.array([0, -.62, .80])); e1 = X_; e2 = unit(np.cross(F_, e1)); c = np.array([0, .008 * math.sin(.52 * 3.1), .520]); b = c + Z_ * .040; neck = curve(np.array([[0, sway(.47), .470], [0, sway(.50), .502], c + [0, .003, .012], b + F_ * -.006, b + F_ * .010]), 13); T = unit(np.gradient(neck, axis=0)); sweep(neck, X_, np.cross(T, X_), [(math.cos(x), math.sin(x)) for x in np.linspace(0, TAU, 17)[:-1]], ip(np.linspace(0, 1, 13), [0, .35, .6, .8, 1], [.0145, .0150, .0165, .0200, .0215]), ip(np.linspace(0, 1, 13), [0, .35, .6, .8, 1], [.0145, .0150, .0165, .0200, .0215]), p.LEAF, "neck", hard=False)
turned_([(.0150, -.036), (.0205, -.032), (.0215, -.026), (.0165, -.020), (.0165, -.014), (.0300, -.004), (.0355, .004), (.0355, .009), (.0300, .012), (.0160, .010)], p.GOLD, c, seg=22)


def petal(o0, F, A, L, W, k_open, seed, r0=.020):
    """one petal: up the throat, out, over and back; k along, s across"""
    q = np.random.default_rng(seed); nk, ns = 27, 13; k = np.linspace(0, 1, nk); s = np.linspace(-1, 1, ns); bend = ip(k, [0, .16, .38, .62, .82, 1], np.radians(k_open)) + q.normal(0, .05); st_ = L / (nk - 1); r = r0 + np.r_[0, np.cumsum(np.sin((bend[1:] + bend[:-1]) / 2) * st_)]; z = np.r_[0, np.cumsum(np.cos((bend[1:] + bend[:-1]) / 2) * st_)]
    d, t = e1 * math.cos(A) + e2 * math.sin(A), -e1 * math.sin(A) + e2 * math.cos(A); N_ = np.stack([-np.cos(bend), np.sin(bend)], -1); w = W * ip(k, [0, .10, .30, .55, .75, .90, .97, 1], [.36, .46, .80, 1.0, .86, .46, .18, .02]); cup = ip(k, [0, .3, .6, 1], [.55, .42, .20, .05])
    ruf = .0055 * np.sin(k * 24 + q.uniform(0, 6))[:, None] * np.abs(s) ** 3 * np.clip(k * 2 - .4, 0, 1)[:, None] * np.sign(s); fur = -.0034 * np.exp(-(s / .10) ** 2)[None] * np.clip(1.2 - k, 0, 1)[:, None] + .0021 * np.exp(-((np.abs(s) - .26) / .12) ** 2)[None] * np.clip(1.1 - k, 0, 1)[:, None]; up = cup[:, None] * w[:, None] * np.abs(s) ** 1.8 + ruf + fur
    C = o0 + d * r[:, None] + F * z[:, None]; n3 = d * N_[:, :1] + F * N_[:, 1:]; tw = q.normal(0, .10) * k; G = C[:, None] + t * (w[:, None] * s)[..., None] + n3[:, None] * (up + w[:, None] * s * tw[:, None])[..., None]; nn = np.broadcast_to(n3[:, None], G.shape); th = .0016 * (1 - .7 * np.abs(s) ** 4)[None, :, None] * np.clip((1 - k) * 8, .2, 1)[:, None, None]
    face(G + nn * th, uvs(p.PETAL, .5 + .48 * s[None], .02 + .46 * k[:, None]), nn, "petal"); rib = .0024 * np.exp(-(s / .08) ** 2)[None, :, None] * np.clip(1.1 - k, 0, 1)[:, None, None]; face(G - nn * (th + rib), uvs(p.PETAL, .5 + .48 * s[None], .52 + .46 * k[:, None]), -nn, "petal")


for i in range(6): petal(b, F_, TAU * i / 6 + .26, .292, .0540, [14, 26, 50, 78, 112, 168], 5 + i, .0205)
for i in range(6): petal(b + F_ * .010, F_, TAU * (i + .5) / 6 + .26, .226, .0400, [10, 18, 36, 58, 92, 150], 25 + i, .0165)
# ---- light in the throat, the pistil, six short stamens and six long ones that carry the ring
turned_([(.0185, .004), (.0195, .018), (.0165, .036), (.0095, .052), (0, .060)], p.LIGHT, b, F_, seg=18); O = b + F_ * .120; RR = .254; SQ8 = cham(.5, .5)
def anther(at, m, up_, L, r, pl=None): q = np.linspace(-1, 1, 9); s = unit(np.cross(m, up_)); loft(at + m * (L * q)[:, None] - up_ * (L * .22 * q ** 2)[:, None], np.cross(m, s), s, r * np.clip(1 - q ** 4, .1, 1), r * .85 * np.clip(1 - q ** 4, .1, 1), pl or p.STAMEN, "anther", 1, 8)
for i in range(6):
    A = TAU * i / 6 + .26 + TAU / 12; d = e1 * math.cos(A) + e2 * math.sin(A); k = np.linspace(0, 1, 11); C = b + d * (.011 + .046 * k ** 2)[:, None] + F_ * (.026 + (.150 + .012 * (i % 2)) * k)[:, None]; T = unit(np.gradient(C, axis=0)); s = np.cross(F_, d); sweep(C, s, np.cross(T, s), SQ8, .0021 * (1.3 - .5 * k), .0021 * (1.3 - .5 * k), p.STAMEN, "thread", hard=False, v=(.52, .98)); anther(C[-1], unit(T[-1] * .25 + d + F_ * .1 * (-1) ** i), T[-1], .0165, .0050)
    A = TAU * i / 6 + .26 + TAU / 12 + .16; d = e1 * math.cos(A) + e2 * math.sin(A); k = np.linspace(0, 1, 21); C = curve(np.array([b + d * .012 + F_ * .030, b + d * .040 + F_ * .110, b + d * .120 + F_ * .172, b + d * .205 + F_ * .160, O + d * (RR - .004)]), 21); T = unit(np.gradient(C, axis=0)); s = np.cross(F_, d); sweep(C, s, np.cross(T, s), SQ8, .0026 * (1.25 - .45 * k), .0026 * (1.25 - .45 * k), p.GOLD, "ray", hard=False); turned_([(.0036, -.012), (.0072, -.0095), (.0088, -.004), (.0088, .004), (.0072, .0095), (.0036, .012)], p.GOLD, O + d * RR, s, seg=12); turned_([(.0052, .0075), (.0058, .0100), (.0036, .0130), (0, .0140)], p.LIGHT, O + d * RR, d, seg=12)
k = np.linspace(0, 1, 13); C = b + F_ * (.030 + .190 * k)[:, None] + e2 * (.006 * np.sin(k * 2.4))[:, None]; sweep(C, e1, e2, SQ8, .0030 + 0 * k, .0030 + 0 * k, p.LEAF, "pistil", hard=False)
for i in range(3): A = TAU * i / 3; d = e1 * math.cos(A) + e2 * math.sin(A); turned_([(0, -.0066), (.0045, -.0042), (.0060, 0), (.0045, .0042), (0, .0063)], p.LEAF, C[-1] + d * .0045 + F_ * .0015, unit(d * .5 + F_), 1, 10)
# the ring: gold, square in section, a line of light let into its front and small rays outside
a = np.linspace(0, TAU, 97); o = e1 * np.cos(a)[:, None] + e2 * np.sin(a)[:, None]; L = O + o * RR; sweep(L, o, np.broadcast_to(F_, L.shape), cham(.4, .4), .0052, .0036, p.GOLD, "ring", caps=False); [face(off(np.stack([L + o * -.0022 + F_ * (y * .0040), L + F_ * (y * .0048), L + o * .0022 + F_ * (y * .0040)], 1)), uvs(p.LIGHT, np.array([[.2, .5, .8]]), .02 + .96 * a[:, None] / TAU), np.broadcast_to(F_ * y, (97, 3, 3)), "line") for y in (1, -1)]
# ---- the climbing stem, leaves, buds
q = np.linspace(0, 1, 86); zz = .120 + .365 * q; an = q * 21.0; R_ = .0163; C = np.stack([R_ * np.cos(an), R_ * np.sin(an) + np.array([sway(z) for z in zz]), zz], -1); T = unit(np.gradient(C, axis=0)); o = np.stack([np.cos(an), np.sin(an), 0 * an], -1); sweep(C, o, np.cross(T, o), SQ8, .0033 * (1.1 - .3 * q), .0033 * (1.1 - .3 * q), p.LEAF, "vine", hard=False)
def leaf(z, A, L, W, droop, seed, lift=22, at=None, r0=.0145):
    d = np.array([math.cos(A), math.sin(A), 0]); t = np.array([-math.sin(A), math.cos(A), 0]); k = np.linspace(0, 1, 15); bb = np.radians(lift) + np.radians(droop) * k ** 1.4; r = r0 + np.r_[0, np.cumsum(np.sin(bb[1:]) * L / 14)]; zz = z + np.r_[0, np.cumsum(np.cos(bb[1:]) * L / 14)]; C = (np.array([0, sway(z), 0]) if at is None else at) + d * r[:, None] + Z_ * zz[:, None]; n = d * -np.cos(bb)[:, None] + Z_ * np.sin(bb)[:, None]; w = W * np.sin(np.pi * np.clip(.10 + .90 * k, 0, 1)) ** .75 + .0004; s = np.linspace(-1, 1, 7); G = C[:, None] + t * (w[:, None] * s)[..., None] + n[:, None] * (w[:, None] * .45 * np.abs(s) ** 1.3 + .0022 * np.sin(k * 15 + seed)[:, None] * np.abs(s) ** 2)[..., None]; nn = np.broadcast_to(n[:, None], G.shape)
    for y in (1, -1): face(G + nn * .0008 * y, uvs(p.LEAF, .5 + .48 * s[None], .02 + .96 * k[:, None]), nn * y, "leaf")
for i, (z, A, L_, W, dr) in enumerate(((.150, .4, .120, .0145, 80), (.205, 2.7, .130, .0155, 95), (.262, 4.7, .118, .0142, 82), (.318, 1.1, .124, .0150, 98), (.372, 3.3, .104, .0130, 85), (.424, 5.5, .096, .0124, 100))): leaf(z, A, L_, W, dr, i)
for i in range(6): leaf(.488, TAU * i / 6 + .5, .060, .0100, 105, 9 + i, r0=.0150)
for z, A, s_ in ((.235, 3.9, 1.), (.345, .1, .85)):
    d = np.array([math.cos(A), math.sin(A), 0]); k = np.linspace(0, 1, 9); C = np.array([0, sway(z), z]) + d * (.013 + .034 * k ** .8)[:, None] * s_ + Z_ * (.060 * k * s_)[:, None]; sweep(C, Z_, np.cross(d, Z_), SQ8, .0025 + 0 * k, .0025 + 0 * k, p.LEAF, "stalk", hard=False); b_ = C[-1]; dd = unit(d * .5 + Z_); a = np.linspace(0, TAU, 19)[None]; k = np.linspace(0, 1, 9)[:, None]; u1 = unit(np.cross(dd, X_)); u2 = np.cross(dd, u1); R2 = .0125 * s_ * np.sin(np.pi * np.clip(.13 + .85 * k, 0, 1)) ** .7 * (1 + .10 * np.cos(3 * a)); G = b_ + dd * (.050 * k * s_)[..., None] - dd * .004 + u1 * (R2 * np.cos(a))[..., None] + u2 * (R2 * np.sin(a))[..., None]; face(G, uvs(p.PETAL, .02 + .96 * a / TAU, .55 + .35 * k), G - b_ - dd * (.050 * k * s_)[..., None], "bud")
# ---- seed lanterns on their cords
for a_, ln in ((.2, .17), (2.0, .27), (3.4, .21), (4.9, .32)):
    d = np.array([math.cos(a_), math.sin(a_), 0]); b0 = c + d * .034 + Z_ * .006; ring(b0 + d * .0012, np.cross(d, Z_), .0052, .0014, p.GOLD, n=13, sides=5)
    def pod(P, d=d):
        q_ = unit(P[-1] - P[0]); e = P[-1]; rope(np.linspace(P[0] - q_ * .002 + d * .0045, e, 13), .0021, 6, p.CORD, 2); turned_([(.0030, -.006), (.0060, -.004), (.0060, .001), (.0110, .007), (.0128, .013), (.0118, .017)], p.GOLD, e, q_, seg=14); turned_([(.0105, .012), (.0142, .024), (.0146, .033), (.0118, .046), (.0060, .057), (0, .062)], p.LIGHT, e, q_, seg=14); u1 = unit(np.cross(q_, X_)); u2 = np.cross(q_, u1)
        for i in range(5): A = TAU * i / 5; o = u1 * math.cos(A) + u2 * math.sin(A); k = np.linspace(0, 1, 9); C = e + q_ * (.010 + .058 * k)[:, None] + o * ip(k, [0, .25, .45, .8, 1], [.0118, .0155, .0156, .0095, .0060])[:, None]; T = unit(np.gradient(C, axis=0)); s = np.cross(q_, o); sweep(C, s, np.cross(T, s), cham(.4, .5), .0036 * np.sin(np.pi * np.clip(.2 + .8 * k, 0, 1)) ** .8 + .0003, .0010, p.LEAF, "sepal")
    soft.swing(b0, -Z_ + d * .05, ln, 4, pod, joint=2)
done_("lilystaff_n", "staff")
