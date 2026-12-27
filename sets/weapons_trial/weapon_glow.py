"""Which parts of each weapon glow: one function per weapon for make_weapons.py. A function gets the context C (every
texel's place C.P and normal C.N in the weapon frame in metres, C.covered, the base colour C.base, C.lum, C.sat, a
BVH of the mesh) and returns {"parts": [(name, linear RGB map, level map)], "burn": map or None, "notes": text}.
Regions are chosen in model space, never by guessing texture pixels. Levels are LINEAR light (1.0 = the most an 8-bit
picture can say). Lessons of the game runs (18-20): 3-4 reads by day, 1.0 only at night; details under
about 2 cm do not read; flat fills with hard outlines look like stickers: every part here has a soft rim, a hot core
and a mottle; nothing blooms."""
import math

import numpy as np

EMBER = ((1.0, 0.045, 0.001), (1.0, 0.22, 0.012), (1.0, 0.68, 0.26))
GOLD = ((1.0, 0.25, 0.01), (1.0, 0.45, 0.03), (1.0, 0.80, 0.35))
BLUE = ((0.16, 0.42, 1.0), (0.38, 0.68, 1.0), (0.80, 0.93, 1.0))      # pale blue
DEEP_BLUE = ((0.08, 0.34, 1.0), (0.14, 0.46, 1.0), (0.30, 0.64, 1.0))  # for strong glows: stays blue when it clips
GREEN = ((0.22, 1.0, 0.03), (0.50, 1.0, 0.06), (0.88, 1.0, 0.50))     # yellow-green
HOT_GREEN = ((0.22, 1.0, 0.03), (0.55, 1.0, 0.05), (1.0, 0.93, 0.28))  # yellow-green with a hot yellow core


def smooth01(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(level, peak, cols):
    """A glow level -> linear RGB: the dim colour when faint, the middle one, the hot (paler) one at the peak."""
    level = np.asarray(level, dtype=np.float64)[..., None]
    dim, mid, hot = (np.array(c) for c in cols)
    t1 = np.clip((level / peak - 0.08) / 0.34, 0, 1)
    t2 = np.clip((level / peak - 0.45) / 0.55, 0, 1) ** 1.3
    return (level * ((dim * (1 - t1) + mid * t1) * (1 - t2) + hot * t2)).astype(np.float32)


def vnoise(P, cell, seed):
    """smooth value noise in model space (no UV seams): P (..., 3) metres -> (...) in 0..1"""
    shp = P.shape[:-1]
    q = P.reshape(-1, 3).astype(np.float64) / cell
    i = np.floor(q)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(q))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = np.sin((i[:, 0] + dx) * 127.1 + (i[:, 1] + dy) * 311.7 + (i[:, 2] + dz) * 74.7 + seed) * 43758.5453
                h = h - np.floor(h)
                wgt = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out += h * wgt
    return out.reshape(shp)


def mottle(C, mask, cell, seed):
    """two octaves of noise on the texels of `mask`, 0..1 (0 elsewhere)"""
    out = np.zeros(mask.shape, dtype=np.float32)
    if mask.any():
        P = C.P[mask]
        out[mask] = 0.65 * vnoise(P, cell, seed) + 0.35 * vnoise(P, cell * 0.37, seed + 8.0)
    return out


