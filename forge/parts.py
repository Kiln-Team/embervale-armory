"""The Armourer's forge, part by part. parts() gives [(name, material, sparse Mesh or None, dense Mesh or None, cell)]:
parts of one cell are baked together (rivets and engraving stand only in the dense mesh of the part they sit on)."""
import math
import numpy as np
from shapes import *  # noqa
DEL = None                                                              # mathutils' delaunay_2d_cdt, set by the caller


class Shop:
    def __init__(s): s.P = []; s.cell = 0; s.r = np.random.default_rng(21)
    def new(s): s.cell += 1; return s.cell
    def put(s, name, mat, make, cell=None, only=None):
        """make(hi) -> Mesh, for both densities; only="hi": baked onto the cell's sparse part"""
        s.P.append((name, mat, None if only == "hi" else make(False), make(True), cell or s.new()))


def R3(*m):
    o = np.eye(3)
    for a, d in m: o = rot(a, d) @ o
    return o


def stone(S, c, size, drop=(), M=None, r=.022, amount=.012, taper=(1, 1), n=1, mat="STONE", grain=2, nh=26):
    seed = float(S.r.random() * 40); size = np.asarray(size, float); c = np.asarray(c, float); tilt = R3(("x", S.r.normal(0, .7)), ("z", S.r.normal(0, .8)))
    def make(hi):
        m = block(size, r, nh if hi else n, () if hi else drop, taper, grain); hewn(m, amount, seed, .11, .0045 if hi else 0, .035); m.L = m.L + seed * 3
        return m.move((np.eye(3) if M is None else M) @ tilt, c)
    S.put("stone", mat, make)


def course(S, ax, a0, a1, face, sg, z0, z1, depth, wish, holes=(), gap=.012, drop=(), skew=0.):
    """One row of stones along x or y with its outer face at `face`, pointing to sg; holes: stretches left open."""
    runs, at = [], a0
    for h0, h1 in sorted(holes): runs.append((at, h0)); at = h1
    runs.append((at, a1))
    for b0, b1 in runs:
        L = b1 - b0
        if L < .05: continue
        n = max(1, int(round(L / wish + skew))); w = 1 + S.r.uniform(-.28, .28, n); w = w / w.sum() * L; p = b0
        for k in w:
            d = depth * S.r.uniform(.92, 1.0); out = S.r.uniform(-.006, .010); mid = p + k / 2; y = face + sg * (out - d / 2); z = (z0 + z1) / 2; back = ("-" if sg > 0 else "+") + ("y" if ax == "x" else "x")
            sz = (k - gap, d, z1 - z0 - gap) if ax == "x" else (d, k - gap, z1 - z0 - gap); stone(S, (mid, y, z) if ax == "x" else (y, mid, z), sz, (back,) + tuple(drop), nh=(22, 14, 18) if ax == "x" else (14, 22, 18), grain=0 if ax == "x" else 1); p += k


def rivet(S, c, d, r, cell, mat="COPPER", only="hi"):
    d = unit(d); a = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))); M = np.stack([a, np.cross(d, a), d], 1)
    S.put("rivet", mat, lambda hi: lathe([(r, -r * .4), (r, 0), (r * .86, r * .36), (r * .5, r * .62), (0, r * .72)] if hi else [(r, -r * .2), (r * .8, r * .4), (0, r * .7)], 18 if hi else 6).move(M, c), cell, only)


def mark(S, place, size, high, foot, mat, cell=None, only=None, step=(.030, .0060)):
    """The Flameguard's mark: place(points in its plane, height) -> world."""
    for i, P in enumerate(MARK):
        def make(hi, P=P, lift=(.0, .0, -.18, -.18, -.24, 0)[i]):
            m = pillow(np.asarray(P) * size, step[1] if hi else step[0], high * (1 + lift), foot * (1 + lift * .5), DEL, (.034 if i == 5 else .075) * size); m.L = m.V.copy() + i; m.V = place(m.V); return m
        S.put("mark%d" % i, mat, make, cell, only)


