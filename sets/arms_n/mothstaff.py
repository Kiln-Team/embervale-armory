"""Blender (headless): the Lantern-Moth Oracle's staff, made anew: a pole of three grown strands, a brass lantern with a moth of light in it, the four wings and long tails of a luna moth behind it,
feathered feelers, a ruff of fur, cocoons that glow. Length and grip as before. -> moth_n/shape/glb/staff.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mothkit import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.HAFT, S3=p.HIDE); sway = lambda z: (.008 * np.sin(z * 6.0), .004 * np.sin((z + .4) * 6.0)); at_ = lambda z: np.array([*sway(z), z])
twisted(-.640, .520, lambda z: .0142 + .0016 * np.sin(z * 9 + 1) + .0010 * np.sin(z * 23), 5.5, sway); wound(-.103, .103, .0168, 1.0, p.HIDE, p.GOLD, .0140, .0015, 0, 14) if 0 else None
z = np.linspace(-.104, .104, 15)                                    # the wrap follows the bent pole: turns of cloth, one over the edge of the last
an = np.linspace(-TAU, TAU * 15.2, 330); zz = np.clip(-.104 + .208 * an / (TAU * 14.2), -.104, .104); prof = ((-.10, -.0012), (.04, 0), (.45, .0012), (.90, .0016), (1.02, .0009), (1.04, -.0010)); P = np.stack([np.stack([sway(np.clip(zz + .0146 * v, -.104, .104))[0] + (.0170 + h) * np.cos(an), sway(np.clip(zz + .0146 * v, -.104, .104))[1] + (.0170 + h) * np.sin(an), np.clip(zz + .0146 * v, -.104, .104)], -1) for v, h in prof], 1); ctr = np.stack([*sway(zz), zz], -1); vv = (an / TAU + 1) * .55 % 2; vv = np.where(vv < 1, vv, 2 - vv); face(P, uvs(p.HIDE, np.linspace(.05, .95, 6)[None], .03 + .94 * vv[:, None]), P - ctr[:, None], "grip")
for z in (-.110, .110): turned_([(.0150, -.0075), (.0200, -.0055), (.0215, 0), (.0200, .0055), (.0150, .0075)], p.GOLD, at_(z), seg=20)
q = np.linspace(0, 1, 100)
for z0, z1, tn, f in ((-.590, -.130, 2.6, 0.), (.130, .480, 2.2, 2.)):   # a brass tendril with small leaves
    zz = z0 + (z1 - z0) * q[:58] / q[57]; x = (zz - z0) / (z1 - z0) * tn * TAU + f; sx, sy = sway(zz); C = np.stack([sx + .0178 * np.cos(x), sy + .0178 * np.sin(x), zz], -1); T = unit(np.gradient(C, axis=0)); o = np.stack([np.cos(x), np.sin(x), 0 * x], -1); sweep(C, np.cross(T, o), o, RND, .0026, .0022, p.GOLD, "vine", hard=False)
    for i in range(5, 56, 9): s = (-1) ** i; k = np.linspace(0, 1, 7); d = unit(T[i] + np.cross(o[i], T[i]) * s * .9); L = C[i] + d * (.024 * k)[:, None] + o[i] * (.0040 * np.sin(k * 2.6))[:, None]; from_ = .0060 * np.sin(np.pi * np.clip(.08 + .92 * k, 0, 1)) ** .8 + .0003; sweep(L, np.cross(o[i], d), o[i], cham(.4, .5), from_, .0009, p.GOLD, "leaf", caps=False)
turned_([(0, -.720), (.0045, -.704), (.0070, -.690), (.0125, -.662), (.0185, -.648), (.0195, -.640), (.0160, -.634), (.0160, -.628), (.0190, -.623), (.0190, -.610), (.0150, -.602)], p.GOLD, (*sway(-.64), 0), seg=16)
# ---- the lantern
c = np.array([sway(.62)[0], 0, .655]); T_ = lambda rows, k=p.GOLD, seg=24, **a: turned_(rows, k, c, seg=seg, **a)
T_([(.0150, -.170), (.0230, -.164), (.0245, -.157), (.0190, -.148), (.0180, -.140), (.0260, -.126), (.0420, -.114), (.0580, -.108), (.0625, -.103), (.0625, -.096), (.0585, -.0935), (.0200, -.0930), (.0120, -.0900), (.0100, -.080), (0, -.078)])
T_([(.0560, .0810), (.0615, .0820), (.0625, .0880), (.0585, .0920), (.0470, .1000), (.0300, .1080), (.0200, .1180), (.0145, .1300), (.0165, .1340), (.0165, .1380), (.0100, .1430), (.0070, .1500), (0, .1510)]); T_([(.0560, .0810), (.0300, .0880), (0, .0900)][::-1])
for i in range(8):
    a = i * math.pi / 4 + .39; d = np.array([math.cos(a), math.sin(a), 0]); q = np.linspace(-1, 1, 17); r = .0555 + .0255 * (1 - q ** 2) ** .8; C = c + d * r[:, None] + Z_ * (.0900 * q - .0050)[:, None]; T = unit(np.gradient(C, axis=0)); s = np.cross(Z_, d); sweep(C, s, np.cross(T, s), cham(.35, .5), .0036 * (1 + .35 * np.abs(q) ** 3), .0022, p.GOLD, "rib"); q = np.linspace(0, 1, 11); b = c + d * .0590 + Z_ * .0905; C = b + d * (.0170 * np.sin(q * 2.9))[:, None] + Z_ * (.0230 * q ** 1.2 - .0045)[:, None]; T = unit(np.gradient(C, axis=0)); sweep(C, s, np.cross(T, s), cham(.35, .5), .0040 * (1 - .75 * q), .0017 * (1 - .5 * q), p.GOLD, "crest")
for z_, r in ((-.040, .0775), (.030, .0785)): t = np.linspace(0, TAU, 65); o = np.stack([np.cos(t), np.sin(t), 0 * t], -1); sweep(c + o * r + Z_ * z_, Z_, o, cham(.3, .5), .0032, .0016, p.GOLD, "hoop", caps=False)
t = np.linspace(0, TAU, 29); C = c + np.stack([.0175 * np.cos(t), 0 * t, .1660 + .0175 * np.sin(t)], -1); sweep(C, unit(C - c - Z_ * .166), Y_, RND, .0034, .0034, p.GOLD, "ring", caps=False, hard=False)
# ---- the moth of light on its perch: a furred body in rings, small wings
q = np.linspace(-1, 1, 9); sweep(c + np.stack([.052 * q, .004 * np.sin(q * 4), -.052 + .006 * q ** 2], -1), Z_, Y_, RND, .0030 * (1.15 - .4 * np.abs(q)), .0030 * (1.15 - .4 * np.abs(q)), p.HAFT, "perch", hard=False); [turned_([(.0032, -.002), (.0048, 0), (.0032, .002)], p.GOLD, c + np.array([x * .052, 0, -.046]), X_, seg=8) for x in (1, -1)]
b = c + np.array([0, -.004, -.006]); k = np.linspace(0, 1, 29); rb = .0125 * ip(k, [0, .10, .30, .52, .60, .72, .84, .93, 1], [.10, .52, .86, .92, .62, 1.05, .66, .62, .05]) * (1 + .07 * np.sin(k * 60)); a = np.linspace(0, TAU, 15); Q = b + Z_ * (-.047 + .080 * k)[:, None]; G = Q[:, None] + np.stack([np.outer(rb, np.cos(a)), np.outer(rb, np.sin(a)), 0 * np.outer(rb, a)], -1); face(G, uvs(p.LIGHT, .02 + .96 * a[None] / TAU, .02 + .96 * k[:, None]), G - Q[:, None], "body")
for sd in (1, -1):
    wing(b + [sd * .006, .003, .008], sd, .062, back=-.05, thick=.0008, nk=7, nu=19, seed=3, rim=False, eye=.6); wing(b + [sd * .006, .006, .000], sd, .046, True, back=-.02, thick=.0008, nk=7, nu=17, seed=4, rim=False, eye=.6); feeler(b + np.array([[sd * .003, -.004, .030], [sd * .010, -.008, .044], [sd * .024, -.010, .050]]), Y_, .0080, .0008, 6)
tube(np.stack([b + Z_ * .032, c + Z_ * .088]), .0009, p.CORD, "cord", 5, 4)
# ---- the great wings behind the lantern, the feelers above
for sd in (1, -1):
    wing(c + [sd * .034, .022, -.096], sd, .238, back=.05, tilt=-.05, seed=1, nk=13); wing(c + [sd * .030, .030, -.100], sd, .150, True, back=.10, tilt=.08, tail=.200, seed=2, nk=13, nu=37)
    turned_([(.0140, -.006), (.0165, 0), (.0120, .008), (0, .012)], p.GOLD, c + [sd * .036, .024, -.097], (sd, .3, .4), seg=14); feeler(c + np.array([[sd * .008, 0, .138], [sd * .034, -.004, .160], [sd * .068, -.010, .172], [sd * .100, -.018, .166]]), Y_, .0210, .0024, 19)
ruff(c + Z_ * -.146, .0185, .056, 22, 4, lift=.75); ruff(c + Z_ * -.152, .0170, .078, 18, 5, lift=.40)
# ---- cocoons on cords
for sd, ln in ((1, .15), (-1, .19)):
    q = np.linspace(0, 1, 12); C = c + np.stack([sd * (.0200 + .016 * np.sin(q * 2.2)), -.010 - .012 * q, -.150 - ln * q], -1); rope(C, .0020, 6, p.CORD, 2); e = C[-1]; k = np.linspace(0, 1, 13); r = .0112 * np.sin(np.pi * np.clip(.06 + .93 * k, 0, 1)) ** .75; turned_([(.0024, .004), (.0062, .001), (.0075, -.006), (.0066, -.010)], p.GOLD, e, seg=12); a = np.linspace(0, TAU, 14); G = e + np.stack([np.outer(r, np.cos(a)), np.outer(r, np.sin(a)), -.002 - .044 * np.repeat(k[:, None], 14, 1)], -1); face(G, uvs(p.LIGHT, .02 + .96 * a[None] / TAU, .02 + .96 * k[:, None]), G - e + Z_ * .024, "cocoon")
    for i in range(4): x = k * 6.5 + i * TAU / 4; sweep(e + np.stack([(r + .0004) * np.cos(x), (r + .0004) * np.sin(x), -.002 - .044 * k], -1), unit(np.stack([-np.sin(x), np.cos(x), 0 * x], -1)), np.stack([np.cos(x), np.sin(x), 0 * x], -1), SQ8, .0009, .0006, p.TUSK, "silk", hard=False, caps=False)
eyes_("moth_n", "staff"); save(os.path.join(SETS, "moth_n", "shape"), "staff")
