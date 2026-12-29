"""Pictures without Blender: a small rasteriser (sun with shadow, sky, plain colours, metal as a hint). shot([(points, triangles, colour '#rrggbb', metal 0..1), ...], direction to the eye, middle, height in metres, w, h)"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import sys
sys.path[:0] = [(gear_paths.WORK + "/py")]
import numpy as np, numba as nb
from PIL import Image
lin = lambda h: np.array([(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)])


@nb.njit(cache=True)
def raster(P, w, h, Z, I, BA, BB):
    for t in range(len(P)):
        x0, y0, z0, x1, y1, z1, x2, y2, z2 = P[t]; a = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(a) < 1e-9: continue
        for y in range(max(0, int(min(y0, y1, y2))), min(h - 1, int(max(y0, y1, y2)) + 1) + 1):
            for x in range(max(0, int(min(x0, x1, x2))), min(w - 1, int(max(x0, x1, x2)) + 1) + 1):
                px, py = x + .5, y + .5; b = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / a; c = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / a
                if b < -1e-6 or c < -1e-6 or b + c > 1 + 1e-6: continue
                z = (1 - b - c) * z0 + b * z1 + c * z2
                if z < Z[y, x]: Z[y, x] = z; I[y, x] = t; BA[y, x] = b; BB[y, x] = c


@nb.njit(cache=True)
def corner(f, n, o, s, cos):
    out = np.zeros((len(o), 3))
    for g_ in range(len(s) - 1):
        for i in range(s[g_], s[g_ + 1]):
            for j in range(s[g_], s[g_ + 1]):
                a, b = o[i] // 3, o[j] // 3
                if f[a, 0] * f[b, 0] + f[a, 1] * f[b, 1] + f[a, 2] * f[b, 2] >= cos: out[o[i]] += n[b]
            out[o[i]] /= np.sqrt((out[o[i]] ** 2).sum()) + 1e-15
    return out


def smooth(V, F, cos=.70):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); f = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-15); key = np.unique(np.round(V, 5), axis=0, return_inverse=True)[1].reshape(-1)[F].ravel(); o = np.argsort(key, kind="stable"); s = np.r_[0, np.flatnonzero(np.diff(key[o])) + 1, len(o)]; return corner(f, n, o, s, cos).reshape(len(F), 3, 3)


def shot(things, d, at, tall, w=700, h=900, sun=None, back=(.36, .39, .44), cull=False):
    """cull: faces that look away are left out, as in the game"""
    w, h = w * 2, h * 2; T, N, col, met, UV, TX, pics = [], [], [], [], [], [], []      # a colour may also be (uv of the points, picture as an array): then every pixel looks it up
    for V, F, c, m in things: V = np.asarray(V, float); F = np.asarray(F); T.append(V[F]); N.append(smooth(V, F)); tx = not isinstance(c, str); col.append(np.tile(lin("#808080" if tx else c), (len(F), 1))); UV.append(np.asarray(c[0], float)[F] if tx else np.zeros((len(F), 3, 2))); TX.append(np.full(len(F), len(pics) if tx else -1)); pics.extend([c[1]] if tx else []); met.append(np.full(len(F), float(m)))
    T, N, col, met, UV, TX = map(np.concatenate, (T, N, col, met, UV, TX)); d = np.array(d, float); d /= np.linalg.norm(d)
    if cull: k = (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) @ d) > 0; T, N, col, met, UV, TX = T[k], N[k], col[k], met[k], UV[k], TX[k]
    right = np.cross((0, 0, 1.), d) if abs(d[2]) < .995 else np.array((1., 0, 0)); right /= np.linalg.norm(right); up = np.cross(d, right); at = np.array(at, float); s_ = h / tall; q = T - at; S = np.stack([w / 2 + q @ right * s_, h / 2 - q @ up * s_, 50 - q @ d], -1); Z = np.full((h, w), 1e9); I = np.full((h, w), -1); BA, BB = np.zeros((h, w)), np.zeros((h, w)); raster(S.reshape(-1, 9), w, h, Z, I, BA, BB)
    sun = np.array(sun, float) if sun is not None else d * .55 + up * .75 - right * .55; sun /= np.linalg.norm(sun); n = 1800; a = np.cross(sun, (0, 1., 0.)); a /= np.linalg.norm(a); b = np.cross(sun, a); r = 2.3; c0 = at; ss = np.stack([n / 2 + ((T - c0) @ a) * n / (2 * r), n / 2 + ((T - c0) @ b) * n / (2 * r), 10 - (T - c0) @ sun], -1); SZ = np.full((n, n), 1e9); SI = np.full((n, n), -1); raster(ss.reshape(-1, 9), n, n, SZ, SI, np.zeros((n, n)), np.zeros((n, n)))
    y, x = np.nonzero(I >= 0); t = I[y, x]; ba, bb = BA[y, x][:, None], BB[y, x][:, None]; mix = lambda A: A[t, 0] * (1 - ba - bb) + A[t, 1] * ba + A[t, 2] * bb; p = mix(T); nn = mix(N); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9; nn = np.where(((nn @ d) < 0)[:, None], -nn, nn); ql = p - c0 + nn * .006
    sx, sy, sz = n / 2 + (ql @ a) * n / (2 * r), n / 2 + (ql @ b) * n / (2 * r), 10 - ql @ sun; lit = np.mean([(SZ[np.clip((sy + j).astype(int), 0, n - 1), np.clip((sx + i).astype(int), 0, n - 1)] > sz - .005) for i in (-1, 0, 1) for j in (-1, 0, 1)], 0); half = d + sun; half /= np.linalg.norm(half); dif = np.clip(nn @ sun, 0, 1) * lit; sky = .5 + .5 * (nn @ (up * .8 + np.array((0, 0, .2)))); m = met[t]; hx = np.clip(nn @ half, 0, 1); rim = (1 - np.clip(nn @ d, 0, 1)) ** 3
    cc = col[t].copy()
    for i_, im_ in enumerate(pics):
        o_ = TX[t] == i_
        if o_.any(): q_ = np.clip(mix(UV)[o_], 0, .99999); g_ = im_[(q_[:, 1] * im_.shape[0]).astype(int), (q_[:, 0] * im_.shape[1]).astype(int), :3] / 255.; cc[o_] = np.where(g_ <= .04045, g_ / 12.92, ((g_ + .055) / 1.055) ** 2.4)
    k = cc * (dif[:, None] * np.array((2.1, 1.95, 1.75)) + (.45 + .75 * sky)[:, None] * np.array((.72, .80, .95))); k += ((hx ** 14 * lit * (.05 + .10 * m) + hx ** 60 * lit * .45 * m)[:, None] + rim[:, None] * (.035 + .05 * m)[:, None])
    dz = np.zeros((h, w)); Zf = np.where(I >= 0, Z, np.nan)                      # dark lines where the depth jumps: single feathers read
    for ax in (0, 1):
        for r_ in (1, 2): e = np.abs(Zf - np.roll(Zf, r_, ax)); dz = np.maximum(dz, np.nan_to_num(e, nan=0))
    k *= (1 - .45 * np.clip(dz[y, x] / .010, 0, 1))[:, None]
    im = np.zeros((h, w, 3)) + np.array(back) ** 2.2; im[y, x] = k * 1.25; im = im.reshape(h // 2, 2, w // 2, 2, 3).mean((1, 3)); im = im / (1 + im * .25); im = np.clip(im, 0, 1); im = np.where(im <= .0031308, im * 12.92, 1.055 * im ** (1 / 2.4) - .055); return Image.fromarray((im * 255).astype(np.uint8))


def grid(ims, cols, out, labels=None, head=0):
    from PIL import ImageDraw, ImageFont
    w, h = ims[0].size; rows = -(-len(ims) // cols); s = Image.new("RGB", (w * cols, (h + head) * rows), (24, 26, 30)); dr = ImageDraw.Draw(s); f = ImageFont.truetype("segoeui.ttf", max(12, int(head * .62) or 18))
    for i, im in enumerate(ims):
        s.paste(im, (i % cols * w, i // cols * (h + head) + head))
        if labels: dr.text((i % cols * w + 8, i // cols * (h + head) + (2 if head else 6)), labels[i], font=f, fill=(235, 235, 235))
    s.save(out, quality=90); return s
