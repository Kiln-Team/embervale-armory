"""The skirt of the Ivory Rook: the bell it follows, the tassets in three courses, the green cloth the game simulates, the belt's clasp."""
from carve import *  # noqa
import soft
ME = os.path.dirname(os.path.abspath(__file__))
BZ = [.38, .55, .70, .83, .95, 1.02, 1.075]                          # the bell, for the cloth's outer side: half width, front, back
BW, BF, BB = [.325, .315, .292, .257, .219, .200, .186], [.285, .270, .240, .210, .180, .170, .163], [.297, .281, .256, .226, .201, .188, .172]


def bell(th, z, o):
    th, z, o = np.broadcast_arrays(*(np.asarray(x, float) for x in (th, z, o))); a, f, b = (pch(z, BZ, w) for w in (BW, BF, BB)); d = np.where(np.cos(th) > 0, f, b); r = ((np.abs(np.cos(th)) / d) ** 2.15 + (np.abs(np.sin(th)) / a) ** 2.15) ** (-1 / 2.15) + o; return np.stack([r * np.sin(th), body_kit.CY - r * np.cos(th), z], -1)


GB, PB = float(os.environ.get("GB", .24)), float(os.environ.get("PB", .50)); BELT = {"j001": .75, "j013": .25}      # behind: how much of the thigh's turn the lowest edge takes, how much of the seat's own weights is given back to the hips (run 176: .12 and .75 stood off as a balloon in a crouch); the belt and what is tucked under it go with the hips
GF, GZ, GS = float(os.environ.get("GF", .94)), float(os.environ.get("GZ", .76)), float(os.environ.get("GS", .56))      # how much of the thigh's turn the plates in front take, and from what height all of it: more of it, or sooner, throws the lower rows up over the upper ones in a crouch; GS: at the sides behind, which a thigh turned out pushes against (run 133: with .12 there the cloth came out through the lowest course)


def like_trousers():
    """the skirt goes with the bones as the cloth under it does (hipweights.py), a little smoothed; firm at the belt; in front below the hip it follows the thigh, behind it hangs"""
    H = np.load(os.path.join(ME, "work", "hipweights.npz")); P, W, names = H["P"], H["W"], [str(x) for x in H["names"]]
    def f(c):
        q = np.array([c.x * .84, c.y * .80, np.clip(c.z, .84, 1.035)]); d = ((P - q) ** 2 * [1, 1, 1.5]).sum(1); k = np.exp(-(d - d.min()) / (2 * .022 ** 2)); w = (W * k[:, None]).sum(0) / k.sum(); b = float(sm(c.z, 1.035, 1.075)); w = w * (1 - b); o = {n: float(x) for n, x in zip(names, w) if x > .004}; o["j001"] = o.get("j001", 0)
        bk = float(sm(c.y, .02, .14)); o = {n: x * (1 if n == "j001" else 1 - PB * bk) for n, x in o.items()}; o["j001"] += max(0, 1 - b - sum(o.values())); [o.__setitem__(n, o.get(n, 0) + b * x) for n, x in BELT.items()]      # behind it hangs from the hips, so that it never closes round the seat
        g = float(sm(c.z, 1.010, GZ)) * float(ip(c.y, [.02, .14], [GF, GB + (GS - GB) * float(sm(abs(c.x), .10, .27))])); l = float(sm(c.x, -.060, .060)); o = {n: x * (1 - g) for n, x in o.items()}; o["j002"] = o.get("j002", 0) + g * l; o["j006"] = o.get("j006", 0) + g * (1 - l); t = sum(o.values()); return {n: x / t for n, x in o.items()}
    return f


ROWS = ((1.064, .938, -.0020, .0230, 11, .07, .12), (.972, .826, .0005, .0230, 10, .10, .16), (.862, .700, -.0010, .0320, 11, .14, .22))      # top, lower edge, how far out there, how many plates, half of the slit in front above and below (radians)


def courses():
    I = S.p.M1
    for r, (z0, z1, o0, o1, m, op0, op1) in enumerate(ROWS):
        for i in range(m):
            def f(U, V, O, i=i):
                U, V, O = np.broadcast_arrays(*(np.asarray(x, float) for x in (U, V, O))); op = op0 + (op1 - op0) * V; s = ((i + U * 1.16 - .08) / m) * 2 - 1; th = pi + s * (pi - op); sd = np.where((i + .5) / m < .5, 1., -1.) * (abs((i + .5) / m - .5) > 1e-6)
                z = z0 + .020 * (r == 0) * (1 - V) ** 2 * sm(-np.cos(th), -.05, .40) - (z0 - z1) * V + .010 * (2 * U - 1) ** 2 * V * 1.; P_ = bell(th, z, o0 + (o1 - .0035 * sm(-np.cos(th), -.3, .4) - .014 * (r == 2) * sm(-np.cos(th), .50, .74) - o0) * V ** 1.15 + O - (sd * .0052 * (2 * U - 1) if 2 * i != m else -.0052) + (.004 if sd.flat[0] == 0 else 0)); t = ((r == 0) * sm(z, 1.038, 1.055) * sm(-np.cos(th), -.05, .40))[..., None]; return P_ * (1 - t) + at_body(th, z, .0080 + .5 * O) * t      # behind the uppermost course is tucked under the belt
            u = np.array([.0, .24, .5, .76, 1.]); v = np.array([0, .17, .28, .52, 1.] if r == 0 else [0, .52, 1.]); U, V = np.meshgrid(u, v); H = .0110 * np.clip(1 - np.abs(U - .5) / .5, 0, 1) * (.35 + .65 * V); carved(f, u, v, H, 0., (G_ if r == 2 else E_)(th=.0065, k=1.05), part="ridge", th=.0095)      # gilt only on the lowest course; 2 * i == m: the middle plate behind lies over both its neighbours (they lay in one place there, and what came through was the dark spot of run 176)


