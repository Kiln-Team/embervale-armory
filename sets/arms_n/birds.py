"""What the Bonepicker's glaive and khopesh share: a blade forged in layers (a hammered body, a ground edge, a channel with embers in it), feathers of steel riveted over one another along the back,
feathers, talons, bone. For glaive.py and khopesh.py"""
from more import *  # noqa
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); RND = [(math.cos(x), math.sin(x)) for x in np.linspace(0, TAU, 9)[:-1]]


def blade(E, B, tp, bev, g, on, seed=0, thick=.0066, w=.017, body=None, edge=None):
    """E, B: points of the edge and the back; tp: how thick along it (0..1); bev: where the ground edge ends; g: where the channel runs (0 at the edge, 1 at the back); on: the channel is open there (0..1).
    -> surf(i, a): height of the front at row i"""
    CA, ST = body or p.CAST, edge or p.STEEL; n = len(E); k = np.linspace(0, 1, n); V_ = .02 + .96 * k; bev = np.broadcast_to(bev, n) + .010 * np.sin(k * 23 + seed) + .006 * np.sin(k * 51 + seed); at = lambda a: E + (B - E) * np.asarray(a).reshape(-1, 1) if np.ndim(a) else E + (B - E) * a
    def dent(Q, s): return .00065 * np.sin(Q[:, 1] * 230 + 3 * np.sin(Q[:, 2] * 85 + s) + seed) * np.sin(Q[:, 2] * 200 + 2.4 * np.sin(Q[:, 1] * 130 + s * 2))
    H = lambda a, h, s, d=1.: (lambda Q: Q + X_ * (s * (tp * h + d * dent(Q, s) * np.clip(tp, 0, 1)))[:, None])(at(a)); t = thick
    for s in (1, -1):
        G = np.stack([H(0 * bev, .0002, s, 0), H(bev * .08, .0011, s, 0), H(bev * .55, t * .60, s, 0), H(bev * .97, t * .92, s, 0), H(bev, t * .94, s, 0)]); face(G, uvs(ST, V_[None], np.array([.02, .12, .55, .94, .98])[:, None]), X_ * s + 0 * G, "ground")
        rows = [[(bev, t * .94), (bev + .012, t * 1.04), ((bev + g - w) / 2, t * 1.0), (g - w - .02, t * 1.02), (g - w, t * 1.0)], [(g + w, t * 1.0), (g + w + .02, t * 1.03), ((g + w + 1) / 2, t * 1.06), (.93, t * 1.04), (.985, t * .86), (1.0, t * .60)]]
        for r, (v0, v1) in zip(rows, ((.02, .45), (.55, .98))): Q = np.stack([H(np.broadcast_to(a, n), h, s, float(0 < j < len(r) - 1)) for j, (a, h) in enumerate(r)]); face(Q, uvs(CA, V_[None], np.linspace(v0, v1, len(r))[:, None]), X_ * s + 0 * Q, "body")
        dep = t * (1 - .55 * on); L = [H(np.full(n, g - w), t, s, 0), H(np.full(n, g - w * .55), 1., 0, 0), H(np.full(n, g + w * .55), 1., 0, 0), H(np.full(n, g + w), t, s, 0)]; L[1] = L[1] * [0, 1, 1] + X_ * (s * tp * dep)[:, None]; L[2] = L[2] * [0, 1, 1] + X_ * (s * tp * dep)[:, None]
        for i in (0, 2): P = np.stack(L[i:i + 2]); face(off(P), uvs(CA, V_[None], np.array([[.46], [.54]])), X_ * s + 0 * P, "wall")
        P = np.stack(L[1:3]); lit = on > .5; i = np.nonzero(lit)[0]; len(i) > 1 and face(off(P[:, i]), uvs(p.LIGHT, V_[None, i], np.array([[.2], [.8]])), X_ * s + 0 * P[:, i], "ember")
        for j in ((np.arange(0, i[0] + 1), np.arange(i[-1], n)) if len(i) else (np.arange(n),)):
            if len(j) > 1: face(off(P[:, j]), uvs(CA, V_[None, j], np.array([[.46], [.54]])), X_ * s + 0 * P[:, j], "floor")
    for i, sg in ((0, -1),):                                         # the root
        A = np.stack([at(np.full(n, a))[i] + X_ * tp[i] * t for a in np.linspace(0, 1, 7)]); F = np.stack([A, A * [-1, 1, 1]]); face(off(F), uvs(CA, np.linspace(.02, .98, 7)[None], np.array([[.02], [.05]])), Z_ * sg + 0 * F, "end")
    A = H(np.ones(n), t * .60, 1, 0); F = np.stack([A, A * [-1, 1, 1]]); o = unit(B - E); face(off(F), uvs(CA, V_[None], np.array([[.97], [.99]])), o[None] + 0 * F, "spine")
    return lambda i, a: float(tp[i]) * t * 1.05