def parts():
    S = Shop(); X0, X1, Y0, Y1 = -.98, .30, -.22, .73; AX, AR, AZ = -.34, .195, .245
    # ---- the hearth: a core of mortar, a plinth, three rows of stones, an arch over the ash mouth
    for c, s in (((-.75, .255, .36), (.41, .89, .70)), ((.07, .255, .36), (.41, .89, .70)), ((AX, .255, .585), (.42, .89, .25)), ((AX, .60, .24), (.42, .20, .46))):
        S.put("core", "MORTAR", lambda hi, c=c, s=s: hewn(block(s, .004, 40 if hi else 2, () if hi else ("-z", "+z", "+y")), 0, 1, .1, .006 if hi else 0, .02).move(t=c))
    def hole(z): d = AR + .125; return [(AX - (d if z < AZ else math.sqrt(max(d * d - (z - AZ) ** 2, 0))) - .004, AX + (d if z < AZ else math.sqrt(max(d * d - (z - AZ) ** 2, 0))) + .004)] if z - AZ < d - .02 else []
    Z = [0, .125, .32, .52, .695]
    for i in range(4):
        z0, z1 = Z[i], Z[i + 1]; o = .030 if i == 0 else 0; dr = ("-z",) if i == 0 else (); e = .15 if i % 2 else 0
        course(S, "x", X0 - o + (0 if e == 0 else 0), X1 + o, Y0 - o, -1, z0, z1, .15, .235, hole(max(z0, min(z1, (z0 + z1) / 2 - .02))) if i else [(AX - AR - .125, AX + AR + .125)], drop=dr, skew=.2 * (i % 2)); course(S, "y", Y0 + .15 - o, Y1 + o, X0 - o, -1, z0, z1, .15, .25, drop=dr, skew=.4 * (i % 2))
        course(S, "y", Y0 + .15 - o, Y1 + o, X1 + o, 1, z0, z1, .15, .25, drop=dr, skew=.4 * (1 - i % 2)); course(S, "x", X0 + .15, X1 - .15, Y1 + o, 1, z0, z1, .15, .30, drop=dr)
    for sg in (-1, 1):                                                   # the arch: two posts of stone, then nine wedges
        for z0, z1 in ((0, .125), (.125, AZ)): stone(S, (AX + sg * (AR + .060), Y0 - .012 + .10, (z0 + z1) / 2), (.115, .20, z1 - z0 - .010), ("+y",), nh=20)
    for k in range(9):
        a = (k + .5) / 9 * 180; w0, w1 = AR * math.pi / 9, (AR + .125) * math.pi / 9; key = .018 if k == 4 else 0
        stone(S, (AX + math.cos(math.radians(a)) * (AR + .062 + key / 2), Y0 - .012 - key * .6 + .10, AZ + math.sin(math.radians(a)) * (AR + .062 + key / 2)), ((w0 + w1) / 2 - .010, .20, .125 + key), ("+y",), R3(("y", 90 - a)), r=.016, amount=.007, taper=(1.24, 1), nh=20)
    S.put("ash floor", "ASH", lambda hi: hewn(block((.44, .56, .05), .01, (34, 34, 3) if hi else (3, 4, 1), () if hi else ("-z", "+y", "-x", "+x")), 0, 3, .1, .012 if hi else 0, .08).move(t=(AX, .06, .035)))
    lumps(S, 26, lambda u, v: (AX + (u - .5) * .33, -.13 + v * .36, .066 + .050 * v + .028 * (1 - (2 * u - 1) ** 2)), .030, 5)
    # ---- the table: slabs round the fire pot
    T0, T1, o = .695, .785, .035; FX0, FX1, FY0, FY1 = -.68, .00, -.085, .455
    def slab(x0, x1, y0, y1, drop=()): stone(S, ((x0 + x1) / 2, (y0 + y1) / 2, (T0 + T1) / 2), (x1 - x0 - .008, y1 - y0 - .008, T1 - T0), drop, r=.018, amount=.008, n=(3, 2, 1), nh=(44, 30, 10))
    for x0, x1 in ((X0 - o, -.60), (-.60, -.13), (-.13, X1 + o)): slab(x0, x1, Y0 - o, FY0)
    slab(X0 - o, FX0, FY0, .20); slab(X0 - o, FX0, .20, .50); slab(FX1, X1 + o, FY0, .16); slab(FX1, X1 + o, .16, .50); slab(X0 - o, X1 + o, .455, Y1 + .02)
    pc = S.new()                                                         # the pot's iron frame, riveted at its corners, and the bed of coals
    for a, b, u in (((FX0, FY0), (FX1, FY0), 0), ((FX1, FY0), (FX1, FY1), 1), ((FX1, FY1), (FX0, FY1), 0), ((FX0, FY1), (FX0, FY0), 1)):
        a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); cell = S.new()
        S.put("pot rim", "IRON", lambda hi, a=a, b=b, d=d: hewn(sweep(np.column_stack([np.linspace(a - d * .036, b + d * .036, 30 if hi else 4), np.full(30 if hi else 4, .795)]), .036, .020, 16 if hi else 8, .3), .0, 5, .06, .0012 if hi else 0, .02), cell)
        for f in (.0, .33, .67, 1.): rivet(S, (*(a + (b - a) * f), .815), (0, 0, 1), .0105, cell, "COPPER")
        S.put("pot wall", "IRON", lambda hi, a=a, b=b, d=d: block((np.linalg.norm(b - a), .012, .10), .003, 2, ()).move(R3(("z", math.degrees(math.atan2(d[1], d[0])))), (*((a + b) / 2), .745)))
    S.put("coal bed", "COAL", lambda hi: bed(hi, (FX0 + FX1) / 2, (FY0 + FY1) / 2, FX1 - FX0 - .03, FY1 - FY0 - .03))
    lumps(S, 74, lambda u, v: (FX0 + .05 + u * (FX1 - FX0 - .10), FY0 + .05 + v * (FY1 - FY0 - .10), .752 + .115 * max(0, 1 - ((2 * u - 1) ** 2 * .9 + (2 * v - 1) ** 2 * .9)) ** .8), .036, 9)
    # ---- behind the fire: a wall of stone, hood and pipe of black iron
    for i, (z0, z1) in enumerate(((.785, .945), (.945, 1.11), (1.11, 1.29))): course(S, "x", X0 + .02, X1 - .02, .50, -1, z0, z1, .23, .26, skew=.4 * (i % 2)); 
    for i, (z0, z1) in enumerate(((.785, .945), (.945, 1.11), (1.11, 1.29))): course(S, "x", X0 + .02, X1 - .02, Y1 + .005, 1, z0, z1, .12, .32, skew=.4 * (1 - i % 2))
    S.put("wall core", "MORTAR", lambda hi: hewn(block((X1 - X0 - .12, .19, .50), .004, 30 if hi else 2, () if hi else ("-z", "+z")), 0, 1, .1, .006 if hi else 0, .02).move(t=(AX, .617, 1.035)))
    hx0, hx1, hy0, hy1 = X0 + .005, X1 - .005, -.195, .745; hz0, hz1, hz2 = 1.245, 1.375, 1.875; hc, hw = (AX, .455), .135
    def ring(x0, x1, y0, y1, z, r, n): return np.vstack([[(cx + r * math.cos(a), cy + r * math.sin(a), z) for a in np.linspace(q, q + math.pi / 2, n)] for cx, cy, q in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, math.pi / 2), (x0 + r, y0 + r, math.pi), (x1 - r, y0 + r, math.pi * 1.5))])
    top = (hc[0] - hw, hc[0] + hw, hc[1] - hw, hc[1] + hw)
    def hoodat(f, r=0.): a = np.array([hx0, hx1, hy0, hy1]); b = np.array(top); return a + (b - a) * f
    hood = S.new()
    def side(sg, hi, inset=0., back=False):
        """one plate of the hood: 0 front, 1 right, 2 back, 3 left; skirt and slope, beaten by hand"""
        nu, nv = (90, 80) if hi else (5, 5); u = np.linspace(0, 1, nu); prof = [(0, hz0), (0, hz1)] if not hi else [(0, z) for z in np.linspace(hz0, hz1, 14)]; prof += [(f, hz1 + (hz2 - hz1) * f) for f in np.linspace(0, 1, nv)[1:]]
        V, L = [], []
        for f, z in prof:
            x0, x1, y0, y1 = hoodat(f); C = [np.array(q) for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; a, b = C[sg], C[(sg + 1) % 4]; q = a + (b - a) * u[:, None]; n = np.array([(0, -1), (1, 0), (0, 1), (-1, 0)][sg], float); nz = .55 if f > 0 else 0; bow = np.sin(math.pi * u) * .010 * math.sin(math.pi * min(1, f * 1.0)) ; q = q + n * (bow - inset)[:, None]; V.append(np.column_stack([q, np.full(nu, z - inset * nz)])); L.append(np.column_stack([u * np.linalg.norm(b - a), np.full(nu, sg * 2.), np.full(nu, z * 1.1)]))
        n = nu; F = [(r * n + k, r * n + k + 1, (r + 1) * n + k + 1, (r + 1) * n + k) for r in range(len(prof) - 1) for k in range(n - 1)]; m = Mesh(np.vstack(V), [f[::-1] for f in F] if back else F, np.vstack(L))
        if hi and not back: d = np.array([(0, -1, .5), (1, 0, .5), (0, 1, .5), (-1, 0, .5)][sg]); d = d / np.linalg.norm(d); m.V = m.V + d * (np.minimum(noise(m.L, .055), .2) * .0034 + noise(m.L, .22) * .004)[:, None]
        return m
    cells = [S.new() for _ in range(4)]
    for sg in range(4): S.put("hood", "IRON", lambda hi, sg=sg: side(sg, hi), cells[sg]); S.put("hood inside", "SOOT", lambda hi, sg=sg: side(sg, False, .012, True))
    def lip(z, w, h, g, name, mat="COPPER", n=2, engrave=True):
        C = [np.array(q) for q in ((hx0 - g, hy0 - g), (hx1 + g, hy0 - g), (hx1 + g, hy1 + g), (hx0 - g, hy1 + g))]
        for k in range(4):
            a, b = C[k], C[(k + 1) % 4]; d = unit(b - a); cell = S.new(); m = 60 if engrave else 20
            S.put(name, mat, lambda hi, a=a, b=b, d=d: sweep(np.column_stack([np.linspace(a - d * w * .9, b + d * w * .9, 60 if hi else 2), np.full(60 if hi else 2, z)]), w, h, 16 if hi else 8, .35), cell)
            if engrave:
                nr = np.array([(0, -1), (1, 0), (0, 1), (-1, 0)][k], float); L = np.linalg.norm(b - a); q = max(3, int(L / .098))
                for i in range(q): c = a + d * (i + .5) / q * L + nr * (w - .001); rivet(S, (*c, z), (*nr, 0), .0105, cell, "COPPER")
                for zz in (-1, 1): S.put("bead", mat, lambda hi, a=a, b=b, zz=zz, nr=nr: sweep(np.column_stack([np.linspace(a, b, 40) + nr * w * .92, np.full(40, z + zz * h * .72)]), .0032, None, 8), cell, "hi")
    lip(hz0 + .030, .014, .030, .006, "hood band"); lip(hz1, .011, .011, .004, "hood edge", engrave=False)
    for k, (sx, sy) in enumerate(((0, 2), (1, 2), (1, 3), (0, 3))):      # copper seams on the four corners of the slope
        cell = S.new(); a, b = np.array([(hx0, hx1)[sx], (hy0, hy1)[sy - 2], hz1]), np.array([top[sx], top[sy], hz2]); S.put("hood seam", "COPPER", lambda hi, a=a, b=b: sweep(np.linspace(a, b, 60 if hi else 3), .015, .010, 14 if hi else 6, None, up=(0, 0, 1)), cell)
        for f in np.linspace(.08, .92, 7): d = np.array([(-1, 1)[sx], (-1, 1)[sy - 2], .55]); rivet(S, a + (b - a) * f + unit(d) * .012, d, .0085, cell)
    f0, f1 = np.array([AX, hy0, hz1]), np.array([AX, top[2], hz2]); up = unit(f1 - f0); nrm = np.array([0, -up[2], up[1]]); L = np.linalg.norm(f1 - f0)
    mark(S, lambda V: f0 + up * L * .10 + V[:, :1] * np.array([1., 0, 0]) + V[:, 1:2] * up + V[:, 2:] * nrm + nrm * .004, .445, .026, .010, "COPPER")
    def tube(z0, z1, r0, r1, name, mat="IRON", a=0.):
        S.put(name, mat, lambda hi: hewn(lathe([(r0 + (r1 - r0) * t, z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 40 if hi else 2)], 60 if hi else 16), 0, 4, .1, .0025 if hi else 0, .05).move(t=(*hc, 0)))
    tube(1.86, 2.13, .118, .112, "pipe")
    def band(z, r, h, w, name, sides=16, mat="COPPER"): S.put(name, mat, lambda hi: lathe([(r - .01, z - h), (r + w * .7, z - h), (r + w, z - h * .5), (r + w, z + h * .5), (r + w * .7, z + h), (r - .01, z + h)], 64 if hi else sides).move(t=(*hc, 0)))
    S.put("pipe foot", "COPPER", lambda hi: lathe([(.198, 1.862), (.200, 1.880), (.180, 1.892), (.150, 1.900), (.134, 1.920), (.130, 1.945), (.112, 1.950)], 64 if hi else 16).move(t=(*hc, 0))); band(2.125, .112, .018, .016, "pipe collar"); S.put("pipe throat", "SOOT", lambda hi: lathe([(.104, 2.143), (.100, 1.98), (0, 1.98)], 16).move(t=(*hc, 0)))
    for k in range(8):                                                   # the crest of flames, as on the set's helm
        a = k / 8 * TAU + .2; big = k % 2 == 0
        def flame(hi, a=a, big=big):
            n = 24 if hi else 6; t = np.linspace(0, 1, n); H_ = .165 if big else .115; w = (.034 if big else .026) * (np.sin(math.pi * np.clip(t * .8 + .22, 0, 1)) ** .8) * (1 - t ** 4) + .0015; r = .121 + .030 * np.sin(t * 2.6); lean = .10 * np.sin(t * 4.2) * t; return sweep(np.stack([(r * np.cos(a + lean)), (r * np.sin(a + lean)), 2.128 + H_ * t], 1), w, .0075 * (1 - t) + .0015, 16 if hi else 6, None, up=(math.cos(a), math.sin(a), 0)).move(t=(*hc, 0))
        S.put("crest", "COPPER", flame)
    for x in (hx0 + .035, hx1 - .035):                                   # two twisted posts under the hood's front corners
        S.put("post", "IRON", lambda hi, x=x: sweep(np.column_stack([np.full(120 if hi else 16, x), np.full(120 if hi else 16, hy0 + .045), np.linspace(.80, 1.25, 120 if hi else 16)]), .0165, None, 4, 0, twist=24.))
        for z, r in ((.803, .040), (1.025, .031), (1.228, .036)): S.put("post collar", "COPPER", lambda hi, x=x, z=z, r=r: lathe([(.012, -r * .60), (r * .8, -r * .52), (r, -r * .1), (r, r * .1), (r * .8, r * .52), (.012, r * .6)], 32 if hi else 10).move(t=(x, hy0 + .045, z)))
    tools(S, X0, X1, Y0); bellows(S, X1); anvil(S); return S.P


def bed(hi, cx, cy, w, h):
    n = 60 if hi else 7; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing="ij"); z = .735 + .10 * np.clip(1 - .9 * u ** 2 - .9 * v ** 2, 0, 1) ** .8; V = np.stack([cx + u * w / 2, cy + v * h / 2, z], -1).reshape(-1, 3)
    if hi: V[:, 2] += fbm(V, .03) * .012
    return Mesh(V, [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)])


