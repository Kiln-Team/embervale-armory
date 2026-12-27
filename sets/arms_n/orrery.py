"""Blender (headless): the Lapis Stargazer's staff, made anew as a working orrery: a meridian with its scale held in a fork, a horizon, an enamelled band of stars, a sun with rays, planets of stone on
bent arms that turn about the axis, wheels with teeth at the foot; a lacquered haft, star charms on chains. Length, grip and chains as before. -> orrery_n/shape/glb/staff.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from swing import *  # noqa
from kit3 import shaft
begin_(); S.p = NS(S1=p.GOLD, S2=p.HAFT, S3=p.HIDE); hung("orrery_n", "staff"); SQ8 = cham(.5, .5)
def ball(c, r, place, d=(0, 0, 1), seg=20, m=11): a = np.linspace(-np.pi / 2, np.pi / 2, m); lathe([(max(r * math.cos(x), 0), r * math.sin(x)) for x in a], place, c, d, seg, "ball")
def star(c, n, up, R, place, points=8, inner=.36, deep=.22, long=1.0, turn=0.):
    """a star with a ridge down each point, every other one shorter; each facet flat"""
    n = unit(np.asarray(n, float)); u = np.asarray(up, float); u = unit(u - n * u.dot(n)); s = np.cross(u, n); m = points * 2; i = np.arange(m + 1); a = i * TAU / m + turn; r = np.where(i % 2 == 1, inner * .62, np.where(i % 4 == 0, 1.0, .62)) * R; r = np.where(i % m == 0, r * long, r); O = np.array(c) + u * (r * np.cos(a))[:, None] + s * (r * np.sin(a))[:, None]
    for sg in (1, -1):
        for j in range(m): q = np.stack([O[j:j + 2], np.broadcast_to(np.array(c) + n * sg * R * deep, (2, 3))]); face(off(q), uvs(place, np.array([[.1, .9], [.5, .5]]), np.array([[.05, .05], [.95, .95]])), np.broadcast_to(n * sg, q.shape), "star")
def hoop(c, n, R, a, b, place, sec=None, m=97, wide=True, up=(0, 0, 1), arc=(0, TAU)):
    """a ring of metal: wide: its broad side looks outwards (a half its width along n, b its thickness), else along n"""
    n = unit(np.asarray(n, float)); u = np.cross(up, n); u = unit(u if np.linalg.norm(u) > 1e-3 else np.cross((1, 0, 0), n)); v = np.cross(n, u); q = np.linspace(*arc, m); o = u * np.cos(q)[:, None] + v * np.sin(q)[:, None]; C = np.asarray(c, float) + o * R; N_ = np.broadcast_to(n, C.shape); sweep(C, N_ if wide else o, o if wide else N_, sec or cham(.18, .55), a, b, place, "hoop", caps=arc != (0, TAU)); return lambda x: (u * math.cos(x) + v * math.sin(x)), n
def gear(c, n, R, teeth, h, place, bore=.35):
    n = unit(np.asarray(n, float)); u = unit(np.cross(n, (0, 1, .001))); v = np.cross(n, u); k = np.arange(teeth * 4 + 1); a = TAU * k / (teeth * 4) - .12 / teeth; r = np.where(k % 4 < 2, R, R * .84); O = u * (r * np.cos(a))[:, None] + v * (r * np.sin(a))[:, None]; I = u * (R * .70 * np.cos(a))[:, None] + v * (R * .70 * np.sin(a))[:, None]; B = I * bore / .70; c = np.asarray(c, float)
    for i in range(len(k) - 1): P = np.stack([c + O[i:i + 2] - n * h, c + O[i:i + 2] + n * h]); face(off(P), uvs(place, np.array([[i / len(k), (i + 1) / len(k)]]), np.array([[.02], [.12]])), np.broadcast_to(O[i], P.shape), "tooth")
    for y in (1, -1):
        for A_, B_, h0, h1, v0 in ((O, I, h, h, .15), (I, I * .96, h, h * .55, .4), (I * .96, B, h * .55, h * .55, .5)): P = np.stack([c + A_ + n * y * h0, c + B_ + n * y * h1]); face(off(P), uvs(place, (k / len(k) * .96 + .02)[None], np.array([[v0], [v0 + .2]])), np.broadcast_to(n * y, P.shape), "gear")
# ---- the haft
shaft(-.615, .555, .0138, p.HAFT, 0, .0006, 1.0); wound(-.103, .103, .0160, 1.0, p.HIDE, p.GOLD, .0140, .0015, 0, 14)
def collar(z, r=.0152, h=.012): turned_([(r - .002, -h), (r + .0032, -h * .85), (r + .0045, -h * .55), (r + .0020, -h * .35), (r + .0028, 0), (r + .0020, h * .35), (r + .0045, h * .55), (r + .0032, h * .85), (r - .002, h)], p.GOLD, (0, 0, z), seg=20)
for z in (-.110, .110): turned_([(.0142, z - .0075), (.0192, z - .0055), (.0207, z), (.0192, z + .0055), (.0142, z + .0075)], p.GOLD, seg=20)
for z in (.180, .470, -.330): collar(z)
for f, pl, r_ in ((0, p.LIGHT, .0012), (np.pi, p.GOLD, .0018)): q = np.linspace(0, 1, 66); an = q * 13 + f; C = np.stack([.0146 * np.cos(an), .0146 * np.sin(an), .190 + .270 * q], -1); T = unit(np.gradient(C, axis=0)); o = np.stack([np.cos(an), np.sin(an), 0 * an], -1); sweep(C, np.cross(T, o), o, cham(.5, .6), .0024, r_, pl, "thread", caps=False)
turned_([(0, -.760), (.0045, -.735), (.0075, -.708), (.0140, -.668), (.0195, -.650), (.0205, -.642), (.0165, -.636), (.0165, -.629), (.0195, -.624), (.0195, -.610), (.0150, -.602)], p.GOLD, seg=16)
# ---- the foot of the instrument: a fluted cup, wheels, the fork
turned_([(.0145, .528), (.0200, .533), (.0215, .540), (.0170, .548), (.0185, .562), (.0300, .578), (.0385, .586), (.0400, .592), (.0385, .598), (.0240, .603), (.0170, .612), (.0170, .640)], p.GOLD, seg=24); C_ = np.array([0, 0, .800]); R = .188
gear((0, 0, .6215), Z_, .0370, 24, .0040, p.GOLD); gear((0, 0, .6345), Z_, .0215, 14, .0036, p.BRONZE)
for A, r, z, t in ((-1.05, .0150, .6345, 10), (2.2, .0150, .6345, 10)): d = np.array([math.cos(A), math.sin(A), 0]) * .0348; gear(d + Z_ * z, Z_, r, t, .0034, p.BRONZE); turned_([(.0036, -.012), (.0036, .0060), (.0058, .0064), (.0050, .0092), (0, .0100)], p.GOLD, d + Z_ * z, seg=10)
for sg in (1, -1):                                                   # the fork that carries the meridian
    q = np.linspace(0, 1, 21); an = -np.pi / 2 + sg * (.10 + 1.02 * q); rr = R + .0175 - .009 * q; C = np.stack([rr * np.cos(an), 0 * q, .800 + rr * np.sin(an)], -1); C[0] = (sg * .016, 0, .588); T = unit(np.gradient(C, axis=0)); n_ = np.cross(T, Y_); sweep(C, Y_, n_, cham(.35, .5), .0125 * (1 - .45 * q), .0062 * (1 - .45 * q), p.GOLD, "fork"); e = C[-1]; t = np.linspace(0, 1, 15); w = -sg * t * 5.2; H = e + T[-1] * .002 + np.outer(.0095 * (1 - .55 * t) * np.sin(-w) * 1, T[-1]) + np.outer(sg * .0095 * (1 - (1 - .55 * t) * np.cos(w)), n_[-1] * sg * np.sign(n_[-1] @ unit(e - C_))); sweep(H, Y_, np.cross(unit(np.gradient(H, axis=0)), Y_), cham(.35, .5), .0066 * (1 - .4 * t), .0026 * (1 - .4 * t), p.GOLD, "curl")
hoop(C_, Y_, R, .0088, .0042, p.GOLD, cham(.30, .6), up=(1, 0, 0)); hoop(C_, Z_, R - .0085, .0105, .0024, p.BRONZE, wide=False, up=(0, 1, 0))
for sg in (1, -1): turned_([(.0070, -.0065), (.0092, -.0040), (.0092, .0040), (.0070, .0065), (.0030, .0085), (0, .0090)], p.GOLD, (sg * (R + .001), 0, .800), (sg, 0, 0), seg=14)
n1 = unit(np.array([.42, .30, .86])); hoop(C_, n1, R - .0250, .0135, .0018, p.FAN, cham(.03, .6)); [hoop(C_ + n1 * y * .0138, n1, R - .0245, .0014, .0034, p.GOLD, SQ8, 73) for y in (1, -1)]
d1 = unit(np.cross(n1, Z_)); [turned_([(.0024, -.0010), (.0024, .0115), (.0046, .0120), (.0040, .0155), (0, .0165)], p.GOLD, C_ + d1 * sg * (R - .0265), d1 * sg, seg=10) for sg in (1, -1)]
n2_ = unit(np.array([-.55, -.62, .56])); at2, _ = hoop(C_, n2_, .128, .0030, .0022, p.GOLD, SQ8, 73)
# ---- the axis, the sun
turned_([(.0170, .640), (.0100, .646), (.0062, .654), (.0052, .668), (.0052, .690)], p.GOLD, seg=14); tube(np.array([[0, 0, .690], [0, 0, .75], [0, 0, .90], [0, 0, .978]]), .0030, p.GOLD, "axis", 8, 6); ball(C_, .0330, p.LIGHT, seg=24, m=13); turned_([(.0250, -.0230), (.0272, -.0205), (.0225, -.0270), (.0060, -.0345)][::-1], p.GOLD, C_, seg=20); turned_([(.0272, .0205), (.0250, .0232), (.0060, .0350)], p.GOLD, C_, seg=20)
hoop(C_, Y_, .0350, .0050, .0022, p.GOLD, SQ8, 49, up=(1, 0, 0))
for i in range(16):
    A = TAU * i / 16 + TAU / 32; d = np.array([math.cos(A), 0, math.sin(A)]); s = np.array([-d[2], 0, d[0]]); L = .050 if i % 2 == 0 else .034; k = np.linspace(0, 1, 9); C = C_ + d * (.0355 + L * k)[:, None] + s * ((.0050 * np.sin(k * 7.0) * k ** .5) if i % 2 == 0 else 0 * k)[:, None]; sweep(C, unit(np.cross(np.gradient(C, axis=0), Y_)), Y_, [(-1, 0), (0, 1), (1, 0), (0, -1)], (.0066 if i % 2 == 0 else .0058) * (1 - k) ** .8 + .0002, .0030 * (1 - k) + .0002, p.GOLD, "ray", caps=False)
# ---- planets on bent arms, each arm with its own sleeve on the axis
def ringed(c, r): hoop(c, (.35, -.45, .85), r * 1.75, r * .34, r * .07, p.GOLD, wide=False, m=41)
for i, (A, rr, zz, r, pl) in enumerate(((-1.05, .064, .762, .0150, p.PEARL), (2.35, .094, .772, .0195, p.AMBER), (-2.55, .116, .806, .0240, p.PORC), (.75, .136, .752, .0195, p.PORC))):
    d = np.array([math.cos(A), math.sin(A), 0]); z0 = .698 + .0100 * i; turned_([(.0052, -.0048), (.0082, -.0040), (.0082, .0040), (.0052, .0048)], p.BRONZE if i % 2 else p.GOLD, (0, 0, z0), seg=14); C = curve(np.array([d * .006 + Z_ * z0, d * rr * .55 + Z_ * (z0 - .010), d * rr * .97 + Z_ * (z0 + .004), d * rr + Z_ * (zz - r)]), 17); T = unit(np.gradient(C, axis=0)); s = np.cross(Z_, d); sweep(C, s, np.cross(T, s), SQ8, .0024, .0024, p.GOLD, "arm", hard=False); c = d * rr + Z_ * zz; turned_([(r * .30, -r * 1.12), (r * .58, -r * .92), (r * .62, -r * .74), (r * .40, -r * .80)], p.GOLD, c, seg=12); ball(c, r, pl, seg=18)
    if i == 2: ringed(c, r)
    if i == 3: m_ = c + np.array([.020, -.014, .016]); tube(np.stack([c + unit(m_ - c) * r * .9, m_]), .0011, p.GOLD, "pin", 5, 3); ball(m_, .0062, p.PEARL, seg=12, m=7)
for x, r, pl in ((.2, .0095, p.PEARL), (3.0, .0115, p.LIGHT)): c = C_ + at2(x) * .128; ball(c, r, pl, seg=14, m=9); hoop(c, np.cross(at2(x), n2_), r * 1.02, .0022, .0012, p.GOLD, SQ8, 25)
# ---- the star at the top
turned_([(.0040, .966), (.0090, .974), (.0150, .984), (.0160, .992), (.0110, .998), (.0070, 1.006), (.0085, 1.012), (.0045, 1.020), (.0030, 1.040)], p.GOLD, seg=16); star((0, 0, 1.070), (0, -1, 0), (0, 0, 1), .060, p.STEEL, 8, inner=.40, deep=.26, long=1.4); star((0, 0, 1.070), (1, 0, 0), (0, 0, 1), .034, p.STEEL, 4, inner=.42, deep=.30, long=1.2); [turned_([(.0088, .0100), (.0096, .0135), (.0070, .0175), (0, .0190)], p.LIGHT, (0, 0, 1.070), (0, y, 0), seg=14) for y in (1, -1)]
# ---- charms under the cup: a star, a moon, a ringed world
for i, (a_, L) in enumerate(((.35, .150), (2.45, .215), (4.55, .180))):
    d_ = np.array([math.cos(a_), math.sin(a_), 0]); b0 = np.array([0, 0, .592]) + d_ * .038; ring(b0 + d_ * .0035, np.cross(d_, Z_), .0052, .0014, p.GOLD, n=13, sides=5)
    def charm(P, d_=d_, i=i, L=L):
        q_ = unit(P[-1] - P[0]); s_ = unit(np.cross(q_, d_)); n = int(L / .0135); f = np.cross(s_, q_)
        for j in range(n + 1): m = P[0] + f * (.007 * (1 - j / n) ** 4 * 0) + q_ * (.004 + j * (L - .004) / n); w = s_ if j % 2 else f; t = np.linspace(0, TAU, 9); tube(m + np.outer(.0084 * np.cos(t), q_) + np.outer(.0034 * np.sin(t), w), .0011, p.GOLD, "link", 4, 6)
        e = P[-1] + q_ * .008; ball(e, .0068, p.LIGHT, q_, 12, 7); turned_([(.0030, -.0085), (.0060, -.0055), (.0068, -.0020), (.0060, -.0010)], p.GOLD, e, q_, seg=12); tube(np.stack([e + q_ * .006, e + q_ * .016]), .0014, p.GOLD, "pin", 6, 3); c = e + q_ * .042
        if i == 0: star(c, d_, -q_, .034, p.STEEL, 8, inner=.38, deep=.26, long=1.0)
        elif i == 1: t = np.linspace(-2.45, 2.45, 27); w = np.cos(t / 2.45 * np.pi / 2) ** .8; C = c - q_ * (.024 * np.cos(t))[:, None] * -1 * -1 + s_ * (.024 * np.sin(t))[:, None]; o = unit(C - c); sweep(C - o * (.0045 * w)[:, None], o, d_, [(-1, 0), (0, 1), (1, 0), (0, -1)], .0075 * w + .0003, .0040 * w + .0003, p.STEEL, "moon", caps=False)
        else: ball(c - q_ * .010, .0155, p.PORC, q_, 16, 9); hoop(c - q_ * .010, unit(-q_ + d_ * .5), .0255, .0045, .0010, p.GOLD, wide=False, m=33)
    soft.swing(b0, -Z_ + d_ * .06, L, 4, charm, joint=2)
done_("orrery_n", "staff")
