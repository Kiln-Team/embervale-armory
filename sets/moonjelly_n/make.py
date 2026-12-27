"""python moonjelly_n/make.py chest|helm : the Moonjelly: calm violet silk with rising bubbles at the hems, bells drawn like the real moon jelly (four rose rings, fine canals, a pale rim), a new one with frilled arms on the breast (no Blender)"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "viper_n"))
from robe import *  # noqa
R = places.CHEST; VIOLET, MAUVE, MAUVD, INDIGO = lin(.34, .20, .50), lin(.62, .43, .70), lin(.24, .13, .33), lin(.13, .12, .32); TONES = (lin(.40, .27, .12), lin(.78, .60, .32), lin(.94, .82, .54)); THREAD = lin(.86, .74, .50); AQUA, PALE, ROSE, DEEP = lin(.16, .48, .60), lin(.66, .90, .93), lin(.92, .50, .74), lin(.13, .22, .44); GLOWA, GLOWR = np.array([.08, .55, .66]), np.array([.80, .22, .50])
_r = np.random.default_rng(8); BUB = np.stack([_r.uniform(0, .16, 15), .003 + .042 * _r.random(15) ** 1.6, _r.choice([.0011, .0017, .0026, .0036], 15, p=[.35, .3, .22, .13])], 1)
def bubbles(a, b):
    """rings of small bubbles that rise from a hem and grow fewer: a along (it repeats every 16 cm), b up from the hem"""
    a = np.mod(a, .16); m = np.zeros(a.shape)
    for x, y, r in BUB: d = np.hypot(np.mod(a - x + .08, .16) - .08, b - y); m = np.maximum(m, soft(.00045 - np.abs(d - r), .0004)); m = np.maximum(m, .8 * soft(r * .22 - np.hypot(np.mod(a - x + .08, .16) - .08 + r * .4, b - y - r * .4), .0003))
    return m
def bord(a, b, w): return np.maximum(bubbles(b * 0 + a, b * 1.0), np.maximum(soft(.0008 - np.abs(b - w * .06)), soft(.0008 - np.abs(b - w * .94))))


def medusa(u, az, g, size):
    """the bell of a moon jelly: u 0 at the crown .. 1 at the rim, az round it, g the place, size its radius -> colour, rough, glow, height"""
    cloud = fbm(g / size * .24, .055, 0, 3); fine = fbm(g / size * .24, .010, 1, 2); c = mixc(lin(.66, .40, .74), lin(.34, .36, .70), sm(u, .10, .48)); c = mixc(c, lin(.10, .42, .55), sm(u, .42, .88)); c = c * (.66 + .55 * cloud)[..., None]; c = mixc(c, DEEP, .45 * sm(u, .10, .0)); n = 16; k = np.abs(np.mod(az * n / TAU + .5, 1) - .5); wob = .10 * (noise(g / size * .24, .03, 2) - .5) * sm(u, .4, .9); w = .10 / np.maximum(u, .15) * .16
    can = bell(k + wob, w) * sm(u, .42, .52) * sm(u, 1., .92); sub = np.minimum(np.abs(np.mod(az * n / TAU, 1) - .5 - .22 * sm(u, .62, .95)), np.abs(np.mod(az * n / TAU, 1) - .5 + .22 * sm(u, .62, .95))); can = np.maximum(can, .7 * bell(sub, w * .8) * sm(u, .60, .68) * sm(u, 1, .92)); c = mixc(c, PALE, .50 * can)
    q = np.mod(az + np.pi / 4, np.pi / 2) - np.pi / 4; x, y = u * np.cos(q) - .34, u * np.sin(q); rad = np.hypot(x * 1.12, y); ring = bell(rad - .150, .030) * (1 - .85 * sm(x, .06, .13)); inn = sm(rad, .15, .07); c = mixc(c, ROSE * .55, .45 * inn); c = mixc(c, ROSE, .92 * ring); rim = sm(u, .90, .975); c = mixc(c, PALE, .55 * rim); gl = ring[..., None] * GLOWR * .55 + (.35 * rim + .22 * can)[..., None] * GLOWA
    return np.clip(c * (.9 + .2 * fine)[..., None], 0, 1), .16 + .12 * fine, gl, size * (.012 * ring - .006 * can)


def bell_frame(P):
    c = P.mean(0); _, _, v = np.linalg.svd(P - c, full_matrices=False); n = v[2] * np.sign(v[2][2]); x = unit(np.cross(Y_, n)); y = np.cross(n, x); r = np.hypot((P - c) @ x, (P - c) @ y); return c, x, y, n, np.percentile(r, 99.5)
def bells(P_list):
    """repaint for old bells: every pixel goes to the nearest of them"""
    F = [bell_frame(P) for P in P_list]; C = np.array([f[0] for f in F])
    def f(q, nn, old):
        i = np.linalg.norm(q[:, None] - C[None], axis=-1).argmin(1); out = dict(col=np.zeros((len(q), 3)), rough=np.zeros(len(q)), metal=np.zeros(len(q)), emit=np.zeros((len(q), 3)), height=np.zeros(len(q)))
        for k, (c, x, y, n, rr) in enumerate(F):
            m = i == k; d = q[m] - c; a, b = d @ x, d @ y; u = np.clip(np.hypot(a, b) / rr, 0, 1); col, ro, gl, h = medusa(u, np.arctan2(a, b), np.stack([a, b, 0 * a + k], -1), rr); under = ((nn[m] @ n) < -.15) & (u < .86); col = np.where(under[:, None], DEEP * 1.2, col); gl = np.where(under[:, None], 0, gl)
            for key, v in (("col", col), ("rough", ro), ("emit", gl), ("height", h)): out[key][m] = v
        return out
    return f


class Bell:
    """the new bell: par = (u 0 crown .. 1 rim .. 1.35 tucked in below, angle)"""
    def __init__(s, r): s.R = r
    def surf(s, q, fine=True): u, a = q[..., 0], q[..., 1]; phi = np.minimum(u, 1) * 1.62; lob = 1 + .045 * np.cos(16 * a) * sm(u, .7, 1.); r = np.sin(phi) * lob; z = .78 * np.cos(phi) - .05 * np.cos(16 * a) * sm(u, .85, 1.); w = np.maximum(u - 1, 0) / .35; r = r * (1 - .62 * w); z = z + .10 * w * (2 - w); return np.stack([r * np.sin(a), r * np.cos(a), z], -1) * s.R
    def paint(s, q, p, n): u, a = np.minimum(q[..., 0], 1), q[..., 1]; r = np.sin(u * 1.62); c, ro, gl, h = medusa(np.clip(r * .7 + u * .3, 0, 1), a, np.stack([r * np.sin(a), r * np.cos(a), 0 * a], -1) * s.R, s.R); t = q[..., 0] > 1.01; c = np.where(t[..., None], DEEP * 1.3, c); return dict(col=c, rough=ro, metal=0 * u, emit=np.where(t[..., None], 0, gl), bump=h)
    def design(s): u, a = np.array([.02, .22, .42, .60, .76, .90, 1., 1.12, 1.35]), np.linspace(0, TAU, 49); G = np.stack(np.meshgrid(u, a, indexing='ij'), -1); return grid_design(u, a, s.surf, s.paint, 2.2, s.surf(G, False), LAP.self_uv(u * 1.35 * s.R, a))


def arm_paint(w, h, foot, tip, frill, glow=None):
    def f(q, P_, n_): x, t = 2 * q[..., 0] / w - 1, q[..., 1] / h; g = A3(q[..., 0], q[..., 1]); k = fbm(g, .006, 0, 3); fr = sm(np.abs(x), .35, .95); c = mixc(foot, tip, sm(t, .1, .95)); c = c * (.70 + .5 * k)[..., None]; c = mixc(c, frill, .65 * fr * (.6 + .4 * np.sin(q[..., 1] * TAU / .004))); return dict(col=np.clip(c, 0, 1), rough=.30 + .2 * k, metal=0 * t, emit=np.zeros(P_.shape) if glow is None else (.35 + .65 * fr)[..., None] * glow, bump=.0005 * fr * np.sin(q[..., 1] * TAU / .004))
    return f


def silk(col, hem, d0=.030, a_scale=.21, band=None, fold=.0045, wave=.036, rise=1):
    """calm silk; bubbles rise from the hem, a narrow lighter edge"""
    def f(q, nn, old):
        a = np.arctan2(q[:, 0], -(q[:, 1] - .03)); fo = noise(np.stack([a * .30, 0 * a, .25 * q[:, 2]], -1), wave, 0); c, r, h = cloth(A3(a * a_scale, q[:, 2]), col, .6); c = c * (.52 + .78 * fo)[:, None]; m = 0 * a
        if hem is not None: d = hem.query(q)[0]; b = sm(d, .0105, .0100); c = mixc(c, band if band is not None else MAUVE, b * .85); c = mixc(c, MAUVE, .35 * sm(d, .055, .012) * (1 - b)); bu = bubbles(a * a_scale, d - .013) * (d > .0125) * rise; k = np.maximum(.9 * bu, bell(d - .0105, .0009)); c = mixc(c, THREAD, k); m = .65 * k; h = h + .0005 * k
        return dict(col=c, rough=r, metal=m, emit=np.zeros(q.shape), height=h + fold * fo)
    return f
def fgold(q, n, old): c, r = metal(q, TONES, 2.); return dict(col=c, rough=r, metal=.95 + 0 * r, emit=np.zeros(q.shape), height=.0002 * fbm(q, .003, 0, 3))


def chest():
    p = Piece(ME, "chest"); torso = p.region(R["TORSO"]); ids = lambda *a: np.isin(p.part, a); n = np.bincount(p.part); m = p.mid; B = Body(p, ids(54) | (torso & (m[:, 2] > 1.05) & (np.abs(m[:, 0]) < .24))); rad = sash_radii(p, ids(54), 1.07, 1.15, -.004); ct = np.stack([np.bincount(p.part, m[:, k]) / np.maximum(n, 1) for k in range(3)], 1)[p.part]
    old = (np.abs(ct[:, 0]) < .065) & (ct[:, 1] < -.165) & (ct[:, 2] > 1.12) & (ct[:, 2] < 1.42) & (n[p.part] < 2000); chain = ids(80, 141) | ((np.abs(ct[:, 0]) < .12) & (ct[:, 1] < -.13) & (ct[:, 2] > 1.36) & (ct[:, 2] < 1.45) & (n[p.part] < 100)); print("N old brooch", old.sum(), "chain", chain.sum()); p.gone |= old | chain | ids(54, 56, 53); hidden_torso(p, torso, B); p.weights_of(torso); arms_free(p)
    look = dict(col=INDIGO * 1.15, band=MAUVD, lap=.036, bord=lambda a, b, w: 0 * a, thread=THREAD, line=VIOLET, line_metal=0, silk=.6, edge=[-24, -18, -12, -6, 0, 8, 18, 28, 36]); p.D["left"] = Half(B, 1, .0085, 32, **look).design(); p.D["right"] = Half(B, -1, .0035, 35, **look).design(); [one(p, k) for k in ("right", "left")]
    s = Silk(B, 1.046, 1.186, MAUVE, MAUVD * .7, .7); s.deg, s.rad = rad; s.rad = s.rad + .006 * bell(s.deg, 38); lay_sash(p, s, B)
    # the jelly on the breast, drifting upwards
    C, X = seat(p, ids(26, 27), 1.352, .030, .3); C = np.array([0, -.171, 1.340]); W = p.w(np.array([0, -.12, 1.34])); p.gone |= (n[p.part] < 100) & (np.abs(ct[:, 0]) < .04) & (ct[:, 1] < -.10) & (ct[:, 2] > 1.2) & (ct[:, 2] < 1.45); up = unit(Z_ + .50 * -Y_); x = X_; A = np.stack([x, np.cross(up, x), up]); p.D["bell"] = Bell(.050).design(); p.put("bell", A, C, 1.0, W); print("N bell at", C.round(3)); r = np.random.default_rng(3)
    p.D["arm"] = flat_design(.034, .16, arm_paint(.034, .16, ROSE * .8, lin(.55, .72, .90), lin(.97, .80, .90), GLOWR * .10)); p.D["thread"] = flat_design(.006, .16, arm_paint(.006, .16, PALE, AQUA * 1.4, PALE, GLOWA * .55)); back_y = B.at(np.zeros(1), np.array([1.25]), .024)[0, 1]
    wall = Caster(np.concatenate([p.C[ids(26, 27, 49)], p.D["left"].P[p.D["left"].T], p.D["sash"].P[p.D["sash"].T]]))
    def drape(P, gap):
        """nothing that hangs may sink into the cloth"""
        H, _, k = wall(np.stack([P[:, 0], 0 * P[:, 0] - .5, P[:, 2]], -1), Y_, False); y = np.where(k, np.minimum(P[:, 1], H[:, 1] - gap), P[:, 1]); y = np.minimum(y, nd.gaussian_filter1d(nd.minimum_filter1d(y, 3), 1.)); return np.stack([P[:, 0], y, P[:, 2]], 1)
    for i, (x0, L, tw) in enumerate([(-.017, .150, .4), (-.005, .185, -.3), (.008, .165, .3), (.019, .135, -.5)]):
        u = np.linspace(0, 1, 22); P = C + np.stack([x0 * (1 + .5 * u) + .008 * np.sin(u * 5 + i * 1.7) * u, -.006 + .003 * (i % 2) + .012 * u, -.002 - L * u], 1); P = drape(P, .008); N = -Y_ + X_ * (.5 * np.sin(u * 6 + i))[:, None]; half = .0150 * (1 - u) ** .7 * (1 + .22 * np.sin(u * 40 + i)) + .0006; ribbon(p, "arm", P, N, half, W, cup=.35, thick=.0014, cols=(-1, -.5, 0, .5, 1), wave=.55, seed=i)
    for i, a in enumerate(np.arange(18) * TAU / 18 + .1):
        u = np.linspace(0, 1, 9); L = r.uniform(.075, .165); q = np.array([np.sin(a), np.cos(a), 0]) * .0455 @ A; P = C + q + np.stack([(.012 * np.sin(u * 4 + i)) * u + q[0] * .15 * u, .2 * -q[1] * u, -L * u], 1); P = drape(P, .004); ribbon(p, "thread", P, np.repeat(-Y_[None], 9, 0) + X_ * .3 * np.sin(i), .0014 * (1 - .75 * u), W, cup=.2, thick=.0016, cols=(-1, 0, 1), back_cols=(-1, 1), seed=i)
    for sd, dm, pl in ((-1, 7, 14), (1, 196, 202)): near = (ct[:, 0] * sd > .25) & (ct[:, 2] > 1.19) & (((p.region(R["S2"]) | p.region(R["S5"])) & (n[p.part] < 200)) | ids(19, 245)); print("N shoulder bell", near.sum()); rigid(p, near | ids(dm), ids(pl))
    gold = p.region(R["S1"]) & ~p.gone; dome = ids(7, 196); capes = ids(26, 27); lames = (p.region(R["M1"]) & ~capes | (p.region(R["S2"]) & (n[p.part] == 896))) & ~p.gone; rest = p.region(R["S4"]) & ~p.gone; body = (torso | p.region(R["SLEEVE_L"]) | p.region(R["SLEEVE_R"])) & ~p.gone; coll = lames & (np.abs(ct[:, 0]) < .05); lames &= ~coll; hem = cKDTree(edge_points(p, gold & (np.abs(ct[:, 0]) < .2) & (m[:, 2] > 1.2) & (m[:, 2] < 1.46))); rims = cKDTree(edge_points(p, gold & (np.abs(m[:, 0]) > .19))); p.im["occ"] = np.load(os.path.join(ME, "src", "work", "chest_bake.npz"))["occ"].astype(np.float32)
    def pre(im): p.repaint(im, body, body_cloth(INDIGO * 1.15, silk=.5)); p.repaint(im, rest | coll, silk(VIOLET, None)); p.repaint(im, capes, silk(VIOLET, hem)); p.repaint(im, lames, silk(VIOLET, rims, a_scale=.3, fold=.0025, rise=0)); p.repaint(im, dome, bells([p.C[ids(7)].reshape(-1, 3), p.C[ids(196)].reshape(-1, 3)])); p.repaint(im, gold, fgold); darken(im, p, im.pop("occ"), body | rest | lames | gold | coll, .45)
    p.build(1500., pre=pre)
    def skirt(i, X_c, Y, hem_, side, size):
        g = np.stack([X_c, Y, 0 * X_c + i], -1); pl = noise(g * [1, .10, 1], 24, 3); wide = size[0] > 80; c, r, h, th = weave(X_c, Y, INDIGO * 1.15 if wide else MAUVE * .8, i, .6); low = sm(Y, size[1] * .35, size[1]); c = mixc(c, VIOLET * 1.25 if wide else MAUVE, .75 * low); c = c * (.52 + .80 * pl)[:, None]; h = h + 3. * pl; b = sm(hem_, 10.5, 9.5); c = mixc(c, MAUVE, .85 * b); bu = bubbles(X_c / 1000 + .05 * i, hem_ / 1000 / 1.6 - .008) * (hem_ > 12); k = np.maximum(.9 * bu, bell(hem_ - 10.5, 1.)); c = mixc(c, THREAD, k); c = c * (.55 + .45 * sm(Y, 0, 70))[:, None]; return c, r * (1 - .4 * k), .65 * k, h + .5 * k, np.zeros((len(Y), 3))
    panels(ME, skirt)


def helm():
    p = Piece(ME, "helm"); H = places.HEAD; ids = lambda *a: np.isin(p.part, a); n = np.bincount(p.part); m = p.mid; gold = p.region(H["S1"]); hem = cKDTree(edge_points(p, ids(7))); veil = p.region(H["S4"]); vh = cKDTree(p.V[np.unique(p.M["T"][veil])][lambda V: V[:, 2] < V[:, 2].min() + .03] if False else p.C[veil].reshape(-1, 3)[p.C[veil].reshape(-1, 3)[:, 2] < p.C[veil][..., 2].min() + .004]); collar, cap = ids(9), ids(32); arms = p.region(H["S2"]) & (n[p.part] < 200); frill = ids(6)
    p.im["occ"] = np.load(os.path.join(ME, "src", "work", "helm_bake.npz"))["occ"].astype(np.float32)
    def farm(q, nn, old): t = np.clip((1.88 - q[:, 2]) / .34, 0, 1); a = np.arctan2(q[:, 0], -q[:, 1]) * .2; k = fbm(np.stack([a, q[:, 2] * .3, 0 * t], -1), .006, 0, 3); c = mixc(ROSE * .85, lin(.45, .66, .88), sm(t, .15, .95)) * (.55 + .85 * k)[:, None]; return dict(col=np.clip(c, 0, 1), rough=.3 + .2 * k, metal=0 * t, emit=(sm(k, .5, .8) * .10)[:, None] * GLOWR, height=.0010 * k)
    def ffrill(q, nn, old): a = np.arctan2(q[:, 0], -q[:, 1]); k = .5 + .5 * np.sin(a * 90 + 3 * noise(q, .03, 0)); return dict(col=mixc(AQUA, PALE, .75 * k), rough=.25 + 0 * a, metal=0 * a, emit=(.30 * k)[:, None] * GLOWA, height=.0008 * k)
    def fveil(q, nn, old): d = silk(MAUVE, None, wave=.022, fold=.0030)(q, nn, old); t = np.clip((q[:, 2] - 1.58) / .18, 0, 1); d["col"] = mixc(d["col"] * [.55, .55, .75], d["col"], t); return d
    def pre(im): p.repaint(im, ids(0), bells([p.C[ids(0)].reshape(-1, 3)])); p.repaint(im, collar, silk(VIOLET, hem)); p.repaint(im, cap, silk(INDIGO * 1.1, None)); p.repaint(im, veil, fveil); p.repaint(im, arms, farm); p.repaint(im, frill, ffrill); p.repaint(im, gold, fgold); darken(im, p, im.pop("occ"), collar | cap | veil | gold, .4)
    p.build(1500., pre=pre) if p.D else plain(p, pre)


def plain(p, pre):
    """only new pictures: the shape stays as it is"""
    im = {k: v.copy() for k, v in p.im.items()}; p.uv_kept = np.stack([p.M["U_raw"][..., 0], 1 - p.M["U_raw"][..., 1]], -1); pre(im); im.pop("occ", None); [os.makedirs(os.path.join(ME, x), exist_ok=True) for x in ("glb", "tex_src")]; write(os.path.join(ME, "glb", p.piece + "_rigged.glb"), p.M, p.J, p.B); save_tex(os.path.join(ME, "tex_src", p.piece), im); print("N", p.piece, "picture only")


if __name__ == "__main__": globals()[sys.argv[1]]()