def quill(C, x, w, th, place, rise=.0, notch=2, seed=0, vn=(.02, .98)):
    """a feather of steel: a ridge down the middle, sides that fall away, notches in its edge; it lies on the blade's side x, its tip lifted"""
    q = np.random.default_rng(seed); n = 15; C = curve(C, n); k = np.linspace(0, 1, n); C = C + X_ * (x * rise * k ** 1.5)[:, None]; T = unit(np.gradient(C, axis=0)); s = unit(np.cross(T, X_)); W = w * ip(k, [0, .10, .30, .62, .84, .95, 1], [.62, .86, 1.0, .94, .66, .30, .03]); L_, R_ = W.copy(), W.copy()
    for j in range(notch): i = int(q.uniform(.40, .86) * n); (L_ if j % 2 else R_)[i] *= .66
    t = th * ip(k, [0, .8, 1], [1, .85, .35]); sec = [(-1, -.8), (-1, .22), (-.62, .62), (-.10, .74), (0, 1.05), (.10, .74), (.62, .62), (1, .22), (1, -.8)]
    for j in range(len(sec) - 1): P = np.stack([C + s * ((L_ if a < 0 else R_) * a)[:, None] + X_ * (x * t * b)[:, None] for a, b in sec[j:j + 2]], 1); o = np.array([sec[j + 1][1] - sec[j][1], sec[j + 1][0] - sec[j][0]]); face(off(P), uvs(place, np.array([[.5 + .48 * sec[j][0], .5 + .48 * sec[j + 1][0]]]) if j not in (0, 7) else np.array([[.01, .02]]), (vn[0] + (vn[1] - vn[0]) * k)[:, None]), (X_ * x * max(o[1], .05) - s * o[0])[:, None] + 0 * P, "quill")
    return C


def plume(c, d, n, L, w, place, seed, curl=.25, lite=False):
    """a bird's feather: two vanes that part here and there, a shaft"""
    q = np.random.default_rng(seed); m = 9 if lite else 13; k = np.linspace(0, 1, m); d, n = unit(np.asarray(d, float)), unit(np.asarray(n, float)); n = unit(n - d * n.dot(d)); s = np.cross(d, n); sw = q.normal(0, .035 if lite else .10); C = np.asarray(c, float) + d * (L * k)[:, None] + n * (L * curl * (np.sin(k * 2.6) * .35 - .30 * k ** 2))[:, None] + s * (L * sw * k ** 2)[:, None]; T = unit(np.gradient(C, axis=0)); N_ = unit(np.cross(s, T)); N_ *= np.sign((N_ @ n)[:, None]); W = w * ip(k, [0, .08, .25, .60, .85, .96, 1], [.10, .55, .92, 1.0, .74, .34, .04])
    for g in (-1, 1):
        ww = W.copy() * (1.0 if g > 0 else .78); i = int(q.uniform(.45, .85) * m); ww[i] *= .74 if lite else .45; x = np.array([0, .5, 1.0]); G = C[:, None] + s * (g * ww[:, None] * x)[..., None] + T[:, None] * (ww[:, None] * x * .55)[..., None] - N_[:, None] * (ww[:, None] * x ** 2 * .30)[..., None]
        for y in (1, -1): face(G + N_[:, None] * y * .0004, uvs(place, (.5 + g * .47 * x)[None], .02 + .96 * k[:, None]), N_[:, None] * y + 0 * G, "vane")
    sweep(C + N_ * .0004, s + 0 * C, N_, [(1, 0), (0, 1), (-1, 0), (0, -1)] if lite else cham(.5, .5), w * .085 * (1.15 - k), w * .085 * (1.15 - k), p.TUSK, "shaft", caps=False, hard=False)


def horn(C, r, seat=True, squash=.85, seg=14, rope_=2, place=None):
    """a tusk or claw along C, lashed on with cord at its root"""
    C = curve(C, 16); q = np.linspace(0, 1, 16); T = unit(np.gradient(C, axis=0)); e = unit(np.cross(T, X_ + .001 * Y_)); u = np.cross(T, e); R = r * np.clip(1 - q, 0, 1) ** .62 * (1 + .05 * np.exp(-((q - .12) / .05) ** 2)) + .0004; a = np.linspace(0, TAU, seg + 1); G = C[:, None] + (e[:, None] * np.cos(a)[None, :, None] + u[:, None] * np.sin(a)[None, :, None] * squash) * R[:, None, None]; face(G, uvs(place or p.TUSK, .02 + .96 * a[None] / TAU, .02 + .96 * q[:, None]), G - C[:, None], "horn"); lathe([(r * .98, 0), (r * .7, r * .18), (0, r * .2)], place or p.TUSK, C[0], -T[0], seg, "root")
    if rope_: j = np.linspace(.06, .06 + .055 * rope_, rope_ * 12 + 1); an = np.linspace(0, TAU * rope_, len(j)); Q = np.stack([np.interp(j, q, C[:, i]) for i in range(3)], -1); rr = np.interp(j, q, R) + .0014; rope(Q + (e[2] * np.cos(an)[:, None] + u[2] * np.sin(an)[:, None] * squash) * rr[:, None], .0019, 6, p.ROPE)
def collar(rows, c=(0, 0, 0), flat=1., seg=20, place=None): turned_(rows, place or p.GOLD, c, flat=flat, seg=seg)
