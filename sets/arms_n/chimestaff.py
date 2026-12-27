"""Blender (headless): the Aurora Cantor's staff, made anew: a birch pole, a forged silver crescent with a groove of light, long icicles hung in silver caps under it, and one sheet of northern
light that weaves between them. Length, grip, hanging points and chains as before. -> chime_n/shape/glb/staff.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from swing import *  # noqa
from kit3 import shaft
begin_(); S.p = NS(S1=p.STEEL, S2=p.HAFT, S3=p.HIDE); hung("chime_n", "staff")
# ---- the pole: birch, its bark peeled back at the grip; silver at both ends
z = np.linspace(-.612, .515, 70); a = np.linspace(0, TAU, 17); rr = .0136 + .0011 * np.sin(z * 17) + .0006 * np.sin(z * 41 + 1); G = np.stack([np.outer(rr, np.cos(a)) + .0035 * np.sin(z * 5)[:, None], np.outer(rr, np.sin(a)) + .0025 * np.sin(z * 4 + 1)[:, None], np.repeat(z[:, None], 17, 1)], -1)
k_ = ip(np.abs(z), [0, .12, .22], [1, 1, 0])[:, None]
G[..., 0] -= .0035 * np.sin(z * 5)[:, None] * k_; G[..., 1] -= .0025 * np.sin(z * 4 + 1)[:, None] * k_; mid = G[:, :-1].mean(1); face(G, uvs(p.HAFT, .02 + .96 * a[None] / TAU, .02 + .96 * (z[:, None] - z[0]) / (z[-1] - z[0])), G - mid[:, None], "pole"); at_ = lambda q: np.array([np.interp(q, z, mid[:, i]) for i in range(3)])
wound(-.103, .103, .0156, 1.0, p.HIDE, p.STEEL, .0135, .0015, 0, 14)
def collar(zz, r=.0165, h=.0125): turned_([(r - .002, -h), (r + .0035, -h * .85), (r + .0045, -h * .55), (r + .0022, -h * .30), (r + .0022, h * .30), (r + .0045, h * .55), (r + .0035, h * .85), (r - .002, h)], p.STEEL, at_(zz), seg=20)
for zz in (-.110, .110): turned_([(.0150, -.0055), (.0190, -.0040), (.0200, 0), (.0190, .0040), (.0150, .0055)], p.STEEL, (0, 0, zz), seg=20)
for zz in (.215, .455, -.300): collar(zz)
for sd in (0, np.pi):                                                # a thread of silver wound up the bark between two collars
    q = np.linspace(0, 1, 60); an = q * 11 + sd; zz = .226 + .218 * q; C = np.stack([np.interp(zz, z, mid[:, 0]) + (np.interp(zz, z, rr) + .0008) * np.cos(an), np.interp(zz, z, mid[:, 1]) + (np.interp(zz, z, rr) + .0008) * np.sin(an), zz], -1); T = unit(np.gradient(C, axis=0)); o = np.stack([np.cos(an), np.sin(an), 0 * an], -1); sweep(C, np.cross(T, o), o, cham(.5, .6), .0022, .0012, p.STEEL if sd else p.LIGHT, "wire", caps=False)
f0 = at_(-.61); turned_([(.0125, .012), (.0180, .008), (.0205, .002), (.0205, -.014), (.0175, -.020), (.0185, -.026), (.0175, -.034), (.0120, -.040)], p.STEEL, f0, -Z_ * -1, seg=16); crystal(f0 - Z_ * .030, (0, 0, -1), .138, .0125, 1, place=p.ICE)
for i in range(4): A = TAU * i / 4 + .4; d = np.array([math.cos(A), math.sin(A), 0]); q = np.linspace(0, 1, 9); C = f0 + d * ip(q, [0, .35, .8, 1], [.0165, .0185, .0135, .0118])[:, None] - Z_ * (.026 + .062 * q)[:, None]; T = unit(np.gradient(C, axis=0)); s = np.cross(Z_, d); sweep(C, s, np.cross(T, s), cham(.4, .5), .0050 * (1.1 - q) + .0006, .0022 * (1.1 - .6 * q), p.STEEL, "claw")
# ---- the neck: a knot of silver out of which the moon grows
n0 = at_(.50); turned_([(.0140, -.005), (.0215, .002), (.0235, .010), (.0190, .018), (.0205, .026), (.0270, .034), (.0285, .042), (.0225, .052), (.0145, .066), (.0110, .080)], p.STEEL, (n0[0] * .5, n0[1] * .5, .500), seg=20)
R = .235; C_ = np.array([.030, 0, .800]); A0, A1 = -2.12, 2.52; a = np.linspace(A0, A1, 83); s_ = (a - A0) / (A1 - A0) * 2 - 1; w = np.clip(1 - np.abs(s_) ** 2.4, 0, 1) ** .9; o = np.stack([-np.cos(a), 0 * a, np.sin(a)], -1); Rm = R - .010 * w; C = C_ + o * Rm[:, None]
# the crescent: sharp outside, a hollow between two ribs with light at its bottom
hw, hd = .0045 + .0300 * w, .0012 + .0118 * w
for y in (1, -1):
    rows = [(1.0, .00), (.86, .52), (.62, .84), (.40, 1.0), (.20, 1.0), (.13, .74), (.05, .66), (-.05, .66), (-.13, .74), (-.20, 1.0), (-.46, 1.0), (-.84, .72), (-1.0, .30), (-1.0, 0)]; Q = np.stack([C + o * (hw * u_)[:, None] + Y_ * (y * hd * v_)[:, None] for u_, v_ in rows], 1); U_ = np.linspace(.02, .98, len(rows)); V_ = .02 + .96 * (a - A0) / (A1 - A0)
    for i in range(len(rows) - 1):
        lit = 5 <= i <= 7; P = Q[:, i:i + 2]
        if lit: P = P[8:-8]; face(off(P), uvs(p.LIGHT, np.array([[.2, .8]]), V_[8:-8, None]), np.broadcast_to(Y_ * y, P.shape), "groove"); [face(off(X), uvs(p.STEEL, U_[None, i:i + 2], W_[:, None]), np.broadcast_to(Y_ * y, X.shape), "moon") for X, W_ in ((Q[:9, i:i + 2], V_[:9]), (Q[-9:, i:i + 2], V_[-9:]))]
        else: face(off(P), uvs(p.STEEL, U_[None, i:i + 2], V_[:, None]), Y_ * y * .6 + o[:, None] * (rows[i][0] + rows[i + 1][0]) * .5 + 0 * P, "moon")
def at_moon(x, f=1.0, y=0.): i = int(np.argmin(np.abs(a - x))); return C[i] + o[i] * hw[i] * f + Y_ * y * hd[i], o[i]
for x in (-1.25, -.62, .62, 1.25): c, d = at_moon(x, 0); t = np.cross(d, Y_); [sweep(np.stack([c + d * (hw[int(np.argmin(np.abs(a - x)))] * q) + Y_ * (y * (float(np.interp(x, a, hd)) * float(ip(abs(q), [0, .3, .5, 1.02], [1.12, 1.16, 1.12, .50])))) for q in (-1.03, -.5, -.3, 0, .3, .5, 1.0)]), t[None].repeat(7, 0), Y_[None].repeat(7, 0) * y, cham(.35, .5), .0055, .0024, p.STEEL, "band", caps=False) for y in (1, -1)]
# leaves of silver hold the moon's foot
for sg in (1, -1):
    for y in (1, -1): q = np.linspace(0, 1, 11); C2 = np.stack([sg * (.006 + .046 * q ** 1.2), y * ip(q, [0, .35, 1], [.0140, .0155, .0070]), .548 + .052 * np.sin(q * 1.5)], -1); T = unit(np.gradient(C2, axis=0)); sweep(C2, np.cross(T, Y_), Y_, cham(.4, .5), .0085 * np.sin(np.pi * np.clip(.22 + .78 * q, 0, 1)) ** .8 + .0004, .0022, p.STEEL, "leaf")
# ---- ice: a crown on the moon's top, a spray on its back; each cluster in a bezel
def spray(x, L, n, seed, flat_=.6):
    c, d = at_moon(x, .92); t = np.cross(d, Y_); turned_([(.0215, -.013), (.0245, -.006), (.0235, .003), (.0185, .0085), (.0120, .0095)], p.STEEL, c, d, .72, 14, up=Y_); q = np.random.default_rng(seed)
    for i in range(n):
        s = (i - (n - 1) / 2) / max((n - 1) / 2, 1); m = 1 - abs(s); y = .0055 * (-1) ** i * (1 - m); crystal(c + t * (s * .0165) + Y_ * y, d + t * s * .62 + Y_ * (y * 25) + q.normal(0, .04, 3), L * (.42 + .58 * m ** 1.1) * q.uniform(.92, 1.06), .0175 * (.55 + .45 * m), seed * 9 + i, place=p.ICE)
spray(np.pi / 2, .140, 7, 5); spray(0., .088, 5, 6)
# ---- the chimes
top = lambda x: math.sqrt(max((R - .030) ** 2 - x * x, 0)); xs = np.linspace(-.165, .165, 8); Lr = (.150, .225, .290, .330, .345, .310, .255, .175)
for i, x in enumerate(xs):
    z1 = .800 + top(x) - .012; L1 = Lr[i] * (.80 + .06 * (i % 2)) - .036; b = np.array([x + .030, 0, z1 + .022]); x_a = np.interp(b[0], C_[0] - R * np.cos(a[a > .3]) * .93, a[a > .3]); lo = C_[2] + np.sin(x_a) * (R - .035); q = np.linspace(0, 1, 4); lug = np.array([b[0], 0, max(lo + .012, z1 + .034)])
    turned_([(.0062, .008), (.0066, .001), (.0040, -.004), (.0016, -.005)], p.STEEL, lug, seg=10); tube(np.stack([lug - Z_ * .003, b + Z_ * .0045]), .0016, p.STEEL, "stem", 6, 3); ring(b + Z_ * .0005, (1, 0, 0) if i % 2 else (0, 1, 0), .0048, .0012, p.STEEL, n=13, sides=5, up=(0, 0, 1))
    def chime(P, i=i, L1=L1):
        d_ = unit(P[-1] - P[0]); e = P[-1]; tube(np.linspace(P[0] - d_ * .0035, e - d_ * .004, 5), .0013, p.STEEL, "thread", 5, 4); r = .0112 + .0014 * ((i * 3) % 4) / 3
        turned_([(.0016, -.012), (.0052, -.0095), (.0060, -.005), (r * 1.10, -.001), (r * 1.26, .006), (r * 1.26, .0125), (r * 1.10, .0150), (r * .98, .0150)], p.STEEL, e, d_, seg=12); crystal(e + d_ * .004, d_, L1, r, 20 + i, place=p.ICE); c_ = e + d_ * L1 * .44; turned_([(r * 1.00, -.0035), (r * 1.13, -.0025), (r * 1.13, .0025), (r * 1.00, .0035)], p.STEEL, c_, d_, seg=12)
    soft.swing(b, (0, 0, -1), .062, 3, chime, joint=2)
# ---- the northern light: one sheet that weaves in front of one chime and behind the next, its lower edge in rays
n = 97; xq = np.linspace(-.188, .188, n); rng = np.random.default_rng(4); ph = (xq + .165) / (.330 / 7); Z1 = np.array([.800 + math.sqrt(max((R - .012) ** 2 - x * x, 0)) for x in xq]); rows = 11; k = np.linspace(0, 1, rows)[:, None]
fall = np.interp(xq, xs, Lr) * .80; ray = .5 + .5 * np.sin(ph * np.pi * 2 * .75 + 1.0); saw_ = np.interp(xq, np.linspace(-.188, .188, 33), .55 + .45 * rng.random(33) * np.tile([1, .35], 17)[:33]); drop = fall * (.42 + .40 * ray) * saw_ * np.clip((.194 - np.abs(xq)) / .02, .25, 1)
amp = .0200 * np.clip(k * 3.2, 0, 1) ** .8 + .004 * np.sin(k * 5); Y = np.cos(np.pi * ph)[None] * amp + .0025 * np.sin(ph * 5.1 + 3 * k); G = np.stack([np.repeat(xq[None], rows, 0) + .030 + .006 * np.sin(k * 3 + xq[None] * 20) * k, Y, Z1[None] - .004 - drop[None] * k], -1); dY = np.gradient(Y, axis=1) / np.gradient(xq)[None]; nn = unit(np.stack([-dY, 1 + 0 * dY, 0 * dY], -1))
for s in (1, -1): F = G + nn * s * .0008 * (1.2 - k[..., None]); face(F, uvs(p.PANE, .02 + .96 * (xq[None] + .188) / .376, .02 + .96 * k), nn * s, "sheet")
done_("chime_n", "staff")
