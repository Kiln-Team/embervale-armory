"""Shapes the Flameguard's weapons are forged from (weapons.py). Metres, z along the weapon, the grip at the origin, the edge towards -y, thin in x.
Every surface is laid in the place of the material it is made of (KIND): smith.py paints by that place, the finishing pass (fine/mesh.py) gives each surface its own room in the picture."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SETS = os.path.join(HERE, ".."); sys.path[:0] = [HERE, os.path.join(SETS, "kit3"), os.path.join(SETS, "fine", "weapons_x")]
from forge import *  # noqa
import kit_mesh as K
from kinds_w2 import KIND
HERE = os.path.dirname(os.path.abspath(__file__)); P_ = NS(**KIND); q_ = np.random.default_rng(11); _n = [0]


def off(P):
    """not joined with the strip beside it, so that the edge between them stays hard"""
    _n[0] = (_n[0] + 1) % 5; return np.asarray(P, float) + np.array([1.7e-6, 1.3e-6, 1.1e-6]) * (_n[0] - 2) * 1.6


def smoothed(P, turns=4):
    P = np.array(P, float)
    for _ in range(turns): P[1:-1] = .5 * P[1:-1] + .25 * (P[:-2] + P[2:])
    return P


def curve(pts, n, turns=0):
    """a round line through the points, n of them, evenly spaced (Catmull-Rom)"""
    p = np.asarray(pts, float); p = np.concatenate([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]]); out = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, 40, endpoint=i == len(p) - 3)[:, None]; a, b, c, d = p[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    q = np.concatenate(out); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; q = np.stack([ip(np.linspace(0, L[-1], n), L, q[:, i]) for i in range(q.shape[1])], -1); return smoothed(q, turns)


def uvs(place, U_, V_): return np.stack(put(place, *np.broadcast_arrays(U_, V_)), -1)


def sweep(C, e1, e2, sec, a, b, place, part="bar", hard=True, caps=True, v=(.02, .98)):
    """a bar along the points C with the closed section sec (corners, |x|, |y| <= 1), a, b its half sizes along e1, e2; hard: each side a face of its own"""
    C = np.asarray(C, float); n = len(C); e1, e2 = (np.broadcast_to(np.asarray(e, float), C.shape) for e in (e1, e2)); a, b = (np.broadcast_to(np.asarray(x, float), n) for x in (a, b)); sec = np.asarray(sec, float); s = np.concatenate([sec, sec[:1]])
    G = C[:, None] + e1[:, None] * (a[:, None] * s[:, 0])[..., None] + e2[:, None] * (b[:, None] * s[:, 1])[..., None]; per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s * [a.max(), b.max()], axis=0), axis=1))]; per = .02 + .96 * per / per[-1]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; V_ = v[0] + (v[1] - v[0]) * L / L[-1]
    if hard:
        for i in range(len(sec)): P = G[:, i:i + 2]; o = P.mean(1) - C; face(off(P), uvs(place, per[None, i:i + 2], V_[:, None]), np.broadcast_to(o[:, None], P.shape), part)
    else: grid(G, uvs(place, per[None], V_[:, None]), part)
    if caps:
        for i, d in ((0, -1), (-1, 1)):
            if max(a[i], b[i]) < .0012: continue
            T = unit(C[1] - C[0]) if i == 0 else unit(C[-1] - C[-2]); P = np.stack([G[i], np.broadcast_to(C[i], G[i].shape)]); ang = np.linspace(0, TAU, len(s)); u = np.stack([np.stack([.5 + .45 * np.cos(ang) * r, .5 + .45 * np.sin(ang) * r], -1) for r in (1, 0)]); face(off(P), uvs(place, u[..., 0], u[..., 1]), np.broadcast_to(T * d, P.shape), part)
    return G


def cham(c=.35, d=None):
    """a rectangle with its corners cut off"""
    d = c if d is None else d; return [(-1, -1 + d), (-1, 1 - d), (-1 + c, 1), (1 - c, 1), (1, 1 - d), (1, -1 + d), (1 - c, -1), (-1 + c, -1)]


SQ = [(-1, -1), (-1, 1), (1, 1), (1, -1)]; OCT = cham(.586 / 1)


def turned_(rows, place, c=(0, 0, 0), d=(0, 0, 1), flat=1.0, seg=28, faces=False, part="turned", up=None, twist=0.0):
    """rows (radius, height) round the axis d, each step a hard edge; faces: the sides flat too (a nut)"""
    d = unit(np.asarray(d, float)); e1 = np.cross((0, 1, 0) if up is None else up, d); e1 = unit(e1 if np.linalg.norm(e1) > 1e-3 else np.cross((1, 0, 0), d)); e2 = np.cross(d, e1); rows = np.asarray(rows, float); a = np.linspace(0, TAU, seg + 1) + twist; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rows, axis=0), axis=1))]; L /= L[-1]; c = np.asarray(c, float); O = e1 * np.cos(a)[:, None] + e2 * (flat * np.sin(a))[:, None]
    for i in range(len(rows) - 1):
        q = rows[i + 1] - rows[i]; P = np.stack([c + O * r + d * z for r, z in rows[i:i + 2]]); n = O * q[1] - d * q[0]; n = n if (rows[-1, 1] >= rows[0, 1]) else -n; w = np.linspace(.02, .98, seg + 1)
        if faces:
            for j in range(seg): face(off(P[:, j:j + 2]), uvs(place, w[None, j:j + 2], (.03 + .94 * L[i:i + 2])[:, None]), np.broadcast_to(n[j:j + 2].mean(0), (2, 2, 3)), part)
        else: face(off(P), uvs(place, w[None], (.03 + .94 * L[i:i + 2])[:, None]), np.broadcast_to(n, P.shape), part)


def rivet(p, d, r, place, seg=12, h=.55): turned_([(r * 1.02, -.3 * r), (r, .12 * r), (r * .80, r * h * .75), (r * .42, r * h), (0, r * h * 1.03)], place, p, d, 1.0, seg, part="rivet")


def haft(z0, z1, rad, place, flat=1.0, seg=20, step=.022, seed=1, bend=None, ends=True):
    """hewn oak: soft facets, not quite even; rad(z) its radius"""
    q = np.random.default_rng(seed); z = np.linspace(z0, z1, max(int((z1 - z0) / step), 8)); a = np.linspace(0, TAU, seg + 1); f = 1 + .022 * np.cos(8 * a)[None] + .012 * smoothed(q.normal(size=(len(z), 1)), 3); w = smoothed(q.normal(size=(len(z), seg + 1)), 6) * .018; w[:, -1] = w[:, 0]; R = np.array([rad(x) for x in z])[:, None] * (f + w); c = np.zeros((len(z), 3)); c[:, 2] = z
    if bend: c[:, 1] = [bend(x) for x in z]
    P = c[:, None] + np.stack([R * np.cos(a), R * flat * np.sin(a), 0 * R], -1); grid(P, uvs(place, np.linspace(.02, .98, seg + 1)[None], np.linspace(.02, .98, len(z))[:, None]), "haft")
    if ends:
        for i, d in ((0, -1), (-1, 1)): face(off(np.stack([P[i], np.broadcast_to(c[i], P[i].shape)])), uvs(place, .5 + .4 * np.stack([np.cos(a), 0 * a]), .5 + .4 * np.stack([np.sin(a), 0 * a])), np.broadcast_to(Z_ * d, (2, seg + 1, 3)), "haft")
    return c


def leather(z0, z1, r, flat=1.0, pitch=.0165, th=.0021, wire=None, seg=16, bend=None):
    """a strap wound round the grip, each turn over the edge of the last, cut off square under the collars at both ends"""
    turns = (z1 - z0) / pitch - 1; prof = ((-.10, -.0012), (.03, .0002), (.10, th * .55), (.40, th * .85), (.80, th), (.97, th * .92), (1.04, th * .35), (1.05, -.0010)); by = bend or (lambda z: 0); a = np.linspace(-TAU, TAU * (turns + 1), int(seg * (turns + 2)) + 1)[1:-1]; z = z0 + pitch * a / TAU
    def ring_(z_, R): z_ = np.clip(z_, z0, z1); return np.stack([R * np.cos(a), np.array([by(x) for x in z_]) + R * flat * np.sin(a), z_], -1)
    P = np.stack([ring_(z + pitch * v, r + h) for v, h in prof], 1); L = (a / TAU + 1) * .24; v = L % 2; v = np.where(v < 1, v, 2 - v); face(P, uvs(P_.LEATHER, np.linspace(.03, .97, len(prof))[None], (.02 + .96 * v)[:, None]), P - ring_(z, 0)[:, None], "grip")
    if wire: a2 = a[(z > z0 + .002) & (z + pitch < z1 - .002)]; z2 = z0 + pitch * a2 / TAU + pitch * 1.07; tube(np.stack([(r + th * .42) * np.cos(a2), np.array([by(x) for x in z2]) + (r + th * .42) * flat * np.sin(a2), z2], -1), .0010, wire, "wire", 5, .6)


def strap(z0, z1, ang, r, w, th, place, flat=1.0, tip=.02, n=22, foot=0.0, rivets=(), rp=None, rr=.0042, bend=None):
    """an iron tongue lying along the haft, pointed at one end (z1), its rivets in the place rp"""
    z = np.linspace(z0, z1, n); L = abs(z1 - z0); far = np.abs(z1 - z); wd = w * (.16 + .84 * np.clip(far / tip, 0, 1) ** .6) * (1 + .10 * np.exp(-((far - tip * 1.2) / (tip * .5)) ** 2)); o = np.array([np.cos(ang), np.sin(ang) * flat, 0]); m = unit(np.array([np.cos(ang) * flat, np.sin(ang), 0])); t = np.cross(Z_, m); by = np.array([bend(x) if bend else 0 for x in z]); C = o * r + Y_ * by[:, None] + Z_ * z[:, None] + m * (th * .5 - .0012)
    sweep(C, t, m, cham(.18, .55), wd, th * .5 + .0012, place, "strap")
    for x in rivets: rivet(o * r + Y_ * (bend(x) if bend else 0) + Z_ * x + m * (th - .0002), m, rr, rp or place)


def spike(p, d, L, r, place, up=(0, 0, 1), sides=4, collar=None, hollow=.10, blunt=.03, rows=6):
    """a forged spike with flat sides that sink in a little, on a collar"""
    d = unit(np.asarray(d, float)); u = np.asarray(up, float); e1 = unit(np.cross(u, d) if np.linalg.norm(np.cross(u, d)) > .05 else np.cross(X_, d)); e2 = np.cross(d, e1); k = np.linspace(0, 1, rows); R = r * ((1 - k) * (1 - hollow * np.sin(np.pi * k)) + blunt * k); C = np.asarray(p, float) + d * (L * k)[:, None]; a = np.linspace(0, TAU, sides, False) + np.pi / sides
    sweep(C, e1, e2, np.stack([np.cos(a), np.sin(a)], -1) * 1.15, R, R, place, "spike")
    if collar: turned_([(r * 1.36, -.004), (r * 1.42, .001), (r * 1.30, .0045), (r * 1.02, .0065), (r * .6, .0066)], collar, p, d, 1, 14)


def flame(c, side, up, h, place, th=.0035, out=None, wide=1.0, onto=None, rows=17, sink=.0008):
    """the wardens' mark: a tall tongue that sways and two small ones beside it, forged with a ridge down the middle"""
    side, up = unit(np.asarray(side, float)), unit(np.asarray(up, float)); out = unit(np.cross(side, up)) if out is None else np.asarray(out, float); c = np.asarray(c, float); at_ = onto or (lambda s, u: c + side * s + up * u)
    k = np.linspace(0, 1, rows)
    T = [([(0, 0), (-.075, .20), (-.005, .48), (.10, .74), (.01, 1.0)], [.10, .205, .155, .085, .004], 1.0), ([(-.07, .03), (-.27, .15), (-.34, .32), (-.26, .47), (-.34, .66)], [.11, .125, .09, .048, .003], .80), ([(.06, .02), (.25, .12), (.34, .28), (.28, .41), (.38, .56)], [.11, .12, .085, .045, .003], .84)]
    for j, (ln, w, t) in enumerate(T):
        C = curve(np.array(ln) * [wide, 1], rows, 1) * h; W = ip(k, [0, .25, .5, .75, 1], w) * h * wide; W = smoothed(W[:, None], 2)[:, 0]; D = unit(np.gradient(C, axis=0)); S_ = np.stack([D[:, 1], -D[:, 0]], -1); x = np.array([-1, -.86, 0, .86, 1]); hgt = np.array([-1.0, .42, 1.0, .42, -1.0])
        G = np.stack([np.stack([at_(*(C[i] + S_[i] * W[i] * q)) + out * ((th * t * (.30 + .70 * min(1, W[i] / (.16 * h)))) * g if g > 0 else -sink) for q, g in zip(x, hgt)]) for i in range(rows)])
        for i in range(4): face(off(G[:, i:i + 2]), uvs(place, np.linspace(.05, .95, 5)[None, i:i + 2], (.03 + .94 * k)[:, None]), np.broadcast_to(out, (rows, 2, 3)), "flame")


