"""Blender: legs6.py -- <set>: trousers of settled cloth, with fitted armour, for aurora, moonjelly, amberback, dunesting, emberforged, viper -> <set>_n/glb/legs_rigged.glb (tools: legs.py). Angles: 0 = front, - = the leg's outer side"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "legs.py"); exec(compile(open(__file__, encoding="utf8").read().split('\nif name == "dunewalker"')[0], "legs.py", "exec"))


def ringed(P, n, r=.0021, place=None, off=.0006): E, M = hoop(P), hoop(n); tube(np.concatenate([E, E[:2]]) + np.concatenate([M, M[:2]]) * off, r, place or p.S1, "rim", 6, 9)
def shield(u, v): return u * (1 - .30 * np.clip(-v, 0, 1) ** 2 - .12 * np.clip(v, 0, 1) ** 2) * np.sqrt(1 - .10 * v * v), v * np.sqrt(1 - .16 * u * u)
def cop(z, h, w, m, off=.0070, puff=.0125, fit=shield, rows=19, cols=21, rim=.0022, ridge=False):
    """a beaten knee plate, domed, with a turned rim"""
    P, n = patch(z, 0, h, w, m, off=off, puff=puff, rag=0, rows=rows, cols=cols, fit=fit, cover=.9, soft_=5, thick=.0038); ringed(P, n, rim)
    if ridge: j = cols // 2; tube(P[1:-1, j] + n[1:-1, j] * .0006, .0016, p.S1, "ridge", 5, 9)
    return P, n
def lame(z, hw, a, off, m, tilt=0.0, rim=.0017, thick=.0030, puff=.0022):
    """a curved strip of plate across the front, half its angle a"""
    P = around(z, hw, off, m, tilt=tilt, cover=.9, cols=33, a0=-a, a1=a, thick=thick, rows=4, puff=puff, soft_=4)
    k = np.linspace(-a, a, 33); cord(k, z - hw * .96 + 0 * k, off + thick + .0002, rim, p.S1, 6, "rim", ease_=4)
def buckled(z, hw=.0068, off=.0032, tilt=.004, a0=.62):
    around(z, hw, off, p.S3, tilt=-tilt, cover=.9, cols=53, a0=a0, a1=TAU - a0, thick=.0028, rows=4); c, n = dot(OUT + .30, z + tilt * .95, off + .0042); K2 = np.cross(n, Z_); q = np.linspace(0, TAU, 17); sq = lambda x: np.sign(x) * np.abs(x) ** .5
    tube(c + K2 * (.0100 * sq(np.cos(q)))[:, None] + Z_ * (.0105 * sq(np.sin(q)))[:, None], .0016, p.S1, "buckle", 6, 9); tube(np.stack([c + K2 * .0095, c + n * .002, c - K2 * .0095]), .0011, p.S1, "buckle", 5, 9)
def rivets(P, n, at, r=.0030): [lathe([(r, -.0006), (r * .92, .0010), (r * .5, .0022), (0, .0025)], p.S1, P[i, j] + n[i, j] * .0006, n[i, j], 9, "rivet") for i, j in at]
def spike(c, d, ln, r, bend=None):
    q = np.linspace(0, 1, 8); b = np.zeros(3) if bend is None else np.asarray(bend); tube(c + np.asarray(d) * (ln * q)[:, None] + b * (ln * q ** 2)[:, None], r * (1 - q) ** .75 + .0004, p.S2, "horn", 7, 8)
SLIM = dict(long=((.40, 0), (.45, .06), (.52, .16), (.60, .10), (.70, .10), (.82, .05), (.92, .02)), wide=((.43, 0), (.50, .07), (.60, .12), (.75, .11), (.86, 0)), room=((.44, .003), (.50, .011), (.56, .012), (.62, .009), (.74, .008), (.80, .007), (.88, .005), (.96, .002), (1.05, .0006)))
FULL = dict(long=((.40, 0), (.46, .10), (.52, .20), (.60, .14), (.70, .13), (.80, .07), (.92, .02)), wide=((.43, 0), (.49, .10), (.58, .17), (.72, .15), (.86, 0)), room=((.44, .004), (.47, .011), (.52, .018), (.62, .020), (.74, .017), (.80, .011), (.88, .006), (.96, .002), (1.05, .0006)))

if name == "aurora":
    # quilted winter trousers of ice-blue cloth; over the knee a felt pad with a snow star, silver bands, a strip of northern light down the side
    def quilt(a, z, r, side): u, v = a / TAU * 12, z / .046; k = np.abs(np.sin(np.pi * (u + v)) * np.sin(np.pi * (u - v))); return (.0042 * k ** .5 - .0008) * (sm_(z, .625, .650) * (1 - sm_(z, .86, .90)))
    drape(.43, bands=((.468, .016, .0018), (.615, .006, .0028)), relief=quilt, seed=21, **SLIM)
    def parts(s):
        a_ = OUT + .05; Z = np.linspace(.960, .510, 46); st_ = np.linspace(-1, 1, 5); R = reachz(np.full(46, a_), Z); lay(a_ + st_[None] * .0125 / R[:, None], Z[:, None], .0030 - .0010 * st_[None] ** 2, p.S5, "stripe", np.stack(np.broadcast_arrays(.5 + .46 * st_[None], .02 + .96 * np.linspace(1, 0, 46)[:, None]), -1), 2, .0016); [cord(np.full(60, a_) + sd * .0140 / np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 46), R), np.linspace(.960, .510, 60), .0020, .0014, p.S1, 5, "piping") for sd in (-1, 1)]
        seamline(IN + .15, .80, .50, p.S4); around(.615, .0125, .0036, p.M1, tilt=.002, cover=.8, thick=.0030, rows=5, puff=.002); [around(.615 + d, .0019, .0066, p.S1, tilt=.002, cover=.8, cols=57, thick=.0015, rows=3) for d in (-.0118, .0118)]
        P, n = patch(.548, 0, .046, .048, p.M2, off=.0046, puff=.0085, rag=0, rows=17, cols=17, fit=disc_, cover=.8, soft_=4, thick=.0040); ringed(P, n, .0026)
        for t in np.arange(6) * TAU / 6:                             # a snow star of six silver arms, each with two barbs
            q = np.linspace(0, 1, 8); f = lambda x, y: (x * math.cos(t) + y * math.sin(t), -x * math.sin(t) + y * math.cos(t)); X_, Y_ = f(0 * q, .006 + .030 * q); cord(X_ / .078, .548 + Y_, .0178, np.linspace(.0021, .0010, 8), p.S1, 5, "star", ease_=5)
            for at, ln in ((.018, .010), (.027, .007)):
                for sd in (-1, 1): X_, Y_ = f(sd * ln * .75 * q, at + ln * .7 * q); cord(X_ / .078, .548 + Y_, .0176, np.linspace(.0015, .0008, 8), p.S1, 4, "star", ease_=5)
        gem(.548, 0, .0165, .0062, p.S2, p.S1); [buckled(z, .0060, .0030, t) for z, t in ((.588, .004), (.510, -.003))]; bound(.443, .490, 5, .0030, p.S4, .0112, .005, 21 + s)
    tris, laid = 15000, 9600
elif name == "moonjelly":
    # veil cloth falling in long folds, over it a short deep-blue skirt with a wavy pearled hem; a jellyfish floats on the knee
    drape(.43, bands=((.468, .016, .0018),), seed=23, **SLIM)
    def parts(s):
        seamline(IN + .15, .80, .50, p.S4); W = np.linspace(-np.pi, np.pi, 81); hem_ = lambda a: .640 - .011 * np.abs(np.sin(a * 4.5)) ** .7; rows_ = np.linspace(0, 1, 9); Z = hem_(W)[None] + (.805 - hem_(W))[None] * rows_[:, None]; Aa = np.broadcast_to(W[None], Z.shape)
        P = lay(Aa, Z, .0038 + .0026 * (1 - rows_[:, None]) ** 2, p.M1, "overskirt", np.stack(np.broadcast_arrays((W[None] + np.pi) / TAU, .03 + .94 * rows_[:, None]), -1), 3, .0026, None, .8, True); cord(W, hem_(W), .0070, .0022, p.S1, 6, "hem", ease_=1); around(.803, .0050, .0040, p.S1, cover=.8, thick=.0018, rows=3)
        for k in range(9): a = (k - 4) * TAU / 9; c, n = dot(a, float(hem_(np.array(a))) - .0050, .0078); lathe([(0, -.0044), (.0036, -.0026), (.0046, 0), (.0036, .0026), (0, .0044)], p.S5, c, n, 9, "pearl")
        bell = lambda u, v: (u * np.sqrt(np.clip(1 - .86 * np.clip(v, -.2, 1) ** 2, 0, 1)), v - .10 * np.cos(u * np.pi * 3) * np.clip(-v, 0, 1)); P, n = patch(.570, 0, .034, .050, p.M2, off=.0052, puff=.0170, rag=0, rows=17, cols=25, fit=bell, cover=.9, soft_=5, thick=.0032); ringed(P, n, .0020, p.S5)
        for j in (6, 12, 18): tube(P[2:-2, j] + n[2:-2, j] * .0004, .0011, p.S2, "canal", 4, 9)
        for k, (a, ln, r) in enumerate(((-.42, .046, .0016), (-.22, .066, .0026), (0, .058, .0017), (.20, .070, .0026), (.42, .044, .0016))): q = np.linspace(0, 1, 13); cord(a + .06 * np.sin(q * 6 + k) * (1 + q), .540 - ln * q, .0052, r * (1 - .6 * q), p.S2, 6, "arm", ease_=3)
        bound(.443, .486, 5, .0030, p.S4, .0112, .005, 23 + s)
    tris, laid = 15000, 9600
elif name == "amberback":
    # padded blue cloth under copper: three shells one over the other down the thigh, a domed cop with a drop of amber
    def quilt(a, z, r, side): u, v = a / TAU * 14, z / .040; k = np.abs(np.sin(np.pi * (u + v)) * np.sin(np.pi * (u - v))); return (.0030 * k ** .55 - .0006) * (sm_(z, .47, .50) * (1 - sm_(z, .86, .90)))
    drape(.43, bands=((.735, .007, .0026), (.655, .007, .0026), (.468, .012, .0018)), relief=quilt, seed=25, **SLIM)
    def parts(s):
        seamline(IN + .15, .80, .50, p.S3); [buckled(z, .0068, .0030, t, .80) for z, t in ((.735, .005), (.655, .003))]
        for z, w, o in ((.650, .060, .0052), (.690, .064, .0084), (.730, .066, .0116)): P, n = patch(z, -.06, .037, w, p.M1, off=o, puff=.0056, rag=0, rows=13, cols=19, fit=lambda u, v: (u * (1 - .10 * np.clip(-v, 0, 1) ** 2), v + .16 * (1 - u * u) * np.clip(-v, 0, 1) * -1), cover=.9, soft_=5, thick=.0032); ringed(P, n, .0020); rivets(P, n, ((9, 2), (9, 16)))
        lame(.508, .0150, .92, .0056, p.M2); cop(.556, .046, .056, p.M1); gem(.560, 0, .0215, .0098, p.S5, p.S1); [buckled(z, .0058, .0030, t, .70) for z, t in ((.572, .003),)]; bound(.443, .480, 4, .0030, p.S4, .0112, .005, 25 + s)
    tris, laid = 14500, 9400
elif name == "dunesting":
    # desert cloth; a scorpion's back runs down the thigh in five plates, the lowest a pointed knee; saffron wound below
    drape(.44, bands=((.468, .016, .0020), (.735, .006, .0026), (.640, .006, .0026)), seed=27, **FULL)
    def parts(s):
        seamline(IN + .15, .80, .49, p.S4); [buckled(z, .0064, .0032, t, .74) for z, t in ((.735, .006), (.640, .003), (.520, -.002))]
        for i in range(5): z = .632 + .034 * i; w = .046 + .0035 * i; P, n = patch(z, -.05, .026, w, p.M1 if i % 2 == 0 else p.M2, off=.0050 + .0024 * i, puff=.0050, rag=0, rows=9, cols=19, fit=lambda u, v: (u * (1 - .10 * v * v), v - .30 * (1 - np.abs(u)) * np.clip(-v, 0, 1)), cover=.9, soft_=5, thick=.0030); tube(P[-1] + n[-1] * .0006, .0018, p.S1, "rim", 6, 9)
        pt = lambda u, v: (u * np.interp(v, [-1, -.5, 0, .5, 1], [.30, .84, 1, .86, .52]), v); P, n = cop(.556, .056, .056, p.M1, puff=.0150, fit=pt, ridge=True); c, m = dot(0, .566, .0235); spike(c - m * .004, unit(m * .8 - Z_ * .35), .030, .0068, -Z_ * .4); lathe([(.0098, -.003), (.0104, .001), (.0074, .0034)], p.S1, c - m * .002, m, 12, "collar")
        for sd in (-1, 1): c, m = dot(sd * .42, .556, .0150); lathe([(.0062, -.003), (.0070, .001), (.0060, .003), (.0046, .003)], p.S1, c, m, 12, "setting"); lathe([(.0046, .002), (.0034, .0044), (0, .0056)], p.S5, c, m, 10, "eye")
        bound(.450, .492, 5, .0032, p.S4, .0112, .005, 27 + s)
    tris, laid = 14000, 9900
elif name == "emberforged":
    # the smith's trousers: red wool, a hide apron riveted over each thigh, a black iron cop whose slots glow
    drape(.44, bands=((.468, .012, .0020), (.745, .006, .0026), (.640, .006, .0026)), seed=29, **FULL)
    def parts(s):
        seamline(IN + .15, .80, .49, p.S3); [buckled(z, .0070, .0032, t, .82) for z, t in ((.745, .006), (.640, .002))]
        P, n = patch(.695, -.06, .083, .068, p.M2, off=.0050, puff=.0034, rag=.015, seed=4 + s, rows=23, cols=19, fit=lambda u, v: (u * (1 - .10 * np.clip(-v, 0, 1)), v * (1 - .05 * u * u)), cover=.8, soft_=4, thick=.0036); sew(hoop(P), hoop(n), P.reshape(-1, 3).mean(0), p.S4, .0092, .0050, .0010, 6); rivets(P, n, [(i, j) for i in (2, 11, 20) for j in (1, 17)], .0040)
        lame(.612, .0135, .86, .0066, p.M1); lame(.506, .0150, .94, .0056, p.M1); P, n = cop(.558, .045, .057, p.M1, off=.0078, puff=.0135); rivets(P, n, [(i, j) for i in (3, 9, 15) for j in (2, 18)], .0032)
        for z in (.575, .558, .541): k = np.linspace(-.30, .30, 11); cord(k, z + 0 * k, .0246, .0042 * np.sin(np.linspace(.35, np.pi - .35, 11)) ** .5, p.S5, 6, "ember", ease_=5); [cord(k * 1.08, z + d + 0 * k, .0250, .0016, p.S1, 5, "slot", ease_=5) for d in (-.0052, .0052)]
        buckled(.570, .0060, .0030, .003, .72); around(.474, .0150, .0034, p.S3, tilt=.003, cover=.9, cols=57, thick=.0030, rows=4, puff=.002); [around(.474 + d, .0014, .0068, p.S4, tilt=.003, cover=.9, cols=49, thick=.0012, rows=3) for d in (-.0112, .0112)]
    tris, laid = 14000, 9900
else:
    # green cloth; a snake winds down the front of the thigh, its belly plates run over the knee between scales
    drape(.44, bands=((.468, .014, .0020),), seed=31, **FULL)
    def parts(s):
        seamline(IN + .15, .80, .49, p.S3); q = np.linspace(0, 1, 97); an = OUT * .30 + .56 * np.sin(q * TAU * 1.35 + 2.2) * np.interp(q, [0, .15, .85, 1], [.7, 1, 1, .5]); zz = .800 - .150 * q; rr = .0150 * np.interp(q, [0, .12, .5, .86, .93, 1], [.18, .60, 1, .86, .78, .92])
        R = reachz(an, zz); C = legx(zz) + ways(an) * (np.convolve(np.pad(R, 4, "edge"), np.ones(9) / 9, "valid") + .0010 + rr * .85)[..., None]; tube(C, rr, p.M1, "snake", 9, 5)
        e, d = C[-1], unit(C[-1] - C[-4]); u_ = ways(np.array(an[-1])); sd_ = np.cross(u_, d); loft(e + d * np.linspace(-.006, .044, 9)[:, None] - u_ * .002, sd_, u_, np.array([.0110, .0140, .0176, .0190, .0180, .0154, .0122, .0090, .0040]), .0105, p.M1, "head", 12, 6, .5)      # its head
        for sg in (-1, 1): lathe([(.0036, -.002), (.0034, .0012), (0, .0028)], p.S5, e + d * .022 + sd_ * sg * .0115 + u_ * .0062, unit(u_ * .8 + sd_ * sg * .6), 9, "eye"); tube(np.stack([e + d * .034 + sd_ * sg * .0062 - u_ * .003, e + d * .040 + sd_ * sg * .0066 - u_ * .007, e + d * .043 + sd_ * sg * .0062 - u_ * .012]), np.array([.0021, .0014, .0004]), p.S2, "fang", 6, 8)
        P, n = cop(.552, .058, .054, p.M1, puff=.0120, fit=lambda u, v: (u * np.sqrt(1 - .42 * v * v), v * np.sqrt(1 - .20 * u * u)))
        for i in range(6): z = .512 + .0165 * i; w = .021 + .004 * math.sin(math.pi * (i + .5) / 6); B, m = patch(z, 0, .0118, w, p.S2, off=.0212 + .0005 * i, puff=.0030, rag=0, rows=6, cols=11, fit=lambda u, v: (u * (1 - .12 * v * v), v - .24 * (1 - u * u) * np.clip(-v, 0, 1)), cover=.95, soft_=5, thick=.0024)
        for a in (-.34, .34): k = np.linspace(.508, .600, 13); cord(a * np.interp(k, [.508, .55, .60], [.86, 1, .84]), k, .0232, .0018, p.S1, 6, "rim", ease_=4)
        [buckled(z, .0060, .0030, t, .70) for z, t in ((.586, .004), (.520, -.003))]; bound(.446, .484, 4, .0032, p.S4, .0112, .005, 31 + s); cord(np.linspace(-np.pi, np.pi, 49), .4905 + 0 * np.linspace(0, 1, 49), .0060, .0020, p.S1, 6, "ring")
    tris, laid = 14000, 9900
O = dress(parts, hard); [thin(o, laid) for o, _, _ in O]; end_legs(O, tris)
