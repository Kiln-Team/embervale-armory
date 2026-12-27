"""Shapes the Tuskreaver's pieces share: tusks with a copper root, tufts of bristles, bands of leather."""
import math, os, sys
import numpy as np
from kit_mesh import *  # noqa


def tusk(H, r0, r, rim=None, n=14, flat=.80, power=.60):
    """a curved tusk along the points H, r0 thick at the root; rim: the place of its copper collar's paint"""
    H = np.asarray(H, float); k = np.linspace(0, 1, len(H)); T = np.gradient(H, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; B = np.cross(T[0], T[-1]); B = B if np.linalg.norm(B) > 1e-3 else np.array([1.0, 0, 0]); B /= np.linalg.norm(B)
    e2 = np.cross(T, B); e2 /= np.linalg.norm(e2, axis=1)[:, None]; q = np.linspace(0, 2 * np.pi, n + 1); R = r0 * np.clip(1 - k, 0, 1) ** power * (1 + .025 * np.sin(k * 40) * (1 - k)) + .0006
    G = np.stack([H[i] + (e2[i] * np.cos(q)[:, None] + flat * B * np.sin(q)[:, None]) * R[i] for i in range(len(H))]); grid(G, np.stack([np.stack([np.array(put(r, .03 + .94 * j / n, .98 - .96 * x)) for j in range(n + 1)]) for x in k]), "tusk")
    if rim:
        for x, f in ((.02, 1.10), (.075, 1.08)): i = x * (len(H) - 1); c = np.array([np.interp(i, range(len(H)), H[:, a]) for a in range(3)]); tube(c + (e2[0] * np.cos(q)[:, None] + flat * B * np.sin(q)[:, None]) * r0 * f * (1 - x) ** power, r0 * .13 + .0012, rim, "rim", 6, 9)
    return T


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
