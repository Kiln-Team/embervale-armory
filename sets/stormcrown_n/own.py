"""The mask and the clouds of the Stormcrown's round N (make.py runs them inside the old script)."""
from kit3 import *  # noqa
from places_n import SUB
ip = np.interp
def sub(name, u, v): p4 = S.p.S4; r = SUB[name]; q = (p4[0] + (p4[2] - p4[0]) * r[0], p4[1] + (p4[3] - p4[1]) * r[1], p4[0] + (p4[2] - p4[0]) * r[2], p4[1] + (p4[3] - p4[1]) * r[3]); return np.stack(put(q, *np.broadcast_arrays(u, v)), -1)
def part_box(name): p4 = S.p.S4; r = SUB[name]; return (p4[0] + (p4[2] - p4[0]) * r[0], p4[1] + (p4[3] - p4[1]) * r[1], p4[0] + (p4[2] - p4[0]) * r[2], p4[1] + (p4[3] - p4[1]) * r[3])      # on the chest the beak's room holds the bosses
def plate_(P, thick, name, u, v, n):
    """a sheet with thickness whose surface keeps its own place (slab() with its uv in a part of S4)"""
    p4 = S.p.S4; uv = (sub(name, u, v) - np.array(p4[:2])) / (np.array(p4[2:]) - np.array(p4[:2])); slab(P, thick, p4, name.lower(), uv, n)