def lumps(S, count, at, size, seed):
    r = np.random.default_rng(seed); done = []
    for i in range(count):
        for _ in range(40):
            p = np.array(at(*r.random(2)))
            if all(np.linalg.norm(p[:2] - q[:2]) > size * 1.02 for q in done): break
        done.append(p); M = R3(("x", r.uniform(0, 360)), ("z", r.uniform(0, 360))); sc = size * r.uniform(.72, 1.25, 3) * (1, .85, .75); sd = r.uniform(0, 50)
        def make(hi, p=p, M=M, sc=sc, sd=sd):
            k, n = (22, 30) if hi else (4, 6); t = np.linspace(0, math.pi, k); m = lathe([(math.sin(x) if 0 < j < k - 1 else 0, -math.cos(x)) for j, x in enumerate(t)], n); d = unit(m.V); q = d * .9 + sd
            C = unit(np.random.default_rng(int(sd * 99)).normal(size=(9, 3))); cut = np.min(np.where(d @ C.T > .05, .80 / np.maximum(d @ C.T, .05), 9), axis=1); R = np.minimum(1.12, cut) * (1 + .10 * noise(q, .8)); R = R * (1 + .035 * fbm(d * 1.0 + sd, .22, 3)) if hi else R; m.V = d * R[:, None] * sc; m.L = m.V + sd; return m.move(M, p)
        S.put("coal", "COAL", make)


