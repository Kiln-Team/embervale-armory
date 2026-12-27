"""The mended plate's numbers, for its shape and its painter: profile, cracks"""
import numpy as np
CY, CZ, R = .150, .06, .46; TAU = 2 * np.pi; CUTS = [-2.9, -2.2, -1.55, -.75, -.15, .55, 1.25, 1.85, 2.6]; HUB = np.array([-.105, .070]); MIDS = [.50, None, .62, .40, None, .56, .58, None, .46]
def prof(r): r = np.asarray(r, float); s = lambda a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((r - a) / (b - a), 0, 1)); return .1350 - .062 * np.minimum(r, .66) ** 2 + .005 * s(.60, .68) + .013 * np.clip((r - .66) / .34, 0, 1) ** 1.2 + .006 * s(.93, 1.0)  # the middle stands forward: the forearm lies behind it
_k = np.linspace(0, 1, 23); _q = np.random.default_rng(9)
def _walk(n, a): j = _q.normal(size=n); j = np.convolve(np.pad(j, 1, mode="edge"), [.25, .5, .25], "valid"); j = np.interp(np.linspace(0, 1, n * 3), np.linspace(0, 1, n), j); return a * (j - np.linspace(j[0], j[-1], len(j)))
_J = [_walk(8, .13) for _ in range(9)]; _A = [_walk(6, .055) for _ in range(9)]
_ang = lambda i, r: CUTS[i % 9] + np.interp(r, np.linspace(0, 1, len(_J[0])), _J[i % 9]) * np.clip(np.asarray(r) * 4, 0, 1)
def _pt(a, r): d = np.stack([np.sin(a), np.cos(a)], -1); r = np.asarray(r)[..., None]; return HUB * (1 - r) + d * R * r
def edge_a(i, r): return _pt(_ang(i, r), r)
def spot(i, u, r): a0, a1 = _ang(i, r), _ang(i + 1, r) + (TAU if i == 8 else 0); return _pt(a0 + (a1 - a0) * u, r)
def arc_r(i, u, m): return m + np.interp(u, np.linspace(0, 1, len(_A[0])), _A[i]) * (1.6 if i == 5 else 1)
