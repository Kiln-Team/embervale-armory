"""Blender: the Noon Lion's leggings: quilted red cloth, on the thigh plates of blue steel edged in gold with a low sun, a cop at the knee whose wing covers its outer side. make.py -> glb/legs_rigged.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "legs_l"))
from legs3 import *  # noqa
p = begin(ME, "legs")


def quilt(a, z, r, side): u, v = a / TAU * 12, z / .0445; k = np.abs(np.sin(np.pi * (u + v)) * np.sin(np.pi * (u - v))); return .0058 * k ** .55 - .0012


drape(.45, long=((.42, 0), (.48, .07), (.56, .05), (.66, .06), (.80, .03), (.92, 0)), wide=((.44, 0), (.52, .05), (.64, .07), (.78, .05), (.88, 0)),
      room=((.44, .003), (.50, .010), (.62, .013), (.76, .012), (.84, .007), (.90, .003), (.96, .001), (1.05, .0006)), relief=quilt, bend=.05, fold=.07)


def parts(s):
    seamline(OUT, .985, .54, p.S4, hw=.0050, off=.0028)
    for z, t in ((.752, .004), (.672, .002), (.541, .0)):                       # the straps that hold the thigh plates, behind
        around(z, .0092, .0030, p.S3, tilt=-t, cover=1, cols=41, a0=.85, a1=TAU - 1.95, thick=.003); c, n = dot(2.45, z + t * .6, .0072); K_ = np.cross(n, Z_)
        q = np.linspace(0, TAU, 21); sq = lambda x: np.sign(x) * np.abs(x) ** .5; tube(c + K_ * (.0125 * sq(np.cos(q)))[:, None] + Z_ * (.0140 * sq(np.sin(q)))[:, None], .0019, p.S1, "buckle", 6, 9); tube(np.stack([c + K_ * .012, c + n * .002, c - K_ * .012]), .0014, p.S1, "buckle", 5, 9)


def plates(s):
    top, low = thigh_ax(.615, .215), thigh_ax(.30, .150)
    wrap(thigh_ax(.300, .185), S.F, S.S, .42, 1.34, .0052, p.M1, 7, 27, belly=.001, drop=.008, rimr=.0020, thick=.0026); wrap(thigh_ax(.365, .245), S.F, S.S, .42, 1.37, .0064, p.M1, 7, 27, belly=.001, drop=.010, rimr=.0020, thick=.0026)
    G = wrap(thigh_ax(.620, .320), S.F, S.S, .42, 1.38, .0078, p.M1, 15, 31, belly=.0015, drop=.014, keel=.0020, rimr=.0024, thick=.003)
    i, j = 8, 15; c = G[i, j]; n = unit(np.cross(G[i, j + 1] - G[i, j - 1], G[i + 1, j] - G[i - 1, j])); n = n if n @ (c - np.array(top(.5))) > 0 else -n; up = unit(np.array(S.D) - n * np.array(S.D).dot(n)); sd = np.cross(n, up)
    for k in range(12):                                             # a low sun: long and short rays round a boss
        a = TAU * k / 12; d = up * math.cos(a) + sd * math.sin(a); L = .040 if k % 2 == 0 else .027; x = np.linspace(0, 1, 8); C = c + d * (.011 + L * x)[:, None]
        for m in range(8): h = S.half.ray_cast(Vector(C[m] + n * .06), Vector(-n), .12); f = (.06 - h[3]) if h[0] else 0; g = np.argmin(np.linalg.norm(G.reshape(-1, 3) - C[m], axis=1)); C[m] = C[m] + n * ((G.reshape(-1, 3)[g] - C[m]) @ n + .0012)
        w = (.0072 if k % 2 == 0 else .0052) * np.sin(np.pi * np.clip(.30 + .72 * x, 0, 1)) ** .8 + .0002; leafy(C, unit(np.cross(d, n)) * w[:, None], n, p.S1, "ray", cup=-.35, thick=.0014, cols=5)
    turned([(.0150, -.001), (.0155, .0014), (.0125, .0024), (.0112, .0018), (.0090, .0034), (0, .0044)], "boss", p.S1, at(c + n * .0010, n), 22)
    K_ = S.KNEE; f, o, d = S.F, S.S, S.D                              # the cop: low in front, where the greave's lion covers it; its wing stands outside
    aa, bb = np.linspace(-1.15, 1.95, 27), np.linspace(-1, 1, 11); r0 = {}
    P = np.empty((11, 27, 3)); D_ = np.empty((11, 27, 3)); R = np.array([[reach(K_ - d * (b * .040 * (1 + .25 * float(sm(a, .7, 1.7)))) , f * math.cos(a) + o * math.sin(a)) or .065 for a in aa] for b in bb]); R = np.where(R < .045, .06, R); R = ease(np.maximum(R, np.median(R, 0)[None] * .97), 5)
    for i_, b in enumerate(bb):
        for j_, a in enumerate(aa): w = float(sm(a, .75, 1.6)) * (1 - float(sm(a, 1.75, 2.2))); q = f * math.cos(a) + o * math.sin(a); D_[i_, j_] = q; P[i_, j_] = K_ - d * (b * (.036 + .026 * w) * (1 - .55 * float(sm(abs(a - .4), 1.0, 1.55)) * (1 - w))) + q * (R[i_, j_] + .0065 + .0035 * (1 - b * b) + .006 * w * (1 - .5 * b * b))
    slab(P, .004, p.M1, "plate", None, D_); tube(hoop(P), .0032, p.S1, "rim", 6, 8)
    c = P[5, 21]; n = unit(D_[5, 21])                               # a fan of gold on the wing
    for k in range(7): a = (k - 3) * .36; e = -unit(np.cross(n, np.array(d))) ; e = e if e @ np.array(f) > 0 else -e; g = -e * math.cos(a) + np.array(d) * math.sin(a); x = np.linspace(0, 1, 7); C = c + e * .010 + g * (.030 * (1 - .10 * abs(k - 3)) * x)[:, None]; C = np.array([y + n * ((P.reshape(-1, 3)[np.argmin(np.linalg.norm(P.reshape(-1, 3) - y, axis=1))] - y) @ n + .0014) for y in C]); w = .0050 * np.sin(np.pi * np.clip(.18 + .72 * x, 0, 1)) ** .7; leafy(C, unit(np.cross(g, n)) * w[:, None], n, p.S1, "ray", cup=-.5, thick=.0018, cols=5)
    stud(c + unit(np.cross(n, np.array(d))) * 0 + n * .002, n, .0075, p.S1, 14)
    for a, z in ((.42 - 1.20, .60), (.42 + 1.20, .60), (.42 - 1.20, .38), (.42 + 1.20, .38)): q = thigh_ax(z, z)(0); e = f * math.cos(a) + o * math.sin(a); g = np.argmin(np.linalg.norm(G.reshape(-1, 3) - np.array(q + e * .11), axis=1)); stud(G.reshape(-1, 3)[g] + np.array(e) * .001, np.array(e), .0050, p.S1, 9)


end_legs(dress(parts, plates), 17000)
