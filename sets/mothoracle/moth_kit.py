"""Shapes the Oracle's pieces share: folded moth wings, feathery antennae, fluff, bands, lofts."""
import math, os, sys
import numpy as np
from kit_mesh import *  # noqa


def wing_leaf(C, S, N, r, part="wing", cup=.10, wave=.010, rows=None, thick=.0035, rib=None):
    """a wing panel: C = its middle line from the root to the tip, S = the way across, N = outwards, w = half width in S's length; cup: the sides
    bend back, wave: a ruffle along the fringe; rib: the place for a cord along the leading edges"""
    C, S, N = (np.asarray(x, float) for x in (C, S, N)); n = len(C); s = np.linspace(-1, 1, 17); k = np.linspace(0, 1, n); W = np.linalg.norm(S, axis=1)
    G = C[:, None] + S[:, None] * s[None, :, None] - N[:, None] * (cup * W[:, None] * np.abs(s) ** 1.8)[..., None] + N[:, None] * ((wave * k[:, None] ** 2) * np.sin(s * 9.0 + 1.3))[..., None]
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; G += T[:, None] * (.10 * W.max() * (k[:, None] ** 4) * (np.cos(s * np.pi * 2.0) - .5 - .9 * s ** 4))[..., None]                      # a scalloped tip
    slab(G, thick, r, part, np.stack(np.broadcast_arrays(.5 + .485 * s[None], .985 - .97 * k[:, None]), -1), np.broadcast_to(N[:, None], G.shape))
    if rib:
        for e in (0, -1): tube(G[:, e], .0030, rib, "rib", 5, 9)
    return G


def leaf_w(k, w, root=.32, full=.70): return w * (root + (1 - root) * np.sin(np.pi / 2 * np.clip(k / full, 0, 1))) * np.sqrt(np.clip(1 - np.clip((k - full) / (1.0 - full), 0, 1) ** 2 * .80, 0, 1))


def antenna(H, plane, ln, r, n=34, thick=.0036, glow=None):
    """a feathered antenna along the points H; the barbs lie in the plane of the given direction"""
    H = np.asarray(H, float); k = np.linspace(0, 1, len(H)); tube(H, thick * (1 - .7 * k), r, "stem", 6, 9); T = np.gradient(H, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; P = np.asarray(plane, float)
    for i in range(n):
        x = (i + 1.5) / (n + 1); j = x * (len(H) - 1); c, t = (np.array([np.interp(j, range(len(H)), Q[:, a]) for a in range(3)]) for Q in (H, T)); s = P - t * t.dot(P); s /= np.linalg.norm(s); f = np.cross(t, s); l = ln * math.sin(math.pi * min(x * .92 + .10, 1)) ** .7
        for sd in (1, -1):
            q = np.linspace(0, 1, 6); B = c + (s * sd * .88 + t * .48) * (l * q)[:, None] + t * (l * .16 * q ** 2)[:, None] - f * (l * .10 * q ** 2)[:, None]; w = .0030 * (1 - q ** 2) + .0005; G = np.stack([B - t * w[:, None], B + f * (w * .4)[:, None], B + t * w[:, None]]); UV = np.stack([np.stack([np.array(put(r, .2 + .3 * a, .97 - .94 * y)) for y in q]) for a in range(3)]); grid(G, UV, "barb", True); grid(G - f * .0005, UV, "barb", False)


def tuft(p, d, n, ln, wd, r, seed, fan=.35, bend=.3):
    """a tuft of flat bristles at p, along d, lying on a surface with the normal n"""
    q = np.random.default_rng(seed); d, n = np.array(d, float), np.array(n, float); d /= np.linalg.norm(d); n -= d * n.dot(d); n /= np.linalg.norm(n) + 1e-9; s = np.cross(d, n); a = q.normal(0, fan); D = d * math.cos(a) + s * math.sin(a); S = np.cross(D, n); k = np.linspace(0, 1, 5); l = ln * q.uniform(.75, 1.2)
    C = np.array(p) + D * (l * k)[:, None] + n * (l * bend * q.uniform(.5, 1.2) * k * (1.3 - k))[:, None] + s * (l * .10 * q.normal() * k ** 2)[:, None]; w = wd * (1 - k ** 1.6) + .0004; x0 = q.uniform(.05, .75)
    G = np.stack([C - S * w[:, None] + n * 0, C + n * (w * .55)[:, None], C + S * w[:, None]]); UV = np.stack([np.stack([np.array(put(r, x0 + .1 * j, .97 - .94 * y)) for y in k]) for j in range(3)]); grid(G, UV, "bristle", True); grid(G - n * .0004, UV, "bristle", False)


def band(P, n, hw, r, part="strap", off=0.0, thick=.005, v=3):
    P, n = np.asarray(P, float), np.asarray(n, float); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.cross(n, t); b /= np.linalg.norm(b, axis=1)[:, None]; cs = np.linspace(-1, 1, 5); m = np.linspace(0, v, len(P)) % 2; m = np.where(m < 1, m, 2 - m)
    slab(np.stack([P + b * hw * x + n * off for x in cs]), thick, r, part, np.stack(np.broadcast_arrays(cs[:, None] * .47 + .5, .02 + .96 * m[None]), -1), np.broadcast_to(n, (5,) + n.shape))


def hoop(G): return np.concatenate([G[0], G[1:, -1], G[-1, ::-1][1:], G[::-1, 0][1:]])


def loft(C, e1, e2, a, b, r, part, vs=1.0, n=16, pw=.8):
    """a rounded bar along the points C; a, b = its half sizes along e1, e2"""
    e1, e2 = np.broadcast_to(e1, C.shape), np.broadcast_to(e2, C.shape); a, b = np.broadcast_to(a, len(C)), np.broadcast_to(b, len(C))
    q = np.linspace(0, 2 * np.pi, n + 1); c, s = np.sign(np.cos(q)) * np.abs(np.cos(q)) ** pw, np.sign(np.sin(q)) * np.abs(np.sin(q)) ** pw; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))] * vs; v = L % 2; v = np.where(v < 1, v, 2 - v)
    grid(np.stack([C[i] + e1[i] * (a[i] * c)[:, None] + e2[i] * (b[i] * s)[:, None] for i in range(len(C))]), np.stack([np.stack([np.array(put(r, .03 + .94 * j / n, .01 + .98 * x)) for j in range(n + 1)]) for x in v]), part)