def flame_on(z0, h, x, r_, place, ang=0.0, flat=1.0, th=.0032, wide=1.0):
    """the mark laid round a haft or a collar of the radius r_ on the side ang"""
    def onto(s, u): a = ang + s / r_; return np.array([r_ * np.cos(a), r_ * flat * np.sin(a), z0 + u])
    n = np.array([np.cos(ang), np.sin(ang), 0]); flame((0, 0, 0), np.cross(Z_, n), Z_, h, place, th, n, wide, onto)


def link(c, ax, e, L, w, r, place, n=36):
    """a forged ring: c its middle, ax the long way, e across, L and w its half sizes to the middle of the bar"""
    ax, e = unit(np.asarray(ax, float)), unit(np.asarray(e, float)); m = np.cross(ax, e); t = np.linspace(0, TAU, n + 1); s = L - w; X = w * np.cos(t); Y = w * np.sin(t) + np.where(np.sin(t) > 1e-9, s, np.where(np.sin(t) < -1e-9, -s, 0)); C = np.asarray(c, float) + e * X[:, None] + ax * Y[:, None]; T = np.roll(C[:-1], -1, 0) - np.roll(C[:-1], 1, 0); T = unit(np.concatenate([T, T[:1]])); sw = 1 - .08 * np.cos(2 * t)
    loft(C, np.cross(T, m), m, r * sw, r * sw, place, "link", .97 / (4 * L + 3 * w), 9, 1.0)


