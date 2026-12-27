"""What the Lantern-Moth Oracle's staff and wand share: the wings of a luna moth with raised veins, long tails, eyes; feelers, the ruff of fur, a pole of twisted wood. For mothstaff.py and mothwand.py"""
import json
from swing import *  # noqa
from moth_n import FORE, HIND
SQ8 = cham(.5, .5); RND = [(math.cos(x), math.sin(x)) for x in np.linspace(0, TAU, 9)[:-1]]; EYES = []
F_OUT = ([14, 24, 36, 50, 62, 70, 77, 83], [.66, .74, .74, .80, .96, 1.03, .93, .66]); H_OUT = ([-78, -64, -52, -44, -36, -22, -6, 10, 24], [.62, .80, .90, .94, .93, .93, .97, .96, .82])


def wing(root, sd, L, hind=False, back=.18, tilt=0., tail=None, thick=.0012, nk=15, nu=41, y_in=0., eye=.62, seed=0, rim=True):
    """one wing: a fan of veins from the root, thin, dished between the veins, its margin in waves; sd: left or right; back: how far it leans back; tail: its length"""
    th, rr = H_OUT if hind else F_OUT; V_ = HIND if hind else FORE; u = np.linspace(0, 1, nu); A = np.radians(th[0] + (th[-1] - th[0]) * u); R = L * np.interp(np.degrees(A), th, rr)
    for _ in range(2): R[1:-1] = .25 * R[:-2] + .5 * R[1:-1] + .25 * R[2:]
    kn = [0] + V_ + [1]; ph = np.interp(u, kn, np.arange(len(kn))); sc_ = np.abs(np.sin(np.pi * ph)); R = R * (1 - .028 * (1 - sc_)); k = np.linspace(0, 1, nk) ** .85; k = k[:, None]
    bow = np.sin(np.pi * k * .9) * .10; A2 = A[None] + (.10 if not hind else -.06) * (k - k ** 2); X = R[None] * k * np.cos(A2); Z = R[None] * k * np.sin(A2)
    Y = y_in + L * (back * k + .22 * (k ** 2) * back - bow * .5) + L * .010 * np.sin(u[None] * 19 + seed) * k ** 3 - .0055 * (L / .2) * (1 - sc_[None] ** .6) * np.sin(np.pi * np.clip(k * 1.05, 0, 1)) ** .5 * -1 * .35 + L * tilt * (u[None] - .5) * k; G = np.asarray(root, float) + np.stack([sd * X, Y, Z], -1)
    dk, du = np.gradient(G, axis=0), np.gradient(G, axis=1); N_ = np.cross(dk, du); N_[0] = N_[1]; N_ = unit(N_); N_ = N_ * np.sign(-N_[..., 1:2].mean()); half = lambda v: (.5 if hind else 0) + .01 + .48 * v
    for s in (1, -1): F = G + N_ * s * thick * (1.15 - .6 * k[..., None]); face(F, uvs(p.WING, .01 + .98 * u[None], half(k)), N_ * s, "wing")
    ring_ = np.concatenate([G[:, 0][2:], G[-1][1:-1], G[:, -1][2:][::-1]]); O = unit(np.concatenate([ring_[1:2] - ring_[:1], ring_[1:] - ring_[:-1]])); nn = np.concatenate([N_[:, 0][2:], N_[-1][1:-1], N_[:, -1][2:][::-1]]); th_ = thick * .55; E = np.stack([ring_ + nn * thick, ring_ - nn * thick]); o = np.cross(O, nn); o = o * np.sign(((ring_ - G.mean((0, 1))) * o).sum(1).mean()); face(off(E), uvs(p.CHITIN, np.linspace(.02, .98, len(ring_))[None], np.array([[.4], [.6]])), np.stack([o, o]), "margin")
    if rim: C = G[:, -1]; T = unit(np.gradient(C, axis=0)); kk = k[:, 0]; sweep(C, np.cross(T, Y_), Y_ + 0 * C, RND, .0034 * (L / .2) ** .5 * (1.15 - .75 * kk), .0030 * (L / .2) ** .5 * (1.15 - .75 * kk), p.CHITIN, "rim", hard=False)
    for v in V_:                                                     # veins, raised on both sides
        j = v * (nu - 1); i0 = int(j); f = j - i0; C = (G[:, i0] * (1 - f) + G[:, min(i0 + 1, nu - 1)] * f)[1:]; n_ = N_[1:, i0]; T = unit(np.gradient(C, axis=0)); s = np.cross(T, n_); q = np.linspace(0, 1, len(C)); w = .0014 * (L / .2) ** .6 * (1.2 - .9 * q)
        for y in (1, -1): P = np.stack([C + s * (w * a_)[:, None] + n_ * y * (thick * .9 + w * b_ * .75)[:, None] for a_, b_ in ((-1.2, -.5), (0, 1), (1.2, -.5))], 1); face(P, uvs(p.SEAM, np.array([[.1, .5, .9]]), .02 + .96 * q[:, None]), n_[:, None] * y + 0 * P, "vein")
    if eye: j = int(round((.60 if not hind else .62) * (nu - 1))); i = int(np.argmin(np.abs(k[:, 0] - eye))); EYES.append(dict(c=G[i, j].round(5).tolist(), r=L * (.100 if not hind else .085), d=unit(G[-1, j] - G[0, j]).round(4).tolist()))
    if tail:
        j = [int(round(x * (nu - 1))) for x in (.26, .56)]; e = G[-1, j[0]:j[1] + 1]; m = e.mean(0); t = np.linspace(0, 1, 23); w0 = np.linalg.norm(e[-1] - e[0]) / 2; a0 = math.radians(-46); an = a0 + ip(t, [0, .35, .75, 1], [0, -.62, -.30, .75]) ; st_ = tail / 22; C = m + np.stack([sd * np.r_[0, np.cumsum(np.cos(an[1:]) * st_)], .22 * tail * np.sin(t * 2.6) * .5, np.r_[0, np.cumsum(np.sin(an[1:]) * st_)]], -1); T = unit(np.gradient(C, axis=0)); s = unit(np.cross(T, Y_)); s = s * np.sign(s[0] @ (e[-1] - e[0])); w = w0 * ip(t, [0, .12, .30, .60, .80, .92, 1], [1, .66, .42, .34, .46, .36, .03]); x = np.linspace(-1, 1, len(e)); P = C[:, None] + s[:, None] * (w[:, None] * x)[..., None] + Y_ * (np.abs(x) ** 2 * w[:, None] * .35 + .10 * w[:, None] * np.sin(t * 9)[:, None] * x)[..., None]; q = np.clip(t * 5, 0, 1)[:, None, None]; P = (P - C[:, None] + C[:, None]) * q + (e[None] + (C - C[0])[:, None]) * (1 - q); n_ = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))); n_ *= np.sign(-n_[..., 1:2].mean())
        for y in (1, -1): face(P + n_ * y * thick * .55, uvs(p.FAN, .02 + .96 * (x[None] + 1) / 2, (.01 if y > 0 else .51) + .48 * t[:, None]), n_ * y, "tail")
    return G