def hollow(C, mask, ray, ndirs=40, step=2, seed=7):
    """How hidden each texel of `mask` is: the share of its sky that the model itself hides within `ray` metres
    (computed on every step-th texel, the rest take a neighbour's value)."""
    rng = np.random.default_rng(seed)
    dirs = rng.normal(size=(ndirs, 3)); dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    out = np.zeros(mask.shape, dtype=np.float32)
    grid = np.zeros(mask.shape, dtype=bool); grid[::step, ::step] = True
    yy, xx = np.indices(mask.shape)
    by, bx = (yy // step) * step, (xx // step) * step
    need = np.zeros(mask.shape, dtype=bool)
    need[by[mask], bx[mask]] = True          # the computed texel of every block that holds a texel of the mask
    need &= C.covered
    idx = np.argwhere(need)
    dv = [C.Vector(d.tolist()) for d in dirs]
    for y_, x_ in idx:
        p = C.Vector(C.P[y_, x_].tolist()); n = C.Vector(C.N[y_, x_].tolist())
        hit = tot = 0
        o = p + n * 0.0004
        for d in dv:
            if d.dot(n) < 0.1:
                continue
            tot += 1
            if C.bvh.ray_cast(o, d, ray)[0] is not None:
                hit += 1
        out[y_, x_] = hit / max(tot, 1)
    if step > 1:
        got = need[by, bx]
        out = np.where(mask & got, out[by, bx], 0)
    return np.where(mask, out, 0).astype(np.float32)


def blur_in(C, val, mask, rounds=2):
    """a small blur of `val` over the texels of `mask` (4 neighbours), keeps 0 outside"""
    v = np.where(mask, val, 0).astype(np.float32)
    for _ in range(rounds):
        acc = v.copy(); cnt = mask.astype(np.float32).copy()
        for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            acc += np.roll(v, sh, (0, 1)); cnt += np.roll(mask, sh, (0, 1))
        v = np.where(mask, acc / np.maximum(cnt, 1), 0)
    return v


def edge_arc(C, sign, y_lo, y_hi, z_min, core, fade, hot):
    """The cutting edge as the outer arc of the silhouette in the y-z plane on the side `sign` of z. Returns
    (level 0..1 with a soft inner rim, hot 0..1 at the very edge, candidate mask, the arc)."""
    zz = C.PZ[C.covered] * sign          # the texels' places: dense (vertices are sparse on a flat blade)
    ybin = np.round(C.PY[C.covered] / 0.001).astype(int)
    y0b = ybin.min()
    zmax = np.full(ybin.max() - y0b + 1, -9.0)
    np.maximum.at(zmax, ybin - y0b, zz)
    ys = (np.arange(len(zmax)) + y0b) * 0.001
    for _ in range(3):
        zmax = np.maximum(zmax, np.maximum(np.roll(zmax, 1), np.roll(zmax, -1)))
    ok = (zmax > z_min) & (ys >= y_lo) & (ys <= y_hi)
    arc_y, arc_z = ys[ok], zmax[ok]
    dd = np.concatenate([[0], np.cumsum(np.hypot(np.diff(arc_y), np.diff(arc_z)))])
    ss = np.arange(0, dd[-1], 0.0005)
    arc = np.stack([np.interp(ss, dd, arc_y), np.interp(ss, dd, arc_z)], axis=1).astype(np.float32)
    PZs = C.PZ * sign
    cand = C.covered & (PZs > z_min - fade) & (C.PY > y_lo - fade) & (C.PY < y_hi + fade)
    cand &= PZs > np.interp(C.PY, arc_y, arc_z) - fade * 2.5
    ci = np.argwhere(cand)
    cp = np.stack([C.PY[cand], PZs[cand]], axis=1)
    dist = np.empty(len(cp), dtype=np.float32)
    for s in range(0, len(cp), 8000):
        q = cp[s:s + 8000]
        dist[s:s + 8000] = np.sqrt(((q[:, None, :] - arc[None, :, :]) ** 2).sum(-1).min(1))
    lvl = np.zeros(C.covered.shape, dtype=np.float32); h = lvl.copy()
    lvl[ci[:, 0], ci[:, 1]] = 1 - smooth01(dist, core, fade)
    h[ci[:, 0], ci[:, 1]] = 1 - smooth01(dist, 0.0005, hot)
    C.log("edge arc side %+d: y %.3f..%.3f, %.3f m long, reach %.3f" % (sign, arc_y.min(), arc_y.max(), dd[-1], arc_z.max()))
    return lvl, h, cand, (arc_y, arc_z)


def socket_eye(C, search, side, ray=0.03, hollow_min=0.30, min_half=(0.008, 0.004), max_half=(0.02, 0.011),
               shrink=0.7, lift=0.3, peak=4.0, rim=0.5, seed=3.0, snout=-1):
    """make_axe.py's eye: the socket on the side `side` (sign of x) of a head is the deep crease inside `search`; an
    almond along the crease with a hot core towards the snout (snout = sign of z it points to). Returns
    (shape 0..1, level, soot ring 0..1, facts)."""
    S = C.covered.shape
    sel0 = search & (C.PX * side > 0)
    hol = hollow(C, sel0, ray, ndirs=48, step=2)
    sel = sel0 & (hol > hollow_min)
    if sel.sum() < 80:
        C.log("eye side %+d: no socket found (%d crease texels of %d)" % (side, int(sel.sum()), int(sel0.sum())))
        return np.zeros(S, np.float32), np.zeros(S, np.float32), np.zeros(S, np.float32), None
    wt = (hol[sel] - hollow_min).astype(np.float64)
    q = np.stack([C.PY[sel], C.PZ[sel]], axis=1).astype(np.float64)
    cen = (q * wt[:, None]).sum(0) / wt.sum()
    cov = ((q - cen).T * wt) @ (q - cen) / wt.sum()
    val, vec = np.linalg.eigh(cov)
    ax = vec[:, 1] * (1 if vec[1, 1] * snout > 0 else -1)        # the long axis (y, z), pointing to the snout
    up = np.array([-ax[1], ax[0]]); up *= 1 if up[0] > 0 else -1
    sock = (float(np.clip(2.0 * math.sqrt(val[1]), min_half[0], max_half[0])),
            float(np.clip(2.0 * math.sqrt(val[0]) + 0.002, min_half[1], max_half[1])))
    half = (sock[0] * shrink, sock[1] * shrink)
    cen = cen + up * (sock[1] * lift)
    depth = float(np.median(np.abs(C.PX[sel])))
    dy_, dz_ = C.PY - cen[0], C.PZ - cen[1]
    along = dy_ * ax[0] + dz_ * ax[1]
    across = dy_ * up[0] + dz_ * up[1]
    lens = np.clip(1 - (along / half[0]) ** 2, 1e-4, 1)
    e = np.where(np.abs(along) < half[0], np.abs(across) / (half[1] * lens), 9.0)
    on_side = C.covered & (C.PX * side > 0.004) & (C.N[..., 0] * side > 0.05) & (np.abs(np.abs(C.PX) - depth) < 0.018)
    shape = (1 - smooth01(e, 0.55, 1.12)) * on_side
    rc = np.sqrt(((along - 0.22 * half[0]) / (0.80 * half[0])) ** 2 + (across / (0.85 * half[1])) ** 2)
    heat = (1 - smooth01(rc, 0.0, 1.0)) ** 1.4
    near = on_side & (np.abs(along) < 2.2 * half[0]) & (np.abs(across) < 2.6 * half[1])
    mott = mottle(C, near, 0.0016, seed + side)
    lvl = np.minimum((rim + (peak - rim) * heat) * (0.55 + 0.9 * mott), peak) * shape
    es = np.sqrt((along / half[0]) ** 2 + (across / half[1]) ** 2)
    soot = np.clip((1 - smooth01(es, 1.0, 2.1)) * near * (0.6 + 0.8 * mott), 0, 1)
    C.log("eye side %+d: socket at y %.3f z %.3f |x| %.3f, glow %.1f x %.1f mm (socket %.1f x %.1f mm), %d crease texels" % (
        side, cen[0], cen[1], depth, 2000 * half[0], 2000 * half[1], 2000 * sock[0], 2000 * sock[1], int(sel.sum())))
    return shape.astype(np.float32), lvl.astype(np.float32), soot.astype(np.float32), {"cen": cen, "half": half}


def seg_dist(py, pz, a, b):
    """distance of points (py, pz) to the segment a-b, and the place along it 0..1"""
    ay, az = a; by, bz = b
    vy, vz = by - ay, bz - az
    t = np.clip(((py - ay) * vy + (pz - az) * vz) / max(vy * vy + vz * vz, 1e-12), 0, 1)
    return np.hypot(py - (ay + t * vy), pz - (az + t * vz)), t


def none(C):
    return {"parts": [], "burn": None, "notes": "no glow"}


# ---------------------------------------------------------------- S4 Zenith Sun, the lion shield
def shield(C):
    cx, cy, cz = C.cfg["center"]
    front = C.N[..., 0] > 0.15
    # eyes: Meshy painted them yellow with a dark pupil; found by that colour inside the face's eye band, each side
    # of the nose. The glow follows the paint (the pupil stays dark), softened.
    r, g, b = C.r, C.g, C.b
    yellow = smooth01(g / np.maximum(r, 1e-3), 0.72, 0.92) * smooth01(C.lum, 0.30, 0.50) * (b < 0.75 * g)
    band = C.covered & front & (C.PY > cy + 0.03) & (C.PY < cy + 0.085) & (np.abs(C.PZ - cz) > 0.02) & (np.abs(C.PZ - cz) < 0.095)
    iris = np.where(band, yellow, 0)
    eye_lvl = np.zeros(C.covered.shape, np.float32)
    eye_shape = np.zeros(C.covered.shape, np.float32)
    for side in (1, -1):
        sel = band & ((C.PZ - cz) * side > 0) & (iris > 0.5)
        if sel.sum() < 50:
            C.log("shield eye %+d NOT found" % side)
            continue
        cen = np.array([C.PY[sel].mean(), C.PZ[sel].mean()])
        ext = (np.ptp(C.PY[sel]), np.ptp(C.PZ[sel]))
        C.log("shield eye %+d: centre y %.3f z %.3f, painted iris %.1f x %.1f mm, %d texels" % (side, cen[0], cen[1], 1000 * ext[1], 1000 * ext[0], int(sel.sum())))
        d = np.hypot((C.PY - cen[0]) / max(ext[0] * 0.75, 0.006), (C.PZ - cen[1]) / max(ext[1] * 0.75, 0.008))
        near = band & (d < 1.6)
        sh = blur_in(C, np.maximum(iris, 0.0), near, rounds=3) * (1 - smooth01(d, 0.9, 1.5))
        mott = mottle(C, near, 0.002, 4.0 + side)
        heat = 1 - smooth01(d, 0.0, 1.0)
        eye_lvl = np.maximum(eye_lvl, np.minimum((0.6 + 2.6 * heat) * (0.7 + 0.6 * mott), 3.2) * sh)
        eye_shape = np.maximum(eye_shape, sh)
    # rays: the eight long rays' ridges. Tips = the model's farthest points from the centre, grouped by angle.
    w = C.w
    ry, rz = w[:, 1] - cy, w[:, 2] - cz
    rr = np.hypot(ry, rz)
    ang = np.degrees(np.arctan2(rz, ry))
    tips = []
    for k in range(8):
        da = np.abs((ang - 45.0 * k + 180) % 360 - 180)
        i = np.argmax(np.where(da < 18, rr, 0))
        tips.append((ry[i], rz[i], rr[i]))
    C.log("shield rays: tips at radius %s" % " ".join("%.3f" % t[2] for t in tips))
    PYc, PZc = C.PY - cy, C.PZ - cz
    prad = np.hypot(PYc, PZc)
    gold = (C.sat > 0.35) & (C.lum > 0.18)
    r_in = 0.235      # the inner ring's outer rim
    ray_lvl = np.zeros(C.covered.shape, np.float32)
    for k, (ty, tz, tr) in enumerate(tips):
        u = np.array([ty, tz]) / tr
        d, t = seg_dist(PYc, PZc, u * r_in, u * (tr - 0.012))
        on = C.covered & front & gold & (prad > r_in - 0.004) & (d < 0.016)
        mott = mottle(C, on, 0.006, 20.0 + k)
        line = (1 - smooth01(d, 0.0025, 0.011)) * on
        # hottest at the ray's root, cooling to the tip; fades in and out at both ends
        along = (1.0 - 0.6 * t) * smooth01(t, 0.0, 0.08) * (1 - smooth01(t, 0.9, 1.0))
        ray_lvl = np.maximum(ray_lvl, 1.7 * line * along * (0.6 + 0.8 * mott))
    parts = [("lion eyes", ramp(eye_lvl, 3.2, GOLD), eye_lvl), ("ray ridges", ramp(ray_lvl, 2.2, GOLD), ray_lvl)]
    return {"parts": parts, "burn": 0.35 * eye_shape, "burn_colour": (0.25, 0.12, 0.02),
            "notes": "eyes found by Meshy's yellow paint in the face's eye band (pupil kept dark), not by geometry"}


# ---------------------------------------------------------------- P4 Zenith Talon, the war pick
def pick(C):
    # the orb: a ribbed dome on the +x face of the head's disc. The raised cage bars (meridians and an equator) stand
    # proud of the ball and stay dark; the panels between them glow. The -x face is a flat plate: it glows softly, as
    # if the orb's light came through.
    oy, oz = 0.984, 0.0
    rad = np.hypot(C.PY - oy, C.PZ - oz)
    S = C.covered.shape
    dome = C.covered & (rad < 0.062) & (C.PX > 0.022)
    P = C.P[dome].astype(np.float64)
    keep = np.ones(len(P), bool)
    for _ in range(4):       # a sphere through the panels: the bars (the outermost texels) are dropped round by round
        A = np.concatenate([2 * P[keep], np.ones((int(keep.sum()), 1))], axis=1)
        sol = np.linalg.lstsq(A, (P[keep] ** 2).sum(1), rcond=None)[0]
        cen = sol[:3]; Rf = math.sqrt(sol[3] + (cen ** 2).sum())
        res = np.linalg.norm(P - cen, axis=1) - Rf
        keep = res < np.percentile(res, 65)
    height = np.linalg.norm(C.P - cen, axis=-1) - Rf
    C.log("pick dome: %d texels, ball centre %s radius %.4f, height percentiles %s" % (
        int(dome.sum()), np.round(cen, 4), Rf, np.round(1000 * np.percentile(height[dome], [5, 25, 50, 75, 95]), 2)))
    hol = hollow(C, dome, 0.012, ndirs=32, step=2)
    low = 1 - smooth01(height, 0.0006, 0.0022)
    panel = np.maximum(smooth01(hol, 0.10, 0.28), low) * dome
    panel = blur_in(C, panel, dome, rounds=2)
    mott = mottle(C, dome, 0.010, 6.0)
    mott2 = mottle(C, dome, 0.0035, 16.0)
    centre = 1 - smooth01(rad, 0.0, 0.058)          # hotter towards the middle of the dome
    lvl = (1.0 + 3.0 * (0.4 * centre + 0.6 * mott ** 1.4)) * (0.8 + 0.4 * mott2)
    lvl = np.minimum(lvl, 4.0) * panel * (1 - smooth01(rad, 0.052, 0.061))
    burn = 0.35 * panel
    plate = C.covered & (rad < 0.056) & (C.PX < -0.02) & (C.N[..., 0] < -0.5)
    pm = mottle(C, plate, 0.012, 31.0)
    back = (0.35 + 1.5 * (1 - smooth01(rad, 0.0, 0.05)) ** 1.2 * (0.55 + 0.9 * pm)) * (1 - smooth01(rad, 0.040, 0.054)) * plate
    C.log("pick back plate: %d texels, x %.3f..%.3f" % (int(plate.sum()), C.PX[plate].min(), C.PX[plate].max()))
    # the inlay line along each beak blade (run 21): Meshy painted it as a thin PALE line (not gold) on the blue-grey
    # steel of both faces. Found by that paint: the blade's texels much lighter than the steel around them, away from
    # the blade's outline (whose worn rim is pale too).
    blade = C.covered & (np.abs(C.PZ) > 0.115) & (C.PY > 0.60) & (C.PY < 1.02) & (np.abs(C.N[..., 0]) > 0.55)
    steel = float(np.median(C.lum[blade]))
    pale = smooth01(C.lum, steel + 0.13, steel + 0.22) * (C.sat < 0.30) * blade
    line = blur_in(C, pale, blade, rounds=3)
    line = np.clip(line * 1.6, 0, 1)
    lm = mottle(C, blade, 0.02, 41.0)
    ends = smooth01(np.abs(C.PZ), 0.115, 0.15)
    inlay = 1.9 * line * ends * (0.8 + 0.4 * lm)
    C.log("pick inlay: blade faces %d texels (steel lum %.2f), pale line %d texels, lit %d" % (
        int(blade.sum()), steel, int((pale > 0.5).sum()), int((inlay > 0.5).sum())))
    return {"parts": [("caged orb", ramp(lvl, 4.0, GOLD), lvl), ("back plate", ramp(back, 2.6, GOLD), back),
                      ("beak inlay", ramp(inlay, 2.6, GOLD), inlay)],
            "burn": np.maximum(burn, 0.5 * line * ends), "burn_colour": (0.35, 0.16, 0.02),
            "notes": "orb panels 1.0-4.0, the cage bars and the disc stay dark; the flat back plate glows softly (to 1.9); "
                     "the pale inlay line along each beak blade glows gold, 1.5-2.0"}


# ---------------------------------------------------------------- G3 Twin Howler greataxe
def greataxe(C):
    S = C.covered.shape
    edge_l = np.zeros(S, np.float32); edge_h = np.zeros(S, np.float32)
    eye_shape = np.zeros(S, np.float32); eye_lvl = np.zeros(S, np.float32); soot = np.zeros(S, np.float32)
    jaw_lvl = np.zeros(S, np.float32); jaw_m = np.zeros(S, np.float32)
    for sz in (1, -1):
        Zs = C.PZ * sz
        l, h, cand, _ = edge_arc(C, sz, 0.775, 1.045, 0.20, 0.007, 0.014, 0.004)
        edge_l = np.maximum(edge_l, l); edge_h = np.maximum(edge_h, h)
        search = C.covered & (C.PY > 1.075) & (C.PY < 1.15) & (Zs > 0.215) & (Zs < 0.315) & (np.abs(C.PX) > 0.02)
        for side in (1, -1):
            sh, lv, so, _ = socket_eye(C, search, side, ray=0.035, hollow_min=0.32, min_half=(0.011, 0.006),
                                       max_half=(0.027, 0.015), shrink=0.95, peak=4.0, rim=1.3, seed=3.0 + sz, snout=sz)
            take = sh > eye_shape
            eye_lvl = np.where(take, lv, eye_lvl); eye_shape = np.maximum(eye_shape, sh); soot = np.maximum(soot, so)
        mouth = C.covered & (C.PY > 0.93) & (C.PY < 1.085) & (Zs > 0.20) & (Zs < 0.385) & (np.abs(C.PX) < 0.07)
        occ = hollow(C, mouth, 0.12, ndirs=28, step=3, seed=11)
        tooth = smooth01(C.lum, 0.45, 0.62) * (C.sat > 0.2)
        deep = 1 - smooth01(Zs, 0.22, 0.36)
        mm = mottle(C, mouth, 0.006, 9.0 + sz)
        inside = smooth01(occ, 0.62, 0.88) * mouth * (1 - tooth)
        inside = blur_in(C, inside, mouth, rounds=2)
        jaw_lvl = np.maximum(jaw_lvl, np.minimum(2.2 * inside * (0.25 + 0.75 * deep ** 1.3) * (0.5 + 1.0 * mm), 2.2))
        jaw_m = np.maximum(jaw_m, inside)
        C.log("greataxe head %+d: mouth texels %d, lit inside %d" % (sz, int(mouth.sum()), int((inside > 0.5).sum())))
    mott = mottle(C, edge_l > 0, 0.012, 2.0)
    e_lvl = 3.0 * edge_l * (0.8 + 0.4 * mott)
    e_rgb = e_lvl[..., None] * (np.array([1.0, 0.1441, 0.0070]) * (1 - edge_h[..., None]) + np.array([1.0, 0.4342, 0.0296]) * edge_h[..., None])
    parts = [("cutting edges", e_rgb.astype(np.float32), e_lvl), ("wolf eyes", ramp(eye_lvl, 4.0, EMBER), eye_lvl),
             ("wolf mouths", ramp(jaw_lvl, 2.2, EMBER), jaw_lvl)]
    burn = np.clip(np.maximum(np.maximum(edge_l * 0.55, eye_shape * 0.85), np.maximum(soot * 0.4, jaw_m * 0.5)), 0, 1)
    return {"parts": parts, "burn": burn, "notes": "edges 3.0 (7-14 mm), eyes fill their sockets: coal gradient 1.3 at the rim to 4.0, mouths to 2.2"}


# ---------------------------------------------------------------- F2 Fang-Back falchion
RUNES = [
    [((0, 0), (0, 1)), ((0, 1), (0.42, 0.72)), ((0, 0.62), (0.42, 0.34))],
    [((-0.36, 0.05), (0.36, 0.95)), ((0.36, 0.05), (-0.36, 0.95))],
    [((-0.1, 0), (-0.1, 1)), ((-0.1, 0.95), (0.36, 0.68)), ((0.36, 0.68), (-0.1, 0.42))],
    [((0, 0), (0, 1)), ((-0.4, 0.62), (0, 1)), ((0.4, 0.62), (0, 1))],
    [((0.32, 1), (-0.32, 0.5)), ((-0.32, 0.5), (0.32, 0))],
    [((0, 0), (0, 1)), ((-0.38, 0.78), (0.38, 0.22))],
    [((0, 0.08), (0.36, 0.5)), ((0.36, 0.5), (0, 0.92)), ((0, 0.92), (-0.36, 0.5)), ((-0.36, 0.5), (0, 0.08))],
    [((-0.3, 0), (-0.3, 1)), ((-0.3, 1), (0.3, 0.55)), ((0.3, 0.55), (0.3, 0))],
]


def falchion(C):
    S = C.covered.shape
    RUNE_H, RUNE_W = 0.045, 0.042      # run 21: 32 mm runes hardly read by day
    w = C.w
    ys = np.arange(0.12, 0.90, 0.005)
    zmax = np.array([w[np.abs(w[:, 1] - y) < 0.006, 2].max() for y in ys])
    C.log("falchion outline: edge z at y 0.2/0.4/0.6/0.8 = %s" % np.round(np.interp([0.2, 0.4, 0.6, 0.8], ys, zmax), 3))
    flat = C.covered & (np.abs(C.N[..., 0]) > 0.6) & (C.PY > 0.16) & (C.PY < 0.84)
    # the blade's black steel (run 21: a black silhouette by day): lifted to a dark grey steel, brighter in a band
    # along the cutting edge. Only the dark, colourless texels above the guard: the fangs, guard and grip stay.
    edge_z = np.interp(C.PY, ys, zmax)
    steel = C.covered & (C.PY > 0.125) & (C.sat < 0.35)
    k = (1 - smooth01(C.lum, 0.30, 0.42)) * steel * smooth01(C.PY, 0.125, 0.145)
    band = (1 - smooth01(edge_z - C.PZ, 0.004, 0.016)) * (C.PY < 0.93)
    lift = np.array([0.105, 0.112, 0.128])[None, None, :] * k[..., None] + np.array([0.20, 0.21, 0.225])[None, None, :] * (k * band)[..., None]
    C.base[..., :3] = np.clip(C.base[..., :3] * (1 + 0.25 * k[..., None]) + lift, 0, 1)
    C.log("falchion steel: %d texels lightened, %d of them in the edge band" % (int((k > 0.5).sum()), int((k * band > 0.5).sum())))
    lvl = np.zeros(S, np.float32); shape = np.zeros(S, np.float32)
    n = len(RUNES)
    y0, y1 = 0.225, 0.745
    for k, strokes in enumerate(RUNES):
        yc = y0 + (y1 - y0) * k / (n - 1)
        zc = float(np.interp(yc, ys, zmax)) - 0.030
        slope = float(np.interp(yc + 0.02, ys, zmax) - np.interp(yc - 0.02, ys, zmax)) / 0.04
        ca, sa = 1 / math.hypot(1, slope), slope / math.hypot(1, slope)
        near = flat & (np.abs(C.PY - yc) < 0.036) & (np.abs(C.PZ - zc) < 0.034)
        if not near.any():
            continue
        dy, dz = C.PY[near] - yc, C.PZ[near] - zc
        v = (dy * ca + dz * sa) / RUNE_H + 0.5          # along the blade
        u = (-dy * sa + dz * ca) / RUNE_W               # across it
        u = u * np.sign(C.PX[near] + 1e-9)              # mirrored on the back face: both sides read the same way
        d = np.full(len(u), 9.0)
        for a, b in strokes:
            dd, _ = seg_dist(v * RUNE_H, u * RUNE_W, (a[1] * RUNE_H, a[0] * RUNE_W), (b[1] * RUNE_H, b[0] * RUNE_W))
            d = np.minimum(d, dd)
        sh = 1 - smooth01(d, 0.0022, 0.0050)             # strokes about 5 mm thick, soft to 10 mm
        core = 1 - smooth01(d, 0.0, 0.0028)
        m = 0.65 * vnoise(C.P[near], 0.004, 3.0 + k) + 0.35 * vnoise(C.P[near], 0.0015, 7.0 + k)
        l = np.minimum((1.7 + 2.6 * core) * (0.8 + 0.4 * m), 4.0) * sh
        lvl[near] = np.maximum(lvl[near], l); shape[near] = np.maximum(shape[near], sh)
    C.log("falchion runes: %d lit texels on +x, %d on -x" % (int(((lvl > 0.3) & (C.PX > 0)).sum()), int(((lvl > 0.3) & (C.PX < 0)).sum())))
    return {"parts": [("blade runes", ramp(lvl, 4.0, EMBER), lvl)], "burn": 0.6 * shape,
            "notes": "eight runes of our own, 45 mm tall, strokes 5 mm (soft to 10), to 4.0 with a hot core, both faces; "
                     "the blade's black lifted to dark grey steel with a brighter band along the edge; pommel eyes left dark"}


# ---------------------------------------------------------------- L4 Caged Ember, the flail
def flail(C):
    # the coal: the ball inside the cage. Meshy painted red cracks on it: a sphere through those gives its place.
    red = np.clip((C.r - np.maximum(C.g, C.b)) * 3.0, 0, 1)
    head = C.covered & (C.PY > 0.905)
    P = C.P[head & (red > 0.4)].astype(np.float64)
    keep = np.ones(len(P), bool)
    for _ in range(4):
        A = np.concatenate([2 * P[keep], np.ones((int(keep.sum()), 1))], axis=1)
        sol = np.linalg.lstsq(A, (P[keep] ** 2).sum(1), rcond=None)[0]
        cen = sol[:3]; R = math.sqrt(sol[3] + (cen ** 2).sum())
        res = np.abs(np.linalg.norm(P - cen, axis=1) - R)
        keep = res < np.percentile(res, 85)
    dist = np.linalg.norm(C.P - cen.astype(np.float32), axis=-1)
    bronze = (C.lum > 0.36) & (C.g > 1.15 * C.b) & (red < 0.35)
    coal = head & (dist < R + 0.0035) & ~bronze
    C.log("flail coal: ball centre %s radius %.4f (%d red texels, residual 85 %% under %.1f mm)" % (np.round(cen, 4), R, len(P), 1000 * np.percentile(res, 85)))
    m = mottle(C, coal, 0.016, 4.0)
    m2 = mottle(C, coal, 0.005, 14.0)
    n = np.zeros(C.covered.shape, np.float32)
    n[coal] = vnoise(C.P[coal], 0.021, 51.0)
    n2 = np.zeros(C.covered.shape, np.float32)
    n2[coal] = vnoise(C.P[coal], 0.012, 77.0)
    crack = np.maximum(smooth01(1 - np.abs(2 * n - 1), 0.86, 0.985), 0.8 * smooth01(1 - np.abs(2 * n2 - 1), 0.90, 0.99))
    painted = blur_in(C, smooth01(red, 0.25, 0.7), coal, rounds=1)
    hot = np.clip(np.maximum(crack, painted), 0, 1)
    lvl = coal * np.minimum(0.25 + 0.9 * m ** 1.5 + 3.9 * hot * (0.65 + 0.5 * m2), 4.0)
    C.log("flail coal: %d texels, hot cracks %d" % (int(coal.sum()), int((hot > 0.5).sum())))
    return {"parts": [("coal", ramp(lvl, 4.0, EMBER), lvl)], "burn": 0.5 * coal * (1 - hot),
            "notes": "coal: dim mottled body 0.25-1.1, hot cracks to 4.0 (Meshy's painted red cracks plus our own)"}


# ---------------------------------------------------------------- V4 Veiled Lady, the staff
def staff(C):
    rad = np.hypot(C.PX, C.PZ)
    y_hem, y_top = C.cfg.get("veil", (0.455, 0.672))
    veil = C.covered & (C.PY > y_hem) & (C.PY < y_top) & (rad > 0.030) & ((C.PY < y_top - 0.035) | (C.lum > 0.45))
    veil &= rad > 0.030 + 0.25 * np.clip(y_top - 0.04 - C.PY, 0, 1) * 0.0     # (the stem inside is thinner than this)
    hem = 1 - smooth01(C.PY, y_hem + 0.015, y_hem + 0.11)
    pat = smooth01(C.lum, 0.50, 0.85)
    m = mottle(C, veil, 0.02, 3.0)
    # run 21: at 0.5-1.8 the veil was a white-blue lamp by day. Now 0.3 between the lace's threads and to 0.8 on them.
    v_lvl = veil * np.minimum((0.28 + 0.50 * pat ** 1.5) * (0.88 + 0.24 * m) * (1 + 0.10 * hem), 0.85)
    v_lvl *= smooth01(C.PY, y_hem, y_hem + 0.008) * (1 - smooth01(C.PY, y_top - 0.012, y_top))
    bluish = (C.b > 1.06 * C.r) & (C.lum > 0.45)
    beads = C.covered & (C.PY > y_hem - 0.035) & (C.PY < y_hem + 0.03) & (rad > 0.075) & bluish
    bm = mottle(C, beads, 0.006, 9.0)
    b_lvl = blur_in(C, beads.astype(np.float32), C.covered & (C.PY < y_hem + 0.04) & (C.PY > y_hem - 0.045) & (rad > 0.07), rounds=2) * (1.75 + 0.5 * bm)
    cap = C.covered & (C.PY >= y_top - 0.01) & (C.PY < y_top + 0.19) & (C.lum < 0.55) & (rad > 0.01)
    med = float(np.median(C.lum[cap]))
    pit = blur_in(C, 1 - smooth01(C.lum, 0.42 * med, 0.80 * med), cap, rounds=2)
    cm = mottle(C, cap, 0.012, 14.0)
    c_lvl = cap * 1.9 * pit * (0.6 + 0.8 * cm)
    C.log("staff: veil %d texels (median level %.2f), beads %d, cap %d (median lum %.2f, pits lit %d)" % (
        int(veil.sum()), float(np.median(v_lvl[veil])), int(beads.sum()), int(cap.sum()), med, int((c_lvl > 0.5).sum())))
    parts = [("veil", ramp(v_lvl, 1.3, BLUE), v_lvl), ("hem beads", ramp(b_lvl, 2.6, BLUE), b_lvl), ("cap pits", ramp(c_lvl, 2.4, BLUE), c_lvl)]
    # runs 21, 22, 24: the lace's own white washed out by day: the gaps go to slate blue, the threads keep more of theirs
    burn = veil * (0.88 - 0.45 * pat) * smooth01(C.PY, y_hem - 0.004, y_hem + 0.004) * (1 - smooth01(C.PY, y_top - 0.012, y_top))
    return {"parts": parts, "burn": burn.astype(np.float32), "burn_colour": (0.045, 0.085, 0.16), "notes": "veil 0.3-0.8 (the lace's net brighter than its gaps), hem beads about 2.0, the cap's pits to 1.9"}


# ---------------------------------------------------------------- W3 Spore Vial, the wand
def wand(C):
    y0, y1 = C.cfg.get("vial", (0.383, 0.478))
    rough = C.covered & (C.PY > y0 + 0.01) & (C.PY < y1 - 0.01) & (np.hypot(C.PX, C.PZ) < 0.04) & (C.lum > 0.6)
    cx, cz = float(np.median(C.PX[rough])), float(np.median(C.PZ[rough]))
    rad = np.hypot(C.PX - cx, C.PZ - cz)
    C.log("wand vial: axis at x %.4f z %.4f, radius percentiles of its pale texels %s" % (cx, cz, np.round(np.percentile(rad[rough], [5, 50, 90, 99]), 4)))
    R = C.cfg.get("vial_radius", 0.0315)
    orange = (C.r > 1.25 * C.b) & (C.sat > 0.30)
    vial = C.covered & (C.PY > y0) & (C.PY < y1) & (rad < R) & ~orange & (C.lum > 0.35)
    m_y = smooth01(C.PY, y0, y0 + 0.006) * (1 - smooth01(C.PY, y1 - 0.006, y1))
    mask = vial * m_y
    # the base colour: pale blue glass, keeping Meshy's light and dark as a faint shading
    ln = np.clip((C.lum - 0.6) / 0.4, 0, 1)
    swirl = mottle(C, vial, 0.014, 21.0)
    glass = np.array([0.42, 0.68, 0.90]) * (0.72 + 0.20 * ln + 0.16 * swirl)[..., None]
    C.base[..., :3] = np.where(vial[..., None], C.base[..., :3] * (1 - mask[..., None]) + glass * mask[..., None], C.base[..., :3])
    mid = 0.5 * (y0 + y1)
    core = (1 - smooth01(np.abs(C.PY - (mid - 0.008)), 0.0, 0.055)) ** 1.2
    fine = mottle(C, vial, 0.005, 33.0)
    lvl = np.minimum((2.2 + 1.9 * core * (0.40 + 0.80 * swirl)) * (0.86 + 0.28 * fine), 4.0) * mask
    C.log("wand vial: %d texels recoloured, level median %.2f max %.2f" % (int(vial.sum()), float(np.median(lvl[vial])), float(lvl.max())))
    return {"parts": [("vial", ramp(lvl, 4.0, DEEP_BLUE), lvl)], "burn": None,
            "notes": "the vial's base colour repainted from Meshy's opaque beige to pale blue glass; glow 2.0-4.0, the core brightest"}


# ---------------------------------------------------------------- D1 Gill Hook, the ritual knife
def knife(C):
    cream = (C.r > 1.10 * C.b) & (C.lum > 0.55)
    caps = C.covered & cream & (C.PY > 0.072) & (C.PY < 0.29)
    under = smooth01(-C.N[..., 1], 0.10, 0.55)
    m = mottle(C, caps, 0.006, 5.0)
    g_lvl = blur_in(C, caps * under, caps, rounds=3) * 2.1 * (0.7 + 0.5 * m)      # run 21: 0.9 showed only at night
    r_axis = np.hypot(C.PX, C.PZ)
    bead = C.covered & (C.PY < -0.005) & (C.b > 1.10 * C.r) & (C.lum > 0.55) & (r_axis > 0.024)
    zone = C.covered & (C.PY < 0.0) & (r_axis > 0.02)
    b_lvl = blur_in(C, bead.astype(np.float32), zone, rounds=2) * 3.0
    C.log("knife: caps %d texels (undersides lit %d), bead %d texels at y %s z %s" % (
        int(caps.sum()), int((g_lvl > 0.3).sum()), int(bead.sum()),
        np.round(np.percentile(C.PY[bead], [5, 95]), 3) if bead.any() else "-", np.round(np.percentile(C.PZ[bead], [5, 95]), 3) if bead.any() else "-"))
    return {"parts": [("gills", ramp(g_lvl, 2.6, DEEP_BLUE), g_lvl), ("bead", ramp(b_lvl, 3.0, DEEP_BLUE), b_lvl)], "burn": None,
            "notes": "the caps' faces that look down the blade (taken as the gilled undersides) to 2.5, the cord's bead 3.0"}


# ---------------------------------------------------------------- B4 Heartwood Stag, the bow
def bow(C):
    lo, hi = C.cfg.get("hollow", ((-0.225, -0.085), (0.050, 0.205)))
    zone = C.covered & (((C.PY > lo[0]) & (C.PY < lo[1])) | ((C.PY > hi[0]) & (C.PY < hi[1]))) & (np.abs(C.PX) < 0.06)
    # an inner face: one whose own direction meets the other stave within a few centimetres
    S = C.covered.shape
    inner = np.zeros(S, np.float32)
    step = 2
    yy, xx = np.indices(S)
    by, bx = (yy // step) * step, (xx // step) * step
    need = np.zeros(S, bool); need[by[zone], bx[zone]] = True; need &= C.covered
    for y_, x_ in np.argwhere(need):
        p = C.Vector(C.P[y_, x_].tolist()); n = C.Vector(C.N[y_, x_].tolist())
        # run 21: the glow was small. Now the whole inner faces and their rims: the face's direction, laid into the
        # bow's plane, meets the other stave (so a rim that looks half sideways counts too, fading as it turns away)
        d = C.Vector((0.0, n.y, n.z))
        if d.length < 0.30:
            continue
        flat = d.length
        d.normalize()
        h = C.bvh.ray_cast(p + n * 0.0006, d, 0.11)
        if h[0] is not None and 0.004 < h[3] < 0.105 and abs(n.z) > 0.2:
            inner[y_, x_] = min(1.0, (flat - 0.30) / 0.35 + 0.35)
    inner = np.where(zone & need[by, bx], inner[by, bx], 0)
    inner = blur_in(C, inner, zone, rounds=3)
    ends = np.minimum(smooth01(C.PY, lo[0], lo[0] + 0.03) * (1 - smooth01(C.PY, lo[1] - 0.02, lo[1])) + smooth01(C.PY, hi[0], hi[0] + 0.02) * (1 - smooth01(C.PY, hi[1] - 0.03, hi[1])), 1)
    m = mottle(C, zone, 0.02, 12.0)
    lvl = zone * smooth01(inner, 0.20, 0.6) * ends * np.minimum(2.5 * (0.78 + 0.44 * m), 2.8)
    C.log("bow hollow: zone %d texels, inner faces lit %d, level max %.2f" % (int(zone.sum()), int((lvl > 0.3).sum()), float(lvl.max())))

    # the string: Meshy's bow has none. A thin prism between the limb tips, on one grey-brown texel of the texture.
    w = C.w
    top = w[w[:, 1] > w[:, 1].max() - 0.035]; bot = w[w[:, 1] < w[:, 1].min() + 0.035]
    a = np.array([0.0, top[:, 1].mean(), top[:, 2].mean()]); b = np.array([0.0, bot[:, 1].mean(), bot[:, 2].mean()])
    ok = C.covered & (lvl <= 0) & (C.lum > 0.25) & (C.lum < 0.6) & (C.sat < 0.6)
    for sh in ((0, 3), (0, -3), (3, 0), (-3, 0), (3, 3), (-3, -3), (3, -3), (-3, 3)):
        ok &= np.roll(C.covered & (lvl <= 0), sh, (0, 1))
    ok &= (C.PY > -0.06) & (C.PY < 0.04)                  # a texel of the grip's wrap
    cand = np.argwhere(ok)
    ty, tx = cand[len(cand) // 2]
    uv = ((tx + 0.5) / S[1], (ty + 0.5) / S[0])
    C.log("bow string: from y %.3f z %.3f to y %.3f z %.3f, colour of texel (%d, %d) = %s" % (a[1], a[2], b[1], b[2], tx, ty, np.round(C.base[ty, tx, :3], 2)))

    def add_string(ob, W):
        import bmesh
        bm = bmesh.new(); bm.from_mesh(ob.data)
        uvl = bm.loops.layers.uv.verify()
        rad_s, nseg, nside = 0.0022, 12, 5
        d = (b - a) / np.linalg.norm(b - a)
        e1 = np.array([1.0, 0, 0]); e2 = np.cross(d, e1)
        rings = []
        for i in range(nseg + 1):
            c = a + (b - a) * i / nseg
            rings.append([bm.verts.new(W(c + rad_s * (math.cos(2 * math.pi * k / nside) * e1 + math.sin(2 * math.pi * k / nside) * e2))) for k in range(nside)])
        faces = []
        for i in range(nseg):
            for k in range(nside):
                k2 = (k + 1) % nside
                faces.append(bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k])))
        faces.append(bm.faces.new(rings[0])); faces.append(bm.faces.new(rings[-1][::-1]))
        for f in faces:
            f.smooth = True
            for l in f.loops:
                l[uvl].uv = uv
        bm.normal_update()
        bm.to_mesh(ob.data); bm.free()
        ob.data.update()
        C.log("bow string added: %d faces, %.1f mm thick, %.3f m long" % (len(faces), 2000 * rad_s, float(np.linalg.norm(b - a))))

    return {"parts": [("hollow", ramp(lvl, 3.4, GREEN), lvl)], "burn": 0.4 * np.clip(lvl / 2.5, 0, 1), "burn_colour": (0.10, 0.14, 0.02), "extra_mesh": add_string,
            "notes": "the whole inner faces of the two openings above and below the grip, about 2.5; a string added (Meshy made none)"}


