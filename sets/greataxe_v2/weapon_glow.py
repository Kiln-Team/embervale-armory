"""What glows on the second Twin Howler greataxe. Helpers: ../weapons_trial/weapon_glow.py (read, not changed)."""
import importlib.util
import os

import numpy as np

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "weapons_trial", "weapon_glow.py")
_s = importlib.util.spec_from_file_location("trial_glow", _p)
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)
smooth01 = G.smooth01

ORANGE = np.array([1.0, 0.20, 0.010])     # the edge's band
YELLOW = np.array([1.0, 0.55, 0.080])     # its hot core


def crescent_edge(C, sign, y_lo, y_hi, z_min):
    """distance (metres, in the y-z plane) of every blade texel on the side `sign` to the outer arc of the silhouette"""
    z = C.PZ[C.covered] * sign
    b = np.round(C.PY[C.covered] / 0.001).astype(int)
    b0 = b.min()
    zmax = np.full(b.max() - b0 + 1, -9.0)
    np.maximum.at(zmax, b - b0, z)
    ys = (np.arange(len(zmax)) + b0) * 0.001
    ok = (zmax > z_min) & (ys > y_lo) & (ys < y_hi)
    ay, az = ys[ok], zmax[ok]
    dd = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ay), np.diff(az)))])
    ss = np.arange(0, dd[-1], 0.001)
    arc = np.stack([np.interp(ss, dd, ay), np.interp(ss, dd, az)], 1).astype(np.float32)
    cand = C.covered & (C.PZ * sign > z_min - 0.01) & (np.abs(C.PX) < 0.03)
    q = np.stack([C.PY[cand], C.PZ[cand] * sign], 1).astype(np.float32)
    d = np.empty(len(q), np.float32)
    for s in range(0, len(q), 8000):
        d[s:s + 8000] = np.sqrt(((q[s:s + 8000, None] - arc[None]) ** 2).sum(-1).min(1))
    out = np.full(C.covered.shape, 9.0, np.float32)
    out[cand] = d
    C.log("edge %+d: y %.3f..%.3f, %.2f m long, reach %.3f" % (sign, ay.min(), ay.max(), dd[-1], az.max()))
    return out


def greataxe2(C):
    S = C.covered.shape
    dist = np.minimum(crescent_edge(C, 1, 0.60, 1.31, 0.16), crescent_edge(C, -1, 0.60, 1.31, 0.16))
    band = 1 - smooth01(dist, 0.004, 0.014)         # half its strength 9 mm in
    core = 1 - smooth01(dist, 0.001, 0.0055)
    mott = G.mottle(C, band > 0, 0.014, 2.0)
    e_lvl = np.minimum((2.9 * band + 0.9 * core) * (0.84 + 0.32 * mott), 4.0).astype(np.float32)
    e_rgb = (e_lvl[..., None] * (ORANGE * (1 - core[..., None]) + YELLOW * core[..., None])).astype(np.float32)

    eye_shape = np.zeros(S, np.float32); eye_lvl = eye_shape.copy(); soot = eye_shape.copy(); jaw = eye_shape.copy(); jaw_m = eye_shape.copy()
    for sz in (1, -1):
        Z = C.PZ * sz
        search = C.covered & (C.PY > 1.108) & (C.PY < 1.146) & (Z > 0.165) & (Z < 0.216) & (np.abs(C.PX) > 0.012)
        for side in (1, -1):
            sh, lv, so, _ = G.socket_eye(C, search, side, ray=0.03, hollow_min=0.28, min_half=(0.013, 0.0065), max_half=(0.021, 0.011),
                                         shrink=0.95, lift=0.0, peak=4.0, rim=1.3, seed=3.0 + sz, snout=sz)
            eye_lvl = np.where(sh > eye_shape, lv, eye_lvl); eye_shape = np.maximum(eye_shape, sh); soot = np.maximum(soot, so)
        cy, cz = 1.055, 0.215                       # the open mouth's middle
        near = C.covered & (np.hypot((C.PY - cy) / 0.062, (Z - cz) / 0.060) < 1) & (np.abs(C.PX) < 0.045)
        inward = C.N[..., 1] * (cy - C.PY) + C.N[..., 2] * sz * (cz - Z)
        inward = inward / np.maximum(np.hypot(cy - C.PY, cz - Z), 1e-6)
        occ = G.hollow(C, near, 0.10, ndirs=32, step=2, seed=11)
        inside = smooth01(inward, 0.15, 0.55) * smooth01(occ, 0.35, 0.65) * (1 - smooth01(np.abs(C.PX), 0.016, 0.034)) * near
        inside = inside * smooth01(C.PY, 1.006, 1.016)      # not the chin under the jaw
        inside = G.blur_in(C, inside, near, rounds=3)
        deep = 1 - smooth01(Z, 0.175, 0.245)        # hottest at the throat, nothing by the blade
        mm = G.mottle(C, near, 0.007, 9.0 + sz)
        jaw = np.maximum(jaw, np.minimum(1.0 * inside * deep * (0.5 + 0.7 * mm), 1.0)); jaw_m = np.maximum(jaw_m, inside * deep)
        C.log("mouth %+d: near %d, lit %d" % (sz, int(near.sum()), int((jaw > 0.2).sum())))
    parts = [("cutting edges", e_rgb, e_lvl), ("wolf eyes", G.ramp(eye_lvl, 4.0, G.EMBER), eye_lvl), ("wolf mouths", G.ramp(jaw, 2.2, G.EMBER), jaw)]
    burn = np.clip(np.maximum(np.maximum(band * 0.5, eye_shape * 0.85), np.maximum(soot * 0.4, jaw_m * 0.4)), 0, 1)
    return {"parts": parts, "burn": burn, "notes": "edges 2.9 with a core to about 3.8 (half strength 9 mm in), eyes 1.3 at the rim to 4.0, mouths at most 1.0"}


GLOW = {"greataxe2": greataxe2}