def bar(S, name, mat, P, w, h=None, sides=8, box=None, n=(6, 60), cell=None, only=None, up=(0, 0, 1), rough=.0, twist=0., amp=0.):
    P = np.asarray(P, float); f = lambda v, k: v if np.isscalar(v) or v is None else np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(v)), v)
    def make(hi):
        k = n[1] if hi else n[0]; m = sweep(arc(P, k) if len(P) > 2 else np.linspace(P[0], P[1], k), f(w, k), f(h, k), (24 if box is None else 16) if hi else sides, box, up, twist=twist)
        if hi and rough: m.V = m.V + unit(np.column_stack([m.L[:, :2], 0 * m.L[:, 0]]) @ np.eye(3))[:, :3] * 0 + fbm(m.V, .03)[:, None] * rough * np.array([.6, .6, .3])
        return m
    S.put(name, mat, make, cell, only)


def beam(S, a, b, w, h, seed, up=(0, 0, 1), name="beam"):
    """An oak beam from a to b with worn edges, its grain along it."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); T = (b - a) / L; X = unit(np.cross(up, T)); M = np.stack([X, np.cross(T, X), T], 1)
    def make(hi): m = block((w, h, L), min(w, h) * .13, (10, 10, 60) if hi else (1, 1, 2)); hewn(m, .0, seed, .1); m.V = m.V + unit(m.V * (1, 1, 0)) * (noise(m.V * (1, 1, .35) + seed, .07) * .0022)[:, None]; m.L = m.L + seed; return m.move(M, (a + b) / 2)
    S.put(name, "WOOD", make)


def tools(S, X0, X1, Y0):
    y, z = Y0 - .075, .635                                               # the rail on the hearth's front
    bar(S, "rail", "IRON", [(X0 + .02, y, z), (X1 - .01, y, z)], .0115, n=(2, 60), sides=8, rough=.001)
    for x in (X0 + .02, X1 - .01): S.put("rail end", "COPPER", lambda hi, x=x: lathe([(0, -.024), (.014, -.020), (.020, -.004), (.020, .008), (.012, .018), (0, .022)], 28 if hi else 8).move(R3(("y", 90)), (x, y, z)))
    for x in (X0 + .10, AXR := -.34, X1 - .07): bar(S, "bracket", "IRON", [(x, y - .002, z + .004), (x, y + .030, z - .010), (x, Y0 + .012, z - .002)], .016, .009, n=(3, 24), box=.4)
    def hook(x): bar(S, "hook", "IRON", [(x, y + .016, z + .004), (x, y + .004, z + .018), (x, y - .013, z + .008), (x, y - .013, z - .030), (x, y - .020, z - .046), (x, y - .033, z - .040)], .0045, n=(6, 40), sides=5, up=(1, 0, 0)); return np.array((x, y - .021, z - .048))
    def tongs(x, L, tilt, jaw):
        c = hook(x); M = R3(("y", tilt)); cell = [S.new(), S.new()]
        for sg in (-1, 1):
            P = [(sg * .020, 0, .012), (sg * .024, 0, -L * .20), (sg * .015, 0, -L * .55), (-sg * .002, -sg * .005, -L * .72), (-sg * jaw, -sg * .004, -L * .82), (-sg * jaw * .9, 0, -L * .92), (-sg * .008, 0, -L)]
            bar(S, "tongs", "IRON", np.asarray(P) @ M.T + c + (0, -.004 - .004 * sg, 0), [.0068, .0068, .0075, .0105, .0095, .0085, .0060], [.0065, .0065, .0070, .0062, .0070, .0075, .0065], sides=6, n=(11, 90), box=.6 if False else None, up=(0, 1, 0), rough=.0014, cell=cell[sg > 0])
        S.put("tongs pin", "COPPER", lambda hi: lathe([(.011, -.013), (.011, .009), (.008, .014), (0, .016)], 20 if hi else 6).move(R3(("x", 90)), np.array([0, 0, -L * .72]) @ M.T + c + (0, -.006, 0)))
    tongs(-.865, .43, 3, .030); tongs(-.735, .39, -4, .020)
    c = hook(-.63); bar(S, "poker", "IRON", [c + (.0, 0, .014), c + (.014, 0, 0), c + (0, 0, -.018), c + (0, 0, -.10), c + (0, 0, -.33), c + (.012, 0, -.40), c + (.045, 0, -.405)], [.0045, .0045, .0055, .0065, .0065, .0060, .0025], sides=5, n=(10, 70), up=(0, 1, 0), rough=.001)
    apron(S, .115, y - .018, z + .012); 
    # a cross-peen hammer and three bars of metal on the table
    M = R3(("z", -28)); o = np.array((.155, -.135, .815))
    S.put("hammer", "STEEL", lambda hi: loft([np.array([(sx * w, sy * h) for sx, sy in ((1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7), (-1, -.7), (-.7, -1), (.7, -1))]) @ np.array([[0, 1, 0], [0, 0, 1]]) + (x, 0, 0) for x, w, h in ((-.062, .021, .021), (-.056, .0245, .0245), (-.034, .0235, .0235), (-.028, .019, .019), (-.016, .022, .022), (.016, .022, .022), (.028, .019, .021), (.050, .022, .012), (.066, .023, .0045))]).move(R3(("x", 0)) @ np.eye(3)).move(M, o + (0, 0, .006)))
    bar(S, "hammer shaft", "WOOD", [np.array((0, -.022, 0)) @ M.T + o, np.array((0, .06, .001)) @ M.T + o, np.array((0, .17, .000)) @ M.T + o, np.array((0, .30, -.004)) @ M.T + o], [.0095, .0095, .0125, .0135], [.0125, .0125, .0150, .0155], n=(5, 40), sides=8)
    for i, (x, yy, zz, a, mat) in enumerate(((-.90, .03, .790, 84, "STEEL"), (-.815, .035, .790, 96, "COPPER"), (-.856, .03, .829, 78, "STEEL"))): S.put("ingot", mat, lambda hi, a=a, x=x, yy=yy, zz=zz, i=i: hewn(block((.20, .066, .040), .006, (24, 10, 6) if hi else (1, 1, 1), taper=(.90, .72)), .0015, i, .05, .0012 if hi else 0, .02).move(R3(("z", a)), (x, yy, zz + .018)))


def apron(S, x, y, z):
    """The smith's apron on the rail: dark red leather, the mark painted on it."""
    cell = S.new(); W_, H_ = .30, .455
    def lay(q):                                                          # flat (x across, y down from the rail, z out) -> hanging, in folds
        u, d, o = q[:, 0], q[:, 1], q[:, 2]; t = np.clip(d / H_, 0, 1); fold = .0125 * np.sin(u * 34 + 1.2 + t * 1.6) * (.30 + .7 * t) + .010 * np.sin(u * 15 - t) * t; pinch = 1 - .14 * np.exp(-(d / .06) ** 2) + .03 * t
        return np.column_stack([x + u * pinch + .006 * np.sin(d * 14), y - .020 * np.exp(-(d / .035) ** 2) * 0 - .012 - fold - o - .018 * (1 - np.exp(-d / .10)), z - d + .0 * u])
    def sheet(hi):
        nu, nv = (70, 100) if hi else (11, 9); u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing="ij"); wide = W_ / 2 * (.80 + .20 * np.clip((v - .10) / .22, 0, 1)); low = H_ * (1 - .10 * np.abs(u) ** 2.2); f = np.stack([u * wide, v * low, 0 * u], -1).reshape(-1, 3); o = []
        for s, t in ((1, .0032), (-1, -.0032)): q = f.copy(); q[:, 2] = t; o.append(q)
        V = np.vstack([lay(q) for q in o]); L = np.vstack(o); n = nu * nv; F = []
        for i in range(nu - 1):
            for j in range(nv - 1): a, b, c, d = i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1; F += [(d, c, b, a), (n + a, n + b, n + c, n + d)]
        rim = [i * nv for i in range(nu)] + [(nu - 1) * nv + j for j in range(1, nv)] + [i * nv + nv - 1 for i in range(nu - 2, -1, -1)] + [j for j in range(nv - 2, 0, -1)]
        for a, b in zip(rim, rim[1:] + rim[:1]): F.append((a, b, n + b, n + a))
        m = Mesh(V, F, L[:, [0, 2, 1]]); 
        if hi: m.V[:, 1] += (fbm(m.L, .05) * .0022)
        return m
    S.put("apron", "RED", sheet, cell); mark(S, lambda V: lay(np.column_stack([V[:, 0], .365 - V[:, 1], V[:, 2] + .0030])), .225, .0006, .0010, "PAINT", cell, "hi", (.03, .0055))
    def stitch(hi):
        m = None
        for sg in (-1, 1):
            for v in np.arange(.02, .92, .0125): a = np.array([(sg * (W_ / 2 * (.80 + .20 * min(1, max(0, (v + d - .10) / .22))) - .010), (v + d) * H_ * (1 - .08), .0036) for d in (0, .0075, .015)]); k = sweep(lay(a), .0013, None, 6); m = k if m is None else m.add(k)
        return m
    S.put("stitch", "THREAD", stitch, cell, "hi")