# ---------------------------------------------------------------- K4 Thornmother Claw, the sickle
def sickle(C):
    tan = C.covered & (C.r > C.g) & (C.g > 1.12 * C.b) & (C.lum > 0.50) & (C.PY > 0.20) & (C.PZ > 0.07)
    tan &= (C.r - C.g) < 0.30
    q = np.stack([C.PY[tan], C.PZ[tan]], axis=1).astype(np.float64)
    A = np.concatenate([2 * q, np.ones((len(q), 1))], axis=1)
    sol = np.linalg.lstsq(A, (q ** 2).sum(1), rcond=None)[0]
    cen = sol[:2]; Rf = math.sqrt(sol[2] + (cen ** 2).sum())
    r = np.hypot(C.PY - cen[0], C.PZ - cen[1])
    ang = np.degrees(np.arctan2(C.PZ - cen[1], C.PY - cen[0]))
    ab = np.round(ang[tan]).astype(int)
    a0, a1 = ab.min(), ab.max()
    rmin = np.full(a1 - a0 + 1, np.nan)
    for k in range(a0, a1 + 1):
        v = r[tan][ab == k]
        if len(v) > 30:
            rmin[k - a0] = np.percentile(v, 2)
    idx = np.arange(len(rmin)); good = ~np.isnan(rmin)
    rmin = np.interp(idx, idx[good], rmin[good])
    rmin = np.convolve(np.pad(rmin, 2, mode="edge"), np.ones(5) / 5, mode="valid")
    inner = np.interp(np.clip(ang, a0, a1), np.arange(a0, a1 + 1), rmin)
    d = r - inner
    C.log("sickle: tan strip %d texels, arc centre y %.3f z %.3f radius %.3f, angles %d..%d, strip width median %.1f mm" % (
        int(tan.sum()), cen[0], cen[1], Rf, a0, a1, 1000 * float(np.median(np.percentile(d[tan], 98)))))
    strip = blur_in(C, tan.astype(np.float32), C.covered, rounds=2)
    inrange = (ang > a0 + 1) & (ang < a1 - 1) & C.covered
    wood = (C.r > 1.15 * C.g) & (C.sat > 0.25)            # the blade's own colours: not the leaves, not the silver vine
    edge = (1 - smooth01(d, 0.009, 0.019)) * (d > -0.006) * inrange * np.maximum(strip, (np.abs(d) < 0.004) * wood)
    hot = (1 - smooth01(d, 0.001, 0.008)) * edge
    tip = smooth01(ang, a0 + 2, a0 + 10) * (1 - smooth01(ang, a1 - 10, a1 - 2))
    m = mottle(C, edge > 0, 0.012, 8.0)
    lvl = np.minimum((2.5 + 1.7 * hot) * (0.85 + 0.3 * m), 4.0) * edge * tip
    return {"parts": [("inner edge", ramp(lvl, 4.0, HOT_GREEN), lvl)], "burn": 0.45 * np.clip(edge, 0, 1),
            "burn_colour": (0.10, 0.14, 0.02), "notes": "the tan inner strip's cutting side: a band about 9 mm wide (soft to 19), to 4.0 with a hot yellow core"}


