"""armhole_check.py <chest glb or name=glb ...> [-o sheet.jpg]: holes under the arms with the bow drawn. Without Blender: weights as in the game, (also with what softchest.py changes in them, torso()), both arms after ../sets/pose/archer.py, seen from 10 sides round each armpit.
It does NOT see a deep armhole with something dark behind it: armhole_look.py does, run both.
Red in the pictures = the first surface there faces away: the game doesn't draw it, one looks inside the coat. cm2 = the largest red patch of all views within 14 cm of the shoulder joint; over 12 cm2 = LOOK HERE; the edge of a cap, loose fur or a cloak's strap gives up to that (triangles nobody sees with the arms down had been left out)"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import os, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(G, "sets", "pose"), (gear_paths.WORK + "/py")]
import numpy as np, armour, archer, figure as f, raster as r
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
ARMS = [*range(40, 69), *range(70, 100)]      # upper arms and everything on them


def posed():
    """bow drawn; both upper arms at least 5 degrees above level, as the game holds them (archer.py lets the left one hang by 26)"""
    M = archer.draw(f.mats("draw"))[0]; H, par = f.cs.skeleton()
    for j in (40, 70):
        at = lambda k: M[k][:3, :3] @ H[k] + M[k][:3, 3]; c = at(j); a = archer.unit(at(j + 2) - c); up = np.radians(5) - np.arcsin(a[2])
        if up <= 0: continue
        G = np.eye(4); G[:3, :3] = archer.rot(np.cross(a, (0, 0, 1.)), up); G[:3, 3] = c - G[:3, :3] @ c; todo = [j]
        while todo: k = todo.pop(); M[k] = G @ M[k]; todo += [i for i in range(len(M)) if par[i] == k and i != k]
    return np.concatenate([M, np.repeat(np.eye(4)[None], max(0, 102 - len(M)), 0)])


def torso(V, W):
    """as ../sets/kit3/chains.py torso() does for every chest with cloth on its way into the game: the sides of the body let go of the arms (W: points by 102 joints)"""
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1); A = np.zeros(102, bool); A[ARMS] = True; a = W[:, A].sum(1); k = np.maximum(ramp(V[:, 2], 1.22, 1.36), ramp(np.abs(V[:, 0]), .205, .240)); do = (a > .004) & (k < 1); R = np.where(A, 0, W); s = R.sum(1); none = do & (s < 1e-6)
    R[none, np.where(V[none, 2] < 1.3, 13, 15)] = 1; s = np.where(none, 1, np.maximum(s, 1e-9)); N = np.where(A, W * k[:, None], R / s[:, None] * (1 - a * k)[:, None]); return np.where(do[:, None], N / N.sum(1, keepdims=True), W)


def worn(path):
    """points, uv, triangles, weights as the game gets them"""
    V, U, T, W = armour.raw(path); d, n = os.path.split(path); soft = os.path.exists(os.path.join(d, "..", "work", n.replace("_rigged.glb", "_soft.npz").replace("chest_fem", "chest"))); return V, U, T, torso(V, W) if soft else W


def red_at(Q, F, d, at, n=420, tall=.42):
    """what the game leaves open in one view: the first surface there looks away (within 14 cm of the armpit)"""
    d = np.asarray(d, float); u = np.cross((0, 0, 1.), d); u /= np.linalg.norm(u); w = np.cross(d, u); s = n / tall; q = Q[F] - at; S = np.stack([n / 2 + q @ u * s, n / 2 - q @ w * s, 50 - q @ d], -1); Z = np.full((n, n), 1e9); I = np.full((n, n), -1); r.raster(S.reshape(-1, 9), n, n, Z, I, np.zeros((n, n)), np.zeros((n, n)))
    away = (np.cross(Q[F][:, 1] - Q[F][:, 0], Q[F][:, 2] - Q[F][:, 0]) @ d) <= 0; y, x = np.mgrid[:n, :n]; ok = ((x - n / 2) ** 2 + (y - n / 2) ** 2) / s ** 2 + (50 - Z) ** 2 < .14 ** 2; return nd.binary_opening((I >= 0) & away[I] & ok, np.ones((3, 3)))


def look(path, two=False, where=False):
    V, U, T, W = worn(path); M = posed(); Q = f.bend(V, W, M); H = f.cs.skeleton()[0]; R = []; n = 420; tall = .42
    for j, sd in ((40, "left"), (70, "right")):
        c = M[j][:3, :3] @ H[j] + M[j][:3, 3]; e = M[j + 2][:3, :3] @ H[j + 2] + M[j + 2][:3, 3]; a = (e - c) / np.linalg.norm(e - c); at = c + a * .02 + np.array((0, 0, -.06)); F = T; V_ = []
        for th in np.arange(10) * np.pi / 5:
            for el in (-.55, .15):
                d = np.array((np.cos(th), np.sin(th), el)); d /= np.linalg.norm(d); s = n / tall; red = red_at(Q, F, d, at); L, k = nd.label(red); m = max(nd.sum(red, L, range(1, k + 1))) / s ** 2 * 1e4 if k else 0.
                V_.append((m, d, at, red))
        V_.sort(key=lambda x: -x[0]); ks = V_[:1] + ([next((x for x in V_[1:] if x[1] @ V_[0][1] < .5), V_[1])] if two else [])
        for m, d, at, red in ks: im = r.shot([(Q, T, "#8a8f98", 0.)], d, at, tall, n, n, cull=True).convert("RGB").resize((n, n)); p = np.asarray(im).copy(); p[red] = p[red] * .3 + np.array((255, 40, 40)) * .7; R.append((sd, m, Image.fromarray(p.astype(np.uint8)), *((d, at) if where else ())))
    return R


if __name__ == "__main__":
    a = sys.argv[1:]; out = a[a.index("-o") + 1] if "-o" in a else None; a = [x for i, x in enumerate(a) if x not in ("-o", "-2") and (i == 0 or a[i - 1] != "-o")]; S = []
    for x in a:
        name, p = x.split("=", 1) if "=" in x else (x, x)
        try: R = look(p, '-2' in sys.argv)
        except Exception as e: print("%-28s not looked at: %s" % (name, e), flush=True); continue
        print("%-28s" % name, "   ".join("%s arm %5.1f cm2%s" % (s, m, " LOOK HERE" if m > 12 else "") for s, m, _ in R), flush=True); S.append((name, R))
    if out and S:
        c = 1 if '-2' in sys.argv else 3; m = Image.new("RGB", (c * 860 * (1 + (c == 1)), 450 * -(-len(S) // c)), (24, 26, 30)); d = ImageDraw.Draw(m); ft = ImageFont.truetype("segoeui.ttf", 20)
        for i, (name, R) in enumerate(S):
            x, y = i % c * 860, i // c * 450; [m.paste(im, (x + k * 424, y + 28)) for k, (_, _, im) in enumerate(R)]; d.text((x + 6, y + 2), "%s: left %.1f, right %.1f cm2" % (name, R[0][1], R[1][1]), font=ft, fill=(240, 236, 226))
        m.save(out, quality=88)