def ember(c, r, place, seed=3, sub=5, lumps=16):
    """a live coal: lumps with cracks between them"""
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); q = np.random.default_rng(seed); S0 = unit(q.normal(size=(lumps, 3)))
    for _ in range(30): d = S0[:, None] - S0[None]; g = (d ** 2).sum(-1) + np.eye(lumps); S0 = unit(S0 + .02 * (d / g[..., None] ** 1.5).sum(1))
    v = np.array([x.co[:] for x in b.verts]); d = np.sort(np.linalg.norm(v[:, None] - S0[None], axis=-1), 1); g = d[:, 1] - d[:, 0]; R = r * (1 - .13 * np.exp(-(g / .085) ** 2) + .05 * np.minimum(g, .3)); P = np.asarray(c, float) + v * R[:, None]
    n0 = sum(len(x) for x in V); V.append(P)
    for f in b.faces:
        t = [x.index for x in f.verts]; m = v[t].mean(0); ax = int(np.abs(m).argmax()); o = [i for i in range(3) if i != ax]; F.append([n0 + i for i in t]); s = np.sign(m[ax]); lo = ax * 2 + (s > 0); U.append([put(place, (lo % 3 + .5 + .42 * v[i][o[0]]) / 3, (lo // 3 + .5 + .42 * v[i][o[1]]) / 2) for i in t]); PART.append("ember")
    b.free()


def begin_():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for l in (V, F, U, PART): l.clear()


def save_(piece):
    save(os.path.join(HERE, "shape"), piece)