def line_(pts, n, turns=3):
    q = np.asarray(pts, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; x = np.linspace(0, L[-1], n); C = np.stack([ip(x, L, q[:, i]) for i in range(q.shape[1])], -1)
    for _ in range(turns * n // 8): C[1:-1] = .5 * C[1:-1] + .25 * (C[:-2] + C[2:])
    return C


# ---- clouds
def volute(c, n, up, R, r, hand=1, place=None, turns=1.45, tail=.0, seg=9):
    """a cloud cut from sheet: a flat band that winds in on itself, beads along its edges, a boss in its eye. Lies in the plane across n"""
    n = unit(np.asarray(n, float)); up = np.asarray(up, float); up = unit(up - n * up.dot(n)); s = np.cross(up, n) * hand; small = R < .035; m = 17 if small else 27; q = np.linspace(0, 1, m); th = q * turns * TAU; rad = R * (1 - .10 * np.exp(-q * 6)) * (1 - .80 * q ** .86); C = np.asarray(c, float) + up * (rad * np.cos(th))[:, None] + s * (rad * np.sin(th))[:, None] + n * (r * .30 * q)[:, None]; w = R * ip(q, [0, .10, .45, .8, 1], [.215, .285, .220, .130, .085])
    if tail: t = np.linspace(1, 0, 8)[:-1]; C = np.concatenate([C[0] - s * (tail * 1.10 * t)[:, None] - up * (tail * .52 * t ** 1.8 - tail * .18 * np.sin(np.pi * t))[:, None] - n * (r * .25 * t)[:, None], C]); w = np.concatenate([R * ip(t, [0, .45, 1], [.215, .200, .012]), w])
    T = unit(np.gradient(C, axis=0)); e = unit(np.cross(n, T)); x = np.array([-1, -.80, -.48, .48, .80, 1]); hgt = np.array([.0, 1.0, .10, .10, 1.0, .0]); P = C[:, None] + e[:, None] * (w[:, None] * x)[..., None] + n * (np.minimum(w * .24, .0032)[:, None] * hgt)[..., None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    if place is not None and place != S.p.S4: slab(P, .0022, place, "scroll", None, np.broadcast_to(n, P.shape))
    else: plate_(P, .0022, "SCROLL", .04 + .92 * (x[None] + 1) / 2, (.02 + .96 * L / L[-1])[:, None], np.broadcast_to(n, P.shape))
    b = R * .115; lathe([(b, -b * .5), (b * 1.02, b * .1), (b * .72, b * .62), (0, b * .85)], place or part_box("BEAK"), C[-1] - unit(C[-1] - np.asarray(c, float)) * b * .6, n, 8, "boss")


def cloud_collar():
    """a low band of the same metal round the neck, scrolls riding on it, a small one curling back out of the tail of each great one. Inside the room the old rolls had"""
    th = np.linspace(-np.pi, np.pi, 73); prof = ((.018, .0660), (.0165, .0700), (.010, .0685), (0, .0665), (-.012, .0650), (-.0205, .0660), (-.0225, .0620)); G = np.stack([skin(th[None], np.array([1.492 + dz]), o, False)[0] for dz, o in prof]); plate_(G, .0026, "BAND", np.linspace(.01, .99, 73)[None], np.linspace(.03, .97, 7)[:, None], np.broadcast_to(nr(th), G.shape))
    P = skin(np.linspace(-np.pi, np.pi, 13)[None], np.array([1.520]), .060, False)[0]
    for i, x in enumerate(np.linspace(-np.pi, np.pi, 13)[:-1]):
        if abs(x) < .25: continue
        h = 1 if x > 0 else -1; o = nr(np.array(x)); n = unit(o + Z_ * .42); up = Z_ - o * .42; t = unit(np.cross(up, n)) * h; volute(P[i] + Z_ * .004 * (-1) ** i + n * .004 * (i % 2), n, up, .054 + .007 * (i % 2), .0200, h, None, 1.45, .070)
        volute(P[i] - t * .052 + Z_ * -.017 + n * (.011 + .004 * (i % 2)), n, up, .0215, .0080, -h, None, 1.25, .022)


# ---- the mask
def lift(a, z):
    """how far the face stands out over the head: full cheeks, hollows for the eyes, a swelling towards the beak"""
    x = np.abs(a); g = lambda ca, cz, wa, wz: np.exp(-((x - ca) / wa) ** 2 - ((z - cz) / wz) ** 2)
    return .020 + .0165 * g(.60, 1.733, .20, .026) - .0085 * g(.42, 1.790, .20, .0165) + .030 * np.exp(-(x / .17) ** 2) * ip(z, [1.69, 1.74, 1.82, 1.875], [.4, 1, .85, .05]) + .0060 * g(.0, 1.872, .5, .012) + .004 * np.clip((x - .80) / .2, 0, 1)
def face_(a, z, o=0.0): a, z = np.asarray(a, float), np.asarray(z, float); return head(a, z, lift(a, z) + o)


def mask():
    p = S.p; a = np.linspace(-1, 1, 47); k = np.linspace(0, 1, 25)[:, None]; x = np.abs(a); top = 1.880 + .010 * np.exp(-(x / .10) ** 2) - .012 * np.exp(-((x - .42) / .22) ** 2) + .004 * x; bot = ip(x, [0, .16, .30, .44, .60, .76, .90, 1], [1.722, 1.716, 1.708, 1.702, 1.7005, 1.706, 1.719, 1.733])
    for _ in range(2): bot[1:-1] = .5 * bot[1:-1] + .25 * (bot[:-2] + bot[2:])
    A2 = np.broadcast_to(a * .99, (25, 47)); Z2 = top[None] + (bot - top)[None] * k; P = face_(A2, Z2); plate_(P, .0045, "FACE", .02 + .96 * (a[None] + 1) / 2, .98 - .96 * k, hn(P)); tube(hoop(P), .0036, p.S1, "rim", 6, 8)
    for sd in (1, -1):
        # the eye: light deep under the brow, a lid of metal round it
        q = np.linspace(0, 1, 13); xe = sd * (.235 + .40 * q); ze = 1.778 + .021 * q ** 1.3; e = np.array([.95, .30, -.35, -.90]); G = np.stack([face_(xe, ze + e_ * .0105 * np.sin(np.pi * np.clip(q, .02, .98) ** .72) ** .8, .0016) for e_ in e]); face(G, np.stack(put(p.S5, np.broadcast_to(np.linspace(.05, .95, 13)[None], (4, 13)), np.broadcast_to(np.linspace(.8, .2, 4)[:, None], (4, 13))), -1), hn(G), "eye"); tube(np.concatenate([G[-1] , G[0][::-1][:1]]) + hn(G[-1])[:1] * .0012, .0026, p.S1, "lid", 6, 8)
        # the brow: a folded wing: a heavy ridge over the eye, three long quills behind it, one under the other
        for j, (a0, a1, z0, z1, w, o) in enumerate(((.30, .97, 1.834, 1.868, .0095, .0085), (.22, .92, 1.823, 1.852, .0105, .0125))):
            q = np.linspace(0, 1, 15); C = face_(sd * (a0 + (a1 - a0) * q), z0 + (z1 - z0) * q ** 1.35, o * (1 - .4 * q)); T = unit(np.gradient(C, axis=0)); N_ = hn(C); wd = w * np.clip(np.sin(np.pi * (.03 + .95 * q ** .75)), .02, 1) ** .7; D_ = unit(np.cross(T, N_)) * wd[:, None]; c = np.linspace(-1, 1, 7); P1 = C[:, None] + D_[:, None] * c[None, :, None] - N_[:, None] * (.0045 * np.abs(c) ** 2)[None, :, None]; plate_(P1, .0020, "QUILL", .04 + .92 * (c[None] + 1) / 2, (.03 + .94 * q)[:, None], np.broadcast_to(N_[:, None], P1.shape))
        q = np.linspace(0, 1, 23); ab = .135 + .72 * q; low = 1.7905 + .0060 * np.sin(q * 3.0) + .036 * q ** 1.6; wd = ip(q, [0, .12, .45, .8, 1], [.018, .025, .023, .013, .002]); pr = ((0, .0125), (.07, .0185), (.20, .0205), (.42, .0165), (.72, .0085), (1, .0005)); thin_ = ip(q, [0, .1, .7, 1], [.55, 1, .85, .25]); P2 = np.stack([face_(sd * ab, low + wd * h_, o_ * thin_ + .0010) for h_, o_ in pr], 1); plate_(P2, .0030, "BROW", np.array([.03, .15, .30, .55, .80, .97])[None], (.03 + .94 * q)[:, None], np.broadcast_to(hn(P2[:, 2])[:, None], P2.shape))
        # lightning let into the cheek
        Q = np.array([face_(sd * x_, z_, .0010) for x_, z_ in ((.44, 1.764), (.555, 1.753), (.51, 1.739), (.655, 1.732), (.60, 1.719), (.735, 1.711))]); tube(Q, .0034 * np.array([.4, 1, 1, .95, .8, .2]), p.S5, "arc", 5, 6)
        for x_ in (.36, .52, .68, .84): stud(face_(sd * x_, float(ip(x_, x[23:], bot[23:])) + .0075, .0002), hn(face_(sd * x_, 1.71)[None])[0], .0030, p.S1, 8)
    # a crest of three small plates over the root of the beak
    for t, L, w, o in ((-.62, .034, .0085, .0045), (.62, .034, .0085, .0045), (0, .046, .0105, .0075)):
        q = np.linspace(0, 1, 11); a_ = t * .30 * q + t * .05; z_ = 1.832 + L * q; C = face_(a_, z_, o * (1 - .3 * q)); T = unit(np.gradient(C, axis=0)); N_ = hn(C); wd = w * np.clip(np.sin(np.pi * (.03 + .95 * q ** .75)), .02, 1) ** .7; D_ = unit(np.cross(T, N_)) * wd[:, None]; c = np.linspace(-1, 1, 7); P1 = C[:, None] + D_[:, None] * c[None, :, None] - N_[:, None] * (.0040 * np.abs(c) ** 2)[None, :, None]; plate_(P1, .0020, "QUILL", .04 + .92 * (c[None] + 1) / 2, (.03 + .94 * q)[:, None], np.broadcast_to(N_[:, None], P1.shape))
    # the beak: its ridge, its cutting edge, its width; a hook that comes back towards the throat
    n = 34; k = np.linspace(0, 1, n); R = line_([(-.166, 1.850), (-.196, 1.829), (-.228, 1.802), (-.257, 1.772), (-.280, 1.738), (-.292, 1.704), (-.2915, 1.672), (-.281, 1.640), (-.262, 1.610), (-.238, 1.585)], n, 2); E = line_([(-.140, 1.786), (-.152, 1.762), (-.170, 1.740), (-.190, 1.724), (-.212, 1.711), (-.231, 1.699), (-.2455, 1.682), (-.2515, 1.658), (-.2490, 1.625), (-.2365, 1.587)], n, 2); W = ip(k, [0, .12, .30, .50, .66, .80, .92, 1], [.030, .0395, .0400, .0330, .0245, .0160, .0085, .0012])
    for _ in range(4): W[1:-1] = .5 * W[1:-1] + .25 * (W[:-2] + W[2:])
    cere = .0030 * (1 / (1 + np.exp((k - .375) / .010))); t = np.linspace(-1, 1, 21); up = 1 - np.abs(t) ** 2.35; wx = np.sign(t) * np.abs(t) ** .80 * (1 + .10 * np.exp(-((np.abs(t) - .86) / .10) ** 2)); O_ = unit(np.stack([0 * k, R[:, 0] - E[:, 0], R[:, 1] - E[:, 1]], -1))
    B_ = np.stack([np.outer(W + cere, wx), E[:, :1] + (R - E)[:, :1] * up + O_[:, 1:2] * cere[:, None] * up, E[:, 1:] + (R - E)[:, 1:] * up + O_[:, 2:] * cere[:, None] * up], -1); nb = unit(np.gradient(B_, axis=1)); nn = np.cross(np.gradient(B_, axis=0), np.gradient(B_, axis=1)); nn *= np.sign((nn[n // 2, 10] * O_[n // 2]).sum()); face(B_, sub("BEAK", .02 + .96 * (t[None] + 1) / 2, (.02 + .96 * k)[:, None]), nn, "beak")
    lip = np.stack([B_[:, 0], B_[:, 0] * [.80, 1, 1] + O_ * .004, B_[:, -1] * [.80, 1, 1] + O_ * .004, B_[:, -1]], 1); face(lip, sub("BEAK", np.array([.02, .06, .94, .98])[None], (.02 + .96 * k)[:, None]), np.broadcast_to(-O_[:, None], lip.shape), "beak"); [tube(B_[2:-1, c_], .0016 * ip(k[2:-1], [0, .8, 1], [1, .8, .2]), p.S1, "rim", 5, 8) for c_ in (0, -1)]
    for sd in (1, -1): j = 9; c_ = 10 + sd * 5; m = unit(nn[j, c_]); g = np.linspace(-1, 1, 9)[:, None]; along = unit(B_[j + 2, c_] - B_[j - 2, c_]); tube(B_[j, c_] + m * .0004 + along * .0078 * g + O_[j] * .0018 * g ** 2, .0023 * np.sqrt(np.clip(1 - g[:, 0] ** 2, 0, 1)) + .0002, p.S3, "nostril", 6, 8)
    # the lower jaw, short, behind the hook
    k = np.linspace(0, 1, 15); J = line_([(-.142, 1.716), (-.170, 1.701), (-.198, 1.688), (-.221, 1.677), (-.234, 1.672)], 15, 1); w = ip(k, [0, .3, .7, 1], [.031, .028, .018, .002]); d = ip(k, [0, .4, .8, 1], [.024, .021, .012, .002]); t = np.linspace(-1, 1, 11); Jp = np.stack([np.outer(w, t), J[:, :1] + 0 * t, J[:, 1:] - d[:, None] * (1 - np.abs(t) ** 2.2)], -1); face(Jp, sub("BEAK", .05 + .9 * (t[None] + 1) / 2, (.40 + .55 * k)[:, None]), np.broadcast_to(np.array([0, -.4, -1.0]), Jp.shape), "jaw"); G = np.stack([Jp[:, 0], Jp[:, -1]], 1); face(G, np.stack(put(p.S3, np.broadcast_to([.3, .7], (15, 2)), np.broadcast_to(np.linspace(.3, .7, 15)[:, None], (15, 2))), -1), np.broadcast_to(Z_, G.shape), "mouth")