def eyes_(folder, piece): json.dump(EYES, open(os.path.join(SETS, folder, "work", piece + "_eyes.json"), "w"))


def feeler(H, plane, L, r, n=22):
    """a feathered feeler: a stem along H and curved barbs on both sides, each a thin blade"""
    H = curve(H, 21); k = np.linspace(0, 1, 21); T = unit(np.gradient(H, axis=0)); s0 = unit(np.cross(T, plane)); sweep(H, s0, np.cross(T, s0), RND, r * (1.2 - .85 * k), r * (1.2 - .85 * k), p.CHITIN, "stem", hard=False)
    for i in range(n):
        x = (i + 1.2) / (n + .6); c, t, s = (np.array([np.interp(x, k, Q[:, j]) for j in range(3)]) for Q in (H, T, s0)); t, s = unit(t), unit(s); f = np.cross(t, s); l = L * math.sin(math.pi * min(.12 + .86 * x, 1)) ** .75
        for sd in (1, -1): q = np.linspace(0, 1, 5); B = c + (s * sd * .85 + t * .50) * (l * q)[:, None] + t * (l * .22 * q ** 2)[:, None] - f * (l * .16 * q ** 2)[:, None]; w = L * .068 * (1 - q ** 2) + .0002; [face(np.stack([B - t * w[:, None], B + f * y * (w * .5)[:, None], B + t * w[:, None]], 1), uvs(p.CLOTH, np.array([[.1, .5, .9]]), .02 + .96 * q[:, None]), np.broadcast_to(f * y, (5, 3, 3)), "barb") for y in (1, -1)]


def ruff(c, r0, L, n, seed, down=-1., lift=.6, w=.0055):
    """a collar of fur: thick locks that taper, bent outwards"""
    q = np.random.default_rng(seed)
    for i in range(n): A = TAU * (i + q.uniform(-.25, .25)) / n; d = np.array([math.cos(A), math.sin(A), 0]); l = L * q.uniform(.75, 1.1); k = np.linspace(0, 1, 7); tw = q.normal(0, .18); C = np.asarray(c, float) + d * (r0 + l * lift * np.sin(k * 1.9) * .62)[:, None] + Z_ * (down * l * (.25 * k + .75 * k ** 1.5))[:, None] + np.cross(Z_, d) * (l * tw * k ** 2)[:, None]; T = unit(np.gradient(C, axis=0)); s = unit(np.cross(T, d)); ww = w * q.uniform(.8, 1.2) * np.sin(np.pi * np.clip(.30 + .70 * k, 0, 1)) ** .8 + .0002; sweep(C, s, np.cross(T, s), [(-1, -.35), (-.55, .55), (0, 1), (.55, .55), (1, -.35), (0, -.7)], ww, ww * .55, p.TUSK, "lock", caps=False, hard=False)


def twisted(z0, z1, r, turns, sx, m=90, lobes=3, deep=.13):
    """a pole of grown wood: three strands that turn round each other, knots"""
    z = np.linspace(z0, z1, m); a = np.linspace(0, TAU, 22); an = a[None] + turns * TAU * (z[:, None] - z0) / (z1 - z0); hand = ip(np.abs(z), [0, .09, .16], [.25, .3, 1])[:, None]; rr = r(z)[:, None] * (1 + deep * hand * (np.abs(np.cos(an * lobes / 2)) ** .7 - .55)) * (1 + .10 * hand * np.sin(z * 31)[:, None] * np.sin(a[None] * 2 + z[:, None] * 9)); C = np.stack([sx(z)[0], sx(z)[1], z], -1); G = C[:, None] + np.stack([rr * np.cos(a), rr * np.sin(a), 0 * rr], -1); face(G, uvs(p.HAFT, .02 + .96 * a[None] / TAU, .02 + .96 * (z[:, None] - z0) / (z1 - z0)), G - C[:, None], "pole")