def clasp(z):
    """a small rook in gilt on a plate"""
    p = S.p; g = lambda x, y_, o: at_body(np.asarray(x) / .165, z + np.asarray(y_), .0205 + o); I, Gd = p.M1, p.COP
    brick(lambda x, y, q: g((2 * x - 1) * .0330, -.0300 + .0600 * q, .0000 + .0065 * y), 5, (.05, .3, .05), I, p.S1, True)
    s = [-.0235, -.0185, -.0180, -.0140, -.0135, .0060, .0100, .0125, .0130, .0165]; w = [.0205, .0205, .0175, .0165, .0115, .0088, .0120, .0165, .0175, .0175]; x = L01(-1, 1, 9); P = np.stack([g(x * b, np.full(9, a), .0055 + .0095 * (b / .0205) ** .6 * np.sqrt(np.clip(1 - x ** 2, 0, 1)) ** .8) for a, b in zip(s, w)]); cells(P, Gd, n=np.broadcast_to(-Y_, P.shape))
    for i in range(3): brick(lambda a, y, q, i=i: g(.0175 * ((i + .14 + .72 * a) / 1.5 - 1), .0160 + .0080 * q, .0050 + .0085 * y), 2, (.12, .18, .14), Gd)


# ---------------------------------------------------------------- the green cloth
CZ0, CZ1 = .800, .405; PLEATS = 17; PER = (0., .22, .46, .62, .82); PROF = (0., .46, 1.0, .96, .40)


def cloth(folder, hip, fem, rows=11):
    """one sheet of heavy cloth, sewn under the lowest course, from the slit in front round the back to the slit again; what the plates cover may hardly leave its place"""
    g = np.random.default_rng(9); x = np.r_[np.ravel([[i + q for q in PER] for i in range(PLEATS)]), PLEATS]; h = np.r_[np.tile(PROF, PLEATS), 0.]; s = x / PLEATS * 2 - 1; h = np.where(s > 0, h[::-1], h); amp = np.interp(x, np.arange(PLEATS + 1), g.uniform(.8, 1.25, PLEATS + 1)); amp = (amp + amp[::-1]) / 2; k = np.r_[0, .06, L01(.18, 1, rows - 2)]; P, N_ = np.zeros((rows, len(s), 3)), np.zeros((rows, len(s), 3))
    for i, q in enumerate(k): th = pi + s * (pi - (.19 + .10 * q)); front = np.cos(th); hem = CZ1 + .100 * np.clip(front, 0, 1) ** 2; z = CZ0 - (CZ0 - hem) * q; A = np.interp(q, [0, .2, .5, 1], [.005, .012, .021, .030]) * amp; P[i] = bell(th, z, -.0185 + .021 * sm(q, .24, .62) + A * h - .5 * A); N_[i] = nr(th)
    P = cut(P, fem); uv = np.stack(put(S.p.S4, *np.broadcast_arrays((.02 + .96 * (.5 + .5 * s))[None], (.985 - .955 * k)[:, None])), -1); soft.SHEETS.append((P, uv, N_, 2)); f = np.broadcast_to(np.interp(CZ0 - (CZ0 - CZ1) * k, [.56, .67, .74], [1., .10, .015])[:, None], P.shape[:2])
    J, W = np.zeros(P.shape[:2] + (4,), int), np.zeros(P.shape[:2] + (4,))
    for a in np.ndindex(P.shape[:2]):
        q = sorted(hip(Vector(P[a])).items(), key=lambda y: -y[1])[:4]; t = sum(y for _, y in q)
        for c, (nm, y) in enumerate(q): J[a][c], W[a][c] = int(nm[1:]), y / t
    np.savez(os.path.join(folder, "work", "chest_soft.npz"), count=1, P0=P, U0=uv, N0=N_, pin0=2, free0=1., J0=J, W0=W); np.savez(os.path.join(folder, "work", "skirt_free.npz"), free=f); json.dump([], open(os.path.join(folder, "work", "chest_chains.json"), "w")); print("KIT cloth skirt", P.shape, "particles", P.shape[0] * P.shape[1])


import json