# ---------------------------------------------------------------- T2 Antler Hatchet
def hatchet(C):
    sy, sz = C.cfg.get("spiral", (0.403, 0.105))
    rr = np.hypot(C.PY - sy, C.PZ - sz)
    disc = C.covered & (rr < 0.026) & (np.abs(C.N[..., 0]) > 0.3)
    parts, total = [], np.zeros(C.covered.shape, np.float32)
    for side in (1, -1):
        dsk = disc & (C.PX * side > 0)
        if dsk.sum() < 500:
            continue
        hol = hollow(C, dsk, 0.004, ndirs=40, step=1, seed=5)
        pc = np.percentile(hol[dsk], [50, 80, 90, 95, 99])
        groove = blur_in(C, smooth01(hol, max(pc[1], 0.12), max(pc[3], 0.3)), dsk, rounds=3)
        m = mottle(C, dsk, 0.006, 3.0 + side)
        lvl = dsk * 0.9 * groove * (0.7 + 0.6 * m) * (1 - smooth01(rr, 0.021, 0.025))
        C.log("hatchet spiral side %+d: %d texels, hollowness percentiles %s, groove lit %d" % (side, int(dsk.sum()), np.round(pc, 2), int((lvl > 0.3).sum())))
        total = np.maximum(total, lvl)
    return {"parts": [("spiral", ramp(total, 1.2, GREEN), total)], "burn": None,
            "notes": "faint (to about 1.0) in the engraved spiral's groove; reads only in the dark"}


GLOW = {"none": none, "shield": shield, "pick": pick, "greataxe": greataxe, "falchion": falchion, "flail": flail,
        "staff": staff, "wand": wand, "knife": knife, "bow": bow, "sickle": sickle, "hatchet": hatchet}