def bellows(S, X1):
    ox, oy, z0 = X1 + .125, .345, .610; Lb = .555
    def outline(n):
        t = np.linspace(0, 1, n); half = .040 + .195 * np.sin(np.clip(t * 1.06, 0, 1) ** .85 * math.pi * .60) ** 1.35; half = np.where(t > .90, half * np.sqrt(np.clip(1 - ((t - .90) / .102) ** 2, 0, 1)) + .0, half); x = t * Lb; A = np.column_stack([x, half]); B = np.column_stack([x, -half])[::-1]; return np.vstack([B, A[:-1]])[::1]
    tilt = lambda P, a, z: np.column_stack([P[:, 0] * math.cos(a) - 0, P[:, 1], z + P[:, 0] * math.sin(a)]) + (ox, oy, 0)
    A = math.radians(24); 
    def board(a, z, name):
        def make(hi):
            P = outline(60 if hi else 14); secs = []
            for k, (dz, g) in enumerate(((0, .94), (.005, .985), (.0125, 1.), (.020, .985), (.025, .94)) if hi else ((0, .97), (.0125, 1.), (.025, .97))): c = np.array([Lb * .55, 0]); q = c + (P - c) * g; w = tilt(q, a, z); w = w + np.array([-math.sin(a), 0, math.cos(a)]) * dz; secs.append(w)
            m = loft(secs); m.L = m.V[:, [1, 2, 0]] + z; return m
        c = S.new(); S.put(name, "WOOD", make, c); up = np.array([-math.sin(a), 0, math.cos(a)])
        for t in np.linspace(.12, .86, 6):
            i = int(t * 59)
            for sg in (-1, 1): h = np.interp(t, np.linspace(0, 1, 60), outline(60)[60 - 1 - np.arange(60)][:, 1] * -1); w = tilt(np.array([[t * Lb, sg * (h - .020)]]), a, z)[0] + up * .025; rivet(S, w, up, .0085, c)
        return c
    board(0, z0, "bellows board"); lid = board(A, z0 + .058, "bellows lid")
    def skin(hi):
        P = outline(70 if hi else 15); n = 61 if hi else 9; secs, loc = [], []; per = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); a, b = tilt(P, 0, z0 + .022), tilt(P, A, z0 + .058 + .002); c = np.array([Lb * .55, 0])
        for t in np.linspace(0, 1, n):
            open_ = np.clip(P[:, 0] / Lb, 0, 1); f = (1 - abs(2 * ((t * 4) % 1) - 1)) if 0 < t < 1 else 0; q = P + (P - c) / (np.linalg.norm(P - c, axis=1, keepdims=True)) * ((-.006 - .034 * (1 - f) * open_ + .012 * f) [:, None]); s = tilt(q, 0, 0); s[:, 2] = a[:, 2] + (b[:, 2] - a[:, 2]) * t; s[:, 0] = s[:, 0] + (b[:, 0] - a[:, 0]) * t; secs.append(s); loc.append(np.column_stack([per, np.full(len(P), t * .45), np.full(len(P), 0.)]))
        m = loft(secs, False); m.F = [f[::-1] for f in m.F]; m.L = np.vstack(loc)
        if hi: k = np.sin(m.L[:, 0] * 95 + 5 * noise(m.L * (1, 0, 0), .10)) * .0022 + fbm(m.V, .035) * .0045; d = unit((m.V - (ox + Lb * .55, oy, z0 + .1)) * (1, 1, 0)); m.V = m.V + d * k[:, None]
        return m
    S.put("bellows skin", "LEATHER", skin)
    S.put("nozzle", "IRON", lambda hi: hewn(lathe([(.060, .035), (.062, .010), (.050, 0), (.040, -.03), (.028, -.10), (.024, -.19)], 40 if hi else 10), 0, 6, .1, .0016 if hi else 0, .03).move(R3(("y", 90)), (ox, oy, z0 + .042))); S.put("nozzle ring", "COPPER", lambda hi: lathe([(.036, -.045), (.050, -.042), (.052, -.032), (.046, -.022), (.036, -.020)], 40 if hi else 10).move(R3(("y", 90)), (ox, oy, z0 + .042)))
    # its stand: four legs, rails, two bearers
    for i, (x, y, sx, sy) in enumerate(((ox + .06, oy - .165, -1, -1), (ox + .06, oy + .165, -1, 1), (ox + .46, oy - .185, 1, -1), (ox + .46, oy + .185, 1, 1))): beam(S, (x + sx * .012, y + sy * .018, 0), (x, y, z0 - .055), .058, .058, 11 + i, (0, 1, 0), "leg")
    for i, x in enumerate((ox + .06, ox + .46)): beam(S, (x, oy - .235, z0 - .028), (x, oy + .235, z0 - .028), .062, .056, 17 + i, (0, 0, 1), "bearer")
    for i, y in enumerate((oy - .175, oy + .175)): beam(S, (ox + .02, y + (-.01, .01)[i], .165), (ox + .50, y + (-.01, .01)[i], .165), .034, .050, 21 + i, (0, 0, 1), "rail")
    # the lever over it: post, arm, chain to the lid, rope with a grip
    px, py = ox + .505, .685; beam(S, (px, py, 0), (px, py, 1.40), .066, .066, 31, (0, 1, 0), "lever post"); a, b = np.array((px, py + .035, 1.375)), np.array((px - .055, -.045, 1.300)); d = unit(b - a); beam(S, a + (0, 0, .050), b + (0, 0, .050), .040, .054, 33, (0, 0, 1), "lever arm")
    for z in (1.365, .30): 
        c = S.new(); S.put("strap", "IRON", lambda hi, z=z: block((.078, .078, .034), .006, 16 if hi else 1, () if hi else ("+z", "-z") if False else ()).move(t=(px, py, z)), c); [rivet(S, (px, py - .040, z), (0, -1, 0), .010, c), rivet(S, (px - .040, py, z), (-1, 0, 0), .010, c)]
    S.put("pivot", "COPPER", lambda hi: lathe([(0, -.050), (.016, -.048), (.018, -.042), (.018, .042), (.016, .048), (0, .050)], 24 if hi else 8).move(R3(("y", 90)), (px, py, 1.425)))
    e = tilt(np.array([[Lb * .90, 0.]]), A, z0 + .083)[0]; t = (e[1] - a[1]) / (b[1] - a[1]); h = a + (b - a) * t + (0, 0, .022); n = 8; S.put("lid eye", "IRON", lambda hi: ringlet(.017, .0048, hi).move(R3(("x", 90)), e + (0, 0, .012)))
    for i in range(n):
        c = e + (h - e) * ((i + .75) / n); q = R3(("x", 90), ("z", 90 * (i % 2) + 20)); S.put("link", "IRON", lambda hi, c=c, q=q: ringlet(.0165, .0045, hi, 1.75).move(q, c))
    r0 = b + (0, .05, .045) + d * .01; bar(S, "rope", "ROPE", [r0 + (0, 0, .034), r0 + (.004, -.002, -.08), r0 + (-.002, .002, -.20), r0 + (0, 0, -.30)], .0085, n=(5, 80), sides=6, up=(0, 1, 0)); S.put("rope wrap", "ROPE", lambda hi: lathe([(.026, -.018), (.034, -.012), (.034, .012), (.026, .018)], 24 if hi else 8).move(R3(("x", 90)) @ np.diag([.82, 1.12, 1.]), r0 + (0, 0, .006))) if False else None
    bar(S, "rope loop", "ROPE", [r0 + (math.cos(t) * .029, 0, .006 + math.sin(t) * .036) for t in np.linspace(0, TAU, 9)], .0075, n=(11, 60), sides=5, up=(0, 1, 0)); bar(S, "grip", "WOOD", [r0 + (-.062, 0, -.305), r0 + (0, 0, -.300), r0 + (.062, 0, -.305)], [.0125, .0165, .0125], n=(5, 30), sides=8); 


def ringlet(r, t, hi, long=1.):
    n, k = (28, 12) if hi else (8, 4); a = np.linspace(0, TAU, n, endpoint=False); C = np.stack([np.cos(a) * r, np.sin(a) * r * long, 0 * a], 1); V = []; T = unit(np.roll(C, -1, 0) - np.roll(C, 1, 0))
    for i in range(n): X = np.cross(T[i], (0, 0, 1)); V += [C[i] + X * math.cos(b) * t + np.array((0, 0, 1)) * math.sin(b) * t for b in np.linspace(0, TAU, k, endpoint=False)]
    return Mesh(V, [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k)[::-1] for i in range(n) for j in range(k)])


def anvil(S):
    cx, cy = .655, -.455; top = .795
    def stump(hi):
        n = 90 if hi else 16; pr = [(0, .505), (.186, .505), (.196, .497)] + [(.200 + .012 * (1 - z / .5) ** 2 + (.020 * (1 - z / .06) if z < .06 else 0), z) for z in np.linspace(.48, 0, 60 if hi else 4)]; m = lathe(pr[::-1], n); m.V[:, :2] *= (1 + .05 * noise(m.V * (1, 1, .2) + 3, .16))[:, None]; m.L = m.V.copy()
        if hi: a = np.arctan2(m.V[:, 1], m.V[:, 0]); s = np.stack([np.cos(a) * .2, np.sin(a) * .2, m.V[:, 2] * .16], 1); on = (np.linalg.norm(m.V[:, :2], axis=1) > .18) & (m.V[:, 2] < .49); k = -np.abs(noise(s, .030)) * .012 - np.abs(noise(s, .012, 1)) * .004; m.V = m.V + unit(m.V * (1, 1, 0)) * (k * on)[:, None]
        return m.move(t=(cx, cy, 0))
    S.put("stump", "BARK", stump)
    for z in (.125, .405):
        c = S.new(); S.put("stump hoop", "IRON", lambda hi, z=z: hewn(lathe([(.196, -.020), (.2125, -.020), (.2150, -.014), (.2150, .014), (.2125, .020), (.196, .020)], 80 if hi else 16), 0, 3, .1, .0016 if hi else 0, .03).move(t=(cx, cy, z)), c); [rivet(S, (cx + math.cos(a) * .215, cy + math.sin(a) * .215, z), (math.cos(a), math.sin(a), 0), .010, c) for a in np.radians((-70, -100, -130, -40, -10, 150, 60))]
    def rect(w, d, z, c=.18): h = np.array([(1, -1 + c * 2), (1, 1 - c * 2), (1 - c, 1), (-1 + c, 1), (-1, 1 - c * 2), (-1, -1 + c * 2), (-1 + c, -1), (1 - c, -1)]) * (w / 2, d / 2); return np.column_stack([h, np.full(8, z)])
    M = R3(("z", 9)); c = S.new()
    def rough(m, hi, a=.0016):
        if hi: m.V = m.V + unit(m.V - m.V.mean(0)) * (fbm(m.V, .03) * a)[:, None]
        return m
    def foot(hi):
        z = np.array([.505, .530, .548, .566, .590, .618, .645, .668]); w = np.array([.285, .285, .262, .205, .160, .148, .175, .235]); d = np.array([.205, .205, .188, .142, .112, .104, .110, .118])
        if hi: t = np.linspace(0, 7, 60); w, d, z = (np.interp(t, np.arange(8), v) for v in (w, d, z))
        return rough(loft([rect(a, b, q) for a, b, q in zip(w, d, z)]), hi).move(M, (cx, cy, 0))
    S.put("anvil foot", "IRON", foot, c)
    def lie(w, z0, z1, x, r=.12): h = np.array([(1, -1 + r * 2), (1, 1 - r), (1 - r, 1), (-1 + r, 1), (-1, 1 - r), (-1, -1 + r * 2), (-1 + r * 2, -1), (1 - r * 2, -1)]); return np.column_stack([np.full(8, x), h[:, 0] * w / 2, (z0 + z1) / 2 + h[:, 1] * (z1 - z0) / 2])
    def body(hi):
        s = [(.232, .100, .742, top - .003), (.228, .108, .738, top), (.165, .118, .705, top), (.120, .124, .668, top), (-.075, .124, .662, top), (-.100, .118, .664, top - .002), (-.104, .112, .668, top - .014), (-.128, .106, .674, top - .016)]
        return rough(loft([lie(w, a, b, x) for x, w, a, b in s]), hi, .0010).move(M, (cx, cy, 0))
    def horn(hi):
        n = 40 if hi else 7; k = 40 if hi else 10; t = np.linspace(0, 1, n); a = np.linspace(0, TAU, k, endpoint=False); s = []
        for q in t: r = .056 * (1 - q) ** .62 + .003; s.append(np.column_stack([np.full(k, -.122 - .200 * q), np.cos(a) * r * .94, (top - .020 - r) + .014 * q ** 2 + np.sin(a) * r]))
        return rough(loft(s), hi, .0010).move(M, (cx, cy, 0))
    S.put("anvil", "STEEL", body); S.put("horn", "STEEL", horn); mark(S, lambda V: (np.column_stack([V[:, 0] + .024, -.0625 - V[:, 2] * 1., V[:, 1] + .690])) @ M.T + (cx, cy, 0), .082, .003, .002, "COPPER", None, None, (.012, .003))
    for sg in (-1, 1): bar(S, "anvil staple", "IRON", [(cx + sg * .165, cy - .05, .500), (cx + sg * .150, cy - .02, .534), (cx + sg * .120, cy + .0, .544)], .0125, .006, n=(4, 20), box=.4)
    # the work on it: a blade still hot from the fire
    B = R3(("z", 24)); o = np.array((cx + .085, cy + .012, top + .0065))
    def blade(hi):
        t = np.linspace(0, 1, 80 if hi else 9); s = []
        for q in t: w = .021 * (1 - .22 * q) * (1 if q < .86 else math.sqrt(max(0, 1 - ((q - .86) / .142) ** 2))) if q > .16 else .008; h = .0058 if q > .16 else .0050; s.append(np.array([(-.30 + .60 * q, y * max(w, .0008), z * h) for y, z in ((1, 0), (.35, .8), (0, 1), (-.35, .8), (-1, 0), (-.35, -.8), (0, -1), (.35, -.8))]))
        m = loft(s); m.L = m.V[:, [1, 2, 0]].copy()
        if hi: m.V = m.V + unit(m.V * (0, 1, 1)) * (noise(m.V, .022) * .0010)[:, None]
        return m.move(B, o)
    S.put("blade", "HOT", blade)
    # the quenching bucket
    bx, by, r0, r1, H_ = .875, -.045 + .02, .098, .118, .265; n = 14
    def staves(hi):
        k = n * (8 if hi else 1); a = np.linspace(0, TAU, k, endpoint=False); s = []
        for z, r in ((0, r0), (H_ * .5, (r0 + r1) / 2 + .003), (H_, r1), (H_, r1 - .016), (H_ * .80, r1 - .021)) if not hi else [(z, r0 + (r1 - r0) * z / H_ + .003 * math.sin(math.pi * z / H_)) for z in np.linspace(0, H_, 40)] + [(H_ + .001, r1 - .004), (H_ + .001, r1 - .012), (H_, r1 - .016), (H_ * .80, r1 - .021)]:
            q = 1 - (.035 * np.exp(-((np.arange(k) % 8 - 4) / .8) ** 2) if hi else 0); s.append(np.column_stack([np.cos(a) * r * q, np.sin(a) * r * q, np.full(k, z)]))
        m = loft(s, False); m.L = np.column_stack([np.tile(np.arange(k) // (8 if hi else 1), len(s)) * .37, np.linalg.norm(m.V[:, :2], axis=1), m.V[:, 2]]); return m.move(t=(bx, by, 0))
    S.put("bucket", "WOOD", staves); S.put("water", "WATER", lambda hi: lathe([(r1 - .018, H_ * .86), (0, H_ * .86)][::-1], 48 if hi else 14).move(np.diag([1, 1, 1.]), (bx, by, 0)))
    for z in (.055, .205): r = r0 + (r1 - r0) * z / H_ + .001; S.put("bucket hoop", "IRON", lambda hi, z=z, r=r: lathe([(r - .002, -.012), (r + .006, -.012), (r + .0065, .012), (r - .002, .012)], 56 if hi else 14).move(t=(bx, by, z)))
    bar(S, "bucket bail", "IRON", [(bx + math.cos(t) * .124, by + math.sin(t) * .062 * 1.7, .235 + .006) for t in np.linspace(math.pi, TAU, 7)], .0048, n=(9, 60), sides=5)
